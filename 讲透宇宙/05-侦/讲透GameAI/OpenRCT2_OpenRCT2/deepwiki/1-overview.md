<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- cmake/ipo.cmake
- openrct2.common.props
- openrct2.deps.targets
- openrct2.proj
- openrct2.sln
- openrct2.targets
- src/openrct2-cli/CMakeLists.txt
- src/openrct2-cli/openrct2-cli.vcxproj
- src/openrct2-data/openrct2-data.vcxproj
- src/openrct2-deps/openrct2-deps.vcxproj
- src/openrct2-ui/CMakeLists.txt
- src/openrct2-ui/TextComposition.cpp
- src/openrct2-ui/TextComposition.h
- src/openrct2-ui/UiContext.Android.cpp
- src/openrct2-ui/UiContext.Linux.cpp
- src/openrct2-ui/UiContext.Win32.cpp
- src/openrct2-ui/UiContext.cpp
- src/openrct2-ui/UiContext.h
- src/openrct2-ui/UiContext.macOS.mm
- src/openrct2-ui/WindowManager.h
- src/openrct2-win/openrct2-win.cpp
- src/openrct2-win/openrct2-win.vcxproj
- src/openrct2/CMakeLists.txt
- src/openrct2/Context.cpp
- src/openrct2/Context.h
- src/openrct2/platform/Crash.cpp
- src/openrct2/ui/DummyUiContext.cpp
- src/openrct2/ui/UiContext.h
- test/tests/CMakeLists.txt
- test/tests/tests.vcxproj

</details>



OpenRCT2 is an open-source re-implementation of RollerCoaster Tycoon 2, a popular amusement park simulation game. This document provides a high-level overview of the OpenRCT2 system architecture, including its core components and how they interact. For more detailed information about specific subsystems, please refer to the dedicated wiki pages referenced throughout this document.

Sources: [src/openrct2/Context.cpp](), [contributors.md](), [CMakeLists.txt]()

## Project Structure

OpenRCT2 is primarily written in C++ (C++20 standard) and has a modular architecture with clear separation between different components. The project is organized into several main libraries:

- **libopenrct2**: Core game engine (platform-independent)
- **openrct2-ui**: User interface implementation
- **openrct2-cli**: Command-line interface

```mermaid
graph TD
    subgraph "Project Structure"
        libopenrct2["libopenrct2<br>(Core game engine)"]
        ui["openrct2-ui<br>(UI implementation)"]
        cli["openrct2-cli<br>(Command-line interface)"]
        
        ui --> libopenrct2
        cli --> libopenrct2
    end
```

Sources: [CMakeLists.txt:387-392](), [src/openrct2/CMakeLists.txt:22-23](), [src/openrct2-ui/CMakeLists.txt]()

## System Architecture

At the highest level, OpenRCT2's architecture consists of:

- **Core Components**: Central classes that manage the game state and subsystems
- **UI Layer**: Handles window management, rendering, and user input
- **Game Logic**: Manages gameplay elements such as rides, guests, and park management
- **Supporting Systems**: Provides services like localization, networking, scripting, and file I/O

```mermaid
graph TD
    subgraph "Core"
        Context["Context<br>(Central manager)"]
        GameState["GameState<br>(Game data)"]
        ObjectManager["ObjectManager<br>(Game objects)"]
    end

    subgraph "UI Layer"
        UIContext["UIContext<br>(Window management)"]
        WindowManager["WindowManager<br>(UI windows)"]
        Viewport["Viewport<br>(World view)"]
        DrawingEngine["DrawingEngine<br>(Rendering)"]
    end

    subgraph "Game Logic"
        Map["Map System<br>(World tiles)"]
        Ride["Ride System<br>(Attractions)"]
        Park["Park System<br>(Management)"]
        Peep["Peep System<br>(Guests & Staff)"]
    end

    subgraph "Supporting Systems"
        ScriptEngine["Script Engine<br>(Plugins)"]
        Network["Network System<br>(Multiplayer)"]
        Localization["Localization<br>(Translations)"]
        FileIO["IO Systems<br>(Save/Load)"]
    end

    Context --> UIContext
    Context --> GameState
    Context --> ObjectManager
    Context --> ScriptEngine
    Context --> Network
    Context --> Localization

    UIContext --> WindowManager
    UIContext --> Viewport
    UIContext --> DrawingEngine

    GameState --> Map
    GameState --> Ride
    GameState --> Park
    GameState --> Peep

    FileIO --> GameState
    ScriptEngine --> GameState
    Network --> GameState
```

Sources: [src/openrct2/Context.cpp:104-397](), [src/openrct2/Context.h](), [src/openrct2-ui/UiContext.cpp:69-118]()

## Core Components

### Context

The `Context` class is the central manager for all major subsystems in OpenRCT2. It serves as the main entry point and coordinator for the application.

Key responsibilities:
- Initializing and providing access to all subsystems
- Managing the game loop and timing
- Handling scene transitions (title screen, game, editor)
- Coordinating between UI and game logic

```mermaid
classDiagram
    class Context {
        -IPlatformEnvironment _env
        -IAudioContext _audioContext
        -IUiContext _uiContext
        -LocalisationService _localisationService
        -IObjectRepository _objectRepository
        -IObjectManager _objectManager
        -ScriptEngine _scriptEngine
        -NetworkBase _network
        -IScene* _activeScene
        +GetAudioContext()
        +GetUiContext()
        +GetObjectManager()
        +GetObjectRepository()
        +GetScriptEngine()
        +GetNetwork()
        +RunOpenRCT2()
        +GetActiveScene()
        +SetActiveScene()
    }
```

Sources: [src/openrct2/Context.cpp:104-228](), [src/openrct2/Context.h]()

### GameState

The `GameState` class holds all the dynamic game data, including:
- Map and tile elements
- Entities (guests, staff, vehicles)
- Park information and statistics
- Current game date and time
- Scenario objectives

This central data repository is manipulated by various game systems and serves as the source of truth for the game's current state.

Sources: [src/openrct2/GameState.h](), [src/openrct2/Game.h]()

## Game Loop

The game loop is the heart of OpenRCT2's execution flow. It's managed by the `Context` class and handles:
- Processing input events
- Updating game state
- Rendering the game

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Context as "Context"
    participant UIContext as "UIContext"
    participant GameState as "GameState"
    participant DrawingEngine as "DrawingEngine"
    
    Main->>Context: RunOpenRCT2()
    loop Game Loop
        Context->>UIContext: ProcessMessages()
        UIContext->>Context: HandleInput()
        Context->>GameState: Update()
        GameState-->>Context: Update Entities
        Context->>DrawingEngine: Draw()
        DrawingEngine-->>Context: Present Frame
    end
```

Sources: [src/openrct2/Context.cpp:400-500]()

## UI System

### UIContext

The `UIContext` is the main interface between the platform-specific UI and the game. It handles:
- Window creation and management
- Input processing (keyboard, mouse, touch)
- Drawing engine initialization and management
- Platform-specific UI features

```mermaid
classDiagram
    class UiContext {
        -IPlatformUiContext _platformUiContext
        -IWindowManager _windowManager
        -InputManager _inputManager
        -ShortcutManager _shortcutManager
        -IDrawingEngine _drawingEngine
        +ShowMessageBox()
        +CreateWindow()
        +ProcessMessages()
        +GetDrawingEngine()
    }
```

Sources: [src/openrct2-ui/UiContext.cpp:69-118](), [src/openrct2/ui/UiContext.h]()

### Window System

OpenRCT2 uses a custom window system for its in-game UI. Windows are organized hierarchically and can include various widgets like buttons, dropdowns, and viewports.

Key classes:
- `Window`: Base class for all windows
- `Widget`: UI elements within windows
- `WindowManager`: Manages window creation, focus, and events

The game has many specialized window types for different functions, such as the park management, ride management, guest information, and options windows.

Sources: [src/openrct2-ui/windows/Guest.cpp:201-370](), [src/openrct2-ui/windows/Options.cpp](), [src/openrct2-ui/windows/LoadSave.cpp]()

## Game Logic Systems

### Map System

The map system manages the game world, which is divided into tiles. Each tile can contain elements such as:
- Surface (terrain, water)
- Paths and queues
- Track pieces
- Scenery and buildings
- Walls and entrances

The map is the physical foundation of the game world where all park construction takes place.

Sources: [src/openrct2/world/Map.h]()

### Entity System

The entity system manages all dynamic objects in the game:
- Guests (visitors to the park)
- Staff (handymen, mechanics, security, entertainers)
- Ride vehicles
- Special effects (crashed vehicles, fountain water, etc.)

Each entity has a position in the world and behaviors that are updated each game tick.

Sources: [src/openrct2/entity/EntityRegistry.h](), [src/openrct2/entity/Guest.h](), [src/openrct2/entity/Staff.h]()

### Ride System

The ride system manages all attractions in the park, including:
- Roller coasters
- Gentle rides
- Thrill rides
- Water rides
- Shops and stalls

Each ride has properties like type, track layout, vehicles, operating settings, and ratings.

Sources: [src/openrct2/ride/Ride.h](), [src/openrct2/ride/RideData.h]()

### Park Management

The park management system handles:
- Park entrance and admission settings
- Finance and pricing
- Research and marketing
- Park rating and guest generation
- Staff management

```mermaid
graph TD
    subgraph "Park Management Systems"
        Finances["Finance System<br>(Money, prices)"]
        Research["Research System<br>(New attractions)"]
        Marketing["Marketing System<br>(Campaigns)"]
        Rating["Park Rating<br>(Guest satisfaction)"]
        Staff["Staff Management<br>(Hire, fire, assign)"]
    end

    Park["Park Management"] --> Finances
    Park --> Research
    Park --> Marketing
    Park --> Rating
    Park --> Staff
```

Sources: [src/openrct2/world/Park.h](), [src/openrct2-ui/windows/Park.cpp](), [src/openrct2-ui/windows/Finances.cpp]()

## Supporting Systems

### Configuration System

The configuration system manages user preferences and game settings, including:
- Display settings (resolution, rendering mode)
- Audio settings
- Controls and interface preferences
- Language and unit preferences
- Advanced options

The configuration is stored in a settings file and can be modified through the in-game options menu.

Sources: [src/openrct2/config/Config.cpp:54-781](), [src/openrct2/config/Config.h]()

### Localization System

The localization system provides translations for all in-game text, supporting multiple languages and text formatting options. It's essential for making the game accessible to a global audience.

Sources: [src/openrct2/localisation/StringIds.h](), [src/openrct2/localisation/Localisation.h]()

### Network System

The network system enables multiplayer gameplay by synchronizing game state between players. It uses a client-server architecture where one player hosts and others connect.

Key features:
- Game action synchronization
- Player management
- Chat functionality
- Server discovery

Sources: [src/openrct2/network/Network.h]()

### Script Engine

The script engine allows for plugins written in JavaScript that can extend and modify game functionality. It provides an API for interacting with the game and hooks for intercepting game events.

Sources: [src/openrct2/scripting/ScriptEngine.h]()

### File I/O

The file I/O systems handle:
- Saving and loading games
- Importing and exporting scenarios
- Track design management
- Custom content handling

```mermaid
graph TD
    subgraph "File System Operations"
        SaveGame["Save Game"]
        LoadGame["Load Game"]
        ImportRCT["Import RCT1/2"]
        TrackDesign["Track Design Management"]
    end

    FileIO["File I/O System"] --> SaveGame
    FileIO --> LoadGame
    FileIO --> ImportRCT
    FileIO --> TrackDesign

    SaveGame --> GameState["GameState"]
    LoadGame --> GameState
    ImportRCT --> GameState
    TrackDesign --> GameState
```

Sources: [src/openrct2-ui/windows/LoadSave.cpp:54-98]()

## Data Flow

This diagram illustrates how data flows through the major components of OpenRCT2:

```mermaid
flowchart TD
    User["User Input"] --> InputManager["Input Manager"]
    InputManager --> WindowManager["Window Manager"]
    WindowManager --> GameActions["Game Actions"]
    GameActions --> GameState["Game State"]
    GameState --> EntityUpdate["Entity Updates"]
    GameState --> MapUpdate["Map Updates"]
    GameState --> ParkUpdate["Park Updates"]
    EntityUpdate --> Viewport["Viewport"]
    MapUpdate --> Viewport
    ParkUpdate --> Viewport
    Viewport --> DrawingEngine["Drawing Engine"]
    DrawingEngine --> Screen["Screen Output"]
```

Sources: [src/openrct2/Context.cpp:400-500](), [src/openrct2-ui/UiContext.cpp:120-400]()

## Build System and Dependencies

OpenRCT2 uses CMake as its build system and depends on several third-party libraries:

- SDL2 for windowing, input, and basic rendering
- OpenSSL for network security (when network support is enabled)
- FreeType for font rendering (when TTF support is enabled)
- Duktape for JavaScript scripting (when scripting is enabled)
- Optional integration with Discord RPC

The build system is configurable with many options to enable or disable features based on user needs.

Sources: [CMakeLists.txt:48-127](), [src/openrct2/CMakeLists.txt:1-30]()

## Related Pages

- For details about the UI system, see [UI System](#2)
- For more information about game logic, see [Game Logic](#3)
- For save/load functionality, see [Save/Load and Import/Export](#4)
- For multiplayer features, see [Multiplayer](#5)
- For plugin API documentation, see [Plugin System](#6)
- For object management details, see [Object Management](#7)

---

