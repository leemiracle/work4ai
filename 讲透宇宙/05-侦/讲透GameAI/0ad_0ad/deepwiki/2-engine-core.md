<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 2 Engine Core · fetched 2026-11-12 -->

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/mods/_test.sim/simulation/templates/special/actor.xml
- binaries/data/mods/mod/hwdetect/hwdetect.js
- binaries/data/mods/public/simulation/components/Visibility.js
- binaries/data/mods/public/simulation/components/interfaces/CeasefireManager.js
- binaries/data/mods/public/simulation/components/interfaces/StatisticsTracker.js
- binaries/data/mods/public/simulation/data/cheats/changePhase.json
- binaries/data/mods/public/simulation/data/cheats/researchTechnology.json
- binaries/data/mods/public/simulation/templates/special/actor.xml
- binaries/data/mods/public/simulation/templates/template_gaia.xml
- binaries/data/mods/public/simulation/templates/template_rubble.xml
- binaries/data/mods/public/simulation/templates/template_structure.xml
- binaries/data/mods/public/simulation/templates/template_unit.xml
- binaries/system/readme.txt
- source/graphics/ColladaManager.h
- source/graphics/MapGenerator.cpp
- source/graphics/MapGenerator.h
- source/graphics/MapReader.cpp
- source/graphics/MapReader.h
- source/graphics/MapWriter.cpp
- source/graphics/MapWriter.h
- source/graphics/tests/test_LOSTexture.h
- source/lib/external_libraries/enet.h
- source/lib/file/archive/archive.h
- source/lib/file/common/trace.h
- source/lib/os_path.h
- source/lib/path.cpp
- source/lib/path.h
- source/lib/tests/test_path.h
- source/main.cpp
- source/network/NetMessageSim.cpp
- source/ps/ArchiveBuilder.cpp
- source/ps/ArchiveBuilder.h
- source/ps/CacheLoader.cpp
- source/ps/CacheLoader.h
- source/ps/Game.cpp
- source/ps/Game.h
- source/ps/GameSetup/Config.cpp
- source/ps/GameSetup/Config.h
- source/ps/GameSetup/GameSetup.cpp
- source/ps/GameSetup/GameSetup.h
- source/ps/GameSetup/HWDetect.cpp
- source/ps/TemplateLoader.cpp
- source/ps/TemplateLoader.h
- source/ps/Util.cpp
- source/ps/Util.h
- source/ps/VideoMode.cpp
- source/ps/VideoMode.h
- source/ps/World.cpp
- source/ps/World.h
- source/ps/scripting/JSInterface_VFS.cpp
- source/ps/scripting/JSInterface_VFS.h
- source/scriptinterface/ScriptConversions.cpp
- source/scriptinterface/ScriptInterface.cpp
- source/scriptinterface/ScriptInterface.h
- source/scriptinterface/tests/test_ScriptConversions.h
- source/scriptinterface/tests/test_ScriptInterface.h
- source/simulation2/Simulation2.cpp
- source/simulation2/Simulation2.h
- source/simulation2/components/CCmpAIManager.cpp
- source/simulation2/components/CCmpTemplateManager.cpp
- source/simulation2/components/ICmpTemplateManager.cpp
- source/simulation2/components/ICmpTemplateManager.h
- source/simulation2/components/ICmpVisibility.cpp
- source/simulation2/components/ICmpVisibility.h
- source/simulation2/components/tests/test_Pathfinder.h
- source/simulation2/scripting/EngineScriptConversions.cpp
- source/simulation2/serialization/BinarySerializer.cpp
- source/simulation2/serialization/BinarySerializer.h
- source/simulation2/serialization/DebugSerializer.cpp
- source/simulation2/serialization/DebugSerializer.h
- source/simulation2/serialization/IDeserializer.cpp
- source/simulation2/serialization/IDeserializer.h
- source/simulation2/serialization/ISerializer.cpp
- source/simulation2/serialization/ISerializer.h
- source/simulation2/serialization/SerializedScriptTypes.h
- source/simulation2/serialization/StdDeserializer.cpp
- source/simulation2/serialization/StdDeserializer.h
- source/simulation2/system/ComponentManager.cpp
- source/simulation2/system/ComponentManager.h
- source/simulation2/system/ComponentManagerSerialization.cpp
- source/simulation2/system/ParamNode.cpp
- source/simulation2/system/ParamNode.h
- source/simulation2/tests/test_CmpTemplateManager.h
- source/simulation2/tests/test_ComponentManager.h
- source/simulation2/tests/test_ParamNode.h
- source/simulation2/tests/test_Serializer.h
- source/simulation2/tests/test_Simulation2.h
- source/tools/atlas/GameInterface/Handlers/GraphicsSetupHandlers.cpp

</details>



The Engine Core of 0 A.D. is responsible for initializing, coordinating, and driving the main execution flow of the game engine. It establishes the foundation upon which other game systems operate, including bootstrapping the engine, managing the game loop, initializing subsystems, and providing core services needed by various game systems.

This document focuses on the initialization sequence, core components, and main execution loop of the engine. For information about specific subsystems like the Simulation system, see [Game Simulation](#3), and for rendering details, see [Rendering System](#4).

## Engine Core Architecture

```mermaid
graph TD
    subgraph "Engine Core"
        Main["Main Entry Point"] --> EarlyInit["Early Initialization"]
        EarlyInit --> RunGameOrAtlas["Run Game or Editor"]
        RunGameOrAtlas --> Init["Initialize Systems"]
        RunGameOrAtlas --> MainLoop["Main Loop"]
        
        MainLoop --> PumpEvents["Process Events"]
        MainLoop --> Update["Update Simulation"]
        MainLoop --> Frame["Render Frame"]
        MainLoop --> LimitFPS["Limit Frame Rate"]
        
        Init --> VFSInit["VFS Initialization"]
        Init --> ConfigInit["Config Loading"]
        Init --> ScriptInit["Script Engine Init"]
        Init --> SimInit["Simulation Init"]
    end
    
    subgraph "Core Components"
        ScriptInterface["ScriptInterface"]
        Game["Game"]
        SimContext["SimContext"]
        Simulation2["Simulation2"]
        ComponentManager["ComponentManager"]
        TurnManager["TurnManager"]
    end
    
    Init --> ScriptInterface
    Init --> Game
    SimInit --> Simulation2
    Simulation2 --> ComponentManager
    ComponentManager --> SimContext
    Game --> TurnManager
    TurnManager --> Simulation2
```

Sources: source/main.cpp:60-455, source/ps/GameSetup/GameSetup.cpp:477-613, source/ps/Game.cpp:70-102

## Initialization Sequence

The 0 A.D. engine follows a carefully ordered initialization sequence to ensure all subsystems are properly set up before use.

```mermaid
sequenceDiagram
    participant Main as main()
    participant Early as EarlyInit()
    participant RunGame as RunGameOrAtlas()
    participant InitEngn as Init()
    participant VFS as InitVfs()
    participant Config as CONFIG_Init()
    participant ScriptCtx as ScriptContext
    participant Graphics as InitGraphics()
    participant Game as Game
    participant Sim as Simulation2
    
    Main->>Early: Initialize core systems
    Note over Early: Set main thread<br>Initialize profiler<br>Setup debug filtering
    
    Main->>RunGame: Start game or editor
    RunGame->>VFS: Mount file system directories
    RunGame->>Config: Load configuration
    RunGame->>InitEngn: Initialize engine
    
    InitEngn->>ScriptCtx: Create with 384MB heap
    InitEngn->>ScriptCtx: Load mods
    
    alt Visual Mode
        RunGame->>Graphics: Initialize rendering
        Graphics->>Graphics: Setup GUI
        Graphics->>Graphics: Init input handlers
    end
    
    RunGame->>Game: Create game instance
    Game->>Sim: Create simulation
    Game->>Game: Setup turn manager
    
    RunGame->>RunGame: Enter main loop
```

Sources: source/main.cpp:478-507, source/ps/GameSetup/GameSetup.cpp:519-613, source/ps/Game.cpp:70-118

## Core Components

### Main Entry Point and Early Initialization

The engine starts in `main.cpp` with `EarlyInit()` performing critical setup tasks:
- Setting up the main thread
- Initializing the profiler
- Configuring debug filters
- Setting up thread safety for X11 (on Linux)
- Initializing random number generators

After early initialization, the engine either starts the game or the Atlas editor via `RunGameOrAtlas()`.

Sources: source/main.cpp:477-510, source/ps/GameSetup/GameSetup.cpp:477-510

### Script Engine

The script engine is a fundamental component built around the SpiderMonkey JavaScript engine:

```mermaid
classDiagram
    class ScriptContext {
        +shared_ptr~ScriptContext~ g_ScriptContext
        +CreateContext(contextSize) shared_ptr~ScriptContext~
        +GetGeneralJSContext() JSContext*
        +RegisterRealm(realm)
        +RunJobs()
    }
    
    class ScriptInterface {
        -ScriptInterface_impl* m
        +ScriptInterface(nativeScopeName, debugName, context)
        +LoadGlobalScripts()
        +SetGlobal(name, value)
        +LoadScript(filename, code)
        +ReplaceNondeterministicRNG(rng)
    }
    
    class ScriptRequest {
        +JSContext* cx
        +JS::HandleObject glob
        +JS::HandleObject nativeScope
        +GetScriptInterface() const ScriptInterface&
    }
    
    ScriptInterface *-- ScriptInterface_impl
    ScriptInterface --> ScriptContext : uses
    ScriptRequest --> ScriptInterface : references
```

The script engine provides:
1. **Script Context** - Manages the JavaScript runtime and garbage collection
2. **Script Interface** - Provides compartments/realms for script execution and handles C++/JS value conversions
3. **Script Request** - Acts as a scoped entry point into a specific realm for executing JavaScript code

Sources: source/scriptinterface/ScriptInterface.cpp:52-721, source/ps/GameSetup/GameSetup.cpp:537-547

### Game and Simulation

The `Game` class coordinates the high-level game state, while the `Simulation2` class manages the simulation logic:

```mermaid
classDiagram
    class CGame {
        -CWorld* m_World
        -CSimulation2* m_Simulation2
        -CGameView* m_GameView
        -CTurnManager* m_TurnManager
        -bool m_GameStarted
        -bool m_Paused
        -float m_SimRate
        +Update(deltaRealTime, doInterpolate)
        +ReallyStartGame()
        +StartGame(attribs, savedState)
        +SetTurnManager(turnManager)
    }
    
    class CSimulation2 {
        -CSimulation2Impl* m
        +CSimulation2(unitManager, context, terrain)
        +Update(turnLength, commands)
        +LoadDefaultScripts()
        +ResetState()
        +GetScriptInterface() ScriptInterface&
    }
    
    class CComponentManager {
        -CSimContext m_SimContext
        -ScriptInterface m_ScriptInterface
        +RegisterComponentType(...)
        +LoadScript(path, hotload)
        +QueryInterface(entity, iid)
        +PostMessage(...)
        +BroadcastMessage(...)
    }
    
    class CTurnManager {
        <<interface>>
        +Update(timeElapsed, maxTurns)
        +Interpolate(simFrameLength, realFrameLength)
        +SetPlayerID(player)
    }
    
    CGame *-- CSimulation2
    CGame *-- CTurnManager
    CSimulation2 *-- CComponentManager
```

The `CSimulation2` class is responsible for:
- Managing the component system through `CComponentManager`
- Updating the simulation based on time and commands
- Loading simulation scripts
- Providing interfaces for serialization (save/load)

Sources: source/ps/Game.cpp:70-118, source/simulation2/Simulation2.cpp:52-181

### Component System

The component system is the foundation of the entity architecture:

```mermaid
classDiagram
    class CComponentManager {
        -CSimContext m_SimContext
        -ScriptInterface m_ScriptInterface
        -ComponentTypeMap m_ComponentTypes
        -ComponentsByInterface m_ComponentsByInterface
        +LoadComponentTypes()
        +RegisterComponentType(id, name, ctor)
        +CreateComponentInstance(entity, cid)
        +AddComponent(entity, cid, paramNode)
        +QueryInterface(entity, iid)
    }
    
    class IComponent {
        <<interface>>
        +Init(paramNode)
        +Deinit()
        +HandleMessage(msg)
    }
    
    class CMessage {
        <<interface>>
        +GetType() int
        +GetScriptHandlerName() const char*
        +ToJSVal(rq) JS::Value
    }
    
    CComponentManager --> IComponent : manages
    CComponentManager --> CMessage : routes
```

The component system provides:
- Entity creation and management
- Component type registration and instantiation
- Message routing between components
- Interfaces for script interaction

Sources: source/simulation2/system/ComponentManager.cpp:60-116, source/simulation2/Simulation2.cpp:96-116

## Main Loop

The main game loop is responsible for driving the entire engine:

```mermaid
flowchart TD
    Start(["Start Main Loop"])
    CheckQuit{"Shutdown\nRequested?"}
    ProcessEvents["Process Input Events"]
    ResizeWindow["Handle Window Resize"]
    UpdateNetClient["Update Network Client"]
    UpdateGUI["Update GUI Objects"]
    
    subgraph GameUpdate ["Game Update"]
        CheckUpdateNeeded{"Game Running &\nNot Paused?"}
        UpdateGame["Update Game Simulation"]
        UpdateView["Update Camera & View"]
    end
    
    UpdateXMPP["Process XMPP Messages"]
    UpdateUserReporter["Update User Reporter"]
    UpdateConsole["Update Console"]
    UpdateSound["Process Sound Events"]
    RenderFrame["Render Frame"]
    LimitFPS["Limit Frame Rate"]
    
    Start --> CheckQuit
    CheckQuit -->|No| ProcessEvents
    CheckQuit -->|Yes| End(["End Main Loop"])
    
    ProcessEvents --> ResizeWindow
    ResizeWindow --> UpdateNetClient
    UpdateNetClient --> UpdateGUI
    UpdateGUI --> GameUpdate
    
    CheckUpdateNeeded -->|Yes| UpdateGame
    UpdateGame --> UpdateView
    
    GameUpdate --> UpdateXMPP
    UpdateXMPP --> UpdateUserReporter
    UpdateUserReporter --> UpdateConsole
    UpdateConsole --> UpdateSound
    UpdateSound --> RenderFrame
    RenderFrame --> LimitFPS
    LimitFPS --> CheckQuit
```

In non-visual mode, a simpler loop is used that only processes network events and advances simulation turns.

Sources: source/main.cpp:363-455, source/ps/Game.cpp:394-425

## Configuration System

The configuration system loads settings from multiple sources with increasing precedence:

1. Default config (`config/default.cfg`)
2. System config (`config/local.cfg`) 
3. User config (`config/user.cfg`)
4. Mod config (`config/mod.cfg`)
5. Command-line arguments

Key engine configuration parameters include:
- Graphics settings
- Audio settings
- Input configuration
- Performance options
- Debug and development flags

Sources: source/ps/GameSetup/Config.cpp:99-125, source/ps/GameSetup/GameSetup.cpp:132-175

## Shutdown Sequence

The engine has a systematic shutdown process to ensure resources are properly released:

```mermaid
sequenceDiagram
    participant Main as MainLoop
    participant ShutdownNet as ShutdownNetworkAndUI
    participant ShutdownConfig as ShutdownConfigAndSubsequent
    
    Main->>ShutdownNet: End game & network
    ShutdownNet->>ShutdownNet: Delete game objects
    ShutdownNet->>ShutdownNet: Delete UI
    ShutdownNet->>ShutdownNet: Shutdown renderer
    
    Main->>ShutdownConfig: Final cleanup
    ShutdownConfig->>ShutdownConfig: Shutdown ConfigDB
    ShutdownConfig->>ShutdownConfig: Delete console
    ShutdownConfig->>ShutdownConfig: Reset ScriptContext
    ShutdownConfig->>ShutdownConfig: Free VFS
    ShutdownConfig->>ShutdownConfig: Cleanup profiler
```

Sources: source/ps/GameSetup/GameSetup.cpp:266-411, source/main.cpp:714-721

## Command Line Arguments

The engine supports various command line arguments for controlling startup behavior:

| Argument | Description |
|----------|-------------|
| `-autostart=...` | Load a specific map or scenario instead of showing the main menu |
| `-editor` | Launch Atlas scenario editor instead of the game |
| `-mod=NAME` | Start the game with specific mod(s) enabled |
| `-quickstart` | Load faster (disables audio and some logging) |
| `-conf=key:value` | Override specific configuration values |
| `-xres=N`, `-yres=N` | Set screen resolution |
| `-vsync` | Enable vertical sync |
| `-nosound` | Disable audio system |

Sources: source/ps/GameSetup/Config.cpp:46-96, binaries/system/readme.txt:1-51

## Hardware Detection

During initialization, the engine performs hardware detection to optimize settings:

- CPU detection (cores, features)
- Memory availability
- Graphics capabilities
- Sound device detection

The hardware information is both logged to a system_info.txt file and used to adjust graphics settings.

Sources: source/ps/GameSetup/HWDetect.cpp:182-266

## Automated Tests and Developer Features

The engine has special modes for testing and development:

- Serialization testing (ensures game state can be properly saved/loaded)
- Rejoin testing (verifies multiplayer rejoining works correctly)
- Out-of-sync detection and logging
- Performance profiling

These developer features help ensure engine stability and consistency.

Sources: source/simulation2/Simulation2.cpp:378-484

---

