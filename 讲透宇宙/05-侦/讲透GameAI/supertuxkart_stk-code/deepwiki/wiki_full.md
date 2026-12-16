# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- data/CREDITS
- data/gui/screens/credits.stkgui
- data/gui/screens/easter_egg.stkgui
- data/gui/screens/edit_gp.stkgui
- src/config/user_config.cpp
- src/config/user_config.hpp
- src/io/xml_node.cpp
- src/io/xml_node.hpp
- src/main.cpp
- src/main_loop.cpp
- src/main_loop.hpp
- src/states_screens/credits.cpp
- src/states_screens/credits.hpp

</details>



SuperTuxKart is an open-source 3D kart racing game featuring Tux (the Linux mascot) and friends. This overview provides a high-level introduction to the game's codebase architecture, key systems, and how they interact. For more detailed information about specific components, please refer to their respective wiki pages.

## Game Description

SuperTuxKart is a fun racing game with go-karts, various game modes (racing, battle mode, soccer, etc.), and a wide range of tracks. The game supports both single-player and multiplayer gameplay, including online racing. It is built with the Irrlicht engine for graphics and Bullet for physics, among other libraries.

## Project History

SuperTuxKart started as a fork of TuxKart in 2004. Over the years, it has evolved from a simple kart racer to a feature-rich game with advanced graphics, networking capabilities, and multiple game modes. The project is developed by a community of volunteers and released under the GNU General Public License version 3.

## High-Level Architecture

The following diagram illustrates the core systems of SuperTuxKart and their relationships:

```mermaid
graph TD
    Race["Race System"] --> Tracks["Track System"]
    Race --> Karts["Kart System"]
    Tracks --> Graphics["Graphics System"]
    Karts --> Graphics
    Tracks --> Items["Item System"]
    Items --> Graphics
    Animations["Animation System"] --> Graphics
    Graphics --> Irrlicht["Irrlicht Engine"]
    Input["Input System"] --> GUIEngine["GUI Engine"]
    GUIEngine --> FontSystem["Font System"]
    Karts --> Physics["Physics System"]
    Physics --> Karts
    Tracks --> Physics
    AI["AI System"] --> Controller["Controller System"]
    Controller --> Karts
    Input --> Controller
    Tracks --> Animations
    Physics --> Animations
    Animations --> Physics
    Karts --> Audio["Audio System"]
    Physics --> Audio
    Addons["Add-ons System"] --> Tracks
    Addons --> Karts
    GUIEngine --> Addons
    GUIEngine --> Race
    Addons --> OnlineManager["Online Manager"]
    Challenges["Challenge System"] --> Race
    GUIEngine --> Challenges
    OnlineManager --> Addons
    OnlineManager --> STKServer["STK Server"]
    STKServer --> OnlineManager
    Karts --> Replay["Replay System"]
```

Sources: [src/main.cpp:22-88]()

## Game Loop

The game's main loop is the heart of SuperTuxKart, controlling how the game progresses from frame to frame:

```mermaid
flowchart TD
    Start["Game Start"] --> Initialize["Initialize Systems"]
    Initialize --> MainLoop["Main Loop"]
    MainLoop --> GetLimitedDT["Get Limited delta time"]
    GetLimitedDT --> UpdateRace["Update Race"]
    UpdateRace --> UpdateGraphics["Update Graphics"]
    UpdateGraphics --> UpdateAudio["Update Audio"]
    UpdateAudio --> UpdateInput["Update Input"]
    UpdateInput --> UpdateGUI["Update GUI"]
    UpdateGUI --> RenderScene["Render Scene"]
    RenderScene --> CheckAbort["Check for Abort"]
    CheckAbort --> |"Continue"| MainLoop
    CheckAbort --> |"Abort"| Cleanup["Cleanup"]
    Cleanup --> End["Game End"]
```

The main loop begins by determining the time elapsed since the last frame (delta time). It then:
1. Updates the race state (karts, physics, track, etc.)
2. Updates graphics, audio, and inputs
3. Updates the GUI
4. Renders the scene
5. Checks if the game should continue or exit

Sources: [src/main_loop.cpp:102-139](), [src/main_loop.cpp:400-598]()

## Core Components

### Race System

The Race System manages the overall flow of races, including starting, pausing, and ending races. It keeps track of scores, lap counts, and player positions.

### Kart System

```mermaid
classDiagram
    class AbstractKart {
        +getXYZ()
        +updatePhysics()
        +update()
        +applyEngineForce()
    }
    
    class Kart {
        -m_controller
        -m_vehicle
        -m_kart_model
        -m_kart_properties
        +collectedItem()
        +setController()
        +updatePhysics()
    }
    
    class Controller {
        <<abstract>>
        +update()
        +action()
        +crashed()
    }
    
    class KartProperties {
        -m_avoidance_factor
        -m_engine_power
        -m_max_speed
        +getAccelerationEfficiency()
        +getEnginePower()
    }
    
    AbstractKart <|-- Kart
    Kart "1" *-- "1" Controller
    Kart "1" *-- "1" KartProperties
    
    Controller <|-- PlayerController
    Controller <|-- AIBaseController
    
    PlayerController <|-- LocalPlayerController
    
    AIBaseController <|-- SkiddingAI
```

The Kart System manages kart behavior, including physics, appearance, and controls. Each kart has properties (like speed and acceleration), a controller (player or AI), and visual components.

Sources: [src/main.cpp:124-133]()

### Graphics System

```mermaid
flowchart TD
    IrrDriver["IrrDriver"] --> VideoDriver["IVideoDriver"]
    IrrDriver --> SceneManager["ISceneManager"]
    IrrDriver --> GUIEnv["IGUIEnvironment"]
    IrrDriver --> Shaders["Shaders"]
    IrrDriver --> PostProcessing["PostProcessing"]
    IrrDriver --> RTT["Render Targets"]
    VideoDriver --> Materials["Material System"]
    SceneManager --> Models["Models"]
    Models --> Meshes["Meshes"]
    Models --> Textures["Textures"]
    Models --> Animations["Animations"]
```

The Graphics System is built on top of the Irrlicht engine. The `IrrDriver` class serves as the main interface to the graphics engine, managing rendering, scene setup, materials, and special effects. It handles different rendering paths (modern and legacy) and supports various graphical features like shadows, reflections, and particle effects.

Sources: [src/main.cpp:106-111](), [src/main.cpp:214-222]()

### Physics System

The Physics System is built on the Bullet physics engine and manages collision detection, kart movement, item physics, and track interactions. It ensures that karts interact realistically with the environment and each other.

Sources: [src/main.cpp:134]()

### Input System

The Input System handles user input from various devices including keyboards, gamepads, touchscreens, and accelerometers. It translates raw input into game actions and supports customizable controls.

Sources: [src/main.cpp:118-119](), [src/main.cpp:228-231]()

### Audio System

The Audio System manages music and sound effects. It handles spatial audio, music switching between menus and races, and adjusts audio based on game events and player settings.

Sources: [src/main.cpp:96-97](), [src/main.cpp:204-205]()

### User Interface System

The GUI Engine manages menus, dialogs, and in-game displays. It handles screen transitions, widget layout, and user interactions with the interface. The system supports different skins and adapts to various screen sizes.

Sources: [src/main.cpp:113-116](), [src/main.cpp:225-227]()

### Configuration System

```mermaid
classDiagram
    class UserConfigParam {
        <<abstract>>
        -m_param_name: string
        -m_comment: string
        +write(stream)
        +findYourDataInAChildOf(node)
        +findYourDataInAnAttributeOf(node)
        +toString(): string
    }
    
    class GroupUserConfigParam {
        -m_attributes: vector
        -m_children: vector
        +addChild(child)
        +clearChildren()
    }
    
    class IntUserConfigParam {
        -m_value: int
        -m_default_value: int
        +operator int()
        +operator=(value)
    }
    
    class BoolUserConfigParam {
        -m_value: bool
        -m_default_value: bool
        +operator bool()
        +operator=(value)
    }
    
    class FloatUserConfigParam {
        -m_value: float
        -m_default_value: float
        +operator float()
        +operator=(value)
    }
    
    class StringUserConfigParam {
        -m_value: string
        -m_default_value: string
        +operator string()
        +operator=(value)
    }
    
    UserConfigParam <|-- GroupUserConfigParam
    UserConfigParam <|-- IntUserConfigParam
    UserConfigParam <|-- BoolUserConfigParam
    UserConfigParam <|-- FloatUserConfigParam
    UserConfigParam <|-- StringUserConfigParam
```

The Configuration System manages user settings and game preferences, storing them in XML files. It provides a type-safe way to handle different types of settings (integers, floats, booleans, strings) and organizes them into logical groups.

Sources: [src/config/user_config.hpp:63-398](), [src/config/user_config.cpp:53-63]()

### Networking System

```mermaid
graph TD
    STKHost["STKHost"] --> STKPeer["STKPeer"]
    STKHost --> Protocol["Protocol"]
    Protocol --> LobbyProtocol["LobbyProtocol"]
    Protocol --> GameProtocol["GameProtocol"]
    LobbyProtocol --> ServerLobby["ServerLobby"]
    LobbyProtocol --> ClientLobby["ClientLobby"]
    STKHost --> Event["Event"]
    Event --> RaceEventManager["RaceEventManager"]
    RaceEventManager --> World["World"]
```

The Networking System enables online multiplayer functionality. It manages connections between players, synchronizes game state, and handles lobby management, server discovery, and player authentication.

Sources: [src/main.cpp:247-265]()

## XML Data Format

SuperTuxKart uses XML extensively for configuration and data storage. The `XMLNode` class provides a common interface for reading XML data from files and extracting values of different types.

```mermaid
classDiagram
    class XMLNode {
        -m_name: string
        -m_attributes: map
        -m_nodes: vector
        +getName(): string
        +getNode(name): XMLNode*
        +getNode(index): XMLNode*
        +get(attribute, value*): int
    }
```

Sources: [src/io/xml_node.hpp:47-110](), [src/io/xml_node.cpp:28-91]()

## Asset Management

SuperTuxKart includes various assets like karts, tracks, textures, and sounds. These assets can be built-in or downloaded as add-ons. The `FileManager` handles locating and loading these assets from the appropriate directories.

## Conclusion

SuperTuxKart's architecture is designed to be modular and extensible. The core systems interact in well-defined ways, allowing for the addition of new features without changing the overall structure. 

For more detailed information about specific systems, refer to their dedicated wiki pages:
- For the core engine architecture, see [Engine Architecture](#2)
- For graphics system details, see [Graphics System](#2.1)
- For game mechanics, see [Game Mechanics](#3)
- For networking, see [Networking](#5)

---

# Page: Engine Architecture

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

# Page: Graphics System

# Graphics System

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
- src/graphics/gl_headers.hpp
- src/graphics/glwrap.cpp
- src/graphics/glwrap.hpp
- src/graphics/irr_driver.cpp
- src/graphics/irr_driver.hpp
- src/graphics/post_processing.cpp
- src/graphics/post_processing.hpp
- src/graphics/rtts.cpp
- src/graphics/rtts.hpp
- src/graphics/shaders.cpp
- src/graphics/shaders.hpp

</details>



The Graphics System in SuperTuxKart is responsible for rendering the 3D game world, including karts, tracks, and visual effects. It provides an abstraction layer over the Irrlicht 3D engine while extending it with custom rendering capabilities such as advanced shader effects, post-processing, and optimized rendering pipelines. This page documents the architecture and components of the graphics system, how they interact, and the rendering pipeline flow.

For information about the Material System that works with the Graphics System, see [Materials and Particles](#2.1.2).

## Architecture Overview

The graphics system is built around the `IrrDriver` class, which serves as the central manager for all rendering operations. It integrates with Irrlicht's core components while providing SuperTuxKart-specific extensions to support modern rendering techniques.

```mermaid
graph TD
    subgraph "Graphics System"
        IrrDriver["IrrDriver<br>(Main Graphics Manager)"]
        Renderer["AbstractRenderer"]
        ShaderRenderer["ShaderBasedRenderer"]
        FixedRenderer["FixedPipelineRenderer"]
        RTTs["RTTs<br>(Render Target Textures)"]
        PostProcessing["PostProcessing<br>(Visual Effects)"]
        Shaders["Shaders Namespace"]
    end

    subgraph "Irrlicht Engine"
        VideoDriver["IVideoDriver"]
        SceneManager["ISceneManager"]
        GUIEnv["IGUIEnvironment"]
    end

    subgraph "External Systems"
        Materials["Material System"]
        Scene["Scene Objects<br>(Karts, Tracks, etc.)"]
    end

    IrrDriver --> VideoDriver
    IrrDriver --> SceneManager
    IrrDriver --> GUIEnv
    IrrDriver --> Renderer

    Renderer -->|"modern hardware"| ShaderRenderer
    Renderer -->|"legacy hardware"| FixedRenderer

    ShaderRenderer --> RTTs
    ShaderRenderer --> PostProcessing
    ShaderRenderer --> Shaders

    PostProcessing --> RTTs
    PostProcessing --> Shaders

    Scene --> SceneManager
    Materials --> VideoDriver
```

Sources: [src/graphics/irr_driver.hpp](), [src/graphics/irr_driver.cpp](). 

## Key Components

### IrrDriver

The `IrrDriver` class is the primary interface to the graphics system. It manages device initialization, scene creation, and rendering configuration. It handles:

- Initialization of the Irrlicht device with appropriate configuration
- Management of video settings (resolution, fullscreen, etc.)
- Creation and management of the renderer (shader-based or fixed-pipeline)
- Scene management (adding and removing objects)
- Resource management (textures, meshes, etc.)
- Camera management
- Lighting system coordination

Sources: [src/graphics/irr_driver.hpp:85-733](), [src/graphics/irr_driver.cpp:131-132](), [src/graphics/irr_driver.cpp:175-219]().

### Renderers

SuperTuxKart supports two rendering methods:

1. **Shader-Based Renderer**: Used for modern hardware with programmable pipeline support, enabling advanced effects through GLSL shaders.
2. **Fixed Pipeline Renderer**: Used for legacy hardware that doesn't support shaders, providing basic rendering capabilities.

The renderer selection happens in `IrrDriver::initDevice()` based on hardware capabilities and user configuration:

```mermaid
flowchart TD
    Start["initDevice()"] --> DetectHardware["Detect Hardware Capabilities"]
    DetectHardware --> ShaderSupport{"Supports GLSL?"}
    ShaderSupport -->|"Yes"| CreateShaderRenderer["Create ShaderBasedRenderer"]
    ShaderSupport -->|"No"| CreateFixedRenderer["Create FixedPipelineRenderer"]
    CreateShaderRenderer --> InitRTTs["Initialize RTT System"]
    CreateFixedRenderer --> Done["Complete Initialization"]
    InitRTTs --> Done
```

Sources: [src/graphics/irr_driver.cpp:794-802]().

### Render Target Texture (RTT) System

The RTT system manages frame buffers and render targets used for off-screen rendering, which is crucial for post-processing effects. It creates and manages:

- Color buffers
- Depth buffers
- Normal maps
- Various intermediate buffers for effects

Each render target has a specific purpose in the rendering pipeline, such as storing diffuse color, specular highlights, or depth information.

| RTT Type | Purpose | Resolution | Format |
|----------|---------|------------|--------|
| RTT_COLOR | Main color buffer | Full | RGBA16F |
| RTT_NORMAL_AND_DEPTH | Normal vectors and depth | Full | RGBA8 |
| RTT_DIFFUSE | Diffuse lighting | Full | RGB11F_11F_10F |
| RTT_SPECULAR | Specular highlights | Full | RGB11F_11F_10F |
| RTT_SSAO | Ambient occlusion | Full | R16F |
| RTT_HALF1/2 | Half-resolution buffers for effects | Half | RGBA16F |
| RTT_QUARTER1/2 | Quarter-resolution for light effects | Quarter | RGBA16F |
| RTT_BLOOM_* | Various bloom effect buffers | Various | RGBA16F |

Sources: [src/graphics/rtts.hpp:27-99](), [src/graphics/rtts.cpp:56-313]().

### Post-Processing System

The post-processing system applies various visual effects to the rendered scene, enhancing the visual quality and adding cinematic effects:

```mermaid
flowchart LR
    RTT["Render Targets"] --> PostProcess["PostProcessing"]
    
    subgraph "Effects Pipeline"
        SSAO["Screen Space Ambient Occlusion"]
        Blur["Gaussian Blur"]
        Bloom["Bloom Effect"]
        DOF["Depth of Field"]
        MotionBlur["Motion Blur"]
        GodRays["God Rays"]
        Glow["Glow Effect"]
        MLAA["Anti-Aliasing (MLAA)"]
        ToneMap["Tone Mapping"]
    end
    
    PostProcess --> SSAO
    PostProcess --> Blur
    PostProcess --> Bloom
    PostProcess --> DOF
    PostProcess --> MotionBlur
    PostProcess --> GodRays
    PostProcess --> Glow
    PostProcess --> MLAA
    PostProcess --> ToneMap
    
    SSAO & Blur & Bloom & DOF & MotionBlur & GodRays & Glow & MLAA & ToneMap --> Final["Final Composite"]
```

The post-processing effects can be enabled or disabled in the user configuration, allowing for performance optimization on lower-end hardware.

Sources: [src/graphics/post_processing.hpp:41-99](), [src/graphics/post_processing.cpp:58-457]().

### Shader System

The shader system provides the foundation for GPU-based rendering effects. It consists of:

- Shader management (loading, compiling, linking)
- Various shader programs for different rendering techniques
- Uniform variable handling

The main shader types include:

- Basic utility shaders (colored lines, pass-through)
- Post-processing shaders (bloom, blur, DOF, etc.)
- Lighting shaders (deferred shading, shadow mapping)
- Special effect shaders (god rays, glow, etc.)

Sources: [src/graphics/shaders.hpp:28-57](), [src/graphics/shaders.cpp:23-52]().

## Rendering Pipeline

The rendering pipeline in SuperTuxKart follows these main stages:

```mermaid
flowchart TD
    StartFrame["Begin Frame"] --> PreRender["Pre-Render Setup<br>(Clear buffers, Set matrices)"]
    PreRender --> GeometryPass["Geometry Pass<br>(Render scene to G-Buffer)"]
    GeometryPass --> LightingPass["Lighting Pass<br>(Apply lighting to G-Buffer)"]
    LightingPass --> ShadowPass["Shadow Pass<br>(Calculate shadows)"]
    ShadowPass --> TransparentPass["Transparent Objects Pass"]
    TransparentPass --> PostProcess["Post-Processing<br>(Apply visual effects)"]
    PostProcess --> GUI["Render GUI Elements"]
    GUI --> EndFrame["End Frame<br>(Present to screen)"]
```

### 1. G-Buffer Creation (Geometry Pass)

In the geometry pass, the scene geometry is rendered to multiple render targets (G-buffer):
- Color buffer (diffuse color)
- Normal buffer (surface normals)
- Depth buffer (depth from camera)

This information is used in subsequent passes for lighting calculations and effects.

### 2. Lighting Pass

The lighting pass uses the G-buffer information to calculate lighting for each pixel:
- Ambient lighting
- Directional lights (sun)
- Point lights
- Shadow mapping

### 3. Post-Processing Pass

The post-processing pass applies various visual effects to enhance the rendered image:
- Bloom (for bright areas)
- Motion blur (for movement)
- Depth of field (for focus)
- SSAO (for ambient occlusion)
- God rays (for light scattering)
- Tone mapping (for HDR to LDR conversion)

### 4. GUI Rendering

Finally, the 2D user interface elements are rendered on top of the 3D scene.

Sources: [src/graphics/irr_driver.cpp:269-327]().

## Platform Support and Backend Systems

The SuperTuxKart graphics system is designed to work across multiple platforms with different graphics APIs:

| Backend | Platform | Support Level | Notes |
|---------|----------|--------------|-------|
| OpenGL | Windows, Linux, macOS | Primary | Full feature support |
| OpenGL ES2 | Mobile, Embedded | Good | Limited shader features |
| DirectX 9 | Windows | Partial | Less optimized |
| Vulkan | Cross-platform | Experimental | Modern graphics API |

The backend selection is handled during device initialization, with fallbacks if a preferred backend is not available.

Sources: [src/graphics/irr_driver.cpp:497-512](), [CMakeLists.txt:180-182]().

## Debugging and Development Features

The graphics system includes several features to help with debugging and development:

- Visual debugging modes (`toggleSSAOViz()`, `toggleShadowViz()`, etc.)
- Performance monitoring (GPU timers for different rendering phases)
- Resolution change handling
- Screenshot capability

These features can be activated through the code or via the user interface.

Sources: [src/graphics/irr_driver.hpp:353-386]().

## Integration with Other Systems

The graphics system integrates closely with other parts of the game:

- **Material System**: For handling surface appearances and effects
- **Physics System**: For ensuring visual representation matches physical behavior
- **Track System**: For rendering of track elements and special effects
- **Kart System**: For kart models and visual effects

Through these integrations, the graphics system ensures a cohesive visual experience throughout the game.

Sources: [src/graphics/irr_driver.cpp:238-267]().

## Performance Considerations

The graphics system includes several optimization strategies:

- Level of Detail (LOD) scaling based on distance and scene complexity
- Selective enabling/disabling of post-processing effects based on hardware capabilities
- Resolution scaling for render targets
- Frustum culling for scene objects
- Shader complexity adaptation

These optimizations allow the game to run well on a wide range of hardware configurations.

Sources: [src/graphics/irr_driver.hpp:371-386](), [src/graphics/irr_driver.cpp:893-911]().

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/graphics/gl_headers.hpp
- src/graphics/glwrap.cpp
- src/graphics/glwrap.hpp
- src/graphics/irr_driver.cpp
- src/graphics/irr_driver.hpp
- src/graphics/post_processing.cpp
- src/graphics/post_processing.hpp
- src/graphics/rtts.cpp
- src/graphics/rtts.hpp
- src/graphics/shaders.cpp
- src/graphics/shaders.hpp

</details>



This page documents the rendering pipeline used in SuperTuxKart, explaining how the game processes 3D scenes from initial geometry to final display. The pipeline implements a modern deferred rendering approach with extensive post-processing effects.

## Overview

SuperTuxKart's rendering system extends the Irrlicht engine with a custom shader-based pipeline. The pipeline is implemented as a series of passes that transform the 3D scene data into the final image displayed to the player.

```mermaid
flowchart TD
    subgraph "Initial Setup"
        init["Initialize System"]
        rtts["Create Render Targets (RTTs)"]
        shaders["Load Shaders"]
    end
    
    subgraph "Geometry Phase"
        shadow["Shadow Map Generation"]
        gbuffer["G-Buffer Creation"]
    end
    
    subgraph "Lighting Phase"
        sun["Sun Light Processing"]
        point["Point Lights"]
        lightscat["Light Scattering"]
    end
    
    subgraph "Post-Processing Phase"
        ssao["Screen Space Ambient Occlusion"]
        bloom["Bloom & Glow"]
        motionblur["Motion Blur"]
        dof["Depth of Field"]
        tonemap["Tone Mapping"]
        mlaa["Anti-aliasing (MLAA)"]
    end
    
    output["Present Final Image"]
    
    init --> rtts
    rtts --> shaders
    shaders --> shadow
    shadow --> gbuffer
    gbuffer --> sun
    sun --> point
    point --> lightscat
    lightscat --> ssao
    ssao --> bloom
    bloom --> motionblur
    motionblur --> dof
    dof --> tonemap
    tonemap --> mlaa
    mlaa --> output
```

Sources: [src/graphics/irr_driver.cpp:123-132](). [src/graphics/irr_driver.cpp:795-802](). [src/graphics/post_processing.cpp:710-730]().

## Key Components

The rendering pipeline consists of several core components that work together to produce the final image:

| Component | Description | Primary File |
|-----------|-------------|--------------|
| IrrDriver | Main driver class that manages the rendering process | irr_driver.cpp/hpp |
| RTT | Manages render targets and frame buffers | rtts.cpp/hpp |
| ShaderBasedRenderer | Modern rendering implementation using shaders | shader_based_renderer.cpp/hpp |
| PostProcessing | Handles post-processing effects | post_processing.cpp/hpp |
| Shaders | Provides shader implementations | shaders.cpp/hpp |

Sources: [src/graphics/irr_driver.hpp:85-87](). [src/graphics/rtts.hpp:100-139](). [src/graphics/post_processing.hpp:41-99]().

## Render Targets and Framebuffers

The RTT (Render To Texture) system creates and manages various render targets used throughout the pipeline. These targets serve as intermediate buffers for different rendering stages.

```mermaid
classDiagram
    class RTT {
        +m_render_target_textures[RTT_COUNT]
        +m_frame_buffers[FBO_COUNT]
        +m_depth_stencil_tex
        +m_shadow_depth_tex
        +getWidth()
        +getHeight()
        +getRenderTarget()
        +getFBO()
    }
    
    class TypeRTT {
        <<enumeration>>
        RTT_COLOR
        RTT_NORMAL_AND_DEPTH
        RTT_DIFFUSE
        RTT_SPECULAR
        RTT_SSAO
        RTT_BLOOM_1024
        ... others
    }
    
    class TypeFBO {
        <<enumeration>>
        FBO_COLORS
        FBO_NORMAL_AND_DEPTHS
        FBO_SSAO
        FBO_HALF1
        ... others
    }
    
    TypeRTT -- RTT
    TypeFBO -- RTT
```

Sources: [src/graphics/rtts.hpp:27-98](). [src/graphics/rtts.cpp:56-312]().

## Deferred Rendering Process

SuperTuxKart employs a deferred rendering approach that separates geometry, lighting, and shading calculations:

1. **G-Buffer Creation**: Renders scene geometry to multiple targets, storing different material properties
2. **Lighting Pass**: Uses G-Buffer data to calculate lighting without re-processing geometry
3. **Material Combination**: Combines lighting with material properties for the final shading

```mermaid
flowchart TD
    subgraph "G-Buffer Pass"
        mesh["Mesh Processing"]
        gbuff["Write To G-Buffer:
            - Color (Diffuse)
            - Normal
            - Depth
            - Specular"]
    end
    
    subgraph "Lighting Pass"
        readGB["Read G-Buffer Data"]
        calcLight["Calculate Lighting:
            - Sun Light
            - Point Lights
            - Shadows"]
    end
    
    subgraph "Material Pass"
        combine["Combine:
            - Lighting
            - Material Properties"]
        result["Final Lit Scene"]
    end
    
    mesh --> gbuff
    gbuff --> readGB
    readGB --> calcLight
    calcLight --> combine
    combine --> result
```

Sources: [src/graphics/rtts.cpp:107-164](). [src/graphics/post_processing.cpp:711-742]().

## Query System for Performance Monitoring

The rendering pipeline includes a performance monitoring system that measures the execution time of different rendering phases:

```mermaid
flowchart LR
    subgraph "GPU Timer Phases"
        shadow0["Shadows Cascade 0"]
        shadow1["Shadows Cascade 1"]
        shadow2["Shadows Cascade 2"]
        shadow3["Shadows Cascade 3"]
        solid["Solid Pass"]
        sunlight["SunLight"]
        pointlight["PointLights"]
        ssao["SSAO"]
        lightscat["Light Scatter"]
        bloom["Glow"]
        combine["Combine Diffuse Color"]
        transp["Transparent"]
        particles["Particles"]
        postproc["Post Processing (DoF, Bloom, etc.)"]
    end
```

Sources: [src/graphics/irr_driver.cpp:133-160](). [src/graphics/glwrap.cpp:174-237]().

## Post-Processing Pipeline

After the main rendering is complete, the post-processing stage applies various effects to enhance the final image:

```mermaid
flowchart TD
    input["Lit Scene"]
    
    subgraph "Post Processing Effects"
        direction TB
        ssao["SSAO (Screen Space Ambient Occlusion)"]
        bloom["Bloom & Glow"]
        dof["Depth of Field"]
        godrays["God Rays"]
        motionblur["Motion Blur"]
        tonemap["Tone Mapping"]
        mlaa["MLAA (Anti-Aliasing)"]
    end
    
    output["Final Image"]
    
    input --> ssao
    ssao --> bloom
    bloom --> dof
    dof --> godrays
    godrays --> motionblur
    motionblur --> tonemap
    tonemap --> mlaa
    mlaa --> output
```

Sources: [src/graphics/post_processing.cpp:58-92](). [src/graphics/post_processing.hpp:56-98]().

### Major Post-Processing Effects

| Effect | Description | Implementation |
|--------|-------------|----------------|
| Bloom | Creates a glow around bright objects | Gaussian blur on bright areas |
| SSAO | Adds subtle shadows in crevices | Screen-space ambient occlusion |
| Motion Blur | Blurs based on camera movement | Velocity-based blurring |
| DoF | Depth of Field blur | Depth-based blurring |
| God Rays | Light scattering effect | Ray marching from light sources |
| MLAA | Anti-aliasing | Morphological Anti-Aliasing |

Sources: [src/graphics/post_processing.cpp:773-777](). [src/graphics/post_processing.cpp:538-548]().

## Shader System

The rendering pipeline relies heavily on shaders for various rendering tasks. Shaders are loaded and managed by a shader system:

```mermaid
classDiagram
    class Shader {
        <<template>>
        #m_program
        #m_uniforms
        #m_sampler_names
        +getInstance()
        +use()
        +loadProgram()
        +assignUniforms()
        +assignSamplerNames()
        +setUniforms()
    }
    
    class TextureShader {
        <<template>>
        +assignTextureUnit()
        +setTextureUnits()
        +drawFullScreenEffect()
    }
    
    class ConcreteShaders {
        GaussianBlurShader
        SSAOShader
        BloomShader
        MotionBlurShader
        ToneMapShader
        ... others
    }
    
    Shader <|-- TextureShader
    TextureShader <|-- ConcreteShaders
```

Sources: [src/graphics/shaders.hpp:29-56](). [src/graphics/post_processing.cpp:59-707]().

## Rendering Profiles and Performance Scaling

The rendering pipeline adapts to different hardware capabilities through performance scaling:

- **High-Quality Mode**: Enables all post-processing effects and uses higher resolution render targets
- **Medium-Quality Mode**: Reduces resolution of some effects and disables more expensive features
- **Low-Quality Mode**: Uses a simplified pipeline with minimal post-processing

The system automatically selects an appropriate quality level based on hardware capabilities but allows manual overrides via user settings.

Sources: [src/graphics/rtts.cpp:85-105](). [src/graphics/central_settings.hpp]().

## Integration with Irrlicht Engine

While SuperTuxKart extends Irrlicht with its own rendering pipeline, it still uses Irrlicht for certain core functions:

```mermaid
flowchart LR
    subgraph "SuperTuxKart Rendering"
        stk_driver["IrrDriver"]
        stk_render["ShaderBasedRenderer"]
        stk_post["PostProcessing"]
    end
    
    subgraph "Irrlicht Core"
        irr_device["IrrlichtDevice"]
        irr_scene["ISceneManager"]
        irr_driver["IVideoDriver"]
    end
    
    stk_driver --> irr_device
    stk_driver --> irr_scene
    stk_driver --> irr_driver
    stk_render --> irr_driver
    stk_post --> irr_driver
```

Sources: [src/graphics/irr_driver.cpp:86-98](). [src/graphics/irr_driver.hpp:86-100]().

## Conclusion

SuperTuxKart's rendering pipeline demonstrates a modern approach to real-time graphics, using deferred rendering and extensive post-processing to achieve high-quality visuals while maintaining good performance across a range of hardware. The modular design allows for selective enabling/disabling of features based on hardware capabilities and user preferences.

For further information on specific rendering components, refer to:
- Graphics System overview: see [Graphics System](#2.1)
- Materials and Particle systems: see [Materials and Particles](#2.1.2)
- Kart Visual Effects: see [Kart Visual Effects](#3.1.2)

---

# Page: Materials and Particles

# Materials and Particles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/graphics/material.cpp
- src/graphics/material.hpp
- src/graphics/material_manager.cpp
- src/graphics/material_manager.hpp
- src/graphics/particle_emitter.cpp
- src/graphics/particle_emitter.hpp
- src/graphics/particle_kind.cpp
- src/graphics/particle_kind.hpp
- src/karts/kart_gfx.cpp
- src/karts/kart_gfx.hpp

</details>



This page documents the Material system and Particle effects in SuperTuxKart. These systems are responsible for visual properties of surfaces and special effects like smoke, fire, and skid marks. For information about the overall rendering pipeline, see [Rendering Pipeline](#2.1.1).

## Overview

The Material and Particle systems handle two key aspects of SuperTuxKart's graphics:

1. **Material System**: Manages texture properties, shader selection, collision behavior, and gameplay effects associated with surfaces.
2. **Particle System**: Creates and controls visual effects like smoke, fire, nitro flames, and skid marks.

### System Architecture

```mermaid
graph TD
    subgraph "Material System"
        Material["Material"]
        MaterialManager["MaterialManager"]
        Material -- "managed by" --> MaterialManager
    end

    subgraph "Particle System"
        ParticleKind["ParticleKind"]
        ParticleEmitter["ParticleEmitter"]
        ParticleKind -- "used by" --> ParticleEmitter
    end

    subgraph "Integration"
        KartGFX["KartGFX"]
        Material -- "defines effects" --> ParticleKind
        KartGFX -- "creates/manages" --> ParticleEmitter
    end

    MaterialManager -- "provides" --> Material
    Material -- "references" --> ParticleKind
```

Sources: [src/graphics/material.hpp:20-401](), [src/graphics/material_manager.hpp:20-96](), [src/graphics/particle_kind.hpp:19-157](), [src/graphics/particle_emitter.hpp:19-109](), [src/karts/kart_gfx.hpp:19-126]()

## Material System

The Material system defines visual and physical properties of surfaces in the game, from road textures to special effect areas like zippers.

### Material Class

The `Material` class represents a single material with various properties. Each material can define:

- Visual properties (texture, shader type, transparency)
- Physical properties (tire adhesion, collision behavior)
- Special effects (zipper boosts, particle emissions)
- Sound effects when driving on the material

```mermaid
classDiagram
    class Material {
        -m_texture: ITexture*
        -m_texname: string
        -m_full_path: string
        -m_shader_name: string
        -m_collision_reaction: CollisionReaction
        -m_particles_effects[]: ParticleKind*
        +getTexture(): ITexture*
        +setMaterialProperties(): void
        +isDriveReset(): bool
        +isZipper(): bool
        +getCollisionReaction(): CollisionReaction
    }
    
    class CollisionReaction {
        <<enumeration>>
        NORMAL
        RESCUE
        PUSH_BACK
        PUSH_SOCCER_BALL
    }
    
    Material --> CollisionReaction
```

Sources: [src/graphics/material.hpp:47-397](), [src/graphics/material.cpp:60-1014]()

Materials are typically defined in XML files and loaded during game initialization. Key properties include:

- **Shader selection**: Different shaders for different visual effects (`solid`, `alphablend`, `additive`, etc.)
- **Collision behavior**: How karts interact with the material (normal, rescue, push back)
- **Zipper properties**: Speed boost parameters when driving over zipper materials
- **Surface properties**: Whether the material has high tire adhesion, affects gravity, or resets the kart

Example material properties that affect gameplay:

| Property | Description | Gameplay Effect |
|----------|-------------|----------------|
| `high-adhesion` | Provides better grip | Better handling on surface |
| `zipper` | Speed boost area | Temporary speed increase |
| `drive-reset` | Reset trigger | Kart is rescued when driving on it |
| `falling-effect` | Indicates a fall zone | Camera shows falling animation |
| `collision-reaction` | How collision is handled | Different responses (rescue, push) |

Sources: [src/graphics/material.cpp:111-163]()

### MaterialManager

The `MaterialManager` class manages a collection of materials, providing methods to load, find, and access them:

```mermaid
classDiagram
    class MaterialManager {
        -m_materials: vector~Material*~
        -m_shared_material_index: int
        -m_default_sp_materials: map~string, Material*~
        +loadMaterial(): void
        +getMaterial(string): Material*
        +getMaterialFor(ITexture*): Material*
        +addSharedMaterial(string): void
        +pushTempMaterial(string): bool
        +popTempMaterial(): void
    }
    
    MaterialManager o-- Material
```

Sources: [src/graphics/material_manager.hpp:44-91](), [src/graphics/material_manager.cpp:43-454]()

Materials are loaded in several ways:

1. **Shared materials**: Loaded from `materials.xml` at startup and maintained throughout the game
2. **Track-specific materials**: Loaded when a track is loaded and unloaded when the track ends
3. **Dynamic materials**: Created on-demand for special effects

The shared materials are permanent, while track-specific materials are temporary and removed when no longer needed.

Sources: [src/graphics/material_manager.cpp:259-346]()

## Particle System

The Particle system creates visual effects like smoke, fire, and nitro flames. It consists of particle definitions and emitters.

### ParticleKind

The `ParticleKind` class defines a type of particle with properties like size, color, lifetime, and behavior:

```mermaid
classDiagram
    class ParticleKind {
        -m_max_size: float
        -m_min_size: float
        -m_angle_spread: int
        -m_shape: EmitterShape
        -m_min_rate: int
        -m_max_rate: int
        -m_lifetime_min: int
        -m_lifetime_max: int
        -m_min_start_color: SColor
        -m_max_start_color: SColor
        -m_material_file: string
        +getShape(): EmitterShape
        +getMaterial(): Material*
        +getMinRate(): int
        +getMaxRate(): int
    }
    
    class EmitterShape {
        <<enumeration>>
        EMITTER_POINT
        EMITTER_SPHERE
        EMITTER_BOX
    }
    
    ParticleKind --> EmitterShape
    ParticleKind --> "1" Material
```

Sources: [src/graphics/particle_kind.hpp:30-153](), [src/graphics/particle_kind.cpp:30-249]()

Particle kinds are defined in XML files with parameters controlling:

- **Appearance**: Size, color, material/texture
- **Behavior**: Lifetime, velocity, scale changes
- **Emission**: Shape (point, box, sphere), rate, angle spread

Example particle properties:

| Property | Description |
|----------|-------------|
| `size min/max` | Minimum and maximum particle size |
| `lifetime min/max` | How long particles exist (in milliseconds) |
| `rate min/max` | Emission rate (particles per second) |
| `velocity x/y/z` | Movement direction and speed |
| `color min/max` | Start and end colors for color transitions |

Sources: [src/graphics/particle_kind.cpp:144-194]()

### ParticleEmitter

The `ParticleEmitter` class creates and manages particle effects, controlling their position, rate, and behavior:

```mermaid
classDiagram
    class ParticleEmitter {
        -m_node: STKParticle*
        -m_position: Vec3
        -m_emitter: IParticleEmitter*
        -m_particle_type: ParticleKind*
        -m_min_rate: float
        -m_max_rate: float
        +setCreationRateAbsolute(float): void
        +setCreationRateRelative(float): void
        +setPosition(Vec3): void
        +setParticleType(ParticleKind*): void
        +update(float): void
    }
    
    ParticleEmitter o-- ParticleKind
```

Sources: [src/graphics/particle_emitter.hpp:43-104](), [src/graphics/particle_emitter.cpp:39-354]()

Particle emitters are responsible for:

- Creating particles according to the ParticleKind definition
- Controlling the emission rate
- Positioning and orienting the particle system
- Updating particles over time

The emitter can dynamically adjust properties like:

- **Creation rate**: How many particles are emitted per second
- **Position**: Where particles are emitted
- **Emitter box size**: Area from which particles are emitted

Sources: [src/graphics/particle_emitter.cpp:166-288]()

## Integration with Kart Effects

The `KartGFX` class demonstrates how materials and particles integrate to create vehicle effects like nitro flames, skid marks, and terrain interactions.

```mermaid
classDiagram
    class KartGFX {
        -m_all_emitters: vector~ParticleEmitter*~
        -m_kart: AbstractKart*
        -m_skid_kind0: ParticleKind*
        -m_skid_kind1: ParticleKind*
        -m_skid_kind2: ParticleKind*
        -m_nitro_light: ISceneNode*
        -m_skidding_light_1: ISceneNode*
        -m_skidding_light_2: ISceneNode*
        +setSkidLevel(unsigned int): void
        +updateTerrain(ParticleKind*): void
        +updateNitroGraphics(float): void
        +setCreationRateRelative(KartGFXType, float): void
    }
    
    KartGFX o-- "many" ParticleEmitter
    KartGFX --> "1" AbstractKart
    KartGFX --> "3" ParticleKind
    
    class KartGFXType {
        <<enumeration>>
        KGFX_NITRO1
        KGFX_NITRO2
        KGFX_ZIPPER
        KGFX_TERRAIN
        KGFX_SKIDL
        KGFX_SKIDR
        KGFX_EXHAUST1
        KGFX_EXHAUST2
    }
    
    KartGFX --> KartGFXType
```

Sources: [src/karts/kart_gfx.hpp:42-126](), [src/karts/kart_gfx.cpp:41-624]()

KartGFX manages multiple particle emitters for different effects:

1. **Nitro effects**: Flames and smoke when using nitro powerup
2. **Skidding effects**: Smoke and sparks when drifting (with different levels)
3. **Terrain effects**: Dust or splashes based on the material being driven on
4. **Zipper effects**: Fire effect when using a zipper boost pad

Each effect is controlled by:
- Adjusting emission rates based on speed, nitro level, or skid level
- Positioning effects relative to the kart
- Selecting appropriate particle types based on conditions

Sources: [src/karts/kart_gfx.cpp:111-121](), [src/karts/kart_gfx.cpp:459-509]()

## Material-Driven Particle Effects

Materials can trigger particle effects in two main ways:

1. **Terrain effects**: When a kart drives on a material, it can generate particles (like dust or water)
2. **Collision effects**: When a kart collides with a material, it can trigger specific particles

The material defines which particle effect to use:

```mermaid
sequenceDiagram
    participant Material
    participant ParticleKind
    participant KartGFX
    participant ParticleEmitter
    
    Material->>ParticleKind: References via m_particles_effects
    KartGFX->>Material: Gets terrain material
    Material-->>KartGFX: Returns associated ParticleKind
    KartGFX->>ParticleEmitter: Updates with ParticleKind
    ParticleEmitter->>ParticleEmitter: Sets emitter properties
```

Sources: [src/graphics/material.cpp:698-764](), [src/karts/kart_gfx.cpp:395-435]()

Material XML files can define particle effects using elements like:

- `<particles>` with a `condition` attribute (skid, drive)
- `<collision-particles>` for effects when colliding with the material

The MaterialManager loads these definitions and associates the correct ParticleKind with each Material.

Sources: [src/graphics/material.cpp:366-393]()

## XML Configuration

Both materials and particles are defined in XML files:

### Material XML Structure

Materials are defined in `materials.xml` with syntax like:

```xml
<material name="zipper.png">
  <zipper duration="3.5" max-speed-increase="15.0" fade-out-time="3.0"/>
  <particles condition="drive">
    <spreading angle="25"/>
    <velocity x="0.0" y="0.003" z="0.015"/>
  </particles>
</material>
```

Key material attributes include shader properties, collision behavior, and special effects like zippers.

Sources: [src/graphics/material.cpp:61-396]()

### Particle XML Structure

Particles are defined in files like `nitro.xml` with syntax like:

```xml
<particles emitter="box">
  <spreading angle="15"/>
  <velocity x="0.0" y="0.001" z="0.003"/>
  <material file="nitroflame.png"/>
  <rate min="800" max="800"/>
  <lifetime min="100" max="100"/>
  <size min="0.35" max="0.45"/>
  <color min="255 255 255 255" max="255 255 255 255"/>
</particles>
```

These files define how particles look and behave, with the material system providing the textures.

Sources: [src/graphics/particle_kind.cpp:30-224]()

## Performance Considerations

Both material and particle systems have performance implications:

1. **Material complexity**: Shader choice affects rendering performance
2. **Particle count**: Emission rates and lifetimes affect the number of particles
3. **User settings**: Particle effects can be disabled or reduced in settings

The system provides ways to adjust performance:

- Dynamic creation rate based on player settings
- Skipping certain effects for AI karts
- Disabling effects when not needed

Sources: [src/graphics/particle_emitter.cpp:171-179](), [src/karts/kart_gfx.cpp:456-493]()

---

# Page: Game Initialization and Configuration

# Game Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/config/user_config.cpp
- src/config/user_config.hpp
- src/io/xml_node.cpp
- src/io/xml_node.hpp
- src/main.cpp
- src/main_loop.cpp
- src/main_loop.hpp

</details>



This document explains the game initialization process, configuration management, and the main loop structure in SuperTuxKart. It covers how the game starts up, loads user settings, processes command-line options, and manages the core game loop.

## Overview of Initialization Flow

The initialization process in SuperTuxKart follows a specific sequence to properly set up the game environment before the main loop begins.

```mermaid
flowchart TD
    A["main() Entry Point"] --> B["Parse Command Line Arguments"]
    B --> C["Initialize FileManager"]
    C --> D["Load User Configuration"]
    D --> E["Initialize Graphics System"]
    E --> F["Initialize Audio System"]
    F --> G["Initialize Input System"]
    G --> H["Load Game Assets"]
    H --> I["Setup Race (if direct start requested)"]
    I --> J["Create and Run Main Loop"]
```

Sources: [src/main.cpp:401-764](), [src/main.cpp:100-105]()

## Configuration Management

SuperTuxKart uses an XML-based configuration system to manage user preferences and game settings. The configuration is stored in a file named `config.xml` in the user's configuration directory.

### Configuration Classes Hierarchy

```mermaid
classDiagram
    UserConfigParam <|-- IntUserConfigParam
    UserConfigParam <|-- FloatUserConfigParam
    UserConfigParam <|-- BoolUserConfigParam
    UserConfigParam <|-- StringUserConfigParam
    UserConfigParam <|-- TimeUserConfigParam
    UserConfigParam <|-- GroupUserConfigParam
    UserConfigParam <|-- MapUserConfigParam
    
    class UserConfigParam {
        <<abstract>>
        #string m_param_name
        #string m_comment
        +write()
        +findYourDataInAChildOf()
        +findYourDataInAnAttributeOf()
        +toString()
    }
    
    class IntUserConfigParam {
        -int m_value
        -int m_default_value
        +operator int()
    }
    
    class FloatUserConfigParam {
        -float m_value
        -float m_default_value
        +operator float()
    }
    
    class BoolUserConfigParam {
        -bool m_value
        -bool m_default_value
        +operator bool()
    }
    
    class StringUserConfigParam {
        -string m_value
        -string m_default_value
        +operator string()
    }
    
    class GroupUserConfigParam {
        -vector~UserConfigParam*~ m_attributes
        -vector~GroupUserConfigParam*~ m_children
        +addChild()
    }
    
    class UserConfig {
        -string m_filename
        +loadConfig()
        +saveConfig()
    }
    
    UserConfig "1" --> "*" UserConfigParam : manages
```

Sources: [src/config/user_config.hpp:67-359](), [src/config/user_config.cpp:650-667]()

### Configuration Parameters

Configuration parameters are organized into logical groups and defined in the `UserConfigParams` namespace. Each parameter has a specific type (integer, float, boolean, string, etc.), a default value, and an optional comment explaining its purpose.

Example parameter groups include:
- Audio settings (sound effects, music volume)
- Video settings (resolution, fullscreen, graphics effects)
- Input settings (keyboard, gamepad configurations)
- Race setup (default number of karts, laps, etc.)

Parameters are defined using macros that create instances of the appropriate parameter classes:

```
PARAM_PREFIX BoolUserConfigParam m_sfx
    PARAM_DEFAULT(BoolUserConfigParam(true, "sfx_on", &m_audio_group,
    "Whether sound effects are enabled or not (true or false)"));
```

Sources: [src/config/user_config.hpp:403-512](), [src/config/user_config.cpp:71-642]()

### Loading and Saving Configuration

The `UserConfig` class handles loading and saving the configuration file:

```mermaid
sequenceDiagram
    participant main as main()
    participant user_config as UserConfig
    participant file_manager as FileManager
    participant xml as XMLNode
    
    main->>user_config: loadConfig()
    user_config->>file_manager: getUserConfigFile("config.xml")
    file_manager-->>user_config: Returns file path
    user_config->>file_manager: createXMLTree(filepath)
    file_manager-->>user_config: Returns XMLNode tree
    
    alt File exists and is valid
        user_config->>xml: Check version
        loop For each parameter
            user_config->>xml: findYourDataInAChildOf()
        end
        user_config-->>main: Return true
    else File doesn't exist or is invalid
        user_config->>user_config: saveConfig() to create new file
        user_config-->>main: Return false
    end
```

When loading the configuration:
1. The file is read and parsed into an XML tree
2. The version of the config file is checked for compatibility
3. Each parameter looks for its data in the XML tree
4. If the file doesn't exist or is invalid, a new one with default values is created

When saving the configuration:
1. Each parameter writes its data to a string stream
2. The string stream is written to the configuration file

Sources: [src/config/user_config.cpp:668-759](), [src/io/xml_node.cpp:28-168]()

## Command Line Processing

SuperTuxKart supports numerous command-line options to customize the game startup. These options are processed in the `main()` function before initializing the game.

The command line handling is split into several phases:
1. Basic output modifiers (help, version, log level)
2. Preliminary options (that need to be processed before full initialization)
3. Full command-line processing (after systems are initialized)

Key command-line options include:
- `-N, --no-start-screen`: Skip the menu and start a race immediately
- `-R, --race-now`: Skip the menu and the ready-set-go phase
- `-t, --track=NAME`: Specify which track to race on
- `-k, --numkarts=NUM`: Set the number of karts
- `-f, --fullscreen`: Start in fullscreen mode
- `-w, --windowed`: Start in windowed mode
- `-s, --screensize=WxH`: Set the display size

The full list of options can be displayed using the `--help` option.

Sources: [src/main.cpp:573-742](), [src/main.cpp:789-834](), [src/main.cpp:836-877]()

## Special Startup Modes

SuperTuxKart supports special startup modes triggered by command-line options:

### Direct Race Start

When using the `-N` or `-R` options, the game bypasses the menus and immediately starts a race:

```mermaid
flowchart TD
    A["setupRaceStart()"] --> B["Enforce Current Player"]
    B --> C["Assign Input Device"]
    C --> D["Create Active Player"]
    D --> E["Set Player Kart"]
    E --> F["Set Device Assignment Mode"]
```

This is implemented in the `setupRaceStart()` function, which:
1. Enforces a current player (skipping the login screen)
2. Assigns an input device based on command-line preferences
3. Creates an active player and associates it with the device
4. Sets up the race manager with the selected kart
5. Configures input assignment mode

Sources: [src/main.cpp:507-568]()

## Main Loop Structure

The `MainLoop` class drives the game by continuously updating all game systems and rendering frames. It maintains consistent timing and handles the update sequence.

```mermaid
flowchart TD
    A["MainLoop::run()"] --> B["Calculate Delta Time\n(getLimitedDt())"]
    B --> C["Calculate Simulation Steps"]
    C --> D["Update Race State\n(if race is active)"]
    D --> E["Update Graphics"]
    E --> F["Update Input"]
    F --> G["Update GUI"]
    G --> H["Render Frame"]
    H --> I["Next Frame"]
    I --> A
```

Sources: [src/main_loop.cpp:400-767](), [src/main_loop.hpp:30-91]()

### Time Management

The main loop carefully manages time to ensure consistent gameplay regardless of hardware performance:

1. The `getLimitedDt()` method calculates the time elapsed since the last frame
2. It enforces a maximum frame rate by sleeping if necessary
3. It limits the maximum time step to prevent physics instability on slow hardware
4. For network games, it ensures time synchronization between clients and server

The physics simulation runs in fixed time steps, with the main loop accumulating delta time and running as many steps as needed.

```mermaid
sequenceDiagram
    participant ML as MainLoop
    participant W as World
    participant P as Physics
    
    ML->>ML: getLimitedDt()
    ML->>ML: Calculate needed simulation ticks
    
    loop For each simulation tick
        ML->>W: updateRace(1)
        W->>W: updateWorld(1)
        W->>P: update()
        W->>W: updateTime(1)
    end
    
    ML->>ML: Update graphics, input, GUI
    ML->>ML: Render frame
```

Sources: [src/main_loop.cpp:196-312](), [src/main_loop.cpp:314-329]()

### Race Update Sequence

When a race is active, the main loop updates the race state through several subsystems:

1. The race event manager is updated (for online races)
2. The world is updated:
   - History manager for replays
   - World status (race phases, clock)
   - Physics simulation
   - Karts and their controllers
   - Cameras
   - Projectiles
   - Rewind manager

After the race update, the main loop updates graphics, input, GUI, audio, and other non-race systems.

Sources: [src/main_loop.cpp:314-329](), [src/main_loop.cpp:564-676]()

## Configuration File Format

The configuration is stored in XML format. Here's a simplified example of the structure:

```xml
<?xml version="1.0"?>
<stkconfig version="8">
    <!-- Audio Settings -->
    <Audio
        sfx_on="true"
        music_on="true"
        sfx_volume="0.2678"
        music_volume="0.2678"
    >
    </Audio>
    
    <!-- Video Settings -->
    <Video
        width="1024"
        height="768"
        fullscreen="false"
    >
    </Video>
    
    <!-- Race Setup Settings -->
    <RaceSetup
        numkarts="4"
        numlaps="4"
        difficulty="0"
    >
    </RaceSetup>
</stkconfig>
```

The XML structure mirrors the organization of parameter groups in the code, making it easy to map between the configuration file and the code.

Sources: [src/config/user_config.cpp:730-741](), [src/config/user_config.cpp:100-126]()

## Initialization and Configuration Sequence

The complete initialization sequence combines command-line processing, configuration loading, and system initialization:

```mermaid
sequenceDiagram
    participant main as main()
    participant cmd as CommandLine
    participant file_mgr as FileManager
    participant user_cfg as UserConfig
    participant irr_driver as IrrDriver
    participant systems as Game Systems
    participant main_loop as MainLoop
    
    main->>cmd: Process command line args
    main->>+file_mgr: Initialize
    file_mgr-->>-main: Ready
    
    main->>+user_cfg: Load configuration
    user_cfg-->>-main: Configuration loaded
    
    main->>+irr_driver: Initialize graphics
    irr_driver-->>-main: Graphics ready
    
    main->>+systems: Initialize other systems
        Note over systems: Audio, Input, Tracks, Karts, etc.
    systems-->>-main: Systems ready
    
    alt Direct race requested
        main->>main: setupRaceStart()
    end
    
    main->>+main_loop: Create and run
    main_loop->>main_loop: run()
    main_loop-->>-main: Game ended
```

Sources: [src/main.cpp:401-764]()

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/input/device_manager.cpp
- src/input/device_manager.hpp
- src/input/input.hpp
- src/input/input_device.cpp
- src/input/input_device.hpp
- src/input/input_manager.cpp
- src/input/input_manager.hpp

</details>



The Input System in SuperTuxKart (STK) handles all player interactions with the game by processing inputs from various devices (keyboards, gamepads, and touch screens) and mapping them to game actions. This system manages device configurations, input bindings, and player assignments, allowing players to interact with menus and control karts during gameplay.

## Overview

The Input System serves as the interface between physical input devices and the game's logic. It detects input events, maps them to meaningful game actions, and routes these actions to the appropriate game components based on the current game state.

```mermaid
flowchart TD
    subgraph "Physical Devices"
        Keyboard["Keyboard"]
        Gamepad["Gamepad"]
        Touchscreen["Touchscreen"]
    end

    subgraph "Input System"
        InputManager["InputManager"]
        DeviceManager["DeviceManager"]
        Devices["Input Devices"]
        Config["Device Configurations"]
    end

    subgraph "Game Systems"
        Menu["Menu System"]
        KartControl["Kart Controller"]
        GUI["GUI System"]
    end

    Keyboard --> InputManager
    Gamepad --> InputManager
    Touchscreen --> InputManager
    
    InputManager --> DeviceManager
    DeviceManager --- Devices
    DeviceManager --- Config
    
    InputManager --> Menu
    InputManager --> KartControl
    InputManager --> GUI
```

Sources: [src/input/input_manager.hpp:40-134](), [src/input/device_manager.hpp:39-194]()

## Architecture and Components

The Input System consists of several key components organized in a hierarchical structure.

```mermaid
classDiagram
    InputManager --> DeviceManager
    DeviceManager --> "0..*" InputDevice
    InputDevice <|-- KeyboardDevice
    InputDevice <|-- GamePadDevice
    InputDevice <|-- MultitouchDevice
    DeviceManager --> "0..*" DeviceConfig
    DeviceConfig <|-- KeyboardConfig
    DeviceConfig <|-- GamepadConfig
    
    class InputManager {
        +m_device_manager
        +input(SEvent)
        +dispatchInput()
        +handleStaticAction()
    }
    
    class DeviceManager {
        +m_keyboards
        +m_gamepads
        +m_keyboard_configs
        +m_gamepad_configs
        +m_assign_mode
        +translateInput()
        +mapKeyboardInput()
        +mapGamepadInput()
    }
    
    class InputDevice {
        +m_type
        +m_player
        +m_configuration
        +processAndMapInput()
    }
```

### Key Components

1. **InputManager**: The central controller that receives raw input events, manages input modes, and routes processed inputs to the appropriate game components.

2. **DeviceManager**: Maintains all available input devices and their configurations, translates raw inputs to player actions, and manages player-to-device assignments.

3. **InputDevice**: The abstract base class for all input devices, defining the interface for processing and mapping inputs.

4. **Device Classes**:
   - **KeyboardDevice**: Processes keyboard input events
   - **GamePadDevice**: Handles gamepad/joystick input 
   - **MultitouchDevice**: Manages touch screen input

5. **Configuration Classes**:
   - **DeviceConfig**: Base configuration class
   - **KeyboardConfig**: Stores keyboard-specific bindings
   - **GamepadConfig**: Manages gamepad-specific settings and bindings

Sources: [src/input/input_manager.hpp:44-134](), [src/input/device_manager.hpp:62-194](), [src/input/input_device.hpp:35-118]()

## Input Processing Flow

The input system processes inputs through a multi-stage pipeline:

```mermaid
sequenceDiagram
    participant Game as Game Engine
    participant InputMgr as InputManager
    participant DeviceMgr as DeviceManager
    participant Device as Input Device
    participant Handler as Action Handler
    
    Game->>InputMgr: Raw input event (SEvent)
    InputMgr->>InputMgr: Determine input type
    
    alt Keyboard Input
        InputMgr->>DeviceMgr: mapKeyboardInput(button_id, ...)
        DeviceMgr->>Device: processAndMapInput(IT_KEYBOARD, ...)
    else Gamepad Input
        InputMgr->>DeviceMgr: mapGamepadInput(type, device_id, ...)
        DeviceMgr->>Device: processAndMapInput(type, ...)
    end
    
    Device->>Device: Look up binding
    Device-->>DeviceMgr: PlayerAction
    DeviceMgr-->>InputMgr: PlayerAction, Player
    
    alt In-Game State
        InputMgr->>Handler: controller->action(action, value)
    else Menu State
        InputMgr->>Handler: processGUIAction(action, ...)
    end
```

### Input Types and Actions

The system defines several input types and player actions:

| Input Type | Description |
|------------|-------------|
| `IT_KEYBOARD` | Keyboard button press/release |
| `IT_STICKMOTION` | Gamepad axis movement |
| `IT_STICKBUTTON` | Gamepad button press/release |
| `IT_MOUSEMOTION` | Mouse movement |
| `IT_MOUSEBUTTON` | Mouse button press/release |

| Player Action | Description | Mode |
|---------------|-------------|------|
| `PA_STEER_LEFT`, `PA_STEER_RIGHT` | Steering control | Game |
| `PA_ACCEL`, `PA_BRAKE` | Speed control | Game |
| `PA_NITRO`, `PA_DRIFT` | Special moves | Game |
| `PA_FIRE`, `PA_RESCUE` | Item usage and rescue | Game |
| `PA_MENU_UP`, `PA_MENU_DOWN`, etc. | Menu navigation | Menu |

Sources: [src/input/input_manager.cpp:95-921](), [src/input/input.hpp:34-166](), [src/input/device_manager.cpp:268-444]()

## Device Management

The DeviceManager handles device discovery, configuration, and assignment. It maintains collections of all available device configurations and active devices.

### Device Configuration and Loading

Device configurations are stored in an XML file (`input.xml`) and loaded at startup. Each configuration contains mappings from device inputs to game actions.

```mermaid
flowchart TD
    Start["Game Start"] --> LoadConfig["Load input.xml"]
    LoadConfig --> ParseConfig["Parse configurations"]
    ParseConfig --> CreateDevices["Create device objects"]
    
    subgraph "Device Creation"
        CreateDevices --> CreateKbd["Create keyboard devices"]
        CreateDevices --> CreateGP["Create gamepad devices"]
        CreateDevices --> CreateMT["Create multitouch device\n(if supported)"]
    end
    
    CreateKbd --> Ready["Input System Ready"]
    CreateGP --> Ready
    CreateMT --> Ready
```

### Device Auto-Detection

The system automatically detects connected gamepad devices and can create configurations for new devices:

1. SDL joystick events trigger device detection
2. Connected gamepads are identified by ID and name
3. Existing configurations are matched by device name
4. New configurations are created for previously unknown devices

Sources: [src/input/device_manager.cpp:60-104](), [src/input/device_manager.cpp:468-545](), [src/input/input_manager.cpp:136-165]()

## Player Assignment Modes

The input system operates in different assignment modes depending on the game state:

```mermaid
stateDiagram-v2
    [*] --> NO_ASSIGN
    
    NO_ASSIGN --> DETECT_NEW: Enter kart selection
    DETECT_NEW --> ASSIGN: Players joined
    ASSIGN --> NO_ASSIGN: Return to main menu
    
    state NO_ASSIGN {
        description: All devices control UI
        Used in early menus
    }
    
    state DETECT_NEW {
        description: New players can join
        Used in kart selection
    }
    
    state ASSIGN {
        description: Devices assigned to players
        Used in-game and late menus
    }
```

### Assignment Modes

1. **NO_ASSIGN Mode**: Used in the main menu before player setup. All devices can control the UI, no specific device-to-player assignments.

2. **DETECT_NEW Mode**: Used during player joining (kart selection screen). The system detects when new devices are activated and allows new players to join.

3. **ASSIGN Mode**: Used during gameplay and after player setup. Each device is assigned to a specific player, and inputs are routed accordingly.

### Master Player Setting

In menus, the system supports a "master player only" setting where only the game master (typically the first player) can navigate menus:

```cpp
void InputManager::setMasterPlayerOnly(bool enabled)
{
    m_master_player_only = enabled;
}

bool InputManager::masterPlayerOnly() const
{
    return m_device_manager->getAssignMode() == ASSIGN && m_master_player_only;
}
```

Sources: [src/input/device_manager.hpp:40-45](), [src/input/device_manager.cpp:125-150](), [src/input/input_manager.cpp:924-940]()

## Input Sensing

The input system includes a special mode for input configuration, where it detects and captures user inputs for binding to actions:

```mermaid
flowchart TD
    Start["Start Input Sensing"] --> SetMode["Set INPUT_SENSE_MODE"]
    SetMode --> Wait["Wait for Input"]
    Wait --> Detect["Detect Input Event"]
    Detect --> Validate["Validate Input Type"]
    
    Validate -->|Valid| Store["Store Input Data"]
    Validate -->|Invalid| Wait
    
    Store --> Notify["Notify Options Screen"]
    Notify --> End["End Input Sensing"]
```

During input sensing:

1. The system enters a special input sensing mode (`INPUT_SENSE_KEYBOARD` or `INPUT_SENSE_GAMEPAD`)
2. Regular input processing is suspended
3. The next detected input is captured and passed to the options screen
4. The options screen binds this input to the selected action

Sources: [src/input/input_manager.cpp:419-566]()

## Supported Platforms and Special Handling

The input system includes special handling for different platforms:

1. **Mobile Devices**: Multitouch support for touchscreen controls
2. **Nintendo Switch**: Special configuration for Joy-Con controllers
3. **Cross-Platform Support**: SDL is used for gamepad handling across platforms

The system detects and adapts to available hardware capabilities, loading appropriate device configurations as needed.

Sources: [src/input/input_manager.cpp:94-133](), [src/input/device_manager.cpp:94-99]()

## Integration with Game Systems

The input system interacts with several other game systems:

1. **Controller System**: Processed inputs are forwarded to kart controllers during gameplay
2. **GUI System**: Menu navigation inputs are sent to the GUI event handler
3. **Configuration System**: Device settings are saved to and loaded from the user configuration

This integration ensures that player inputs are properly routed to the appropriate game systems based on the current game state.

Sources: [src/input/input_manager.cpp:774-920]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/cacert.pem
- data/gui/dialogs/addons_loading.stkgui
- data/gui/dialogs/confirm_resolution_dialog.stkgui
- src/io/file_manager.cpp
- src/io/file_manager.hpp
- src/online/http_request.cpp
- src/online/http_request.hpp
- src/online/request_manager.cpp
- src/online/request_manager.hpp
- src/online/xml_request.cpp
- src/online/xml_request.hpp
- src/states_screens/dialogs/addons_pack.cpp
- src/states_screens/dialogs/addons_pack.hpp
- src/states_screens/dialogs/download_assets.cpp
- src/states_screens/dialogs/download_assets.hpp
- src/utils/string_utils.cpp
- src/utils/string_utils.hpp
- src/utils/translation.cpp
- src/utils/translation.hpp

</details>



The SuperTuxKart file management system handles all asset loading, path resolution, file system operations, translation support, and online communication. It provides a robust platform-independent API for accessing game data files across different operating systems and directory structures. This page explains how the file management system works, where files are stored, and how assets are loaded from those locations.

For information about resource types and how they're used by the graphics system, see [Graphics System](#2.1).

## Core Components

The file management system is centered around the `FileManager` class, which serves as the primary interface for accessing files within the game.

```mermaid
classDiagram
    class FileManager {
        -IFileSystem* m_file_system
        -vector~string~ m_root_dirs
        -vector~string~ m_subdir_name
        -vector~TextureSearchPath~ m_texture_search_path
        -vector~string~ m_model_search_path
        -vector~string~ m_music_search_path
        +getAsset(AssetType, string) string
        +fileExists(string) bool
        +checkAndCreateDirectory(string) bool
        +pushTextureSearchPath(string, string)
        +popTextureSearchPath()
        +pushModelSearchPath(string)
        +popModelSearchPath()
        +pushMusicSearchPath(string)
        +popMusicSearchPath()
    }
    
    class AssetType {
        <<enumeration>>
        CHALLENGE
        GFX
        GRANDPRIX
        GUI_ICON
        GUI_SCREEN
        GUI_DIALOG
        REPLAY
        SHADER
        SKIN
        TTF
        TRANSLATION
        LIBRARY
        MODEL
        MUSIC
        SFX
        TEXTURE
        SCRIPT
    }
    
    class TextureSearchPath {
        +string m_texture_search_path
        +string m_container_id
    }
    
    FileManager -- AssetType
    FileManager *-- TextureSearchPath
```

Sources: [src/io/file_manager.hpp:58-250](), [src/io/file_manager.cpp:139-216]()

### Global Instance

The `FileManager` is instantiated as a global singleton named `file_manager`, accessible throughout the codebase. It interfaces with the Irrlicht engine's file system through its `m_file_system` member.

### Asset Types

The `AssetType` enum defines different types of assets managed by the system. Each asset type corresponds to a specific subdirectory where those files are stored:

| Asset Type | Directory | Description |
|------------|-----------|-------------|
| CHALLENGE | challenges/ | Challenge mode files |
| GFX | gfx/ | Graphics and images |
| GRANDPRIX | grandprix/ | Grand Prix definitions |
| GUI_ICON | gui/icons/ | GUI icon images |
| GUI_SCREEN | gui/screens/ | GUI screen layouts |
| GUI_DIALOG | gui/dialogs/ | GUI dialog layouts |
| LIBRARY | library/ | Internal library files |
| MODEL | models/ | 3D model files |
| MUSIC | music/ | Music tracks |
| REPLAY | replay/ | Race replay files |
| SCRIPT | tracks/ | Track scripts |
| SFX | sfx/ | Sound effects |
| SKIN | skins/ | UI skin files |
| SHADER | shaders/ | Shader programs |
| TEXTURE | textures/ | Texture images |
| TTF | ttf/ | TrueType fonts |
| TRANSLATION | po/ | Translation files |

Sources: [src/io/file_manager.hpp:63-68](), [src/io/file_manager.cpp:277-298]()

## Directory Structure

The file management system manages several key directories:

```mermaid
graph TD
    subgraph "STK File System"
        Root["Root Directories"]
        User["User Directory"]
        
        subgraph "Root Assets"
            RootAssets["STK Assets"]
            RootTextures["textures/"]
            RootModels["models/"]
            RootMusic["music/"]
            RootTracks["tracks/"]
            RootKarts["karts/"]
            RootPo["po/"]
        end
        
        subgraph "User Directories"
            ConfigDir["Config Directory"]
            AddonsDir["Addons Directory"]
            ScreenshotDir["Screenshot Directory"]
            ReplayDir["Replay Directory"]
            CachedTexturesDir["Cached Textures Directory"]
            GPDir["User-defined Grand Prix"]
            
            AddonsKarts["karts/"]
            AddonsTracks["tracks/"]
        end
        
        Root --> RootAssets
        RootAssets --> RootTextures
        RootAssets --> RootModels
        RootAssets --> RootMusic
        RootAssets --> RootTracks
        RootAssets --> RootKarts
        RootAssets --> RootPo
        
        User --> ConfigDir
        ConfigDir --> AddonsDir
        ConfigDir --> ScreenshotDir
        ConfigDir --> ReplayDir
        ConfigDir --> CachedTexturesDir
        ConfigDir --> GPDir
        
        AddonsDir --> AddonsKarts
        AddonsDir --> AddonsTracks
    end
```

Sources: [src/io/file_manager.cpp:914-965](), [src/io/file_manager.hpp:126-133]()

### Root Discovery

During initialization, `FileManager` determines the root directory by checking these locations in order:

1. `SUPERTUXKART_DATADIR` environment variable
2. On macOS: Bundle resources directory if running from an app bundle
3. Current directory (`./data/`)
4. Parent directory (`../data/`)
5. Two directories up (`../../data/`)
6. Built-in fallback (`/usr/local/share/games/supertuxkart/`)

For each asset type, the system searches for corresponding subdirectories within these root directories.

Sources: [src/io/file_manager.cpp:139-216](), [src/io/file_manager.cpp:302-412]()

### User-Specific Directories

The system also manages several user-specific directories:

- **User configuration directory**: Stores user settings, typically located at:
  - Windows: `%APPDATA%\supertuxkart\`
  - macOS: `~/Library/Application Support/supertuxkart/`
  - Linux: `~/.config/supertuxkart/` or `$XDG_CONFIG_HOME/supertuxkart/`
- **Addons directory**: Stores downloaded add-ons
- **Screenshot directory**: Stores screenshots
- **Replay directory**: Stores race replay files
- **Cached textures directory**: Stores resized textures
- **GP directory**: Stores user-defined Grand Prix

Sources: [src/io/file_manager.cpp:971-1078]()

## Search Path Management

The file manager maintains separate search paths for different types of assets:

### Texture Search Paths

Texture search paths are stored in the `m_texture_search_path` vector and managed with:
- `pushTextureSearchPath(string path, string container_id)`: Adds a path
- `popTextureSearchPath()`: Removes the latest added path

### Model Search Paths

Model search paths are stored in the `m_model_search_path` vector and managed with:
- `pushModelSearchPath(string path)`: Adds a path
- `popModelSearchPath()`: Removes the latest added path

### Music Search Paths

Music search paths are stored in the `m_music_search_path` vector and managed with:
- `pushMusicSearchPath(string path)`: Adds a path
- `popMusicSearchPath()`: Removes the latest added path

When a texture, model, or music file is requested, the system searches through these paths in reverse order (newest additions first) until the file is found.

```mermaid
sequenceDiagram
    participant Game
    participant FileManager
    participant FileSystem
    
    Game->>FileManager: searchTexture("kart.png")
    loop For each path in m_texture_search_path (newest first)
        FileManager->>FileSystem: existFile(path + "kart.png")
        alt File exists
            FileSystem-->>FileManager: Return true
            FileManager-->>Game: Return full path
            break
        end
    end
    FileManager-->>Game: Return empty string if not found
```

Sources: [src/io/file_manager.cpp:634-725](), [src/io/file_manager.hpp:110-114](), [src/io/file_manager.cpp:734-771]()

## Asset Loading

The file manager provides several methods to access assets:

### Direct Asset Access

- `getAsset(AssetType type, string name)`: Returns the full path to an asset by combining the subdirectory for the asset type with the filename
- `getAssetChecked(AssetType type, string name, bool abort_on_error)`: Same as above but checks if the file exists and optionally aborts on error

### Search-Based Asset Access

- `searchTexture(string filename)`: Searches for a texture in all texture search paths
- `searchModel(string filename)`: Searches for a model in all model search paths
- `searchMusic(string filename)`: Searches for a music file in all music search paths

### XML Handling

The file manager also provides methods to handle XML files:

- `createXMLReader(string filename)`: Creates an XML reader for a file
- `createXMLTree(string filename)`: Parses an XML file into an XMLNode tree
- `createXMLTreeFromString(string content)`: Parses XML from a string into an XMLNode tree

Sources: [src/io/file_manager.cpp:774-897](), [src/io/file_manager.hpp:172-187](), [src/io/file_manager.cpp:565-618]()

## File Operations

The file manager provides utility methods for common file operations:

- `fileExists(string path)`: Checks if a file exists
- `checkAndCreateDirectory(string path)`: Creates a directory if it doesn't exist
- `checkAndCreateDirectoryP(string path)`: Creates a directory and its parent directories recursively
- `removeFile(string name)`: Deletes a file
- `removeDirectory(string name)`: Deletes a directory
- `copyFile(string source, string dest)`: Copies a file
- `moveDirectoryInto(string source, string target)`: Moves a directory into another directory

Sources: [src/io/file_manager.cpp:533-548](), [src/io/file_manager.cpp:914-965]()

## Translation Support

The file management system supports translations by working with the `Translation` class. Translation files are stored in the `po` directory.

```mermaid
sequenceDiagram
    participant Game
    participant Translation
    participant FileManager
    participant DictionaryManager
    
    Game->>Translation: constructor()
    Translation->>FileManager: getAsset(TRANSLATION, "")
    FileManager-->>Translation: Return path to translation directory
    Translation->>DictionaryManager: add_directory(translation_dir)
    
    Translation->>Translation: Get language from environment or system
    Translation->>DictionaryManager: get_dictionary(language)
    DictionaryManager-->>Translation: Return dictionary for language
    
    Game->>Translation: w_gettext("Hello")
    Translation->>DictionaryManager: translate("Hello")
    DictionaryManager-->>Translation: Return translated string
    Translation-->>Game: Return translated string
```

The `Translation` class provides several methods to translate strings:
- `w_gettext(string original, string context)`: Translates a string
- `w_ngettext(string singular, string plural, int num, string context)`: Translates a string with plural forms
- `gettext(string original, string context)`: Translates a string to UTF-8

Additionally, the system loads and manages:
- Localized language names from `localized_name.tsv`
- Localized country codes from `country_names.tsv`
- Thai language dictionary from `thaidict.txt` for proper text breaking

Sources: [src/utils/translation.cpp:115-579](), [src/utils/translation.hpp:55-96]()

## Online Communication

The file manager facilitates online communication through the `HTTPRequest` class, which is used for downloading assets, communicating with the STK server, and fetching add-ons.

```mermaid
classDiagram
    class HTTPRequest {
        -string m_url
        -string m_parameters
        -string m_string_buffer
        -string m_filename
        -CURL* m_curl_session
        -CURLcode m_curl_code
        +setURL(string)
        +addParameter(string, T)
        +getData() string
        +getProgress() float
    }
    
    class XMLRequest {
        -XMLNode* m_xml_data
        -stringw m_info
        -bool m_success
        +getXMLData() XMLNode*
        +getInfo() stringw
        +isSuccess() bool
    }
    
    class RequestManager {
        -Synchronised~queue~ m_request_queue
        -Synchronised~queue~ m_result_queue
        +addRequest(Request)
        +update(float)
    }
    
    class Request {
        <<abstract>>
        -int m_priority
        -RequestType m_type
        +isPreparing() bool
        +isBusy() bool
        +hasBeenExecuted() bool
        +isDone() bool
    }
    
    Request <|-- HTTPRequest
    HTTPRequest <|-- XMLRequest
    RequestManager --> Request
```

### HTTP Requests

The `HTTPRequest` class provides methods to:
- Set a URL with `setURL(string)`
- Add parameters with `addParameter(string name, T value)`
- Track download progress with `getProgress()`
- Access downloaded data with `getData()`
- Download to a file by specifying a filename in the constructor

### Request Manager

The `RequestManager` manages HTTP requests asynchronously:
1. Requests are added to a queue with `addRequest()`
2. A background thread processes requests in priority order
3. Results are placed in a result queue
4. The main thread processes results during the `update()` call

### Certificate Bundle

For HTTPS connections, the system uses a certificate bundle file (`cacert.pem`) to verify server certificates. This file contains root certificates from trusted certificate authorities.

Sources: [src/online/http_request.cpp:43-392](), [src/online/http_request.hpp:55-208](), [src/online/request_manager.cpp:98-289]()

## Add-ons Management

The file manager provides special support for downloading and managing add-ons:

```mermaid
sequenceDiagram
    participant UI
    participant AddonsPack
    participant AddonsPackRequest
    participant FileManager
    
    UI->>AddonsPack: install(url)
    AddonsPack->>AddonsPackRequest: constructor(url)
    AddonsPackRequest->>FileManager: getAddonsFile(basename(url))
    FileManager-->>AddonsPackRequest: Return addon file path
    AddonsPackRequest->>AddonsPackRequest: setURL(url)
    
    UI->>UI: Show progress dialog
    
    loop Until download completes
        UI->>AddonsPackRequest: getProgress()
        AddonsPackRequest-->>UI: Return download progress
        UI->>UI: Update progress bar
    end
    
    AddonsPackRequest->>AddonsPackRequest: afterOperation()
    AddonsPackRequest->>FileManager: fileExists(getFileName())
    AddonsPackRequest->>FileManager: getAddonsFile("tmp_extract")
    AddonsPackRequest->>FileManager: removeDirectory("tmp_extract")
    AddonsPackRequest->>FileManager: checkAndCreateDirectory("tmp_extract")
    AddonsPackRequest->>AddonsPackRequest: extract_zip(getFileName(), "tmp_extract")
```

The add-ons system allows downloading:
- Karts (stored in the addons/karts/ directory)
- Tracks (stored in the addons/tracks/ directory)
- Skins (stored in the addons/skins/ directory)

Add-ons are managed through the `AddonsPack` class, which handles downloading, extraction, and installation of add-on packs.

Sources: [src/states_screens/dialogs/addons_pack.cpp:50-340](), [src/states_screens/dialogs/download_assets.cpp:44-83]()

## Mobile-Specific Features

On mobile platforms, the file management system includes additional features for downloading and managing full assets:

- `m_stk_assets_download_dir`: Directory for downloading full assets package
- `ExtractMobileAssets`: Class for extracting and verifying downloaded assets
- `DownloadAssetsRequest`: Class for downloading and installing full assets

This allows mobile users to download high-quality textures and music that aren't included in the base mobile installation due to size constraints.

Sources: [src/io/file_manager.cpp:219-361](), [src/states_screens/dialogs/download_assets.cpp:44-280]()

## Platform-Specific Path Handling

The file manager handles platform-specific differences in file paths:

- Windows: Handles drive letters and backslashes
- macOS: Supports application bundles
- Linux: Uses XDG directories when available
- Android: Accesses assets through the Android asset system
- iOS: Handles app sandbox constraints

This abstraction ensures that STK can run consistently across all supported platforms while properly accessing assets and user files.

Sources: [src/io/file_manager.cpp:971-1078](), [src/io/file_manager.cpp:85-128]()

---

# Page: Game Mechanics

# Game Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp
- src/modes/follow_the_leader.cpp
- src/modes/follow_the_leader.hpp
- src/modes/linear_world.cpp
- src/modes/linear_world.hpp
- src/modes/standard_race.cpp
- src/modes/standard_race.hpp
- src/modes/three_strikes_battle.cpp
- src/modes/three_strikes_battle.hpp
- src/modes/world.cpp
- src/modes/world.hpp
- src/modes/world_with_rank.cpp
- src/modes/world_with_rank.hpp
- src/race/race_manager.cpp
- src/race/race_manager.hpp
- src/states_screens/race_result_gui.cpp
- src/states_screens/race_result_gui.hpp

</details>



## Overview

This page provides an overview of SuperTuxKart's core gameplay mechanics systems, explaining how karts move, races progress, and game elements interact. Game mechanics form the foundation of the player experience, defining how the game feels to play and behaves during different scenarios.

For more detailed information on specific subsystems, see:
- [Kart System](#3.1) for detailed kart dynamics and physics
- [Race and Game Modes](#3.2) for specific race types and rules
- [Track System](#3.3) for track design and interactions
- [Items and Power-ups](#3.4) for item collection and usage
- [AI System](#3.5) for computer-controlled opponents

## Core Systems Architecture

SuperTuxKart's game mechanics are built on several integrated systems that work together to create the racing experience.

### World System Architecture

The World class hierarchy provides the framework for all game modes, managing game state, physics, and all entities in the racing environment.

#### World Class Hierarchy

```mermaid
classDiagram
    WorldStatus <|-- World
    World <|-- WorldWithRank
    WorldWithRank <|-- LinearWorld
    LinearWorld <|-- StandardRace
    LinearWorld <|-- FollowTheLeader
    LinearWorld <|-- LapTrial
    World <|-- BattleWorld
    BattleWorld <|-- ThreeStrikesBattle
    BattleWorld <|-- FreeForAll
    BattleWorld <|-- CaptureTheFlag
    BattleWorld <|-- SoccerWorld
    
    class WorldStatus {
        +setPhase()
        +getPhase()
        +getClock()
    }
    
    class World {
        +init()
        +reset()
        +update()
        +createKart()
        +updateGraphics()
        +terminateRace()
    }
    
    class LinearWorld {
        +updateRacePosition()
        +getDistanceDownTrackForKart()
        +newLap()
    }
    
    class BattleWorld {
        +eliminateKart()
        +getKartLife()
    }
```

Sources: [src/modes/world.hpp](), [src/modes/world.cpp](), [src/modes/linear_world.hpp](), [src/modes/three_strikes_battle.hpp]()

### Race Flow and State Management

All race modes follow a common sequence of phases managed by the WorldStatus class:

```mermaid
stateDiagram-v2
    [*] --> SETUP_PHASE: "World created"
    SETUP_PHASE --> READY_PHASE: "Track loaded"
    READY_PHASE --> SET_PHASE: "Countdown starts"
    SET_PHASE --> GO_PHASE: "Start signal"
    GO_PHASE --> RACE_PHASE: "Race begins"
    RACE_PHASE --> FINISH_PHASE: "All finished"
    RACE_PHASE --> DELAY_FINISH_PHASE: "First kart finished"
    DELAY_FINISH_PHASE --> FINISH_PHASE: "Delay complete"
    FINISH_PHASE --> [*]: "Results shown"
```

Sources: [src/modes/world.cpp:699-724](), [src/modes/world.cpp:726-802]()

### System Component Interactions

The following diagram shows how major game systems interact during gameplay:

```mermaid
graph TD
    RaceManager["RaceManager<br>(Race configuration)"] --> World["World<br>(Game state & physics)"]
    
    World --> Karts["Karts<br>(Player & AI vehicles)"]
    World --> Track["Track<br>(Racing environment)"]
    World --> Items["Items & Powerups<br>(Gameplay elements)"]
    
    Karts --> Physics["Physics<br>(Movement & collision)"]
    Karts --> Controllers["Controllers<br>(Input handling)"]
    
    Controllers --> PlayerInput["Player Input"]
    Controllers --> AI["AI Logic"]
    
    Karts --> Items
    Track --> Physics
```

Sources: [src/race/race_manager.hpp](), [src/karts/kart.hpp](), [src/modes/world.hpp]()

## Kart Mechanics

The Kart system is central to gameplay, providing the vehicles that players control on the track.

### Kart Object Structure

```mermaid
graph TD
    Kart["Kart"] --> Controller["Controller<br>(Input handling)"]
    Kart --> PhysicsComponents["Physics Components"]
    Kart --> VisualComponents["Visual Components"]
    Kart --> Properties["Kart Properties"]
    
    PhysicsComponents --> Vehicle["btKart Vehicle"]
    PhysicsComponents --> MaxSpeed["MaxSpeed<br>(Speed management)"]
    PhysicsComponents --> Skidding["Skidding<br>(Drift mechanics)"]
    PhysicsComponents --> Terrain["TerrainInfo"]
    
    VisualComponents --> KartModel["KartModel"]
    VisualComponents --> KartGFX["KartGFX<br>(Visual effects)"]
    
    Properties --> Characteristics["Characteristics<br>(Performance stats)"]
```

Sources: [src/karts/kart.hpp:71-291](), [src/karts/kart.cpp:107-159]()

### Kart Physics System

Karts use a custom implementation based on the Bullet physics engine. Key components include:

1. **Chassis** - A compound collision shape created in `createPhysics()` method
2. **Wheels** - Four wheels with suspension and friction properties
3. **Engine** - Applies force to move the kart forward via `applyEngineForce()`
4. **MaxSpeed** - Manages current maximum speed based on terrain, powerups, etc.
5. **TerrainInfo** - Tracks what surface the kart is driving on
6. **Skidding** - Handles drift mechanics and mini-boosts

Sources: [src/karts/kart.cpp:659-798](), [src/karts/kart.hpp:112-147]()

### Speed Management

Kart speed is managed through a complex system that takes into account various factors:

```mermaid
graph TD
    MaxSpeed["MaxSpeed"] --> BaseSpeed["Base speed<br>(from kart properties)"]
    
    Modifiers["Speed modifiers"] --> Terrain["Terrain effects<br>(e.g., mud, grass)"]
    Modifiers --> Items["Item effects<br>(e.g., zipper, nitro)"]
    Modifiers --> Powerups["Powerup effects<br>(e.g., anchor, parachute)"]
    Modifiers --> Skidding["Skidding bonuses"]
    
    BaseSpeed --> ActualSpeed["Actual maximum speed"]
    Modifiers --> ActualSpeed
    
    ActualSpeed --> Engine["Engine force application"]
    Engine --> Movement["Kart movement"]
```

Sources: [src/karts/kart.cpp:479-494](), [src/karts/max_speed.hpp]()

## Race Management System

The race management system controls race progress, lap counting, and finish conditions.

### Race Manager

The `RaceManager` class serves as the central coordinator for race configuration and state:

```mermaid
graph TD
    RaceManager["RaceManager"] --> MajorModes["Major Modes<br>(GP, Single Race)"]
    RaceManager --> MinorModes["Minor Modes<br>(Race types, Battle modes)"]
    RaceManager --> RaceConfig["Race Configuration<br>(Track, laps, karts)"]
    RaceManager --> KartInfo["Kart Information<br>(Type, properties)"]
    
    MajorModes -- "Configures" --> World
    MinorModes -- "Determines" --> World["World<br>(Actual gameplay)"]
    RaceConfig -- "Sets up" --> World
    KartInfo -- "Creates" --> Karts["Karts"]
    
    World -- "Reports to" --> RaceManager
    Karts -- "Exist in" --> World
```

Sources: [src/race/race_manager.hpp:88-1135](), [src/race/race_manager.cpp:119-214]()

### Linear Race Progression

For standard races, the `LinearWorld` class handles race progression:

1. **Track Sectors** - Divide the track to monitor kart progress
2. **Lap Counting** - Track completion of full circuits
3. **Distance Calculation** - Determine precise race progression for each kart
4. **Race Position** - Calculate kart rankings during the race

Sources: [src/modes/linear_world.cpp:268-296](), [src/modes/linear_world.hpp]()

## Item and Powerup System

The item system provides strategic gameplay elements through collectible powerups.

### Item Mechanics

```mermaid
graph TD
    ItemCollection["Item Collection<br>(Item boxes on track)"] --> PowerupAssignment["Powerup Assignment<br>(Based on position)"]
    
    PowerupAssignment --> KartInventory["Kart's Powerup Inventory"]
    
    KartInventory --> PowerupUsage["Powerup Usage<br>(Player-triggered)"]
    
    PowerupUsage --> OffensiveItems["Offensive Items<br>(Projectiles, traps)"]
    PowerupUsage --> DefensiveItems["Defensive Items<br>(Shields, swappers)"]
    PowerupUsage --> BoostItems["Boost Items<br>(Nitro, zipper)"]
    
    OffensiveItems --> TargetEffects["Effects on Target Karts"]
    DefensiveItems --> SelfEffects["Effects on Using Kart"]
    BoostItems --> SpeedEffects["Speed Modification"]
```

Sources: [src/karts/kart.cpp:558-562](), [src/karts/kart.cpp:315-358]()

### Powerup Types and Effects

| Powerup Type | Effect | Implementation |
|--------------|--------|----------------|
| Bowling Ball | Rolling projectile | `ProjectileManager::fireBowlingBall()` |
| Cake | Flying projectile | `ProjectileManager::fireCake()` |
| Bubblegum | Sticky trap | `bubblegum_ticks` counter in `Kart` |
| Zipper | Speed boost | `handleZipper()` in `Kart` |
| Nitro | Consumable boost | `updateNitro()` in `Kart` |
| Plunger | Vision obstruction | `blockViewWithPlunger()` in `Kart` |

Sources: [src/karts/kart.cpp:606-617](), [src/karts/kart.hpp:207-213]()

## Game Flow Mechanics

The progression of a race follows a standard pattern:

1. **Initialization** - World and karts created (`World::init()`)
2. **Reset** - Karts positioned at start line (`World::reset()`)
3. **Countdown** - Ready, Set, Go sequence
4. **Race** - Main gameplay period (`World::update()` called each frame)
5. **Finish** - Race completion and results (`World::terminateRace()`)

Sources: [src/modes/world.cpp:155-303](), [src/modes/world.cpp:726-802]()

## Battle Mode Mechanics

Battle modes like Three Strikes Battle have unique mechanics:

1. **Lives System** - Each kart has 3 lives (visualized as tires)
2. **Hit Detection** - Collisions with items cause life loss
3. **Elimination** - Karts are removed when all lives are lost
4. **Victory** - Last kart standing wins

Sources: [src/modes/three_strikes_battle.cpp:98-169](), [src/modes/three_strikes_battle.hpp]()

## Game Difficulty and Balancing

SuperTuxKart implements various balancing mechanics to ensure fun gameplay:

### Difficulty Levels

The game features four AI difficulty levels defined in `stk_config.xml`:

| Difficulty | AI Characteristics | Implementation |
|------------|-------------------|----------------|
| EASY | Basic driving, slow speed | Limited item usage, no shortcuts |
| MEDIUM | Better driving, moderate speed | Some item usage, basic shortcuts |
| HARD | Advanced driving, fast speed | Strategic items, most shortcuts |
| BEST | Expert driving, maximum speed | Optimal item usage, all shortcuts |

Sources: [data/stk_config.xml:349-425](), [src/karts/kart_properties.cpp]()

### Rubber-Banding Mechanics

To keep races competitive, rubber-banding provides assistance to trailing karts:

1. **Item Distribution** - Better items for karts further back
2. **AI Speed Adjustment** - Leading AI karts are slowed down
3. **Catchup Boosts** - Enhanced slipstream and nitro efficiency for trailing karts

Sources: [data/stk_config.xml:361-366](), [data/stk_config.xml:380-384](), [data/stk_config.xml:399-401]()

## Configuration and Customization

Game mechanics parameters are centralized in `stk_config.xml`, including:

- Physics settings (friction, gravity, etc.)
- Default kart properties
- AI difficulty behaviors
- Item and powerup properties
- Race scoring parameters

This configuration allows easy adjustment of game mechanics for balancing and modding.

Sources: [data/stk_config.xml](), [src/config/stk_config.cpp]()

## Conclusions

SuperTuxKart's game mechanics form an integrated system where kart physics, race management, item usage, and AI work together to create the racing experience. The modular design supports different game modes while maintaining consistent core mechanics across the game.

---

# Page: Kart System

# Kart System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp

</details>



The Kart System is the core component of SuperTuxKart that manages all playable vehicles in the game. This system handles physics simulation, visual representation, controls, powerups, and the overall behavior of karts during gameplay. For information about kart AI specifically, see [AI System](#3.5).

## Overview Architecture

```mermaid
classDiagram
    class Moveable {
        +getXYZ()
        +setXYZ()
        +getHeading()
        +updateGraphics()
    }
    class AbstractKart {
        +getKartProperties()
        +getController()
        +getPowerup()
        +getAttachment()
        +reset()
    }
    class Kart {
        -m_controller
        -m_vehicle
        -m_max_speed
        -m_skidding
        -m_powerup
        -m_kart_gfx
        -m_terrain_info
        +update()
        +updatePhysics()
        +updateGraphics()
    }
    class KartProperties {
        -m_characteristic
        -m_combined_characteristic
        -m_cached_characteristic
        -m_kart_model
        +getIdent()
        +getEngineSfxType()
        +getFrictionSlip()
    }
    class KartModel {
        -m_mesh
        -m_wheel_model[4]
        -m_speed_weighted_objects
        -m_animation_frame[]
        +loadModels()
        +update()
        +attachModel()
    }
    class Controller {
        <<abstract>>
        +action()
        +update()
        +crashed()
    }
    
    Moveable <|-- AbstractKart
    AbstractKart <|-- Kart
    Kart *-- KartProperties
    KartProperties *-- KartModel
    Kart *-- Controller
    Controller <|-- PlayerController
    Controller <|-- AIBaseController
```

Sources: [src/karts/kart.hpp:71-599](). [src/karts/abstract_kart.hpp:61-76](), [src/karts/kart_properties.hpp:59-463]()

## Core Components and Interactions

```mermaid
flowchart TB
    subgraph "Kart Instance"
        KartObj["Kart Object"]
        Props["KartProperties"]
        Model["KartModel"]
        Physics["Physics Components"]
        Controller["Controller"]
        Items["Items & Powerups"]
        Visual["Visual Effects"]
    end
    
    subgraph "Physics Components"
        MaxSpeed["MaxSpeed"]
        Skidding["Skidding"]
        TerrainInfo["TerrainInfo"]
        btKart["btKart (Bullet Physics)"]
        SlipStream["SlipStream"]
    end
    
    subgraph "Visual Effects"
        KartGFX["KartGFX"]
        SkidMarks["SkidMarks"]
        Shadow["Shadow"]
        ParticleEffects["Particle Effects"]
    end
    
    subgraph "Items & Powerups"
        Attachment["Attachment"]
        Powerup["Powerup"]
    end
    
    KartObj --> Props
    KartObj --> Model
    KartObj --> Physics
    KartObj --> Controller
    KartObj --> Items
    KartObj --> Visual
    
    Physics --> MaxSpeed
    Physics --> Skidding
    Physics --> TerrainInfo
    Physics --> btKart
    Physics --> SlipStream
    
    Visual --> KartGFX
    Visual --> SkidMarks
    Visual --> Shadow
    Visual --> ParticleEffects
    
    Items --> Attachment
    Items --> Powerup
    
    Controller --> KartObj
    MaxSpeed -- "affects" --> btKart
    Skidding -- "affects" --> btKart
    Powerup -- "affects" --> KartObj
    Attachment -- "affects" --> KartObj
```

Sources: [src/karts/kart.hpp:113-191](), [src/karts/kart.cpp:113-191]()

## Kart Life Cycle

### Initialization and Creation

1. A `Kart` object is instantiated with an identifier (kart name), position, and initial transform.
2. The constructor loads the kart properties from the kart's XML configuration.
3. Physics objects are created, including the kart chassis and wheels.
4. The visual model is loaded and initialized.
5. Controllers (AI or player) are attached to the kart.

### Update Cycle

During each game frame, the kart performs these operations:

1. **Controller Update**: The controller (player or AI) provides input commands
2. **Physics Update**: 
   - Update engine power and brakes based on controls
   - Calculate skidding effects
   - Update kart physics through Bullet physics engine
   - Handle terrain interactions
3. **Visual Update**: 
   - Update model animations
   - Update special effects (particles, skid marks)
   - Update sound effects

### Destruction

When a kart is no longer needed:
- Physics objects are removed from the physics world
- Sound effects are stopped and deleted
- Visual resources are freed

Sources: [src/karts/kart.cpp:108-308](), [src/karts/kart.cpp:309-447](), [src/karts/kart.cpp:267-308]()

## Kart Properties

The `KartProperties` class manages all characteristics of a kart, loaded from XML configuration files.

### Key Properties

| Property Category | Examples |
|-------------------|----------|
| Physical | Mass, friction, collision response |
| Performance | Acceleration, max speed, engine power |
| Visual | Model files, animations, color |
| Handling | Steering characteristics, skidding |
| Sound | Engine sound type, custom SFX |

### Characteristics System

Kart properties use a layered characteristic system:

```mermaid
flowchart TB
    BaseCharacteristic["Base Characteristic\n(Common to all karts)"]
    DifficultyCharacteristic["Difficulty Characteristic\n(Based on game difficulty)"]
    KartTypeCharacteristic["Kart Type Characteristic\n(Heavy, Medium, Light)"]
    PlayerCharacteristic["Player Characteristic\n(Handicap settings)"]
    SpecificCharacteristic["Kart-Specific Characteristic\n(From kart's XML)"]
    CombinedCharacteristic["CombinedCharacteristic\n(All characteristics combined)"]
    CachedCharacteristic["CachedCharacteristic\n(Final values for performance)"]
    
    BaseCharacteristic --> CombinedCharacteristic
    DifficultyCharacteristic --> CombinedCharacteristic
    KartTypeCharacteristic --> CombinedCharacteristic
    PlayerCharacteristic --> CombinedCharacteristic
    SpecificCharacteristic --> CombinedCharacteristic
    CombinedCharacteristic --> CachedCharacteristic
```

Sources: [src/karts/kart_properties.hpp:131-129](), [src/karts/kart_properties.cpp:430-461]()

## Kart Model System

The `KartModel` class handles the 3D visualization of karts, including animations and wheel positioning.

### Key Components

- Main kart mesh
- Wheel models (up to 4)
- Speed-weighted objects (parts that react to speed)
- Headlight objects
- Animation frames for different states

### Animation System

The kart model supports multiple animation states:

| Animation | Description |
|-----------|-------------|
| Default | Standard/neutral position |
| Steering | Left/right turning animations |
| Jump | Jump start, loop, and end animations |
| Win/Lose | Victory and defeat animations |
| Explosion | Reaction to being hit |
| Backpedal | Moving backwards |

### Speed-Weighted Objects

Objects attached to the kart that respond to speed changes:
- Can change animation speed based on kart speed
- Can change animation strength based on kart speed
- Examples: Spinning wheels, moving cloth parts

Sources: [src/karts/kart_model.hpp:168-504](), [src/karts/kart_model.cpp:119-164]()

## Physics System

### Key Physics Components

1. **btKart**: Custom Bullet physics vehicle implementation
   - Extends the Bullet vehicle system with kart-specific behavior
   - Handles wheel physics, suspension, and collision response

2. **MaxSpeed**: Manages speed calculations and limitations
   - Handles speed boosts and slowdowns from items
   - Applies terrain effects on speed
   - Enforces maximum speed limits

3. **Skidding**: Controls skidding mechanics
   - Manages visual and physical skidding behavior
   - Provides speed boosts after successful skids
   - Handles drift mechanics

4. **TerrainInfo**: Detects and responds to terrain properties
   - Determines current material (grass, road, etc.)
   - Adjusts friction based on terrain
   - Provides terrain normal for physics calculations

### Physics Creation Process

```mermaid
flowchart TB
    CreateChassis["Create Kart Chassis\n(Beveled box shape)"]
    AddCollisionShape["Add Collision Shape\nto Chassis"]
    AdjustCenterOfGravity["Adjust Center of Gravity"]
    CreateRaycaster["Create Vehicle Raycaster"]
    CreateVehicle["Create btKart Vehicle"]
    AddWheels["Add Wheels to Vehicle"]
    SetupSuspension["Setup Suspension Parameters"]
    SetupFriction["Setup Friction Parameters"]
    
    CreateChassis --> AddCollisionShape
    AddCollisionShape --> AdjustCenterOfGravity
    AdjustCenterOfGravity --> CreateRaycaster
    CreateRaycaster --> CreateVehicle
    CreateVehicle --> AddWheels
    AddWheels --> SetupSuspension
    SetupSuspension --> SetupFriction
```

Sources: [src/karts/kart.cpp:659-796](), [src/karts/kart.cpp:283-289]()

## Control System

The `Controller` hierarchy manages kart inputs, whether from human players or AI:

```mermaid
classDiagram
    class Controller {
        <<abstract>>
        +action()
        +update()
        +crashed()
    }
    
    class PlayerController {
        +actionFromNetwork()
        +processInputs()
    }
    
    class LocalPlayerController {
        -m_device_manager
        +action()
    }
    
    class AIBaseController {
        +update()
        +checkCrashes()
    }
    
    class AIBaseLapController {
        +update()
        +findNonCrashingPoint()
    }
    
    class SkiddingAI {
        -m_track_node
        -m_next_node_index
        +update()
        +handleSteering()
        +handleItems()
    }
    
    class EndController {
        +update()
        +action()
    }
    
    Controller <|-- PlayerController
    Controller <|-- AIBaseController
    Controller <|-- EndController
    PlayerController <|-- LocalPlayerController
    AIBaseController <|-- AIBaseLapController
    AIBaseLapController <|-- SkiddingAI
```

Sources: [src/karts/kart.hpp:168-174](), [src/karts/kart.cpp:585-590]()

## Powerup and Item System

Karts can collect and use various items through the `Powerup` and `Attachment` classes:

- **Powerup**: Items that can be actively used (like missiles, bowling balls)
  - Stored in the kart's inventory
  - Activated through player input
  - Can affect other karts or provide advantages

- **Attachment**: Items attached to a kart (like shields, bombs)
  - Automatically affect the kart's behavior
  - Can provide protection or penalties
  - Some have time-based effects

The number of powerups and their management is handled through:
```cpp
void Kart::setPowerup(PowerupManager::PowerupType t, int n)
int Kart::getNumPowerup() const
```

Sources: [src/karts/kart.hpp:413-436](), [src/karts/kart.cpp:558-576]()

## Visual Effects

Karts display various visual effects during gameplay:

1. **Skid Marks**: Displayed when drifting or skidding
2. **Particle Effects**: For collisions, terrain interaction, etc.
3. **Nitro Effects**: Visual flame effects when using nitro
4. **Slipstream Effects**: Visual indicators of slipstreaming

These effects are primarily managed by the `KartGFX` class, which coordinates particle emitters and other visual elements.

Sources: [src/karts/kart.hpp:134-146](), [src/karts/kart.cpp:131-133]()

## Configuration System

Kart properties are defined in several configuration files:

1. **stk_config.xml**: Global defaults for all karts
   - Defines physics parameters
   - Sets up item behavior
   - Controls general kart mechanics

2. **kart-specific XML files**: Individual kart definitions
   - Override defaults with kart-specific values
   - Define visual appearance
   - Set unique handling characteristics

Example from stk_config.xml defining physics parameters:
```xml
<physics smooth-normals="true"
         smooth-angle-limit="0.65"
         fps="120"
         default-track-friction="0.5"
         default-moveable-friction="0.5"
         solver-iterations="4"
         solver-split-impulse="true"/>
```

Sources: [data/stk_config.xml:145-153](), [src/config/stk_config.cpp:97-143]()

## Sound Management

Karts use various sound effects:

- Engine sounds (varying with speed)
- Skidding sounds
- Collision sounds
- Terrain-specific sounds
- Item and powerup sounds

The sound system dynamically adjusts volume and pitch based on kart state (speed, skidding, terrain, etc.).

Sources: [src/karts/kart.hpp:260-276](), [src/karts/kart.cpp:826-850]()

## Interactions with Other Systems

The Kart System interfaces with several other game systems:

1. **Physics System**: For collision detection and physical simulation
2. **Track System**: For terrain information and track interactions
3. **Item System**: For powerup and attachment effects
4. **AI System**: For computer-controlled karts
5. **Networking System**: For multiplayer synchronization
6. **Input System**: For player control

Sources: [src/karts/kart.cpp:19-91](), [src/karts/kart.hpp:28-61]()

---

# Page: Kart Physics

# Kart Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp

</details>



This document describes the physics system used for karts in SuperTuxKart. It covers the core physics behavior, focusing on how the kart's movement, steering, acceleration, suspension and other physical aspects are implemented. For information about visual effects related to karts, see [Kart Visual Effects](#3.1.2). For details about the AI controlling the karts, see [AI System](#3.5).

## Overview of the Kart Physics System

The kart physics system in SuperTuxKart is built on top of the Bullet Physics engine. Each kart has a physical representation that interacts with the game world through forces, collisions, and constraints. The system balances realistic physics with fun, arcade-style gameplay to provide an enjoyable racing experience.

```mermaid
flowchart TD
    subgraph "Kart Physics Components"
        Chassis["Chassis Physics"] --> Wheels["Wheel Physics"]
        Chassis --> Suspension["Suspension System"]
        Wheels --> Forces["Force Application"]
        Forces --> EnginePower["Engine Power"]
        Forces --> Braking["Braking Force"]
        Forces --> Steering["Steering Control"]
        
        Chassis --> CollisionHandling["Collision Handling"]
        CollisionHandling --> TerrainCollision["Terrain Collision"]
        CollisionHandling --> KartCollision["Kart Collision"]
        CollisionHandling --> ItemCollision["Item Collision"]
        
        SpecialBehaviors["Special Behaviors"] --> Skidding["Skidding System"]
        SpecialBehaviors --> Flying["Flying Mode"]
        SpecialBehaviors --> Jumping["Jumping Physics"]
    end
```

Sources: [src/karts/kart.cpp:652-797](). [src/karts/kart.hpp:283-295]().

## Kart Class Hierarchy

The kart physics system is implemented through a hierarchy of classes that handle different aspects of kart behavior.

```mermaid
classDiagram
    class Moveable {
        +getXYZ()
        +getRotation()
        +setXYZ()
        +updateGraphics()
    }
    
    class AbstractKart {
        +getKartWidth()
        +getKartHeight()
        +getKartLength()
        +reset()
        +createPhysics()
    }
    
    class Kart {
        -m_vehicle: btKart
        -m_kart_chassis: btCompoundShape
        -m_max_speed: MaxSpeed
        -m_skidding: Skidding
        -m_terrain_info: TerrainInfo
        -m_controller: Controller
        +updatePhysics()
        +applyEngineForce()
        +getMaxSteerAngle()
        +finishedRace()
    }
    
    class btKart {
        +updateVehicle()
        +updateFriction()
        +getWheelInfo()
    }
    
    class KartProperties {
        +getMass()
        +getWheelBase()
        +getEngineMaxSpeed()
        +getEnginePower()
        +getTurnRadius()
    }
    
    Moveable <|-- AbstractKart
    AbstractKart <|-- Kart
    Kart --> btKart : uses
    Kart --> KartProperties : uses
```

Sources: [src/karts/abstract_kart.hpp:55-70](). [src/karts/kart.hpp:61-72]().

## Physical Representation

Each kart is represented in the physics world by a rigid body with a compound collision shape. The collision shape is a beveled box that approximates the kart's dimensions, with wheels attached via raycast vehicle implementation.

### Chassis and Collision Shape

The kart's chassis is created as a beveled box to better approximate the shape of the kart and improve collision behavior. The beveling helps prevent the kart from getting stuck on edges and corners of the track.

```mermaid
graph TD
    subgraph "Kart Collision Shape Construction"
        A["Create Convex Hull"]
        B["Add Box Vertices"]
        C["Add Beveled Points"]
        D["Create Compound Shape"]
        E["Shift Center of Gravity"]
        F["Set Mass and Inertia"]
        G["Complete Physics Body"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources: [src/karts/kart.cpp:659-742]().

The key parts of the collision shape creation:

1. A convex hull shape is created with beveled edges
2. The center of gravity is shifted downward to improve stability
3. The mass and inertia are set based on the kart's properties
4. Angular factors are applied to help keep the kart upright

### Wheel Configuration

Each kart has four wheels that are simulated using raycasts. The wheels handle contact with the ground, providing friction and suspension forces.

```mermaid
graph LR
    subgraph "Wheel Physics Setup"
        A["Define Wheel Positions"] --> B["Create Wheel Raycasters"]
        B --> C["Setup Wheel Properties"]
        C --> D["Set Suspension Parameters"]
        D --> E["Set Friction Parameters"]
        E --> F["Set Roll Influence"]
    end
```

Sources: [src/karts/kart.cpp:770-795]().

Key wheel parameters include:
- Suspension rest length
- Suspension stiffness
- Damping (compression and relaxation)
- Friction slip
- Roll influence (affects stability during turns)

## Physics Simulation

### Engine and Speed Management

The kart's speed is controlled by the `MaxSpeed` class, which manages various factors that can affect the kart's maximum speed, such as terrain effects, nitro boosts, and slowdowns.

The engine applies force to the rear wheels based on the throttle input and engine power. The actual force is calculated taking into account the current speed, terrain, and other factors.

```mermaid
flowchart TD
    Input["Throttle Input"] --> EnginePower["Engine Power Calculation"]
    EnginePower --> WheelForce["Force Applied to Wheels"]
    
    MaxSpeed["MaxSpeed Manager"] --> SpeedLimits["Determine Speed Limits"]
    
    Terrain["Terrain Info"] --> Friction["Terrain Friction"]
    Friction --> WheelForce
    
    SpeedLimits --> ActualSpeed["Actual Maximum Speed"]
    WheelForce --> Acceleration["Acceleration"]
    Acceleration --> CurrentSpeed["Current Speed"]
    
    CurrentSpeed --> SpeedCheck{"> Max Speed?"}
    SpeedCheck -- Yes --> LimitSpeed["Limit Applied Speed"]
    SpeedCheck -- No --> ContinueAccel["Continue Acceleration"]
```

Sources: [src/karts/kart.cpp:288-291](). [src/karts/max_speed.cpp]().

The `updateSpeed()` function calculates the current speed based on the kart's linear velocity:

```
void Kart::updateSpeed()
{
    m_speed = getVehicle()->getRigidBody()->getLinearVelocity().length();
}
```

### Steering System

The steering system is responsible for turning the kart. The maximum steering angle depends on the kart's speed to simulate more realistic turning behavior - at higher speeds, the steering is less responsive to prevent sharp turns that would be unrealistic and could cause the kart to roll over.

```mermaid
graph TD
    subgraph "Steering System"
        A["Input Steering Angle"]
        B["Get Max Steering Angle Based on Speed"]
        C["Apply Steering to Front Wheels"]
        D["Physical Turn Response"]
        E["Visual Turn Animation"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

Sources: [src/karts/kart.cpp:909-922](). [src/karts/kart.hpp:389-391]().

The relationship between speed and steering angle is defined by an interpolation array in the kart properties. The `getMaxSteerAngle()` function calculates the appropriate steering angle based on the current speed.

### Skidding System

The skidding system allows karts to drift around corners, which is a key gameplay mechanic. When skidding, the kart's visual orientation differs from its physical direction of travel, and the player can gain speed boosts by skidding for extended periods.

```mermaid
flowchart TD
    SkidInput["Skid Button Input"] --> StartSkid["Start Skidding"]
    StartSkid --> SkidState["Skidding State Active"]
    
    SkidState --> VisualSkid["Visual Skid Angle"]
    SkidState --> PhysicalDirection["Physical Travel Direction"]
    
    SkidDuration["Skid Duration"] --> BoostCheck{"Long Enough for Boost?"}
    BoostCheck -- Yes --> SkidBoost["Apply Speed Boost"]
    BoostCheck -- No --> ContinueSkid["Continue Skidding"]
    
    ReleaseSkid["Release Skid Button"] --> EndSkid["End Skidding"]
    EndSkid --> ResetVisual["Reset Visual Alignment"]
```

Sources: [src/karts/kart.hpp:395-398](). [data/stk_config.xml:515-522]().

The skidding parameters are defined in the `stk_config.xml` file:

```xml
<skid increase="1.05" decrease="0.95" max="2.5" time-till-max="0.5"
    visual="1.25" visual-time="0.7" revert-visual-time="0.7"
    min-speed="10"  time-till-bonus="1.0 3.0"
    bonus-speed="4.5 6.5" bonus-time="3.0 4.0"
    bonus-force="250 350"
    physical-jump-time="0" graphical-jump-time="0.4"
    post-skid-rotate-factor="1"
    reduce-turn-min="0.2" reduce-turn-max="0.8"/>
```

## Collision Physics

### Terrain Collision

The kart interacts with the terrain through its wheels. The `TerrainInfo` class keeps track of the current terrain properties, such as friction and surface normal. This information is used to adjust the kart's behavior based on the surface type.

```mermaid
graph TD
    subgraph "Terrain Interaction"
        A["Raycast from Wheels"]
        B["Detect Terrain Material"]
        C["Get Terrain Properties"]
        D["Apply Terrain Effects"]
        E["Adjust Friction"]
        F["Play Surface Sounds"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        D --> F
    end
```

Sources: [src/karts/kart.cpp:284-286](). [src/karts/kart.hpp:112-116]().

### Kart-to-Kart Collision

When karts collide with each other, the physics engine handles the basic collision response. Additionally, the game applies custom impulses to make the collisions feel more arcade-like and to prevent karts from getting stuck together.

```mermaid
flowchart TD
    KartCollision["Kart-to-Kart Collision Detected"] --> BasicResponse["Basic Physics Response"]
    BasicResponse --> CustomImpulse["Apply Custom Impulse"]
    CustomImpulse --> Direction["Determine Impulse Direction"]
    Direction --> Force["Calculate Impulse Force"]
    Force --> Application["Apply Impulse to Both Karts"]
    Application --> Effects["Play Collision Effects"]
```

Sources: [src/karts/kart.cpp:866-870](). [data/stk_config.xml:478-481]().

Collision parameters from `stk_config.xml`:

```xml
<collision impulse-type="normal"
           impulse="3000" impulse-time="0.1" terrain-impulse="160"
           restitution="0:1.0 5:1.0 20:0.2" bevel-factor="0.5 0.0 0.3"
           physical-wheel-position="0" />
```

## Special Physical Behaviors

### Flying and Jumping

Karts can fly or jump in certain situations, such as when using specific powerups or driving over ramps. During these states, the physics behavior is modified:

```mermaid
graph TD
    subgraph "Flying/Jumping Physics"
        A["Enter Flying State"]
        B["Disable Normal Ground Physics"]
        C["Apply Gravity with Modified Values"]
        D["Check Distance to Ground"]
        E["Landing Detection"]
        F["Resume Normal Physics"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [src/karts/kart.cpp:803-821](). [src/karts/kart.hpp:181]().

### Weight and Mass System

The kart's weight affects its physics behavior, including acceleration, top speed, and collision response. The weight can be modified by attachments (e.g., an anvil increases weight).

```mermaid
flowchart LR
    BaseWeight["Base Kart Mass"] --> ActualWeight["Actual Kart Weight"]
    Attachments["Attachment Weight Adjustment"] --> ActualWeight
    ActualWeight --> PhysicsProperties["Update Physics Properties"]
    PhysicsProperties --> InertiaValues["Recalculate Inertia"]
    InertiaValues --> BodyProperties["Update Body Mass Properties"]
```

Sources: [src/karts/kart.cpp:873-888](). [src/karts/kart.hpp:241-243]().

## Kart Properties Configuration

Kart physics behavior is highly configurable through the `KartProperties` class, which loads settings from XML files. Different kart types (light, medium, heavy) have different physics properties.

The main properties affecting physics include:

| Property | Description | Effect on Physics |
|----------|-------------|------------------|
| Mass | Weight of the kart | Affects acceleration and collision response |
| Engine Power | Power of the kart's engine | Determines acceleration rate |
| Max Speed | Maximum speed the kart can reach | Caps the kart's velocity |
| Turn Radius | How sharply the kart can turn | Controls steering responsiveness |
| Wheel Base | Distance between front and rear wheels | Affects turning behavior |
| Suspension | Suspension parameters | Controls how the kart handles bumps |
| Friction | Friction coefficient | Affects grip on the track |
| Restitution | Bounciness in collisions | Controls bounce-back from collisions |

Sources: [src/karts/kart_properties.hpp:59-60](). [src/karts/kart_properties.cpp:73-118](). [data/stk_config.xml:282-425]().

## Integration with Game Systems

The kart physics system interacts with several other systems in the game:

```mermaid
flowchart TD
    KartPhysics["Kart Physics System"] --> Controller["Controller System"]
    KartPhysics --> Items["Item System"]
    KartPhysics --> Track["Track System"]
    KartPhysics --> Graphics["Graphics System"]
    
    Controller --> Input["Player Input"]
    Controller --> AI["AI Control"]
    
    Items --> Powerups["Powerup Effects"]
    Items --> Attachments["Attachment Effects"]
    
    Track --> Terrain["Terrain Effects"]
    Track --> Driveline["Driveline Guidance"]
    
    Graphics --> Animation["Kart Animation"]
    Graphics --> Effects["Visual Effects"]
```

Sources: [src/karts/kart.cpp:19-90](). [src/karts/abstract_kart.hpp:109-475]().

## Physics Configuration and Defaults

The default physics parameters are defined in `stk_config.xml` and can be overridden by kart-specific properties. The `STKConfig` class loads these defaults and makes them available throughout the game.

```mermaid
graph TD
    subgraph "Physics Configuration Flow"
        A["Load STK Config"]
        B["Load Default Kart Properties"]
        C["Load Specific Kart Properties"]
        D["Override Defaults with Specifics"]
        E["Apply Handicap Adjustments"]
        F["Final Kart Physics Behavior"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [src/config/stk_config.cpp:97-198](). [data/stk_config.xml:105-153]().

Some key global physics settings from `stk_config.xml`:

```xml
<physics smooth-normals="true"
         smooth-angle-limit="0.65"
         fps="120"
         default-track-friction="0.5"
         default-moveable-friction="0.5"
         solver-iterations="4"
         solver-split-impulse="true"
         solver-split-impulse-threshold="-0.00001"
         solver-mode=""/>
```

## Time and Ticks

The physics system runs at a fixed rate defined by the `m_physics_fps` parameter in `STKConfig`. The time step is used to ensure consistent physics behavior regardless of the frame rate.

Functions to convert between time and ticks:

```cpp
// Converts a tick value (in physics time step size) into seconds.
float ticks2Time(int ticks) { return float(ticks)/m_physics_fps; }

// Converts a time value into ticks (of physics time steps).
int time2Ticks(float t) { return int(t * m_physics_fps);  }
```

Sources: [src/config/stk_config.hpp:313-318](). [data/stk_config.xml:147]().

---

# Page: Kart Visual Effects

# Kart Visual Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/graphics/material.cpp
- src/graphics/material.hpp
- src/graphics/material_manager.cpp
- src/graphics/material_manager.hpp
- src/graphics/particle_emitter.cpp
- src/graphics/particle_emitter.hpp
- src/graphics/particle_kind.cpp
- src/graphics/particle_kind.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_gfx.cpp
- src/karts/kart_gfx.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp

</details>



This document describes the visual effects system for karts in SuperTuxKart. It covers particle effects, animation effects, and other visual feedback systems related to kart actions like skidding, nitro, and terrain interaction. For information about kart physics, see [Kart Physics](#3.1.1).

## Overview

Kart visual effects provide visual feedback for player actions and game events. They include particle systems (like nitro flames, skid marks), model animations, and other graphical enhancements that make the game more visually engaging and provide important gameplay feedback.

```mermaid
flowchart TD
    subgraph "Kart Visual Effects"
        KartGFX["KartGFX<br>Manages all particle effects"]
        ParticleEmitters["ParticleEmitters<br>Creates and controls particles"]
        SpeedWeightedObjs["SpeedWeightedObjects<br>Speed-affected model parts"]
        HeadlightObjs["HeadlightObjects<br>Kart headlights"]
        Animations["KartModel Animations<br>Steering, winning, etc."]
    end
    
    KartGFX --> ParticleEmitters
    KartModel --> SpeedWeightedObjs
    KartModel --> HeadlightObjs
    KartModel --> Animations
    
    Kart --> KartGFX
    Kart --> KartModel
```

Sources: [src/karts/kart_gfx.hpp:51-55](), [src/karts/kart_model.hpp:88-88](), [src/karts/kart_model.hpp:118-154]()

## Primary Components

### KartGFX

The `KartGFX` class is the central manager for all particle effects associated with a kart. It handles the creation, updating, and deletion of various particle emitters based on kart actions.

```mermaid
classDiagram
    class KartGFX {
        -AbstractKart* m_kart
        -ParticleEmitter* m_all_emitters[KGFX_COUNT]
        -scene::ISceneNode* m_nitro_light
        -scene::ISceneNode* m_skidding_light_1
        -scene::ISceneNode* m_skidding_light_2
        -int m_skid_level
        +KartGFX(AbstractKart*, bool)
        +~KartGFX()
        +updateGraphics(float dt)
        +updateNitroGraphics(bool)
        +updateSkiddingEffects(float dt)
        +reset()
    }
```

Sources: [src/karts/kart_gfx.hpp:42-140](), [src/karts/kart_gfx.cpp:41-101]()

### KartModel

`KartModel` manages the 3D model representation of the kart, including:
- Wheel animations
- Speed-weighted objects (parts of the model that animate based on kart speed)
- Headlight objects
- Animation states for various kart actions (steering, winning, etc.)

### ParticleEmitter

The `ParticleEmitter` class creates and manages particle systems. It uses a `ParticleKind` to define the appearance and behavior of particles.

```mermaid
classDiagram
    class ParticleEmitter {
        -STKParticle* m_node
        -scene::IParticleEmitter* m_emitter
        -const ParticleKind* m_particle_type
        -Vec3 m_position
        -float m_min_rate
        -float m_max_rate
        +ParticleEmitter(ParticleKind*, Vec3, ...)
        +~ParticleEmitter()
        +setParticleType(ParticleKind*)
        +setCreationRateRelative(float)
        +setCreationRateAbsolute(float)
        +setPosition(Vec3)
    }
```

Sources: [src/graphics/particle_emitter.hpp:43-90](), [src/graphics/particle_emitter.cpp:39-113]()

### Material System Integration

Particle effects often use the material system for rendering. Materials define properties like textures, transparency, and other visual characteristics.

## Effect Types

### Nitro Effects

When a kart uses nitro, multiple visual effects are triggered:

1. **Nitro Flames**: Particle emitters create fire effects at the back of the kart
2. **Nitro Light**: A colored light source provides dynamic lighting
3. **Nitro Sound**: Accompanied by audio feedback

```
KartGFX::updateNitroGraphics(bool is_active)
```

Sources: [src/karts/kart_gfx.cpp:167-219]()

### Skidding Effects

When a kart is skidding, these effects are shown:

1. **Skid Marks**: Persistent marks on the track surface
2. **Skid Particles**: Dust or smoke particles based on the terrain
3. **Skidding Lights**: Colored light effects depending on skid level
4. **Wheel Effects**: Wheel motion is adjusted to reflect skidding

```
KartGFX::updateSkiddingEffects(float dt)
```

Sources: [src/karts/kart_gfx.cpp:221-287]()

### Terrain-Based Effects

Different surfaces generate different particle effects when driving over them:

1. **Material-defined particles**: Materials can specify particle effects on contact
2. **Conditional emission**: Effects can be triggered on "drive" or "skid" conditions

```mermaid
flowchart TD
    Kart["Kart"] --> DetectTerrain["Detect Terrain Material"]
    DetectTerrain --> TerrainHasEffect{"Material has<br>particle effect?"}
    TerrainHasEffect -->|Yes| ApplyEffect["Create appropriate<br>particle effect"]
    TerrainHasEffect -->|No| NoEffect["No special effect"]
```

Sources: [src/graphics/material.cpp:699-764](), [src/karts/kart.cpp:285-288]()

### Other Visual Effects

- **Zipper Effects**: Visual feedback when hitting a zipper
- **Collision Effects**: Particles when hitting objects or other karts
- **Flying/Jumping**: Animation changes during jumps
- **Explosion Effects**: When a kart is blown up

## Speed-Weighted Objects

`SpeedWeightedObject` represents objects whose properties are influenced by the kart's speed:

- Animation strength based on speed
- Animation speed based on speed
- Usually used for spinning wheels and other moving kart parts

```mermaid
classDiagram
    class SpeedWeightedObject {
        +scene::IAnimatedMesh* m_model
        +scene::IAnimatedMeshSceneNode* m_node
        +core::matrix4 m_location
        +std::string m_name
        +std::string m_bone_name
        +Properties m_properties
    }
    
    class Properties {
        +float m_strength_factor
        +float m_speed_factor
        +MovingTexture* m_moving_texture
        +loadFromXMLNode(XMLNode*)
    }
    
    SpeedWeightedObject *-- Properties
```

Sources: [src/karts/kart_model.hpp:44-88](), [src/karts/kart_model.cpp:62-85]()

## Kart Animation System

The kart model supports various animations for different states:

- **Steering Animations**: Left/right steering
- **Victory/Defeat Animations**: For race results
- **Jump Animations**: When kart is airborne
- **Explosion Animations**: When hit by weapons

Animations are frame-based, with specific frames defined in the kart XML configuration.

Sources: [src/karts/kart_model.cpp:161-189]()

## Configuration and Customization

### XML Configuration

Kart visual effects can be customized through various XML files:

1. **Kart XML**: Defines model, animations, speed-weighted objects, etc.
2. **Materials XML**: Defines particle effects for different materials
3. **STK Config**: Global parameters affecting visual effects

Example from kart XML:
```xml
<animations left="25" straight="35" right="43" />
<speed-weighted-objects>
  <object name="wheel-front-left.b3d" strength-factor="0.05" />
</speed-weighted-objects>
```

### Material-Defined Effects

Materials can define particle effects to be created when:
- A kart drives over the material
- A kart skids on the material
- A kart collides with the material

Sources: [src/graphics/material.cpp:699-764]()

## Implementation Details

### Effect Creation and Management

1. When a kart is created, it creates a `KartGFX` instance
2. `KartGFX` creates various `ParticleEmitter` instances for different effects
3. `KartGFX::updateGraphics()` is called each frame to update all effects
4. Effect properties (position, intensity) are updated based on kart state
5. Effects are activated/deactivated based on kart actions

### Effect Rendering

Particle effects in SuperTuxKart utilize the Irrlicht engine's particle system:

1. `STKParticle` extends Irrlicht's particle system
2. Different emitter types (point, box, sphere) shape the particle distribution
3. Material system provides textures and rendering properties
4. Dynamic lights add illumination for some effects (nitro, skidding)

Sources: [src/graphics/particle_emitter.cpp:179-340]()

## Integration with Game State

Kart visual effects are tightly integrated with the game state:

1. **Physics Integration**: Effects react to kart speed, position, and movement
2. **Gameplay Events**: Special effects for items, collisions, and race events
3. **Terrain Interaction**: Different effects based on track surface
4. **Skill-Based Feedback**: Visual cues for actions like successful drifting

Sources: [src/karts/kart.cpp:136-189](), [src/karts/kart.cpp:826-852]()

## Optimization Considerations

- Particle effects are optimized for performance with configurable limits
- `skid-marks max-number="500" fadeout-time="60"` in `stk_config.xml` controls skid mark limits
- Less important effects are disabled in split-screen mode to maintain performance
- Effects can be scaled based on graphics settings

Sources: [data/stk_config.xml:206-207]()

---

# Page: Race and Game Modes

# Race and Game Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modes/follow_the_leader.cpp
- src/modes/follow_the_leader.hpp
- src/modes/linear_world.cpp
- src/modes/linear_world.hpp
- src/modes/standard_race.cpp
- src/modes/standard_race.hpp
- src/modes/three_strikes_battle.cpp
- src/modes/three_strikes_battle.hpp
- src/modes/world.cpp
- src/modes/world.hpp
- src/modes/world_with_rank.cpp
- src/modes/world_with_rank.hpp
- src/race/race_manager.cpp
- src/race/race_manager.hpp
- src/states_screens/race_result_gui.cpp
- src/states_screens/race_result_gui.hpp

</details>



This page documents the architecture and implementation of the various race and game modes in SuperTuxKart. It covers how different race types are defined, initialized, managed, and how they interact with other systems throughout the game's lifecycle. For information about the kart system itself, see [Kart System](#3.1), and for track-related information, see [Track System](#3.3).

## Overview of Race Modes

SuperTuxKart organizes its game modes into a two-level hierarchy defined in the `RaceManager` class:

```mermaid
flowchart TD
    MajorModes["MajorRaceModeType"] --> GP["MAJOR_MODE_GRAND_PRIX"]
    MajorModes --> Single["MAJOR_MODE_SINGLE"]
    
    MinorModes["MinorRaceModeType"] --> LinearRaces["Linear Races"]
    MinorModes --> BattleModes["Battle Modes"]
    MinorModes --> MiscModes["Misc Modes"]
    
    LinearRaces --> NormalRace["MINOR_MODE_NORMAL_RACE (IDENT_STD)"]
    LinearRaces --> TimeTrial["MINOR_MODE_TIME_TRIAL (IDENT_TTRIAL)"]
    LinearRaces --> FTL["MINOR_MODE_FOLLOW_LEADER (IDENT_FTL)"]
    LinearRaces --> LapTrial["MINOR_MODE_LAP_TRIAL (IDENT_LAP_TRIAL)"]
    
    BattleModes --> ThreeStrikes["MINOR_MODE_3_STRIKES (IDENT_STRIKES)"]
    BattleModes --> FFA["MINOR_MODE_FREE_FOR_ALL (IDENT_FFA)"]
    BattleModes --> CTF["MINOR_MODE_CAPTURE_THE_FLAG (IDENT_CTF)"]
    BattleModes --> Soccer["MINOR_MODE_SOCCER (IDENT_SOCCER)"]
    
    MiscModes --> EasterEgg["MINOR_MODE_EASTER_EGG (IDENT_EASTER)"]
    MiscModes --> Overworld["MINOR_MODE_OVERWORLD (IDENT_OVERWORLD)"]
    MiscModes --> Tutorial["MINOR_MODE_TUTORIAL"]
    MiscModes --> Cutscene["MINOR_MODE_CUTSCENE (IDENT_CUTSCENE)"]
```

Sources: [src/race/race_manager.hpp:93-129](), [src/race/race_manager.hpp:44-56](), [src/race/race_manager.hpp:144-160]()

## World Class Hierarchy

The different game modes are implemented through a class hierarchy that extends from the base `World` class:

```mermaid
classDiagram
    World <|-- WorldWithRank
    WorldWithRank <|-- LinearWorld
    WorldWithRank <|-- ThreeStrikesBattle
    LinearWorld <|-- StandardRace
    LinearWorld <|-- FollowTheLeaderRace
    
    class World {
        #KartList m_karts
        #RaceGUIBase* m_race_gui
        #Phase m_phase
        +init()
        +reset(bool restart)
        +update(int ticks)
        +createKart()
        +isRaceOver()*
        +terminateRace()
        +moveKartAfterRescue(AbstractKart* kart)
    }
    
    class WorldWithRank {
        #std::vector~int~ m_position_index
        #std::vector~int~ m_score_for_position
        +beginSetKartPositions()
        +setKartPosition(kart_id, position)
        +endSetKartPositions()
        +getKartAtPosition(position)
    }
    
    class LinearWorld {
        #std::vector~KartInfo~ m_kart_info
        #SFXBase* m_last_lap_sfx
        +getDistanceDownTrackForKart(kart_id, bool)
        +newLap(kart_index)
        +updateRacePosition()
        #updateTrackSectors()
    }
    
    class StandardRace {
        +isRaceOver()
        +haveBonusBoxes()
        +getIdent()
        +endRaceEarly()
    }
    
    class ThreeStrikesBattle {
        #std::vector~BattleInfo~ m_kart_info
        #irr::scene::IMesh* m_tire
        +kartHit(kart_id, hitter)
        +isRaceOver()
        +updateKartRanks()
        +getIdent()
    }
    
    class FollowTheLeaderRace {
        #std::vector~float~ m_leader_intervals
        #unsigned int m_leader_hit_count
        +countdownReachedZero()
        +isRaceOver()
        +getIdent()
    }
```

Sources: [src/modes/world.hpp:87-906](), [src/modes/world_with_rank.hpp:38-108](), [src/modes/linear_world.hpp:35-223](), [src/modes/standard_race.hpp:28-45](), [src/modes/three_strikes_battle.hpp:36-154](), [src/modes/follow_the_leader.hpp:29-73]()

## Race Manager

The `RaceManager` class serves as the central coordinator for race-related activities:

```mermaid
classDiagram
    RaceManager --> World: "creates and manages"
    RaceManager --> RemoteKartInfo: "stores player karts info"
    RaceManager --> KartStatus: "tracks kart race results"
    RaceManager --> GrandPrixData: "manages in GP mode"
    
    class RaceManager {
        -MajorRaceModeType m_major_mode
        -MinorRaceModeType m_minor_mode
        -Difficulty m_difficulty
        -std::vector~RemoteKartInfo~ m_player_karts
        -std::vector~KartStatus~ m_kart_status
        -std::vector~std::string~ m_tracks
        -int m_num_karts
        -int m_num_laps
        -GrandPrixData m_grand_prix
        -bool m_reverse_track
        +startNew(bool from_overworld)
        +startNextRace()
        +exitRace()
        +setTrack(std::string)
        +setDifficulty(Difficulty)
        +setNumLaps(int)
        +getMinorMode()
        +getMajorMode()
    }
```

Sources: [src/race/race_manager.hpp:88-1167](), [src/race/race_manager.cpp:121-173](), [src/race/race_manager.cpp:386-540]()

## Race Flow and Lifecycle

The following diagram shows how a race is initiated, executed, and finalized:

```mermaid
sequenceDiagram
    participant RM as RaceManager
    participant World as World Instance
    participant GUI as RaceResultGUI
    
    RM->>RM: startNew(from_overworld)
    Note over RM: Sets up race parameters,<br/>AI karts, track selection
    RM->>RM: startNextRace()
    Note over RM: Creates appropriate<br/>World instance for selected mode
    RM->>World: init()
    Note over World: Initialize karts, track,<br/>positions, physics
    
    loop Game Loop
        RM->>World: update(ticks)
        World->>World: updateWorldSpecific()
        World->>World: checkRaceCompletion()
    end
    
    World->>World: terminateRace()
    Note over World: Finalize race results,<br/>update highscores
    World->>GUI: RaceResultGUI::push()
    GUI->>GUI: init()
    GUI->>GUI: enableAllButtons()
    
    alt Grand Prix
        GUI->>RM: Next race in GP
    else Single Race
        GUI->>RM: Restart or return to menu
    end
```

Sources: [src/race/race_manager.cpp:386-540](), [src/modes/world.cpp:155-295](), [src/modes/world.cpp:726-802](), [src/states_screens/race_result_gui.cpp:79-282](), [src/states_screens/race_result_gui.cpp:365-651]()

## Key Game Modes

### Standard Race

The standard race is the most common game mode in SuperTuxKart:

- Implemented in `StandardRace` class which extends `LinearWorld`
- Uses `CLOCK_CHRONO` (counting up) timer
- Includes a defined number of laps
- Provides bonus/item boxes for gameplay variety
- Race ends when all player karts finish
- Time Trial is a variant with no bonus boxes but zipper powerups at start

Sources: [src/modes/standard_race.cpp:28-173](), [src/modes/standard_race.hpp:18-48]()

### Follow The Leader

Follow The Leader is an elimination-based race mode:

```mermaid
flowchart TD
    Start["Race Start"] --> SetupLeader["Setup Leader Kart (position 1)"]
    SetupLeader --> StartTimer["Start Countdown Timer"]
    StartTimer --> GameLoop["Game Loop"]
    GameLoop --> UpdatePositions["Update Kart Positions"]
    UpdatePositions --> CheckTimer["Check Timer (countdownReachedZero)"]
    CheckTimer -- "Timer > 0" --> GameLoop
    CheckTimer -- "Timer = 0" --> EliminateKart["Eliminate Last Kart"]
    EliminateKart --> ResetTimer["Reset Timer (m_leader_intervals)"]
    ResetTimer --> CheckRemaining["Check Remaining Karts (isRaceOver)"]
    CheckRemaining -- "More than 2 karts" --> GameLoop
    CheckRemaining -- "Only 2 karts remain" --> EndRace["End Race"]
```

Key features:
- First kart is an AI-controlled leader
- Uses `CLOCK_COUNTDOWN` mode with periodic elimination
- Countdown timer eliminates the last-place kart when it reaches zero
- Leader intervals increase with the number of karts
- Leader being hit extends the timer (`m_leader_hit_count * LEADER_HIT_TIME`)
- Race ends when only one player kart remains (besides the leader)

Sources: [src/modes/follow_the_leader.cpp:35-384](), [src/modes/follow_the_leader.hpp:18-77]()

### Three Strikes Battle

Three Strikes Battle is a lives-based battle mode:

```mermaid
flowchart TD
    Start["Battle Start"] --> Initialize["Initialize Karts with 3 Lives"]
    Initialize --> GameLoop["Game Loop"]
    GameLoop --> CheckHits["Check for Hits (kartHit method)"]
    CheckHits -- "Kart Hit" --> ReduceLife["Reduce Life (m_kart_info[kart_id].m_lives--)"]
    ReduceLife --> VisualFeedback["Update Visual (Remove Tire)"]
    VisualFeedback --> CheckElimination["Check if Lives = 0"]
    CheckElimination -- "Lives > 0" --> UpdateRanks["updateKartRanks()"]
    CheckElimination -- "Lives = 0" --> EliminateKart["eliminateKart(kart_id)"]
    EliminateKart --> UpdateRanks
    UpdateRanks --> CheckOver["isRaceOver()"]
    CheckOver -- "Still multiple karts" --> GameLoop
    CheckOver -- "Only one kart remains" --> EndBattle["End Battle"]
```

Key features:
- Each kart starts with 3 lives (visualized as tires)
- Lives are tracked in `m_kart_info[kart_id].m_lives`
- When hit, a kart loses a life and a tire visually flies off the kart
- Karts are eliminated when all lives are lost
- Last kart standing wins
- Battle takes place in arena tracks rather than racing circuits

Sources: [src/modes/three_strikes_battle.cpp:49-600](), [src/modes/three_strikes_battle.hpp:19-155]()

## LinearWorld Core Mechanics

The `LinearWorld` class provides common functionality for racing modes:

### Lap Counting and Track Position

Each kart's race state is tracked in a `KartInfo` struct:
- Current lap (`m_finished_laps`)
- Distance along track
- Time at last lap
- Estimated finish time
- Overall distance traveled

When a kart crosses the start/finish line, `newLap()` is called which:
1. Increments lap counter (`m_kart_info[kart_index].m_finished_laps++`)
2. Updates lap timing information
3. Checks if it's the final lap to trigger special effects
4. Checks if the kart has completed the race
5. Updates fastest lap information if applicable
6. Plays appropriate sound effects and GUI messages

Sources: [src/modes/linear_world.cpp:61-573](), [src/modes/linear_world.hpp:35-223](), [src/modes/linear_world.cpp:373-573]()

### Race Position Calculation

The race positions are determined through:
1. `updateTrackSectors()`: Updates each kart's position on the track
2. `updateRacePosition()`: Sorts karts based on:
   - Number of completed laps
   - Distance traveled along the track
   - Elapsed time for tiebreakers

Sources: [src/modes/linear_world.cpp:174-296](), [src/modes/linear_world.cpp:268-384]()

## Race Results and Transitions

When a race ends (determined by mode-specific `isRaceOver()` methods), the following sequence occurs:

```mermaid
flowchart TD
    Start["terminateRace()"] --> UpdateTimes["Update finish times for all karts"]
    UpdateTimes --> UpdateHighscores["Update highscores if applicable"]
    UpdateHighscores --> SaveRaceGUI["Save current race GUI"]
    SaveRaceGUI --> ShowResults["Show RaceResultGUI"]
    ShowResults --> CheckMode["Check race mode (enableAllButtons)"]
    
    CheckMode -- "Grand Prix" --> GPOptions["Show Continue GP/Abort buttons"]
    CheckMode -- "Single Race" --> SingleOptions["Show Restart/Setup New Race buttons"]
    CheckMode -- "Feature Unlocked" --> UnlockOptions["Show Continue to see unlocked feature"]
    
    GPOptions --> PlayerChoice["Player makes choice (eventCallback)"]
    SingleOptions --> PlayerChoice
    UnlockOptions --> PlayerChoice
    
    PlayerChoice -- "Continue GP" --> NextRace["Go to next GP race"]
    PlayerChoice -- "Restart" --> RestartRace["Restart current race"]
    PlayerChoice -- "Main Menu" --> ReturnMenu["Return to main menu"]
```

Sources: [src/modes/world.cpp:726-802](), [src/states_screens/race_result_gui.cpp:79-282](), [src/states_screens/race_result_gui.cpp:229-362](), [src/states_screens/race_result_gui.cpp:365-651]()

## Game Mode Properties Comparison

The following table summarizes the key characteristics of each game mode:

| Mode | World Class | Clock Type | Bonus Boxes | Laps | End Condition | String Identifier |
|------|-------------|------------|------------|------|---------------|-------------------|
| Normal Race | StandardRace | CHRONO (up) | Yes | Yes | All players finish | IDENT_STD |
| Time Trial | StandardRace | CHRONO (up) | No | Yes | Player finishes | IDENT_TTRIAL |
| Follow The Leader | FollowTheLeaderRace | COUNTDOWN | Yes | No | One player remains | IDENT_FTL |
| Three Strikes | ThreeStrikesBattle | CHRONO (up) | Yes | No | One kart remains | IDENT_STRIKES |
| Free For All | FreeForAll | CHRONO (up) | Yes | No | Time limit reached | IDENT_FFA |
| Capture The Flag | CaptureTheFlag | CHRONO (up) | Yes | No | Score limit or time limit | IDENT_CTF |
| Soccer | SoccerWorld | CHRONO (up) | Yes | No | Score limit or time limit | IDENT_SOCCER |

Sources: [src/modes/standard_race.cpp:28-79](), [src/modes/follow_the_leader.cpp:35-226](), [src/modes/three_strikes_battle.cpp:49-490](), [src/race/race_manager.hpp:44-56](), [src/race/race_manager.hpp:93-129]()

---

# Page: Race Management

# Race Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modes/follow_the_leader.cpp
- src/modes/follow_the_leader.hpp
- src/modes/linear_world.cpp
- src/modes/linear_world.hpp
- src/modes/standard_race.cpp
- src/modes/standard_race.hpp
- src/modes/three_strikes_battle.cpp
- src/modes/three_strikes_battle.hpp
- src/modes/world.cpp
- src/modes/world.hpp
- src/modes/world_with_rank.cpp
- src/modes/world_with_rank.hpp
- src/race/race_manager.cpp
- src/race/race_manager.hpp
- src/states_screens/race_result_gui.cpp
- src/states_screens/race_result_gui.hpp

</details>



This document details the race management system in SuperTuxKart, which is responsible for controlling the race flow, tracking race progress, and handling race completion. It covers how races are initialized, managed during gameplay, and finalized with results. For information about specific race modes and their unique gameplay mechanics, see [Race and Game Modes](#3.2).

## Race Phases and Flow

A race in SuperTuxKart progresses through several well-defined phases, from initialization to results display. Understanding these phases is essential for developers working with race-related code.

```mermaid
stateDiagram-v2
    [*] --> "SETUP_PHASE"
    "SETUP_PHASE" --> "READY_PHASE": Track & karts loaded
    "READY_PHASE" --> "SET_PHASE": "Ready!" displayed
    "SET_PHASE" --> "GO_PHASE": "Set!" displayed
    "GO_PHASE" --> "RACE_PHASE": "Go!" displayed, race starts
    "RACE_PHASE" --> "DELAY_FINISH_PHASE": Race finished conditions met
    "DELAY_FINISH_PHASE" --> "FINISH_PHASE": After delay period
    "FINISH_PHASE" --> "RESULT_DISPLAY_PHASE": Race terminated
    "RESULT_DISPLAY_PHASE" --> [*]: Player exits results
    
    "RACE_PHASE" --> "IN_GAME_MENU": Pause
    "IN_GAME_MENU" --> "RACE_PHASE": Resume
```

Sources:
- [src/modes/world.cpp:340-376]()
- [src/modes/world.cpp:700-724]()
- [src/modes/world.cpp:730-802]()

### Phase Transitions

The phases progress sequentially:

1. **Setup Phase**: World is created, track and karts are loaded
2. **Ready Phase**: "Ready!" displayed in countdown
3. **Set Phase**: "Set!" displayed in countdown
4. **Go Phase**: "Go!" displayed, race starts
   - Kart brakes are released to allow movement
   - Track objects are reset
5. **Race Phase**: Main racing gameplay
6. **Delay Finish Phase**: When race finish criteria are met
7. **Finish Phase**: Race fully terminated
8. **Result Display Phase**: Race results GUI displayed

Phases are managed by the `WorldStatus` class, which the `World` class inherits from. Phases are updated during the game loop.

Sources:
- [src/modes/world.cpp:1015-1018]()
- [src/modes/world_status.hpp:104-113]()

## Race Management Components

The race management system consists of several interacting components:

```mermaid
graph TD
    RaceManager["RaceManager"]
    World["World"]
    WorldStatus["WorldStatus"]
    RaceGUI["RaceGUI"]
    Track["Track"]
    Karts["Karts"]
    
    RaceManager -- "1. creates" --> World
    RaceManager -- "2. configures" --> World
    World -- "inherits from" --> WorldStatus
    World -- "3. creates" --> RaceGUI
    World -- "4. manages" --> Karts
    World -- "5. uses" --> Track
    RaceGUI -- "6. displays status of" --> World
```

Sources:
- [src/race/race_manager.cpp:540-546]()
- [src/modes/world.cpp:155-197]()

### Component Responsibilities

1. **RaceManager** - Central configuration component that:
   - Sets race parameters (number of karts, laps, etc.)
   - Selects tracks and manages grand prix progression
   - Creates the appropriate World object for the race mode
   - Maintains race/player stats across multiple races

2. **World** (and subclasses) - Race execution component that:
   - Manages the physical race environment
   - Handles kart interactions and race logic
   - Updates race state and progress
   - Determines race completion

3. **WorldStatus** - Race state component that:
   - Manages race clock and time
   - Controls phase transitions
   - Tracks started/finished karts

4. **RaceGUI** - Race visualization component that:
   - Displays race information (time, position, etc.)
   - Shows messages to players

Sources:
- [src/race/race_manager.hpp:57-85]()
- [src/modes/world.hpp:70-85]()

## World Class Hierarchy

Different race modes are implemented through a hierarchy of World subclasses:

```mermaid
classDiagram
    class World {
        +init()
        +reset()
        +update()
        +terminateRace()
        +isRaceOver()
    }
    class WorldWithRank {
        +getKartAtPosition()
        +setKartPosition()
        +updateKartRanks()
    }
    class LinearWorld {
        +newLap()
        +getDistanceDownTrackForKart()
        +updateTrackSectors()
    }
    class StandardRace {
        +isRaceOver()
    }
    class ThreeStrikesBattle {
        +kartHit()
    }
    class FollowTheLeaderRace {
        +countdownReachedZero()
    }
    
    World <|-- WorldWithRank
    WorldWithRank <|-- LinearWorld
    LinearWorld <|-- StandardRace
    WorldWithRank <|-- ThreeStrikesBattle
    LinearWorld <|-- FollowTheLeaderRace
```

Sources:
- [src/modes/world.hpp:86-88]()
- [src/modes/world_with_rank.hpp:38-40]()
- [src/modes/linear_world.hpp:35-37]()
- [src/modes/standard_race.hpp:28-29]()
- [src/modes/three_strikes_battle.hpp:36-37]()
- [src/modes/follow_the_leader.hpp:29-30]()

## Race Initialization

The race initialization process follows these steps:

1. `RaceManager::startNew()` is called to begin a new race
2. Race parameters are set (karts, track, mode, etc.)
3. `RaceManager::startNextRace()` creates the appropriate World object
4. `World::init()` initializes the race environment:
   - Loads the track
   - Creates physics for the track
   - Initializes karts at their starting positions
   - Creates the race GUI

Sources:
- [src/race/race_manager.cpp:386-540]()
- [src/race/race_manager.cpp:546-690]()
- [src/modes/world.cpp:155-197]()

### Kart Setup Process

```mermaid
sequenceDiagram
    participant RM as RaceManager
    participant W as World
    participant K as Kart
    
    RM->>RM: startNew()
    RM->>RM: computeRandomKartList()
    RM->>W: createWorld()
    W->>W: init()
    loop for each kart
        W->>W: createKart()
        W->>K: init()
        W->>W: loadAIController() if AI
        W->>W: kartAdded()
    end
    W->>W: resetAllKarts()
```

Sources:
- [src/modes/world.cpp:200-263]()
- [src/modes/world.cpp:459-561]()

## Race Execution

During a race, the `World::update()` method is called every frame to:

1. Update track sectors for karts
2. Update kart positions
3. Update race positions
4. Check for race completion

For linear race modes, this includes:
- Lap counting
- Distance tracking
- Detection of finish line crossing

Sources:
- [src/modes/world.cpp:1006-1014]()
- [src/modes/linear_world.cpp:170-224]()

### Race Position Updates

Kart positions are determined differently based on the race mode:

- **LinearWorld**: Based on distance traveled along track
- **Battle Modes**: Based on lives/scores/time survived

The `updateRacePosition()` method recalculates positions each frame.

Sources:
- [src/modes/linear_world.cpp:225-266]()
- [src/modes/three_strikes_battle.cpp:442-472]()

## Race Termination

### Race Completion Detection

Each race mode implements its own `isRaceOver()` method to determine when a race ends:

- **StandardRace**: When all player karts finish
- **ThreeStrikesBattle**: When only one kart remains
- **FollowTheLeaderRace**: When only one kart (plus leader) remains

Sources:
- [src/modes/standard_race.cpp:36-46]()
- [src/modes/three_strikes_battle.cpp:477-491]()
- [src/modes/follow_the_leader.cpp:207-226]()

### Race Termination Process

When a race is over:

1. Final positions and times are calculated
2. Highscores are updated
3. Achievement data is processed
4. Race GUI is replaced with results GUI

Sources:
- [src/modes/world.cpp:730-802]()

```mermaid
sequenceDiagram
    participant W as World
    participant RG as RaceGUI
    participant RR as RaceResultGUI
    
    W->>W: isRaceOver() returns true
    W->>W: enterRaceOverState()
    W->>W: terminateRace()
    W->>W: updateHighscores()
    W->>W: updateAchievementDataEndRace()
    W->>RG: clearAllMessages()
    W->>RR: getInstance()
    W->>RR: setHighscore() if applicable
    W->>RR: push()
```

Sources:
- [src/modes/world.cpp:730-802]()
- [src/states_screens/race_result_gui.cpp:90-210]()

## Race Results Presentation

The `RaceResultGUI` handles displaying race results to players. It shows:

1. Final race positions
2. Race times
3. Points earned
4. Unlocked features (if any)

The GUI provides different action buttons based on:
- Current race mode (Grand Prix vs single race)
- Network status
- Whether anything was unlocked

Sources:
- [src/states_screens/race_result_gui.cpp:229-362]()

### Result Screen Transitions

```mermaid
graph TD
    RaceEnd["Race End"] --> ResultScreen["Result Screen"]
    ResultScreen --> MainMenu["Main Menu"]
    ResultScreen --> RestartRace["Restart Race"]
    ResultScreen --> NextRace["Next Race in GP"]
    ResultScreen --> UnlockScreen["Feature Unlock Screen"]
    ResultScreen --> SetupNewRace["Race Setup Screen"]
    
    UnlockScreen --> MainMenu
    UnlockScreen --> NextRace
```

Sources:
- [src/states_screens/race_result_gui.cpp:363-650]()

## Kart Finishing Times

When karts finish a race, their finish times are calculated with precision:

- For karts that cross the finish line: Interpolation determines the exact crossing time
- For karts that haven't finished when race ends: Estimated finish times are calculated

In Linear World modes, finish time estimation is based on the kart's average speed and remaining distance.

Sources:
- [src/modes/linear_world.cpp:488-526]()
- [src/modes/world.cpp:732-755]()

## Key Interactions with Other Systems

The race management system interacts with several other systems:

1. **Physics System**: Race management uses physics for kart movement and collisions
2. **Track System**: Provides track layout, checklines, and sectors for race progress tracking
3. **GUI System**: Displays race information and results
4. **Achievement System**: Updates achievements based on race performance
5. **Network System**: Synchronizes race state in multiplayer

Sources:
- [src/modes/world.cpp:195-196]()
- [src/modes/linear_world.cpp:269-297]()
- [src/modes/world.cpp:443-447]()
- [src/modes/world.cpp:777-778]()

## Highscore Management

After race completion, the highscore system is updated if:

- The race is not over a network
- There is at least one real kart (not a ghost)
- The number of laps is at least 1
- High scores are not disabled via command line

The race result GUI will display the highscore rank if the player achieved one.

Sources:
- [src/modes/world.cpp:765-776]()
- [src/states_screens/race_result_gui.cpp:791-797]()

---

# Page: Track System

# Track System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tracks/quad.cpp
- src/tracks/quad.hpp
- src/tracks/track.cpp
- src/tracks/track.hpp

</details>



The Track System is responsible for loading, managing, and rendering the racing environments in SuperTuxKart. This system handles everything from reading track files and building 3D scenes to creating physics objects and managing track-specific gameplay elements. This page documents the core components of the track system and how they interact with other game systems.

For information about specific track objects and their properties, see [Track Objects](#3.3.1).

## 1. Track System Overview

The Track System serves as the foundation for all gameplay environments in SuperTuxKart. It provides the infrastructure for:

1. Loading track data from files
2. Creating visual representations of tracks
3. Building physics models for collision detection
4. Managing track-specific objects and properties
5. Supporting navigation for AI karts
6. Implementing special track types (race tracks, arenas, etc.)

```mermaid
graph TD
    subgraph "Track System Components"
        Track["Track Class"]
        Quads["Quads & Drive Graph"]
        Physics["Physics Representation"]
        Objects["Track Objects"]
        Checkpoints["Checkpoints System"]
        Items["Items System"]
    end

    Track --> Quads
    Track --> Physics
    Track --> Objects
    Track --> Checkpoints
    Track --> Items

    subgraph "External Systems"
        Graphics["Graphics System"]
        Physics2["Physics System"]
        AI["AI System"]
        Items2["Item Management"]
    end

    Track -.-> Graphics
    Physics -.-> Physics2
    Quads -.-> AI
    Objects -.-> Graphics
    Objects -.-> Physics2
    Items -.-> Items2
```

Sources: [src/tracks/track.hpp:112-760](), [src/tracks/track.cpp:110-520]()

## 2. The Track Class

The `Track` class is the central component of the track system. It represents a complete racing environment and manages all track-related data and functionality.

### 2.1 Track Properties

Each track in SuperTuxKart has the following key properties:

| Property | Description |
|----------|-------------|
| Name | Display name of the track |
| Identifier | Unique identifier (directory name) |
| Designer | Name of the track creator |
| Groups | Categories the track belongs to |
| Type | Race track, arena, soccer field, etc. |
| Music | Background music files |
| Number of laps | Default number of laps for racing |
| Gravity | Track-specific gravity value |
| Reverse | Whether the track can be driven in reverse |

A track also stores environment properties like fog, ambient lighting, bloom effects, and shadows that define the visual atmosphere.

Sources: [src/tracks/track.hpp:123-187](), [src/tracks/track.cpp:523-543]()

### 2.2 Track Loading Process

Loading a track involves several steps:

```mermaid
sequenceDiagram
    participant Game as Game Logic
    participant Track as Track Class
    participant FileSystem as File Manager
    participant Model as Model Loading
    participant Physics as Physics System
    
    Game->>Track: "Create Track(filename)"
    Track->>FileSystem: "Load track.xml"
    FileSystem-->>Track: "Track metadata"
    
    Track->>FileSystem: "Load track model"
    FileSystem-->>Model: "Model data"
    Model-->>Track: "Scene nodes"
    
    Track->>Track: "Load drive graph"
    Track->>Track: "Load checkpoints"
    
    Track->>Physics: "Create physics model"
    
    Track-->>Game: "Ready"
```

The main loading steps include:

1. Parsing the track's XML configuration file
2. Loading the track model and materials
3. Setting up the scene graph
4. Creating the physics representation
5. Loading navigation data (drive graphs)
6. Setting up checkpoints and other track-specific objects

Sources: [src/tracks/track.cpp:115-191](), [src/tracks/track.cpp:523-647](), [src/tracks/track.cpp:1242-1326]()

## 3. Physics Model

The track system creates a physics model used for collision detection and kart interaction with the environment. This is handled through the `TriangleMesh` class, which builds a collision model from the track's visual geometry.

### 3.1 Physics Conversion

The track's 3D models are converted into physics triangles through the `convertTrackToBullet` method:

```mermaid
flowchart TD
    A["Start Physics Conversion"] --> B["Create TriangleMesh objects"]
    B --> C["Convert main track model"]
    C --> D["Convert objects"]
    D --> E["Convert physics-only nodes"]
    E --> F["Create physical body"]
    F --> G["Complete"]
    
    subgraph "Conversion Process"
        C1["Extract triangles from mesh"] --> C2["Apply transformations"]
        C2 --> C3["Add to TriangleMesh"]
    end

    C --- C1
```

The created physics model allows for:
- Kart collision with the track
- Height detection for gravity and ground effects
- Special surface properties (like slippery ice or mud)

Sources: [src/tracks/track.cpp:846-934](), [src/tracks/track.cpp:939-1192]()

## 4. Navigation System with Quads

The track system uses a "quad" system for AI navigation, checkpoints, and track logic. Quads are quadrilateral areas that form the driveline of the track.

### 4.1 Quad Structure

```mermaid
classDiagram
    class Quad {
        -Vec3 m_p[4]
        -Vec3 m_center
        -Vec3 m_normal
        -int m_index
        -float m_min_height
        -float m_max_height
        +pointInside(Vec3 point, bool ignore_vertical)
        +getNormal()
        +getCenter()
    }
    
    Quad <|-- DriveNode
    Quad <|-- CheckLine
    
    class DriveNode {
        -int m_successor[4]
        -int m_predecessor[4]
        -float m_distance_to_next
        +getSuccessor(int i)
        +getPredecessor(int i)
    }
```

Each quad represents a section of the track and stores:
- Four corner vertices
- A center point (used by AI)
- A normal vector
- Height range information
- Connectivity information to other quads

Sources: [src/tracks/quad.hpp:37-132](), [src/tracks/quad.cpp:29-143]()

### 4.2 Drive Graph and Arena Graph

The track system uses different graph types depending on the track type:

1. **DriveGraph**: Used for regular race tracks, provides a directed graph of connected quads forming a driveline for AI to follow.

2. **ArenaGraph**: Used for battle arenas and soccer fields, provides a mesh-like graph for AI navigation in open areas.

The graphs are loaded from XML files specified in the track configuration.

Sources: [src/tracks/track.cpp:739-770](), [src/tracks/track.cpp:797-829]()

## 5. Track Types

SuperTuxKart supports several types of tracks, each with specific behaviors and configurations:

| Track Type | Description | Special Features |
|------------|-------------|------------------|
| Race Track | Standard racing tracks | Lap counting, checkpoints |
| Arena | Battle mode arenas | Open space, item boxes |
| Soccer Field | For soccer mode | Goals, ball physics |
| CTF (Capture The Flag) | For capture the flag mode | Flag locations |
| Cutscene | For story mode cutscenes | Camera paths |

The track type influences:
- Navigation system used (drive graph vs. arena graph)
- Default gameplay settings (laps, auto-rescue)
- Available game modes
- Physics behaviors

Sources: [src/tracks/track.hpp:225-235](), [src/tracks/track.cpp:569-598]()

## 6. Track Objects and Management

Tracks contain various objects managed by the `TrackObjectManager` class:

```mermaid
graph TD
    subgraph "Track Object Hierarchy"
        TrackObjectManager["TrackObjectManager"] --> PhysicalObjects["Physical Objects"]
        TrackObjectManager --> AnimatedObjects["Animated Objects"]
        TrackObjectManager --> VisualObjects["Visual Objects"]
        TrackObjectManager --> SpecialObjects["Special Objects<br>(Checkpoints, Items)"]
    end
    
    PhysicalObjects --> Physics["Physics System"]
    AnimatedObjects --> Animation["Animation System"]
    VisualObjects --> Rendering["Rendering System"]
    SpecialObjects --> GameLogic["Game Logic"]
```

Objects in the track can be:
1. **Static visual objects**: Just for display
2. **Physical objects**: Have collision properties
3. **Animated objects**: Animated visuals or physics
4. **Special objects**: Like checkpoints, start positions, or item boxes

The track system loads these objects during track initialization and manages their lifecycle.

Sources: [src/tracks/track.hpp:284](), [src/tracks/track.cpp:345-369]()

## 7. Minimap System

Each track generates a minimap for in-game display. The minimap system:

1. Creates a render target based on the track geometry
2. Maps 3D world coordinates to 2D minimap coordinates
3. Updates positions of karts and items on the minimap

```mermaid
flowchart TD
    A["Load Track"] --> B["Create Minimap Render Target"]
    B --> C["Render Track to Texture"]
    C --> D["Set Minimap Scale"]
    
    E["During Gameplay"] --> F["Map World Position to Minimap"]
    F --> G["Draw Karts and Items"]
```

The minimap uses the track's graph structure to create a 2D representation of the racing surface.

Sources: [src/tracks/track.cpp:1196-1235](), [src/tracks/track.cpp:831-844]()

## 8. Track System Integration

The Track System integrates with multiple other systems in SuperTuxKart:

1. **Graphics System**: The track provides visual elements to be rendered
2. **Physics System**: The track's collision mesh is used for physics simulation
3. **AI System**: The track's drive graph is used for AI navigation
4. **Item System**: The track defines item locations and behaviors
5. **Race Management**: The track provides checkpoints and lap counting

This integration makes the Track System one of the central components in SuperTuxKart's architecture.

Sources: [src/tracks/track.hpp:459-504](), [src/tracks/track.cpp:310-458]()

## 9. Conclusion

The Track System is a complex component that ties together many aspects of SuperTuxKart gameplay. It provides both the visual environment and the underlying data structures that enable racing, battle modes, and other gameplay features.

Understanding the Track System is essential for developers working on track creation, physics integration, or AI behavior in SuperTuxKart.

---

# Page: Track Objects

# Track Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/physics/physical_object.cpp
- src/physics/physical_object.hpp
- src/physics/physics.cpp
- src/scriptengine/aswrappedcall.hpp
- src/scriptengine/script_audio.cpp
- src/scriptengine/script_challenges.cpp
- src/scriptengine/script_engine.cpp
- src/scriptengine/script_engine.hpp
- src/scriptengine/script_gui.cpp
- src/scriptengine/script_kart.cpp
- src/scriptengine/script_kart.hpp
- src/scriptengine/script_physics.cpp
- src/scriptengine/script_physics.hpp
- src/scriptengine/script_track.cpp
- src/scriptengine/script_track.hpp
- src/scriptengine/script_utils.cpp
- src/scriptengine/scriptvec3.cpp
- src/scriptengine/scriptvec3.hpp
- src/tracks/quad.cpp
- src/tracks/quad.hpp
- src/tracks/track.cpp
- src/tracks/track.hpp
- src/tracks/track_object.cpp
- src/tracks/track_object.hpp
- src/tracks/track_object_manager.cpp
- src/tracks/track_object_manager.hpp
- src/tracks/track_object_presentation.cpp
- src/tracks/track_object_presentation.hpp

</details>



Track objects are a fundamental component of the SuperTuxKart track system, representing all interactive and decorative elements placed on a track. This document explains how track objects are structured, managed, and interacted with in the game code.

For information about the broader track system, see [Track System](#3.3). For details about track physics, see [Physics System](#2.1.1).

## 1. Track Object Overview

Track objects encompass everything from decorative scenery to interactive elements that affect gameplay. They can range from simple static meshes for visual enhancement to complex objects with physical properties that interact with karts. 

The track object system consists of three main components:

1. **Presentation** - How the object is rendered visually or aurally
2. **Physical properties** - How the object interacts with the physics system
3. **Behavioral logic** - How the object responds to events through scripting

```mermaid
graph TD
    subgraph "Track Object System"
        TO["TrackObject"] --> TP["TrackObjectPresentation"]
        TO --> PO["PhysicalObject"]
        TO --> SC["Scripting"]
        
        TP --> TPM["Mesh Presentation"]
        TP --> TPS["Sound Presentation"]
        TP --> TPL["Light Presentation"]
        TP --> TPP["Particle Presentation"]
        TP --> TPO["Other Presentations"]
        
        PO --> PC["Collision Shape"]
        PO --> PP["Physical Properties"]
        
        SC --> SE["Script Events"]
        SC --> SA["Script Actions"]
    end
```

Sources: [src/tracks/track_object.hpp](). [src/tracks/track_object_presentation.hpp](). [src/physics/physical_object.hpp]().

## 2. Track Object Classes

### 2.1 Core Classes

The track object system is built around several key classes:

| Class | Purpose |
|-------|---------|
| `TrackObject` | Main container class for all track objects |
| `TrackObjectPresentation` | Base class for visual/audio representations |
| `PhysicalObject` | Handles physics and collision |
| `TrackObjectManager` | Manages all track objects in a track |

Each track object is composed of at least a presentation component, with optional physical and scripting components.

Sources: [src/tracks/track_object.hpp:55-371](). [src/tracks/track_object_presentation.hpp:59-122](). [src/physics/physical_object.hpp:38-276]().

### 2.2 Class Hierarchy

```mermaid
classDiagram
    class TrackObject {
        -TrackObjectPresentation* m_presentation
        -PhysicalObject* m_physical_object
        -ThreeDAnimation* m_animator
        +update(float dt)
        +updateGraphics(float dt)
        +reset()
        +setEnabled(bool)
    }
    
    class TrackObjectPresentation {
        <<abstract>>
        #core::vector3df m_init_xyz
        #core::vector3df m_init_hpr
        #core::vector3df m_init_scale
        +reset()
        +updateGraphics(float dt)
        +setEnable(bool)
    }
    
    class TrackObjectPresentationSceneNode {
        #scene::ISceneNode* m_node
        +getPosition()
        +getRotation()
        +getScale()
    }
    
    class PhysicalObject {
        -BodyTypes m_body_type
        -btCollisionShape* m_shape
        -btRigidBody* m_body
        +reset()
        +update(float dt)
        +castRay()
    }
    
    TrackObjectPresentation <|-- TrackObjectPresentationSceneNode
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationMesh
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationEmpty
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationLOD
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationLibraryNode
    
    TrackObjectPresentation <|-- TrackObjectPresentationSound
    TrackObjectPresentation <|-- TrackObjectPresentationParticles
    TrackObjectPresentation <|-- TrackObjectPresentationLight
    
    TrackObject *-- TrackObjectPresentation
    TrackObject *-- PhysicalObject
    TrackObject *-- ThreeDAnimation
```

Sources: [src/tracks/track_object.hpp:55-371](). [src/tracks/track_object_presentation.hpp:59-371](). [src/tracks/track_object_presentation.cpp:63-146]().

## 3. Track Object Presentations

The presentation component determines how a track object is displayed or heard in the game. SuperTuxKart provides several presentation types:

### 3.1 Visual Presentations

| Presentation Type | Purpose |
|-------------------|---------|
| `TrackObjectPresentationMesh` | Standard 3D model presentation |
| `TrackObjectPresentationLOD` | Level-of-detail model (different detail levels based on distance) |
| `TrackObjectPresentationEmpty` | Empty scene node (often used as a container or pivot) |
| `TrackObjectPresentationLibraryNode` | Reusable collection of objects |
| `TrackObjectPresentationParticles` | Particle effects like fire, smoke, etc. |
| `TrackObjectPresentationLight` | Light source |
| `TrackObjectPresentationBillboard` | 2D sprite that always faces the camera |

### 3.2 Audio Presentations

| Presentation Type | Purpose |
|-------------------|---------|
| `TrackObjectPresentationSound` | Positional sound emitter |

### 3.3 Specialized Presentations

| Presentation Type | Purpose |
|-------------------|---------|
| `TrackObjectPresentationActionTrigger` | Invisible trigger area for scripts |

Sources: [src/tracks/track_object_presentation.cpp:63-727](). [src/tracks/track_object_presentation.hpp:129-714]().

## 4. Physical Objects

Track objects can have physical properties that enable them to interact with karts and other physical objects in the game. The `PhysicalObject` class manages these interactions through Bullet Physics.

### 4.1 Collision Shapes

Physical objects can have different collision shapes:

```mermaid
graph TD
    subgraph "Collision Shapes"
        CS["BodyTypes"] --> SPH["MP_SPHERE"]
        CS --> BOX["MP_BOX"]
        CS --> CYL["MP_CYLINDER_X/Y/Z"]
        CS --> CON["MP_CONE_X/Y/Z"]
        CS --> EXA["MP_EXACT"]
    end
```

The collision shape is selected based on the object's purpose and performance requirements. Simple shapes like boxes and spheres are more efficient, while exact shapes provide more accurate collision detection at a higher performance cost.

### 4.2 Physical Properties

The `PhysicalObject::Settings` struct defines the physical properties of an object:

| Property | Purpose |
|----------|---------|
| `m_body_type` | Collision shape type |
| `m_mass` | Mass of the object (affects physics) |
| `m_radius` | Radius for spherical shapes |
| `m_height` | Height for cylindrical/conical shapes |
| `m_friction` | Surface friction |
| `m_restitution` | Bounciness |
| `m_linear_factor` | Constraints on linear movement |
| `m_angular_factor` | Constraints on rotation |
| `m_crash_reset` | Whether collision causes kart reset |
| `m_knock_kart` | Whether collision knocks karts |
| `m_flatten_kart` | Whether collision flattens karts |

Sources: [src/physics/physical_object.cpp:57-130](). [src/physics/physical_object.hpp:38-276]().

## 5. Track Object Management

Track objects are managed through the `TrackObjectManager` class, which maintains collections of all track objects and provides interfaces for interacting with them.

### 5.1 Object Creation Flow

```mermaid
sequenceDiagram
    participant XML as "XML Node"
    participant TOM as "TrackObjectManager"
    participant TO as "TrackObject"
    participant TOP as "TrackObjectPresentation"
    participant PO as "PhysicalObject"
    
    XML->>TOM: add(XMLNode)
    TOM->>TO: new TrackObject(XMLNode)
    TO->>TOP: createPresentation(XMLNode)
    alt Has physics
        TO->>PO: createPhysicalObject(XMLNode)
    end
    TO-->>TOM: Return object
    TOM->>TOM: m_all_objects.push_back(obj)
    alt Is driveable
        TOM->>TOM: m_driveable_objects.push_back(obj)
    end
```

The `TrackObjectManager` is responsible for:
- Loading objects from XML definitions
- Maintaining lists of all objects and driveable objects
- Updating objects during gameplay
- Handling casting of rays for collision detection
- Managing explosions and other physics interactions

Sources: [src/tracks/track_object_manager.cpp:35-280](). [src/tracks/track_object_manager.hpp:38-82]().

### 5.2 Object Lifecycles

Track objects go through several lifecycle stages:

1. **Creation** - Objects are created from XML definitions
2. **Initialization** - Objects are initialized when the track loads
3. **Update** - Objects are updated each frame (graphics) and physics step
4. **Reset** - Objects are reset when the race is reset
5. **Cleanup** - Objects are cleaned up when the track is unloaded

Sources: [src/tracks/track_object.cpp:54-209](). [src/tracks/track_object_manager.cpp:67-115]().

## 6. Physics Interactions

Physical track objects can interact with karts and other objects through the physics system.

### 6.1 Collision Detection

The `PhysicalObject` class uses Bullet Physics for collision detection and response. Each physical object has:

- A collision shape (`btCollisionShape`)
- A rigid body (`btRigidBody`)
- A motion state (`btMotionState`)

When a kart collides with a physical object, the physics system handles the collision and triggers any scripted responses.

### 6.2 Collision Response Types

Track objects can respond to collisions in several ways:

| Response | Effect |
|----------|--------|
| `crash_reset` | Causes the kart to be reset (e.g., falling off the track) |
| `explode` | Creates an explosion that affects the kart |
| `flatten` | Flattens the kart temporarily |
| `script` | Executes a custom script |

Sources: [src/physics/physical_object.cpp:142-569](). [src/physics/physics.cpp:160-269]().

## 7. Scripting Integration

Track objects can be controlled and manipulated through the game's scripting system, allowing for dynamic behaviors and interactions.

### 7.1 Script Callbacks

Objects can trigger script callbacks on certain events:

| Event | Callback |
|-------|----------|
| Kart collision | `m_on_kart_collision` |
| Item collision | `m_on_item_collision` |
| Proximity | Play-when-near trigger |
| Visibility | Conditional visibility |

### 7.2 Scripting Interface

The scripting engine provides several functions for interacting with track objects:

```mermaid
graph TD
    subgraph "Scripting Interface"
        SE["ScriptEngine"] --> GT["getTrackObject()"]
        SE --> GTL["getTrackObjectList()"]
        SE --> CT["createTrigger()"]
        SE --> STR["setTriggerReenableTimeout()"]
        
        GT --> TO["TrackObject"]
        TO --> GP["getPosition()"]
        TO --> GR["getRotation()"]
        TO --> GM["getMesh()"]
        TO --> SE2["setEnabled()"]
    end
```

These functions allow scripts to:
- Find track objects by ID
- Create new triggers
- Manipulate object properties
- Control object visibility
- React to game events

Sources: [src/scriptengine/script_track.cpp:75-248](). [src/scriptengine/script_engine.cpp:227-272]().

## 8. Examples of Track Objects

Here are examples of common track objects:

### 8.1 Static Decorative Objects

Simple models that provide visual enhancement without physics, such as trees, rocks, buildings.

### 8.2 Interactive Physical Objects

Objects with physical properties that interact with karts, such as:
- Movable barriers
- Destructible objects
- Bounce pads
- Special surfaces (ice, mud, etc.)

### 8.3 Special Effect Objects

Objects that create visual or audio effects:
- Particle emitters (fire, water, smoke)
- Light sources
- Sound emitters
- Weather effects

### 8.4 Scripted Objects

Objects with custom scripted behaviors:
- Moving platforms
- Triggers for events
- Animated sequences
- Interactive elements

Sources: [src/tracks/track_object.cpp:53-115](). [src/tracks/track_object_presentation.cpp:161-726]().

## 9. Integration with Track System

Track objects are an integral part of the track system in SuperTuxKart:

```mermaid
graph TD
    subgraph "Track System"
        T["Track"] --> TOM["TrackObjectManager"]
        T --> CM["CheckManager"]
        T --> G["Graph/Driveline"]
        
        TOM --> TO1["TrackObject"]
        TOM --> TO2["TrackObject"]
        TOM --> TO3["..."]
        
        CM --> CTR["CheckTrigger"]
        CTR --> TOP["TrackObjectPresentationActionTrigger"]
    end
```

The Track class maintains a TrackObjectManager, which manages all the track objects. The track loading process creates track objects from the track's XML files and adds them to the manager.

Sources: [src/tracks/track.cpp:368-376](). [src/tracks/track.hpp:274-384]().

## 10. Creating Custom Track Objects

Track objects are defined in XML files, typically in the track's directory. The basic structure for a track object is:

```xml
<object id="example_object" type="mesh" xyz="0,0,0" hpr="0,0,0" scale="1,1,1" 
        model="example.spm" interaction="physics">
    <physics body-type="box" mass="10.0" friction="0.5" restitution="0.1" 
             crash-reset="false" explode="false" flatten="false"/>
</object>
```

Key attributes include:
- `id` - Unique identifier for the object
- `type` - Object type (mesh, sound, light, etc.)
- `xyz` - Position
- `hpr` - Rotation (heading, pitch, roll)
- `scale` - Scale
- `model` - 3D model file (for mesh objects)
- `interaction` - Physics interaction type

For physics objects, additional parameters define the physical properties.

Sources: [src/tracks/track_object.cpp:96-207](). [src/physics/physical_object.cpp:57-130]().

## 11. Performance Considerations

When working with track objects, consider these performance implications:

1. **Physics objects** are more computationally expensive than purely visual objects
2. **Complex collision shapes** (MP_EXACT) are more expensive than simple shapes
3. **LOD objects** can improve performance by reducing detail at distance
4. **Particle effects** can be performance-intensive
5. **Scripted objects** with frequent updates may impact performance

For optimal performance, use the simplest representation that meets your needs.

Sources: [src/physics/physical_object.cpp:238-326](). [src/tracks/track_object_presentation.cpp:358-396]().

---

# Page: Items and Power-ups

# Items and Power-ups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/powerup.xml
- src/items/attachment.cpp
- src/items/attachment.hpp
- src/items/attachment_manager.cpp
- src/items/attachment_manager.hpp
- src/items/attachment_plugin.hpp
- src/items/bowling.cpp
- src/items/bowling.hpp
- src/items/cake.cpp
- src/items/cake.hpp
- src/items/flyable.cpp
- src/items/flyable.hpp
- src/items/plunger.cpp
- src/items/plunger.hpp
- src/items/powerup.cpp
- src/items/powerup.hpp
- src/items/powerup_manager.cpp
- src/items/powerup_manager.hpp
- src/items/rubber_ball.cpp
- src/items/rubber_ball.hpp
- src/items/rubber_band.cpp
- src/items/rubber_band.hpp
- src/items/swatter.cpp
- src/items/swatter.hpp
- src/tracks/track_sector.cpp
- src/tracks/track_sector.hpp

</details>



This document describes the items and power-ups system in SuperTuxKart. It covers how items are collected, stored, used by karts, and the mechanics of projectiles, attachments, and other item effects. For information on item boxes and their placement in the track, see the Track System documentation in [Track System](#3.3).

## Overview

The items and power-ups system in SuperTuxKart consists of several interconnected components that work together to create the various gameplay effects that players experience during races.

### Core Components

```mermaid
classDiagram
    class PowerupManager {
        +PowerupType enum
        +getPowerupType(string)
        +getRandomPowerup(int, int*, uint64_t)
        +getIcon(PowerupType)
    }
    
    class Powerup {
        -PowerupType m_type
        -int m_number
        -AbstractKart* m_kart
        +set(PowerupType, int)
        +use()
        +hitBonusBox(ItemState&)
    }
    
    class Attachment {
        -AttachmentType m_type
        -AbstractKart* m_kart
        -AttachmentPlugin* m_plugin
        +set(AttachmentType, int, AbstractKart*)
        +update(int)
        +clear()
    }
    
    class Flyable {
        -float m_speed
        -AbstractKart* m_owner
        -bool m_has_hit_something
        +updateAndDelete(int)
        +hit(AbstractKart*, PhysicalObject*)
        +explode(AbstractKart*, PhysicalObject*, bool)
    }
    
    AbstractKart --> "1" Powerup : has
    AbstractKart --> "1" Attachment : has
    PowerupManager -- Powerup : uses
    Flyable <|-- Cake
    Flyable <|-- Bowling
    Flyable <|-- RubberBall
    Flyable <|-- Plunger
    AttachmentPlugin <|-- Swatter
    Attachment --> AttachmentPlugin : may have
```

Sources: [src/items/powerup_manager.hpp:77-251](). [src/items/powerup.hpp](). [src/items/attachment.hpp:51-76](). [src/items/flyable.hpp:48-102]().

## PowerupManager

The PowerupManager is a singleton that handles loading and managing all powerup-related assets and determining which items karts receive when collecting bonus boxes.

### Item Distribution System

When a kart collects a bonus box, the PowerupManager uses a weighted random selection based on the kart's current race position to determine which item it receives.

```mermaid
flowchart TD
    BonusBox["Kart hits Bonus Box"]
    PM["PowerupManager"]
    WD["WeightsData:
    - Race mode specific
    - Position specific"]
    POS["Kart's position"]
    RNG["Random number"]
    ITEM["Selected item"]
    KART["Add to kart's powerup inventory"]
    
    BonusBox --> PM
    PM --> WD
    POS --> WD
    WD --> RNG
    RNG --> ITEM
    ITEM --> KART
```

The weight system is designed to give more powerful items to karts in lower positions, creating a balancing mechanic that helps trailing players catch up.

Sources: [src/items/powerup_manager.cpp:512-602](). [data/powerup.xml:98-152]().

### Weight Configuration

Item probabilities are configured in `powerup.xml` with different weighting lists for various race modes and number of karts. The file defines weights for both single and triple item variants:

```xml
<weight single  ="130     80   260    75      230      60     165     0     0     0"
        multi   ="  0      0     0     0        0       0       0     0     0     0" />
<!-- order: bubblegum cake bowling zipper plunger switch swatter rubber para anvil -->
```

This configuration system allows fine-tuning of item distribution based on race conditions and kart position.

Sources: [data/powerup.xml:158-168](). [src/items/powerup_manager.cpp:179-199]().

## Powerup Class

The Powerup class manages items that a kart has collected. Each kart has exactly one Powerup instance, which stores:

- The current powerup type (`m_type`)
- Number of items available (`m_number`)
- Sound effects to play when used

### Available Powerup Types

The available powerup types are defined in `PowerupManager::PowerupType`:

| Powerup Type | Description | Effect |
|--------------|-------------|--------|
| `POWERUP_NOTHING` | No powerup | - |
| `POWERUP_BUBBLEGUM` | Bubblegum | Can be dropped to slow karts or used as a shield |
| `POWERUP_CAKE` | Cake | Projectile that follows a parabolic trajectory |
| `POWERUP_BOWLING` | Bowling Ball | Rolls along the ground and can hit multiple karts |
| `POWERUP_ZIPPER` | Zipper | Gives the kart a speed boost |
| `POWERUP_PLUNGER` | Plunger | Blocks view of hit kart or creates a rubber band |
| `POWERUP_SWITCH` | Item Switch | Swaps all item boxes on the track |
| `POWERUP_SWATTER` | Swatter | Can hit nearby karts or defend against projectiles |
| `POWERUP_RUBBERBALL` | Rubber Ball | Homes in on the leading kart |
| `POWERUP_PARACHUTE` | Parachute | Slows down karts in front |
| `POWERUP_ANVIL` | Anvil | Slows down the leading kart |

Sources: [src/items/powerup_manager.hpp:110-121](). [src/items/powerup.cpp:287-493]().

### Using Powerups

When a player triggers a powerup, the `Powerup::use()` method:

1. Decrements the number of items
2. Activates the appropriate sound effect
3. Performs the action associated with the powerup type

Different powerups have different actions when used:
- Projectiles (cake, bowling, rubber ball, plunger) create a Flyable object
- Attachments (swatter, bubblegum shield) set an Attachment
- Global effects (switch, parachute, anvil) affect other karts directly

Sources: [src/items/powerup.cpp:251-500]().

## Attachment System

The Attachment system handles items attached to karts that affect their behavior or appearance. These can be beneficial (like the bubblegum shield) or detrimental (like the bomb or anvil).

```mermaid
classDiagram
    class Attachment {
        -AttachmentType m_type
        -AbstractKart* m_kart
        -int16_t m_ticks_left
        -scene::IAnimatedMeshSceneNode* m_node
        +set(AttachmentType, int, AbstractKart*)
        +update(int)
        +clear()
        +updateGraphics(float)
    }
    
    class AttachmentPlugin {
        <<abstract>>
        +updateGraphics(float)
        +updateAndTestFinished()
        +saveState(BareNetworkString*)
        +restoreState(BareNetworkString*)
    }
    
    class Swatter {
        -AbstractKart* m_closest_kart
        -AnimationPhase m_animation_phase
        -bool m_discard_now
        +pointToTarget()
        +squashThingsAround()
        +chooseTarget()
    }
    
    Attachment --> "0..1" AttachmentPlugin : m_plugin
    AttachmentPlugin <|-- Swatter
```

Sources: [src/items/attachment.hpp:51-76](). [src/items/attachment_plugin.hpp:34-69](). [src/items/swatter.hpp:50-110]().

### Attachment Types

The available attachment types are defined in `Attachment::AttachmentType`:

| Attachment Type | Effect | Duration |
|-----------------|--------|----------|
| `ATTACH_PARACHUTE` | Slows down the kart | Medium |
| `ATTACH_ANVIL` | Makes the kart heavier and slower | Medium |
| `ATTACH_BOMB` | Explodes after a set time, can be passed to other karts | Short |
| `ATTACH_SWATTER` | Can hit nearby karts or remove bombs | Medium |
| `ATTACH_BUBBLEGUM_SHIELD` | Protects against one hit | Long |
| `ATTACH_NOLOK_BUBBLEGUM_SHIELD` | Special bubblegum shield for Nolok | Long |
| `ATTACH_NOTHING` | No attachment | - |

Sources: [src/items/attachment.hpp:57-76](). [src/items/attachment.cpp:462-566]().

### Attachment Effects

Attachments affect karts in various ways:

- **Parachute**: Deploys behind the kart, increasing air resistance and slowing it down
- **Anvil**: Drops on the kart, increasing weight and reducing max speed
- **Bomb**: Ticks down until explosion, can be passed to another kart through collision
- **Swatter**: Can hit nearby karts or remove bombs from the kart
- **Bubblegum Shield**: Orbits the kart, protecting against one hit

Sources: [src/items/attachment.cpp:462-566](). [src/items/attachment.cpp:116-172]().

## Flyable System

The Flyable class is the base for all projectile items that can be fired by karts. It handles physics, collision detection, and interactions with karts and objects.

```mermaid
classDiagram
    class Flyable {
        -AbstractKart* m_owner
        -PowerupManager::PowerupType m_type
        -float m_speed
        -bool m_has_hit_something
        -btCollisionShape* m_shape
        +updateAndDelete(int)
        +hit(AbstractKart*, PhysicalObject*)
        +explode(AbstractKart*, PhysicalObject*, bool)
        +onFireFlyable()
    }
    
    class Cake {
        -AbstractKart* m_target
        +init(XMLNode, IMesh*)
    }
    
    class Bowling {
        -bool m_has_hit_kart
        -SFXBase* m_roll_sfx
        +init(XMLNode, IMesh*)
    }
    
    class RubberBall {
        -AbstractKart* m_target
        -bool m_aiming_at_target
        -Vec3 m_control_points[4]
        -bool m_fast_ping
        +updatePosition()
        +moveTowardsTarget(Vec3*, int)
    }
    
    class Plunger {
        -bool m_reverse_mode
        -RubberBand* m_rubber_band
        -bool m_has_locally_played_sound
        +hit(AbstractKart*, PhysicalObject*)
        +hitTrack()
    }
    
    Flyable <|-- Cake
    Flyable <|-- Bowling
    Flyable <|-- RubberBall
    Flyable <|-- Plunger
    Plunger --> "0..1" RubberBand : has
```

Sources: [src/items/flyable.hpp:48-102](). [src/items/cake.hpp:43-75](). [src/items/bowling.hpp:36-56](). [src/items/rubber_ball.hpp:34-297](). [src/items/plunger.hpp:22-60]().

### Flyable Lifecycle

The lifecycle of a flyable item follows these stages:

```mermaid
stateDiagram-v2
    [*] --> Created: Powerup used
    Created --> Flying: onFireFlyable()
    Flying --> Homing: For tracking items
    Flying --> Falling: For gravity-affected items
    Homing --> Hit: hit()
    Falling --> Hit: hit()
    Flying --> Hit: hit()
    Hit --> Explode: explode()
    Hit --> [*]: For non-explosive items
    Explode --> [*]
```

Sources: [src/items/flyable.cpp:126-190](). [src/items/flyable.cpp:426-562]().

### Common Flyable Mechanics

All flyables share common mechanics:
- Physics-based movement with adjustable speed, weight, and gravity
- Owner immunity to prevent hitting the firing kart
- Collision detection with karts and physical objects
- Hit effects when striking targets
- Ability to adjust trajectory based on terrain

Sources: [src/items/flyable.cpp:250-317](). [src/items/flyable.cpp:532-546]().

## Specific Item Mechanics

### RubberBall

The RubberBall is the most sophisticated flyable with complex targeting and movement:

```mermaid
flowchart TD
    FIRE["Fire RubberBall"]
    TARGET["Select target
    (leading kart)"]
    INIT["Initialize control points
    using drive graph"]
    UPDATE["Update position"]
    DIST["Check distance to target"]
    INTER["Interpolate along
    track spline"]
    DIRECT["Direct aiming at target"]
    HIT["Hit target"]
    
    FIRE --> TARGET
    TARGET --> INIT
    INIT --> UPDATE
    UPDATE --> DIST
    DIST -- "Far" --> INTER
    INTER --> UPDATE
    DIST -- "Close" --> DIRECT
    DIRECT --> HIT
```

Key features:
1. **Target Selection**: Automatically targets the leading kart
2. **Track Following**: Uses the drive graph to navigate along the track
3. **Bouncing**: Bounces as it moves for visual effect
4. **Dynamic Speed**: Moves faster when further from the target
5. **Direct Targeting**: Switches to direct targeting when close to the target

Sources: [src/items/rubber_ball.cpp:64-141](). [src/items/rubber_ball.cpp:238-268](). [src/items/rubber_ball.cpp:608-633]().

### Plunger and RubberBand

The plunger has two operating modes:
1. **Direct Hit**: When hitting a kart, it blocks their view temporarily
2. **RubberBand**: When hitting terrain or objects, it creates a rubber band connecting back to the firing kart

```mermaid
flowchart TD
    FIRE["Fire Plunger"]
    HIT["Plunger hits something"]
    KART["Hit a kart?"]
    BLOCK["Block kart's view"]
    BAND["Create RubberBand"]
    PULL["Apply pulling force
    to firing kart"]
    END["Band snaps or expires"]
    
    FIRE --> HIT
    HIT --> KART
    KART -- "Yes" --> BLOCK
    KART -- "No" --> BAND
    BAND --> PULL
    PULL --> END
```

The RubberBand applies a pulling force to the kart that fired the plunger, providing a speed boost. If the band stretches too far, it snaps and is removed.

Sources: [src/items/plunger.cpp:193-243](). [src/items/rubber_band.cpp:283-307]().

### Swatter

The swatter attachment can both defend against incoming items and attack nearby karts:

```mermaid
stateDiagram-v2
    [*] --> Aiming: chooseTarget()
    Aiming --> ToTarget: Target in range
    ToTarget --> FromTarget: squashThingsAround()
    FromTarget --> Aiming
    Aiming --> [*]: Time expires
```

Key features:
1. **Target Detection**: Scans for nearby karts in `chooseTarget()`
2. **Aiming**: Points toward the closest kart using `pointToTarget()`
3. **Swatting**: Animation sequence to hit the target
4. **Squashing**: Applies a squash effect to hit karts
5. **Bomb Removal**: Can remove bombs from the owning kart

Sources: [src/items/swatter.cpp:197-223](). [src/items/swatter.cpp:234-324](). [src/items/swatter.cpp:391-437]().

## Item Effects on Kart Physics

Many items affect kart physics properties:

| Item | Physics Effect |
|------|---------------|
| Anvil | Increases weight, reduces max speed |
| Parachute | Increases air resistance, reduces max speed |
| Bomb | Causes explosion when timer expires |
| Zipper | Temporarily increases max speed and acceleration |
| Bubblegum (dropped) | Causes karts to skid when hit |
| Rubber Band | Applies pulling force, increases max speed |

These effects are implemented through modifications to the kart's physics parameters.

Sources: [src/items/attachment.cpp:710-715](). [src/items/powerup.cpp:289-290](). [src/items/rubber_band.cpp:283-307]().

## Hit Detection and Interactions

The item system uses several mechanisms for hit detection:

1. **Physics Collisions**: Flyables use bullet physics for collision detection
2. **Proximity Checks**: The Swatter uses a proximity check to detect nearby karts
3. **Raycasting**: Some items (like the RubberBand) use raycasting to detect obstacles

When a hit is detected, effects can include:
- Explosions affecting multiple karts
- Attachments being transferred or activated
- Visual and sound effects
- Score and achievement tracking

Sources: [src/items/flyable.cpp:532-562](). [src/items/swatter.cpp:325-360](). [src/items/rubber_band.cpp:312-347]().

## Configuration and Customization

Item behaviors are configured through XML files, primarily `powerup.xml`, which defines:

1. Item visual properties (models, icons)
2. Physics properties (speed, force, gravity effects)
3. Distribution weights based on race conditions
4. Special parameters for specific items (e.g., rubber ball targeting distance)

This configuration system allows for relatively easy tuning of item behaviors without code changes.

Sources: [data/powerup.xml:1-97](). [src/items/powerup_manager.cpp:124-170]().

## Summary

The Items and Power-ups system in SuperTuxKart provides a rich set of gameplay mechanics that enhance the racing experience. The system is designed to allow for dynamic race balancing, with trailing players having access to more powerful items. The modular architecture with specialized classes for different item types allows for complex behaviors while maintaining a clean structure.

Sources: [src/items/powerup.cpp](). [src/items/attachment.cpp](). [src/items/flyable.cpp](). [src/items/rubber_ball.cpp](). [src/items/swatter.cpp](). [src/items/plunger.cpp]().

---

# Page: AI System

# AI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/karts/controller/ai_base_controller.cpp
- src/karts/controller/ai_base_controller.hpp
- src/karts/controller/ai_base_lap_controller.cpp
- src/karts/controller/ai_base_lap_controller.hpp
- src/karts/controller/ai_properties.cpp
- src/karts/controller/ai_properties.hpp
- src/karts/controller/controller.cpp
- src/karts/controller/controller.hpp
- src/karts/controller/end_controller.cpp
- src/karts/controller/end_controller.hpp
- src/karts/controller/ghost_controller.cpp
- src/karts/controller/ghost_controller.hpp
- src/karts/controller/local_player_controller.cpp
- src/karts/controller/local_player_controller.hpp
- src/karts/controller/player_controller.cpp
- src/karts/controller/player_controller.hpp
- src/karts/controller/skidding_ai.cpp
- src/karts/controller/skidding_ai.hpp
- src/karts/controller/test_ai.cpp
- src/karts/controller/test_ai.hpp
- src/utils/interpolation_array.hpp

</details>



The AI system in SuperTuxKart manages the behavior of computer-controlled karts during races. It handles path planning, steering, acceleration, braking, item collection, and item usage. This page provides a technical overview of the AI controller hierarchy, the major components of the AI system, and how difficulty levels affect AI behavior.

## Controller Hierarchy

The AI system is built on a hierarchical controller architecture that provides increasingly specialized behavior for different race types and situations.

```mermaid
classDiagram
    class Controller {
        <<abstract>>
        +AbstractKart* m_kart
        +KartControl* m_controls
        +update(int ticks)
        +action(PlayerAction, int, bool)
    }
    
    class PlayerController {
        +steer(int ticks, int steer_val)
        +action(PlayerAction, int, bool)
    }
    
    class AIBaseController {
        +bool m_stuck
        +float steerToPoint(Vec3 point)
        +normalizeAngle(float angle)
        +setSteering(float angle, float dt)
    }
    
    class AIBaseLapController {
        +int m_track_node
        +std::vector~int~ m_successor_index
        +std::vector~int~ m_next_node_index
        +computePath()
    }
    
    class SkiddingAI {
        +CrashTypes m_crashes
        +determineTrackDirection()
        +handleSteering(float dt)
        +handleAccelerationAndBraking(int ticks)
        +handleItems(float dt, Vec3* aim_point, int last_node)
    }
    
    class EndController {
        +Controller* m_previous_controller
        +calcSteps()
        +handleSteering(float dt)
    }
    
    class GhostController {
        +std::vector~float~ m_all_times
        +update(int ticks)
        +addReplayTime(float time)
    }
    
    Controller <|-- PlayerController
    Controller <|-- AIBaseController
    Controller <|-- GhostController
    
    AIBaseController <|-- AIBaseLapController
    AIBaseLapController <|-- SkiddingAI
    AIBaseLapController <|-- EndController
```

The controller hierarchy consists of:

1. **Controller**: Abstract base class for all controllers (both player and AI)
2. **AIBaseController**: Provides common AI functionality like steering calculations and collision handling
3. **AIBaseLapController**: Adds lap-specific logic including path planning on the drive graph
4. **SkiddingAI**: The main AI implementation used for racing, handling complex decisions about steering, items, and race tactics
5. **EndController**: Special AI that takes over when a race ends
6. **GhostController**: Replays recorded movements for ghost karts

Sources: 
- [src/karts/controller/controller.hpp]()
- [src/karts/controller/ai_base_controller.hpp]()
- [src/karts/controller/ai_base_lap_controller.hpp]()
- [src/karts/controller/skidding_ai.hpp]()
- [src/karts/controller/end_controller.hpp]()
- [src/karts/controller/ghost_controller.hpp]()

## AI Update Workflow

The main AI update process happens in the `SkiddingAI::update()` method, which is called once per frame. The diagram below shows the major operations performed during each update:

```mermaid
flowchart TD
    Update["update(int ticks)"] --> CheckAnimation["Check if kart is in animation"]
    CheckAnimation --> |"No animation"| CheckStuck["Check if kart is stuck"]
    CheckStuck --> |"If stuck"| RescueKart["RescueAnimation::create()"]
    CheckStuck --> |"Not stuck"| CheckRaceStart["Check if race is in start phase"]
    CheckRaceStart --> |"Race started"| ComputeNearestKarts["computeNearestKarts()"]
    ComputeNearestKarts --> CheckCrashes["checkCrashes()"]
    CheckCrashes --> DetermineTrackDirection["determineTrackDirection()"]
    DetermineTrackDirection --> HandleAcceleration["handleAccelerationAndBraking(ticks)"]
    HandleAcceleration --> HandleSteering["handleSteering(dt)"]
    HandleSteering --> HandleRescue["handleRescue(dt)"]
    HandleRescue --> UpdateBase["AIBaseLapController::update(ticks)"]
```

Sources:
- [src/karts/controller/skidding_ai.cpp:225-359]()

## Core AI Components

### Path Planning

The AI uses the track's drive graph to navigate, which is composed of nodes representing sections of the track. Path planning happens in `AIBaseLapController::computePath()` which:

1. Randomly selects which branch to take at forks/shortcuts
2. Builds an array of successor nodes (`m_next_node_index`)
3. Pre-computes look-ahead points for future path planning

```mermaid
flowchart TD
    subgraph "Path Planning Components"
        DriveGraph["DriveGraph\n(Track representation)"]
        SuccessorIndex["m_successor_index\n(Which branch to take)"]
        NextNodeIndex["m_next_node_index\n(Next graph node)"]
        LookAheads["m_all_look_aheads\n(Pre-computed future nodes)"]
    end
    
    subgraph "Path Planning Process"
        ComputePath["computePath()"] --> Initialize["Initialize arrays"]
        Initialize --> LoopNodes["Loop through all graph nodes"]
        LoopNodes --> GetSuccessors["Get successors for node"]
        GetSuccessors --> RandomSelect["Randomly select branch"]
        RandomSelect --> StoreIndices["Store successor and next node indices"]
        StoreIndices --> ComputeLookAheads["Compute look-ahead arrays"]
    end
    
    DriveGraph --> ComputePath
    ComputePath --> SuccessorIndex
    ComputePath --> NextNodeIndex
    ComputePath --> LookAheads
```

Sources:
- [src/karts/controller/ai_base_lap_controller.cpp:141-190]()
- [src/karts/controller/ai_base_lap_controller.hpp:40-54]()

### Steering

The AI's steering is primarily handled by `SkiddingAI::handleSteering()` which:

1. Determines a point to aim for on the track 
2. Steers to avoid track edges and other karts
3. Adjusts steering to collect or avoid items
4. Calculates the appropriate steering angle

The AI uses different algorithms to select the target point to steer towards:

```mermaid
flowchart TD
    subgraph "Steering Decision Flow"
        HandleSteering["handleSteering(float dt)"] --> CheckOffTrack["Check if off track"]
        CheckOffTrack --> |"Off track"| SteerToCenter["Steer to node center"]
        CheckOffTrack --> |"On track"| CheckCrash["Check for imminent crash"]
        CheckCrash --> |"Crash predicted"| AvoidCrash["Steer away from crash"]
        CheckCrash --> |"No crash"| FindNonCrashingPoint["findNonCrashingPoint()"]
        FindNonCrashingPoint --> HandleItems["Handle item collection/avoidance"]
        HandleItems --> CalculateSteerAngle["steerToPoint(aim_point)"]
        CalculateSteerAngle --> SetSteering["setSteering(steer_angle, dt)"]
    end
    
    subgraph "Point Selection Algorithms"
        PSA["m_point_selection_algorithm"] --> Default["PSA_DEFAULT"]
        PSA --> New["PSA_NEW"]
    end
    
    FindNonCrashingPoint --> PSA
```

The function `steerToPoint()` in `AIBaseController` calculates the appropriate steering angle to reach a given target point. It handles advanced steering mechanics like:

1. Special handling for extreme angles
2. Calculation of turning radius
3. Triggering skidding for sharp turns 

Sources:
- [src/karts/controller/skidding_ai.cpp:370-501]()
- [src/karts/controller/ai_base_controller.cpp:86-150]()

### Item Management

The AI's item handling is one of its most complex components, managed by several functions in `SkiddingAI`:

```mermaid
flowchart TD
    subgraph "Item Collection and Avoidance"
        HandleItems["handleItemCollectionAndAvoidance()"] --> FilterItems["Filter nearby items"]
        FilterItems --> CheckPreselected["Check pre-selected item"]
        CheckPreselected --> AvoidBadItems["Steer to avoid bad items"]
        AvoidBadItems --> CollectGoodItems["Steer to collect good items"]
    end
    
    subgraph "Item Usage"
        HandleItemsUsage["handleItems()"] --> CheckItemType["Check item type"]
        CheckItemType --> |"Bubblegum"| HandleBubblegum["handleBubblegum()"]
        CheckItemType --> |"Cake"| HandleCake["handleCake()"]
        CheckItemType --> |"Bowling"| HandleBowling["handleBowling()"]
        CheckItemType --> |"Switch"| HandleSwitch["handleSwitch()"]
        CheckItemType --> |"Swatter"| HandleSwatter["handleSwatter()"]
    end
    
    subgraph "Item Evaluation"
        EvaluateItems["evaluateItems()"] --> ClassifyItem["Classify as good/bad item"]
        ClassifyItem --> CheckDirection["Check if item is in driving direction"]
        CheckDirection --> CheckDistance["Check distance to item"] 
        CheckDistance --> AddToList["Add to collection/avoidance list"]
    end
    
    HandleSteering["handleSteering()"] --> HandleItems
    HandleItems --> EvaluateItems
    Update["update()"] --> HandleItemsUsage
```

The AI uses a probability-based approach for item collection, where the probability depends on:
1. The distance to the player
2. The current difficulty level
3. The type of item (good/bad)

Sources:
- [src/karts/controller/skidding_ai.cpp:554-751]()
- [src/karts/controller/skidding_ai.cpp:262-269]()

### Speed Control

The AI controls its speed through acceleration, braking, and special maneuvers like skidding, using nitro, or activating zippers:

```mermaid
flowchart TD
    subgraph "Speed Control Components"
        HandleAccel["handleAccelerationAndBraking()"] --> ApplySpeedCap["Apply speed cap based on difficulty"]
        ApplySpeedCap --> CheckTerrain["Check terrain conditions"]
        CheckTerrain --> SetAcceleration["Set acceleration value"]
        
        HandleBraking["handleBraking()"] --> CheckAhead["Check leader position (follow mode)"]
        CheckAhead --> CheckAlignment["Check track alignment"]
        CheckAlignment --> CheckCurve["Check curve radius"]
        CheckCurve --> SetBraking["Set brake value"]
        
        HandleNitro["handleNitroAndZipper()"] --> CheckSpeed["Check current speed"]
        CheckSpeed --> CheckItems["Check for nearby items"]
        CheckItems --> DecideNitro["Decide whether to use nitro/zipper"]
    end
    
    HandleAccel --> HandleBraking
    HandleBraking --> HandleNitro
```

The AI adjusts its speed based on:
1. The current difficulty level
2. The distance to the player (rubber-banding)
3. The curve radius of the track
4. Special race conditions (e.g., follow-the-leader mode)

Sources:
- [src/karts/controller/skidding_ai.cpp:396-460]()
- [src/karts/controller/test_ai.cpp:396-459]() (similar logic)

## Difficulty Adjustment

The AI's behavior is controlled by the `AIProperties` class, which stores difficulty-specific parameters. These properties are loaded from XML configuration files and affect various aspects of AI behavior:

| Property | Purpose | Effect at Higher Difficulties |
|----------|---------|-------------------------------|
| `m_skidding_threshold` | When to trigger skidding | More aggressive skidding |
| `m_time_full_steer` | Time to reach full steering | Faster steering response |
| `m_item_usage_skill` | How effectively items are used | Better item timing and targeting |
| `m_nitro_usage` | How effectively nitro is used | More strategic nitro usage |
| `m_make_use_of_slipstream` | Whether to use slipstream | Active slipstream tactics |
| `m_first_speed_cap`/`m_last_speed_cap` | Speed rubber-banding | Less speed capping |
| `m_skid_probability` | Probability to skid in turns | Higher skidding probability |
| `m_collect_item_probability` | Chance to go for items | More selective item collection |

The AI implements rubber-banding by adjusting its speed based on the distance to the player. This keeps races competitive by:
1. Slowing down when too far ahead
2. Speeding up when falling behind
3. Varying these effects by difficulty level

```mermaid
flowchart LR
    subgraph "AIProperties"
        Properties["AIProperties"] --> SpeedCap["getSpeedCap()"]
        Properties --> SkidProb["getSkiddingProbability()"]
        Properties --> ItemProb["getItemCollectProbability()"]
    end
    
    subgraph "Usage in SkiddingAI"
        Update["update()"] --> Speed["Set speed slowdown"]
        Update --> Skid["Decide skidding"]
        Update --> Items["Evaluate items"]
    end
    
    SpeedCap --> Speed
    SkidProb --> Skid
    ItemProb --> Items
```

Sources:
- [src/karts/controller/ai_properties.hpp:39-162]()
- [src/karts/controller/ai_properties.cpp:126-136]()
- [src/karts/controller/skidding_ai.cpp:327-341]()

## Special AI Controllers

### EndController

The `EndController` takes over when a race finishes. It:
1. Inherits from `AIBaseLapController`
2. Preserves information about the original controller (player or AI)
3. Gradually slows down the kart
4. Steers to follow the main driveline
5. Handles player input for transitioning to race results

Sources:
- [src/karts/controller/end_controller.hpp:42-123]()
- [src/karts/controller/end_controller.cpp:176-207]()

### GhostController

The `GhostController` is used for replays and ghost karts. It:
1. Inherits directly from `Controller`
2. Stores a list of timestamps and corresponding controls
3. Interpolates between recorded states
4. Does not interact with the physics system like regular AIs

Sources:
- [src/karts/controller/ghost_controller.hpp:30-98]()
- [src/karts/controller/ghost_controller.cpp:24-93]()

## Debug Features

The AI system includes extensive debugging tools that can be enabled in debug builds:

1. Visual indicators for target points
2. Visualization of predicted paths
3. Display of item collection/avoidance decisions
4. On-screen text showing controller name and state

These features can be enabled with the `--ai-debug` command line option.

Sources:
- [src/karts/controller/skidding_ai.hpp:25-43]()
- [src/karts/controller/skidding_ai.cpp:92-144]()
- [src/karts/controller/ai_base_controller.cpp:68-76]()

## AI Customization and Extension

To create custom AI behaviors, developers can:

1. Extend `AIBaseController` or `AIBaseLapController` for new AI types
2. Modify `AIProperties` parameters for different difficulty levels
3. Create custom implementations of methods like `handleSteering()` or `handleItems()`
4. Use `TestAI` as a template for experimenting with AI algorithms

Sources:
- [src/karts/controller/test_ai.cpp:69-386]()
- [src/karts/controller/test_ai.hpp:74-241]()

The AI system is designed to be extensible, with clear separation between general AI functionality and specific racing behaviors. This allows for the creation of specialized AI controllers for different game modes and difficulty levels.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/guiengine/event_handler.cpp
- src/guiengine/event_handler.hpp
- src/guiengine/message_queue.cpp
- src/guiengine/message_queue.hpp
- src/guiengine/screen_loader.cpp
- src/guiengine/skin.cpp
- src/guiengine/skin.hpp
- src/guiengine/widget.cpp
- src/guiengine/widget.hpp
- src/guiengine/widgets/dynamic_ribbon_widget.cpp
- src/guiengine/widgets/dynamic_ribbon_widget.hpp
- src/guiengine/widgets/icon_button_widget.cpp
- src/guiengine/widgets/icon_button_widget.hpp
- src/guiengine/widgets/player_kart_widget.cpp
- src/guiengine/widgets/player_kart_widget.hpp
- src/guiengine/widgets/ribbon_widget.cpp
- src/guiengine/widgets/ribbon_widget.hpp
- src/guiengine/widgets/spinner_widget.cpp
- src/guiengine/widgets/spinner_widget.hpp
- src/modes/overworld.cpp
- src/modes/overworld.hpp
- src/modes/world_status.cpp
- src/modes/world_status.hpp
- src/states_screens/kart_selection.cpp
- src/states_screens/kart_selection.hpp
- src/states_screens/race_gui.cpp
- src/states_screens/race_gui.hpp
- src/states_screens/race_gui_base.cpp
- src/states_screens/race_gui_base.hpp
- src/states_screens/race_gui_overworld.cpp
- src/states_screens/race_gui_overworld.hpp

</details>



The User Interface (UI) system in SuperTuxKart manages all visual interfaces that players interact with, from menus to in-game heads-up displays (HUDs). This document covers the architecture and components of the UI system, including widgets, screens, event handling, and specialized UI elements. For information about rendering technology, see the Graphics System page.

## Architecture Overview

SuperTuxKart's UI system follows a component-based architecture with screens containing widgets, governed by event handling and styling systems. The following diagram illustrates the main components and their relationships:

```mermaid
classDiagram
    class Widget {
        +m_element: IGUIElement*
        +m_type: WidgetType
        +add()
        +resize()
        +setFocus()
        +onEvent()
    }
    
    class Screen {
        +m_widgets: PtrVector~Widget~
        +init()
        +loadFromFile()
        +unload()
        +onUpdate()
    }
    
    class EventHandler {
        +OnEvent()
        +processGUIAction()
        +sendNavigationEvent()
    }
    
    class Skin {
        +drawBoxFromStretchableTexture()
        +getBoxRenderParams()
    }
    
    Widget <|-- ButtonWidget
    Widget <|-- RibbonWidget
    Widget <|-- SpinnerWidget
    Widget <|-- IconButtonWidget
    Widget <|-- DynamicRibbonWidget
    
    Screen <|-- KartSelectionScreen
    Screen <|-- RaceGUIBase
    
    RaceGUIBase <|-- RaceGUI
    RaceGUIBase <|-- RaceGUIOverworld
    
    EventHandler --> Widget : handles events
    Screen --> Widget : contains
    Skin --> Widget : styles
```

Sources: src/guiengine/widget.hpp, src/guiengine/event_handler.hpp, src/guiengine/skin.hpp

## Widget System

Widgets are the building blocks of the UI. All UI elements derive from the base `Widget` class which provides common functionality for rendering, event handling, and layout management.

### Widget Base Class

The `Widget` class defines the core properties and behaviors of all UI elements:

```mermaid
classDiagram
    class Widget {
        +m_element: IGUIElement*
        +m_type: WidgetType
        +m_properties: Map~Property,string~
        +m_x, m_y, m_w, m_h: int
        +m_text: stringw
        +m_event_handler: Widget*
        +m_focus: bool[MAX_PLAYER_COUNT]
        +add()
        +remove()
        +setFocusForPlayer()
        +rightPressed()
        +leftPressed()
        +upPressed()
        +downPressed()
    }
    
    class WidgetType {
        <<enumeration>>
        WTYPE_NONE
        WTYPE_RIBBON
        WTYPE_SPINNER
        WTYPE_BUTTON
        WTYPE_ICON_BUTTON
        WTYPE_CHECKBOX
        WTYPE_LABEL
        WTYPE_BUBBLE
        WTYPE_SPACER
        WTYPE_DIV
        WTYPE_DYNAMIC_RIBBON
        WTYPE_MODEL_VIEW
        WTYPE_LIST
        WTYPE_TEXTBOX
        WTYPE_PROGRESS
        WTYPE_RATINGBAR
    }
    
    Widget --> WidgetType
```

Sources: src/guiengine/widget.hpp:42-60, src/guiengine/widget.cpp

### Key Widget Types

SuperTuxKart implements various specialized widget types for different UI needs:

1. **RibbonWidget**: A horizontal or vertical container of buttons with special navigation logic.
   - Used for menus, tabs, and toolbars
   - Supports different types: RIBBON_TOOLBAR, RIBBON_TABS, RIBBON_VERTICAL_TABS, RIBBON_COMBO

2. **DynamicRibbonWidget**: A grid of items that can be scrolled, commonly used for kart and track selection.
   - Supports multi-row layouts and dynamic content
   - Handles scroll buttons and item highlighting

3. **SpinnerWidget**: For numeric value selection with up/down or left/right controls.
   - Used for options like volume, difficulty settings, etc.

4. **IconButtonWidget**: Button with an icon and optional text.
   - Supports different scaling modes and hover effects

5. **Other types**: CheckBox, Label, TextBox, ProgressBar, RatingBar, etc.

Sources: src/guiengine/widgets/ribbon_widget.cpp, src/guiengine/widgets/dynamic_ribbon_widget.cpp, src/guiengine/widgets/spinner_widget.cpp, src/guiengine/widgets/icon_button_widget.cpp

## Screen Management

Screens represent distinct UI states in the game, such as menus, dialog boxes, and in-game interfaces.

### Screen Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Loading: loadFromFile()
    Loading --> Initialized: init()
    Initialized --> Active: activate()
    Active --> Update: onUpdate()
    Update --> Active
    Active --> Teardown: tearDown()
    Teardown --> Unloaded: unload()
    Unloaded --> [*]
```

The Screen class provides methods for loading, initializing, updating, and unloading screens. Key methods include:

- `loadFromFile()`: Loads screen layout from XML
- `init()`: Initializes widgets and state
- `onUpdate()`: Called every frame for animation and state updates
- `tearDown()`: Cleans up when leaving the screen
- `filterActions()`: Handles input actions before they reach widgets

Sources: src/guiengine/screen_loader.cpp

### Specialized Screens

SuperTuxKart includes several specialized screen types:

1. **KartSelectionScreen**: Handles kart selection for players.
   - Manages multiple player widgets
   - Handles joining/leaving players in multiplayer
   - Validates kart selections

2. **RaceGUI**: Displays in-race information.
   - Shows minimap, timer, position, items, etc.
   - Different variants for different game modes

3. **RaceGUIOverworld**: Special UI for the overworld (story mode).
   - Shows challenge locations
   - Displays trophy information

Sources: src/states_screens/kart_selection.cpp, src/states_screens/race_gui.cpp, src/states_screens/race_gui_overworld.cpp

## Event Handling

The event handling system processes input events from various sources and routes them to the appropriate UI elements.

### Event Flow

```mermaid
flowchart TD
    A["InputDevice (Keyboard, Gamepad, etc.)"] --> B["InputManager"]
    B --> C["EventHandler::OnEvent()"]
    C --> D{"Event Type?"}
    D -->|GUI Event| E["onGUIEvent()"]
    D -->|Input Event| F["input_manager->input()"]
    F --> G["processGUIAction()"]
    G --> H["sendNavigationEvent()"]
    H --> I["Widget::rightPressed(), leftPressed(), etc."]
    I --> J["EventPropagation (BLOCK or LET)"]
    E --> K["Element's Event Handler"]
```

Sources: src/guiengine/event_handler.cpp:70-258

### Navigation System

The UI system implements a focus-based navigation system that allows users to move between widgets using directional inputs:

- `Widget::rightPressed()`, `leftPressed()`, `upPressed()`, `downPressed()`: Handle directional navigation
- `EventHandler::moveToNextItem()`: Finds and focuses the next widget in a given direction
- `EventHandler::findIDClosestWidget()`: Uses heuristics to determine the closest widget

The system also supports multiple players navigating the UI simultaneously in split-screen modes.

Sources: src/guiengine/event_handler.cpp:367-574

## Skin System

The Skin system provides visual styling for all UI elements, handling texture loading, box rendering, and color schemes.

### BoxRenderParams

The `BoxRenderParams` structure defines how widgets are visually rendered:

```mermaid
classDiagram
    class BoxRenderParams {
        +m_image: ITexture*
        +m_left_border: int
        +m_right_border: int
        +m_top_border: int
        +m_bottom_border: int
        +m_horizontal_inner_padding: float
        +m_vertical_inner_padding: float
        +m_horizontal_margin: float
        +m_vertical_margin: float
        +setTexture(ITexture* image)
        +calculateYFlipIfNeeded()
    }
    
    class Skin {
        +drawBoxFromStretchableTexture()
        +getBoxRenderParams()
        +drawMessage()
        +getColor()
    }
    
    Skin --> BoxRenderParams : uses
```

The skin system divides textures into nine regions to create stretchable borders, allowing UI elements to scale while maintaining border appearance.

Sources: src/guiengine/skin.cpp:453-549

### Skin Configuration

Skins are loaded from XML files that define:
- Texture paths for various UI elements
- Border sizes and padding values
- Color schemes for different states (normal, hover, selected, etc.)
- Font settings

Sources: src/guiengine/skin.cpp:64-435

## Special UI Components

### Race GUI

The Race GUI displays in-game information during races:

```mermaid
classDiagram
    class RaceGUIBase {
        +init()
        +reset()
        +renderGlobal()
        +renderPlayerView()
        +clearAllMessages()
        +addMessage()
    }
    
    class RaceGUI {
        -m_map_width: int
        -m_map_height: int
        +drawGlobalMiniMap()
        +drawPowerupIcons()
        +drawGlobalTimer()
        +drawRankings()
    }
    
    class RaceGUIOverworld {
        +drawTrophyPoints()
        +drawChallengeMarkers()
    }
    
    RaceGUIBase <|-- RaceGUI
    RaceGUIBase <|-- RaceGUIOverworld
```

Components of the Race GUI include:
- Minimap showing kart positions and track layout
- Timer display
- Position/lap indicators
- Item/powerup displays
- Messages and notifications

Sources: src/states_screens/race_gui_base.cpp, src/states_screens/race_gui.cpp

### Kart Selection Screen

The Kart Selection screen manages player setup and kart selection:

```mermaid
classDiagram
    class KartSelectionScreen {
        -m_kart_widgets: PtrVector~PlayerKartWidget~
        -m_multiplayer: bool
        +init()
        +playerConfirm()
        +joinPlayer()
        +playerQuit()
        +validateKartChoices()
        +updateKartStats()
    }
    
    class PlayerKartWidget {
        -m_kart_name: LabelWidget*
        -m_model_view: ModelViewWidget*
        -m_player_ident_spinner: SpinnerWidget*
        +markAsReady()
        +getKartInternalName()
        +getAssociatedPlayer()
    }
    
    class FocusDispatcher {
        +focused()
    }
    
    KartSelectionScreen --> PlayerKartWidget : contains
    KartSelectionScreen --> FocusDispatcher : uses
```

The Kart Selection screen features:
- Support for multiple local players
- Dynamic joining/leaving of players
- Kart previews with statistics
- Player identification through name selection
- Validation to prevent duplicate selections

Sources: src/states_screens/kart_selection.cpp:19-807

### Message Queue

The Message Queue system displays transient notifications to the player:

- Supports different message types (generic, achievement, etc.)
- Manages message timing and animations
- Ensures messages don't overlap
- Supports prioritization (important messages displayed more prominently)

Sources: src/guiengine/message_queue.cpp

## World Status UI

The `WorldStatus` class manages race UI states like countdown and finish:

```mermaid
stateDiagram-v2
    [*] --> SETUP_PHASE
    SETUP_PHASE --> TRACK_INTRO_PHASE
    TRACK_INTRO_PHASE --> READY_PHASE
    READY_PHASE --> SET_PHASE
    SET_PHASE --> GO_PHASE
    GO_PHASE --> RACE_PHASE
    RACE_PHASE --> FINISH_PHASE
    RACE_PHASE --> GOAL_PHASE: In Soccer Mode
    FINISH_PHASE --> RESULT_DISPLAY_PHASE
    
    note right of READY_PHASE: Shows "Ready!" text
    note right of SET_PHASE: Shows "Set!" text
    note right of GO_PHASE: Shows "Go!" text and starts race timer
```

This class coordinates:
- Race start sequence with "Ready, Set, Go" text
- Race timer management
- Race completion handling
- Music state transitions

Sources: src/modes/world_status.cpp:42-168, src/modes/world_status.cpp:210-400

## Multiplayer UI Support

SuperTuxKart's UI system provides comprehensive support for multiplayer:

- Widgets can be focused by multiple players simultaneously
- Each player has independent focus and selection state
- Player-specific UI elements are color-coded
- Split-screen views with individual HUDs
- Input events are tagged with player IDs

One of the key design patterns is the use of player IDs to track focus state:

```cpp
m_player_focus[player_id] = true;
m_selected[player_id] = true;
```

Sources: src/guiengine/widget.hpp:183-184, src/guiengine/event_handler.cpp:367-405

## Integration with Game States

The UI system integrates with the game state management to handle transitions between menus, races, and other game modes:

```mermaid
flowchart TD
    A["StateManager"] --> B["Screen Management"]
    B --> C{"Current Screen"}
    C --> D["Main Menu"]
    C --> E["Kart Selection"]
    C --> F["Track Selection"]
    C --> G["Race"]
    
    G --> H["RaceGUI"]
    H --> I["WorldStatus"]
    I --> J["Race Phase Management"]
```

Sources: src/states_screens/state_manager.hpp, src/modes/world_status.hpp

## Conclusion

SuperTuxKart's UI system provides a flexible and extensible framework for creating menus, in-game displays, and interactive elements. The component-based architecture allows for reuse of widgets across different screens, while the event handling system ensures responsive user interaction across multiple input devices and players.

Developers looking to modify or extend the UI should familiarize themselves with the Widget and Screen classes, and understand how the event propagation system works to handle user input.

---

# Page: GUI Framework

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/guiengine/event_handler.cpp
- src/guiengine/event_handler.hpp
- src/guiengine/message_queue.cpp
- src/guiengine/message_queue.hpp
- src/guiengine/screen_loader.cpp
- src/guiengine/skin.cpp
- src/guiengine/skin.hpp
- src/guiengine/widget.cpp
- src/guiengine/widget.hpp
- src/guiengine/widgets/dynamic_ribbon_widget.cpp
- src/guiengine/widgets/dynamic_ribbon_widget.hpp
- src/guiengine/widgets/icon_button_widget.cpp
- src/guiengine/widgets/icon_button_widget.hpp
- src/guiengine/widgets/player_kart_widget.cpp
- src/guiengine/widgets/player_kart_widget.hpp
- src/guiengine/widgets/ribbon_widget.cpp
- src/guiengine/widgets/ribbon_widget.hpp
- src/guiengine/widgets/spinner_widget.cpp
- src/guiengine/widgets/spinner_widget.hpp
- src/states_screens/kart_selection.cpp
- src/states_screens/kart_selection.hpp

</details>



This document provides an overview of the GUI Framework used in SuperTuxKart, which handles all screen rendering, widget management, event handling, and user interaction. The GUI system is built on top of Irrlicht's GUI system but extends it significantly to provide a more flexible and game-specific user interface framework.

For information about the rendering system itself, see [Graphics System](#2.1). For information about the game screens and states, see [State Manager](#4.2).

## Overview of the GUI Framework

The SuperTuxKart GUI Framework provides a comprehensive system for creating and managing user interface elements. It includes:

1. A widget system with various UI components
2. A skinning system for theming and styling
3. Event handling and propagation
4. Focus management for both single and multiplayer modes
5. Screen management and transitions

```mermaid
flowchart TB
    subgraph "GUI Framework"
        Screen["Screen\n(Base for all UI screens)"]
        Widget["Widget\n(Base widget class)"]
        EventHandler["EventHandler\n(Input processing)"]
        Skin["Skin\n(Theming & rendering)"]

        Widget --> CommonWidgets["Common Widgets"]
        CommonWidgets --> RibbonWidget["RibbonWidget"]
        CommonWidgets --> SpinnerWidget["SpinnerWidget"]
        CommonWidgets --> IconButtonWidget["IconButtonWidget"]
        CommonWidgets --> DynamicRibbonWidget["DynamicRibbonWidget"]
        
        Screen --> Widget
        EventHandler --> Widget
        Skin --> Widget
    end

    Input["User Input\n(Keyboard, Mouse, Gamepad)"] --> EventHandler
    XML["XML Screen Definitions"] --> Screen
```

Sources: src/guiengine/widget.hpp, src/guiengine/skin.hpp, src/guiengine/event_handler.hpp

## Widget System

At the core of the GUI framework is the widget system. Widgets are UI elements that can be displayed on screen and interact with the user.

### Widget Base Class

The `Widget` class is the foundation of all UI elements in the game. It provides common functionality for:

- Positioning and sizing
- Drawing and rendering
- Event handling
- Focus management
- Property system

Each widget has properties that control its appearance and behavior. These properties are stored in a map and can be set either programmatically or through XML definitions.

```mermaid
classDiagram
    class Widget {
        +m_properties: map<Property, string>
        +m_element: IGUIElement*
        +m_x, m_y, m_w, m_h: int
        +m_event_handler: Widget*
        +m_type: WidgetType
        +m_children: PtrVector<Widget>
        +add()
        +setFocusForPlayer(int playerID)
        +resize()
        +move(int x, int y, int w, int h)
        +setParent(IGUIElement*)
        +setVisible(bool)
        +leftPressed(int playerID)
        +rightPressed(int playerID)
        +upPressed(int playerID)
        +downPressed(int playerID)
    }

    class ButtonWidget {
        +m_text: stringw
    }

    class IconButtonWidget {
        +m_texture: ITexture*
        +m_label: IGUIStaticText*
        +setImage(const char* path)
        +setLabel(const stringw& new_label)
    }

    class SpinnerWidget {
        +m_value: int
        +m_min, m_max: int
        +m_step: float
        +setValue(int)
        +getValue() int
    }

    class RibbonWidget {
        +m_ribbon_type: RibbonType
        +m_selection[MAX_PLAYER_COUNT]: int
        +m_active_children: PtrVector<Widget>
        +select(string item, int playerID)
        +addTextChild(stringw text, string id)
        +addIconChild(stringw text, string id, int w, int h, string icon)
    }

    class DynamicRibbonWidget {
        +m_items: vector<ItemDescription>
        +m_scroll_offset: int
        +m_row_amount: int
        +m_col_amount: int
        +addItem(stringw user_name, string code_name, string image_file)
    }

    Widget <|-- ButtonWidget
    Widget <|-- IconButtonWidget
    Widget <|-- SpinnerWidget
    Widget <|-- RibbonWidget
    RibbonWidget <|-- DynamicRibbonWidget
```

Sources: src/guiengine/widget.hpp:146-614, src/guiengine/widget.cpp:56-180

### Common Widget Types

The framework provides several predefined widget types:

| Widget Type | Description | Key Methods |
|-------------|-------------|-------------|
| ButtonWidget | Simple button with text | setLabel(), isPressed() |
| IconButtonWidget | Button with icon and optional text | setImage(), setLabel() |
| RibbonWidget | Bar of selectable items | select(), addTextChild(), addIconChild() |
| SpinnerWidget | Numeric or text selection widget | setValue(), getValue() |
| DynamicRibbonWidget | Grid of scrollable items | addItem(), clearItems() |
| ListWidget | Scrollable list of items | addItem(), clear() |
| TextBoxWidget | Text input field | setText(), getText() |
| ModelViewWidget | 3D model viewer | setModel() |
| LabelWidget | Static text display | setText() |
| CheckBoxWidget | Toggle button | setState(), getState() |

Sources: src/guiengine/widgets/icon_button_widget.hpp, src/guiengine/widgets/ribbon_widget.hpp, src/guiengine/widgets/spinner_widget.hpp, src/guiengine/widgets/dynamic_ribbon_widget.hpp

### Widget Lifecycle

Widgets go through the following lifecycle:

1. **Creation**: Widget object is instantiated
2. **Addition**: `add()` method is called to create the Irrlicht GUI element
3. **Layout**: Widget is positioned and sized
4. **Events**: Widget receives events (focus, mouse, key)
5. **Removal**: Widget is removed from the screen

Each widget can contain child widgets, forming a hierarchical structure that matches how the UI is displayed.

Sources: src/guiengine/widget.cpp:244-251, src/guiengine/widgets/icon_button_widget.cpp:66-166

## Event Handling

The EventHandler class manages all input events and routes them to the appropriate widgets.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant IrrEvent as "Irrlicht Event"
    participant EventHandler as "EventHandler"
    participant Input as "Input Manager"
    participant Widget as "Widget"
    participant Screen as "Screen"
    
    User->>IrrEvent: Press Key/Button
    IrrEvent->>EventHandler: OnEvent(SEvent)
    EventHandler->>Input: input(event)
    Input->>EventHandler: processGUIAction(action, playerID)
    EventHandler->>Screen: filterActions(action, playerID)
    EventHandler->>EventHandler: sendNavigationEvent(direction, playerID)
    EventHandler->>Widget: leftPressed/rightPressed/upPressed/downPressed(playerID)
    alt Widget Handles Event
        Widget->>EventHandler: EVENT_BLOCK
    else Widget Passes Event
        Widget->>EventHandler: EVENT_LET
        EventHandler->>EventHandler: sendEventToUser(widget, id, playerID)
        EventHandler->>Screen: eventCallback(widget, id, playerID)
    end
```

Sources: src/guiengine/event_handler.cpp:70-259, src/guiengine/event_handler.cpp:367-388

### Event Propagation

When a widget receives an event, it can:

1. **Handle and block** the event (EVENT_BLOCK): The event stops there
2. **Handle but let through** (EVENT_LET): The event is passed to the screen's event handler
3. **Do nothing but mark as handled** (EVENT_BLOCK_BUT_HANDLED): The event is considered handled but not passed on

This mechanism allows widgets to control whether events propagate to their parent or the screen.

Sources: src/guiengine/event_handler.hpp:35-40

### Focus Management

The framework provides a focus system that determines which widget receives keyboard/gamepad input:

- Only one widget can have focus per player
- Focus is managed separately for each player in multiplayer mode
- Navigation between widgets is handled automatically
- The system finds the closest widget in the direction of navigation

```mermaid
flowchart LR
    Event[User Input Event] --> EventHandler
    EventHandler --> LeftWidget[Left Pressed]
    EventHandler --> RightWidget[Right Pressed] 
    EventHandler --> UpWidget[Up Pressed]
    EventHandler --> DownWidget[Down Pressed]
    
    LeftWidget --> Nav[Navigate]
    RightWidget --> Nav
    UpWidget --> Nav
    DownWidget --> Nav
    
    Nav --> FindClosest[findIDClosestWidget]
    FindClosest --> Focus[SetFocus]
    Focus --> Widget[Target Widget]
```

Sources: src/guiengine/event_handler.cpp:459-698

## Skinning System

The skin system provides theming and styling for UI elements. It handles:

- Loading skin definitions from XML files
- Rendering widgets with the appropriate visuals
- Managing widget states (neutral, focused, pressed)
- Drawing backgrounds, borders, and other decorations

```mermaid
flowchart TD
    XMLSkinFile["XML Skin File"] --> SkinConfig["SkinConfig"]
    SkinConfig --> RenderParams["BoxRenderParams"]
    SkinConfig --> Colors["Color Definitions"]
    
    RenderParams --> |"getBoxRenderParams()"| Skin
    Colors --> |"getColor()"| Skin
    
    Skin --> |"drawBoxFromStretchableTexture()"| Widget
```

### Box Rendering

The skin uses a sophisticated box rendering system that can divide widget backgrounds into nine regions:

```
+----+--------------------+----+
|    |                    |    |  Top row: left corner, top border, right corner
+----+--------------------+----+
|    |                    |    |
|    |                    |    |  Middle row: left border, center, right border
|    |                    |    |
+----+--------------------+----+
|    |                    |    |  Bottom row: bottom-left corner, bottom border, bottom-right corner
+----+--------------------+----+
```

This allows for flexible and scalable widget rendering, where borders maintain their appearance while the center can stretch.

Sources: src/guiengine/skin.cpp:453-521, src/guiengine/skin.cpp:602-644

## Screen System

Screens are the top-level containers for widgets. A screen represents a complete UI view, such as the main menu, kart selection, or options menu.

### Screen Lifecycle

A screen goes through the following lifecycle:

1. **Loading**: Screen layout is loaded from XML
2. **Initialization**: `init()` method prepares the screen
3. **Addition**: Widgets are added and positioned
4. **Update**: `onUpdate()` is called every frame
5. **Tear Down**: `tearDown()` is called when leaving the screen

```mermaid
stateDiagram-v2
    [*] --> Loading: Screen Created
    Loading --> Initialization: loadedFromFile()
    Initialization --> Active: init()
    Active --> Update: onUpdate(dt)
    Active --> TearDown: tearDown()
    TearDown --> [*]: Screen Destroyed
```

Sources: src/states_screens/kart_selection.cpp:378-490, src/states_screens/kart_selection.cpp:494-528

### Screen Loading

Screens are typically defined in XML files and loaded at runtime. The XML defines:

- Screen layout and dimensions
- Widget placement and properties
- Widget hierarchies (parent-child relationships)

```mermaid
flowchart TD
    XMLFile["XML Screen File"] --> XMLReader["XML Reader"]
    XMLReader --> ScreenLoader["Screen::parseScreenFileDiv()"]
    ScreenLoader --> WidgetFactory["Create Widget Objects"]
    WidgetFactory --> WidgetProperties["Set Widget Properties"]
    WidgetProperties --> LayoutManager["Layout Manager"]
    LayoutManager --> FinalScreen["Built Screen with Widgets"]
```

Sources: src/guiengine/screen_loader.cpp:38-58

## Example: Ribbon Widget

The `RibbonWidget` is one of the most versatile widgets in the framework. It can operate in several modes:

1. **RIBBON_COMBO**: Select one item from many (like a combo box)
2. **RIBBON_TOOLBAR**: A row of individual buttons
3. **RIBBON_TABS**: A tab bar (horizontal)
4. **RIBBON_VERTICAL_TABS**: A vertical tab bar

Here's how it works:

```mermaid
classDiagram
    class RibbonWidget {
        +RibbonType m_ribbon_type
        +m_selection[MAX_PLAYER_COUNT]
        +m_active_children: PtrVector<Widget>
        +add()
        +select(string, int)
        +setFirstSelection(int, bool)
        +addTextChild(stringw, string)
        +addIconChild(stringw, string, int, int, string)
        +rightPressed(int)
        +leftPressed(int)
    }
    
    class IRibbonListener {
        <<interface>>
        +onRibbonWidgetFocus(RibbonWidget*, int)
        +onRibbonWidgetScroll(int)
    }
    
    RibbonWidget --> IRibbonListener
```

The `DynamicRibbonWidget` extends this functionality with:
- Multiple rows of items
- Scrollable content
- Dynamic adding/removing of items
- Icon animations

Sources: src/guiengine/widgets/ribbon_widget.cpp:49-66, src/guiengine/widgets/dynamic_ribbon_widget.cpp:39-70

## Working with the GUI Framework

### Creating a New Screen

To create a new screen:

1. Create a class that inherits from `GUIEngine::Screen`
2. Implement required methods (init, tearDown, eventCallback)
3. Create an XML file defining the screen layout
4. Register the screen with the ScreenManager

### Handling Events

To handle widget events:

1. Implement the `eventCallback` method in your screen
2. Check the widget ID and perform appropriate actions

```cpp
void MyScreen::eventCallback(Widget* widget, const std::string& name, const int playerID)
{
    if (name == "back")
    {
        StateManager::get()->escapePressed();
    }
    else if (name == "my_button")
    {
        // Handle button press
    }
}
```

### Adding Widgets Programmatically

While most widgets are defined in XML, you can also add them programmatically:

```cpp
void MyScreen::init()
{
    // Call parent init first
    Screen::init();
    
    // Create a button
    ButtonWidget* button = new ButtonWidget();
    button->m_properties[PROP_ID] = "my_button";
    button->m_x = 100;
    button->m_y = 200;
    button->m_w = 200;
    button->m_h = 50;
    button->setText("Click Me");
    
    // Add it to the screen
    manualAddWidget(button);
    button->add();
}
```

Sources: src/states_screens/kart_selection.cpp:137-145, src/states_screens/kart_selection.cpp:239-258

## Special Features

### Multi-player Support

The GUI framework has special support for split-screen multi-player:

- Each player can have their own focus
- Navigation works independently for each player
- The `FocusDispatcher` helps manage focus between multiple players

Sources: src/states_screens/kart_selection.cpp:77-160

### Message Queue

The framework includes a message queue system for showing temporary notifications:

- Achievement notifications
- Friend status updates
- Error messages
- Generic notifications

```mermaid
flowchart LR
    App["Application Code"] -->|"addMessage()"| MessageQueue
    MessageQueue -->|"create"| Message["Message Object"]
    Message -->|"draw()"| Screen["Current Screen"]
    Message -->|"remove after timeout"| MessageQueue
```

Sources: src/guiengine/message_queue.cpp:50-84

## Conclusion

The GUI Framework in SuperTuxKart provides a flexible and powerful system for creating user interfaces. It handles widget rendering, event propagation, focus management, and skinning, allowing for consistent and themeable UI across the game.

The modular design allows for easy extension with new widget types and screen layouts, while the XML-based definition system makes it easy to create and modify screens without changing code.

---

# Page: Race HUD

# Race HUD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modes/overworld.cpp
- src/modes/overworld.hpp
- src/modes/world_status.cpp
- src/modes/world_status.hpp
- src/states_screens/race_gui.cpp
- src/states_screens/race_gui.hpp
- src/states_screens/race_gui_base.cpp
- src/states_screens/race_gui_base.hpp
- src/states_screens/race_gui_overworld.cpp
- src/states_screens/race_gui_overworld.hpp

</details>



The Race HUD (Heads-Up Display) system provides the in-game user interface during races in SuperTuxKart. It displays critical race information such as minimap, player status, timers, messages, and race-specific indicators. This document covers the core architecture and components of the race HUD system. For information about the general GUI framework, see [GUI Framework](#4.1).

## System Overview

The Race HUD system is built on a hierarchical structure with a base class providing common functionality and specialized classes for different race modes. The system adapts the displayed information based on the current race phase, game mode, and player configuration.

```mermaid
classDiagram
    RaceGUIBase <|-- RaceGUI
    RaceGUIBase <|-- RaceGUIOverworld
    
    class RaceGUIBase {
        +bool m_enabled
        +void renderGlobal(float dt)
        +void renderPlayerView(Camera* camera, float dt)
        +void addMessage(stringw, AbstractKart*, float, SColor, bool, bool, bool)
        +void drawAllMessages()
        +void drawPowerupIcons()
        +void drawGlobalReadySetGo()
        +TimedMessage messages[]
    }
    
    class RaceGUI {
        +void calculateMinimapSize()
        +void drawEnergyMeter()
        +void drawSpeedEnergyRank()
        +void drawLap()
        +void drawRank()
        +void drawGlobalMiniMap()
        +void drawGlobalTimer()
        +void drawLiveDifference()
    }
    
    class RaceGUIOverworld {
        +void drawTrophyPoints()
        +void drawGlobalMiniMap()
        +getCurrentChallenge()
    }
```

Sources: [src/states_screens/race_gui.hpp:37-163](), [src/states_screens/race_gui_base.hpp:45-277](), [src/states_screens/race_gui_overworld.hpp:45-133]()

## Core Components

The Race HUD consists of several key components that are rendered each frame:

```mermaid
graph TD
    RaceHUD["Race HUD"] --> MiniMap["Minimap"]
    RaceHUD --> PlayerInfo["Player Info"]
    RaceHUD --> Timer["Timer/Clock"]
    RaceHUD --> Messages["Message System"]
    RaceHUD --> StartSequence["Start Sequence"]
    RaceHUD --> PowerupIcons["Powerup Icons"]
    
    PlayerInfo --> SpeedMeter["Speed Meter"]
    PlayerInfo --> EnergyMeter["Energy/Nitro Meter"]
    PlayerInfo --> RankDisplay["Rank Display"]
    PlayerInfo --> LapCounter["Lap Counter"]
    
    MiniMap --> KartPositions["Kart Positions"]
    MiniMap --> TrackLayout["Track Layout"]
    MiniMap --> ItemPositions["Item Positions"]
    
    Timer --> RaceTime["Race Time"]
    Timer --> LiveDifference["Live Difference"]
    
    StartSequence --> ReadyText["Ready Text"]
    StartSequence --> SetText["Set Text"]
    StartSequence --> GoText["Go Text"]
```

Sources: [src/states_screens/race_gui.cpp:69-144](), [src/states_screens/race_gui_base.cpp:67-130]()

## Rendering Process

The HUD rendering occurs in two main stages:

1. **Global rendering** - Elements rendered once for all players (minimap, timer, etc.)
2. **Player-specific rendering** - Elements rendered for each player's view (speed, energy, rank, etc.)

This distinction is particularly important for split-screen multiplayer, where some elements are shared while others are duplicated for each player.

```mermaid
flowchart TD
    Start["Start rendering frame"] --> UpdateWorldStatus["Update WorldStatus"]
    UpdateWorldStatus --> RenderGlobal["RaceGUI::renderGlobal()"]
    RenderGlobal --> DrawMinimap["Draw global minimap"]
    RenderGlobal --> DrawTimer["Draw global timer"]
    RenderGlobal --> DrawReadySetGo["Draw start sequence"]
    
    RenderGlobal --> ForEachPlayer["For each player"]
    ForEachPlayer --> RenderPlayerView["RaceGUI::renderPlayerView()"]
    RenderPlayerView --> DrawSpeedMeter["Draw speed meter"]
    RenderPlayerView --> DrawEnergyMeter["Draw energy meter"]
    RenderPlayerView --> DrawRank["Draw rank"]
    RenderPlayerView --> DrawLap["Draw lap counter"]
    RenderPlayerView --> DrawPowerups["Draw powerup icons"]
    RenderPlayerView --> DrawMessages["Draw player messages"]
```

Sources: [src/states_screens/race_gui.cpp:269-406](), [src/states_screens/race_gui_base.cpp:461-589]()

## Race Phases and HUD States

The display of HUD elements is tied to the race phases managed by the `WorldStatus` class. Each phase affects what is displayed on screen.

```mermaid
stateDiagram-v2
    [*] --> SETUP_PHASE: "Game Start"
    SETUP_PHASE --> TRACK_INTRO_PHASE: "Track Loaded"
    TRACK_INTRO_PHASE --> WAIT_FOR_SERVER_PHASE: "Network Mode"
    TRACK_INTRO_PHASE --> READY_PHASE: "Offline Mode"
    WAIT_FOR_SERVER_PHASE --> SERVER_READY_PHASE: "Server Ready"
    SERVER_READY_PHASE --> READY_PHASE: "Start Race"
    READY_PHASE --> SET_PHASE: "After 1 second"
    SET_PHASE --> GO_PHASE: "After 1 second"
    GO_PHASE --> MUSIC_PHASE: "Start Music"
    MUSIC_PHASE --> RACE_PHASE: "Normal Racing"
    RACE_PHASE --> DELAY_FINISH_PHASE: "Race Finished"
    DELAY_FINISH_PHASE --> RESULT_DISPLAY_PHASE: "Show Results"
    RESULT_DISPLAY_PHASE --> FINISH_PHASE: "End Race"
    
    RACE_PHASE --> IN_GAME_MENU_PHASE: "Pause"
    IN_GAME_MENU_PHASE --> RACE_PHASE: "Unpause"
```

Sources: [src/modes/world_status.hpp:43-90](), [src/modes/world_status.cpp:200-504]()

## Key Components in Detail

### Minimap

The minimap shows a top-down view of the track and the positions of all karts. It's implemented primarily in `RaceGUI::drawGlobalMiniMap()`:

- Map size and position are calculated in `calculateMinimapSize()`
- Kart positions are updated every frame
- Special icons are used for player karts vs. AI karts
- Game mode-specific elements (like flags in Capture The Flag mode) are displayed

The minimap can be positioned in different screen locations based on user preferences.

Sources: [src/states_screens/race_gui.cpp:560-780](), [src/states_screens/race_gui.cpp:171-266]()

### Player Information

#### Energy Meter

The energy (nitro) meter shows the amount of nitro a kart has collected. It's drawn using `RaceGUI::drawEnergyMeter()`:

- Displays current nitro level with a gauge
- Highlights when nitro is being used
- Shows target amount if applicable (in coin collection challenges)

Sources: [src/states_screens/race_gui.cpp:783-898]()

#### Speed and Rank

Player speed and rank are displayed using animated meters and numeric indicators:

- `RaceGUI::drawRank()` shows the current position in the race with smooth animations for position changes
- The speed meter uses an icon background with a filling foreground to indicate current speed

Sources: [src/states_screens/race_gui.cpp:910-1071]()

#### Lap Counter

For race modes with laps, `RaceGUI::drawLap()` displays the current lap and total number of laps.

### Timer

The race timer is displayed by `RaceGUI::drawGlobalTimer()`:

- Shows elapsed time or countdown based on race mode
- Changes color when time is running low in timed challenges
- For ghost races, `RaceGUI::drawLiveDifference()` shows time difference with the ghost kart

Sources: [src/states_screens/race_gui.cpp:410-484](), [src/states_screens/race_gui.cpp:489-555]()

### Message System

The message system allows displaying text messages to players:

- `RaceGUIBase::addMessage()` adds messages to the queue
- `RaceGUIBase::drawAllMessages()` renders all pending messages
- Messages can be important (displayed prominently) or unimportant (smaller)
- Messages can be targeted to specific karts or displayed globally
- Automatic message cleanup after specified duration

Sources: [src/states_screens/race_gui_base.cpp:254-371](), [src/states_screens/race_gui_base.cpp:592-603]()

### Ready-Set-Go Sequence

The race start sequence is managed by `RaceGUIBase::drawGlobalReadySetGo()`:

- Displays "Ready", "Set", "Go" text at the start of races
- Shows mode-specific messages like "Follow the leader!" for specialized game modes
- Shows "Waiting for others" in network games

Sources: [src/states_screens/race_gui_base.cpp:721-779]()

### Powerup Icons

Powerup icons are drawn by `RaceGUIBase::drawPowerupIcons()`:

- Shows the current powerup a player has collected
- Displays multiple instances for stackable powerups
- Position adapts based on screen layout and aspect ratio

Sources: [src/states_screens/race_gui_base.cpp:374-456]()

## Specialized HUD Types

### Overworld HUD

The overworld mode uses a specialized HUD (`RaceGUIOverworld`) that replaces race-specific elements with:

- Trophy points display
- Challenge indicators on the minimap
- Challenge information when near a challenge point

Sources: [src/states_screens/race_gui_overworld.cpp:81-127](), [src/modes/overworld.cpp:222-225]()

### Multitouch HUD

For touch-screen devices, a `RaceGUIMultitouch` class extends the standard HUD with:

- Touch controls overlay
- Adapted positioning of elements to avoid control overlap
- Specialized interaction for mobile play

Sources: [src/states_screens/race_gui.cpp:84-89]()

## Configuration Options

Several user configuration options affect the Race HUD:

| Setting | Description | Impact |
|---------|-------------|--------|
| `m_minimap_size` | Controls minimap size | Scales the track minimap |
| `m_minimap_display` | Minimap position (0-3) | 0=bottom-left, 1=right, 2=hidden, 3=center |
| `m_powerup_display` | Powerup icon display | Controls visibility and position |
| `m_artist_debug_mode` | Debug visualization | Can disable GUI when paired with `m_hide_gui` |
| `m_display_story_mode_timer` | Story mode timer | Shows global timer in story mode |

Sources: [src/states_screens/race_gui.cpp:77-78](), [src/states_screens/race_gui.cpp:565-566](), [src/states_screens/race_gui_base.cpp:385]()

## Message Queue Management

The Race HUD maintains a queue of messages that are displayed for specified durations:

- Messages are added with `addMessage()`
- Each message has a duration, target kart, importance flag, and visual styling
- Messages are automatically removed once their duration expires
- The queue is processed each frame to update timers and display current messages

Sources: [src/states_screens/race_gui_base.cpp:78-119](), [src/states_screens/race_gui_base.cpp:358-371]()

## Integration with Game Flow

The Race HUD integrates with the game's flow control:

- `WorldStatus` informs the HUD about race phase changes
- `RaceManager` provides race-specific information
- Input from the player is reflected in displayed information
- Camera position and viewport affect the layout and scaling of HUD elements

Sources: [src/states_screens/race_gui.cpp:291-315](), [src/states_screens/race_gui_base.cpp:471-520]()

---

# Page: Networking

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/network/event.cpp
- src/network/event.hpp
- src/network/game_setup.cpp
- src/network/game_setup.hpp
- src/network/protocols/client_lobby.cpp
- src/network/protocols/client_lobby.hpp
- src/network/protocols/connect_to_peer.cpp
- src/network/protocols/connect_to_peer.hpp
- src/network/protocols/connect_to_server.cpp
- src/network/protocols/connect_to_server.hpp
- src/network/protocols/lobby_protocol.cpp
- src/network/protocols/lobby_protocol.hpp
- src/network/protocols/server_lobby.cpp
- src/network/protocols/server_lobby.hpp
- src/network/stk_host.cpp
- src/network/stk_host.hpp
- src/network/stk_peer.cpp
- src/network/stk_peer.hpp

</details>



The networking system in SuperTuxKart enables multiplayer gameplay both over LAN and the internet. This document explains the core networking architecture, connection establishment process, and synchronization mechanisms used to facilitate online racing.

For information about the race management and game modes, see [Race and Game Modes](#3.2). For user interface components related to networking, see [User Interface](#4).

## Network Architecture Overview

SuperTuxKart uses a client-server architecture for multiplayer. One instance runs as a server (either a dedicated server or a player's instance), while others connect as clients. The system implements various techniques for NAT traversal to work across different network configurations.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Core Layer"
        STKHost["STKHost"]
        Network["Network"]
        Event["Event"]
        STKPeer["STKPeer"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol"]
        LobbyProtocol["LobbyProtocol"]
        ServerLobby["ServerLobby"]
        ClientLobby["ClientLobby"]
        GameProtocol["GameProtocol"]
        GameEventsProtocol["GameEventsProtocol"]
    end
    
    subgraph "Connection Management"
        ConnectToServer["ConnectToServer"]
        ConnectToPeer["ConnectToPeer"]
    end
    
    subgraph "Game State"
        GameSetup["GameSetup"]
        RaceEventManager["RaceEventManager"]
    end
    
    STKHost --> Network
    STKHost --> STKPeer
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
    Protocol <|-- GameProtocol
    Protocol <|-- GameEventsProtocol
    ServerLobby --> GameSetup
    ClientLobby --> GameSetup
    ConnectToServer --> STKHost
    ConnectToPeer --> STKHost
    Event --> STKPeer
    GameProtocol --> RaceEventManager
    GameEventsProtocol --> RaceEventManager
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

## Core Network Components

### STKHost

`STKHost` is the central component that manages all network communications. It is the main interface between the game and the network layer.

Responsibilities:
- Managing connections to peers
- Sending and receiving network packets
- Handling network events
- Address discovery through STUN for NAT traversal
- Supporting both IPv4 and IPv6 connections

```mermaid
classDiagram
    class STKHost {
        -Network* m_network
        -std::map<ENetPeer*, std::shared_ptr<STKPeer>> m_peers
        -std::unique_ptr<SocketAddress> m_public_address
        -std::string m_public_ipv6_address
        +static get() STKHost*
        +sendPacketToAllPeers(NetworkString*, bool)
        +getPeerCount() unsigned
        +findPeerByHostId(uint32_t) std::shared_ptr<STKPeer>
        +startListening()
        +setPublicAddress(short family)
    }
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/stk_host.cpp]()

### STKPeer

The `STKPeer` class represents a remote player in the network:

```mermaid
classDiagram
    class STKPeer {
        -ENetPeer* m_enet_peer
        -std::vector<std::shared_ptr<NetworkPlayerProfile>> m_players
        -std::unique_ptr<Crypto> m_crypto
        -std::atomic_bool m_validated
        -std::atomic_bool m_waiting_for_game
        -std::atomic_bool m_spectator
        +sendPacket(NetworkString*, bool, bool)
        +isConnected() bool
        +disconnect()
        +kick()
        +getPing() uint32_t
        +setValidated(bool)
        +setCrypto(std::unique_ptr<Crypto>&&)
    }
```

Sources:
- [src/network/stk_peer.hpp]()
- [src/network/stk_peer.cpp]()

### Event System

The `Event` class encapsulates network events such as connections, disconnections, and messages:

```mermaid
classDiagram
    class Event {
        -NetworkString* m_data
        -EVENT_TYPE m_type
        -std::shared_ptr<STKPeer> m_peer
        -uint64_t m_arrival_time
        +getType() EVENT_TYPE
        +getPeerSP() std::shared_ptr<STKPeer>
        +data() NetworkString&
        +isSynchronous() bool
    }
    
    class EVENT_TYPE {
        <<enumeration>>
        EVENT_TYPE_CONNECTED
        EVENT_TYPE_DISCONNECTED
        EVENT_TYPE_MESSAGE
    }
```

Sources:
- [src/network/event.hpp]()
- [src/network/event.cpp]()

## Protocol System

SuperTuxKart networking uses a protocol-based architecture to handle different aspects of network communication.

### Protocol Hierarchy

```mermaid
classDiagram
    class Protocol {
        +getProtocolID() uint32_t
        +notifyEvent(Event*) bool
        +notifyEventAsynchronous(Event*) bool
        +update(int ticks)
        +asynchronousUpdate()
    }
    
    class LobbyProtocol {
        +enum LE_CONNECTION_REQUESTED
        +enum LE_CONNECTION_ACCEPTED
        +enum LE_LOAD_WORLD
        +setup()
        +loadWorld()
        +configRemoteKart()
    }
    
    class ServerLobby {
        -enum ServerState
        -std::atomic<ServerState> m_state
        -std::weak_ptr<STKPeer> m_server_owner
        +connectionRequested(Event*)
        +startSelection()
        +updatePlayerList()
    }
    
    class ClientLobby {
        -enum ClientState
        -std::atomic<ClientState> m_state
        -bool m_spectator
        +connectionAccepted(Event*)
        +startSelection(Event*)
        +finishedLoadingWorld()
    }
    
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
```

Sources:
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

### Server Lobby State Machine

The `ServerLobby` manages the server-side game session through a state machine:

```mermaid
stateDiagram-v2
    [*] --> SET_PUBLIC_ADDRESS: Initialize
    SET_PUBLIC_ADDRESS --> REGISTER_SELF_ADDRESS: If WAN game
    SET_PUBLIC_ADDRESS --> WAITING_FOR_START_GAME: If LAN game
    REGISTER_SELF_ADDRESS --> WAITING_FOR_START_GAME: Server registered
    WAITING_FOR_START_GAME --> SELECTING: Start race command
    SELECTING --> LOAD_WORLD: All players voted
    LOAD_WORLD --> WAIT_FOR_WORLD_LOADED: Loading
    WAIT_FOR_WORLD_LOADED --> WAIT_FOR_RACE_STARTED: All loaded
    WAIT_FOR_RACE_STARTED --> RACING: All started
    RACING --> RESULT_DISPLAY: Race finished
    RESULT_DISPLAY --> WAITING_FOR_START_GAME: Back to lobby
```

Sources:
- [src/network/protocols/server_lobby.cpp:104-138]() (State machine documentation)
- [src/network/protocols/server_lobby.hpp:55-68]() (ServerState enum)

### Client Lobby State Machine

The `ClientLobby` manages the client-side game session:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initialize
    NONE --> LINKED: ENet connection established
    LINKED --> REQUESTING_CONNECTION: Request connection
    REQUESTING_CONNECTION --> CONNECTED: Connection accepted
    CONNECTED --> SELECTING_ASSETS: Start kart selection
    SELECTING_ASSETS --> RACING: Server starts race
    RACING --> RACE_FINISHED: Race ends
    RACE_FINISHED --> DONE: Send results to server
    DONE --> EXITING: Terminate
```

Sources:
- [src/network/protocols/client_lobby.cpp:100-116]() (State machine documentation)
- [src/network/protocols/client_lobby.hpp:83-94]() (ClientState enum)

## Connection Establishment Process

SuperTuxKart implements a sophisticated connection process that works even when clients and servers are behind NAT routers:

```mermaid
sequenceDiagram
    participant Client
    participant STKServer as "STK Addons Server"
    participant Server
    
    Client->>STKServer: Get server list (get-all)
    STKServer-->>Client: Server list with IPs/ports
    
    Client->>STKServer: Register connection request (join-server-key)
    Note right of Client: Client generates AES key/IV
    STKServer-->>Client: Connection registered
    
    Server->>STKServer: Poll connection requests
    STKServer-->>Server: Client connection request with client info
    
    Server->>Client: NAT punch through ("aloha-stk" packet)
    Note right of Client: Client can detect correct server IP/port
    
    Client->>Server: ENet connection request
    Server-->>Client: Connection accepted (LE_CONNECTION_ACCEPTED)
    
    Note over Client,Server: Connection established
```

Sources:
- [src/network/stk_host.cpp:100-187]() (Connection documentation)
- [src/network/protocols/connect_to_server.cpp]()
- [src/network/protocols/connect_to_peer.cpp]()

### NAT Traversal Techniques

The network system uses several techniques to establish connections through NAT:

1. **STUN Protocol** - Discovers the public IP/port of clients and servers
2. **Central Server Mediation** - STK addons server facilitates connections
3. **NAT Punch-through** - Special "aloha-stk" packet helps clients find the correct server port
4. **Connection Interception** - The client intercepts packets to detect the correct server address

Sources:
- [src/network/stk_host.cpp:397-630]() (STUN implementation)
- [src/network/protocols/connect_to_server.cpp:397-434]() (interceptCallback method)

## Game Setup and Synchronization

### GameSetup

The `GameSetup` class manages data about the game session:

```mermaid
classDiagram
    class GameSetup {
        -std::vector<std::string> m_tracks
        -unsigned m_laps
        -bool m_reverse
        -std::atomic_bool m_is_grand_prix
        -int m_extra_server_info
        +setRace(const PeerVote&)
        +loadWorld()
        +sortPlayersForGame()
        +isGrandPrix() bool
        +addServerInfo(NetworkString*)
    }
```

Sources:
- [src/network/game_setup.hpp]()
- [src/network/game_setup.cpp]()

### World Loading and Synchronization

When a game session starts, the following sequence occurs:

1. Server collects votes for track/settings
2. Server sends `LE_LOAD_WORLD` to all clients
3. Clients configure remote karts and load the world
4. Clients send `LE_CLIENT_LOADED_WORLD` when ready
5. Server waits for all clients to be ready
6. Server starts the race with `LE_START_RACE`
7. Game protocols synchronize race events

```mermaid
sequenceDiagram
    participant Server
    participant Client
    
    Note over Server,Client: Kart Selection Phase
    Client->>Server: Send track/settings votes
    Server->>Client: LE_LOAD_WORLD with game parameters
    
    Note over Client: Configure remote karts
    Note over Client: Load world
    
    Client->>Server: LE_CLIENT_LOADED_WORLD
    Note over Server: Wait for all clients
    
    Server->>Client: LE_START_RACE
    
    Note over Server,Client: Racing Phase (GameProtocol active)
    Client->>Server: Player inputs
    Server->>Client: Authoritative game state
```

Sources:
- [src/network/protocols/lobby_protocol.cpp:74-163]() (loadWorld implementation)
- [src/network/protocols/server_lobby.cpp:952-962]() (checkPeersReady implementation)

## Protocol Messages

The network system uses a defined set of message types for communication:

| Message Type | Description |
|--------------|-------------|
| LE_CONNECTION_REQUESTED | Client requests connection to server |
| LE_CONNECTION_ACCEPTED | Server accepts client connection |
| LE_CONNECTION_REFUSED | Server refuses client connection |
| LE_SERVER_INFO | Server information (game mode, difficulty, etc.) |
| LE_LOAD_WORLD | Command to load the world with parameters |
| LE_CLIENT_LOADED_WORLD | Client notifies server that world is loaded |
| LE_START_RACE | Server commands clients to start race |
| LE_RACE_FINISHED | Race has finished, display results |
| LE_KART_SELECTION | Player selected kart info |
| LE_VOTE | Track/settings vote |
| LE_CHAT | Chat message |
| LE_LIVE_JOIN | Client requests to join ongoing race |

Sources:
- [src/network/protocols/lobby_protocol.hpp:49-84]() (LE_ enum values)

## Spectator Mode and Live Join

The networking system supports spectator mode and live joining:

- Spectators can watch ongoing races without participating
- Players can join an ongoing race if server enables live joining
- Late-joining players are properly synchronized with the game state

Sources:
- [src/network/protocols/client_lobby.cpp:342-362]() (addAllPlayers with spectator handling)
- [src/network/protocols/server_lobby.hpp:297-304]() (Live join methods)

## Security Features

SuperTuxKart's networking implements several security features:

- **AES Encryption** - Secures sensitive data during transmission
- **Server Validation** - Through the STK addons server
- **Player Authentication** - For online accounts
- **Kick/Ban System** - Servers can remove problematic players
- **Connection Validation** - Prevents unauthorized clients

Sources:
- [src/network/stk_peer.cpp:190-193]() (setCrypto method)
- [src/network/protocols/connect_to_server.cpp:539-570]() (finalizeConnectionRequest with encryption)
- [src/network/protocols/server_lobby.cpp:583-593]() (kickHost method)

## Networking Use Cases

### Dedicated Server

A server can run in dedicated mode (headless):
- No graphics or input required
- Can be configured via server configuration files
- Supports all game modes
- Can run as a ranked server (submitting results to STK addons server)

### LAN Play

For local network play:
- No internet connection required
- Server discovery via broadcast
- Direct connection between clients and server
- No account authentication needed

### Online Play

For internet multiplayer:
- NAT traversal to connect through routers
- Server registration with STK addons server
- Ranked mode for tracking player statistics
- Chat, voting, and player management features

Sources:
- [src/network/stk_host.cpp:258-304]() (STKHost constructor with server/client setup)
- [src/network/protocols/server_lobby.cpp:173-180]() (Server ranking implementation)

## Networking

# Networking

The networking system in SuperTuxKart enables multiplayer gameplay both over LAN and the internet. This document explains the core networking architecture, connection establishment process, and synchronization mechanisms used to facilitate online racing.

For information about the race management and game modes, see [Race and Game Modes](#3.2). For user interface components related to networking, see [User Interface](#4).

## Network Architecture Overview

SuperTuxKart uses a client-server architecture for multiplayer. One instance runs as a server (either a dedicated server or a player's instance), while others connect as clients. The system implements various techniques for NAT traversal to work across different network configurations.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Core Layer"
        STKHost["STKHost"]
        Network["Network"]
        Event["Event"]
        STKPeer["STKPeer"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol"]
        LobbyProtocol["LobbyProtocol"]
        ServerLobby["ServerLobby"]
        ClientLobby["ClientLobby"]
        GameProtocol["GameProtocol"]
        GameEventsProtocol["GameEventsProtocol"]
    end
    
    subgraph "Connection Management"
        ConnectToServer["ConnectToServer"]
        ConnectToPeer["ConnectToPeer"]
    end
    
    subgraph "Game State"
        GameSetup["GameSetup"]
        RaceEventManager["RaceEventManager"]
    end
    
    STKHost --> Network
    STKHost --> STKPeer
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
    Protocol <|-- GameProtocol
    Protocol <|-- GameEventsProtocol
    ServerLobby --> GameSetup
    ClientLobby --> GameSetup
    ConnectToServer --> STKHost
    ConnectToPeer --> STKHost
    Event --> STKPeer
    GameProtocol --> RaceEventManager
    GameEventsProtocol --> RaceEventManager
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

## Core Network Components

### STKHost

`STKHost` is the central component that manages all network communications. It is the main interface between the game and the network layer.

Responsibilities:
- Managing connections to peers
- Sending and receiving network packets
- Handling network events
- Address discovery through STUN for NAT traversal
- Supporting both IPv4 and IPv6 connections

```mermaid
classDiagram
    class STKHost {
        -Network* m_network
        -std::map<ENetPeer*, std::shared_ptr<STKPeer>> m_peers
        -std::unique_ptr<SocketAddress> m_public_address
        -std::string m_public_ipv6_address
        +static get() STKHost*
        +sendPacketToAllPeers(NetworkString*, bool)
        +getPeerCount() unsigned
        +findPeerByHostId(uint32_t) std::shared_ptr<STKPeer>
        +startListening()
        +setPublicAddress(short family)
    }
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/stk_host.cpp]()

### STKPeer

The `STKPeer` class represents a remote player in the network:

```mermaid
classDiagram
    class STKPeer {
        -ENetPeer* m_enet_peer
        -std::vector<std::shared_ptr<NetworkPlayerProfile>> m_players
        -std::unique_ptr<Crypto> m_crypto
        -std::atomic_bool m_validated
        -std::atomic_bool m_waiting_for_game
        -std::atomic_bool m_spectator
        +sendPacket(NetworkString*, bool, bool)
        +isConnected() bool
        +disconnect()
        +kick()
        +getPing() uint32_t
        +setValidated(bool)
        +setCrypto(std::unique_ptr<Crypto>&&)
    }
```

Sources:
- [src/network/stk_peer.hpp]()
- [src/network/stk_peer.cpp]()

### Event System

The `Event` class encapsulates network events such as connections, disconnections, and messages:

```mermaid
classDiagram
    class Event {
        -NetworkString* m_data
        -EVENT_TYPE m_type
        -std::shared_ptr<STKPeer> m_peer
        -uint64_t m_arrival_time
        +getType() EVENT_TYPE
        +getPeerSP() std::shared_ptr<STKPeer>
        +data() NetworkString&
        +isSynchronous() bool
    }
    
    class EVENT_TYPE {
        <<enumeration>>
        EVENT_TYPE_CONNECTED
        EVENT_TYPE_DISCONNECTED
        EVENT_TYPE_MESSAGE
    }
```

Sources:
- [src/network/event.hpp]()
- [src/network/event.cpp]()

## Protocol System

SuperTuxKart networking uses a protocol-based architecture to handle different aspects of network communication.

### Protocol Hierarchy

```mermaid
classDiagram
    class Protocol {
        +getProtocolID() uint32_t
        +notifyEvent(Event*) bool
        +notifyEventAsynchronous(Event*) bool
        +update(int ticks)
        +asynchronousUpdate()
    }
    
    class LobbyProtocol {
        +enum LE_CONNECTION_REQUESTED
        +enum LE_CONNECTION_ACCEPTED
        +enum LE_LOAD_WORLD
        +setup()
        +loadWorld()
        +configRemoteKart()
    }
    
    class ServerLobby {
        -enum ServerState
        -std::atomic<ServerState> m_state
        -std::weak_ptr<STKPeer> m_server_owner
        +connectionRequested(Event*)
        +startSelection()
        +updatePlayerList()
    }
    
    class ClientLobby {
        -enum ClientState
        -std::atomic<ClientState> m_state
        -bool m_spectator
        +connectionAccepted(Event*)
        +startSelection(Event*)
        +finishedLoadingWorld()
    }
    
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
```

Sources:
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

### Server Lobby State Machine

The `ServerLobby` manages the server-side game session through a state machine:

```mermaid
stateDiagram-v2
    [*] --> SET_PUBLIC_ADDRESS: Initialize
    SET_PUBLIC_ADDRESS --> REGISTER_SELF_ADDRESS: If WAN game
    SET_PUBLIC_ADDRESS --> WAITING_FOR_START_GAME: If LAN game
    REGISTER_SELF_ADDRESS --> WAITING_FOR_START_GAME: Server registered
    WAITING_FOR_START_GAME --> SELECTING: Start race command
    SELECTING --> LOAD_WORLD: All players voted
    LOAD_WORLD --> WAIT_FOR_WORLD_LOADED: Loading
    WAIT_FOR_WORLD_LOADED --> WAIT_FOR_RACE_STARTED: All loaded
    WAIT_FOR_RACE_STARTED --> RACING: All started
    RACING --> RESULT_DISPLAY: Race finished
    RESULT_DISPLAY --> WAITING_FOR_START_GAME: Back to lobby
```

Sources:
- [src/network/protocols/server_lobby.cpp:104-138]() (State machine documentation)
- [src/network/protocols/server_lobby.hpp:55-68]() (ServerState enum)

### Client Lobby State Machine

The `ClientLobby` manages the client-side game session:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initialize
    NONE --> LINKED: ENet connection established
    LINKED --> REQUESTING_CONNECTION: Request connection
    REQUESTING_CONNECTION --> CONNECTED: Connection accepted
    CONNECTED --> SELECTING_ASSETS: Start kart selection
    SELECTING_ASSETS --> RACING: Server starts race
    RACING --> RACE_FINISHED: Race ends
    RACE_FINISHED --> DONE: Send results to server
    DONE --> EXITING: Terminate
```

Sources:
- [src/network/protocols/client_lobby.cpp:100-116]() (State machine documentation)
- [src/network/protocols/client_lobby.hpp:83-94]() (ClientState enum)

## Connection Establishment Process

SuperTuxKart implements a sophisticated connection process that works even when clients and servers are behind NAT routers:

```mermaid
sequenceDiagram
    participant Client
    participant STKServer as "STK Addons Server"
    participant Server
    
    Client->>STKServer: Get server list (get-all)
    STKServer-->>Client: Server list with IPs/ports
    
    Client->>STKServer: Register connection request (join-server-key)
    Note right of Client: Client generates AES key/IV
    STKServer-->>Client: Connection registered
    
    Server->>STKServer: Poll connection requests
    STKServer-->>Server: Client connection request with client info
    
    Server->>Client: NAT punch through ("aloha-stk" packet)
    Note right of Client: Client can detect correct server IP/port
    
    Client->>Server: ENet connection request
    Server-->>Client: Connection accepted (LE_CONNECTION_ACCEPTED)
    
    Note over Client,Server: Connection established
```

Sources:
- [src/network/stk_host.cpp:100-187]() (Connection documentation)
- [src/network/protocols/connect_to_server.cpp]()
- [src/network/protocols/connect_to_peer.cpp]()

### NAT Traversal Techniques

The network system uses several techniques to establish connections through NAT:

1. **STUN Protocol** - Discovers the public IP/port of clients and servers
2. **Central Server Mediation** - STK addons server facilitates connections
3. **NAT Punch-through** - Special "aloha-stk" packet helps clients find the correct server port
4. **Connection Interception** - The client intercepts packets to detect the correct server address

Sources:
- [src/network/stk_host.cpp:397-630]() (STUN implementation)
- [src/network/protocols/connect_to_server.cpp:397-434]() (interceptCallback method)

## Game Setup and Synchronization

### GameSetup

The `GameSetup` class manages data about the game session:

```mermaid
classDiagram
    class GameSetup {
        -std::vector<std::string> m_tracks
        -unsigned m_laps
        -bool m_reverse
        -std::atomic_bool m_is_grand_prix
        -int m_extra_server_info
        +setRace(const PeerVote&)
        +loadWorld()
        +sortPlayersForGame()
        +isGrandPrix() bool
        +addServerInfo(NetworkString*)
    }
```

Sources:
- [src/network/game_setup.hpp]()
- [src/network/game_setup.cpp]()

### World Loading and Synchronization

When a game session starts, the following sequence occurs:

1. Server collects votes for track/settings
2. Server sends `LE_LOAD_WORLD` to all clients
3. Clients configure remote karts and load the world
4. Clients send `LE_CLIENT_LOADED_WORLD` when ready
5. Server waits for all clients to be ready
6. Server starts the race with `LE_START_RACE`
7. Game protocols synchronize race events

```mermaid
sequenceDiagram
    participant Server
    participant Client
    
    Note over Server,Client: Kart Selection Phase
    Client->>Server: Send track/settings votes
    Server->>Client: LE_LOAD_WORLD with game parameters
    
    Note over Client: Configure remote karts
    Note over Client: Load world
    
    Client->>Server: LE_CLIENT_LOADED_WORLD
    Note over Server: Wait for all clients
    
    Server->>Client: LE_START_RACE
    
    Note over Server,Client: Racing Phase (GameProtocol active)
    Client->>Server: Player inputs
    Server->>Client: Authoritative game state
```

Sources:
- [src/network/protocols/lobby_protocol.cpp:74-163]() (loadWorld implementation)
- [src/network/protocols/server_lobby.cpp:952-962]() (checkPeersReady implementation)

## Protocol Messages

The network system uses a defined set of message types for communication:

| Message Type | Description |
|--------------|-------------|
| LE_CONNECTION_REQUESTED | Client requests connection to server |
| LE_CONNECTION_ACCEPTED | Server accepts client connection |
| LE_CONNECTION_REFUSED | Server refuses client connection |
| LE_SERVER_INFO | Server information (game mode, difficulty, etc.) |
| LE_LOAD_WORLD | Command to load the world with parameters |
| LE_CLIENT_LOADED_WORLD | Client notifies server that world is loaded |
| LE_START_RACE | Server commands clients to start race |
| LE_RACE_FINISHED | Race has finished, display results |
| LE_KART_SELECTION | Player selected kart info |
| LE_VOTE | Track/settings vote |
| LE_CHAT | Chat message |
| LE_LIVE_JOIN | Client requests to join ongoing race |

Sources:
- [src/network/protocols/lobby_protocol.hpp:49-84]() (LE_ enum values)

## Spectator Mode and Live Join

The networking system supports spectator mode and live joining:

- Spectators can watch ongoing races without participating
- Players can join an ongoing race if server enables live joining
- Late-joining players are properly synchronized with the game state

Sources:
- [src/network/protocols/client_lobby.cpp:342-362]() (addAllPlayers with spectator handling)
- [src/network/protocols/server_lobby.hpp:297-304]() (Live join methods)

## Security Features

SuperTuxKart's networking implements several security features:

- **AES Encryption** - Secures sensitive data during transmission
- **Server Validation** - Through the STK addons server
- **Player Authentication** - For online accounts
- **Kick/Ban System** - Servers can remove problematic players
- **Connection Validation** - Prevents unauthorized clients

Sources:
- [src/network/stk_peer.cpp:190-193]() (setCrypto method)
- [src/network/protocols/connect_to_server.cpp:539-570]() (finalizeConnectionRequest with encryption)
- [src/network/protocols/server_lobby.cpp:583-593]() (kickHost method)

## Networking Use Cases

### Dedicated Server

A server can run in dedicated mode (headless):
- No graphics or input required
- Can be configured via server configuration files
- Supports all game modes
- Can run as a ranked server (submitting results to STK addons server)

### LAN Play

For local network play:
- No internet connection required
- Server discovery via broadcast
- Direct connection between clients and server
- No account authentication needed

### Online Play

For internet multiplayer:
- NAT traversal to connect through routers
- Server registration with STK addons server
- Ranked mode for tracking player statistics
- Chat, voting, and player management features

Sources:
- [src/network/stk_host.cpp:258-304]() (STKHost constructor with server/client setup)
- [src/network/protocols/server_lobby.cpp:173-180]() (Server ranking implementation)

---

# Page: Server and Client Implementation

# Server and Client Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/network/event.cpp
- src/network/event.hpp
- src/network/game_setup.cpp
- src/network/game_setup.hpp
- src/network/protocols/client_lobby.cpp
- src/network/protocols/client_lobby.hpp
- src/network/protocols/connect_to_peer.cpp
- src/network/protocols/connect_to_peer.hpp
- src/network/protocols/connect_to_server.cpp
- src/network/protocols/connect_to_server.hpp
- src/network/protocols/lobby_protocol.cpp
- src/network/protocols/lobby_protocol.hpp
- src/network/protocols/server_lobby.cpp
- src/network/protocols/server_lobby.hpp
- src/network/stk_host.cpp
- src/network/stk_host.hpp
- src/network/stk_peer.cpp
- src/network/stk_peer.hpp

</details>



This page describes the network architecture for multiplayer in SuperTuxKart, focusing on the client-server implementation. It explains how servers host games and clients connect to them, the protocols used for communication, and the state management for coordinating gameplay across the network.

For information about general networking concepts, see [Networking Overview](#5). For details about multiplayer synchronization, see [Multiplayer Synchronization](#5.2).

## Architecture Overview

SuperTuxKart's networking model follows a client-server architecture where:
- One instance serves as the game server, hosting and managing the multiplayer session
- Multiple client instances connect to the server to participate in the game
- The server is authoritative and handles game state, while clients send inputs and render the received state
- Communication occurs through the ENet networking library, providing both reliable and unreliable transmission channels

```mermaid
graph TD
    subgraph "Server"
        STKHost_S["STKHost"]
        ServerLobby["ServerLobby"]
        GameSetup_S["GameSetup"]
    end
    
    subgraph "Client"
        STKHost_C["STKHost"]
        ClientLobby["ClientLobby"]
        GameSetup_C["GameSetup"]
    end
    
    STKHost_S --> ServerLobby
    ServerLobby --> GameSetup_S
    
    STKHost_C --> ClientLobby
    ClientLobby --> GameSetup_C
    
    STKHost_C -- "Connection Request" --> STKHost_S
    STKHost_S -- "Game State Updates" --> STKHost_C
    ClientLobby -- "Player Actions" --> ServerLobby
    ServerLobby -- "Game Events" --> ClientLobby
```

Sources:
- [src/network/stk_host.hpp:71-197]()
- [src/network/stk_host.cpp:109-197]()
- [src/network/protocols/server_lobby.hpp:51-62]()
- [src/network/protocols/client_lobby.hpp:61-78]()

## Core Network Components

### STKHost

`STKHost` serves as the foundation of the networking system, managing connections and providing an abstraction layer over ENet. It:
- Creates and manages the ENet host for network communication
- Handles peer connections/disconnections
- Provides methods for sending and receiving packets
- Manages address discovery and NAT traversal using STUN
- Can function in both server and client modes

```mermaid
classDiagram
    class STKHost {
        -m_peers: map~ENetPeer*, STKPeer~
        -m_network: Network*
        -m_host_id: uint32_t
        -m_public_address: SocketAddress
        +getPeers(): vector~STKPeer~
        +sendPacketToAllPeers(data, reliable)
        +startListening()
        +setPublicAddress()
    }
    
    class STKPeer {
        -m_enet_peer: ENetPeer*
        -m_host_id: uint32_t
        -m_players: vector~NetworkPlayerProfile~
        -m_waiting_for_game: bool
        +sendPacket(data, reliable)
        +disconnect()
        +kick()
    }
    
    STKHost "1" *-- "0..*" STKPeer : manages
```

Sources:
- [src/network/stk_host.hpp:71-197]()
- [src/network/stk_host.cpp:258-381]()
- [src/network/stk_peer.hpp:75-186]()
- [src/network/stk_peer.cpp:38-57]()

### LobbyProtocol System

The lobby system is built on the `LobbyProtocol` base class, which is specialized into `ServerLobby` and `ClientLobby` for the server and client sides respectively. These classes:
- Coordinate game setup, including kart and track selection
- Manage the state transitions between lobby, selection, racing, and results
- Handle player votes and game configuration
- Orchestrate the loading of the game world

```mermaid
classDiagram
    class Protocol {
        <<abstract>>
        +setup()
        +update(ticks)
        +asynchronousUpdate()
    }
    
    class LobbyProtocol {
        <<abstract>>
        #m_game_setup: GameSetup*
        #m_peers_votes: map~uint32_t, PeerVote~
        +setup()
        +loadWorld()
        +startVotingPeriod()
    }
    
    class ServerLobby {
        -m_state: ServerState
        -m_server_owner: STKPeer
        -m_peers_ready: map~STKPeer, bool~
        +handlePlayerVote()
        +startSelection()
        +finishedLoadingWorld()
    }
    
    class ClientLobby {
        -m_state: ClientState
        -m_server: Server
        -m_waiting_for_game: bool
        +connectionAccepted()
        +receivePlayerVote()
        +startSelection()
    }
    
    class GameSetup {
        -m_tracks: vector~string~
        -m_laps: unsigned
        -m_is_grand_prix: bool
        +setRace(vote)
        +loadWorld()
        +sortPlayersForGame()
    }
    
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
    LobbyProtocol "1" *-- "1" GameSetup
```

Sources:
- [src/network/protocols/lobby_protocol.hpp:41-269]()
- [src/network/protocols/lobby_protocol.cpp:49-64]()
- [src/network/protocols/server_lobby.hpp:51-351]()
- [src/network/protocols/client_lobby.hpp:61-206]()
- [src/network/game_setup.hpp:38-147]()

## Connection Process

The connection process between clients and servers involves several steps and protocols:

```mermaid
sequenceDiagram
    participant Client as Client
    participant CTS as ConnectToServer
    participant CTP as ConnectToPeer
    participant Server as Server
    
    Client->>Client: Create STKHost
    Client->>CTS: Instantiate ConnectToServer
    CTS->>CTS: Set Public Address (STUN)
    
    alt WAN Connection
        CTS->>Server: Register with Master Server
        Server->>CTS: Connection Token
    end
    
    CTS->>Server: Connection Request
    Server->>CTP: Start ConnectToPeer
    CTP->>Client: Send "aloha-stk" (NAT traversal)
    
    Client->>Server: Authentication (optional encryption)
    Server->>Client: Accept/Reject Connection
    
    alt Connection Accepted
        Server->>Client: Server Info
        Client->>Server: Join Lobby
    end
```

The connection process uses:
1. `ConnectToServer` protocol on the client side to establish a connection to the server
2. `ConnectToPeer` protocol on the server side to accept incoming connections
3. NAT traversal techniques to connect peers behind firewalls
4. Optional encryption for secure connections using AES

Sources:
- [src/network/protocols/connect_to_server.cpp:82-186]()
- [src/network/protocols/connect_to_server.cpp:349-492]()
- [src/network/protocols/connect_to_peer.cpp:30-95]()
- [src/network/protocols/server_lobby.cpp:636-752]()
- [src/network/protocols/client_lobby.cpp:404-579]()

## State Management

Both ServerLobby and ClientLobby implement finite state machines to track the game's progress:

```mermaid
stateDiagram-v2
    state "Server States" as ServerStates {
        [*] --> SET_PUBLIC_ADDRESS: Server Start
        SET_PUBLIC_ADDRESS --> REGISTER_SELF_ADDRESS: IPv4/IPv6 Set
        REGISTER_SELF_ADDRESS --> WAITING_FOR_START_GAME: Server Registered
        
        WAITING_FOR_START_GAME --> SELECTING: Game Start
        SELECTING --> LOAD_WORLD: All Selection Complete
        LOAD_WORLD --> WAIT_FOR_WORLD_LOADED: Server Loaded
        WAIT_FOR_WORLD_LOADED --> WAIT_FOR_RACE_STARTED: All Clients Ready
        WAIT_FOR_RACE_STARTED --> RACING: Race Start
        RACING --> RESULT_DISPLAY: Race Complete
        RESULT_DISPLAY --> WAITING_FOR_START_GAME: Back to Lobby
    }
    
    state "Client States" as ClientStates {
        [*] --> LINKED: Client Start
        LINKED --> REQUESTING_CONNECTION: Connection Requested
        REQUESTING_CONNECTION --> CONNECTED: Connection Accepted
        
        CONNECTED --> SELECTING_ASSETS: Server Starts Selection
        SELECTING_ASSETS --> RACING: World Loaded
        RACING --> RACE_FINISHED: Race Complete
        RACE_FINISHED --> DONE: Results Shown
        DONE --> CONNECTED: Back to Lobby
    }
```

The state machines ensure synchronization between the server and clients throughout the game lifecycle.

Sources:
- [src/network/protocols/server_lobby.hpp:55-69]()
- [src/network/protocols/server_lobby.cpp:825-935]()
- [src/network/protocols/client_lobby.hpp:83-94]()
- [src/network/protocols/client_lobby.cpp:404-535]()

## Server Implementation Details

The server implementation centers around the `ServerLobby` class, which extends `LobbyProtocol`:

### Server Responsibilities
1. **Connection Management**
   - Accept or reject incoming connections
   - Validate clients (including optional online validation)
   - Track connected players and their states

2. **Game Flow Control**
   - Coordinate the game state transitions
   - Manage kart and track selection
   - Collect votes and determine consensus
   - Signal clients to load the world and start races

3. **Game Asset Management**
   - Track available karts and tracks
   - Ensure clients have required assets
   - Support addon management

4. **Player Management**
   - Handle player join/leave events
   - Manage player teams
   - Support live join and spectator modes

### Server States Explained

- **SET_PUBLIC_ADDRESS**: Server discovers its public IP address using STUN
- **REGISTER_SELF_ADDRESS**: Server registers with STK online services (for WAN games)
- **WAITING_FOR_START_GAME**: Players are in the lobby waiting for game start
- **SELECTING**: Players are selecting karts and voting for tracks
- **LOAD_WORLD**: Server is loading the world based on selections
- **WAIT_FOR_WORLD_LOADED**: Waiting for all clients to load the world
- **WAIT_FOR_RACE_STARTED**: Waiting for all clients to start the race
- **RACING**: Game is in progress
- **RESULT_DISPLAY**: Showing race results to players

Sources:
- [src/network/protocols/server_lobby.cpp:143-216]()
- [src/network/protocols/server_lobby.cpp:367-417]()
- [src/network/protocols/server_lobby.cpp:825-935]()

## Client Implementation Details

The client implementation is centered around the `ClientLobby` class:

### Client Responsibilities
1. **Server Connection**
   - Connect to the server using ConnectToServer protocol
   - Handle authentication and encryption if needed
   - Process server acceptance/rejection

2. **Game Setup**
   - Send player information to the server
   - Handle kart selection and track voting
   - Process server game configuration

3. **Game Synchronization**
   - Load the world when instructed by the server
   - Manage local player inputs
   - Apply game state updates from the server

4. **UI Coordination**
   - Update lobby UI with player list and server info
   - Show game progress and race results
   - Handle chat and player interactions

### Client States Explained

- **LINKED**: Initial state after creating STKHost
- **REQUESTING_CONNECTION**: Sending connection request to server
- **CONNECTED**: In the lobby, waiting for game to start
- **SELECTING_ASSETS**: Selecting karts and tracks
- **RACING**: Game is in progress
- **RACE_FINISHED**: Race is complete, showing results
- **DONE**: Ready to return to lobby
- **EXITING**: Disconnecting from server

Sources:
- [src/network/protocols/client_lobby.cpp:118-169]()
- [src/network/protocols/client_lobby.cpp:404-535]()
- [src/network/protocols/client_lobby.cpp:656-710]()

## Event System

Communication between server and client is handled through an event system:

```mermaid
graph TD
    subgraph "Server"
        ServerLobby["ServerLobby"]
        ServerEvents["Event Handler"]
    end
    
    subgraph "Client"
        ClientLobby["ClientLobby"]
        ClientEvents["Event Handler"]
    end
    
    ClientLobby -- "Send Event" --> ServerEvents
    ServerEvents -- "Process Event" --> ServerLobby
    ServerLobby -- "Send Event" --> ClientEvents
    ClientEvents -- "Process Event" --> ClientLobby
    
    ServerEvents -- "LE_CONNECTION_REQUESTED" --> ServerLobby
    ServerEvents -- "LE_KART_SELECTION" --> ServerLobby
    ServerEvents -- "LE_VOTE" --> ServerLobby
    
    ServerLobby -- "LE_CONNECTION_ACCEPTED" --> ClientEvents
    ServerLobby -- "LE_UPDATE_PLAYER_LIST" --> ClientEvents
    ServerLobby -- "LE_START_RACE" --> ClientEvents
```

Key event types include:
- **LE_CONNECTION_REQUESTED**: Client requesting connection to server
- **LE_CONNECTION_ACCEPTED/REFUSED**: Server response to connection request
- **LE_SERVER_INFO**: Server configuration information
- **LE_UPDATE_PLAYER_LIST**: Updated list of connected players
- **LE_KART_SELECTION**: Player's kart selection
- **LE_VOTE**: Player's track vote
- **LE_LOAD_WORLD**: Signal to load the game world
- **LE_START_RACE**: Signal to start the race
- **LE_RACE_FINISHED**: Race completion notification

Sources:
- [src/network/protocols/lobby_protocol.hpp:50-84]()
- [src/network/event.hpp:41-58]()
- [src/network/event.cpp:42-106]()
- [src/network/protocols/server_lobby.cpp:419-444]()
- [src/network/protocols/server_lobby.cpp:596-635]()
- [src/network/protocols/client_lobby.cpp:184-221]()
- [src/network/protocols/client_lobby.cpp:224-254]()

## GameSetup and World Loading

The `GameSetup` class is responsible for:
1. Storing race configuration (track, laps, reverse, etc.)
2. Loading the game world based on selections
3. Managing player sorting for different game modes
4. Handling special game modes like Grand Prix

When a race is about to begin:
1. The server finalizes track selection based on votes
2. The server instructs all clients to load the world
3. Each client loads the world and configures local players
4. Clients notify the server when world loading is complete
5. Once all clients are ready, the server starts the race

Sources:
- [src/network/game_setup.hpp:38-147]()
- [src/network/game_setup.cpp:42-70]()
- [src/network/game_setup.cpp:73-116]()
- [src/network/protocols/lobby_protocol.cpp:74-100]()
- [src/network/protocols/client_lobby.cpp:273-367]()

## Security and Validation

The server-client system includes several security mechanisms:

1. **Connection Validation**
   - Optional encryption using AES
   - Player authentication via STK online services
   - Ban list management for problematic players

2. **Cheat Prevention**
   - Server is authoritative for game state
   - Critical game decisions are made by the server
   - Input validation for client messages

3. **Anti-Abuse Measures**
   - Rate limiting for chat messages
   - Kick functionality for server owners
   - High ping detection and management

Sources:
- [src/network/protocols/server_lobby.cpp:447-551]()
- [src/network/stk_peer.cpp:89-95]()
- [src/network/protocols/connect_to_server.cpp:495-520]()

## Conclusion

The server and client implementation in SuperTuxKart provides a robust foundation for multiplayer gameplay. The system's architecture is designed to handle the complexities of network communication while maintaining synchronized game state across all clients.

The LobbyProtocol hierarchy, with ServerLobby and ClientLobby specializations, creates a clear separation of responsibilities while sharing common functionality. The state machine approach helps manage the game flow and ensures all participants transition through game phases together.

This system successfully addresses key multiplayer challenges including:
- Connection establishment across various network configurations
- Player and game state synchronization
- Track and kart selection coordination
- Race management and results distribution

---

# Page: Multiplayer Synchronization

# Multiplayer Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modes/follow_the_leader.cpp
- src/modes/follow_the_leader.hpp
- src/modes/linear_world.cpp
- src/modes/linear_world.hpp
- src/modes/standard_race.cpp
- src/modes/standard_race.hpp
- src/modes/three_strikes_battle.cpp
- src/modes/three_strikes_battle.hpp
- src/modes/world.cpp
- src/modes/world.hpp
- src/modes/world_with_rank.cpp
- src/modes/world_with_rank.hpp
- src/network/event.cpp
- src/network/event.hpp
- src/network/game_setup.cpp
- src/network/game_setup.hpp
- src/network/protocols/client_lobby.cpp
- src/network/protocols/client_lobby.hpp
- src/network/protocols/connect_to_peer.cpp
- src/network/protocols/connect_to_peer.hpp
- src/network/protocols/connect_to_server.cpp
- src/network/protocols/connect_to_server.hpp
- src/network/protocols/lobby_protocol.cpp
- src/network/protocols/lobby_protocol.hpp
- src/network/protocols/server_lobby.cpp
- src/network/protocols/server_lobby.hpp
- src/network/stk_host.cpp
- src/network/stk_host.hpp
- src/network/stk_peer.cpp
- src/network/stk_peer.hpp
- src/race/race_manager.cpp
- src/race/race_manager.hpp
- src/states_screens/race_result_gui.cpp
- src/states_screens/race_result_gui.hpp

</details>



This page explains how SuperTuxKart maintains a consistent game state across multiple clients in an online multiplayer session. It covers the network synchronization mechanisms, timing systems, and how race data is coordinated between the server and clients. For information about server and client implementation, see [Server and Client Implementation](#5.1).

## Network Architecture Overview

SuperTuxKart uses a client-server architecture for multiplayer games. The server maintains the authoritative game state, while clients send inputs to the server and receive game state updates.

```mermaid
flowchart TD
    subgraph "Server"
        SHost["STKHost"] --- SLobby["ServerLobby"]
        SLobby --- World["World"]
        SLobby --- REM["RaceEventManager"]
        World --- Physics["Physics"]
        REM --- GEP["GameEventsProtocol"]
    end
    
    subgraph "Client"
        CHost["STKHost"] --- CLobby["ClientLobby"]
        CLobby --- CWorld["World"]
        CLobby --- CREM["RaceEventManager"]
        CWorld --- CPhysics["Physics"]
        CREM --- CGEP["GameEventsProtocol"]
    end
    
    SHost <--"Network Packets"--> CHost
    GEP <--"Game Events"--> CGEP
```

Sources: [src/network/stk_host.cpp:70-145](), [src/network/protocols/server_lobby.cpp:84-138](), [src/network/protocols/client_lobby.cpp:100-116]()

## Time Synchronization

For multiplayer to work correctly, all clients need to have a synchronized view of game time. SuperTuxKart uses a `NetworkTimerSynchronizer` to align client clocks with the server.

```mermaid
sequenceDiagram
    participant Server
    participant Client
    
    Note over Server,Client: Time Synchronization
    
    Server->>Client: Ping Packet with Server Time
    Client->>Client: Calculate Network Latency
    Client->>Client: Adjust Local Time Based on Server Time
    
    Note over Server,Client: During Gameplay
    
    Client->>Server: Player Input
    Server->>Server: Process Input and Update Game State
    Server->>Client: Game State Update with Timestamp
    Client->>Client: Apply State Update at Correct Time
```

Synchronization starts during the lobby phase and continues throughout the game. If synchronization fails before the race starts, players will see a warning message.

Sources: [src/network/protocols/client_lobby.cpp:298-305](), [src/network/stk_host.cpp:239-245]()

## Race Start Synchronization

The race start sequence requires precise timing to ensure all players start simultaneously:

1. Server signals all clients to load the world
2. Clients and server load the world independently
3. Each client signals the server when loading is complete
4. Once all clients are ready, the server sends a race start signal with a future timestamp
5. All clients start the race at exactly the same moment using the synchronized clock

```mermaid
sequenceDiagram
    participant Server as "ServerLobby"
    participant Client as "ClientLobby"
    
    Server->>Client: LE_LOAD_WORLD (Track and Kart Data)
    Client->>Client: Load World
    Client->>Server: LE_CLIENT_LOADED_WORLD
    
    Note over Server: Wait for all clients
    
    Server->>Client: LE_START_RACE (with future start time)
    
    Note over Client: Wait until start time
    
    Note over Client: Begin Race
```

Sources: [src/network/protocols/server_lobby.cpp:965-963](), [src/network/protocols/client_lobby.cpp:339-368]()

## Game State Synchronization

During a race, the server is the authority for game state. This includes:

1. Kart positions and physics
2. Item collection and usage
3. Race progress (lap counting, finish times)
4. Collisions and battle mode hits

### Kart Movement Synchronization

```mermaid
flowchart TD
    subgraph "Client"
        Input["Player Input"] --> CNetwork["Network Layer"]
    end
    
    subgraph "Server"
        SNetwork["Network Layer"] --> SController["NetworkPlayerController"]
        SController --> SKart["Kart Physics"]
        SKart --> SWorld["World State"]
        SWorld --> SUpdate["State Update"]
        SUpdate --> SNetwork
    end
    
    CNetwork --"Input Commands"--> SNetwork
    SNetwork --"State Updates"--> CNetwork
```

The server processes all physics and sends authoritative position updates to clients. Clients apply these updates but may use interpolation to smooth the visual representation.

Sources: [src/modes/world.cpp:483-555](), [src/network/protocols/game_events_protocol.cpp]()

### Item and Powerup Synchronization

Items and powerups are handled by the server to prevent cheating:

1. Server controls item box regeneration and content
2. When a client collects an item, it sends a request to the server
3. Server validates the request and notifies all clients
4. When a client uses a powerup, the server validates and applies the effect

All item randomization uses a shared random seed to ensure consistency.

Sources: [src/modes/linear_world.cpp:324-330](), [src/network/protocols/server_lobby.cpp:989-991]()

## Race Finish and Results Synchronization

Race finish timing is critical for accurate results:

1. When a kart crosses the finish line, its finish time is calculated precisely based on its position
2. The server validates and records official finish times
3. As each player finishes, their results are synchronized to all clients
4. Once all human players finish, AI karts may be auto-finished

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Race Finished (with calculated finish time)
    Server->>Server: Validate Finish
    Server->>All Clients: Update Race Position
    
    Note over Server: When all players finish
    
    Server->>All Clients: LE_RACE_FINISHED (with final results)
    Client->>Server: LE_RACE_FINISHED_ACK
    
    Note over Server: When all acknowledge
    
    Server->>All Clients: LE_BACK_LOBBY
```

For standard races, finish time is calculated by interpolating the exact crossing point of the finish line, ensuring millisecond precision even with network latency.

Sources: [src/modes/linear_world.cpp:502-524](), [src/states_screens/race_result_gui.cpp:402-414]()

## Auto-End Race Feature

In server configurations with `m_auto_end` enabled, the race will automatically end after a timeout period when:

1. All human players have finished the race, or
2. The first player finishes and a timeout period (usually 15-25 seconds) elapses

This prevents players from having to wait indefinitely for AI karts to finish.

Sources: [src/modes/linear_world.cpp:195-208](), [src/modes/linear_world.cpp:522-523]()

## Live Join Mechanism

SuperTuxKart supports "live join" where players can join an ongoing race:

1. New player connects to server during a race
2. Server sends current world state and places new player in the race
3. New player loads the world and synchronizes with current game state
4. New player can begin racing but starts at the back of the pack

Live joining players are initially invisible to others until the server confirms they have fully loaded the world.

Sources: [src/network/protocols/server_lobby.cpp:343-362](), [src/network/protocols/client_lobby.cpp:213-214]()

## Spectator Mode

Players can spectate races without participating:

1. Spectator connects to the server
2. Server sends observation data but no controllable kart
3. Spectator can view the race and switch between different player viewpoints

The spectator mode uses the same synchronization mechanisms but doesn't send control inputs to the server.

Sources: [src/network/protocols/client_lobby.cpp:322-332](), [src/modes/world.cpp:281-296]()

## Battle Mode Synchronization

In battle modes (Three Strikes, Free-For-All, CTF), additional synchronization is needed:

1. Hit detection is performed on the server
2. Server validates and awards points/strikes
3. Flag captures in CTF require position validation
4. Special game objects (e.g., spare tire karts) are server-controlled

The battle timer and score limits are synchronized across all clients.

Sources: [src/modes/three_strikes_battle.cpp:216-285]()

## Network Failure Handling

SuperTuxKart implements several mechanisms to handle network issues:

1. Peers with excessively high ping can be automatically kicked
2. If a client disconnects during a race, their kart is immediately eliminated
3. If the server disconnects, clients receive an error message and return to the main menu
4. Timeouts ensure the game doesn't stall waiting for unresponsive clients

```mermaid
flowchart TD
    Start["Detect Connection Issue"] --> Type{"Issue Type"}
    
    Type -->|"High Ping"| Warn["Warn Player"]
    Warn --> Check{"Still High?"}
    Check -->|"Yes"| Kick["Kick Player"]
    Check -->|"No"| Continue
    
    Type -->|"Timeout"| Disconnect["Disconnect Player"]
    Disconnect --> RemoveKart["Remove Kart from Race"]
    
    Type -->|"Server Crash"| Error["Show Error to Client"]
    Error --> Exit["Return to Main Menu"]
    
    Kick --> RemoveKart
    RemoveKart --> Continue["Continue Race"]
```

Sources: [src/network/stk_host.cpp:240-254](), [src/network/stk_peer.cpp:77-84]()

## Conclusion

The multiplayer synchronization system in SuperTuxKart balances between accuracy and playability. The server maintains authority over the game state while clients focus on responsive input and smooth rendering. Time synchronization forms the foundation of this system, ensuring all players experience a consistent race despite network latency.

By sending only necessary updates and validating critical actions on the server, the game maintains fairness while providing a responsive gameplay experience even on connections with moderate latency.