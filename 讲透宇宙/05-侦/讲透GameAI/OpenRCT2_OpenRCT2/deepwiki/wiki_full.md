# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/TextComposition.cpp
- src/openrct2-ui/TextComposition.h
- src/openrct2-ui/UiContext.Android.cpp
- src/openrct2-ui/UiContext.Linux.cpp
- src/openrct2-ui/UiContext.Win32.cpp
- src/openrct2-ui/UiContext.cpp
- src/openrct2-ui/UiContext.h
- src/openrct2-ui/UiContext.macOS.mm
- src/openrct2-ui/WindowManager.cpp
- src/openrct2-ui/WindowManager.h
- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Context.cpp
- src/openrct2/Context.h
- src/openrct2/Editor.cpp
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/ui/DummyUiContext.cpp
- src/openrct2/ui/DummyWindowManager.cpp
- src/openrct2/ui/UiContext.h
- src/openrct2/ui/WindowManager.h
- src/openrct2/windows/Intent.cpp
- src/openrct2/windows/Intent.h
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h

</details>



This document provides a high-level overview of OpenRCT2's major systems and how they interact to form a complete theme park simulation game. It covers the application context, game state management, UI coordination, and the relationships between core subsystems.

For information about specific configuration management, see [Configuration System](#2.1). For details about the UI window management implementation, see [Window Management](#3.1). For game simulation specifics, see [Game State and Simulation](#4.1).

## Overall System Architecture

OpenRCT2 is built around a central `Context` class that orchestrates all major subsystems. The architecture follows a layered approach with clear separation between the core game logic, user interface, and platform-specific code.

### Core System Components

```mermaid
graph TB
    subgraph "Application Core"
        CTX["Context<br/>(src/openrct2/Context.cpp)"]
        GS["GameState_t<br/>(src/openrct2/GameState.h)"]
        CFG["Config System<br/>(src/openrct2/config/Config.h)"]
    end
    
    subgraph "Game Logic"
        RIDES["Ride System<br/>(src/openrct2/ride/Ride.h)"]
        MAP["Map & TileElement<br/>(src/openrct2/world/Map.h)"]
        PEEPS["Peep System<br/>(src/openrct2/entity/Peep.h)"]
        PARK["Park Management<br/>(src/openrct2/world/Park.h)"]
    end
    
    subgraph "User Interface"
        WM["WindowManager<br/>(src/openrct2-ui/WindowManager.cpp)"]
        UI_CTX["UiContext<br/>(src/openrct2-ui/UiContext.cpp)"]
        VIEWPORT["Viewport System<br/>(src/openrct2/interface/Viewport.h)"]
    end
    
    subgraph "Data & Assets"
        OBJ_REPO["ObjectRepository<br/>(src/openrct2/object/ObjectRepository.h)"]
        OBJ_MGR["ObjectManager<br/>(src/openrct2/object/ObjectManager.h)"]
        PARK_FILE["ParkFile<br/>(src/openrct2/park/ParkFile.cpp)"]
    end
    
    subgraph "Platform & Infrastructure"
        SCRIPT["ScriptEngine<br/>(src/openrct2/scripting/ScriptEngine.h)"]
        NETWORK["NetworkBase<br/>(src/openrct2/network/NetworkBase.h)"]
        AUDIO["AudioContext<br/>(src/openrct2/audio/AudioContext.h)"]
    end
    
    CTX --> GS
    CTX --> CFG
    CTX --> WM
    CTX --> OBJ_REPO
    CTX --> OBJ_MGR
    CTX --> SCRIPT
    CTX --> NETWORK
    CTX --> AUDIO
    
    GS --> RIDES
    GS --> MAP
    GS --> PEEPS
    GS --> PARK
    
    WM --> UI_CTX
    WM --> VIEWPORT
    
    OBJ_REPO --> OBJ_MGR
    PARK_FILE --> GS
```

Sources: [src/openrct2/Context.cpp:104-194](), [src/openrct2/GameState.h:38-151](), [src/openrct2-ui/WindowManager.cpp:52-164](), [src/openrct2-ui/UiContext.cpp:69-163]()

## Application Context and Lifecycle

The `OpenRCT2::Context` class serves as the main application orchestrator, managing the lifecycle of all major subsystems and coordinating their interactions.

### Context Initialization Flow

```mermaid
flowchart TD
    START["Application Start"] --> INIT_CTX["Context::Initialise()"]
    INIT_CTX --> CRASH["CrashInit()"]
    CRASH --> LANG["LocalisationService::OpenLanguage()"]
    LANG --> RCT2_PATH["GetOrPromptRCT2Path()"]
    RCT2_PATH --> REPO_INIT["Initialize Repositories"]
    
    REPO_INIT --> OBJ_REPO["ObjectRepository creation"]
    REPO_INIT --> OBJ_MGR["ObjectManager creation"]
    REPO_INIT --> TRACK_REPO["TrackDesignRepository creation"]
    REPO_INIT --> SCENARIO_REPO["ScenarioRepository creation"]
    
    OBJ_REPO --> AUDIO_INIT["Audio::Init()"]
    OBJ_MGR --> GFX_INIT["LoadBaseGraphics()"]
    TRACK_REPO --> VIEWPORT_INIT["ViewportInitAll()"]
    SCENARIO_REPO --> CTX_INIT["ContextInit()"]
    
    AUDIO_INIT --> SCENE_SELECT["Scene Selection"]
    GFX_INIT --> SCENE_SELECT
    VIEWPORT_INIT --> SCENE_SELECT
    CTX_INIT --> SCENE_SELECT
    
    SCENE_SELECT --> PRELOADER["PreloaderScene"]
    SCENE_SELECT --> TITLE["TitleScene"]
    SCENE_SELECT --> GAME["GameScene"]
    
    PRELOADER --> REPO_JOBS["Repository Loading Jobs"]
    PRELOADER --> SCRIPT_JOBS["Script Engine Jobs"]
```

Sources: [src/openrct2/Context.cpp:404-558](), [src/openrct2/Context.cpp:561-608]()

### Scene Management

OpenRCT2 uses a scene-based architecture where different application states are managed by distinct scene classes:

| Scene Class | Purpose | File Location |
|-------------|---------|---------------|
| `PreloaderScene` | Initial loading and repository scanning | `src/openrct2/scenes/preloader/` |
| `IntroScene` | Startup animations and branding | `src/openrct2/scenes/intro/` |
| `TitleScene` | Main menu and scenario selection | `src/openrct2/scenes/title/` |
| `GameScene` | Active gameplay and park management | `src/openrct2/scenes/game/` |

Sources: [src/openrct2/Context.cpp:324-378]()

## Game State Management

The `GameState_t` structure contains all the persistent game data and serves as the central state container for the simulation.

### GameState Structure

```mermaid
classDiagram
    class GameState_t {
        +Park::ParkData park
        +uint32_t currentTicks
        +Date date
        +money64 cash
        +money64 companyValue
        +TileCoordsXY mapSize
        +vector~TileElement~ tileElements
        +array~Ride~ rides
        +Entity_t entities[kMaxEntities]
        +vector~Banner~ banners
        +CheatsState cheats
        +random_engine_t scenarioRand
        +vector~PeepSpawn~ peepSpawns
        +News::ItemQueues newsItems
        +vector~MarketingCampaign~ marketingCampaigns
    }
    
    class Park::ParkData {
        +string Name
        +uint64_t Flags
        +uint16_t Rating
        +money64 EntranceFee
        +vector~CoordsXYZD~ Entrances
        +uint32_t Size
        +money64 Value
    }
    
    GameState_t --> Park::ParkData
```

Sources: [src/openrct2/GameState.h:38-151](), [src/openrct2/world/Park.h:62-76]()

### Game Update Loop

The core simulation runs at 40 FPS through the `gameStateTick()` and `gameStateUpdateLogic()` functions:

```mermaid
flowchart TD
    TICK_START["gameStateTick()"] --> NUM_UPDATES["Calculate numUpdates<br/>(based on game speed/network)"]
    NUM_UPDATES --> PAUSE_CHECK["Check if paused"]
    PAUSE_CHECK --> UPDATE_LOOP["Update Loop<br/>(numUpdates times)"]
    
    UPDATE_LOOP --> UPDATE_LOGIC["gameStateUpdateLogic()"]
    UPDATE_LOGIC --> DATE_UPDATE["DateUpdate(gameState)"]
    DATE_UPDATE --> SCENARIO_UPDATE["ScenarioUpdate(gameState)"]
    SCENARIO_UPDATE --> CLIMATE_UPDATE["ClimateUpdate()"]
    CLIMATE_UPDATE --> MAP_UPDATE["MapUpdateTiles()"]
    MAP_UPDATE --> PEEP_UPDATE["PeepUpdateAll()"]
    PEEP_UPDATE --> VEHICLE_UPDATE["VehicleUpdateAll()"]
    VEHICLE_UPDATE --> RIDE_UPDATE["Ride::UpdateAll()"]
    RIDE_UPDATE --> PARK_UPDATE["Park::Update()"]
    PARK_UPDATE --> ACTIONS["GameActions::ProcessQueue()"]
    ACTIONS --> SPATIAL["UpdateEntitiesSpatialIndex()"]
    
    SPATIAL --> NEXT_ITER{More iterations?}
    NEXT_ITER -->|Yes| UPDATE_LOGIC
    NEXT_ITER -->|No| NETWORK_FLUSH["NetworkFlush()"]
    NETWORK_FLUSH --> AUTOSAVE["ScenarioAutosaveCheck()"]
```

Sources: [src/openrct2/GameState.cpp:101-226](), [src/openrct2/GameState.cpp:239-327]()

## UI System Architecture

The UI system is built around the `WindowManager` class which coordinates multiple windows and handles user interaction.

### Window Management System

```mermaid
graph TB
    subgraph "UI Context Layer"
        UI_CTX["UiContext<br/>(handles SDL events)"]
        INPUT_MGR["InputManager<br/>(processes input)"]
        SHORTCUT_MGR["ShortcutManager<br/>(keyboard shortcuts)"]
    end
    
    subgraph "Window Management"
        WIN_MGR["WindowManager<br/>(coordinates all windows)"]
        INTENT_SYS["Intent System<br/>(action coordination)"]
    end
    
    subgraph "Core Windows"
        TOP_TOOLBAR["TopToolbar"]
        BOTTOM_TOOLBAR["BottomToolbar"] 
        MAIN_WIN["MainWindow"]
        RIDE_WIN["RideWindow"]
        CONSTRUCTION["RideConstruction"]
        OPTIONS["OptionsWindow"]
        MAP_WIN["MapWindow"]
    end
    
    subgraph "Rendering System"
        VIEWPORT["Viewport System"]
        PAINT["Paint System"]
        DRAWING_ENGINE["IDrawingEngine"]
    end
    
    UI_CTX --> INPUT_MGR
    UI_CTX --> SHORTCUT_MGR
    UI_CTX --> WIN_MGR
    
    WIN_MGR --> INTENT_SYS
    WIN_MGR --> TOP_TOOLBAR
    WIN_MGR --> BOTTOM_TOOLBAR
    WIN_MGR --> MAIN_WIN
    WIN_MGR --> RIDE_WIN
    WIN_MGR --> CONSTRUCTION
    WIN_MGR --> OPTIONS
    WIN_MGR --> MAP_WIN
    
    MAIN_WIN --> VIEWPORT
    VIEWPORT --> PAINT
    PAINT --> DRAWING_ENGINE
    
    INTENT_SYS --> WIN_MGR
```

Sources: [src/openrct2-ui/WindowManager.cpp:52-164](), [src/openrct2-ui/UiContext.cpp:69-163](), [src/openrct2/windows/Intent.h:22-110]()

### Intent System

The Intent system provides a decoupled way for different parts of the application to communicate and trigger actions:

```mermaid
flowchart LR
    ACTION_TRIGGER["User Action"] --> INTENT_CREATE["Intent Creation"]
    INTENT_CREATE --> INTENT_BROADCAST["ContextBroadcastIntent()"]
    INTENT_BROADCAST --> WIN_MGR_RECEIVE["WindowManager::BroadcastIntent()"]
    WIN_MGR_RECEIVE --> SPECIFIC_HANDLER["Specific Intent Handler"]
    
    SPECIFIC_HANDLER --> UPDATE_UI["Update UI State"]
    SPECIFIC_HANDLER --> INVALIDATE["Invalidate Windows"]
    SPECIFIC_HANDLER --> GAME_ACTION["Trigger Game Action"]
```

Common Intent Actions:
- `INTENT_ACTION_UPDATE_CASH` - Updates financial displays
- `INTENT_ACTION_REFRESH_RIDE_LIST` - Refreshes ride listings
- `INTENT_ACTION_UPDATE_PARK_RATING` - Updates park rating displays
- `INTENT_ACTION_RIDE_CONSTRUCTION_FOCUS` - Focuses construction window

Sources: [src/openrct2-ui/WindowManager.cpp:396-579](), [src/openrct2/windows/Intent.h:22-110]()

## Data Management and Persistence

OpenRCT2 manages game data through a layered system of repositories, managers, and file handlers.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "External Data Sources"
        RCT1_FILES["RCT1 Files<br/>(.sc4, .sv4)"]
        RCT2_FILES["RCT2 Files<br/>(.sc6, .sv6)"]
        PARK_FILES["Park Files<br/>(.park)"]
        OBJECT_FILES["Object Files<br/>(.dat, .json, .parkobj)"]
    end
    
    subgraph "Import Layer"
        S4_IMPORTER["S4Importer<br/>(RCT1 import)"]
        S6_IMPORTER["S6Importer<br/>(RCT2 import)"]
        PARK_FILE_HANDLER["ParkFile<br/>(native format)"]
        OBJECT_FACTORY["ObjectFactory"]
    end
    
    subgraph "Repository Layer"
        OBJ_REPO["ObjectRepository<br/>(asset catalog)"]
        SCENARIO_REPO["ScenarioRepository<br/>(scenario catalog)"]
        TRACK_REPO["TrackDesignRepository<br/>(track designs)"]
    end
    
    subgraph "Runtime Management"
        OBJ_MGR["ObjectManager<br/>(loaded assets)"]
        GAME_STATE["GameState_t<br/>(active game data)"]
        CONTEXT["Context<br/>(system coordination)"]
    end
    
    RCT1_FILES --> S4_IMPORTER
    RCT2_FILES --> S6_IMPORTER
    PARK_FILES --> PARK_FILE_HANDLER
    OBJECT_FILES --> OBJECT_FACTORY
    
    S4_IMPORTER --> GAME_STATE
    S6_IMPORTER --> GAME_STATE
    PARK_FILE_HANDLER --> GAME_STATE
    OBJECT_FACTORY --> OBJ_REPO
    
    OBJ_REPO --> OBJ_MGR
    SCENARIO_REPO --> CONTEXT
    TRACK_REPO --> CONTEXT
    
    OBJ_MGR --> GAME_STATE
    GAME_STATE --> CONTEXT
```

Sources: [src/openrct2/park/ParkFile.cpp:103-206](), [src/openrct2/Context.cpp:722-984](), [src/openrct2/object/ObjectRepository.h](), [src/openrct2/object/ObjectManager.h]()

### Save File Format

The native `.park` file format uses a chunked structure managed by the `ParkFile` class:

| Chunk Type | Purpose | Handler Function |
|------------|---------|------------------|
| `AUTHORING` | Version and authoring info | `ReadWriteAuthoringChunk()` |
| `OBJECTS` | Required object list | `ReadWriteObjectsChunk()` |
| `GENERAL` | General game settings | `ReadWriteGeneralChunk()` |
| `TILES` | Map tile data | `ReadWriteTilesChunk()` |
| `ENTITIES` | All game entities | `ReadWriteEntitiesChunk()` |
| `RIDES` | Ride configurations | `ReadWriteRidesChunk()` |
| `PARK` | Park-specific data | `ReadWriteParkChunk()` |

Sources: [src/openrct2/park/ParkFile.cpp:76-101](), [src/openrct2/park/ParkFile.cpp:179-206]()

## Network and Multiplayer Architecture

OpenRCT2 supports multiplayer through a client-server model managed by the `NetworkBase` class:

```mermaid
graph TB
    subgraph "Server"
        SERVER_NET["NetworkBase<br/>(SERVER mode)"]
        SERVER_GS["GameState_t<br/>(authoritative)"]
        SNAPSHOTS["GameStateSnapshots<br/>(desync detection)"]
    end
    
    subgraph "Client"
        CLIENT_NET["NetworkBase<br/>(CLIENT mode)"]
        CLIENT_GS["GameState_t<br/>(synchronized)"]
        CLIENT_UI["UI System"]
    end
    
    subgraph "Synchronization"
        TICK_SYNC["Tick Synchronization"]
        ACTION_SYNC["Game Action Sync"]
        DESYNC_CHECK["Desync Detection"]
    end
    
    SERVER_NET --> TICK_SYNC
    SERVER_GS --> SNAPSHOTS
    SNAPSHOTS --> DESYNC_CHECK
    
    CLIENT_NET --> TICK_SYNC
    CLIENT_NET --> ACTION_SYNC
    CLIENT_GS --> CLIENT_UI
    
    TICK_SYNC --> CLIENT_GS
    ACTION_SYNC --> SERVER_GS
    DESYNC_CHECK --> CLIENT_NET
```

Sources: [src/openrct2/GameState.cpp:122-127](), [src/openrct2/GameState.cpp:255-288](), [src/openrct2/Context.cpp:129-130]()

The network system ensures all clients remain synchronized by:
1. Server sends authoritative tick updates
2. Clients send game actions to server for validation
3. Server processes actions and broadcasts state changes
4. Desynchronization detection through state snapshots

This architecture provides a robust foundation for OpenRCT2's theme park simulation, with clear separation of concerns and well-defined interfaces between major systems.

---

# Page: Application Context and Lifecycle

# Application Context and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/TextComposition.cpp
- src/openrct2-ui/TextComposition.h
- src/openrct2-ui/UiContext.Android.cpp
- src/openrct2-ui/UiContext.Linux.cpp
- src/openrct2-ui/UiContext.Win32.cpp
- src/openrct2-ui/UiContext.cpp
- src/openrct2-ui/UiContext.h
- src/openrct2-ui/UiContext.macOS.mm
- src/openrct2-ui/WindowManager.h
- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Context.cpp
- src/openrct2/Context.h
- src/openrct2/Editor.cpp
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/ui/DummyUiContext.cpp
- src/openrct2/ui/UiContext.h
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h

</details>



This document covers how the OpenRCT2 application initializes, manages its lifecycle, and coordinates between major subsystems through the Context classes. This includes startup sequencing, service initialization, scene management, and the main application loop.

For information about the game simulation loop and game state management, see [Game Logic](#4). For UI system coordination, see [UI System](#3).

## Overview

The OpenRCT2 application lifecycle is orchestrated by the `Context` class, which serves as the central coordinator for all major subsystems. The Context manages initialization sequencing, provides service access, handles scene transitions, and coordinates the main application loop.

```mermaid
graph TB
    subgraph "Application Entry"
        MAIN["main()"]
        CREATECTX["CreateContext()"]
    end
    
    subgraph "Context Layer"
        CTX["Context class<br/>(implements IContext)"]
        INIT["Initialise()"]
        LAUNCH["Launch()"]
    end
    
    subgraph "Platform Dependencies"
        PLATENV["IPlatformEnvironment"]
        AUDIOctx["IAudioContext"]
        UICTX["IUiContext"]
    end
    
    subgraph "Core Services"
        LOCALSVC["LocalisationService"]
        OBJREPO["IObjectRepository"]
        OBJMGR["IObjectManager"]
        TRACKDESIGN["ITrackDesignRepository"]
        SCENREPO["IScenarioRepository"]
    end
    
    subgraph "Scene Management"
        PRELOADER["PreloaderScene"]
        INTRO["IntroScene"]
        TITLE["TitleScene"]
        GAME["GameScene"]
        ACTIVESCENE["_activeScene"]
    end
    
    MAIN --> CREATECTX
    CREATECTX --> CTX
    CTX --> INIT
    INIT --> LAUNCH
    
    CTX -.-> PLATENV
    CTX -.-> AUDIOCTX
    CTX -.-> UICTX
    
    CTX --> LOCALSVC
    CTX --> OBJREPO
    CTX --> OBJMGR
    CTX --> TRACKDESIGN
    CTX --> SCENREPO
    
    CTX --> PRELOADER
    CTX --> INTRO
    CTX --> TITLE
    CTX --> GAME
    CTX --> ACTIVESCENE
```

Sources: [src/openrct2/Context.cpp:104-228](), [src/openrct2/Context.h:123-183]()

## Context Architecture

The Context system follows a layered architecture where the main `Context` class coordinates between platform-specific implementations and game-specific services.

```mermaid
graph TB
    subgraph "Interface Layer"
        ICONTEXTIF["IContext interface"]
    end
    
    subgraph "Implementation Layer"
        CONTEXTIMPL["Context class<br/>_env, _audioContext, _uiContext"]
    end
    
    subgraph "Platform Layer"
        PLATENV["IPlatformEnvironment<br/>File paths, directories"]
        AUDCTX["IAudioContext<br/>Audio system interface"]
        UICTX["IUiContext<br/>SDL window, input, drawing"]
    end
    
    subgraph "Service Layer"
        LOCALSVC["LocalisationService<br/>_localisationService"]
        OBJREPO["ObjectRepository<br/>_objectRepository"] 
        OBJMGR["ObjectManager<br/>_objectManager"]
        TRACKDESIGN["TrackDesignRepository<br/>_trackDesignRepository"]
        SCENREPO["ScenarioRepository<br/>_scenarioRepository"]
        REPLAYMGR["ReplayManager<br/>_replayManager"]
        SNAPSHOTS["GameStateSnapshots<br/>_gameStateSnapshots"]
    end
    
    subgraph "Scene Management"
        SCENEMGR["Scene Management<br/>_preloaderScene, _titleScene<br/>_gameScene, _activeScene"]
    end
    
    subgraph "Rendering"
        DRAWENG["DrawingEngine<br/>_drawingEngine"]
        PAINTER["Painter<br/>_painter"]
    end
    
    ICONTEXTIF --> CONTEXTIMPL
    CONTEXTIMPL --> PLATENV
    CONTEXTIMPL --> AUDCTX
    CONTEXTIMPL --> UICTX
    
    CONTEXTIMPL --> LOCALSVC
    CONTEXTIMPL --> OBJREPO
    CONTEXTIMPL --> OBJMGR
    CONTEXTIMPL --> TRACKDESIGN
    CONTEXTIMPL --> SCENREPO
    CONTEXTIMPL --> REPLAYMGR
    CONTEXTIMPL --> SNAPSHOTS
    
    CONTEXTIMPL --> SCENEMGR
    CONTEXTIMPL --> DRAWENG
    CONTEXTIMPL --> PAINTER
```

Sources: [src/openrct2/Context.cpp:172-194](), [src/openrct2/Context.h:123-183]()

## Initialization Sequence

The application initialization follows a carefully orchestrated sequence to ensure dependencies are available when needed.

### Phase 1: Context Creation and Basic Setup

```mermaid
sequenceDiagram
    participant MAIN as "main()"
    participant CTX as "Context"
    participant CRASH as "CrashInit"
    participant CONFIG as "Config"
    participant LANG as "LocalisationService"
    
    MAIN->>CTX: CreateContext()
    CTX->>CTX: Constructor<br/>Initialize dependencies
    MAIN->>CTX: Initialise()
    CTX->>CRASH: CrashInit()
    CTX->>CONFIG: Check LastRunVersion
    CTX->>LANG: OpenLanguage()
    
    alt Language loading fails
        CTX->>LANG: OpenLanguage(ENGLISH_UK)
        alt Fallback fails
            CTX->>CTX: Show error and return false
        end
    end
```

Sources: [src/openrct2/Context.cpp:404-449]()

### Phase 2: Repository Initialization

The Context initializes repositories and loads required objects through a background loading system:

```mermaid
graph TB
    subgraph "Main Thread"
        PRELOADER["PreloaderScene<br/>SetActiveScene()"]
        ADDJOBS["AddJob() calls"]
    end
    
    subgraph "Background Jobs"
        INITREPOS["InitialiseRepositories()"]
        INITSCRIPT["InitialiseScriptEngine()"]
    end
    
    subgraph "Repository Loading"
        OBJREPO["ObjectRepository<br/>LoadOrConstruct()"]
        ASSETPACK["AssetPackManager<br/>Scan() and LoadEnabled()"]
        AUDIO["Audio::LoadAudioObjects()"]
        TRACKDESIGN["TrackDesignRepository<br/>Scan()"]
        SCENARIO["ScenarioRepository<br/>Scan()"]
        TITLESEQ["TitleSequenceManager<br/>Scan()"]
    end
    
    PRELOADER --> ADDJOBS
    ADDJOBS --> INITREPOS
    ADDJOBS --> INITSCRIPT
    
    INITREPOS --> OBJREPO
    INITREPOS --> ASSETPACK
    INITREPOS --> AUDIO
    INITREPOS --> TRACKDESIGN
    INITREPOS --> SCENARIO
    INITREPOS --> TITLESEQ
```

Sources: [src/openrct2/Context.cpp:544-556](), [src/openrct2/Context.cpp:561-597]()

### Phase 3: Drawing Engine and Scene Setup

After repositories are loaded, the drawing engine is initialized and the startup scene is determined:

| Startup Action | Scene | Condition |
|---|---|---|
| `StartupAction::Intro` | IntroScene | `Config.general.PlayIntro == true` |
| `StartupAction::Title` | TitleScene | Default for GUI mode |
| `StartupAction::Open` | GameScene | File specified via command line |
| `StartupAction::None` | TitleScene | Headless mode fallback |

Sources: [src/openrct2/Context.cpp:1046-1090]()

## Scene Management

The Context manages different application states through a scene system. Each scene represents a distinct mode of operation.

```mermaid
stateDiagram-v2
    [*] --> PreloaderScene: Application Start
    PreloaderScene --> IntroScene: PlayIntro=true
    PreloaderScene --> TitleScene: Normal startup
    PreloaderScene --> GameScene: Load file on startup
    
    IntroScene --> TitleScene: Intro complete
    TitleScene --> GameScene: Load park/Start scenario
    TitleScene --> EditorScene: Enter editor
    GameScene --> TitleScene: Return to menu
    GameScene --> EditorScene: Edit current park
    EditorScene --> TitleScene: Return to menu
    EditorScene --> GameScene: Test scenario
    
    state PreloaderScene {
        [*] --> LoadingRepositories
        LoadingRepositories --> LoadingScripts
        LoadingScripts --> [*]
    }
```

The scene transitions are managed through the `SetActiveScene()` method which handles cleanup of the previous scene and initialization of the new scene.

Sources: [src/openrct2/Context.cpp:371-378](), [src/openrct2/Context.cpp:324-358]()

## Main Application Loop

Once initialization is complete, the Context enters the main application loop through the `Launch()` method:

```mermaid
graph TB
    LAUNCH["Launch()"]
    LOOP["Main Loop<br/>while (!_finished)"]
    TICK["Tick()"]
    DRAW["Draw()"]
    PROCESSMSG["ProcessMessages()"]
    SLEEP["Sleep to maintain FPS"]
    
    LAUNCH --> LOOP
    LOOP --> TICK
    TICK --> DRAW
    DRAW --> PROCESSMSG
    PROCESSMSG --> SLEEP
    SLEEP --> LOOP
    
    subgraph "Tick Operations"
        SCENETICK["_activeScene->Tick()"]
        UICTXTICK["_uiContext->Tick()"]
        UPDATELOGIC["gameStateUpdateLogic()"]
    end
    
    TICK --> SCENETICK
    TICK --> UICTXTICK
    TICK --> UPDATELOGIC
```

The main loop operates at a target of 60 FPS for rendering, while the game logic updates at 40 FPS through `gameStateUpdateLogic()`.

Sources: [src/openrct2/Context.cpp:1098-1162]()

## Service Access Pattern

Other systems access Context services through a global accessor pattern:

```mermaid
graph LR
    GLOBAL["GetContext()"]
    SINGLETON["Context::Instance"]
    SERVICES["Service Methods<br/>GetObjectManager()<br/>GetLocalisationService()<br/>GetScriptEngine()"]
    
    GLOBAL --> SINGLETON
    SINGLETON --> SERVICES
    
    subgraph "Example Usage"
        CODE["auto& objMgr = GetContext()->GetObjectManager()"]
    end
    
    SERVICES --> CODE
```

This pattern allows any part of the codebase to access core services without requiring dependency injection throughout the entire system.

Sources: [src/openrct2/Context.cpp:169](), [src/openrct2/Context.h:189]()

## UI Context Integration

The `IUiContext` handles platform-specific UI operations and integrates with the main Context:

```mermaid
graph TB
    subgraph "UI Context Layer"
        UICTX["IUiContext"]
        UIIMPL["UiContext (SDL)"]
        PLATFORM["Platform-specific<br/>LinuxContext, Win32Context, etc."]
    end
    
    subgraph "UI Operations"
        WINDOW["CreateWindow()<br/>CloseWindow()"]
        INPUT["ProcessMessages()<br/>Mouse, Keyboard, Touch"]
        DRAWING["DrawingEngineFactory<br/>Create rendering engines"]
        DIALOGS["ShowMessageBox()<br/>File dialogs"]
    end
    
    subgraph "Integration Points"
        CTXDRAW["Context::Draw()"]
        CTXTICK["Context::Tick()"]
        CTXINIT["Context::InitialiseDrawingEngine()"]
    end
    
    UICTX --> UIIMPL
    UIIMPL --> PLATFORM
    UIIMPL --> WINDOW
    UIIMPL --> INPUT
    UIIMPL --> DRAWING
    UIIMPL --> DIALOGS
    
    CTXDRAW --> UICTX
    CTXTICK --> UICTX
    CTXINIT --> UICTX
```

Sources: [src/openrct2-ui/UiContext.cpp:69-712](), [src/openrct2/ui/UiContext.h:89-155]()

## Shutdown and Cleanup

When the application terminates, the Context destructor ensures proper cleanup order:

```mermaid
graph TB
    DESTRUCTOR["~Context()"]
    SCRIPTS["Stop ScriptEngine"]
    GAMEACTIONS["Clear GameActions queue"]
    REPLAY["Stop ReplayManager"]
    NETWORK["Close Network"]
    WINDOWS["Close all Windows"]
    OBJECTS["Unload all Objects"]
    GRAPHICS["Free Graphics resources"]
    AUDIO["Close Audio"]
    NULLINSTANCE["Set Instance = nullptr"]
    
    DESTRUCTOR --> SCRIPTS
    SCRIPTS --> GAMEACTIONS
    GAMEACTIONS --> REPLAY
    REPLAY --> NETWORK
    NETWORK --> WINDOWS
    WINDOWS --> OBJECTS
    OBJECTS --> GRAPHICS
    GRAPHICS --> AUDIO
    AUDIO --> NULLINSTANCE
```

This cleanup order prevents crashes by ensuring dependent systems are cleaned up before their dependencies.

Sources: [src/openrct2/Context.cpp:196-228]()

## Configuration and Environment Setup

The Context manages configuration loading and environment setup during initialization:

| Component | Responsibility | File Location |
|---|---|---|
| `IPlatformEnvironment` | Directory paths, RCT2 data location | Platform-specific |
| `Config` | User settings, display options | `config.ini` |
| `LocalisationService` | Language files, string loading | `data/language/` |
| `AssetPackManager` | Custom content loading | User content dirs |

The Context verifies RCT2 data availability and prompts for installation paths when necessary.

Sources: [src/openrct2/Context.cpp:457-465](), [src/openrct2/Context.cpp:1005-1031]()

---

# Page: Build System

# Build System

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
- src/openrct2-win/openrct2-win.cpp
- src/openrct2-win/openrct2-win.vcxproj
- src/openrct2/CMakeLists.txt
- src/openrct2/platform/Crash.cpp
- test/tests/CMakeLists.txt
- test/tests/tests.vcxproj

</details>



This document covers OpenRCT2's multi-platform build system, including CMake and MSBuild configurations, dependency management, asset generation, and distribution across Windows, macOS, and Linux platforms. For information about application startup and initialization, see [Application Context and Lifecycle](#1.2).

## Overview

OpenRCT2 employs a dual build system approach to support multiple platforms and development environments:

- **CMake**: Cross-platform build system supporting Linux, macOS, and Windows
- **MSBuild**: Windows-specific build system integrated with Visual Studio

Both systems produce the same core components: `libopenrct2` (core library), `openrct2` (GUI executable), and `openrct2-cli` (command-line tools). The build process also generates game assets and manages external dependencies.

## Build System Architecture

```mermaid
graph TB
    subgraph "Build Entry Points"
        CMAKE["CMakeLists.txt<br/>Cross-platform"]
        MSBUILD["openrct2.proj<br/>Windows MSBuild"]
    end
    
    subgraph "Core Components"
        LIBOPENRCT2["libopenrct2<br/>Core Game Library"]
        UI["openrct2-ui<br/>User Interface"]
        CLI["openrct2-cli<br/>Command Line Tools"]
        WIN["openrct2-win<br/>Windows Executable"]
    end
    
    subgraph "Asset Generation"
        GRAPHICS["Graphics Generation<br/>g2.dat, fonts.dat, tracks.dat"]
        DATA["Data Processing<br/>Language, Shaders, Scenarios"]
    end
    
    subgraph "Dependencies"
        EXTDEPS["External Libraries<br/>SDL2, OpenSSL, freetype"]
        ASSETS["Game Assets<br/>Objects, Sequences, Audio"]
    end
    
    CMAKE --> LIBOPENRCT2
    CMAKE --> UI
    CMAKE --> CLI
    MSBUILD --> LIBOPENRCT2
    MSBUILD --> UI
    MSBUILD --> CLI
    MSBUILD --> WIN
    
    LIBOPENRCT2 --> EXTDEPS
    UI --> LIBOPENRCT2
    CLI --> LIBOPENRCT2
    WIN --> UI
    WIN --> LIBOPENRCT2
    
    CMAKE --> GRAPHICS
    MSBUILD --> GRAPHICS
    CMAKE --> DATA
    MSBUILD --> DATA
    
    CMAKE --> ASSETS
    MSBUILD --> ASSETS
```

Sources: [CMakeLists.txt:1-542](), [openrct2.proj:1-71](), [openrct2.sln:1-182]()

## CMake Build Configuration

The CMake system serves as the primary cross-platform build configuration, with the root `CMakeLists.txt` orchestrating the entire build process.

### Project Structure

```mermaid
graph TB
    subgraph "CMake Configuration"
        ROOT["CMakeLists.txt<br/>Root Configuration"]
        PLATFORM["cmake/platform.cmake<br/>Platform Detection"]
        IPO["cmake/ipo.cmake<br/>Optimization Settings"]
        DOWNLOAD["cmake/download.cmake<br/>Asset Downloads"]
    end
    
    subgraph "Component Builds"
        CORE_CMAKE["src/openrct2/CMakeLists.txt<br/>libopenrct2 Library"]
        UI_CMAKE["src/openrct2-ui/CMakeLists.txt<br/>openrct2 Executable"]
        CLI_CMAKE["src/openrct2-cli/CMakeLists.txt<br/>openrct2-cli Tool"]
        TEST_CMAKE["test/tests/CMakeLists.txt<br/>Test Suite"]
    end
    
    subgraph "Build Options"
        FEATURES["Feature Flags<br/>DISABLE_NETWORK, ENABLE_SCRIPTING"]
        PLATFORMS["Platform Options<br/>MACOS_BUNDLE, PORTABLE"]
        DEPS["Dependency Options<br/>DOWNLOAD_OBJECTS, STATIC"]
    end
    
    ROOT --> PLATFORM
    ROOT --> IPO
    ROOT --> DOWNLOAD
    ROOT --> CORE_CMAKE
    ROOT --> UI_CMAKE
    ROOT --> CLI_CMAKE
    ROOT --> TEST_CMAKE
    
    ROOT --> FEATURES
    ROOT --> PLATFORMS
    ROOT --> DEPS
```

The CMake configuration supports numerous build options defined at [CMakeLists.txt:89-123]():

| Option | Purpose | Default |
|--------|---------|---------|
| `DISABLE_NETWORK` | Disable multiplayer functionality | OFF |
| `ENABLE_SCRIPTING` | Enable JavaScript plugin support | ON |
| `MACOS_BUNDLE` | Build macOS application bundle | ON (macOS) |
| `DOWNLOAD_OBJECTS` | Download game objects during install | ON |
| `PORTABLE` | Create portable build with relative paths | OFF |
| `WITH_TESTS` | Build test suite | OFF |

Sources: [CMakeLists.txt:89-123](), [cmake/ipo.cmake:1-35]()

### Dependency Management

CMake handles platform-specific dependency resolution through `find_package` and `pkg-config`:

```mermaid
graph LR
    subgraph "External Dependencies"
        SDL2["SDL2<br/>Graphics & Input"]
        OPENSSL["OpenSSL<br/>Networking"]
        FREETYPE["freetype2<br/>Font Rendering"]
        ICU["ICU<br/>Unicode Support"]
        LIBZIP["libzip<br/>Archive Handling"]
    end
    
    subgraph "Platform Detection"
        LINUX["Linux<br/>pkg-config"]
        MACOS["macOS<br/>Homebrew + Dependencies"]
        WINDOWS["Windows<br/>vcpkg"]
    end
    
    subgraph "Build Targets"
        LIBOPENRCT2_TARGET["libopenrct2"]
        UI_TARGET["openrct2"]
    end
    
    LINUX --> SDL2
    LINUX --> OPENSSL
    LINUX --> FREETYPE
    MACOS --> SDL2
    MACOS --> OPENSSL
    WINDOWS --> SDL2
    
    SDL2 --> UI_TARGET
    OPENSSL --> LIBOPENRCT2_TARGET
    FREETYPE --> LIBOPENRCT2_TARGET
    ICU --> LIBOPENRCT2_TARGET
    LIBZIP --> LIBOPENRCT2_TARGET
```

Sources: [src/openrct2/CMakeLists.txt:38-199](), [src/openrct2-ui/CMakeLists.txt:17-46]()

## MSBuild Configuration

The MSBuild system provides Visual Studio integration and Windows-specific build capabilities through a hierarchy of project files.

### Project Structure

```mermaid
graph TB
    subgraph "Solution Structure"
        SLN["openrct2.sln<br/>Main Solution"]
        PROJ["openrct2.proj<br/>Build Orchestrator"]
    end
    
    subgraph "Component Projects"
        CORE_PROJ["libopenrct2.vcxproj<br/>Core Library"]
        UI_PROJ["libopenrct2ui.vcxproj<br/>UI Library"]
        WIN_PROJ["openrct2-win.vcxproj<br/>Windows Executable"]
        CLI_PROJ["openrct2-cli.vcxproj<br/>CLI Tool"]
        TEST_PROJ["tests.vcxproj<br/>Test Suite"]
    end
    
    subgraph "Configuration Files"
        COMMON["openrct2.common.props<br/>Shared Properties"]
        TARGETS["openrct2.targets<br/>Custom Build Tasks"]
        DEPS["openrct2.deps.targets<br/>Dependency Management"]
    end
    
    SLN --> PROJ
    PROJ --> CORE_PROJ
    PROJ --> UI_PROJ
    PROJ --> WIN_PROJ
    PROJ --> CLI_PROJ
    PROJ --> TEST_PROJ
    
    CORE_PROJ --> COMMON
    UI_PROJ --> COMMON
    WIN_PROJ --> COMMON
    
    PROJ --> TARGETS
    PROJ --> DEPS
```

Sources: [openrct2.sln:1-182](), [openrct2.proj:1-71](), [openrct2.common.props:1-133]()

### Build Targets and Asset Generation

MSBuild includes custom targets for generating game assets and managing data files:

```mermaid
graph LR
    subgraph "Custom Build Targets"
        BUILDFONT["BuildFonts<br/>fonts.dat Generation"]
        BUILDG2["BuildG2<br/>g2.dat Generation"] 
        BUILDTRACK["BuildTracks<br/>tracks.dat Generation"]
        COPYLANG["CopyLanguageFiles<br/>Localization Data"]
        COPYSHADER["CopyShaders<br/>OpenGL Shaders"]
    end
    
    subgraph "Input Resources"
        FONT_JSON["resources/fonts/sprites.json"]
        G2_JSON["resources/g2/sprites.json"]
        TRACK_JSON["resources/tracks/sprites.json"]
        LANG_FILES["data/language/**/*"]
        SHADER_FILES["data/shaders/**/*"]
    end
    
    subgraph "Generated Assets"
        FONT_DAT["bin/data/fonts.dat"]
        G2_DAT["bin/data/g2.dat"]
        TRACK_DAT["bin/data/tracks.dat"]
        LANG_OUT["bin/data/language/"]
        SHADER_OUT["bin/data/shaders/"]
    end
    
    FONT_JSON --> BUILDFONT
    G2_JSON --> BUILDG2
    TRACK_JSON --> BUILDTRACK
    LANG_FILES --> COPYLANG
    SHADER_FILES --> COPYSHADER
    
    BUILDFONT --> FONT_DAT
    BUILDG2 --> G2_DAT
    BUILDTRACK --> TRACK_DAT
    COPYLANG --> LANG_OUT
    COPYSHADER --> SHADER_OUT
```

Sources: [openrct2.targets:106-164](), [openrct2.targets:46-104]()

## Dependency Management

Both build systems implement sophisticated dependency management for external libraries and game assets.

### External Library Dependencies

The build system handles platform-specific library linking through multiple mechanisms:

**Windows (MSBuild)**: Uses vcpkg and precompiled libraries at [openrct2.deps.targets:210-248]()

**macOS**: Downloads universal dylibs at [CMakeLists.txt:140-177]()

**Linux**: Uses system package managers via pkg-config at [src/openrct2/CMakeLists.txt:68-89]()

### Game Asset Downloads

```mermaid
graph TB
    subgraph "Asset Sources"
        OBJECTS_REPO["OpenRCT2/objects<br/>v1.7.0"]
        SEQUENCES_REPO["OpenRCT2/title-sequences<br/>v0.4.14"]
        OPENSFX_REPO["OpenRCT2/OpenSoundEffects<br/>v1.0.5"]
        OPENMSX_REPO["OpenRCT2/OpenMusic<br/>v1.6"]
        REPLAYS_REPO["OpenRCT2/replays<br/>v0.0.87"]
    end
    
    subgraph "Download Mechanism"
        CMAKE_DL["download_openrct2_zip()<br/>CMake Function"]
        MSBUILD_DL["DownloadDependency<br/>MSBuild Task"]
    end
    
    subgraph "Output Locations"
        DATA_DIR["data/<br/>Game Assets"]
        TESTDATA_DIR["testdata/<br/>Test Assets"]
    end
    
    OBJECTS_REPO --> CMAKE_DL
    SEQUENCES_REPO --> CMAKE_DL
    OBJECTS_REPO --> MSBUILD_DL
    SEQUENCES_REPO --> MSBUILD_DL
    
    CMAKE_DL --> DATA_DIR
    MSBUILD_DL --> DATA_DIR
    REPLAYS_REPO --> TESTDATA_DIR
```

Each asset download includes SHA1 verification to ensure integrity, as defined at [CMakeLists.txt:69-87]() and [openrct2.deps.targets:219-228]().

Sources: [CMakeLists.txt:440-500](), [openrct2.deps.targets:4-207]()

## Platform-Specific Configurations

### Windows Configuration

Windows builds support multiple architectures (x86, x64, ARM64) with specific configurations:

- **Runtime Library**: Static linking (`MultiThreaded`) by default at [openrct2.common.props:64-65]()
- **Warning Level**: Level 4 with specific disabled warnings at [openrct2.common.props:38-39]()
- **Preprocessor Definitions**: Platform-specific defines at [openrct2.common.props:61-63]()

### macOS Bundle Generation

macOS builds can generate application bundles with integrated dependencies:

```mermaid
graph LR
    subgraph "Bundle Structure"
        APP["OpenRCT2.app"]
        CONTENTS["Contents/"]
        FRAMEWORKS["Frameworks/<br/>External Libraries"]
        RESOURCES["Resources/<br/>Game Data"]
        MACOS["MacOS/<br/>Executable"]
    end
    
    subgraph "Bundle Process"
        FIXUP["fixup_bundle()<br/>Dependency Resolution"]
        COPY["File Copying<br/>Assets & Data"]
        PLIST["Info.plist<br/>Configuration"]
    end
    
    APP --> CONTENTS
    CONTENTS --> FRAMEWORKS
    CONTENTS --> RESOURCES
    CONTENTS --> MACOS
    
    FIXUP --> FRAMEWORKS
    COPY --> RESOURCES
    PLIST --> CONTENTS
```

Sources: [src/openrct2-ui/CMakeLists.txt:179-282]()

## Build Output Structure

The build process generates a consistent output structure across platforms:

```
bin/
├── openrct2                    # Main executable
├── openrct2-cli               # CLI tool
├── libopenrct2.*              # Core library
├── data/
│   ├── g2.dat                # Graphics data
│   ├── fonts.dat             # Font data
│   ├── tracks.dat            # Track data
│   ├── language/             # Localization files
│   ├── shaders/              # OpenGL shaders
│   ├── object/               # Game objects
│   ├── sequence/             # Title sequences
│   └── assetpack/            # Audio assets
└── testdata/                 # Test data (if enabled)
```

Sources: [CMakeLists.txt:394-419](), [openrct2.targets:14-24]()

---

# Page: Configuration and Localization

# Configuration and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- contributors.md
- data/language/ar-EG.txt
- data/language/ca-ES.txt
- data/language/cs-CZ.txt
- data/language/da-DK.txt
- data/language/de-DE.txt
- data/language/en-GB.txt
- data/language/eo-ZZ.txt
- data/language/es-ES.txt
- data/language/fr-FR.txt
- data/language/hu-HU.txt
- data/language/it-IT.txt
- data/language/ko-KR.txt
- data/language/nb-NO.txt
- data/language/nl-NL.txt
- data/language/pl-PL.txt
- data/language/pt-BR.txt
- data/language/ru-RU.txt
- data/language/sv-SE.txt
- data/language/zh-CN.txt
- data/language/zh-TW.txt
- distribution/changelog.txt
- src/openrct2-ui/UiStringIds.h
- src/openrct2-ui/windows/Options.cpp
- src/openrct2/config/Config.cpp
- src/openrct2/config/Config.h
- src/openrct2/localisation/StringIds.h

</details>



This document covers OpenRCT2's configuration management system and multi-language localization infrastructure. The configuration system handles all persistent user preferences including display settings, audio configuration, interface options, and game behavior. The localization system provides multi-language support through string identifier mappings and localized text files.

For information about the user interface system that displays these options, see [UI System](#3). For details about the application startup and initialization process, see [Application Context and Lifecycle](#1.2).

## Configuration System Architecture

OpenRCT2's configuration system is built around a centralized `Config` class that manages all application settings through INI file persistence. The system supports typed configuration properties with validation, default values, and automatic serialization.

### Core Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Management"
        Config["Config class<br/>Central configuration state"]
        ConfigReader["IniReader<br/>INI file parsing"]
        ConfigWriter["IniWriter<br/>INI file writing"]
        ConfigEnums["ConfigEnum templates<br/>Typed enum handling"]
    end
    
    subgraph "Setting Categories"
        GeneralConfig["General settings<br/>language, currency, date"]
        InterfaceConfig["Interface settings<br/>toolbar, window behavior"]
        AudioConfig["Audio settings<br/>sound, music, devices"]
        NetworkConfig["Network settings<br/>server config, player name"]
        DisplayConfig["Display settings<br/>resolution, rendering"]
    end
    
    subgraph "Persistence Layer"
        ConfigINI["config.ini<br/>User settings file"]
        PlatformEnv["PlatformEnvironment<br/>Path resolution"]
    end
    
    Config --> ConfigReader
    Config --> ConfigWriter
    Config --> ConfigEnums
    
    Config --> GeneralConfig
    Config --> InterfaceConfig
    Config --> AudioConfig
    Config --> NetworkConfig
    Config --> DisplayConfig
    
    ConfigReader --> ConfigINI
    ConfigWriter --> ConfigINI
    ConfigINI --> PlatformEnv
```

**Configuration Loading and Persistence Flow**

```mermaid
flowchart TD
    AppStart["Application startup"] --> LoadConfig["Config::ReadFile()"]
    LoadConfig --> FindConfigFile["PlatformEnvironment path resolution"]
    FindConfigFile --> ParseINI["IniReader::LoadFile()"]
    ParseINI --> ValidateSettings["Validate and apply defaults"]
    ValidateSettings --> ConfigReady["Configuration ready"]
    
    UserChange["User changes setting"] --> UpdateConfig["Config property update"]
    UpdateConfig --> ValidateChange["Validate new value"]
    ValidateChange --> WriteConfig["Config::SaveFile()"]
    WriteConfig --> SerializeINI["IniWriter::WriteFile()"]
    SerializeINI --> PersistFile["Write config.ini"]
```

Sources: [src/openrct2/config/Config.cpp:200-300](), [src/openrct2/config/Config.h:50-150](), [src/openrct2/config/IniReader.hpp](), [src/openrct2/config/IniWriter.hpp]()

### Configuration Categories and Properties

The configuration system organizes settings into logical groups with strongly typed properties:

| Category | Key Properties | Code Location |
|----------|---------------|---------------|
| **General** | `language`, `currency`, `measurement_format`, `date_format` | [Config.cpp:64-157]() |
| **Interface** | `toolbar_show_finances`, `window_buttons_on_the_left`, `enlarged_ui` | [Config.cpp:200-250]() |
| **Audio** | `master_sound_enabled`, `sound_enabled`, `music_enabled`, `audio_device` | [Config.cpp:300-350]() |
| **Network** | `player_name`, `default_port`, `advertise_address` | [Config.cpp:400-450]() |
| **Display** | `fullscreen_mode`, `window_resolution`, `drawing_engine` | [Config.cpp:500-550]() |

Sources: [src/openrct2/config/Config.cpp:64-800](), [src/openrct2/config/Config.h:70-200]()

## Localization System Architecture

OpenRCT2's localization system uses a string identifier approach where all user-facing text is referenced by numeric IDs and mapped to localized strings through language-specific text files.

### String Identifier System

```mermaid
graph TB
    subgraph "String Definitions"
        StringIds["StringIds.h<br/>Core string constants"]
        UiStringIds["UiStringIds.h<br/>UI-specific strings"]
        CustomStringIds["Dynamic string IDs<br/>Runtime generation"]
    end
    
    subgraph "Language Files"
        EnglishBase["en-GB.txt<br/>Base English strings"]
        LanguageFiles["Language files<br/>ko-KR.txt, nl-NL.txt, etc."]
        StringFormat["STR_XXXX: Localized text<br/>Format tokens support"]
    end
    
    subgraph "Localization Service"
        LocalisationService["LocalisationService<br/>String resolution"]
        LanguageLoad["Language loading"]
        StringLookup["String ID → Text mapping"]
        FormatProcessor["Format token processing"]
    end
    
    StringIds --> LocalisationService
    UiStringIds --> LocalisationService
    CustomStringIds --> LocalisationService
    
    EnglishBase --> LanguageLoad
    LanguageFiles --> LanguageLoad
    LanguageLoad --> LocalisationService
    
    LocalisationService --> StringLookup
    LocalisationService --> FormatProcessor
    StringFormat --> FormatProcessor
```

**String Resolution Workflow**

```mermaid
flowchart TD
    RequestString["Request string by ID"] --> CheckCache["Check string cache"]
    CheckCache --> CacheHit{Cache hit?}
    CacheHit -->|Yes| ReturnCached["Return cached string"]
    CacheHit -->|No| LoadLanguage["Load language file"]
    LoadLanguage --> ParseString["Parse STR_XXXX entry"]
    ParseString --> ProcessTokens["Process format tokens<br/>{STRINGID}, {COMMA16}, etc."]
    ProcessTokens --> CacheResult["Cache result"]
    CacheResult --> ReturnString["Return formatted string"]
```

Sources: [src/openrct2/localisation/StringIds.h:14-500](), [src/openrct2-ui/UiStringIds.h:10-200](), [data/language/en-GB.txt:1-100]()

### Language File Format and Processing

Language files use a structured format where each line maps a string identifier to localized text:

```
STR_0827    :Not enough cash - requires {CURRENCY2DP}
STR_1002    :Can't open {STRINGID}…
STR_1170    :{STRING}
```

**Format Token Types:**
- `{STRINGID}` - References another string by ID
- `{CURRENCY2DP}` - Currency formatting with 2 decimal places
- `{COMMA16}` - Number formatting with commas
- `{NEWLINE}` - Line break insertion
- `{BLACK}`, `{RED}` - Text color formatting

Sources: [data/language/en-GB.txt:1-50](), [data/language/ko-KR.txt:1-50](), [src/openrct2/localisation/Formatting.h]()

## Configuration and Localization Integration

The configuration and localization systems integrate closely, with language and formatting preferences stored in configuration affecting string resolution throughout the application.

### Language Selection and Application

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigLanguage["Config.general.language"]
        ConfigCurrency["Config.general.currency"]
        ConfigDateFormat["Config.general.date_format"]
        ConfigMeasurement["Config.general.measurement_format"]
    end
    
    subgraph "Localization Application"
        LanguageService["LocalisationService"]
        CurrencyFormatting["Currency formatting"]
        DateFormatting["Date formatting"]
        MeasurementConversion["Measurement conversion"]
    end
    
    subgraph "UI Integration"
        OptionsWindow["Options window"]
        StringDisplay["Localized string display"]
        FormatApplication["Format token processing"]
    end
    
    ConfigLanguage --> LanguageService
    ConfigCurrency --> CurrencyFormatting
    ConfigDateFormat --> DateFormatting
    ConfigMeasurement --> MeasurementConversion
    
    LanguageService --> StringDisplay
    CurrencyFormatting --> FormatApplication
    DateFormatting --> FormatApplication
    MeasurementConversion --> FormatApplication
    
    OptionsWindow --> ConfigLanguage
    OptionsWindow --> ConfigCurrency
    StringDisplay --> OptionsWindow
```

Sources: [src/openrct2/config/Config.cpp:64-80](), [src/openrct2/localisation/LocalisationService.cpp](), [src/openrct2-ui/windows/Options.cpp:140-180]()

### Options Window Implementation

The options window provides the primary interface for configuration management, organized into multiple tabs for different setting categories:

**Options Window Tab Structure:**

```mermaid
graph TB
    subgraph "Options Window Tabs"
        DisplayTab["WINDOW_OPTIONS_PAGE_DISPLAY<br/>Resolution, fullscreen, scaling"]
        RenderingTab["WINDOW_OPTIONS_PAGE_RENDERING<br/>Drawing engine, effects"]
        CultureTab["WINDOW_OPTIONS_PAGE_CULTURE<br/>Language, currency, units"]
        AudioTab["WINDOW_OPTIONS_PAGE_AUDIO<br/>Sound, music, devices"]
        InterfaceTab["WINDOW_OPTIONS_PAGE_INTERFACE<br/>UI behavior, toolbar"]
        ControlsTab["WINDOW_OPTIONS_PAGE_CONTROLS<br/>Keyboard shortcuts"]
        MiscTab["WINDOW_OPTIONS_PAGE_MISC<br/>Miscellaneous settings"]
        AdvancedTab["WINDOW_OPTIONS_PAGE_ADVANCED<br/>Advanced configuration"]
    end
    
    subgraph "Configuration Integration"
        ConfigUpdate["Config property updates"]
        ImmediateApply["Immediate setting application"]
        ValidationCheck["Setting validation"]
    end
    
    DisplayTab --> ConfigUpdate
    CultureTab --> ConfigUpdate
    AudioTab --> ConfigUpdate
    
    ConfigUpdate --> ValidationCheck
    ValidationCheck --> ImmediateApply
```

**Culture Tab Language Controls:**

| Widget | Function | Config Property |
|--------|----------|-----------------|
| `WIDX_LANGUAGE_DROPDOWN` | Language selection | `Config.general.language` |
| `WIDX_CURRENCY_DROPDOWN` | Currency selection | `Config.general.currency` |
| `WIDX_DISTANCE_DROPDOWN` | Distance units | `Config.general.measurement_format` |
| `WIDX_DATE_FORMAT_DROPDOWN` | Date format | `Config.general.date_format` |

Sources: [src/openrct2-ui/windows/Options.cpp:61-90](), [src/openrct2-ui/windows/Options.cpp:140-180](), [src/openrct2-ui/windows/Options.cpp:800-1000]()

## Configuration Persistence and File Management

Configuration data is persisted using INI format files with automatic backup and validation. The system handles configuration upgrades and maintains backward compatibility.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigINI["config.ini<br/>Main configuration"]
        BackupINI["config.ini.bak<br/>Backup configuration"]
        DefaultConfig["Default configuration<br/>Hardcoded fallbacks"]
    end
    
    subgraph "File Operations"
        ReadConfig["Read configuration"]
        WriteConfig["Write configuration"]
        BackupConfig["Backup existing config"]
        ValidateConfig["Validate settings"]
    end
    
    subgraph "Path Resolution"
        UserDataPath["User data directory"]
        PlatformPaths["Platform-specific paths"]
        ConfigDirectory["Configuration directory"]
    end
    
    ConfigINI --> ReadConfig
    WriteConfig --> ConfigINI
    WriteConfig --> BackupConfig
    BackupConfig --> BackupINI
    
    ReadConfig --> ValidateConfig
    ValidateConfig --> DefaultConfig
    
    ConfigDirectory --> ConfigINI
    UserDataPath --> ConfigDirectory
    PlatformPaths --> UserDataPath
```

**Configuration Loading Priority:**
1. User configuration file (`config.ini`)
2. Backup configuration file (`config.ini.bak`)
3. Default hardcoded values

Sources: [src/openrct2/config/Config.cpp:150-250](), [src/openrct2/PlatformEnvironment.cpp](), [src/openrct2/config/IniReader.hpp]()

This configuration and localization system enables OpenRCT2 to provide a customizable, internationally accessible experience while maintaining clean separation between user preferences, display logic, and localized content.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- contributors.md
- data/language/en-GB.txt
- distribution/changelog.txt
- src/openrct2-ui/UiStringIds.h
- src/openrct2-ui/windows/Options.cpp
- src/openrct2/config/Config.cpp
- src/openrct2/config/Config.h
- src/openrct2/localisation/StringIds.h

</details>



The Configuration System in OpenRCT2 manages all user settings and preferences, providing both programmatic access and a user interface for modification. It handles persistent storage of settings across application sessions, localization of setting names and values, and platform-specific defaults.

This page covers the configuration data structures, persistence mechanisms, and user interface components. For information about the broader localization system, see [Localization and String Management](#2.2).

## Configuration Architecture

The configuration system is built around a centralized `Config` structure that organizes settings into logical categories. The system provides both read/write access for the application and a comprehensive user interface for modification.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        OPTS["Options Window"]
    end
    
    subgraph "Configuration Core"
        CONFIG["Config::Get()"]
        GENERAL["General Settings"]
        INTERFACE["Interface Settings"] 
        SOUND["Sound Settings"]
        NETWORK["Network Settings"]
        NOTIFY["Notification Settings"]
        FONT["Font Settings"]
        PLUGIN["Plugin Settings"]
    end
    
    subgraph "Persistence Layer"
        READER["IniReader"]
        WRITER["IniWriter"]
        INIFILE["config.ini"]
    end
    
    subgraph "Platform Integration"
        PLATFORM["Platform::GetLocale*()"]
        DEFAULTS["Platform Defaults"]
    end
    
    APP --> CONFIG
    OPTS --> CONFIG
    
    CONFIG --> GENERAL
    CONFIG --> INTERFACE
    CONFIG --> SOUND
    CONFIG --> NETWORK
    CONFIG --> NOTIFY
    CONFIG --> FONT
    CONFIG --> PLUGIN
    
    CONFIG --> READER
    CONFIG --> WRITER
    READER --> INIFILE
    WRITER --> INIFILE
    
    GENERAL --> PLATFORM
    GENERAL --> DEFAULTS
```

**Configuration System Architecture**

Sources: [src/openrct2/config/Config.h:27-260](), [src/openrct2/config/Config.cpp:53-60]()

## Configuration Data Structure

The core configuration is represented by the `Config` struct, which contains categorized setting groups. Each category manages related settings and provides type-safe access to configuration values.

```mermaid
graph LR
    subgraph "Config Struct"
        CONFIG["Config"]
        CONFIG --> GENERAL["General"]
        CONFIG --> INTERFACE["Interface"]
        CONFIG --> SOUND["Sound"]
        CONFIG --> NETWORK["Network"]
        CONFIG --> NOTIFY["Notification"]
        CONFIG --> FONT["Font"]
        CONFIG --> PLUGIN["Plugin"]
    end
    
    subgraph "General Settings"
        GENERAL --> PATHS["RCT1Path, RCT2Path"]
        GENERAL --> DISPLAY["WindowWidth, WindowHeight, DrawingEngine"]
        GENERAL --> RENDER["LandscapeSmoothing, VirtualFloorStyle"]
        GENERAL --> LOCALE["Language, CurrencyFormat, DateFormat"]
        GENERAL --> CONTROLS["EdgeScrolling, TrapCursor"]
        GENERAL --> MISC["AutosaveFrequency, DebuggingTools"]
    end
    
    subgraph "Interface Settings"
        INTERFACE --> TOOLBAR["ToolbarButtonsCentred, ToolbarShow*"]
        INTERFACE --> THEME["CurrentThemePreset"]
        INTERFACE --> UI["WindowButtonsOnTheLeft, EnlargedUi"]
    end
```

**Configuration Categories and Key Settings**

Sources: [src/openrct2/config/Config.h:27-127](), [src/openrct2/config/Config.h:129-151]()

### Configuration Categories

| Category | Purpose | Key Settings |
|----------|---------|--------------|
| `General` | Core game settings, paths, display, rendering | `RCT1Path`, `DrawingEngine`, `Language`, `AutosaveFrequency` |
| `Interface` | UI behavior and appearance | `ToolbarButtonsCentred`, `CurrentThemePreset`, `EnlargedUi` |
| `Sound` | Audio device and volume settings | `Device`, `MasterVolume`, `TitleMusic` |
| `Network` | Multiplayer configuration | `PlayerName`, `DefaultPort`, `ServerName` |
| `Notification` | Which notifications to display | `RideBrokenDown`, `GuestWarnings`, `ParkAward` |
| `Font` | Typography settings | `FileName`, `FontName`, `SizeMedium` |
| `Plugin` | Plugin system configuration | `EnableHotReloading`, `AllowedHosts` |

Sources: [src/openrct2/config/Config.h:27-250]()

## Configuration Persistence

The configuration system uses INI file format for persistent storage, with specialized reader and writer classes handling serialization. Each configuration category has dedicated read/write methods that handle type conversion and default values.

```mermaid
graph TB
    subgraph "Configuration Flow"
        LOAD["Application Startup"]
        READ["Config::OpenFromPath()"]
        PARSE["IniReader::ReadSection()"]
        POPULATE["Populate Config Struct"]
        
        MODIFY["User Modifies Settings"]
        WRITE["Config::Save()"]
        SERIALIZE["IniWriter::WriteSection()"]
        PERSIST["Write to config.ini"]
    end
    
    subgraph "File Operations"
        INIFILE["config.ini"]
        READER["IniReader"]
        WRITER["IniWriter"]
    end
    
    LOAD --> READ
    READ --> READER
    READER --> PARSE
    PARSE --> POPULATE
    
    MODIFY --> WRITE
    WRITE --> WRITER
    WRITER --> SERIALIZE
    SERIALIZE --> PERSIST
    PERSIST --> INIFILE
    
    READER --> INIFILE
    WRITER --> INIFILE
```

**Configuration Persistence Flow**

The system provides type-safe reading with automatic fallbacks to platform-specific defaults:

```cpp
// Example from ReadGeneral function
model->Language = reader->GetEnum<int32_t>("language", Platform::GetLocaleLanguage(), Enum_LanguageEnum);
model->CurrencyFormat = reader->GetEnum<CurrencyType>("currency_format", Platform::GetLocaleCurrency(), Enum_Currency);
```

Sources: [src/openrct2/config/Config.cpp:159-268](), [src/openrct2/config/Config.cpp:270-358]()

## Options Window Interface

The Options window provides a tabbed interface for editing configuration settings, organized into eight main categories. Each tab contains widgets that directly map to configuration struct members.

```mermaid
graph TB
    subgraph "Options Window Tabs"
        TAB_DISPLAY["WIDX_TAB_DISPLAY"]
        TAB_RENDERING["WIDX_TAB_RENDERING"] 
        TAB_CULTURE["WIDX_TAB_CULTURE"]
        TAB_AUDIO["WIDX_TAB_AUDIO"]
        TAB_INTERFACE["WIDX_TAB_INTERFACE"]
        TAB_CONTROLS["WIDX_TAB_CONTROLS"]
        TAB_MISC["WIDX_TAB_MISC"]
        TAB_ADVANCED["WIDX_TAB_ADVANCED"]
    end
    
    subgraph "Widget Types"
        CHECKBOX["Checkbox Widgets"]
        DROPDOWN["Dropdown Widgets"]
        SPINNER["Spinner Widgets"]
        SCROLL["Scroll Widgets"]
        BUTTON["Button Widgets"]
    end
    
    subgraph "Configuration Mapping"
        GENERAL_CONFIG["Config.general"]
        INTERFACE_CONFIG["Config.interface"]
        SOUND_CONFIG["Config.sound"]
    end
    
    TAB_DISPLAY --> CHECKBOX
    TAB_DISPLAY --> DROPDOWN
    TAB_AUDIO --> SCROLL
    TAB_CULTURE --> DROPDOWN
    
    CHECKBOX --> GENERAL_CONFIG
    DROPDOWN --> GENERAL_CONFIG
    SCROLL --> SOUND_CONFIG
    SPINNER --> INTERFACE_CONFIG
```

**Options Window Structure**

Sources: [src/openrct2-ui/windows/Options.cpp:62-72](), [src/openrct2-ui/windows/Options.cpp:76-251]()

### Widget-to-Configuration Mapping

The Options window uses a direct mapping between widget interactions and configuration struct members:

| Tab | Primary Config Category | Example Widgets |
|-----|-------------------------|-----------------|
| Display | `Config.general` | `WIDX_RESOLUTION`, `WIDX_FULLSCREEN`, `WIDX_SCALE` |
| Rendering | `Config.general` | `WIDX_DRAWING_ENGINE`, `WIDX_TILE_SMOOTHING_CHECKBOX` |
| Culture | `Config.general` | `WIDX_LANGUAGE`, `WIDX_CURRENCY`, `WIDX_DATE_FORMAT` |
| Audio | `Config.sound` | `WIDX_MASTER_VOLUME`, `WIDX_SOUND_VOLUME`, `WIDX_MUSIC_VOLUME` |
| Interface | `Config.interface` | `WIDX_THEMES`, `WIDX_TOOLBAR_BUTTONS_CENTRED` |
| Controls | `Config.general` | `WIDX_SCREEN_EDGE_SCROLLING`, `WIDX_TRAP_CURSOR` |

Sources: [src/openrct2-ui/windows/Options.cpp:94-251]()

## Localization Integration

The configuration system integrates closely with the localization system to provide translated setting names, descriptions, and values. String identifiers are used throughout the Options window to ensure proper localization.

```mermaid
graph LR
    subgraph "String Management"
        STRINGIDS["StringIds.h"]
        LANGFILE["en-GB.txt"]
        LOCALISATION["LocalisationService"]
    end
    
    subgraph "Options Window"
        WIDGETS["Widget Definitions"]
        TOOLTIPS["Widget Tooltips"]
        LABELS["Widget Labels"]
    end
    
    subgraph "Configuration Values"
        ENUMS["ConfigEnum Classes"]
        DEFAULTS["Platform Defaults"]
        VALUES["Setting Values"]
    end
    
    STRINGIDS --> WIDGETS
    LANGFILE --> LOCALISATION
    LOCALISATION --> LABELS
    LOCALISATION --> TOOLTIPS
    
    ENUMS --> VALUES
    DEFAULTS --> VALUES
    VALUES --> WIDGETS
```

**Localization Integration**

Key string identifiers for configuration UI:

- `STR_OPTIONS_DISPLAY_TIP`, `STR_OPTIONS_AUDIO_TIP` - Tab tooltips
- `STR_FULLSCREEN_MODE`, `STR_DRAWING_ENGINE` - Setting labels  
- `STR_LANGUAGE_TIP`, `STR_CURRENCY_TIP` - Setting descriptions
- `STR_DROPDOWN_GLYPH` - UI elements

Sources: [src/openrct2/localisation/StringIds.h:254-260](), [data/language/en-GB.txt:1-100](), [src/openrct2-ui/windows/Options.cpp:258-297]()

## Configuration Enums and Type Safety

The system provides type-safe configuration handling through specialized enum classes that map between string representations in INI files and typed values in code.

```mermaid
graph TB
    subgraph "Enum Mapping System"
        CONFIGENUM["ConfigEnum<T>"]
        ENTRIES["ConfigEnumEntry<T>"]
        NAMES["String Names"]
        VALUES["Typed Values"]
    end
    
    subgraph "Specific Enums"
        CURRENCY["Enum_Currency"]
        DRAWING["Enum_DrawingEngine"]
        LANGUAGE["Enum_LanguageEnum"]
        MEASUREMENT["Enum_MeasurementFormat"]
        TEMPERATURE["Enum_Temperature"]
    end
    
    subgraph "Usage"
        READER["IniReader::GetEnum()"]
        WRITER["IniWriter::WriteEnum()"]
        CONFIG["Config Values"]
    end
    
    CONFIGENUM --> ENTRIES
    ENTRIES --> NAMES
    ENTRIES --> VALUES
    
    CONFIGENUM --> CURRENCY
    CONFIGENUM --> DRAWING
    CONFIGENUM --> LANGUAGE
    CONFIGENUM --> MEASUREMENT
    CONFIGENUM --> TEMPERATURE
    
    READER --> CURRENCY
    WRITER --> CURRENCY
    CURRENCY --> CONFIG
```

**Configuration Enum System**

Example enum definition:
```cpp
static const auto Enum_Currency = ConfigEnum<CurrencyType>({
    ConfigEnumEntry<CurrencyType>("GBP", CurrencyType::Pounds),
    ConfigEnumEntry<CurrencyType>("USD", CurrencyType::Dollars),
    ConfigEnumEntry<CurrencyType>("EUR", CurrencyType::Euros),
    // ...
});
```

Sources: [src/openrct2/config/Config.cpp:64-89](), [src/openrct2/config/Config.cpp:103-106](), [src/openrct2/config/Config.cpp:134-155]()

## Platform Integration

The configuration system integrates with platform-specific functionality to provide appropriate defaults and handle platform differences automatically.

### Platform-Specific Defaults

The system queries platform APIs to determine appropriate default values:

- `Platform::GetLocaleCurrency()` - Default currency format
- `Platform::GetLocaleLanguage()` - Default language setting  
- `Platform::GetLocaleMeasurementFormat()` - Imperial vs Metric units
- `Platform::GetDefaultScale()` - UI scaling factor
- `Platform::GetLocaleDateFormat()` - Date format preference

### Conditional Compilation

Platform-specific features are handled through conditional compilation:

```cpp
#ifdef __APPLE__
static constexpr bool kWindowButtonsOnTheLeftDefault = true;
#else  
static constexpr bool kWindowButtonsOnTheLeftDefault = false;
#endif

#ifdef __ANDROID__
static constexpr bool kEnlargedUiDefault = true;
#else
static constexpr bool kEnlargedUiDefault = false;
#endif
```

Sources: [src/openrct2/config/Config.cpp:42-51](), [src/openrct2/config/Config.cpp:182-184](), [src/openrct2/config/Config.cpp:189-190]()

---

# Page: Localization and String Management

# Localization and String Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- contributors.md
- data/language/ar-EG.txt
- data/language/ca-ES.txt
- data/language/cs-CZ.txt
- data/language/da-DK.txt
- data/language/de-DE.txt
- data/language/en-GB.txt
- data/language/eo-ZZ.txt
- data/language/es-ES.txt
- data/language/fr-FR.txt
- data/language/hu-HU.txt
- data/language/it-IT.txt
- data/language/ko-KR.txt
- data/language/nb-NO.txt
- data/language/nl-NL.txt
- data/language/pl-PL.txt
- data/language/pt-BR.txt
- data/language/ru-RU.txt
- data/language/sv-SE.txt
- data/language/zh-CN.txt
- data/language/zh-TW.txt
- distribution/changelog.txt
- src/openrct2-ui/UiStringIds.h
- src/openrct2-ui/windows/Options.cpp
- src/openrct2/config/Config.cpp
- src/openrct2/config/Config.h
- src/openrct2/localisation/StringIds.h

</details>



OpenRCT2's localization system provides multi-language support through a string identifier mapping system that separates display text from code logic. This system manages thousands of translatable strings across dozens of languages, enabling international accessibility while maintaining code maintainability.

For configuration management of language settings, see [Configuration System](#2.1). For UI components that display localized text, see [UI System](#3).

## String Identifier System

OpenRCT2 uses a numeric string identifier (`StringId`) system where each translatable text element is assigned a unique numeric constant. These identifiers are defined in `StringIds.h` and referenced throughout the codebase instead of hardcoded text strings.

The core string identifier type is defined as `StringId`, which maps to specific numeric values:

```mermaid
flowchart TD
    Code["Code References STR_CANT_BUILD_THIS_UNDERWATER"] --> StringId["StringId enum value (1180)"]
    StringId --> LangFile["Language File Lookup"]
    LangFile --> EnText["en-GB.txt: 'Can't build this underwater!'"]
    LangFile --> KoText["ko-KR.txt: '수중에 건설할 수 없습니다!'"]
    LangFile --> DeText["de-DE.txt: 'Kann nicht unter Wasser gebaut werden!'"]
```

**String ID Enumeration Structure**

The string identifiers are organized into logical groupings within the enum definition:

| Range | Purpose | Example Constants |
|-------|---------|-------------------|
| 1-100 | Core system strings | `STR_RIDE_NAME_DEFAULT` |
| 767-771 | Staff member types | `STR_GUEST_X`, `STR_HANDYMAN_X` |
| 777-821 | Date and time elements | `STR_UNNAMED_PARK`, `STR_DATE_DAY_1` |
| 882-1050 | File operations and errors | `STR_LOAD_GAME`, `STR_FAILED_TO_LOAD_FILE_CONTAINS_INVALID_DATA` |
| 1061-1097 | Ride operation modes | `STR_RIDE_MODE_NORMAL`, `STR_RIDE_MODE_CONTINUOUS_CIRCUIT` |

Sources: [src/openrct2/localisation/StringIds.h:14-1000]()

## Language File Format

Each supported language has a corresponding text file in the `data/language/` directory following the format `{language-code}.txt`. These files contain mappings from string identifiers to localized text using a simple key-value syntax.

**File Structure**

```mermaid
graph TB
    LangDir["data/language/"] --> EnGB["en-GB.txt"]
    LangDir --> KoKR["ko-KR.txt"] 
    LangDir --> DeDe["de-DE.txt"]
    LangDir --> FrFR["fr-FR.txt"]
    LangDir --> EsES["es-ES.txt"]
    LangDir --> PtBR["pt-BR.txt"]
    LangDir --> Other["...other languages"]
    
    EnGB --> Format["STR_XXXX :Translated Text"]
    KoKR --> Format
    DeDe --> Format
```

**Syntax Rules**

- Lines starting with `#` are comments
- String entries follow the pattern: `STR_XXXX :translation text`
- The `STR_XXXX` portion maps to enum values in `StringIds.h`
- Text after the colon becomes the displayed string
- Empty entries (`:` with no text) indicate placeholder or unused strings

**Formatting Tokens**

Language files support various formatting tokens for dynamic content:

| Token | Purpose | Example Usage |
|-------|---------|---------------|
| `{STRINGID}` | Reference another string | `{STRINGID} {COMMA16}` |
| `{COMMA16}` | Format 16-bit number with commas | Used for counts and money |
| `{CURRENCY2DP}` | Format currency with 2 decimal places | Money display |
| `{VELOCITY}` | Format speed values | Ride statistics |
| `{LENGTH}` | Format distance measurements | Track length |
| `{DURATION}` | Format time periods | Ride duration |

Sources: [data/language/en-GB.txt:1-50](), [data/language/ko-KR.txt:1-50](), [data/language/de-DE.txt:1-50]()

## Localization Infrastructure

The localization system consists of several key components that handle string loading, caching, and retrieval:

```mermaid
flowchart LR
    subgraph "Language Loading"
        LangService["LocalisationService"]
        LangFiles["Language Files"]
    end
    
    subgraph "String Management" 
        StringCache["String Cache"]
        Formatter["Formatter"]
    end
    
    subgraph "Configuration"
        Config["Config System"]
        Options["Options Window"]
    end
    
    subgraph "Display"
        UI["UI Components"]
        Windows["Window System"]
    end
    
    LangFiles --> LangService
    Config --> LangService
    LangService --> StringCache
    StringCache --> Formatter
    Formatter --> UI
    Options --> Config
    UI --> Windows
```

**Core Classes and Functions**

The primary localization functionality is implemented through:

- **LocalisationService**: Manages loading and switching between language files
- **String lookup functions**: Convert `StringId` enums to localized text
- **Formatter classes**: Handle token replacement and dynamic content formatting
- **Language detection**: Automatically detects system language preferences

**Language File Loading Process**

1. System reads available language files from `data/language/` directory
2. User's configured language preference is loaded from configuration
3. Appropriate language file is parsed and cached in memory
4. Fallback to English (en-GB) occurs for missing translations

Sources: [src/openrct2/localisation/LocalisationService.h](), [src/openrct2/localisation/Language.h]()

## Configuration Integration

Language preferences are stored and managed through OpenRCT2's configuration system, allowing users to persist their language selection across game sessions.

```mermaid
sequenceDiagram
    participant User
    participant OptionsWindow
    participant Config
    participant LocalisationService
    participant LanguageFiles
    
    User->>OptionsWindow: Select language from dropdown
    OptionsWindow->>Config: Update language setting
    Config->>LocalisationService: Notify language change
    LocalisationService->>LanguageFiles: Load new language file
    LocalisationService->>OptionsWindow: Trigger UI refresh
    OptionsWindow->>User: Display in new language
```

**Configuration Properties**

The language configuration is handled through specific configuration properties:

- Language selection stored as string identifier (e.g., "en-GB", "ko-KR")
- Configuration persistence handled through INI file format
- Automatic language detection based on system locale
- Fallback mechanisms for unsupported languages

**Options Window Integration**

The Options window provides a dropdown interface for language selection:

- Populated with available language files from the data directory
- Real-time language switching without requiring restart
- Integration with other cultural settings (currency, measurement units)

Sources: [src/openrct2/config/Config.cpp:25-40](), [src/openrct2-ui/windows/Options.cpp:140-157]()

## Runtime String Resolution

The system resolves string identifiers to display text through a multi-stage lookup process that handles formatting, fallbacks, and dynamic content injection.

```mermaid
flowchart TD
    CodeRequest["Code requests STR_QUEUE_PEOPLE"] --> StringLookup["String Lookup Function"]
    StringLookup --> CacheCheck["Check String Cache"]
    CacheCheck --> Found["Found in Current Language?"]
    Found -->|Yes| FormatCheck["Requires Formatting?"]
    Found -->|No| Fallback["Try English Fallback"]
    Fallback --> FormatCheck
    FormatCheck -->|Yes| TokenReplace["Replace Formatting Tokens"]
    FormatCheck -->|No| DirectReturn["Return Raw String"]
    TokenReplace --> FinalString["Final Formatted String"]
    DirectReturn --> FinalString
    FinalString --> UIDisplay["Display in UI"]
```

**String Resolution Components**

- **Primary lookup**: Searches current language's string cache
- **Fallback mechanism**: Uses English (en-GB) if translation missing
- **Token processing**: Replaces formatting tokens with dynamic values
- **Error handling**: Provides default strings for missing entries

**Performance Considerations**

- Language files are loaded once and cached in memory
- String lookups are O(1) hash table operations
- Formatting tokens are processed on-demand
- Memory usage scales with number of supported languages

Sources: [src/openrct2/localisation/Localisation.cpp](), [src/openrct2/localisation/Formatter.cpp]()

## Formatting and Dynamic Content

The localization system supports sophisticated text formatting through a token-based system that enables dynamic content insertion while maintaining grammatical correctness across languages.

**Token Processing Pipeline**

```mermaid
flowchart LR
    RawString["'{COMMA16} people in queue line'"] --> TokenParser["Token Parser"]
    TokenParser --> ValueInject["Inject Dynamic Value"]
    ValueInject --> LocaleFormat["Apply Locale Formatting"]
    LocaleFormat --> FinalText["'42 people in queue line'"]
    
    DynamicValue["42"] --> ValueInject
    LocaleRules["Number formatting rules"] --> LocaleFormat
```

**Common Formatting Patterns**

| Pattern | Usage | Example Output |
|---------|-------|----------------|
| Conditional pluralization | `{COMMA16} person\|people` | "1 person" / "5 people" |
| Currency formatting | `{CURRENCY2DP}` | "$15.50" / "€12,34" |
| Measurement units | `{LENGTH}` / `{VELOCITY}` | "150ft" / "45 km/h" |
| String composition | `{STRINGID} - {STRINGID}` | "Ride Name - Station 1" |

**Multi-language Considerations**

- Token order varies between languages for grammatical correctness
- Number formatting respects locale conventions (commas vs periods)
- Pluralization rules differ significantly across languages
- Text direction support for right-to-left languages

Sources: [src/openrct2/localisation/Formatter.h](), [data/language/en-GB.txt:1195-1210]()

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/WindowManager.cpp
- src/openrct2-ui/input/MouseInput.cpp
- src/openrct2-ui/interface/Widget.cpp
- src/openrct2-ui/interface/Window.cpp
- src/openrct2-ui/interface/Window.h
- src/openrct2-ui/scripting/CustomListView.cpp
- src/openrct2-ui/scripting/CustomListView.h
- src/openrct2-ui/scripting/CustomMenu.cpp
- src/openrct2-ui/scripting/CustomMenu.h
- src/openrct2-ui/scripting/CustomWindow.cpp
- src/openrct2-ui/scripting/CustomWindow.h
- src/openrct2-ui/scripting/ScUi.hpp
- src/openrct2-ui/scripting/ScWidget.hpp
- src/openrct2-ui/scripting/ScWindow.hpp
- src/openrct2-ui/scripting/UiExtensions.cpp
- src/openrct2-ui/windows/Cheats.cpp
- src/openrct2-ui/windows/EditorInventionsList.cpp
- src/openrct2-ui/windows/EditorObjectSelection.cpp
- src/openrct2-ui/windows/Finances.cpp
- src/openrct2-ui/windows/Footpath.cpp
- src/openrct2-ui/windows/Guest.cpp
- src/openrct2-ui/windows/GuestList.cpp
- src/openrct2-ui/windows/InstallTrack.cpp
- src/openrct2-ui/windows/LoadSave.cpp
- src/openrct2-ui/windows/Map.cpp
- src/openrct2-ui/windows/Multiplayer.cpp
- src/openrct2-ui/windows/NewCampaign.cpp
- src/openrct2-ui/windows/NewRide.cpp
- src/openrct2-ui/windows/Park.cpp
- src/openrct2-ui/windows/Player.cpp
- src/openrct2-ui/windows/Research.cpp
- src/openrct2-ui/windows/Ride.cpp
- src/openrct2-ui/windows/RideList.cpp
- src/openrct2-ui/windows/Scenery.cpp
- src/openrct2-ui/windows/ShortcutKeys.cpp
- src/openrct2-ui/windows/Staff.cpp
- src/openrct2-ui/windows/StaffList.cpp
- src/openrct2-ui/windows/Themes.cpp
- src/openrct2-ui/windows/TileInspector.cpp
- src/openrct2-ui/windows/TopToolbar.cpp
- src/openrct2-ui/windows/TrackDesignPlace.cpp
- src/openrct2-ui/windows/TrackList.cpp
- src/openrct2-ui/windows/Viewport.cpp
- src/openrct2/actions/TrackDesignAction.cpp
- src/openrct2/drawing/LightFX.cpp
- src/openrct2/drawing/LightFX.h
- src/openrct2/interface/Viewport.cpp
- src/openrct2/interface/Viewport.h
- src/openrct2/interface/Widget.h
- src/openrct2/interface/Window.cpp
- src/openrct2/interface/Window.h
- src/openrct2/management/Research.cpp
- src/openrct2/management/Research.h
- src/openrct2/rct1/T4Importer.cpp
- src/openrct2/rct2/T6Exporter.cpp
- src/openrct2/rct2/T6Importer.cpp
- src/openrct2/ride/TrackDesign.cpp
- src/openrct2/ride/TrackDesign.h
- src/openrct2/ride/TrackDesignSave.cpp
- src/openrct2/ui/DummyWindowManager.cpp
- src/openrct2/ui/WindowManager.h
- src/openrct2/windows/Intent.cpp
- src/openrct2/windows/Intent.h

</details>



The UI System in OpenRCT2 provides the complete user interface infrastructure for the game, including window management, user input handling, 3D viewport rendering, and interactive widgets. This system manages everything from the main toolbar and individual windows to the complex viewport that displays the 3D game world.

For information about the core application lifecycle and context management, see [Application Context and Lifecycle](#1.2). For details about game logic that the UI displays, see [Game Logic](#4).

## Window Management Architecture

The UI system is built around a hierarchical window management architecture where `WindowManager` serves as the central coordinator for all UI operations.

### Core Window Management Flow

```mermaid
graph TB
    subgraph "Window Management Core"
        WM["WindowManager"]
        WB["WindowBase"]
        WINDOW["Window"]
        INTENT["Intent System"]
    end
    
    subgraph "Window Lifecycle"
        OPEN["Window Creation"]
        UPDATE["Update Loop"]
        EVENT["Event Handling"]
        CLOSE["Window Destruction"]
    end
    
    subgraph "UI Components"
        WIDGET["Widget System"]
        VIEWPORT["Viewport"]
        TOOLBAR["TopToolbar"]
        SCROLL["ScrollWidget"]
    end
    
    subgraph "Input Processing"
        MOUSE["MouseInput"]
        KEYBOARD["KeyboardInput"]
        TOOL["Tool System"]
    end
    
    WM --> WB
    WB --> WINDOW
    WM --> INTENT
    
    OPEN --> UPDATE
    UPDATE --> EVENT
    EVENT --> CLOSE
    
    WM --> OPEN
    WM --> UPDATE
    WM --> CLOSE
    
    WINDOW --> WIDGET
    WINDOW --> VIEWPORT
    WINDOW --> TOOLBAR
    
    MOUSE --> EVENT
    KEYBOARD --> EVENT
    TOOL --> EVENT
    
    INTENT --> EVENT
```

The `WindowManager` class serves as the primary interface for creating, managing, and coordinating all windows in the system. It maintains the global window list and handles window lifecycle events.

Sources: [src/openrct2-ui/WindowManager.cpp:52-59](), [src/openrct2/interface/Window.cpp:39-48](), [src/openrct2/interface/Window.h:36-98]()

### Window Class Hierarchy

```mermaid
graph TB
    WB["WindowBase"]
    WINDOW["Window"]
    
    subgraph "Specific Window Types"
        RIDE["RideWindow"]
        GUEST["GuestWindow"]
        PARK["ParkWindow"]
        TOOLBAR["TopToolbar"]
        SCENERY["SceneryWindow"]
        MAP["MapWindow"]
        CUSTOM["CustomWindow"]
    end
    
    WB --> WINDOW
    WINDOW --> RIDE
    WINDOW --> GUEST
    WINDOW --> PARK
    WINDOW --> TOOLBAR
    WINDOW --> SCENERY
    WINDOW --> MAP
    WINDOW --> CUSTOM
```

The window system uses inheritance where `WindowBase` provides core functionality and `Window` adds additional features. Specific window types inherit from `Window` and implement their own specialized behavior.

Sources: [src/openrct2/interface/Window.h:35-133](), [src/openrct2-ui/windows/Ride.cpp:644-678](), [src/openrct2-ui/windows/Guest.cpp:202-210]()

## Widget System

The widget system provides the building blocks for all UI components within windows. Widgets handle user interaction, drawing, and layout management.

### Widget Types and Structure

```mermaid
graph LR
    subgraph "Core Widget Types"
        EMPTY["WidgetType::empty"]
        PANEL["WidgetType::panel"]
        BUTTON["WidgetType::button"]
        FLATBTN["WidgetType::flatBtn"]
    end
    
    subgraph "Input Widgets"
        TEXTBOX["WidgetType::textBox"]
        SPINNER["WidgetType::spinner"]
        DROPDOWN["WidgetType::dropdownMenu"]
        CHECKBOX["WidgetType::checkbox"]
    end
    
    subgraph "Display Widgets"
        LABEL["WidgetType::label"]
        SCROLL["WidgetType::scroll"]
        VIEWPORT["WidgetType::viewport"]
        TAB["WidgetType::tab"]
    end
    
    subgraph "Specialized Widgets"
        HEADER["WidgetType::tableHeader"]
        PROGRESS["WidgetType::progressBar"]
        COLORBTN["WidgetType::colourBtn"]
        RESIZE["WidgetType::resize"]
    end
```

Each widget type serves a specific purpose in the UI, from basic display elements to complex interactive components. The widget system includes helper functions for creating common widget combinations.

Sources: [src/openrct2-ui/interface/Widget.cpp:1-54](), [src/openrct2-ui/windows/Ride.cpp:245-277]()

### Widget Creation and Layout

```mermaid
graph TB
    MAKE["makeWidgets()"]
    WIDGET["Widget Definition"]
    LAYOUT["Layout Calculation"]
    RENDER["Widget Rendering"]
    INTERACT["User Interaction"]
    
    MAKE --> WIDGET
    WIDGET --> LAYOUT
    LAYOUT --> RENDER
    RENDER --> INTERACT
    INTERACT --> LAYOUT
    
    subgraph "Widget Helpers"
        SPINNER["makeSpinnerWidgets()"]
        DROPDOWN["makeDropdownWidgets()"]
        TAB["makeTab()"]
        BUTTON["makeWidget()"]
    end
    
    MAKE --> SPINNER
    MAKE --> DROPDOWN
    MAKE --> TAB
    MAKE --> BUTTON
```

Widgets are typically defined using helper functions that create consistent layouts and handle common widget combinations like spinners (which include increase/decrease buttons) and dropdowns.

Sources: [src/openrct2-ui/windows/Ride.cpp:287-289](), [src/openrct2-ui/interface/Widget.cpp:1-200]()

## Viewport System

The viewport system manages the 3D display of the game world, handling camera positioning, zoom levels, and rendering coordination.

### Viewport Architecture

```mermaid
graph TB
    subgraph "Viewport Management"
        VP["Viewport"]
        VPMGR["ViewportManager"]
        FOCUS["Focus System"]
        CAMERA["Camera Controls"]
    end
    
    subgraph "Rendering Pipeline"
        PAINT["Paint System"]
        DRAW["Drawing Engine"]
        RT["RenderTarget"]
        SPRITE["Sprite Rendering"]
    end
    
    subgraph "World Coordinates"
        WORLD["World Coordinates"]
        SCREEN["Screen Coordinates"]
        TRANSFORM["Coordinate Transform"]
        ZOOM["Zoom System"]
    end
    
    VP --> VPMGR
    VP --> FOCUS
    VP --> CAMERA
    
    VP --> PAINT
    PAINT --> DRAW
    DRAW --> RT
    DRAW --> SPRITE
    
    WORLD --> TRANSFORM
    TRANSFORM --> SCREEN
    ZOOM --> TRANSFORM
    
    VP --> WORLD
    VP --> ZOOM
```

The viewport system translates 3D world coordinates to 2D screen coordinates and manages the rendering pipeline that draws the game world.

Sources: [src/openrct2/interface/Viewport.cpp:95-227](), [src/openrct2/interface/Viewport.h:1-341]()

### Viewport Creation and Focus

```mermaid
graph LR
    CREATE["ViewportCreate()"]
    WINDOW["WindowBase"]
    VP["Viewport"]
    FOCUS["Focus::GetPos()"]
    
    subgraph "Focus Types"
        COORD["CoordinateFocus"]
        ENTITY["EntityFocus"]
    end
    
    CREATE --> WINDOW
    WINDOW --> VP
    VP --> FOCUS
    FOCUS --> COORD
    FOCUS --> ENTITY
    
    VP --> RENDER["Viewport Rendering"]
    RENDER --> PAINT["Paint Operations"]
```

Viewports can focus on either fixed coordinates or dynamic entities, allowing the camera to follow moving objects or stay fixed on specific locations.

Sources: [src/openrct2/interface/Viewport.cpp:182-227](), [src/openrct2/interface/Viewport.cpp:141-163]()

## Input and Interaction System

The UI system handles various forms of user input including mouse interactions, keyboard input, and tool operations.

### Input Processing Flow

```mermaid
graph TB
    subgraph "Input Sources"
        MOUSE["Mouse Events"]
        KEYBOARD["Keyboard Events"]
        TOOL["Tool Events"]
    end
    
    subgraph "Input Manager"
        INPUTMGR["InputManager"]
        MOUSEINPUT["MouseInput"]
        SHORTCUT["ShortcutManager"]
    end
    
    subgraph "Window Events"
        ONCLICK["OnMouseUp()"]
        ONDOWN["OnMouseDown()"]
        ONDRAG["OnMouseDrag()"]
        ONKEY["OnKeyDown()"]
        ONTOOL["OnToolUpdate()"]
    end
    
    subgraph "Widget Events"
        WCLICK["Widget Click"]
        WDRAG["Widget Drag"]
        WHOVER["Widget Hover"]
        WFOCUS["Widget Focus"]
    end
    
    MOUSE --> INPUTMGR
    KEYBOARD --> INPUTMGR
    TOOL --> INPUTMGR
    
    INPUTMGR --> MOUSEINPUT
    INPUTMGR --> SHORTCUT
    
    MOUSEINPUT --> ONCLICK
    MOUSEINPUT --> ONDOWN
    MOUSEINPUT --> ONDRAG
    SHORTCUT --> ONKEY
    TOOL --> ONTOOL
    
    ONCLICK --> WCLICK
    ONDRAG --> WDRAG
    MOUSEINPUT --> WHOVER
    ONKEY --> WFOCUS
```

Input events flow from the operating system through the input manager to specific window and widget event handlers.

Sources: [src/openrct2-ui/input/MouseInput.cpp:10-71](), [src/openrct2-ui/windows/TopToolbar.cpp:302-383]()

### Tool System

```mermaid
graph TB
    TOOLSET["ToolSet()"]
    CURRENT["gCurrentToolId"]
    WIDGET["gCurrentToolWidget"]
    
    subgraph "Tool Types"
        ARROW["Tool::arrow"]
        PICKER["Tool::picker"]
        CROSSHAIR["Tool::crosshair"]
        BULLDOZER["Tool::bulldozer"]
        PAINT["Tool::paintDown"]
    end
    
    subgraph "Tool Events"
        UPDATE["OnToolUpdate()"]
        DOWN["OnToolDown()"]
        DRAG["OnToolDrag()"]
        UP["OnToolUp()"]
        ABORT["OnToolAbort()"]
    end
    
    TOOLSET --> CURRENT
    TOOLSET --> WIDGET
    
    CURRENT --> ARROW
    CURRENT --> PICKER
    CURRENT --> CROSSHAIR
    CURRENT --> BULLDOZER
    CURRENT --> PAINT
    
    CURRENT --> UPDATE
    CURRENT --> DOWN
    CURRENT --> DRAG
    CURRENT --> UP
    CURRENT --> ABORT
```

The tool system manages different interaction modes, allowing users to perform various operations like placing objects, demolishing structures, or picking colors.

Sources: [src/openrct2/interface/Window.h:249-263](), [src/openrct2-ui/windows/TopToolbar.cpp:541-585]()

## Window Types and Functionality

OpenRCT2 includes numerous specialized window types, each serving specific game functions.

### Major Window Categories

```mermaid
graph TB
    subgraph "Main Interface"
        MAIN["MainWindow"]
        TOOLBAR["TopToolbar"]
        BOTTOM["BottomToolbar"]
    end
    
    subgraph "Game Management"
        RIDE["RideWindow"]
        PARK["ParkWindow"]
        FINANCE["FinancesWindow"]
        RESEARCH["ResearchWindow"]
    end
    
    subgraph "Entity Management"
        GUEST["GuestWindow"]
        STAFF["StaffWindow"]
        GUESTLIST["GuestListWindow"]
        STAFFLIST["StaffListWindow"]
    end
    
    subgraph "Construction"
        NEWRIDE["NewRideWindow"]
        CONSTRUCTION["RideConstructionWindow"]
        SCENERY["SceneryWindow"]
        FOOTPATH["FootpathWindow"]
    end
    
    subgraph "Tools and Utilities"
        MAP["MapWindow"]
        TILE["TileInspectorWindow"]
        LOADSAVE["LoadSaveWindow"]
        OPTIONS["OptionsWindow"]
    end
    
    MAIN --> TOOLBAR
    MAIN --> BOTTOM
```

Each window type implements specific functionality for managing different aspects of the game, from individual rides to park-wide finances.

Sources: [src/openrct2-ui/WindowManager.cpp:61-150](), [src/openrct2-ui/windows/Ride.cpp:80-101]()

### Window Communication via Intent System

```mermaid
graph LR
    SENDER["Source Window"]
    INTENT["Intent"]
    BROADCAST["ContextBroadcastIntent()"]
    RECEIVER["Target Window"]
    
    subgraph "Intent Types"
        REFRESH["INTENT_ACTION_REFRESH"]
        UPDATE["INTENT_ACTION_UPDATE"]
        CLOSE["INTENT_ACTION_CLOSE"]
        NAVIGATE["INTENT_ACTION_NAVIGATE"]
    end
    
    SENDER --> INTENT
    INTENT --> BROADCAST
    BROADCAST --> RECEIVER
    
    INTENT --> REFRESH
    INTENT --> UPDATE
    INTENT --> CLOSE
    INTENT --> NAVIGATE
    
    RECEIVER --> ACTION["Action Handler"]
```

The Intent system provides a decoupled communication mechanism between windows, allowing them to trigger actions in other parts of the UI without direct references.

Sources: [src/openrct2-ui/windows/EditorObjectSelection.cpp:333-339](), [src/openrct2/windows/Intent.h:1-50]()

## Rendering and Drawing

The UI system includes sophisticated rendering capabilities for both 2D UI elements and 3D world display.

### Drawing System Architecture

```mermaid
graph TB
    subgraph "Drawing Engine"
        ENGINE["IDrawingEngine"]
        CONTEXT["DrawingContext"]
        TARGET["RenderTarget"]
    end
    
    subgraph "Paint System"
        PAINT["Paint Session"]
        PAINTJOB["Paint Job"]
        COLUMNS["Paint Columns"]
        POOL["JobPool"]
    end
    
    subgraph "Rendering Elements"
        SPRITE["Sprite Rendering"]
        TEXT["Text Rendering"]
        SHAPE["Shape Drawing"]
        CLIP["Clipping"]
    end
    
    ENGINE --> CONTEXT
    CONTEXT --> TARGET
    
    TARGET --> PAINT
    PAINT --> PAINTJOB
    PAINTJOB --> COLUMNS
    COLUMNS --> POOL
    
    PAINT --> SPRITE
    PAINT --> TEXT
    PAINT --> SHAPE
    PAINT --> CLIP
```

The drawing system uses a multi-threaded paint system for complex 3D rendering while providing simpler 2D drawing functions for UI elements.

Sources: [src/openrct2/interface/Viewport.cpp:71-83](), [src/openrct2/interface/Viewport.cpp:82-88]()

### UI-Specific Window Management

```mermaid
graph TB
    WM["WindowManager::UpdateMouseWheel()"]
    INPUT["Input Processing"]
    WINDOW["Window Focus"]
    SCROLL["Scroll Handling"]
    
    subgraph "Window State Management"
        VISIBLE["Window Visibility"]
        ZORDER["Z-Order Management"]
        OVERLAP["Overlap Detection"]
        DIRTY["Dirty Region Tracking"]
    end
    
    WM --> INPUT
    INPUT --> WINDOW
    WINDOW --> SCROLL
    
    WINDOW --> VISIBLE
    WINDOW --> ZORDER
    VISIBLE --> OVERLAP
    OVERLAP --> DIRTY
```

The window manager maintains window state including visibility, z-ordering, and dirty region tracking for efficient rendering.

Sources: [src/openrct2/interface/Window.cpp:125-197](), [src/openrct2-ui/WindowManager.cpp:193-195]()

---

# Page: Window Management

# Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/WindowManager.cpp
- src/openrct2-ui/input/MouseInput.cpp
- src/openrct2-ui/interface/Widget.cpp
- src/openrct2-ui/interface/Window.cpp
- src/openrct2-ui/interface/Window.h
- src/openrct2-ui/scripting/CustomListView.cpp
- src/openrct2-ui/scripting/CustomListView.h
- src/openrct2-ui/scripting/CustomMenu.cpp
- src/openrct2-ui/scripting/CustomMenu.h
- src/openrct2-ui/scripting/CustomWindow.cpp
- src/openrct2-ui/scripting/CustomWindow.h
- src/openrct2-ui/scripting/ScUi.hpp
- src/openrct2-ui/scripting/ScWidget.hpp
- src/openrct2-ui/scripting/ScWindow.hpp
- src/openrct2-ui/scripting/UiExtensions.cpp
- src/openrct2/drawing/LightFX.cpp
- src/openrct2/drawing/LightFX.h
- src/openrct2/interface/Viewport.cpp
- src/openrct2/interface/Viewport.h
- src/openrct2/interface/Widget.h
- src/openrct2/interface/Window.cpp
- src/openrct2/interface/Window.h
- src/openrct2/ui/DummyWindowManager.cpp
- src/openrct2/ui/WindowManager.h
- src/openrct2/windows/Intent.cpp
- src/openrct2/windows/Intent.h

</details>



The Window Management system in OpenRCT2 handles the creation, lifecycle, coordination, and interaction of all user interface windows throughout the application. This includes game windows (like ride management, park information), editor windows, dialogs, and custom script-created windows.

For information about the rendering and visual aspects of the UI system, see [UI System](#3). For details about viewport rendering specifically, see [Viewport and Rendering](#3.2).

## Architecture Overview

The window management system follows a centralized coordinator pattern where `IWindowManager` implementations handle window creation and lifecycle, while individual windows manage their own state and drawing through inheritance from `WindowBase`.

```mermaid
graph TB
    subgraph "Window Management Core"
        WM["WindowManager"]
        IWM["IWindowManager Interface"]
        WB["WindowBase"]
        W["Window"]
    end
    
    subgraph "Communication"
        INT["Intent System"]
        BC["BroadcastIntent"]
        OI["OpenIntent"]
    end
    
    subgraph "UI Components"
        WID["Widget System"]
        VP["Viewport"]
        SCR["ScrollArea"]
    end
    
    subgraph "Input Processing"
        MI["MouseInput"]
        GHI["GameHandleInput"]
        WAW["WindowAllWheelInput"]
    end
    
    subgraph "Window Types"
        GW["Game Windows<br/>(Ride, Finance, etc)"]
        CW["Custom Windows<br/>(Script-based)"]
        DW["Dialog Windows<br/>(Error, Save, etc)"]
    end
    
    WM --> IWM
    IWM --> WB
    WB --> W
    
    WM --> INT
    INT --> BC
    INT --> OI
    
    W --> WID
    W --> VP
    W --> SCR
    
    MI --> GHI
    GHI --> WAW
    WAW --> W
    
    WM --> GW
    WM --> CW
    WM --> DW
    
    INT --> GW
    INT --> CW
    INT --> DW
```

Sources: [src/openrct2-ui/WindowManager.cpp:52-1067](), [src/openrct2/ui/WindowManager.h:26-150](), [src/openrct2/interface/Window.h:36-340]()

## Core Components

### WindowManager

The `WindowManager` class serves as the central coordinator for all window operations. It implements the `IWindowManager` interface and provides the primary API for window creation, destruction, and coordination.

```mermaid
graph LR
    subgraph "WindowManager Core Methods"
        OW["OpenWindow(WindowClass)"]
        OV["OpenView(uint8_t)"]
        OD["OpenDetails(type, id)"]
        OI["OpenIntent(Intent*)"]
        SE["ShowError(...)"]
        BI["BroadcastIntent(Intent)"]
    end
    
    subgraph "Window Discovery"
        FB["FindByClass(WindowClass)"]
        FN["FindByNumber(class, number)"]
        FP["FindFromPoint(coords)"]
        FW["FindWidgetFromPoint(window, coords)"]
    end
    
    subgraph "Window Operations"
        BF["BringToFront(window)"]
        C["Close(window)"]
        CS["CloseSurplus(limit, except)"]
        I["Invalidate methods"]
    end
    
    OW --> FB
    OV --> FB
    OD --> FN
    OI --> FP
    
    FB --> BF
    FN --> BF
    FP --> C
    FW --> I
```

Key responsibilities include:
- **Window Creation**: Factory methods for different window types via `OpenWindow()`, `OpenView()`, and `OpenDetails()`
- **Intent Handling**: Processing `Intent` objects to open windows with specific parameters via `OpenIntent()`
- **Window Discovery**: Finding windows by class, number, or screen coordinates
- **Focus Management**: Bringing windows to front and managing window order
- **Cleanup**: Closing windows when limits are exceeded or on shutdown

Sources: [src/openrct2-ui/WindowManager.cpp:55-394](), [src/openrct2/ui/WindowManager.h:30-150]()

### WindowBase and Window Classes

The window hierarchy provides the foundation for all UI windows in OpenRCT2:

```mermaid
graph TB
    subgraph "Window Class Hierarchy"
        WB["WindowBase<br/>Base abstract class"]
        W["Window<br/>Standard implementation"]
        CW["CustomWindow<br/>Script-created windows"]
    end
    
    subgraph "Core Window Properties"
        WC["classification: WindowClass"]
        WN["number: rct_windownumber"]
        WP["windowPos: ScreenCoordsXY"]
        WS["width, height: int32_t"]
        WF["flags: WindowFlags"]
        WID["widgets: vector<Widget>"]
        VP["viewport: Viewport*"]
    end
    
    subgraph "Lifecycle Methods"
        OO["OnOpen()"]
        OC["OnClose()"]
        OU["OnUpdate()"]
        OPU["OnPeriodicUpdate()"]
        OD["OnDraw(RenderTarget)"]
        ODW["OnDrawWidget(index, rt)"]
    end
    
    subgraph "Event Handlers"
        OMU["OnMouseUp(widgetIndex)"]
        OMD["OnMouseDown(widgetIndex)"]
        OKD["OnKeyDown(key)"]
        OTU["OnToolUp(widgetIndex, coords)"]
        OTD["OnToolDrag(widgetIndex, coords)"]
    end
    
    WB --> W
    WB --> CW
    
    WB --> WC
    WB --> WN
    WB --> WP
    WB --> WS
    WB --> WF
    WB --> WID
    WB --> VP
    
    W --> OO
    W --> OC
    W --> OU
    W --> OPU
    W --> OD
    W --> ODW
    
    W --> OMU
    W --> OMD
    W --> OKD
    W --> OTU
    W --> OTD
```

The `WindowBase` class defines the interface and common data for all windows, while `Window` provides the standard implementation. Each window has a unique identification through its `classification` and `number` pair.

Sources: [src/openrct2/interface/Window.h:36-340](), [src/openrct2-ui/interface/Window.h:21-51](), [src/openrct2/interface/Window.cpp:36-1065]()

### Intent System

The Intent system provides a decoupled communication mechanism for window operations and inter-window messaging:

```mermaid
graph LR
    subgraph "Intent Types"
        WCI["WindowClass Intent<br/>Open specific window type"]
        WDI["WindowDetail Intent<br/>Open detail window"]
        IAI["IntentAction Intent<br/>Broadcast action"]
    end
    
    subgraph "Intent Data"
        ID["IntentDataStorage<br/>Key-value pairs"]
        PI["PutExtra(key, value)"]
        GE["GetExtra(key)"]
    end
    
    subgraph "Intent Processing"
        OI["OpenIntent(Intent*)"]
        BI["BroadcastIntent(Intent)"]
        IH["Intent Handlers<br/>in target windows"]
    end
    
    WCI --> ID
    WDI --> ID
    IAI --> ID
    
    ID --> PI
    ID --> GE
    
    OI --> IH
    BI --> IH
    
    PI --> OI
    GE --> BI
```

Intents encapsulate:
- **Target Information**: Window class, detail type, or action to perform
- **Parameters**: Extra data needed for the operation stored as key-value pairs
- **Type Safety**: Template methods for strongly-typed extra data access

Common intent actions include `INTENT_ACTION_REFRESH_RIDE_LIST`, `INTENT_ACTION_UPDATE_CASH`, and `INTENT_ACTION_INVALIDATE_VEHICLE_WINDOW`.

Sources: [src/openrct2/windows/Intent.h:22-140](), [src/openrct2/windows/Intent.cpp:19-95](), [src/openrct2-ui/WindowManager.cpp:396-567]()

## Window Lifecycle Management

The window system manages window lifecycle through several key phases:

```mermaid
graph TD
    subgraph "Window Creation"
        CR["Create Request<br/>(OpenWindow, Intent, etc)"]
        WF["WindowManager Factory"]
        WC["Window Constructor"]
        OO["OnOpen() Callback"]
        AL["Add to g_window_list"]
    end
    
    subgraph "Window Updates"
        UT["Update Tick"]
        DU["WindowDispatchUpdateAll()"]
        WU["Window.OnUpdate()"]
        PU["Periodic Updates<br/>(every 40 ticks)"]
        UV["UpdateAllViewports()"]
    end
    
    subgraph "Window Rendering"
        DR["Draw Request"]
        WDA["WindowDrawAll()"]
        WD["Window.OnDraw()"]
        WDW["Window.OnDrawWidget()"]
        VR["Viewport Rendering"]
    end
    
    subgraph "Window Destruction"
        CD["Close Request"]
        DF["Set WF_DEAD flag"]
        OC["OnClose() Callback"]
        RM["Remove from list<br/>(WindowUpdateAll)"]
        CL["Cleanup Resources"]
    end
    
    CR --> WF
    WF --> WC
    WC --> OO
    OO --> AL
    
    UT --> DU
    DU --> WU
    WU --> PU
    PU --> UV
    
    DR --> WDA
    WDA --> WD
    WD --> WDW
    WDW --> VR
    
    CD --> DF
    DF --> OC
    OC --> RM
    RM --> CL
```

### Window Collection Management

Windows are managed in the global `g_window_list` vector, with iteration and cleanup handled by utility functions:

- `WindowVisitEach()`: Safely iterates over all non-dead windows
- `WindowUpdateAll()`: Performs cleanup of dead windows and periodic updates
- `WindowGetIterator()`: Finds iterator position for a specific window

Sources: [src/openrct2/interface/Window.cpp:77-203](), [src/openrct2/interface/Window.cpp:166-197]()

## Input Processing and Event Handling

The window system processes user input through a layered approach that handles mouse and keyboard events:

```mermaid
graph TD
    subgraph "Input Entry Points"
        GHI["GameHandleInput()"]
        WAW["WindowAllWheelInput()"]
        II["InputManager events"]
    end
    
    subgraph "Input State Management"
        IST["_inputState enum"]
        ISN["InputState::Normal"]
        ISW["InputState::WidgetPressed"]
        ISP["InputState::PositioningWindow"]
        ISV["InputState::ViewportRight"]
        ISD["InputState::DropdownActive"]
    end
    
    subgraph "Input Processing"
        GHIM["GameHandleInputMouse()"]
        FP["FindFromPoint()"]
        FW["FindWidgetFromPoint()"]
        IWL["InputWidgetLeft()"]
        IWO["InputWidgetOver()"]
    end
    
    subgraph "Window Event Dispatch"
        OMU["OnMouseUp()"]
        OMD["OnMouseDown()"]
        OTU["OnToolUp()"]
        OTD["OnToolDrag()"]
        OKD["OnKeyDown()"]
    end
    
    GHI --> IST
    WAW --> IST
    II --> IST
    
    IST --> ISN
    IST --> ISW
    IST --> ISP
    IST --> ISV
    IST --> ISD
    
    ISN --> GHIM
    ISW --> GHIM
    GHIM --> FP
    FP --> FW
    FW --> IWL
    FW --> IWO
    
    IWL --> OMU
    IWL --> OMD
    IWO --> OTU
    IWO --> OTD
    IWO --> OKD
```

### Input State Machine

The input system maintains state through `_inputState` to handle different interaction modes:

- **Normal**: Standard mouse-over and click handling
- **WidgetPressed**: Button press feedback and drag initiation
- **PositioningWindow**: Window dragging operations
- **ViewportRight**: Viewport panning and interaction
- **DropdownActive**: Dropdown menu interaction

Sources: [src/openrct2-ui/input/MouseInput.cpp:114-140](), [src/openrct2-ui/input/MouseInput.cpp:282-437]()

## Widget System Integration

Windows contain and manage widgets through the widget system:

| Widget Type | Purpose | Event Handling |
|-------------|---------|----------------|
| `WidgetType::button` | Clickable buttons | `OnMouseUp()` |
| `WidgetType::scroll` | Scrollable content areas | Scroll event processing |
| `WidgetType::viewport` | 3D world views | Viewport interaction |
| `WidgetType::spinner` | Numeric input controls | Increment/decrement events |
| `WidgetType::dropdown` | Selection menus | Selection change events |
| `WidgetType::textBox` | Text input fields | Text change events |

Widget interaction is processed through:
- `WindowGetScrollDataIndex()`: Maps widget to scroll area index
- `widgetIsPressed()`, `widgetIsDisabled()`: State checking functions  
- `InvalidateWidget()`: Forces widget redraw

Sources: [src/openrct2/interface/Window.cpp:222-234](), [src/openrct2-ui/interface/Widget.cpp:58-128]()

## Custom Windows and Scripting

The scripting system allows plugins to create custom windows through the JavaScript API:

```mermaid
graph LR
    subgraph "Script Window Creation"
        JS["JavaScript Plugin"]
        CWD["CustomWindowDesc"]
        CWI["CustomWindowInfo"]
        CW["CustomWindow class"]
    end
    
    subgraph "Custom Widget System"
        CWG["CustomWidgetDesc"]
        WID["Standard Widget"]
        CLV["CustomListView"]
        CVP["Custom Viewport"]
    end
    
    subgraph "Event Handling"
        DV["DukValue callbacks"]
        EH["Event Handlers<br/>(onClick, onChange, etc)"]
        SE["ScriptEngine execution"]
    end
    
    JS --> CWD
    CWD --> CWI
    CWI --> CW
    
    CWD --> CWG
    CWG --> WID
    CWG --> CLV
    CWG --> CVP
    
    CW --> DV
    DV --> EH
    EH --> SE
```

### Script Window Architecture

Custom windows are created through:
- `CustomWindowDesc::FromDukValue()`: Converts JavaScript window definition to C++ structure
- `CustomWidgetDesc::FromDukValue()`: Converts widget definitions
- `InvokeEventHandler()`: Executes JavaScript callbacks for window events

Custom windows support all standard widgets plus script-specific features like custom drawing callbacks and listview components.

Sources: [src/openrct2-ui/scripting/CustomWindow.cpp:252-341](), [src/openrct2-ui/scripting/CustomWindow.cpp:396-1080]()

## Integration Points

The window management system integrates with several other core systems:

| System | Integration Point | Purpose |
|--------|------------------|---------|
| **Game State** | Window updates and invalidation | Reflect game state changes in UI |
| **Viewport System** | `WindowBase::viewport` member | Embed 3D world views in windows |
| **Drawing Engine** | `OnDraw()` and rendering pipeline | Window and widget rendering |
| **Input System** | Mouse and keyboard event routing | User interaction processing |
| **Audio System** | Window audio exclusivity | Manage audio focus for windows |
| **Config System** | Window positioning and preferences | Persist window settings |
| **Scripting Engine** | Custom window creation | Plugin-defined UI components |

The window system serves as the primary interface layer between the game logic and user interaction, coordinating updates from the game state to the visual representation and routing user input back to appropriate game systems.

Sources: [src/openrct2/interface/Window.cpp:109-123](), [src/openrct2-ui/WindowManager.cpp:502-567](), [src/openrct2/interface/Viewport.cpp:607-708]()

---

# Page: Viewport and Rendering

# Viewport and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/input/MouseInput.cpp
- src/openrct2-ui/interface/Widget.cpp
- src/openrct2-ui/interface/Window.cpp
- src/openrct2-ui/interface/Window.h
- src/openrct2-ui/scripting/CustomListView.cpp
- src/openrct2-ui/scripting/CustomListView.h
- src/openrct2-ui/scripting/CustomMenu.cpp
- src/openrct2-ui/scripting/CustomMenu.h
- src/openrct2-ui/scripting/CustomWindow.cpp
- src/openrct2-ui/scripting/CustomWindow.h
- src/openrct2-ui/scripting/ScUi.hpp
- src/openrct2-ui/scripting/ScWidget.hpp
- src/openrct2-ui/scripting/ScWindow.hpp
- src/openrct2-ui/scripting/UiExtensions.cpp
- src/openrct2/drawing/LightFX.cpp
- src/openrct2/drawing/LightFX.h
- src/openrct2/interface/Viewport.cpp
- src/openrct2/interface/Viewport.h
- src/openrct2/interface/Widget.h
- src/openrct2/interface/Window.cpp
- src/openrct2/interface/Window.h
- src/openrct2/paint/Paint.Entity.cpp
- src/openrct2/paint/Paint.cpp
- src/openrct2/paint/Paint.h
- src/openrct2/paint/PaintHelpers.cpp
- src/openrct2/paint/Painter.cpp
- src/openrct2/paint/Painter.h
- src/openrct2/paint/tile_element/Paint.Banner.cpp
- src/openrct2/paint/tile_element/Paint.Entrance.cpp
- src/openrct2/paint/tile_element/Paint.LargeScenery.cpp
- src/openrct2/paint/tile_element/Paint.Path.cpp
- src/openrct2/paint/tile_element/Paint.SmallScenery.cpp
- src/openrct2/paint/tile_element/Paint.Surface.cpp
- src/openrct2/paint/tile_element/Paint.TileElement.cpp
- src/openrct2/paint/tile_element/Paint.Wall.cpp
- src/openrct2/ride/TrackPaint.cpp
- src/openrct2/ride/TrackPaint.h

</details>



This page documents the viewport and rendering systems in OpenRCT2, which are responsible for transforming the game's 3D world into a 2D isometric view on the screen. The viewport system manages what part of the world is visible, while the rendering pipeline handles drawing all visible game elements in the correct order.

For information about user interface drawing outside of the game world, see [UI System](#2).

## Overview

The viewport and rendering system serves several key purposes:

1. Defining visible areas of the game world (viewports)
2. Converting 3D world coordinates to 2D screen coordinates
3. Determining which game elements need to be drawn
4. Sorting elements to achieve proper visual layering (z-ordering)
5. Rendering game elements as images on the screen

```mermaid
flowchart TD
    subgraph "Viewport System"
        Viewport["Viewport\nManages view position/zoom"]
        ViewportTransform["Coordinate Transformation\n3D → 2D"]
        ViewportFlags["Visibility Flags\nControls what's visible"]
    end

    subgraph "Rendering Pipeline"
        PaintSession["PaintSession\nManages rendering state"]
        Generate["Generate Paint Entries\nCollect visible elements"]
        Arrange["Arrange Paint Entries\nSort by depth"]
        Draw["Draw Paint Entries\nRender to screen"]
    end

    subgraph "Element Painters"
        SurfacePainter["Surface Painter"]
        PathPainter["Path Painter"]
        SceneryPainter["Scenery Painter"]
        TrackPainter["Track Painter"]
        EntityPainter["Entity Painter"]
    end

    Window --> Viewport
    Viewport --> ViewportTransform
    Viewport --> ViewportFlags
    Viewport --> PaintSession
    PaintSession --> Generate
    Generate --> SurfacePainter
    Generate --> PathPainter
    Generate --> SceneryPainter
    Generate --> TrackPainter
    Generate --> EntityPainter
    Generate --> Arrange
    Arrange --> Draw
    Draw --> Screen["Screen Output"]
```

Sources: [src/openrct2/interface/Viewport.cpp:924-985](), [src/openrct2/paint/Paint.cpp:977-1078]()

## Viewport System

### Viewport Structure

The viewport defines a view into the game world. Each viewport is owned by a window and contains properties that determine what part of the world is visible and how it should be displayed.

```mermaid
classDiagram
    class Viewport {
        +ScreenCoordsXY pos
        +ScreenCoordsXY viewPos
        +int32_t width
        +int32_t height
        +uint32_t flags
        +ZoomLevel zoom
        +uint8_t rotation
        +ViewWidth()
        +ViewHeight()
        +Contains()
        +ContainsScreen()
    }

    class WindowBase {
        +Viewport* viewport
        +ScreenCoordsXY savedViewPos
        +EntityId viewport_target_sprite
        +EntityId viewport_smart_follow_sprite
        +Focus focus
    }

    WindowBase --> Viewport : owns
```

The main components of a viewport are:

- **pos**: Position of the viewport on the screen
- **viewPos**: Position in the world that the viewport is showing (top-left corner)
- **width/height**: Dimensions of the viewport in screen pixels
- **zoom**: Current zoom level (affects how much of the world is visible)
- **rotation**: Current rotation (0-3, counter-clockwise)
- **flags**: Display options controlling visibility of elements

Sources: [src/openrct2/interface/Viewport.h:32-71]()

### Viewport Creation and Management

Viewports are created as part of windows and are managed through several key functions:

```c
void ViewportCreate(WindowBase* w, const ScreenCoordsXY& screenCoords, int32_t width, int32_t height, const Focus& focus);
void ViewportRemove(Viewport* viewport);
void ViewportUpdatePosition(WindowBase* window);
void ViewportRotate(int32_t direction);
```

The `Focus` class determines what the viewport should center on, which could be either fixed map coordinates or a moving entity (like a peep or vehicle).

Sources: [src/openrct2/interface/Viewport.cpp:182-226](), [src/openrct2/interface/Viewport.cpp:600-699](), [src/openrct2/interface/Viewport.cpp:842-897]()

### Coordinate Transformation

A key function of the viewport system is converting between different coordinate spaces:

1. **3D World Coordinates**: The game's internal 3D coordinate system (x, y, z)
2. **2D Screen Coordinates**: The 2D pixel coordinates on the user's screen

The main transformation function is `Translate3DTo2DWithZ` which projects 3D world coordinates to 2D screen coordinates using an isometric projection.

```mermaid
flowchart LR
    World3D["3D World Coordinates\n(x, y, z)"] --> Transform["Translate3DTo2DWithZ()"]
    Transform --> Screen2D["2D Screen Coordinates\n(screenX, screenY)"]
    
    subgraph "Isometric Transformation"
        direction--> Transform
        rotation --> Transform
    end
```

Sources: [src/openrct2/interface/Viewport.cpp:125-139]()

### Viewport Flags

Viewports have numerous flags that control what elements are visible. These flags can be used to show/hide various game elements or change how they're rendered.

| Flag | Purpose |
|------|---------|
| VIEWPORT_FLAG_UNDERGROUND_INSIDE | Show underground view |
| VIEWPORT_FLAG_HIDE_BASE | Hide the base of scenery elements |
| VIEWPORT_FLAG_HIDE_VERTICAL | Hide vertical scenery elements |
| VIEWPORT_FLAG_LAND_OWNERSHIP | Show land ownership |
| VIEWPORT_FLAG_HIDE_RIDES | Hide all rides |
| VIEWPORT_FLAG_HIDE_SCENERY | Hide all scenery |
| VIEWPORT_FLAG_HIDE_PATHS | Hide all paths |
| VIEWPORT_FLAG_HIDE_VEHICLES | Hide all vehicles |
| VIEWPORT_FLAG_CLIP_VIEW | Enable clipping view |
| VIEWPORT_FLAG_HIGHLIGHT_PATH_ISSUES | Highlight path issues |

Sources: [src/openrct2/interface/Viewport.h:76-117]()

## Rendering Pipeline

The rendering pipeline is responsible for drawing the game world to the screen. It works with the viewport system to determine what needs to be drawn and in what order.

### Paint Session

The painting process is managed by the `PaintSession` class, which holds the state needed for rendering. It keeps track of all elements to be painted, their positions, and other relevant data.

```mermaid
classDiagram
    class PaintSession {
        +DrawPixelInfo DPI
        +PaintStruct* PaintHead
        +PaintStruct* Quadrants[]
        +CoordsXY SpritePosition
        +CoordsXY MapPosition
        +uint32_t ViewFlags
        +uint8_t CurrentRotation
        +ViewportInteractionItem InteractionType
        +TileElement* CurrentlyDrawnTileElement
        +EntityBase* CurrentlyDrawnEntity
    }

    class PaintStruct {
        +PaintStructBoundBox Bounds
        +ImageId image_id
        +ScreenCoordsXY ScreenPos
        +CoordsXY MapPos
        +ViewportInteractionItem InteractionItem
        +uint16_t QuadrantIndex
        +uint8_t SortFlags
        +PaintStruct* NextQuadrantEntry
        +PaintStruct* Children
        +AttachedPaintStruct* Attached
    }

    PaintSession --> PaintStruct : contains
```

Sources: [src/openrct2/paint/Paint.h:123-160](), [src/openrct2/paint/Paint.h:51-65]()

### Paint Generation

The paint generation phase is responsible for identifying which elements need to be drawn based on what's visible in the viewport. This process starts with `PaintSessionGenerate` and involves traversing the map tiles visible in the viewport.

```mermaid
flowchart TD
    ViewportRender["ViewportRender()"] --> ViewportPaint["ViewportPaint()"]
    ViewportPaint --> PaintSessionGenerate["PaintSessionGenerate()"]
    PaintSessionGenerate --> TileElementPaintSetup["TileElementPaintSetup()"]
    PaintSessionGenerate --> EntityPaintSetup["EntityPaintSetup()"]
    
    TileElementPaintSetup --> SurfaceElementPaint["Paint_Surface()"]
    TileElementPaintSetup --> PathElementPaint["Paint_Path()"]
    TileElementPaintSetup --> TrackElementPaint["Paint_Track()"]
    TileElementPaintSetup --> SceneryElementPaint["Paint_Scenery()"]
    TileElementPaintSetup --> WallElementPaint["Paint_Wall()"]
    TileElementPaintSetup --> EntranceElementPaint["Paint_Entrance()"]
    
    EntityPaintSetup --> PeepPaint["PaintPeep()"]
    EntityPaintSetup --> VehiclePaint["PaintVehicle()"]
    EntityPaintSetup --> EffectsPaint["PaintEffects()"]
```

For each visible tile, the system creates `PaintStruct` entries representing the elements to be drawn. These entries include information like the image to draw, its position, and bounding box for depth sorting.

Sources: [src/openrct2/paint/Paint.cpp:315-332](), [src/openrct2/interface/Viewport.cpp:977-985]()

### Quadrant System and Z-Ordering

The game uses a quadrant-based system for organizing paint entries, which helps with z-ordering to ensure elements are drawn in the correct visual order.

```mermaid
flowchart TD
    PaintSessionGenerate --> AddToQuadrant["PaintSessionAddPSToQuadrant()"]
    AddToQuadrant --> Quadrants["Quadrants array"]
    
    PaintSessionArrange["PaintSessionArrange()"] --> LinkQuadrants["PaintStructsLinkQuadrants()"]
    LinkQuadrants --> SortQuadrants["PaintStructsSortQuadrantLegacy()"]
    
    SortQuadrants --> CheckBoundingBox["CheckBoundingBox()"]
    CheckBoundingBox --> ReorderEntries["Reorder Paint Entries"]
    
    ReorderEntries --> PaintHead["Final PaintHead linked list"]
```

The quadrant system divides the map into sections, and paint entries are assigned to quadrants based on their position. Within each quadrant, entries are sorted based on their bounding boxes to create a properly ordered linked list.

Sources: [src/openrct2/paint/Paint.cpp:87-101](), [src/openrct2/paint/Paint.cpp:380-600](), [src/openrct2/paint/Paint.cpp:626-652]()

### Drawing Process

After paint entries are generated and arranged, they are drawn to the screen using the `PaintDrawStructs` function. This function traverses the linked list of paint entries and renders each one in order.

```mermaid
flowchart TD
    PaintDrawStructs["PaintDrawStructs()"] --> TraversePaintList["Traverse Paint List"]
    TraversePaintList --> PaintDrawStruct["PaintDrawStruct() for each entry"]
    PaintDrawStruct --> DrawImage["GfxDrawSprite()"]
    PaintDrawStruct --> DrawChildren["Draw Children"]
    PaintDrawStruct --> DrawAttached["Draw Attached Structures"]
```

The drawing process also handles special cases like masked sprites, text, and special effects.

Sources: [src/openrct2/paint/Paint.cpp:743-751](), [src/openrct2/interface/Viewport.cpp:923-1078]()

## Element Painting

Each type of game element has its own painting logic to handle its unique rendering requirements.

### Surface Elements

Surface elements represent the terrain of the map and are painted by the `Paint_Surface` function. This includes rendering the ground texture, edges, corners, and any surface-level decorations.

```mermaid
flowchart TD
    Paint_Surface["Paint_Surface()"] --> DetermineTileType["Determine Tile Type"]
    DetermineTileType --> PaintSurfacePattern["Paint Surface Pattern"]
    DetermineTileType --> SmoothEdges["Smooth Terrain Edges"]
    DetermineTileType --> AddGridOverlay["Add Grid Overlay (if enabled)"]
    DetermineTileType --> AddPathPainting["Add Path (if exists)"]
    DetermineTileType --> AddSurfaceEffects["Add Surface Effects"]
```

Surface painting involves complex logic for terrain edges, corners, and smoothing between different terrain types.

Sources: [src/openrct2/paint/tile_element/Paint.Surface.cpp:1107-1764]()

### Path Elements

Path elements represent footpaths, queues, and bridges. They are painted by the `Paint_Path` function, which handles different path types, railings, additions (like benches or lamps), and queue banners.

```mermaid
flowchart TD
    Paint_Path["Paint_Path()"] --> LoadPathObjects["Load Path Objects"]
    LoadPathObjects --> GetPathPaintInfo["Get Path Paint Info"]
    GetPathPaintInfo --> PathIsSloped{"Is Path Sloped?"}
    
    PathIsSloped -->|Yes| PaintSlopedPath["Paint Sloped Path"]
    PathIsSloped -->|No| PaintFlatPath["Paint Flat Path"]
    
    PaintSlopedPath --> AddRailings["Add Railings"]
    PaintFlatPath --> AddRailings
    
    AddRailings --> PathHasAddition{"Has Path Addition?"}
    PathHasAddition -->|Yes| PaintPathAddition["Paint Path Addition"]
    
    PathHasAddition --> PathIsQueue{"Is Queue?"}
    PathIsQueue -->|Yes| PaintQueueBanner["Paint Queue Banner"]
```

Path painting is particularly complex due to the variety of path types, styles, and additions.

Sources: [src/openrct2/paint/tile_element/Paint.Path.cpp:264-813]()

### Track Elements

Track elements represent ride tracks and are painted by the `Paint_Track` function. This involves calling the appropriate paint function for the specific ride type and track piece.

```mermaid
flowchart TD
    Paint_Track["Paint_Track()"] --> GetRideEntry["Get Ride Entry"]
    GetRideEntry --> GetTrackPaintFunction["Get Track Paint Function"]
    GetTrackPaintFunction --> PaintTrackPiece["Paint Track Piece"]
    
    PaintTrackPiece --> PaintTrackSupports["Paint Track Supports"]
    PaintTrackPiece --> PaintTrackRails["Paint Track Rails"]
    PaintTrackPiece --> PaintSpecialElements["Paint Special Elements"]
```

Track painting involves handling many different ride types and track piece configurations.

Sources: [src/openrct2/ride/TrackPaint.cpp:132-438]()

## Text Rendering

The rendering system also handles drawing text, which is used for things like ride names, queue banners, and signs.

### Text Drawing Process

Text drawing involves converting strings to images using either sprite-based fonts or TrueType fonts (TTF), depending on the game's configuration.

```mermaid
flowchart TD
    DrawText["DrawText()"] --> CalculateWidth["Calculate Text Width"]
    CalculateWidth --> AlignText["Align Text Based on Alignment"]
    AlignText --> TTFDrawString["TTFDrawString()"]
    
    TTFDrawString --> RenderGlyphs["Render Text Glyphs"]
    RenderGlyphs --> ApplyFormatting["Apply Text Formatting"]
    ApplyFormatting --> DrawToScreen["Draw Text to Screen"]
```

Sources: [src/openrct2/drawing/Text.cpp:77-96](), [src/openrct2/drawing/Drawing.String.cpp:578-679]()

### Scrolling Text

For elements like queue banners and park entrances, the game uses scrolling text to fit longer text in a limited space.

```mermaid
flowchart TD
    ScrollingTextSetup["ScrollingTextSetup()"] --> CreateScrollingTextEntry["Create Scrolling Text Entry"]
    CreateScrollingTextEntry --> CalculateScrollingParameters["Calculate Scrolling Parameters"]
    CalculateScrollingParameters --> GenerateScrollingImage["Generate Scrolling Image"]
    GenerateScrollingImage --> ReturnImageId["Return ImageId for Drawing"]
```

Sources: [src/openrct2/drawing/ScrollingText.cpp:184-262]()

## Advanced Rendering Features

The viewport and rendering system includes several advanced features for special effects and performance optimization.

### Weather Effects

Weather effects like rain and snow are rendered as an overlay on top of the main game world. This is handled by `ViewportPaintWeatherGloom`.

Sources: [src/openrct2/paint/Paint.cpp:958-959]()

### Lighting Effects

The game includes a lighting effects system (`LightFX`) that adds dynamic lighting to the game world when enabled.

Sources: [src/openrct2/drawing/LightFX.cpp:87-152]()

### Screenshot System

The screenshot system uses the rendering pipeline to capture high-quality images of the game world.

```mermaid
flowchart TD
    ScreenshotDump["ScreenshotDump()"] --> CreateDPI["Create DPI"]
    CreateDPI --> SetupViewport["Setup Giant Viewport"]
    SetupViewport --> RenderViewport["Render to Viewport"]
    RenderViewport --> SaveImage["Save Image to File"]
```

The screenshot system can capture images at different scales and with various rendering options.

Sources: [src/openrct2/interface/Screenshot.cpp:176-190](), [src/openrct2/interface/Screenshot.cpp:258-285]()

### Multi-threaded Rendering

For performance optimization, the rendering system supports multi-threaded operation where appropriate. This is particularly useful for rendering large viewports.

```mermaid
flowchart TD
    ViewportPaint["ViewportPaint()"] --> UseMultithreading{"Use Multithreading?"}
    UseMultithreading -->|Yes| CreatePaintJobs["Create Paint Jobs"]
    CreatePaintJobs --> AddTasksToJobPool["Add Tasks to Job Pool"]
    AddTasksToJobPool --> WaitForCompletion["Wait for Completion"]
    
    UseMultithreading -->|No| ViewportFillColumn["ViewportFillColumn() Sequentially"]
    WaitForCompletion --> ViewportPaintColumn["ViewportPaintColumn()"]
    ViewportFillColumn --> ViewportPaintColumn
```

Sources: [src/openrct2/interface/Viewport.cpp:997-1076]()

## Conclusion

The viewport and rendering system in OpenRCT2 is a complex but well-organized component that transforms the game's 3D world into a 2D isometric view. It handles various aspects of rendering, from basic tile elements to complex ride tracks and special effects, while providing flexibility through viewport flags and focusing mechanisms.

Understanding this system is essential for developers working on visual aspects of the game, implementing new features that require rendering, or optimizing performance in the drawing pipeline.

---

# Page: Drawing and Graphics

# Drawing and Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/drawing/Drawing.Sprite.BMP.cpp
- src/openrct2/drawing/Drawing.Sprite.RLE.cpp
- src/openrct2/drawing/Drawing.Sprite.cpp
- src/openrct2/drawing/Drawing.String.cpp
- src/openrct2/drawing/Drawing.cpp
- src/openrct2/drawing/Drawing.h
- src/openrct2/drawing/ScrollingText.cpp
- src/openrct2/drawing/TTF.cpp
- src/openrct2/drawing/TTF.h
- src/openrct2/drawing/TTFSDLPort.cpp
- src/openrct2/drawing/Text.cpp
- src/openrct2/drawing/Text.h
- src/openrct2/interface/Chat.cpp
- src/openrct2/interface/Chat.h
- src/openrct2/paint/Paint.Entity.cpp
- src/openrct2/paint/Paint.cpp
- src/openrct2/paint/Paint.h
- src/openrct2/paint/PaintHelpers.cpp
- src/openrct2/paint/Painter.cpp
- src/openrct2/paint/Painter.h
- src/openrct2/paint/tile_element/Paint.Banner.cpp
- src/openrct2/paint/tile_element/Paint.Entrance.cpp
- src/openrct2/paint/tile_element/Paint.LargeScenery.cpp
- src/openrct2/paint/tile_element/Paint.Path.cpp
- src/openrct2/paint/tile_element/Paint.SmallScenery.cpp
- src/openrct2/paint/tile_element/Paint.Surface.cpp
- src/openrct2/paint/tile_element/Paint.TileElement.cpp
- src/openrct2/paint/tile_element/Paint.Wall.cpp
- src/openrct2/ride/TrackPaint.cpp
- src/openrct2/ride/TrackPaint.h

</details>



This document covers OpenRCT2's low-level graphics rendering system, including sprite drawing, text rendering, and the paint pipeline that orchestrates rendering of game world objects. For information about the viewport system that manages 3D world display, see [Viewport and Rendering](#3.2). For UI widget rendering, see [Window Management](#3.1).

## System Overview

The Drawing and Graphics system consists of several interconnected components that handle all visual output in OpenRCT2. The system processes game world objects through a paint pipeline, renders sprites and text, and manages drawing surfaces and palettes.

### Core Architecture

```mermaid
graph TB
    subgraph "Drawing Engine"
        RT["RenderTarget<br/>Drawing Surface"]
        DPI["DrawingPixelInfo<br/>Screen Region"]
        PALETTE["PaletteMap<br/>Color Mapping"]
    end
    
    subgraph "Paint Pipeline"
        PS["PaintSession<br/>Render Coordinator"]
        PST["PaintStruct<br/>Drawable Object"]
        QUAD["Quadrant System<br/>Depth Sorting"]
    end
    
    subgraph "Asset Management"
        G1["G1Element<br/>Sprite Data"]
        GLYPH["Font Glyphs<br/>Text Characters"]
        IMG["ImageId<br/>Sprite Reference"]
    end
    
    subgraph "Rendering Functions"
        SPRITE["GfxDrawSprite<br/>Sprite Rendering"]
        TEXT["TTFDrawString<br/>Text Rendering"]
        PRIM["GfxDrawLine<br/>Primitive Drawing"]
    end
    
    PS --> RT
    PS --> PST
    PST --> QUAD
    
    SPRITE --> G1
    SPRITE --> RT
    SPRITE --> PALETTE
    
    TEXT --> GLYPH
    TEXT --> RT
    
    PRIM --> RT
    
    G1 --> IMG
    IMG --> PST
```

Sources: [src/openrct2/drawing/Drawing.h:71-114](), [src/openrct2/paint/Paint.h:127-160](), [src/openrct2/paint/Paint.h:51-65]()

## Core Drawing Components

### RenderTarget

The `RenderTarget` struct represents a drawing surface with coordinate system and clipping information:

| Field | Purpose |
|-------|---------|
| `bits` | Pixel buffer pointer |
| `x`, `y` | Screen coordinates |
| `width`, `height` | Surface dimensions |
| `zoom_level` | Current zoom level |
| `DrawingEngine` | Hardware acceleration interface |

The render target provides coordinate transformation methods like `WorldX()` and `WorldY()` that apply zoom scaling to convert between screen and world coordinates.

Sources: [src/openrct2/drawing/Drawing.h:71-114]()

### G1Element and Sprite System

Sprites are stored as `G1Element` structures containing image data and metadata:

```mermaid
graph LR
    subgraph "Sprite Loading"
        G1FILE["G1.dat File"]
        G1HEADER["RCTG1Header<br/>File Header"]
        G1ELEM["G1Element Array<br/>Sprite Metadata"]
        PIXDATA["Pixel Data<br/>Image Bytes"]
    end
    
    subgraph "Sprite Rendering"
        IMAGEID["ImageId<br/>Sprite Reference"]
        PALMAP["PaletteMap<br/>Color Remapping"]
        BLEND["BlitPixel<br/>Pixel Composition"]
        TARGET["RenderTarget<br/>Output Surface"]
    end
    
    G1FILE --> G1HEADER
    G1FILE --> G1ELEM
    G1FILE --> PIXDATA
    
    IMAGEID --> G1ELEM
    G1ELEM --> PIXDATA
    PALMAP --> BLEND
    PIXDATA --> BLEND
    BLEND --> TARGET
```

Sources: [src/openrct2/drawing/Drawing.h:44-53](), [src/openrct2/drawing/Drawing.h:395-419](), [src/openrct2/drawing/Drawing.Sprite.cpp:119-200]()

### Palette Management

The palette system supports 8-bit indexed color with remapping capabilities:

- `PaletteMap` - Maps source palette indices to target colors
- `FilterPaletteID` - Predefined color filters for special effects
- `BlitPixel<TBlendOp>` - Template function for different blending modes

Sources: [src/openrct2/drawing/Drawing.h:355-393](), [src/openrct2/drawing/Drawing.h:421-477]()

## Paint System

### Paint Sessions

The paint system organizes rendering through `PaintSession` objects that coordinate drawing of game world elements:

```mermaid
graph TB
    subgraph "Paint Session Lifecycle"
        ALLOC["PaintSessionAlloc<br/>Create Session"]
        GEN["PaintSessionGenerate<br/>Build Paint Structs"]
        ARRANGE["PaintSessionArrange<br/>Depth Sort"]
        DRAW["PaintDrawStructs<br/>Render Objects"]
        FREE["PaintSessionFree<br/>Cleanup"]
    end
    
    subgraph "Paint Struct Management"
        PARENT["PaintAddImageAsParent<br/>Main Objects"]
        CHILD["PaintAddImageAsChild<br/>Attached Elements"]
        ATTACH["PaintAttachToPreviousPS<br/>Sprite Attachments"]
    end
    
    subgraph "Depth Sorting"
        QUAD["Quadrant System<br/>Spatial Partitioning"]
        BBOX["BoundingBox<br/>3D Collision"]
        SORT["Depth Sort<br/>Painter's Algorithm"]
    end
    
    ALLOC --> GEN
    GEN --> ARRANGE
    ARRANGE --> DRAW
    DRAW --> FREE
    
    GEN --> PARENT
    GEN --> CHILD
    GEN --> ATTACH
    
    ARRANGE --> QUAD
    QUAD --> BBOX
    BBOX --> SORT
```

Sources: [src/openrct2/paint/Paint.cpp:857-865](), [src/openrct2/paint/Paint.cpp:317-334](), [src/openrct2/paint/Paint.cpp:676-684]()

### Paint Struct Hierarchy

Paint structs represent drawable objects with spatial and depth information:

| Type | Purpose | Usage |
|------|---------|-------|
| `PaintStruct` | Main drawable object | Track pieces, buildings, terrain |
| `AttachedPaintStruct` | Sprite attachment | Decorative elements, effects |
| `PaintStringStruct` | Text overlay | Floating money, banners |

The system uses a quadrant-based spatial partitioning scheme for efficient depth sorting, dividing the map into sections for optimized rendering order calculation.

Sources: [src/openrct2/paint/Paint.h:31-74](), [src/openrct2/paint/Paint.cpp:91-104]()

## Text Rendering System

### Font Management and TTF Support

OpenRCT2 supports both sprite-based fonts and TrueType fonts through a unified text rendering interface:

```mermaid
graph LR
    subgraph "Text Input"
        STR["String Input"]
        FMT["Format Codes<br/>{COLOR}{NEWLINE}"]
        STYLE["FontStyle<br/>Size/Weight"]
    end
    
    subgraph "Text Processing"
        PARSE["Format Parsing<br/>FmtString"]
        WRAP["Text Wrapping<br/>GfxWrapString"]
        LAYOUT["Layout Calculation<br/>StaticLayout"]
    end
    
    subgraph "Rendering Backend"
        TTF["TTF Rendering<br/>TTFDrawString"]
        SPRITE["Sprite Font<br/>Character Bitmaps"]
        SCROLL["Scrolling Text<br/>Animated Banners"]
    end
    
    STR --> PARSE
    FMT --> PARSE
    STYLE --> LAYOUT
    
    PARSE --> WRAP
    WRAP --> LAYOUT
    
    LAYOUT --> TTF
    LAYOUT --> SPRITE
    LAYOUT --> SCROLL
```

Sources: [src/openrct2/drawing/Text.cpp:17-75](), [src/openrct2/drawing/Drawing.String.cpp:28-77](), [src/openrct2/drawing/ScrollingText.cpp:30-44]()

### Text Drawing Pipeline

The text system processes formatted strings through several stages:

1. **Format Parsing** - Handles color codes, newlines, and formatting tokens
2. **Layout Calculation** - Determines line breaks and positioning
3. **Glyph Rendering** - Draws individual characters using TTF or sprite fonts
4. **Effect Application** - Applies outlines, shadows, and color modifications

Sources: [src/openrct2/drawing/Text.cpp:77-109](), [src/openrct2/drawing/Drawing.String.cpp:161-256]()

## Drawing Pipeline

### Rendering Flow

The complete drawing pipeline coordinates multiple rendering systems:

```mermaid
flowchart TD
    START["Frame Start"] --> PAINTER["Painter::Paint"]
    
    PAINTER --> WINDOWS["DrawingEngine::PaintWindows"]
    PAINTER --> WEATHER["DrawingEngine::PaintWeather"]
    PAINTER --> UI["UiContext::Draw"]
    
    WINDOWS --> VIEWPORT["Viewport Rendering"]
    VIEWPORT --> TILES["TileElementPaintSetup"]
    VIEWPORT --> ENTITIES["EntityPaintSetup"]
    
    TILES --> SURFACE["Paint.Surface"]
    TILES --> PATH["Paint.Path"] 
    TILES --> TRACK["Paint.Track"]
    TILES --> SCENERY["Paint.Scenery"]
    
    ENTITIES --> PEEPS["Peep Rendering"]
    ENTITIES --> VEHICLES["Vehicle Rendering"]
    
    SURFACE --> PAINTSESSION["PaintSession"]
    PATH --> PAINTSESSION
    TRACK --> PAINTSESSION
    SCENERY --> PAINTSESSION
    PEEPS --> PAINTSESSION
    VEHICLES --> PAINTSESSION
    
    PAINTSESSION --> ARRANGE["PaintSessionArrange"]
    ARRANGE --> DRAWSTRUCTS["PaintDrawStructs"]
    DRAWSTRUCTS --> SPRITES["GfxDrawSprite"]
    
    UI --> TEXT["Text Rendering"]
    UI --> WIDGETS["Widget Drawing"]
    
    SPRITES --> RENDERTARGET["RenderTarget"]
    TEXT --> RENDERTARGET
    WIDGETS --> RENDERTARGET
    
    RENDERTARGET --> DISPLAY["Screen Display"]
```

Sources: [src/openrct2/paint/Painter.cpp:38-81](), [src/openrct2/paint/Paint.cpp:317-334](), [src/openrct2/paint/Paint.cpp:745-753]()

### Hardware Acceleration

The drawing engine supports hardware acceleration through the `IDrawingEngine` interface, which can delegate rendering to OpenGL or software implementations. The `RenderTarget` contains a reference to the drawing engine for hardware-specific operations.

Sources: [src/openrct2/drawing/Drawing.h:88](), [src/openrct2/paint/Painter.cpp:52-61]()

## Performance Considerations

### Paint Optimization

The paint system includes several optimization mechanisms:

- **Culling** - Objects outside the viewport are skipped during paint generation
- **Quadrant Sorting** - Spatial partitioning reduces depth sorting complexity
- **Paint Struct Pooling** - Reuses memory allocation for paint structures
- **Stable Sort Option** - `gPaintStableSort` enables deterministic rendering order

### Memory Management

The paint system uses a hybrid allocation strategy with fixed and dynamic storage:

- `PaintNodeStorage` - Contains a fixed 1024-entry static vector for common cases
- Dynamic expansion using segmented vectors when needed
- Paint entries are type-erased and allocated from unified storage

Sources: [src/openrct2/paint/Paint.h:162-190](), [src/openrct2/paint/Paint.cpp:679-683]()

---

# Page: Construction Tools

# Construction Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/ride/Construction.cpp
- src/openrct2-ui/ride/Construction.h
- src/openrct2-ui/windows/Cheats.cpp
- src/openrct2-ui/windows/ClearScenery.cpp
- src/openrct2-ui/windows/DemolishRidePrompt.cpp
- src/openrct2-ui/windows/EditorInventionsList.cpp
- src/openrct2-ui/windows/EditorObjectSelection.cpp
- src/openrct2-ui/windows/Finances.cpp
- src/openrct2-ui/windows/Footpath.cpp
- src/openrct2-ui/windows/Guest.cpp
- src/openrct2-ui/windows/GuestList.cpp
- src/openrct2-ui/windows/InstallTrack.cpp
- src/openrct2-ui/windows/Land.cpp
- src/openrct2-ui/windows/LandRights.cpp
- src/openrct2-ui/windows/LoadSave.cpp
- src/openrct2-ui/windows/Map.cpp
- src/openrct2-ui/windows/MapGen.cpp
- src/openrct2-ui/windows/MazeConstruction.cpp
- src/openrct2-ui/windows/Multiplayer.cpp
- src/openrct2-ui/windows/NewCampaign.cpp
- src/openrct2-ui/windows/NewRide.cpp
- src/openrct2-ui/windows/Park.cpp
- src/openrct2-ui/windows/Player.cpp
- src/openrct2-ui/windows/RefurbishRidePrompt.cpp
- src/openrct2-ui/windows/Research.cpp
- src/openrct2-ui/windows/Ride.cpp
- src/openrct2-ui/windows/RideConstruction.cpp
- src/openrct2-ui/windows/RideList.cpp
- src/openrct2-ui/windows/SavePrompt.cpp
- src/openrct2-ui/windows/Scenery.cpp
- src/openrct2-ui/windows/ServerList.cpp
- src/openrct2-ui/windows/ServerStart.cpp
- src/openrct2-ui/windows/ShortcutKeys.cpp
- src/openrct2-ui/windows/Staff.cpp
- src/openrct2-ui/windows/StaffFirePrompt.cpp
- src/openrct2-ui/windows/StaffList.cpp
- src/openrct2-ui/windows/Themes.cpp
- src/openrct2-ui/windows/TileInspector.cpp
- src/openrct2-ui/windows/TopToolbar.cpp
- src/openrct2-ui/windows/TrackDesignManage.cpp
- src/openrct2-ui/windows/TrackDesignPlace.cpp
- src/openrct2-ui/windows/TrackList.cpp
- src/openrct2-ui/windows/ViewClipping.cpp
- src/openrct2-ui/windows/Viewport.cpp
- src/openrct2-ui/windows/Water.cpp
- src/openrct2/actions/TrackDesignAction.cpp
- src/openrct2/management/Research.cpp
- src/openrct2/management/Research.h
- src/openrct2/rct1/T4Importer.cpp
- src/openrct2/rct2/T6Exporter.cpp
- src/openrct2/rct2/T6Importer.cpp
- src/openrct2/ride/RideConstruction.cpp
- src/openrct2/ride/RideConstruction.h
- src/openrct2/ride/Track.cpp
- src/openrct2/ride/Track.h
- src/openrct2/ride/TrackData.cpp
- src/openrct2/ride/TrackData.h
- src/openrct2/ride/TrackDesign.cpp
- src/openrct2/ride/TrackDesign.h
- src/openrct2/ride/TrackDesignSave.cpp
- src/openrct2/scripting/bindings/ride/ScTrackSegment.cpp
- src/openrct2/scripting/bindings/ride/ScTrackSegment.h

</details>



This document covers the construction tools system in OpenRCT2, which provides the user interface and functionality for building and modifying park content. The construction tools enable players to build rides, place scenery, modify terrain, construct pathways, and manage the physical layout of their theme park.

For information about the underlying ride mechanics and operations, see [Ride and Vehicle System](#4.2). For details about the game world representation, see [Map and World](#4.3).

## Overview

The construction tools system consists of several interconnected subsystems that handle different aspects of park construction:

```mermaid
graph TB
    subgraph "Construction Tools System"
        RideConst["RideConstruction<br/>Track Building"]
        TrackDesign["TrackDesign<br/>Layout Management"]
        TerrainTools["Terrain Tools<br/>Land & Water"]
        SceneryTools["Scenery Tools<br/>Decoration"]
        PathTools["Path Tools<br/>Walkways"]
        ClearTools["Clear Tools<br/>Demolition"]
    end
    
    subgraph "UI Layer"
        TopToolbar["TopToolbar<br/>Tool Selection"]
        RideWindow["RideWindow<br/>Construction Tab"]
        SpecializedWindows["Specialized Windows<br/>Land/Water/Scenery/Path"]
    end
    
    subgraph "Core Systems"
        RideSystem["Ride System<br/>Track Logic"]
        MapSystem["Map System<br/>Tile Management"]
        GameActions["GameActions<br/>Command System"]
    end
    
    TopToolbar --> RideConst
    TopToolbar --> TerrainTools
    TopToolbar --> SceneryTools
    TopToolbar --> PathTools
    TopToolbar --> ClearTools
    
    RideWindow --> RideConst
    SpecializedWindows --> TerrainTools
    SpecializedWindows --> SceneryTools
    SpecializedWindows --> PathTools
    
    RideConst --> TrackDesign
    RideConst --> RideSystem
    TerrainTools --> MapSystem
    SceneryTools --> MapSystem
    PathTools --> MapSystem
    
    RideConst --> GameActions
    TerrainTools --> GameActions
    SceneryTools --> GameActions
    PathTools --> GameActions
```

The construction tools are primarily accessed through the top toolbar and provide specialized interfaces for different construction activities. Each tool category integrates with the core game systems through the GameAction framework to ensure network compatibility and proper validation.

Sources: [src/openrct2-ui/windows/TopToolbar.cpp:184-235](), [src/openrct2-ui/windows/RideConstruction.cpp:229-236]()

## Ride Construction System

The ride construction system is the most complex component of the construction tools, centered around the `RideConstructionWindow` class and supporting track building functionality.

### Construction Window Architecture

```mermaid
graph TB
    subgraph "RideConstructionWindow"
        WidgetSystem["Widget System<br/>UI Components"]
        TrackPieceSelection["Track Piece Selection<br/>Curves, Slopes, Banking"]
        SpecialElements["Special Elements<br/>Stations, Lifts, Brakes"]
        ConstructionState["Construction State<br/>Current Track Config"]
    end
    
    subgraph "Construction Logic"
        RideConstructionCore["RideConstruction.cpp<br/>Core Logic"]
        TrackPlacement["Track Placement<br/>Validation & Preview"]
        ProvisionalElements["Provisional Elements<br/>Ghost Track"]
    end
    
    subgraph "Track System"
        TrackData["TrackData.cpp<br/>Track Definitions"]
        TrackElements["TrackElement<br/>World Representation"]
        TrackCoordinates["Track Coordinates<br/>Position Calculations"]
    end
    
    WidgetSystem --> TrackPieceSelection
    TrackPieceSelection --> ConstructionState
    SpecialElements --> ConstructionState
    ConstructionState --> RideConstructionCore
    
    RideConstructionCore --> TrackPlacement
    TrackPlacement --> ProvisionalElements
    TrackPlacement --> TrackData
    
    TrackData --> TrackElements
    TrackElements --> TrackCoordinates
```

The ride construction window provides an interface for selecting track pieces, configuring slopes and banking, and placing special elements like stations and block brakes. The construction state tracks the current configuration and integrates with the core track placement logic.

Sources: [src/openrct2-ui/windows/RideConstruction.cpp:229-333](), [src/openrct2/ride/RideConstruction.cpp:1-100](), [src/openrct2/ride/TrackData.cpp:1-50]()

### Track Piece Selection and Configuration

The construction window organizes track pieces into several categories:

| Widget Category | Purpose | Key Widgets |
|----------------|---------|-------------|
| Direction | Curve selection | `WIDX_LEFT_CURVE`, `WIDX_STRAIGHT`, `WIDX_RIGHT_CURVE` |
| Slope | Vertical track pieces | `WIDX_LEVEL`, `WIDX_SLOPE_UP`, `WIDX_SLOPE_DOWN` |
| Banking | Track roll/banking | `WIDX_BANK_LEFT`, `WIDX_BANK_STRAIGHT`, `WIDX_BANK_RIGHT` |
| Special | Advanced elements | `WIDX_CHAIN_LIFT`, `WIDX_SPECIAL_TRACK_DROPDOWN` |

The window dynamically enables and disables track pieces based on the current track configuration and ride type capabilities. For example, steep slopes may be disabled when connecting to banked track pieces that don't support the combination.

Sources: [src/openrct2-ui/windows/RideConstruction.cpp:335-560]()

### Construction State Management

The construction system maintains several global state variables that track the current building configuration:

- `_currentRideIndex` - The ride being constructed
- `_rideConstructionState` - Current construction mode (place, build, etc.)
- `_currentTrackSelectionFlags` - Track piece selection state
- `_currentTrackPieceDirection` - Orientation of the next piece
- `_currentlySelectedTrack` - Selected track piece type

The construction state is updated through the `UpdateTrackPieceWidgets()` function, which recalculates which track pieces are available based on the current context and ride type restrictions.

Sources: [src/openrct2-ui/windows/RideConstruction.cpp:71-200](), [src/openrct2/ride/RideConstruction.cpp:200-300]()

## Track Design System

The track design system allows players to save, share, and reuse ride layouts through the `TrackDesign` class and associated functionality.

### TrackDesign Data Structure

```mermaid
graph TB
    subgraph "TrackDesign Class"
        TrackVehicle["trackAndVehicle<br/>Ride Type & Vehicle"]
        Operation["operation<br/>Ride Settings"]
        Appearance["appearance<br/>Colors & Style"]
        Statistics["statistics<br/>Performance Data"]
        Elements["Track Elements<br/>Layout Data"]
    end
    
    subgraph "Element Collections"
        TrackElements["trackElements<br/>Track Pieces"]
        MazeElements["mazeElements<br/>Maze Layout"]
        EntranceElements["entranceElements<br/>Stations"]
        SceneryElements["sceneryElements<br/>Surrounding Scenery"]
    end
    
    subgraph "Persistence"
        Import["TrackDesignImport<br/>File Loading"]
        Export["File Export<br/>TD6/JSON Format"]
        Repository["TrackDesignRepository<br/>Design Catalog"]
    end
    
    TrackVehicle --> Elements
    Operation --> Elements
    Appearance --> Elements
    Statistics --> Elements
    
    Elements --> TrackElements
    Elements --> MazeElements
    Elements --> EntranceElements
    Elements --> SceneryElements
    
    Import --> TrackVehicle
    Export --> Elements
    Repository --> Import
```

The `TrackDesign` class encapsulates all information needed to recreate a ride layout, including track pieces, scenery, and ride configuration. The system supports both traditional track-based rides and maze-style attractions.

Sources: [src/openrct2/ride/TrackDesign.cpp:115-180](), [src/openrct2/ride/TrackDesign.h:1-50]()

### Track Design Creation and Placement

Track designs are created from existing rides through the `CreateTrackDesign` method, which analyzes the ride structure and saves all relevant data:

1. **Track Analysis** - Walks the track layout starting from the origin
2. **Scenery Collection** - Optionally includes surrounding scenery elements  
3. **Entrance/Exit Recording** - Saves station locations and orientations
4. **Statistics Calculation** - Records ride performance data
5. **Validation** - Ensures the design meets format constraints

When placing a track design, the system reverses this process by creating the necessary track elements, validating placement constraints, and setting up the ride configuration.

Sources: [src/openrct2/ride/TrackDesign.cpp:181-352](), [src/openrct2-ui/windows/TrackDesignPlace.cpp:1-100]()

## Terrain and Landscape Tools

The terrain tools provide functionality for modifying the landscape, including land height adjustment and water placement.

### Land Tool Architecture

```mermaid
graph TB
    subgraph "Land Tool Interface"
        LandWindow["Land Tool Window<br/>Height & Texture Controls"]
        BrushSelection["Brush Selection<br/>Size & Shape"]
        HeightControls["Height Controls<br/>Raise/Lower/Set"]
        TextureSelection["Texture Selection<br/>Surface Types"]
    end
    
    subgraph "Tool Actions"
        LandSetHeightAction["LandSetHeightAction<br/>Height Modification"]
        SurfaceSetStyleAction["SurfaceSetStyleAction<br/>Texture Changes"]
        ToolValidation["Tool Validation<br/>Constraints & Costs"]
    end
    
    subgraph "Map Integration"
        SurfaceElements["SurfaceElement<br/>Tile Surfaces"]
        HeightCalculation["Height Calculation<br/>Slope & Corner Heights"]
        MapInvalidation["Map Invalidation<br/>Visual Updates"]
    end
    
    LandWindow --> BrushSelection
    BrushSelection --> HeightControls
    HeightControls --> TextureSelection
    
    HeightControls --> LandSetHeightAction
    TextureSelection --> SurfaceSetStyleAction
    LandSetHeightAction --> ToolValidation
    SurfaceSetStyleAction --> ToolValidation
    
    ToolValidation --> SurfaceElements
    SurfaceElements --> HeightCalculation
    HeightCalculation --> MapInvalidation
```

The land tools operate on `SurfaceElement` objects in the tile system, allowing modification of terrain height and surface textures. The tools validate operations against park boundaries, ownership, and other constraints before applying changes.

Sources: [src/openrct2-ui/interface/LandTool.h:1-50](), [src/openrct2/actions/LandSetHeightAction.h:1-30]()

### Water Tool System

Water tools complement the land tools by providing water surface placement and modification:

- **Water Placement** - Creates water tiles at specified heights
- **Water Removal** - Removes existing water surfaces
- **Height Integration** - Ensures water levels work with terrain
- **Cost Calculation** - Applies appropriate financial costs

The water system integrates with the land tool interface, sharing brush selection and height controls while providing water-specific functionality.

Sources: [src/openrct2-ui/interface/LandTool.cpp:200-300]()

## Scenery and Decoration Tools

The scenery system provides tools for placing decorative elements throughout the park, organized into several categories.

### Scenery Window Organization

```mermaid
graph TB
    subgraph "SceneryWindow"
        TabSystem["Tab System<br/>Category Organization"]
        SceneryList["Scenery List<br/>Item Selection"]
        ColorControls["Color Controls<br/>Primary/Secondary/Tertiary"]
        RotationControls["Rotation Controls<br/>Orientation"]
        FilterSystem["Filter System<br/>Search & Categories"]
    end
    
    subgraph "Scenery Categories"
        SmallScenery["Small Scenery<br/>Trees, Decorations"]
        LargeScenery["Large Scenery<br/>Buildings, Structures"]
        Walls["Walls & Fences<br/>Boundaries"]
        PathAdditions["Path Additions<br/>Lamps, Benches"]
        Banners["Banners<br/>Signs & Text"]
    end
    
    subgraph "Placement System"
        SceneryPlacement["Scenery Placement<br/>Position & Validation"]
        ColorApplication["Color Application<br/>Palette Management"]
        ClusterMode["Cluster Mode<br/>Multiple Placement"]
    end
    
    TabSystem --> SceneryList
    SceneryList --> ColorControls
    ColorControls --> RotationControls
    RotationControls --> FilterSystem
    
    SceneryList --> SmallScenery
    SceneryList --> LargeScenery
    SceneryList --> Walls
    SceneryList --> PathAdditions
    SceneryList --> Banners
    
    SmallScenery --> SceneryPlacement
    LargeScenery --> SceneryPlacement
    Walls --> SceneryPlacement
    
    SceneryPlacement --> ColorApplication
    SceneryPlacement --> ClusterMode
```

The scenery window organizes items into tabs based on scenery groups and object types. Each category has specific placement rules and interaction behaviors appropriate for its use case.

Sources: [src/openrct2-ui/windows/Scenery.cpp:140-200](), [src/openrct2-ui/windows/Scenery.cpp:800-1000]()

### Scenery Group Management

Scenery items are organized into groups that can be selected and configured through the tab system:

- **Scenery Groups** - Thematic collections (e.g., "Tropical", "Medieval")
- **Miscellaneous Tab** - Items not in any specific group
- **All Tab** - Complete item listing with filtering
- **Filter System** - Text-based search and category filtering

The tab system dynamically populates based on available scenery objects and research status, hiding unavailable items unless in sandbox mode.

Sources: [src/openrct2-ui/windows/Scenery.cpp:144-189](), [src/openrct2-ui/windows/Scenery.cpp:600-700]()

## Path Construction Tools

The path construction system enables building walkways for guests to navigate the park.

### Footpath Construction Interface

```mermaid
graph TB
    subgraph "FootpathWindow"
        PathType["Path Type Selection<br/>Surface & Railings"]
        ConstructionMode["Construction Mode<br/>Build/Remove"]
        DirectionControls["Direction Controls<br/>Path Orientation"]
        SlopeControls["Slope Controls<br/>Inclined Paths"]
    end
    
    subgraph "Path Objects"
        FootpathSurface["FootpathSurface<br/>Walking Surface"]
        FootpathRailings["FootpathRailings<br/>Side Barriers"]
        PathAdditions["PathAdditions<br/>Decorative Items"]
        LegacyPaths["Legacy Paths<br/>RCT1/RCT2 Compatibility"]
    end
    
    subgraph "Construction Logic"
        PathPlacement["Path Placement<br/>Tile Validation"]
        PathConnections["Path Connections<br/>Auto-Connect Logic"]
        PathSlopes["Path Slopes<br/>Height Transitions"]
        QueuePaths["Queue Paths<br/>Ride Integration"]
    end
    
    PathType --> ConstructionMode
    ConstructionMode --> DirectionControls
    DirectionControls --> SlopeControls
    
    PathType --> FootpathSurface
    PathType --> FootpathRailings
    PathType --> PathAdditions
    PathType --> LegacyPaths
    
    FootpathSurface --> PathPlacement
    PathPlacement --> PathConnections
    PathConnections --> PathSlopes
    PathSlopes --> QueuePaths
```

The footpath system supports both modern modular paths (separate surface and railing objects) and legacy single-object paths for compatibility with older content.

Sources: [src/openrct2-ui/windows/Footpath.cpp:1-100](), [src/openrct2-ui/windows/Footpath.cpp:500-600]()

### Path Connection System

The path construction system includes automatic connection logic that:

- **Auto-Connect** - Automatically connects path segments
- **Height Matching** - Adjusts connections for height differences  
- **Junction Creation** - Creates path intersections
- **Slope Validation** - Ensures valid slope connections
- **Queue Integration** - Connects queue paths to ride entrances

This system simplifies path building by reducing the manual work required to create connected walkway networks.

Sources: [src/openrct2/world/Footpath.cpp:200-400]()

## Integration with UI System

The construction tools integrate with the broader UI system through several key mechanisms:

### Toolbar Integration

The top toolbar provides primary access to construction tools through dedicated buttons:

```mermaid
graph LR
    ToolbarButtons["Toolbar Buttons<br/>WIDX_LAND, WIDX_WATER, etc."]
    ToolActivation["Tool Activation<br/>ToggleLandWindow(), etc."]
    WindowManagement["Window Management<br/>Show/Hide Tools"]
    ToolState["Tool State<br/>Active Tool Tracking"]
    
    ToolbarButtons --> ToolActivation
    ToolActivation --> WindowManagement
    WindowManagement --> ToolState
```

Each construction tool has a corresponding toolbar button that activates the appropriate interface and sets the active tool state for proper input handling.

Sources: [src/openrct2-ui/windows/TopToolbar.cpp:330-347]()

### Input and Interaction

Construction tools integrate with the input system to handle mouse and keyboard interactions:

- **Tool Activation** - Setting active tools for input routing
- **Cursor Management** - Showing appropriate cursors for each tool
- **Preview Rendering** - Displaying ghost elements during placement
- **Viewport Integration** - Handling 3D world interaction
- **Keyboard Shortcuts** - Hotkey support for common operations

This integration ensures construction tools feel responsive and provide appropriate visual feedback during use.

Sources: [src/openrct2-ui/input/InputManager.cpp:1-50](), [src/openrct2-ui/interface/ViewportInteraction.cpp:1-100]()

---

# Page: Game Logic

# Game Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Editor.cpp
- src/openrct2/Game.cpp
- src/openrct2/Game.h
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/network/NetworkAction.cpp
- src/openrct2/network/NetworkAction.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/world/Footpath.cpp
- src/openrct2/world/Footpath.h
- src/openrct2/world/Map.cpp
- src/openrct2/world/Map.h
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h
- src/openrct2/world/Wall.cpp
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



The Game Logic system encompasses the core simulation systems that make OpenRCT2 function as a theme park management game. This includes the central game loop, vehicle physics, ride operations, world state management, entity AI, and park-level simulation.

For user interface aspects, see [UI System](#3). For data persistence and file formats, see [Data Management](#5). For multiplayer synchronization, see [Multiplayer](#6).

## Core Architecture

The game logic is built around a central `GameState_t` structure that contains all simulation state, updated through a main simulation loop that orchestrates updates across multiple subsystems.

### Game State Structure

```mermaid
graph TB
    subgraph "GameState_t"
        GS[GameState_t]
        DATE[date]
        TICKS[currentTicks]
        TILES[tileElements]
        RIDES[rides]
        PARK[park]
        GUESTS[numGuestsInPark]
        FINANCE[expenditureTable]
    end
    
    subgraph "Core Update Functions"
        UPDATE[gameStateUpdateLogic]
        VEHICLE_UPDATE[VehicleUpdateAll]
        RIDE_UPDATE[Ride::updateAll]
        PARK_UPDATE[Park::Update]
        MAP_UPDATE[MapUpdateTiles]
    end
    
    GS --> DATE
    GS --> TICKS
    GS --> TILES
    GS --> RIDES
    GS --> PARK
    
    UPDATE --> VEHICLE_UPDATE
    UPDATE --> RIDE_UPDATE
    UPDATE --> PARK_UPDATE
    UPDATE --> MAP_UPDATE
```

Sources: [src/openrct2/GameState.h:29-139](), [src/openrct2/Game.cpp:500-650]()

## Simulation Loop

The main game simulation operates through a tick-based system where `gameStateUpdateLogic` coordinates updates across all major subsystems.

### Update Flow

```mermaid
flowchart TD
    TICK[Game Tick] --> GAME_UPDATE[gameStateUpdateLogic]
    
    GAME_UPDATE --> DATE_UPDATE[DateUpdate]
    GAME_UPDATE --> SCENARIO_UPDATE[ScenarioUpdate]
    GAME_UPDATE --> CLIMATE_UPDATE[ClimateUpdate]
    GAME_UPDATE --> MAP_TILES[MapUpdateTiles]
    GAME_UPDATE --> PEEP_UPDATE[PeepUpdateAll]
    GAME_UPDATE --> VEHICLE_UPDATE[VehicleUpdateAll]
    GAME_UPDATE --> RIDE_UPDATE[Ride::updateAll]
    GAME_UPDATE --> PARK_UPDATE[Park::Update]
    GAME_UPDATE --> RESEARCH_UPDATE[ResearchUpdate]
    
    VEHICLE_UPDATE --> PHYSICS[Vehicle::UpdateTrackMotion]
    VEHICLE_UPDATE --> STATUS[Vehicle::SetState]
    VEHICLE_UPDATE --> SOUND[Vehicle::UpdateSound]
    
    RIDE_UPDATE --> OPERATIONS[Ride Operations]
    RIDE_UPDATE --> BREAKDOWN[Breakdown Management]
    RIDE_UPDATE --> RATINGS[Rating Calculations]
    
    PARK_UPDATE --> GUEST_GEN[generateGuests]
    PARK_UPDATE --> FINANCE_CALC[Financial Calculations]
    PARK_UPDATE --> RATING_CALC[Park Rating Update]
```

Sources: [src/openrct2/Game.cpp:500-650](), [src/openrct2/ride/Vehicle.cpp:619-633](), [src/openrct2/ride/Ride.cpp:1000-1200]()

## Vehicle and Physics System

The vehicle system handles complex physics simulation, state management, and ride operations through the `Vehicle` class hierarchy.

### Vehicle State Management

```mermaid
stateDiagram-v2
    [*] --> MovingToEndOfStation
    MovingToEndOfStation --> WaitingForPassengers
    WaitingForPassengers --> WaitingToDepart
    WaitingToDepart --> Departing
    Departing --> Travelling
    Travelling --> Arriving
    Arriving --> UnloadingPassengers
    UnloadingPassengers --> MovingToEndOfStation
    
    Travelling --> Crashing
    Crashing --> Crashed
    Crashed --> [*]
    
    Travelling --> TravellingBoat
    TravellingBoat --> Travelling
```

The `Vehicle::Update()` method coordinates physics, state transitions, and collision detection:

| Vehicle Status | Update Function | Purpose |
|----------------|-----------------|---------|
| `Travelling` | `UpdateTravelling()` | Physics simulation via `UpdateTrackMotion()` |
| `WaitingForPassengers` | `UpdateWaitingForPassengers()` | Load/unload peeps, restraint control |
| `Departing` | `UpdateDeparting()` | Launch sequence and state transition |
| `Crashing` | `UpdateCrash()` | Crash physics and passenger management |

Sources: [src/openrct2/ride/Vehicle.h:74-107](), [src/openrct2/ride/Vehicle.cpp:1000-2000]()

## Map and Tile System

The world is represented as a grid of `TileElement` objects managed through the map system, providing spatial organization for all game objects.

### Tile Element Architecture

```mermaid
graph TB
    subgraph "Map Management"
        TILE_INDEX[TilePointerIndex]
        TILE_ELEMENTS[tileElements vector]
        MAP_FIRST[MapGetFirstElementAt]
        MAP_SET[MapSetTileElement]
    end
    
    subgraph "TileElement Types"
        SURFACE[SurfaceElement]
        PATH[PathElement]
        TRACK[TrackElement]
        SCENERY[SmallSceneryElement]
        ENTRANCE[EntranceElement]
        WALL[WallElement]
    end
    
    subgraph "Spatial Operations"
        PATHFINDING[FootpathGetConnectedEdges]
        COLLISION[vehicle_update_track_motion]
        VISIBILITY[paint_session_generate]
    end
    
    TILE_INDEX --> TILE_ELEMENTS
    MAP_FIRST --> SURFACE
    MAP_FIRST --> PATH
    MAP_FIRST --> TRACK
    MAP_FIRST --> SCENERY
    
    PATH --> PATHFINDING
    TRACK --> COLLISION
    TILE_ELEMENTS --> VISIBILITY
```

Sources: [src/openrct2/world/Map.h:146-160](), [src/openrct2/world/Map.cpp:353-366](), [src/openrct2/world/tile_element/TileElement.h]()

## Entity Management System

Entities represent dynamic objects in the world including guests, staff, vehicles, and effects. The entity system manages lifecycle, AI behaviors, and spatial indexing.

### Entity Hierarchy

```mermaid
graph TB
    subgraph "EntityBase Hierarchy"
        ENTITY_BASE[EntityBase]
        PEEP[Peep]
        GUEST[Guest]
        STAFF[Staff]
        VEHICLE[Vehicle]
        MISC[Misc Entities]
    end
    
    subgraph "Entity Management"
        ENTITY_REGISTRY[EntityRegistry]
        ENTITY_LIST[EntityList]
        ENTITY_UPDATE[Entity Update Loop]
        SPATIAL_INDEX[EntityTileList]
    end
    
    subgraph "AI Systems"
        GUEST_AI[Guest::Update]
        STAFF_AI[Staff::Update]
        PATHFINDING[GuestPathfinding]
        DECISIONS[PeepThoughtProcess]
    end
    
    ENTITY_BASE --> PEEP
    PEEP --> GUEST
    PEEP --> STAFF
    ENTITY_BASE --> VEHICLE
    ENTITY_BASE --> MISC
    
    ENTITY_REGISTRY --> ENTITY_LIST
    ENTITY_LIST --> ENTITY_UPDATE
    ENTITY_UPDATE --> GUEST_AI
    ENTITY_UPDATE --> STAFF_AI
    GUEST_AI --> PATHFINDING
    GUEST_AI --> DECISIONS
```

Sources: [src/openrct2/entity/EntityBase.h](), [src/openrct2/entity/EntityRegistry.h](), [src/openrct2/entity/Guest.cpp](), [src/openrct2/peep/GuestPathfinding.cpp:30-50]()

## Park Management System

The park system handles high-level simulation including finances, guest generation, objectives, and overall park state.

### Park Simulation Components

```mermaid
graph LR
    subgraph "Park::Update Flow"
        PARK_UPDATE[Park::Update]
        GUEST_GEN[generateGuests]
        FINANCE_UPDATE[Financial Updates]
        RATING_UPDATE[Park Rating Calculation]
        OBJECTIVE_CHECK[Objective Progress]
    end
    
    subgraph "Financial System"
        EXPENDITURE[expenditureTable]
        RIDE_INCOME[Ride::calculateIncomePerHour]
        SHOP_SALES[Shop Revenue]
        UPKEEP[Ride Upkeep Costs]
    end
    
    subgraph "Guest Management"
        SPAWN_CALC[calculateGuestGenerationProbability]
        PEEP_SPAWN[GetRandomPeepSpawn]
        GUEST_CREATE[Guest::Generate]
        MARKETING[Marketing Effects]
    end
    
    PARK_UPDATE --> GUEST_GEN
    PARK_UPDATE --> FINANCE_UPDATE
    PARK_UPDATE --> RATING_UPDATE
    PARK_UPDATE --> OBJECTIVE_CHECK
    
    GUEST_GEN --> SPAWN_CALC
    SPAWN_CALC --> PEEP_SPAWN
    PEEP_SPAWN --> GUEST_CREATE
    MARKETING --> GUEST_GEN
    
    FINANCE_UPDATE --> EXPENDITURE
    FINANCE_UPDATE --> RIDE_INCOME
    FINANCE_UPDATE --> SHOP_SALES
    FINANCE_UPDATE --> UPKEEP
```

Sources: [src/openrct2/world/Park.cpp:400-600](), [src/openrct2/ride/Ride.cpp:391-436](), [src/openrct2/management/Finance.cpp]()

## Integration Patterns

The game logic systems integrate through several key patterns:

### State Synchronization
- `GameState_t` serves as the single source of truth
- Each subsystem reads from and writes to specific portions of game state
- Update order ensures consistency (e.g., vehicles update before collision detection)

### Event Propagation
- Vehicle crashes trigger news items and financial impacts
- Ride breakdowns affect guest satisfaction and park rating
- Guest actions influence ride popularity and queue lengths

### Spatial Queries
- Entities use `EntityTileList<T>` for efficient spatial lookups
- Pathfinding queries tile elements for navigation
- Collision detection uses map coordinates for vehicle-world interaction

Sources: [src/openrct2/GameState.h:29-139](), [src/openrct2/entity/EntityList.h](), [src/openrct2/world/Map.cpp:353-400]()

---

# Page: Game State and Simulation

# Game State and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Editor.cpp
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



This document covers the central game state management and simulation systems in OpenRCT2. It explains how the game world state is structured, stored, and updated each game tick to simulate the theme park experience.

For information about the user interface and rendering systems, see [UI System](#3). For details about specific game entities like guests and staff, see [Entity Management](#4.4). For ride-specific mechanics and physics, see [Ride and Vehicle System](#4.2).

## Purpose and Scope

The game state and simulation system encompasses:

- The central `GameState_t` structure that holds all game world data
- The main simulation loop that advances the game world each tick
- Coordination between different simulation subsystems (rides, vehicles, peeps, park management)
- State persistence and loading mechanisms
- Timing and synchronization for multiplayer compatibility

## Core Game State Structure

The entire game world state is contained within the `GameState_t` structure, which serves as the single source of truth for all simulation data.

```mermaid
graph TB
    subgraph "GameState_t Structure"
        GS["GameState_t"] --> DATE["Date & Time"]
        GS --> FINANCIAL["Financial Data"]
        GS --> PARK["Park State"]
        GS --> ENTITIES["Entity Registry"]
        GS --> RIDES["Ride Data"]
        GS --> RESEARCH["Research State"]
        GS --> CLIMATE["Climate Data"]
        GS --> SCENARIO["Scenario Info"]
        
        DATE --> CT["currentTicks"]
        DATE --> DT["date"]
        DATE --> GT["gameTimerPaused"]
        
        FINANCIAL --> CASH["cash"]
        FINANCIAL --> LOAN["bankLoan"]
        FINANCIAL --> EXP["expenditureTable"]
        
        PARK --> FLAGS["park.Flags"]
        PARK --> RATING["park.Rating"]
        PARK --> VALUE["park.Value"]
        PARK --> GUESTS["numGuestsInPark"]
        
        ENTITIES --> ER["entityRegistry"]
        ENTITIES --> SPAWNS["peepSpawns"]
        
        RIDES --> RM["ridesEndOfUsedRange"]
        RIDES --> RDATA["rides array"]
    end
```

The `GameState_t` structure is defined in [src/openrct2/GameState.h:29-143]() and contains all persistent game data including financial state, park parameters, entity data, and simulation settings.

**Sources:** [src/openrct2/GameState.h:29-143](), [src/openrct2/GameState.cpp:37-45]()

## Simulation Loop Architecture

The main simulation loop operates on a tick-based system where each game tick represents a fixed time interval. The simulation runs at 40 ticks per second, with each tick advancing the game world state.

```mermaid
graph TD
    START["Game Tick Start"] --> UPDATE["gameStateUpdateLogic()"]
    
    UPDATE --> DATE["DateUpdate()"]
    UPDATE --> SCENARIO["ScenarioUpdate()"]
    UPDATE --> CLIMATE["ClimateUpdate()"]
    UPDATE --> MAP["MapUpdateTiles()"]
    UPDATE --> PEEPS["PeepUpdateAll()"]
    UPDATE --> VEHICLES["VehicleUpdateAll()"]
    UPDATE --> RIDES["Ride::updateAll()"]
    UPDATE --> PARK["Park::Update()"]
    UPDATE --> RESEARCH["ResearchUpdate()"]
    UPDATE --> RATINGS["RideRatingsUpdateAll()"]
    
    VEHICLES --> VPHYSICS["Vehicle Physics"]
    VEHICLES --> VMOTION["Track Motion"]
    VEHICLES --> VSOUND["Vehicle Sounds"]
    
    RIDES --> OPERATIONS["Ride Operations"]
    RIDES --> BREAKDOWN["Breakdown Logic"]
    RIDES --> QUEUE["Queue Management"]
    
    PEEPS --> PATHFIND["Pathfinding"]
    PEEPS --> AI["Guest AI"]
    PEEPS --> STAFF["Staff Tasks"]
    
    PARK --> FINANCE["Financial Updates"]
    PARK --> GENERATION["Guest Generation"]
    PARK --> PRATING["Park Rating Calc"]
    
    DATE --> MONTH["Month Changes"]
    CLIMATE --> WEATHER["Weather Effects"]
    
    RESEARCH --> PROGRESS["Research Progress"]
    RESEARCH --> UNLOCK["Unlock Items"]
```

The main update function `gameStateUpdateLogic()` orchestrates all simulation subsystems in a specific order to ensure consistent state updates and proper dependency handling.

**Sources:** [src/openrct2/Game.cpp:400-450](), [src/openrct2/ride/Vehicle.cpp:619-633](), [src/openrct2/world/Park.cpp:500-600]()

## Key Simulation Subsystems

### Vehicle and Ride Simulation

The vehicle simulation system updates all active vehicles each tick, handling physics, track motion, and ride operations:

```mermaid
graph LR
    VUPDATE["VehicleUpdateAll()"] --> ITERATE["For Each Vehicle"]
    ITERATE --> VSTATUS["Check Vehicle Status"]
    VSTATUS --> MOTION["UpdateTrackMotion()"]
    VSTATUS --> PHYSICS["Apply Physics"]
    VSTATUS --> SOUND["Update Sounds"]
    VSTATUS --> RESTRAINTS["Handle Restraints"]
    
    MOTION --> FORWARD["Track Forward Motion"]
    MOTION --> COLLISION["Collision Detection"]
    MOTION --> STATION["Station Logic"]
    
    PHYSICS --> VELOCITY["Update Velocity"]
    PHYSICS --> ACCELERATION["Apply Forces"]
    PHYSICS --> GFORCES["Calculate G-Forces"]
    
    SOUND --> ENGINE["Engine Sounds"]
    SOUND --> LIFT["Lift Hill Audio"]
    SOUND --> SCREAMS["Passenger Screams"]
```

Each vehicle maintains its own state including position, velocity, and operational status. The `Vehicle::Update()` method handles the complete vehicle simulation cycle.

### Park Management Simulation

The park management system tracks financial performance, guest satisfaction, and overall park operations:

```mermaid
graph TB
    PARK["Park::Update()"] --> GUESTS["Update Guest Count"]
    PARK --> FINANCE["Financial Calculations"]
    PARK --> RATING["Park Rating Update"]
    PARK --> GENERATION["Guest Generation"]
    
    GUESTS --> COUNT["numGuestsInPark"]
    GUESTS --> HISTORY["Update History"]
    
    FINANCE --> INCOME["Calculate Income"]
    FINANCE --> EXPENSES["Track Expenses"]
    FINANCE --> PROFIT["Update Profit"]
    
    RATING --> RIDES["Evaluate Rides"]
    RATING --> SCENERY["Check Scenery"]
    RATING --> CLEANLINESS["Assess Cleanliness"]
    
    GENERATION --> PROBABILITY["Calculate Spawn Rate"]
    GENERATION --> SPAWN["Create New Guests"]
    GENERATION --> CAMPAIGNS["Marketing Effects"]
```

**Sources:** [src/openrct2/world/Park.cpp:157-300](), [src/openrct2/ride/Vehicle.cpp:619-633](), [src/openrct2/ride/Ride.cpp:1500-1700]()

## State Persistence and Loading

The game state can be saved and loaded through multiple file formats, with automatic conversion between legacy and modern formats:

```mermaid
graph LR
    subgraph "Save Formats"
        PARK[".park (OpenRCT2)"]
        SV6[".sv6 (RCT2)"]
        SV4[".sv4 (RCT1)"]
        SC6[".sc6 (RCT2 Scenario)"]
        SC4[".sc4 (RCT1 Scenario)"]
    end
    
    subgraph "Import Pipeline"
        PARK --> PARKFILE["ParkFile::Load()"]
        SV6 --> S6IMP["S6Importer::Import()"]
        SV4 --> S4IMP["S4Importer::Import()"]
        SC6 --> S6IMP
        SC4 --> S4IMP
    end
    
    subgraph "Game State Loading"
        PARKFILE --> GS["GameState_t"]
        S6IMP --> GS
        S4IMP --> GS
        
        GS --> INIT["Initialize Systems"]
        GS --> VALIDATE["Validate Data"]
        GS --> CONVERT["Convert Legacy Data"]
    end
```

The `ParkFile` class handles the native OpenRCT2 format with full fidelity, while the S4 and S6 importers convert legacy RCT1/RCT2 save files with appropriate data transformations.

**Sources:** [src/openrct2/park/ParkFile.cpp:134-151](), [src/openrct2/rct1/S4Importer.cpp:189-225](), [src/openrct2/rct2/S6Importer.cpp:347-380]()

## Timing and Synchronization

The simulation uses a deterministic tick-based timing system to ensure consistent behavior across different systems and network clients:

| Component | Update Frequency | Purpose |
|-----------|------------------|---------|
| Game Tick | 40 Hz | Main simulation step |
| Vehicle Updates | Every tick | Physics and motion |
| Peep Updates | Every tick | AI and pathfinding |
| Park Rating | Every 512 ticks | Performance evaluation |
| Financial Updates | Every tick | Money calculations |
| Research Progress | Every tick | Technology advancement |
| Guest Generation | Variable | Based on park conditions |

The `currentTicks` field in `GameState_t` tracks the absolute game time, while `gameTimerPaused` controls whether simulation advances. This tick-based approach ensures that save/load operations and network synchronization maintain perfect consistency.

**Sources:** [src/openrct2/GameState.h:80-85](), [src/openrct2/Game.cpp:400-450](), [src/openrct2/world/Park.cpp:200-250]()

## State Snapshots and Debugging

OpenRCT2 includes a snapshot system for debugging and development that can capture and restore complete game state:

```mermaid
graph LR
    SNAPSHOT["GameStateSnapshot_t"] --> ENTITIES["Entity Data"]
    SNAPSHOT --> PARK["Park Parameters"]
    SNAPSHOT --> TICK["Tick Counter"]
    SNAPSHOT --> RAND["Random State"]
    
    ENTITIES --> SERIALIZE["SerialiseSprites()"]
    PARK --> PARAMS["Park State Blob"]
    
    CAPTURE["Capture()"] --> STORE["Store Snapshot"]
    RESTORE["Restore()"] --> LOAD["Load Snapshot"]
    
    STORE --> BUFFER["Memory Buffer"]
    LOAD --> VALIDATE["Validate Compatibility"]
```

The snapshot system can capture the complete game state including all entities, park parameters, and random number generator state, enabling precise reproduction of game conditions for testing and debugging.

**Sources:** [src/openrct2/GameStateSnapshots.cpp:75-120](), [src/openrct2/GameStateSnapshots.cpp:200-250]()

---

# Page: Ride and Vehicle System

# Ride and Vehicle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/windows/Cheats.cpp
- src/openrct2-ui/windows/EditorInventionsList.cpp
- src/openrct2-ui/windows/EditorObjectSelection.cpp
- src/openrct2-ui/windows/Finances.cpp
- src/openrct2-ui/windows/Footpath.cpp
- src/openrct2-ui/windows/Guest.cpp
- src/openrct2-ui/windows/GuestList.cpp
- src/openrct2-ui/windows/InstallTrack.cpp
- src/openrct2-ui/windows/LoadSave.cpp
- src/openrct2-ui/windows/Map.cpp
- src/openrct2-ui/windows/Multiplayer.cpp
- src/openrct2-ui/windows/NewCampaign.cpp
- src/openrct2-ui/windows/NewRide.cpp
- src/openrct2-ui/windows/Park.cpp
- src/openrct2-ui/windows/Player.cpp
- src/openrct2-ui/windows/Research.cpp
- src/openrct2-ui/windows/Ride.cpp
- src/openrct2-ui/windows/RideList.cpp
- src/openrct2-ui/windows/Scenery.cpp
- src/openrct2-ui/windows/ShortcutKeys.cpp
- src/openrct2-ui/windows/Staff.cpp
- src/openrct2-ui/windows/StaffList.cpp
- src/openrct2-ui/windows/Themes.cpp
- src/openrct2-ui/windows/TileInspector.cpp
- src/openrct2-ui/windows/TopToolbar.cpp
- src/openrct2-ui/windows/TrackDesignPlace.cpp
- src/openrct2-ui/windows/TrackList.cpp
- src/openrct2-ui/windows/Viewport.cpp
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/actions/TrackDesignAction.cpp
- src/openrct2/management/Research.cpp
- src/openrct2/management/Research.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct1/T4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/rct2/T6Exporter.cpp
- src/openrct2/rct2/T6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/TrackDesign.cpp
- src/openrct2/ride/TrackDesign.h
- src/openrct2/ride/TrackDesignSave.cpp
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



The Ride and Vehicle System is a core component of OpenRCT2's game logic, responsible for simulating all attractions including ride operations, vehicle physics, and ride management. This system handles everything from roller coaster physics to gentle ride operations, shop management, and the complex interactions between rides, vehicles, and guests.

For information about ride construction user interface, see Construction Tools. For park management aspects of rides, see Park Management. For entity management of vehicles, see Entity Management.

## Core Data Model

At the heart of the ride system is the `Ride` struct, which maintains the state of each ride in the park. Every ride has a unique `RideId` and contains information about its type, status, ratings, and various properties.

```mermaid
classDiagram
    class Ride {
        RideId id
        ride_type_t type
        ObjectEntryIndex subtype
        RideMode mode
        RideStatus status
        String customName
        int32_t buildDate
        uint8_t numStations
        uint8_t numTrains
        uint8_t numCarsPerTrain
        VehicleColour vehicleColours[]
        TrackColour trackColours[]
        RatingTuple ratings
        EntityId vehicles[]
        RideStation stations[]
        +getStation(StationIndex) RideStation&
        +getTotalLength() int32_t
        +getTotalTime() int32_t
        +formatStatusTo(Formatter&)
    }

    class RideStation {
        CoordsXY Start
        uint8_t Height
        uint8_t Length
        TileCoordsXYZD Entrance
        TileCoordsXYZD Exit
        int32_t SegmentLength
        uint16_t SegmentTime
        uint8_t QueueTime
        uint16_t QueueLength
        +GetBaseZ() int32_t
        +SetBaseZ(int32_t)
        +GetStart() CoordsXYZ
    }
    
    Ride *-- RideStation : contains

    class Vehicle {
        EntityId id
        Type subType
        RideId ride
        uint8_t vehicle_type
        VehicleColour colours
        uint16_t TrackTypeAndDirection
        CoordsXYZ TrackLocation
        Status status
        +IsHead() bool
        +GetHead() Vehicle*
        +GetTrackType() TrackElemType
        +GetTrackDirection() uint8_t
    }
    
    Ride "1" -- "*" Vehicle : owns
```

Sources: [src/openrct2/ride/Ride.h:142-317](), [src/openrct2/ride/Ride.cpp:79-178](), [src/openrct2/ride/Vehicle.h:64-280]()

### Ride Structure

The `Ride` struct contains all data about a particular ride, including:

- Basic properties (ID, type, name, status)
- Physical properties (stations, vehicles, track colors)
- Operational properties (mode, status, capacity, waiting times)
- Statistical properties (ratings, income, guest satisfaction)
- Maintenance information (reliability, breakdown data, inspection intervals)

Rides are stored in a central collection managed by the `GameState`, accessible through the `GetRideManager()` function that returns all non-null rides.

### Station Structure

Each ride can have up to 4 stations (defined by `OpenRCT2::Limits::kMaxStationsPerRide`). Stations are stored in the `RideStation` array within each `Ride` object. Key station properties include:

- Location (`Start` coordinates and `Height`)
- Length of station platform
- Entrance and exit locations
- Queue properties (length, time, last peep in queue)
- Segment properties (length of track between stations, time to travel)

Sources: [src/openrct2/ride/Ride.h:79-99](), [src/openrct2/ride/Ride.cpp:309-313]()

## Ride Lifecycle

Rides in OpenRCT2 follow a well-defined lifecycle from creation to demolition.

```mermaid
stateDiagram-v2
    [*] --> Creation
    Creation --> Closed
    Closed --> Open
    Closed --> Testing
    Closed --> Simulating
    Open --> Closed
    Testing --> Closed
    Simulating --> Closed
    Closed --> Demolition
    Demolition --> [*]

    state Creation {
        AllocateRide --> BuildTrack
        BuildTrack --> PlaceEntranceExit
        PlaceEntranceExit --> SetRideParameters
    }

    state Open {
        [*] --> WaitingForPassengers
        WaitingForPassengers --> Departing
        Departing --> Traveling
        Traveling --> Arriving
        Arriving --> UnloadingPassengers
        UnloadingPassengers --> WaitingForPassengers
    }
```

Sources: [src/openrct2/ride/Ride.cpp:902-920](), [src/openrct2/ride/Vehicle.cpp:299-372]()

### Ride Creation

A new ride is created through the following process:

1. A ride ID is allocated using `GetNextFreeRideId()`
2. Memory is allocated for the ride using `RideAllocateAtIndex()`
3. The ride is initialized with default values
4. For tracked rides, track pieces are constructed
5. Entrance and exit points are placed
6. Ride parameters (mode, operating settings) are configured

### Ride Operation

Rides can exist in several operational states defined by `RideStatus`:

- `closed`: Ride is not operating, no guests can ride
- `open`: Ride is operating and accepting guests
- `testing`: Ride is running without guests for test data collection
- `simulating`: Similar to testing but for simulation purposes

During operation, rides undergo regular updates via `Ride::update()` which handles:

- Vehicle movement
- Guest loading/unloading
- Music playback
- Financial statistics
- Breakdowns and repairs

Each ride status contains its own vehicle state machine, with states like:
- `WaitingForPassengers`
- `WaitingToDepart`
- `Travelling`
- `Arriving`
- `UnloadingPassengers`

Sources: [src/openrct2/ride/Ride.cpp:959-1142](), [src/openrct2/ride/Vehicle.h:74-106]()

### Ride Ratings Calculation

Rides have three key ratings that determine their popularity and affect guest satisfaction:
- **Excitement**: How thrilling and interesting the ride is
- **Intensity**: How physically demanding the ride is  
- **Nausea**: How likely the ride is to make guests feel sick

These ratings are calculated through a complex system in `RideRatings.cpp` based on numerous factors:

**Physical Factors:**
- Track layout elements (drops, loops, turns, helixes, inversions)
- Maximum speed and average speed from `maxSpeed` and `averageSpeed`
- G-forces calculated by vehicle physics (`maxPositiveVerticalG`, `maxNegativeVerticalG`, `maxLateralG`)
- Ride length and duration from `getTotalLength()` and track timing
- Number of inversions (`numInversions`) and drops (`numDrops`)

**Environmental Factors:**
- Proximity to scenery and other rides
- Sheltered sections of track (`shelteredLength`)
- Underground and indoor sections
- Water effects and special elements

**Ride-Specific Modifiers:**
- Each ride type has unique rating multipliers and bonuses
- Operation mode affects ratings (e.g., launch vs. lift hill)
- Vehicle type modifications based on `CarEntry` properties

The ratings calculation system processes these through multiple passes, applying ride-type-specific formulas to generate the final `RatingTuple` stored in each ride. This directly impacts guest behavior, queue lengths, and park success.

Sources: [src/openrct2/ride/RideRatings.cpp:97-150](), [src/openrct2/ride/Ride.h:194-213](), [src/openrct2/ride/Vehicle.cpp:228-240]()

### Ride Demolition

Rides can be demolished through the `RideDemolishAction` which:
1. Validates if the ride can be demolished
2. Removes all track elements
3. Removes all vehicles
4. Frees up the ride ID by calling `RideDelete()`

Sources: [src/openrct2/ride/Ride.cpp:179-196]()

## Vehicle System

Vehicles are a crucial component of most rides, responsible for carrying guests and moving along the track.

```mermaid
classDiagram
    class Vehicle {
        EntityId id
        Type subType
        uint8_t Pitch
        uint8_t bank_rotation
        int32_t remaining_distance
        int32_t velocity
        int32_t acceleration
        RideId ride
        uint8_t vehicle_type
        VehicleColour colours
        uint16_t TrackTypeAndDirection
        CoordsXYZ TrackLocation
        Status status
        uint8_t num_peeps
        uint8_t next_free_seat
        EntityId peep[32]
        +Update()
        +GetHead() Vehicle*
        +TrainHead() Vehicle*
        +TrainTail() Vehicle*
        +UpdateTrackMotion() int32_t
        +GetGForces() GForces
    }

    class GForces {
        int32_t VerticalG
        int32_t LateralG
    }

    Vehicle -- GForces : calculates

    class VehicleTrackSubposition {
        <<enumeration>>
        Default
        ChairliftGoingOut
        ChairliftGoingBack
        ChairliftStartBullwheel
        ChairliftEndBullwheel
        GoKartsLeftLane
        GoKartsRightLane
        MiniGolfPathA9
        ReverserRCFrontBogie
    }

    Vehicle -- VehicleTrackSubposition : has

    class CarEntry {
        uint8_t NumSeats
        int8_t SeatRotationAngle
        uint16_t SpriteWidth
        uint16_t SpriteHeightNegative
        uint16_t SpriteHeightPositive
        uint32_t Spacing
        uint16_t Mass
        int8_t PoweredAcceleration
        int8_t PoweredMaxSpeed
    }

    Vehicle -- CarEntry : refers to
```

Sources: [src/openrct2/ride/Vehicle.h:64-285](), [src/openrct2/ride/Vehicle.cpp:85-404]()

### Vehicle Structure

Vehicles are represented by the `Vehicle` struct, which inherits from `EntityBase`. Key attributes include:

- Basic properties (ID, type, ride ID)
- Physical properties (location, direction, speed, acceleration)
- Visual properties (colors, animation state)
- Operational properties (status, current track, passengers)

Vehicles are organized into trains, where multiple vehicles can be linked together:
- The first vehicle is the "head" (Type::Head)
- Subsequent vehicles are "tails" (Type::Tail)
- Linked through `next_vehicle_on_train` and other pointers

### Vehicle Physics and Movement

Vehicle movement is handled primarily by `UpdateTrackMotion()` which implements realistic physics simulation:

1. Gets the current vehicle position and direction from `TrackLocation` and `TrackTypeAndDirection`
2. Calculates acceleration based on multiple factors:
   - Gravitational forces based on track pitch
   - Powered acceleration from ride motors
   - Braking forces from brake track elements
   - Air resistance and friction
3. Updates velocity with realistic constraints (maximum speeds, momentum conservation)
4. Moves the vehicle along the track using precise distance calculations
5. Handles special track elements (stations, block brakes, boosters, cable lifts)
6. Updates G-forces which directly affect ride ratings and guest satisfaction

Key physics constants defined in the system:
- `kVehicleMaxSpinSpeed` and `kVehicleMinSpinSpeed` for spinning rides
- `kVehicleStoppingSpinSpeed` for controlled stopping
- Track speed shift amounts for precise calculations

Different ride types have specialized movement logic:
- Roller coasters with full physics simulation including momentum and G-forces
- Gentle rides with predetermined movement patterns
- Tracked transport rides with constant regulated speeds
- Special rides like dodgems with collision detection

The physics system also handles vehicle collisions through `DodgemsCarWouldCollideAt()` and maintains vehicle chains through linked list pointers (`next_vehicle_on_train`, `prev_vehicle_on_ride`).

Sources: [src/openrct2/ride/Vehicle.cpp:228-350](), [src/openrct2/ride/Vehicle.cpp:75-84](), [src/openrct2/ride/Vehicle.h:137-214]()

### Vehicle-Track Interaction

Vehicles interact with tracks through:

- `TrackLocation`: The current track piece location
- `TrackTypeAndDirection`: Encoding of the track element type and direction
- Track progress: How far along the current track piece the vehicle is

The `VehicleTrackSubposition` enum determines how a vehicle is positioned on special track pieces such as:
- Chairlifts
- Go-karts with multiple lanes
- Reverser roller coasters
- Mini golf paths

Sources: [src/openrct2/ride/Vehicle.cpp:76-82](), [src/openrct2/ride/Vehicle.h:195-214]()

## Track System

The track system defines the physical layout of rides, consisting of various track pieces that vehicles move along.

```mermaid
classDiagram
    class TrackElement {
        <<TileElement>>
        GetRideIndex() RideId
        GetTrackType() TrackElemType
        GetSequenceIndex() uint8_t
        GetStationIndex() StationIndex
        GetBrakeBoosterSpeed() uint8_t
        IsInverted() bool
        HasCableLift() bool
        IsStation() bool
    }

    class TrackElemType {
        <<enumeration>>
        Flat
        EndStation
        BeginStation
        MiddleStation
        25DegUp
        60DegUp
        FlatToUp25
        Up25ToUp60
        LeftQuarterTurn5Tiles
        RightQuarterTurn5Tiles
        LeftBankedQuarterTurn5Tiles
        LeftVerticalLoop
        ...many more types...
    }
    
    TrackElement -- TrackElemType : uses

    class TrackElementDescriptor {
        TrackDefinition definition
        SequenceDescriptor* sequences
        uint8_t numSequences
        TrackCurve* trackCurve
        SpriteGroup spriteGroup
        +GetClearanceZ(CoordsXYZ, TrackElement*, int16_t*)
    }
    
    TrackElement -- TrackElementDescriptor : described by

    class PitchAndRoll {
        TrackPitch pitch
        TrackRoll roll
    }
    
    TrackElementDescriptor -- PitchAndRoll : defines
```

Sources: [src/openrct2/ride/Track.h:26-145](), [src/openrct2/ride/TrackData.h:19-52](), [src/openrct2/ride/TrackData.cpp:22-88]()

### Track Elements

Track elements are stored as `TrackElement` objects which inherit from `TileElement` and are placed on the game's map tiles. Key properties include:

- Track type (flat, slope, curve, special elements)
- Ride index (which ride the track belongs to)
- Sequence index (position within a multi-tile track piece)
- Station index (if part of a station)
- Special properties (brake speed, cable lift, inversion)

### Track Types

OpenRCT2 has a comprehensive set of track types defined in the `TrackElemType` enum, including:

- Basic segments (flat, slopes, curves)
- Special elements (loops, corkscrews, helixes)
- Stations and utility pieces (block brakes, on-ride photos)
- Ride-specific elements (water splashes, reverser sections)

Each track type is associated with metadata in `TrackElementDescriptor` which defines:
- Physical properties (size, shape, clearance heights)
- Start and end pitch/roll (for connecting to other pieces)
- Sequence information for multi-tile pieces

Sources: [src/openrct2/ride/Track.cpp:44-74](), [src/openrct2/ride/TrackData.cpp:31-77]()

### Track Connections

Tracks connect to each other through a system of matching pitches and rolls:

- `TrackPitchAndRollStart()`: Gets the initial pitch and roll of a track piece
- `TrackPitchAndRollEnd()`: Gets the ending pitch and roll of a track piece
- `TrackIsConnectedByShape()`: Determines if two track elements can connect

Track connections are managed through helper functions like:
- `TrackBlockGetNext()`: Find the next track element in sequence
- `TrackBlockGetPrevious()`: Find the previous track element
- `Ride::findTrackGap()`: Locate disconnected track sections

Sources: [src/openrct2/ride/Track.cpp:499-700](), [src/openrct2/ride/Track.cpp:59-74]()

## Ride Construction

The ride construction system handles the building and modification of rides.

```mermaid
stateDiagram-v2
    [*] --> RIDE_CONSTRUCTION_STATE_0
    RIDE_CONSTRUCTION_STATE_0 --> RIDE_CONSTRUCTION_STATE_SELECTED
    RIDE_CONSTRUCTION_STATE_SELECTED --> RIDE_CONSTRUCTION_STATE_FRONT
    RIDE_CONSTRUCTION_STATE_SELECTED --> RIDE_CONSTRUCTION_STATE_BACK
    RIDE_CONSTRUCTION_STATE_FRONT --> RIDE_CONSTRUCTION_STATE_SELECTED
    RIDE_CONSTRUCTION_STATE_BACK --> RIDE_CONSTRUCTION_STATE_SELECTED
    RIDE_CONSTRUCTION_STATE_SELECTED --> RIDE_CONSTRUCTION_STATE_PLACE
    RIDE_CONSTRUCTION_STATE_PLACE --> RIDE_CONSTRUCTION_STATE_SELECTED
    RIDE_CONSTRUCTION_STATE_SELECTED --> ENTRANCE_EXIT_PLACEMENT
    ENTRANCE_EXIT_PLACEMENT --> RIDE_CONSTRUCTION_STATE_SELECTED
    RIDE_CONSTRUCTION_STATE_SELECTED --> [*]
    
    state ENTRANCE_EXIT_PLACEMENT {
        [*] --> ENTRANCE_PLACEMENT
        ENTRANCE_PLACEMENT --> EXIT_PLACEMENT
        EXIT_PLACEMENT --> [*]
    }
```

Sources: [src/openrct2/ride/RideConstruction.h:36-57](), [src/openrct2-ui/windows/RideConstruction.cpp:71-88]()

### Construction States

Ride construction operates through a state machine managed by the `_rideConstructionState` global variable, with states including:

- `RIDE_CONSTRUCTION_STATE_0`: Initial state
- `RIDE_CONSTRUCTION_STATE_SELECTED`: Track piece selected but not placed
- `RIDE_CONSTRUCTION_STATE_FRONT`/`BACK`: Building forward or backward
- `RIDE_CONSTRUCTION_STATE_PLACE`: Placing a selected track piece
- `RIDE_CONSTRUCTION_STATE_ENTRANCE_EXIT`: Placing entrance/exit

Each state has specific UI interactions and validation logic to guide the construction process.

### Track Placement

Track placement involves:

1. Selecting a track type and direction
2. Validating the placement (clearance, connection to existing tracks)
3. Calculating the cost
4. Creating the track elements on the map

Special track pieces like slopes, curves, and banked tracks have additional validation to ensure proper connections.

Sources: [src/openrct2/ride/RideConstruction.cpp:84-178](), [src/openrct2-ui/windows/RideConstruction.cpp:213-401]()

### Entrance/Exit Placement

Entrances and exits are critical for functional rides:

1. Each station requires at least one entrance and one exit
2. Placement is validated to ensure they connect to paths
3. Entrances and exits are stored in the station's `Entrance` and `Exit` fields

The process is managed by `RideEntranceExitPlaceAction` which handles validation and placement.

Sources: [src/openrct2/ride/Track.cpp:117-147](), [src/openrct2/ride/Ride.cpp:1024-1046]()

## Integration with Other Systems

The ride and vehicle system integrates with numerous other OpenRCT2 systems through well-defined interfaces:

#### System Integration Architecture
```mermaid
flowchart TD
    RideVehicleSystem["Ride & Vehicle System<br/>(Ride.cpp, Vehicle.cpp)"] --> |"VehicleUpdateAll()<br/>UpdateTrackMotion()"| EntitySystem["Entity Management<br/>(EntityRegistry)"]
    RideVehicleSystem --> |"TrackElement placement<br/>MapGetFirstElementAt()"| MapSystem["Map & World<br/>(Map.cpp, TileElement)"]
    RideVehicleSystem --> |"Guest.EnterVehicle()<br/>queueInsertGuestAtFront()"| PeepSystem["Peep System<br/>(Guest.cpp, Peep.h)"]
    RideVehicleSystem --> |"calculateIncomePerHour()<br/>Finance updates"| FinanceSystem["Finance System<br/>(Finance.cpp)"]
    RideVehicleSystem --> |"Audio::Play()<br/>Music playback"| AudioSystem["Audio System<br/>(Audio.cpp)"]
    RideVehicleSystem --> |"Paint functions<br/>Vehicle rendering"| RenderSystem["Paint System<br/>(Vehicle paint files)"]
    
    EntitySystem --> |"Vehicle entity updates<br/>TrainManager::View()"| RideVehicleSystem
    PeepSystem --> |"Guest thoughts<br/>Ride popularity"| RideVehicleSystem
    MapSystem --> |"Track data<br/>TrackElement properties"| RideVehicleSystem
```

Sources: [src/openrct2/ride/Ride.cpp:619-633](), [src/openrct2/ride/Vehicle.cpp:10-77](), [src/openrct2/ride/TrainManager.h:25-35]()

### Guest Interaction

Rides interact with guests through a sophisticated queue and boarding system:

**Queue Management:**
- Guests queue at ride entrances using the `RideStation.LastPeepInQueue` linked list
- `getTotalQueueLength()` calculates total guests waiting across all stations
- `getQueueHeadGuest()` finds the next guest to board
- `updateQueueLength()` maintains accurate queue counts
- `queueInsertGuestAtFront()` handles priority boarding

**Vehicle Boarding Process:**
- Vehicle `peep[]` array stores up to 32 guests per vehicle
- `num_peeps` tracks current occupancy, `num_seats` defines capacity
- `next_free_seat` manages seat assignment
- `peep_tshirt_colours[]` stores guest appearance for rendering

**Experience Effects:**
- Vehicle G-forces affect guest happiness and nausea
- Ride ratings influence guest satisfaction and repeat visits
- `RideUseSystem` tracks guest ride history and preferences
- Guest thoughts are generated based on ride experience quality

The boarding and unloading process is managed through vehicle status states like `WaitingForPassengers`, `UnloadingPassengers`, and integrated with the main game loop through `VehicleUpdateAll()`.

Sources: [src/openrct2/ride/Ride.cpp:316-360](), [src/openrct2/ride/Vehicle.h:160-165](), [src/openrct2/ride/Vehicle.cpp:640-686]()

### Financial System Integration

Rides are the primary revenue generators in OpenRCT2's economy:

**Revenue Generation:**
- Primary entrance fees through `price[0]` (validated by `RideGetPrice()`)
- Secondary items (photos, merchandise) through `price[1]`
- Shop and stall sales for commercial rides
- On-ride photo sales tracked via `numSecondaryItemsSold`

**Cost Management:**
- Ride upkeep costs deducted regularly via `upkeepCost`
- Construction costs during building phase
- Staff wages for ride operators and mechanics

**Financial Calculations:**
The `calculateIncomePerHour()` method performs complex revenue projection:
1. Calculates customers per hour using `RideCustomersPerHour()`
2. Determines profit margin by subtracting item costs from prices
3. Accounts for photo sales ratios and guest purchasing patterns
4. Projects hourly income based on throughput and pricing

**Value Impact:**
- Individual ride values contribute to total park value
- Ride popularity affects guest admission decisions
- Breakdown costs and maintenance expenses reduce profitability

The financial system integrates with the broader park economy through regular updates in the main game loop.

Sources: [src/openrct2/ride/Ride.cpp:392-436](), [src/openrct2/ride/Ride.h:261-291](), [src/openrct2/ride/RideData.h:45-67]()

### Maintenance and Reliability System

Rides require comprehensive maintenance through an integrated reliability system:

**Inspection Schedule:**
- `inspectionInterval` defines maintenance frequency (10 minutes to 2 hours, or never)
- `lastInspectionTime` tracks when last inspection occurred
- Staff mechanics are automatically assigned via `RideCallClosestMechanic()`

**Breakdown Mechanics:**
- `reliability` percentage affects breakdown probability (0-255 scale)
- `unreliabilityFactor` increases over time, making failures more likely
- `breakdownReason` and `breakdownReasonPending` track current issues
- Specific breakdown types: safety cut-out, restraints stuck, vehicle malfunction

**Maintenance Operations:**
- `mechanicStatus` tracks current maintenance state
- `FindClosestMechanic()` assigns staff to broken rides
- Ride refurbishment through `RideRefurbishmentAction` restores full reliability
- `downTime` tracks cumulative breakdown duration

**Age and Deterioration:**
- `buildDate` determines ride age affecting reliability decay
- Older rides require more frequent maintenance
- Ride refurbishment becomes necessary as unreliability increases

The system integrates with staff AI, guest satisfaction, and park operations to create realistic maintenance challenges.

Sources: [src/openrct2/ride/Ride.cpp:121-132](), [src/openrct2/ride/Ride.h:285-301](), [src/openrct2/ride/Ride.cpp:1092-1142]()

## Ride Types and Classification

OpenRCT2 includes a wide variety of ride types, each with unique behavior and properties.

Rides are broadly classified into three categories:

1. **Rides** - Traditional attractions with vehicles and tracks
2. **Shop or Stalls** - Commercial facilities that sell items
3. **Kiosks or Facilities** - Information booths, toilets, etc.

Each ride type is defined by its `RideTypeDescriptor` which contains type-specific properties and behavior flags.

Sources: [src/openrct2/ride/Ride.h:117-122](), [src/openrct2/ride/RideTypes.h:10-17]()

## Summary

The Ride System is a complex and central component of OpenRCT2, managing all attractions from creation to demolition. It interfaces with multiple other systems to create the rich and interactive experience of managing a theme park.

Key components include:
- The `Ride` struct as the central data structure
- Vehicle system for guest transportation
- Track system for defining ride layouts
- Construction system for building rides
- Ratings system for evaluating ride quality

Understanding the Ride System is essential for developers working on ride-related features, bug fixes, or enhancements to OpenRCT2.

---

# Page: Map and World

# Map and World

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/Game.cpp
- src/openrct2/Game.h
- src/openrct2/actions/BannerPlaceAction.cpp
- src/openrct2/actions/FootpathPlaceAction.cpp
- src/openrct2/actions/LargeSceneryPlaceAction.cpp
- src/openrct2/actions/MazePlaceTrackAction.cpp
- src/openrct2/actions/MazeSetTrackAction.cpp
- src/openrct2/actions/ParkEntrancePlaceAction.cpp
- src/openrct2/actions/RideEntranceExitPlaceAction.cpp
- src/openrct2/actions/SmallSceneryPlaceAction.cpp
- src/openrct2/actions/TrackPlaceAction.cpp
- src/openrct2/actions/TrackRemoveAction.cpp
- src/openrct2/actions/WallPlaceAction.cpp
- src/openrct2/network/NetworkAction.cpp
- src/openrct2/network/NetworkAction.h
- src/openrct2/scripting/bindings/world/ScTileElement.cpp
- src/openrct2/scripting/bindings/world/ScTileElement.hpp
- src/openrct2/world/Banner.cpp
- src/openrct2/world/Banner.h
- src/openrct2/world/Footpath.cpp
- src/openrct2/world/Footpath.h
- src/openrct2/world/Map.cpp
- src/openrct2/world/Map.h
- src/openrct2/world/MapAnimation.cpp
- src/openrct2/world/MapAnimation.h
- src/openrct2/world/TileInspector.cpp
- src/openrct2/world/Wall.cpp

</details>



The Map and World system is a foundational component of OpenRCT2 that defines the physical environment of the game. This document describes the structure of the game world, coordinate systems, tile elements, terrain management, and related functions that facilitate world building and interaction. For specific information about rides, see [Ride System](#3.1), and for guest and staff management, see [Park Management](#3.3).

## Map Structure Overview

In OpenRCT2, the game world is structured as a grid of tiles. Each tile can contain multiple tile elements stacked vertically, with the surface element always at the bottom, forming the foundation. The map has configurable dimensions within technical limits and serves as the foundation for all gameplay.

```mermaid
graph TD
    subgraph "Map Structure"
        Map["Map Grid"] --> Tiles["Tiles (x,y coordinates)"]
        Tiles --> TileElements["Tile Elements (vertical stack)"]
        TileElements --> SurfaceElement["Surface Element (always present)"]
        TileElements --> PathElement["Path Element (optional)"]
        TileElements --> TrackElement["Track Element (optional)"]
        TileElements --> SceneryElement["Scenery Element (optional)"]
        TileElements --> WallElement["Wall Element (optional)"]
        TileElements --> EntranceElement["Entrance Element (optional)"]
        TileElements --> BannerElement["Banner Element (optional)"]
    end
```

Sources: [src/openrct2/world/Map.h:10-61](), [src/openrct2/world/Map.cpp:108-181]()

## Coordinate Systems

OpenRCT2 uses multiple coordinate systems to represent positions in the game world:

```mermaid
classDiagram
    class CoordsXY {
        int32_t x
        int32_t y
        +IsNull()
        +ToCoordsXYZ()
    }
    
    class CoordsXYZ {
        int32_t x
        int32_t y
        int32_t z
        +IsNull()
        +ToTileCoordsXYZ()
    }
    
    class TileCoordsXY {
        int32_t x
        int32_t y
        +ToCoordsXY()
    }
    
    class TileCoordsXYZ {
        int32_t x
        int32_t y
        int32_t z
        +ToCoordsXYZ()
    }
    
    CoordsXY <|-- CoordsXYZ : extends
    CoordsXY -- TileCoordsXY : converts
    CoordsXYZ -- TileCoordsXYZ : converts
```

Key coordinate concepts:

1. **World Coordinates (CoordsXY/CoordsXYZ)**: Precise positions in the world measured in units.
   - One tile is `kCoordsXYStep` (32) units wide/deep
   - Height is measured in `kCoordsZStep` (8) units

2. **Tile Coordinates (TileCoordsXY/TileCoordsXYZ)**: Tile-based addressing for the map grid.
   - Each increment represents one full tile
   - Used for functions that operate on whole tiles

3. **Map size constants**:
   - `kMinimumMapSizeTechnical`: 5 tiles (technical minimum)
   - `kMaximumMapSizeTechnical`: 1001 tiles (technical maximum)
   - Practical map size range: 3-999 tiles
   - Default map size: 150x150 tiles

Sources: [src/openrct2/world/Map.h:19-44](), [src/openrct2/world/Map.cpp:133-147]()

## Tile Elements

Tile elements are the basic building blocks of the park. Each element represents a specific object or terrain feature in the world.

```mermaid
classDiagram
    class TileElement {
        uint8_t type
        uint8_t flags
        uint8_t baseHeight
        uint8_t clearanceHeight
        +GetType()
        +GetBaseZ()
        +GetClearanceZ()
        +IsLastForTile()
        +IsGhost()
    }
    
    class SurfaceElement {
        uint8_t slope
        uint8_t surfaceStyle
        uint8_t edgeStyle
        uint8_t ownership
        uint8_t waterHeight
        +GetSlope()
        +GetWaterHeight()
        +GetOwnership()
    }
    
    class PathElement {
        uint8_t edges
        uint8_t corners
        bool isQueue
        bool isSloped
        +GetEdges()
        +GetSlopeDirection()
        +IsQueue()
    }
    
    class TrackElement {
        uint8_t trackType
        RideId rideIndex
        StationIndex stationIndex
        +GetTrackType()
        +GetRideIndex()
    }
    
    TileElement <|-- SurfaceElement : inherits
    TileElement <|-- PathElement : inherits
    TileElement <|-- TrackElement : inherits
    TileElement <|-- SmallSceneryElement : inherits
    TileElement <|-- LargeSceneryElement : inherits
    TileElement <|-- WallElement : inherits
    TileElement <|-- EntranceElement : inherits
    TileElement <|-- BannerElement : inherits
```

### Element Types

1. **Surface Element**: Defines the base terrain of a tile including height, slope, surface style, and water level.
2. **Path Element**: Represents footpaths for guests and staff, including queue lines for rides.
3. **Track Element**: Components of rides and track-based attractions.
4. **Scenery Elements**: Decorative objects including small scenery, large scenery, and walls.
5. **Entrance Element**: Ride entrances/exits and park entrances.
6. **Banner Element**: Signs and banners that can be placed on paths or attached to buildings.

Sources: [src/openrct2/world/Map.cpp:420-457](), [src/openrct2/world/Map.h:50-64]()

## Map Storage and Access

The map is stored as a vector of `TileElement` objects with a `TilePointerIndex` spatial index for efficient lookup.

```mermaid
graph TD
    subgraph "Map Storage System"
        gameState["GameState_t"]
        tileElements["std::vector<TileElement>"]
        tileIndex["TilePointerIndex<TileElement> _tileIndex"]
        tileElementsInUse["_tileElementsInUse counter"]
        
        gameState -->|contains| tileElements["tileElements"]
        tileIndex -->|indexes by x,y| tileElements
        tileElementsInUse -->|tracks usage| tileElements
    end

    subgraph "Spatial Indexing"
        coordinates["TileCoordsXY coordinates"]
        indexCalculation["index = x + (y * mapSize)"]
        firstElementPointer["pointer to first element"]
        
        coordinates -->|converted via| indexCalculation
        indexCalculation -->|maps to| firstElementPointer
        firstElementPointer -->|points into| tileElements
    end

    subgraph "Access Methods"
        MapGetFirstElementAt["MapGetFirstElementAt()"]
        MapGetNthElementAt["MapGetNthElementAt()"]
        MapGetSurfaceElementAt["MapGetSurfaceElementAt()"]
        MapGetPathElementAt["MapGetPathElementAt()"]
        TileElementIterator["TileElementIterator"]
        TileElementsView["TileElementsView<T>"]
        
        MapGetFirstElementAt -->|uses| tileIndex
        MapGetNthElementAt -->|walks from| MapGetFirstElementAt
        MapGetSurfaceElementAt -->|specialized lookup| TileElementsView
        MapGetPathElementAt -->|specialized lookup| TileElementsView
        TileElementIterator -->|traverses sequentially| tileElements
        TileElementsView -->|templated iteration| MapGetFirstElementAt
    end
```

The `TilePointerIndex` provides O(1) access to the first element at any tile coordinate. Elements within a tile are stored consecutively and linked via the `IsLastForTile` flag. Key access patterns:

- `MapGetFirstElementAt(coords)`: Returns pointer to first element via spatial index
- `MapGetNthElementAt(coords, n)`: Walks n elements from the first element
- `TileElementsView<T>`: Template-based iteration over elements of specific type
- `TileElementIterator`: Sequential iteration across entire map with tile-by-tile traversal

The system maintains `_tileElementsInUse` to track actual usage separate from allocated capacity, enabling efficient memory management through `ReorganiseTileElements()`.

Sources: [src/openrct2/world/Map.cpp:108-162](), [src/openrct2/world/Map.cpp:346-393](), [src/openrct2/world/TileElementsView.h:1-50]()

## Map Manipulation

The system provides functions to modify the map by adding, removing, or altering elements.

```mermaid
graph LR
    subgraph "Map Modification"
        TileElementInsert["TileElementInsert()"]
        TileElementRemove["TileElementRemove()"]
        ReorganiseTileElements["ReorganiseTileElements()"]
        MapCheckCapacityAndReorganise["MapCheckCapacityAndReorganise()"]
        
        TileElementInsert -->|adds element| Map
        TileElementRemove -->|removes element| Map
        MapCheckCapacityAndReorganise -->|if needed| ReorganiseTileElements
        TileElementInsert -->|may call| MapCheckCapacityAndReorganise
    end
```

Important manipulation functions:
- `TileElementInsert()`: Adds a new element to a tile
- `TileElementRemove()`: Removes an element from a tile
- `ReorganiseTileElements()`: Optimizes storage of tile elements
- `MapInit()`: Initializes the map with default surface elements

Sources: [src/openrct2/world/Map.cpp:1177-1295](), [src/openrct2/world/Map.cpp:464-484]()

## Terrain and Land Management

The terrain system handles the shape and properties of the land surface, which forms the foundation of the park.

```mermaid
graph TD
    subgraph "Terrain Features"
        SurfaceElement["Surface Element"]
        
        Height["Base Height (0-255)"]
        Slope["Slope (flat/corners/sides)"]
        TerrainType["Surface Style"]
        EdgeType["Edge Style"]
        WaterLevel["Water Height"]
        
        SurfaceElement -->|defines| Height
        SurfaceElement -->|defines| Slope
        SurfaceElement -->|defines| TerrainType
        SurfaceElement -->|defines| EdgeType
        SurfaceElement -->|optional| WaterLevel
    end
    
    subgraph "Height Functions"
        TileElementHeight["TileElementHeight()"]
        TileElementWaterHeight["TileElementWaterHeight()"]
        MapGetHighestZ["MapGetHighestZ()"]
        
        TileElementHeight -->|calculates height at| Position
        TileElementWaterHeight -->|gets water level at| Position
        MapGetHighestZ -->|finds maximum height at| Position
    end
```

Key terrain features:
- Height values range from `kMinimumLandHeight` (2) to `kMaximumLandHeight` (254)
- Slopes can be flat, corners up/down, or sides up/down
- Water has its own height value independent of land height

Height calculation functions:
- `TileElementHeight()`: Calculates the exact height at a position, accounting for slopes
- `MapGetCornerHeight()`: Gets the height at a specific corner of a tile
- `MapGetHighestLandHeight()` / `MapGetLowestLandHeight()`: Find extreme heights in an area

Sources: [src/openrct2/world/Map.cpp:549-712](), [src/openrct2/world/Map.cpp:953-1016]()

## Land Ownership and Rights

The map tracks land ownership and construction rights, which affect what players can build and where.

```mermaid
graph TD
    subgraph "Land Ownership"
        OwnershipFlags["Ownership Flags (in SurfaceElement)"]
        
        OWNERSHIP_OWNED["OWNERSHIP_OWNED<br>(Can build on land)"]
        OWNERSHIP_CONSTRUCTION_RIGHTS["OWNERSHIP_CONSTRUCTION_RIGHTS_OWNED<br>(Can build above land)"]
        OWNERSHIP_AVAILABLE["OWNERSHIP_AVAILABLE<br>(Land available for purchase)"]
        OWNERSHIP_CONSTRUCTION_RIGHTS_AVAILABLE["OWNERSHIP_CONSTRUCTION_RIGHTS_AVAILABLE<br>(Rights available for purchase)"]
        
        OwnershipFlags -->|may include| OWNERSHIP_OWNED
        OwnershipFlags -->|may include| OWNERSHIP_CONSTRUCTION_RIGHTS
        OwnershipFlags -->|may include| OWNERSHIP_AVAILABLE
        OwnershipFlags -->|may include| OWNERSHIP_CONSTRUCTION_RIGHTS_AVAILABLE
    end
    
    subgraph "Ownership Functions"
        MapIsLocationOwned["MapIsLocationOwned()"]
        MapIsLocationInPark["MapIsLocationInPark()"]
        MapCanBuildAt["MapCanBuildAt()"]
        MapCountRemainingLandRights["MapCountRemainingLandRights()"]
        
        MapIsLocationOwned -->|checks| OwnershipFlags
        MapIsLocationInPark -->|checks| OwnershipFlags
        MapCanBuildAt -->|uses| MapIsLocationOwned
        MapCountRemainingLandRights -->|counts| OWNERSHIP_AVAILABLE
    end
```

Key ownership concepts:
- Full land ownership allows building on and modifying the land
- Construction rights allow building above the land (like elevated paths and tracks)
- Land can be marked as available for purchase
- Functions check these flags to determine if actions are allowed

Sources: [src/openrct2/world/Map.cpp:834-896](), [src/openrct2/world/Map.cpp:486-520]()

## Footpath System

The footpath system enables guests and staff to navigate through the park.

```mermaid
graph TD
    subgraph "Footpath Components"
        PathElement["Path Element"]
        
        Edges["Edges (connections to adjacent tiles)"]
        Corners["Corners (diagonal connections)"]
        Slope["Slope (for changing elevation)"]
        QueueLine["Queue Line flag (for ride queues)"]
        Additions["Path Additions (benches, lamps, bins)"]
        
        PathElement -->|has| Edges
        PathElement -->|may have| Corners
        PathElement -->|may have| Slope
        PathElement -->|may be| QueueLine
        PathElement -->|may have| Additions
    end
    
    subgraph "Path Functions"
        FootpathConnectEdges["FootpathConnectEdges()"]
        FootpathUpdatePathWideFlags["FootpathUpdatePathWideFlags()"]
        FootpathRemoveLitter["FootpathRemoveLitter()"]
        FootpathQueueChain["FootpathQueueChain()"]
        
        FootpathConnectEdges -->|connects| Paths
        FootpathUpdatePathWideFlags -->|updates| Appearance
        FootpathRemoveLitter -->|cleans| PathElement
        FootpathQueueChain -->|manages| QueueLines
    end
```

Key path features:
- Paths connect to adjacent tiles through edges (4-bit edge mask)
- Corner connections allow diagonal paths (4-bit corner mask)
- Slopes connect paths at different elevations using `GetSlopeDirection()`
- Queue lines connect to ride entrances via `FootpathChainRideQueue()`
- Path additions provide functionality and decoration

### Pathfinding and Connectivity

The footpath system includes sophisticated pathfinding logic for connecting paths automatically:

```mermaid
graph TD
    subgraph "Path Connection System"
        FootpathConnectEdges["FootpathConnectEdges()"]
        NeighborList["FootpathNeighbourList"]
        ConnectionLogic["Loc6A6C85() / Loc6A6D7E()"]
        
        FootpathConnectEdges -->|builds| NeighborList
        FootpathConnectEdges -->|calls| ConnectionLogic
        ConnectionLogic -->|checks| AdjacentTiles["Adjacent tiles"]
    end
    
    subgraph "Connection Types"
        PathToPath["Path-to-Path connections"]
        PathToTrack["Path-to-Track connections"]
        PathToEntrance["Path-to-Entrance connections"]
        PathToEdge["Path-to-Map Edge connections"]
        
        ConnectionLogic -->|handles| PathToPath
        ConnectionLogic -->|handles| PathToTrack
        ConnectionLogic -->|handles| PathToEntrance
        ConnectionLogic -->|handles| PathToEdge
    end
    
    subgraph "Queue Management"
        FootpathQueueChainReset["FootpathQueueChainReset()"]
        FootpathQueueChainPush["FootpathQueueChainPush()"]
        FootpathChainRideQueue["FootpathChainRideQueue()"]
        
        FootpathQueueChainReset -->|clears| QueueChain["_footpathQueueChain[]"]
        FootpathQueueChainPush -->|adds to| QueueChain
        FootpathChainRideQueue -->|builds| QueueConnections["Queue connections to rides"]
    end
```

The connection system automatically determines which adjacent tiles should connect based on:
- Height compatibility (flat paths or matching slopes)
- Tile content (paths, track pieces, entrances)
- Wall obstructions via `WallInTheWay()`
- Ride queue constraints and station connections

Path connectivity uses `MapCoordIsConnected()` to verify connections between tiles, checking edge flags and slope directions for compatibility.

Sources: [src/openrct2/world/Footpath.cpp:110-445](), [src/openrct2/world/Footpath.cpp:740-849](), [src/openrct2/world/Footpath.h:22-155]()

## Track Design and Placement

The track design system handles creating, saving, and placing ride tracks on the map.

```mermaid
graph TD
    subgraph "Track Design Structure"
        TrackDesign["TrackDesign"]
        TrackElements["trackElements (track pieces)"]
        EntranceElements["entranceElements (entrances/exits)"]
        MazeElements["mazeElements (for maze rides)"]
        SceneryElements["sceneryElements (nearby scenery)"]
        
        TrackDesign -->|contains| TrackElements
        TrackDesign -->|contains| EntranceElements
        TrackDesign -->|may contain| MazeElements
        TrackDesign -->|may contain| SceneryElements
    end
    
    subgraph "Track Design Operations"
        TrackDesignPlace["TrackDesignPlace()"]
        TrackDesignPreviewDrawOutlines["TrackDesignPreviewDrawOutlines()"]
        TrackDesignMirror["TrackDesignMirror()"]
        TrackDesignAction["TrackDesignAction (game action)"]
        
        TrackDesignPlace -->|places| TrackDesign
        TrackDesignPreviewDrawOutlines -->|shows preview of| TrackDesign
        TrackDesignMirror -->|mirrors| TrackDesign
        TrackDesignAction -->|executes| TrackDesignPlace
    end
```

Key track design operations:
- Creating a track design from an existing ride
- Saving track designs to files
- Loading track designs from files (.TD4 from RCT1, .TD6 from RCT2)
- Placing track designs in the game world
- Previewing track placement before committing

Sources: [src/openrct2/ride/TrackDesign.cpp:115-467](), [src/openrct2/ride/TrackDesign.h:10-266](), [src/openrct2/actions/TrackDesignAction.cpp:30-163]()

## Map Visualization

The map window provides a top-down overview of the entire park.

```mermaid
graph TD
    subgraph "Map Window Components"
        MapWindow["Map Window"]
        MiniMap["Mini Map"]
        PeopleTab["People Tab"]
        RidesTab["Rides Tab"]
        MapSelectionTools["Map Selection Tools"]
        
        MapWindow -->|contains| MiniMap
        MapWindow -->|has| PeopleTab
        MapWindow -->|has| RidesTab
        MapWindow -->|provides| MapSelectionTools
    end
    
    subgraph "Map Rendering"
        SetMapPixels["SetMapPixels()"]
        MapImageData["Map Image Data"]
        RenderGuests["Render Guests"]
        RenderRides["Render Rides"]
        RenderTerrain["Render Terrain"]
        
        SetMapPixels -->|updates| MapImageData
        RenderGuests -->|calls| SetMapPixels
        RenderRides -->|calls| SetMapPixels
        RenderTerrain -->|calls| SetMapPixels
    end
```

Map window features:
- Color-coded representation of the entire park
- Tabs for viewing guests/staff and rides
- Tools for managing land rights
- Setting guest spawn points
- Building and moving park entrances

Sources: [src/openrct2-ui/windows/Map.cpp:46-203](), [src/openrct2-ui/windows/Map.cpp:233-385]()

## Map Animation System

The map animation system handles dynamic visual updates for animated elements across the world.

```mermaid
graph TD
    subgraph "Animation Storage"
        animationsInvalidate["_mapAnimationsInvalidate vector<bool>"]
        animationsUpdate["_mapAnimationsUpdate set<TileCoordsXY>"]
        temporaryAnimations["_temporaryMapAnimations set<TemporaryMapAnimation>"]
        
        animationsInvalidate -->|per-tile flags| TileUpdates["Tile invalidation flags"]
        animationsUpdate -->|coordinate set| UpdateQueue["Tiles needing updates"]
        temporaryAnimations -->|temporary effects| SpecialAnimations["On-ride photos, etc."]
    end
    
    subgraph "Animation Types"
        EntranceAnimation["Entrance scrolling text"]
        PathAnimation["Queue banner animation"]
        SmallSceneryAnimation["Fountain sprays, clocks"]
        TrackAnimation["Waterfall, rapids, spinning tunnel"]
        LargeSceneryAnimation["Animated large scenery"]
        WallAnimation["Doors, scrolling walls"]
        BannerAnimation["Banner text scrolling"]
        
        UpdateTile["UpdateTile<>() template"] -->|handles| EntranceAnimation
        UpdateTile -->|handles| PathAnimation
        UpdateTile -->|handles| SmallSceneryAnimation
        UpdateTile -->|handles| TrackAnimation
        UpdateTile -->|handles| LargeSceneryAnimation
        UpdateTile -->|handles| WallAnimation
        UpdateTile -->|handles| BannerAnimation
    end
```

Animation functions:
- `MapAnimations::MarkTileForInvalidation()`: Flags tiles for visual refresh
- `MapAnimations::MarkTileForUpdate()`: Adds tiles to update queue
- `MapAnimations::CreateTemporary()`: Creates temporary animations like on-ride photos
- `MapAnimations::InvalidateAndUpdateAll()`: Processes all pending animations

The system uses template specialization to handle different element types efficiently, with separate code paths for invalidation-only versus full update animations.

Sources: [src/openrct2/world/MapAnimation.cpp:74-446](), [src/openrct2/world/MapAnimation.h:14-28]()

## Tile Inspector System

The tile inspector provides runtime editing capabilities for map elements, used for debugging and advanced park editing.

```mermaid
graph TD
    subgraph "Tile Inspector Operations"
        RemoveElementAt["RemoveElementAt()"]
        SwapElementsAt["SwapElementsAt()"]
        RotateElementAt["RotateElementAt()"]
        ToggleInvisibilityOfElementAt["ToggleInvisibilityOfElementAt()"]
        PasteElementAt["PasteElementAt()"]
        SortElementsAt["SortElementsAt()"]
        
        WindowTileInspector["Window: Tile Inspector"] -->|calls| RemoveElementAt
        WindowTileInspector -->|calls| SwapElementsAt
        WindowTileInspector -->|calls| RotateElementAt
        WindowTileInspector -->|calls| ToggleInvisibilityOfElementAt
        WindowTileInspector -->|calls| PasteElementAt
        WindowTileInspector -->|calls| SortElementsAt
    end
    
    subgraph "Element Manipulation"
        ElementValidation["ValidateTileHeight()"]
        HeightOffset["AnyBaseHeightOffset()"]
        TypeSpecificOps["Type-specific operations"]
        
        RemoveElementAt -->|validates via| ElementValidation
        HeightOffset -->|validates via| ElementValidation
        RotateElementAt -->|performs| TypeSpecificOps
        HeightOffset -->|modifies| ElementHeights["Base/clearance heights"]
    end
```

The tile inspector enables direct manipulation of tile elements including:
- Removing elements with `TileElementRemove()`
- Swapping element order via `SwapTileElements()`
- Rotating elements (updates direction, edges, corners)
- Height adjustments with bounds checking
- Copy/paste functionality with banner management
- Sorting elements by height

Sources: [src/openrct2/world/TileInspector.cpp:46-446](), [src/openrct2/world/TileInspector.h:1-50]()

## Map Helper Functions

The map system provides numerous utility functions to assist with common operations:

- `MapIsLocationValid()`: Checks if coordinates are within the map boundaries
- `MapIsEdge()`: Determines if a location is at the edge of the map
- `MapInvalidateTile()`: Marks a tile for redrawing
- `MapRemoveOutOfRangeElements()`: Cleans up elements outside the usable map
- `TileElementIterator`: Provides a way to iterate through all map elements
- `StashMap()` / `UnstashMap()`: Temporary map state management for complex operations
- `MapCheckCapacityAndReorganise()`: Ensures sufficient element capacity before insertions

Sources: [src/openrct2/world/Map.cpp:815-827](), [src/openrct2/world/Map.cpp:301-339](), [src/openrct2/world/Map.cpp:115-131]()

## Technical Limits and Performance

The map system is designed with performance considerations:

- Maximum number of tile elements: 1,048,064 (defined by `kMaxTileElements`)
- Map size limited to 1001×1001 tiles (`kMaximumMapSizeTechnical`) with practical limit of 999×999
- Minimum tile count: 1,024 elements (`MIN_TILE_ELEMENTS`) for initial allocation
- Tile elements are reorganized via `ReorganiseTileElements()` when fragmentation occurs
- A spatial index (`TilePointerIndex`) provides O(1) access to elements by coordinates
- Memory management uses `_tileElementsInUse` counter separate from vector capacity
- Element capacity checking via `MapCheckFreeElementsAndReorganise()` before insertions

Performance optimizations:
- Elements within tiles stored consecutively for cache efficiency
- `IsLastForTile` flag eliminates need for per-tile element counts
- Reorganization triggered only when fragmentation affects capacity
- Template-based element access (`TileElementsView<T>`) for type-safe iteration

Sources: [src/openrct2/world/Map.h:30-47](), [src/openrct2/world/Map.cpp:217-289](), [src/openrct2/world/Map.cpp:92-112]()

## Conclusion

The Map and World system in OpenRCT2 provides the physical foundation for the entire game. It manages the terrain, paths, ride tracks, and all other elements that make up the park environment. This system is critical for almost all gameplay mechanics, from guest pathfinding to ride construction and land management.

This modular and flexible design allows for complex park layouts while maintaining performance and providing intuitive tools for players to shape their parks.

---

# Page: Entity Management

# Entity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/actions/StaffHireNewAction.cpp
- src/openrct2/entity/Guest.cpp
- src/openrct2/entity/Guest.h
- src/openrct2/entity/Peep.cpp
- src/openrct2/entity/Peep.h
- src/openrct2/entity/Staff.cpp
- src/openrct2/entity/Staff.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scripting/bindings/entity/ScGuest.cpp
- src/openrct2/scripting/bindings/entity/ScGuest.hpp
- src/openrct2/scripting/bindings/entity/ScStaff.cpp
- src/openrct2/scripting/bindings/entity/ScStaff.hpp
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



This document covers OpenRCT2's entity management system, which handles the lifecycle, behavior, and spatial organization of all moving objects in the game world, including guests, staff, vehicles, and environmental effects. For information about ride management and vehicle physics specifically, see [Ride and Vehicle System](#4.2). For pathfinding algorithms, see [Map and World](#4.3).

## Overview

The entity management system provides a unified framework for managing all dynamic objects in OpenRCT2. Entities represent anything that moves, has AI behavior, or changes state over time. The system handles entity creation, destruction, updates, spatial indexing, serialization, and visual interpolation.

## Entity Hierarchy

```mermaid
classDiagram
    class EntityBase {
        +EntityId Id
        +EntityType Type
        +CoordsXYZ x,y,z
        +uint8_t Orientation
        +SpriteData SpriteData
        +Update()
    }
    
    class Peep {
        +PeepState State
        +uint8_t TshirtColour
        +uint8_t TrousersColour
        +CoordsXYZ DestinationX,Y,Tolerance
        +PeepActionType Action
        +PeepFlags PeepFlags
    }
    
    class Guest {
        +money64 CashInPocket
        +money64 CashSpent
        +PeepThought Thoughts[5]
        +uint8_t Happiness
        +uint8_t HappinessTarget
        +uint8_t Nausea
        +uint8_t Hunger
        +uint8_t Thirst
        +uint8_t Energy
        +RideId FavouriteRide
    }
    
    class Staff {
        +StaffType AssignedStaffType
        +uint16_t MechanicTimeSinceCall
        +RideId MechanicTentativeTool
        +CoordsXY PatrolInfo
        +StaffOrders StaffOrders
    }
    
    class Vehicle {
        +Vehicle::Type SubType
        +RideId ride
        +uint8_t vehicle_type
        +VehicleColour colours
        +uint16_t track_progress
        +CoordsXYZ TrackLocation
        +EntityId next_vehicle_on_train
        +Vehicle::Status status
        +uint8_t num_peeps
        +EntityId peep[32]
    }
    
    EntityBase <|-- Peep
    EntityBase <|-- Vehicle
    Peep <|-- Guest
    Peep <|-- Staff
```

Sources: [src/openrct2/entity/EntityBase.h](), [src/openrct2/entity/Peep.h:64-200](), [src/openrct2/entity/Guest.h:26-180](), [src/openrct2/entity/Staff.h:48-120](), [src/openrct2/ride/Vehicle.h:64-416]()

## Entity Registry and Management

The entity system provides centralized management through several key components:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `EntityRegistry` | Entity creation and destruction | `CreateEntity<T>()`, `GetEntity<T>()` |
| `EntityList<T>` | Type-safe iteration | Range-based iteration over entity types |
| `EntityTweener` | Visual interpolation | Smooth movement between game ticks |
| Entity Snapshots | Save/load and networking | Serialization for game state persistence |

### Entity Creation and Lifecycle

Entity Lifecycle Management:
```mermaid
stateDiagram-v2
    [*] --> Created: "CreateEntity<T>()"
    Created --> Active: "Initialize entity data"
    Active --> Active: "Update() each tick"
    Active --> Removing: "Mark for removal"
    Removing --> [*]: "Cleanup and free ID"
    
    Active --> Serialized: "Save game / Network"
    Serialized --> Active: "Load game / Network"
```

Sources: [src/openrct2/entity/EntityRegistry.h](), [src/openrct2/entity/EntityList.h](), [src/openrct2/GameStateSnapshots.cpp:75-130]()

## Entity Types and Behaviors

### Guest Management

Guests are the primary revenue-generating entities with complex AI and needs simulation:

```mermaid
flowchart TD
    GuestSpawn["Guest spawned at park entrance"] --> PathFind["PathFinding::GuestSurfacePathFinding()"]
    PathFind --> ChooseAction["Choose action based on needs/thoughts"]
    ChooseAction --> GoToRide["Navigate to ride"]
    ChooseAction --> GoToShop["Navigate to shop"]
    ChooseAction --> GoToFacility["Navigate to facility"]
    ChooseAction --> LeaveParks["Navigate to park exit"]
    
    GoToRide --> QueueRide["Join ride queue"]
    QueueRide --> RideVehicle["Board vehicle"]
    RideVehicle --> ExitRide["Exit ride, update thoughts"]
    
    GoToShop --> BuyItem["Purchase shop item"]
    BuyItem --> UpdateNeeds["Update hunger/thirst/happiness"]
    
    ExitRide --> PathFind
    UpdateNeeds --> PathFind
    GoToFacility --> PathFind
```

Key guest AI systems:
- **Pathfinding**: Uses `GuestPathfinding.cpp` with junction-based heuristics
- **Needs System**: Tracks hunger, thirst, toilet, energy, happiness
- **Thought System**: Influences behavior through `PeepThought` array
- **Economic Behavior**: Cash spending and ride preferences

Sources: [src/openrct2/entity/Guest.cpp:400-800](), [src/openrct2/peep/GuestPathfinding.cpp:60-200]()

### Staff Management

Staff entities perform park maintenance and provide services:

| Staff Type | Primary Function | Key Behaviors |
|------------|------------------|---------------|
| `STAFF_TYPE_HANDYMAN` | Clean litter, mow grass, empty bins | Patrol areas, respond to litter |
| `STAFF_TYPE_MECHANIC` | Fix broken rides, inspect rides | Respond to breakdowns, scheduled inspections |
| `STAFF_TYPE_SECURITY` | Remove vandals, provide information | Patrol for problematic guests |
| `STAFF_TYPE_ENTERTAINER` | Entertain guests | Fixed location entertainment |

Staff AI uses patrol areas and priority-based task selection through the `PatrolArea` system.

Sources: [src/openrct2/entity/Staff.cpp:200-400](), [src/openrct2/entity/PatrolArea.h]()

### Vehicle Management

Vehicles are complex entities that simulate ride operations:

Vehicle State Machine:
```mermaid
stateDiagram-v2
    [*] --> MovingToEndOfStation
    MovingToEndOfStation --> WaitingForPassengers
    WaitingForPassengers --> WaitingToDepart: "Passengers loaded"
    WaitingToDepart --> Departing: "Dispatch timer"
    Departing --> Travelling: "Clear station"
    Travelling --> Arriving: "Approach station"
    Arriving --> UnloadingPassengers: "Stop at station"
    UnloadingPassengers --> MovingToEndOfStation: "Passengers unloaded"
    
    Travelling --> Crashing: "Collision/failure"
    Crashing --> Crashed: "Impact"
    Crashed --> [*]: "Reset ride"
```

Vehicle physics and behavior:
- **Track Motion**: Complex physics simulation in `UpdateTrackMotion()`
- **Train Management**: Multiple vehicles linked via `next_vehicle_on_train`
- **Passenger Management**: Array of `EntityId peep[32]` for riders
- **State Management**: `Vehicle::Status` enum with 20+ states

Sources: [src/openrct2/ride/Vehicle.cpp:580-800](), [src/openrct2/ride/Vehicle.h:74-107]()

## Spatial Management and Updates

### Entity Spatial Indexing

OpenRCT2 uses spatial indexing for efficient entity queries and collision detection:

```mermaid
graph TD
    WorldMap["World Map Grid"] --> SpatialIndex["Spatial Index Quadrants"]
    SpatialIndex --> EntityQueries["Fast Entity Queries"]
    EntityQueries --> CollisionDetection["Collision Detection"]
    EntityQueries --> ProximityChecks["Proximity Checks"]
    EntityQueries --> Rendering["Viewport Rendering"]
```

Key spatial systems:
- **Quadrant System**: Divides world into spatial regions for fast lookups
- **Sprite Bounds**: Each entity has `SpriteData` with width/height for culling
- **Collision Detection**: Used for vehicle crashes and guest interactions

Sources: [src/openrct2/entity/EntityBase.h](), References to quadrant placement in Vehicle.cpp and Peep.cpp

### Update Cycles

Entity updates follow a prioritized tick-based system:

| Update Phase | Entities Updated | Frequency |
|--------------|------------------|-----------|
| Vehicle Updates | All `Vehicle` entities | Every tick |
| Guest Updates | All `Guest` entities | Every tick |
| Staff Updates | All `Staff` entities | Every tick |
| Effect Updates | Particles, effects | Every tick |
| Spatial Updates | Position changes | After entity updates |

The main update entry point is `VehicleUpdateAll()` for vehicles and similar functions for other entity types.

Sources: [src/openrct2/ride/Vehicle.cpp:619-633](), [src/openrct2/entity/Guest.cpp](), [src/openrct2/entity/Staff.cpp]()

## Serialization and Persistence

### Entity Snapshots

The game state snapshot system handles entity persistence:

```mermaid
flowchart LR
    GameState["Active Game State"] --> Snapshot["GameStateSnapshot_t"]
    Snapshot --> EntityData["SerialiseSprites()"]
    EntityData --> SaveFile["Park Save File"]
    
    SaveFile --> LoadData["Load Entity Data"]
    LoadData --> Deserialize["Deserialize Entities"]
    Deserialize --> RestoreState["Restore Game State"]
```

Entity serialization includes:
- **Size Validation**: `EntitySizeCheck<T>()` ensures compatibility
- **Type-Safe Storage**: Separate handling for each entity type
- **Index Management**: Maintains entity ID consistency across save/load

Sources: [src/openrct2/GameStateSnapshots.cpp:75-130](), [src/openrct2/GameStateSnapshots.cpp:99-106]()

### Import System Integration

The S4/S6 import systems handle entity data from legacy RCT formats:

| Importer | Entity Handling | Key Challenges |
|----------|----------------|----------------|
| `S4Importer` | RCT1 entity conversion | Animation type mapping, color conversion |
| `S6Importer` | RCT2 entity import | Money encryption, peep animation objects |

Both importers use specialized entity conversion methods to handle format differences and maintain compatibility.

Sources: [src/openrct2/rct1/S4Importer.cpp:190-220](), [src/openrct2/rct2/S6Importer.cpp:375-385]()

---

# Page: Park Management

# Park Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/windows/Cheats.cpp
- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2-ui/windows/EditorInventionsList.cpp
- src/openrct2-ui/windows/EditorObjectSelection.cpp
- src/openrct2-ui/windows/Finances.cpp
- src/openrct2-ui/windows/Footpath.cpp
- src/openrct2-ui/windows/Guest.cpp
- src/openrct2-ui/windows/GuestList.cpp
- src/openrct2-ui/windows/InstallTrack.cpp
- src/openrct2-ui/windows/LoadSave.cpp
- src/openrct2-ui/windows/Map.cpp
- src/openrct2-ui/windows/Multiplayer.cpp
- src/openrct2-ui/windows/NewCampaign.cpp
- src/openrct2-ui/windows/NewRide.cpp
- src/openrct2-ui/windows/Park.cpp
- src/openrct2-ui/windows/Player.cpp
- src/openrct2-ui/windows/Research.cpp
- src/openrct2-ui/windows/Ride.cpp
- src/openrct2-ui/windows/RideList.cpp
- src/openrct2-ui/windows/Scenery.cpp
- src/openrct2-ui/windows/ShortcutKeys.cpp
- src/openrct2-ui/windows/Staff.cpp
- src/openrct2-ui/windows/StaffList.cpp
- src/openrct2-ui/windows/Themes.cpp
- src/openrct2-ui/windows/TileInspector.cpp
- src/openrct2-ui/windows/TopToolbar.cpp
- src/openrct2-ui/windows/TrackDesignPlace.cpp
- src/openrct2-ui/windows/TrackList.cpp
- src/openrct2-ui/windows/Viewport.cpp
- src/openrct2/Editor.cpp
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/actions/TrackDesignAction.cpp
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/management/Research.cpp
- src/openrct2/management/Research.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/rct1/T4Importer.cpp
- src/openrct2/rct2/T6Exporter.cpp
- src/openrct2/rct2/T6Importer.cpp
- src/openrct2/ride/TrackDesign.cpp
- src/openrct2/ride/TrackDesign.h
- src/openrct2/ride/TrackDesignSave.cpp
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h

</details>



This page documents the Park Management system in OpenRCT2, which handles the core aspects of running a theme park including guest generation, park rating calculation, finances, and objectives. The system provides the foundation for gameplay by tracking vital park metrics and enforcing scenario rules.

For information about specific park attractions, see [Ride System](#3.1). For information about the physical layout of the park, see [Map and World](#3.2).

## Overview

The Park Management system is responsible for maintaining the state of the player's theme park. It handles initialization, regular updates, metrics calculation, and enforces the rules of the current scenario. The system tracks crucial statistics like guest count, park rating, and finances which drive the core gameplay loop.

```mermaid
graph TD
    subgraph "Park Management System"
        ParkData["Park Data<br>(Name, rating, flags, etc.)"]
        Rating["Rating System"]
        Value["Park Value"]
        Guests["Guest Generation"]
        Finance["Financial Management"]
        Objectives["Scenario Objectives"]
        History["History Tracking"]
    end

    subgraph "External Systems"
        GameState["Game State"]
        Rides["Ride System"]
        Map["Map/World System"]
        Peeps["Peep System"]
        UpdateCycle["Game Update Cycle"]
    end

    GameState --> ParkData
    UpdateCycle --> Rating
    UpdateCycle --> Guests
    UpdateCycle --> History
    Rating --> Guests
    Rides --> Rating
    Rides --> Value
    Peeps --> Rating
    Map --> Value
    Finance --> Value
    Rating --> Objectives
    Value --> Objectives
    Guests --> Objectives
```

Sources:
- src/openrct2/world/Park.cpp:45-333
- src/openrct2/GameState.cpp:38-52

## Park Data Structure

The park data is stored in the global game state through a nested structure called `ParkData`. This structure is accessed via the `getGameState()` function throughout the codebase.

```mermaid
classDiagram
    class GameState_t {
        +Park::ParkData park
        +uint32_t numGuestsInPark
        +uint32_t numGuestsHeadingForPark
        +uint32_t guestGenerationProbability
        +money64 cash
        +money64 bankLoan
        +money64 maxBankLoan
        +uint8_t researchFundingLevel
        +Objective scenarioObjective
        +std::vector~MarketingCampaign~ marketingCampaigns
    }

    class ParkData {
        +std::string Name
        +uint64_t Flags
        +uint16_t Rating
        +uint16_t RatingHistory[32]
        +money64 Value
        +money64 ValueHistory[32]
        +money64 EntranceFee
        +std::vector~CoordsXYZ~ Entrances
        +uint16_t Size
    }

    GameState_t "1" o-- "1" ParkData : contains
```

Sources:
- src/openrct2/GameState.h:38-82
- src/openrct2/world/Park.h:53-82

### Park Flags

Park flags control various aspects of park operation and are stored as bit flags in the `park.Flags` field:

| Flag Constant | Value | Description |
|---------------|-------|-------------|
| PARK_FLAGS_PARK_OPEN | 1 << 0 | Park is open to visitors |
| PARK_FLAGS_SCENARIO_COMPLETE_NAME_INPUT | 1 << 1 | Player completed scenario and can enter name |
| PARK_FLAGS_FORBID_LANDSCAPE_CHANGES | 1 << 2 | Cannot modify landscape |
| PARK_FLAGS_FORBID_TREE_REMOVAL | 1 << 3 | Cannot remove trees |
| PARK_FLAGS_SHOW_REAL_GUEST_NAMES | 1 << 4 | Show real guest names instead of generic ones |
| PARK_FLAGS_FORBID_HIGH_CONSTRUCTION | 1 << 5 | Cannot build above tree height |
| PARK_FLAGS_PREF_LESS_INTENSE_RIDES | 1 << 6 | Guests prefer less intense rides |
| PARK_FLAGS_FORBID_MARKETING_CAMPAIGN | 1 << 7 | Cannot run marketing campaigns |
| PARK_FLAGS_PREF_MORE_INTENSE_RIDES | 1 << 9 | Guests prefer more intense rides |
| PARK_FLAGS_NO_MONEY | 1 << 11 | Sandbox mode without finances |
| PARK_FLAGS_DIFFICULT_GUEST_GENERATION | 1 << 12 | Harder to attract guests |
| PARK_FLAGS_PARK_FREE_ENTRY | 1 << 13 | No entrance fee, rides cost money |
| PARK_FLAGS_DIFFICULT_PARK_RATING | 1 << 14 | Harder to maintain park rating |
| PARK_FLAGS_UNLOCK_ALL_PRICES | 1 << 31 | No price limits (OpenRCT2 feature) |

Sources:
- src/openrct2/world/Park.h:28-52
- src/openrct2/interface/InteractiveConsole.cpp:617-667

## Park Initialization and Setup

When creating a new park or loading a scenario, the park management system initializes the default park state:

```mermaid
flowchart TD
    start["Park::Initialise()"] --> setupParkName["Set default park name"]
    setupParkName --> initPeepSpawns["Clear peep spawns"]
    initPeepSpawns --> resetEntrance["Reset park entrance"]
    resetEntrance --> initFinance["Initialize finances"]
    initFinance --> setupInitialValues["Set initial values<br>(Cash, guest happiness, etc.)"]
    setupInitialValues --> setupDefaultFlags["Set default flags<br>(NO_MONEY, SHOW_REAL_GUEST_NAMES)"]
    setupDefaultFlags --> end["End initialization"]
```

Sources:
- src/openrct2/world/Park.cpp:277-326

## Park Rating System

The park rating (0-999) is one of the most critical metrics in the game. It affects guest generation, scenario objectives, and overall park success. The rating is calculated based on multiple factors:

```mermaid
flowchart TD
    calcRating["CalculateParkRating()"] --> checkCheats["Check for forced rating"]
    checkCheats --> baseRating["Set base rating<br>(1150 or 1050 for difficult rating)"]
    baseRating --> guestFactor["Calculate guest factor<br>(-150 to +3 based on guests)"]
    guestFactor --> happinessCalc["Add guest happiness factor<br>(-500 to 0)"]
    happinessCalc --> lostGuestPenalty["Apply penalty for lost guests"]
    lostGuestPenalty --> rideUptimeCalc["Add ride uptime factor"]
    rideUptimeCalc --> excitementCalc["Add ride excitement/intensity<br>(-200 to +100)"]
    excitementCalc --> litterPenalty["Apply penalty for litter<br>(-600 to 0)"]
    litterPenalty --> casualtyPenalty["Apply casualty penalty"]
    casualtyPenalty --> clampValue["Clamp value between 0-999"]
    clampValue --> returnRating["Return park rating"]
```

The key influences on park rating include:

1. **Guest happiness** - Happy guests contribute significantly to a good rating
2. **Lost guests** - Guests who can't find the exit reduce rating
3. **Ride excitement/intensity** - Exciting rides boost rating
4. **Litter** - Clean parks get better ratings
5. **Casualties** - Deaths and injuries severely reduce rating

Sources:
- src/openrct2/world/Park.cpp:394-511
- src/openrct2/scenario/Scenario.cpp:307

## Park Value System

Park value represents the monetary worth of the park and is used for some scenario objectives. It's calculated by summing:

1. The value of all rides (based on ride excitement and customers)
2. A fixed amount per guest in the park (£7.00 per guest)

```mermaid
flowchart TD
    calcValue["CalculateParkValue()"] --> initValue["Initialize value to 0"]
    initValue --> loopRides["Loop through all rides"]
    loopRides --> rideValue["Calculate ride value based on<br>excitement and customers"]
    rideValue --> addRideValue["Add ride value to total"]
    addRideValue --> guestValue["Add £7.00 per guest in park"]
    guestValue --> returnValue["Return total park value"]
```

The company value (used for some scenario objectives) is:
```
Company Value = Park Value - Current Loan + Current Cash
```

Sources:
- src/openrct2/world/Park.cpp:512-526
- src/openrct2/world/Park.cpp:527-538

## Guest Generation System

The guest generation system determines how many new guests enter the park. It's driven by a probability calculation that depends on multiple factors.

```mermaid
flowchart TD
    calcProb["calculateGuestGenerationProbability()"] --> baseProb["Start with 50 + park rating"]
    baseProb --> checkMax["Compare current guests to suggested maximum"]
    checkMax -- "More than max" --> reduceProb1["Divide probability by 4"]
    checkMax -- "Below max" --> checkDifficult["Check if difficult guest generation"]
    checkDifficult -- "Yes" --> reduceProb2["Divide probability by 4 again"]
    reduceProb1 --> checkDifficult
    reduceProb2 --> checkOvercrowded
    checkDifficult -- "No" --> checkOvercrowded["Check if > 7000 guests"]
    checkOvercrowded -- "Yes" --> reduceProb3["Divide probability by 4"]
    checkOvercrowded -- "No" --> checkEntrance["Check entrance fee vs ride value"]
    reduceProb3 --> checkEntrance
    checkEntrance -- "Overpriced" --> reduceProb4["Divide probability by 4 or 16"]
    checkEntrance -- "Fair price" --> checkAwards["Check awards"]
    reduceProb4 --> checkAwards
    checkAwards --> adjustForAwards["Adjust for positive/negative awards"]
    adjustForAwards --> returnProb["Return final probability"]
```

The guest generation system has the following key components:

1. **Generation probability calculation** - Determines the chance of spawning a new guest
2. **Guest spawn positions** - Entrances where guests arrive
3. **Initial guest properties** - Starting happiness, cash, hunger, etc.
4. **Marketing campaigns** - Temporary boosts to guest generation

Sources:
- src/openrct2/world/Park.cpp:178-230
- src/openrct2/world/Park.cpp:232-265
- src/openrct2/world/Park.cpp:540-562

## Park Financial Management

The park's financial system includes park entry fees, ride pricing, staff expenses, construction costs, and loan management. The financial system is primarily managed through the `Finance` namespace and various actions that modify financial state.

### Park Entry Fee

The park can operate in two financial models controlled by the `PARK_FLAGS_PARK_FREE_ENTRY` flag:
1. **Free rides, paid entry** - Guests pay to enter the park but rides are free
2. **Free entry, paid rides** - Guests enter for free but pay for each ride

The appropriate pricing strategy depends on the park's ride values:

```mermaid
flowchart LR
    subgraph "calculateTotalRideValueForMoney"
        direction TB
        rideOpen["Only consider open rides<br>not broken or crashed"]
        rideValue["Get ride.value"]
        priceCheck["Subtract ride.price[0]<br>if RidePricesUnlocked()"]
        valueContrib["Add positive values to total"]
    end

    subgraph "ScenarioCheckEntranceFeeTooHigh"
        direction TB
        calcMax["Maximum reasonable fee =<br>totalRideValue + (totalRideValue/2)"]
        compareActual["Compare park.EntranceFee with max"]
        warning["Show STR_ENTRANCE_FEE_TOO_HI warning"]
    end
    
    rideOpen --> rideValue
    rideValue --> priceCheck
    priceCheck --> valueContrib
    valueContrib --> calcMax
    calcMax --> compareActual
    compareActual --> warning
```

Sources:
- [src/openrct2/world/Park.cpp:85-113]()
- [src/openrct2/world/Park.cpp:754-783]()
- [src/openrct2/scenario/Scenario.cpp:226-247]()

### Financial History and Tracking

The game tracks comprehensive financial history through the `Finance` system, including:

```mermaid
classDiagram
    class FinanceExpenditure {
        +EXPENDITURE_TYPE_RIDE_CONSTRUCTION
        +EXPENDITURE_TYPE_RIDE_RUNNINGCOSTS  
        +EXPENDITURE_TYPE_LAND_PURCHASE
        +EXPENDITURE_TYPE_LANDSCAPING
        +EXPENDITURE_TYPE_PARK_ENTRANCE_TICKETS
        +EXPENDITURE_TYPE_PARK_RIDE_TICKETS
        +EXPENDITURE_TYPE_SHOP_SALES
        +EXPENDITURE_TYPE_SHOP_STOCK
        +EXPENDITURE_TYPE_FOOD_DRINK_SALES
        +EXPENDITURE_TYPE_FOOD_DRINK_STOCK
        +EXPENDITURE_TYPE_WAGES
        +EXPENDITURE_TYPE_MARKETING
        +EXPENDITURE_TYPE_RESEARCH
        +EXPENDITURE_TYPE_INTEREST
    }

    class GameState_t {
        +money64 cash
        +money64 bankLoan
        +money64 maxBankLoan
        +money64 expenditureTable[EXPENDITURE_TABLE_MONTH_COUNT][EXPENDITURE_TYPE_COUNT]
        +money64 currentExpenditure[EXPENDITURE_TYPE_COUNT]
        +money64 currentProfit
        +money64 weeklyProfit
        +money64 parkValue
        +money64 companyValue
        +money64 historicalProfit
    }
```

Financial operations are handled through specific actions:
- `ParkSetLoanAction` - Manages bank loans
- `ParkSetEntranceFeeAction` - Sets park entrance fees  
- `ParkSetResearchFundingAction` - Allocates research funding

Sources:
- [src/openrct2/management/Finance.h:25-45]()
- [src/openrct2/GameState.h:38-82]()
- [src/openrct2-ui/windows/Finances.cpp:16-26]()

## Research System

The research system drives technological progression in the park by unlocking new rides, scenery, and shops over time. It's a core component of the business simulation that requires strategic funding allocation.

### Research Funding and Progress

Research progress is controlled by funding levels and categories:

```mermaid
flowchart TD
    subgraph "Research Configuration"
        direction TB
        fundingLevel["gameState.researchFundingLevel<br/>0=None, 1=Min, 2=Normal, 3=Max"]
        fundingCost["Monthly cost:<br/>None=0, Min=£100, Normal=£300, Max=£500"]
        researchRate["Progress rate:<br/>None=0, Min=160, Normal=250, Max=400"]
    end

    subgraph "Research Categories"
        direction TB
        categories["ResearchCategory flags:<br/>RESEARCH_CATEGORY_TRANSPORT<br/>RESEARCH_CATEGORY_GENTLE<br/>RESEARCH_CATEGORY_ROLLERCOASTER<br/>RESEARCH_CATEGORY_THRILL<br/>RESEARCH_CATEGORY_WATER<br/>RESEARCH_CATEGORY_SHOP<br/>RESEARCH_CATEGORY_SCENERYTHEME"]
    end

    subgraph "ResearchUpdateUncompletedTypes"
        direction TB
        updateProgress["Update gameState.researchProgress"]
        checkComplete["Check if researchProgress >= researchProgressStage"]
        completeItem["Call ResearchFinishItem()"]
        nextItem["Move to next research item"]
    end

    fundingLevel --> researchRate
    researchRate --> updateProgress
    categories --> updateProgress
    updateProgress --> checkComplete
    checkComplete --> completeItem
    completeItem --> nextItem
```

### Research Queue Management

The research system maintains queues of items to be researched:

```mermaid
classDiagram
    class ResearchItem {
        +uint32_t rawValue
        +ResearchCategory category
        +uint8_t type
        +ObjectEntryIndex entryIndex
        +uint8_t flags
        +baseRideType : uint8_t
        +isInvented() bool
        +isAlwaysResearched() bool
    }

    class GameState_t {
        +std::vector~ResearchItem~ researchItemsUninvented
        +std::vector~ResearchItem~ researchItemsInvented  
        +ResearchItem researchLastItem
        +ResearchItem researchNextItem
        +uint32_t researchProgress
        +uint32_t researchProgressStage
        +uint8_t researchExpectedMonth
        +uint8_t researchExpectedDay
    }

    GameState_t --> ResearchItem : contains
```

Key research functions include:
- `ResearchUpdateUncompletedTypes()` - Updates research progress each tick
- `ResearchFinishItem()` - Completes current research and shows notification
- `ResearchInsertRideEntry()` - Adds ride to research queue
- `ResearchInsertSceneryGroupEntry()` - Adds scenery group to research queue

Sources:
- [src/openrct2/management/Research.cpp:47-65]()
- [src/openrct2/management/Research.h:65-85]()
- [src/openrct2/GameState.h:120-135]()

### Research Categories and Priorities

Players can control research priorities through the Finances window:

| Research Category | Flag Value | Covers |
|------------------|------------|---------|
| Transport Rides | `RESEARCH_CATEGORY_TRANSPORT` | Monorails, lifts, trains |
| Gentle Rides | `RESEARCH_CATEGORY_GENTLE` | Carousels, ferris wheels, gentle rides |
| Roller Coasters | `RESEARCH_CATEGORY_ROLLERCOASTER` | All types of roller coasters |
| Thrill Rides | `RESEARCH_CATEGORY_THRILL` | Intense rides, launched coasters |
| Water Rides | `RESEARCH_CATEGORY_WATER` | Water slides, boat rides, log flumes |
| Shops & Stalls | `RESEARCH_CATEGORY_SHOP` | Food stalls, souvenir shops |
| Scenery & Theming | `RESEARCH_CATEGORY_SCENERYTHEME` | Decorative items, themes |

Research priorities are modified through `ParkSetResearchFundingAction` which can:
- Set funding level (0-3)
- Enable/disable specific research categories
- Set research priorities for focused development

Sources:
- [src/openrct2/management/Research.h:37-50]()
- [src/openrct2/actions/ParkSetResearchFundingAction.h:25-35]()
- [src/openrct2-ui/windows/Finances.cpp:70-80]()

## Scenario Objectives

Park management includes a system for tracking scenario objectives. The game supports multiple objective types:

| Objective Type | Description |
|----------------|-------------|
| OBJECTIVE_NONE | No objective |
| OBJECTIVE_GUESTS_BY | Reach a certain number of guests by a specific year |
| OBJECTIVE_PARK_VALUE_BY | Reach a specific park value by a certain year |
| OBJECTIVE_HAVE_FUN | Just have fun |
| OBJECTIVE_BUILD_THE_BEST | Build the best park you can |
| OBJECTIVE_10_ROLLERCOASTERS | Build 10 roller coasters with specific excitement |
| OBJECTIVE_GUESTS_AND_RATING | Maintain a specific number of guests and park rating |
| OBJECTIVE_MONTHLY_RIDE_INCOME | Achieve specific monthly ride income |
| OBJECTIVE_10_ROLLERCOASTERS_LENGTH | Build 10 roller coasters of minimum length |
| OBJECTIVE_FINISH_5_ROLLERCOASTERS | Complete 5 roller coasters with minimum excitement |
| OBJECTIVE_REPAY_LOAN_AND_PARK_VALUE | Repay loan and achieve park value |
| OBJECTIVE_MONTHLY_FOOD_INCOME | Achieve specific monthly food income |

The system regularly checks if the current objective has been met:

```mermaid
flowchart TD
    ScenarioDayUpdate["ScenarioDayUpdate()"] --> CheckType["Check objective type"]
    CheckType -- "Standard Objective" --> CheckObjective["ScenarioCheckObjective()"]
    CheckType -- "Special Objective" --> CheckAllowEarly["Check if early completion allowed"]
    CheckAllowEarly -- "Yes" --> CheckObjective
    CheckAllowEarly -- "No" --> Exit["Exit without checking"]
    
    CheckObjective --> DispatchType["Dispatch to specific checker"]
    DispatchType --> CheckGuestsBy["CheckGuestsBy()"]
    DispatchType --> CheckParkValueBy["CheckParkValueBy()"]
    DispatchType --> Check10RollerCoasters["Check10RollerCoasters()"]
    DispatchType --> CheckGuestsAndRating["CheckGuestsAndRating()"]
    DispatchType --> CheckOtherTypes["Check other objective types..."]
    
    CheckGuestsBy --> ResultSuccess["Success = ObjectiveStatus::Success"]
    CheckGuestsBy --> ResultFailure["Failure = ObjectiveStatus::Failure"]
    CheckGuestsBy --> ResultUndecided["Undecided = ObjectiveStatus::Undecided"]
    
    ResultSuccess --> ScenarioSuccess["ScenarioSuccess()"]
    ResultFailure --> ScenarioFailure["ScenarioFailure()"]
    ResultUndecided --> Exit
```

Sources:
- src/openrct2/scenario/Scenario.h:60-75
- src/openrct2/scenario/Scenario.cpp:286-303
- src/openrct2/scenario/Scenario.cpp:604-737

## Park Update Cycle

The park management system has update cycles at different frequencies to maintain the state of the park:

```mermaid
flowchart TD
    GameStateTick["gameStateTick()"] --> GameStateUpdateLogic["gameStateUpdateLogic()"]
    GameStateUpdateLogic --> ScenarioUpdate["ScenarioUpdate()"]
    
    ScenarioUpdate --> CheckDay["Is a new day?"]
    CheckDay -- "Yes" --> DayUpdate["ScenarioDayUpdate()"]
    CheckDay -- "No" --> SkipDayUpdate
    
    CheckDay --> CheckWeek["Is start of week?"]
    CheckWeek -- "Yes" --> WeekUpdate["ScenarioWeekUpdate()"]
    CheckWeek -- "No" --> SkipWeekUpdate
    
    CheckWeek --> CheckFortnight["Is start of fortnight?"]
    CheckFortnight -- "Yes" --> FortnightUpdate["ScenarioFortnightUpdate()"]
    CheckFortnight -- "No" --> SkipFortnightUpdate
    
    CheckFortnight --> CheckMonth["Is start of month?"]
    CheckMonth -- "Yes" --> MonthUpdate["ScenarioMonthUpdate()"]
    CheckMonth -- "No" --> SkipMonthUpdate
    
    DayUpdate --> FinanceUpdateDaily["FinanceUpdateDailyProfit()"]
    DayUpdate --> ObjectiveCheck1["Check Objective"]
    DayUpdate --> ReduceCasualty["Reduce casualty penalty"]
    
    WeekUpdate --> PayWages["FinancePayWages()"]
    WeekUpdate --> PayResearch["FinancePayResearch()"]
    WeekUpdate --> PayInterest["FinancePayInterest()"]
    WeekUpdate --> MarketingUpdate["MarketingUpdate()"]
    
    FortnightUpdate --> RideUpkeep["FinancePayRideUpkeep()"]
    
    MonthUpdate --> ShiftExpenditure["FinanceShiftExpenditureTable()"]
    MonthUpdate --> ObjectiveCheck2["Check Objective"]
    MonthUpdate --> CheckEntrance["ScenarioCheckEntranceFeeTooHigh()"]
    MonthUpdate --> AwardUpdate["AwardUpdateAll()"]
    
    ParkUpdate["Park::Update()"] --> UpdateHistories["UpdateHistories()"]
    ParkUpdate --> CalculateValues["Calculate park value/rating/etc."]
    ParkUpdate --> GenerateGuests["generateGuests()"]
```

The park's metrics and other properties are updated at different frequencies:

1. **Every game tick**: Guest generation (based on probability)
2. **Every 512 ticks (~13 seconds)**: Park rating, value, guest maximum
3. **Every 4096 ticks (~102 seconds)**: Park size
4. **Daily**: Casualty penalty reduction, objective checks
5. **Weekly**: Staff wages, research, loan interest, marketing
6. **Fortnightly**: Ride upkeep
7. **Monthly**: Financial table shifts, additional objective checks

Sources:
- src/openrct2/GameState.cpp:94-226
- src/openrct2/scenario/Scenario.cpp:286-416
- src/openrct2/world/Park.cpp:330-366

## Interaction with Other Systems

The Park Management system interfaces with many other systems in the game:

```mermaid
graph TD
    subgraph "Park Management"
        ParkData["Park Data"]
        ParkRating["Park Rating"]
        ParkValue["Park Value"]
        GuestGeneration["Guest Generation"]
        ParkFlags["Park Flags"]
    end

    subgraph "External Systems"
        RideSystem["Ride System"]
        GuestSystem["Guest/Peep System"]
        MapSystem["Map System"]
        FinancialSystem["Financial System"]
        ScenarioSystem["Scenario System"]
        MarketingSystem["Marketing System"]
    end

    RideSystem -- "Ride ratings affect" --> ParkRating
    RideSystem -- "Ride values affect" --> ParkValue
    GuestSystem -- "Guest happiness affects" --> ParkRating
    GuestSystem -- "Guest count affects" --> ParkValue
    GuestSystem <-- "Generates" --> GuestGeneration
    MapSystem -- "Owned land affects" --> ParkValue
    MapSystem -- "Litter affects" --> ParkRating
    FinancialSystem <-- "Controls pricing" --> ParkData
    ScenarioSystem -- "Sets objectives based on" --> ParkData
    ScenarioSystem -- "Checks" --> ParkRating
    ScenarioSystem -- "Checks" --> ParkValue
    MarketingSystem -- "Affects" --> GuestGeneration
    ParkFlags -- "Control features" --> ParkData
```

Sources:
- src/openrct2/world/Park.cpp:394-510
- src/openrct2/world/Park.cpp:232-265
- src/openrct2/scenario/Scenario.cpp:604-737

## Console Commands for Park Management

The game provides several console commands to view and modify park properties:

| Command | Example | Description |
|---------|---------|-------------|
| `get park_rating` | `get park_rating` | Shows current park rating |
| `get park_value` | `get park_value` | Shows current park value |
| `get money` | `get money` | Shows current cash |
| `get guest_initial_cash` | `get guest_initial_cash` | Shows starting money for guests |
| `get guest_initial_happiness` | `get guest_initial_happiness` | Shows starting happiness level |
| `set park_rating [value]` | `set park_rating 999` | Forces a specific park rating |
| `set money [value]` | `set money 10000` | Sets cash amount |
| `set guest_initial_cash [value]` | `set guest_initial_cash 100` | Sets starting cash for new guests |
| `set park_open [0/1]` | `set park_open 1` | Opens or closes the park |
| `set pay_for_rides [0/1]` | `set pay_for_rides 1` | Toggles paid rides mode |
| `set no_money [0/1]` | `set no_money 1` | Toggles money cheat |

Sources:
- src/openrct2/interface/InteractiveConsole.cpp:544-666
- src/openrct2/interface/InteractiveConsole.cpp:753-888

## Saving and Loading

Park data is saved and loaded through the ParkFile system, which handles serialization of all park elements:

```mermaid
flowchart TD
    subgraph "Save Process"
        direction LR
        SavePark["ParkFile::Save()"] --> WriteHeader["Write header information"]
        WriteHeader --> WriteObjects["WriteObjectsChunk()"]
        WriteObjects --> WriteParkChunk["WriteParkChunk()"]
        WriteParkChunk --> WriteOtherChunks["Write other chunks<br>(Rides, Entities, etc.)"]
    end
    
    subgraph "Load Process"
        direction LR
        LoadPark["ParkFile::Load()"] --> ReadHeader["Read header information"]
        ReadHeader --> CheckVersion["Check version compatibility"]
        CheckVersion --> ReadObjects["ReadObjectsChunk()"]
        ReadObjects --> ImportPark["ParkFile::Import()"]
        ImportPark --> ReadParkChunk["ReadParkChunk()"]
        ReadParkChunk --> ReadOtherChunks["Read other chunks<br>(Rides, Entities, etc.)"]
    end
```

The ParkFile system handles:
1. Serialization of all park data
2. Version compatibility
3. Object dependencies
4. Scenario information

Sources:
- src/openrct2/park/ParkFile.cpp:125-212
- src/openrct2/park/ParkFile.h:22-31

## Summary

The Park Management system in OpenRCT2 is a complex, interconnected system that forms the backbone of gameplay. It manages the park's rating, value, guests, finances, and objectives, and interacts with virtually every other system in the game. Understanding how the park management system works is key to mastering the game and creating successful parks.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/Editor.h
- src/openrct2/EditorObjectSelectionSession.cpp
- src/openrct2/EditorObjectSelectionSession.h
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/object/Object.cpp
- src/openrct2/object/Object.h
- src/openrct2/object/ObjectFactory.cpp
- src/openrct2/object/ObjectList.cpp
- src/openrct2/object/ObjectList.h
- src/openrct2/object/ObjectManager.cpp
- src/openrct2/object/ObjectManager.h
- src/openrct2/object/ObjectRepository.cpp
- src/openrct2/object/ObjectRepository.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/TrackDesignRepository.cpp
- src/openrct2/ride/TrackDesignRepository.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scenario/ScenarioRepository.cpp
- src/openrct2/scenario/ScenarioRepository.h
- src/openrct2/scenario/ScenarioSources.cpp
- src/openrct2/scenario/ScenarioSources.h
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



OpenRCT2's data management system handles the storage, retrieval, and persistence of game assets, save files, and maintains compatibility with legacy RollerCoaster Tycoon formats. This system encompasses object management for rides, scenery, and other game assets, native save/load functionality, and import/export capabilities for RCT1 and RCT2 files.

For information about the configuration and settings persistence, see [Configuration System](#2.1). For details about the scripting system's data interfaces, see [Plugin System](#7).

## Object Repository System

The `ObjectRepository` serves as the central registry for all game objects including rides, scenery, paths, and other assets. It provides a unified interface for discovering, indexing, and accessing objects from multiple sources.

### Object Repository Architecture

```mermaid
graph TB
    subgraph "Object Discovery"
        OFI["ObjectFileIndex<br/>File System Scanner"]
        SCAN["Scanner<br/>Directory Traversal"]
        CACHE["Index Cache<br/>.cache/objects"]
    end
    
    subgraph "Object Repository Core"
        OR["ObjectRepository<br/>Central Registry"]
        ORI["ObjectRepositoryItem<br/>Metadata Storage"]
        IDX_MAP["ObjectIdentifierMap<br/>String -> Index"]
        ENTRY_MAP["ObjectEntryMap<br/>RCTObjectEntry -> Index"]
    end
    
    subgraph "Object Sources"
        DAT[".dat files<br/>Legacy Objects"]
        JSON[".json files<br/>New Format"]
        POB[".pob/.parkobj<br/>Packed Objects"]
        ZIP["ZIP Archives<br/>Object Bundles"]
    end
    
    subgraph "Object Factory"
        OF["ObjectFactory<br/>Object Creation"]
        LEGACY["CreateObjectFromLegacyFile"]
        JSON_F["CreateObjectFromJsonFile"]
        ZIP_F["CreateObjectFromZipFile"]
    end
    
    SCAN --> OFI
    OFI --> CACHE
    OFI --> OR
    OR --> ORI
    OR --> IDX_MAP
    OR --> ENTRY_MAP
    
    DAT --> OF
    JSON --> OF
    POB --> OF
    ZIP --> OF
    
    OF --> LEGACY
    OF --> JSON_F
    OF --> ZIP_F
    
    OR --> OF
```

The `ObjectFileIndex` class scans configured directories for object files and maintains a cached index. It inherits from `FileIndex` and specializes in object file types with the pattern `*.dat;*.pob;*.json;*.parkobj`.

**Sources:** [src/openrct2/object/ObjectRepository.cpp:75-94](), [src/openrct2/object/ObjectFactory.cpp:1-50]()

### Object Loading and Management

```mermaid
graph TB
    subgraph "Runtime Object Management"
        OM["ObjectManager<br/>Runtime Object Store"]
        LOADED["_loadedObjects<br/>Array per ObjectType"]
        RIDE_MAP["_rideTypeToObjectMap<br/>Ride Type Mapping"]
    end
    
    subgraph "Object Lifecycle"
        OTL["ObjectToLoad<br/>Loading Queue Item"]
        REPO_ITEM["RepositoryItem<br/>Metadata"]
        LOADED_OBJ["LoadedObject<br/>Runtime Instance"]
    end
    
    subgraph "Object Types"
        RIDE_OBJ["RideObject<br/>Ride Definitions"]
        SCENERY_OBJ["SceneryObject<br/>Small/Large Scenery"]
        PATH_OBJ["PathObject<br/>Footpath Types"]
        WALL_OBJ["WallObject<br/>Wall Scenery"]
    end
    
    OR --> OM
    OM --> LOADED
    OM --> RIDE_MAP
    
    OM --> OTL
    OTL --> REPO_ITEM
    OTL --> LOADED_OBJ
    
    LOADED_OBJ --> RIDE_OBJ
    LOADED_OBJ --> SCENERY_OBJ
    LOADED_OBJ --> PATH_OBJ
    LOADED_OBJ --> WALL_OBJ
```

The `ObjectManager` maintains arrays of loaded objects organized by `ObjectType` and provides lookup tables for efficient runtime access. Objects are loaded on-demand and cached in memory for the duration of the game session.

**Sources:** [src/openrct2/object/ObjectManager.cpp:56-78](), [src/openrct2/object/ObjectManager.h:1-50]()

## Save/Load System

OpenRCT2 uses a native park file format for saving and loading game states, distinct from the legacy RCT formats. The system handles complete game state serialization including entities, tile elements, and park data.

### Park File Structure

```mermaid
graph TB
    subgraph "ParkFile Format"
        HEADER["Park File Header<br/>Version & Metadata"]
        OBJECTS["Required Objects<br/>Object Dependencies"]
        GAMESTATE["Game State<br/>Core Game Data"]
        ENTITIES["Entity Data<br/>Guests, Staff, Vehicles"]
        TILES["Tile Elements<br/>World Geometry"]
    end
    
    subgraph "Serialization System"
        DS["DataSerialiser<br/>Binary Serialization"]
        STREAM["IStream<br/>Data Stream Interface"]
        COMPRESS["Compression<br/>Optional Compression"]
    end
    
    subgraph "Game State Components"
        PARK["Park Data<br/>Settings & Stats"]
        RIDES["Ride Instances<br/>Ride State"]
        FINANCE["Financial Data<br/>Money & History"]
        RESEARCH["Research Progress<br/>Available Items"]
    end
    
    HEADER --> DS
    OBJECTS --> DS
    GAMESTATE --> DS
    ENTITIES --> DS
    TILES --> DS
    
    DS --> STREAM
    STREAM --> COMPRESS
    
    GAMESTATE --> PARK
    GAMESTATE --> RIDES
    GAMESTATE --> FINANCE
    GAMESTATE --> RESEARCH
```

**Sources:** [src/openrct2/park/ParkFile.h:1-50](), [src/openrct2/GameStateSnapshots.cpp:42-56]()

### Entity Serialization

The save system handles complex entity hierarchies through a unified serialization interface. Each entity type implements its own `Serialise` method for persistence.

```mermaid
graph TB
    subgraph "Entity Persistence"
        ESS["EntitySnapshot<br/>Serialization Container"]
        GSS["GameStateSnapshot_t<br/>Complete State Snapshot"]
        SPRITE_STREAM["storedSprites<br/>MemoryStream"]
    end
    
    subgraph "Entity Types"
        VEHICLE["Vehicle<br/>Ride Vehicles"]
        GUEST["Guest<br/>Park Visitors"]
        STAFF["Staff<br/>Park Employees"]
        EFFECTS["Effects<br/>Visual Effects"]
    end
    
    subgraph "Serialization Methods"
        V_SER["Vehicle::Serialise"]
        G_SER["Guest::Serialise"]
        S_SER["Staff::Serialise"]
        E_SER["Effect::Serialise"]
    end
    
    GSS --> ESS
    ESS --> SPRITE_STREAM
    
    VEHICLE --> V_SER
    GUEST --> G_SER
    STAFF --> S_SER
    EFFECTS --> E_SER
    
    V_SER --> ESS
    G_SER --> ESS
    S_SER --> ESS
    E_SER --> ESS
```

**Sources:** [src/openrct2/GameStateSnapshots.cpp:74-158](), [src/openrct2/ride/Vehicle.h:280]()

## Import/Export System

OpenRCT2 maintains compatibility with original RollerCoaster Tycoon file formats through specialized importers that convert legacy data structures to the modern format.

### RCT1/RCT2 Import Pipeline

```mermaid
graph TB
    subgraph "Legacy File Formats"
        SC4[".sc4 files<br/>RCT1 Scenarios"]
        SV4[".sv4 files<br/>RCT1 Saved Games"]
        SC6[".sc6 files<br/>RCT2 Scenarios"]
        SV6[".sv6 files<br/>RCT2 Saved Games"]
    end
    
    subgraph "Import System"
        S4IMP["S4Importer<br/>RCT1 Import"]
        S6IMP["S6Importer<br/>RCT2 Import"]
        SAWYER["SawyerChunkReader<br/>Legacy Decoding"]
    end
    
    subgraph "Data Conversion"
        OBJECT_MAP["Object Mapping<br/>Legacy to Modern"]
        ENTITY_CONV["Entity Conversion<br/>Structure Migration"]
        TILE_CONV["Tile Conversion<br/>World Import"]
    end
    
    subgraph "Modern Format"
        GAMESTATE["GameState_t<br/>Current Format"]
        OBJECTS["Object Repository<br/>Modern Objects"]
    end
    
    SC4 --> S4IMP
    SV4 --> S4IMP
    SC6 --> S6IMP
    SV6 --> S6IMP
    
    S4IMP --> SAWYER
    S6IMP --> SAWYER
    
    S4IMP --> OBJECT_MAP
    S6IMP --> OBJECT_MAP
    OBJECT_MAP --> ENTITY_CONV
    ENTITY_CONV --> TILE_CONV
    
    TILE_CONV --> GAMESTATE
    OBJECT_MAP --> OBJECTS
```

**Sources:** [src/openrct2/rct1/S4Importer.cpp:99-147](), [src/openrct2/rct2/S6Importer.cpp:101-123]()

### Object Compatibility Mapping

The import system maintains complex mapping tables to convert RCT1/RCT2 hard-coded object types to OpenRCT2's dynamic object system.

```mermaid
graph TB
    subgraph "RCT1 Compatibility"
        S4["S4 Data Structure"]
        RIDE_MAP["_rideTypeToRideEntryMap<br/>Ride Type Conversion"]
        SCENERY_MAP["_smallSceneryTypeToEntryMap<br/>Scenery Mapping"]
        PATH_MAP["_pathTypeToEntryMap<br/>Path Conversion"]
    end
    
    subgraph "RCT2 Compatibility"
        S6["S6 Data Structure"]
        PATH_SURFACE["_pathToSurfaceMap<br/>Path Surface Mapping"]
        TERRAIN_MAP["_terrainSurfaceEntries<br/>Terrain Mapping"]
    end
    
    subgraph "Modern Object System"
        ENTRY_LIST["RCT12::EntryList<br/>Dynamic Entry Lists"]
        OBJ_REPO["ObjectRepository<br/>Modern Object Store"]
    end
    
    S4 --> RIDE_MAP
    S4 --> SCENERY_MAP
    S4 --> PATH_MAP
    
    S6 --> PATH_SURFACE
    S6 --> TERRAIN_MAP
    
    RIDE_MAP --> ENTRY_LIST
    SCENERY_MAP --> ENTRY_LIST
    PATH_MAP --> ENTRY_LIST
    PATH_SURFACE --> ENTRY_LIST
    TERRAIN_MAP --> ENTRY_LIST
    
    ENTRY_LIST --> OBJ_REPO
```

**Sources:** [src/openrct2/rct1/S4Importer.cpp:123-137](), [src/openrct2/rct2/S6Importer.cpp:112-117]()

## Track Design Management

The track design system provides a repository for saved ride layouts, enabling players to save, share, and reuse track designs across different parks.

### Track Design Repository

```mermaid
graph TB
    subgraph "Track Design Storage"
        TDR["TrackDesignRepository<br/>Design Management"]
        TDI["TrackDesignFileIndex<br/>File Indexing"]
        CACHE["Track Design Cache<br/>Metadata Storage"]
    end
    
    subgraph "Track Design Files"
        TD4[".td4 files<br/>RCT1 Designs"]
        TD6[".td6 files<br/>RCT2 Designs"]
        JSON_TD[".json files<br/>Modern Designs"]
    end
    
    subgraph "Track Design Data"
        TD_META["TrackDesign Metadata<br/>Name, Type, Stats"]
        TD_ELEMENTS["Track Elements<br/>Layout Data"]
        TD_SCENERY["Scenery Elements<br/>Associated Decoration"]
    end
    
    TDR --> TDI
    TDI --> CACHE
    
    TD4 --> TDR
    TD6 --> TDR
    JSON_TD --> TDR
    
    TDR --> TD_META
    TDR --> TD_ELEMENTS
    TDR --> TD_SCENERY
```

**Sources:** [src/openrct2/ride/TrackDesignRepository.cpp:1-50]()

## Scenario Management

The scenario repository manages available scenarios, handling both official scenarios from the original games and custom user-created content.

### Scenario Repository System

```mermaid
graph TB
    subgraph "Scenario Discovery"
        SR["ScenarioRepository<br/>Scenario Management"]
        SFI["ScenarioFileIndex<br/>File Scanner"]
        SS["ScenarioSources<br/>Official Scenario Metadata"]
    end
    
    subgraph "Scenario Types"
        OFFICIAL["Official Scenarios<br/>RCT1/RCT2 Built-in"]
        CUSTOM["Custom Scenarios<br/>User Created"]
        DOWNLOADED["Downloaded Scenarios<br/>Community Content"]
    end
    
    subgraph "Scenario Data"
        INDEX_ENTRY["ScenarioIndexEntry<br/>Scenario Metadata"]
        OBJECTIVE["Objective Data<br/>Win Conditions"]
        PREVIEW["Park Preview<br/>Scenario Overview"]
    end
    
    SR --> SFI
    SR --> SS
    
    SFI --> OFFICIAL
    SFI --> CUSTOM
    SFI --> DOWNLOADED
    
    SR --> INDEX_ENTRY
    INDEX_ENTRY --> OBJECTIVE
    INDEX_ENTRY --> PREVIEW
```

**Sources:** [src/openrct2/scenario/ScenarioRepository.cpp:1-50](), [src/openrct2/scenario/ScenarioSources.cpp:1-50]()

## Data Persistence Architecture

The overall data management system coordinates between different persistence mechanisms to provide comprehensive save/load functionality while maintaining backward compatibility.

```mermaid
graph TB
    subgraph "High-Level Interface"
        PI["ParkImporter<br/>Import Factory"]
        CTX["OpenRCT2::Context<br/>Application Context"]
        GS["GameState_t<br/>Central Game State"]
    end
    
    subgraph "Import/Export Implementations"
        S4["S4Importer<br/>RCT1 Compatibility"]
        S6["S6Importer<br/>RCT2 Compatibility"]
        PARK["ParkFileImporter<br/>Native Format"]
    end
    
    subgraph "Data Sources"
        LEGACY["Legacy Files<br/>.sc4, .sv4, .sc6, .sv6"]
        MODERN["Modern Files<br/>.park"]
        TEMP["Temporary Objects<br/>Runtime Data"]
    end
    
    subgraph "Core Systems"
        OR["ObjectRepository<br/>Asset Management"]
        OM["ObjectManager<br/>Runtime Objects"]
        SR["ScenarioRepository<br/>Scenario Catalog"]
    end
    
    CTX --> PI
    PI --> S4
    PI --> S6
    PI --> PARK
    
    S4 --> GS
    S6 --> GS
    PARK --> GS
    
    LEGACY --> S4
    LEGACY --> S6
    MODERN --> PARK
    
    CTX --> OR
    OR --> OM
    CTX --> SR
    
    OM --> GS
```

**Sources:** [src/openrct2/Context.h:1-50](), [src/openrct2/ParkImporter.h:1-50](), [src/openrct2/GameState.h:1-50]()

---

# Page: Object Repository

# Object Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/Editor.h
- src/openrct2/EditorObjectSelectionSession.cpp
- src/openrct2/EditorObjectSelectionSession.h
- src/openrct2/object/Object.cpp
- src/openrct2/object/Object.h
- src/openrct2/object/ObjectFactory.cpp
- src/openrct2/object/ObjectList.cpp
- src/openrct2/object/ObjectList.h
- src/openrct2/object/ObjectManager.cpp
- src/openrct2/object/ObjectManager.h
- src/openrct2/object/ObjectRepository.cpp
- src/openrct2/object/ObjectRepository.h
- src/openrct2/ride/TrackDesignRepository.cpp
- src/openrct2/ride/TrackDesignRepository.h
- src/openrct2/scenario/ScenarioRepository.cpp
- src/openrct2/scenario/ScenarioRepository.h
- src/openrct2/scenario/ScenarioSources.cpp
- src/openrct2/scenario/ScenarioSources.h

</details>



The Object Repository is OpenRCT2's central system for discovering, indexing, and managing game objects (rides, scenery, paths, etc.) from various file sources. It provides a unified interface for finding and loading objects regardless of whether they come from legacy DAT files, modern JSON files, or ZIP-packaged objects.

For information about managing loaded objects in memory, see [Object Manager](#5.2). For details about save/load functionality, see [Save/Load System](#5.2).

## Architecture Overview

The Object Repository system consists of several interconnected components that work together to provide seamless object management:

```mermaid
graph TB
    subgraph "File Sources"
        DAT["DAT Files<br/>(Legacy RCT1/RCT2)"]
        JSON["JSON Files<br/>(OpenRCT2 Format)"]
        ZIP["ZIP Files<br/>(.parkobj)"]
    end
    
    subgraph "Repository Layer"
        OFI["ObjectFileIndex<br/>Cached File Scanner"]
        OR["ObjectRepository<br/>Main Implementation"]
        ORI["ObjectRepositoryItem<br/>Metadata Storage"]
    end
    
    subgraph "Factory Layer"
        OF["ObjectFactory<br/>Object Creation"]
        ROC["ReadObjectContext<br/>Loading Context"]
    end
    
    subgraph "Management Layer"
        OM["ObjectManager<br/>Runtime Management"]
        OL["ObjectList<br/>Collection Handler"]
    end
    
    subgraph "Application Layer"
        CTX["OpenRCT2::Context<br/>Application State"]
        EDITOR["Editor Sessions<br/>Object Selection"]
    end
    
    DAT --> OFI
    JSON --> OFI
    ZIP --> OFI
    
    OFI --> OR
    OR --> ORI
    OR --> OF
    OF --> ROC
    
    OR --> OM
    OM --> OL
    
    OM --> CTX
    OR --> CTX
    CTX --> EDITOR
```

Sources: [src/openrct2/object/ObjectRepository.cpp:75-176](), [src/openrct2/object/ObjectManager.cpp:56-78](), [src/openrct2/object/ObjectFactory.cpp:120-156]()

## Core Repository Structure

The Object Repository is built around the `IObjectRepository` interface and its primary implementation:

```mermaid
classDiagram
    class IObjectRepository {
        <<interface>>
        +LoadOrConstruct(language)
        +GetNumObjects()
        +GetObjects()
        +FindObject(identifier)
        +FindObjectLegacy(legacyIdentifier)
        +LoadObject(ori)
        +RegisterLoadedObject(ori, object)
        +AddObject(entry, data, size)
    }
    
    class ObjectRepository {
        -_env: IPlatformEnvironment
        -_fileIndex: ObjectFileIndex
        -_items: vector~ObjectRepositoryItem~
        -_newItemMap: ObjectIdentifierMap
        -_itemMap: ObjectEntryMap
        +LoadOrConstruct(language)
        +FindObject(identifier)
        +LoadObject(ori)
        +ScanObject(path)
        +AddItem(item)
    }
    
    class ObjectRepositoryItem {
        +Id: size_t
        +Type: ObjectType
        +Generation: ObjectGeneration
        +Identifier: string
        +ObjectEntry: RCTObjectEntry
        +Path: string
        +Name: string
        +LoadedObject: shared_ptr~Object~
        +RideInfo: struct
        +SceneryGroupInfo: struct
    }
    
    class ObjectFileIndex {
        -kMagicNumber: 0x5844494F
        -kVersion: 31
        -kPattern: "*.dat;*.pob;*.json;*.parkobj"
        +Create(language, path)
        +Serialise(ds, item)
    }
    
    IObjectRepository <|-- ObjectRepository
    ObjectRepository --> ObjectRepositoryItem
    ObjectRepository --> ObjectFileIndex
    ObjectFileIndex --> ObjectRepositoryItem
```

Sources: [src/openrct2/object/ObjectRepository.h:80-102](), [src/openrct2/object/ObjectRepository.cpp:178-196](), [src/openrct2/object/ObjectRepository.h:39-78]()

## Object Sources and File Types

The repository supports multiple object file formats, each with different characteristics:

| Format | Extensions | Generation | Source | Characteristics |
|--------|------------|------------|---------|----------------|
| Legacy DAT | `.dat` | DAT | RCT1/RCT2 | Binary encoded, 8-character names |
| JSON Objects | `.json` | JSON | OpenRCT2 | Text-based, full identifiers |
| ZIP Packages | `.parkobj`, `.pob` | JSON | OpenRCT2 | Compressed with assets |

The repository scans these directories in order:
- OpenRCT2 installation objects directory
- User objects directory  
- RCT1/RCT2 installation directories (if available)

```mermaid
graph LR
    subgraph "Scan Process"
        SD[["Scan Directories"]]
        CF[["Check File Extensions"]]
        CO[["Create Objects"]]
        VI[["Validate & Index"]]
    end
    
    subgraph "File Processing"
        DAT_P["ObjectFactory::CreateObjectFromLegacyFile"]
        JSON_P["ObjectFactory::CreateObjectFromJsonFile"]
        ZIP_P["ObjectFactory::CreateObjectFromZipFile"]
    end
    
    subgraph "Result"
        ORI_R["ObjectRepositoryItem"]
        CACHE["File Index Cache"]
    end
    
    SD --> CF
    CF --> CO
    CO --> VI
    
    CO --> DAT_P
    CO --> JSON_P  
    CO --> ZIP_P
    
    DAT_P --> ORI_R
    JSON_P --> ORI_R
    ZIP_P --> ORI_R
    
    VI --> CACHE
    ORI_R --> CACHE
```

Sources: [src/openrct2/object/ObjectRepository.cpp:96-132](), [src/openrct2/object/ObjectFactory.cpp:263-302](), [src/openrct2/object/ObjectFactory.cpp:432-456]()

## Object Loading and Resolution Process

The repository provides multiple ways to find and load objects, handling both modern identifiers and legacy object entries:

```mermaid
sequenceDiagram
    participant Client
    participant ObjectRepository
    participant ObjectFileIndex  
    participant ObjectFactory
    participant ObjectManager
    
    Client->>ObjectRepository: FindObject(identifier)
    ObjectRepository->>ObjectRepository: Check _newItemMap
    ObjectRepository-->>Client: ObjectRepositoryItem*
    
    Client->>ObjectRepository: LoadObject(ori)
    ObjectRepository->>ObjectFactory: CreateObject based on extension
    
    alt JSON File
        ObjectFactory->>ObjectFactory: CreateObjectFromJsonFile
    else ZIP File  
        ObjectFactory->>ObjectFactory: CreateObjectFromZipFile
    else DAT File
        ObjectFactory->>ObjectFactory: CreateObjectFromLegacyFile
    end
    
    ObjectFactory-->>ObjectRepository: unique_ptr<Object>
    ObjectRepository->>ObjectRepository: RegisterLoadedObject
    ObjectRepository-->>Client: Object*
    
    Client->>ObjectManager: LoadObject(descriptor)
    ObjectManager->>ObjectRepository: FindObject(descriptor)
    ObjectManager->>ObjectRepository: LoadObject(ori)
    ObjectManager->>ObjectManager: Assign to slot
```

Sources: [src/openrct2/object/ObjectRepository.cpp:264-279](), [src/openrct2/object/ObjectRepository.cpp:235-262](), [src/openrct2/object/ObjectManager.cpp:179-201]()

## Repository Operations

### Object Discovery and Indexing

The repository uses a file index system that caches object metadata to avoid re-parsing files on every startup:

```mermaid
graph TB
    subgraph "Index Management"
        LB["LoadOrBuild"]
        FC["File Cache Check"]
        SC["Scan & Create"]
        SER["Serialize to Cache"]
    end
    
    subgraph "Item Processing"
        CRI["Create Repository Item"]
        EM["Extract Metadata"]
        VLD["Validate Object"]
        MAP["Update Maps"]
    end
    
    LB --> FC
    FC -->|Cache Hit| MAP
    FC -->|Cache Miss| SC
    SC --> CRI
    CRI --> EM
    EM --> VLD
    VLD --> MAP
    MAP --> SER
```

The `ObjectFileIndex` uses magic number `0x5844494F` (OIDX) and version 31 for cache validation.

Sources: [src/openrct2/object/ObjectRepository.cpp:198-211](), [src/openrct2/object/ObjectRepository.cpp:75-94]()

### Object Resolution and Conflict Handling

When multiple objects have the same identifier or legacy entry, the repository applies resolution rules:

1. **JSON objects override DAT objects** with the same legacy entry
2. **Newer files override older files** based on timestamp
3. **User directory objects take precedence** over system objects

```mermaid
graph TD
    subgraph "Conflict Resolution"
        CI["Check for Conflicts"]
        TG["Compare Generation"]
        CT["Compare Timestamps"]
        CP["Compare Paths"]
    end
    
    subgraph "Resolution Rules"
        JD["JSON > DAT"]
        NU["Newer > Older"]
        UO["User > Official"]
    end
    
    CI --> TG
    TG -->|Different Gen| JD
    TG -->|Same Gen| CT
    CT --> NU
    CP --> UO
```

Sources: [src/openrct2/object/ObjectRepository.cpp:408-461](), [src/openrct2/object/ObjectRepository.cpp:442-456]()

## Integration with Other Systems

### Object Manager Integration

The Object Repository works closely with the Object Manager to provide runtime object management:

```mermaid
graph LR
    subgraph "Repository Responsibilities"
        DISC["Object Discovery"]
        META["Metadata Storage"]
        LOAD["Object Loading"]
    end
    
    subgraph "Manager Responsibilities"  
        SLOT["Slot Assignment"]
        MEM["Memory Management"]
        DEPS["Dependency Resolution"]
    end
    
    subgraph "Shared State"
        LO["LoadedObject pointer"]
        REG["Registration Status"]
    end
    
    DISC --> META
    META --> LOAD
    LOAD --> LO
    LO --> SLOT
    SLOT --> MEM
    MEM --> REG
    REG --> LO
```

Sources: [src/openrct2/object/ObjectManager.cpp:355-395](), [src/openrct2/object/ObjectRepository.cpp:281-296]()

### Editor Integration

The repository provides object lists for the scenario editor and track designer:

- **Object Selection**: Lists available objects for editor sessions
- **Validation**: Checks object compatibility and requirements  
- **Installation**: Adds new objects from external sources

```mermaid
graph TB
    subgraph "Editor Operations"
        OS["Object Selection UI"]
        VLD["Validation Checks"]  
        INST["Object Installation"]
    end
    
    subgraph "Repository Services"
        LIST["GetObjects()"]
        FIND["FindObject()"]
        ADD["AddObject()"]
        SCAN["ScanObject()"]
    end
    
    OS --> LIST
    OS --> FIND
    VLD --> FIND
    INST --> ADD
    ADD --> SCAN
```

Sources: [src/openrct2/EditorObjectSelectionSession.cpp:409-428](), [src/openrct2/object/ObjectRepository.cpp:298-338]()

The Object Repository serves as the foundation for OpenRCT2's extensible object system, enabling seamless integration of custom content while maintaining compatibility with original RCT1 and RCT2 objects.

---

# Page: Save/Load System

# Save/Load System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Editor.cpp
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



The Save/Load System handles the persistence and restoration of OpenRCT2 game state through the native `.park` file format. This system manages the serialization of all game data including rides, entities, map state, and configuration into a structured, chunk-based file format that can be saved and loaded across game sessions.

For information about importing legacy RCT1/RCT2 files, see [Import/Export](#5.3). For details about game assets and object management, see [Object Repository](#5.1).

## Park File Format

OpenRCT2 uses a native `.park` file format built on the `OrcaStream` container format. This provides a structured, chunk-based approach to storing game data with version compatibility and compression support.

### File Structure

The park file format organizes data into discrete chunks, each identified by a 32-bit type identifier:

```mermaid
graph TD
    ParkFile["ParkFile (.park)"] --> OrcaStream["OrcaStream Container"]
    OrcaStream --> Header["File Header"]
    OrcaStream --> Chunks["Data Chunks"]
    
    Chunks --> AUTHORING["AUTHORING (0x01)"]
    Chunks --> OBJECTS["OBJECTS (0x02)"]
    Chunks --> SCENARIO["SCENARIO (0x03)"]
    Chunks --> GENERAL["GENERAL (0x04)"]
    Chunks --> CLIMATE["CLIMATE (0x05)"]
    Chunks --> PARK["PARK (0x06)"]
    Chunks --> RESEARCH["RESEARCH (0x08)"]
    Chunks --> NOTIFICATIONS["NOTIFICATIONS (0x09)"]
    Chunks --> INTERFACE["INTERFACE (0x20)"]
    Chunks --> TILES["TILES (0x30)"]
    Chunks --> ENTITIES["ENTITIES (0x31)"]
    Chunks --> RIDES["RIDES (0x32)"]
    Chunks --> BANNERS["BANNERS (0x33)"]
    Chunks --> CHEATS["CHEATS (0x36)"]
    Chunks --> RESTRICTED_OBJECTS["RESTRICTED_OBJECTS (0x37)"]
    Chunks --> PLUGIN_STORAGE["PLUGIN_STORAGE (0x38)"]
    Chunks --> PREVIEW["PREVIEW (0x39)"]
    Chunks --> PACKED_OBJECTS["PACKED_OBJECTS (0x80)"]
```

**Sources:** [src/openrct2/park/ParkFile.cpp:76-101]()

### Chunk Types

| Chunk Type | ID | Purpose |
|------------|----|---------| 
| `AUTHORING` | 0x01 | Creator information and metadata |
| `OBJECTS` | 0x02 | Required object references |
| `SCENARIO` | 0x03 | Scenario properties and objectives |
| `GENERAL` | 0x04 | Game state (date, cash, research) |
| `CLIMATE` | 0x05 | Weather and climate data |
| `PARK` | 0x06 | Park-specific settings and statistics |
| `RESEARCH` | 0x08 | Research progress and available items |
| `NOTIFICATIONS` | 0x09 | News items and messages |
| `INTERFACE` | 0x20 | UI state and viewport settings |
| `TILES` | 0x30 | Map tile elements and terrain |
| `ENTITIES` | 0x31 | All game entities (peeps, vehicles, etc.) |
| `RIDES` | 0x32 | Ride definitions and state |
| `BANNERS` | 0x33 | Banner text and placement |
| `PACKED_OBJECTS` | 0x80 | Embedded object data |

**Sources:** [src/openrct2/park/ParkFile.cpp:78-100]()

## Core Save/Load Architecture

The save/load system centers around the `ParkFile` class which orchestrates the serialization and deserialization process:

```mermaid
graph TB
    GameState["GameState_t"] --> ParkFile["ParkFile"]
    ParkFile --> OrcaStream["OrcaStream"]
    OrcaStream --> FileSystem["File System (.park)"]
    
    ParkFile --> ChunkWriters["Chunk Writers"]
    ChunkWriters --> ReadWriteTilesChunk["ReadWriteTilesChunk()"]
    ChunkWriters --> ReadWriteRidesChunk["ReadWriteRidesChunk()"]
    ChunkWriters --> ReadWriteEntitiesChunk["ReadWriteEntitiesChunk()"]
    ChunkWriters --> ReadWriteGeneralChunk["ReadWriteGeneralChunk()"]
    ChunkWriters --> OtherChunks["... other chunks"]
    
    DataSerialiser["DataSerialiser"] --> ChunkWriters
    DataSerialiser --> BinaryData["Binary Data Stream"]
```

**Sources:** [src/openrct2/park/ParkFile.cpp:104-111](), [src/openrct2/park/ParkFile.cpp:179-180]()

### Save Process

The save operation follows this sequence:

1. **Initialization**: Create `OrcaStream` in writing mode
2. **Object Collection**: Gather required objects and dependencies  
3. **Chunk Serialization**: Write each data chunk in order
4. **File Writing**: Commit data to disk through `OrcaStream`

Key methods in the save process:

| Method | Purpose |
|--------|---------|
| `ParkFile::Save()` | Main save entry point |
| `ReadWriteObjectsChunk()` | Serialize object requirements |
| `ReadWriteTilesChunk()` | Serialize map tile data |
| `ReadWriteRidesChunk()` | Serialize ride definitions |
| `ReadWriteEntitiesChunk()` | Serialize all game entities |

**Sources:** [src/openrct2/park/ParkFile.cpp:179-197]()

### Load Process

The load operation reverses the save process:

1. **File Opening**: Create `OrcaStream` in reading mode
2. **Version Check**: Validate file format compatibility
3. **Object Loading**: Load required objects (if not skipped)
4. **Chunk Deserialization**: Read chunks in dependency order
5. **State Restoration**: Apply loaded data to `GameState_t`

```mermaid
sequenceDiagram
    participant Client
    participant ParkFile
    participant OrcaStream
    participant GameState
    
    Client->>ParkFile: Load(path, skipObjectCheck)
    ParkFile->>OrcaStream: Open file stream
    ParkFile->>ParkFile: ThrowIfIncompatibleVersion()
    
    alt !skipObjectCheck
        ParkFile->>ParkFile: ReadWriteObjectsChunk()
        ParkFile->>ParkFile: ReadWritePackedObjectsChunk()
    end
    
    Client->>ParkFile: Import(gameState)
    ParkFile->>GameState: ReadWriteTilesChunk()
    ParkFile->>GameState: ReadWriteRidesChunk()
    ParkFile->>GameState: ReadWriteEntitiesChunk()
    ParkFile->>GameState: ... other chunks
    ParkFile->>GameState: Apply loaded state
```

**Sources:** [src/openrct2/park/ParkFile.cpp:134-151](), [src/openrct2/park/ParkFile.cpp:154-177]()

## Game State Serialization

The `DataSerialiser` class handles the low-level serialization of game data structures. It provides a unified interface for reading and writing binary data with automatic endianness handling.

### Entity Serialization

Game entities (vehicles, peeps, particles, etc.) use a structured serialization approach:

```mermaid
graph LR
    EntityRegistry["EntityRegistry"] --> SerializeAllEntities["SerializeAllEntities()"]
    SerializeAllEntities --> EntityTypes["Entity Types"]
    
    EntityTypes --> Vehicle["Vehicle::Serialise()"]
    EntityTypes --> Guest["Guest::Serialise()"]  
    EntityTypes --> Staff["Staff::Serialise()"]
    EntityTypes --> Balloon["Balloon::Serialise()"]
    EntityTypes --> Duck["Duck::Serialise()"]
    EntityTypes --> Others["... other types"]
    
    Vehicle --> VehicleData["Vehicle State Data"]
    Guest --> GuestData["Guest State Data"]
    Staff --> StaffData["Staff State Data"]
```

**Sources:** [src/openrct2/park/ParkFile.cpp:830-890]()

### Ride Serialization

Rides require special handling due to their complex state and relationships:

```mermaid
graph TD
    RideManager["RideManager"] --> RideIteration["Iterate Active Rides"]
    RideIteration --> RideData["Core Ride Data"]
    RideIteration --> Stations["Station Information"]
    RideIteration --> Vehicles["Vehicle References"]
    RideIteration --> Measurements["Ride Measurements"]
    
    RideData --> Serializer["DataSerialiser"]
    Stations --> Serializer
    Vehicles --> EntityReferences["Entity ID References"]
    Measurements --> MeasurementData["Rating/Speed Data"]
```

**Sources:** [src/openrct2/park/ParkFile.cpp:920-980]()

## Game State Snapshots

The snapshot system provides lightweight game state capture for rollback scenarios, primarily used in multiplayer for desync detection and recovery:

```mermaid
graph TB
    GameStateSnapshot["GameStateSnapshot_t"] --> StoredSprites["storedSprites MemoryStream"]
    GameStateSnapshot --> ParkParameters["parkParameters MemoryStream"]
    GameStateSnapshot --> Metadata["tick, srand0"]
    
    StoredSprites --> EntitySnapshot["EntitySnapshot Union"]
    EntitySnapshot --> EntityData["Raw Entity Data (0x200 bytes)"]
    
    ParkParameters --> GameData["Serialized Game State"]
    GameData --> Cash["Cash/Finance"]
    GameData --> Date["Date/Time"]
    GameData --> Research["Research State"]
```

**Sources:** [src/openrct2/GameStateSnapshots.cpp:42-56]()

### Snapshot Creation and Restoration

| Operation | Method | Purpose |
|-----------|---------|---------|
| Create | `GameStateSnapshots::CreateSnapshot()` | Capture current state |
| Compare | `GameStateSnapshots::CompareSnapshots()` | Detect state differences |
| Apply | `GameStateSnapshots::SerialiseSnapshot()` | Restore previous state |

**Sources:** [src/openrct2/GameStateSnapshots.cpp:75-120]()

## Version Compatibility

The save/load system implements forward and backward compatibility through version checking:

```cpp
// Version compatibility check
if (header.MinVersion > kParkFileCurrentVersion) {
    throw UnsupportedVersionException(header.MinVersion, header.TargetVersion);
}
```

| Version Field | Purpose |
|---------------|---------|
| `MinVersion` | Minimum OpenRCT2 version required to load |
| `TargetVersion` | Version this file was created with |
| `kParkFileCurrentVersion` | Current format version |

**Sources:** [src/openrct2/park/ParkFile.cpp:116-123]()

## Integration with Other Systems

The save/load system integrates deeply with other OpenRCT2 subsystems:

### Object System Integration

Before loading park data, the system ensures all required objects are available:

```mermaid
graph LR
    ParkFile --> RequiredObjects["RequiredObjects List"]
    RequiredObjects --> ObjectManager["ObjectManager"]
    ObjectManager --> ObjectRepository["ObjectRepository"]
    ObjectRepository --> LoadedObjects["Available Objects"]
    
    LoadedObjects --> CompatibilityCheck["Object Compatibility Check"]
    CompatibilityCheck --> ProceedLoad["Proceed with Load"]
    CompatibilityCheck --> ErrorMissingObjects["Error: Missing Objects"]
```

**Sources:** [src/openrct2/park/ParkFile.cpp:146-150]()

### Entity System Integration

The save/load system works closely with the entity registry to manage all game objects:

```mermaid
graph TB
    EntityRegistry["EntityRegistry"] --> EntityList["EntityList<T>"]
    EntityList --> SaveProcess["Entity Serialization"]
    SaveProcess --> EntitySnapshot["EntitySnapshot (0x200 bytes)"]
    
    LoadProcess["Entity Deserialization"] --> EntityFactory["Entity Factory"]
    EntityFactory --> RecreatedEntities["Recreated Entities"]
    RecreatedEntities --> EntityRegistry
```

**Sources:** [src/openrct2/GameStateSnapshots.cpp:30-40](), [src/openrct2/park/ParkFile.cpp:830-890]()

The save/load system provides a robust foundation for game state persistence, enabling players to save their progress and share parks while maintaining compatibility across different OpenRCT2 versions and ensuring data integrity through structured serialization.

---

# Page: Import/Export

# Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/Csg.cpp
- src/openrct2/rct1/Csg.h
- src/openrct2/rct1/Limits.h
- src/openrct2/rct1/RCT1.h
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct1/Tables.cpp
- src/openrct2/rct1/Tables.h
- src/openrct2/rct12/RCT12.cpp
- src/openrct2/rct12/RCT12.h
- src/openrct2/rct2/Limits.h
- src/openrct2/rct2/RCT2.cpp
- src/openrct2/rct2/RCT2.h
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



The Import/Export system enables OpenRCT2 to load saved games and scenarios from the original RollerCoaster Tycoon 1 (RCT1) and RollerCoaster Tycoon 2 (RCT2) games. This system consists of specialized importer classes that handle the S4 and S6 file formats, converting legacy data structures into OpenRCT2's internal representation.

## File Format Support

OpenRCT2 can load saved games and scenarios from both RCT1 and RCT2:

| Game  | Save File Extension | Scenario Extension | Format Name |
|-------|---------------------|-------------------|-------------|
| RCT1  | .SV4                | .SC4              | S4          |
| RCT2  | .SV6                | .SC6              | S6          |
| RCT1 (Loopy Landscapes) | .SV4 | .SC4 | S4 (with LL-specific elements) |

The system can also handle encrypted scenarios from the RCT1 expansions (with `.SEA` extension).

Sources: [src/openrct2/rct1/S4Importer.cpp:148-175](), [src/openrct2/rct2/S6Importer.cpp:126-139](), [test/tests/S6ImportExportTests.cpp:281-290]()

## Importer Architecture

The import system uses the `IParkImporter` interface with specialized implementations for each legacy format. The `S4Importer` class handles RCT1 files while `S6Importer` handles RCT2 files.

#### Core Importer Classes
```mermaid
graph TB
    subgraph "Importer Class Hierarchy"
        IParkImporter["IParkImporter Interface"]
        S4Importer["S4Importer"]
        S6Importer["S6Importer"]
        
        IParkImporter --> S4Importer
        IParkImporter --> S6Importer
    end
    
    subgraph "File Format Support"
        S4Files[".sv4/.sc4 files"]
        S6Files[".sv6/.sc6 files"]
        
        S4Files --> S4Importer
        S6Files --> S6Importer
    end
    
    subgraph "Core Methods"
        LoadMethod["Load()"]
        ImportMethod["Import()"]
        PopulateIndexEntry["PopulateIndexEntry()"]
        
        S4Importer --> LoadMethod
        S4Importer --> ImportMethod
        S4Importer --> PopulateIndexEntry
        
        S6Importer --> LoadMethod
        S6Importer --> ImportMethod  
        S6Importer --> PopulateIndexEntry
    end
```

The import process consists of two main phases:
1. **Loading phase** - `Load()` reads the file, decodes it using `SawyerCoding`, and identifies required objects
2. **Import phase** - `Import()` populates the `GameState_t` with converted data

Sources: [src/openrct2/rct1/S4Importer.cpp:99-144](), [src/openrct2/rct2/S6Importer.cpp:101-123](), [src/openrct2/ParkImporter.h]()

## Import Process Flow

#### S4Importer (RCT1) Process
```mermaid
flowchart TD
    subgraph "S4Importer::LoadFromStream"
        ReadAndDecodeS4["ReadAndDecodeS4()"]
        InitialiseEntryMaps["InitialiseEntryMaps()"]
        CreateAvailableObjectMappings["CreateAvailableObjectMappings()"]
        GetRequiredObjects["GetRequiredObjects()"]
        
        ReadAndDecodeS4 --> InitialiseEntryMaps
        InitialiseEntryMaps --> CreateAvailableObjectMappings
        CreateAvailableObjectMappings --> GetRequiredObjects
    end
    
    subgraph "S4Importer::Import"
        Initialise["Initialise()"]
        ImportRides["ImportRides()"]
        ImportEntities["ImportEntities()"]
        ImportTileElements["ImportTileElements()"]
        ImportFinance["ImportFinance()"]
        ImportResearch["ImportResearch()"]
        ImportParkFlags["ImportParkFlags()"]
        
        Initialise --> ImportRides
        ImportRides --> ImportEntities
        ImportEntities --> ImportTileElements
        ImportTileElements --> ImportFinance
        ImportFinance --> ImportResearch
        ImportResearch --> ImportParkFlags
    end
```

#### S6Importer (RCT2) Process
```mermaid
flowchart TD
    subgraph "S6Importer::LoadFromStream"
        SawyerChunkReader["SawyerChunkReader"]
        ReadChunk["chunkReader.ReadChunk()"]
        ExportPackedObject["_objectRepository.ExportPackedObject()"]
        
        SawyerChunkReader --> ReadChunk
        ReadChunk --> ExportPackedObject
    end
    
    subgraph "S6Importer::Import"
        DetermineFlatRideStatus["DetermineFlatRideStatus()"]
        ImportTileElements["ImportTileElements()"]
        ImportEntities["ImportEntities()"]
        ConvertPeepAnimationType["ConvertPeepAnimationTypeToObjects()"]
        
        DetermineFlatRideStatus --> ImportTileElements
        ImportTileElements --> ImportEntities
        ImportEntities --> ConvertPeepAnimationType
    end
```

Sources: [src/openrct2/rct1/S4Importer.cpp:175-187](), [src/openrct2/rct1/S4Importer.cpp:189-225](), [src/openrct2/rct2/S6Importer.cpp:155-227](), [src/openrct2/rct2/S6Importer.cpp:347-380]()

## Object Mapping System

The `S4Importer` class maintains multiple lookup tables to map RCT1's hardcoded object types to OpenRCT2's dynamic object system. The `CreateAvailableObjectMappings()` method builds these mappings by scanning the map and research list.

#### Object Mapping Tables in S4Importer
```mermaid
graph TB
    subgraph "S4Importer Lookup Tables"
        _rideTypeToRideEntryMap["_rideTypeToRideEntryMap[RideType::Count]"]
        _vehicleTypeToRideEntryMap["_vehicleTypeToRideEntryMap[VehicleType::Count]"]
        _smallSceneryTypeToEntryMap["_smallSceneryTypeToEntryMap[256]"]
        _largeSceneryTypeToEntryMap["_largeSceneryTypeToEntryMap[256]"]
        _wallTypeToEntryMap["_wallTypeToEntryMap[256]"]
        _pathTypeToEntryMap["_pathTypeToEntryMap[24]"]
        _terrainSurfaceTypeToEntryMap["_terrainSurfaceTypeToEntryMap[16]"]
        _terrainEdgeTypeToEntryMap["_terrainEdgeTypeToEntryMap[16]"]
    end
    
    subgraph "RCT12::EntryList Collections"
        _rideEntries["_rideEntries"]
        _smallSceneryEntries["_smallSceneryEntries"]
        _largeSceneryEntries["_largeSceneryEntries"]
        _wallEntries["_wallEntries"]
        _pathEntries["_pathEntries"]
        _terrainSurfaceEntries["_terrainSurfaceEntries"]
        _terrainEdgeEntries["_terrainEdgeEntries"]
    end
```

#### Mapping Process Flow
```mermaid
flowchart LR
    subgraph "Object Mapping Flow"
        CreateAvailableObjectMappings["CreateAvailableObjectMappings()"]
        AddDefaultEntries["AddDefaultEntries()"]
        AddAvailableEntriesFromResearchList["AddAvailableEntriesFromResearchList()"]
        AddAvailableEntriesFromMap["AddAvailableEntriesFromMap()"]
        AddAvailableEntriesFromRides["AddAvailableEntriesFromRides()"]
        
        CreateAvailableObjectMappings --> AddDefaultEntries
        AddDefaultEntries --> AddAvailableEntriesFromResearchList
        AddAvailableEntriesFromResearchList --> AddAvailableEntriesFromMap
        AddAvailableEntriesFromMap --> AddAvailableEntriesFromRides
    end
```

Sources: [src/openrct2/rct1/S4Importer.cpp:124-138](), [src/openrct2/rct1/S4Importer.cpp:398-407](), [src/openrct2/rct1/S4Importer.cpp:409-448]()

## Detailed Mapping Tables

The mapping system uses extensive lookup tables to translate between game formats:

| RCT1/RCT2 Element | OpenRCT2 Element | Mapping System |
|-------------------|------------------|----------------|
| Ride Types | Ride Objects | `_rideTypeToRideEntryMap` |
| Vehicle Types | Vehicle Objects | `_vehicleTypeToRideEntryMap` |
| Small Scenery | Small Scenery Objects | `_smallSceneryTypeToEntryMap` |
| Large Scenery | Large Scenery Objects | `_largeSceneryTypeToEntryMap` |
| Walls | Wall Objects | `_wallTypeToEntryMap` |
| Banners | Banner Objects | `_bannerTypeToEntryMap` |
| Paths | Path Surface Objects | `_pathTypeToEntryMap` |
| Path Additions | Path Addition Objects | `_pathAdditionTypeToEntryMap` |
| Scenery Groups | Scenery Group Objects | `_sceneryThemeTypeToEntryMap` |
| Terrain Surfaces | Terrain Surface Objects | `_terrainSurfaceTypeToEntryMap` |
| Terrain Edges | Terrain Edge Objects | `_terrainEdgeTypeToEntryMap` |

Sources: [src/openrct2/rct1/S4Importer.cpp:110-138](), [src/openrct2/rct1/Tables.cpp:118-140](), [src/openrct2/rct1/Tables.cpp:144-165]()

## S4 Format (RCT1) Implementation

The `S4Importer` class handles RCT1's S4 format through specialized decoding and conversion methods. The `S4` structure represents the complete RCT1 save file format.

#### S4 File Structure and Decoding
```mermaid
flowchart TD
    subgraph "S4 File Processing"
        S4File[".sv4/.sc4 File"]
        ReadAndDecodeS4["ReadAndDecodeS4()"]
        SawyerCoding["SawyerCoding::DecodeSV4()/DecodeSC4()"]
        S4Structure["S4 struct"]
        
        S4File --> ReadAndDecodeS4
        ReadAndDecodeS4 --> SawyerCoding
        SawyerCoding --> S4Structure
    end
    
    subgraph "RCT1-Specific Conversions"
        ImportRides["ImportRides()"]
        ConvertRCT1ToRCT2RideType["ConvertRCT1ToRCT2RideType()"]
        ImportTileElements["ImportTileElements()"]
        ImportEntities["ImportEntities()"]
        ImportResearch["ImportResearch()"]
        
        S4Structure --> ImportRides
        ImportRides --> ConvertRCT1ToRCT2RideType
        S4Structure --> ImportTileElements
        S4Structure --> ImportEntities
        S4Structure --> ImportResearch
    end
```

#### RCT1 Ride Type Conversion
The system converts RCT1's `RideType` enum to RCT2 equivalents using lookup tables defined in `RCT1::Tables`:

```mermaid
graph LR
    subgraph "Ride Type Mapping"
        RCT1RideType["RCT1::RideType"]
        ConversionTable["RCT1::GetRideType()"]
        RCT2RideType["ride_type_t"]
        
        RCT1RideType --> ConversionTable
        ConversionTable --> RCT2RideType
    end
```

Sources: [src/openrct2/rct1/S4Importer.cpp:320-345](), [src/openrct2/rct1/S4Importer.cpp:2700-2800](), [src/openrct2/rct1/Tables.cpp:24-117](), [src/openrct2/rct1/RCT1.h:495-760]()

## S6 Format (RCT2) Implementation

The `S6Importer` class handles RCT2's S6 format using `SawyerChunkReader` for structured data reading. The `S6Data` structure contains the complete RCT2 save file layout.

#### S6 File Structure and Reading
```mermaid
flowchart TD
    subgraph "S6 File Processing"
        S6File[".sv6/.sc6 File"]
        SawyerChunkReader["SawyerChunkReader"]
        S6Header["S6Data::Header"]
        S6Info["S6Data::Info"]
        PackedObjects["Packed Objects"]
        S6Objects["S6Data::Objects"]
        GameData["Game Data Chunks"]
        
        S6File --> SawyerChunkReader
        SawyerChunkReader --> S6Header
        S6Header --> S6Info
        S6Info --> PackedObjects
        PackedObjects --> S6Objects
        S6Objects --> GameData
    end
    
    subgraph "RCT2-Specific Processing"
        DECRYPT_MONEY["DECRYPT_MONEY() macro"]
        DetermineFlatRideStatus["DetermineFlatRideStatus()"]
        convertNewsQueue["convertNewsQueue()"]
        ImportPathToSurfaceMap["Path to Surface Mapping"]
        
        GameData --> DECRYPT_MONEY
        GameData --> DetermineFlatRideStatus
        GameData --> convertNewsQueue
        GameData --> ImportPathToSurfaceMap
    end
```

#### Money Decryption
RCT2 encrypted money values using XOR and bit rotation:

```mermaid
graph LR
    subgraph "Money Value Conversion"
        EncryptedMoney["Encrypted money32"]
        DECRYPT_MONEY["DECRYPT_MONEY(money)"]
        DecryptedMoney["Decrypted money32"]
        ToMoney64["ToMoney64()"]
        OpenRCT2Money["money64"]
        
        EncryptedMoney --> DECRYPT_MONEY
        DECRYPT_MONEY --> DecryptedMoney
        DecryptedMoney --> ToMoney64
        ToMoney64 --> OpenRCT2Money
    end
```

Sources: [src/openrct2/rct2/S6Importer.cpp:96-97](), [src/openrct2/rct2/S6Importer.cpp:158-223](), [src/openrct2/rct2/S6Importer.cpp:315-345](), [src/openrct2/rct2/RCT2.h:69-142]()

## Graphics Data Compatibility

RCT1 also uses specific graphics data files that OpenRCT2 can handle:

| File | Purpose | Handling |
|------|---------|----------|
| CSG1.DAT | Graphics data | Read for RCT1 objects |
| CSG1I.DAT | Graphics index | Used to access CSG1.DAT |

OpenRCT2 can validate and use original RCT1 graphics data when needed.

Sources: [src/openrct2/rct1/Csg.cpp:19-56](), [src/openrct2/rct1/Csg.cpp:63-92]()

## Testing and Validation

OpenRCT2 includes comprehensive testing to ensure import/export fidelity through the `GameStateSnapshots` system and dedicated test suites.

#### Import/Export Test Flow
```mermaid
flowchart LR
    subgraph "S6ImportExportTests"
        ImportPark["Import Original Park"]
        GameStateSnapshotCreate["GameStateSnapshotCreate()"]
        ExportToBuffer["Export to Buffer"]
        ImportFromBuffer["Import from Buffer"]
        GameStateSnapshotCompare["GameStateSnapshotCompare()"]
        
        ImportPark --> GameStateSnapshotCreate
        GameStateSnapshotCreate --> ExportToBuffer
        ExportToBuffer --> ImportFromBuffer
        ImportFromBuffer --> GameStateSnapshotCompare
    end
    
    subgraph "Snapshot Validation"
        EntitySnapshot["EntitySnapshot union"]
        SerialiseSprites["SerialiseSprites()"]
        DataSerialiser["DataSerialiser"]
        
        GameStateSnapshotCreate --> EntitySnapshot
        EntitySnapshot --> SerialiseSprites
        SerialiseSprites --> DataSerialiser
    end
```

#### Entity Serialization for Testing
The `GameStateSnapshot_t` class captures complete game state including all entities:

```mermaid
graph TB
    subgraph "Entity Types in Snapshots"
        Vehicle["Vehicle"]
        Guest["Guest"]
        Staff["Staff"]
        Litter["Litter"]
        MoneyEffect["MoneyEffect"]
        Balloon["Balloon"]
        Duck["Duck"]
        JumpingFountain["JumpingFountain"]
        SteamParticle["SteamParticle"]
    end
    
    subgraph "Snapshot Process"
        EntitiesSizeCheck["EntitiesSizeCheck<T>()"]
        EntitySnapshot["EntitySnapshot"]
        MemoryStream["MemoryStream"]
        
        Vehicle --> EntitiesSizeCheck
        Guest --> EntitiesSizeCheck
        Staff --> EntitiesSizeCheck
        EntitiesSizeCheck --> EntitySnapshot
        EntitySnapshot --> MemoryStream
    end
```

Sources: [test/tests/S6ImportExportTests.cpp:126-190](), [src/openrct2/GameStateSnapshots.cpp:42-136](), [src/openrct2/GameStateSnapshots.cpp:75-136]()

## Currency and Value Conversion

RCT1/RCT2 used different approaches for storing monetary values and park rating calculations. OpenRCT2 converts these values appropriately:

| Value Type | Conversion Method |
|------------|-------------------|
| Money | RCT2 used an XOR encryption scheme on money values |
| Park Value | Converted using a scaling factor to maintain game balance |
| Ride Values | Adjusted to maintain proper in-game economics |

Sources: [src/openrct2/rct2/S6Importer.cpp:96-97](), [src/openrct2/rct1/S4Importer.cpp:298-321]()

## Limitations and Differences

While OpenRCT2 aims for full compatibility, there are some unavoidable differences:

- Some ride types behave slightly differently due to physics engine differences
- Some visual elements might appear differently due to rendering engine differences
- Certain RCT1-exclusive features are reimplemented but may not be identical
- Custom objects from RCT1/RCT2 might require adjustment for full compatibility

Sources: [src/openrct2/rct1/S4Importer.cpp:849-896](), [src/openrct2/rct2/S6Importer.cpp:717-730]()

## String and Data Format Conversion

Both importers handle format-specific data conversions including string encoding, money encryption, and data structure differences.

#### String Encoding Conversion
```mermaid
flowchart LR
    subgraph "String Format Conversion"
        RCT12String["RCT1/RCT2 String\n(Code Page 437/1252)"]
        IsLikelyUTF8["IsLikelyUTF8()"]
        RCT2StringToUTF8["RCT2StringToUTF8()"]
        RCT2StringToUTF8Self["RCT2StringToUTF8Self()"]
        UTF8String["OpenRCT2 String (UTF-8)"]
        
        RCT12String --> IsLikelyUTF8
        IsLikelyUTF8 --> |"false"| RCT2StringToUTF8
        IsLikelyUTF8 --> |"false"| RCT2StringToUTF8Self
        RCT2StringToUTF8 --> UTF8String
        RCT2StringToUTF8Self --> UTF8String
    end
```

#### RCT2 Money Decryption
The `S6Importer` handles RCT2's encrypted money values using bitwise operations:

```mermaid
graph LR
    subgraph "Money Decryption Process"
        EncryptedMoney["money32 (encrypted)"]
        XOROperation["XOR with 0xF4EC9621"]
        ROLOperation["Numerics::rol32(result, 13)"]
        DecryptedMoney["money32 (decrypted)"]
        
        EncryptedMoney --> XOROperation
        XOROperation --> ROLOperation
        ROLOperation --> DecryptedMoney
    end
```

Sources: [src/openrct2/rct2/S6Importer.cpp:96-97](), [src/openrct2/rct2/S6Importer.cpp:170-176](), [src/openrct2/rct12/CSStringConverter.h]()

## File Format Detection

OpenRCT2 uses several techniques to identify file types and versions:

| Detection Method | Purpose |
|------------------|---------|
| File extension | Basic file type identification (.sv4, .sc4, .sv6, .sc6) |
| SawyerCoding detection | Identifies RCT1 vs RCT2 encoding schemes |
| Version number | Differentiates between RCT1 vanilla, AA, or LL expansions |
| File signature | Validates file integrity |

Sources: [src/openrct2/rct1/S4Importer.cpp:183-184](), [src/openrct2/rct1/S4Importer.cpp:324-348]()

---

# Page: Multiplayer

# Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- debian/changelog
- distribution/linux/openrct2.appdata.xml
- distribution/macos/Info.plist
- distribution/readme.txt
- readme.md
- scripts/setenv
- src/openrct2-android/app/build.gradle
- src/openrct2/Version.h
- src/openrct2/network/NetworkBase.cpp

</details>



OpenRCT2's multiplayer system enables cooperative gameplay where multiple players can collaboratively build and manage theme parks in real-time. The system implements a client-server architecture that synchronizes game state, manages player permissions, and handles network communication between participants.

For detailed information about the underlying network protocols and connection management, see [Network System](#6.1). For specifics on how game state is kept synchronized between clients, see [Game Synchronization](#6.2).

## Architecture Overview

OpenRCT2's multiplayer implementation follows a dedicated server model where one instance acts as the authoritative host while others connect as clients. The server maintains the canonical game state and coordinates all player actions.

### Client-Server Communication Flow

```mermaid
flowchart TD
    subgraph "Client Side"
        ClientApp["OpenRCT2 Client"]
        ClientConn["NetworkConnection"]
        ClientHandlers["Client Command Handlers"]
    end
    
    subgraph "Server Side"
        ServerApp["OpenRCT2 Server"]
        ServerConn["NetworkConnection"]
        ServerHandlers["Server Command Handlers"]
        GameState["GameState_t"]
    end
    
    subgraph "Network Layer"
        TCP["TCP Socket Connection"]
    end
    
    ClientApp --> ClientConn
    ClientConn --> TCP
    TCP --> ServerConn
    ServerConn --> ServerApp
    
    ClientHandlers --> ClientConn
    ServerHandlers --> ServerConn
    
    ServerApp --> GameState
    GameState --> ServerHandlers
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:115-155](), [src/openrct2/network/NetworkBase.cpp:254-419]()

### Core Network Architecture

The multiplayer system is built around the `NetworkBase` class, which serves as the central coordinator for all networking functionality. This class manages both client and server modes within the same codebase.

```mermaid
flowchart TB
    subgraph "OpenRCT2 Context"
        Context["OpenRCT2::Context"]
        GameState["GameState_t"]
    end
    
    subgraph "Network System"
        NetworkBase["NetworkBase"]
        NetworkConnection["NetworkConnection"]
        NetworkPlayer["NetworkPlayer"]
        NetworkGroup["NetworkGroup"]
        NetworkUser["NetworkUser"]
    end
    
    subgraph "Communication"
        NetworkPacket["NetworkPacket"]
        NetworkCommand["NetworkCommand enum"]
        CommandHandlers["Command Handler Maps"]
    end
    
    subgraph "Infrastructure"
        TcpSocket["ITcpSocket"]
        NetworkKey["NetworkKey"]
        UserManager["NetworkUserManager"]
    end
    
    Context --> NetworkBase
    NetworkBase --> GameState
    NetworkBase --> NetworkConnection
    NetworkBase --> NetworkPlayer
    NetworkBase --> NetworkGroup
    
    NetworkConnection --> TcpSocket
    NetworkConnection --> NetworkPacket
    
    NetworkBase --> CommandHandlers
    CommandHandlers --> NetworkCommand
    
    NetworkBase --> UserManager
    UserManager --> NetworkUser
    NetworkPlayer --> NetworkGroup
    NetworkBase --> NetworkKey
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:115-155](), [src/openrct2/network/NetworkBase.cpp:123-151]()

## Core Components

### NetworkBase Class

The `NetworkBase` class inherits from `OpenRCT2::System` and serves as the primary interface for all multiplayer functionality. It maintains separate command handler maps for client and server operations:

- **Client handlers**: Process incoming commands from the server
- **Server handlers**: Process incoming commands from connected clients
- **Connection management**: Maintains lists of active client connections
- **Game state coordination**: Synchronizes game state between participants

The class supports three primary modes defined by the `mode` member variable:
- `NETWORK_MODE_NONE`: No networking active
- `NETWORK_MODE_CLIENT`: Connected to a server
- `NETWORK_MODE_SERVER`: Hosting other clients

**Sources:** [src/openrct2/network/NetworkBase.cpp:115-155](), [src/openrct2/network/NetworkBase.cpp:421-428]()

### Network Commands and Communication

The system uses a command-based protocol where all communication is structured as discrete `NetworkCommand` enums. Each command type has corresponding handler functions on both client and server sides.

```mermaid
flowchart LR
    subgraph "Client Commands"
        ClientAuth["AUTH"]
        ClientMap["MAP"]
        ClientChat["CHAT"]
        ClientGameAction["GAME_ACTION"]
        ClientTick["TICK"]
        ClientPlayerList["PLAYERLIST"]
    end
    
    subgraph "Server Commands"
        ServerAuth["AUTH"]
        ServerChat["CHAT"]
        ServerGameAction["GAME_ACTION"]
        ServerPing["PING"]
        ServerGameInfo["GAMEINFO"]
        ServerMapRequest["MAP_REQUEST"]
    end
    
    subgraph "Bidirectional"
        AuthFlow["Authentication"]
        GameActions["Game Actions"]
        ChatMessages["Chat Messages"]
    end
    
    ClientAuth --> AuthFlow
    ServerAuth --> AuthFlow
    
    ClientGameAction --> GameActions
    ServerGameAction --> GameActions
    
    ClientChat --> ChatMessages
    ServerChat --> ChatMessages
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:123-151]()

### Player and Permission Management

The multiplayer system implements a sophisticated permission model through `NetworkGroup` and `NetworkPlayer` objects:

- **NetworkPlayer**: Represents an individual connected client with associated metadata
- **NetworkGroup**: Defines permission sets that control what actions players can perform
- **NetworkUser**: Persistent user data stored server-side for authentication and group assignment

The system includes three default groups:
1. **Admin** (ID 0): Full permissions for all actions
2. **Spectator** (ID 1): Limited to chat only
3. **User** (ID 2): Most permissions except administrative functions

**Sources:** [src/openrct2/network/NetworkBase.cpp:1044-1075](), [src/openrct2/network/NetworkBase.cpp:982-1002]()

## Network Communication Protocol

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant KeySystem as "Crypto Key System"
    
    Client->>Server: TOKEN command
    Server->>Client: Request authentication
    Client->>KeySystem: Load/Generate private key
    KeySystem-->>Client: Private key ready
    Client->>Server: AUTH command with public key
    Server->>Server: Validate key and assign group
    Server->>Client: Authentication result
    
    alt Authentication Success
        Server->>Client: MAP command (game data)
        Server->>Client: PLAYERLIST command
        Client->>Server: Ready for game commands
    else Authentication Failure
        Server->>Client: Disconnect with reason
    end
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:288-351](), [src/openrct2/network/NetworkBase.cpp:143-151]()

### Game State Synchronization

The server maintains authoritative game state and broadcasts updates to all connected clients. Key synchronization mechanisms include:

- **Tick-based updates**: Server sends `TICK` commands with current game state
- **Action validation**: All player actions are validated server-side before application
- **Desync detection**: Clients report checksums to detect state divergence
- **State snapshots**: Server can send complete game state for resynchronization

**Sources:** [src/openrct2/network/NetworkBase.cpp:804-835](), [src/openrct2/network/NetworkBase.cpp:842-869]()

## Integration with Game Systems

The multiplayer system integrates deeply with OpenRCT2's core game systems:

### Game Action System

All player-initiated actions (building rides, hiring staff, etc.) flow through the network layer when in multiplayer mode. The server validates each action before applying it to the authoritative game state.

### Entity Management

The system synchronizes all game entities (guests, staff, vehicles) across clients using checksums and periodic state updates. Entity tweening is applied only to on-screen entities for performance optimization.

### UI Coordination

Windows and UI elements are synchronized to show consistent information across clients. The system handles window management for multiplayer-specific interfaces like player lists and chat.

**Sources:** [src/openrct2/network/NetworkBase.cpp:201-218](), [src/openrct2/network/NetworkBase.cpp:785-802]()

---

# Page: Network System

# Network System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- debian/changelog
- distribution/linux/openrct2.appdata.xml
- distribution/macos/Info.plist
- distribution/readme.txt
- readme.md
- scripts/setenv
- src/openrct2-android/app/build.gradle
- src/openrct2/Version.h
- src/openrct2/network/NetworkBase.cpp

</details>



This document covers OpenRCT2's multiplayer networking system, which enables cooperative multiplayer gameplay through a client-server architecture. The system handles connection management, authentication, game state synchronization, and player coordination. For information about game state management and synchronization details, see [Game Synchronization](#6.2).

## Architecture Overview

The network system implements a client-server model where one player hosts a server and others connect as clients. All game actions are coordinated through the server to maintain consistency across all connected players.

```mermaid
graph TB
    subgraph "Network System Architecture"
        NB["NetworkBase<br/>Main Network Controller"]
        
        subgraph "Client Mode"
            SC["ServerConnection<br/>Connection to Server"]
            CCH["Client Command Handlers<br/>Process Server Messages"]
        end
        
        subgraph "Server Mode"
            LS["ListenSocket<br/>Accept New Connections"]
            CCL["Client Connection List<br/>Active Client Connections"]
            SCH["Server Command Handlers<br/>Process Client Messages"]
            ADV["NetworkServerAdvertiser<br/>Server Discovery"]
        end
        
        subgraph "Shared Components"
            AUTH["Authentication System<br/>Cryptographic Keys"]
            SYNC["Synchronization<br/>Game State Consistency"]
            PM["Player Management<br/>Users and Groups"]
            LOG["Logging System<br/>Chat and Server Logs"]
        end
    end
    
    subgraph "External Systems"
        GS["GameState_t<br/>Game Simulation"]
        GA["GameActions<br/>Player Actions"]
        CTX["Context<br/>Application State"]
    end
    
    NB --> SC
    NB --> LS
    NB --> CCL
    NB --> AUTH
    NB --> SYNC
    NB --> PM
    NB --> LOG
    
    SC --> CCH
    LS --> CCL
    CCL --> SCH
    LS --> ADV
    
    SYNC --> GS
    CCH --> GA
    SCH --> GA
    NB --> CTX
```

Sources: [src/openrct2/network/NetworkBase.cpp:115-155]()

## Network Modes and State Management

The `NetworkBase` class operates in three distinct modes managed through the `mode` field:

| Mode | Value | Description |
|------|-------|-------------|
| `NETWORK_MODE_NONE` | 0 | No networking active |
| `NETWORK_MODE_CLIENT` | 1 | Connected to remote server |
| `NETWORK_MODE_SERVER` | 2 | Hosting a server for clients |

```mermaid
stateDiagram-v2
    [*] --> NONE: "Application Start"
    
    NONE --> CLIENT: "BeginClient(host, port)"
    NONE --> SERVER: "BeginServer(port, address)"
    
    state CLIENT {
        [*] --> CONNECTING
        CONNECTING --> CONNECTED: "Socket Connected"
        CONNECTING --> NONE: "Connection Failed"
        CONNECTED --> NONE: "Disconnect/Error"
    }
    
    state SERVER {
        [*] --> CONNECTED: "Server Started"
        CONNECTED --> NONE: "Server Shutdown"
    }
    
    CLIENT --> NONE: "Close()"
    SERVER --> NONE: "Close()"
    NONE --> NONE: "Reconnect()"
```

Sources: [src/openrct2/network/NetworkBase.cpp:118-119](), [src/openrct2/network/NetworkBase.cpp:253-351](), [src/openrct2/network/NetworkBase.cpp:354-418]()

## Command Processing System

The network system uses a command-based protocol where different message types are handled by specific command handlers. Each network mode has its own set of handlers:

```mermaid
graph LR
    subgraph "Client Command Handlers"
        CC1["NetworkCommand::Auth<br/>Client_Handle_AUTH"]
        CC2["NetworkCommand::Map<br/>Client_Handle_MAP"] 
        CC3["NetworkCommand::Chat<br/>Client_Handle_CHAT"]
        CC4["NetworkCommand::GameAction<br/>Client_Handle_GAME_ACTION"]
        CC5["NetworkCommand::Tick<br/>Client_Handle_TICK"]
        CC6["NetworkCommand::PlayerList<br/>Client_Handle_PLAYERLIST"]
    end
    
    subgraph "Server Command Handlers"
        SC1["NetworkCommand::Auth<br/>ServerHandleAuth"]
        SC2["NetworkCommand::Chat<br/>ServerHandleChat"]
        SC3["NetworkCommand::GameAction<br/>ServerHandleGameAction"]
        SC4["NetworkCommand::Ping<br/>ServerHandlePing"]
        SC5["NetworkCommand::MapRequest<br/>ServerHandleMapRequest"]
    end
    
    subgraph "Command Router"
        CCH["client_command_handlers<br/>std::map"]
        SCH["server_command_handlers<br/>std::map"]
    end
    
    CCH --> CC1
    CCH --> CC2
    CCH --> CC3
    CCH --> CC4
    CCH --> CC5
    CCH --> CC6
    
    SCH --> SC1
    SCH --> SC2
    SCH --> SC3
    SCH --> SC4
    SCH --> SC5
```

Sources: [src/openrct2/network/NetworkBase.cpp:123-151]()

## Connection Management

### Client Connection Process

The client connection process involves several phases with status tracking and error handling:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant NB as "NetworkBase"
    participant SC as "ServerConnection"
    participant S as "Server"
    
    C->>NB: BeginClient(host, port)
    NB->>SC: CreateTcpSocket()
    NB->>SC: ConnectAsync(host, port)
    NB->>NB: status = NETWORK_STATUS_CONNECTING
    
    loop Connection Status Check
        NB->>SC: GetStatus()
        alt Resolving
            NB->>C: Show "Resolving" Dialog
        else Connecting  
            NB->>C: Show "Connecting" Dialog
        else Connected
            NB->>NB: status = NETWORK_STATUS_CONNECTED
            NB->>S: Client_Send_TOKEN()
            NB->>C: Show "Authenticating" Dialog
        else Error
            NB->>C: Show Error Dialog
            NB->>NB: Close()
        end
    end
```

Sources: [src/openrct2/network/NetworkBase.cpp:253-276](), [src/openrct2/network/NetworkBase.cpp:550-667]()

### Server Connection Acceptance

The server continuously listens for new connections and manages multiple client connections:

```mermaid
graph TB
    LS["ListenSocket<br/>Listening for Connections"]
    
    subgraph "Connection Acceptance"
        ACC["Accept()<br/>New TCP Socket"]
        AC["AddClient()<br/>Create NetworkConnection"]
    end
    
    subgraph "Client Management"
        CCL["client_connection_list<br/>std::vector<std::unique_ptr<NetworkConnection>>"]
        PC["ProcessConnection()<br/>Handle Client Messages"]
        DC["DecayCooldown()<br/>Rate Limiting"]
    end
    
    LS --> ACC
    ACC --> AC
    AC --> CCL
    CCL --> PC
    CCL --> DC
```

Sources: [src/openrct2/network/NetworkBase.cpp:543-547](), [src/openrct2/network/NetworkBase.cpp:513-537]()

## Authentication System

OpenRCT2 implements a cryptographic authentication system using public-private key pairs to verify player identity and prevent unauthorized access.

### Key Management

```mermaid
graph TB
    subgraph "Key Generation Process"
        KG["NetworkKey::Generate()<br/>Create Key Pair"]
        PV["SavePrivate()<br/>Store Private Key"]
        PU["SavePublic()<br/>Store Public Key"]
    end
    
    subgraph "Key Storage Locations"
        KD["NetworkGetKeysDirectory()<br/>User Keys Directory"]
        PPK["NetworkGetPrivateKeyPath()<br/>PlayerName.privkey"]
        PBK["NetworkGetPublicKeyPath()<br/>PlayerName.hash.pubkey"]
    end
    
    subgraph "Authentication Flow"
        LD["LoadPrivate()<br/>Load Existing Key"]
        HASH["PublicKeyHash()<br/>Generate Hash"]
        UNL["Unload()<br/>Remove from Memory"]
    end
    
    KG --> PV
    KG --> PU
    PV --> PPK
    PU --> PBK
    PPK --> KD
    PBK --> KD
    
    LD --> HASH
    HASH --> UNL
```

Sources: [src/openrct2/network/NetworkBase.cpp:288-349](), [src/openrct2/network/NetworkBase.cpp:111-113]()

## Synchronization and Desync Detection

The network system maintains game state consistency through tick-based synchronization and checksum validation:

### Synchronization Components

| Component | Purpose | Key Data |
|-----------|---------|----------|
| `_serverTickData` | Server tick validation | `std::map<uint32_t, ServerTickData>` |
| `_serverState` | Server status tracking | `tick`, `state`, `desyncTick` |
| `CheckSRAND()` | Random seed validation | Compares client/server random states |
| `GetAllEntitiesChecksum()` | Entity consistency | Hash of all game entities |

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "Server"
    participant GS as "GameState"
    
    S->>S: Store tick data (srand0, spriteHash)
    S->>C: Send TICK command with validation data
    
    C->>GS: Process game tick
    C->>C: CheckSRAND(tick, srand0)
    
    alt Sync Check Passes
        C->>C: Continue normal operation
    else Desync Detected
        C->>C: _serverState.state = Desynced
        C->>C: Show desync dialog
        opt Stay Connected Enabled
            C->>S: Client_Send_RequestGameState()
        else
            C->>C: Close()
        end
    end
```

Sources: [src/openrct2/network/NetworkBase.cpp:804-876](), [src/openrct2/network/NetworkBase.cpp:444-446]()

## Player and Group Management

The system manages users through a hierarchical permission system with groups and individual players:

### Group Management Structure

```mermaid
graph TB
    subgraph "Default Groups"
        AG["Admin Group (ID: 0)<br/>All Permissions"]
        SG["Spectator Group (ID: 1)<br/>Chat Only"]
        UG["User Group (ID: 2)<br/>Most Permissions"]
    end
    
    subgraph "Group Operations"
        GM["NetworkGroup Management<br/>AddGroup(), RemoveGroup()"]
        GP["Group Permissions<br/>ActionsAllowed bitfield"]
        GS["Group Storage<br/>groups.json file"]
    end
    
    subgraph "Player Assignment"
        PA["Player Assignment<br/>GetGroupIDByHash()"]
        UM["UserManager<br/>users.json storage"]
        DG["Default Group<br/>Fallback assignment"]
    end
    
    AG --> GM
    SG --> GM
    UG --> GM
    GM --> GP
    GM --> GS
    
    PA --> UM
    PA --> DG
    GP --> PA
```

Sources: [src/openrct2/network/NetworkBase.cpp:1044-1075](), [src/openrct2/network/NetworkBase.cpp:982-1002](), [src/openrct2/network/NetworkBase.cpp:1077-1121]()

## Logging System

The network system provides comprehensive logging for both chat messages and server events:

### Logging Architecture

```mermaid
graph TB
    subgraph "Log Types"
        CL["Chat Log<br/>_chat_log_fs"]
        SL["Server Log<br/>_server_log_fs"]
    end
    
    subgraph "Log Management"
        BL["BeginLog()<br/>Create timestamped files"]
        AL["AppendLog()<br/>Add timestamped entries"]
        BCL["BeginChatLog()<br/>Initialize chat logging"]
        BSL["BeginServerLog()<br/>Initialize server logging"]
    end
    
    subgraph "Log Storage"
        CD["Chat Directory<br/>DirId::chatLogs"]
        SD["Server Directory<br/>DirId::serverLogs"]
        CLF["Chat Log Filename<br/>_chatLogFilenameFormat"]
        SLF["Server Log Filename<br/>_serverLogFilenameFormat"]
    end
    
    BCL --> CL
    BSL --> SL
    BL --> AL
    
    CL --> CD
    SL --> SD
    CD --> CLF
    SD --> SLF
```

Sources: [src/openrct2/network/NetworkBase.cpp:1166-1178](), [src/openrct2/network/NetworkBase.cpp:1123-1164]()

## Performance and Rate Limiting

The system implements several performance optimizations and rate limiting mechanisms:

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| `kChunkSize` | Limit packet size | 63 KiB maximum per packet |
| `kMaxPacketsPerUpdate` | Prevent flooding | 100 packets per connection per update |
| `DecayCooldown()` | Rate limiting | Per-player cooldown timers |
| `_currentDeltaTime` | Frame-rate independence | Time-based updates |

Sources: [src/openrct2/network/NetworkBase.cpp:61-67](), [src/openrct2/network/NetworkBase.cpp:221-234](), [src/openrct2/network/NetworkBase.cpp:467-496]()

---

# Page: Game Synchronization

# Game Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- debian/changelog
- distribution/linux/openrct2.appdata.xml
- distribution/macos/Info.plist
- distribution/readme.txt
- readme.md
- scripts/setenv
- src/openrct2-android/app/build.gradle
- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Editor.cpp
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/Version.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/network/NetworkBase.cpp
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h

</details>



This page describes how OpenRCT2 ensures that all players in a multiplayer game remain synchronized, a critical component for the multiplayer functionality. For information about the network protocol itself, see [Network Protocol](#5.1).

## Overview

In multiplayer games, OpenRCT2 uses a client-server architecture where the server is the authority on game state. To ensure all players see the same game world, the game employs several synchronization mechanisms that detect and resolve inconsistencies between clients and the server.

The synchronization system handles:
1. Ensuring all clients are on the same game tick
2. Maintaining identical random number generator states
3. Detecting when clients become desynchronized
4. Providing recovery mechanisms when desynchronization occurs

Sources: [src/openrct2/network/NetworkBase.cpp:803-835](), [src/openrct2/GameState.cpp:126-156]()

## Synchronization Architecture

### Game Tick Synchronization

The game operates on a tick-based system where all game logic advances in discrete steps. In multiplayer mode, clients must stay synchronized with the server's tick count.

```mermaid
sequenceDiagram
    participant Server
    participant ClientA
    participant ClientB

    Note over Server,ClientB: Normal gameplay
    Server->>ClientA: Send current tick (NetworkSendTick)
    Server->>ClientB: Send current tick (NetworkSendTick)
    ClientA->>ClientA: Process game actions and advance tick
    ClientB->>ClientB: Process game actions and advance tick
    
    Note over Server,ClientB: Client catching up
    Server->>ClientA: Send current tick (e.g. tick 120)
    ClientA->>ClientA: Notice server is at tick 120, but client at 115
    ClientA->>ClientA: Run multiple updates to catch up (numUpdates = 5)
```

Sources: [src/openrct2/network/NetworkBase.cpp:122-127](), [src/openrct2/network/NetworkBase.cpp:165-167](), [src/openrct2/GameState.cpp:101-127]()

### Game State Components

The game state that must remain synchronized across all clients includes:

| Component | Description |
|-----------|-------------|
| Map and Tiles | The physical layout of the park |
| Entities | Guests, staff, vehicles, etc. |
| Rides | All ride data including statistics |
| Finances | Money, loan, expenses, etc. |
| Research | Progress, unlocked items |
| Park Parameters | Rating, objectives, etc. |
| Random Number Generator | Used for all "random" events |

Sources: [src/openrct2/GameState.h:38-151](), [src/openrct2/park/ParkFile.cpp:156-169]()

## Desynchronization Detection

### Random Number Generator Verification

A key mechanism for detecting desynchronization is verifying that all clients' random number generators (RNG) have the same state as the server's. Since the game uses a deterministic RNG, all clients should produce the same random numbers if their game states are synchronized.

```mermaid
flowchart TD
    A["Server sends tick data with SRAND value"] --> B["Client receives tick data"]
    B --> C{"Client compares local SRAND\nwith server's SRAND"}
    C -->|"Match"| D["Continue normal gameplay"]
    C -->|"Mismatch"| E["Set state to desynchronized"]
    E --> F["Request game state snapshot from server"]
    
    subgraph "CheckSRAND Function"
    C
    D
    E
    end
```

Sources: [src/openrct2/network/NetworkBase.cpp:803-835](), [src/openrct2/network/NetworkBase.cpp:274-280]()

### Entity Checksums

For comprehensive verification, the server can optionally send checksums of all entities (guests, staff, vehicles, etc.). Clients can compare these checksums against their local entity state.

```mermaid
sequenceDiagram
    participant Server
    participant Client
    
    Note over Server,Client: Detailed verification enabled
    Server->>Client: Send tick with SRAND and entity checksums
    Client->>Client: Compare local SRAND with server's
    Client->>Client: Compare entity checksums
    
    alt Checksums match
        Client->>Client: Continue gameplay
    else Checksums don't match
        Client->>Client: Mark as desynchronized
        Client->>Server: Request game state snapshot
        Server->>Client: Send complete game state
        Client->>Client: Reset state to match server
    end
```

Sources: [src/openrct2/network/NetworkBase.cpp:824-832]()

## Recovery from Desynchronization

When desynchronization is detected, the client can request a complete game state snapshot from the server to resynchronize.

```mermaid
flowchart TD
    A["Client detects desynchronization"] --> B["Set game state to 'Desynced'"]
    B --> C["Display desync notification to user"]
    C --> D{"StayConnected setting enabled?"}
    D -->|"Yes"| E["Request state snapshot from server"]
    D -->|"No"| F["Disconnect from server"]
    E --> G["Server sends game state snapshot"]
    G --> H["Client applies snapshot and resumes play"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
```

Sources: [src/openrct2/network/NetworkBase.cpp:842-869](), [src/openrct2/network/NetworkBase.cpp:871-876]()

## Game Action Synchronization

Game actions (building rides, hiring staff, etc.) are synchronized using a command-based system. All game-modifying actions are sent to the server, which then broadcasts them to all clients for execution.

```mermaid
sequenceDiagram
    participant ClientA
    participant Server
    participant ClientB
    
    ClientA->>Server: Send GameAction command
    Server->>Server: Validate action
    
    alt Action Valid
        Server->>ClientA: Broadcast GameAction
        Server->>ClientB: Broadcast GameAction
        ClientA->>ClientA: Execute action
        ClientB->>ClientB: Execute action
    else Action Invalid
        Server->>ClientA: Send error message
    end
```

Since game actions are executed in the same order with the same initial state and RNG, they should produce identical results on all clients.

Sources: [src/openrct2/network/NetworkBase.cpp:126-140](), [src/openrct2/network/NetworkBase.cpp:143-149]()

## State Snapshots

The game can create and store snapshots of the game state for desynchronization recovery. These snapshots capture the entire game state at a specific tick and can be used to restore clients to a consistent state.

```mermaid
flowchart LR
    A["gameStateCreateStateSnapshot()"] --> B["Get GameStateSnapshots from context"]
    B --> C["Create new snapshot"]
    C --> D["Capture current game state"]
    D --> E["Link snapshot to current tick and RNG state"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [src/openrct2/GameState.cpp:228-237](), [src/openrct2/network/NetworkBase.cpp:255-264]()

## Network Game State Settings

The server can configure whether to enable detailed synchronization features:

| Setting | Description |
|---------|-------------|
| `DesyncDebugging` | When enabled, stores game state snapshots for recovery |
| `StayConnected` | When enabled, clients attempt to recover from desync instead of disconnecting |

Sources: [src/openrct2/network/NetworkBase.cpp:412](), [src/openrct2/network/NetworkBase.cpp:860-862]()

## Implementation Details

### Server Tick Data

When the server sends tick data to clients, it includes:

1. The current tick number
2. The SRAND value (random number generator state)
3. Optionally, a checksum of all entities (sprites)

```
struct ServerTickData {
    uint32_t srand0;
    std::string spriteHash;
};
```

This data is stored in `_serverTickData` map, indexed by tick number, allowing clients to verify their state at each tick.

Sources: [src/openrct2/network/NetworkBase.cpp:809-811](), [src/openrct2/network/NetworkBase.cpp:824-832]()

### Network Commands for Synchronization

Several network commands facilitate synchronization:

| Command | Purpose |
|---------|---------|
| `Tick` | Sends the current server tick and RNG state |
| `GameState` | Sends a complete game state snapshot |
| `GameAction` | Broadcasts an action to be executed by all clients |
| `RequestGameState` | Client requests a state snapshot after detecting desync |

Sources: [src/openrct2/network/NetworkBase.cpp:127-141](), [src/openrct2/network/NetworkBase.cpp:150-151]()

## Debugging Desynchronization

When desynchronization is detected, the following occurs:

1. The client's state is marked as desynchronized
2. The desynchronization tick is recorded
3. A notification is shown to the player
4. If StayConnected is enabled, a state snapshot is requested
5. The server can send a complete game state to resynchronize the client

This allows for both automatic recovery and developer debugging of desynchronization issues.

Sources: [src/openrct2/network/NetworkBase.cpp:842-869](), [src/openrct2/network/NetworkBase.cpp:871-876]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distribution/openrct2.d.ts
- src/openrct2-ui/scripting/ScViewport.hpp
- src/openrct2/core/FileWatcher.cpp
- src/openrct2/core/FileWatcher.h
- src/openrct2/libopenrct2.vcxproj
- src/openrct2/scripting/Duktape.hpp
- src/openrct2/scripting/HookEngine.cpp
- src/openrct2/scripting/HookEngine.h
- src/openrct2/scripting/Plugin.cpp
- src/openrct2/scripting/Plugin.h
- src/openrct2/scripting/ScriptEngine.cpp
- src/openrct2/scripting/ScriptEngine.h

</details>



The Plugin System provides a JavaScript-based extensibility framework that allows users to create custom modifications and extensions for OpenRCT2. The system uses the Duktape JavaScript engine to execute user-written scripts that can interact with game state, UI, and network functionality through a comprehensive API.

For information about the scripting API bindings and object interfaces, see [Plugin API Reference](#7.2). For guidance on creating plugins, see [Creating Plugins](#7.3).

## Architecture Overview

The plugin system is built around several core components that work together to provide a secure and flexible scripting environment:

```mermaid
graph TB
    subgraph "Core Components"
        SE["ScriptEngine<br/>Central coordinator"]
        DUK["DukContext<br/>JavaScript engine wrapper"]
        PM["PluginManager<br/>Plugin lifecycle"]
    end
    
    subgraph "Plugin Management"
        PLUGIN["Plugin<br/>Individual script instance"]
        META["PluginMetadata<br/>Plugin information"]
        TYPES["PluginType<br/>Local/Remote/Intransient"]
    end
    
    subgraph "Event System"
        HE["HookEngine<br/>Event subscription manager"]
        HOOKS["Hook<br/>Individual event handlers"]
        HOOKTYPES["HookType<br/>Event categories"]
    end
    
    subgraph "API Bindings"
        CTX["ScContext<br/>Core API"]
        MAP["ScMap<br/>World manipulation"]
        PARK["ScPark<br/>Park management"]
        UI["ScUi<br/>Interface control"]
    end
    
    subgraph "Storage & Persistence"
        SHARED["SharedStorage<br/>Cross-plugin data"]
        PARKSTORE["ParkStorage<br/>Per-park data"]
        CONFIG["Configuration<br/>Settings access"]
    end
    
    subgraph "Development Tools"
        FW["FileWatcher<br/>Hot reloading"]
        CONSOLE["ScConsole<br/>Debug output"]
        PROFILER["ScProfiler<br/>Performance monitoring"]
    end
    
    SE --> DUK
    SE --> PM
    SE --> HE
    PM --> PLUGIN
    PLUGIN --> META
    PLUGIN --> TYPES
    HE --> HOOKS
    HE --> HOOKTYPES
    SE --> CTX
    SE --> MAP
    SE --> PARK
    SE --> UI
    SE --> SHARED
    SE --> PARKSTORE
    SE --> CONFIG
    SE --> FW
    SE --> CONSOLE
    SE --> PROFILER
```

Sources: [src/openrct2/scripting/ScriptEngine.h:139-304](), [src/openrct2/scripting/Plugin.h:55-126](), [src/openrct2/scripting/HookEngine.h:77-101]()

## Plugin Types and Lifecycle

The system supports three distinct plugin types, each with different capabilities and execution contexts:

| Plugin Type | Description | Persistence | Network Behavior |
|-------------|-------------|-------------|-------------------|
| `Local` | Client-side only, no game state modification | Unloaded on park change | Not uploaded to clients |
| `Remote` | Server-side with client synchronization | Unloaded on park change | Uploaded to clients |
| `Intransient` | Persistent across park changes | Remains loaded | Application-wide scope |

### Plugin Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Registered: "RegisterPlugin(path)"
    Registered --> Loaded: "LoadPlugin()"
    Loaded --> Started: "StartPlugin()"
    Started --> Stopping: "StopPlugin()"
    Stopping --> Stopped: "Plugin cleanup"
    Stopped --> Loaded: "Reload"
    Loaded --> Unloaded: "UnloadPlugin()"
    Unloaded --> [*]
    
    Started --> Executing: "Hook events"
    Executing --> Started: "Return from hooks"
```

The `ScriptEngine` manages plugin lifecycle through these key methods:

- `RegisterPlugin()` - Discovers and registers plugin files
- `LoadPlugin()` - Compiles and validates plugin code
- `StartPlugin()` - Executes plugin main function
- `StopPlugin()` - Cleanly shuts down plugin execution

Sources: [src/openrct2/scripting/ScriptEngine.cpp:643-795](), [src/openrct2/scripting/Plugin.cpp:36-135]()

## Script Engine Components

The `ScriptEngine` class serves as the central coordinator for all plugin operations:

```mermaid
graph LR
    subgraph "ScriptEngine Core"
        INIT["Initialise()<br/>Setup API bindings"]
        REFRESH["RefreshPlugins()<br/>Scan for changes"]
        EXEC["ExecutePluginCall()<br/>Safe execution"]
    end
    
    subgraph "Plugin Management"
        LOAD["LoadPlugin()<br/>Compile & validate"]
        START["StartPlugin()<br/>Execute main()"]
        STOP["StopPlugin()<br/>Cleanup hooks"]
    end
    
    subgraph "Event Handling"
        HOOKS["_hookEngine<br/>HookEngine instance"]
        ACTIONS["_customActions<br/>Game actions"]
        INTERVALS["_intervals<br/>Timer callbacks"]
    end
    
    subgraph "Storage Systems"
        SHARED_STOR["_sharedStorage<br/>DukValue"]
        PARK_STOR["_parkStorage<br/>DukValue"]
        CONFIG_STOR["_configuration<br/>Settings"]
    end
    
    INIT --> LOAD
    REFRESH --> LOAD
    LOAD --> START
    START --> EXEC
    EXEC --> HOOKS
    EXEC --> ACTIONS
    EXEC --> INTERVALS
    EXEC --> SHARED_STOR
    EXEC --> PARK_STOR
    EXEC --> CONFIG_STOR
```

Key execution flow:
1. `Initialise()` sets up the Duktape context and API bindings
2. `RefreshPlugins()` scans for new/changed plugin files
3. `LoadPlugin()` compiles JavaScript and extracts metadata
4. `StartPlugin()` executes the plugin's main function
5. `ExecutePluginCall()` provides safe execution with error handling

Sources: [src/openrct2/scripting/ScriptEngine.h:181-304](), [src/openrct2/scripting/ScriptEngine.cpp:400-796]()

## Hook System

The `HookEngine` provides an event subscription system that allows plugins to respond to game events:

### Hook Types

The system defines multiple hook types for different event categories:

```mermaid
graph TD
    subgraph "Game State Hooks"
        ACTION_EXEC["action.execute<br/>Game action execution"]
        ACTION_QUERY["action.query<br/>Game action validation"]
        MAP_CHANGE["map.change<br/>Map modifications"]
        MAP_SAVE["map.save<br/>Park saving"]
    end
    
    subgraph "Timing Hooks"
        INTERVAL_TICK["interval.tick<br/>Game tick updates"]
        INTERVAL_DAY["interval.day<br/>Daily events"]
    end
    
    subgraph "Network Hooks"
        NET_CHAT["network.chat<br/>Chat messages"]
        NET_AUTH["network.authenticate<br/>Player authentication"]
        NET_JOIN["network.join<br/>Player connections"]
        NET_LEAVE["network.leave<br/>Player disconnections"]
    end
    
    subgraph "Entity Hooks"
        GUEST_GEN["guest.generation<br/>Guest spawning"]
        VEHICLE_CRASH["vehicle.crash<br/>Vehicle accidents"]
        RIDE_RATINGS["ride.ratings.calculate<br/>Ride rating computation"]
    end
```

### Hook Registration and Execution

Plugins subscribe to hooks using `context.subscribe()`:

```javascript
// Plugin registration example
context.subscribe("interval.tick", () => {
    // Execute on every game tick
});
```

The `HookEngine` manages hook execution through:
- `Subscribe()` - Registers plugin callbacks for specific hook types
- `Call()` - Executes all registered callbacks for a hook type
- `UnsubscribeAll()` - Removes all hooks for a plugin during shutdown

Sources: [src/openrct2/scripting/HookEngine.h:28-101](), [src/openrct2/scripting/HookEngine.cpp:40-176]()

## Plugin API Surface

The plugin API is exposed through global objects in the JavaScript context:

### Core API Objects

| Global Object | Purpose | Key Methods |
|---------------|---------|-------------|
| `context` | Core functionality | `executeAction()`, `subscribe()`, `getRandom()` |
| `map` | World manipulation | `getTile()`, `getAllEntities()`, `getSize()` |
| `park` | Park management | `cash`, `rating`, `name`, `entranceFee` |
| `network` | Multiplayer | `mode`, `numPlayers`, `getPlayer()` |
| `ui` | Interface control | `openWindow()`, `showError()`, `registerMenuItem()` |
| `console` | Debug output | `log()`, `clear()`, `executeLegacy()` |

### API Registration Process

The `ScriptEngine::Initialise()` method registers all API bindings:

```mermaid
sequenceDiagram
    participant SE as ScriptEngine
    participant DUK as DukContext
    participant API as API Objects
    
    SE->>DUK: Create JavaScript context
    SE->>API: Register type bindings
    Note over API: ScCheats::Register(ctx)<br/>ScMap::Register(ctx)<br/>ScPark::Register(ctx)...
    SE->>DUK: Create global objects
    Note over DUK: dukglue_register_global(ctx, obj, "name")
    SE->>SE: RegisterConstants()
    Note over SE: Setup TrackSlope, TrackBanking constants
```

Sources: [src/openrct2/scripting/ScriptEngine.cpp:400-484](), [distribution/openrct2.d.ts:20-67]()

## Hot Reloading

The plugin system supports automatic reloading of modified plugin files through the `FileWatcher` component:

### File Monitoring Architecture

```mermaid
graph TB
    subgraph "File System Monitoring"
        FW["FileWatcher<br/>Platform-specific watching"]
        WIN["Windows<br/>ReadDirectoryChangesW"]
        LINUX["Linux<br/>inotify"]
        MACOS["macOS<br/>FSEvents"]
    end
    
    subgraph "Change Detection"
        CHANGED["_changedPluginFiles<br/>Modified file queue"]
        MUTEX["_changedPluginFilesMutex<br/>Thread safety"]
        CHECK["DoAutoReloadPluginCheck()<br/>Periodic checking"]
    end
    
    subgraph "Reload Process"
        AUTO["AutoReloadPlugins()<br/>Process changes"]
        STOP["StopPlugin()<br/>Clean shutdown"]
        RELOAD["ReloadPlugin()<br/>Recompile & restart"]
    end
    
    FW --> WIN
    FW --> LINUX
    FW --> MACOS
    WIN --> CHANGED
    LINUX --> CHANGED
    MACOS --> CHANGED
    CHANGED --> MUTEX
    CHECK --> AUTO
    AUTO --> STOP
    STOP --> RELOAD
```

Hot reloading is enabled when:
- `Config::plugin.EnableHotReloading` is true
- Game is not in network mode (`NetworkGetMode() == NETWORK_MODE_NONE`)
- Plugin directory exists and is watchable

The system monitors the plugin directory and subdirectories, automatically recompiling and restarting plugins when `.js` files are modified.

Sources: [src/openrct2/scripting/ScriptEngine.cpp:798-848](), [src/openrct2/core/FileWatcher.h:30-80](), [src/openrct2/core/FileWatcher.cpp:127-266]()

## Storage Systems

The plugin system provides two persistent storage mechanisms:

### Shared Storage
- Cross-plugin data sharing
- Persisted in external JSON file
- Accessible via `context.sharedStorage`
- Shared across all OpenRCT2 instances

### Park Storage  
- Plugin-specific data tied to current park
- Stored within `.park` save files
- Accessible via `context.getParkStorage()`
- Isolated per plugin and per park

Both storage systems use the `Configuration` interface providing:
- `get(key)` / `set(key, value)` - Data access
- `has(key)` - Key existence checking  
- `getAll()` - Retrieve all data

Storage data is automatically serialized to/from JSON and supports JavaScript objects, arrays, primitives, but not functions or complex internal structures.

Sources: [src/openrct2/scripting/ScriptEngine.h:195-225](), [distribution/openrct2.d.ts:184-218]()

---

# Page: Scripting Engine

# Scripting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distribution/openrct2.d.ts
- src/openrct2-ui/scripting/ScViewport.hpp
- src/openrct2/core/FileWatcher.cpp
- src/openrct2/core/FileWatcher.h
- src/openrct2/libopenrct2.vcxproj
- src/openrct2/scripting/Duktape.hpp
- src/openrct2/scripting/HookEngine.cpp
- src/openrct2/scripting/HookEngine.h
- src/openrct2/scripting/Plugin.cpp
- src/openrct2/scripting/Plugin.h
- src/openrct2/scripting/ScriptEngine.cpp
- src/openrct2/scripting/ScriptEngine.h

</details>



The Scripting Engine enables JavaScript-based plugins to extend OpenRCT2's functionality through a controlled API. It manages plugin lifecycle, provides a secure execution environment, and exposes game systems through JavaScript bindings. The engine supports hot reloading for development and handles both local and network-synchronized plugins.

For information about creating and distributing plugins, see [Creating Plugins](#7.3). For the complete API reference available to plugins, see [Plugin API Reference](#7.2).

## Architecture Overview

The Scripting Engine consists of several interconnected components that manage JavaScript execution, plugin lifecycle, and API exposure:

```mermaid
graph TB
    subgraph "Script Engine Core"
        SE["ScriptEngine"]
        DC["DukContext"]
        EI["ScriptExecutionInfo"]
    end
    
    subgraph "Plugin Management"
        PM["Plugin"]
        PMD["PluginMetadata"]
        FW["FileWatcher"]
    end
    
    subgraph "Execution & Events"
        HE["HookEngine"]
        HL["HookList"]
        SI["ScriptInterval"]
    end
    
    subgraph "API Bindings"
        SC["ScContext"]
        SM["ScMap"]
        SP["ScPark"]
        SN["ScNetwork"]
        SUI["ScUi"]
    end
    
    subgraph "JavaScript Engine"
        DUK["Duktape VM"]
        DV["DukValue"]
        DO["DukObject"]
    end
    
    SE --> DC
    SE --> EI
    SE --> HE
    SE --> PM
    SE --> FW
    
    DC --> DUK
    DC --> DV
    
    HE --> HL
    
    PM --> PMD
    
    SE --> SC
    SE --> SM
    SE --> SP
    SE --> SN
    SE --> SUI
    
    SC --> DV
    SM --> DO
    SP --> DV
    SN --> DUK
    SUI --> DO
    
    FW --> SE
    SI --> SE
```

Sources: [src/openrct2/scripting/ScriptEngine.h:139-304](), [src/openrct2/scripting/ScriptEngine.cpp:393-485]()

## JavaScript Engine Integration

The Scripting Engine uses Duktape as its JavaScript VM, wrapped in C++ helper classes for type safety and memory management:

```mermaid
graph TB
    subgraph "JavaScript Runtime"
        DUK["duktape context*"]
        HEAP["JavaScript Heap"]
        STACK["Value Stack"]
    end
    
    subgraph "C++ Wrappers"
        DC["DukContext"]
        DV["DukValue"]
        DO["DukObject"]
        DSF["DukStackFrame"]
    end
    
    subgraph "Type Conversion"
        TD["ToDuk<T>()"]
        FD["FromDuk<T>()"]
        ASD["AsOrDefault<T>()"]
    end
    
    subgraph "Plugin Code"
        JS["JavaScript Source"]
        REG["registerPlugin()"]
        MAIN["main() function"]
    end
    
    DC --> DUK
    DV --> STACK
    DO --> STACK
    DSF --> STACK
    
    TD --> DV
    FD --> DV
    ASD --> DV
    
    JS --> DUK
    REG --> PMD["PluginMetadata"]
    MAIN --> DV
    
    DUK --> HEAP
    DUK --> STACK
```

The `DukContext` class manages the JavaScript VM lifecycle, while `DukValue` and `DukObject` provide safe access to JavaScript values. Type conversion templates handle marshaling between C++ and JavaScript types.

Sources: [src/openrct2/scripting/Duktape.hpp:25-506](), [src/openrct2/scripting/ScriptEngine.cpp:379-391]()

## Plugin Lifecycle Management

Plugins progress through distinct lifecycle phases, with different behavior based on their type (`Local`, `Remote`, or `Intransient`):

```mermaid
stateDiagram-v2
    [*] --> Discovered: File scanner finds .js
    Discovered --> Registered: RegisterPlugin()
    Registered --> Loaded: LoadPlugin()
    Loaded --> Started: StartPlugin()
    Started --> Stopping: StopPlugin()
    Stopping --> Stopped: StopEnd()
    Stopped --> Loaded: ReloadPlugin()
    Loaded --> Unloaded: UnloadPlugin()
    Unloaded --> [*]: UnregisterPlugin()
    
    state "Plugin States" as states {
        Registered: Plugin metadata parsed
        Loaded: JavaScript code compiled
        Started: main() function executed
        Stopping: Cleanup in progress
    }
```

The `ScriptEngine` maintains a collection of `Plugin` objects and manages their state transitions. Hot reloading is supported through the `FileWatcher` system that monitors plugin directory changes.

Sources: [src/openrct2/scripting/Plugin.h:55-127](), [src/openrct2/scripting/ScriptEngine.cpp:664-795]()

## Event System (Hook Engine)

The Hook Engine enables plugins to subscribe to game events through a type-safe callback system:

```mermaid
graph LR
    subgraph "Game Events"
        IT["interval.tick"]
        ID["interval.day"]
        AE["action.execute"]
        AQ["action.query"]
        NC["network.chat"]
        MC["map.change"]
    end
    
    subgraph "Hook Engine"
        HE["HookEngine"]
        HT["HookType enum"]
        HL["HookList[]"]
        H["Hook struct"]
    end
    
    subgraph "Plugin Callbacks"
        CB1["Plugin A callback"]
        CB2["Plugin B callback"]
        CB3["Plugin C callback"]
    end
    
    IT --> HE
    ID --> HE
    AE --> HE
    AQ --> HE
    NC --> HE
    MC --> HE
    
    HE --> HT
    HE --> HL
    HL --> H
    
    H --> CB1
    H --> CB2
    H --> CB3
    
    HT --> |"GetHookType()"| HL
```

Each `HookType` maps to a `HookList` containing registered callbacks. When game events occur, the engine calls all subscribed plugin functions with appropriate arguments.

Sources: [src/openrct2/scripting/HookEngine.h:28-104](), [src/openrct2/scripting/HookEngine.cpp:21-177]()

## Hot Reloading System

The hot reloading system enables real-time plugin development by monitoring file changes and automatically reloading modified plugins:

```mermaid
sequenceDiagram
    participant FW as FileWatcher
    participant FS as File System
    participant SE as ScriptEngine
    participant P as Plugin
    
    FW->>FS: Monitor plugin directory
    FS->>FW: File changed event
    FW->>SE: OnFileChanged(path)
    SE->>SE: Add to _changedPluginFiles
    
    Note over SE: On next tick (1000ms interval)
    SE->>SE: AutoReloadPlugins()
    SE->>P: StopPlugin()
    SE->>P: ReloadPlugin()
    SE->>P: StartPlugin()
    
    Note over P: Plugin reloaded with new code
```

The `FileWatcher` uses platform-specific APIs (Windows `ReadDirectoryChangesW`, Linux `inotify`, macOS `FSEvents`) to detect file modifications. Changes are batched and processed during the next engine tick.

Sources: [src/openrct2/core/FileWatcher.h:30-81](), [src/openrct2/scripting/ScriptEngine.cpp:818-842]()

## API Exposure to Plugins

The engine exposes game functionality through global JavaScript objects, each backed by C++ implementation classes:

| JavaScript Global | C++ Class | Purpose |
|------------------|-----------|---------|
| `context` | `ScContext` | Core API functions, storage, actions |
| `map` | `ScMap` | Map manipulation, tile elements |
| `park` | `ScPark` | Park management, finances |
| `network` | `ScNetwork` | Multiplayer functionality |
| `ui` | Various UI classes | User interface controls |
| `cheats` | `ScCheats` | Cheat activation |
| `console` | `ScConsole` | Debug output |

```mermaid
graph TB
    subgraph "Plugin JavaScript Context"
        GC["Global Context"]
        CTX["context"]
        MAP["map"]
        PARK["park"]
        NET["network"]
        UI["ui"]
    end
    
    subgraph "C++ Implementation"
        SCCTX["ScContext"]
        SCMAP["ScMap"]
        SCPARK["ScPark"]
        SCNET["ScNetwork"]
        SCUI["UI Classes"]
    end
    
    subgraph "Game State"
        GS["GameState_t"]
        TS["TileElement[]"]
        FIN["Finance"]
        NWK["Network"]
        WM["WindowManager"]
    end
    
    CTX --> SCCTX
    MAP --> SCMAP
    PARK --> SCPARK
    NET --> SCNET
    UI --> SCUI
    
    SCCTX --> GS
    SCMAP --> TS
    SCPARK --> FIN
    SCNET --> NWK
    SCUI --> WM
```

Each binding class uses `dukglue` to register methods and properties with the JavaScript engine. The type definitions in `openrct2.d.ts` provide IntelliSense support for plugin developers.

Sources: [distribution/openrct2.d.ts:18-67](), [src/openrct2/scripting/ScriptEngine.cpp:463-474]()

## Execution Security and Context

The engine provides execution isolation through `ScriptExecutionInfo` which tracks the current plugin context and whether game state mutations are allowed:

```mermaid
graph LR
    subgraph "Execution Context"
        EI["ScriptExecutionInfo"]
        PS["PluginScope"]
        CP["_plugin"]
        GM["_isGameStateMutable"]
    end
    
    subgraph "Security Checks"
        TGM["ThrowIfGameStateNotMutable()"]
        IGM["IsGameStateMutable()"]
    end
    
    subgraph "Plugin Types"
        LOCAL["Local Plugin"]
        REMOTE["Remote Plugin"]
        INTRANS["Intransient Plugin"]
    end
    
    PS --> EI
    PS --> CP
    PS --> GM
    
    EI --> TGM
    EI --> IGM
    
    LOCAL --> |"Read-only"| GM
    REMOTE --> |"Can mutate in context"| GM
    INTRANS --> |"Full access"| GM
```

The `PluginScope` RAII class ensures proper context switching when executing plugin code, preventing unauthorized access to game state and maintaining security boundaries between different plugin types.

Sources: [src/openrct2/scripting/ScriptEngine.h:62-105](), [src/openrct2/scripting/ScriptEngine.cpp:649-663]()

---

# Page: Plugin API Reference

# Plugin API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distribution/openrct2.d.ts
- src/openrct2-ui/scripting/ScViewport.hpp
- src/openrct2/core/FileWatcher.cpp
- src/openrct2/core/FileWatcher.h
- src/openrct2/libopenrct2.vcxproj
- src/openrct2/scripting/Duktape.hpp
- src/openrct2/scripting/HookEngine.cpp
- src/openrct2/scripting/HookEngine.h
- src/openrct2/scripting/Plugin.cpp
- src/openrct2/scripting/Plugin.h
- src/openrct2/scripting/ScriptEngine.cpp
- src/openrct2/scripting/ScriptEngine.h

</details>



This document provides a comprehensive reference for the OpenRCT2 Plugin API, detailing all available objects, functions, events, and data types that plugins can access. The API enables JavaScript-based plugins to interact with game state, user interface, and game events.

For information about creating and managing plugins, see [Creating Plugins](#7.3). For details about the underlying scripting engine architecture, see [Scripting Engine](#7.1).

## API Overview

The OpenRCT2 Plugin API provides access to game functionality through a set of global objects and interfaces. Each global object encapsulates a specific domain of game functionality.

```mermaid
graph TB
    subgraph "Core API Objects"
        context["context<br/>Plugin lifecycle & storage"]
        console["console<br/>Logging & output"]
        cheats["cheats<br/>Cheat system access"]
    end
    
    subgraph "Game State APIs"
        map["map<br/>World & tile data"]
        park["park<br/>Park management"]
        date["date<br/>Game calendar"]
        climate["climate<br/>Weather system"]
        scenario["scenario<br/>Scenario data"]
    end
    
    subgraph "Entity & Object APIs"
        objectManager["objectManager<br/>Asset management"]
        profiler["profiler<br/>Performance monitoring"]
    end
    
    subgraph "Multiplayer APIs"
        network["network<br/>Server & client"]
    end
    
    subgraph "UI APIs"
        ui["ui<br/>Windows & interface"]
        titleSequenceManager["titleSequenceManager<br/>Title sequences"]
    end
    
    subgraph "Management APIs"
        pluginManager["pluginManager<br/>Plugin control"]
    end
    
    context --> registerPlugin["registerPlugin()"]
    context --> hooks["Hook System"]
    context --> actions["Game Actions"]
    context --> storage["Storage APIs"]

    style context fill:#f9f,stroke:#333,stroke-width:2px
    style ui fill:#bbf,stroke:#333,stroke-width:2px
    style map fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [distribution/openrct2.d.ts:20-67]()

## Core Plugin Infrastructure

### Plugin Registration and Metadata

All plugins must register themselves using the `registerPlugin()` function with metadata that defines their capabilities and requirements.

```mermaid
graph LR
    subgraph "Plugin Lifecycle"
        register["registerPlugin(metadata)"]
        load["Plugin.Load()"]
        start["Plugin.Start()"]
        stop["Plugin.StopBegin/End()"]
    end
    
    subgraph "Plugin Types"
        local["PluginType.Local<br/>Client-side only"]
        remote["PluginType.Remote<br/>Synced to clients"]
        intransient["PluginType.Intransient<br/>Persistent across parks"]
    end
    
    subgraph "API Versioning"
        minApi["minApiVersion<br/>Minimum required"]
        targetApi["targetApiVersion<br/>Designed for version"]
        currentApi["kPluginApiVersion: 108"]
    end
    
    register --> local
    register --> remote
    register --> intransient
    register --> minApi
    register --> targetApi
```

The `PluginMetadata` interface defines the required plugin information:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Plugin identifier |
| `version` | `string` | Plugin version |
| `authors` | `string \| string[]` | Plugin authors |
| `type` | `PluginType` | Plugin execution type |
| `licence` | `string` | License information |
| `minApiVersion` | `number` | Minimum API version required |
| `targetApiVersion` | `number` | Target API version |
| `main` | `() => void` | Entry point function |

Sources: [distribution/openrct2.d.ts:147-160](), [src/openrct2/scripting/ScriptEngine.h:49]()

### Context API

The `context` object provides core plugin functionality including storage, game actions, and event subscriptions.

```mermaid
graph TB
    subgraph "Context API Structure"
        context["context"]
        context --> config["configuration<br/>Game settings"]
        context --> shared["sharedStorage<br/>Cross-plugin data"]
        context --> park["getParkStorage()<br/>Park-specific data"]
        context --> mode["mode<br/>GameMode state"]
        context --> paused["paused<br/>Pause state"]
        context --> actions["executeAction()<br/>queryAction()"]
        context --> subscribe["subscribe()<br/>Event hooks"]
        context --> intervals["setInterval()<br/>setTimeout()"]
        context --> random["getRandom()<br/>Game RNG"]
        context --> format["formatString()<br/>Localization"]
    end
    
    subgraph "Storage Types"
        jsonStorage["JSON-based<br/>Persistent storage"]
        memStorage["Memory-based<br/>Session storage"]
    end
    
    shared --> jsonStorage
    park --> jsonStorage
    config --> memStorage
```

Key `context` methods:

- `executeAction(action, args, callback)` - Execute game actions
- `queryAction(action, args, callback)` - Preview action results
- `subscribe(hook, callback)` - Subscribe to game events  
- `getParkStorage(pluginName?)` - Access plugin storage
- `registerAction(name, query, execute)` - Register custom actions

Sources: [distribution/openrct2.d.ts:184-552](), [src/openrct2/scripting/ScriptEngine.cpp:463-474]()

## Event System (Hooks)

The plugin system provides an event-driven architecture through hooks that allow plugins to respond to game events.

```mermaid
graph TB
    subgraph "Hook Categories"
        gameHooks["Game Hooks"]
        netHooks["Network Hooks"]
        mapHooks["Map Hooks"]
        intervalHooks["Interval Hooks"]
        actionHooks["Action Hooks"]
    end
    
    subgraph "Game Event Hooks"
        gameHooks --> guestGen["guest.generation"]
        gameHooks --> vehicleCrash["vehicle.crash"]
        gameHooks --> rideRatings["ride.ratings.calculate"]
        gameHooks --> guestCap["park.guest.softcap.calculate"]
    end
    
    subgraph "Network Event Hooks"
        netHooks --> netAuth["network.authenticate"]
        netHooks --> netChat["network.chat"]
        netHooks --> netJoin["network.join"]
        netHooks --> netLeave["network.leave"]
    end
    
    subgraph "Map Event Hooks"
        mapHooks --> mapChange["map.change"]
        mapHooks --> mapChanged["map.changed<br/>(intransient only)"]
        mapHooks --> mapSave["map.save"]
    end
    
    subgraph "Interval Hooks"
        intervalHooks --> tick["interval.tick"]
        intervalHooks --> day["interval.day"]
    end
    
    subgraph "Action Hooks"
        actionHooks --> actionQuery["action.query"]
        actionHooks --> actionExecute["action.execute"]
        actionHooks --> actionLocation["action.location"]
    end
```

Hook subscription returns an `IDisposable` object for cleanup:

```typescript
const subscription = context.subscribe("interval.tick", () => {
    // Handle tick event
});

// Later, dispose to unsubscribe
subscription.dispose();
```

Sources: [distribution/openrct2.d.ts:633-649](), [src/openrct2/scripting/HookEngine.cpp:21-38]()

## Game Action System

The game action system provides a consistent way to modify game state with validation and network synchronization.

```mermaid
graph LR
    subgraph "Action Flow"
        query["queryAction()<br/>Validate & preview"]
        execute["executeAction()<br/>Apply changes"]
        result["GameActionResult<br/>Success/failure"]
    end
    
    subgraph "Action Categories"
        rideActions["Ride Actions<br/>ridecreate, ridesetname"]
        landActions["Land Actions<br/>landraise, landlower"]
        sceneryActions["Scenery Actions<br/>smallsceneryplace"]
        guestActions["Guest Actions<br/>guestsetname"]
        staffActions["Staff Actions<br/>staffhire, stafffire"]
        parkActions["Park Actions<br/>parksetname"]
    end
    
    query --> result
    execute --> result
    
    subgraph "Custom Actions"
        register["registerAction()"]
        custom["Custom game logic"]
        register --> custom
    end
```

Action execution example:
```typescript
context.executeAction("ridecreate", {
    rideType: 0,
    rideObject: 0,
    entranceObject: 0,
    colour1: 0,
    colour2: 0
}, (result) => {
    if (result.error === 0) {
        console.log(`Created ride ${result.rideId}`);
    }
});
```

The API provides over 60 predefined action types covering all game modifications from ride construction to staff management.

Sources: [distribution/openrct2.d.ts:324-497](), [src/openrct2/scripting/ScriptEngine.cpp:251-257]()

## Game State Access APIs

### Map API

The `map` object provides access to the game world's tile-based structure and entities.

```mermaid
graph TB
    subgraph "Map API Structure"
        map["map"]
        map --> size["size<br/>Map dimensions"]
        map --> getTile["getTile(x, y)<br/>Tile access"]
        map --> getAllEntities["getAllEntities(type)<br/>Entity queries"]
        map --> getEntity["getEntity(id)<br/>Single entity"]
        map --> createEntity["createEntity(type, pos)<br/>Entity creation"]
    end
    
    subgraph "Tile Elements"
        tile["Tile"]
        tile --> elements["elements[]<br/>TileElement array"]
        tile --> surface["Surface height/type"]
        tile --> path["Footpath elements"]
        tile --> track["Track elements"]
        tile --> scenery["Scenery elements"]
        tile --> wall["Wall elements"]
        tile --> entrance["Entrance elements"]
    end
    
    subgraph "Entity Types"
        entities["Entity Types"]
        entities --> guest["guest"]
        entities --> staff["staff"]  
        entities --> vehicle["vehicle"]
        entities --> litter["litter"]
        entities --> balloon["balloon"]
    end
```

Key map coordinate systems:
- **Map coordinates**: 32 units per tile (game world coordinates)
- **Tile coordinates**: Integer tile positions
- **Screen coordinates**: Pixel positions in UI

Sources: [distribution/openrct2.d.ts:1574-1755]()

### Park API

The `park` object manages park-wide settings, finances, and operational data.

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `cash` | `number` | Available money |
| `bankLoan` | `number` | Current loan amount |
| `maxBankLoan` | `number` | Maximum loan allowed |
| `entranceFee` | `number` | Park entrance cost |
| `guests` | `Guest[]` | All park guests |
| `totalRideValueForMoney` | `number` | Ride value calculation |
| `getFlag(flag)` | `boolean` | Check park flags |
| `setFlag(flag, value)` | `void` | Set park flags |
| `postMessage(message)` | `void` | Show park message |

Sources: [distribution/openrct2.d.ts:1819-1932]()

## Data Types and Coordinate Systems

### Core Coordinate Types

```mermaid
graph LR
    subgraph "Coordinate Types"
        screen["ScreenCoordsXY<br/>{x, y} pixels"]
        coords2d["CoordsXY<br/>{x, y} map units"]
        coords3d["CoordsXYZ<br/>{x, y, z} map units"]
        coords3dd["CoordsXYZD<br/>{x, y, z, direction}"]
        maprange["MapRange<br/>{leftTop, rightBottom}"]
    end
    
    subgraph "Conversions"
        scale["32 map units = 1 tile"]
        zscale["16 z-units = 1 height level"]
        directions["direction: 0-3 (N,E,S,W)"]
    end
    
    coords2d --> coords3d
    coords3d --> coords3dd
    coords2d --> maprange
```

### Common Interface Patterns

Most API objects follow consistent patterns:

- **Getters/Setters**: Properties with `get()` and `set()` methods
- **Collections**: Arrays with filtering and mapping methods  
- **Disposables**: Objects implementing `IDisposable` for cleanup
- **Callbacks**: Asynchronous operations with callback parameters

Sources: [distribution/openrct2.d.ts:77-133]()

## UI System API

The `ui` object provides access to the game's user interface when not running in headless mode.

```mermaid
graph TB
    subgraph "UI API Structure"
        ui["ui (non-headless only)"]
        ui --> windows["windows[]<br/>Active windows"]
        ui --> mainViewport["mainViewport<br/>Main game view"]
        ui --> openWindow["openWindow(desc)<br/>Create windows"]
        ui --> closeWindows["closeWindows(class, id)<br/>Close windows"]
        ui --> closeAllWindows["closeAllWindows()<br/>Close all"]
        ui --> tool["tool<br/>Current tool state"]
        ui --> imageManager["imageManager<br/>Graphics access"]
    end
    
    subgraph "Window System"
        windowDesc["WindowDesc"]
        windowDesc --> classification["classification<br/>Window type"]
        windowDesc --> widgets["widgets[]<br/>UI elements"]
        windowDesc --> onOpen["onOpen, onClose<br/>Lifecycle events"]
        windowDesc --> onUpdate["onUpdate<br/>Per-frame callback"]
    end
    
    subgraph "Widget Types"
        widgets --> button["button"]
        widgets --> checkbox["checkbox"] 
        widgets --> dropdown["dropdown"]
        widgets --> textbox["textbox"]
        widgets --> label["label"]
        widgets --> listview["listview"]
        widgets --> spinner["spinner"]
        widgets --> viewport["viewport"]
    end
```

Window creation example:
```typescript
ui.openWindow({
    classification: "my-plugin-window",
    title: "My Plugin",
    width: 300,
    height: 200,
    widgets: [
        {
            type: "button",
            text: "Click me",
            onClick: () => console.log("Clicked!")
        }
    ]
});
```

Sources: [distribution/openrct2.d.ts:3927-4124](), [src/openrct2-ui/scripting/ScViewport.hpp:25-309]()

## Object Management API

The `objectManager` provides access to game objects like rides, scenery, and other assets.

```mermaid
graph TB
    subgraph "Object Manager API"
        objMgr["objectManager"]
        objMgr --> getObject["getObject(type, index)<br/>Get loaded object"]
        objMgr --> getAllObjects["getAllObjects(type)<br/>Get all of type"]
        objMgr --> getInstalledObject["getInstalledObject(id)<br/>Get by identifier"]
        objMgr --> install["install(data)<br/>Install new object"]
        objMgr --> uninstall["uninstall(name)<br/>Remove object"]
    end
    
    subgraph "Object Types"
        types["ObjectType"]
        types --> ride["ride"]
        types --> smallScenery["small_scenery"]
        types --> largeScenery["large_scenery"]
        types --> wall["wall"]
        types --> footpath["footpath"]
        types --> vehicle["vehicle"]
        types --> music["music"]
        types --> audio["audio"]
    end
    
    subgraph "Object Properties"
        props["Object Properties"]
        props --> name["name<br/>Object identifier"]
        props --> images["images[]<br/>Sprite data"]
        props --> strings["strings<br/>Localized text"]
        props --> properties["properties<br/>Type-specific data"]
    end
```

Sources: [distribution/openrct2.d.ts:3593-3678]()

This Plugin API Reference provides comprehensive access to OpenRCT2's game systems, enabling plugins to create rich experiences through game state modification, UI customization, and event handling. The API maintains backward compatibility through versioning while providing modern JavaScript/TypeScript interfaces for plugin development.

---

# Page: Creating Plugins

# Creating Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distribution/openrct2.d.ts
- src/openrct2-ui/scripting/ScViewport.hpp
- src/openrct2/core/FileWatcher.cpp
- src/openrct2/core/FileWatcher.h
- src/openrct2/libopenrct2.vcxproj
- src/openrct2/scripting/Duktape.hpp
- src/openrct2/scripting/HookEngine.cpp
- src/openrct2/scripting/HookEngine.h
- src/openrct2/scripting/Plugin.cpp
- src/openrct2/scripting/Plugin.h
- src/openrct2/scripting/ScriptEngine.cpp
- src/openrct2/scripting/ScriptEngine.h

</details>



This document covers the practical aspects of developing, testing, and distributing plugins for OpenRCT2's JavaScript-based plugin system. It explains plugin structure, metadata requirements, the development workflow, and distribution methods.

For information about the underlying scripting engine architecture, see [Scripting Engine](#7.1). For comprehensive API documentation, see [Plugin API Reference](#7.2).

## Plugin Structure and Metadata

### Basic Plugin Structure

OpenRCT2 plugins are JavaScript files that must call `registerPlugin()` with metadata and an entry point function:

```javascript
registerPlugin({
    name: "My Plugin",
    version: "1.0.0",
    authors: ["Your Name"],
    type: "local",
    licence: "MIT",
    targetApiVersion: 108,
    main: main
});

function main() {
    // Plugin code goes here
    console.log("Plugin started!");
}
```

The plugin system wraps each script in a function scope and injects global API objects like `console`, `context`, `map`, `park`, etc.

Sources: [src/openrct2/scripting/Plugin.cpp:49-76](), [distribution/openrct2.d.ts:64-67]()

### Plugin Types

Three plugin types determine when and where plugins execute:

| Type | Description | Lifecycle | Network Behavior |
|------|-------------|-----------|------------------|
| `local` | Client-side only | Loads/unloads with park changes | Not synchronized |
| `remote` | Server-distributed | Loads/unloads with park changes | Uploaded to clients |
| `intransient` | Persistent | Starts at game launch | Independent of park |

```mermaid
graph TD
    GameStart["Game Start"] --> LoadIntransient["Load Intransient Plugins"]
    LoadPark["Load Park"] --> LoadTransient["Load Local/Remote Plugins"]
    UnloadPark["Unload Park"] --> UnloadTransient["Unload Local/Remote Plugins"]
    GameEnd["Game End"] --> UnloadIntransient["Unload Intransient Plugins"]
    
    LoadIntransient --> PluginStart1["Plugin.Start()"]
    LoadTransient --> PluginStart2["Plugin.Start()"]
    UnloadTransient --> PluginStop1["Plugin.Stop()"]
    UnloadIntransient --> PluginStop2["Plugin.Stop()"]
```

Sources: [src/openrct2/scripting/Plugin.h:23-42](), [src/openrct2/scripting/ScriptEngine.cpp:665-678]()

### Metadata Requirements

The `PluginMetadata` structure enforces several required fields:

```mermaid
graph LR
    subgraph "Required Fields"
        Name["name: string"]
        Version["version: string"] 
        Type["type: PluginType"]
        Main["main: function"]
    end
    
    subgraph "Optional Fields"
        Authors["authors: string[]"]
        License["licence: string"]
        MinApi["minApiVersion: number"]
        TargetApi["targetApiVersion: number"]
    end
    
    RegisterPlugin["registerPlugin()"] --> Name
    RegisterPlugin --> Version
    RegisterPlugin --> Type
    RegisterPlugin --> Main
    RegisterPlugin --> Authors
    RegisterPlugin --> License
    RegisterPlugin --> MinApi
    RegisterPlugin --> TargetApi
```

The `targetApiVersion` field is critical for backward compatibility and should match the current API version.

Sources: [src/openrct2/scripting/Plugin.cpp:149-194](), [distribution/openrct2.d.ts:144-160]()

## Plugin Lifecycle

### Loading and Starting Process

The `ScriptEngine` manages plugin lifecycle through distinct phases:

```mermaid
sequenceDiagram
    participant SE as "ScriptEngine"
    participant P as "Plugin"
    participant FS as "FileSystem"
    
    SE->>FS: Scan plugin directory
    FS-->>SE: Return .js files
    SE->>P: new Plugin(path)
    SE->>P: Load()
    P->>P: LoadCodeFromFile()
    P->>P: Execute wrapped script
    P-->>SE: Return metadata
    SE->>P: Start()
    P->>P: Execute main()
    Note over P: Plugin is now active
```

### Plugin Registration Flow

When a plugin calls `registerPlugin()`, the metadata is captured and validated:

```mermaid
graph TD
    ScriptExecution["Script Execution"] --> RegisterCall["registerPlugin() called"]
    RegisterCall --> ValidateMetadata["Validate metadata"]
    ValidateMetadata --> CheckApiVersion["Check API version compatibility"]
    CheckApiVersion --> StoreMetadata["Store metadata in Plugin instance"]
    StoreMetadata --> WrapInFunction["Return from wrapped function"]
    WrapInFunction --> PluginLoaded["Plugin marked as loaded"]
```

Sources: [src/openrct2/scripting/ScriptEngine.cpp:715-738](), [src/openrct2/scripting/Plugin.cpp:36-76]()

## Development Workflow

### Directory Structure

Plugins are loaded from the user's plugin directory, typically:
- Windows: `%USERPROFILE%/Documents/OpenRCT2/plugin/`
- macOS: `~/Documents/OpenRCT2/plugin/`
- Linux: `~/.config/OpenRCT2/plugin/`

The `ScriptEngine` scans for `.js` files and excludes `node_modules` directories.

### Hot Reloading

OpenRCT2 supports hot reloading for development efficiency:

```mermaid
graph LR
    FileWatcher["FileWatcher"] --> DetectChange["File modification detected"]
    DetectChange --> QueueReload["Add to changed files queue"]
    QueueReload --> AutoReload["AutoReloadPlugins()"]
    AutoReload --> StopPlugin["Stop existing plugin"]
    StopPlugin --> ReloadPlugin["Reload plugin from disk"]
    ReloadPlugin --> StartPlugin["Start updated plugin"]
```

Hot reloading is enabled through the configuration system and only works in single-player mode.

Sources: [src/openrct2/scripting/ScriptEngine.cpp:798-829](), [src/openrct2/core/FileWatcher.cpp:127-168]()

### Development Tools

The TypeScript definitions file provides IntelliSense support:

```javascript
/// <reference path="/path/to/openrct2.d.ts" />
```

This enables code completion and type checking in compatible editors.

Sources: [distribution/openrct2.d.ts:12-16]()

## API Access and Hooks

### Global API Objects

The scripting engine exposes global objects to plugin scripts:

```mermaid
graph TD
    subgraph "Core APIs"
        Context["context"]
        Console["console"]
        Date["date"]
    end
    
    subgraph "Game APIs"
        Map["map"]
        Park["park"]
        Network["network"]
        Climate["climate"]
    end
    
    subgraph "UI APIs (non-headless)"
        UI["ui"]
        TitleSequence["titleSequenceManager"]
    end
    
    PluginScript["Plugin Script"] --> Context
    PluginScript --> Console
    PluginScript --> Date
    PluginScript --> Map
    PluginScript --> Park
    PluginScript --> Network
    PluginScript --> Climate
    PluginScript --> UI
    PluginScript --> TitleSequence
```

### Event Hook System

Plugins subscribe to game events through the `HookEngine`:

```mermaid
graph LR
    Plugin["Plugin"] --> Subscribe["context.subscribe()"]
    Subscribe --> HookEngine["HookEngine"]
    HookEngine --> GameEvent["Game Event Occurs"]
    GameEvent --> CallHooks["Call registered hooks"]
    CallHooks --> ExecuteCallback["Execute plugin callbacks"]
```

Common hook types include `interval.tick`, `action.execute`, `map.change`, and `ride.ratings.calculate`.

Sources: [src/openrct2/scripting/ScriptEngine.cpp:463-474](), [src/openrct2/scripting/HookEngine.cpp:21-38]()

## Plugin Storage and State

### Storage Types

OpenRCT2 provides two storage mechanisms for plugins:

| Storage Type | Scope | Persistence | Access Method |
|--------------|-------|-------------|---------------|
| Shared Storage | All plugins | Across game sessions | `context.sharedStorage` |
| Park Storage | Per-plugin | Within park save file | `context.getParkStorage()` |

```mermaid
graph TD
    subgraph "Shared Storage"
        SharedFile["shared-storage.json"]
        SharedData["Global plugin data"]
    end
    
    subgraph "Park Storage"
        ParkFile[".park file"]
        PluginData["Per-plugin park data"]
    end
    
    Plugin1["Plugin A"] --> SharedData
    Plugin2["Plugin B"] --> SharedData
    Plugin1 --> PluginData
    Plugin2 --> PluginData
```

### State Management

Storage operations use a simple get/set interface:

```javascript
// Shared storage (persistent across games)
context.sharedStorage.set("myKey", "myValue");
let value = context.sharedStorage.get("myKey");

// Park storage (saved with park)
let parkStorage = context.getParkStorage();
parkStorage.set("rideCount", 5);
```

Sources: [src/openrct2/scripting/ScriptEngine.cpp:196-218](), [distribution/openrct2.d.ts:196-218]()

## Distribution and Installation

### File Distribution

Plugins are distributed as single JavaScript files. Users install them by:

1. Copying the `.js` file to their plugin directory
2. Restarting OpenRCT2 or using hot reload (development mode)
3. Loading a park (for transient plugins)

### Network Plugin Distribution

Remote plugins are automatically distributed in multiplayer:

```mermaid
sequenceDiagram
    participant S as "Server"
    participant C as "Client"
    participant SE as "ScriptEngine"
    
    C->>S: Connect to server
    S->>S: Collect remote plugins
    S->>C: Send plugin code
    C->>SE: AddNetworkPlugin()
    SE->>SE: Create temporary plugin
    SE->>SE: Start network plugin
    Note over C: Plugin runs on client
```

Network plugins are temporary and removed when leaving the server.

Sources: [src/openrct2/scripting/ScriptEngine.cpp:248-249](), [src/openrct2/scripting/ScriptEngine.h:209-221]()

### Plugin Management

The `PluginManager` provides runtime control:

```javascript
// List all plugins
for (let plugin of pluginManager.getAllPlugins()) {
    console.log(plugin.name + " v" + plugin.version);
}

// Get specific plugin
let myPlugin = pluginManager.getPlugin("My Plugin Name");
```

This enables plugins to interact with and manage other plugins programmatically.

Sources: [distribution/openrct2.d.ts:60-62]()