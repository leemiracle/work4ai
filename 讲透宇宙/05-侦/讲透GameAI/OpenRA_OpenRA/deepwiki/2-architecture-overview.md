<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 2 Architecture Overview · fetched 2026-11-12 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/Exts.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/OpenRA.Game.csproj
- OpenRA.Game/Player.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Game/World.cs
- OpenRA.Launcher/OpenRA.Launcher.csproj
- OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/OpenRA.Mods.Common.csproj
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/UpdateRules/UpdatePath.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj
- OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj
- OpenRA.Server/OpenRA.Server.csproj
- OpenRA.Test/OpenRA.Game/ActorInfoTest.cs
- OpenRA.Test/OpenRA.Game/CPosTest.cs
- OpenRA.Test/OpenRA.Game/CoordinateTest.cs
- OpenRA.Test/OpenRA.Game/FluentTest.cs
- OpenRA.Test/OpenRA.Game/MediatorTest.cs
- OpenRA.Test/OpenRA.Game/MiniYamlTest.cs
- OpenRA.Test/OpenRA.Game/OrderTest.cs
- OpenRA.Test/OpenRA.Game/PlatformTest.cs
- OpenRA.Test/OpenRA.Game/PngTest.cs
- OpenRA.Test/OpenRA.Game/VariableExpressionTest.cs
- OpenRA.Test/OpenRA.Test.csproj
- OpenRA.Utility/OpenRA.Utility.csproj
- OpenRA.WindowsLauncher/OpenRA.WindowsLauncher.csproj

</details>



## Purpose and Scope

This document provides a high-level overview of OpenRA's system architecture, describing how the major components—Engine Core, Mod Framework, Data Layer, and Runtime Systems—relate to each other. It explains the layered structure, key architectural patterns, and the flow of control from application startup through game execution.

For detailed information about specific subsystems:
- Game execution and lifecycle: see [Game Orchestration and Lifecycle](#3.1)
- Entity-component system details: see [Actor-Trait-Activity System](#3.2)
- World simulation mechanics: see [World and Simulation](#3.3)
- YAML configuration pipeline: see [Configuration System Architecture](#4.1)
- Mod structure and organization: see [Mod System and Structure](#4.2)

## Architectural Layers

OpenRA is organized into four primary architectural layers that build upon each other:

```mermaid
graph TB
    subgraph "Layer 4: Runtime Execution"
        Game["Game.cs<br/>Application Entry Point"]
        OrderManager["OrderManager<br/>Network Synchronization"]
        World["World<br/>Simulation Container"]
        Server["Server.cs<br/>Multiplayer Server"]
    end
    
    subgraph "Layer 3: Data Configuration"
        ModYAML["mod.yaml<br/>Mod Manifest"]
        RulesYAML["rules/*.yaml<br/>Entity Definitions"]
        MiniYaml["MiniYaml.cs<br/>Parser"]
        Ruleset["Ruleset.cs<br/>Compiled Rules"]
    end
    
    subgraph "Layer 2: Mod Framework"
        ModsCommon["OpenRA.Mods.Common<br/>Shared Traits & Logic"]
        TraitSystem["TraitsInterfaces.cs<br/>Component Contracts"]
    end
    
    subgraph "Layer 1: Engine Core"
        GameCore["OpenRA.Game<br/>Core Systems"]
        ActorSystem["Actor.cs<br/>Entity Management"]
        ModData["ModData.cs<br/>Runtime Container"]
    end
    
    Game --> ModData
    ModData --> ModYAML
    ModData --> Ruleset
    
    MiniYaml --> RulesYAML
    MiniYaml --> Ruleset
    
    Ruleset --> ModsCommon
    World --> ActorSystem
    ActorSystem --> TraitSystem
    
    ModsCommon --> GameCore
    
    OrderManager --> Game
    Server --> OrderManager
    World --> OrderManager
```

**Sources:** [OpenRA.Game/Game.cs:32-104]() [OpenRA.Game/ModData.cs:29-250]() [OpenRA.Game/Ruleset.cs:1-100]() [OpenRA.Game/OpenRA.Game.csproj:1-15]()

### Layer 1: Engine Core

The engine core provides fundamental systems independent of any specific game implementation.

| Component | File | Purpose |
|-----------|------|---------|
| `Game` | [OpenRA.Game/Game.cs]() | Application entry point, main loop orchestration |
| `ModData` | [OpenRA.Game/ModData.cs]() | Runtime container for mod configuration and services |
| `Actor` | [OpenRA.Game/Actor.cs]() | Entity representation and lifecycle management |
| `World` | [OpenRA.Game/World.cs]() | Simulation state container |
| `Map` | [OpenRA.Game/Map/Map.cs]() | Terrain and map data structure |
| `OrderManager` | [OpenRA.Game/Network/OrderManager.cs]() | Deterministic order processing |
| `Server` | [OpenRA.Game/Server/Server.cs]() | Multiplayer server implementation |

**Sources:** [OpenRA.Game/OpenRA.Game.csproj:1-15]() [OpenRA.Game/Game.cs:32-104]() [OpenRA.Game/World.cs:30-149]() [OpenRA.Game/Map/Map.cs:153-225]() [OpenRA.Game/Server/Server.cs:49-161]()

### Layer 2: Mod Framework

The mod framework provides reusable game logic components shared across different game mods.

| Component | File | Purpose |
|-----------|------|---------|
| `OpenRA.Mods.Common` | [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj]() | Shared trait implementations |
| `TraitsInterfaces.cs` | [OpenRA.Game/Traits/TraitsInterfaces.cs]() | Component interface contracts |
| `LobbyLogic` | [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs]() | UI logic for game lobbies |
| `LobbyCommands` | [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs]() | Server-side handling of lobby actions |

**Sources:** [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-15]() [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs:25-128]() [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:29-187]()

### Layer 3: Data Configuration

The data configuration layer defines game content through YAML files parsed into runtime objects.

```mermaid
graph LR
    YAML["YAML Files<br/>rules/*.yaml<br/>sequences/*.yaml"]
    MiniYaml["MiniYaml.cs<br/>Parser"]
    ObjectCreator["ObjectCreator.cs<br/>Reflection-based Instantiation"]
    Ruleset["Ruleset.cs<br/>Compiled Game Rules"]
    ActorInfo["ActorInfo<br/>Entity Templates"]
    
    YAML -->|"FromString/FromFile"| MiniYaml
    MiniYaml -->|"Nodes"| ObjectCreator
    ObjectCreator -->|"CreateObject"| Ruleset
    Ruleset -->|"Contains"| ActorInfo
```

**Sources:** [OpenRA.Game/MiniYaml.cs:1-100]() [OpenRA.Game/ObjectCreator.cs:1-100]() [OpenRA.Game/GameRules/ActorInfo.cs:1-50]() [OpenRA.Game/GameRules/Ruleset.cs:1-50]()

### Layer 4: Runtime Execution

The runtime execution layer coordinates game sessions from lobby through gameplay.

| Phase | Component | File | Responsibility |
|-------|-----------|------|----------------|
| Initialization | `Game.InitializeAndRun` | [OpenRA.Game/Game.cs:335-342]() | Application startup |
| Mod Loading | `Game.InitializeMod` | [OpenRA.Game/Game.cs:474-532]() | Load mod configuration |
| Lobby | `LobbyLogic` | [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs]() | Pre-game setup |
| Game Start | `Game.StartGame` | [OpenRA.Game/Game.cs:196-261]() | Create world instance |
| Simulation | `Game.Loop` | [OpenRA.Game/Game.cs:771-909]() | Main game loop |
| Networking | `UnitOrders.ProcessOrder` | [OpenRA.Game/Network/UnitOrders.cs:48-210]() | Handle synchronized orders |

**Sources:** [OpenRA.Game/Game.cs:196-261]() [OpenRA.Game/Game.cs:771-909]() [OpenRA.Game/Network/UnitOrders.cs:48-210]()

## Component Relationships

### Application Entry and Initialization

```mermaid
graph TB
    Entry["Program.Main()<br/>Entry Point"]
    InitAndRun["Game.InitializeAndRun()<br/>Game.cs:335"]
    Initialize["Game.Initialize()<br/>Game.cs:344"]
    InitSettings["Game.InitializeSettings()<br/>Game.cs:330"]
    InitMod["Game.InitializeMod()<br/>Game.cs:474"]
    Run["Game.Run()<br/>Game.cs:911"]
    Loop["Game.Loop()<br/>Game.cs:771"]
    
    Entry --> InitAndRun
    InitAndRun --> Initialize
    InitAndRun --> Run
    
    Initialize --> InitSettings
    Initialize --> InitMod
    
    InitMod --> LoadManifest["Manifest.cs<br/>Load mod.yaml"]
    InitMod --> CreateModData["ModData.cs<br/>Create runtime container"]
    InitMod --> LoadMaps["MapCache.LoadMaps()<br/>Scan map directories"]
    
    Run --> Loop
    
    Loop --> LogicTick["Game.LogicTick()<br/>Game.cs:676"]
    Loop --> RenderTick["Game.RenderTick()<br/>Game.cs:701"]
```

**Sources:** [OpenRA.Game/Game.cs:335-344]() [OpenRA.Game/Game.cs:474-532]() [OpenRA.Game/Game.cs:771-911]()

### Mod Loading Pipeline

The following diagram shows how YAML configuration files are transformed into runtime objects:

```mermaid
graph TD
    modYaml["mod.yaml<br/>Manifest Definition"]
    Manifest["Manifest.cs<br/>Parsed Manifest"]
    ModData["ModData.cs<br/>Runtime Container"]
    
    rulesYaml["rules/*.yaml<br/>Entity Definitions"]
    MiniYaml["MiniYaml.FromString()<br/>Parse YAML"]
    Nodes["MiniYamlNode[]<br/>AST"]
    
    ObjectCreator["ObjectCreator.cs<br/>Reflection Engine"]
    Assemblies["Assembly Loading<br/>OpenRA.Mods.*.dll"]
    
    Ruleset["Ruleset.cs<br/>Compiled Rules"]
    ActorInfo["ActorInfo Dictionary<br/>Entity Templates"]
    TraitInfo["TraitInfo Instances<br/>Component Definitions"]
    
    modYaml -->|"Load"| Manifest
    Manifest -->|"Initialize"| ModData
    
    ModData -->|"References"| rulesYaml
    rulesYaml -->|"Parse"| MiniYaml
    MiniYaml -->|"Produces"| Nodes
    
    ModData -->|"Contains"| ObjectCreator
    ObjectCreator -->|"Loads"| Assemblies
    
    Nodes -->|"Process"| Ruleset
    ObjectCreator -->|"Instantiate"| Ruleset
    
    Ruleset -->|"Contains"| ActorInfo
    ActorInfo -->|"Composed of"| TraitInfo
```

**Sources:** [OpenRA.Game/ModData.cs:42-180]() [OpenRA.Game/MiniYaml.cs:1-50]() [OpenRA.Game/ObjectCreator.cs:1-50]() [OpenRA.Game/GameRules/Ruleset.cs:1-50]()

### Runtime Game Session

This diagram shows the runtime flow from lobby to active gameplay:

```mermaid
graph TB
    LoadShellMap["Game.LoadShellMap()<br/>Game.cs:546"]
    JoinLocal["Game.JoinLocal()<br/>Game.cs:111"]
    OrderManagerA["OrderManager<br/>Shellmap Connection"]
    
    StartGame["Game.StartGame()<br/>Game.cs:196"]
    CreateWorld["new World()<br/>World.cs:178"]
    CreateRenderer["new WorldRenderer()"]
    OrderManagerB["OrderManager<br/>Game Connection"]
    
    MainLoop["Game.Loop()<br/>Game.cs:771"]
    LogicTick["Game.LogicTick()<br/>Game.cs:676"]
    InnerLogicTick["InnerLogicTick()<br/>Game.cs:625"]
    OrderManagerTick["OrderManager.Tick()"]
    WorldTick["World.Tick()<br/>World.cs:368"]
    
    RenderTick["Game.RenderTick()<br/>Game.cs:701"]
    WorldRendererDraw["WorldRenderer.Draw()"]
    UiDraw["Ui.Draw()"]
    
    LoadShellMap --> JoinLocal
    JoinLocal --> OrderManagerA
    
    StartGame --> CreateWorld
    StartGame --> CreateRenderer
    StartGame --> OrderManagerB
    
    CreateWorld -->|"Contains"| ActorMap["ActorMap<br/>Spatial Index"]
    CreateWorld -->|"Contains"| Actors["Actor Collection"]
    
    MainLoop --> LogicTick
    MainLoop --> RenderTick
    
    LogicTick --> InnerLogicTick
    InnerLogicTick --> OrderManagerTick
    InnerLogicTick --> WorldTick
    
    WorldTick --> ActorTick["Actor.Tick()"]
    
    RenderTick --> WorldRendererDraw
    RenderTick --> UiDraw
```

**Sources:** [OpenRA.Game/Game.cs:111-128]() [OpenRA.Game/Game.cs:196-261]() [OpenRA.Game/Game.cs:625-771]() [OpenRA.Game/World.cs:178-210]()

## Key Architectural Patterns

### Entity-Component-System Pattern

OpenRA uses the Actor-Trait-Activity pattern, a variant of ECS:

| Pattern Element | OpenRA Implementation | Purpose |
|----------------|----------------------|---------|
| Entity | `Actor` ([OpenRA.Game/Actor.cs]()) | Container with unique ID |
| Component | `Trait` (via interfaces in [OpenRA.Game/Traits/TraitsInterfaces.cs]()) | Modular behavior |
| System | `World.Tick()`, trait interfaces | Update logic |

**Sources:** [OpenRA.Game/World.cs:368-400]() [OpenRA.Game/Actor.cs:1-100]()

### Deterministic Networking

OpenRA achieves multiplayer synchronization through lockstep simulation. Orders are collected from clients, distributed by the server, and executed at a specific future frame (`NetFrameNumber`).

```mermaid
graph TB
    Client1["Client 1<br/>Local Input"]
    Client2["Client 2<br/>Local Input"]
    
    Order1["Order<br/>Move Unit"]
    Order2["Order<br/>Attack Target"]
    
    OM1["OrderManager 1<br/>Frame Buffer"]
    OM2["OrderManager 2<br/>Frame Buffer"]
    
    Server["Server.cs<br/>Order Distribution"]
    
    Sim1["World.Tick()<br/>Frame N"]
    Sim2["World.Tick()<br/>Frame N"]
    
    Client1 --> Order1
    Client2 --> Order2
    
    Order1 --> OM1
    Order2 --> OM2
    
    OM1 -->|"Send"| Server
    OM2 -->|"Send"| Server
    
    Server -->|"Broadcast"| OM1
    Server -->|"Broadcast"| OM2
    
    OM1 -->|"Execute Same Orders"| Sim1
    OM2 -->|"Execute Same Orders"| Sim2
```

**Sources:** [OpenRA.Game/Network/OrderManager.cs:1-100]() [OpenRA.Game/Server/Server.cs:118-161]() [OpenRA.Game/Network/UnitOrders.cs:48-210]()

### Multi-Mod Architecture

OpenRA supports multiple game mods sharing a common engine core (`OpenRA.Game`).

```mermaid
graph TB
    Engine["OpenRA.Game<br/>Engine Core"]
    Common["OpenRA.Mods.Common<br/>Shared Framework"]
    
    CNC["OpenRA.Mods.Cnc<br/>C&C Specific"]
    D2K["OpenRA.Mods.D2k<br/>Dune 2000 Specific"]
    
    Engine --> Common
    Common --> CNC
    Common --> D2K
```

**Sources:** [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:3-5]() [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:7-12]() [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:1-15]()

## Summary

OpenRA's architecture achieves modularity and extensibility through a clear separation between engine core, mod framework, and data configuration. The deterministic simulation model allows for robust multiplayer gameplay across different game universes using a shared codebase.

**Sources:** [OpenRA.Game/Game.cs:32-104]() [OpenRA.Game/ModData.cs:29-100]() [OpenRA.Game/World.cs:30-149]()

---

