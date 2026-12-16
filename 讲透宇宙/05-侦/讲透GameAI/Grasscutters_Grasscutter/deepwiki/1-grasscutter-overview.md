<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 1 Grasscutter Overview · fetched 2026-11-12 -->

# Grasscutter Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_hn-IN.md
- docs/README_zh-CN.md
- docs/README_zh-TW.md
- src/generated/main/java/emu/grasscutter/net/proto/FriendBriefOuterClass.java
- src/main/java/emu/grasscutter/GameConstants.java
- src/main/java/emu/grasscutter/Grasscutter.java
- src/main/java/emu/grasscutter/data/DataLoader.java
- src/main/java/emu/grasscutter/data/ResourceLoader.java
- src/main/java/emu/grasscutter/game/friends/FriendsList.java
- src/main/java/emu/grasscutter/game/friends/Friendship.java
- src/main/java/emu/grasscutter/game/friends/PlayerProfile.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerAskFriendListReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetPlayerFriendListRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSetPlayerHeadImageRsp.java
- src/main/java/emu/grasscutter/tools/Tools.java
- src/main/java/emu/grasscutter/utils/FileUtils.java
- src/main/java/emu/grasscutter/utils/Utils.java

</details>



Grasscutter is an open-source server emulation project that allows users to run a private game server. It provides a complete server-side implementation, including game mechanics, world management, and player systems. This overview document introduces the core architecture, components, and initialization flow of the Grasscutter project.

For detailed instructions on setting up and running Grasscutter, see [Installation and Setup](#1.1). For an in-depth explanation of the overall architecture, see [System Architecture](#1.2).

## Project Structure

Grasscutter follows a modular architecture with clear separation of concerns between different server components. The codebase is organized around several key systems that work together to provide the complete server functionality.

### High-Level Architecture Overview

```mermaid
graph TD
    subgraph "Core Systems"
        GC["Grasscutter Main"]
        GS["GameServer"]
        DS["DispatchServer"]
        DB["DatabaseManager"]
        PS["PluginManager"]
        CS["CommandMap"]
    end
    
    subgraph "Player Systems"
        PM["Player Management"]
        IM["Inventory System"]
        AS["Avatar System"]
        TM["Team Management"]
        QS["Quest System"]
        MS["Mail System"]
        GC2["Gacha System"]
    end
    
    subgraph "World Systems"
        WM["World Management"]
        SM["Scene Management"]
        EM["Entity Management"]
        ABS["Ability System"]
        HS["Housing System"]
    end
    
    GC -->|"initializes"| GS
    GC -->|"initializes"| DS
    GC -->|"initializes"| DB
    GC -->|"initializes"| PS
    GC -->|"initializes"| CS
    
    GS --- PM
    GS --- WM
    
    PM --- IM
    PM --- AS
    PM --- TM
    PM --- QS
    PM --- MS
    PM --- GC2
    
    WM --- SM
    SM --- EM
    EM --- ABS
    WM --- HS
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:92-188](), [README.md:10-19]()

## Core Components

Grasscutter consists of several core components that form the foundation of the server emulator:

### Grasscutter Main Class

The `Grasscutter` class serves as the main entrypoint of the application. It initializes all server systems and manages the overall lifecycle of the application. This class is responsible for:

- Loading configuration from `config.json` [src/main/java/emu/grasscutter/Grasscutter.java:79]()
- Initializing the database [src/main/java/emu/grasscutter/Grasscutter.java:112]()
- Setting up the command system [src/main/java/emu/grasscutter/Grasscutter.java:104]()
- Creating the appropriate server components based on run mode [src/main/java/emu/grasscutter/Grasscutter.java:119-122]()
- Loading game resources [src/main/java/emu/grasscutter/Grasscutter.java:156-162]()
- Starting the servers [src/main/java/emu/grasscutter/Grasscutter.java:166-178]()
- Enabling plugins [src/main/java/emu/grasscutter/Grasscutter.java:181]()

```mermaid
flowchart LR
    Start([main(String[] args)]) --> Config["loadConfig()"]
    Config --> DB["DatabaseManager.initialize()"]
    DB --> CMD["commandMap = new CommandMap()"]
    CMD --> Mode{"getRunMode()"}
    Mode -->|"HYBRID"| Both["gameServer = new GameServer()<br>httpServer = new HttpServer()"]
    Mode -->|"GAME_ONLY"| Game["gameServer = new GameServer()"]
    Mode -->|"DISPATCH_ONLY"| Dispatch["httpServer = new HttpServer()"]
    Both --> Resources["ResourceLoader.loadAll()"]
    Game --> Resources
    Dispatch --> Resources
    Resources --> StartServers["startDispatch()<br>gameServer.start()"]
    StartServers --> Plugins["pluginManager.enablePlugins()"]
    Plugins --> Console["startConsole()"]
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:92-188]()

### Server Run Modes

Grasscutter supports three operational modes, defined by the `ServerRunMode` enum:

1. **HYBRID** - Runs both the Game Server and Dispatch Server
2. **GAME_ONLY** - Runs only the Game Server
3. **DISPATCH_ONLY** - Runs only the Dispatch Server

This flexibility allows for distributed deployment scenarios or focused testing of specific server components.

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:101]()

### Game Server

The Game Server (`GameServer`) manages the game world, entities, and player interactions. It handles:

- Player connections
- World and scene management
- Entity management (avatars, monsters, gadgets)
- Game mechanics and systems

### Dispatch Server

The Dispatch Server (`HttpServer`) handles client authentication and initial connection requests. It's responsible for:

- Authenticating clients
- Directing clients to the Game Server
- Handling gacha, announcements, and other HTTP-based services

```mermaid
graph TD
    subgraph "Server Components"
        Grasscutter["Grasscutter.java"]
        
        subgraph "Dispatch Server"
            HttpServer["HttpServer"]
            Routers["HTTP Routers"]
        end
        
        subgraph "Game Server"
            GameServer["GameServer"]
            Networking["Network Handling"]
            PacketHandlers["Packet Handlers"]
        end
    end
    
    Client["Game Client"] -->|"HTTP Requests"| HttpServer
    Client -->|"Game Connection"| GameServer
    
    Grasscutter -->|"initializes"| HttpServer
    Grasscutter -->|"initializes"| GameServer
    
    HttpServer -->|"addRouter()"| Routers
    GameServer -->|"processes packets with"| PacketHandlers
    
    Routers -->|"includes"| RegionHandler["RegionHandler"]
    Routers -->|"includes"| AuthenticationHandler["AuthenticationHandler"]
    Routers -->|"includes"| GachaHandler["GachaHandler"]
    Routers -->|"includes"| AnnouncementsHandler["AnnouncementsHandler"]
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:130-142]()

### Database Management

Grasscutter uses MongoDB for data persistence. The `DatabaseManager` handles:

- Account data storage
- Player data storage (avatars, inventory, quests, etc.)
- Game data storage

### Command System

The `CommandMap` provides administrative and debugging functionality through text commands. It supports:

- Console commands (server administration)
- In-game commands (for player and world manipulation)
- Permission handling

### Plugin System

The `PluginManager` allows for extending Grasscutter's functionality through external plugins. Plugins can:

- Add new commands
- Modify game mechanics
- Add new features
- Interact with various server systems

## Resource Management

Grasscutter requires game resources to function. The `ResourceLoader` class is responsible for loading all game data from resource files.

### Resource Loading Process

```mermaid
sequenceDiagram
    participant main as Grasscutter
    participant loader as ResourceLoader
    participant scripts as ScriptLoader
    participant depot as GameDepot
    
    main->>loader: loadAll()
    loader->>scripts: init()
    loader->>loader: loadConfigData()
    loader->>loader: loadAbilityEmbryos()
    loader->>loader: loadTalents()
    loader->>loader: loadOpenConfig()
    loader->>loader: loadAbilityModifiers()
    loader->>loader: loadResources(true)
    loader->>depot: load()
    loader->>loader: loadSpawnData()
    loader->>loader: loadQuests()
    loader->>loader: loadScriptSceneData()
    loader->>loader: loadScenePoints()
    loader->>loader: loadHomeworldDefaultSaveData()
    loader->>loader: loadNpcBornData()
    loader->>loader: loadRoutes()
    loader->>loader: loadBlossomResources()
    loader->>loader: cacheTalentLevelSets()
```

Sources: [src/main/java/emu/grasscutter/data/ResourceLoader.java:82-128](), [src/main/java/emu/grasscutter/Grasscutter.java:156-162]()

The resource loading process loads various types of game data:

- Configuration data (avatars, monsters, gadgets)
- Ability data (skills, effects)
- Scene data (world layouts, spawn points)
- Quest data
- And many other game mechanics data

Resources are loaded from the file system in the following paths:
- `./resources` - Main game resources [src/main/java/emu/grasscutter/utils/FileUtils.java:19]()
- `./data` - Server data files [src/main/java/emu/grasscutter/utils/FileUtils.java:15]()

### Data Management

Grasscutter uses multiple utilities for data handling:

1. **DataLoader** - Manages loading data files from disk with fallback mechanisms [src/main/java/emu/grasscutter/data/DataLoader.java:21-99]()
2. **FileUtils** - Provides file system operations and path resolution [src/main/java/emu/grasscutter/utils/FileUtils.java:13-239]()
3. **ResourceLoader** - Organizes the loading of all game resources [src/main/java/emu/grasscutter/data/ResourceLoader.java:81-128]()

```mermaid
graph TD
    RL["ResourceLoader"]
    DL["DataLoader"]
    FU["FileUtils"]
    JsonUtils["JsonUtils"]
    
    RL -->|"uses"| DL
    RL -->|"uses"| FU
    DL -->|"uses"| FU
    DL -->|"uses"| JsonUtils
    
    FU -->|"resolves"| RESOURCES_PATH["RESOURCES_PATH"]
    FU -->|"resolves"| DATA_USER_PATH["DATA_USER_PATH"]
    FU -->|"resolves"| SCRIPTS_PATH["SCRIPTS_PATH"]
    
    RL -->|"loads"| ConfigData["Configuration Data"]
    RL -->|"loads"| AbilityData["Ability Data"]
    RL -->|"loads"| SceneData["Scene Data"]
    RL -->|"loads"| QuestData["Quest Data"]
    RL -->|"loads"| SpawnData["Spawn Data"]
```

Sources: [src/main/java/emu/grasscutter/data/ResourceLoader.java:81-128](), [src/main/java/emu/grasscutter/data/DataLoader.java:21-99](), [src/main/java/emu/grasscutter/utils/FileUtils.java:13-239]()

## Server Initialization

The server initialization process follows a defined sequence to ensure all components are properly loaded.

### Startup Sequence

1. Load configuration from `config.json` [src/main/java/emu/grasscutter/Grasscutter.java:79]()
2. Initialize database connection [src/main/java/emu/grasscutter/Grasscutter.java:112]()
3. Set up command system [src/main/java/emu/grasscutter/Grasscutter.java:104]()
4. Create server instances based on run mode [src/main/java/emu/grasscutter/Grasscutter.java:119-122]()
5. Load all resources [src/main/java/emu/grasscutter/Grasscutter.java:156-162]()
6. Start servers [src/main/java/emu/grasscutter/Grasscutter.java:166-178]()
7. Enable plugins [src/main/java/emu/grasscutter/Grasscutter.java:181]()
8. Start console for command input [src/main/java/emu/grasscutter/Grasscutter.java:188-200]()

During startup, Grasscutter performs several checks to ensure the required folders and files exist:

- Checks for resources folder [src/main/java/emu/grasscutter/utils/Utils.java:177]()
- Validates required resource data (BinOutput, ExcelBinOutput) [src/main/java/emu/grasscutter/utils/Utils.java:185-187]()
- Creates data folders if they don't exist [src/main/java/emu/grasscutter/utils/Utils.java:192]()

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:92-188](), [src/main/java/emu/grasscutter/utils/Utils.java:169-214]()

## Tools and Utilities

Grasscutter includes several utility tools to help with server management:

### GM Handbook Generation

The `Tools` class provides functionality to generate GM handbooks that document available commands, items, avatars, and other game elements. These handbooks are generated in multiple languages and serve as a reference for server administrators.

Sources: [src/main/java/emu/grasscutter/tools/Tools.java:34-214]()

### Gacha Mapping Generation

The `Tools.generateGachaMappings()` method generates gacha (wish) mapping files that define the relationships between gacha items and their display information. This enables the proper functioning of the wish system.

Sources: [src/main/java/emu/grasscutter/tools/Tools.java:216-348]()

## Internationalization

Grasscutter supports multiple languages through its localization system. The language can be configured at the server level or per player account.

```mermaid
graph TD
    Language["Language System"]
    TextMap["TextMap Files"] -->|"loaded into"| Language
    Language -->|"provides translations to"| CommandSystem["CommandMap"]
    Language -->|"provides translations to"| ConsoleOutput["Console Output"]
    Language -->|"provides translations to"| PlayerResponses["Player Responses"]
    
    LanguageCommand["LanguageCommand"] -->|"can change"| ServerLanguage["Server Default Language"]
    LanguageCommand -->|"can change"| PlayerLanguage["Player Language Preference"]
```

Sources: [src/main/java/emu/grasscutter/command/commands/LanguageCommand.java:17-56](), [src/main/java/emu/grasscutter/Grasscutter.java:229-232]()

## Feature Overview

Grasscutter implements a wide range of game features:

| Feature | Description |
|---------|-------------|
| Authentication | Account creation and login system |
| Combat | Battle mechanics and damage calculation |
| Friends list | Friend management system |
| Teleportation | Movement between map locations |
| Gacha system | Wish/pull system for obtaining items and characters |
| Co-op | Multiplayer functionality (partially implemented) |
| Spawning monsters via console | System for creating game entities in the world |
| Inventory features | Item management and manipulation |

Sources: [README.md:10-19]()

## Summary

Grasscutter is a comprehensive server emulation project with a modular architecture that separates concerns into distinct components. The system is designed to be flexible, with support for different run modes, plugin extensions, and extensive resource management. The codebase follows clear patterns for initialization, resource loading, and system interaction.

The core components - Grasscutter main class, Game Server, Dispatch Server, Database Management, Command System, and Plugin System - work together to provide a complete server implementation. The project also includes utilities for generating documentation, managing resources, and supporting multiple languages.

For developers looking to contribute or extend Grasscutter, the modular design and clear separation of concerns make it approachable, while the plugin system allows for custom functionality without modifying the core codebase.

---

