<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/config/default.cfg
- binaries/data/mods/_test.sim/simulation/templates/special/actor.xml
- binaries/data/mods/mod/hwdetect/hwdetect.js
- binaries/data/mods/public/art/textures/ui/loading/progressbar/progressbar_left.png
- binaries/data/mods/public/art/textures/ui/loading/progressbar/progressbar_middle.png
- binaries/data/mods/public/art/textures/ui/loading/progressbar/progressbar_right.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/experimental.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/formation.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/lag.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/map.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/port.png
- binaries/data/mods/public/globalscripts/Formation.js
- binaries/data/mods/public/globalscripts/Templates.js
- binaries/data/mods/public/gui/common/functions_utility.js
- binaries/data/mods/public/gui/common/gamedescription.js
- binaries/data/mods/public/gui/common/settings.js
- binaries/data/mods/public/gui/common/setup.xml
- binaries/data/mods/public/gui/common/styles.xml
- binaries/data/mods/public/gui/common/tooltips.js
- binaries/data/mods/public/gui/gamesetup/Pages/GameSetupPage/GameSettings/PerPlayer/PlayersPanel.xml
- binaries/data/mods/public/gui/gamesetup/Pages/GameSetupPage/Panels/Chat/ChatMessagesPanel.js
- binaries/data/mods/public/gui/gamesetup/Pages/GameSetupPage/Panels/Chat/ChatPanel.xml
- binaries/data/mods/public/gui/gamesetup/gamesetup.js
- binaries/data/mods/public/gui/gamesetup/gamesetup.xml
- binaries/data/mods/public/gui/gamesetup/styles.xml
- binaries/data/mods/public/gui/loading/loading.js
- binaries/data/mods/public/gui/loading/loading.xml
- binaries/data/mods/public/gui/loading/sprites.xml
- binaries/data/mods/public/gui/loading/styles.xml
- binaries/data/mods/public/gui/lobby/LobbyPage/Chat/ChatMessagesPanel.js
- binaries/data/mods/public/gui/lobby/LobbyPage/Chat/ChatPanel.xml
- binaries/data/mods/public/gui/manual/intro.txt
- binaries/data/mods/public/gui/manual/manual.js
- binaries/data/mods/public/gui/manual/manual.xml
- binaries/data/mods/public/gui/options/options.js
- binaries/data/mods/public/gui/options/options.json
- binaries/data/mods/public/gui/options/options.xml
- binaries/data/mods/public/gui/page_civinfo.xml
- binaries/data/mods/public/gui/page_credits.xml
- binaries/data/mods/public/gui/page_gamesetup.xml
- binaries/data/mods/public/gui/page_gamesetup_mp.xml
- binaries/data/mods/public/gui/page_loadgame.xml
- binaries/data/mods/public/gui/page_loading.xml
- binaries/data/mods/public/gui/page_lobby.xml
- binaries/data/mods/public/gui/page_manual.xml
- binaries/data/mods/public/gui/page_options.xml
- binaries/data/mods/public/gui/page_pregame.xml
- binaries/data/mods/public/gui/page_replaymenu.xml
- binaries/data/mods/public/gui/page_session.xml
- binaries/data/mods/public/gui/page_splashscreen.xml
- binaries/data/mods/public/gui/page_structree.xml
- binaries/data/mods/public/gui/page_summary.xml
- binaries/data/mods/public/gui/pregame/mainmenu.js
- binaries/data/mods/public/gui/pregame/mainmenu.xml
- binaries/data/mods/public/gui/session/AutoFormation.js
- binaries/data/mods/public/gui/session/diplomacy/DiplomacyDialog.js
- binaries/data/mods/public/gui/session/diplomacy/DiplomacyDialogColorsButton.js
- binaries/data/mods/public/gui/session/hotkeys/misc.xml
- binaries/data/mods/public/gui/session/input.js
- binaries/data/mods/public/gui/session/messages.js
- binaries/data/mods/public/gui/session/minimap/MiniMap.js
- binaries/data/mods/public/gui/session/minimap/MiniMap.xml
- binaries/data/mods/public/gui/session/minimap/MiniMapDiplomacyColorsButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMapFlareButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMapIdleWorkerButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMapPanel.js
- binaries/data/mods/public/gui/session/selection_details.js
- binaries/data/mods/public/gui/session/selection_panels.js
- binaries/data/mods/public/gui/session/selection_panels_helpers.js
- binaries/data/mods/public/gui/session/selection_panels_middle/single_details_area.xml
- binaries/data/mods/public/gui/session/session.js
- binaries/data/mods/public/gui/session/session.xml
- binaries/data/mods/public/gui/session/unit_actions.js
- binaries/data/mods/public/gui/session/unit_commands.js
- binaries/data/mods/public/gui/splashscreen/setup.xml
- binaries/data/mods/public/gui/splashscreen/splashscreen.js
- binaries/data/mods/public/gui/splashscreen/splashscreen.txt
- binaries/data/mods/public/gui/splashscreen/splashscreen.xml
- binaries/data/mods/public/gui/summary/counters.js
- binaries/data/mods/public/gui/summary/layout.js
- binaries/data/mods/public/gui/summary/summary.js
- binaries/data/mods/public/gui/summary/summary.xml
- binaries/data/mods/public/simulation/ai/common-api/entity.js
- binaries/data/mods/public/simulation/ai/common-api/entitycollection.js
- binaries/data/mods/public/simulation/ai/common-api/filters.js
- binaries/data/mods/public/simulation/ai/common-api/gamestate.js
- binaries/data/mods/public/simulation/ai/common-api/map-module.js
- binaries/data/mods/public/simulation/ai/common-api/shared.js
- binaries/data/mods/public/simulation/ai/common-api/terrain-analysis.js
- binaries/data/mods/public/simulation/ai/petra/_petrabot.js
- binaries/data/mods/public/simulation/ai/petra/attackManager.js
- binaries/data/mods/public/simulation/ai/petra/attackPlan.js
- binaries/data/mods/public/simulation/ai/petra/baseManager.js
- binaries/data/mods/public/simulation/ai/petra/chatHelper.js
- binaries/data/mods/public/simulation/ai/petra/config.js
- binaries/data/mods/public/simulation/ai/petra/defenseArmy.js
- binaries/data/mods/public/simulation/ai/petra/defenseManager.js
- binaries/data/mods/public/simulation/ai/petra/diplomacyManager.js
- binaries/data/mods/public/simulation/ai/petra/entityExtend.js
- binaries/data/mods/public/simulation/ai/petra/garrisonManager.js
- binaries/data/mods/public/simulation/ai/petra/headquarters.js
- binaries/data/mods/public/simulation/ai/petra/mapModule.js
- binaries/data/mods/public/simulation/ai/petra/navalManager.js
- binaries/data/mods/public/simulation/ai/petra/queueManager.js
- binaries/data/mods/public/simulation/ai/petra/queueplanBuilding.js
- binaries/data/mods/public/simulation/ai/petra/startingStrategy.js
- binaries/data/mods/public/simulation/ai/petra/tradeManager.js
- binaries/data/mods/public/simulation/ai/petra/transportPlan.js
- binaries/data/mods/public/simulation/ai/petra/worker.js
- binaries/data/mods/public/simulation/components/AIInterface.js
- binaries/data/mods/public/simulation/components/AIProxy.js
- binaries/data/mods/public/simulation/components/GuiInterface.js
- binaries/data/mods/public/simulation/components/Player.js
- binaries/data/mods/public/simulation/components/PlayerManager.js
- binaries/data/mods/public/simulation/components/ProductionQueue.js
- binaries/data/mods/public/simulation/components/StatisticsTracker.js
- binaries/data/mods/public/simulation/components/TechnologyManager.js
- binaries/data/mods/public/simulation/components/Visibility.js
- binaries/data/mods/public/simulation/components/interfaces/CeasefireManager.js
- binaries/data/mods/public/simulation/components/interfaces/StatisticsTracker.js
- binaries/data/mods/public/simulation/components/tests/test_GuiInterface.js
- binaries/data/mods/public/simulation/components/tests/test_ProductionQueue.js
- binaries/data/mods/public/simulation/data/cheats/changePhase.json
- binaries/data/mods/public/simulation/data/cheats/researchTechnology.json
- binaries/data/mods/public/simulation/helpers/Cheat.js
- binaries/data/mods/public/simulation/helpers/Commands.js
- binaries/data/mods/public/simulation/helpers/InitGame.js
- binaries/data/mods/public/simulation/helpers/Player.js
- binaries/data/mods/public/simulation/templates/special/actor.xml
- binaries/data/mods/public/simulation/templates/template_gaia.xml
- binaries/data/mods/public/simulation/templates/template_rubble.xml
- binaries/data/mods/public/simulation/templates/template_structure.xml
- binaries/data/mods/public/simulation/templates/template_unit.xml
- binaries/system/readme.txt
- source/graphics/ColladaManager.h
- source/graphics/GameView.cpp
- source/graphics/GameView.h
- source/graphics/LOSTexture.cpp
- source/graphics/LOSTexture.h
- source/graphics/MapGenerator.cpp
- source/graphics/MapGenerator.h
- source/graphics/MapReader.cpp
- source/graphics/MapReader.h
- source/graphics/MapWriter.cpp
- source/graphics/MapWriter.h
- source/graphics/MiniMapTexture.cpp
- source/graphics/MiniMapTexture.h
- source/graphics/Overlay.cpp
- source/graphics/TerritoryTexture.cpp
- source/graphics/TerritoryTexture.h
- source/graphics/tests/test_LOSTexture.h
- source/gui/GUIObjectTypes.cpp
- source/gui/ObjectTypes/CChart.cpp
- source/gui/ObjectTypes/CChart.h
- source/gui/ObjectTypes/CMiniMap.cpp
- source/gui/ObjectTypes/CMiniMap.h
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
- source/ps/CStrInternStatic.h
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
- source/renderer/DebugRenderer.cpp
- source/renderer/DebugRenderer.h
- source/renderer/DecalRData.cpp
- source/renderer/DecalRData.h
- source/renderer/HWLightingModelRenderer.cpp
- source/renderer/HWLightingModelRenderer.h
- source/renderer/InstancingModelRenderer.cpp
- source/renderer/InstancingModelRenderer.h
- source/renderer/ModelRenderer.cpp
- source/renderer/ModelRenderer.h
- source/renderer/ModelVertexRenderer.h
- source/renderer/OverlayRenderer.cpp
- source/renderer/OverlayRenderer.h
- source/renderer/PatchRData.cpp
- source/renderer/PatchRData.h
- source/renderer/PostprocManager.cpp
- source/renderer/PostprocManager.h
- source/renderer/RenderModifiers.cpp
- source/renderer/RenderModifiers.h
- source/renderer/Renderer.cpp
- source/renderer/Renderer.h
- source/renderer/RenderingOptions.cpp
- source/renderer/RenderingOptions.h
- source/renderer/SceneRenderer.cpp
- source/renderer/ShadowMap.cpp
- source/renderer/ShadowMap.h
- source/renderer/SilhouetteRenderer.cpp
- source/renderer/SilhouetteRenderer.h
- source/renderer/SkyManager.cpp
- source/renderer/SkyManager.h
- source/renderer/TerrainOverlay.cpp
- source/renderer/TerrainOverlay.h
- source/renderer/TerrainRenderer.cpp
- source/renderer/TerrainRenderer.h
- source/renderer/TexturedLineRData.cpp
- source/renderer/TexturedLineRData.h
- source/renderer/VertexArray.cpp
- source/renderer/VertexArray.h
- source/renderer/VertexBuffer.cpp
- source/renderer/VertexBuffer.h
- source/renderer/VertexBufferManager.cpp
- source/renderer/VertexBufferManager.h
- source/renderer/WaterManager.cpp
- source/renderer/WaterManager.h
- source/renderer/backend/IDeviceCommandContext.h
- source/renderer/backend/dummy/DeviceCommandContext.cpp
- source/renderer/backend/dummy/DeviceCommandContext.h
- source/renderer/backend/gl/DeviceCommandContext.cpp
- source/renderer/backend/gl/DeviceCommandContext.h
- source/renderer/scripting/JSInterface_Renderer.cpp
- source/renderer/scripting/JSInterface_Renderer.h
- source/scriptinterface/ScriptConversions.cpp
- source/scriptinterface/ScriptInterface.cpp
- source/scriptinterface/ScriptInterface.h
- source/scriptinterface/tests/test_ScriptConversions.h
- source/scriptinterface/tests/test_ScriptInterface.h
- source/simulation2/Simulation2.cpp
- source/simulation2/Simulation2.h
- source/simulation2/components/CCmpAIManager.cpp
- source/simulation2/components/CCmpTemplateManager.cpp
- source/simulation2/components/ICmpAIManager.cpp
- source/simulation2/components/ICmpAIManager.h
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
- source/tools/atlas/GameInterface/Brushes.cpp
- source/tools/atlas/GameInterface/Brushes.h
- source/tools/atlas/GameInterface/Handlers/GraphicsSetupHandlers.cpp

</details>



This document provides a high-level introduction to the architecture and systems of the 0 A.D. game engine. 0 A.D. is an open-source real-time strategy game that employs a complex architecture combining C++ for core systems and JavaScript for gameplay logic. The following sections describe the major components, their interactions, and the overall data flow in the engine.

## Engine Architecture

The 0 A.D. engine is built around a modular architecture with several key components handling different aspects of the game system. The core architecture follows a component-based design, where discrete systems handle specific tasks and communicate through well-defined interfaces.

```mermaid
flowchart TD
    subgraph "Core Systems"
        CGame["CGame<br>Main controller"]
        MainLoop["Game Main Loop"]
        CSimulation2["CSimulation2<br>Game simulation"]
        CGUIManager["CGUIManager<br>GUI rendering"]
        CRenderer["CRenderer<br>3D rendering"]
        CNetworkManager["Network Manager<br>Multiplayer"]
        CSoundManager["Sound Manager<br>Audio"]
    end
    
    subgraph "Scripting Bridge"
        ScriptInterface["ScriptInterface<br>C++/JS bridge"]
        ScriptContext["ScriptContext<br>JS environment"]
        SpiderMonkey["SpiderMonkey<br>JS engine"]
    end
    
    subgraph "Entity System"
        EntitySystem["Entity Component System"]
        EntityManager["EntityManager"]
        ComponentManager["Component Manager"]
    end
    
    CGame --> MainLoop
    MainLoop --> Update["Update Loop"]
    MainLoop --> Render["Render Loop"]
    
    Update --> CSimulation2
    Update --> CNetworkManager
    Update --> CSoundManager
    
    Render --> CRenderer
    Render --> CGUIManager
    
    CSimulation2 --> EntitySystem
    EntitySystem --> EntityManager
    EntitySystem --> ComponentManager
    
    CGame <--> ScriptInterface
    CSimulation2 <--> ScriptInterface
    CGUIManager <--> ScriptInterface
    
    ScriptInterface --> ScriptContext
    ScriptContext --> SpiderMonkey
```

The engine initialization starts in the main.cpp file, which handles command-line arguments and initializes the core systems. The GameSetup.cpp file contains most of the initialization logic, including setting up SDL, creating the virtual filesystem (VFS), initializing the renderer, and loading the necessary scripts.

Sources:
- [source/main.cpp:16-517]()
- [source/ps/GameSetup/GameSetup.cpp:1-517]()
- [source/renderer/Renderer.cpp:16-200]()

## Game Loop

The engine operates on a standard game loop that processes input, updates the simulation, and renders the scene. The main loop is responsible for maintaining a consistent frame rate and synchronizing the various systems.

```mermaid
flowchart TD
    MainLoop["Main Game Loop"] --> HandleInput["Handle Input"]
    MainLoop --> Update["Update Game State"]
    MainLoop --> Render["Render Frame"]
    
    HandleInput --> InputDispatcher["Input Dispatcher"]
    InputDispatcher --> GUI["GUI Event Handlers"]
    InputDispatcher --> Simulation["Simulation Commands"]
    
    Update --> SimulationUpdate["Simulation Update"]
    Update --> AIUpdate["AI Processing"]
    Update --> NetworkUpdate["Network Synchronization"]
    Update --> SoundUpdate["Sound System Update"]
    
    SimulationUpdate --> EntityProcessing["Process Entities"]
    SimulationUpdate --> ComponentMessaging["Component Message Dispatch"]
    
    Render --> RenderPrep["Scene Preparation"]
    Render --> TerrainRender["Terrain Rendering"]
    Render --> ModelRender["Model Rendering"]
    Render --> WaterRender["Water Rendering"]
    Render --> PostProcess["Post Processing"]
    Render --> GUIRender["GUI Rendering"]
    
    NetworkUpdate --> TurnManager["Turn Manager"]
    NetworkUpdate --> NetClientSync["Client Sync"]
    NetworkUpdate --> NetServerSync["Server Sync (if host)"]
```

The game loop is driven by the main.cpp file, which calls the appropriate update and render functions. The simulation update is handled by onSimulationUpdate() in the session.js file, which refreshes the game state, processes entity actions, and updates the GUI.

Sources:
- [source/main.cpp:520-650]()
- [binaries/data/mods/public/gui/session/session.js:183-681]()
- [binaries/data/mods/public/gui/session/input.js:1-100]()

## Entity Component System

0 A.D. uses an entity component system for game objects. Entities are containers for components, each of which provides specific functionality. This system allows for flexible composition of game objects and efficient processing of similar components.

```mermaid
classDiagram
    class Entity {
        +id
        +GetComponent()
        +HasComponent()
    }
    
    class Component {
        +owner
        +HandleMessage()
    }
    
    class ComponentManager {
        +AddComponent()
        +RemoveComponent()
        +QueryInterface()
    }
    
    class ICmpPosition {
        +GetPosition()
        +SetPosition()
        +GetRotation()
    }
    
    class ICmpUnitAI {
        +Walk()
        +Attack()
        +Gather()
        +HandleMessage()
    }
    
    class ICmpVisual {
        +SetActorName()
        +SelectAnimation()
    }
    
    class ICmpHealth {
        +GetHitpoints()
        +TakeDamage()
        +Kill()
    }
    
    class ICmpIdentity {
        +GetClassesList()
        +GetSelectionGroupName()
    }
    
    Entity "1" *-- "n" Component : contains
    Component <|-- ICmpPosition
    Component <|-- ICmpUnitAI
    Component <|-- ICmpVisual
    Component <|-- ICmpHealth
    Component <|-- ICmpIdentity
    ComponentManager "1" --> "n" Component : manages
```

The entity component system is implemented in C++ but exposed to JavaScript through the script interface. The GuiInterface.js file provides methods for retrieving entity states and component data, which are used by the GUI and AI systems.

Sources:
- [binaries/data/mods/public/simulation/components/GuiInterface.js:1-200]()
- [binaries/data/mods/public/simulation/ai/common-api/entity.js:1-50]()
- [binaries/data/mods/public/simulation/components/Player.js:1-40]()

## Scripting System

0 A.D. uses SpiderMonkey as its JavaScript engine, with a bridge between C++ and JavaScript provided by the ScriptInterface class. This allows for most game logic to be written in JavaScript while performance-critical systems remain in C++.

The scripting system is initialized in GameSetup.cpp and is used throughout the engine for GUI, simulation logic, AI, and more. The ScriptInterface.cpp file provides the core functionality for interacting with the JavaScript engine.

Sources:
- [source/scriptinterface/ScriptInterface.cpp:16-80]()
- [source/ps/GameSetup/GameSetup.cpp:535-541]()

## GUI System

The GUI system in 0 A.D. is based on XML layout files and JavaScript for logic. The GUI is managed by the CGUIManager class and rendered using the Canvas2D component.

```mermaid
flowchart TD
    CGUIManager["CGUIManager"] --> GUIPage["GUI Page"]
    GUIPage --> XMLLayout["XML Layout"]
    GUIPage --> JSLogic["JavaScript Logic"]
    
    CGUIManager --> EventSystem["Event System"]
    EventSystem --> InputEvents["Input Events"]
    EventSystem --> SimulationEvents["Simulation Events"]
    
    CGUIManager --> MessageHandler["Message Handler"]
    MessageHandler --> ChatMessages["Chat Messages"]
    MessageHandler --> Notifications["Notifications"]
    
    GUIPage --> Panels["UI Panels"]
    Panels --> TopPanel["Top Panel"]
    Panels --> MiniMap["MiniMap"]
    Panels --> SelectionPanel["Selection Panel"]
    Panels --> CommandsPanel["Commands Panel"]
```

The GUI system loads pages such as the main menu, game setup, and in-game interface. The session.js file handles the in-game GUI, processing simulation updates and player interactions.

Sources:
- [binaries/data/mods/public/gui/session/session.js:1-100]()
- [binaries/data/mods/public/gui/session/session.xml:1-127]()
- [binaries/data/mods/public/gui/pregame/mainmenu.xml:1-17]()
- [binaries/data/mods/public/gui/gamesetup/gamesetup.xml:1-27]()

## Simulation System

The simulation system is responsible for updating the game state, processing entity actions, and handling player commands. It runs at a fixed tick rate to ensure deterministic behavior across different machines, which is essential for multiplayer synchronization.

```mermaid
flowchart TD
    CSimulation2["CSimulation2"] --> ComponentManager["Component Manager"]
    ComponentManager --> Components["Entity Components"]
    
    CSimulation2 --> TurnManager["Turn Manager"]
    TurnManager --> Commands["Player Commands"]
    
    CSimulation2 --> AIManager["AI Manager"]
    AIManager --> AIPlayers["AI Players"]
    
    Commands --> CommandsProcessor["Commands Processor"]
    CommandsProcessor --> EntityActions["Entity Actions"]
    
    Components --> ICmpUnitAI["ICmpUnitAI"]
    Components --> ICmpPosition["ICmpPosition"]
    Components --> ICmpHealth["ICmpHealth"]
    Components --> ICmpResourceSupply["ICmpResourceSupply"]
    
    EntityActions --> Move["Move"]
    EntityActions --> Attack["Attack"]
    EntityActions --> Gather["Gather"]
    EntityActions --> Build["Build"]
```

The simulation processes commands sent from the GUI through the GuiInterface component. These commands are executed by the appropriate entity components, resulting in changes to the game state.

Sources:
- [binaries/data/mods/public/simulation/components/GuiInterface.js:50-175]()
- [binaries/data/mods/public/simulation/helpers/Commands.js:1-50]()

## AI System

0 A.D. features a sophisticated AI system called PETRA (Practical Enemy Threat Response AI), which controls computer players. The AI system is written in JavaScript and makes decisions about resource gathering, base building, military tactics, and more.

```mermaid
flowchart TD
    PetraAI["PETRA AI"] --> HQ["Headquarters"]
    
    HQ --> BasesManager["Bases Manager"]
    HQ --> AttackManager["Attack Manager"]
    HQ --> DefenseManager["Defense Manager"]
    HQ --> NavalManager["Naval Manager"]
    HQ --> DiplomacyManager["Diplomacy Manager"]
    
    BasesManager --> BaseManager["Base Manager"]
    BaseManager --> Worker["Worker"]
    BaseManager --> BuildingPlacer["Building Placer"]
    
    AttackManager --> AttackPlan["Attack Plan"]
    AttackPlan --> ArmyBuilder["Army Builder"]
    
    DefenseManager --> DefenseArmy["Defense Army"]
    DefenseManager --> DefensePlan["Defense Plan"]
```

The AI system is initialized in the PETRA headquarters class, which manages various specialized managers for different aspects of the game. The AttackPlan class handles military operations, while the BaseManager class takes care of economic activities.

Sources:
- [binaries/data/mods/public/simulation/ai/petra/headquarters.js:1-47]()
- [binaries/data/mods/public/simulation/ai/petra/attackPlan.js:1-100]()
- [binaries/data/mods/public/simulation/ai/petra/baseManager.js:1-50]()
- [binaries/data/mods/public/simulation/ai/petra/worker.js:1-2]()

## Networking System

The networking system in 0 A.D. uses a deterministic lockstep model to ensure synchronized gameplay across all clients. Each player's commands are broadcast to all other players, and the simulation advances only when all players have confirmed their commands for a turn.

```mermaid
flowchart TD
    subgraph "Client Side"
        CNetClient["CNetClient"] --> CNetClientSession["Client Session"]
        CNetClient --> ClientTurnManager["Client Turn Manager"]
        CNetClientSession --> CommandQueue["Command Queue"]
    end
    
    subgraph "Server Side"
        CNetServer["CNetServer"] --> CNetServerWorker["Server Worker"]
        CNetServerWorker --> CNetServerSession["Server Session"]
        CNetServer --> ServerTurnManager["Server Turn Manager"]
    end
    
    CNetClient <--> NetworkMessages["Network Messages"] <--> CNetServer
    
    ClientTurnManager --> ClientSimulation["Client Simulation"]
    ServerTurnManager --> ServerSimulation["Server Simulation"]
    
    CommandQueue --> CommandsBroadcast["Commands Broadcast"]
    CommandsBroadcast --> AllClients["All Clients"]
    
    ClientSimulation --> SimulationUpdate["Simulation Update"]
    SimulationUpdate --> GUIUpdate["GUI Update"]
```

The network messages are handled by the messages.js file, which processes various types of network events like player joins, disconnects, chat messages, and synchronization status.

Sources:
- [binaries/data/mods/public/gui/session/messages.js:1-50]()
- [source/ps/GameSetup/GameSetup.cpp:325-337]()

## Rendering System

The rendering system is responsible for drawing the 3D world, terrain, water, models, and special effects. It's managed by the CRenderer class, which orchestrates the various rendering components.

```mermaid
flowchart TD
    CRenderer["CRenderer"] --> RenderPrep["Render Preparation"]
    RenderPrep --> ViewFrustum["View Frustum Culling"]
    RenderPrep --> SceneSetup["Scene Setup"]
    
    CRenderer --> TerrainRenderer["Terrain Renderer"]
    CRenderer --> WaterManager["Water Manager"]
    CRenderer --> ModelRenderer["Model Renderer"]
    CRenderer --> SkyManager["Sky Manager"]
    CRenderer --> PostprocManager["Postprocessing Manager"]
    
    TerrainRenderer --> TerrainTexManager["Terrain Texture Manager"]
    TerrainRenderer --> TerrainMesh["Terrain Mesh"]
    
    ModelRenderer --> ModelManager["Model Manager"]
    ModelRenderer --> AnimationManager["Animation Manager"]
    
    WaterManager --> WaterTexture["Water Texture"]
    WaterManager --> WaterEffects["Water Effects"]
    
    PostprocManager --> ShadowManager["Shadow Manager"]
    PostprocManager --> HDRManager["HDR Manager"]
```

The rendering system is initialized in the Renderer.cpp file and uses various specialized renderers for different types of content. The TerrainRenderer handles the landscape, while the WaterManager takes care of water surfaces and effects.

Sources:
- [source/renderer/Renderer.cpp:314-425]()
- [source/renderer/TerrainRenderer.cpp:1-15]()
- [source/renderer/WaterManager.cpp:1-5]()
- [source/graphics/GameView.cpp:1-5]()

## Configuration System

0 A.D. uses a configuration system to manage user preferences and game settings. The default settings are defined in default.cfg, and users can override these settings in a local.cfg file.

The configuration system is used to control graphics settings, hotkeys, audio, and gameplay preferences. The ConfigDB class manages loading and saving these settings.

Sources:
- [binaries/data/config/default.cfg:1-200]()
- [source/ps/GameSetup/GameSetup.cpp:533-534]()

## Conclusion

This overview provides a high-level understanding of the 0 A.D. game engine architecture. The engine is composed of multiple systems that work together to create a complete real-time strategy game experience. Each system has a specific responsibility and communicates with others through well-defined interfaces.

For more detailed information about specific systems, please refer to the following pages:
- Engine Core details: [Engine Core](#2)
- Scripting Interface: [Scripting Interface](#2.2)
- Entity Component System: [Entity Component System](#3.1)
- GUI System: [GUI System](#5)
- AI System: [AI System](#7)
- Networking System: [Networking System](#6)

---

