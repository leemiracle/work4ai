<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 2 Game Architecture · fetched 2026-11-12 -->

# Game Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/supertux/command_line_arguments.cpp
- src/supertux/command_line_arguments.hpp
- src/supertux/game_object_iterator.cpp
- src/supertux/game_object_iterator.hpp
- src/supertux/game_object_manager.cpp
- src/supertux/game_object_manager.hpp
- src/supertux/gameconfig.cpp
- src/supertux/gameconfig.hpp
- src/supertux/level.cpp
- src/supertux/level.hpp
- src/supertux/level_parser.cpp
- src/supertux/level_parser.hpp
- src/supertux/main.cpp
- src/supertux/main.hpp
- src/supertux/menu/editor_level_menu.cpp
- src/supertux/menu/editor_sector_menu.cpp
- src/supertux/menu/editor_sector_menu.hpp
- src/supertux/menu/language_menu.cpp
- src/supertux/menu/options_menu.cpp
- src/supertux/menu/options_menu.hpp
- src/supertux/menu/profile_menu.cpp
- src/supertux/menu/profile_menu.hpp
- src/supertux/screen_manager.cpp
- src/supertux/screen_manager.hpp
- src/supertux/sector.cpp
- src/supertux/sector.hpp
- src/supertux/sector_parser.cpp

</details>



This document provides an overview of SuperTux's high-level architecture, including core components, their relationships, and how they interact during gameplay. For information about specific subsystems like the rendering system or scripting, see the corresponding detailed pages ([Rendering System](#4), [User Interface & Menus](#6)).

SuperTux is built on a modular architecture that separates game logic, rendering, input handling, and resource management. This architecture makes the game extensible and maintainable while providing flexibility for different platforms.

## Core Architecture Overview

SuperTux uses a component-based architecture with clear separation of concerns between different systems.

```mermaid
graph TD
    subgraph "Core Engine"
        VideoSystem["VideoSystem"]
        InputManager["InputManager"]
        SoundManager["SoundManager"]
        ScreenManager["ScreenManager"]
        SquirrelVM["SquirrelVM\n(Scripting)"]
        ResourceManager["ResourceManager\n(Sprites/Tiles)"]
    end

    subgraph "Game Logic"
        GameSession["GameSession"]
        Level["Level"]
        Sector["Sector"]
        PhysicsSystem["CollisionSystem"]
        GameObjectManager["GameObjectManager"]
        Player["Player (Tux)"]
        BadGuy["BadGuy"]
        GameObjects["GameObjects"]
    end

    subgraph "World Structure"
        WorldMap["WorldMap"]
        LevelSet["LevelSet"]
    end

    subgraph "User Interface"
        MenuManager["MenuManager"]
        Menu["Menu"]
        Editor["Level Editor"]
    end

    ScreenManager --> GameSession
    ScreenManager --> WorldMap
    ScreenManager --> Menu
    ScreenManager --> Editor
    
    GameSession --> Level
    Level --> Sector
    Sector --> GameObjectManager
    GameObjectManager --> Player
    GameObjectManager --> BadGuy
    GameObjectManager --> GameObjects
    
    Sector --> PhysicsSystem
    
    InputManager --> ScreenManager
    VideoSystem --> ScreenManager
    SoundManager --> GameSession
    
    SquirrelVM --> Sector
    SquirrelVM --> GameObjects
    
    WorldMap --> LevelSet
```

**Diagram: SuperTux Core Architecture**

Sources: [src/supertux/main.cpp:126-169](). [src/supertux/sector.cpp:63-78](). [src/supertux/game_session.cpp:60-97]()

## Game Initialization and Execution

SuperTux follows a structured initialization process that sets up all necessary subsystems before starting the game loop.

```mermaid
sequenceDiagram
    participant Main
    participant PhysFS
    participant Config
    participant VideoSystem
    participant SoundManager
    participant SquirrelVM
    participant Resources
    participant ScreenManager
    
    Main->>PhysFS: Initialize file system
    Main->>Config: Load configuration
    Main->>VideoSystem: Create and initialize
    Main->>SoundManager: Initialize audio
    Main->>SquirrelVM: Initialize scripting engine
    Main->>Resources: Load tiles, sprites and other resources
    Main->>ScreenManager: Create screen manager
    Main->>ScreenManager: Push initial screen (title/level/editor)
    loop Game Loop
        ScreenManager->>ScreenManager: Process events
        ScreenManager->>ScreenManager: Update game logic
        ScreenManager->>ScreenManager: Draw frame
    end
```

**Diagram: Game Initialization and Execution Flow**

Sources: [src/supertux/main.cpp:498-654](). [src/supertux/screen_manager.cpp:292-474]()

### Command Line Processing

The game starts by processing command line arguments that can specify:
- A level file to directly load
- Starting the editor
- Running in fullscreen or windowed mode
- Other configuration options

Sources: [src/supertux/command_line_arguments.cpp:150-300]()

### Systems Initialization

Several key systems are initialized in the following order:

1.  **PhysFS Subsystem**: Handles file access across platforms. For details, see [Serialization & Utilities](#2.3).
2.  **Config Subsystem**: Loads game settings from `Config` class. For details, see [Screen Management](#2.2).
3.  **SDL Subsystem**: Initializes graphics, input, and audio backend.
4.  **Video System**: Sets up the rendering pipeline. For details, see [Video System & Drawing](#4.1).
5.  **Sound Manager**: Prepares audio playback. For details, see [SoundManager & Sources](#7.1).
6.  **Scripting System**: Initializes the Squirrel VM for in-game scripting. For details, see [Squirrel VM Integration](#8.1).
7.  **Resource Management**: Loads sprites, tiles, and other assets. For details, see [Game Data & Asset Formats](#10.2).

Sources: [src/supertux/main.cpp:128-148](). [src/supertux/main.cpp:178-210]()

### Main Game Loop

The `ScreenManager` runs the main game loop, which:
1. Processes input events from SDL
2. Updates the current screen's game logic
3. Renders the current screen
4. Handles screen transitions

Sources: [src/supertux/main.cpp:643-654](). [src/supertux/screen_manager.cpp:410-474]()

## Screen Management

The game uses a screen stack architecture to manage different game states, such as the title screen, levels, menus, and the world map. For details, see [Screen Management](#2.2).

```mermaid
graph TD
    subgraph "ScreenManager"
        ScreenStack["Screen Stack"]
    end
    
    subgraph "Screen Types"
        TitleScreen["TitleScreen"]
        GameSession["GameSession"]
        WorldMap["WorldMap"]
        Editor["Editor"]
        LevelIntro["LevelIntro"]
    end
    
    subgraph "Transitions"
        Fade["ScreenFade"]
        FadeToBlack["FadeToBlack"]
        ShrinkFade["ShrinkFade"]
    end
    
    ScreenStack --> TitleScreen
    ScreenStack --> GameSession
    ScreenStack --> WorldMap
    ScreenStack --> Editor
    ScreenStack --> LevelIntro
    
    Fade --> FadeToBlack
    Fade --> ShrinkFade
```

**Diagram: Screen Management System**

Sources: [src/supertux/screen_manager.hpp:52-111](). [src/supertux/screen_manager.cpp:133-192]()

The `ScreenManager` maintains a stack of screens and ensures only the top-most screen is active and receives updates and input. It also provides methods for pushing, popping, and transitioning between screens with visual effects.

When a new screen is pushed onto the stack, the current screen is paused but remains in memory, allowing the game to return to it later. This is used for features like the pause menu during gameplay.

## Game Object Management

SuperTux uses a component-based approach for game objects, with a centralized `GameObjectManager` handling object creation, updates, and destruction. For details, see [Core Components](#2.1).

```mermaid
classDiagram
    class GameObject {
        +update(float dt_sec)
        +draw(DrawingContext& context)
        +is_valid() bool
        +get_name() string
        +get_uid() uid
    }
    
    class MovingObject {
        +Vector m_col_movement
        +Rectf m_bbox
        +set_pos(Vector)
        +get_pos() Vector
        +collision() HitResponse
    }
    
    class Player {
        +PlayerStatus m_player_status
        +Direction m_dir
        +PhysicObject m_physic
        +add_bonus(string)
        +set_bonus(BonusType)
    }
    
    class BadGuy {
        +State m_state
        +kill_fall()
        +ignite()
        +freeze()
    }
    
    class GameObjectManager {
        +add<T>(Args&&... args) T&
        +get_objects() list<GameObject*>
        +update(float dt_sec)
        +draw(DrawingContext&)
        +get_object_by_uid() GameObject*
    }
    
    class Sector {
        +activate()
        +deactivate()
        +is_free_of_tiles() bool
        +is_free_of_statics() bool
        +check_static_collisions() bool
    }
    
    GameObject <|-- MovingObject
    MovingObject <|-- Player
    MovingObject <|-- BadGuy
    GameObjectManager "1" *-- "many" GameObject
    Sector -- GameObjectManager
```

**Diagram: Game Object Hierarchy**

Sources: [src/supertux/game_object_manager.hpp:33-228](). [src/object/player.hpp:50-96](). [src/badguy/badguy.hpp:1-100]()

### Object Hierarchy

The object system features a clear hierarchy:

- `GameObject`: Base class for all game entities
- `MovingObject`: Objects that can move and interact physically
  - `Player`: The player character (Tux)
  - `BadGuy`: Base class for all enemies
  - Other specific game entities (coins, platforms, etc.)

Objects are managed by the `GameObjectManager`, which is usually part of a `Sector`. The manager handles:

- Object creation and destruction
- Updating all objects during the game loop
- Drawing objects through the rendering system
- Handling object queries by type, position, etc.

Sources: [src/supertux/game_object_manager.cpp:55-140](). [src/supertux/sector.cpp:376-423]()

## Level and Sector System

Levels in SuperTux are organized using a hierarchical structure of `Level` and `Sector` objects. For details, see [Core Components](#2.1).

```mermaid
graph TD
    Level["Level"] --> SectorA["Sector A"]
    Level --> SectorB["Sector B"]
    Level --> SectorC["Sector C"]
    
    SectorA --> TilemapA["Tilemap"]
    SectorA --> CameraA["Camera"]
    SectorA --> PlayerA["Player"]
    SectorA --> GameObjectsA["GameObjects"]
    SectorA --> BackgroundA["Background"]
    SectorA --> MusicA["MusicObject"]
    SectorA --> PhysicsA["CollisionSystem"]
    
    SectorB --> TilemapB["Tilemap"]
    SectorB --> CameraB["Camera"]
    SectorB --> PlayerB["Player"]
    SectorB --> GameObjectsB["GameObjects"]
    SectorB --> BackgroundB["Background"]
    SectorB --> MusicB["MusicObject"]
    SectorB --> PhysicsB["CollisionSystem"]
```

**Diagram: Level and Sector Structure**

Sources: [src/supertux/level.cpp:36-58](). [src/supertux/sector.cpp:65-112]()

### Level

A `Level` is the top-level container for gameplay areas. It contains:
- One or more `Sector` objects
- Global level properties (name, author, etc.)
- Statistics tracking
- The tileset used throughout the level

Sources: [src/supertux/level.hpp:39-60](). [src/supertux/level.cpp:38-65]()

### Sector

A `Sector` represents a distinct gameplay area within a level. Each sector has:
- Its own `GameObjectManager` for handling objects
- A dedicated collision system
- Independent camera and music settings
- A tilemap defining the level geometry
- Background and ambient light settings

Only one sector is active at a time, and the player can transition between sectors using portals or other mechanisms.

Sources: [src/supertux/sector.cpp:190-333](). [src/supertux/sector.hpp:51-60]()

## Game Session

The `GameSession` manages the gameplay experience within a level, handling level loading, player respawning, and game state. For details, see [Core Components](#2.1).

```mermaid
stateDiagram-v2
    [*] --> Setup
    Setup --> Active
    
    Active --> Paused: ESC key
    Paused --> Active: Resume
    
    Active --> Respawning: Player dies
    Respawning --> Active
    
    Active --> EndSequence: Level completed
    EndSequence --> Finished
    
    Finished --> [*]
    
    Paused --> ExitLevel: Abort
    ExitLevel --> [*]
```

**Diagram: Game Session States**

Sources: [src/supertux/game_session.cpp:284-327](). [src/supertux/game_session.cpp:419-446]()

The `GameSession` is responsible for:
- Loading and initializing the level
- Managing player lives and respawn points
- Handling the pause menu and game state
- Tracking level completion and statistics
- Managing level sequences (intro, outro)
- Transitioning to other screens when needed

When a player dies or completes a level, the `GameSession` handles the appropriate transitions and state changes.

Sources: [src/supertux/game_session.cpp:156-281](). [src/supertux/game_session.cpp:419-445]()

## World Map System

The world map provides a way to navigate between levels and track game progress. For details, see [World & Level Structure](#3.5).

```mermaid
graph TD
    WorldMap["WorldMap"] --> Sectors["WorldMapSectors"]
    WorldMap --> Savegame["Savegame"]
    WorldMap --> TileSet["TileSet"]
    
    Sectors --> LevelTiles["LevelTiles"]
    Sectors --> SpecialTiles["Special Tiles\n(Teleporters, etc.)"]
    Sectors --> Tux["Tux (Player)"]
    Sectors --> PathTiles["PathTiles"]
    
    Savegame --> WorldMapState["WorldMapState"]
    WorldMapState --> UnlockedLevels["Unlocked Levels"]
    WorldMapState --> VisitedAreas["Visited Areas"]
```

**Diagram: World Map System**

Sources: [src/worldmap/worldmap.cpp:49-92](). [src/worldmap/worldmap.cpp:229-273]()

The world map system:
- Represents overworld areas where players select levels
- Manages level unlocking based on player progress
- Handles player movement along defined paths
- Saves and loads world state
- Provides transitions between different worlds or worldmap areas

Each level on the world map is represented by a `LevelTile` object, which contains information about the level's filename, state (completed/perfect), and other properties.

Sources: [src/worldmap/worldmap.cpp:96-132](). [src/worldmap/worldmap.cpp:229-273]()

## Scripting and Extension System

SuperTux uses the Squirrel programming language for scripting, allowing for custom level behavior and game extensions. For details, see [Scripting System](#8).

```mermaid
graph TD
    SquirrelVM["SquirrelVM"] --> ScriptInterfaces["Script Interfaces"]
    SquirrelVM --> Scripts["Level Scripts"]
    
    ScriptInterfaces --> LevelInterface["Level Interface"]
    ScriptInterfaces --> SectorInterface["Sector Interface"]
    ScriptInterfaces --> GameObjectInterface["GameObject Interface"]
    ScriptInterfaces --> PlayerInterface["Player Interface"]
    
    Scripts --> InitScript["Level Init Script"]
    Scripts --> TriggerScripts["Trigger Scripts"]
    Scripts --> SequenceScripts["Sequence Scripts"]
```

**Diagram: Scripting System**

Sources: [src/supertux/sector.cpp:227-290](). [src/object/player.hpp:296-316]()

The scripting system enables:
- Custom level behavior through level scripts
- Trigger-based events and sequences
- Custom enemy behavior
- Interactive level elements
- Cutscenes and special effects

Game objects expose interfaces to the scripting system, allowing scripts to control their behavior, position, and other properties.

Sources: [src/supertux/sector.cpp:882-893](). [src/object/player.hpp:110-176]()

## Add-on System

SuperTux includes an add-on system that allows players to download and install custom content. For details, see [Add-on System](#9).

```mermaid
graph TD
    AddonManager["AddonManager"] --> InstalledAddons["Installed Add-ons"]
    AddonManager --> RepositoryAddons["Repository Add-ons"]
    AddonManager --> Downloader["Downloader"]
    
    InstalledAddons --> Levels["Custom Levels"]
    InstalledAddons --> Worldmaps["Custom Worldmaps"]
    InstalledAddons --> Graphics["Custom Graphics"]
    
    Downloader --> Repository["Online Repository"]
    Repository --> AddonInfo["Add-on Info Files"]
```

**Diagram: Add-on System**

Sources: [src/addon/addon_manager.cpp:145-216](). [src/addon/addon_manager.cpp:219-237]()

The add-on system:
- Manages installation and removal of add-ons
- Handles downloading from the online repository
- Verifies add-on integrity
- Provides a user interface for browsing and managing add-ons
- Supports enabling/disabling add-ons

Add-ons are integrated into the game's virtual filesystem using PhysFS, which allows the game to access add-on content seamlessly.

Sources: [src/addon/addon_manager.cpp:143-216](). [src/supertux/menu/addon_menu.cpp:43-103]()

## Conclusion

SuperTux's architecture provides a flexible and extensible foundation for the game. The separation of concerns between different systems allows for easier maintenance and extensibility.

Key architectural strengths include:
- Clear separation of game logic from rendering and input
- Component-based game object system
- Flexible screen management system
- Scripting support for custom behavior
- Add-on system for user-created content

This modular approach has enabled SuperTux to evolve over time while maintaining compatibility with older content and allowing for new features to be added with minimal disruption to existing systems.

---

