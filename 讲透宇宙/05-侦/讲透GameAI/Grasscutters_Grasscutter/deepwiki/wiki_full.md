# Page: Grasscutter Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dockerfile
- README.md
- build.gradle
- docs/README_HE.md
- docs/README_NL.md
- docs/README_es-ES.md
- docs/README_fil-PH.md
- docs/README_fr-FR.md
- docs/README_hn-IN.md
- docs/README_id-ID.md
- docs/README_it-IT.md
- docs/README_ja-JP.md
- docs/README_ko-KR.md
- docs/README_pl-PL.md
- docs/README_ru-RU.md
- docs/README_vi-VN.md
- docs/README_zh-CN.md
- docs/README_zh-TW.md
- entrypoint.sh
- src/handbook/data/README.md
- src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java
- start.cmd
- start_config.cmd

</details>



This page provides technical instructions for setting up and running the Grasscutter server. It covers the build system, environment requirements, and the various methods of deployment, including automated tools and manual configuration.

## Environment Requirements

Grasscutter requires a specific environment to function correctly. As of the current development cycle, the server is compatible with game version **REL4.0.1** [README.md:23-25]().

| Requirement | Specification | Role |
|:---|:---|:---|
| **Java** | JDK 17 or higher [README.md:58-58]() | Core runtime and compilation |
| **Database** | MongoDB Community Server [README.md:34-34]() | Persistent data storage via Morphia [build.gradle:108-108]() |
| **Build System** | Gradle 5.6.3+ [build.gradle:10-10]() | Dependency management and JAR packaging |
| **Proxy** | mitmproxy / mitmdump [docs/README_NL.md:34-34]() | Traffic redirection from client to server |

Sources: [README.md:33-35](), [README.md:58-60](), [build.gradle:10-122](), [docs/README_NL.md:26-35]()

## Build System and Compilation

Grasscutter uses Gradle to manage a complex set of dependencies, including Netty for networking [build.gradle:89-92](), Morphia for MongoDB ODR [build.gradle:108-108](), and LuaJ for server-side scripting [build.gradle:119-119]().

### Compilation Workflow

The build process involves generating Java classes from Protobuf definitions before compiling the main source code.

```mermaid
graph TD
    subgraph "Build_Process"
        Git["git clone"] --> Gradlew["gradlew.bat / ./gradlew"]
        Gradlew --> Proto["Protobuf Generation"]
        Proto --> Compile["compileJava"]
        Compile --> Handbook["generateHandbook (Optional)"]
        Handbook --> Jar["jar Task"]
    end

    subgraph "Code_Entities"
        Proto_Files["proto/*.proto"]
        Main_Class["emu.grasscutter.Grasscutter"]
        Output_Jar["grasscutter.jar"]
    end

    Proto_Files -- "Input to" --> Proto
    Main_Class -- "Manifest Main-Class" --> Jar
    Jar -- "Produces" --> Output_Jar
```

Sources: [build.gradle:25-25](), [build.gradle:128-128](), [build.gradle:151-151](), [build.gradle:154-179](), [README.md:64-85]()

### Build Commands
*   **Standard Build**: `.\gradlew jar` (Windows) or `./gradlew jar` (Linux) [README.md:73-85]().
*   **Skip Handbook**: Append `-PskipHandbook=1` if NodeJS is not installed or generation fails [README.md:71-71]().
*   **Handbook Manual Generation**: `./gradlew generateHandbook` [README.md:92-92]().

## Deployment and Execution

### Manual Execution
The server entry point is `emu.grasscutter.Grasscutter` [build.gradle:151-151](). It can be started using:
```bash
java -jar grasscutter.jar
```
Before running, the `resources` directory must be populated with game data (BinOutput, ExcelBinOutput, Scripts, etc.) [docs/README_NL.md:42-42]().

### Automated Startup (start.cmd)
For Windows users, `start.cmd` provides an orchestrated startup sequence for the database, proxy, and server [start.cmd:1-170]().

**Initialization Sequence:**
1.  **Proxy Daemon**: Starts `mitmdump` with the `proxy.py` script [start.cmd:71-87]().
2.  **CA Certificate**: Automatically installs the `mitmproxy-ca-cert.cer` to the root store to allow HTTPS decryption [start.cmd:91-108]().
3.  **Network Settings**: Modifies Windows registry keys `ProxyEnable` and `ProxyServer` to route traffic through `127.0.0.1:8080` [start.cmd:110-112]().
4.  **Database**: Starts `mongod.exe` pointing to `resources\Database` [start.cmd:121-132]().
5.  **Game Server**: Executes the Java JAR [start.cmd:136-136]().

Sources: [start.cmd:71-136](), [docs/README_NL.md:70-70]()

## Proxy Configuration

Grasscutter requires traffic redirection because the game client hardcodes official server URLs.

### mitmdump Implementation
The recommended method uses `mitmdump` with a Python script (`proxy.py`). The proxy must allow specific hosts:
*   `*.yuanshen.com`
*   `*.mihoyo.com`
*   `*.hoyoverse.com`

This is implemented in the startup script via the `--allow-hosts` flag [start.cmd:85-85]().

### Internal Dispatch Communication
When the client connects, it first hits the Dispatch server. If Grasscutter is running in `GAME_ONLY` mode, it uses a `regionCache` to point the client to the local `GameServer` [src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java:28-42]().

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Proxy as "mitmdump (proxy.py)"
    participant Dispatch as "DispatchServer (HTTP/WS)"
    participant Game as "GameServer (KCP)"

    Client->>Proxy: Request (e.g., query_region_list)
    Proxy->>Dispatch: Forwarded Request
    Dispatch-->>Proxy: Response (Server IP/Port)
    Proxy-->>Client: Modified Response
    Client->>Game: KCP Connection (Handshake)
```

Sources: [src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java:21-51](), [start.cmd:85-85](), [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:22-41]()

## Docker Deployment

Grasscutter provides a `Dockerfile` and `entrypoint.sh` for containerized environments. The build process in Docker typically mirrors the GitHub Actions workflow [ .github/workflows/build.yml:19-50]().

**Key Container Components:**
*   **entrypoint.sh**: Handles the transition from container start to JVM execution [ .gitignore:67-67]().
*   **Port Mapping**: Requires mapping for the Dispatch port (default 443 or 80) and the Game port (default 22102 UDP).

Sources: [.github/workflows/build.yml:1-51](), [.gitignore:66-67]()

## Troubleshooting Quick Reference

| Issue | Root Cause | Resolution |
|:---|:---|:---|
| **Error 4206** | Proxy configuration failure | Ensure `mitmdump` is running and `ProxyEnable` is 1 [docs/README_NL.md:106-107](). |
| **Connection Timed Out** | MongoDB not running | Verify `mongod` process is active [docs/README_NL.md:43-43](). |
| **Login Failed** | Dispatch Key Mismatch | Ensure `dispatchKey` in `config.json` matches client expectation [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:53-57](). |
| **Build Fail (Handbook)** | Missing NodeJS | Use `-PskipHandbook=1` [README.md:71-71](). |

Sources: [README.md:105-107](), [docs/README_NL.md:103-108](), [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:49-61]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/Grasscutter.java
- src/main/java/emu/grasscutter/data/DataLoader.java
- src/main/java/emu/grasscutter/data/GameData.java
- src/main/java/emu/grasscutter/data/ResourceLoader.java
- src/main/java/emu/grasscutter/game/entity/gadget/platform/ConfigRoute.java
- src/main/java/emu/grasscutter/game/player/Player.java
- src/main/java/emu/grasscutter/server/event/game/SendPacketEvent.java
- src/main/java/emu/grasscutter/server/event/game/ServerTickEvent.java
- src/main/java/emu/grasscutter/server/event/internal/ServerStartEvent.java
- src/main/java/emu/grasscutter/server/event/internal/ServerStopEvent.java
- src/main/java/emu/grasscutter/server/game/GameServer.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java
- src/main/java/emu/grasscutter/server/scheduler/AsyncServerTask.java
- src/main/java/emu/grasscutter/server/scheduler/ServerTask.java
- src/main/java/emu/grasscutter/server/scheduler/ServerTaskScheduler.java
- src/main/java/emu/grasscutter/tools/Tools.java
- src/main/java/emu/grasscutter/utils/FileUtils.java
- src/main/java/emu/grasscutter/utils/Utils.java

</details>



This page describes the core system architecture of Grasscutter, including the main components, initialization flow, and how the different systems interact with each other. For information about specific subsystems like the Command System or Database System, please see their dedicated pages ([Command System](#2.2) and [Database System](#2.1) respectively).

## Core Components Overview

Grasscutter's architecture is designed to be modular and extensible. At a high level, the system consists of several key components that work together to provide a complete server emulation experience.

```mermaid
flowchart TB
    subgraph "Core Components"
        Grasscutter["Grasscutter (Main Entrypoint)"]
        GameServer["GameServer (KcpServer)"]
        HttpServer["HttpServer (Javalin)"]
        Database["DatabaseManager (Morphia)"]
        Commands["CommandMap"]
        Plugins["PluginManager"]
    end
    
    Grasscutter --> GameServer
    Grasscutter --> HttpServer
    Grasscutter --> Database
    Grasscutter --> Commands
    Grasscutter --> Plugins
    
    subgraph "External Systems"
        Client["Game Client"]
        Resources["Game Resources (JSON/TSJ/TSV)"]
        MongoDB[(MongoDB)]
    end
    
    Client <--> GameServer
    Client <--> HttpServer
    Resources --> Grasscutter
    Database <--> MongoDB
```

The main entry point of the system is the `Grasscutter` class, which initializes and manages all other components. The server can be configured to run in three different modes defined by `ServerRunMode`:

- **HYBRID**: Both Game and Dispatch (HTTP) servers are active.
- **GAME_ONLY**: Only the Game server is active.
- **DISPATCH_ONLY**: Only the Dispatch (HTTP) server is active.

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:34-53](), [src/main/java/emu/grasscutter/Grasscutter.java:101-101](), [src/main/java/emu/grasscutter/Grasscutter.java:119-122](), [src/main/java/emu/grasscutter/server/game/GameServer.java:55-55]()

## Server Initialization Process

The server follows a specific sequence of operations during initialization, managed by `Grasscutter.main()`.

```mermaid
sequenceDiagram
    participant Main as Grasscutter.main()
    participant Config as ConfigContainer
    participant DB as DatabaseManager
    participant Command as CommandMap
    participant Game as GameServer
    participant HTTP as HttpServer
    participant Resource as ResourceLoader
    participant Plugin as PluginManager
    
    Main->>Config: loadConfig()
    Main->>Config: updateConfig()
    Main->>+DB: initialize()
    Main->>+Command: new CommandMap(true)
    
    alt runMode == HYBRID || runMode == GAME_ONLY
        Main->>+Game: new GameServer()
    end
    alt runMode == HYBRID || runMode == DISPATCH_ONLY
        Main->>+HTTP: new HttpServer()
    end
    
    Main->>+Resource: loadAll()
    Note over Resource: Loads ExcelBinOutput & BinOutput
    Resource-->>-Main: Resources loaded
    
    alt runMode == HYBRID
        Main->>HTTP: startDispatch()
        Main->>Game: start()
    else runMode == GAME_ONLY
        Main->>Game: start()
    else runMode == DISPATCH_ONLY
        Main->>HTTP: startDispatch()
    end
    
    Main->>+Plugin: enablePlugins()
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:92-187](), [src/main/java/emu/grasscutter/database/DatabaseManager.java:18-20](), [src/main/java/emu/grasscutter/data/ResourceLoader.java:82-129]()

## Resource Management Pipeline

Grasscutter loads game data from external resources (Excels and BinOutputs) to populate the `GameData` maps. The `ResourceLoader` class manages this pipeline, using `DataLoader` for file access and `FileUtils` for path resolution.

```mermaid
flowchart TB
    subgraph "Resource Pipeline"
        RL["ResourceLoader.loadAll()"]
        DL["DataLoader.loadTableToList()"]
        FU["FileUtils.getExcelPath()"]
        GD["GameData (Static Maps)"]
    end
    
    RL --> DL
    DL --> FU
    DL --> |"JSON/TSJ/TSV"| GD

    subgraph "Data Entities"
        AvatarData["AvatarData"]
        ItemData["ItemData"]
        QuestData["QuestData"]
        SceneData["SceneData"]
    end
    
    GD --> AvatarData
    GD --> ItemData
    GD --> QuestData
    GD --> SceneData
```

The resource loading process includes specific priorities via `ResourceType.LoadPriority`. Key steps in `ResourceLoader.loadAll()` include:
1. `ScriptLoader.init()`: Initializes the Lua engine.
2. `loadAbilityEmbryos()` and `loadAbilityModifiers()`: Loads combat-related definitions.
3. `loadResources(true)`: Loads the bulk of Excel data into `GameData`.
4. `GameDepot.load()`: Processes raw data into specialized depots.

Sources: [src/main/java/emu/grasscutter/data/ResourceLoader.java:82-129](), [src/main/java/emu/grasscutter/data/DataLoader.java:89-99](), [src/main/java/emu/grasscutter/data/GameData.java:57-165](), [src/main/java/emu/grasscutter/utils/FileUtils.java:152-155]()

## Server Run Modes

The `ServerRunMode` determines the active components and resource loading requirements.

| Mode | Active Components | Resource Loading |
| :--- | :--- | :--- |
| `HYBRID` | `GameServer`, `HttpServer` | Full resources loaded |
| `GAME_ONLY` | `GameServer` | Full resources loaded |
| `DISPATCH_ONLY` | `HttpServer` | Minimal (Excel data skipped) |

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:119-122](), [src/main/java/emu/grasscutter/Grasscutter.java:154-163](), [src/main/java/emu/grasscutter/server/game/GameServer.java:103-132]()

## Component Interactions

The following class diagram shows how core entities interact. The `GameServer` manages `Player` sessions, while `HttpServer` handles dispatch and authentication.

```mermaid
classDiagram
    class Grasscutter {
        +ConfigContainer config
        +GameServer gameServer
        +HttpServer httpServer
        +main(String[] args)
    }
    
    class GameServer {
        +Map players
        +InventorySystem inventorySystem
        +QuestSystem questSystem
        +start()
    }
    
    class Player {
        +int id
        +AvatarStorage avatars
        +Inventory inventory
        +QuestManager questManager
        +onLogin()
    }
    
    class GameSession {
        +Player player
        +SessionState state
        +send(BasePacket packet)
    }
    
    class ResourceLoader {
        +loadAll()
    }
    
    Grasscutter --> GameServer : initializes
    Grasscutter --> ResourceLoader : invokes
    GameServer "1" *-- "many" Player : manages
    Player "1" -- "1" GameSession : associated with
    GameServer ..> GameData : reads
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:48-52](), [src/main/java/emu/grasscutter/server/game/GameServer.java:55-87](), [src/main/java/emu/grasscutter/game/player/Player.java:69-150]()

## Startup and Shutdown Flow

Grasscutter uses a shutdown hook to ensure data persistence and clean termination.

### Startup Flow (`Grasscutter.main`)
1. **Startup Check**: `Utils.startupCheck()` verifies the existence of the `resources` folder and critical subdirectories like `ExcelBinOutput`. [src/main/java/emu/grasscutter/utils/Utils.java:169-214]()
2. **Key Loading**: `Crypto.loadKeys()` loads dispatch and packet encryption keys. [src/main/java/emu/grasscutter/Grasscutter.java:93-93]()
3. **Service Start**: Servers are bound to their respective ports (default 22102 for Game, 443 for HTTP).

### Shutdown Flow (`Grasscutter.onShutdown`)
1. **Plugin Disable**: `pluginManager.disablePlugins()` is called first.
2. **Server Stop**: `gameServer.onServerShutdown()` is invoked to disconnect players and save data.
3. **Database Flush**: Final persistence of player and account data to MongoDB.

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:190-213](), [src/main/java/emu/grasscutter/server/game/GameServer.java:441-450]()

## Client-Server Interaction: Login Flow

The transition from the HTTP Dispatch server to the KCP Game server is a critical architectural junction.

```mermaid
sequenceDiagram
    participant Client
    participant HTTP as HttpServer (Dispatch)
    participant Game as GameServer (KCP)
    participant DB as MongoDB
    
    Client->>HTTP: GET /query_cur_region
    HTTP-->>Client: Region Info (includes GameServer IP/Port)
    
    Client->>HTTP: POST /hk4e_global/mdk/tally/tally/login
    HTTP->>DB: Verify Account
    HTTP-->>Client: Login Token
    
    Note over Client, Game: Switch to KCP Protocol
    
    Client->>Game: GetPlayerTokenReq
    Game->>DB: Validate Token
    Game-->>Client: GetPlayerTokenRsp
    
    Client->>Game: PlayerLoginReq
    Game->>DB: Load Player Data
    Game-->>Client: PlayerLoginRsp
```

Sources: [src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java:1-30](), [src/main/java/emu/grasscutter/server/game/GameSession.java:1-100](), [src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java:17-90]()

---

# Page: Server Systems

# Server Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dockerfile
- build.gradle
- entrypoint.sh
- src/handbook/data/README.md
- src/main/java/emu/grasscutter/net/packet/BasePacket.java
- src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java
- src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java
- src/main/java/emu/grasscutter/server/game/GameSession.java
- src/main/java/emu/grasscutter/server/http/HttpServer.java
- src/main/java/emu/grasscutter/server/http/Router.java
- src/main/java/emu/grasscutter/server/http/documentation/GachaMappingRequestHandler.java
- src/main/java/emu/grasscutter/server/http/documentation/RootRequestHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/AnnouncementsHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/GenericHandler.java
- src/main/java/emu/grasscutter/server/http/objects/HttpJsonResponse.java
- src/main/java/emu/grasscutter/server/http/objects/WebStaticVersionResponse.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetPlayerTokenRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java
- src/main/java/emu/grasscutter/utils/Crypto.java
- src/main/java/emu/grasscutter/utils/algorithms/KahnsSort.java
- src/main/java/emu/grasscutter/utils/algorithms/MersenneTwister64.java

</details>



This page documents the core server systems of Grasscutter, including the main server components, their initialization process, communication mechanisms, and configuration options. This encompasses the Dispatch Server, Game Server, HTTP Server, and the way these components interact to serve clients. 

For information about the database system specifically, see [Database System](#2.1). For details on the command system, see [Command System](#2.2). For details on the networking protocols and packet handling, see [Network and HTTP Layer](#2.3).

## Server Architecture Overview

Grasscutter operates with a flexible server architecture that can run in different modes (HYBRID, DISPATCH_ONLY, or GAME_ONLY) [src/main/java/emu/grasscutter/Grasscutter.java:362-366](). The server systems consist of several key components that work together to provide a complete game server experience.

### Server Components Diagram

```mermaid
flowchart TD
    subgraph "Grasscutter Main"
        Grasscutter["Grasscutter (Main Entrypoint)"]
        Config["Configuration"]
    end

    subgraph "Core Servers"
        GameServer["GameServer"]
        DispatchServer["DispatchServer (WS)"]
        HttpServer["HttpServer (Javalin)"]
    end

    subgraph "Server Entities"
        GameSession["GameSession"]
        Player["Player"]
        Account["Account"]
    end

    subgraph "Handlers & Routers"
        PacketHandler["PacketHandler (KCP)"]
        Router["Router (HTTP)"]
        GachaHandler["GachaHandler"]
    end

    Grasscutter --> |"initializes"| GameServer
    Grasscutter --> |"initializes"| HttpServer
    Grasscutter --> |"initializes"| DispatchServer
    Grasscutter --> |"initializes"| Config

    HttpServer --> |"registers"| Router
    Router <|-- GachaHandler

    GameServer --> |"manages"| GameSession
    GameSession --> |"owns"| Player
    GameSession --> |"owns"| Account
    
    GameSession --> |"dispatches to"| PacketHandler
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:101-188](). [src/main/java/emu/grasscutter/server/game/GameSession.java:19-45](). [src/main/java/emu/grasscutter/server/http/HttpServer.java:23-64](). [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:22-41]().

## Server Initialization Flow

The server initialization process follows a specific sequence to ensure all components are properly loaded. Grasscutter uses a Gradle-based build system [build.gradle:21-35]() and is primarily a Java 17 application [build.gradle:57-58]().

### Server Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant Main as Grasscutter.main()
    participant Crypto as Crypto
    participant DB as DatabaseHelper
    participant Game as GameServer
    participant Http as HttpServer
    participant Dispatch as DispatchServer
    
    Main->>+Crypto: loadKeys()
    Main->>+DB: (Database Initialization)
    
    alt RunMode = HYBRID
        Main->>+Game: new GameServer()
        Main->>+Http: new HttpServer()
    else RunMode = DISPATCH_ONLY
        Main->>+Http: new HttpServer()
        Main->>+Dispatch: new DispatchServer()
    end
    
    Main->>+Http: addRouter(GachaHandler.class)
    Main->>+Http: start()
    Main->>+Game: start()
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:101-188](). [src/main/java/emu/grasscutter/utils/Crypto.java:29-60](). [src/main/java/emu/grasscutter/server/http/HttpServer.java:137-151]().

## Core Server Components

### Game Server & Sessions

The Game Server manages the KCP-based communication with the game client. Every connected client is represented by a `GameSession` [src/main/java/emu/grasscutter/server/game/GameSession.java:19]().

- **Packet Handling**: Packets are received via KCP, decrypted using `Crypto.xor` [src/main/java/emu/grasscutter/server/game/GameSession.java:165](), and processed by `GameServerPacketHandler` [src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java:47-82]().
- **State Management**: Sessions transition through states like `WAITING_FOR_TOKEN`, `WAITING_FOR_LOGIN`, and `ACTIVE` [src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java:53-76]().
- **Authentication**: The server validates tokens via `DispatchUtils.authenticate` during the `GetPlayerTokenReq` phase [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:28]().

### Dispatch Server (Internal)

The `DispatchServer` is a WebSocket-based internal communication server [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:22](). It handles:
- **Token Validation**: `validateToken` checks if a client's token matches the database record [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:69-84]().
- **Account Fetching**: `fetchAccount` retrieves account details by ID [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:92-100]().
- **Internal Messaging**: Uses `PacketIds` like `LoginNotify` and `TokenValidateReq` [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:37-40]().

### HTTP Server (Javalin)

The `HttpServer` uses the Javalin framework [build.gradle:122]() to handle various game-related web requests.

- **Routing**: Handlers implement the `Router` interface [src/main/java/emu/grasscutter/server/http/Router.java:7](). Examples include `GachaHandler` [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:20]() and `AnnouncementsHandler`.
- **Region Info**: Handles the initial client request for server addresses via `RegionHandler` [src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java:50]().
- **Gacha System**: Serves gacha records and details via HTML templates [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:27-61]().

## Networking and Security

Grasscutter implements a complex encryption layer to match the game client's requirements.

- **Keys**: Loads various RSA and XOR keys from the `/keys/` directory [src/main/java/emu/grasscutter/utils/Crypto.java:29-60]().
- **Packet Encryption**: Uses a combination of a fixed `DISPATCH_KEY` and dynamic session-based `encryptKey` generated using a `MersenneTwister64` algorithm [src/main/java/emu/grasscutter/utils/Crypto.java:78-96]().
- **XOR Cipher**: The primary encryption for KCP packets is a rolling XOR [src/main/java/emu/grasscutter/utils/Crypto.java:62-70]().

For details, see [Network and HTTP Layer](#2.3).

## Data and Persistence

Grasscutter uses MongoDB as its primary database, mapped via Morphia [build.gradle:108]().

- **DatabaseHelper**: A utility class providing static methods for data access (e.g., `getPlayerByAccount`, `getAccountById`) [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:79]().
- **Models**: Data is stored in `Account` and `Player` objects which are persisted to the database.

For details, see [Database System](#2.1).

## Development and Tools

The project includes several utilities for developers:
- **Docker**: An `entrypoint.sh` and `Dockerfile` are provided for containerized deployment [entrypoint.sh:1]().
- **CI/CD**: GitHub Actions are configured to automatically build the server JAR [build.yml:1-51]().
- **Logging**: Uses SLF4J and Logback for structured logging [build.gradle:79-81]().

Sources: [build.gradle:1-185](). [src/main/java/emu/grasscutter/Grasscutter.java:1-367](). [src/main/java/emu/grasscutter/server/game/GameSession.java:1-160]().

---

# Page: Database System

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/Grasscutter.java
- src/main/java/emu/grasscutter/command/commands/AccountCommand.java
- src/main/java/emu/grasscutter/command/commands/KickCommand.java
- src/main/java/emu/grasscutter/command/commands/KillAllCommand.java
- src/main/java/emu/grasscutter/config/ConfigContainer.java
- src/main/java/emu/grasscutter/config/Configuration.java
- src/main/java/emu/grasscutter/data/DataLoader.java
- src/main/java/emu/grasscutter/data/ResourceLoader.java
- src/main/java/emu/grasscutter/database/DatabaseHelper.java
- src/main/java/emu/grasscutter/database/DatabaseManager.java
- src/main/java/emu/grasscutter/game/Account.java
- src/main/java/emu/grasscutter/tools/Tools.java
- src/main/java/emu/grasscutter/utils/FileUtils.java
- src/main/java/emu/grasscutter/utils/Utils.java

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Grasscutter database system, which manages persistent data storage for accounts, players, avatars, items, and other game-related entities. The database system is built on MongoDB and serves as the foundation for maintaining game state across server restarts.

For information about specific player data structures, see [Player Systems](#4).

## Database Architecture

Grasscutter's database architecture employs a MongoDB-based system with two primary datastores:

1.  **Account Datastore**: Manages user account information, authentication tokens, and permissions.
2.  **Game Datastore**: Handles all game-related data including players, avatars, items, quests, etc.

The database system is designed to support different server run modes (`HYBRID`, `GAME_ONLY`, or `DISPATCH_ONLY`) with appropriate datastore configurations for each mode [src/main/java/emu/grasscutter/database/DatabaseManager.java:23-26]().

### High-Level Database Architecture

```mermaid
graph TD
    subgraph "Server Components"
        Grasscutter["Grasscutter.java"]
        GameServer["GameServer.class"]
        HttpServer["HttpServer.class"]
    end
    
    subgraph "Database System"
        DBManager["DatabaseManager.java"]
        DBHelper["DatabaseHelper.java"]
        EventExecutor["eventExecutor (ThreadPoolExecutor)"]
    end
    
    subgraph "MongoDB"
        AccountDB[("Account Datastore (Morphia)")]
        GameDB[("Game Datastore (Morphia)")]
    end
    
    Grasscutter -->|"initialize()"| DBManager
    GameServer --> DBHelper
    HttpServer --> DBHelper
    
    DBHelper -->|"submit(Runnable)"| EventExecutor
    EventExecutor -->|"save() / find()"| DBManager
    
    DBManager --> AccountDB
    DBManager --> GameDB
```

Sources: [src/main/java/emu/grasscutter/database/DatabaseManager.java:15-114](), [src/main/java/emu/grasscutter/database/DatabaseHelper.java:31-40](), [src/main/java/emu/grasscutter/Grasscutter.java:111-112]()

### Data Model Relationships

```mermaid
classDiagram
    class Account {
        +String id
        +String username
        +String token
        +String sessionKey
        +List~String~ permissions
        +int reservedPlayerId
        +save()
    }
    
    class Player {
        +int uid
        +String accountId
        +String nickname
        +save()
    }
    
    class Avatar {
        +int id
        +int ownerId
        +int avatarId
    }
    
    class GameItem {
        +int id
        +int ownerId
        +int itemId
    }
    
    class Mail {
        +int id
        +int ownerUid
    }
    
    class GameMainQuest {
        +int id
        +int ownerUid
    }
    
    Account "1" --> "1" Player : "reservedPlayerId"
    Player "1" --> "*" Avatar : "ownerId"
    Player "1" --> "*" GameItem : "ownerId"
    Player "1" --> "*" Mail : "ownerUid"
    Player "1" --> "*" GameMainQuest : "ownerUid"
```

Sources: [src/main/java/emu/grasscutter/game/Account.java:12-34](), [src/main/java/emu/grasscutter/database/DatabaseHelper.java:19-21](), [src/main/java/emu/grasscutter/database/DatabaseHelper.java:183-188]()

## Database Manager

The `DatabaseManager` class is the central component that initializes and manages the database connections. It provides access to the game and account datastores and handles ID generation for new entities.

### Initialization Process

During server startup in `Grasscutter.main`, the `DatabaseManager.initialize()` method is called [src/main/java/emu/grasscutter/Grasscutter.java:112]():

1.  **Client Creation**: Creates `MongoClient` instances using `connectionUri` from configuration [src/main/java/emu/grasscutter/database/DatabaseManager.java:34]().
2.  **Mapping**: Scans the classpath using `Reflections` for classes annotated with `@Entity` and maps them to Morphia [src/main/java/emu/grasscutter/database/DatabaseManager.java:45-54]().
3.  **Index Management**: Calls `ensureIndexes()` to validate or rebuild database indexes [src/main/java/emu/grasscutter/database/DatabaseManager.java:76-92]().
4.  **Multi-Store Logic**: If not in `HYBRID` mode, it initializes a separate `dispatchDatastore` for accounts [src/main/java/emu/grasscutter/database/DatabaseManager.java:59-68]().

Sources: [src/main/java/emu/grasscutter/database/DatabaseManager.java:32-69](), [src/main/java/emu/grasscutter/Grasscutter.java:111-112]()

### ID Generation

The `DatabaseManager` uses a `DatabaseCounter` collection to maintain sequential IDs for various game entities. The `getNextId(Class<?> c)` method is `synchronized` to prevent collisions [src/main/java/emu/grasscutter/database/DatabaseManager.java:94-113]().

## Database Helper

The `DatabaseHelper` class provides a comprehensive set of helper methods for interacting with the database. It serves as an abstraction layer over direct Morphia datastore operations and implements asynchronous persistence.

### Asynchronous Database Operations

To prevent blocking the main server thread, database operations are offloaded to `eventExecutor`, a `ThreadPoolExecutor` with 6 core threads [src/main/java/emu/grasscutter/database/DatabaseHelper.java:32-40]().

*   `saveAccountAsync(Object object)`: Submits a save task to the account datastore [src/main/java/emu/grasscutter/database/DatabaseHelper.java:47-49]().
*   `saveGameAsync(Object object)`: Submits a save task to the game datastore [src/main/java/emu/grasscutter/database/DatabaseHelper.java:56-58]().
*   `fetchAsync(Returnable<T> task)`: Returns a `CompletableFuture` for non-blocking data retrieval [src/main/java/emu/grasscutter/database/DatabaseHelper.java:75-89]().

Sources: [src/main/java/emu/grasscutter/database/DatabaseHelper.java:30-89]()

### Common Operations Table

| Category | Method | Description |
| :--- | :--- | :--- |
| **Account** | `getAccountByName(String)` | Queries account by username using `Filters.eq` [src/main/java/emu/grasscutter/database/DatabaseHelper.java:153-158](). |
| **Account** | `createAccountWithUid(String, int)` | Validates UID availability and persists a new `Account` [src/main/java/emu/grasscutter/database/DatabaseHelper.java:95-130](). |
| **Player** | `getPlayerByUid(int)` | Retrieves player data from the game datastore. |
| **System** | `deleteAccount(Account)` | Cascades deletion to all associated entities (Items, Avatars, Quests, etc.) [src/main/java/emu/grasscutter/database/DatabaseHelper.java:206-263](). |

Sources: [src/main/java/emu/grasscutter/database/DatabaseHelper.java:90-263]()

## Database Configuration

Configuration is managed via `config.json`, which is mapped to the `ConfigContainer` class.

### Configuration Structure

The `Database` static inner class in `ConfigContainer` defines the structure for MongoDB connection settings:

```java
public static class DataStore {
    public String connectionUri = "mongodb://localhost:27017";
    public String collection = "grasscutter";
}
```

Sources: [src/main/java/emu/grasscutter/config/ConfigContainer.java:92-100]()

## Account System

The `Account` class (annotated with `@Entity("accounts")`) represents the user's credentials and server-wide settings [src/main/java/emu/grasscutter/game/Account.java:12-13]().

### Permissions and Security

*   **Wildcard Matching**: Permissions support hierarchical matching (e.g., `player.*`) via `permissionMatchesWildcard` [src/main/java/emu/grasscutter/game/Account.java:41-65]().
*   **Password Hashing**: When `EXPERIMENTAL_RealPassword` is enabled in `Configuration`, passwords are hashed using `BCrypt` with a cost factor of 12 [src/main/java/emu/grasscutter/command/commands/AccountCommand.java:85]().
*   **Session Management**: `generateSessionKey()` creates a 32-byte hex string for dispatch authentication [src/main/java/emu/grasscutter/game/Account.java:124-128]().

Sources: [src/main/java/emu/grasscutter/game/Account.java:41-128](), [src/main/java/emu/grasscutter/command/commands/AccountCommand.java:84-86]()

## Data Persistence Flow

### Async Save Pattern

```mermaid
sequenceDiagram
    participant P as Player.class
    participant DH as DatabaseHelper
    participant EE as eventExecutor
    participant DM as DatabaseManager
    participant DB as MongoDB
    
    P->>DH: save()
    DH->>EE: submit(() -> datastore.save(object))
    Note right of EE: Task queued in LinkedBlockingDeque
    EE->>DM: getGameDatastore()
    DM->>DB: Morphia.save(object)
```

Sources: [src/main/java/emu/grasscutter/database/DatabaseHelper.java:47-58](), [src/main/java/emu/grasscutter/database/DatabaseManager.java:19-21]()

### Account Deletion Flow

When `AccountCommand` triggers a deletion, `DatabaseHelper.deleteAccount` performs a multi-collection cleanup:

1.  Retrieves the `Player` associated with the `Account` [src/main/java/emu/grasscutter/database/DatabaseHelper.java:211]().
2.  Deletes dependent collections: `Achievements`, `PlayerActivityData`, `GameHome`, `Mail`, `Avatar`, `GachaRecord`, `GameItem`, `GameMainQuest`, `BattlePassManager`, and `Friendship` [src/main/java/emu/grasscutter/database/DatabaseHelper.java:215-255]().
3.  Finally removes the `Player` and `Account` records [src/main/java/emu/grasscutter/database/DatabaseHelper.java:258-262]().

Sources: [src/main/java/emu/grasscutter/database/DatabaseHelper.java:206-263](), [src/main/java/emu/grasscutter/command/commands/AccountCommand.java:107-108]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/command/Command.java
- src/main/java/emu/grasscutter/command/CommandHandler.java
- src/main/java/emu/grasscutter/command/CommandHelpers.java
- src/main/java/emu/grasscutter/command/CommandMap.java
- src/main/java/emu/grasscutter/command/commands/ClearCommand.java
- src/main/java/emu/grasscutter/command/commands/CoopCommand.java
- src/main/java/emu/grasscutter/command/commands/GiveCommand.java
- src/main/java/emu/grasscutter/command/commands/HelpCommand.java
- src/main/java/emu/grasscutter/command/commands/KillCharacterCommand.java
- src/main/java/emu/grasscutter/command/commands/ListCommand.java
- src/main/java/emu/grasscutter/command/commands/PermissionCommand.java
- src/main/java/emu/grasscutter/command/commands/PositionCommand.java
- src/main/java/emu/grasscutter/command/commands/ResetConstCommand.java
- src/main/java/emu/grasscutter/command/commands/ResetShopLimitCommand.java
- src/main/java/emu/grasscutter/command/commands/SendMessageCommand.java
- src/main/java/emu/grasscutter/command/commands/SetFetterLevelCommand.java
- src/main/java/emu/grasscutter/command/commands/SetPropCommand.java
- src/main/java/emu/grasscutter/command/commands/SetStatsCommand.java
- src/main/java/emu/grasscutter/command/commands/SpawnCommand.java
- src/main/java/emu/grasscutter/command/commands/TalentCommand.java
- src/main/java/emu/grasscutter/command/commands/TeleportAllCommand.java
- src/main/java/emu/grasscutter/command/commands/TeleportCommand.java
- src/main/java/emu/grasscutter/command/commands/WeatherCommand.java
- src/main/java/emu/grasscutter/game/HandbookActions.java
- src/main/java/emu/grasscutter/game/managers/blossom/BlossomActivity.java
- src/main/java/emu/grasscutter/game/props/PlayerProperty.java
- src/main/java/emu/grasscutter/server/event/game/ExecuteCommandEvent.java
- src/main/java/emu/grasscutter/server/event/game/ReceiveCommandFeedbackEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerQuestCreateEntityReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerPropReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerEnterSceneInfoNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSceneAreaWeatherNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSetPlayerPropRsp.java

</details>



The Command System is the framework for registering, parsing, executing, and managing commands in Grasscutter. This system handles commands issued by players in-game and administrators via the server console, providing permission checking, target resolution, and standardized command handling.

For information about specific command implementations and usage, see [Dungeon and Challenge System](#5.2).

## System Architecture

The Command System is built around several key components that work together to provide a flexible and extensible command framework.

### Command Architecture Overview

```mermaid
classDiagram
    class CommandMap {
        -Map~String, CommandHandler~ commands
        -Map~String, CommandHandler~ aliases
        -Map~String, Command~ annotations
        -Object2IntMap~String~ targetPlayerIds
        +registerCommand(label, handler)
        +unregisterCommand(label)
        +invoke(player, targetPlayer, rawMessage)
        +getHandler(label)
        -scan()
    }
    
    class CommandHandler {
        <<interface>>
        +execute(Player sender, Player targetPlayer, List~String~ args)
        +sendMessage(Player, String)
        +sendTranslatedMessage(Player, String, Object...)
        +sendUsageMessage(Player)
    }
    
    class Command {
        <<annotation>>
        +String label()
        +String[] aliases()
        +String[] usage()
        +String permission()
        +String permissionTargeted()
        +TargetRequirement targetRequirement()
        +boolean threading()
    }
    
    CommandHandler <|-- GiveCommand
    CommandHandler <|-- SpawnCommand
    CommandHandler <|-- TeleportCommand
    CommandHandler <|-- WeatherCommand
    CommandHandler <|-- HelpCommand
    
    CommandMap "1" *-- "*" CommandHandler : registers
    Command --> CommandHandler : annotates
```

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java](), [src/main/java/emu/grasscutter/command/CommandHandler.java](), [src/main/java/emu/grasscutter/command/Command.java]()

The key components are:

1.  **CommandMap**: The central registry that manages commands, their aliases, and executes them [src/main/java/emu/grasscutter/command/CommandMap.java]()
2.  **CommandHandler**: Interface implemented by all command classes to define their behavior [src/main/java/emu/grasscutter/command/CommandHandler.java]()
3.  **Command**: Annotation used on command classes to provide metadata [src/main/java/emu/grasscutter/command/Command.java]()
4.  **Command Implementations**: Concrete classes for specific commands (e.g., `GiveCommand`, `SpawnCommand`, `TeleportCommand`)

## Command Registration Process

Grasscutter automatically detects and registers commands at startup using reflection. This process allows for easy addition of new commands without modifying any central registration code.

```mermaid
sequenceDiagram
    participant Grasscutter
    participant CommandMap
    participant Reflections
    participant CommandHandler
    
    Grasscutter->>CommandMap: new CommandMap(true)
    CommandMap->>CommandMap: scan()
    CommandMap->>Reflections: getTypesAnnotatedWith(Command.class)
    Reflections-->>CommandMap: Set<Class<?>> classes
    
    loop for each class
        CommandMap->>CommandMap: Get Command annotation
        CommandMap->>CommandHandler: Create instance
        CommandMap->>CommandMap: registerCommand(label, handler)
        CommandMap->>CommandMap: Register aliases
    end
```

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java:26-27](), [src/main/java/emu/grasscutter/command/CommandMap.java:339-361]()

The `CommandMap` constructor, when `scan` is true, calls its `scan()` method [src/main/java/emu/grasscutter/command/CommandMap.java:26-27](). The `scan()` method uses `org.reflections.Reflections` to find all classes annotated with `@Command` within the `emu.grasscutter.command.commands` package [src/main/java/emu/grasscutter/command/CommandMap.java:340-342](). For each found class, it instantiates the `CommandHandler` and registers it using `registerCommand()` [src/main/java/emu/grasscutter/command/CommandMap.java:343-359]().

## Command Execution Flow

When a player or the console issues a command, the system processes it through a well-defined sequence of operations:

```mermaid
sequenceDiagram
    participant Player
    participant CommandMap
    participant EventSystem
    participant PermissionHandler
    participant CommandHandler
    
    Player->>CommandMap: invoke(player, targetPlayer, rawMessage)
    CommandMap->>EventSystem: call ExecuteCommandEvent
    
    alt Event is cancelled
        EventSystem-->>CommandMap: return
        CommandMap-->>Player: command not executed
    end
    
    CommandMap->>CommandMap: Parse command label and arguments
    CommandMap->>CommandMap: getHandler(label)
    
    alt Handler not found
        CommandMap-->>Player: Send "unknown command" message
    end
    
    CommandMap->>CommandMap: Resolve target player
    CommandMap->>PermissionHandler: checkPermission(player, targetPlayer, permission, permissionTargeted)
    
    alt Permission denied
        PermissionHandler-->>CommandMap: return false
    end
    
    CommandMap->>CommandMap: Check target requirements
    
    alt Requirements not met
        CommandMap-->>Player: Send usage message
    end
    
    alt Threading enabled
        CommandMap->>CommandHandler: execute in new thread
    else Threading disabled
        CommandMap->>CommandHandler: execute directly
    end
    
    CommandHandler-->>Player: Send result message
```

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java:219-337](), [src/main/java/emu/grasscutter/server/event/game/ExecuteCommandEvent.java]()

The `CommandMap.invoke()` method [src/main/java/emu/grasscutter/command/CommandMap.java:219]() is the entry point for command execution. It first triggers an `ExecuteCommandEvent` [src/main/java/emu/grasscutter/command/CommandMap.java:221](). If the event is not cancelled, it parses the command label and arguments [src/main/java/emu/grasscutter/command/CommandMap.java:227](), retrieves the appropriate `CommandHandler` [src/main/java/emu/grasscutter/command/CommandMap.java:230](), resolves the target player [src/main/java/emu/grasscutter/command/CommandMap.java:240](), and performs permission checks [src/main/java/emu/grasscutter/command/CommandMap.java:293](). Finally, it executes the command, potentially in a new thread if specified by the `@Command` annotation [src/main/java/emu/grasscutter/command/CommandMap.java:319-329]().

## Target Player Resolution

One of the powerful features of the Command System is its ability to determine which player a command should affect. This target resolution follows a specific priority:

```mermaid
flowchart TD
    Start([Start Resolution]) --> CheckArgsForUID{"Check args for @UID parameter"}
    
    CheckArgsForUID -->|"Found @UID"| RemoveArg["Remove @UID argument"]
    RemoveArg --> GetPlayerByUID["Get player by UID"]
    GetPlayerByUID --> ReturnTargetPlayer([Return target player])
    
    CheckArgsForUID -->|Not found| CheckInvokedTarget{"Command invoked\nwith target?"}
    
    CheckInvokedTarget -->|Yes| ReturnInvokedTarget["Use provided target"]
    ReturnInvokedTarget --> ReturnTargetPlayer
    
    CheckInvokedTarget -->|No| CheckDefaultTarget{"Player has\ndefault target?"}
    
    CheckDefaultTarget -->|Yes| GetDefaultTarget["Get player by stored UID"]
    GetDefaultTarget --> ReturnTargetPlayer
    
    CheckDefaultTarget -->|No| ReturnSender["Use sender as target"]
    ReturnSender --> ReturnTargetPlayer
```

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java:133-181]()

The `CommandMap.getTargetPlayer()` method [src/main/java/emu/grasscutter/command/CommandMap.java:133]() handles this logic. It prioritizes:
1.  An `@UID` argument directly in the command string [src/main/java/emu/grasscutter/command/CommandMap.java:136-157]().
2.  A `targetPlayer` explicitly passed during invocation (e.g., from in-game chat targeting) [src/main/java/emu/grasscutter/command/CommandMap.java:160-162]().
3.  A previously set default target player using the `/target` command [src/main/java/emu/grasscutter/command/CommandMap.java:166-176]().
4.  The command sender themselves (or `null` if the sender is the console) [src/main/java/emu/grasscutter/command/CommandMap.java:180]().

The system also provides special commands for setting a default target player:

-   Using the `target` command: `/target UID`
-   Direct targeting: `@UID` (sets the target and exits)

## Command Structure and Components

### Command Annotation

All commands use the `@Command` annotation to define their metadata:

```java
@Retention(RetentionPolicy.RUNTIME)
public @interface Command {
    String label() default "";           // Primary command name
    String[] aliases() default {};       // Alternative names
    String[] usage() default {""};       // Usage instructions
    String permission() default "";      // Permission needed for self-use
    String permissionTargeted() default ""; // Permission for targeting others
    TargetRequirement targetRequirement() default TargetRequirement.ONLINE;
    boolean threading() default false;   // Run in separate thread
    
    enum TargetRequirement {
        NONE,      // targetPlayer is not required
        OFFLINE,   // targetPlayer must be offline
        PLAYER,    // targetPlayer can be online or offline
        ONLINE     // targetPlayer must be online
    }
}
```

Sources: [src/main/java/emu/grasscutter/command/Command.java]()

### CommandHandler Interface

This interface defines the behavior all commands must implement:

```java
public interface CommandHandler {
    // Send messages to players
    static void sendMessage(Player player, String message);
    static void sendTranslatedMessage(Player player, String messageKey, Object... args);
    
    // Helper methods for usage messages
    default String getUsageString(Player player, String... args);
    default void sendUsageMessage(Player player, String... args);
    
    // Command information methods
    default String getLabel();
    default String getDescriptionKey();
    default String getDescriptionString(Player player);
    
    // The main method to implement
    default void execute(Player sender, Player targetPlayer, List<String> args);
}
```

Sources: [src/main/java/emu/grasscutter/command/CommandHandler.java]()

The `execute` method is the core logic for each command, taking the `sender` (who executed the command), the `targetPlayer` (who the command affects), and a list of `args` (command arguments) [src/main/java/emu/grasscutter/command/CommandHandler.java:24]().

## Argument Parsing

The Command System provides utilities for parsing common parameter patterns through the `CommandHelpers` class:

```mermaid
classDiagram
    class CommandHelpers {
        +Pattern lvlRegex
        +Pattern amountRegex
        +Pattern refineRegex
        +Pattern rankRegex
        +Pattern constellationRegex
        +Pattern skillLevelRegex
        +Pattern stateRegex
        +Pattern blockRegex
        +Pattern configRegex
        +static int matchIntOrNeg(Pattern, String)
        +static List~String~ parseIntParameters(List~String~, T, Map~Pattern, BiConsumer~)
        +static float parseRelative(String, Float)
        +static Position parsePosition(String, String, String, Position, Position)
    }
```

Sources: [src/main/java/emu/grasscutter/command/CommandHelpers.java]()

This helper class enables commands to easily parse parameters like:
-   `lv90` or `lvl90` (level) [src/main/java/emu/grasscutter/command/CommandHelpers.java:10]()
-   `x10` (amount) [src/main/java/emu/grasscutter/command/CommandHelpers.java:11]()
-   `r5` (refinement) [src/main/java/emu/grasscutter/command/CommandHelpers.java:12]()
-   `c6` (constellation) [src/main/java/emu/grasscutter/command/CommandHelpers.java:15]()
-   `sl10` (skill level) [src/main/java/emu/grasscutter/command/CommandHelpers.java:16]()

The `parseIntParameters` method [src/main/java/emu/grasscutter/command/CommandHelpers.java:41]() is particularly useful, allowing commands to extract integer-based parameters from the argument list using predefined regex patterns.

## Example Commands

### GiveCommand

The `give` command allows administrators to give items, weapons, artifacts, or characters to players:

```mermaid
classDiagram
    class CommandHandler {
        <<interface>>
        +execute(Player, Player, List~String~)
    }
    
    class GiveCommand {
        -Map~Pattern, BiConsumer~ intCommandHandlers
        -static Avatar makeAvatar(GiveItemParameters)
        -static void giveAllAvatars(Player, GiveItemParameters)
        -static List~GameItem~ makeUnstackableItems(GiveItemParameters)
        -static List~GameItem~ makeArtifacts(GiveItemParameters)
        -parseArgs(Player, List~String~)
        +execute(Player, Player, List~String~)
    }
    
    class GiveItemParameters {
        +int id
        +int lvl
        +int amount
        +int refinement
        +int constellation
        +int skillLevel
        +int mainPropId
        +List~Integer~ appendPropIdList
        +ItemData data
        +AvatarData avatarData
        +GiveAllType giveAllType
    }
    
    CommandHandler <|-- GiveCommand
    GiveCommand --> GiveItemParameters : uses
```

Sources: [src/main/java/emu/grasscutter/command/commands/GiveCommand.java]()

The `GiveCommand` [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:30]() uses `CommandHelpers.parseIntParameters` [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:31]() to parse arguments like `lv`, `r`, `x`, `c`, and `sl`. It then determines the type of item/avatar to give and calls appropriate helper methods like `makeAvatar` [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:39](), `makeUnstackableItems` [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:79](), or `makeArtifacts` [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:101]() to create and add items to the target player's inventory.

### SpawnCommand

The `spawn` command creates entities in the world:

```mermaid
classDiagram
    class CommandHandler {
        <<interface>>
        +execute(Player, Player, List~String~)
    }
    
    class SpawnCommand {
        -Map~Pattern, BiConsumer~ intCommandHandlers
        -EntityItem createItem(ItemData, SpawnParameters, Position)
        -EntityMonster createMonster(MonsterData, SpawnParameters, Position)
        -EntityBaseGadget createGadget(GadgetData, SpawnParameters, Position, Player)
        -void applyCommonParameters(GameEntity, SpawnParameters)
        -Position GetRandomPositionInCircle(Position, double)
        +execute(Player, Player, List~String~)
    }
    
    class SpawnParameters {
        +int id
        +int lvl
        +int amount
        +int blockId
        +int groupId
        +int configId
        +int state
        +int hp
        +int maxHP
        +int atk
        +int def
        +int ai
        +Position pos
        +Position rot
        +Scene scene
    }
    
    CommandHandler <|-- SpawnCommand
    SpawnCommand --> SpawnParameters : uses
```

Sources: [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java]()

The `SpawnCommand` [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:30]() also uses `CommandHelpers.parseIntParameters` [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:49]() for arguments like `lv`, `x`, `state`, `maxhp`, `hp`, `atk`, `def`, `blk`, `grp`, `cfg`, and `ai`. It then determines the entity type (item, gadget, or monster) and creates the corresponding `GameEntity` in the target player's scene [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:119-127]().

### TeleportCommand

The `teleport` command (alias: `tp`) moves players to specific locations:

```mermaid
classDiagram
    class CommandHandler {
        <<interface>>
        +execute(Player, Player, List~String~)
    }
    
    class TeleportCommand {
        +execute(Player, Player, List~String~)
    }
    
    CommandHandler <|-- TeleportCommand
```

Sources: [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java]()

The `TeleportCommand` [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java:17]() parses X, Y, Z coordinates and an optional scene ID from its arguments [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java:25-40](). It then uses `targetPlayer.getWorld().transferPlayerToScene()` to move the `targetPlayer` to the specified location [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java:46-49]().

## Command Permissions

Commands use a dual permission system to control access:

```mermaid
flowchart TD
    Command["Command Execution"] --> CheckPermission{"Check Permissions"}
    
    CheckPermission -->|"Self-targeting"| CheckSelfPerm["Check 'permission'"]
    CheckPermission -->|"Other-targeting"| CheckTargetPerm["Check 'permissionTargeted'"]
    
    CheckSelfPerm -->|"Has permission"| Execute["Execute Command"]
    CheckSelfPerm -->|"No permission"| Reject["Reject Command"]
    
    CheckTargetPerm -->|"Has permission"| Execute
    CheckTargetPerm -->|"No permission"| Reject
```

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java:293-301]()

Each command specifies two permission nodes in its `@Command` annotation:
-   `permission`: Required to use the command on yourself (e.g., `player.give`) [src/main/java/emu/grasscutter/command/Command.java:10]()
-   `permissionTargeted`: Required to use the command on other players (e.g., `player.give.others`) [src/main/java/emu/grasscutter/command/Command.java:11]()

The `CommandMap.invoke()` method checks these permissions using `Grasscutter.getPermissionHandler().checkPermission()` [src/main/java/emu/grasscutter/command/CommandMap.java:293-301]().

## Integration with Other Systems

The Command System integrates with several other Grasscutter systems:

### Event System

The Command System fires events that plugins can listen for:
-   `ExecuteCommandEvent`: Fired when a command is about to be executed [src/main/java/emu/grasscutter/server/event/game/ExecuteCommandEvent.java]()
-   `ReceiveCommandFeedbackEvent`: Fired when command feedback is about to be sent [src/main/java/emu/grasscutter/server/event/game/ReceiveCommandFeedbackEvent.java]()

### Handbook System

The `HandbookActions` class provides command-like functionality via HTTP, allowing external tools to trigger game actions:

-   `grantAvatar`: Give avatars to players [src/main/java/emu/grasscutter/game/HandbookActions.java:100]()
-   `giveItem`: Give items to players [src/main/java/emu/grasscutter/game/HandbookActions.java:115]()
-   `teleportTo`: Move players to different scenes [src/main/java/emu/grasscutter/game/HandbookActions.java:130]()
-   `spawnEntity`: Create monsters or other entities [src/main/java/emu/grasscutter/game/HandbookActions.java:145]()

Sources: [src/main/java/emu/grasscutter/game/HandbookActions.java]()

## Command Help System

The `help` command displays information about available commands:

```mermaid
classDiagram
    class CommandHandler {
        <<interface>>
        +execute(Player, Player, List~String~)
    }
    
    class HelpCommand {
        -createCommand(Player, CommandHandler, List~String~)
        +execute(Player, Player, List~String~)
    }
    
    CommandHandler <|-- HelpCommand
    HelpCommand --> CommandMap : queries available commands
```

Sources: [src/main/java/emu/grasscutter/command/commands/HelpCommand.java]()

The `HelpCommand` [src/main/java/emu/grasscutter/command/commands/HelpCommand.java:14]() provides:
-   A list of all available commands the player has permission to use [src/main/java/emu/grasscutter/command/commands/HelpCommand.java:30-31]()
-   Detailed information about specific commands when requested [src/main/java/emu/grasscutter/command/commands/HelpCommand.java:34-35]()
-   Command aliases, usage syntax, and permission requirements

## Creating Custom Commands

Developers can easily extend the command system by creating new command classes. Here's the basic structure:

```java
@Command(
    label = "commandname",     // Primary command name
    aliases = {"alias1", "alias2"}, // Alternative names
    usage = {"<arg1> [optional_arg2]"}, // Usage instructions
    permission = "permission.node", // Permission for self-use
    permissionTargeted = "permission.node.others", // Permission for targeting others
    targetRequirement = Command.TargetRequirement.ONLINE // Target player state requirement
)
public class CustomCommand implements CommandHandler {
    @Override
    public void execute(Player sender, Player targetPlayer, List<String> args) {
        // Command implementation logic
        
        // Send feedback to command sender
        CommandHandler.sendTranslatedMessage(sender, "commands.custom.success");
    }
}
```

The command will be automatically discovered and registered during server startup by the `CommandMap`'s reflection scan [src/main/java/emu/grasscutter/command/CommandMap.java:339-361]().

---

# Page: Network and HTTP Layer

# Network and HTTP Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/auth/AuthenticationSystem.java
- src/main/java/emu/grasscutter/auth/Authenticator.java
- src/main/java/emu/grasscutter/auth/DefaultAuthentication.java
- src/main/java/emu/grasscutter/auth/DefaultAuthenticators.java
- src/main/java/emu/grasscutter/auth/OAuthAuthenticator.java
- src/main/java/emu/grasscutter/game/activity/ActivityManager.java
- src/main/java/emu/grasscutter/game/inventory/Inventory.java
- src/main/java/emu/grasscutter/game/quest/GameMainQuest.java
- src/main/java/emu/grasscutter/game/quest/GameQuest.java
- src/main/java/emu/grasscutter/game/quest/QuestManager.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionItemGivingFinished.java
- src/main/java/emu/grasscutter/game/quest/content/ContentFinishItemGiving.java
- src/main/java/emu/grasscutter/net/packet/BasePacket.java
- src/main/java/emu/grasscutter/net/packet/PacketOpcodes.java
- src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java
- src/main/java/emu/grasscutter/server/game/GameSession.java
- src/main/java/emu/grasscutter/server/http/HttpServer.java
- src/main/java/emu/grasscutter/server/http/Router.java
- src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java
- src/main/java/emu/grasscutter/server/http/documentation/DocumentationHandler.java
- src/main/java/emu/grasscutter/server/http/documentation/DocumentationServerHandler.java
- src/main/java/emu/grasscutter/server/http/documentation/GachaMappingRequestHandler.java
- src/main/java/emu/grasscutter/server/http/documentation/RootRequestHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/AnnouncementsHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/GenericHandler.java
- src/main/java/emu/grasscutter/server/http/objects/HttpJsonResponse.java
- src/main/java/emu/grasscutter/server/http/objects/QueryCurRegionRspJson.java
- src/main/java/emu/grasscutter/server/http/objects/WebStaticVersionResponse.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetPlayerTokenRsp.java
- src/main/java/emu/grasscutter/utils/Crypto.java
- src/main/java/emu/grasscutter/utils/algorithms/KahnsSort.java
- src/main/java/emu/grasscutter/utils/algorithms/MersenneTwister64.java

</details>



The Network and HTTP Layer in Grasscutter facilitates communication between the client and server through two primary channels: a **Javalin-based HTTP server** for dispatch, authentication, and web-based features, and a **KCP-based Game Server** for real-time game state synchronization.

## System Overview

Grasscutter implements a dual-layer networking architecture. The HTTP layer handles the initial "Dispatch" phase where the client discovers regions and authenticates, while the KCP layer manages the persistent game session using encrypted Protobuf packets.

### Code-to-System Mapping
The following diagram maps high-level networking concepts to their specific implementation classes and handlers.

**Networking Entity Map**
```mermaid
graph TD
    subgraph "HTTP Layer (Javalin)"
        A["HttpServer"] --> B["RegionHandler"]
        A --> C["GachaHandler"]
        A --> D["AuthenticationSystem"]
        B -- "/query_region_list" --> R1["Region List"]
        B -- "/query_cur_region" --> R2["Region Info"]
    end

    subgraph "Game Layer (KCP)"
        E["GameServer"] --> F["GameSessionManager"]
        F --> G["GameSession"]
        G --> H["GameServerPacketHandler"]
        H --> I["PacketHandler Implementations"]
    end

    D -. "Authenticates" .-> J["Account (Database)"]
    G -. "Owns" .-> K["Player"]
    I -. "Modifies" .-> K
```
**Sources:** [src/main/java/emu/grasscutter/server/http/HttpServer.java:23-40](), [src/main/java/emu/grasscutter/server/game/GameSession.java:19-35](), [src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java:28-40]().

---

## HTTP and Dispatch Layer

The HTTP server is powered by **Javalin** and manages the lifecycle before the player enters the world.

### Dispatch and Region Handling
The client first requests a region list. The `RegionHandler` responds with available game servers based on the `DISPATCH_INFO` configuration.

1.  **Region List Query**: The client calls `/query_region_list`. The server returns a base64-encoded `QueryRegionListHttpRsp` Protobuf message containing available regions and a dispatch URL [src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java:127-137]().
2.  **Current Region Query**: The client calls the specific dispatch URL (e.g., `/query_cur_region/os_usa`). The server returns `QueryCurrRegionHttpRsp` containing the IP and Port of the `GameServer` [src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java:82-98]().

### Authentication Flow
Authentication is handled via `AuthenticationSystem`, which supports multiple `Authenticator` implementations like `PasswordAuthenticator`.

*   **Login**: The server validates credentials against the database [src/main/java/emu/grasscutter/auth/DefaultAuthenticators.java:41-45]().
*   **Token Generation**: Upon successful login, a session key is generated and returned to the client in a `LoginResultJson` [src/main/java/emu/grasscutter/auth/DefaultAuthenticators.java:70-73]().

**Sources:** [src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java:42-103](), [src/main/java/emu/grasscutter/auth/DefaultAuthenticators.java:27-85]().

---

## Game Session Lifecycle

Once the client has a token and the Game Server address, it connects via KCP. The `GameSession` class manages the state of this connection.

### Connection States
The session transitions through several states defined in `SessionState`:
1.  **WAITING_FOR_TOKEN**: Initial state upon KCP connection.
2.  **WAITING_FOR_LOGIN**: After `GetPlayerTokenReq` is validated.
3.  **PICKING_CHARACTER**: If the account has no bound player data.
4.  **ACTIVE**: The player is in the world and packets are processed normally.

### Handshake and Encryption
Grasscutter uses a custom XOR-based encryption for KCP packets.
*   **Initial Key**: Packets are initially encrypted using the `DISPATCH_KEY` [src/main/java/emu/grasscutter/server/game/GameSession.java:165]().
*   **Key Exchange**: During `HandlerGetPlayerTokenReq`, the server and client exchange seeds to generate a session-specific `encryptKey` [src/main/java/emu/grasscutter/server/game/GameSession.java:41-45]().
*   **Packet Structure**: Every packet has a specific header/footer format (Const values `17767` and `-30293`) [src/main/java/emu/grasscutter/server/game/GameSession.java:179-198]().

**Sources:** [src/main/java/emu/grasscutter/server/game/GameSession.java:36-45](), [src/main/java/emu/grasscutter/server/game/GameSession.java:163-205](), [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:109-111]().

---

## Packet Handling System

Packets are Protobuf-encoded messages identified by an integer opcode.

### Receiving Packets
The `GameServerPacketHandler` dispatches incoming payloads to specific `PacketHandler` implementations.

**Packet Flow Diagram**
```mermaid
sequenceDiagram
    participant C as Client
    participant GS as GameSession
    participant GSPH as GameServerPacketHandler
    participant H as PacketHandler (e.g. HandlerPingReq)

    C->>GS: Encrypted KCP Data
    GS->>GS: Crypto.xor(data, sessionKey)
    GS->>GSPH: handle(opcode, payload)
    GSPH->>GSPH: Validate SessionState
    GSPH->>H: handle(session, header, payload)
    H->>H: Proto.parseFrom(payload)
```

### Key Classes
| Class | Responsibility |
| :--- | :--- |
| `BasePacket` | Container for outgoing data, handles header building and encryption [src/main/java/emu/grasscutter/net/packet/BasePacket.java](). |
| `PacketOpcodes` | Static registry of all packet IDs (e.g., `PlayerLoginReq = 135`) [src/main/java/emu/grasscutter/net/packet/PacketOpcodes.java](). |
| `PacketHandler` | Abstract base for logic triggered by a specific opcode [src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java:13-18](). |

### Example: Token Request
The `HandlerGetPlayerTokenReq` handles the transition from HTTP authentication to the KCP session. It verifies the account token, creates the `Player` object if necessary, and initializes the session encryption [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:23-149]().

**Sources:** [src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java:47-88](), [src/main/java/emu/grasscutter/server/game/GameSession.java:106-154](), [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:21-40]().

---

## Web Interfaces
The `HttpServer` also hosts several web-based utility routes:
*   **Gacha History**: `GachaHandler` renders an HTML view of a player's pulls by retrieving records from the database [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:27-61]().
*   **Static Files**: Serves the gacha mappings and other UI assets [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:158-162]().

**Sources:** [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:20-61](), [src/main/java/emu/grasscutter/server/http/HttpServer.java:171-188]().

---

# Page: World System

# World System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/excels/HomeWorldModuleData.java
- src/main/java/emu/grasscutter/game/entity/EntityGadget.java
- src/main/java/emu/grasscutter/game/entity/EntityMonster.java
- src/main/java/emu/grasscutter/game/home/GameHome.java
- src/main/java/emu/grasscutter/game/home/HomeFurnitureItem.java
- src/main/java/emu/grasscutter/game/home/HomeModuleManager.java
- src/main/java/emu/grasscutter/game/home/HomeSceneItem.java
- src/main/java/emu/grasscutter/game/home/HomeWorld.java
- src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java
- src/main/java/emu/grasscutter/game/world/Scene.java
- src/main/java/emu/grasscutter/game/world/World.java
- src/main/java/emu/grasscutter/scripts/SceneScriptManager.java
- src/main/java/emu/grasscutter/scripts/ScriptLib.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientScriptEventNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeChangeModuleReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeSceneJumpReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeUpdateArrangementInfoReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeChangeModuleRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeComfortInfoNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeMarkPointNotify.java

</details>



The World System in Grasscutter serves as the foundation for managing game worlds, scenes, and entities. It handles player presence, scene loading, entity spawning, world time, and integration with other systems like dungeons and player housing. This page provides a high-level overview of the world architecture.

## Core Architecture

The World System is structured hierarchically with `World` objects containing multiple `Scene` instances, which in turn contain entities and spatial management structures.

```mermaid
classDiagram
    direction TB
    class World["World"] {
        -GameServer server
        -Player host
        -List~Player~ players
        -Int2ObjectMap~Scene~ scenes
        -EntityWorld entity
        +getSceneById(sceneId)
        +addPlayer(player)
        +removePlayer(player)
    }
    
    class Scene["Scene"] {
        -World world
        -SceneData sceneData
        -Map~Integer, GameEntity~ entities
        -Set~SceneBlock~ loadedBlocks
        -Set~SceneGroup~ loadedGroups
        -SceneScriptManager scriptManager
        +addEntity(entity)
        +removeEntity(entity)
    }
    
    class SceneScriptManager["SceneScriptManager"] {
        -Scene scene
        -Map~Integer, SceneGroup~ sceneGroups
        -Map~Integer, SceneGroupInstance~ sceneGroupsInstances
        +registerTrigger(trigger)
        +init()
    }
    
    class GameEntity["GameEntity"] {
        -Scene scene
        -Position position
        -int id
        -int groupId
        -int configId
        +onTick(sceneTime)
    }
    
    World "1" --> "*" Scene : contains
    Scene "1" --> "1" SceneScriptManager : has
    Scene "1" --> "*" GameEntity : contains
    
    class HomeWorld["HomeWorld"] {
        -GameHome home
        -HomeModuleManager moduleManager
        +getActiveOutdoorSceneId()
    }
    
    HomeWorld --|> World : extends
```

Sources: [src/main/java/emu/grasscutter/game/world/World.java:45-51](), [src/main/java/emu/grasscutter/game/world/Scene.java:51-82](), [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37-55]()

## World Management

`World` is the top-level container for game environments. Each world has a host player and can contain multiple players in multiplayer mode. It manages the lifecycle of scenes and coordinates time synchronization.

### Player Management in Worlds
The `World` class controls player entry and exit, maintaining the list of active players and assigning peer IDs. When a player enters a world, they are registered and assigned to a specific `Scene`.

```mermaid
sequenceDiagram
    participant P as Player
    participant W as World
    participant S as Scene
    participant SM as SceneScriptManager
    
    P->>W: addPlayer(player)
    W->>P: setWorld(this)
    W->>W: getNextPeerId()
    W->>S: getSceneById(player.getSceneId())
    S->>SM: init()
    S->>P: addPlayer(player)
```

Sources: [src/main/java/emu/grasscutter/game/world/World.java:174-210](), [src/main/java/emu/grasscutter/game/world/Scene.java:125-159]()

## Scene Management

Scenes represent specific map areas (e.g., Teyvat, Dungeons). They manage the spatial partitioning of entities using Blocks and Groups and interface with the Lua scripting engine.

- **Spatial Partitioning**: Scenes are divided into `SceneBlock` and `SceneGroup` objects defined in game data. Entities like `EntityMonster` and `EntityGadget` are spawned based on the player's proximity to these groups.
- **Scripting**: Every scene has a `SceneScriptManager` that handles triggers and events via the `ScriptLib` API.

For detailed information on spatial partitioning, entity lifecycles, and Lua scripting, see [Scene Management](#3.1).

Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:59-60](), [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:103-144](), [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:62-106]()

## Housing System (Serenitea Pot)

The housing system uses a specialized `HomeWorld` which extends the standard `World` class. It manages the `GameHome` data, which persists player arrangements of furniture and NPCs.

- **Hierarchy**: A `HomeWorld` contains `HomeScene` instances (Indoor/Outdoor).
- **Management**: The `HomeModuleManager` handles home-specific logic like furniture comfort calculations and avatar reward events.

For details on realm management, furniture arrangement, and the Serenitea Pot mechanics, see [Housing System](#3.2).

Sources: [src/main/java/emu/grasscutter/game/home/HomeWorld.java:19-28](), [src/main/java/emu/grasscutter/game/home/GameHome.java:31-64](), [src/main/java/emu/grasscutter/game/home/HomeModuleManager.java:24-43]()

## Entity Management

Entities are the interactive objects within a scene. The system uses `GameEntity` as a base class for all world objects.

| Entity Class | Purpose |
| :--- | :--- |
| `EntityAvatar` | Represents a player's character in the world. |
| `EntityMonster` | Represents combatants spawned from scripts or world data. |
| `EntityGadget` | Represents interactive objects (chests, switches, gatherables). |
| `EntityNPC` | Represents non-player characters for quests and world flavor. |

Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:129-158](), [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:38-49](), [src/main/java/emu/grasscutter/game/entity/EntityGadget.java:39-59]()

## World Time and Ticking

The `World` maintains a `currentWorldTime` and propagates ticks to all active scenes. 

- **Ticking**: `World.onTick()` is called by the `GameServer`. It iterates through all `Scene` objects to process entity logic, AI, and script timers.
- **Synchronization**: Time updates are synchronized to clients via `PacketPlayerGameTimeNotify`.

Sources: [src/main/java/emu/grasscutter/game/world/World.java:569-591](), [src/main/java/emu/grasscutter/game/home/HomeWorld.java:31-47]()

---

# Page: Scene Management

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/DebugConstants.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionServerLuaCall.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonDrop.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonDropEntry.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/DungeonChallenge.java
- src/main/java/emu/grasscutter/game/entity/EntityBaseGadget.java
- src/main/java/emu/grasscutter/game/entity/EntityGadget.java
- src/main/java/emu/grasscutter/game/entity/EntityMonster.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetChest.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetContent.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetGatherObject.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetGatherPoint.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetObject.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetWorktop.java
- src/main/java/emu/grasscutter/game/managers/mapmark/MapMark.java
- src/main/java/emu/grasscutter/game/managers/stamina/StaminaManager.java
- src/main/java/emu/grasscutter/game/props/EntityIdType.java
- src/main/java/emu/grasscutter/game/props/EntityType.java
- src/main/java/emu/grasscutter/game/props/ItemUseAction/ItemUseOpenRandomChest.java
- src/main/java/emu/grasscutter/game/quest/exec/ExecNotifyGroupLua.java
- src/main/java/emu/grasscutter/game/world/GroupReplacementData.java
- src/main/java/emu/grasscutter/game/world/Scene.java
- src/main/java/emu/grasscutter/game/world/SpawnDataEntry.java
- src/main/java/emu/grasscutter/scripts/EntityControllerScriptManager.java
- src/main/java/emu/grasscutter/scripts/SceneScriptManager.java
- src/main/java/emu/grasscutter/scripts/ScriptLib.java
- src/main/java/emu/grasscutter/scripts/ScriptLoader.java
- src/main/java/emu/grasscutter/scripts/data/SceneBlock.java
- src/main/java/emu/grasscutter/scripts/data/SceneGadget.java
- src/main/java/emu/grasscutter/scripts/data/SceneGroup.java
- src/main/java/emu/grasscutter/scripts/data/SceneInitConfig.java
- src/main/java/emu/grasscutter/scripts/data/SceneMeta.java
- src/main/java/emu/grasscutter/scripts/data/SceneMonster.java
- src/main/java/emu/grasscutter/scripts/data/SceneRegion.java
- src/main/java/emu/grasscutter/scripts/data/SceneSuite.java
- src/main/java/emu/grasscutter/scripts/data/SceneTrigger.java
- src/main/java/emu/grasscutter/scripts/data/SceneVar.java
- src/main/java/emu/grasscutter/scripts/listener/ScriptMonsterListener.java
- src/main/java/emu/grasscutter/scripts/serializer/LuaSerializer.java
- src/main/java/emu/grasscutter/scripts/service/ScriptMonsterSpawnService.java
- src/main/java/emu/grasscutter/scripts/service/ScriptMonsterTideService.java
- src/main/java/emu/grasscutter/server/event/game/SceneBlockLoadedEvent.java
- src/main/java/emu/grasscutter/server/event/game/SceneMetaLoadEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientLockGameTimeNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientScriptEventNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGadgetInteractReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerMarkMapReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGadgetInteractRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketMarkMapRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketMarkNewNotify.java
- src/main/resources/defaults/data/GadgetSpawns.json

</details>



The Scene Management system in Grasscutter is responsible for managing game environments, entities, and scripts within specific game areas. This system controls the loading and unloading of scene resources, manages entity lifecycle, handles player interactions with the world, and coordinates with the Lua scripting engine to create dynamic gameplay experiences.

## Scene Structure and Components

The scene management system is built around a hierarchical structure that organizes game content into manageable units: **Blocks**, **Groups**, and **Suites**.

### Spatial Partitioning Hierarchy

```mermaid
graph TD
    subgraph "Scene Organization [Scene.java]"
        Scene["Scene"] --> Blocks["SceneBlocks (Map)"]
        Scene --> LoadedGroups["LoadedGroups (Set)"]
        Scene --> ScriptManager["SceneScriptManager"]
    end

    subgraph "Script Data [SceneBlock.java / SceneGroup.java]"
        Blocks --> Groups["SceneGroups (Map)"]
        Groups --> Monsters["Monsters (Map)"]
        Groups --> Gadgets["Gadgets (Map)"]
        Groups --> Triggers["Triggers (Map)"]
        Groups --> Suites["Suites (List)"]
        Groups --> Variables["Variables (List)"]
    end

    subgraph "Entity Lifecycle [GameEntity.java]"
        Scene --> Entities["Entities (Map)"]
        Entities --> EntityMonster["EntityMonster"]
        Entities --> EntityGadget["EntityGadget"]
        Entities --> EntityAvatar["EntityAvatar"]
    end
```
Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:51-107](), [src/main/java/emu/grasscutter/scripts/data/SceneBlock.java:16-23](), [src/main/java/emu/grasscutter/scripts/data/SceneGroup.java:15-38]()

### Key Classes:
*   **Scene**: The central container for a specific `sceneId`. It holds all active players and entities. [src/main/java/emu/grasscutter/game/world/Scene.java:51]()
*   **SceneBlock**: Represents a geographical section of a scene. Blocks contain groups and are loaded based on player proximity. [src/main/java/emu/grasscutter/scripts/data/SceneBlock.java:16]()
*   **SceneGroup**: A logical collection of entities and logic. Groups are the primary unit for Lua script execution. [src/main/java/emu/grasscutter/scripts/data/SceneGroup.java:15]()
*   **SceneSuite**: A subset of a group. Loading a suite spawns specific monsters/gadgets and registers specific triggers. [src/main/java/emu/grasscutter/scripts/data/SceneSuite.java:14]()
*   **SceneScriptManager**: The bridge between the Java server and the Lua environment. It manages triggers, regions, and group variables. [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37]()

## Scene Lifecycle and Tick System

A scene's lifecycle is tied to player presence. When the last player leaves, the scene is typically destroyed unless `dontDestroyWhenEmpty` is true. [src/main/java/emu/grasscutter/game/world/Scene.java:67]()

### The Scene Tick (`onTick`)
The `onTick()` method is the heartbeat of the scene, executing every 100ms.

| Operation | Description | Source |
| :--- | :--- | :--- |
| **Task Scheduling** | Runs tasks queued via `ServerTaskScheduler`. | [src/main/java/emu/grasscutter/game/world/Scene.java:571]() |
| **Group Loading** | Calls `checkGroups()` to load blocks/groups near players. | [src/main/java/emu/grasscutter/game/world/Scene.java:576]() |
| **Region Checks** | `ScriptManager.checkRegions()` checks if entities entered/exited `SceneRegion`. | [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:565]() |
| **Entity Update** | Iterates through `entities` and calls `onTick()` on each. | [src/main/java/emu/grasscutter/game/world/Scene.java:589]() |
| **Respawn Logic** | `checkPlayerRespawn()` handles players falling out of bounds. | [src/main/java/emu/grasscutter/game/world/Scene.java:604]() |

Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:561-611]()

## Lua Scripting Engine

Grasscutter uses `luaj` to execute scene logic. Every `SceneGroup` has a corresponding Lua script (e.g., `scene1_group123.lua`).

### ScriptLib API
`ScriptLib` is the primary interface provided to Lua scripts to interact with the Java server. [src/main/java/emu/grasscutter/scripts/ScriptLib.java:33]()

*   **Entity Spawning**: `AutoMonsterTide`, `CreateGadget`.
*   **State Management**: `SetGroupVariable`, `SetGadgetState`.
*   **Flow Control**: `RefreshGroup`, `ActiveChallenge`.

### Trigger and Event Flow

```mermaid
sequenceDiagram
    participant Client
    participant Scene as Scene.java
    participant SSM as SceneScriptManager.java
    participant Lua as Lua Script (ScriptLib)

    Client->>Scene: Packet (e.g., GadgetInteractReq)
    Scene->>SSM: callEvent(EVENT_GATHER, args)
    SSM->>SSM: Find Triggers matching EVENT_GATHER
    loop For each Trigger
        SSM->>Lua: condition(context, fields)
        alt condition is true
            SSM->>Lua: action(context, fields)
            Lua->>Scene: ScriptLib.SetGadgetState(...)
        end
    end
```
Sources: [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:436-493](), [src/main/java/emu/grasscutter/scripts/ScriptLib.java:1015-1030]()

## Entity Management

Entities are the interactive objects within a scene. They are identified by an `entityId` (runtime unique) and a `configId` (static ID from scripts). [src/main/java/emu/grasscutter/game/entity/GameEntity.java:23]()

### Entity Types
1.  **EntityMonster**: Created using `MonsterData`. Handles combat properties and AI. [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:38]()
2.  **EntityGadget**: Highly versatile entities (chests, switches, gathering points). Behavior is defined by `GadgetContent`. [src/main/java/emu/grasscutter/game/entity/EntityGadget.java:39]()
3.  **EntityNPC**: Static or pathing non-player characters. [src/main/java/emu/grasscutter/game/entity/EntityNPC.java:17]()

### Entity Lifecycle Functions
*   **`addEntity(GameEntity entity)`**: Registers the entity and broadcasts `PacketSceneEntityAppearNotify`. [src/main/java/emu/grasscutter/game/world/Scene.java:351]()
*   **`killEntity(GameEntity target, int attackerId)`**: Handles HP depletion, triggers `EVENT_ANY_MONSTER_DIE` in Lua, and removes the entity. [src/main/java/emu/grasscutter/game/world/Scene.java:493]()

Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:351-558]()

## Challenges and Services

The `SceneScriptManager` hosts specialized services for complex gameplay mechanics.

### ScriptMonsterTideService
Manages "Monster Tides" (waves of enemies). It tracks `monsterAlive` counts and automatically spawns new monsters from a queue until the `tideCount` is exhausted. [src/main/java/emu/grasscutter/scripts/service/ScriptMonsterTideService.java:12]()

### WorldChallenge
Challenges are started via `ScriptLib.ActiveChallenge`. They manage timers and success/failure conditions like `KillMonster` or `GuardGadget`. [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:17]()

### SceneRegion
Regions are spatial triggers (Sphere, Cubic, Polygon, or Cylinder). The `SceneScriptManager` checks if entities are within these bounds during the tick and fires `EVENT_ENTER_REGION` or `EVENT_LEAVE_REGION`. [src/main/java/emu/grasscutter/scripts/data/SceneRegion.java:31-76]()

Sources: [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:565-611](), [src/main/java/emu/grasscutter/scripts/service/ScriptMonsterTideService.java:76-98]()

---

# Page: Housing System

# Housing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generated/main/java/emu/grasscutter/net/proto/HomeTransferReqOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/SetFriendEnterHomeOptionReqOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/SetFriendEnterHomeOptionRspOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/TryEnterHomeReqOuterClass.java
- src/main/java/emu/grasscutter/command/commands/CutsceneCommand.java
- src/main/java/emu/grasscutter/command/commands/GroupCommand.java
- src/main/java/emu/grasscutter/command/commands/SoundCommand.java
- src/main/java/emu/grasscutter/data/binout/HomeworldDefaultSaveData.java
- src/main/java/emu/grasscutter/data/excels/HomeWorldAnimalData.java
- src/main/java/emu/grasscutter/data/excels/HomeWorldModuleData.java
- src/main/java/emu/grasscutter/data/excels/HomeWorldNPCData.java
- src/main/java/emu/grasscutter/game/avatar/AvatarStorage.java
- src/main/java/emu/grasscutter/game/entity/EntityHomeAnimal.java
- src/main/java/emu/grasscutter/game/entity/Rebornable.java
- src/main/java/emu/grasscutter/game/home/GameHome.java
- src/main/java/emu/grasscutter/game/home/HomeBlockItem.java
- src/main/java/emu/grasscutter/game/home/HomeFurnitureItem.java
- src/main/java/emu/grasscutter/game/home/HomeMarkPointProtoFactory.java
- src/main/java/emu/grasscutter/game/home/HomeModuleManager.java
- src/main/java/emu/grasscutter/game/home/HomeNPCItem.java
- src/main/java/emu/grasscutter/game/home/HomeScene.java
- src/main/java/emu/grasscutter/game/home/HomeSceneItem.java
- src/main/java/emu/grasscutter/game/home/HomeWorld.java
- src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java
- src/main/java/emu/grasscutter/game/home/SpecialFurnitureType.java
- src/main/java/emu/grasscutter/game/managers/mapmark/MapMarksManager.java
- src/main/java/emu/grasscutter/game/player/BasePlayerManager.java
- src/main/java/emu/grasscutter/game/props/ElementType.java
- src/main/java/emu/grasscutter/game/world/World.java
- src/main/java/emu/grasscutter/server/event/player/PlayerTeleportEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerEntityAiKillSelfNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeChangeEditModeReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeChangeModuleReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeChooseModuleReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeEnterEditModeFinishReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeSceneJumpReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeTransferReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeUpdateArrangementInfoReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSceneTransToPointReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetFriendEnterHomeOptionReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerTryEnterHomeReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeAvatarCostumeChangeNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeChangeModuleRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeChooseModuleRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeComfortInfoNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeMarkPointNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerHomeCompInfoNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSceneTransToPointRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSetFriendEnterHomeOptionRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTryEnterHomeRsp.java

</details>



## Purpose and Overview

This document details the Housing System (also known as the Serenitea Pot system) in Grasscutter, which enables players to own and customize personal realm spaces with furniture, decorations, and avatar placements. The system supports both indoor and outdoor environments, multiple realm styles, multiplayer visits, and resource accumulation based on home comfort levels.

The Housing System integrates with several other Grasscutter systems including the World System (see [World System](#3)), Scene Management (see [Scene Management](#3.1)), and the Player Systems (see [Player Systems](#4)).

## Core Architecture

The Housing System is built around several key components that work together to create, manage, and persist player homes.

### System Entity Relationship
```mermaid
classDiagram
    class GameHome {
        +long ownerUid
        +int level
        +int exp
        +int storedCoin
        +int storedFetterExp
        +ConcurrentHashMap sceneMap
        +ConcurrentHashMap mainHouseMap
        +getHomeSceneItem(int sceneId)
        +getMainHouseItem(int outdoorSceneId)
        +save()
    }
    
    class HomeWorld {
        +GameHome home
        +HomeModuleManager moduleManager
        +getActiveOutdoorSceneId()
        +getActiveIndoorSceneId()
        +refreshModuleManager()
    }

    class HomeSceneItem {
        +int sceneId
        +Map blockItems
        +Position bornPos
        +Position djinnPos
        +HomeFurnitureItem mainHouse
        +calComfort()
        +update(HomeSceneArrangementInfo, Player)
    }

    class HomeBlockItem {
        +int blockId
        +Map deployFurnitureList
        +List deployNPCList
        +List deployAnimalList
        +calComfort()
    }

    GameHome "1" --> "*" HomeSceneItem : contains
    HomeWorld --|> World : extends
    HomeWorld "1" --> "1" GameHome : references
    HomeWorld "1" --> "1" HomeModuleManager : manages
    HomeWorld "1" --> "*" HomeScene : contains
    HomeScene --|> Scene : extends
    HomeSceneItem "1" --> "*" HomeBlockItem : has blocks
    HomeBlockItem "1" --> "*" HomeFurnitureItem : has furniture
    HomeBlockItem "1" --> "*" HomeNPCItem : has avatars
```

Sources:
- [src/main/java/emu/grasscutter/game/home/GameHome.java:27-61]()
- [src/main/java/emu/grasscutter/game/home/HomeWorld.java:19-21]()
- [src/main/java/emu/grasscutter/game/home/HomeSceneItem.java:23-35]()
- [src/main/java/emu/grasscutter/game/world/World.java:45-50]()

### GameHome
`GameHome` is the primary data container for all home-related information, persisted in the database for each player using the `homes` collection [src/main/java/emu/grasscutter/game/home/GameHome.java:27-31](). It manages:
- Multiple home scenes (outdoor realms and indoor houses).
- Comfort level and resource accumulation (Home Coins and Fetter Exp).
- Avatar placement, costumes, and interaction states [src/main/java/emu/grasscutter/game/home/GameHome.java:119-129]().
- Home level and experience [src/main/java/emu/grasscutter/game/home/GameHome.java:52-53]().

Key methods include:
- `getHomeSceneItem(int sceneId)`: Retrieves or creates a scene configuration [src/main/java/emu/grasscutter/game/home/GameHome.java:135-154]().
- `getMainHouseItem(int outdoorSceneId)`: Gets the interior home scene associated with an outdoor scene [src/main/java/emu/grasscutter/game/home/GameHome.java:156-175]().
- `save()`: Persists the home state to the database via `DatabaseHelper` [src/main/java/emu/grasscutter/game/home/GameHome.java:131-133]().

### HomeWorld
`HomeWorld` extends the base `World` class to provide home-specific logic [src/main/java/emu/grasscutter/game/home/HomeWorld.java:19](). It is always considered a multiplayer world [src/main/java/emu/grasscutter/game/home/HomeWorld.java:199-201]().
- `onTick()`: Handles time synchronization and player game time updates [src/main/java/emu/grasscutter/game/home/HomeWorld.java:30-47]().
- `addPlayer(Player player)`: Overrides standard world logic to handle peer ID assignment for guests and host [src/main/java/emu/grasscutter/game/home/HomeWorld.java:73-129]().

### HomeModuleManager
`HomeModuleManager` manages the active module (realm style) for a player [src/main/java/emu/grasscutter/game/home/HomeModuleManager.java:24-43]().
- It tracks `rewardEvents` (avatar gifts) and `summonEvents` (avatar interactions) [src/main/java/emu/grasscutter/game/home/HomeModuleManager.java:31-32]().
- `fireAllAvatarRewardEvents()`: Scans placed furniture suites and avatars to determine if any rewards are available [src/main/java/emu/grasscutter/game/home/HomeModuleManager.java:74-115]().

## World Structure and Scene Management

The Housing System creates a specialized world structure with outdoor and indoor areas. Outdoor scenes are calculated as `moduleId + 2000` [src/main/java/emu/grasscutter/game/home/HomeWorld.java:59]().

### Indoor/Outdoor Navigation
Players move between the realm (outdoor) and the main house (indoor) via `HandlerHomeSceneJumpReq`.

```mermaid
sequenceDiagram
    participant Player
    participant Session as GameSession
    participant Handler as HandlerHomeSceneJumpReq
    participant World as HomeWorld
    
    Player->>Handler: HomeSceneJumpReq (isEnterRoomScene)
    Handler->>World: getHome()
    Handler->>World: getSceneById(targetSceneId)
    Note over Handler: Get born_pos from SceneConfig
    Handler->>World: transferPlayerToScene(player, sceneId, pos)
    World->>Session: PacketHomeSceneJumpRsp
```

Sources:
- [src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeSceneJumpReq.java:11-41]()
- [src/main/java/emu/grasscutter/game/home/HomeWorld.java:58-66]()

## Comfort System and Resource Generation

### Comfort Calculation
Comfort points are calculated by summing the values of all furniture in all blocks of a scene [src/main/java/emu/grasscutter/game/home/HomeSceneItem.java:116-118]().
- `HomeBlockItem.calComfort()`: Iterates through `deployFurnitureList` [src/main/java/emu/grasscutter/game/home/HomeBlockItem.java:131-133]().
- Each `HomeFurnitureItem` fetches its comfort value from `ItemData` [src/main/java/emu/grasscutter/game/home/HomeFurnitureItem.java:71-78]().

### Resource Accumulation
`GameHome` calculates accumulation based on the time elapsed since `lastUpdatedTime` [src/main/java/emu/grasscutter/game/home/GameHome.java:354-360]().
- **Home Coins**: Based on `homeCoinProductionRate` from `HomeWorldLevelData`.
- **Fetter Exp**: Based on `homeFetterExpProductionRate`.
- Accumulation is capped by `homeCoinStoreLimit` and `homeFetterExpStoreLimit` [src/main/java/emu/grasscutter/game/home/GameHome.java:436-444]().

## Furniture and Arrangement

Players arrange furniture through `HomeUpdateArrangementInfoReq`.
- The server receives `HomeSceneArrangementInfo` which contains a list of `BlockArrangementInfo` [src/main/java/emu/grasscutter/game/home/HomeSceneItem.java:54-55]().
- `HomeSceneItem.update()`: Updates `bornPos`, `bornRot`, `djinnPos` (Teapot Spirit), and `bgmId` [src/main/java/emu/grasscutter/game/home/HomeSceneItem.java:65-68]().
- If the furniture is a "Main House" type, it updates the `mainHouse` field which dictates the indoor scene [src/main/java/emu/grasscutter/game/home/HomeSceneItem.java:70-72]().

Sources:
- [src/main/java/emu/grasscutter/game/home/HomeSceneItem.java:54-75]()
- [src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeUpdateArrangementInfoReq.java:10-39]()

## Multiplayer Co-op

The `HomeWorldMPSystem` handles the lifecycle of visiting other players' homes.

### Access Control
Players can set their `enterHomeOption` [src/main/java/emu/grasscutter/game/home/GameHome.java:62]():
- `FRIEND_ENTER_HOME_OPTION_DIRECT`: Allows immediate entry [src/main/java/emu/grasscutter/server/packet/recv/HandlerTryEnterHomeReq.java:54-63]().
- `FRIEND_ENTER_HOME_OPTION_NEED_CONFIRM`: Sends a request to the host [src/main/java/emu/grasscutter/server/packet/recv/HandlerTryEnterHomeReq.java:32-44]().
- `FRIEND_ENTER_HOME_OPTION_REFUSE`: Automatically rejects guests [src/main/java/emu/grasscutter/server/packet/recv/HandlerTryEnterHomeReq.java:46-51]().

### Multiplayer Interaction Flow
```mermaid
sequenceDiagram
    participant Guest as Guest Player
    participant MPSys as HomeWorldMPSystem
    participant Host as Home Owner
    
    Guest->>MPSys: TryEnterHomeReq(targetUid)
    MPSys->>Host: PacketPlayerApplyEnterHomeNotify
    Host->>MPSys: PlayerApplyEnterHomeAnswerReq(agreed)
    MPSys->>Guest: PacketPlayerApplyEnterHomeResultNotify
    Note over MPSys: If agreed, call enterHome()
    MPSys->>Guest: PacketPlayerEnterSceneNotify (Home Scene)
```

Sources:
- [src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java:21-106]()
- [src/main/java/emu/grasscutter/server/packet/recv/HandlerTryEnterHomeReq.java:14-78]()

### Leaving and Kicking
- Players leave via `leaveCoop()`, which returns them to their previous scene and position [src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java:218-249]().
- Hosts can kick guests using `kickPlayerFromHome()`, triggering a `PacketPlayerQuitFromHomeNotify` with reason `KICK_BY_HOST` [src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java:251-282]().

Sources:
- [src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java:218-282]()
- [src/main/java/emu/grasscutter/server/packet/recv/HandlerSceneTransToPointReq.java:24-32]()

---

# Page: Player Systems

# Player Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/GameData.java
- src/main/java/emu/grasscutter/game/player/Player.java
- src/main/java/emu/grasscutter/server/game/GameServer.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java

</details>



This page provides a comprehensive overview of the player-related systems in Grasscutter. It covers the core `Player` class, its associated manager systems, and how player data is structured and managed throughout the server.

## Overview

The player system is at the heart of Grasscutter, acting as the central component that connects all other gameplay systems. Each player instance represents a user in the game and maintains their state, inventory, avatars, quests, and other data.

```mermaid
classDiagram
    direction LR
    class Player {
        -int id
        -String accountId
        -Account account
        -GameSession session
        -String nickname
        -int headImage
        -int sceneId
        -int regionId
        -Position position
        -boolean inGodMode
        -boolean unlimitedStamina
        +getUid()
        +getWorld()
        +getScene()
        +save()
        +onLogin()
        +onLogout()
    }
    
    class BasePlayerManager {
        #Player player
        +Player getPlayer()
    }
    
    Player "1" --> "1" AvatarStorage
    Player "1" --> "1" Inventory
    Player "1" --> "1" TeamManager
    Player "1" --> "1" QuestManager
    Player "1" --> "1" MailHandler
    Player "1" --> "1" FriendsList
    Player "1" --> "many" OtherManagers
    
    BasePlayerManager <|-- AvatarStorage
    BasePlayerManager <|-- Inventory
    BasePlayerManager <|-- TeamManager
    BasePlayerManager <|-- QuestManager
    BasePlayerManager <|-- MailHandler
    BasePlayerManager <|-- FriendsList
    
    AvatarStorage "1" --> "*" Avatar
    Inventory "1" --> "*" GameItem
    TeamManager "1" --> "*" TeamInfo
    QuestManager "1" --> "*" GameMainQuest
    MailHandler "1" --> "*" Mail
    FriendsList "1" --> "*" Friendship
```

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:68-109](), [src/main/java/emu/grasscutter/game/player/Player.java:136-159]()

## Player Data Structure

The `Player` class is the central data structure that represents a player in the Grasscutter server. It is annotated with `@Entity(value = "players")` for persistence via Morphia.

### Core Properties

The `Player` class maintains several key properties:

| Property | Type | Description |
|----------|------|-------------|
| `id` | `int` | The player's unique identifier (UID) |
| `accountId` | `String` | The ID of the account this player belongs to |
| `account` | `Account` | Reference to the account object |
| `session` | `GameSession` | The active game session for the player |
| `nickname` | `String` | The player's display name |
| `signature` | `String` | The player's profile signature |
| `headImage` | `int` | Profile picture ID |
| `nameCardId` | `int` | Currently selected namecard |
| `position` | `Position` | Current player position in world |
| `rotation` | `Position` | Current player rotation |
| `sceneId` | `int` | ID of the current scene |
| `regionId` | `int` | ID of the current region |
| `properties` | `Map<Integer, Integer>` | Various player numeric properties (Level, Exp, etc.) |
| `mainCharacterId` | `int` | ID of the main character (Traveler) |

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:68-120]()

### Player Collections

The `Player` class also maintains several collections of data:

| Collection | Type | Description |
|------------|------|-------------|
| `nameCardList` | `Set<Integer>` | Unlocked namecards |
| `flyCloakList` | `Set<Integer>` | Unlocked gliders |
| `costumeList` | `Set<Integer>` | Unlocked costumes |
| `unlockedRecipies` | `Map<Integer, Integer>` | Unlocked cooking recipes |
| `unlockedForgingBlueprints` | `Set<Integer>` | Unlocked forging blueprints |
| `questGlobalVariables` | `Map<Integer, Integer>` | Quest global variables |
| `openStates` | `Map<Integer, Integer>` | Unlocked open states |
| `sceneTags` | `Map<Integer, Set<Integer>>` | Scene tags for each scene |
| `unlockedSceneAreas` | `Map<Integer, Set<Integer>>` | Unlocked areas in each scene |
| `unlockedScenePoints` | `Map<Integer, Set<Integer>>` | Unlocked teleport points in each scene |

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:101-122]()

## Player Management

### Player Registration and Retrieval

Players are managed by the `GameServer` class, which maintains a `Map<Integer, Player> players` of active sessions.

```mermaid
flowchart TB
    subgraph "GameServer [GameServer.java]"
        players["players: Map<Integer, Player>"]
        getOnlinePlayer["getPlayerByUid(int)"]
    end

    subgraph "Database [DatabaseHelper.java]"
        db["MongoDB"]
        loadPlayer["getPlayerByUid(int)"]
    end

    Client --"Login"--> players
    getOnlinePlayer --"Check Map"--> players
    getOnlinePlayer --"If not online"--> loadPlayer
```

Sources: [src/main/java/emu/grasscutter/server/game/GameServer.java:59-62](), [src/main/java/emu/grasscutter/server/game/GameServer.java:213-286]()

### Player Lifecycle

When a player first joins, they must provide "born data" (nickname and choice of twin). This is handled by `HandlerSetPlayerBornDataReq`, which initializes the main character and sends a welcome mail.

```mermaid
sequenceDiagram
    participant Client
    participant Handler [HandlerSetPlayerBornDataReq]
    participant Player
    participant Mail [MailBuilder]
    
    Client->>Handler: SetPlayerBornDataReq (Nickname, AvatarId)
    Handler->>Player: setNickname()
    Handler->>Player: addAvatar (Main Character)
    Handler->>Player: onLogin()
    Handler->>Mail: Construct Welcome Mail
    Mail->>Player: sendMail()
    Handler->>Client: SetPlayerBornDataRsp
```

Sources: [src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java:20-89]()

## Player Managers

The `Player` class contains numerous manager instances that handle specific gameplay systems. These managers are initialized when the player is created.

| Manager | Description | Details Link |
|---------|-------------|--------------|
| `AvatarStorage` | Manages the player's avatar collection | [Team Management](#4.1) |
| `Inventory` | Handles items, equipment, and virtual currencies | [Inventory System](#4.2) |
| `TeamManager` | Manages avatar teams and party setup | [Team Management](#4.1) |
| `QuestManager` | Tracks and updates quest progress | [Quest System](#4.3) |
| `MailHandler` | Manages the player's mailbox and attachments | [Mail System](#4.4) |
| `AbilityManager` | Manages character abilities and combat state | [Ability System](#5.1) |
| `StaminaManager` | Handles stamina consumption and recovery | N/A |
| `EnergyManager` | Manages elemental energy for character bursts | N/A |
| `ResinManager` | Handles original resin refresh and usage | N/A |

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:136-159]()

## Experience and Level System

The player level system manages progression through experience points. `GameData` provides the thresholds for each level.

```mermaid
flowchart TB
    earnExp["Player.earnExp(int)"] --"Add"--> totalExp["PlayerProperty.PROP_PLAYER_EXP"]
    totalExp --> checkLevel{"Exp >= Required?"}
    checkLevel --"Yes"--> levelUp["level++"]
    levelUp --> updateWorld["updateWorldLevel()"]
    
    subgraph "GameData [GameData.java]"
        playerLevelDataMap["playerLevelDataMap"]
    end
    
    checkLevel --"Lookup"--> playerLevelDataMap
```

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:653-710](), [src/main/java/emu/grasscutter/data/GameData.java:149-150]()

## Child Pages

For detailed technical documentation on each subsystem, please see:

- **[Team Management](#4.1)**: Explain how player teams, characters (Avatars), and abilities are managed.
- **[Inventory System](#4.2)**: Detail the inventory system, item management, and virtual items.
- **[Quest System](#4.3)**: Explain how quests are structured and managed.
- **[Mail System](#4.4)**: Detail the mail system implementation and packet flow.
- **[Gacha System](#4.5)**: Explain the gacha (wish) system and pity tracking.

---

# Page: Team Management

# Team Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/command/commands/SetSceneTagCommand.java
- src/main/java/emu/grasscutter/game/ability/AbilityManager.java
- src/main/java/emu/grasscutter/game/avatar/Avatar.java
- src/main/java/emu/grasscutter/game/entity/EntityAvatar.java
- src/main/java/emu/grasscutter/game/entity/GameEntity.java
- src/main/java/emu/grasscutter/game/player/InvokeHandler.java
- src/main/java/emu/grasscutter/game/player/PlayerProgressManager.java
- src/main/java/emu/grasscutter/game/player/TeamInfo.java
- src/main/java/emu/grasscutter/game/player/TeamManager.java
- src/main/java/emu/grasscutter/plugin/api/PlayerHook.java
- src/main/java/emu/grasscutter/server/event/entity/EntityMoveEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerAbilityInvocationsNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerCombatInvocationsNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerEvtDoSkillSuccNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSceneInitFinishReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerTowerEnterLevelReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerTowerTeamSelectReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerUnionCmdNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketAddCustomTeamRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketAvatarDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketAvatarTeamUpdateNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketCustomTeamListNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetSceneAreaRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerEnterSceneNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerWorldSceneInfoListNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketRemoveCustomTeamRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTowerAllDataRsp.java

</details>



The Team Management system in Grasscutter is responsible for handling player character teams, including team composition, character switching, team abilities, elemental resonances, and special team states. This document explains the implementation and functionality of the team management system.

For information about individual avatars/characters, see [Inventory System](#4.2); for information about the ability system that powers character skills, see [Ability System](#5.1).

## Key Components

The team management system is primarily composed of the following components:

- **TeamManager**: Main class that manages all aspects of team composition and operation.
- **TeamInfo**: Represents a single team configuration with a list of avatar IDs.
- **EntityAvatar**: In-game representation of a character in an active team, extending `GameEntity`.
- **EntityTeam**: Entity representation of the entire team.

### Code Entity Mapping

The following diagram maps high-level concepts to the specific Java classes and data structures used in the codebase.

```mermaid
classDiagram
    class TeamManager {
        <<emu.grasscutter.game.player.TeamManager>>
        -LinkedHashMap~Integer, TeamInfo~ teams
        -List~EntityAvatar~ avatars
        -int currentTeamIndex
        -int currentCharacterIndex
        -TeamInfo mpTeam
        -TeamInfo trialAvatarTeam
        +getCurrentTeamInfo() TeamInfo
        +getAbilityControlBlock() AbilityControlBlock
        +updateTeamResonances() void
        +changeAvatar(long guid) void
    }

    class TeamInfo {
        <<emu.grasscutter.game.player.TeamInfo>>
        -String name
        -List~Integer~ avatars
        +addAvatar(Avatar avatar) boolean
        +toProto(Player player) AvatarTeam
    }

    class EntityAvatar {
        <<emu.grasscutter.game.entity.EntityAvatar>>
        -Avatar avatar
        -PlayerDieType killedType
        +heal(float amount, boolean mute) float
        +clearEnergy(ChangeEnergyReason reason) void
    }

    class Avatar {
        <<emu.grasscutter.game.avatar.Avatar>>
        -int avatarId
        -Int2FloatOpenHashMap fightProperties
        -AvatarSkillDepotData skillDepot
        +recalcStats() void
    }

    TeamManager "1" *-- "many" TeamInfo : stores configurations
    TeamManager "1" o-- "many" EntityAvatar : active scene entities
    EntityAvatar "1" --> "1" Avatar : wraps data
```

Sources: [src/main/java/emu/grasscutter/game/player/TeamManager.java:30-63](), [src/main/java/emu/grasscutter/game/player/TeamInfo.java:11-14](), [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:36-39](), [src/main/java/emu/grasscutter/game/avatar/Avatar.java:42-52]().

## Team Structure and Organization

### Team Storage

Teams are stored in a `LinkedHashMap<Integer, TeamInfo>` within the `TeamManager` class [src/main/java/emu/grasscutter/game/player/TeamManager.java:38](). The key is the team index (starting from 1), and the value is a `TeamInfo` object containing the list of avatars in the team. The current active team is tracked by the `currentTeamIndex` field [src/main/java/emu/grasscutter/game/player/TeamManager.java:39]().

A player can have multiple teams configured, but only one is active in the current scene. The active team members are instantiated as `EntityAvatar` objects and stored in the `avatars` list [src/main/java/emu/grasscutter/game/player/TeamManager.java:32]().

### Team Lookup Flow

The logic for determining which team data to use depends on the player's current state (Multiplayer, Tower/Dungeon, or Open World).

```mermaid
graph TD
    Start["TeamManager.getCurrentTeamInfo()"] --> IsTemp{"useTemporarilyTeamIndex >= 0?"}
    IsTemp -- "Yes" --> ReturnTemp["Return temporaryTeam.get(index)"]
    IsTemp -- "No" --> IsMP{"Player.isInMultiplayer()?"}
    IsMP -- "Yes" --> ReturnMP["Return mpTeam"]
    IsMP -- "No" --> ReturnNormal["Return teams.get(currentTeamIndex)"]

    style ReturnTemp stroke-dasharray: 5 5
    style ReturnMP stroke-dasharray: 5 5
```

Sources: [src/main/java/emu/grasscutter/game/player/TeamManager.java:147-155]().

### Team Size Limits

Team size is governed by `GAME_OPTIONS.avatarLimits`. In multiplayer, the limit is shared across the world host and guests.

- **Single Player**: Defaults to 4 avatars [src/main/java/emu/grasscutter/game/player/TeamInfo.java:17]().
- **Multiplayer**: Calculated dynamically based on player count in the world [src/main/java/emu/grasscutter/game/player/TeamManager.java:206-217]().

## Team Operations

### Changing Active Avatar

The `changeAvatar(long guid)` method handles the logic of swapping the character currently controlled by the player in the scene [src/main/java/emu/grasscutter/game/player/TeamManager.java:774]().

1.  **Validation**: Checks if the target avatar exists in the active team and isn't already the current character [src/main/java/emu/grasscutter/game/player/TeamManager.java:778-782]().
2.  **Event Triggers**: Fires a `PlayerSwitchAvatarEvent` [src/main/java/emu/grasscutter/game/player/TeamManager.java:786]().
3.  **Entity Replacement**: Calls `Scene.replaceEntity(oldEntity, newEntity)` to update the world state [src/main/java/emu/grasscutter/game/player/TeamManager.java:805]().
4.  **Packet Synchronization**: Sends `ChangeAvatarRsp` to the client [src/main/java/emu/grasscutter/game/player/TeamManager.java:808]().

### Team Resonances

Resonances are elemental bonuses calculated in `updateTeamResonances()` [src/main/java/emu/grasscutter/game/player/TeamManager.java:312]().
- Requires a full party of 4 avatars [src/main/java/emu/grasscutter/game/player/TeamManager.java:315]().
- **Dual Element**: Triggered if 2+ avatars share an element [src/main/java/emu/grasscutter/game/player/TeamManager.java:328-337]().
- **Four Elements**: Triggered if there are 4 unique elements [src/main/java/emu/grasscutter/game/player/TeamManager.java:340-343]().

## Ability and Energy Management

### Ability Control Block

The team itself can possess abilities (e.g., area-wide buffs or level-specific mechanics). These are synchronized via `AbilityControlBlock` [src/main/java/emu/grasscutter/game/player/TeamManager.java:80]().
- **Default Abilities**: Loaded from `GameConstants.DEFAULT_TEAM_ABILITY_STRINGS` [src/main/java/emu/grasscutter/game/player/TeamManager.java:86-88]().
- **Dynamic Abilities**: Added via `teamAbilityEmbryos` for specific scene configurations [src/main/java/emu/grasscutter/game/player/TeamManager.java:101-111]().

### Energy and Elemental Bursts

Character energy is managed via `FightProperty` values on the `Avatar` [src/main/java/emu/grasscutter/game/avatar/Avatar.java:143]().
- **Skill Success**: When `HandlerEvtDoSkillSuccNotify` is received, it triggers `AbilityManager.onSkillStart` [src/main/java/emu/grasscutter/server/packet/recv/HandlerEvtDoSkillSuccNotify.java:20]().
- **Energy Consumption**: If a burst is successful, `EnergyManager` handles the deduction [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:104-106]().
- **Invulnerability**: The `AbilityManager` can set an `abilityInvulnerable` flag during burst animations to prevent damage [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:102]().

## Trial Avatars

Trial avatars are temporary characters granted for specific quests or dungeons.
- **Granting**: Handled by `setupTrialAvatars(boolean save)` [src/main/java/emu/grasscutter/game/player/TeamManager.java:527]().
- **Team Integration**: Trial avatars are stored in `trialAvatars` map and can replace standard team members during the trial period [src/main/java/emu/grasscutter/game/player/TeamManager.java:49]().
- **Cleanup**: When the trial ends, `TeamManager` restores the previous team configuration and character index [src/main/java/emu/grasscutter/game/player/TeamManager.java:52]().

Sources: [src/main/java/emu/grasscutter/game/player/TeamManager.java:44-52](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:607-630]().

## Entity Synchronization Pipeline

When a team is modified or a scene is entered, Grasscutter performs a full synchronization of avatar entities.

```mermaid
sequenceDiagram
    participant TM as TeamManager
    participant S as Scene
    participant P as Player
    
    TM->>TM: updateTeamEntities()
    TM->>S: removeEntity() for old avatars
    TM->>TM: updateTeamResonances()
    TM->>TM: updateTeamProperties()
    TM->>S: addEntity() for current active avatar
    TM->>P: sendPacket(AvatarTeamUpdateNotify)
    TM->>P: sendPacket(AvatarDataNotify)
```

Sources: [src/main/java/emu/grasscutter/game/player/TeamManager.java:364-431]().

---

# Page: Inventory System

# Inventory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/excels/CompoundData.java
- src/main/java/emu/grasscutter/data/excels/CookRecipeData.java
- src/main/java/emu/grasscutter/data/excels/ForgeData.java
- src/main/java/emu/grasscutter/data/excels/ItemData.java
- src/main/java/emu/grasscutter/game/activity/ActivityManager.java
- src/main/java/emu/grasscutter/game/combine/CombineManger.java
- src/main/java/emu/grasscutter/game/drop/DropSystem.java
- src/main/java/emu/grasscutter/game/expedition/ExpeditionSystem.java
- src/main/java/emu/grasscutter/game/inventory/GameItem.java
- src/main/java/emu/grasscutter/game/inventory/Inventory.java
- src/main/java/emu/grasscutter/game/managers/FurnitureManager.java
- src/main/java/emu/grasscutter/game/managers/cooking/CookingCompoundManager.java
- src/main/java/emu/grasscutter/game/managers/cooking/CookingManager.java
- src/main/java/emu/grasscutter/game/managers/energy/EnergyManager.java
- src/main/java/emu/grasscutter/game/managers/forging/ActiveForgeData.java
- src/main/java/emu/grasscutter/game/managers/forging/ForgingManager.java
- src/main/java/emu/grasscutter/game/quest/GameMainQuest.java
- src/main/java/emu/grasscutter/game/quest/GameQuest.java
- src/main/java/emu/grasscutter/game/quest/QuestManager.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionItemGivingFinished.java
- src/main/java/emu/grasscutter/game/quest/content/ContentFinishItemGiving.java
- src/main/java/emu/grasscutter/game/shop/ShopInfo.java
- src/main/java/emu/grasscutter/game/shop/ShopLimit.java
- src/main/java/emu/grasscutter/game/shop/ShopSystem.java
- src/main/java/emu/grasscutter/game/systems/InventorySystem.java
- src/main/java/emu/grasscutter/game/tower/TowerSystem.java
- src/main/java/emu/grasscutter/game/world/WorldDataSystem.java
- src/main/java/emu/grasscutter/server/event/player/PlayerForgeItemEvent.java
- src/main/java/emu/grasscutter/server/event/player/PlayerLevelAvatarEvent.java
- src/main/java/emu/grasscutter/server/event/player/PlayerLevelItemEvent.java
- src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerBuyGoodsReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerForgeGetQueueDataReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerForgeQueueManipulateReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerForgeStartReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketCompoundDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketCookDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDestroyMaterialRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketForgeDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketForgeGetQueueDataRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketForgeQueueManipulateRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketForgeStartRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetCompoundDataRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetShopRsp.java

</details>



The Inventory System is responsible for managing all items owned by a player in Grasscutter. This includes tracking item quantities, adding and removing items, handling virtual currencies, and managing equipment for avatars (characters). The system also supports shop interactions, forging, and persistence through the database.

## Inventory Architecture

The inventory system is designed around several key components that work together to manage a player's items efficiently.

Title: Inventory Class Relationships
```mermaid
classDiagram
    direction TB
    class Inventory {
        -Long2ObjectMap~GameItem~ store
        -Int2ObjectMap~InventoryTab~ inventoryTypes
        +addItem(int itemId, int count)
        +removeItem(long guid, int count)
        +getItemByGuid(long id)
        +getItemById(int itemId)
        +payItems(List~ItemParamData~ costs)
        +loadFromDatabase()
    }
    
    class GameItem {
        -long guid
        -int itemId
        -int count
        -ItemData itemData
        -boolean locked
        -int level
        +getItemType()
        +save()
        +toProto()
    }
    
    class InventoryTab {
        <<interface>>
        +getSize()
        +getMaxCapacity()
        +getItemById(int itemId)
        +onAddItem(GameItem item)
        +onRemoveItem(GameItem item)
    }
    
    class EquipInventoryTab {
        +getItemById(int itemId)
    }
    
    class MaterialInventoryTab {
        +getItemById(int itemId)
    }
    
    class Player {
        +getInventory()
        +getAvatars()
        +getQuestManager()
    }
    
    Player "1" --> "1" Inventory
    Inventory "1" *-- "*" GameItem : contains
    Inventory "1" *-- "*" InventoryTab : organizes by type
    InventoryTab <|-- EquipInventoryTab
    InventoryTab <|-- MaterialInventoryTab
    GameItem --> ItemData : references
```
**Sources:** [src/main/java/emu/grasscutter/game/inventory/Inventory.java:25-42](), [src/main/java/emu/grasscutter/game/inventory/GameItem.java:29-138]()

### Core Components

1.  **Inventory Class** (`Inventory.java`)
    *   Extends `BasePlayerManager` to provide player-specific functionality. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:25-25]()
    *   Maintains `store` (GUID to `GameItem`) and `inventoryTypes` (ItemType to `InventoryTab`). [src/main/java/emu/grasscutter/game/inventory/Inventory.java:26-27]()
    *   Handles high-level item logic like `payItems` for multi-item transactions. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:448-468]()
2.  **GameItem Class** (`GameItem.java`)
    *   Represents a single item or stack in the inventory. [src/main/java/emu/grasscutter/game/inventory/GameItem.java:29-35]()
    *   Contains item metadata: ID, count, level, refinement, and artifact stats. [src/main/java/emu/grasscutter/game/inventory/GameItem.java:40-75]()
    *   Handles special properties for equipment (weapons and relics). [src/main/java/emu/grasscutter/game/inventory/GameItem.java:150-180]()
3.  **InventoryTab Interface**
    *   Organizes items by type and enforces capacity limits defined in `Configuration.INVENTORY_LIMITS`. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:35-41]()
    *   `EquipInventoryTab`: Specialized for non-stackable items (Weapons/Relics). [src/main/java/emu/grasscutter/game/inventory/EquipInventoryTab.java:11-15]()
    *   `MaterialInventoryTab`: Specialized for stackable items (Materials/Furniture). [src/main/java/emu/grasscutter/game/inventory/MaterialInventoryTab.java:11-15]()

### Item Type System

Items are categorized by `ItemType`, which determines the specific `InventoryTab` they reside in. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:35-42]()

Title: Item Categorization Flow
```mermaid
flowchart TD
    subgraph "Item Types (ItemType)"
        ITEM_NONE["ITEM_NONE"] 
        ITEM_VIRTUAL["ITEM_VIRTUAL\n(Currencies, XP)"]
        ITEM_MATERIAL["ITEM_MATERIAL\n(Quest Items, Materials)"]
        ITEM_WEAPON["ITEM_WEAPON"]
        ITEM_RELIQUARY["ITEM_RELIQUARY\n(Artifacts)"]
        ITEM_FURNITURE["ITEM_FURNITURE\n(Housing Items)"]
    end
    
    subgraph "Special Handling Logic"
        VirtualItems["Virtual Items (addVirtualItem)\n- Primogems (201)\n- Mora (202)\n- Resin (106)"]
        Equipment["Equipment Tabs\n- Weapons\n- Relics"]
        Materials["Material Tabs\n- Materials\n- Furniture"]
    end
    
    ITEM_VIRTUAL --> VirtualItems
    ITEM_WEAPON --> Equipment
    ITEM_RELIQUARY --> Equipment
    ITEM_MATERIAL --> Materials
    ITEM_FURNITURE --> Materials
```
**Sources:** [src/main/java/emu/grasscutter/game/inventory/Inventory.java:35-42](), [src/main/java/emu/grasscutter/game/inventory/Inventory.java:369-405]()

## Item Management

### Adding Items

Adding items involves checking if the item is "Virtual" (currency/XP) or a physical object. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:214-240]()

Title: Item Addition Sequence
```mermaid
sequenceDiagram
    participant P as Player
    participant I as Inventory
    participant S as InventorySystem
    participant DB as Database
    
    P->>I: addItem(itemId, count)
    I->>I: getItemData(itemId)
    alt is Virtual Item?
        I->>I: addVirtualItem(itemId, count)
    else is Physical Item?
        I->>I: putItem(GameItem)
        I->>DB: save()
        I->>P: sendPacket(PacketStoreItemChangeNotify)
        I->>S: triggerAddItemEvents(item)
    end
```
**Sources:** [src/main/java/emu/grasscutter/game/inventory/Inventory.java:214-367](), [src/main/java/emu/grasscutter/game/systems/InventorySystem.java:25-52]()

### Virtual Items (Currencies/XP)

Virtual items are handled via `addVirtualItem` and are not stored in `InventoryTab`. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:369-370]()

| Item ID | Name | Target Field/System |
| :--- | :--- | :--- |
| 101 | Character EXP | `Avatar.setExp()` |
| 102 | Adventure EXP | `Player.setExp()` |
| 106 | Resin | `Player.setResin()` |
| 201 | Primogem | `Player.setPrimogems()` |
| 202 | Mora | `Player.setMora()` |
| 203 | Genesis Crystal | `Player.setGenesisCrystals()` |

**Sources:** [src/main/java/emu/grasscutter/game/inventory/Inventory.java:371-405]()

## Subsystems and Interactions

### Shop System
The shop system uses `Inventory.payItems` to deduct costs (Mora, Primogems, or Materials) and `Inventory.addItem` to deliver goods. [src/main/java/emu/grasscutter/server/packet/recv/HandlerBuyGoodsReq.java:56-68]()

### Forging and Cooking
*   **Forging**: `ForgingManager` handles the creation of items over time. It consumes materials via `Inventory.payItems` when a forge starts. [src/main/java/emu/grasscutter/game/managers/forging/ForgingManager.java:135-136]()
*   **Cooking**: `CookingManager` handles recipe processing and item production. [src/main/java/emu/grasscutter/game/managers/cooking/CookingManager.java:1-50]()

### Item Giving (Quests)
Quest-related item hand-ins are processed in `HandlerItemGivingReq`. It validates items against `GivingData` and can remove items if the quest configuration specifies `isRemoveItem`. [src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java:46-48]()

### Energy System
The `EnergyManager` generates "Elemental Balls" (items 2017-2024) during combat. These are typically spawned as world entities rather than direct inventory additions. [src/main/java/emu/grasscutter/game/managers/energy/EnergyManager.java:106-115]()

## Database Persistence

Items are persisted in the `items` collection in MongoDB. The `Inventory` class loads these during player initialization. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:644-650]()

Title: Database Persistence Flow
```mermaid
sequenceDiagram
    participant Player
    participant Inventory
    participant DB as MongoDB (Morphia)
    
    Player->>Inventory: loadFromDatabase()
    Inventory->>DB: query(ownerId == player.getUid())
    DB-->>Inventory: List~GameItem~
    loop for each item
        Inventory->>Inventory: putItem(item)
        Note right of Inventory: No DB save on load
    end
    
    Note over Inventory: Item changed (e.g. count)
    Inventory->>DB: item.save()
```
**Sources:** [src/main/java/emu/grasscutter/game/inventory/Inventory.java:644-691](), [src/main/java/emu/grasscutter/game/inventory/GameItem.java:264-270]()

## Key Functions and Classes

| Class/Method | Role |
| :--- | :--- |
| `Inventory.payItems` | Atomic deduction of multiple item types (virtual or physical). [src/main/java/emu/grasscutter/game/inventory/Inventory.java:448-450]() |
| `InventorySystem.upgradeRelic` | Handles artifact leveling logic, Mora cost, and EXP calculation. [src/main/java/emu/grasscutter/game/systems/InventorySystem.java:114-116]() |
| `InventorySystem.lockEquip` | Sets the `locked` state of a weapon or relic to prevent accidental deletion. [src/main/java/emu/grasscutter/game/systems/InventorySystem.java:100-102]() |
| `QuestManager.addGiveItemAction` | Registers a requirement for a player to "give" items for quest progress. [src/main/java/emu/grasscutter/game/quest/QuestManager.java:105-107]() |

**Sources:** [src/main/java/emu/grasscutter/game/inventory/Inventory.java:448-468](), [src/main/java/emu/grasscutter/game/systems/InventorySystem.java:100-165](), [src/main/java/emu/grasscutter/game/quest/QuestManager.java:105-116]()

---

# Page: Quest System

# Quest System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/command/commands/QuestCommand.java
- src/main/java/emu/grasscutter/data/excels/CoopChapterData.java
- src/main/java/emu/grasscutter/data/excels/CoopPointData.java
- src/main/java/emu/grasscutter/data/excels/giving/GivingData.java
- src/main/java/emu/grasscutter/data/excels/giving/GivingGroupData.java
- src/main/java/emu/grasscutter/game/activity/ActivityManager.java
- src/main/java/emu/grasscutter/game/inventory/BagTab.java
- src/main/java/emu/grasscutter/game/inventory/Inventory.java
- src/main/java/emu/grasscutter/game/player/PlayerProgress.java
- src/main/java/emu/grasscutter/game/props/ItemUseAction/ItemUseGainCostume.java
- src/main/java/emu/grasscutter/game/props/ItemUseAction/ItemUseGainFlycloak.java
- src/main/java/emu/grasscutter/game/quest/GameMainQuest.java
- src/main/java/emu/grasscutter/game/quest/GameQuest.java
- src/main/java/emu/grasscutter/game/quest/ItemGiveRecord.java
- src/main/java/emu/grasscutter/game/quest/QuestManager.java
- src/main/java/emu/grasscutter/game/quest/conditions/BaseCondition.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionItemGivingFinished.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionMainCoopStart.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionPlayerLevelEqualGreater.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionStateEqual.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionStateNotEqual.java
- src/main/java/emu/grasscutter/game/quest/content/BaseContent.java
- src/main/java/emu/grasscutter/game/quest/content/ContentAddQuestProgress.java
- src/main/java/emu/grasscutter/game/quest/content/ContentFinishItemGiving.java
- src/main/java/emu/grasscutter/game/quest/content/ContentFinishPlot.java
- src/main/java/emu/grasscutter/game/quest/content/ContentLuaNotify.java
- src/main/java/emu/grasscutter/game/quest/content/ContentNotFinishPlot.java
- src/main/java/emu/grasscutter/game/quest/enums/QuestCond.java
- src/main/java/emu/grasscutter/game/quest/enums/QuestContent.java
- src/main/java/emu/grasscutter/game/quest/enums/QuestExec.java
- src/main/java/emu/grasscutter/game/quest/exec/ExecActiveItemGiving.java
- src/main/java/emu/grasscutter/game/quest/exec/ExecDeactivateItemGiving.java
- src/main/java/emu/grasscutter/game/quest/exec/ExecRandomQuestVar.java
- src/main/java/emu/grasscutter/game/quest/handlers/QuestBaseHandler.java
- src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerCancelCoopTaskReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerNpcTalkReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerPersonalLineAllDataReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerStartCoopPointReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketCancelCoopTaskRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketCoopDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketNpcTalkRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketStartCoopPointRsp.java

</details>



The Quest System is a core component of Grasscutter that manages player quest data, handles quest progression, and controls quest-related events and rewards. This page documents the architecture and functionality of the quest system, including how quests are structured, loaded, tracked, and completed.

## Overview

The Quest System in Grasscutter is designed to track player progression through the game's narrative by managing quest states, conditions, and actions. It works in conjunction with other systems like inventory, player progress, and the world system.

### Code Entity Mapping

The following diagram maps natural language quest concepts to their corresponding code entities within the Grasscutter codebase.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Quest Line / Chapter"]
        B["Quest Objective"]
        C["Quest Tracker"]
        D["Logic Combinator"]
    end

    subgraph "Code Entity Space"
        A1["GameMainQuest"]
        B1["GameQuest"]
        C1["QuestManager"]
        D1["LogicType"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```

Sources: [src/main/java/emu/grasscutter/game/quest/QuestManager.java:25-56](), [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:25-40](), [src/main/java/emu/grasscutter/game/quest/GameQuest.java:24-42]()

### System Architecture

```mermaid
classDiagram
    class QuestManager {
        -Player player
        -Int2ObjectMap~GameMainQuest~ mainQuests
        -List~Integer~ loggedQuests
        +addQuest(QuestData): GameQuest
        +triggerEvent(QuestCond, params): void
        +triggerEvent(QuestContent, params): void
        +queueEvent(QuestCond, params): void
        +queueEvent(QuestContent, params): void
    }
    
    class GameMainQuest {
        -int parentQuestId
        -Map~Integer, GameQuest~ childQuests
        -int[] questVars
        -long[] timeVar
        -ParentQuestState state
        +finish(): void
        +fail(): void
        +rewind(): List~Position~
    }
    
    class GameQuest {
        -int subQuestId
        -QuestState state
        -int[] finishProgressList
        -int[] failProgressList
        +start(): void
        +finish(): void
        +fail(): void
    }
    
    class Player {
        -QuestManager questManager
        -PlayerProgress playerProgress
    }
    
    Player "1" --> "1" QuestManager : has
    QuestManager "1" --> "*" GameMainQuest : manages
    GameMainQuest "1" --> "*" GameQuest : contains
```

Sources: [src/main/java/emu/grasscutter/game/quest/QuestManager.java:25-692](), [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:25-574](), [src/main/java/emu/grasscutter/game/quest/GameQuest.java:24-362]()

## Core Components

### QuestManager
The `QuestManager` class is the main entry point for quest-related operations. Each player has a `QuestManager` instance that:
1. Manages all active and completed quests.
2. Processes quest-related events via a dedicated `eventExecutor` [src/main/java/emu/grasscutter/game/quest/QuestManager.java:35-43]().
3. Handles quest acceptance, progression, and completion.
4. Tracks quest variables and conditions.

The `QuestManager` is responsible for communicating quest updates to the client and ensuring quest state is properly persisted to the database via `DatabaseHelper` [src/main/java/emu/grasscutter/game/quest/QuestManager.java:626-654]().

### Quest Hierarchy
Quests follow a hierarchical structure:

```mermaid
graph TD
    A["GameMainQuest (Parent Quest)"] --> B["GameQuest (Sub-Quest) #1"]
    A --> C["GameQuest (Sub-Quest) #2"]
    A --> D["GameQuest (Sub-Quest) #3"]
    
    subgraph "MainQuest State"
        E["PARENT_QUEST_STATE_NONE"]
        F["PARENT_QUEST_STATE_FINISHED"]
    end
    
    subgraph "SubQuest State"
        G["QUEST_STATE_UNSTARTED"]
        H["QUEST_STATE_UNFINISHED"]
        I["QUEST_STATE_FINISHED"]
        J["QUEST_STATE_FAILED"]
    end
    
    G --> H
    H --> I
    H --> J
```

- **GameMainQuest**: Represents a quest line or chapter containing multiple individual quests [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:44-58]().
- **GameQuest**: Represents a specific task or objective within a quest line [src/main/java/emu/grasscutter/game/quest/GameQuest.java:47-58]().

A `GameMainQuest` is completed when all of its required `GameQuest` instances are finished, or when a child quest with the `finishParent` flag is completed [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:156-170]().

Sources: [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:44-77](), [src/main/java/emu/grasscutter/game/quest/GameQuest.java:47-58]()

## Quest Data and Configuration

Quests are defined in game data files (`QuestData`, `MainQuestData`) specifying acceptance, finish, and fail conditions.

### Quest States
- **UNSTARTED**: Initial state [src/main/java/emu/grasscutter/game/quest/GameQuest.java:52]().
- **UNFINISHED**: Quest accepted and active [src/main/java/emu/grasscutter/game/quest/GameQuest.java:64]().
- **FINISHED**: Objective met [src/main/java/emu/grasscutter/game/quest/GameQuest.java:209]().
- **FAILED**: Objective failed.

Sources: [src/main/java/emu/grasscutter/game/quest/GameQuest.java:60-77](), [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:156-190]()

## Quest Lifecycle

```mermaid
sequenceDiagram
    participant Player
    participant QuestManager
    participant GameMainQuest
    participant GameQuest
    
    Player->>QuestManager: onLogin()
    QuestManager->>QuestManager: enableQuests()
    QuestManager->>QuestManager: loadFromDatabase()
    
    Note over Player,QuestManager: Game Events Trigger Conditions
    
    Player->>QuestManager: triggerEvent(QuestCond)
    QuestManager->>QuestManager: Check for new quests
    QuestManager->>GameMainQuest: Create if needed
    QuestManager->>GameQuest: addQuest()
    GameQuest->>GameQuest: start()
    GameQuest->>Player: PacketQuestListUpdateNotify
    
    Note over Player,GameQuest: Player completes objectives
    
    Player->>QuestManager: triggerEvent(QuestContent)
    QuestManager->>GameMainQuest: tryFinishSubQuests()
    GameMainQuest->>GameQuest: Check finish conditions
    GameQuest->>GameQuest: finish()
    GameQuest->>Player: PacketQuestListUpdateNotify
    
    GameQuest->>GameMainQuest: Check finishParent flag
    GameMainQuest->>GameMainQuest: finish() if needed
    GameMainQuest->>Player: PacketFinishedParentQuestUpdateNotify
```

### Progression and Events
Quest progress is tracked through two types of events:
1. **QuestCond**: Evaluated for quest acceptance [src/main/java/emu/grasscutter/game/quest/QuestManager.java:515-545]().
2. **QuestContent**: Evaluated for objective completion [src/main/java/emu/grasscutter/game/quest/QuestManager.java:493-513]().

Events are queued via `queueEvent` and processed by the `eventExecutor` thread pool to prevent main thread blocking [src/main/java/emu/grasscutter/game/quest/QuestManager.java:35-43]().

Sources: [src/main/java/emu/grasscutter/game/quest/QuestManager.java:476-550](), [src/main/java/emu/grasscutter/game/quest/GameQuest.java:205-267]()

## Quest Variables and Timers

### Quest Variables
`GameMainQuest` maintains a `questVars` array (default size 5) to track specific state values within a quest line [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:52](). Methods like `setQuestVar`, `incQuestVar`, and `decQuestVar` trigger `QuestCond` and `QuestContent` events upon change [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:94-143]().

### Time Variables
`timeVar` tracks in-game time (minutes) for time-dependent quests [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:53-54](). The system uses `QuestManager.checkQuestTimers()` to evaluate these periodically [src/main/java/emu/grasscutter/game/quest/QuestManager.java:324-370]().

Sources: [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:90-143](), [src/main/java/emu/grasscutter/game/quest/QuestManager.java:324-370]()

## Item Giving Workflow

The quest system integrates with the inventory for "Item Giving" tasks.

### Packet and Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant HandlerItemGivingReq
    participant QuestManager
    participant Inventory
    
    Client->>HandlerItemGivingReq: ItemGivingReq (givingId, items)
    HandlerItemGivingReq->>QuestManager: Check if givingId is active
    HandlerItemGivingReq->>Inventory: hasAllItems() / removeItems()
    HandlerItemGivingReq->>Client: PacketItemGivingRsp
    HandlerItemGivingReq->>QuestManager: removeGivingItemAction(givingId)
    HandlerItemGivingReq->>QuestManager: queueEvent(QUEST_CONTENT_FINISH_ITEM_GIVING)
```

- **HandlerItemGivingReq**: Processes `ItemGivingReq` packets, validating items against `GivingData` [src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java:17-115]().
- **Inventory Integration**: Uses `Inventory.hasAllItems()` and `Inventory.removeItems()` to manage quest-required materials [src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java:40-48]().
- **Quest Completion**: Completion of giving triggers `QuestContent.QUEST_CONTENT_FINISH_ITEM_GIVING` [src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java:55]().

Sources: [src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java:14-116](), [src/main/java/emu/grasscutter/game/quest/QuestManager.java:104-160]()

## Quest Rewind and Recovery

The `rewind()` method in `GameMainQuest` allows resetting progress to a safe state, typically the last quest marked with the `isRewind` flag in data [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:236-276](). This resets child quest states and can return the player to a specific `Position`.

Sources: [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:236-276](), [src/main/java/emu/grasscutter/game/quest/GameQuest.java:294-304]()

---

# Page: Mail System

# Mail System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/command/commands/SendMailCommand.java
- src/main/java/emu/grasscutter/game/mail/MailHandler.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerChangeMailStarNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerDelMailReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetMailItemReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerReadMailNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDelMailRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java

</details>



This document describes the mail system in Grasscutter, which allows players to receive messages with optional item attachments. The system supports common mail operations such as reading mail, claiming attachments, starring important messages, and deleting mail.

## Overview

The mail system consists of several components that work together to manage mail for players:

1.  **Mail data structures** - Classes that represent mail messages and their contents.
2.  **Mail management** - API for handling mail operations such as sending, reading, and deleting mail.
3.  **Network communication** - Packets for synchronizing mail state between server and client.
4.  **Admin commands** - Administrative tools for sending mail to players via a multi-stage state machine.

Sources: [src/main/java/emu/grasscutter/game/mail/MailHandler.java:10-107]()

## Mail Data Structure

### Mail Objects and Relationships

```mermaid
classDiagram
    class "Mail" {
        +MailContent mailContent
        +List~MailItem~ itemList
        +long sendTime
        +long expireTime
        +int importance
        +boolean isRead
        +boolean isAttachmentGot
        +int stateValue
        +int ownerUid
        +save()
    }
    
    class "MailContent" {
        +String title
        +String content
        +String sender
    }
    
    class "MailItem" {
        +int itemId
        +int itemCount
        +int itemLevel
    }
    
    "Mail" "1" --> "1" "MailContent"
    "Mail" "1" --> "*" "MailItem"
```

A mail message in Grasscutter is represented by the `Mail` class which contains:
*   `mailContent`: The title, content, and sender of the message [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:36-40]().
*   `itemList`: A list of attached items that can be claimed by the player [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:43-51]().
*   `isRead`: Whether the mail has been read [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:60]().
*   `isAttachmentGot`: Whether the player has claimed the attached items [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:61]().
*   `importance`: Used to mark mail as starred/important (value 1) or normal (value 0) [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:59]().
*   `sendTime` and `expireTime`: Timestamps for when the mail was sent and when it will expire [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:57-58]().

Sources: [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:33-62]()

## Mail Management

### System Architecture

```mermaid
classDiagram
    class "Player" {
        +MailHandler mailHandler
        +getMail(mailId)
        +replaceMailByIndex(id, mail)
        +sendMail(mail)
    }
    
    class "MailHandler" {
        -List~Mail~ mail
        +sendMail(mail)
        +deleteMail(mailId)
        +deleteMail(List~Integer~ mailList)
        +getMailById(index)
        +getMailIndex(mail)
        +replaceMailByIndex(index, mail)
        +loadFromDatabase()
    }
    
    class "DatabaseHelper" {
        +getAllMail(player)
        +getPlayerByUid(uid)
    }
    
    "Player" "1" --> "1" "MailHandler"
    "MailHandler" "1" --> "*" "Mail"
    "MailHandler" --> "DatabaseHelper"
```

The `MailHandler` class manages mail for a player and provides methods for:
*   Sending mail to a player [src/main/java/emu/grasscutter/game/mail/MailHandler.java:25-49]().
*   Deleting mail [src/main/java/emu/grasscutter/game/mail/MailHandler.java:51-80]().
*   Retrieving mail by ID [src/main/java/emu/grasscutter/game/mail/MailHandler.java:82-84]().
*   Loading mail from the database [src/main/java/emu/grasscutter/game/mail/MailHandler.java:100-106]().

Each `Player` instance has a `MailHandler` (extending `BasePlayerManager`) that maintains an in-memory list of mail and handles persistence through database operations [src/main/java/emu/grasscutter/game/mail/MailHandler.java:10-17]().

Sources: 
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:10-107]()
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:19-21]()
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:25-49]()

## Mail Operations

### Sending Mail

```mermaid
sequenceDiagram
    participant "Sender" as Sender
    participant "MailHandler" as MailHandler
    participant "EventSystem" as EventSystem
    participant "Mail" as Mail
    participant "Client" as Client
    
    "Sender"->"MailHandler": sendMail(mail)
    "MailHandler"->"EventSystem": PlayerReceiveMailEvent.call()
    "EventSystem"-->"MailHandler": return (possibly modified) mail
    "MailHandler"->"Mail": setOwnerUid(playerUid)
    "MailHandler"->"Mail": save()
    "MailHandler"->"MailHandler": mail.add(message)
    alt player is online
        "MailHandler"->"Client": send PacketMailChangeNotify
    end
```

When mail is sent to a player:
1.  A `PlayerReceiveMailEvent` is fired, allowing plugins to modify or cancel the mail [src/main/java/emu/grasscutter/game/mail/MailHandler.java:27-30]().
2.  The mail is assigned to the player using `setOwnerUid` [src/main/java/emu/grasscutter/game/mail/MailHandler.java:32]().
3.  The mail is saved to the database via `message.save()` [src/main/java/emu/grasscutter/game/mail/MailHandler.java:33]().
4.  The mail is added to the internal list [src/main/java/emu/grasscutter/game/mail/MailHandler.java:35]().
5.  If the player is online, a `PacketMailChangeNotify` is sent to update the client [src/main/java/emu/grasscutter/game/mail/MailHandler.java:45-46]().

Sources:
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:25-49]()
*   [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:25-74]()

### Reading Mail

When a player reads mail:
1.  The client sends a `ReadMailNotify` packet with a list of mail IDs [src/main/java/emu/grasscutter/server/packet/recv/HandlerReadMailNotify.java:15-16]().
2.  The server sets `isRead = true` for each specified mail [src/main/java/emu/grasscutter/server/packet/recv/HandlerReadMailNotify.java:23]().
3.  The server updates the mail in the player's handler and sends a `PacketMailChangeNotify` [src/main/java/emu/grasscutter/server/packet/recv/HandlerReadMailNotify.java:25-29]().

Sources:
*   [src/main/java/emu/grasscutter/server/packet/recv/HandlerReadMailNotify.java:10-31]()

### Claiming Attachments

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "HandlerGetMailItemReq" as Handler
    participant "PacketGetMailItemRsp" as Response
    participant "Player" as Player
    participant "Inventory" as Inventory
    
    "Client"->"Handler": GetMailItemReq(mailIds)
    "Handler"->"Response": new PacketGetMailItemRsp(player, mailIds)
    "Response"->"Player": getMail(mailId)
    loop for each unclaimed mail
        "Response"->"Inventory": addItem(mailItem, ActionReason.MailAttachment)
        "Response"->"Player": replaceMailByIndex(mailId, message)
    end
    "Response"->"Client": send GetMailItemRsp
    "Response"->"Client": send PacketMailChangeNotify
```

When a player claims mail attachments:
1.  The client sends a `GetMailItemReq` packet [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetMailItemReq.java:14]().
2.  The server processes the request in `PacketGetMailItemRsp`. For each mail that has unclaimed attachments (`!message.isAttachmentGot`):
    *   Items are instantiated and added to the player's inventory with `ActionReason.MailAttachment` [src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java:43]().
    *   The mail is marked as `isAttachmentGot = true` [src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java:46]().
    *   The mail is updated in the player's list and saved [src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java:49-55]().
3.  The server sends `PacketGetMailItemRsp` and `PacketMailChangeNotify` to synchronize state [src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java:62-68]().

Sources:
*   [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetMailItemReq.java:8-17]()
*   [src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java:14-71]()

### Starring Mail

When a player stars or unstars mail:
1.  The client sends a `ChangeMailStarNotify` packet [src/main/java/emu/grasscutter/server/packet/recv/HandlerChangeMailStarNotify.java:15-16]().
2.  The server updates the `importance` field (1 for starred, 0 for unstarred) [src/main/java/emu/grasscutter/server/packet/recv/HandlerChangeMailStarNotify.java:23]().
3.  The server updates the player's mail and notifies the client via `PacketMailChangeNotify` [src/main/java/emu/grasscutter/server/packet/recv/HandlerChangeMailStarNotify.java:25-29]().

Sources:
*   [src/main/java/emu/grasscutter/server/packet/recv/HandlerChangeMailStarNotify.java:10-31]()

### Deleting Mail

When a player deletes mail:
1.  The client sends a `DelMailReq` packet [src/main/java/emu/grasscutter/server/packet/recv/HandlerDelMailReq.java:12]().
2.  The `MailHandler` sets `expireTime = 0`, removes the mail from the in-memory list, and saves the change [src/main/java/emu/grasscutter/game/mail/MailHandler.java:55-57]().
3.  The server sends `PacketDelMailRsp` and `PacketMailChangeNotify` [src/main/java/emu/grasscutter/game/mail/MailHandler.java:78-79]().

Sources:
*   [src/main/java/emu/grasscutter/server/packet/recv/HandlerDelMailReq.java:8-16]()
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:51-80]()
*   [src/main/java/emu/grasscutter/server/packet/send/PacketDelMailRsp.java:8-17]()

## Network Protocol

The mail system uses the following packet types for client-server communication:

| Packet Type | Direction | Purpose |
|-------------|-----------|---------|
| `MailChangeNotify` | Server → Client | Notifies about new/updated/deleted mail |
| `ReadMailNotify` | Client → Server | Marks mail as read |
| `ChangeMailStarNotify` | Client → Server | Stars or unstars mail |
| `GetMailItemReq` | Client → Server | Requests to claim mail attachments |
| `GetMailItemRsp` | Server → Client | Responds with claimed attachments |
| `DelMailReq` | Client → Server | Requests to delete mail |
| `DelMailRsp` | Server → Client | Responds with deleted mail IDs |

Sources:
*   [src/main/java/emu/grasscutter/server/packet/send/PacketMailChangeNotify.java:30]()
*   [src/main/java/emu/grasscutter/server/packet/send/PacketGetMailItemRsp.java:17]()
*   [src/main/java/emu/grasscutter/server/packet/send/PacketDelMailRsp.java:11]()

## Admin Commands

Grasscutter provides a `/sendMail` command to allow administrators to send mail to players. This command implements a multi-stage state machine via the `MailBuilder` internal class to handle interactive mail composition [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:20-28]().

### Command Flow State Machine

```mermaid
flowchart TD
    A["SendMailCommand.execute()"] --> B{"MailBuilder exists?"}
    
    B -->|"No"| C["Stage: Initial (Target)"]
    B -->|"Yes"| G["Process Current Stage"]
    
    C -->|"sendmail all"| D["Set sendToAll = true"]
    C -->|"sendmail <uid>"| E["Set recipient UID"]
    
    G -->|"stop"| H["Remove MailBuilder (Cancel)"]
    G -->|"finish"| I{"Stage == 3?"}
    G -->|"default input"| J["Advance Construction Stage"]
    
    J -->|"Stage 0"| K["Set Title"]
    J -->|"Stage 1"| L["Set Content"]
    J -->|"Stage 2"| M["Set Sender Name"]
    
    I -->|"Yes"| N["Send Mail via player.sendMail()"]
    I -->|"No"| O["Send 'Not finished' message"]
```

The `SendMailCommand` stages:
*   **Initial**: Recipient selection (UID or "all") [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:44-59]().
*   **Stage 0**: Setting the `mailContent.title` [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:119-125]().
*   **Stage 1**: Setting the `mailContent.content` [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:126-132]().
*   **Stage 2**: Setting the `mailContent.sender` [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:133-139]().
*   **Stage 3**: Ready to send via the `finish` keyword [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:78-108]().

Sources:
*   [src/main/java/emu/grasscutter/command/commands/SendMailCommand.java:13-139]()

## Database Integration

Mail data is persisted to the database through the `Mail.save()` method and retrieved via `DatabaseHelper`.
*   **Saving**: Called when mail is sent [src/main/java/emu/grasscutter/game/mail/MailHandler.java:33]() or modified [src/main/java/emu/grasscutter/game/mail/MailHandler.java:93]().
*   **Loading**: `MailHandler.loadFromDatabase()` calls `DatabaseHelper.getAllMail(player)` to populate the player's mail list upon login [src/main/java/emu/grasscutter/game/mail/MailHandler.java:100-106]().

Sources:
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:100-106]()
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:33]()

## Event Integration

The mail system fires a `PlayerReceiveMailEvent` when a player receives mail, allowing plugins to modify or cancel the mail before it's delivered.

```java
PlayerReceiveMailEvent event = new PlayerReceiveMailEvent(this.getPlayer(), message);
event.call();
if (event.isCanceled()) return;
message = event.getMessage();
```

Sources:
*   [src/main/java/emu/grasscutter/game/mail/MailHandler.java:26-30]()

---

# Page: Gacha System

# Gacha System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generated/main/java/emu/grasscutter/net/proto/ForgeQueueDataOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/GetScenePointRspOuterClass.java
- src/main/java/emu/grasscutter/game/gacha/GachaBanner.java
- src/main/java/emu/grasscutter/game/gacha/GachaRecord.java
- src/main/java/emu/grasscutter/game/gacha/GachaSystem.java
- src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java
- src/main/java/emu/grasscutter/game/gacha/PlayerGachaInfo.java
- src/main/java/emu/grasscutter/server/event/player/PlayerSwitchAvatarEvent.java
- src/main/java/emu/grasscutter/server/event/player/PlayerWishEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGachaWishReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetGachaInfoReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDoGachaRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGachaWishRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetGachaInfoRsp.java
- src/main/java/emu/grasscutter/utils/TsvUtils.java
- src/main/resources/defaults/data/Banners.tsj

</details>



This document describes the Gacha System implementation in Grasscutter, which manages the wish banners, banner configurations, pity system, and wish execution mechanics. The Gacha System handles both client requests for wish information and performs the actual wish logic to determine what items players receive.

## System Overview

The Gacha System provides functionalities to:
1. Load and manage banner configurations from TSJ data.
2. Process player wishes (both single and ten pulls) using weighted selection.
3. Calculate item probabilities based on pity and banner-specific rules.
4. Track player pity status and guarantee mechanics via `PlayerGachaBannerInfo`.
5. Record wish history and provide data for the history interface.

### Key Components

The following diagram maps the logical gacha concepts to the internal code entities and data models used by the server.

**Gacha System Code Entity Map**
```mermaid
classDiagram
    GachaSystem "1" --* "many" GachaBanner : manages
    GachaSystem ..> PlayerGachaBannerInfo : updates
    GachaSystem ..> GachaRecord : creates
    Player "1" --* "1" PlayerGachaInfo : owns
    PlayerGachaInfo "1" --* "many" PlayerGachaBannerInfo : tracks
    GachaBanner "1" --* "1" BannerType : categorized by
    
    class GachaSystem {
        -Int2ObjectMap~GachaBanner~ gachaBanners
        +load()
        +doPulls(Player, scheduleId, times)
        +getRandom(int[] array)
    }
    
    class GachaBanner {
        -int gachaType
        -BannerType bannerType
        -int[] rateUpItems4
        -int[] rateUpItems5
        -int[][] weights4
        -int[][] weights5
        -int[] fallbackItems4Pool1
        -int wishMaxProgress
        +getCost(numRolls)
        +onLoad()
    }
    
    class PlayerGachaBannerInfo {
        -int totalPulls
        -int pity5
        -int pity4
        -int failedFeaturedItemPulls
        -int failedChosenItemPulls
        -int wishItemId
        +incPityAll()
    }
    
    class BannerType {
        <<enumeration>>
        STANDARD
        BEGINNER
        CHARACTER
        CHARACTER2
        WEAPON
    }
```

Sources:
[src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:31-42]()
[src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:13-96]()
[src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java:7-20]()
[src/main/java/emu/grasscutter/game/gacha/PlayerGachaInfo.java:6-16]()

## Banner Configuration

Banners are loaded from TSJ (Tab-Separated JSON) files located in the resources directory. Each banner configuration defines its visual presentation and internal drop logic.

- **Banner type**: Determines the default weights, costs, and item pools via the `BannerType` enum [src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:51]().
- **Schedule ID**: Unique identifier for the banner instance. If not provided, it is auto-generated starting at 1000 [src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:72]().
- **Gacha Type**: Type code used for network synchronization (e.g., 200 for standard, 301 for character event) [src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:37]().
- **Item Pools**: Lists of rate-up items and fallback item pools for different rarities [src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:48-63]().
- **Weight tables**: Multi-dimensional arrays defining probability distributions at different pity levels [src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:15-19]().

**Data Flow: Banner Loading and Retrieval**
```mermaid
flowchart TD
    A["Banners.tsj"] -->|"DataLoader.loadTableToList"| B["GachaSystem.load()"]
    B -->|"onLoad()"| C["GachaBanner validation"]
    C -->|"Filter disabled/deprecated"| D["gachaBanners Map"]
    E["HandlerGetGachaInfoReq"] -->|"session.getServer().getGachaSystem()"| B
    B -->|"PacketGetGachaInfoRsp"| F["Game Client"]

    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources:
[src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:56-85]()
[src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:108-138]()
[src/main/resources/defaults/data/Banners.tsj:1-3]()
[src/main/java/emu/grasscutter/server/packet/recv/HandlerGetGachaInfoReq.java:11-14]()

### Banner Types and Defaults

The `BannerType` enum provides default values for various banner categories.

| Banner Type | Gacha Type | Default 5★ Weights | Event Chance |
|-------------|------------|--------------------|--------------|
| STANDARD    | 200        | `DEFAULT_WEIGHTS_5` | 50% |
| CHARACTER   | 301        | `DEFAULT_WEIGHTS_5_CHARACTER` | 50% |
| WEAPON      | 302        | `DEFAULT_WEIGHTS_5_WEAPON` | 75% |
| BEGINNER    | 100        | `DEFAULT_WEIGHTS_5` | 50% |

Sources:
[src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:17-19]()
[src/main/resources/defaults/data/Banners.tsj:2-6]()

## Wish Execution Logic

The core wishing logic is handled by `GachaSystem.doPulls`. It manages the transaction lifecycle from currency validation to item generation.

1. **Validation**: Checks if the player has enough inventory space and valid pull counts (1 or 10).
2. **Payment**: Deducts the appropriate cost item (e.g., Intertwined Fate) [src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:140-142]().
3. **Event Dispatch**: Fires `PlayerWishEvent` in a "pre-item" state [src/main/java/emu/grasscutter/server/event/player/PlayerWishEvent.java:19-21]().
4. **Pull Loop**: For each pull:
   - Increments pity counters via `PlayerGachaBannerInfo.incPityAll()` [src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java:113-120]().
   - Determines rarity using `drawRoulette` on weight tables [src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:97-118]().
   - Selects specific items via `doRarePull` or `doFallbackRarePull` [src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:158-164]().
5. **Finalization**: Updates the player's inventory, creates `GachaRecord` entries, and sends `PacketDoGachaRsp` [src/main/java/emu/grasscutter/server/packet/send/PacketDoGachaRsp.java:12-47]().

### Selecting Specific Items

The selection logic incorporates "Epitomized Path" (for weapons) and the "50/50" guarantee for characters.

**Item Selection Logic (doRarePull)**
```mermaid
flowchart TD
    A["Start doRarePull"] --> B{"Is rarity 5 and\nFate Points max?"}
    B -->|"Yes"| C["Select Chosen wishItemId"]
    B -->|"No"| D{"Is guaranteed featured\nor win eventChance?"}
    D -->|"Yes"| E["Select from rateUpItems"]
    D -->|"No"| F["Select from fallback pools"]
    F --> G["Use Pool Balancer\n(pityPool1 vs pityPool2)"]
    G --> H["getRandom(fallbackPool)"]
    H --> I["Update pityPool status"]
    C --> J["Reset Fate Points"]
    E --> K{"Was it the chosen item?"}
    K -->|"Yes"| J
    K -->|"No"| L["Increment Fate Points"]
```

Sources:
[src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:158-201]()
[src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:120-156]()
[src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java:60-111]()

## Pity System Implementation

Pity is tracked per banner category in `PlayerGachaBannerInfo`. The system supports:
- **Soft/Hard Pity**: Controlled by the `weights4` and `weights5` arrays. As the pity counter increases, the index in the weight table shifts to higher probability values [src/main/java/emu/grasscutter/game/gacha/GachaBanner.java:15-19]().
- **Pool Balancing**: Ensures a balance between characters and weapons in mixed pools (like the Standard banner) using `pityPool1` (avatars) and `pityPool2` (weapons) [src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java:13-16]().
- **Guarantees**: Tracks if the last high-rarity drop was a featured item using `failedFeaturedItemPulls` [src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java:11-12]().

Sources:
[src/main/java/emu/grasscutter/game/gacha/PlayerGachaBannerInfo.java:7-20]()
[src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:138-146]()

## Gacha Records and History

Every wish generates a `GachaRecord`. This record includes the item ID, time, and the gacha type. These records are persisted to the database via `DatabaseHelper`.

The server also supports a web-based gacha history interface. The `PacketDoGachaRsp` provides the client with the necessary metadata (like `wishProgress` and `wishItemId`) to display the current state of the banner [src/main/java/emu/grasscutter/server/packet/send/PacketDoGachaRsp.java:40-44]().

Sources:
[src/main/java/emu/grasscutter/game/gacha/GachaRecord.java:8-15]()
[src/main/java/emu/grasscutter/server/packet/send/PacketDoGachaRsp.java:26-38]()
[src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:32-34]()

---

# Page: Game Mechanics

# Game Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/excels/tower/TowerLevelData.java
- src/main/java/emu/grasscutter/game/ability/AbilityManager.java
- src/main/java/emu/grasscutter/game/avatar/Avatar.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java
- src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/factory/KillAndGuardChallengeFactoryHandler.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/GuardTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/InTimeTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/dungeon_results/TowerResult.java
- src/main/java/emu/grasscutter/game/entity/EntityAvatar.java
- src/main/java/emu/grasscutter/game/entity/GameEntity.java
- src/main/java/emu/grasscutter/game/player/TeamManager.java
- src/main/java/emu/grasscutter/game/tower/TowerLevelRecord.java
- src/main/java/emu/grasscutter/game/tower/TowerManager.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTowerLevelStarCondNotify.java

</details>



This page provides an overview of the core gameplay mechanics implemented in Grasscutter. It explains the fundamental systems that drive the gameplay experience, including entity management, combat, team management, and specialized systems like dungeons and the Spiral Abyss.

For more detailed information about specific subsystems, see the following child pages:
- [Ability System](#5.1) — Detailed documentation on character skills, modifiers, and energy.
- [Dungeon and Challenge System](#5.2) — Overview of dungeon logic, world challenges, and the Spiral Abyss.
- [Common Commands](#5.3) — Administrative and gameplay commands for server management.

## Entity System

The entity system forms the foundation of all gameplay. Every object in the game world is represented as an entity inheriting from `GameEntity`.

### Entity Hierarchy

```mermaid
classDiagram
    class GameEntity["GameEntity (Base)"] {
        +int id
        +Scene scene
        +Position position
        +boolean isDead
        +damage(float amount)
        +heal(float amount)
    }
    class EntityAvatar["EntityAvatar (Player)"] {
        +Avatar avatar
        +addEnergy(float amount)
        +clearEnergy(ChangeEnergyReason)
    }
    class EntityMonster["EntityMonster (Enemy)"] {
        +MonsterData monsterData
    }
    class EntityGadget["EntityGadget (Object)"] {
        +int configId
    }

    GameEntity <|-- EntityAvatar
    GameEntity <|-- EntityMonster
    GameEntity <|-- EntityGadget
```

All entities maintain "Fight Properties" (e.g., HP, ATK, DEF) stored in a map. These properties are updated dynamically during combat and ability execution.

Sources: [src/main/java/emu/grasscutter/game/entity/GameEntity.java:22-58](), [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:36-54]()

## Team and Character Management

The `TeamManager` handles character rotation, team composition, and elemental resonances.

### Team Selection Logic
Players can maintain multiple teams. The server tracks the `currentTeamIndex` and `currentCharacterIndex` to manage which `EntityAvatar` is currently active in the `Scene`.

```mermaid
flowchart TD
    A["TeamManager.changeAvatar(guid)"] --> B{"Is already active?"}
    B -- No --> C["Find Avatar by GUID"]
    C --> D["Trigger PlayerSwitchAvatarEvent"]
    D --> E["Update currentCharacterIndex"]
    E --> F["Broadcast SceneTeamUpdateNotify"]
```

### Elemental Resonances
Resonances are calculated in `updateTeamResonances()` based on the elements of the characters in the active team. If a team has 4 different elements, it gains the "Protective Canopy" resonance; otherwise, it checks for pairs of the same element (e.g., Fervent Flames for 2 Pyro).

Sources: [src/main/java/emu/grasscutter/game/player/TeamManager.java:30-43](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:312-347](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:774-809]()

## Combat and Energy

Combat is processed via the `damage()` and `heal()` methods in `GameEntity`.

- **Damage**: Invokes an `EntityDamageEvent` which can be cancelled or modified by the [Ability System](#5.1).
- **Energy**: Managed within `EntityAvatar`. When a burst is cast, `clearEnergy()` is called. Energy is gained via particles or flat bonuses processed through `addEnergy()`.

Sources: [src/main/java/emu/grasscutter/game/entity/GameEntity.java:166-187](), [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:174-239]()

## Dungeon and Challenge Systems

Dungeons are managed by the `DungeonManager`, which tracks completion conditions and rewards.

### Dungeon Lifecycle
1. **Entry**: Handled by `DungeonSystem.handoffDungeon()`.
2. **Challenges**: Many dungeons use `WorldChallenge` to track objectives (e.g., kill X monsters in Y time).
3. **Settlement**: Triggered when `DungeonPassConditionType` is met. The `DungeonSettleListener` (like `TowerDungeonSettleListener`) determines the result and rewards.

### Spiral Abyss (Tower)
The `TowerManager` handles the specific logic for the Spiral Abyss, including floor/level tracking, star calculations, and temporary team selection for the Abyss.

```mermaid
sequenceDiagram
    participant P as Player
    participant TM as TowerManager
    participant DS as DungeonSystem
    participant WC as WorldChallenge

    P->>TM: teamSelect(floor, teams)
    TM->>P: setupTemporaryTeam()
    P->>TM: enterLevel(pointId)
    TM->>DS: handoffDungeon(dungeonId)
    DS->>WC: start()
    WC->>TM: onBegin()
    Note over WC,TM: Challenge Progressing...
    WC->>TM: done()
    TM->>TM: notifyCurLevelRecordChange()
```

Sources: [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:30-77](), [src/main/java/emu/grasscutter/game/tower/TowerManager.java:12-45](), [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:80-96](), [src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java:8-48]()

## System Integration Map

The following diagram maps high-level gameplay concepts to their primary implementing classes in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Combat["Combat & Stats"]
        Skills["Skills & Bursts"]
        Teams["Party Management"]
        Abyss["Spiral Abyss"]
        Instances["Dungeons"]
    end

    subgraph "Code Entity Space"
        GE["GameEntity.java"]
        AM["AbilityManager.java"]
        TMan["TeamManager.java"]
        Tower["TowerManager.java"]
        DMan["DungeonManager.java"]
    end

    Combat --- GE
    Skills --- AM
    Teams --- TMan
    Abyss --- Tower
    Instances --- DMan
```

Sources: [src/main/java/emu/grasscutter/game/entity/GameEntity.java](), [src/main/java/emu/grasscutter/game/ability/AbilityManager.java](), [src/main/java/emu/grasscutter/game/player/TeamManager.java](), [src/main/java/emu/grasscutter/game/tower/TowerManager.java](), [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java]()

---

# Page: Ability System

# Ability System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/binout/AbilityData.java
- src/main/java/emu/grasscutter/data/binout/AbilityModifier.java
- src/main/java/emu/grasscutter/data/binout/config/ConfigLevelEntity.java
- src/main/java/emu/grasscutter/data/binout/config/fields/ConfigCombat.java
- src/main/java/emu/grasscutter/data/binout/config/fields/ConfigCombatSummon.java
- src/main/java/emu/grasscutter/data/common/DynamicFloat.java
- src/main/java/emu/grasscutter/data/server/DropSubfieldMapping.java
- src/main/java/emu/grasscutter/data/server/DropTableExcelConfigData.java
- src/main/java/emu/grasscutter/data/server/SubfieldMapping.java
- src/main/java/emu/grasscutter/game/ability/Ability.java
- src/main/java/emu/grasscutter/game/ability/AbilityLocalIdGenerator.java
- src/main/java/emu/grasscutter/game/ability/AbilityManager.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionCopyGlobalValue.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionGenerateElemBall.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionSetGlobalValue.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionSetGlobalValueToOverrideMap.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionSummon.java
- src/main/java/emu/grasscutter/game/achievement/Achievement.java
- src/main/java/emu/grasscutter/game/achievement/Achievements.java
- src/main/java/emu/grasscutter/game/avatar/Avatar.java
- src/main/java/emu/grasscutter/game/entity/EntityAvatar.java
- src/main/java/emu/grasscutter/game/entity/EntityItem.java
- src/main/java/emu/grasscutter/game/entity/EntityVehicle.java
- src/main/java/emu/grasscutter/game/entity/GameEntity.java
- src/main/java/emu/grasscutter/game/player/TeamManager.java
- src/main/java/emu/grasscutter/game/quest/BargainRecord.java
- src/main/java/emu/grasscutter/scripts/data/ScriptArgs.java
- src/main/java/emu/grasscutter/server/event/player/PlayerFinishDungeonEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientAbilityInitFinishNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetEntityClientDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketClientAbilityInitFinishNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketMonsterSummonTagNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketServerGlobalValueChangeNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketVehicleInteractRsp.java
- src/main/java/emu/grasscutter/utils/JsonAdapters.java
- src/main/java/emu/grasscutter/utils/JsonUtils.java

</details>



The Ability System in Grasscutter is the technical foundation that powers character skills, elemental effects, combat mechanics, and entity interactions. It implements a flexible framework of modifiers, actions, and events that enable complex game behaviors through a data-driven approach.

## System Architecture

The system is managed by the `AbilityManager`, which coordinates the lifecycle of abilities and modifiers across all entities in a world.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Manager["AbilityManager"]
        Entity["GameEntity"]
        AbInstance["Ability"]
        ModController["AbilityModifierController"]
        Handler["AbilityActionHandler / AbilityMixinHandler"]
    end

    subgraph "Natural Language Space"
        Concept1["Ability System Root"]
        Concept2["Entity Instance"]
        Concept3["Active Skill"]
        Concept4["Status Effect / Buff"]
        Concept5["Logic Processor"]
    end

    Concept1 <--> Manager
    Concept2 <--> Entity
    Concept3 <--> AbInstance
    Concept4 <--> ModController
    Concept5 <--> Handler

    Manager -- "manages" --> Entity
    Entity -- "owns" --> AbInstance
    Entity -- "has active" --> ModController
    AbInstance -- "triggers" --> Handler
```

Sources: [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:28-57](), [src/main/java/emu/grasscutter/game/entity/GameEntity.java:47-51]()

## Key Components

### AbilityManager
The `AbilityManager` handles the registration of handlers and the execution of ability-related tasks. It uses an `ExecutorService` (`eventExecutor`) to process ability actions asynchronously, preventing combat logic from blocking the main game loop.

- **Handler Registration**: Uses reflection to find and register `AbilityActionHandler` and `AbilityMixinHandler` implementations annotated with `@AbilityAction` or `@AbilityMixin`. [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:111-140]()
- **Action Execution**: Dispatches `AbilityModifierAction` tasks to the thread pool via `executeAction`. [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:142-161]()

### Ability and AbilityData
An `Ability` instance represents a specific skill or passive effect attached to a `GameEntity`.
- **AbilityData**: The static configuration loaded from resources (BinOutput). [src/main/java/emu/grasscutter/data/binout/AbilityData.java:8-165]()
- **AbilitySpecials**: A map of local variables used for dynamic scaling (e.g., damage multipliers that change with talent levels). [src/main/java/emu/grasscutter/game/ability/Ability.java:21-25]()
- **Embryos**: Used for initial synchronization between client and server via `AbilityControlBlock`. [src/main/java/emu/grasscutter/game/player/TeamManager.java:80-115]()

### AbilityModifier
Modifiers represent status effects (buffs/debuffs). They contain logic for periodic execution (`onThinkInterval`) and event-based triggers.

```mermaid
classDiagram
    class AbilityModifier {
        +State state
        +AbilityModifierAction[] onAdded
        +AbilityModifierAction[] onThinkInterval
        +AbilityModifierAction[] onRemoved
        +DynamicFloat duration
        +DynamicFloat thinkInterval
        +ElementType elementType
    }
    
    class AbilityModifierAction {
        +Type type
        +String modifierName
        +int skillID
        +DynamicFloat amount
    }
    
    AbilityModifier "1" *-- "many" AbilityModifierAction : triggers
```

Sources: [src/main/java/emu/grasscutter/data/binout/AbilityModifier.java:9-50]()

## Elemental Burst Logic

Elemental Bursts require coordination between the `AbilityManager` and `EnergyManager`. The system must verify that a burst successfully fired before consuming energy to prevent "misfires" (e.g., pressing Q while staggered).

1. **Detection**: `AbilityManager` monitors `onPossibleElementalBurst`. [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:64-80]()
2. **Verification**: It checks if the modifier being added matches an `AvatarSkillStart` action or provides specific invincibility states (Resistance ID 11002). [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:83-95]()
3. **Consumption**: Once verified, it calls `EnergyManager.handleEvtDoSkillSuccNotify` to clear the avatar's energy. [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:103-107]()

Sources: [src/main/java/emu/grasscutter/game/ability/AbilityManager.java:64-109](), [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:174-184]()

## Ability-Lua Bridge

The system allows interaction between the Java-based ability system and the Lua scripting engine used for scene logic.
- **Global Values**: Abilities can set "Global Values" on entities using `ActionSetGlobalValue`. These values are synchronized to the client and can be read by Lua scripts to trigger environmental changes. [src/main/java/emu/grasscutter/game/ability/actions/ActionSetGlobalValueToOverrideMap.java:11-50]()
- **Lua Tasks**: The `CallLuaTask` action allows an ability to directly invoke a function in the `SceneScriptManager`. [src/main/java/emu/grasscutter/data/binout/AbilityModifier.java:82]()

## Data Flow: Elemental Particle Generation

The following diagram illustrates the flow of energy generation through the ability system.

```mermaid
sequenceDiagram
    participant Entity as "Entity (Caster)"
    participant AB as "Ability System"
    participant Handler as "ActionGenerateElemBall"
    participant Scene as "Scene"

    Entity->>AB: Trigger Action (GenerateElemBall)
    AB->>Handler: execute(ability, action, data, target)
    Handler->>Handler: Calculate Energy (baseEnergy * ratio)
    Handler->>Handler: Determine count (energy / itemRequiredEnergy)
    loop for each ball
        Handler->>Scene: addEntity(EntityItem)
    end
    Scene-->>Entity: Broadcast PacketEntityAppearNotify
```

Sources: [src/main/java/emu/grasscutter/game/ability/actions/ActionGenerateElemBall.java:16-98]()

## Dynamic Calculations (DynamicFloat)

`DynamicFloat` is a core utility class that allows ability values to be calculated at runtime rather than being static constants. It supports a stack-based operation format for complex formulas.

- **Parsing**: Handled by `DynamicFloatAdapter` during JSON loading. [src/main/java/emu/grasscutter/utils/JsonAdapters.java:16-52]()
- **Resolution**: Can pull values from `AbilitySpecials`, entity properties, or global values. [src/main/java/emu/grasscutter/data/common/DynamicFloat.java:11-142]()

Sources: [src/main/java/emu/grasscutter/utils/JsonAdapters.java:16-52](), [src/main/java/emu/grasscutter/data/common/DynamicFloat.java:11-142]()

---

# Page: Dungeon and Challenge System

# Dungeon and Challenge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/command/commands/EnterDungeonCommand.java
- src/main/java/emu/grasscutter/data/excels/dungeon/DungeonData.java
- src/main/java/emu/grasscutter/data/excels/dungeon/DungeonEntryData.java
- src/main/java/emu/grasscutter/data/excels/tower/TowerLevelData.java
- src/main/java/emu/grasscutter/game/activity/trialavatar/TrialAvatarActivityHandler.java
- src/main/java/emu/grasscutter/game/dungeons/BasicDungeonSettleListener.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonDrop.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonDropEntry.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonSettleListener.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java
- src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/DungeonChallenge.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/factory/KillAndGuardChallengeFactoryHandler.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/factory/KillMonsterCountInTimeIncChallengeFactoryHandler.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/factory/KillMonsterTimeChallengeFactoryHandler.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/GuardTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/InTimeTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/KillMonsterTimeIncTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/dungeon_results/TowerResult.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetChest.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetContent.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetGatherPoint.java
- src/main/java/emu/grasscutter/game/entity/gadget/GadgetWorktop.java
- src/main/java/emu/grasscutter/game/tower/TowerLevelRecord.java
- src/main/java/emu/grasscutter/game/tower/TowerManager.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerDungeonDieOptionReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerDungeonEntryInfoReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerDungeonRestartReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGadgetInteractReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetDungeonEntryExploreConditionReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerPlayerEnterDungeonReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerPlayerQuitDungeonReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketChallengeDataNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDungeonChallengeBeginNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDungeonChallengeFinishNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDungeonEntryToBeExploreNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketDungeonSettleNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGadgetInteractRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetDungeonEntryExploreConditionRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTowerCurLevelRecordChangeNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTowerFloorRecordChangeNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTowerLevelStarCondNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketUnfreezeGroupLimitNotify.java

</details>



The Dungeon and Challenge System in Grasscutter manages the lifecycle of instanced game areas, specific combat objectives (Challenges), and the Spiral Abyss (Tower) progression. It integrates closely with the Scripting system to handle triggers, win/loss conditions, and reward distribution.

## System Architecture

The system is split between the global `DungeonSystem`, which handles entry/exit logic, and the scene-specific `DungeonManager`, which tracks the state of a single active dungeon instance.

### Core Classes and Roles

| Class | Responsibility |
| :--- | :--- |
| `DungeonSystem` | Global manager for dungeon registration, entry requests, and handler mapping. [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:18-21]() |
| `DungeonManager` | Manages a specific `Scene` instance as a dungeon, tracking pass conditions and respawn points. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:30-43]() |
| `WorldChallenge` | Represents a specific objective within a scene (e.g., "Kill 10 enemies in 60s"). [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:19-33]() |
| `TowerManager` | Handles Spiral Abyss specific logic, including floor progression and star calculations. [src/main/java/emu/grasscutter/game/tower/TowerManager.java:12-18]() |

### Code Entity Mapping

The following diagram illustrates how natural language game concepts map to specific code entities within the Grasscutter architecture.

```mermaid
graph TD
    subgraph "Game Concepts"
        D[Dungeon Instance]
        C[Combat Challenge]
        SA[Spiral Abyss]
        PC[Pass Condition]
    end

    subgraph "Code Entity Space"
        D --> DM["DungeonManager (Scene-bound)"]
        C --> WC["WorldChallenge"]
        SA --> TM["TowerManager"]
        PC --> DBH["DungeonBaseHandler / DungeonPassConditionType"]
    end

    DM -->|"references"| DD["DungeonData (Excel)"]
    WC -->|"notifies"| DM
    TM -->|"manages"| DM
    DM -->|"triggers"| DS["DungeonSystem (Global)"]

    Sources: ["src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:30-45", "src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:18-21", "src/main/java/emu/grasscutter/game/tower/TowerManager.java:12-22"]
```

Sources: [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:30-45](), [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:18-21](), [src/main/java/emu/grasscutter/game/tower/TowerManager.java:12-22]()

---

## Dungeon Lifecycle

### 1. Entry and Initialization
Players enter dungeons via `DungeonSystem.enterDungeon`. This function:
1. Loads `DungeonData` from `GameData`. [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:91-92]()
2. Transfers the player to the dungeon's `sceneId`. [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:108]()
3. Instantiates a `DungeonManager` and attaches it to the `Scene`. [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:110]()
4. Adds a `BasicDungeonSettleListener` to handle completion. [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:111]()

### 2. Pass Conditions
Dungeons use `DungeonPassConditionType` to determine success. The `DungeonManager` evaluates these via `triggerEvent`. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:57-68]()
Common conditions include:
* `DUNGEON_COND_KILL_MONSTER`: Triggered when an enemy dies.
* `DUNGEON_COND_FINISH_CHALLENGE`: Triggered when a `WorldChallenge` completes successfully. [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:125-128]()

### 3. Settlement (Settle)
When conditions are met, `finishDungeon()` is called. The system uses `DungeonSettleListener` objects to broadcast results. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:70-77]()
* **Standard Dungeons**: Use `BasicDungeonSettleListener`.
* **Tower (Abyss)**: Use `TowerDungeonSettleListener` to handle star ratings and floor progression. [src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java:8-11]()

Sources: [src/main/java/emu/grasscutter/game/dungeons/DungeonSystem.java:91-115](), [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:57-77](), [src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java:8-11]()

---

## World Challenge System

Challenges are combat or objective-based events within a scene. They are typically started via Lua scripts using `ScriptLib.startChallenge`.

### Challenge Triggers
A `WorldChallenge` uses `ChallengeTrigger` subclasses to monitor state and update the client via `PacketChallengeDataNotify`. [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:27-29]()

| Trigger | Description | Implementation |
| :--- | :--- | :--- |
| `InTimeTrigger` | Manages time limits and fails the challenge if time expires. | [src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/InTimeTrigger.java:6-26]() |
| `GuardTrigger` | Monitors the HP of a specific `EntityGadget` (e.g., a Monolith). | [src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/GuardTrigger.java:7-40]() |
| `KillMonster` | Tracks enemy deaths against a target goal. | [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:174-182]() |

### Data Flow for Challenges

```mermaid
sequenceDiagram
    participant Lua as Lua Script
    participant WC as WorldChallenge
    participant T as ChallengeTrigger
    participant P as Player (Client)

    Lua->>WC: start()
    WC->>P: PacketDungeonChallengeBeginNotify
    WC->>T: onBegin()
    T->>P: PacketChallengeDataNotify (Timer/HP)
    
    Note over WC, T: During Combat
    T->>WC: onCheckTimeout() / onGadgetDamage()
    WC->>WC: fail() or done()
    
    WC->>P: PacketDungeonChallengeFinishNotify
    WC->>Lua: EVENT_CHALLENGE_SUCCESS / FAIL
```

Sources: [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:80-96](), [src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/InTimeTrigger.java:6-26](), [src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/GuardTrigger.java:7-40]()

---

## Spiral Abyss (Tower)

The Spiral Abyss is managed by `TowerManager`. It wraps standard dungeon logic with additional metadata for floors, levels, and star conditions.

### Star Calculation
Star ratings are calculated in `TowerManager.getCurLevelStars()` by checking the `TowerLevelData` conditions (usually time remaining or remaining HP of a guarded entity). [src/main/java/emu/grasscutter/game/tower/TowerManager.java:149-185]()

### Key Progression Functions
* `teamSelect()`: Sets up the temporary teams for the floor. [src/main/java/emu/grasscutter/game/tower/TowerManager.java:82-99]()
* `enterLevel()`: Uses `DungeonSystem.handoffDungeon` to transition into the combat instance. [src/main/java/emu/grasscutter/game/tower/TowerManager.java:110-122]()
* `onTick()`: Monitors the active challenge and notifies the client if star conditions are lost (e.g., timer drops below a threshold). [src/main/java/emu/grasscutter/game/tower/TowerManager.java:46-60]()

Sources: [src/main/java/emu/grasscutter/game/tower/TowerManager.java:82-139](), [src/main/java/emu/grasscutter/game/tower/TowerManager.java:149-185](), [src/main/java/emu/grasscutter/data/excels/tower/TowerLevelData.java:23-27]()

---

## Reward Handling

Dungeon rewards are processed in `DungeonManager.getStatueDrops`. 

1. **Verification**: Checks if the dungeon is successfully finished and if the player has already received rewards. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:128-137]()
2. **Cost Handling**: Deducts Resin or Condensed Resin. Condensed Resin logic specifically checks if the dungeon's base cost is 20. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:164-175]()
3. **Drop Generation**: Uses `DropSystem` to calculate rewards based on the `statueDrop` ID in `DungeonData`. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:144-148]()
4. **Notification**: Sends `PacketGadgetAutoPickDropInfoNotify` to the client. [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:156]()

Sources: [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:127-162](), [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:164-175]()

---

# Page: Common Commands

# Common Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generated/main/java/emu/grasscutter/net/proto/SealBattleBeginNotifyOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/SealBattleProgressNotifyOuterClass.java
- src/main/java/emu/grasscutter/command/CommandHelpers.java
- src/main/java/emu/grasscutter/command/commands/BanCommand.java
- src/main/java/emu/grasscutter/command/commands/ClearCommand.java
- src/main/java/emu/grasscutter/command/commands/CoopCommand.java
- src/main/java/emu/grasscutter/command/commands/GiveCommand.java
- src/main/java/emu/grasscutter/command/commands/InfoCommand.java
- src/main/java/emu/grasscutter/command/commands/KillCharacterCommand.java
- src/main/java/emu/grasscutter/command/commands/ListCommand.java
- src/main/java/emu/grasscutter/command/commands/PermissionCommand.java
- src/main/java/emu/grasscutter/command/commands/PositionCommand.java
- src/main/java/emu/grasscutter/command/commands/ResetConstCommand.java
- src/main/java/emu/grasscutter/command/commands/ResetShopLimitCommand.java
- src/main/java/emu/grasscutter/command/commands/SendMessageCommand.java
- src/main/java/emu/grasscutter/command/commands/SetFetterLevelCommand.java
- src/main/java/emu/grasscutter/command/commands/SetPropCommand.java
- src/main/java/emu/grasscutter/command/commands/SetStatsCommand.java
- src/main/java/emu/grasscutter/command/commands/SpawnCommand.java
- src/main/java/emu/grasscutter/command/commands/TalentCommand.java
- src/main/java/emu/grasscutter/command/commands/TeleportAllCommand.java
- src/main/java/emu/grasscutter/command/commands/TeleportCommand.java
- src/main/java/emu/grasscutter/command/commands/UnBanCommand.java
- src/main/java/emu/grasscutter/command/commands/WeatherCommand.java
- src/main/java/emu/grasscutter/data/excels/BattlePassMissionData.java
- src/main/java/emu/grasscutter/data/excels/RewardPreviewData.java
- src/main/java/emu/grasscutter/data/excels/TalkConfigData.java
- src/main/java/emu/grasscutter/game/HandbookActions.java
- src/main/java/emu/grasscutter/game/ability/actions/ActionHealHP.java
- src/main/java/emu/grasscutter/game/managers/blossom/BlossomActivity.java
- src/main/java/emu/grasscutter/game/props/FightProperty.java
- src/main/java/emu/grasscutter/game/props/PlayerProperty.java
- src/main/java/emu/grasscutter/game/quest/content/ContentCompleteTalk.java
- src/main/java/emu/grasscutter/game/talk/TalkManager.java
- src/main/java/emu/grasscutter/scripts/data/controller/EntityController.java
- src/main/java/emu/grasscutter/server/event/dispatch/QueryAllRegionsEvent.java
- src/main/java/emu/grasscutter/server/event/dispatch/QueryCurrentRegionEvent.java
- src/main/java/emu/grasscutter/server/event/game/ReceivePacketEvent.java
- src/main/java/emu/grasscutter/server/event/player/PlayerNpcTalkEvent.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerQuestCreateEntityReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerPropReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketCardProductRewardNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerEnterSceneInfoNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSceneAreaWeatherNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSetPlayerPropRsp.java
- src/main/java/emu/grasscutter/task/Task.java
- src/main/java/emu/grasscutter/task/TaskHandler.java
- src/main/java/emu/grasscutter/task/TaskMap.java
- src/main/java/emu/grasscutter/task/tasks/MoonCard.java

</details>



This page documents the common administrative and player commands available in Grasscutter. These commands allow server administrators and players to perform various actions in the game, such as giving items, spawning entities, teleporting players, and modifying game states. For information about the underlying command system architecture, see [Command System](#2.2).

## Command Basics

Commands in Grasscutter can be entered in the in-game chat box or in the server console. In-game commands must be prefixed with `/` (e.g., `/help`), while console commands are entered directly without a prefix.

### Command Execution Flow
```mermaid
flowchart TD
    subgraph "Command Execution Flow"
        A["Command Input\n(/command or console)"] --> B["CommandMap.invoke()"]
        B --> C["CommandMap.getHandler()"]
        C --> D["Permission Check\n(Account.hasPermission)"]
        D --> E["CommandHandler.execute()"]
        E --> F["CommandHandler.sendMessage()"]
    end
```

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java:214-337](), [src/main/java/emu/grasscutter/command/CommandHandler.java:10-87]()

## Command Syntax

Most commands follow this general syntax pattern:

```
/command [@targetUID] [args...]
```

- `command`: The command name or alias.
- `@targetUID` (optional): Target a specific player by UID.
- `args`: Command-specific arguments.

You can also set a default target player with `/target [UID]`. This allows you to run multiple commands targeting the same player without specifying the UID each time.

Sources: [src/main/java/emu/grasscutter/command/CommandMap.java:257-272]()

## Administrative Commands

### Give Command
The `GiveCommand` allows administrators to give items, weapons, artifacts, and avatars. It supports bulk giving (e.g., `mats`, `avatars`) and complex artifact generation.

#### Syntax
```
/give [@targetUID] (<itemId>|<avatarId>|all|weapons|mats|avatars) [lv<level>] [r<refinement>] [x<amount>] [c<constellation>] [sl<skilllevel>]
/give [@targetUID] <artifactId> [lv<level>] [x<amount>] [<mainPropId>] [<appendPropId>[,<times>]]...
```

- **Implementation**: Uses `GiveItemParameters` to parse regex-based arguments like `lv`, `r`, and `x`.
- **Avatar Logic**: When giving avatars, it uses `makeAvatar` to set promote levels, constellations, and skill levels [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:48-61]().
- **Artifacts**: Supports custom main properties and sub-stats (append props).

Sources: [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:20-125](), [src/main/java/emu/grasscutter/command/CommandHelpers.java:10-29]()

### Spawn Command
The `SpawnCommand` creates entities in the current scene. It handles Monsters, Gadgets (including vehicles), and Items.

#### Syntax
```
/spawn <monsterId|gadgetId|itemId> [x<amount>] [lv<level>] [ai<aiId>] [maxhp<maxhp>] [hp<hp>] [atk<atk>] [def<def>] [blk<blockId>] [grp<groupId>] [cfg<configId>] [<x> <y> <z>]
```

- **Logic**: It parses position arguments using `CommandHelpers.parsePosition` which supports relative coordinates (`~`) and local offsets (`^`) [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:72-76]().
- **Safety**: Respects `GAME_OPTIONS.sceneEntityLimit` to prevent server lag [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:102-113]().

Sources: [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:20-135](), [src/main/java/emu/grasscutter/command/CommandHelpers.java:70-115]()

### Teleport Command
Teleports a player to specific coordinates or a different scene.

#### Syntax
```
/teleport [@targetUID] <x> <y> <z> [sceneId]
```

- **Execution**: Calls `World.transferPlayerToScene` with `TeleportType.COMMAND` [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java:46-49]().

Sources: [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java:11-66]()

## State Modification Commands

### SetStats Command
Modifies character `FightProperty` values (e.g., HP, ATK, Elemental Bonus).

#### Syntax
```
/setStats [set] <stat> <value>
/setStats (lock|freeze) <stat> [<value>]
/setStats (unlock|unfreeze) <stat>
```

- **Properties**: Supports short names (e.g., `mhp`, `atk`, `def`) and percentage-based values [src/main/java/emu/grasscutter/command/commands/SetStatsCommand.java:39-59]().
- **Persistence**: "Locking" a stat adds it to `Avatar.getFightPropOverrides()`, ensuring the value persists through stat recalculations [src/main/java/emu/grasscutter/command/commands/SetStatsCommand.java:135-138]().

Sources: [src/main/java/emu/grasscutter/command/commands/SetStatsCommand.java:21-158]()

### SetProp Command
Modifies `PlayerProperty` values and pseudo-properties like God Mode or Abyss progress.

#### Syntax
```
/setProp <prop> <value>
```

| PseudoProp | Description | Code Pointer |
|------------|-------------|--------------|
| `worldlevel` | Sets World Level | `targetPlayer.setWorldLevel(value)` |
| `godmode` | Invulnerability | `PseudoProp.GOD_MODE` |
| `nostamina` | Unlimited Stamina | `PseudoProp.UNLIMITED_STAMINA` |
| `abyss` | Unlocks Spiral Abyss floors | `setTowerLevel(sender, targetPlayer, value)` |
| `unlockmap` | Unlocks all map areas | `unlockMap(targetPlayer, value)` |

Sources: [src/main/java/emu/grasscutter/command/commands/SetPropCommand.java:34-135]()

### Talent Command
Directly modifies character skill levels (Normal Attack, Elemental Skill, Burst).

#### Syntax
```
/talent (n|e|q|all) <level>
/talent set <talentId> <level>
```

- **Internal**: Uses `Avatar.setSkillLevel(skillId, newLevel)` and broadcasts updates to the client [src/main/java/emu/grasscutter/command/commands/TalentCommand.java:17-26]().

Sources: [src/main/java/emu/grasscutter/command/commands/TalentCommand.java:11-128]()

## System Entity Mapping

This diagram bridges natural language command concepts to the specific Java classes and data structures that handle them.

```mermaid
graph LR
    subgraph "Natural Language"
        G["Give Item"]
        S["Spawn Monster"]
        T["Teleport"]
        P["Set Property"]
    end

    subgraph "Code Entity Space"
        G --> GiveCommand["GiveCommand.java"]
        S --> SpawnCommand["SpawnCommand.java"]
        T --> TeleportCommand["TeleportCommand.java"]
        P --> SetPropCommand["SetPropCommand.java"]
        
        GiveCommand --> GameItem["GameItem.java"]
        SpawnCommand --> EntityMonster["EntityMonster.java"]
        TeleportCommand --> Scene["Scene.java"]
        SetPropCommand --> PlayerProperty["PlayerProperty.enum"]
    end
```

Sources: [src/main/java/emu/grasscutter/command/commands/GiveCommand.java:30](), [src/main/java/emu/grasscutter/command/commands/SpawnCommand.java:30](), [src/main/java/emu/grasscutter/command/commands/TeleportCommand.java:17](), [src/main/java/emu/grasscutter/command/commands/SetPropCommand.java:19]()

## Utility Commands

### Permission Management
Permissions are managed via the `PermissionCommand`. It interacts directly with the `Account` object.

- **Add**: `account.addPermission(permission)`
- **Remove**: `account.removePermission(permission)`
- **List**: `account.getPermissions()`

Sources: [src/main/java/emu/grasscutter/command/commands/PermissionCommand.java:47-71]()

### Server Information
The `InfoCommand` provides technical details about the server instance.

- **Data Collected**: `BuildConfig.VERSION`, `BuildConfig.GIT_HASH`, player count, and resource status via `Tools.resourcesInfo()` [src/main/java/emu/grasscutter/command/commands/InfoCommand.java:18-22]().

Sources: [src/main/java/emu/grasscutter/command/commands/InfoCommand.java:12-67]()

### Inventory Cleanup
The `ClearCommand` allows selective removal of items.

- **Filters**: Supports filtering by item type (`wp`, `art`, `mat`), level (`lv`), refinement (`r`), and rarity (`*`) [src/main/java/emu/grasscutter/command/commands/ClearCommand.java:14-25]().

Sources: [src/main/java/emu/grasscutter/command/commands/ClearCommand.java:14-101]()

## Command Parameter Reference

Most administrative commands utilize `CommandHelpers` to parse arguments using standardized regex patterns.

| Parameter | Regex Pattern | Example |
|-----------|---------------|---------|
| Level | `l(?:vl?)?(\d+)` | `lv90`, `l90` |
| Amount | `x(\d+)` or `(\d+)x` | `x100`, `5x` |
| Refinement| `r(\d+)` | `r5` |
| Constellation | `c(\d+)` | `c6` |
| Skill Level | `sl(\d+)` | `sl10` |
| HP / MaxHP | `hp(\d+)`, `maxhp(\d+)` | `hp0`, `maxhp10000` |

Sources: [src/main/java/emu/grasscutter/command/CommandHelpers.java:10-28]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/a_bug_report.md
- .github/ISSUE_TEMPLATE/b_feature_request.md
- .github/ISSUE_TEMPLATE/config.yml
- .github/PULL_REQUEST_TEMPLATE.md
- .github/workflows/protect_files.yml
- CONTRIBUTING.md
- plugin-schema.json
- src/main/java/emu/grasscutter/plugin/Plugin.java
- src/main/java/emu/grasscutter/plugin/PluginConfig.java
- src/main/java/emu/grasscutter/plugin/PluginIdentifier.java
- src/main/java/emu/grasscutter/plugin/PluginManager.java
- src/main/java/emu/grasscutter/server/event/Cancellable.java
- src/main/java/emu/grasscutter/server/event/Event.java
- src/main/java/emu/grasscutter/server/event/EventHandler.java
- src/main/java/emu/grasscutter/server/event/HandlerPriority.java

</details>



This guide provides technical resources for developers looking to contribute to the Grasscutter project or extend its functionality via plugins. It covers the core development environment, the plugin architecture, and the contribution workflow.

## Development Environment and Build System

Grasscutter uses the Gradle build system to manage dependencies and automate tasks. The project requires **Java 17** for compilation and execution.

### Key Build Components
- **Gradle**: Handles dependency management and JAR packaging.
- **Protobuf**: Used for network packet serialization; classes are generated during the build process.
- **Git Integration**: The build process includes a task to inject the current Git hash into the server version.
- **CI/CD**: GitHub Actions are utilized for automated building and language linting.

For a deep dive into dependencies like KCP, Morphia, and Netty, see [Build System](#6.2).

Sources: [CONTRIBUTING.md:20-23](), [.github/workflows/protect_files.yml:1-15]()

## Plugin System Architecture

The plugin system allows developers to extend server behavior without modifying the core codebase. It is managed by the `PluginManager` and uses an event-driven architecture.

### Plugin Lifecycle
The `PluginManager` loads JAR files from the `plugins/` directory and manages their lifecycle via the `Plugin` base class.

```mermaid
sequenceDiagram
    participant PM as PluginManager
    participant P as Plugin (Base Class)
    participant E as EventHandler
    
    Note over PM: loadPlugins()
    PM->>P: initializePlugin(identifier, classLoader)
    PM->>P: onLoad()
    
    Note over PM: enablePlugins()
    PM->>P: onEnable()
    P->>E: register(plugin)
    E->>PM: registerListener(handler)
    
    Note over PM: disablePlugins()
    PM->>P: onDisable()
```

### Event Handling
Plugins interact with the server by registering `EventHandler` instances for specific `Event` types. Events can be prioritized and, if they implement `Cancellable`, can be halted by a plugin.

| Class | Role |
|-------|------|
| `PluginManager` | Loads JARs, validates `plugin.json` against `API_VERSION`. |
| `Plugin` | Base class providing `getLogger()`, `getDataFolder()`, and lifecycle hooks. |
| `EventHandler` | Wraps a listener function with `HandlerPriority` and cancellation logic. |
| `Event` | The base object passed to listeners; supports `call()` to trigger execution. |

For implementation details and API versioning, see [Plugin System](#6.3).

Sources: [src/main/java/emu/grasscutter/plugin/PluginManager.java:17-33](), [src/main/java/emu/grasscutter/plugin/Plugin.java:15-21](), [src/main/java/emu/grasscutter/server/event/EventHandler.java:7-21](), [src/main/java/emu/grasscutter/server/event/Event.java:6-31]()

## Localization System

Grasscutter uses a robust localization system based on JSON schema. It supports variable injection and categorized namespaces for messages, commands, and gacha info.

- **Storage**: Languages are stored in `src/main/resources/languages/`.
- **Management**: A `manage_languages.py` tool is provided for maintaining translations.
- **Integration**: Plugins can also register their own localization keys.

For the JSON schema and translation guidelines, see [Localization System](#6.1).

Sources: [src/main/java/emu/grasscutter/plugin/PluginManager.java:3-5](), [plugin-schema.json:1-17]()

## Contribution Guidelines

To maintain code quality and project stability, all contributors must follow these standards:

### Code Standards
- **JVM 17**: Code must run on a standard Java 17 JVM.
- **No Native Code**: JNI and native dependencies are prohibited to ensure cross-platform compatibility.
- **No Foreign Languages**: Directly adding non-Java code (like Kotlin) to the main codebase is prohibited.
- **IP Protection**: Avoid using direct game names, character names, or notable weapon names in the code where possible.

### Pull Request (PR) Process
1. **Target Branch**: PRs must be made against the `development` branch. The `stable` branch is reserved for hotfixes.
2. **Protected Files**: Certain files (e.g., `.github/` workflows, `LICENSE`) are protected and can only be modified by core maintainers.
3. **Documentation**: Update the README and Wiki for any changes to environment variables or interfaces.

```mermaid
graph LR
    subgraph "PR Workflow"
        Fork["Fork Repository"] --> Branch["Create Feature Branch"]
        Branch --> Code["Write Code (Java 17)"]
        Code --> Style["Follow Style Guidelines"]
        Style --> PR["Submit PR to 'development'"]
    end

    subgraph "Code Entity Validation"
        PR --> Workflow[".github/workflows/protect_files.yml"]
        Workflow --> |"Check Files"| Validation{"Is Protected?"}
        Validation --> |"Yes"| Close["Auto-Close PR"]
        Validation --> |"No"| Review["Maintainer Review"]
    end
```

Sources: [CONTRIBUTING.md:1-32](), [.github/workflows/protect_files.yml:1-24](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .gitattributes
- src/main/java/emu/grasscutter/server/event/internal/ServerLogEvent.java
- src/main/java/emu/grasscutter/utils/StartupArguments.java
- src/main/resources/languages/en-US.json
- src/main/resources/languages/es-ES.json
- src/main/resources/languages/fr-FR.json
- src/main/resources/languages/it-IT.json
- src/main/resources/languages/ja-JP.json
- src/main/resources/languages/ko-KR.json
- src/main/resources/languages/pl-PL.json
- src/main/resources/languages/ro-RO.json
- src/main/resources/languages/ru-RU.json
- src/main/resources/languages/zh-CN.json
- src/main/resources/languages/zh-TW.json
- src/main/resources/logback.xml

</details>



The Grasscutter localization system provides a centralized framework for managing multi-language support across the server console, game commands, and player-facing notifications. It utilizes structured JSON files to map internal keys to localized strings with support for dynamic variable injection.

## JSON Schema and Structure

Localization data is stored in `src/main/resources/languages/` using the IETF language tag format (e.g., `en-US.json`, `zh-CN.json`). Each file follows a hierarchical JSON structure divided into functional namespaces.

### Key Namespaces

| Namespace | Purpose |
| :--- | :--- |
| `messages` | System-level logs for the `game`, `dispatch`, and server `status` (startup/shutdown). |
| `commands` | Command metadata including `generic` error messages, `execution` feedback, and specific command descriptions. |
| `gacha` | Text related to the wish system and banner displays. |
| `plugin` | Reserved namespace for external plugins to register their own localized strings. |
| `documentation` | Handbooks and in-game documentation strings. |

Sources: [src/main/resources/languages/en-US.json:1-476](), [src/main/resources/languages/zh-CN.json:1-476]()

### Data Flow Diagram
The following diagram illustrates how the `Language` system bridges the gap between raw JSON resources and the Java execution environment.

```mermaid
graph TD
    subgraph "Resource Space (JSON)"
        EN["en-US.json"]
        ZH["zh-CN.json"]
        RU["ru-RU.json"]
    end

    subgraph "Code Space (Java)"
        Manager["Language Manager"]
        Map["Language Map (Memory)"]
        Translator["Language.get(key)"]
    end

    EN --> Manager
    ZH --> Manager
    RU --> Manager
    Manager --> Map
    
    Map --> Translator
    Translator --> Commands["CommandMap.execute()"]
    Translator --> Logs["Logback Appenders"]
    Translator --> Packets["Server Packets"]
```

Sources: [src/main/resources/languages/en-US.json:1-10](), [src/main/resources/logback.xml:4-8]()

## Variable Injection Patterns

Grasscutter uses standard string formatting patterns to inject dynamic data into localized strings. The most common placeholder is `%s`, which is replaced at runtime using `String.format()`.

| Pattern | Usage Example | Key Reference |
| :--- | :--- | :--- |
| `%s` | Single variable (e.g., Port, Name) | `messages.game.port_bind` |
| `%s:%s` | Multiple ordered variables | `messages.game.address_bind` |
| `%1$s` | Positional arguments (for reordering) | `commands.generic.set_for_to` |

### Example Implementation
In `en-US.json`:
`"address_bind": "Game Server started at %s:%s"` [src/main/resources/languages/en-US.json:4]()

In `ja-JP.json`:
`"address_bind": "ゲーム サーバーが %s:%s で起動しました"` [src/main/resources/languages/ja-JP.json:4]()

## Tooling: manage_languages.py

To maintain consistency across dozens of language files, the project utilizes a Python utility script.

*   **Synchronization**: It compares all language files against the source-of-truth (`en-US.json`).
*   **Missing Keys**: It identifies keys present in English but missing in other translations, often marking them with a prefix (e.g., `🇺🇸`) to indicate they require translation.
*   **Validation**: Ensures JSON syntax is valid before the server attempts to load resources.

Sources: [src/main/resources/languages/ro-RO.json:4-12](), [src/main/resources/languages/pl-PL.json:67-69]()

## Technical Implementation Details

The system is initialized during server startup. The `Language` class loads the configured language from `config.json` and falls back to `en-US` if a key is missing in the target language.

### System Mapping Diagram
This diagram maps the internal localization keys to the specific server components that utilize them.

```mermaid
graph LR
    subgraph "Internal Keys"
        K_GAME["messages.game.*"]
        K_DISP["messages.dispatch.*"]
        K_CMD["commands.generic.*"]
        K_EXEC["commands.execution.*"]
    end

    subgraph "Server Components"
        G_SRV["GameServer.java"]
        D_SRV["DispatchServer.java"]
        C_MAP["CommandMap.java"]
        C_HDL["CommandHandler.java"]
    end

    K_GAME --> G_SRV
    K_DISP --> D_SRV
    K_CMD --> C_MAP
    K_EXEC --> C_HDL
```

Sources: [src/main/resources/languages/en-US.json:2-10](), [src/main/resources/languages/en-US.json:11-50](), [src/main/resources/languages/en-US.json:74-101]()

### Logging Integration
Localization is also integrated with the logging system. Custom appenders like `JLineLogbackAppender` handle the display of localized strings in the server console, supporting ANSI color codes for severity levels.

```xml
<appender name="STDOUT" class="emu.grasscutter.utils.objects.JLineLogbackAppender">
  <encoder>
    <pattern>%d{HH:mm:ss} <%highlight(%level):%gray(%class{0})> %msg%n</pattern>
  </encoder>
</appender>
```
Sources: [src/main/resources/logback.xml:4-8]()

## Adding New Languages

To add a new language to the system:

1.  **File Creation**: Create a new file in `src/main/resources/languages/` following the `xx-XX.json` naming convention.
2.  **Schema Alignment**: Copy the structure of `en-US.json` exactly.
3.  **Translation**: Replace the values. Maintain placeholders like `%s` and escape sequences like `\u001b` (used for console colors).
4.  **Verification**: Run `manage_languages.py` to check for missing keys or structural mismatches.
5.  **Activation**: Change the `language` field in the server's `config.json` or use the `/language` command in-game.

Sources: [src/main/resources/languages/en-US.json:4](), [src/main/resources/languages/zh-TW.json:4]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dockerfile
- build.gradle
- entrypoint.sh
- src/handbook/data/README.md
- src/main/java/emu/grasscutter/Grasscutter.java
- src/main/java/emu/grasscutter/data/DataLoader.java
- src/main/java/emu/grasscutter/data/ResourceLoader.java
- src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java
- src/main/java/emu/grasscutter/tools/Tools.java
- src/main/java/emu/grasscutter/utils/FileUtils.java
- src/main/java/emu/grasscutter/utils/Utils.java

</details>



This document describes the build system used by Grasscutter, explaining how the project is compiled, packaged, and how dependencies are managed. The build system is based on Gradle and includes custom tasks, protocol buffer generation, and CI/CD integration.

## Overview

Grasscutter uses Gradle as its build system with a variety of plugins to support different aspects of the build process. The build system manages dependencies, compiles Java source code, generates protocol buffer code, creates distributable JAR files, and handles other build-related tasks.

```mermaid
flowchart TD
    subgraph "Build System Components"
        gradle["Gradle Build Tool"]
        plugins["Gradle Plugins"]
        dependencies["Dependencies"]
        tasks["Build Tasks"]
        proto["Protocol Buffer Generation"]
        ci["CI/CD Integration"]
    end

    gradle --> plugins
    gradle --> dependencies
    gradle --> tasks
    gradle --> proto
    gradle --> ci

    plugins --> java["Java Plugin"]
    plugins --> application["Application Plugin"]
    plugins --> protobuf["Protobuf Plugin"]
    plugins --> spotless["Spotless Plugin"]
    plugins --> lombok["Lombok Plugin"]
    plugins --> maven["Maven Publishing"]

    tasks --> compileJava["Compile Java"]
    tasks --> generateProto["Generate Protobuf"]
    tasks --> jar["Create JAR"]
    tasks --> test["Run Tests"]
    tasks --> custom["Custom Tasks"]

    custom --> injectGitHash["injectGitHash Task"]
    custom --> generateHandbook["generateHandbook Task"]
```

Sources: [build.gradle:21-35](), [build.gradle:149-152]()

## Gradle Configuration

The project uses Gradle with multiple plugins to support various aspects of the build process.

### Core Plugins

| Plugin | Purpose |
|--------|---------|
| `java` | Adds support for compiling Java source code [build.gradle:22]() |
| `java-library` | Adds API and implementation separation [build.gradle:23]() |
| `application` | Adds support for building a CLI application [build.gradle:24]() |
| `com.google.protobuf` | Enables protobuf code generation [build.gradle:25]() |
| `com.diffplug.spotless` | Provides code formatting and linting [build.gradle:26]() |
| `eclipse`/`idea` | Adds IDE support [build.gradle:28-29]() |
| `maven-publish` | Enables publishing to Maven repositories [build.gradle:31]() |
| `io.freefair.lombok` | Handles Lombok annotation processing [build.gradle:34]() |

### Java Configuration

Grasscutter requires Java 17 for both source compatibility and target compatibility. The project uses UTF-8 encoding for all source files.

```mermaid
graph TD
    subgraph "Java Environment"
        source["sourceCompatibility: VERSION_17"]
        target["targetCompatibility: VERSION_17"]
        encoding["encoding: UTF-8"]
    end
    
    jdk["JDK 17"] --> source
    jdk --> target
```

Sources: [build.gradle:54-58]()

### Project Metadata

The project is defined with the following metadata:

- **Group ID**: `io.grasscutter` [build.gradle:60]()
- **Version**: `1.7.4` [build.gradle:61]()
- **Main Class**: `emu.grasscutter.Grasscutter` [build.gradle:151]()

## Dependencies Management

The build system manages a wide range of dependencies, grouped by functionality. Most dependencies are fetched from Maven Central, while others are bundled in the `lib/` directory.

```mermaid
flowchart TD
    subgraph "Dependency Sources"
        mavenCentral["mavenCentral()"]
        localLib["lib/*.jar"]
    end

    mavenCentral --> dependencies
    localLib --> dependencies

    subgraph "Code Entity Dependencies"
        dependencies --> netty["Netty (Networking)"]
        dependencies --> morphia["Morphia (MongoDB)"]
        dependencies --> luaj["LuaJ (Scripting)"]
        dependencies --> javalin["Javalin (HTTP)"]
        dependencies --> proto["Protobuf (Serialization)"]
    end

    netty --- netty_class["io.netty.handler.codec"]
    morphia --- morphia_class["dev.morphia.Datastore"]
    luaj --- luaj_class["org.luaj.vm2.Globals"]
    javalin --- javalin_class["io.javalin.Javalin"]
```

Sources: [build.gradle:68-143](), [build.gradle:74]()

### Key Dependency Groups

1.  **Networking**: Netty (`netty-common`, `netty-handler`) for KCP/UDP transport and Javalin for the HTTP Dispatch server [build.gradle:89-93](), [build.gradle:122]().
2.  **Database**: Morphia (`morphia-core`) acts as the ODL for MongoDB [build.gradle:108]().
3.  **Serialization**: Google Protobuf for game packets and Gson/Jackson for JSON configuration [build.gradle:95-101]().
4.  **Scripting**: LuaJ (`luaj-jse`) is used by `ScriptLoader` to execute scene scripts [build.gradle:119]().
5.  **Logging**: SLF4J with Logback implementation [build.gradle:79-81]().

## Build Process and Artifacts

### JAR Creation

The `jar` task packages the application into a "fat JAR" containing all runtime dependencies.

- **Archive Name**: `grasscutter.jar` [build.gradle:161]()
- **Main-Class Attribute**: Set to `emu.grasscutter.Grasscutter` in the manifest [build.gradle:158]().
- **Exclusions**: Protocol definitions (`*.proto`) are excluded from the final JAR [build.gradle:155]().
- **Duplicate Strategy**: Uses `DuplicatesStrategy.INCLUDE` to merge dependency resources [build.gradle:172]().

### Protocol Buffer Generation

Grasscutter utilizes the `protobuf-gradle-plugin` to compile `.proto` files located in the `proto/` directory into Java classes.

```mermaid
flowchart LR
    proto_dir["proto/ (*.proto)"]
    gradle_task["generateProto Task"]
    gen_java["src/generated/ (Java)"]

    proto_dir --> gradle_task
    gradle_task --> gen_java
```

Sources: [build.gradle:128](), [build.gradle:25]()

## Custom Build Tasks

### Git Hash Injection (`injectGitHash`)

This task generates `emu.grasscutter.BuildConfig` at build time. It retrieves the current Git commit hash and project version, allowing the server to log its exact build metadata during startup in `Grasscutter.main`.

```java
// Example usage in Grasscutter.java
logger.info(translate("messages.status.version", BuildConfig.VERSION, BuildConfig.GIT_HASH));
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:109](), [build.gradle:318-333]()

### Handbook Generation (`generateHandbook`)

The `generateHandbook` task automates the creation of the GM Handbook.
1.  It checks for Node.js/NPM presence.
2.  It uses data dumped via `Tools.createGmHandbooks`.
3.  It compiles the handbook into `src/main/resources/html/handbook.html`.

Sources: [build.gradle:335-408](), [src/main/java/emu/grasscutter/tools/Tools.java:44-51]()

## CI/CD and Containerization

### GitHub Actions

The project uses a GitHub Actions workflow (`.github/workflows/build.yml`) to automate testing and artifact generation.

- **Triggers**: Pushes to `stable`, `development`, or `unstable` branches, and Pull Requests [build.yml:2-17]().
- **Environment**: Ubuntu Latest with OpenJDK 17 [build.yml:20-28]().
- **Caching**: Caches `~/.gradle/caches` and `~/.gradle/wrapper` to reduce build times [build.yml:29-38]().
- **Optimization**: Skips handbook generation in CI using `-PskipHandbook=1` and downloads a static version instead [build.yml:42-45]().

### Docker Containerization

The project provides a `Dockerfile` and `entrypoint.sh` for containerized deployment.
- **Base Image**: Uses a Java runtime image.
- **Build Stage**: Compiles the project using Gradle.
- **Runtime**: Executes `grasscutter.jar` within the container.

Sources: [Dockerfile:1-30](), [entrypoint.sh:1-10]()

## Build-Related Utility Classes

| Class | Role |
|-------|------|
| `emu.grasscutter.Grasscutter` | Main entry point defined in the build system [Grasscutter.java:92](). |
| `emu.grasscutter.data.ResourceLoader` | Loads resources from the build output and `resources/` folder [ResourceLoader.java:82](). |
| `emu.grasscutter.utils.FileUtils` | Manages paths for `DATA_USER_PATH`, `RESOURCES_PATH`, and `SCRIPTS_PATH` [FileUtils.java:14-20](). |
| `emu.grasscutter.tools.Tools` | Contains logic for generating Gacha mappings and GM Handbooks [Tools.java:44](). |

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:151](), [src/main/java/emu/grasscutter/data/ResourceLoader.java:82](), [src/main/java/emu/grasscutter/utils/FileUtils.java:14-20](), [src/main/java/emu/grasscutter/tools/Tools.java:44]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugin-schema.json
- src/main/java/emu/grasscutter/game/entity/gadget/platform/ConfigRoute.java
- src/main/java/emu/grasscutter/plugin/Plugin.java
- src/main/java/emu/grasscutter/plugin/PluginConfig.java
- src/main/java/emu/grasscutter/plugin/PluginIdentifier.java
- src/main/java/emu/grasscutter/plugin/PluginManager.java
- src/main/java/emu/grasscutter/server/event/Cancellable.java
- src/main/java/emu/grasscutter/server/event/Event.java
- src/main/java/emu/grasscutter/server/event/EventHandler.java
- src/main/java/emu/grasscutter/server/event/HandlerPriority.java
- src/main/java/emu/grasscutter/server/event/game/SendPacketEvent.java
- src/main/java/emu/grasscutter/server/event/game/ServerTickEvent.java
- src/main/java/emu/grasscutter/server/event/internal/ServerStartEvent.java
- src/main/java/emu/grasscutter/server/event/internal/ServerStopEvent.java
- src/main/java/emu/grasscutter/server/scheduler/AsyncServerTask.java
- src/main/java/emu/grasscutter/server/scheduler/ServerTask.java
- src/main/java/emu/grasscutter/server/scheduler/ServerTaskScheduler.java

</details>



The Grasscutter plugin system allows developers to extend server functionality by intercepting events, adding commands, and interacting with the game state. It is built around a centralized `PluginManager` that handles the lifecycle of JAR-based plugins and a robust event-driven architecture.

## Plugin Architecture

The core of the system is the `PluginManager`, which is responsible for scanning the `plugins` directory, resolving dependencies, and dispatching events to registered listeners.

### Plugin Lifecycle
Plugins transition through three main states managed by `PluginManager`:
1.  **Load**: `PluginManager` instantiates the plugin's main class and calls `onLoad()` [src/main/java/emu/grasscutter/plugin/PluginManager.java:134]().
2.  **Enable**: Called after the server has initialized, triggering `onEnable()` [src/main/java/emu/grasscutter/plugin/Plugin.java:126]().
3.  **Disable**: Called during server shutdown, triggering `onDisable()` [src/main/java/emu/grasscutter/plugin/Plugin.java:129]().

### Plugin Discovery and Loading Flow
The `PluginManager` uses a `URLClassLoader` to load classes from JAR files found in the `/plugins` folder [src/main/java/emu/grasscutter/plugin/PluginManager.java:64](). It validates each plugin against a `plugin.json` configuration file.

**Plugin Initialization Sequence**
```mermaid
sequenceDiagram
    participant PM as "PluginManager"
    participant PC as "PluginConfig"
    participant PI as "PluginInstance"
    
    PM->>PM: loadPlugins()
    PM->>PC: loadToClass(fileReader, PluginConfig.class)
    PM->>PM: Check API_VERSION (currently 2)
    PM->>PI: <init> (via reflection)
    PM->>PI: initializePlugin(identifier, classLoader)
    PM->>PI: onLoad()
    Note over PM, PI: Handle dependencies via loadAfter
    PM->>PI: onEnable()
```
Sources: [src/main/java/emu/grasscutter/plugin/PluginManager.java:36-134](), [src/main/java/emu/grasscutter/plugin/Plugin.java:31-50]()

## Plugin Configuration (`plugin.json`)

Every plugin must contain a `plugin.json` file in its root. This file defines metadata and loading requirements. The structure is strictly enforced by a JSON schema.

| Property | Type | Description |
| :--- | :--- | :--- |
| `name` | String | Unique identifier for the plugin. |
| `mainClass` | String | Fully qualified path to the class extending `Plugin`. |
| `api` | Integer | The API version the plugin was built for (must match `PluginManager.API_VERSION`). |
| `loadAfter` | Array | List of plugin names that must be loaded before this one. |

Sources: [plugin-schema.json:12-67](), [src/main/java/emu/grasscutter/plugin/PluginConfig.java:4-10]()

## Event System

The event system allows plugins to react to server actions. Events are categorized under `ServerEvent` and can be internal (lifecycle) or game-related (packets, ticks).

### Event Handling logic
Events are dispatched via `PluginManager.invokeEvent(Event event)` [src/main/java/emu/grasscutter/plugin/PluginManager.java:214](). 

**Code Entity Association: Event Dispatch**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Server Action Occurs"]
        B["Notify Plugins"]
        C["Modify/Cancel Action"]
    end

    subgraph "Code Entity Space"
        A --> E_CALL["Event.call()"]
        E_CALL --> PM_INVOKE["PluginManager.invokeEvent(Event)"]
        PM_INVOKE --> EH_EXEC["EventHandler.getCallback().consume(Event)"]
        EH_EXEC --> E_CANC["Event.isCanceled()"]
    end
```
Sources: [src/main/java/emu/grasscutter/server/event/Event.java:25-30](), [src/main/java/emu/grasscutter/plugin/PluginManager.java:214-230]()

### Handler Priorities
When multiple plugins listen to the same event, the execution order is determined by `HandlerPriority` [src/main/java/emu/grasscutter/server/event/HandlerPriority.java]().

| Priority | Execution Order |
| :--- | :--- |
| `LOWEST` | First to execute. |
| `LOW` | |
| `NORMAL` | Default priority. |
| `HIGH` | |
| `HIGHEST` | Last to execute; has the "final say". |

### Cancellable Events
Events that implement the `Cancellable` interface (e.g., `SendPacketEvent`) can be stopped by calling `event.cancel()` [src/main/java/emu/grasscutter/server/event/Event.java:15-18]().
*   If an event is cancelled, subsequent handlers with `handleCanceled = false` (default) will be skipped [src/main/java/emu/grasscutter/server/event/EventHandler.java:45-56]().
*   The `Event.call()` method returns `false` if the event was cancelled, allowing the server core to abort the operation [src/main/java/emu/grasscutter/server/event/Event.java:29]().

Sources: [src/main/java/emu/grasscutter/server/event/Cancellable.java:1-5](), [src/main/java/emu/grasscutter/server/event/game/SendPacketEvent.java:8]()

## Plugin API and Versioning

### API Versioning
The `PluginManager.API_VERSION` (currently `2`) is a safeguard against breaking changes [src/main/java/emu/grasscutter/plugin/PluginManager.java:23](). If a plugin's `api` value in `plugin.json` does not match the server's version, the server will refuse to load it to prevent crashes [src/main/java/emu/grasscutter/plugin/PluginManager.java:85-93]().

### ServerHelper
The `ServerHelper` class (accessible via `Plugin.getHandle()`) provides a stable API for plugins to interact with server internals like the `GameServer` or `Config` without directly depending on volatile internal classes [src/main/java/emu/grasscutter/plugin/Plugin.java:109-112]().

### Scheduling Tasks
Plugins can schedule synchronous or asynchronous tasks using the server's scheduler via `getServer().getScheduler()`.
*   `ServerTask`: Standard task tied to the server tick [src/main/java/emu/grasscutter/server/scheduler/ServerTask.java:7]().
*   `AsyncServerTask`: Executed in a separate thread pool to avoid blocking the main game loop.

Sources: [src/main/java/emu/grasscutter/plugin/Plugin.java:15-130](), [src/main/java/emu/grasscutter/server/scheduler/ServerTaskScheduler.java]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generated/main/java/emu/grasscutter/net/proto/ForgeQueueDataOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/FriendBriefOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/GetScenePointRspOuterClass.java
- src/main/java/emu/grasscutter/GameConstants.java
- src/main/java/emu/grasscutter/command/commands/AccountCommand.java
- src/main/java/emu/grasscutter/command/commands/KickCommand.java
- src/main/java/emu/grasscutter/command/commands/KillAllCommand.java
- src/main/java/emu/grasscutter/config/ConfigContainer.java
- src/main/java/emu/grasscutter/config/Configuration.java
- src/main/java/emu/grasscutter/data/GameData.java
- src/main/java/emu/grasscutter/database/DatabaseHelper.java
- src/main/java/emu/grasscutter/database/DatabaseManager.java
- src/main/java/emu/grasscutter/game/Account.java
- src/main/java/emu/grasscutter/game/ability/AbilityManager.java
- src/main/java/emu/grasscutter/game/activity/ActivityManager.java
- src/main/java/emu/grasscutter/game/avatar/Avatar.java
- src/main/java/emu/grasscutter/game/entity/EntityAvatar.java
- src/main/java/emu/grasscutter/game/entity/EntityGadget.java
- src/main/java/emu/grasscutter/game/entity/EntityMonster.java
- src/main/java/emu/grasscutter/game/entity/GameEntity.java
- src/main/java/emu/grasscutter/game/friends/FriendsList.java
- src/main/java/emu/grasscutter/game/friends/Friendship.java
- src/main/java/emu/grasscutter/game/friends/PlayerProfile.java
- src/main/java/emu/grasscutter/game/gacha/GachaBanner.java
- src/main/java/emu/grasscutter/game/gacha/GachaSystem.java
- src/main/java/emu/grasscutter/game/inventory/Inventory.java
- src/main/java/emu/grasscutter/game/player/Player.java
- src/main/java/emu/grasscutter/game/player/TeamManager.java
- src/main/java/emu/grasscutter/game/quest/GameMainQuest.java
- src/main/java/emu/grasscutter/game/quest/GameQuest.java
- src/main/java/emu/grasscutter/game/quest/QuestManager.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionItemGivingFinished.java
- src/main/java/emu/grasscutter/game/quest/content/ContentFinishItemGiving.java
- src/main/java/emu/grasscutter/game/world/Scene.java
- src/main/java/emu/grasscutter/scripts/SceneScriptManager.java
- src/main/java/emu/grasscutter/scripts/ScriptLib.java
- src/main/java/emu/grasscutter/server/event/player/PlayerSwitchAvatarEvent.java
- src/main/java/emu/grasscutter/server/event/player/PlayerWishEvent.java
- src/main/java/emu/grasscutter/server/game/GameServer.java
- src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientScriptEventNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerAskFriendListReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetPlayerFriendListRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSetPlayerHeadImageRsp.java
- src/main/java/emu/grasscutter/utils/TsvUtils.java
- src/main/resources/defaults/data/Banners.tsj
- src/main/resources/languages/en-US.json
- src/main/resources/languages/es-ES.json
- src/main/resources/languages/fr-FR.json
- src/main/resources/languages/it-IT.json
- src/main/resources/languages/ja-JP.json
- src/main/resources/languages/ko-KR.json
- src/main/resources/languages/pl-PL.json
- src/main/resources/languages/ro-RO.json
- src/main/resources/languages/ru-RU.json
- src/main/resources/languages/zh-CN.json
- src/main/resources/languages/zh-TW.json

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Grasscutter project. It serves as a reference for onboarding engineers to understand how game mechanics map to specific Java classes and data structures.

## Core Server Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Dispatch** | The HTTP server responsible for account authentication, region list distribution, and directing clients to a Game Server. | `emu.grasscutter.server.dispatch.DispatchServer` |
| **GameServer** | The KCP-based server that handles real-time game logic, world simulation, and player interaction. | [src/main/java/emu/grasscutter/server/game/GameServer.java:55-82]() |
| **Session** | An active network connection between a client and the Game Server, managing packet encryption and state. | `emu.grasscutter.server.game.GameSession` |
| **Packet** | The unit of communication between client and server, typically wrapping a Protobuf message. | [src/main/java/emu/grasscutter/net/packet/BasePacket.java:1-20]() |
| **ExcelData** | Static game data parsed from JSON files (originally converted from game Excel binaries). | [src/main/java/emu/grasscutter/data/GameData.java:83-163]() |
| **BinOutput** | Configuration data for complex systems like abilities, gadgets, and world levels. | [src/main/java/emu/grasscutter/data/GameData.java:64-81]() |

**Sources:** [src/main/java/emu/grasscutter/server/game/GameServer.java:55-131](), [src/main/java/emu/grasscutter/data/GameData.java:1-163]()

---

## World & Entity System

The world is a hierarchical structure managing spatial simulation and game objects.

### Hierarchy Definitions
*   **World**: A container for a group of players in a session (Host + Guests). It manages the "Level Entity" and overall time. [src/main/java/emu/grasscutter/game/world/World.java:1-50]()
*   **Scene**: A specific map instance (e.g., Teyvat, a Domain, or the Serenitea Pot). [src/main/java/emu/grasscutter/game/world/Scene.java:51-84]()
*   **Block**: A large spatial partition within a scene containing multiple Groups. [src/main/java/emu/grasscutter/scripts/data/SceneBlock.java:1-20]()
*   **Group**: The primary unit of script execution. Contains suites of monsters, gadgets, and triggers. [src/main/java/emu/grasscutter/scripts/data/SceneGroup.java:1-30]()
*   **Suite**: A sub-set of entities within a Group that can be loaded or unloaded together via Lua. [src/main/java/emu/grasscutter/game/quest/QuestGroupSuite.java:1-15]()

### Entity Mapping
Entities are objects with a position and ID in a Scene.

| Code Entity | Game Concept | Implementation |
| :--- | :--- | :--- |
| `EntityAvatar` | A player-controlled character. | [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:1-25]() |
| `EntityMonster` | An NPC enemy. | [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:1-25]() |
| `EntityGadget` | Interactive objects (chests, switches, resource nodes). | [src/main/java/emu/grasscutter/game/entity/EntityGadget.java:1-30]() |
| `EntityNPC` | Non-combat characters. | `emu.grasscutter.game.entity.EntityNPC` |

### Code Entity Space: World Hierarchy
This diagram maps the natural language concept of "The Map" to the specific classes managing it.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["The World"]
    B["Map Instance"]
    C["Map Region"]
    D["Interactive Object"]
    end

    subgraph "Code Entity Space"
    World["World Class"]
    Scene["Scene Class"]
    Block["SceneBlock (Data)"]
    Group["SceneGroup (Data)"]
    Entity["GameEntity (Base)"]
    
    World -->|"manages"| Scene
    Scene -->|"loads"| Block
    Block -->|"contains"| Group
    Group -->|"spawns"| Entity
    end

    A -.-> World
    B -.-> Scene
    C -.-> Block
    D -.-> Entity
```

**Sources:** [src/main/java/emu/grasscutter/game/world/Scene.java:51-108](), [src/main/java/emu/grasscutter/game/world/World.java:1-30](), [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37-60]()

---

## Player Systems

### Player
The central object representing an online user. It acts as a facade for various "Managers" that handle specific logic.
[src/main/java/emu/grasscutter/game/player/Player.java:69-150]()

### Avatar vs. Character
*   **Avatar**: The data representation of a character owned by a player (levels, talents, equipment). [src/main/java/emu/grasscutter/game/avatar/Avatar.java:1-30]()
*   **EntityAvatar**: The physical manifestation of an Avatar in a `Scene`. [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:1-25]()

### Inventory & Items
*   **Inventory**: Manages all items (materials, weapons, relics). Uses `InventoryTab` to categorize storage. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:25-42]()
*   **GameItem**: An instance of an item in the inventory, linking to `ItemData`. [src/main/java/emu/grasscutter/game/inventory/GameItem.java:1-20]()
*   **ActionReason**: An enum identifying why an item was added or removed (e.g., Gacha, Quest, Shop). [src/main/java/emu/grasscutter/game/props/ActionReason.java:1-10]()

### Team Management
*   **TeamManager**: Handles team compositions, character switching, and "Team Resonances". [src/main/java/emu/grasscutter/game/player/TeamManager.java:31-63]()
*   **EntityTeam**: A virtual entity that exists in the scene to represent the player's active party for ability synchronization. [src/main/java/emu/grasscutter/game/entity/EntityTeam.java:1-15]()

### Code Entity Space: Player Data Flow
Mapping player actions to the manager classes responsible for them.

```mermaid
graph LR
    subgraph "Action Space"
    Action1["Login / Auth"]
    Action2["Switch Character"]
    Action3["Pick up Item"]
    Action4["Cast Skill"]
    end

    subgraph "Code Entity Space"
    Account["Account Class"]
    TeamMgr["TeamManager"]
    Inv["Inventory"]
    AbilMgr["AbilityManager"]
    Player["Player Class"]

    Player --> TeamMgr
    Player --> Inv
    Player --> AbilMgr
    Account -->|"links to"| Player
    end

    Action1 -.-> Account
    Action2 -.-> TeamMgr
    Action3 -.-> Inv
    Action4 -.-> AbilMgr
```

**Sources:** [src/main/java/emu/grasscutter/game/player/Player.java:136-150](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:143-163](), [src/main/java/emu/grasscutter/game/inventory/Inventory.java:134-153]()

---

## Scripting & Automation

### Lua Integration
Grasscutter uses `LuaJ` to execute original game scripts.
*   **SceneScriptManager**: Manages the Lua state for a specific scene, handling triggers and variables. [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37-75]()
*   **ScriptLib**: The "Bridge" class. It contains the Java implementations of functions called from Lua (e.g., `ScriptLib.spawnMonster`). [src/main/java/emu/grasscutter/scripts/ScriptLib.java:33-110]()
*   **Trigger**: A script-defined condition (e.g., `EVENT_ENTER_REGION`) that executes a Lua callback. [src/main/java/emu/grasscutter/scripts/data/SceneTrigger.java:1-20]()

### Quest System
*   **MainQuest**: The top-level quest container (e.g., Archon Quest Chapter 1). [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:1-30]()
*   **GameQuest**: An individual sub-quest step with specific finish conditions. [src/main/java/emu/grasscutter/game/quest/GameQuest.java:1-30]()
*   **QuestCond**: Conditions required to accept or progress a quest. [src/main/java/emu/grasscutter/game/quest/enums/QuestCond.java:1-15]()
*   **QuestContent**: The actual task to perform (e.g., kill X monsters, talk to NPC). [src/main/java/emu/grasscutter/game/quest/enums/QuestContent.java:1-15]()

**Sources:** [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:134-157](), [src/main/java/emu/grasscutter/scripts/ScriptLib.java:193-200](), [src/main/java/emu/grasscutter/game/player/Player.java:141-142]()

---

## Technical Jargon & Abbreviations

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **UID** | User ID | The unique integer identifying a player in the database and game. |
| **GUID** | Global Unique ID | A unique `long` used to identify a specific instance of an item or entity. |
| **ConfigID** | Configuration ID | The ID assigned to an entity in the Lua scripts/Excel data (not unique across the whole world). |
| **KCP** | KCP Protocol | The reliable UDP protocol used for game traffic. |
| **Proto / Protobuf** | Protocol Buffers | The serialization format used for network packets. |
| **Sots** | SotSManager | System of the Stars (often related to constellation or progression systems). [src/main/java/emu/grasscutter/game/player/Player.java:143]() |
| **Gacha / Wish** | GachaSystem | The "Wish" system for acquiring characters and weapons. [src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:1-40]() |

**Sources:** [src/main/java/emu/grasscutter/game/player/Player.java:70-75](), [src/main/java/emu/grasscutter/server/game/GameServer.java:134-143](), [src/main/java/emu/grasscutter/game/inventory/Inventory.java:77-80]()