<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · page 1 Overview · fetched 2026-11-12 -->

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

