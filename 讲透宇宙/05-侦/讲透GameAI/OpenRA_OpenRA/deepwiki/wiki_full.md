# Page: OpenRA Overview

# OpenRA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/documentation.yml
- .github/workflows/itch.yml
- .github/workflows/packaging.yml
- CONTRIBUTING.md
- OpenRA.Game/Manifest.cs
- OpenRA.Game/OpenRA.Game.csproj
- OpenRA.Launcher/OpenRA.Launcher.csproj
- OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj
- OpenRA.Mods.Common/OpenRA.Mods.Common.csproj
- OpenRA.Mods.Common/UpdateRules/Rules/20250330/RemoveAlwaysVisible.cs
- OpenRA.Mods.Common/UpdateRules/UpdatePath.cs
- OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj
- OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj
- OpenRA.Server/OpenRA.Server.csproj
- OpenRA.Test/OpenRA.Test.csproj
- OpenRA.Utility/OpenRA.Utility.csproj
- OpenRA.WindowsLauncher/OpenRA.WindowsLauncher.csproj
- OpenRA.sln
- README.md
- mods/all/mod.yaml
- mods/cnc/fluent/lua.ftl
- mods/cnc/maps/nod06c/nod06c.lua
- mods/cnc/maps/the-tiberium-strain/map.bin
- mods/cnc/maps/the-tiberium-strain/map.png
- mods/cnc/maps/the-tiberium-strain/map.yaml
- mods/cnc/maps/the-tiberium-strain/rules.yaml
- mods/cnc/maps/the-tiberium-strain/the-tiberium-strain.lua
- mods/cnc/missions.yaml
- mods/cnc/mod.yaml
- mods/d2k/missions.yaml
- mods/d2k/mod.yaml
- mods/ra/mod.yaml
- mods/ts/mod.yaml
- packaging/format-docs.py
- packaging/macos/apphost.c

</details>



## Purpose and Scope

This document provides a high-level introduction to OpenRA, a modern real-time strategy (RTS) game engine that recreates classic Command & Conquer titles. It covers the system's purpose, architecture organization, supported game mods, and the data-driven design philosophy that enables gameplay customization without code changes.

For detailed information about specific subsystems, see:
- Architecture details: [Architecture Overview](#2)
- Core engine systems: [Game Engine Core](#3)
- Data configuration: [Data-Driven Configuration](#4)
- Build and development workflows: [Development Guide](#6)

---

## What is OpenRA?

OpenRA is an open-source RTS game engine written in C# targeting .NET. It enables the recreation of classic Westwood Studios games including Red Alert, Tiberian Dawn (Command & Conquer), Dune 2000, and Tiberian Sun with modern features including:

- Cross-platform support (Windows, Linux, macOS)
- Multiplayer networking with deterministic synchronization
- Modern rendering and UI systems
- Map editor and modding tools
- Data-driven gameplay configuration via YAML files

The engine separates core functionality from game-specific logic through a modular architecture, allowing multiple distinct games to share common infrastructure while maintaining their unique gameplay mechanics.

**Sources:** [mods/ra/mod.yaml:1-282](), [mods/cnc/mod.yaml:1-253](), [mods/d2k/mod.yaml:1-280](), [mods/ts/mod.yaml:1-278]()

---

## Project Structure

```mermaid
graph TB
    subgraph "Core Engine Layer"
        GameDll["OpenRA.Game.dll<br/>Core runtime engine"]
        PlatformDll["OpenRA.Platforms.Default.dll<br/>SDL2/OpenAL platform layer"]
        UtilityExe["OpenRA.Utility.exe<br/>CLI tools"]
        ServerExe["OpenRA.Server.exe<br/>Dedicated server"]
    end
    
    subgraph "Shared Framework"
        CommonDll["OpenRA.Mods.Common.dll<br/>Shared traits & logic"]
    end
    
    subgraph "Mod-Specific Logic"
        CncDll["OpenRA.Mods.Cnc.dll<br/>C&C/RA specific code"]
        D2kDll["OpenRA.Mods.D2k.dll<br/>Dune 2000 specific code"]
    end
    
    subgraph "Launcher Binaries"
        GenericLauncher["OpenRA.Launcher.exe<br/>Generic launcher"]
        WinLauncher["OpenRA.WindowsLauncher.exe<br/>Windows-specific launcher"]
    end
    
    GameDll --> PlatformDll
    CommonDll --> GameDll
    CncDll --> CommonDll
    D2kDll --> CommonDll
    UtilityExe --> GameDll
    ServerExe --> GameDll
    GenericLauncher --> GameDll
    WinLauncher --> GameDll
```

**Project Assembly Organization**

The codebase is organized into several .NET projects that compile to distinct assemblies:

| Assembly | Purpose | Project File |
|----------|---------|--------------|
| `OpenRA.Game.dll` | Core engine runtime, world simulation, networking, file system | [OpenRA.Game/OpenRA.Game.csproj:1-14]() |
| `OpenRA.Mods.Common.dll` | Shared traits, activities, and gameplay logic used across all mods | [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-15]() |
| `OpenRA.Mods.Cnc.dll` | C&C/Red Alert-specific gameplay code (ore refineries, tech structures) | [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:1-14]() |
| `OpenRA.Mods.D2k.dll` | Dune 2000-specific gameplay code (carryalls, spice blooms) | [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:1-14]() |
| `OpenRA.Utility.exe` | Command-line utility for YAML validation, map tools, mod management | [OpenRA.Utility/OpenRA.Utility.csproj:1-11]() |
| `OpenRA.Server.exe` | Dedicated server hosting game sessions | [OpenRA.Server/OpenRA.Server.csproj:1-12]() |

**Sources:** [OpenRA.sln:6-25](), [OpenRA.Game/OpenRA.Game.csproj:1-14](), [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-15](), [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:1-14](), [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:1-14]()

---

## Mod System Architecture

```mermaid
graph LR
    subgraph "Mods Directory Structure"
        ModsDir["mods/"]
        
        CommonDir["common/<br/>Shared UI, scripts"]
        
        RADir["ra/<br/>Red Alert"]
        
        CNCDir["cnc/<br/>Tiberian Dawn"]
        
        D2KDir["d2k/<br/>Dune 2000"]
        
        TSDir["ts/<br/>Tiberian Sun"]
    end
    
    RADir --> RAManifest["mod.yaml<br/>Manifest"]
    RADir --> RARules["rules/<br/>Entity definitions"]
    RADir --> RASeq["sequences/<br/>Animations"]
    
    CNCDir --> CNCManifest["mod.yaml"]
    D2KDir --> D2KManifest["mod.yaml"]
    TSDir --> TSManifest["mod.yaml"]
```

**Supported Game Mods**

Each mod represents a distinct game with its own assets, rules, and visual style. The engine loads mods through their `mod.yaml` manifest file:

| Mod ID | Game Title | Manifest | Discord App ID |
|--------|-----------|----------|----------------|
| `ra` | Red Alert | [mods/ra/mod.yaml:1-282]() | 699222659766026240 |
| `cnc` | Tiberian Dawn | [mods/cnc/mod.yaml:1-253]() | 699223250181292033 |
| `d2k` | Dune 2000 | [mods/d2k/mod.yaml:1-280]() | 712711732770111550 |
| `ts` | Tiberian Sun | [mods/ts/mod.yaml:1-278]() | 712713986558394399 |

Each mod directory contains:
- **mod.yaml**: Manifest defining assemblies, file formats, asset locations ([OpenRA.Game/Manifest.cs:51-89]())
- **rules/**: YAML entity definitions (units, buildings, actors)
- **sequences/**: Animation and sprite definitions
- **chrome/**: UI layout definitions
- **audio/**: Sound and music metadata
- **maps/**: Game maps and scenarios

**Mod Loading Process**

The `Manifest` class parses `mod.yaml` to configure the mod environment:

```mermaid
graph TD
    Start["Game Launch"] --> LoadManifest["Manifest(modId, package)<br/>OpenRA.Game/Manifest.cs:91"]
    LoadManifest --> ParseYAML["MiniYaml.FromStream()<br/>Parse mod.yaml"]
    ParseYAML --> ProcessIncludes["Process Include directives"]
    ProcessIncludes --> LoadMetadata["Load Metadata section<br/>Title, Version, Website"]
    LoadMetadata --> ConfigureFileSystem["Configure FileSystem<br/>Package search paths"]
    ConfigureFileSystem --> LoadAssemblies["Load Assemblies<br/>OpenRA.Mods.*.dll"]
    LoadAssemblies --> LoadRules["Load Rules files<br/>defaults, structures, vehicles"]
    LoadRules --> Ready["Mod Ready"]
```

The manifest specifies which assemblies to load. For Red Alert:
```yaml
Assemblies: OpenRA.Mods.Common.dll, OpenRA.Mods.Cnc.dll
```
[mods/ra/mod.yaml:112]()

**Sources:** [mods/ra/mod.yaml:1-282](), [mods/cnc/mod.yaml:1-253](), [mods/d2k/mod.yaml:1-280](), [mods/ts/mod.yaml:1-278](), [OpenRA.Game/Manifest.cs:51-180]()

---

## Build and Packaging System

```mermaid
graph TB
    subgraph "Build Process"
        CI["GitHub Actions<br/>.github/workflows/"]
        DotNet["dotnet build/publish"]
    end
    
    subgraph "Platform Packaging"
        Linux["Linux AppImage<br/>packaging/linux/buildpackage.sh"]
        Windows["Windows Installer<br/>packaging/windows/buildpackage.sh"]
        MacOS["macOS DMG<br/>packaging/macos/buildpackage.sh"]
        Source["Source Tarball<br/>packaging/source/buildpackage.sh"]
    end
    
    subgraph "Output Artifacts"
        AppImage["OpenRA-*.AppImage"]
        WinInstaller["OpenRA-*.exe"]
        MacDMG["OpenRA-*.dmg"]
        SourceTar["OpenRA-*-source.tar.bz2"]
    end
    
    CI --> DotNet
    DotNet --> Linux
    DotNet --> Windows
    DotNet --> MacOS
    CI --> Source
    
    Linux --> AppImage
    Windows --> WinInstaller
    MacOS --> MacDMG
    Source --> SourceTar
```

**Continuous Integration and Packaging**

OpenRA uses GitHub Actions for automated building and packaging across platforms:

- **Linux AppImages**: Built on Ubuntu runners, producing portable AppImage binaries ([.github/workflows/packaging.yml:36-63]()).
- **Windows Installers**: Built using NSIS and signed via SignPath for Authenticode compliance ([.github/workflows/packaging.yml:98-154]()).
- **macOS Disk Images**: Built on macOS runners, supporting Apple Silicon and Intel architectures ([.github/workflows/packaging.yml:64-96]()).
- **Documentation**: Automated generation of documentation and formatting checks ([.github/workflows/documentation.yml:1-35]()).

**Sources:** [.github/workflows/packaging.yml:1-154](), [.github/workflows/documentation.yml:1-35]()

---

## Data-Driven Architecture

OpenRA's core design philosophy separates game logic (code) from game content (data). Most gameplay elements are defined in YAML files rather than hardcoded in C#.

**YAML Configuration Hierarchy**

```mermaid
graph TD
    ModYAML["mod.yaml<br/>Mod manifest"]
    
    Rules["rules/*.yaml<br/>Entity definitions"]
    Sequences["sequences/*.yaml<br/>Sprite animations"]
    Weapons["weapons/*.yaml<br/>Weapon definitions"]
    ChromeLayout["chrome/*.yaml<br/>UI layouts"]
    
    ModYAML --> Rules
    ModYAML --> Sequences
    ModYAML --> Weapons
    ModYAML --> ChromeLayout
    
    Rules --> Defaults["defaults.yaml"]
    Rules --> Structures["structures.yaml"]
    Rules --> Vehicles["vehicles.yaml"]
    
    Defaults --> ActorInfo["ActorInfo instances"]
```

**Key Configuration Systems**

1. **Entity Definitions**: Units, buildings, and actors defined in `rules/*.yaml` files.
   - Example: [mods/ra/mod.yaml:73-89]() defines Red Alert's rules files.
2. **Visual Assets**: Sprite sequences defined in `sequences/*.yaml`.
   - Example: [mods/ra/mod.yaml:91-98]().
3. **Weapons**: Projectile and damage definitions in `weapons/*.yaml`.
   - Example: [mods/ra/mod.yaml:183-189]().
4. **UI Layouts**: Chrome widget hierarchies in `chrome/*.yaml`.
   - Example: [mods/ra/mod.yaml:114-169]().

**Sources:** [mods/ra/mod.yaml:73-189](), [mods/cnc/mod.yaml:44-147](), [mods/d2k/mod.yaml:42-136](), [mods/ts/mod.yaml:49-177]()

---

## Technologies and Dependencies

**Core Technologies**

- **.NET Runtime**: C# language, targeting .NET 8/9 ([OpenRA.Game/OpenRA.Game.csproj:1-14]()).
- **Linguini**: Fluent localization framework ([OpenRA.Game/OpenRA.Game.csproj:8]()).
- **Eluant**: Lua scripting integration ([OpenRA.Game/OpenRA.Game.csproj:9]()).

**Package Dependencies**

Key NuGet packages used:

| Package | Purpose | Used In |
|---------|---------|---------|
| `Linguini.Bundle` | Fluent localization | [OpenRA.Game/OpenRA.Game.csproj:8]() |
| `OpenRA-Eluant` | Lua scripting engine | [OpenRA.Game/OpenRA.Game.csproj:9]() |
| `DiscordRichPresence` | Discord integration | [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:8]() |
| `MP3Sharp` | MP3 audio decoding | [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:9]() |
| `NVorbis` | OGG Vorbis audio | [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:10]() |

**Sources:** [OpenRA.Game/OpenRA.Game.csproj:1-14](), [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-15]()

---

## Version Management and Updates

**Update Rules System**

When mod YAML definitions change between versions, automated migration rules transform old format to new format. The `UpdatePath` class defines update paths between release versions.

| Start Version | End Version | Key Changes |
|---------------|-------------|-------------|
| `release-20230225` | `release-20231010` | Engineer repair rename, sequence filename explicit ([OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:34-49]()) |
| `release-20231010` | `release-20250303` | Resource storage extraction, palette modifier replacement ([OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:51-68]()) |
| `release-20250330` | Bleed/Tip | Base attack notifier replacement, always-visible removal ([OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:70-82]()) |

**Sources:** [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:1-125]()

---

# Page: Architecture Overview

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

# Page: Game Engine Core

# Game Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Activities/Activity.cs
- OpenRA.Game/Actor.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/Map/CellLayer.cs
- OpenRA.Game/Map/CellRegion.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapCoordsRegion.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/Map/ProjectedCellRegion.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Connection.cs
- OpenRA.Game/Network/Order.cs
- OpenRA.Game/Network/OrderIO.cs
- OpenRA.Game/Network/OrderManager.cs
- OpenRA.Game/Network/ReplayConnection.cs
- OpenRA.Game/Network/ReplayRecorder.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Server/Connection.cs
- OpenRA.Game/Server/ProtocolVersion.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/PerfTickLogger.cs
- OpenRA.Game/TraitDictionary.cs
- OpenRA.Game/Traits/ActivityUtils.cs
- OpenRA.Game/Traits/Target.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ServerTraits/PlayerPinger.cs
- OpenRA.Mods.Common/Traits/RejectsOrders.cs
- OpenRA.Mods.Common/Traits/Render/RenderSprites.cs
- OpenRA.Mods.Common/Traits/Render/WithCargoPipsDecoration.cs
- OpenRA.Mods.Common/Traits/World/ActorMap.cs
- OpenRA.Mods.Common/Traits/World/ValidateOrder.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/SpawnSelectorTooltipLogic.cs
- OpenRA.Mods.Common/Widgets/MapPreviewWidget.cs

</details>



This page documents the core runtime systems that drive game execution in OpenRA. The engine is built around a deterministic, component-based architecture where a central game loop orchestrates world simulation, actor behaviors, and synchronized networking.

## Core Engine Overview

OpenRA is centered on a central `Game` class [OpenRA.Game/Game.cs:32-33]() that manages the lifecycle of the application, including the main loop, world state, and network connectivity. The engine separates the high-level orchestration from the specific simulation logic contained within a `World`.

### Code Entity Map: Engine Architecture
The following diagram maps high-level engine concepts to their primary implementing classes in the codebase.

```mermaid
flowchart TD
    subgraph "Orchestration [Game.cs]"
        Game["Game (Static Class)"]
        OrderManager["OrderManager"]
    end

    subgraph "Simulation [World.cs]"
        World["World (Class)"]
        Actor["Actor (Class)"]
        Trait["Trait (Interfaces/Classes)"]
        Activity["Activity (Abstract Class)"]
    end

    subgraph "Networking [Network/]"
        Connection["IConnection (Interface)"]
        Order["Order (Class)"]
        Server["Server (Class)"]
    end

    Game -->|"manages"| OrderManager
    OrderManager -->|"contains"| World
    World -->|"contains"| Actor
    Actor -->|"composed of"| Trait
    Actor -->|"executes"| Activity
    OrderManager -->|"uses"| Connection
    Connection -.->|"syncs"| Order
    Order -.->|"targets"| Actor
```

Sources:
- [OpenRA.Game/Game.cs:32-62]()
- [OpenRA.Game/World.cs:31-57]()
- [OpenRA.Game/Actor.cs:36-55]()
- [OpenRA.Game/Network/OrderManager.cs:22-50]()

## Game Orchestration and Lifecycle
The `Game` class is a static entry point that handles engine initialization, mod loading, and the main execution loop. It manages the transition between different game states, such as the "Shellmap" (the animated background in menus) and active gameplay sessions.

*   **Initialization**: Sets up the `Renderer`, `Sound`, and `ModData` [OpenRA.Game/Game.cs:55-58]().
*   **Game Loop**: Coordinates `LogicTick` (simulation) and `RenderTick` (visuals) [OpenRA.Game/Game.cs:623-770]().
*   **Session Management**: Handles joining servers [OpenRA.Game/Game.cs:66-81]() or loading replays [OpenRA.Game/Game.cs:106-109]().

For details, see [Game Orchestration and Lifecycle](#3.1).

Sources:
- [OpenRA.Game/Game.cs:32-109]()
- [OpenRA.Game/ModData.cs:29-54]()

## Actor-Trait-Activity System
The heart of OpenRA's gameplay logic is a specialized Entity-Component System (ECS). Instead of a deep inheritance hierarchy, game entities (**Actors**) are composed of small, reusable behaviors called **Traits**.

*   **Actors**: The basic unit of the game world (units, buildings, even the world itself) [OpenRA.Game/Actor.cs:36-53]().
*   **Traits**: Components that provide specific functionality, such as `Health`, `Mobile`, or `Attack` [OpenRA.Game/Actor.cs:168-193]().
*   **Activities**: Task-based logic (e.g., "Move to X") that actors execute over time [OpenRA.Game/Actor.cs:61-66]().

For details, see [Actor-Trait-Activity System](#3.2).

Sources:
- [OpenRA.Game/Actor.cs:36-193]()
- [OpenRA.Game/Activities/Activity.cs:19-30]()

## World and Simulation
The `World` class represents a single instance of a game simulation. It maintains the spatial state of the map and coordinates the ticking of all actors and effects.

*   **World Ticking**: The simulation advances in discrete steps (ticks). Each tick, the world updates all actors and traits [OpenRA.Game/World.cs:422-464]().
*   **Spatial Indexing**: The `ActorMap` and `ScreenMap` traits provide efficient ways to find actors in specific cells or screen regions [OpenRA.Game/World.cs:204-205]().
*   **Deterministic Random**: Uses `MersenneTwister` with a synchronized seed to ensure all players in a match calculate the same results [OpenRA.Game/World.cs:199-200]().

For details, see [World and Simulation](#3.3).

Sources:
- [OpenRA.Game/World.cs:31-213]()
- [OpenRA.Game/Map/Map.cs:153-225]()

## Order Processing and Networking
OpenRA uses a deterministic lockstep networking model. Instead of synchronizing the positions of thousands of units, the engine only synchronizes the **Orders** (commands) issued by players.

*   **OrderManager**: Manages the local and network frame numbers, ensuring orders are executed on the correct frame [OpenRA.Game/Network/OrderManager.cs:22-50]().
*   **Deterministic Sync**: If any client's simulation deviates from the host, a "Desync" occurs. Determinism is enforced by only allowing synced code to affect the `World` state [OpenRA.Game/World.cs:162-167]().
*   **Server Logic**: The `Server` class handles client connections, lobby management, and order broadcasting [OpenRA.Game/Server/Server.cs:49-145]().

### Code Entity Map: Order Flow
This diagram tracks how a player command (Order) moves from the UI to the game simulation.

```mermaid
sequenceDiagram
    participant UI as "UI/Input"
    participant OM as "OrderManager"
    participant Conn as "NetworkConnection"
    participant Srv as "Server"
    participant W as "World"

    UI->>OM: IssueOrder(order)
    OM->>Conn: Send(order)
    Conn->>Srv: TCP Packet
    Srv->>Srv: Timestamp Order for Frame X
    Srv->>Conn: Broadcast Order for Frame X
    Conn->>OM: Receive Order
    Note over OM: Wait until LocalFrame == X
    OM->>W: ProcessOrder(order)
    W->>W: Actor Trait Logic executes
```

For details, see [Order Processing and Networking](#3.4).

Sources:
- [OpenRA.Game/Network/Order.cs:19-45]()
- [OpenRA.Game/Network/OrderManager.cs:22-50]()
- [OpenRA.Game/Server/Server.cs:238-305]()
- [OpenRA.Game/Network/UnitOrders.cs:48-51]()

---

# Page: Game Orchestration and Lifecycle

# Game Orchestration and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/ExternalMods.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/InstalledMods.cs
- OpenRA.Game/Map/ActorInitializer.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/SyncReport.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/Platform.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Primitives/PlayerDictionary.cs
- OpenRA.Game/Scripting/ScriptContext.cs
- OpenRA.Game/Scripting/ScriptMemberWrapper.cs
- OpenRA.Game/Scripting/ScriptTypes.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/ExceptionHandler.cs
- OpenRA.Game/Support/Program.cs
- OpenRA.Game/UtilityCommands/ClearInvalidModRegistrationsCommand.cs
- OpenRA.Game/UtilityCommands/RegisterModCommand.cs
- OpenRA.Game/UtilityCommands/UnregisterModCommand.cs
- OpenRA.Game/World.cs
- OpenRA.Launcher/App.config
- OpenRA.Launcher/Program.cs
- OpenRA.Launcher/Properties/launchSettings.json
- OpenRA.Mods.Cnc/Traits/Chronoshiftable.cs
- OpenRA.Mods.Cnc/Traits/ConyardChronoReturn.cs
- OpenRA.Mods.Common/ActorInitializer.cs
- OpenRA.Mods.Common/Effects/SpriteAnnotation.cs
- OpenRA.Mods.Common/Effects/SpriteEffect.cs
- OpenRA.Mods.Common/Graphics/ActorPreview.cs
- OpenRA.Mods.Common/Graphics/SpriteActorPreview.cs
- OpenRA.Mods.Common/Scripting/Global/ActorGlobal.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/Traits/Player/PlayerRadarTerrain.cs
- OpenRA.Mods.Common/Traits/Render/LeavesTrails.cs
- OpenRA.Mods.Common/Traits/SupportPowers/SpawnActorPower.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/SystemInfoPromptLogic.cs
- OpenRA.Server/Program.cs
- OpenRA.Utility/Program.cs
- OpenRA.WindowsLauncher/App.config
- OpenRA.WindowsLauncher/Program.cs

</details>



## Purpose and Scope

This document explains how OpenRA orchestrates the complete lifecycle of a game session, from application startup through the main game loop to shutdown. It covers initialization, mod loading, connection handling, game session creation, the tick-based game loop, and cleanup.

For information about the World simulation internals and Actor ticking, see World and Simulation. For network synchronization and order processing, see Order Processing and Networking. For mod configuration and data loading, see Configuration System Architecture.

---

## System Overview

```mermaid
graph TB
    subgraph "Startup Phase"
        Args["Arguments.Empty / CLI"]
        Settings["Settings.yaml"]
        Platform["Platform.OverrideEngineDir"]
        Renderer["Renderer / Sound"]
    end
    
    subgraph "Mod Loading Phase"
        Manifest["Manifest (mod.yaml)"]
        ModData["ModData"]
        ObjectCreator["ObjectCreator"]
        Rules["Ruleset.LoadDefaults"]
        MapCache["MapCache"]
    end
    
    subgraph "Connection Phase"
        ConnType{Connection Type}
        Local["JoinLocal (EchoConnection)"]
        Server["JoinServer (NetworkConnection)"]
        Replay["JoinReplay (ReplayConnection)"]
        OrderManager["OrderManager"]
    end
    
    subgraph "Session Phase"
        Lobby["LobbyLogic / Session"]
        MapSelect["MapPreview / MapCache"]
        StartGame["Game.StartGame"]
        WorldCreate["World Constructor"]
        LoadComplete["World.LoadComplete"]
    end
    
    subgraph "Runtime Phase"
        Loop["Game.Loop"]
        LogicTick["Game.LogicTick"]
        WorldTick["World.Tick"]
        RenderTick["Game.RenderTick"]
    end
    
    Args --> Settings
    Settings --> Platform
    Platform --> Renderer
    Renderer --> Manifest
    Manifest --> ModData
    ModData --> ObjectCreator
    ObjectCreator --> Rules
    ModData --> MapCache
    
    Rules --> ConnType
    ConnType --> Local
    ConnType --> Server
    ConnType --> Replay
    Local --> OrderManager
    Server --> OrderManager
    Replay --> OrderManager
    
    OrderManager --> Lobby
    Lobby --> MapSelect
    MapSelect --> StartGame
    StartGame --> WorldCreate
    WorldCreate --> LoadComplete
    
    LoadComplete --> Loop
    Loop --> LogicTick
    LogicTick --> WorldTick
    Loop --> RenderTick
    RenderTick --> Loop
```

**System Lifecycle Flow**  
The diagram shows the complete lifecycle from startup through the main loop. Each phase initializes the next, with the Runtime Phase running continuously until game exit.

Sources: [OpenRA.Game/Game.cs:335-532](), [OpenRA.Game/ModData.cs:56-133](), [OpenRA.Game/Network/Session.cs:15-30]()

---

## Application Initialization

### Entry Point and Argument Processing

The application enters through `Game.InitializeAndRun()`, which parses command-line arguments and delegates to the initialization pipeline. In utility mode, `Program.Main` handles mod-specific command execution.

```mermaid
graph LR
    Main["Program.Main (Utility)"]
    InitAndRun["Game.InitializeAndRun"]
    Init["Game.Initialize"]
    Run["Game.Run"]
    Loop["Game.Loop"]
    
    Main --> InitAndRun
    InitAndRun --> Init
    Init --> Run
    Run --> Loop
```

**Application Entry Flow**  
The main entry point initializes settings and begins the game loop.

Sources: [OpenRA.Game/Game.cs:335-342](), [OpenRA.Utility/Program.cs:34-51]()

### Settings and Platform Initialization

```mermaid
graph TB
    InitSettings["Game.InitializeSettings"]
    EngineDir["Platform.OverrideEngineDir"]
    EngineVersion["Game.EngineVersion"]
    Mods["InstalledMods"]
    ExternalMods["ExternalMods"]
    
    InitSettings --> EngineDir
    EngineDir --> EngineVersion
    EngineVersion --> Mods
    Mods --> ExternalMods
```

**Settings and Platform Initialization**  
Settings are loaded from disk, platform directories are resolved, and available mods are enumerated via `InstalledMods`.

Sources: [OpenRA.Game/Game.cs:330-333](), [OpenRA.Game/Game.cs:344-431](), [OpenRA.Utility/Program.cs:55-83]()

### Renderer and Sound System Creation

The initialization sequence creates platform-specific renderer and sound systems:

| Step | Code Entity | Purpose |
|------|-------------|---------|
| 1 | `Game.CreatePlatform()` | Loads `IPlatform` implementation from platform DLL |
| 2 | `new Renderer(platform, ...)` | Initializes graphics backend |
| 3 | `new Sound(platform, ...)` | Initializes audio backend via `Sound.Initialize` |
| 4 | Fallback loop | Tries alternative platforms if initialization fails |

Sources: [OpenRA.Game/Game.cs:432-456](), [OpenRA.Game/Game.cs:461-472](), [OpenRA.Game/ModData.cs:171-172]()

---

## Mod Loading Pipeline

### ModData Initialization

The `ModData` class coordinates loading of all mod assets:

```mermaid
graph TB
    ModData["ModData Constructor"]
    Manifest["Manifest (mod.yaml)"]
    ObjCreator["ObjectCreator"]
    PackageLoaders["IPackageLoader[]"]
    ModFiles["FileSystem (FS)"]
    
    GlobalModData["IGlobalModData"]
    FluentProvider["FluentProvider.Initialize"]
    LoadScreen["ILoadScreen"]
    
    Loaders["Asset Loaders"]
    SoundLoaders["ISoundLoader[]"]
    SpriteLoaders["ISpriteLoader[]"]
    VideoLoaders["IVideoLoader[]"]
    SequenceLoader["ISpriteSequenceLoader"]
    
    Hotkeys["HotkeyManager"]
    Cursors["ParseCursors"]
    MapCache["MapCache"]
    
    ModData --> Manifest
    Manifest --> ObjCreator
    ObjCreator --> PackageLoaders
    PackageLoaders --> ModFiles
    ModFiles --> GlobalModData
    GlobalModData --> FluentProvider
    FluentProvider --> LoadScreen
    LoadScreen --> Loaders
    Loaders --> SoundLoaders
    Loaders --> SpriteLoaders
    Loaders --> VideoLoaders
    Loaders --> SequenceLoader
    Loaders --> Hotkeys
    Loaders --> Cursors
    Loaders --> MapCache
```

Sources: [OpenRA.Game/ModData.cs:56-133]()

### Ruleset Loading

Rules define game entities and are loaded lazily. `Ruleset.LoadDefaults` handles the initial load for the mod.

```mermaid
graph LR
    DefaultRules["ModData.DefaultRules"]
    GetRulesYaml["ModData.GetRulesYaml"]
    RulesetLoad["Ruleset.LoadDefaults"]
    ObjectCreator["ObjectCreator"]
    
    DefaultRules --> GetRulesYaml
    GetRulesYaml --> RulesetLoad
    RulesetLoad --> ObjectCreator
```

Sources: [OpenRA.Game/ModData.cs:48-49](), [OpenRA.Game/ModData.cs:113](), [OpenRA.Game/ModData.cs:190-194]()

### Map Cache Initialization

The `MapCache` scans map folders defined in the manifest and loads metadata into `MapPreview` objects.

```mermaid
graph TB
    LoadMaps["MapCache.LoadMaps"]
    EnumDirs["Manifest.MapFolders"]
    OpenPkg["ModFiles.OpenPackage"]
    Tracker["MapDirectoryTracker"]
    
    LoadMap["LoadMapInternal"]
    ComputeUID["Map.ComputeUID"]
    Preview["MapPreview.UpdateFromMapWithoutOwningPackage"]
    
    LoadMaps --> EnumDirs
    EnumDirs --> OpenPkg
    OpenPkg --> Tracker
    EnumDirs --> LoadMap
    LoadMap --> ComputeUID
    ComputeUID --> Preview
```

Sources: [OpenRA.Game/Map/MapCache.cs:84-135](), [OpenRA.Game/Map/MapCache.cs:142-176](), [OpenRA.Game/Map/MapPreview.cs:68-88]()

---

## Connection and Session Management

### Connection Types

`OrderManager` handles the communication layer via different `IConnection` implementations:

| Connection | Description | Use Case |
|------------|-------------|----------|
| `EchoConnection` | Loopback connection | Local single-player, Shellmap |
| `NetworkConnection` | TCP/IP connection | Multiplayer client |
| `ReplayConnection` | File stream connection | Replay playback |

Sources: [OpenRA.Game/Game.cs:68-113](), [OpenRA.Game/Network/UnitOrders.cs:108-114]()

### Joining a Session

The `Game` class provides entry points for creating connections and managing the `OrderManager` instance.

```mermaid
sequenceDiagram
    participant Client
    participant Game
    participant OrderMgr as OrderManager
    participant Connection
    participant Server
    
    Client->>Game: JoinServer(endpoint, password)
    Game->>Connection: new NetworkConnection(endpoint)
    Game->>OrderMgr: new OrderManager(connection)
    Game->>Game: JoinInner(orderManager)
    
    Note over Connection,Server: Handshake Phase
    Server->>Connection: HandshakeRequest (Order)
    Connection->>Server: HandshakeResponse (Order)
    
    Note over OrderMgr: Connected - Lobby Phase
```

Sources: [OpenRA.Game/Game.cs:66-81](), [OpenRA.Game/Game.cs:89-104](), [OpenRA.Game/Server/Server.cs:196-225]()

### Server Lifecycle

The `Server` class manages the server-side state machine and client list.

```mermaid
stateDiagram-v2
    [*] --> WaitingPlayers
    WaitingPlayers --> GameStarted: LobbyCommands.StartGame
    GameStarted --> ShuttingDown: Server.Shutdown()
    ShuttingDown --> [*]
    
    note right of WaitingPlayers
        - Accept TCP connections
        - Process LobbyCommands
        - Sync LobbyInfo
    end note
```

Sources: [OpenRA.Game/Server/Server.cs:33-46](), [OpenRA.Game/Server/Server.cs:157-161](), [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:160-187]()

---

## Game Session Creation

### Starting a Game

`Game.StartGame` orchestrates the transition from lobby to active simulation.

```mermaid
sequenceDiagram
    participant Game
    participant OrderMgr as OrderManager
    participant ModData
    participant World
    participant WorldRenderer
    
    Game->>Game: BeforeGameStart()
    Game->>ModData: PrepareMap(map)
    Note over ModData: InitializeLoaders, LoadSprites
    
    Game->>OrderMgr: OrderManager.World = new World(...)
    OrderMgr->>World: World Constructor
    
    Game->>WorldRenderer: new WorldRenderer(modData, world)
    Game->>World: LoadComplete(worldRenderer)
    Game->>Game: AfterGameStart()
```

Sources: [OpenRA.Game/Game.cs:187-261](), [OpenRA.Game/ModData.cs:176-188]()

### World Initialization

The `World` constructor initializes spatial indexes and system traits.

```mermaid
graph TB
    WorldCtor["World Constructor"]
    
    OrderGen["DefaultOrderGenerator"]
    GameSpeed["GameSpeed / Timestep"]
    Random["SharedRandom / LocalRandom"]
    
    WorldActor["SystemActors.World Actor"]
    Traits["TraitDictionary"]
    
    WorldCtor --> OrderGen
    WorldCtor --> GameSpeed
    WorldCtor --> Random
    WorldCtor --> WorldActor
    WorldActor --> Traits
```

Sources: [OpenRA.Game/World.cs:178-235](), [OpenRA.Game/World.cs:42-44]()

---

## Main Game Loop

### Loop Structure

`Game.Loop()` manages the timing for logic updates and rendering.

```mermaid
graph TB
    Loop["Game.Loop"]
    
    JankCheck["TimestepJankThreshold (250ms)"]
    LogicTick["Game.LogicTick"]
    RenderTick["Game.RenderTick"]
    Sleep["Thread.Sleep"]
    
    Loop --> JankCheck
    JankCheck --> LogicTick
    LogicTick --> RenderTick
    RenderTick --> Sleep
    Sleep --> Loop
```

Sources: [OpenRA.Game/Game.cs:771-909](), [OpenRA.Game/Game.cs:37]()

### LogicTick and World.Tick

Logic updates are processed in fixed intervals. `OrderManager.TryTick` determines if the simulation can advance.

```mermaid
sequenceDiagram
    participant Game
    participant OrderMgr as OrderManager
    participant World
    participant Actors
    
    Game->>OrderMgr: TryTick()
    Note over OrderMgr: Process Network Orders
    
    OrderMgr->>World: Tick()
    World->>World: TickWorld()
    
    loop Every Actor
        World->>Actors: actor.Tick()
    end
    
    loop Every Effect
        World->>World: effect.Tick()
    end
```

Sources: [OpenRA.Game/Game.cs:625-673](), [OpenRA.Game/World.cs:413-455]()

### RenderTick

Rendering occurs as fast as possible or at a capped rate, independent of logic.

| Phase | Responsibility |
|-------|----------------|
| `BeginFrame` | Reset frame buffers and timers |
| `PrepareRenderables` | Collect render data from World and UI |
| `Draw` | Submit draw calls to `Renderer` |
| `EndFrame` | Present frame to screen |

Sources: [OpenRA.Game/Game.cs:701-769]()

---

## Shutdown and Cleanup

### Disconnect and Disposal

`Game.Disconnect()` cleans up the current session.

```mermaid
graph LR
    Disconnect["Game.Disconnect"]
    DisposeOM["OrderManager.Dispose"]
    DisposeWR["WorldRenderer.Dispose"]
    LoadShell["Game.LoadShellMap"]
    
    Disconnect --> DisposeOM
    DisposeOM --> DisposeWR
    DisposeWR --> LoadShell
```

Sources: [OpenRA.Game/Game.cs:946-953](), [OpenRA.Game/Game.cs:199-200]()

### Application Exit

`Game.Exit()` terminates the process by breaking the `Game.Loop`.

Sources: [OpenRA.Game/Game.cs:941-944](), [OpenRA.Game/Game.cs:911-938]()

---

# Page: Actor-Trait-Activity System

# Actor-Trait-Activity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/Activities/Activity.cs
- OpenRA.Game/Actor.cs
- OpenRA.Game/Exts.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/Map/CellLayer.cs
- OpenRA.Game/Map/CellRegion.cs
- OpenRA.Game/Map/MapCoordsRegion.cs
- OpenRA.Game/Map/ProjectedCellRegion.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/Scripting/ScriptMemberExts.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/PerfTickLogger.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Game/Sync.cs
- OpenRA.Game/TraitDictionary.cs
- OpenRA.Game/Traits/ActivityUtils.cs
- OpenRA.Game/Traits/TraitsInterfaces.cs
- OpenRA.Mods.Cnc/UtilityCommands/ImportGen1MapCommand.cs
- OpenRA.Mods.Cnc/UtilityCommands/ImportGen2MapCommand.cs
- OpenRA.Mods.Cnc/UtilityCommands/ImportRedAlertMapCommand.cs
- OpenRA.Mods.Cnc/UtilityCommands/ImportTiberianDawnMapCommand.cs
- OpenRA.Mods.Cnc/UtilityCommands/ImportTiberianSunMapCommand.cs
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/Activities/FindAndDeliverResources.cs
- OpenRA.Mods.Common/Activities/HarvestResource.cs
- OpenRA.Mods.Common/Activities/Move/Move.cs
- OpenRA.Mods.Common/Activities/Move/MoveAdjacentTo.cs
- OpenRA.Mods.Common/Activities/Move/MoveOnto.cs
- OpenRA.Mods.Common/Activities/Move/MoveWithinRange.cs
- OpenRA.Mods.Common/FileFormats/IniFile.cs
- OpenRA.Mods.Common/Graphics/BorderedRegionRenderable.cs
- OpenRA.Mods.Common/Pathfinder/CellInfo.cs
- OpenRA.Mods.Common/Pathfinder/HierarchicalPathFinder.cs
- OpenRA.Mods.Common/Pathfinder/PathSearch.cs
- OpenRA.Mods.Common/Traits/Air/Aircraft.cs
- OpenRA.Mods.Common/Traits/Harvester.cs
- OpenRA.Mods.Common/Traits/Mobile.cs
- OpenRA.Mods.Common/Traits/RejectsOrders.cs
- OpenRA.Mods.Common/Traits/Render/RenderSprites.cs
- OpenRA.Mods.Common/Traits/Render/WithCargoPipsDecoration.cs
- OpenRA.Mods.Common/Traits/World/ActorMap.cs
- OpenRA.Mods.Common/Traits/World/Locomotor.cs
- OpenRA.Mods.Common/Traits/World/PathFinder.cs
- OpenRA.Mods.Common/Traits/World/ValidateOrder.cs
- OpenRA.Mods.Common/TraitsInterfaces.cs
- OpenRA.Mods.Common/UtilityCommands/Documentation/ExtractEmmyLuaAPI.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/SpawnSelectorTooltipLogic.cs
- OpenRA.Mods.Common/Widgets/MapPreviewWidget.cs
- OpenRA.Test/OpenRA.Game/ActorInfoTest.cs
- OpenRA.Test/OpenRA.Game/CPosTest.cs
- OpenRA.Test/OpenRA.Game/CoordinateTest.cs
- OpenRA.Test/OpenRA.Game/FluentTest.cs
- OpenRA.Test/OpenRA.Game/MediatorTest.cs
- OpenRA.Test/OpenRA.Game/MiniYamlTest.cs
- OpenRA.Test/OpenRA.Game/OrderTest.cs
- OpenRA.Test/OpenRA.Game/PlatformTest.cs
- OpenRA.Test/OpenRA.Game/PngTest.cs
- OpenRA.Test/OpenRA.Game/StreamExtsTests.cs
- OpenRA.Test/OpenRA.Game/VariableExpressionTest.cs

</details>



**Purpose**: This document explains OpenRA's core entity-component-behavior architecture. It covers how game entities (Actors) are composed of data-driven components (Traits) that execute sequential actions (Activities) through a flexible condition-based system.

For information about data-driven entity definitions in YAML, see [Entity Definitions and Rules](). For world simulation and tick processing, see [World and Simulation]().

---

## System Architecture Overview

OpenRA implements a sophisticated entity-component system where:
- **Actors** are entity containers with unique identities.
- **Traits** are components providing capabilities and data.
- **Activities** are stateful action sequences executed over time.
- **Conditions** dynamically enable/disable trait behavior.

Title: Actor System Architecture
```mermaid
graph TB
    subgraph "Actor Entity [OpenRA.Game/Actor.cs]"
        ActorID["Actor<br/>ActorID, Owner, Info"]
        TraitDict["TraitDictionary<br/>Component Storage"]
        CurrentActivity["CurrentActivity<br/>Activity Chain"]
        ConditionCache["Condition Cache<br/>string → count"]
    end
    
    subgraph "Trait Components [OpenRA.Game/Traits/TraitsInterfaces.cs]"
        TraitInfo["TraitInfo<br/>Immutable Definition"]
        Trait["Trait Instance<br/>Runtime State"]
        ITickInterface["ITick"]
        IMoveInterface["IMove"]
        IRenderInterface["IRender"]
    end
    
    subgraph "Activity Behaviors [OpenRA.Game/Activities/Activity.cs]"
        ActivityBase["Activity<br/>State Machine"]
        ChildActivity["Child Activity"]
        NextActivity["Next Activity"]
    end
    
    subgraph "Condition System [OpenRA.Game/Actor.cs]"
        GrantCondition["GrantCondition()"]
        RevokeCondition["RevokeCondition()"]
        ConditionState["ConditionState<br/>Tokens + Notifiers"]
    end
    
    ActorID --> TraitDict
    ActorID --> CurrentActivity
    ActorID --> ConditionCache
    
    TraitInfo -->|"Create(init)"| Trait
    Trait -.->|"implements"| ITickInterface
    Trait -.->|"implements"| IMoveInterface
    Trait -.->|"implements"| IRenderInterface
    
    TraitDict -->|"stores"| Trait
    
    ActivityBase --> ChildActivity
    ActivityBase --> NextActivity
    CurrentActivity -->|"executes"| ActivityBase
    
    GrantCondition --> ConditionState
    RevokeCondition --> ConditionState
    ConditionState -->|"notifies"| Trait
    
    Trait -->|"QueueActivity()"| ActivityBase
```

**Sources**: [OpenRA.Game/Actor.cs:36-127](), [OpenRA.Game/Traits/TraitsInterfaces.cs:108-116](), [OpenRA.Game/Activities/Activity.cs:49-93]()

---

## Actor: The Entity Container

The `Actor` class is the central entity type. Each actor represents a single game object (unit, building, projectile) with a unique identity assigned by the `World`.

### Core Actor Properties

| Property | Type | Description |
|----------|------|-------------|
| `ActorID` | `uint` | Unique identifier assigned at creation via `world.NextAID()` [OpenRA.Game/Actor.cs:142]() |
| `Owner` | `Player` | The player who owns this actor [OpenRA.Game/Actor.cs:55]() |
| `Info` | `ActorInfo` | Immutable definition loaded from YAML [OpenRA.Game/Actor.cs:49]() |
| `World` | `World` | The world simulation this actor exists in [OpenRA.Game/Actor.cs:51]() |
| `IsInWorld` | `bool` | Whether actor is currently in the world [OpenRA.Game/Actor.cs:57]() |
| `CurrentActivity` | `Activity` | Currently executing activity chain [OpenRA.Game/Actor.cs:62-66]() |

### Actor Lifecycle

Title: Actor Lifecycle States
```mermaid
stateDiagram-v2
    [*] --> Created: new Actor()
    Created --> Initialized: Created()
    Initialized --> AddedToWorld: World.Add()
    AddedToWorld --> Ticking: Each Frame
    Ticking --> Ticking: Tick()
    Ticking --> RemovedFromWorld: World.Remove()
    RemovedFromWorld --> Disposed: Dispose()
    Disposed --> [*]
    
    AddedToWorld --> INotifyCreated
    AddedToWorld --> INotifyAddedToWorld
    RemovedFromWorld --> INotifyRemovedFromWorld
    Disposed --> INotifyActorDisposing
```

**Sources**: [OpenRA.Game/Actor.cs:129-269](), [OpenRA.Game/Traits/TraitsInterfaces.cs:153-162]()

### Actor Construction and Initialization

Actors are created using an `ActorInitializer` which contains a `TypeDictionary` of initial values (e.g., `Location`, `Owner`).

1. **Construction Phase**: Traits are instantiated via `TraitInfo.Create(init)` in the order defined by `TraitsInConstructOrder()` [OpenRA.Game/Actor.cs:168-171]().
2. **Trait Caching**: Common interfaces (like `IHealth`, `IFacing`) are cached directly on the `Actor` object for high-performance access [OpenRA.Game/Actor.cs:178-191]().
3. **Initialization Phase**: `INotifyCreated.Created()` is called on all traits after all have been added [OpenRA.Game/Actor.cs:258-261]().

**Sources**: [OpenRA.Game/Actor.cs:129-209](), [OpenRA.Game/GameRules/ActorInfo.cs:104-167]()

---

## Trait System: Component Architecture

Traits provide capabilities to actors. OpenRA uses a split between immutable definitions (`TraitInfo`) and runtime state (`Trait`).

### TraitInfo vs Trait Instances

| Class | Lifespan | Mutability | Purpose |
|-------|----------|------------|---------|
| `TraitInfo` | Permanent | Immutable | Definition loaded from YAML [OpenRA.Game/GameRules/ActorInfo.cs:23-38]() |
| `Trait` | Per-Actor | Mutable | Runtime state (e.g., `HP`, `Location`) [OpenRA.Game/Actor.cs:170]() |

Title: Trait Data Flow
```mermaid
graph TB
    YAML["MiniYaml Node<br/>[OpenRA.Game/MiniYaml.cs]"]
    ActorInfo["ActorInfo<br/>[OpenRA.Game/GameRules/ActorInfo.cs]"]
    TraitInfo["TraitInfo (e.g., MobileInfo)<br/>[OpenRA.Mods.Common/Traits/Mobile.cs]"]
    
    ActorInstance["Actor Instance<br/>[OpenRA.Game/Actor.cs]"]
    TraitInstance["Trait Instance (e.g., Mobile)<br/>[OpenRA.Mods.Common/Traits/Mobile.cs]"]
    
    YAML -->|"parsed by FieldLoader"| TraitInfo
    ActorInfo -->|"contains"| TraitInfo
    TraitInfo -->|"Create(init)"| TraitInstance
    ActorInstance -->|"AddTrait()"| TraitInstance
```

**Sources**: [OpenRA.Game/GameRules/ActorInfo.cs:38-66](), [OpenRA.Game/Actor.cs:168-171]()

### Core Trait Interfaces

Traits interact with the engine and each other via interfaces defined in `TraitsInterfaces.cs`.

| Interface | Method | Purpose |
|-----------|--------|---------|
| `ITick` | `Tick(Actor self)` | Logic updated every game tick [OpenRA.Game/Traits/TraitsInterfaces.cs:109]() |
| `IRender` | `Render(...)` | Returns visual primitives for drawing [OpenRA.Game/Traits/TraitsInterfaces.cs:112-116]() |
| `IHealth` | `InflictDamage(...)` | Handles damage and death logic [OpenRA.Game/Traits/TraitsInterfaces.cs:52-62]() |
| `IIssueOrder` | `IssueOrder(...)` | Generates `Order` objects from player input [OpenRA.Game/Traits/TraitsInterfaces.cs:122-126]() |
| `IResolveOrder`| `ResolveOrder(...)` | Acts upon a network-synced `Order` [OpenRA.Game/Traits/TraitsInterfaces.cs:149]() |

**Sources**: [OpenRA.Game/Traits/TraitsInterfaces.cs:108-232]()

### Conditional Traits

Traits can be dynamically enabled or disabled using the `Condition` system. Many traits inherit from `ConditionalTrait<TInfo>` or `PausableConditionalTrait<TInfo>` [OpenRA.Mods.Common/Traits/Mobile.cs:173]().

- `IsTraitDisabled`: Returns true if the required condition is not met [OpenRA.Game/Traits/TraitsInterfaces.cs:227]().
- `GrantCondition(string condition)`: Enables a condition on the actor, returning a token [OpenRA.Game/Actor.cs:577]().
- `RevokeCondition(int token)`: Removes a condition using the token [OpenRA.Game/Actor.cs:596]().

**Sources**: [OpenRA.Game/Actor.cs:558-623](), [OpenRA.Mods.Common/Traits/Air/Aircraft.cs:35-37]()

---

## Activity System: Sequential Behavior

Activities are stateful actions (like moving, attacking, or harvesting) that span multiple game ticks. They are stored as a linked list/stack on the `Actor`.

### Activity State Machine

Activities transition through states defined in `ActivityState`: `Queued`, `Active`, `Canceling`, `Done`.

Title: Activity State Transitions
```mermaid
stateDiagram-v2
    [*] --> Queued: QueueActivity()
    Queued --> Active: First Tick (OnFirstRun)
    Active --> Active: Tick() returns false
    Active --> Done: Tick() returns true
    Active --> Canceling: Cancel() called
    Canceling --> Done: Tick() returns true
    Done --> [*]: NextActivity or Idle
```

**Sources**: [OpenRA.Game/Activities/Activity.cs:21-47](), [OpenRA.Game/Activities/Activity.cs:95-140]()

### Composition and Nesting

Activities support complex behaviors through:
- **Chaining**: `NextActivity` runs after the current one finishes [OpenRA.Game/Activities/Activity.cs:54]().
- **Children**: `ChildActivity` runs *before* the parent's logic if `ChildHasPriority` is true [OpenRA.Game/Activities/Activity.cs:53, 212-226]().

### Example: Movement Activity

The `Move` activity [OpenRA.Mods.Common/Activities/Move/Move.cs:22]() interacts with the `Mobile` trait to navigate the map.

1. `OnFirstRun`: Requests a path from `Mobile.PathFinder` [OpenRA.Mods.Common/Activities/Move/Move.cs:122-140]().
2. `Tick`: 
   - Checks if `Mobile` is paused/disabled [OpenRA.Mods.Common/Activities/Move/Move.cs:154]().
   - Pops the next cell from the path [OpenRA.Mods.Common/Activities/Move/Move.cs:182]().
   - Calls `Mobile.SetLocation()` to update the actor's spatial presence [OpenRA.Mods.Common/Activities/Move/Move.cs:215]().
   - Returns `true` (Done) when the destination is reached [OpenRA.Mods.Common/Activities/Move/Move.cs:160]().

**Sources**: [OpenRA.Mods.Common/Activities/Move/Move.cs:22-226](), [OpenRA.Mods.Common/Traits/Mobile.cs:173-175]()

---

## Integration: Harvester Example

The `Harvester` trait [OpenRA.Mods.Common/Traits/Harvester.cs:91]() illustrates how traits, activities, and conditions work together.

1. **Initialization**: `Harvester.Created()` queues a `FindAndDeliverResources` activity [OpenRA.Mods.Common/Traits/Harvester.cs:115-124]().
2. **Condition Management**: `UpdateCondition()` grants/revokes an `EmptyCondition` based on `IsEmpty` state [OpenRA.Mods.Common/Traits/Harvester.cs:147-158]().
3. **Activity Interaction**: `Harvester.OnDockTick()` handles resource transfer while a `Dock` activity is active [OpenRA.Mods.Common/Traits/Harvester.cs:176-202]().
4. **Data Dependency**: Requires `IStoresResources` to manage the actual resource counts [OpenRA.Mods.Common/Traits/Harvester.cs:109]().

**Sources**: [OpenRA.Mods.Common/Traits/Harvester.cs:22-208](), [OpenRA.Mods.Common/Activities/FindAndDeliverResources.cs]()

---

## Performance and Synchronization

### Sync System
OpenRA is a deterministic engine. Traits that affect simulation state must implement `ISync` or use `[Sync]` attributes on fields. The engine calculates a `SyncHash` for these traits every tick to ensure all clients in a multiplayer game are in the same state [OpenRA.Game/Actor.cs:41-47, 111]().

### Optimization
- **TraitDictionary**: Uses a specialized `TypeDictionary` for fast lookup of traits by interface [OpenRA.Game/Actor.cs:398-411]().
- **Trait Caching**: The `Actor` constructor pre-calculates lists of traits implementing `ITick`, `IRender`, etc., to avoid interface checks during the main loop [OpenRA.Game/Actor.cs:168-208]().

**Sources**: [OpenRA.Game/Actor.cs:168-208](), [OpenRA.Game/Sync.cs]()

---

# Page: World and Simulation

# World and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/CPos.cs
- OpenRA.Game/CVec.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/MPos.cs
- OpenRA.Game/Map/CellLayerBase.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapGrid.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/Map/ProjectedCellLayer.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Primitives/ActionQueue.cs
- OpenRA.Game/Primitives/Int32Matrix4x4.cs
- OpenRA.Game/Primitives/SpatiallyPartitioned.cs
- OpenRA.Game/Primitives/float2.cs
- OpenRA.Game/Primitives/int2.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Traits/Player/FrozenActorLayer.cs
- OpenRA.Game/Traits/Player/Shroud.cs
- OpenRA.Game/Traits/World/ScreenMap.cs
- OpenRA.Game/WAngle.cs
- OpenRA.Game/WDist.cs
- OpenRA.Game/WPos.cs
- OpenRA.Game/WRot.cs
- OpenRA.Game/WVec.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ShroudExts.cs
- OpenRA.Mods.Common/Traits/Modifiers/FrozenUnderFog.cs
- OpenRA.Mods.Common/Traits/Modifiers/HiddenUnderFog.cs
- OpenRA.Mods.Common/Traits/Modifiers/HiddenUnderShroud.cs
- OpenRA.Mods.Common/Traits/Player/DeveloperMode.cs
- OpenRA.Mods.Common/Traits/Render/SelectionDecorationsBase.cs
- OpenRA.Mods.Common/Traits/Render/WithDecorationBase.cs
- OpenRA.Mods.Common/Traits/World/CrateSpawner.cs
- OpenRA.Mods.Common/Traits/World/MapBuildRadius.cs
- OpenRA.Mods.Common/Traits/World/MapCreeps.cs
- OpenRA.Mods.Common/Traits/World/MapOptions.cs
- OpenRA.Mods.Common/Traits/World/ScriptLobbyDropdown.cs
- OpenRA.Mods.Common/Traits/World/WeatherOverlay.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/PerfDebugLogic.cs
- OpenRA.Test/OpenRA.Game/ActionQueueTest.cs
- OpenRA.Test/OpenRA.Game/SpatiallyPartitionedTest.cs

</details>



The World and Simulation systems represent the state and progression of an active game session. While the Map system defines the static environment, the `World` class manages the dynamic entities (Actors), spatial indexing, and the deterministic "tick" that advances the simulation.

## The World Class

The `World` class is the central hub for a running game. It transitions from a static `Map` to a live simulation by initializing players, actors, and traits.

### World Lifecycle and Types
OpenRA uses different `WorldType` constants to distinguish between gameplay modes:
*   **Regular**: A standard gameplay session.
*   **Shellmap**: The background map running behind the main menu.
*   **Editor**: A specialized world state for the map editor.

Sources: [OpenRA.Game/World.cs:28-28](), [OpenRA.Game/World.cs:178-210]()

### Key Components of World
The `World` aggregates several critical sub-systems:
*   **TraitDictionary**: Internal storage for all traits across all actors, allowing for efficient type-based lookups.
*   **ActorMap**: Provides spatial queries to find actors at specific cell or world locations.
*   **ScreenMap**: Maps actors to screen-space rectangles for input handling and rendering.
*   **OrderManager**: Bridges the world simulation with the networking/input layer.

Sources: [OpenRA.Game/World.cs:32-48](), [OpenRA.Game/World.cs:202-210]()

## Simulation Progression (Ticking)

OpenRA is a deterministic engine. The simulation advances in discrete steps called "Ticks". The duration of a tick is defined by the `Timestep`, derived from the `GameSpeed` selected in the lobby.

### The Tick Loop
The simulation follows a strict order to ensure determinism across clients:

```mermaid
sequenceDiagram
    participant OM as OrderManager
    participant W as World
    participant A as Actor
    participant T as Trait
    participant E as Effects

    OM->>W: Tick()
    W->>W: Process FrameEndActions
    W->>A: Tick() for each Actor
    A->>T: ITick.Tick()
    W->>E: Tick() for each Effect
    W->>W: Increment WorldTick
```

Sources: [OpenRA.Game/World.cs:42-46](), [OpenRA.Game/World.cs:574-620]()

### Deterministic Randomness
To maintain synchronization in multiplayer, the world provides two random number generators:
1.  **SharedRandom**: A `MersenneTwister` seeded with a value from the `LobbyInfo`. Used for gameplay-affecting logic (e.g., weapon spread).
2.  **LocalRandom**: Used for non-synced, cosmetic effects (e.g., bird ambient sounds).

Sources: [OpenRA.Game/World.cs:51-53](), [OpenRA.Game/World.cs:199-200]()

## Spatial Indexing and Visibility

Efficiently finding actors in a large world is handled by the `ActorMap` and `ScreenMap`.

### Spatial Partitioning
Actors are indexed spatially to avoid $O(n^2)$ complexity when checking for collisions or proximity.
*   **ActorMap**: Tracks which actors occupy which `CPos` (Cells).
*   **ScreenMap**: Tracks where actors appear in the viewport for mouse interaction.

Sources: [OpenRA.Game/World.cs:204-205](), [OpenRA.Game/Traits/World/ScreenMap.cs:1-50]()

### Shroud and Fog of War
Visibility is determined per-player via the `Shroud` and `Fog` systems. The `World` provides helper methods to check if an entity is obscured for the `RenderPlayer`.

| Method | Logic |
| :--- | :--- |
| `FogObscures` | Returns true if the area is currently under Fog (not visible). |
| `ShroudObscures` | Returns true if the area has never been explored (black). |

Sources: [OpenRA.Game/World.cs:106-112](), [OpenRA.Game/Traits/Player/Shroud.cs:1-40]()

## Player Management

The `World` maintains an array of `Player` objects. Each player is associated with a `Session.Client` (in multiplayer) or a `PlayerReference` (for AI/Neutral/Map players).

### Player Entities and Masks
Players are identified by a unique bit in a `LongBitSet<PlayerBitMask>`. This allows for high-performance relationship checks (Ally/Enemy/Neutral) using bitwise operations.

```mermaid
graph LR
    subgraph "Code Entity Space"
        World["World Class"]
        Player["Player Class"]
        Mask["LongBitSet<PlayerBitMask>"]
        Trait["Trait (e.g. Shroud)"]
    end

    World -->|"Contains"| Player
    Player -->|"Identified by"| Mask
    Player -->|"Owns"| Trait
    
    subgraph "Logic Functions"
        CheckAlly["IsAlliedWith(other)"]
        CheckVis["IsVisible(pos)"]
    end

    Mask --> CheckAlly
    Trait --> CheckVis
```

Sources: [OpenRA.Game/Player.cs:39-58](), [OpenRA.Game/Player.cs:89-94](), [OpenRA.Game/World.cs:56-57]()

### Local vs Render Player
*   **LocalPlayer**: The player controlled by the human at the computer.
*   **RenderPlayer**: The player whose perspective is currently being rendered (usually the LocalPlayer, but changes when spectating or watching replays).

Sources: [OpenRA.Game/World.cs:68-104]()

## Map and World Interaction

The `World` is initialized from a `Map`. During this process, the engine converts YAML definitions into live objects.

### Map-to-World Data Flow

```mermaid
graph TD
    MapYaml["Map.ActorDefinitions (YAML)"]
    MapBin["Map.bin (Terrain)"]
    ObjectCreator["ObjectCreator"]
    World["World Instance"]

    MapYaml -->|"Parsed by"| ObjectCreator
    ObjectCreator -->|"Instantiates"| Actor["Live Actor"]
    MapBin -->|"Loaded into"| ActorMap["ActorMap / CellLayer"]
    Actor -->|"Added to"| World
    ActorMap -->|"Attached to"| World
```

Sources: [OpenRA.Game/World.cs:183-205](), [OpenRA.Game/Map/Map.cs:200-202](), [OpenRA.Game/ModData.cs:176-188]()

### Custom Rules and Overrides
If a map contains custom rules in its `map.yaml`, these are merged with the global `Ruleset` before the `World` is created. This allows maps to define unique units or modify weapon statistics without changing the base mod files.

Sources: [OpenRA.Game/Map/Map.cs:205-213](), [OpenRA.Game/Map/MapPreview.cs:157-184]()

---

# Page: Order Processing and Networking

# Order Processing and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Game.cs
- OpenRA.Game/Map/ActorInitializer.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Connection.cs
- OpenRA.Game/Network/Order.cs
- OpenRA.Game/Network/OrderIO.cs
- OpenRA.Game/Network/OrderManager.cs
- OpenRA.Game/Network/ReplayConnection.cs
- OpenRA.Game/Network/ReplayRecorder.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/SyncReport.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Primitives/PlayerDictionary.cs
- OpenRA.Game/Scripting/ScriptContext.cs
- OpenRA.Game/Scripting/ScriptMemberWrapper.cs
- OpenRA.Game/Scripting/ScriptTypes.cs
- OpenRA.Game/Server/Connection.cs
- OpenRA.Game/Server/ProtocolVersion.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/ExceptionHandler.cs
- OpenRA.Game/Support/Program.cs
- OpenRA.Game/Traits/Target.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Cnc/Traits/Chronoshiftable.cs
- OpenRA.Mods.Cnc/Traits/ConyardChronoReturn.cs
- OpenRA.Mods.Common/ActorInitializer.cs
- OpenRA.Mods.Common/Effects/SpriteAnnotation.cs
- OpenRA.Mods.Common/Effects/SpriteEffect.cs
- OpenRA.Mods.Common/Graphics/ActorPreview.cs
- OpenRA.Mods.Common/Graphics/SpriteActorPreview.cs
- OpenRA.Mods.Common/Scripting/Global/ActorGlobal.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ServerTraits/PlayerPinger.cs
- OpenRA.Mods.Common/Traits/Player/PlayerRadarTerrain.cs
- OpenRA.Mods.Common/Traits/Render/LeavesTrails.cs
- OpenRA.Mods.Common/Traits/SupportPowers/SpawnActorPower.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/SystemInfoPromptLogic.cs

</details>



This page documents the deterministic multiplayer system in OpenRA. It explains how player commands (Orders) are synchronized across the network using a lockstep architecture to ensure all clients maintain an identical game simulation state.

## Overview

OpenRA uses a deterministic lockstep networking model. Instead of synchronizing the positions and states of thousands of actors, the engine only synchronizes the user inputs (Orders). Every client runs the same simulation logic; provided they receive the same inputs at the same simulation tick, their game states remain identical.

### Natural Language to Code Entity Mapping

The following diagram maps high-level networking concepts to the specific classes and functions that implement them in the OpenRA codebase.

```mermaid
flowchart TD
    subgraph "Input & Creation"
        UI["User Interface / Scripts"] -- "IssueOrder()" --> OM_Issue["OrderManager.IssueOrder"]
        OM_Issue -- "Serialize()" --> Ord["Order class"]
    end
    
    subgraph "Network Transport"
        Ord -- "Send()" --> Conn["IConnection (NetworkConnection)"]
        Conn -- "TCP/IP" --> Srv["Server.Server"]
        Srv -- "Broadcast" --> ConnRecv["IConnection.Receive"]
    end
    
    subgraph "Simulation Sync"
        ConnRecv -- "OrderPacket" --> OM_Tick["OrderManager.Tick"]
        OM_Tick -- "ProcessOrder()" --> UOrd["UnitOrders.ProcessOrder"]
        UOrd -- "ResolveOrder()" --> Trait["IResolveOrder Traits"]
    end

    subgraph "Verification"
        OM_Tick -- "Sync Hash" --> SrvSync["Server.SyncReport"]
    end
```
Sources: [OpenRA.Game/Game.cs:151-151](), [OpenRA.Game/Network/OrderManager.cs:32-60](), [OpenRA.Game/Network/Order.cs:18-25](), [OpenRA.Game/Network/UnitOrders.cs:48-50]()

## Key Components

### OrderManager
The `OrderManager` [OpenRA.Game/Network/OrderManager.cs:32-32]() is the heart of the networking system. It exists on both the client and the server (in different capacities) to manage the flow of orders.

- **LocalFrameNumber**: Tracks the current simulation tick the client is processing [OpenRA.Game/Network/OrderManager.cs:44-44]().
- **NetFrameNumber**: Tracks the latest frame for which orders have been received from the server [OpenRA.Game/Network/OrderManager.cs:45-45]().
- **Connection**: An abstraction (`IConnection`) that allows the `OrderManager` to work over real networks, local "echo" loops, or replay files [OpenRA.Game/Network/OrderManager.cs:40-40]().

### Order
An `Order` [OpenRA.Game/Network/Order.cs:18-18]() is a data packet representing a single action.
- **OrderString**: The internal name of the command (e.g., "Move", "Attack") [OpenRA.Game/Network/Order.cs:27-27]().
- **Actor Subject**: The actor receiving the command [OpenRA.Game/Network/Order.cs:28-28]().
- **Target**: A `Target` object representing a location or another actor [OpenRA.Game/Network/Order.cs:30-30]().
- **IsImmediate**: If true, the order is processed as soon as it is received, bypassing the lockstep delay (used for chat and meta-commands) [OpenRA.Game/Network/Order.cs:32-32]().

### Server
The `OpenRA.Server.Server` [OpenRA.Game/Server/Server.cs:49-49]() manages the multiplayer session. It does not run the full game simulation; instead, it acts as a relay that collects orders from all clients and broadcasts them back in batches (packets) labeled with a future execution frame.

Sources: [OpenRA.Game/Network/OrderManager.cs:32-100](), [OpenRA.Game/Network/Order.cs:18-50](), [OpenRA.Game/Server/Server.cs:49-120]()

## The Networking Loop

OpenRA synchronization relies on "Latency Frames". When you click to move a unit, the order is not executed immediately. It is sent to the server, which then schedules it to be executed $X$ frames in the future.

### Code Entity Interaction Diagram

This diagram illustrates how `OrderManager` interacts with the `World` and `Connection` during a single game tick.

```mermaid
sequenceDiagram
    participant G as Game Loop
    participant OM as OrderManager
    participant C as IConnection
    participant W as World
    participant UO as UnitOrders

    G->>OM: Tick()
    OM->>C: Receive(packet)
    Note over OM: Buffers orders for future frames
    
    alt Is Ready for Next Frame?
        OM->>OM: Increment LocalFrameNumber
        loop Orders for Current Frame
            OM->>UO: ProcessOrder(order)
            UO->>W: Apply changes to World/Actors
        end
        OM->>W: Tick()
    else Waiting for Network
        Note over OM: Game Pauses / Shows "Waiting for players"
    end
```
Sources: [OpenRA.Game/Network/OrderManager.cs:233-270](), [OpenRA.Game/Network/UnitOrders.cs:48-50](), [OpenRA.Game/World.cs:700-750]()

## Order Processing Pipeline

When `OrderManager` decides it is time to execute a frame, it passes orders to `UnitOrders.ProcessOrder` [OpenRA.Game/Network/UnitOrders.cs:48-48]().

1.  **System Orders**: Orders like "Chat", "PauseGame", or "StartGame" are handled directly within `UnitOrders` [OpenRA.Game/Network/UnitOrders.cs:50-200]().
2.  **Actor Orders**: If the order has a `Subject` actor, the system validates the order using `IValidateOrder` traits [OpenRA.Game/World.cs:208-208]().
3.  **Trait Resolution**: The order is passed to all traits on the actor that implement `IResolveOrder` [OpenRA.Game/World.cs:155-165](). For example, a "Move" order is resolved by the `Mobile` trait to start a movement activity.

Sources: [OpenRA.Game/Network/UnitOrders.cs:48-210](), [OpenRA.Game/World.cs:151-170]()

## Synchronization and Desync Detection

To ensure determinism, OpenRA uses **Sync Hashes**.
- At the end of specific frames, the `World` generates a hash of all "synced" state (actor positions, health, resources) [OpenRA.Game/Network/SyncReport.cs]().
- This hash is sent to the server.
- The server compares hashes from all clients [OpenRA.Game/Server/Server.cs:805-820]().
- If hashes differ, the server issues a `Desync` error, as the clients no longer agree on the state of the game.

### Deterministic Randomness
The `World` provides two random number generators:
- **SharedRandom**: Seeded by the server, used for gameplay-impacting logic (weapon spread, crate spawns) [OpenRA.Game/World.cs:199-199]().
- **LocalRandom**: Not synchronized, used for purely cosmetic effects (visual particles) [OpenRA.Game/World.cs:200-200]().

Sources: [OpenRA.Game/World.cs:199-200](), [OpenRA.Game/Server/Server.cs:805-866]()

## Network Connections

OpenRA abstracts the transport layer via `IConnection` [OpenRA.Game/Network/Connection.cs]():

| Connection Type | Implementation | Use Case |
| :--- | :--- | :--- |
| **NetworkConnection** | TCP Socket | Standard multiplayer [OpenRA.Game/Game.cs:68-68]() |
| **EchoConnection** | Local Queue | Single-player / Skirmish [OpenRA.Game/Game.cs:113-113]() |
| **ReplayConnection** | File Stream | Playing back `.orarep` files [OpenRA.Game/Game.cs:108-108]() |

Sources: [OpenRA.Game/Game.cs:66-114](), [OpenRA.Game/Network/ReplayConnection.cs]()

## Lobby and Command Interpretation

Before a game starts, the `LobbyCommands` trait [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:29-29]() handles server-side logic for:
- **Slot Management**: Opening/closing slots, adding bots [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:165-170]().
- **Map Changes**: Validating and switching the current map [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:171-171]().
- **Admin Actions**: Kicking players or transferring host status [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:175-178]().

These commands are sent as `Order` packets with `IsImmediate = true` to ensure the lobby UI responds instantly to changes [OpenRA.Game/Network/Order.cs:32-32]().

Sources: [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:29-187](), [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs:131-161]()

---

# Page: Data-Driven Configuration

# Data-Driven Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/Exts.cs
- OpenRA.Game/FieldLoader.cs
- OpenRA.Game/FieldSaver.cs
- OpenRA.Game/FluentBundle.cs
- OpenRA.Game/FluentProvider.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/Manifest.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/Lint/CheckFluentReferences.cs
- OpenRA.Mods.Common/Lint/CheckFluentSyntax.cs
- OpenRA.Mods.Common/Lint/LintExts.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractMapRules.cs
- OpenRA.Mods.Common/UtilityCommands/GetMapHashCommand.cs
- OpenRA.Mods.Common/UtilityCommands/ResizeMapCommand.cs
- OpenRA.Test/OpenRA.Game/ActorInfoTest.cs
- OpenRA.Test/OpenRA.Game/CPosTest.cs
- OpenRA.Test/OpenRA.Game/CoordinateTest.cs
- OpenRA.Test/OpenRA.Game/FieldLoaderTest.cs
- OpenRA.Test/OpenRA.Game/FieldSaverTest.cs
- OpenRA.Test/OpenRA.Game/FluentTest.cs
- OpenRA.Test/OpenRA.Game/MediatorTest.cs
- OpenRA.Test/OpenRA.Game/MiniYamlTest.cs
- OpenRA.Test/OpenRA.Game/OrderTest.cs
- OpenRA.Test/OpenRA.Game/PlatformTest.cs
- OpenRA.Test/OpenRA.Game/PngTest.cs
- OpenRA.Test/OpenRA.Game/VariableExpressionTest.cs
- mods/all/mod.yaml
- mods/cnc/mod.yaml
- mods/d2k/mod.yaml
- mods/ra/mod.yaml
- mods/ts/mod.yaml

</details>



OpenRA's architecture is fundamentally data-driven. Gameplay mechanics, unit statistics, visual animations, and user interface layouts are defined through a declarative YAML-based system rather than hard-coded logic. This approach allows the engine to support vastly different games—such as Red Alert, Tiberian Dawn, and Dune 2000—using the same underlying C# simulation code.

This page explains the pipeline that transforms static YAML files into runtime game objects, the role of the `Manifest` in mod definition, and how the `FieldLoader` maps data to code entities.

## Configuration Pipeline Overview

The configuration system follows a structured pipeline from raw text files to initialized C# objects.

```mermaid
graph TD
    subgraph "Data Layer (YAML)"
        ModYaml["mod.yaml (Manifest)"]
        RulesYaml["rules/*.yaml"]
        SequencesYaml["sequences/*.yaml"]
    end

    subgraph "Parser Space (Code Entity: MiniYaml)"
        Parser["MiniYaml.FromStream()"]
        Merge["MiniYaml.Merge()"]
    end

    subgraph "Runtime Space (Code Entity: ObjectCreator)"
        FL["FieldLoader.Load()"]
        OC["ObjectCreator.CreateObject()"]
        Ruleset["Ruleset / ActorInfo"]
    end

    ModYaml --> Parser
    RulesYaml --> Parser
    Parser --> Merge
    Merge --> FL
    FL --> OC
    OC --> Ruleset
```

### The MiniYaml Format
OpenRA uses a custom subset of YAML called **MiniYaml**. It is designed for high performance and low memory overhead, featuring a "key: value" structure where indentation defines hierarchy. The `MiniYaml` class provides the foundational parsing logic used throughout the engine.

- **Parser**: `MiniYaml.FromStream` reads lines and constructs a tree of `MiniYamlNode` objects [[OpenRA.Game/MiniYaml.cs:201-210]]().
- **String Pooling**: To reduce memory usage, the parser uses a `HashSet<string>` to de-duplicate repeated keys and values (e.g., "Health", "HP") [[OpenRA.Game/MiniYaml.cs:208-213]]().
- **Merging**: The engine supports a "last-one-wins" merge strategy, allowing mods or maps to override specific properties of base definitions [[OpenRA.Game/MiniYaml.cs:400-410]]().

Sources: [OpenRA.Game/MiniYaml.cs:60-105](), [OpenRA.Game/MiniYaml.cs:107-200](), [OpenRA.Game/MiniYaml.cs:201-250]()

## Mod System and Manifest

The `Manifest` class is the root of a mod's configuration. It parses the `mod.yaml` file to determine which assemblies to load, which rules files to include, and how the virtual file system should be structured.

- **Metadata**: Stores the mod title, version, and website [[OpenRA.Game/Manifest.cs:21-38]]().
- **Inclusion**: Supports `Include` nodes to split large configurations across multiple files [[OpenRA.Game/Manifest.cs:98-111]]().
- **Asset Formats**: Defines the supported sprite (`SpriteFormats`), audio (`SoundFormats`), and video (`VideoFormats`) extensions for that specific mod [[OpenRA.Game/Manifest.cs:69-72]]().

For details on mod directory structure and the virtual file system, see [Mod System and Structure (#4.2)]().

Sources: [OpenRA.Game/Manifest.cs:51-89](), [OpenRA.Game/Manifest.cs:91-140](), [mods/ra/mod.yaml:1-58]()

## Dynamic Object Loading

The bridge between YAML data and C# logic is handled by the `FieldLoader` and `ObjectCreator`.

### ObjectCreator
The `ObjectCreator` is responsible for dynamically instantiating classes defined in mod assemblies.
- **Assembly Loading**: It loads the core `OpenRA.Game.dll` and any mod-specific DLLs (e.g., `OpenRA.Mods.Common.dll`) listed in the manifest [[OpenRA.Game/ObjectCreator.cs:36-40]]().
- **Type Mapping**: It resolves string names from YAML (e.g., "Mobile") to concrete C# types (e.g., `OpenRA.Traits.MobileInfo`) [[OpenRA.Game/ObjectCreator.cs:104-109]]().

### FieldLoader
The `FieldLoader` populates the fields of an instantiated object using YAML values.
- **Reflection**: It uses reflection to find fields in a class and matches them to YAML keys [[OpenRA.Game/FieldLoader.cs:57-58]]().
- **Type Parsers**: It contains a dictionary of `TypeParsers` for standard engine types like `Color`, `WDist` (World Distance), `CPos` (Cell Position), and `Hotkey` [[OpenRA.Game/FieldLoader.cs:64-96]]().

```mermaid
classDiagram
    class ObjectCreator {
        +CreateObject(className)
        +FindType(className)
    }
    class FieldLoader {
        +Load(object, miniYaml)
        +GetValue(type, string)
    }
    class MiniYaml {
        +Nodes
        +Value
    }
    ObjectCreator ..> FieldLoader : Uses
    FieldLoader ..> MiniYaml : Consumes
```

Sources: [OpenRA.Game/ObjectCreator.cs:21-44](), [OpenRA.Game/ObjectCreator.cs:78-102](), [OpenRA.Game/FieldLoader.cs:26-49](), [OpenRA.Game/FieldLoader.cs:64-109]()

## Entity and Rule Definitions

Gameplay entities, called **Actors**, are defined in rules files. An actor is simply a named collection of **Traits**.

- **ActorInfo**: A template for an actor. It stores the collection of `TraitInfo` objects parsed from YAML [[OpenRA.Game/GameRules/ActorInfo.cs:23-38]]().
- **Inheritance**: Actors can use the `Inherits` keyword to copy traits from "abstract" templates (prefixed with `^`) [[OpenRA.Game/GameRules/ActorInfo.cs:25-34]]().
- **Trait Composition**: Each trait is a C# class. For example, adding `Health:` in YAML causes the `ObjectCreator` to create a `HealthInfo` object, which `FieldLoader` then configures [[OpenRA.Game/GameRules/ActorInfo.cs:76-102]]().

For a deep dive into how units and buildings are constructed, see [Entity Definitions and Rules (#4.3)]().

Sources: [OpenRA.Game/GameRules/ActorInfo.cs:38-66](), [OpenRA.Game/GameRules/ActorInfo.cs:104-130](), [mods/ra/rules/defaults.yaml:231-313]()

## Child Pages

- **[Configuration System Architecture (#4.1)]()**: Foundational infrastructure: MiniYaml, Ruleset management, and the YAML-to-object pipeline.
- **[Mod System and Structure (#4.2)]()**: Mod manifests (`mod.yaml`), asset loading order, and mod coexistence.
- **[Entity Definitions and Rules (#4.3)]()**: The actor-trait YAML system, archetypes, and unit/building definitions.
- **[World and Player Configuration (#4.4)]()**: `world.yaml` and `player.yaml`: locomotors, factions, and resource systems.
- **[Visual Asset Definitions (#4.5)]()**: `sequences.yaml`: sprite animations, palettes, and visual effects.

---

# Page: Configuration System Architecture

# Configuration System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/Exts.cs
- OpenRA.Game/FieldLoader.cs
- OpenRA.Game/FieldSaver.cs
- OpenRA.Game/FluentBundle.cs
- OpenRA.Game/FluentProvider.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/Lint/CheckFluentReferences.cs
- OpenRA.Mods.Common/Lint/CheckFluentSyntax.cs
- OpenRA.Mods.Common/Lint/LintExts.cs
- OpenRA.Mods.Common/Traits/World/MissionData.cs
- OpenRA.Mods.Common/UpdateRules/UpdateRule.cs
- OpenRA.Mods.Common/UpdateRules/UpdateUtils.cs
- OpenRA.Mods.Common/UtilityCommands/CheckConditionalTraitInterfaceOverrides.cs
- OpenRA.Mods.Common/UtilityCommands/CheckExplicitInterfacesCommand.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractChromeStrings.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractMapRules.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractYamlStrings.cs
- OpenRA.Mods.Common/UtilityCommands/GetMapHashCommand.cs
- OpenRA.Mods.Common/UtilityCommands/ResizeMapCommand.cs
- OpenRA.Mods.Common/UtilityCommands/UpdateMapCommand.cs
- OpenRA.Mods.Common/UtilityCommands/UpdateModCommand.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/GameInfoBriefingLogic.cs
- OpenRA.Test/OpenRA.Game/ActorInfoTest.cs
- OpenRA.Test/OpenRA.Game/CPosTest.cs
- OpenRA.Test/OpenRA.Game/CoordinateTest.cs
- OpenRA.Test/OpenRA.Game/FieldLoaderTest.cs
- OpenRA.Test/OpenRA.Game/FieldSaverTest.cs
- OpenRA.Test/OpenRA.Game/FluentTest.cs
- OpenRA.Test/OpenRA.Game/MediatorTest.cs
- OpenRA.Test/OpenRA.Game/MiniYamlTest.cs
- OpenRA.Test/OpenRA.Game/OrderTest.cs
- OpenRA.Test/OpenRA.Game/PlatformTest.cs
- OpenRA.Test/OpenRA.Game/PngTest.cs
- OpenRA.Test/OpenRA.Game/VariableExpressionTest.cs

</details>



## Overview

OpenRA's configuration system provides the foundational infrastructure for its data-driven mod architecture. This system is responsible for parsing YAML configuration files, dynamically loading types from assemblies, and converting textual definitions into runtime objects. The architecture allows gameplay rules (units, weapons, structures) to be defined entirely in data while maintaining high performance through string pooling and type caching.

---

## MiniYaml Parser

The `MiniYaml` class implements a lightweight YAML parser optimized for game configuration. It converts text files into hierarchical node trees that support inheritance, merging, and node removal operations.

### Parser Architecture

```mermaid
graph TB
    TextFile["YAML Text File"]
    FromStream["MiniYaml.FromStream()"]
    FromString["MiniYaml.FromString()"]
    FromLines["MiniYaml.FromLines()"]
    
    NodeTree["List&lt;MiniYamlNode&gt;<br/>Hierarchical Node Tree"]
    
    MiniYamlNode["MiniYamlNode<br/>• Key: string<br/>• Value: MiniYaml<br/>• Comment: string<br/>• Location: SourceLocation"]
    
    MiniYaml["MiniYaml<br/>• Value: string<br/>• Nodes: ImmutableArray&lt;MiniYamlNode&gt;"]
    
    StringPool["HashSet&lt;string&gt;<br/>String Deduplication Pool"]
    
    TextFile --> FromStream
    TextFile --> FromString
    FromStream --> FromLines
    FromString --> FromLines
    StringPool -.->|"reuses strings"| FromLines
    FromLines --> NodeTree
    NodeTree --> MiniYamlNode
    MiniYamlNode --> MiniYaml
    MiniYaml --> MiniYamlNode
```

**Sources:** [OpenRA.Game/MiniYaml.cs:60-105](), [OpenRA.Game/MiniYaml.cs:107-199](), [OpenRA.Game/MiniYaml.cs:201-384]()

### Parsing Process

The parser processes YAML text line-by-line, tracking indentation levels to build the hierarchy. It supports a "Mini" subset of YAML specifically tailored for RTS data structures.

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. **Tokenization** | Extract key, value, and comment from each line | [OpenRA.Game/MiniYaml.cs:261-315]() |
| 2. **Indentation Tracking** | Calculate hierarchy level from spaces (default 4) | [OpenRA.Game/MiniYaml.cs:222-259]() |
| 3. **String Pooling** | Deduplicate repeated strings to save memory | [OpenRA.Game/MiniYaml.cs:333-335]() |
| 4. **Node Construction** | Build the recursive tree structure | [OpenRA.Game/MiniYaml.cs:353-383]() |

**Key Features:**
- **Indentation**: Standardized at 4 spaces per level [OpenRA.Game/MiniYaml.cs:109]().
- **Source Tracking**: Every node stores its `SourceLocation` (filename and line number) for precise error reporting [OpenRA.Game/MiniYaml.cs:62-73]().
- **Deduplication**: Uses a `stringPool` to ensure that identical keys or values across thousands of nodes only occupy one instance in memory [OpenRA.Game/MiniYaml.cs:201-208]().

**Sources:** [OpenRA.Game/MiniYaml.cs:109-316](), [OpenRA.Game/MiniYaml.cs:201-384]()

---

## Type Resolution and Dynamic Loading

The `ObjectCreator` class provides runtime type instantiation by searching loaded assemblies for types matching string names defined in YAML.

### ObjectCreator Architecture

```mermaid
graph TB
    Manifest["Manifest<br/>Assemblies:<br/>  OpenRA.Mods.Common.dll"]
    
    ObjectCreator["ObjectCreator<br/>• typeCache: Cache&lt;string, Type&gt;<br/>• ctorCache: Cache&lt;Type, ConstructorInfo&gt;"]
    
    LoadAssembly["LoadAssembly()<br/>SHA1-based deduplication"]
    
    ResolvedAssemblies["Static Dictionary<br/>ResolvedAssemblies<br/>(hash → Assembly)"]
    
    FindType["FindType(className)<br/>Searches all namespaces"]
    
    CreateObject["CreateObject&lt;T&gt;(className)<br/>Instantiates type"]
    
    GetCtor["GetCtor(type)<br/>Finds [UseCtor] constructor"]
    
    RuntimeObject["Runtime Object Instance"]
    
    Manifest --> ObjectCreator
    ObjectCreator --> LoadAssembly
    LoadAssembly --> ResolvedAssemblies
    ObjectCreator --> FindType
    FindType --> CreateObject
    CreateObject --> GetCtor
    GetCtor --> RuntimeObject
```

**Sources:** [OpenRA.Game/ObjectCreator.cs:21-44](), [OpenRA.Game/ObjectCreator.cs:46-64](), [OpenRA.Game/ObjectCreator.cs:78-137]()

### Assembly Management

OpenRA handles mod-specific code by loading assemblies defined in the mod manifest. Because .NET does not support unloading assemblies, `ObjectCreator` uses a static `ResolvedAssemblies` dictionary keyed by SHA1 hash to prevent redundant loads when switching between mods [OpenRA.Game/ObjectCreator.cs:23-25](), [OpenRA.Game/ObjectCreator.cs:52-61]().

**Type Search Logic:**
When resolving a trait name like `Mobile`, `FindType` iterates through all namespaces of all loaded assemblies (including the core `OpenRA.Game` and mod-specific DLLs) to find a matching class [OpenRA.Game/ObjectCreator.cs:104-109]().

**Sources:** [OpenRA.Game/ObjectCreator.cs:31-43](), [OpenRA.Game/ObjectCreator.cs:104-109]()

---

## Ruleset Management

The `Ruleset` class manages the complete set of game rules, loading and merging YAML files into dictionaries of typed objects like `ActorInfo` and `WeaponInfo`.

### Ruleset Loading Pipeline

The loading process happens in two phases: loading mod defaults and then merging map-specific overrides.

```mermaid
graph TB
    DefaultRules["LoadDefaults(modData)<br/>Load mod-wide rules"]
    
    MapRules["Load(modData, fs, ...)<br/>Merge map-specific YAML"]
    
    FileSystem["IReadOnlyFileSystem<br/>File access abstraction"]
    
    MergeOrDefault["MergeOrDefault()<br/>Combines files + overrides"]
    
    ActorDict["Actors<br/>ActorInfoDictionary"]
    
    WeaponDict["Weapons<br/>Dictionary&lt;string, WeaponInfo&gt;"]
    
    Ruleset["Ruleset<br/>• Actors<br/>• Weapons<br/>• Voices<br/>• TerrainInfo"]
    
    DefaultRules --> FileSystem
    MapRules --> FileSystem
    FileSystem --> MergeOrDefault
    MergeOrDefault --> ActorDict
    MergeOrDefault --> WeaponDict
    ActorDict --> Ruleset
    WeaponDict --> Ruleset
```

**Sources:** [OpenRA.Game/GameRules/Ruleset.cs:23-48](), [OpenRA.Game/GameRules/Ruleset.cs:118-164](), [OpenRA.Game/GameRules/Ruleset.cs:174-226]()

### MergeOrDefault Pattern

The `MergeOrDefault` function is the core of OpenRA's extensibility. It takes a base set of rules and merges "additional" YAML (usually from a map) into them [OpenRA.Game/GameRules/Ruleset.cs:98-116]().
- **Abstract Actors**: Nodes starting with `^` are treated as templates and filtered out of the final live actor list [OpenRA.Game/GameRules/Ruleset.cs:128]().
- **Conflict Logging**: Conflicts during dictionary merging are logged to help modders debug overlapping definitions [OpenRA.Game/GameRules/Ruleset.cs:115]().

**Sources:** [OpenRA.Game/GameRules/Ruleset.cs:98-116](), [OpenRA.Game/GameRules/Ruleset.cs:126-144]()

---

## YAML-to-Object Pipeline

The conversion of YAML data into C# objects is handled by the `FieldLoader` and `ActorInfo` classes.

### Field Loading and Conversion

The `FieldLoader` uses reflection and a set of `TypeParsers` to map YAML keys to C# fields [OpenRA.Game/FieldLoader.cs:64-96]().

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **Basic Types** | Supports `int`, `float`, `bool`, `string`, `Color`, etc. | [OpenRA.Game/FieldLoader.cs:67-73]() |
| **Game Types** | Specialized parsers for `WDist`, `WVec`, `CPos`, `Hotkey`. | [OpenRA.Game/FieldLoader.cs:74-85]() |
| **Collections** | Handles `List<>`, `HashSet<>`, `Dictionary<,>`, and `ImmutableArray<>`. | [OpenRA.Game/FieldLoader.cs:98-109]() |
| **Expressions** | Parsers for `BooleanExpression` and `IntegerExpression` for dynamic logic. | [OpenRA.Game/FieldLoader.cs:86-87]() |

**Sources:** [OpenRA.Game/FieldLoader.cs:57-109](), [OpenRA.Game/FieldLoader.cs:133-211]()

### Actor and Trait Construction

When an `ActorInfo` is created, it iterates through its YAML nodes to instantiate traits:
1. **Type Resolution**: Uses `ObjectCreator` to find the `TraitInfo` class (e.g., `MobileInfo`) [OpenRA.Game/GameRules/ActorInfo.cs:83-84]().
2. **Field Population**: `FieldLoader.Load(info, my)` populates the trait's fields from the YAML block [OpenRA.Game/GameRules/ActorInfo.cs:93]().
3. **Dependency Ordering**: Traits are sorted using `TraitsInConstructOrder()` to ensure prerequisites (interfaces like `Requires<T>`) are satisfied [OpenRA.Game/GameRules/ActorInfo.cs:104-167]().

**Sources:** [OpenRA.Game/GameRules/ActorInfo.cs:38-66](), [OpenRA.Game/GameRules/ActorInfo.cs:76-102](), [OpenRA.Game/GameRules/ActorInfo.cs:104-167]()

---

## Data Flow Summary

The following table summarizes the transformation of data from disk to runtime simulation:

| Component | Input | Output | Responsibility |
|-----------|-------|--------|----------------|
| **MiniYaml** | Stream/String | `List<MiniYamlNode>` | Lexing and structural parsing of YAML text. |
| **ObjectCreator** | Type Name (string) | `Type` / `object` | Assembly scanning and reflection-based instantiation. |
| **FieldLoader** | `MiniYaml` + `object` | Populated `object` | Reflection-based field assignment and type conversion. |
| **ActorInfo** | `MiniYaml` | `TraitInfo[]` | Composition of traits into an actor definition. |
| **Ruleset** | `Manifest` + `Map` | `ActorInfoDictionary` | Global aggregation of all game entities and weapons. |

**Sources:** [OpenRA.Game/MiniYaml.cs:201-215](), [OpenRA.Game/ObjectCreator.cs:78-102](), [OpenRA.Game/FieldLoader.cs:26-49](), [OpenRA.Game/GameRules/ActorInfo.cs:38-66](), [OpenRA.Game/GameRules/Ruleset.cs:23-48]()

---

# Page: Mod System and Structure

# Mod System and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Manifest.cs
- OpenRA.Game/OpenRA.Game.csproj
- OpenRA.Launcher/OpenRA.Launcher.csproj
- OpenRA.Mods.Cnc/Installer/ExtractMixSourceAction.cs
- OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj
- OpenRA.Mods.Common/FileSystem/ContentInstallerFileSystemLoader.cs
- OpenRA.Mods.Common/FileSystem/DefaultFileSystemLoader.cs
- OpenRA.Mods.Common/Installer/SourceActions/CopySourceAction.cs
- OpenRA.Mods.Common/Installer/SourceActions/ExtractBlastSourceAction.cs
- OpenRA.Mods.Common/Installer/SourceActions/ExtractIscabSourceAction.cs
- OpenRA.Mods.Common/Installer/SourceActions/ExtractMscabSourceAction.cs
- OpenRA.Mods.Common/Installer/SourceActions/ExtractRawSourceAction.cs
- OpenRA.Mods.Common/ModContent.cs
- OpenRA.Mods.Common/OpenRA.Mods.Common.csproj
- OpenRA.Mods.Common/UpdateRules/UpdatePath.cs
- OpenRA.Mods.Common/Widgets/Logic/Installation/DownloadPackageLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Installation/InstallFromSourceLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Installation/ModContentLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Installation/ModContentPromptLogic.cs
- OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj
- OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj
- OpenRA.Server/OpenRA.Server.csproj
- OpenRA.Test/OpenRA.Test.csproj
- OpenRA.Utility/OpenRA.Utility.csproj
- OpenRA.WindowsLauncher/OpenRA.WindowsLauncher.csproj
- mods/all/mod.yaml
- mods/cnc/mod.yaml
- mods/d2k/mod.yaml
- mods/ra/mod.yaml
- mods/ts/mod.yaml

</details>



This document explains how OpenRA mods are organized and configured through the `mod.yaml` manifest system. It covers the directory structure, the manifest format, asset loading order, and how multiple game mods coexist within the codebase. For information about how YAML files are parsed and merged, see [Configuration System Architecture](#4.1). For details on entity definitions within rules files, see [Entity Definitions and Rules](#4.3).

## Mod Directory Organization

Each mod in OpenRA resides in its own directory under `mods/` with a standardized structure:

```
mods/
├── ra/
│   ├── mod.yaml              # Manifest file (required)
│   ├── rules/                # Entity definitions
│   ├── sequences/            # Animation definitions
│   ├── weapons/              # Weapon definitions
│   ├── audio/                # Sound/music configurations
│   ├── chrome/               # UI layout definitions
│   ├── fluent/               # Localization strings
│   ├── cursors.yaml          # Cursor definitions
│   ├── bits/                 # Mod-specific assets
│   ├── maps/                 # System maps
│   └── scripts/              # Lua scripts
├── cnc/
│   └── (similar structure)
├── d2k/
│   └── (similar structure)
├── ts/
│   └── (similar structure)
└── common/                   # Shared resources
    ├── chrome/               # Shared UI layouts
    ├── fluent/               # Shared localizations
    ├── hotkeys/              # Shared hotkey configs
    ├── scripts/              # Shared Lua scripts
    └── FreeSans.ttf          # Shared fonts
```

Sources: [mods/ra/mod.yaml:1-314](), [mods/cnc/mod.yaml:1-283](), [mods/d2k/mod.yaml:1-280](), [mods/ts/mod.yaml:1-308]()

## The Manifest System

### Manifest Loading and Structure

The `Manifest` class [OpenRA.Game/Manifest.cs:51-188]() loads and parses the `mod.yaml` file for each mod. The manifest defines all resources, configuration, and metadata required to run the mod.

```mermaid
graph TD
    ModYAML["mod.yaml file"]
    ManifestClass["Manifest class<br/>(Manifest.cs:51)"]
    MiniYamlParser["MiniYaml.FromStream<br/>(Manifest.cs:97)"]
    IncludeProcessing["Include directive<br/>processing (Manifest.cs:98-111)"]
    FieldLoading["FieldLoader sections<br/>(Manifest.cs:116-187)"]
    
    ModData["ModData initialization"]
    
    ModYAML --> MiniYamlParser
    MiniYamlParser --> IncludeProcessing
    IncludeProcessing --> FieldLoading
    FieldLoading --> ManifestClass
    ManifestClass --> ModData
    
    ManifestClass --> Metadata["Metadata<br/>(Title, Version, etc.)"]
    ManifestClass --> FileSystem["FileSystem configuration"]
    ManifestClass --> AssetLists["Asset path lists<br/>(Rules, Sequences, etc.)"]
    ManifestClass --> Assemblies["Assembly loading"]
    ManifestClass --> Formats["Format support"]
```

Sources: [OpenRA.Game/Manifest.cs:51-188]()

### Metadata Section

The `Metadata` section defines mod identity and presentation:

| Field | Purpose | Example |
|-------|---------|---------|
| `Title` | Fluent reference for mod name | `mod-title` |
| `Version` | Mod version (replaced by build) | `{DEV_VERSION}` |
| `Website` | Official website URL | `https://www.openra.net` |
| `WebIcon32` | Icon for web display | `https://www.openra.net/images/icons/ra_32x32.png` |
| `WindowTitle` | Fluent reference for window title | `mod-windowtitle` |
| `Hidden` | Hide from mod selector | `true` |

Example from Red Alert:

```yaml
Metadata:
	Title: mod-title
	Version: {DEV_VERSION}
	Website: https://www.openra.net
	WebIcon32: https://www.openra.net/images/icons/ra_32x32.png
	WindowTitle: mod-windowtitle
```

The `ModMetadata` class [OpenRA.Game/Manifest.cs:21-38]() stores these values, with translation support via `FluentProvider`.

Sources: [mods/ra/mod.yaml:1-6](), [OpenRA.Game/Manifest.cs:21-38]()

## FileSystem Configuration

### Package Resolution and Loading Order

The `FileSystem` section defines the virtual file system that combines assets from multiple sources. OpenRA supports two file system types:

**DefaultFileSystem**: Simple package list (used by `mods/all`)
```yaml
FileSystem: DefaultFileSystem
	Packages:
		^EngineDir
```

**ContentInstallerFileSystem**: Sophisticated multi-tier system (used by game mods)

```mermaid
graph TB
    subgraph "FileSystem Resolution Order"
        SystemPackages["SystemPackages<br/>(Always loaded)"]
        ContentPackages["ContentPackages<br/>(Installed content)"]
        ModBits["Mod bits/ directory<br/>(Override content)"]
    end
    
    subgraph "System Package Examples"
        EngineDir["^EngineDir<br/>(Engine core)"]
        ModDir["$ra: ra<br/>(Mod directory)"]
        CommonDir["^EngineDir|mods/common: common<br/>(Shared resources)"]
        SupportDir["~^SupportDir|Content/ra/v2/: content<br/>(User content)"]
    end
    
    subgraph "Content Packages"
        Mix1["content|conquer.mix"]
        Mix2["content|sounds.mix"]
        Mix3["content|expand/expand2.mix"]
    end
    
    subgraph "Override Packages"
        Bits["ra|bits<br/>(System overrides)"]
        Desert["ra|bits/desert<br/>(Tileset-specific)"]
    end
    
    SystemPackages --> EngineDir
    SystemPackages --> ModDir
    SystemPackages --> CommonDir
    SystemPackages --> SupportDir
    
    ContentPackages --> Mix1
    ContentPackages --> Mix2
    ContentPackages --> Mix3
    
    ModBits --> Bits
    ModBits --> Desert
    
    EngineDir -.->|"Lowest priority"| Resolution["File Resolution"]
    Mix1 -.-> Resolution
    Bits -.->|"Highest priority"| Resolution
```

Sources: [mods/ra/mod.yaml:10-41](), [OpenRA.Game/Manifest.cs:121-123]()

### Package Mount Points and Prefixes

Package paths use special prefixes:

| Prefix | Meaning | Example |
|--------|---------|---------|
| `^EngineDir` | Engine installation directory | `^EngineDir` |
| `$modid` | Mod-specific directory alias | `$ra: ra` |
| `~path` | Optional path (doesn't fail if missing) | `~content|movies` |
| `path|suffix` | Mount path with suffix | `^EngineDir|mods/common: common` |

Example from Dune 2000:

```yaml
FileSystem: ContentInstallerFileSystem
	SystemPackages:
		^EngineDir
		$d2k: d2k
		^EngineDir|mods/common: common
		~^SupportDir|Content/d2k/v3/: content
		common|scripts
		d2k|scripts
		d2k|uibits
	ContentPackages:
		content|SOUND.RS
		content|GAMESFX
		~content|Music
		~content|Movies
		d2k|bits
```

Sources: [mods/d2k/mod.yaml:10-26]()

### Content Validation

The `RequiredContentFiles` list [mods/ra/mod.yaml:42-66]() specifies files that must exist for the mod to run. The `ContentInstallerMod` field [mods/ra/mod.yaml:67]() references the content installer configuration.

Sources: [mods/ra/mod.yaml:42-67]()

## Asset Declaration Sections

### Rules and Entity Definitions

The `Rules` section lists YAML files that define actors, their traits, and game mechanics:

```yaml
Rules:
	ra|rules/misc.yaml        # Generic definitions
	ra|rules/ai.yaml          # AI behavior
	ra|rules/player.yaml      # Player actors
	ra|rules/world.yaml       # World actors
	ra|rules/defaults.yaml    # Base archetypes
	ra|rules/vehicles.yaml    # Vehicle definitions
	ra|rules/structures.yaml  # Building definitions
	ra|rules/infantry.yaml    # Infantry definitions
```

Files are processed in order, with later files able to override earlier definitions. The manifest stores these as `ImmutableArray<string>` [OpenRA.Game/Manifest.cs:56-60]().

Sources: [mods/ra/mod.yaml:73-89](), [OpenRA.Game/Manifest.cs:124]()

### Visual and Audio Assets

Multiple sections declare different asset types:

```mermaid
graph LR
    subgraph "Visual Assets"
        Sequences["Sequences<br/>(Sprite animations)"]
        ModelSequences["ModelSequences<br/>(Voxel animations)"]
        Cursors["Cursors<br/>(Mouse pointers)"]
        TileSets["TileSets<br/>(Terrain definitions)"]
    end
    
    subgraph "Audio Assets"
        Voices["Voices<br/>(Unit speech)"]
        Notifications["Notifications<br/>(Game events)"]
        Music["Music<br/>(Soundtrack)"]
    end
    
    subgraph "UI Assets"
        Chrome["Chrome<br/>(Widget styles)"]
        ChromeLayout["ChromeLayout<br/>(UI screens)"]
        ChromeMetrics["ChromeMetrics<br/>(Layout constants)"]
        Fonts["Fonts<br/>(Text rendering)"]
    end
    
    subgraph "Localization"
        FluentMessages["FluentMessages<br/>(Translations)"]
    end
    
    Manifest["Manifest class"] --> Sequences
    Manifest --> ModelSequences
    Manifest --> Cursors
    Manifest --> TileSets
    Manifest --> Voices
    Manifest --> Notifications
    Manifest --> Music
    Manifest --> Chrome
    Manifest --> ChromeLayout
    Manifest --> ChromeMetrics
    Manifest --> Fonts
    Manifest --> FluentMessages
```

Sources: [OpenRA.Game/Manifest.cs:56-60](), [mods/ra/mod.yaml:91-225]()

### Weapons

The `Weapons` section lists weapon definition files separately from rules:

```yaml
Weapons:
	ra|weapons/explosions.yaml
	ra|weapons/ballistics.yaml
	ra|weapons/missiles.yaml
	ra|weapons/other.yaml
```

This separation allows weapon definitions to be referenced by multiple actor rules without duplication.

Sources: [mods/ra/mod.yaml:182-188]()

### Hotkeys

Hotkey configurations are modular and layered:

```yaml
Hotkeys:
	common|hotkeys/game.yaml           # Shared game hotkeys
	common|hotkeys/observer.yaml       # Observer controls
	common|hotkeys/production-common.yaml
	common|hotkeys/supportpowers.yaml
	common|hotkeys/viewport.yaml
	common|hotkeys/chat.yaml
	common|hotkeys/editor.yaml
	common|hotkeys/control-groups.yaml
	ra|hotkeys.yaml                    # Mod-specific overrides
```

Common hotkeys are shared across all mods, with mod-specific files providing overrides or additions.

Sources: [mods/ra/mod.yaml:199-208](), [mods/cnc/mod.yaml:168-177]()

## Shared Resource System

### Common Directory Structure

The `common` directory provides resources shared across multiple mods:

```mermaid
graph TB
    subgraph "Common Resources"
        CommonChrome["common|chrome/<br/>UI layouts"]
        CommonFluent["common|fluent/<br/>Translations"]
        CommonHotkeys["common|hotkeys/<br/>Input bindings"]
        CommonScripts["common|scripts/<br/>Lua utilities"]
        CommonFonts["common|FreeSans.ttf<br/>Fonts"]
        CommonMetrics["common|metrics.yaml<br/>Layout constants"]
    end
    
    subgraph "Red Alert"
        RAMod["ra|mod.yaml"]
        RAChromeLayout["ChromeLayout:<br/>common|chrome/ingame.yaml<br/>common|chrome/lobby.yaml"]
        RAFluent["FluentMessages:<br/>common|fluent/common.ftl"]
    end
    
    subgraph "C&C"
        CNCMod["cnc|mod.yaml"]
        CNCChromeLayout["ChromeLayout:<br/>common|chrome/ingame.yaml<br/>common|chrome/lobby.yaml"]
        CNCFluent["FluentMessages:<br/>common|fluent/common.ftl"]
    end
    
    subgraph "Dune 2000"
        D2KMod["d2k|mod.yaml"]
        D2KChromeLayout["ChromeLayout:<br/>common|chrome/ingame.yaml<br/>common|chrome/lobby.yaml"]
        D2KFluent["FluentMessages:<br/>common|fluent/common.ftl"]
    end
    
    CommonChrome --> RAChromeLayout
    CommonChrome --> CNCChromeLayout
    CommonChrome --> D2KChromeLayout
    
    CommonFluent --> RAFluent
    CommonFluent --> CNCFluent
    CommonFluent --> D2KFluent
```

Sources: [mods/ra/mod.yaml:114-178](), [mods/cnc/mod.yaml:96-157](), [mods/d2k/mod.yaml:80-145]()

### Layering Pattern

Mods use a consistent layering pattern where common files are loaded first, followed by mod-specific overrides:

```yaml
ChromeLayout:
	common|chrome/ingame.yaml         # Base ingame UI
	common|chrome/ingame-chat.yaml    # Standard chat UI
	ra|chrome/ingame-player.yaml      # RA-specific player UI
	ra|chrome/ingame-observer.yaml    # RA-specific observer UI
```

This allows mods to:
1. Inherit standard functionality from common resources
2. Override specific screens with mod-specific versions
3. Add new mod-specific screens

Sources: [mods/ra/mod.yaml:114-168]()

## Format and Assembly Configuration

### Assembly Loading

The `Assemblies` field [OpenRA.Game/Manifest.cs:68]() specifies which .NET assemblies contain mod code:

| Mod | Assemblies |
|-----|------------|
| Red Alert | `OpenRA.Mods.Common.dll, OpenRA.Mods.Cnc.dll` |
| C&C | `OpenRA.Mods.Common.dll, OpenRA.Mods.Cnc.dll` |
| Dune 2000 | `OpenRA.Mods.Common.dll, OpenRA.Mods.Cnc.dll, OpenRA.Mods.D2k.dll` |
| Tiberian Sun | `OpenRA.Mods.Common.dll, OpenRA.Mods.Cnc.dll` |

Example:

```yaml
Assemblies: OpenRA.Mods.Common.dll, OpenRA.Mods.Cnc.dll, OpenRA.Mods.D2k.dll
```

These assemblies are loaded by the `ObjectCreator` (see [Configuration System Architecture](#4.1)) and provide trait implementations, loaders, and game logic.

Sources: [mods/d2k/mod.yaml:78](), [mods/ra/mod.yaml:112](), [OpenRA.Game/Manifest.cs:156-157]()

### Package Format Support

The `PackageFormats` field declares which package loaders are available:

```yaml
PackageFormats: Mix                    # Red Alert: Westwood MIX files
PackageFormats: D2kSoundResources      # Dune 2000: D2K-specific sound format
```

These format names must match classes implementing the package loader interface.

Sources: [mods/ra/mod.yaml:8](), [mods/d2k/mod.yaml:8](), [OpenRA.Game/Manifest.cs:159-160]()

### Media Format Support

Each mod declares supported formats for different media types:

```yaml
SoundFormats: Aud, Wav
SpriteFormats: ShpTD, TmpRA, TmpTD, ShpTS
VideoFormats: Vqa, Wsa
SpriteSequenceFormat: ClassicTilesetSpecificSpriteSequence
TerrainFormat: DefaultTerrain
```

These declarations control which loaders are instantiated for each asset type.

Sources: [mods/ra/mod.yaml:269-277](), [OpenRA.Game/Manifest.cs:162-175]()

### Map Grid Configuration

The `MapGrid` section defines the coordinate system:

```yaml
# Rectangular grid (RA, C&C)
MapGrid:
	Type: Rectangular

# Isometric grid (TS)
MapGrid:
	EnableDepthBuffer: True
	Type: RectangularIsometric
	MaximumTerrainHeight: 16
	SubCellOffsets: 0,0,0, -362,0,0, 0,362,0, 362,0,0
	DefaultSubCell: 2
```

Sources: [mods/ra/mod.yaml:262-263](), [mods/ts/mod.yaml:105-110]()

## Multi-Mod Coexistence Architecture

### Mod Isolation Strategy

```mermaid
graph TB
    subgraph "Engine Layer"
        GameDLL["OpenRA.Game.dll<br/>(Core systems)"]
    end
    
    subgraph "Shared Framework Layer"
        CommonDLL["OpenRA.Mods.Common.dll<br/>(Shared traits/logic)"]
        CncDLL["OpenRA.Mods.Cnc.dll<br/>(C&C-family logic)"]
        D2kDLL["OpenRA.Mods.D2k.dll<br/>(D2K-specific)"]
    end
    
    subgraph "Data Layer - Isolated"
        RAData["mods/ra/<br/>Rules, sequences,<br/>weapons, assets"]
        CNCData["mods/cnc/<br/>Rules, sequences,<br/>weapons, assets"]
        D2KData["mods/d2k/<br/>Rules, sequences,<br/>weapons, assets"]
        TSData["mods/ts/<br/>Rules, sequences,<br/>weapons, assets"]
    end
    
    subgraph "Shared Resources"
        CommonData["mods/common/<br/>Chrome, fluent,<br/>hotkeys, scripts"]
    end
    
    GameDLL --> CommonDLL
    CommonDLL --> CncDLL
    CommonDLL --> D2kDLL
    
    CncDLL -.->|"uses"| RAData
    CncDLL -.->|"uses"| CNCData
    CncDLL -.->|"uses"| TSData
    D2kDLL -.->|"uses"| D2KData
    
    RAData -.->|"includes"| CommonData
    CNCData -.->|"includes"| CommonData
    D2KData -.->|"includes"| CommonData
    TSData -.->|"includes"| CommonData
```

Sources: [mods/ra/mod.yaml:112](), [mods/cnc/mod.yaml:94](), [mods/d2k/mod.yaml:78](), [mods/ts/mod.yaml:118]()

### Mod Selection and Loading

At runtime, only one mod is active. The `Manifest` class [OpenRA.Game/Manifest.cs:91-188]() loads the selected mod's `mod.yaml` and initializes its isolated environment:

1. Parse `mod.yaml` and process includes
2. Load specified assemblies
3. Mount file system packages in order
4. Load asset definitions (rules, sequences, etc.)
5. Initialize mod-specific systems

The `Id` field [OpenRA.Game/Manifest.cs:53]() uniquely identifies each mod (e.g., "ra", "cnc", "d2k", "ts").

Sources: [OpenRA.Game/Manifest.cs:91-188]()

### Map Compatibility

The `SupportsMapsFrom` field allows mods to load maps from related mods:

```yaml
SupportsMapsFrom: ra                    # Red Alert
SupportsMapsFrom: cnc                   # C&C
SupportsMapsFrom: ts                    # Tiberian Sun
SupportsMapsFrom: d2k                   # Dune 2000
```

This is stored in `MapCompatibility` [OpenRA.Game/Manifest.cs:146-151]() as a list containing the mod's ID plus any compatible mod IDs.

Sources: [mods/ra/mod.yaml:267](), [OpenRA.Game/Manifest.cs:146-151]()

## Additional Configuration Sections

### Server Configuration

The `ServerTraits` section lists trait implementations for server-side logic:

```yaml
ServerTraits:
	LobbyCommands           # Chat commands
	SkirmishLogic           # AI player management
	PlayerPinger            # Connection monitoring
	MasterServerPinger      # Master server registration
```

These traits run on the server instance and manage multiplayer session state.

Sources: [mods/ra/mod.yaml:215-219]()

### Load Screen Configuration

The `LoadScreen` section specifies the loading screen implementation and assets:

```yaml
LoadScreen: LogoStripeLoadScreen
	Image: ra|uibits/loadscreen.png
	Image2x: ra|uibits/loadscreen-2x.png
	Image3x: ra|uibits/loadscreen-3x.png
```

Different implementations exist for different visual styles (e.g., `CncLoadScreen` for C&C's unique style).

Sources: [mods/ra/mod.yaml:210-213](), [mods/cnc/mod.yaml:179-182]()

### Game Speed Configuration

The `GameSpeeds` section defines available simulation speeds:

```yaml
GameSpeeds:
	DefaultSpeed: default
	Speeds:
		slowest:
			Name: options-game-speed.slowest
			Timestep: 80
			OrderLatency: 2
		default:
			Name: options-game-speed.normal
			Timestep: 40
			OrderLatency: 3
		fastest:
			Name: options-game-speed.fastest
			Timestep: 20
			OrderLatency: 6
```

The `Timestep` controls simulation rate (milliseconds per tick), while `OrderLatency` affects network synchronization.

Sources: [mods/ra/mod.yaml:284-310]()

### Global Mod Data

Any sections not recognized as reserved module names [OpenRA.Game/Manifest.cs:80-87]() are stored in `GlobalModData` [OpenRA.Game/Manifest.cs:89]():

```yaml
DiscordService:
	ApplicationId: 699222659766026240

AssetBrowser:
	SpriteExtensions: .shp, .tmp, .tem, .des, .sno, .int
	AudioExtensions: .aud, .wav
	VideoExtensions: .vqa, .wsa
```

This data is accessible to game logic for mod-specific configuration.

Sources: [OpenRA.Game/Manifest.cs:186-187](), [mods/ra/mod.yaml:279-282](), [mods/ra/mod.yaml:312-313]()

---

# Page: Entity Definitions and Rules

# Entity Definitions and Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- mods/cnc/rules/aircraft.yaml
- mods/cnc/rules/civilian-desert.yaml
- mods/cnc/rules/civilian.yaml
- mods/cnc/rules/defaults.yaml
- mods/cnc/rules/infantry.yaml
- mods/cnc/rules/misc.yaml
- mods/cnc/rules/ships.yaml
- mods/cnc/rules/structures.yaml
- mods/cnc/rules/tech.yaml
- mods/cnc/rules/vehicles.yaml
- mods/d2k/rules/aircraft.yaml
- mods/d2k/rules/arrakis.yaml
- mods/d2k/rules/defaults.yaml
- mods/d2k/rules/infantry.yaml
- mods/d2k/rules/misc.yaml
- mods/d2k/rules/structures.yaml
- mods/d2k/rules/vehicles.yaml
- mods/d2k/weapons/debris.yaml
- mods/d2k/weapons/largeguns.yaml
- mods/d2k/weapons/missiles.yaml
- mods/d2k/weapons/other.yaml
- mods/d2k/weapons/smallguns.yaml
- mods/ra/rules/aircraft.yaml
- mods/ra/rules/civilian.yaml
- mods/ra/rules/defaults.yaml
- mods/ra/rules/husks.yaml
- mods/ra/rules/infantry.yaml
- mods/ra/rules/misc.yaml
- mods/ra/rules/ships.yaml
- mods/ra/rules/structures.yaml
- mods/ra/rules/vehicles.yaml
- mods/ts/bits/bigblue2.shp
- mods/ts/bits/harpyrotor.shp
- mods/ts/rules/aircraft.yaml
- mods/ts/rules/civilian-infantry.yaml
- mods/ts/rules/civilian-structures.yaml
- mods/ts/rules/civilian-vehicles.yaml
- mods/ts/rules/defaults.yaml
- mods/ts/rules/gdi-infantry.yaml
- mods/ts/rules/gdi-structures.yaml
- mods/ts/rules/gdi-support.yaml
- mods/ts/rules/gdi-vehicles.yaml
- mods/ts/rules/misc.yaml
- mods/ts/rules/nod-infantry.yaml
- mods/ts/rules/nod-structures.yaml
- mods/ts/rules/nod-support.yaml
- mods/ts/rules/nod-vehicles.yaml
- mods/ts/rules/shared-infantry.yaml
- mods/ts/rules/shared-structures.yaml
- mods/ts/rules/shared-support.yaml
- mods/ts/rules/shared-vehicles.yaml
- mods/ts/rules/trees.yaml
- mods/ts/sequences/aircraft.yaml
- mods/ts/sequences/civilian.yaml
- mods/ts/sequences/structures.yaml
- mods/ts/sequences/trees.yaml
- mods/ts/sequences/vehicles.yaml
- mods/ts/sequences/voxels.yaml

</details>



Entity definitions in OpenRA are the backbone of the game's data-driven content system. They define every interactive object in the simulation—from infantry and tanks to buildings and trees—using a declarative YAML format. This system relies on a high-performance **Trait-Composition** architecture, where an "Actor" is simply a container for functional "Traits" defined in the rules.

## Entity Definition Structure

Every entity (Actor) is defined by a unique ID and a collection of traits. Traits are the atomic units of logic, such as `Health`, `Mobile`, or `Armament`.

### Natural Language to Code Entity Space
The following diagram illustrates how YAML definitions are mapped to the underlying C# class structure during the engine's initialization phase.

```mermaid
flowchart TD
    subgraph "YAML Definition (Data Space)"
        Y_ID["Actor ID (e.g., '1TNK')"]
        Y_Inherit["Inherits: ^Vehicle"]
        Y_Trait["Trait Name (e.g., 'Health')"]
        Y_Val["Property: 'HP: 23000'"]
    end

    subgraph "Engine Core (Code Space)"
        C_ActorInfo["class ActorInfo"]
        C_TraitInfo["class TraitInfo"]
        C_ObjectCreator["class ObjectCreator"]
        C_Ruleset["class Ruleset"]
    end

    Y_ID -->|Parsed by MiniYaml| C_ActorInfo
    Y_Trait -->|Reflected by| C_ObjectCreator
    Y_Val -->|Field populated in| C_TraitInfo
    C_ActorInfo -->|Stored in| C_Ruleset
    Y_Inherit -->|Resolved by| C_Ruleset
```
Sources: [mods/ra/rules/vehicles.yaml:54-98](), [mods/ra/rules/defaults.yaml:237-300]()

## Inheritance and Archetypes

OpenRA uses a "caret" (`^`) convention to define **Archetypes** (abstract templates). These are not spawnable in-game but serve as base classes for concrete units.

### Inheritance Resolution Rules
1. **Linear Overriding**: Traits defined in the child actor override those in the parent archetype.
2. **Named Inheritance**: Using `Inherits@Suffix` allows inheriting from multiple archetypes without key collisions [mods/ra/rules/structures.yaml:1-10]().
3. **Trait Removal**: A trait can be explicitly removed from an inherited set using the hyphen prefix (e.g., `-AcceptsDeliveredCash:`) [mods/ra/rules/structures.yaml:115-115]().

### Common Archetype Hierarchy
The engine typically follows a deep hierarchy to share logic across units:

```mermaid
flowchart TD
    Base["^ExistsInWorld\n(Radar, Debug, Experience)"]
    Sprite["^SpriteActor\n(BodyOrientation, RenderSprites)"]
    Vehicle["^Vehicle\n(Mobile, Targetable, Selectable)"]
    Tracked["^TrackedVehicle\n(Locomotor: tracked)"]
    Tank["1TNK\n(Concrete Unit)"]

    Base --> Sprite
    Sprite --> Vehicle
    Vehicle --> Tracked
    Tracked --> Tank
```
Sources: [mods/ra/rules/defaults.yaml:1-13](), [mods/ra/rules/defaults.yaml:237-260](), [mods/ra/rules/vehicles.yaml:54-55]()

## Trait Composition

Actors are composed of functional components. Below are the primary trait categories found across the major mods (RA, CnC, D2K, TS).

### 1. Combat and Vitality
These traits define how an actor survives and fights.
*   **Health**: Defines `HP` values [mods/ra/rules/vehicles.yaml:17-17]().
*   **Armor**: Defines the `Type` (e.g., Wood, Heavy, Light) which interacts with weapon warheads [mods/ra/rules/structures.yaml:22-23]().
*   **Armament**: Links the actor to a `Weapon` definition and handles `LocalOffset` for firing points [mods/ra/rules/vehicles.yaml:84-89]().
*   **Turreted**: Allows a sub-section of the sprite to rotate independently [mods/ra/rules/vehicles.yaml:82-83]().

### 2. Movement (Locomotors)
The `Mobile` trait is the primary interface for movement, referencing a specific `Locomotor` (defined in `lua/locomotors.yaml`).
*   **Locomotives**: Common types include `wheeled`, `tracked`, `heavytracked`, and `amphibious` [mods/ra/rules/vehicles.yaml:20-21](), [mods/ra/rules/vehicles.yaml:217-219]().
*   **Speed**: Defined in integer units where 1024 is one cell per tick [mods/ra/rules/vehicles.yaml:75-75]().

### 3. Production and Economy
*   **Buildable**: Determines the `Queue`, `Cost`, and `Prerequisites` for the unit [mods/ra/rules/structures.yaml:11-16]().
*   **Valued**: Sets the `Cost` used for selling and statistics [mods/ra/rules/structures.yaml:7-8]().
*   **Production**: Allows a building to produce specific `ProductionTypes` (e.g., Infantry, Vehicle) [mods/ra/rules/structures.yaml:210-211]().

## Conditional Logic and State Management

OpenRA uses a **Condition System** to enable or disable traits dynamically based on game state (e.g., low power, veterancy, or status effects).

### The Condition Pipeline
1.  **Granting**: A trait like `GrantConditionOnDamageState` or `GainsExperience` triggers a condition [mods/ra/rules/defaults.yaml:47-59]().
2.  **Consuming**: Other traits use `RequiresCondition` or `PauseOnCondition` to react [mods/ra/rules/structures.yaml:27-27]().

| Trigger Trait | Condition Granted | Consumer Trait | Effect |
| :--- | :--- | :--- | :--- |
| `ExternalCondition@INVULNERABILITY` | `invulnerability` | `DamageMultiplier` | Modifier: 0 (Invincible) |
| `GrantConditionOnDamageState` | `damaged` | `Targetable@REPAIR` | Enables repair targeting |
| `GainsExperience` | `rank-elite` | `ChangesHealth@ELITE` | Enables self-healing |

Sources: [mods/ra/rules/defaults.yaml:166-176](), [mods/ra/rules/defaults.yaml:257-262](), [mods/ra/rules/defaults.yaml:105-114]()

## Visuals and Animations

The `Render` traits bridge the simulation to the `sequences.yaml` files.
*   **WithInfantryBody**: Handles sequences like `walk`, `stand`, and `shoot` for foot soldiers [mods/ra/rules/infantry.yaml:51-55]().
*   **WithSpriteTurret**: Renders a turret on top of the base body [mods/ra/rules/vehicles.yaml:92-92]().
*   **WithBuildingBib**: Renders the concrete foundation under structures [mods/ra/rules/structures.yaml:105-106]().

## Mod-Specific Implementations

While the engine is shared, mods implement unique rules:
*   **D2K (Dune 2000)**: Features the `AttractsWorms` trait for units moving on sand [mods/d2k/rules/vehicles.yaml:47-48]().
*   **TS (Tiberian Sun)**: Uses `EmpDisable` to shut down units via EMP weapons [mods/ts/rules/defaults.yaml:112-126]().
*   **RA (Red Alert)**: Implements `IronCurtainable` for temporary invulnerability [mods/ra/rules/defaults.yaml:166-171]().

Sources: [mods/d2k/rules/vehicles.yaml:47-48](), [mods/ts/rules/defaults.yaml:112-126](), [mods/ra/rules/defaults.yaml:166-171]()

---

# Page: World and Player Configuration

# World and Player Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Mods.Cnc/Traits/Buildings/ClonesProducedUnits.cs
- OpenRA.Mods.Cnc/Traits/Cloneable.cs
- OpenRA.Mods.Cnc/Traits/TDGunboat.cs
- OpenRA.Mods.Common/Activities/Air/DeliverBulkOrder.cs
- OpenRA.Mods.Common/Scripting/Properties/ProductionProperties.cs
- OpenRA.Mods.Common/Traits/Buildable.cs
- OpenRA.Mods.Common/Traits/Buildings/Building.cs
- OpenRA.Mods.Common/Traits/Buildings/Exit.cs
- OpenRA.Mods.Common/Traits/Buildings/ProductionAirdrop.cs
- OpenRA.Mods.Common/Traits/Crates/Crate.cs
- OpenRA.Mods.Common/Traits/Crates/GiveBaseBuilderCrateAction.cs
- OpenRA.Mods.Common/Traits/FireWarheadsOnDeath.cs
- OpenRA.Mods.Common/Traits/Health.cs
- OpenRA.Mods.Common/Traits/Husk.cs
- OpenRA.Mods.Common/Traits/Immobile.cs
- OpenRA.Mods.Common/Traits/Player/BulkProductionQueue.cs
- OpenRA.Mods.Common/Traits/Player/ClassicParallelProductionQueue.cs
- OpenRA.Mods.Common/Traits/Player/ClassicProductionQueue.cs
- OpenRA.Mods.Common/Traits/Player/ParallelProductionQueue.cs
- OpenRA.Mods.Common/Traits/Player/PlayerResources.cs
- OpenRA.Mods.Common/Traits/Player/ProductionQueue.cs
- OpenRA.Mods.Common/Traits/Power/Player/PowerManager.cs
- OpenRA.Mods.Common/Traits/Production.cs
- OpenRA.Mods.Common/Traits/ProductionBulkAirDrop.cs
- OpenRA.Mods.Common/Traits/ProductionFromMapEdge.cs
- OpenRA.Mods.Common/Traits/ProductionParadrop.cs
- OpenRA.Mods.Common/Traits/StoresResources.cs
- OpenRA.Mods.Common/Traits/SupportPowers/ProduceActorPower.cs
- OpenRA.Mods.Common/Traits/Tooltip.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/ProductionTooltipLogic.cs
- OpenRA.Mods.D2k/Widgets/Logic/PurchaseWidgetLogic.cs
- mods/cnc/rules/player.yaml
- mods/cnc/rules/world.yaml
- mods/d2k/rules/player.yaml
- mods/d2k/rules/world.yaml
- mods/ra/rules/player.yaml
- mods/ra/rules/world.yaml
- mods/ts/rules/player.yaml
- mods/ts/rules/world.yaml

</details>



## Purpose and Scope

This page documents the YAML configuration system for world-level and player-level game rules. The `world.yaml` and `player.yaml` files define core gameplay systems that apply globally to a match, including terrain movement rules (locomotors), faction definitions, resource types, production queues, and map options. These configurations bridge the gap between raw engine traits and mod-specific gameplay logic.

## Configuration File Structure

Each mod contains two primary configuration files that define match-level rules:

| File | Purpose | Key Definitions |
|------|---------|----------------|
| `world.yaml` | World-level traits and behaviors | Locomotors, Factions, Resource rendering, Map options, Starting units |
| `player.yaml` | Player-specific capabilities | Production queues, Tech prerequisites, Victory conditions, Resource values |

Both files use actor definitions (`World`, `EditorWorld`, `Player`, `EditorPlayer`) with trait compositions to define gameplay systems.

**Sources:** [mods/ts/rules/world.yaml:1-438](), [mods/d2k/rules/player.yaml:1-192](), [mods/ra/rules/player.yaml:1-188]()

## World Actor Architecture

The `World` actor serves as a container for global game systems. Each mod defines two world configurations:

```mermaid
graph TB
    BaseWorld["^BaseWorld<br/>Shared world traits"]
    World["World<br/>In-game simulation"]
    EditorWorld["EditorWorld<br/>Map editor mode"]
    
    Palettes["^Palettes<br/>Color palettes"]
    
    BaseWorld -->|"Inherits"| Palettes
    World -->|"Inherits"| BaseWorld
    EditorWorld -->|"Inherits"| BaseWorld
    
    World -->|"adds"| ChatCommands["ChatCommands<br/>DevCommands<br/>PlayerCommands"]
    World -->|"adds"| MapOptions["MapOptions<br/>StartingUnits<br/>CrateSpawner"]
    World -->|"adds"| Simulation["PathFinder<br/>ValidateOrder<br/>RadarPings"]
    
    EditorWorld -->|"adds"| Editor["EditorActorLayer<br/>EditorCursorLayer<br/>EditorActionManager"]
```

**Sources:** [mods/ts/rules/world.yaml:1-11](), [mods/ts/rules/world.yaml:234-403](), [mods/ts/rules/world.yaml:405-438]()

### ^BaseWorld Trait Composition

The `^BaseWorld` archetype defines core systems present in both gameplay and editor modes:

```yaml
^BaseWorld:
    Inherits: ^Palettes
    ScreenMap:           # Screen-space actor indexing
    ActorMap:            # World-space actor indexing
    Selection:           # Selection manager
    ControlGroups:       # Unit group management
    MusicPlaylist:       # Music system
    TerrainRenderer:     # Terrain rendering
    ShroudRenderer:      # Fog of war rendering
    # Locomotor definitions follow...
    # Faction definitions follow...
```

**Sources:** [mods/ts/rules/world.yaml:1-11](), [mods/ra/rules/world.yaml:1-11](), [mods/d2k/rules/world.yaml:1-11]()

## Locomotor System

Locomotors define how units move across terrain types. Each locomotor specifies terrain speed modifiers, crush capabilities, and cell-sharing behavior. These are referenced by the `Mobile` trait on units.

### Locomotor Configuration Structure

```mermaid
graph LR
    Locomotor["Locomotor@NAME<br/>Movement rules"]
    Name["Name: 'identifier'<br/>Referenced by Mobile trait"]
    Crushes["Crushes: class1, class2<br/>What this unit crushes"]
    SharesCell["SharesCell: bool<br/>Can coexist with other units"]
    TerrainSpeeds["TerrainSpeeds:<br/>terrain: speed<br/>Per-terrain modifiers"]
    
    Locomotor --> Name
    Locomotor --> Crushes
    Locomotor --> SharesCell
    Locomotor --> TerrainSpeeds
    
    TerrainSpeeds --> PathingCost["Optional PathingCost:<br/>Makes terrain less desirable"]
```

**Sources:** [mods/ts/rules/world.yaml:19-189](), [mods/ra/rules/world.yaml:12-90]()

### Locomotor Examples Across Mods

| Mod | Locomotor | TerrainSpeeds Example | Crushes | Special Features |
|-----|-----------|----------------------|---------|------------------|
| TS | `FOOT` | Clear:90, Tiberium:90 | `crate` | Infantry movement |
| TS | `JUMPJET` | Clear:90, Jumpjet:110 | `crate` | `JumpjetTransitionCost: 100` |
| TS | `SUBTERRANEAN` | Subterranean:120 | `wall, crate, infantry` | `SubterraneanTransitionTerrainTypes` |
| RA | `NAVAL` | Water:100 | `crate` | Water-only movement |
| D2K | `WORM` | Sand:100, Spice:100 | None | Sandworm special movement |

**Sources:** [mods/ts/rules/world.yaml:19-189](), [mods/ra/rules/world.yaml:12-90](), [mods/d2k/rules/world.yaml:22-78](), [mods/cnc/rules/world.yaml:19-127]()

## Faction System

Factions represent playable sides with distinct unit rosters. The `Faction` trait defines metadata and random faction selection behavior.

```mermaid
graph TB
    subgraph "Faction Definitions"
        Random["Faction@Random<br/>InternalName: Random"]
        GDI["Faction@gdi<br/>InternalName: gdi"]
        NOD["Faction@nod<br/>InternalName: nod"]
    end
    
    Random -->|"RandomFactionMembers"| GDI
    Random -->|"RandomFactionMembers"| NOD
    
    subgraph "Faction Properties"
        Name["Name: localized display name"]
        InternalName["InternalName: code identifier"]
        Description["Description: localized text"]
        Side["Side: grouping category"]
        Selectable["Selectable: bool"]
    end
    
    GDI --> Name
    GDI --> InternalName
    GDI --> Description
```

**Sources:** [mods/ts/rules/world.yaml:190-202](), [mods/ra/rules/world.yaml:96-148]()

## Resource System Configuration

Resource types (Tiberium, Ore, Spice) are configured through coordinated traits.

```mermaid
graph TB
    subgraph "Resource Definition Pipeline"
        Renderer["ResourceRenderer/<br/>TSTiberiumRenderer/<br/>D2kResourceRenderer"]
        Layer["ResourceLayer/<br/>TSResourceLayer/<br/>EditorResourceLayer"]
    end
    
    Renderer -->|"Visual representation"| Sequences["Sequences: sprite names<br/>Palette: color scheme"]
    Layer -->|"Gameplay properties"| Properties["ResourceIndex: int<br/>TerrainType: terrain<br/>MaxDensity: int"]
    
    subgraph "Player Configuration"
        PlayerResources["PlayerResources:<br/>ResourceValues"]
    end
    
    PlayerResources -->|"Credits per cell"| Values["Tiberium: 25<br/>BlueTiberium: 40"]
```

**Sources:** [mods/ts/rules/world.yaml:206-295](), [mods/d2k/rules/player.yaml:1-6](), [mods/ra/rules/world.yaml:149-218]()

### Resource Values in Player Configuration

Player-level resource values define credits per harvested cell:

```yaml
^BasePlayer:
    PlayerResources:
        ResourceValues:
            Tiberium: 25        # 25 credits per cell
            BlueTiberium: 40    # Premium resource
            Veins: 0            # Spreads but has no value
```

**Sources:** [mods/ts/rules/player.yaml:1-8](), [mods/d2k/rules/player.yaml:1-6](), [mods/ra/rules/player.yaml:1-7]()

## Player Configuration and Production

The `Player` actor defines per-player capabilities including production, economy, and victory conditions.

### Production Queue System

Production is managed by `ProductionQueue` and its derivatives. The logic for rendering tooltips for these queues is handled by `ProductionTooltipLogic`.

| Class | Role | File |
|-------|------|------|
| `ProductionQueue` | Manages the list of items being built for a player. | [OpenRA.Mods.Common/Traits/Player/ProductionQueue.cs:136-173]() |
| `ProductionQueueInfo` | Defines YAML properties for queues (BuildDurationModifier, PayUpFront, etc). | [OpenRA.Mods.Common/Traits/Player/ProductionQueue.cs:24-134]() |
| `Production` | Attached to buildings to allow them to exit units into the world. | [OpenRA.Mods.Common/Traits/Production.cs:33-149]() |
| `ProductionTooltipLogic` | UI logic for displaying cost, time, and power in production tooltips. | [OpenRA.Mods.Common/Widgets/Logic/Ingame/ProductionTooltipLogic.cs:21-175]() |

```mermaid
graph TD
    PlayerActor["Player Actor"]
    Queue["ProductionQueue<br/>(Building, Infantry, etc)"]
    Factory["Production Trait<br/>(Barracks, Factory)"]
    Logic["ProductionTooltipLogic"]
    
    PlayerActor --> Queue
    Queue -->|"References"| Factory
    Logic -->|"Queries"| Queue
    Logic -->|"Calculates"| TooltipData["Cost, Time, Power"]
```

**Sources:** [OpenRA.Mods.Common/Traits/Player/ProductionQueue.cs:24-173](), [OpenRA.Mods.Common/Widgets/Logic/Ingame/ProductionTooltipLogic.cs:21-175]()

### Building Footprints and Placement

Buildings use footprints to define occupied and passable cells. This is managed by the `Building` trait.

```csharp
public enum FootprintCellType
{
    Empty = '_',
    OccupiedPassable = '=',
    Occupied = 'x',
    OccupiedUntargetable = 'X',
    OccupiedPassableTransitOnly = '+'
}
```

**Sources:** [OpenRA.Mods.Common/Traits/Buildings/Building.cs:22-29](), [OpenRA.Mods.Common/Traits/Buildings/Building.cs:31-63]()

## Map Options and Starting Units

### Starting Units Configuration

`StartingUnits` traits define unit compositions for different starting conditions chosen in the lobby.

```yaml
StartingUnits@lightallies:
    Class: light
    ClassName: options-starting-units.light-support
    Factions: allies, england, france, germany
    BaseActor: mcv
    SupportActors: e1,e1,e1,e3,e3,jeep,1tnk
    InnerSupportRadius: 3
    OuterSupportRadius: 5
```

**Sources:** [mods/ra/rules/world.yaml:234-241](), [mods/d2k/rules/world.yaml:189-196]()

### Crate Spawner Configuration

Random crates are managed by the `CrateSpawner` in `world.yaml`. Units collect them via the `Crate` trait.

| Class | Role | File |
|-------|------|------|
| `Crate` | Logic for crate collection, crushing, and parachute landing. | [OpenRA.Mods.Common/Traits/Crates/Crate.cs:75-182]() |
| `CrateInfo` | Defines valid terrain and crush classes for crates. | [OpenRA.Mods.Common/Traits/Crates/Crate.cs:22-73]() |

**Sources:** [OpenRA.Mods.Common/Traits/Crates/Crate.cs:22-182](), [mods/ts/rules/world.yaml:370-377]()

## Lobby Prerequisites and Checkboxes

The `LobbyPrerequisiteCheckbox` trait adds game rule toggles to the lobby, granting specific prerequisites to players when enabled.

```yaml
LobbyPrerequisiteCheckbox@GLOBALFACTUNDEPLOY:
    ID: factundeploy
    Label: checkbox-redeployable-mcvs.label
    Enabled: True
    Prerequisites: global-factundeploy
```

**Sources:** [mods/ra/rules/player.yaml:132-138](), [mods/ts/rules/player.yaml:107-113]()

## Editor-Specific Configuration

The `EditorWorld` actor provides map editor functionality, including specialized layers for placing actors and painting resources.

```yaml
EditorWorld:
    Inherits: ^BaseWorld
    EditorActorLayer:          # Actor placement/editing
    EditorCursorLayer:         # Cursor rendering
    EditorResourceLayer:       # Resource painting
```

**Sources:** [mods/ts/rules/world.yaml:405-438](), [mods/ra/rules/world.yaml:301-327]()

---

# Page: Visual Asset Definitions

# Visual Asset Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Graphics/SpriteCache.cs
- OpenRA.Mods.Cnc/Graphics/ClassicSpriteSequence.cs
- OpenRA.Mods.Cnc/Graphics/ClassicTilesetSpecificSpriteSequence.cs
- OpenRA.Mods.Cnc/Traits/ClassicFacingBodyOrientation.cs
- OpenRA.Mods.Cnc/Traits/Render/WithCargo.cs
- OpenRA.Mods.Cnc/Util.cs
- OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs
- OpenRA.Mods.Common/Graphics/TilesetSpecificSpriteSequence.cs
- OpenRA.Mods.Common/Lint/CheckRunningUpdateRule.cs
- OpenRA.Mods.Common/Traits/BodyOrientation.cs
- OpenRA.Mods.Common/Traits/QuantizeFacingsFromSequence.cs
- OpenRA.Mods.Common/Traits/Turreted.cs
- OpenRA.Mods.Common/UpdateRules/MockUpdateRule.cs
- OpenRA.Mods.Common/Util.cs
- OpenRA.Mods.D2k/Graphics/D2kSpriteSequence.cs
- mods/cnc/rules/campaign-palettes.yaml
- mods/cnc/rules/palettes.yaml
- mods/cnc/sequences/aircraft.yaml
- mods/cnc/sequences/campaign.yaml
- mods/cnc/sequences/civilian.yaml
- mods/cnc/sequences/infantry.yaml
- mods/cnc/sequences/misc.yaml
- mods/cnc/sequences/structures.yaml
- mods/cnc/sequences/vehicles.yaml
- mods/d2k/rules/campaign-palettes.yaml
- mods/d2k/rules/map-generators.yaml
- mods/d2k/rules/palettes.yaml
- mods/d2k/sequences/aircraft.yaml
- mods/d2k/sequences/infantry.yaml
- mods/d2k/sequences/misc.yaml
- mods/d2k/sequences/structures.yaml
- mods/d2k/sequences/vehicles.yaml
- mods/ra/maps/bomber-john/sequences.yaml
- mods/ra/maps/drop-zone-w/sequences.yaml
- mods/ra/rules/decoration.yaml
- mods/ra/rules/fakes.yaml
- mods/ra/rules/palettes.yaml
- mods/ra/sequences/aircraft.yaml
- mods/ra/sequences/decorations.yaml
- mods/ra/sequences/infantry.yaml
- mods/ra/sequences/misc.yaml
- mods/ra/sequences/ships.yaml
- mods/ra/sequences/structures.yaml
- mods/ra/sequences/vehicles.yaml
- mods/ts/rules/bridges.yaml
- mods/ts/rules/critters.yaml
- mods/ts/rules/palettes.yaml
- mods/ts/sequences/critters.yaml
- mods/ts/sequences/infantry.yaml
- mods/ts/sequences/misc.yaml

</details>



Visual asset definitions in OpenRA specify how sprites, animations, and visual effects are displayed in the game. These definitions are primarily stored in `sequences/*.yaml` files (such as `misc.yaml`, `infantry.yaml`, and `vehicles.yaml`) within each mod directory. They control the appearance of units, buildings, explosions, projectiles, and UI elements by mapping raw sprite frames to named animations with specific rendering properties.

## System Architecture and Data Flow

The sequence system bridges the gap between raw asset files (SHP, R16, etc.) and the high-level actor traits that require animations.

```mermaid
graph TD
    subgraph "Data Layer (YAML)"
        MiscYAML["misc.yaml"]
        UnitYAML["units.yaml"]
        Defaults["Defaults Block"]
    end

    subgraph "Loading Logic (C#)"
        Loader["DefaultSpriteSequenceLoader"]
        Parser["ISpriteSequenceLoader.ParseSequences"]
        Creator["CreateSequence"]
    end

    subgraph "Runtime Objects"
        DSS["DefaultSpriteSequence"]
        Sache["SpriteCache"]
        SSeq["ISpriteSequence"]
    end

    MiscYAML --> Parser
    UnitYAML --> Parser
    Defaults --> Loader
    Parser --> Loader
    Loader --> Creator
    Creator --> DSS
    DSS --> Sache
    DSS -.-> SSeq
```

Sources: [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:23-60](), [mods/ra/sequences/misc.yaml:1-25]()

### Implementation Details
The core logic resides in `DefaultSpriteSequenceLoader` [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:23-60](). It parses the YAML nodes, handling the `Defaults` block which provides fallback values for all sequences in a collection [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:37-39](). Each individual animation is instantiated as a `DefaultSpriteSequence` object [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:65-161]().

## Sequence YAML Structure

Sequence files use a hierarchical structure where top-level keys define "Images" (collections usually corresponding to a unit type or effect category), and nested keys define specific "Sequences" (animations like `idle`, `run`, or `die`).

### Property Definitions
The `DefaultSpriteSequence` class defines the properties available in YAML through `SpriteSequenceField<T>` constants:

| Property | Code Reference | Default | Description |
| :--- | :--- | :--- | :--- |
| `Filename` | `Filename` [95]() | `null` | The sprite sheet file to load. |
| `Start` | `Start` [101]() | `0` | Starting frame index. |
| `Length` | `Length` [104]() | `1` | Number of frames in the animation. |
| `Tick` | `Tick` [118]() | `40` | Milliseconds between frames. |
| `Facings` | `Facings` [110]() | `1` | Number of directional facings provided. |
| `ZOffset` | `ZOffset` [122]() | `WDist.Zero` | Manual depth sorting adjustment. |
| `BlendMode` | `BlendMode` [159]() | `Alpha` | `Alpha`, `Additive`, `Subtractive`, etc. |
| `Transpose` | `Transpose` [147]() | `false` | Flips frame order for specific directional layouts. |

Sources: [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:95-161]()

## Key Visual Systems

### Directional Facings and Rotation
OpenRA uses a quantized facing system to determine which sprite frame to show based on an actor's orientation.

```mermaid
graph LR
    Actor["Actor Orientation (WAngle)"] --> Indexer["Util.IndexFacing"]
    Indexer --> Frame["Sequence Frame Index"]
    
    subgraph "Calculation"
        Quant["QuantizeFacing"]
        Step["1024 / Facings"]
    end
    
    Indexer -.-> Quant
    Quant -.-> Step
```

- **Quantization:** The engine divides the 1024-unit circle by the number of `Facings` defined in the sequence [OpenRA.Mods.Common/Util.cs:78-84]().
- **Turret Logic:** The `Turreted` trait uses `QuantizedFacings` to ensure the turret sprite matches the calculated world orientation [OpenRA.Mods.Common/Traits/Turreted.cs:153-165]().

Sources: [OpenRA.Mods.Common/Util.cs:78-107](), [OpenRA.Mods.Common/Traits/Turreted.cs:130-165]()

### Tileset-Specific Assets
To allow the same unit or decoration to look different on "Snow" vs "Temperate" maps, the `TilesetFilenames` property is used.

```yaml
crate:
    idle:
        TilesetFilenames:
            TEMPERATE: crate.tem
            SNOW: crate.sno
        ShadowStart: 1
```
Sources: [mods/ts/sequences/misc.yaml:49-56](), [mods/ra/sequences/infantry.yaml:74-79]()

### Combined and Layered Sequences
The `Combine` feature allows multiple sprite files to be layered into a single animation. This is heavily used for complex effects like the "scorch flames" in Red Alert, which layer multiple fire and smoke sprites with different scales and offsets.

```yaml
scorch_flames:
    large_flame:
        Combine:
            0:
                Filename: fire1.shp
                Offset: 0,-3
            7:
                Filename: smoke_m.shp
                Scale: 0.75
```
Sources: [mods/ra/sequences/misc.yaml:239-285](), [mods/cnc/sequences/misc.yaml:86-144]()

## Z-Ordering and Depth
The `ZOffset` and `ZRamp` properties control how sprites overlap.

1.  **ZOffset:** A static value added to the actor's Z-position. For example, projectiles often use `ZOffset: 1023` to appear above buildings [mods/ra/sequences/misc.yaml:15]().
2.  **ZRamp:** A boolean/integer flag (usually `1`) that adjusts the Z-depth based on the sprite's Y-coordinate. This prevents "sorting glitches" where a tall sprite's top half might incorrectly overlap an object behind it [mods/ts/sequences/misc.yaml:5]().
3.  **Shadows:** The `ShadowStart` and `ShadowZOffset` properties allow baked-in shadows to be rendered at a different depth (typically `ShadowZOffset: -5`) [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:129-132]().

Sources: [OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs:120-132](), [mods/ts/sequences/misc.yaml:1-5]()

## Mod-Specific Implementations

While most mods use `DefaultSpriteSequence`, some require specialized logic:

- **Dune 2000 (D2K):** Uses `DATA.R16` as a massive shared sprite archive. Sequences frequently define explicit `Frames` arrays to pick specific indices from this file [mods/d2k/sequences/misc.yaml:7-15]().
- **Tiberian Sun (TS):** Features complex `AlphaFade` and `IgnoreWorldTint` settings for its high-fidelity voxel-like sprites and ion-beam effects [mods/ts/sequences/misc.yaml:165-184]().
- **Classic C&C:** Utilizes `Transpose: true` for infantry, as original assets were often stored with directions grouped by frame rather than frames grouped by direction [mods/d2k/sequences/infantry.yaml:1-8]().

Sources: [mods/d2k/sequences/misc.yaml:1-166](), [mods/ts/sequences/misc.yaml:165-209](), [mods/d2k/sequences/infantry.yaml:1-30]()

---

# Page: User Interface and Settings

# User Interface and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Settings.cs
- OpenRA.Game/Widgets/Widget.cs
- OpenRA.Mods.Common/Widgets/BackgroundWidget.cs
- OpenRA.Mods.Common/Widgets/ButtonWidget.cs
- OpenRA.Mods.Common/Widgets/CheckboxWidget.cs
- OpenRA.Mods.Common/Widgets/DropDownButtonWidget.cs
- OpenRA.Mods.Common/Widgets/EditorViewportControllerWidget.cs
- OpenRA.Mods.Common/Widgets/HotkeyEntryWidget.cs
- OpenRA.Mods.Common/Widgets/LabelWidget.cs
- OpenRA.Mods.Common/Widgets/Logic/CommandHistory.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/ActorEditLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/CommonSelectorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/MapEditorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/AddFactionSuffixLogic.cs
- OpenRA.Mods.Common/Widgets/ProductionTabsWidget.cs
- OpenRA.Mods.Common/Widgets/ScrollPanelWidget.cs
- OpenRA.Mods.Common/Widgets/TextFieldWidget.cs
- OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs
- OpenRA.Mods.Common/Widgets/WidgetUtils.cs
- mods/cnc/chrome.yaml
- mods/cnc/chrome/editor.yaml
- mods/cnc/chrome/settings.yaml
- mods/cnc/fluent/chrome.ftl
- mods/cnc/metrics.yaml
- mods/cnc/uibits/chrome.png
- mods/common/chrome/editor.yaml
- mods/common/chrome/settings.yaml
- mods/common/fluent/chrome.ftl
- mods/common/fluent/common.ftl
- mods/common/hotkeys/editor.yaml
- mods/common/metrics.yaml
- mods/d2k/chrome.yaml
- mods/d2k/metrics.yaml
- mods/d2k/uibits/dialog.png
- mods/d2k/uibits/loadscreen.png
- mods/ra/chrome.yaml
- mods/ra/metrics.yaml
- mods/ra/uibits/dialog.png
- mods/ts/chrome.yaml
- mods/ts/metrics.yaml
- mods/ts/uibits/dialog.png
- mods/ts/uibits/loadscreen.png

</details>



This document provides an overview of OpenRA's user interface framework and configuration system. It covers the architecture that manages player settings, renders menus and in-game UI, and handles player interaction with the game.

For detailed information about specific subsystems:
- Settings persistence and module architecture, see [Settings System](#5.1)
- Widget framework, Chrome UI definitions, and viewport control, see [UI Framework and Widgets](#5.2)
- Lobby interfaces, multiplayer setup, and menu systems, see [Lobby and Menus](#5.3)

For game orchestration and lifecycle management, see [Game Orchestration and Lifecycle](#3.1).

## Architecture Overview

OpenRA separates UI concerns into three primary layers: **Settings Management** (persistent configuration), **Widget Framework** (declarative UI rendering), and **Chrome Logic** (UI behavior and interaction). This separation allows configuration to be data-driven via YAML, UI layouts to be mod-specific, and game logic to remain independent of presentation.

### UI and Settings Component Relationships

```mermaid
graph TB
    subgraph "Settings Layer"
        SettingsFile["settings.yaml<br/>(Platform.SupportDir)"]
        Settings["Settings<br/>OpenRA.Game/Settings.cs"]
        SettingsModules["Settings Modules"]
        GameSettings["GameSettings"]
        GraphicSettings["GraphicSettings"]
        SoundSettings["SoundSettings"]
        PlayerSettings["PlayerSettings"]
        ServerSettings["ServerSettings"]
        DebugSettings["DebugSettings"]
    end
    
    subgraph "Widget Framework Layer"
        ChromeYAML["chrome/*.yaml<br/>mod-specific"]
        WidgetLoader["WidgetLoader"]
        ChromeProvider["ChromeProvider"]
        ChromeMetrics["ChromeMetrics"]
        WidgetTree["Widget Tree"]
        Ui["Ui (Static)"]
    end
    
    subgraph "Logic Layer"
        ChromeLogic["ChromeLogic<br/>Base class"]
        LobbyLogic["LobbyLogic"]
        SettingsLogic["SettingsLogic"]
        IngameChatLogic["IngameChatLogic"]
        ViewportController["ViewportControllerWidget"]
    end
    
    subgraph "Game Integration"
        Game["Game<br/>Game.cs"]
        ModData["ModData"]
        World["World"]
        OrderManager["OrderManager"]
    end
    
    SettingsFile -->|"Loads"| Settings
    Settings -->|"Contains"| SettingsModules
    SettingsModules -->|"Typed modules"| GameSettings
    SettingsModules -->|"Typed modules"| GraphicSettings
    SettingsModules -->|"Typed modules"| SoundSettings
    SettingsModules -->|"Typed modules"| PlayerSettings
    SettingsModules -->|"Typed modules"| ServerSettings
    SettingsModules -->|"Typed modules"| DebugSettings
    
    Game -->|"Game.Settings"| Settings
    Game -->|"OpenWindow/LoadWidget"| Ui
    
    ChromeYAML -->|"Parsed by"| WidgetLoader
    WidgetLoader -->|"Creates"| WidgetTree
    ChromeProvider -->|"Provides styling"| WidgetTree
    ChromeMetrics -->|"Provides metrics"| WidgetTree
    Ui -->|"Manages"| WidgetTree
    
    WidgetTree -->|"Instantiates"| ChromeLogic
    ChromeLogic -->|"Derived classes"| LobbyLogic
    ChromeLogic -->|"Derived classes"| SettingsLogic
    ChromeLogic -->|"Derived classes"| IngameChatLogic
    WidgetTree -->|"Contains"| ViewportController
    
    LobbyLogic -->|"Uses"| OrderManager
    LobbyLogic -->|"Accesses"| Settings
    SettingsLogic -->|"Modifies"| Settings
    ViewportController -->|"Controls viewport"| World
    
    ModData -->|"WidgetLoader"| WidgetLoader
```

**Sources:**
- [OpenRA.Game/Settings.cs:381-415]()
- [OpenRA.Game/Widgets/Widget.cs:24-38]()
- [OpenRA.Game/Settings.cs:51-88]()

## Settings System Architecture

The `Settings` class manages all persistent configuration via a modular architecture. Each category of settings is defined as a `SettingsModule` ([OpenRA.Game/Settings.cs:51-88]()) subclass with a `YamlNode` attribute specifying its serialization key.

### Settings Module Categories

| Module Class | YAML Key | Purpose | File Reference |
|--------------|----------|---------|----------------|
| `PlayerSettings` | `Player` | Player identity (name, color, server) | [OpenRA.Game/Settings.cs:307-315]() |
| `GameSettings` | `Game` | Gameplay preferences (scrolling, UI behavior) | [OpenRA.Game/Settings.cs:317-379]() |
| `GraphicSettings` | `Graphics` | Display settings (resolution, vsync, framerate) | [OpenRA.Game/Settings.cs:235-283]() |
| `SoundSettings` | `Sound` | Audio configuration (volumes, device selection) | [OpenRA.Game/Settings.cs:285-305]() |
| `ServerSettings` | `Server` | Multiplayer server configuration | [OpenRA.Game/Settings.cs:90-184]() |
| `DebugSettings` | `Debug` | Developer and diagnostic options | [OpenRA.Game/Settings.cs:186-233]() |

Settings are accessed globally via `Game.Settings`.

### Settings Load/Save Flow

```mermaid
sequenceDiagram
    participant Main as Game Startup
    participant Settings as Settings
    participant Module as SettingsModule
    participant YAML as settings.yaml
    participant Field as FieldLoader
    
    Main->>Settings: InitializeSettings(args)
    Settings->>YAML: Load settings.yaml
    YAML-->>Settings: MiniYaml nodes
    
    loop For each module
        Settings->>Module: GetOrCreate<T>()
        Module->>Module: Create instance
        Settings->>Field: FieldLoader.Load(module, yaml)
        Field->>Module: Set field values
        Settings->>Main: Override with args
        Settings->>Module: Store in TypeDictionary
    end
    
    Settings-->>Main: Settings instance
    
    Note over Main,Settings: Runtime modifications...
    
    Main->>Module: module.Save()
    Module->>Module: Commit()
    Module->>Settings: Save(false)
    Settings->>YAML: Write to settings.yaml
```

**Sources:**
- [OpenRA.Game/Settings.cs:396-479]()
- [OpenRA.Game/Settings.cs:66-87]()

### Key Settings Properties

**GameSettings** ([OpenRA.Game/Settings.cs:317-379]()):
- `ViewportEdgeScroll`, `ViewportEdgeScrollMargin`: Edge scrolling configuration.
- `MouseControlStyle`: Classic/Modern/OtherRTS mouse behavior.
- `MouseScrollType`: Disabled/Standard/Inverted/Joystick scrolling.
- `StatusBars`, `TargetLines`: Visual preference enums.

**GraphicSettings** ([OpenRA.Game/Settings.cs:235-283]()):
- `Mode`: Windowed/Fullscreen/PseudoFullscreen.
- `CapFramerate`, `MaxFramerate`: Framerate limiting.
- `UIScale`, `ViewportDistance`: UI and viewport scaling.

**SoundSettings** ([OpenRA.Game/Settings.cs:285-305]()):
- `SoundVolume`, `MusicVolume`, `VideoVolume`: Audio levels (0.0-1.0).
- `Mute`, `MuteBackgroundMusic`: Muting controls.

**Sources:**
- [OpenRA.Game/Settings.cs:317-379]()
- [OpenRA.Game/Settings.cs:235-283]()
- [OpenRA.Game/Settings.cs:285-305]()

## Widget Framework Overview

OpenRA's UI is built on a hierarchical widget system defined in YAML files located in `mods/*/chrome/*.yaml`. The static `Ui` class ([OpenRA.Game/Widgets/Widget.cs:24-187]()) manages the root widget and focus.

### Widget System Architecture

```mermaid
graph TB
    subgraph "Widget Definition (YAML)"
        ChromeFile["mods/mod/chrome/settings.yaml"]
        WidgetDef["Container@SETTINGS_PANEL"]
        ChildDef["Button@BACK_BUTTON"]
        LogicAttr["Logic: SettingsLogic"]
    end
    
    subgraph "Widget Loading"
        WidgetLoader["WidgetLoader"]
        ObjectCreator["ObjectCreator"]
        FieldLoader["FieldLoader"]
    end
    
    subgraph "Widget Tree (Runtime)"
        RootWidget["Widget Instance"]
        Children["Children List"]
        LogicObject["ChromeLogic Instance"]
    end
    
    subgraph "Rendering Pipeline"
        UiRoot["Ui.Root"]
        TickOuter["TickOuter()"]
        DrawOuter["DrawOuter()"]
    end
    
    ChromeFile -->|"Parsed by"| WidgetLoader
    WidgetDef -->|"Defines"| WidgetLoader
    LogicAttr -->|"Instantiates"| ObjectCreator
    
    WidgetLoader -->|"Creates"| RootWidget
    ObjectCreator -->|"Creates"| LogicObject
    FieldLoader -->|"Loads properties"| RootWidget
    
    LogicObject -->|"Attached to"| RootWidget
    RootWidget -->|"Contains"| Children
    
    UiRoot -->|"Root widget"| RootWidget
    TickOuter -->|"Per widget"| RootWidget
    DrawOuter -->|"Per widget"| RootWidget
```

**Sources:**
- [OpenRA.Game/Widgets/Widget.cs:212-258]()
- [OpenRA.Game/Widgets/Widget.cs:24-105]()
- [mods/common/chrome/settings.yaml:1-15]()

### Widget Interaction

Widgets follow a consistent lifecycle and receive input events via the `Ui` static class:
- `HandleInput(MouseInput mi)`: Dispatches mouse events to focused or under-cursor widgets ([OpenRA.Game/Widgets/Widget.cs:112-140]()).
- `HandleKeyPress(KeyInput e)`: Dispatches keyboard events to `KeyboardFocusWidget` ([OpenRA.Game/Widgets/Widget.cs:145-151]()).
- `OpenWindow(string id)`: Loads and pushes a new widget window onto the `WindowList` stack ([OpenRA.Game/Widgets/Widget.cs:68-83]()).

**Sources:**
- [OpenRA.Game/Widgets/Widget.cs:112-160]()
- [OpenRA.Game/Widgets/Widget.cs:46-83]()

## ChromeLogic System

`ChromeLogic` ([OpenRA.Game/Widgets/Widget.cs:189-196]()) classes bind behavior to widget trees. Logic classes are defined in YAML and instantiated during widget loading.

### Example: Settings Panel Implementation

The settings panel demonstrates the full UI stack integration. The YAML definition ([mods/common/chrome/settings.yaml:1-10]()) binds `SettingsLogic` to the `SETTINGS_PANEL` container.

```mermaid
graph LR
    subgraph "settings.yaml Definition"
        Panel["Container@SETTINGS_PANEL"]
        Logic["Logic: SettingsLogic"]
        Tabs["Tab Buttons"]
    end
    
    subgraph "SettingsLogic"
        Constructor["SettingsLogic(widget, args)"]
        TabHandlers["Tab Click Handlers"]
    end
    
    subgraph "Settings Modules"
        GameSettings2["GameSettings"]
        GraphicSettings2["GraphicSettings"]
        SoundSettings2["SoundSettings"]
    end
    
    Panel -->|"Instantiates"| Constructor
    TabHandlers -->|"Reset values"| GameSettings2
    TabHandlers -->|"Reset values"| GraphicSettings2
    TabHandlers -->|"Reset values"| SoundSettings2
```

**Sources:**
- [mods/common/chrome/settings.yaml:1-10]()
- [mods/cnc/chrome/settings.yaml:1-10]()
- [OpenRA.Game/Widgets/Widget.cs:189-196]()

## Viewport Control

`ViewportControllerWidget` ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:26-27]()) manages camera movement and zooming. It supports:
- **Edge Scrolling**: Triggered when the mouse is near window boundaries ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:195-197]()).
- **Joystick Scrolling**: Enabled via settings, allowing proportional movement ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:185-192]()).
- **Hotkeys**: Zooming and jumping to map edges ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:31-42]()).

**Sources:**
- [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:26-104]()
- [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:183-197]()

## Summary

OpenRA's UI and Settings system provides:
1. **Modular Settings**: Type-safe modules with automatic YAML serialization ([OpenRA.Game/Settings.cs:51-88]()).
2. **Declarative UI**: Hierarchical widget trees defined in data ([OpenRA.Game/Widgets/Widget.cs:212-258]()).
3. **Logic Separation**: Behavior is encapsulated in `ChromeLogic` objects ([OpenRA.Game/Widgets/Widget.cs:189-196]()).
4. **Mod-Specific Chrome**: Visual assets (images, regions) defined in `chrome.yaml` for each mod ([mods/cnc/chrome.yaml:1-13]()).

**Sources:**
- [OpenRA.Game/Settings.cs:51-88]()
- [OpenRA.Game/Widgets/Widget.cs:24-187]()
- [mods/ra/chrome.yaml:1-27]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Settings.cs
- OpenRA.Mods.Common/Widgets/EditorViewportControllerWidget.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/ActorEditLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/CommonSelectorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/MapEditorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/IntroductionPromptLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Settings/AdvancedSettingsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Settings/AudioSettingsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Settings/DisplaySettingsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Settings/GamePlaySettingsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Settings/InputSettingsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Settings/SettingsLogic.cs
- OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs
- mods/cnc/chrome/editor.yaml
- mods/cnc/chrome/mainmenu-prompts.yaml
- mods/cnc/chrome/settings-advanced.yaml
- mods/cnc/chrome/settings-audio.yaml
- mods/cnc/chrome/settings-display.yaml
- mods/cnc/chrome/settings-gameplay.yaml
- mods/cnc/chrome/settings-input.yaml
- mods/cnc/chrome/settings.yaml
- mods/cnc/fluent/chrome.ftl
- mods/common/chrome/editor.yaml
- mods/common/chrome/mainmenu-prompts.yaml
- mods/common/chrome/settings-advanced.yaml
- mods/common/chrome/settings-audio.yaml
- mods/common/chrome/settings-display.yaml
- mods/common/chrome/settings-gameplay.yaml
- mods/common/chrome/settings-input.yaml
- mods/common/chrome/settings.yaml
- mods/common/fluent/chrome.ftl
- mods/common/fluent/common.ftl
- mods/common/hotkeys/editor.yaml

</details>



This page documents OpenRA's settings architecture, including how game, graphics, sound, server, player, and debug configuration is loaded from YAML, stored in memory, and persisted back to disk. The settings system provides a typed, extensible framework for managing user preferences and server configuration.

For information about the UI widgets that display settings panels, see [UI Framework and Widgets](#5.2).

## Architecture Overview

The settings system consists of a modular architecture where different configuration categories inherit from a common `SettingsModule` base class and are managed by a central `Settings` container. Each module maps to a YAML node in the settings file and can be either shared across all mods or mod-specific.

```mermaid
graph TB
    subgraph "Settings File Layer"
        SettingsYAML["settings.yaml<br/>(User's AppData)"]
    end
    
    subgraph "Settings Container"
        Settings["Settings<br/>OpenRA.Game/Settings.cs:381-538"]
        TypeDict["TypeDictionary<br/>modules collection"]
        YamlNodes["List<MiniYamlNodeBuilder><br/>yaml nodes"]
    end
    
    subgraph "Settings Modules"
        SettingsModule["SettingsModule (abstract)<br/>OpenRA.Game/Settings.cs:51-88"]
        PlayerSettings["PlayerSettings<br/>OpenRA.Game/Settings.cs:307-315"]
        GameSettings["GameSettings<br/>OpenRA.Game/Settings.cs:317-379"]
        SoundSettings["SoundSettings<br/>OpenRA.Game/Settings.cs:285-305"]
        GraphicSettings["GraphicSettings<br/>OpenRA.Game/Settings.cs:235-283"]
        ServerSettings["ServerSettings<br/>OpenRA.Game/Settings.cs:90-184"]
        DebugSettings["DebugSettings<br/>OpenRA.Game/Settings.cs:186-233"]
    end
    
    subgraph "Attributes & Metadata"
        YamlNodeAttr["YamlNodeAttribute<br/>defines YAML key & shared flag"]
        DescAttr["DescAttribute<br/>field documentation"]
    end
    
    subgraph "Consumers"
        Game["Game.Settings<br/>global access point"]
        Widgets["UI Widgets<br/>ViewportControllerWidget, etc."]
        Server["Server<br/>multiplayer host"]
    end
    
    SettingsYAML -->|"MiniYaml.FromFile"| YamlNodes
    YamlNodes -->|stored in| Settings
    Settings -->|"GetOrCreate<T>"| SettingsModule
    
    SettingsModule -->|inherits| PlayerSettings
    SettingsModule -->|inherits| GameSettings
    SettingsModule -->|inherits| SoundSettings
    SettingsModule -->|inherits| GraphicSettings
    SettingsModule -->|inherits| ServerSettings
    SettingsModule -->|inherits| DebugSettings
    
    YamlNodeAttr -.->|"decorates"| PlayerSettings
    YamlNodeAttr -.->|"decorates"| GameSettings
    YamlNodeAttr -.->|"decorates"| SoundSettings
    YamlNodeAttr -.->|"decorates"| GraphicSettings
    YamlNodeAttr -.->|"decorates"| ServerSettings
    YamlNodeAttr -.->|"decorates"| DebugSettings
    
    DescAttr -.->|"documents fields in"| SettingsModule
    
    PlayerSettings -->|stored in| TypeDict
    GameSettings -->|stored in| TypeDict
    SoundSettings -->|stored in| TypeDict
    GraphicSettings -->|stored in| TypeDict
    ServerSettings -->|stored in| TypeDict
    DebugSettings -->|stored in| TypeDict
    
    TypeDict -->|contained by| Settings
    
    Settings -->|exposed via| Game
    Game -->|accessed by| Widgets
    Game -->|accessed by| Server
    
    Settings -->|"Save()"|SettingsYAML
```

**Diagram: Settings System Architecture and Data Flow**

Sources: [OpenRA.Game/Settings.cs:1-539]()

## Settings Module System

### SettingsModule Base Class

All settings categories inherit from the abstract `SettingsModule` class, which provides the infrastructure for YAML serialization and persistence. Each module maintains a reference to its YAML representation and can commit changes back to the settings file.

| Member | Type | Purpose |
|--------|------|---------|
| `ModInstance` | `string` | Identifies which mod this module instance belongs to (for non-shared modules) [OpenRA.Game/Settings.cs:61-61]() |
| `Yaml` | `MiniYamlBuilder` | In-memory YAML representation of this module's data [OpenRA.Game/Settings.cs:64-64]() |
| `Commit()` | Method | Serializes current field values back to YAML, removing defaults [OpenRA.Game/Settings.cs:66-81]() |
| `Save()` | Method | Commits changes and triggers a full settings file save [OpenRA.Game/Settings.cs:83-87]() |

The `Commit()` method implements an optimization: it only writes fields that differ from their default values, keeping the settings file minimal and readable. [OpenRA.Game/Settings.cs:66-81]()

```mermaid
graph LR
    subgraph "SettingsModule Lifecycle"
        Create["Module Creation<br/>Activator.CreateInstance"]
        Load["Field Loading<br/>FieldLoader.Load"]
        Use["Runtime Usage<br/>field access"]
        Commit["Commit()<br/>serialize to YAML"]
        Save["Save()<br/>write to disk"]
    end
    
    Create -->|"new module"| Load
    Load -->|"FieldLoader.Load(module, yaml)"| Use
    Use -->|"user changes settings"| Commit
    Commit -->|"FieldSaver.FormatValue"| Save
    Save -->|"MiniYaml.WriteToFile"| Use
```

**Diagram: Settings Module Lifecycle**

Sources: [OpenRA.Game/Settings.cs:51-88](), [OpenRA.Game/Settings.cs:417-480]()

### YamlNodeAttribute

Each `SettingsModule` subclass must be decorated with the `YamlNodeAttribute`, which defines the YAML key for the module and whether it is shared across all mods or mod-specific. [OpenRA.Game/Settings.cs:53-58]()

```mermaid
graph TB
    subgraph "Attribute Properties"
        Key["Key: string<br/>YAML node name"]
        Shared["Shared: bool<br/>true = all mods share<br/>false = per-mod instance"]
    end
    
    subgraph "Examples"
        Ex1["[YamlNode('Server', shared: true)]<br/>ServerSettings"]
        Ex2["[YamlNode('Player', shared: true)]<br/>PlayerSettings"]
        Ex3["[YamlNode('Game', shared: true)]<br/>GameSettings"]
    end
    
    Key --> Ex1
    Key --> Ex2
    Key --> Ex3
    Shared --> Ex1
    Shared --> Ex2
    Shared --> Ex3
```

**Diagram: YamlNodeAttribute Structure**

When `shared: false`, the module is stored with a key like `"ModuleName@modid"`, allowing different mods to maintain separate configuration. [OpenRA.Game/Settings.cs:53-58](), [OpenRA.Game/Settings.cs:434-439]()

Sources: [OpenRA.Game/Settings.cs:53-58](), [OpenRA.Game/Settings.cs:434-439]()

## Core Settings Categories

The settings system includes six primary modules, each handling a distinct aspect of configuration:

| Module | YAML Key | Shared | Purpose | File Reference |
|--------|----------|--------|---------|----------------|
| `PlayerSettings` | `Player` | Yes | Player name, color, custom colors, last server | [OpenRA.Game/Settings.cs:307-315]() |
| `GameSettings` | `Game` | Yes | Gameplay controls, viewport behavior, UI preferences | [OpenRA.Game/Settings.cs:317-379]() |
| `SoundSettings` | `Sound` | Yes | Volume levels, audio device, mute settings | [OpenRA.Game/Settings.cs:285-305]() |
| `GraphicSettings` | `Graphics` | Yes | Display mode, resolution, VSync, framerate caps | [OpenRA.Game/Settings.cs:235-283]() |
| `ServerSettings` | `Server` | Yes | Multiplayer server configuration, bans, voting | [OpenRA.Game/Settings.cs:90-184]() |
| `DebugSettings` | `Debug` | Yes | Performance metrics, developer tools, logging | [OpenRA.Game/Settings.cs:186-233]() |

### GameSettings

The `GameSettings` module controls gameplay behavior, input handling, and UI preferences. It includes critical settings for viewport control, mouse behavior, and game filters.

```mermaid
graph TB
    subgraph "GameSettings Fields"
        Viewport["Viewport Settings<br/>ViewportEdgeScroll<br/>ViewportEdgeScrollMargin<br/>ViewportEdgeScrollStep"]
        
        Mouse["Mouse Control<br/>MouseControlStyle<br/>MouseScroll<br/>LockMouseWindow<br/>SelectionDeadzone"]
        
        Zoom["Zoom Settings<br/>ZoomSpeed<br/>ZoomModifier<br/>UIScrollSpeed"]
        
        Display["Display Options<br/>StatusBars<br/>TargetLines<br/>UsePlayerStanceColors"]
        
        Filters["Filters<br/>MPGameFilters<br/>TextNotificationPoolFilters<br/>HideReplayChat"]
        
        Misc["Miscellaneous<br/>Platform<br/>AllowDownloading<br/>AuthProfile<br/>EnableDiscordService"]
    end
    
    subgraph "Related Enums"
        MouseControlStyle["MouseControlStyle<br/>Classic/Modern/OtherRTS"]
        MouseScrollType["MouseScrollType<br/>Disabled/Standard/Inverted/Joystick"]
        StatusBarsType["StatusBarsType<br/>Standard/DamageShow/AlwaysShow"]
        TargetLinesType["TargetLinesType<br/>Disabled/Manual/Automatic"]
    end
    
    Mouse --> MouseControlStyle
    Mouse --> MouseScrollType
    Display --> StatusBarsType
    Display --> TargetLinesType
```

**Diagram: GameSettings Structure**

Key methods:
- `ResolveActionButton(MouseActionType)` - Returns which mouse button performs an action based on control style [OpenRA.Game/Settings.cs:363-373]()
- `ResolveCancelButton(MouseActionType)` - Returns the opposite button for cancellation [OpenRA.Game/Settings.cs:375-378]()

Sources: [OpenRA.Game/Settings.cs:317-379](), [OpenRA.Game/Settings.cs:23-49]()

### GraphicSettings

The `GraphicSettings` module manages display configuration including window mode, resolution, VSync, and rendering preferences.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `Mode` | `WindowMode` | `PseudoFullscreen` | Windowed, Fullscreen, or PseudoFullscreen [OpenRA.Game/Settings.cs:238-238]() |
| `VSync` | `bool` | `true` | Enable vertical synchronization [OpenRA.Game/Settings.cs:244-244]() |
| `FullscreenSize` | `int2` | `(0, 0)` | Resolution when in fullscreen mode [OpenRA.Game/Settings.cs:241-241]() |
| `WindowedSize` | `int2` | `(1024, 768)` | Resolution when in windowed mode [OpenRA.Game/Settings.cs:240-240]() |
| `ViewportDistance` | `WorldViewport` | `Medium` | Default zoom level [OpenRA.Game/Settings.cs:253-253]() |
| `UIScale` | `float` | `1` | UI scaling factor [OpenRA.Game/Settings.cs:273-273]() |
| `CapFramerate` | `bool` | `false` | Enable FPS limiter [OpenRA.Game/Settings.cs:276-276]() |
| `MaxFramerate` | `int` | `60` | Target FPS when capped [OpenRA.Game/Settings.cs:279-279]() |

Sources: [OpenRA.Game/Settings.cs:235-283]()

### ServerSettings

The `ServerSettings` module contains configuration for dedicated servers, including networking, player management, and game rules. [OpenRA.Game/Settings.cs:91-184]()

**Key Setting Groups:**

| Group | Fields | Purpose |
|-------|--------|---------|
| Network | `Name`, `ListenPort`, `AdvertiseOnline` | Server discovery and connectivity [OpenRA.Game/Settings.cs:94-100]() |
| Security | `Password`, `Ban`, `RequireAuthentication` | Access control [OpenRA.Game/Settings.cs:106-121]() |
| Game Rules | `EnableSingleplayer`, `EnableMapGeneration` | Game mechanics [OpenRA.Game/Settings.cs:130-133]() |
| Flood Protection | `FloodLimitInterval`, `FloodLimitMessageCount` | Chat abuse prevention [OpenRA.Game/Settings.cs:163-166]() |
| Voting | `EnableVoteKick`, `VoteKickTimer` | Player voting system [OpenRA.Game/Settings.cs:172-175]() |

Sources: [OpenRA.Game/Settings.cs:90-184]()

### DebugSettings

The `DebugSettings` module provides developer tools and diagnostic capabilities. [OpenRA.Game/Settings.cs:187-233]()

| Field | Purpose |
|-------|---------|
| `PerfText` | Display FPS and frame timing [OpenRA.Game/Settings.cs:190-190]() |
| `PerfGraph` | Show performance profiling graph [OpenRA.Game/Settings.cs:193-193]() |
| `CheckVersion` | Check for updates online [OpenRA.Game/Settings.cs:199-199]() |
| `SendSystemInformation` | Anonymous telemetry collection [OpenRA.Game/Settings.cs:202-202]() |
| `DisplayDeveloperSettings` | Expose hidden developer options [OpenRA.Game/Settings.cs:214-214]() |
| `BotDebug` / `LuaDebug` | Display script debug messages [OpenRA.Game/Settings.cs:217-220]() |

Sources: [OpenRA.Game/Settings.cs:186-233]()

## Settings Loading and Persistence

The `Settings` class manages the complete lifecycle of configuration data, from loading the YAML file to persisting changes back to disk.

```mermaid
graph TB
    subgraph "Initialization"
        Ctor["Settings Constructor<br/>Settings.cs:396-415"]
        LoadYAML["Load settings.yaml<br/>MiniYaml.FromFile"]
        CreateModules["Create default modules<br/>GetOrCreate<T>"]
    end
    
    subgraph "Module Loading"
        GetOrCreate["GetOrCreate<T><br/>Settings.cs:417-480"]
        CheckCache["Check TypeDictionary<br/>existing module?"]
        Instantiate["Activator.CreateInstance<T>"]
        FindNode["Find YAML node<br/>by key"]
        FieldLoad["FieldLoader.Load<br/>populate fields"]
        CmdLineOverride["Apply command-line args"]
        StoreModule["Store in TypeDictionary"]
    end
    
    subgraph "Saving"
        ModuleCommit["SettingsModule.Commit<br/>Settings.cs:66-81"]
        CompareDefaults["Compare to default values<br/>FieldSaver.FormatValue"]
        UpdateYAML["Update MiniYamlBuilder nodes"]
        WriteDisk["WriteToFile<br/>Settings.cs:496"]
    end
    
    Ctor -->|reads| LoadYAML
    LoadYAML -->|creates| CreateModules
    CreateModules -->|calls| GetOrCreate
    
    GetOrCreate --> CheckCache
    CheckCache -->|"not found"| Instantiate
    CheckCache -->|"found"| StoreModule
    Instantiate --> FindNode
    FindNode -->|"parse YAML"| FieldLoad
    FieldLoad --> CmdLineOverride
    CmdLineOverride --> StoreModule
    
    StoreModule -->|"module.Save()"| ModuleCommit
    ModuleCommit --> CompareDefaults
    CompareDefaults -->|"if changed"| UpdateYAML
    UpdateYAML -->|"Settings.Save()"| WriteDisk
```

**Diagram: Settings Load and Save Pipeline**

### Key Implementation Details

**Loading Process:**
1. Constructor reads the settings file from disk using `MiniYaml.FromFile` [OpenRA.Game/Settings.cs:401-406]()
2. Default modules are created immediately via `GetOrCreate<T>(null)` [OpenRA.Game/Settings.cs:408-414]()
3. Mod-specific modules can be loaded later with `GetOrCreate<T>(objectCreator, mod)` [OpenRA.Game/Settings.cs:417-417]()
4. Command-line arguments can override individual fields [OpenRA.Game/Settings.cs:462-468]()

**Persistence Strategy:**
- Only non-default values are written to YAML to keep the file clean [OpenRA.Game/Settings.cs:75-79]()
- Each module maintains its own `MiniYamlBuilder` for in-memory edits [OpenRA.Game/Settings.cs:64-64]()
- `Commit()` serializes module state without writing to disk [OpenRA.Game/Settings.cs:66-81]()
- `Save()` commits all modules and writes the complete settings file [OpenRA.Game/Settings.cs:482-497]()

Sources: [OpenRA.Game/Settings.cs:396-415](), [OpenRA.Game/Settings.cs:417-480](), [OpenRA.Game/Settings.cs:66-81](), [OpenRA.Game/Settings.cs:482-497]()

## Settings Access Patterns

Settings are accessed throughout the codebase via the global `Game.Settings` property.

### Examples from Codebase

**Viewport Scrolling:**
The `ViewportControllerWidget` accesses multiple game settings to control viewport behavior:
- `Game.Settings.Game.ViewportEdgeScroll` - Whether edge scrolling is enabled [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:196-196]()
- `Game.Settings.Game.ViewportEdgeScrollStep` - Scroll speed multiplier [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:188-188]()
- `Game.Settings.Game.MouseScrollDeadzone` - Minimum mouse movement for joystick scroll [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:311-311]()

**Zoom Control:**
Both viewport controllers access zoom settings:
- `Game.Settings.Game.ZoomModifier` - Keyboard modifier for zoom actions [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:315-315]()
- `Game.Settings.Game.ZoomSpeed` - Zoom sensitivity [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:317-317]()

**Mouse Control:**
The `GameSettings.ResolveActionButton()` method dynamically determines mouse button mappings based on control style [OpenRA.Game/Settings.cs:363-373]().

Sources: [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:188-218](), [OpenRA.Game/Settings.cs:363-378]()

## Integration with UI

The settings UI is defined in YAML chrome files and driven by the `SettingsLogic` widget logic class.

### Settings Panel Structure

```mermaid
graph TB
    subgraph "Chrome Definition"
        SettingsPanel["SETTINGS_PANEL<br/>Container/Background"]
        TabContainer["SETTINGS_TAB_CONTAINER<br/>tab buttons"]
        PanelContainer["PANEL_CONTAINER<br/>content area"]
    end
    
    subgraph "Panel Types"
        Gameplay["GAMEPLAY_PANEL<br/>GameSettings fields"]
        Input["INPUT_PANEL<br/>mouse/keyboard config"]
        Display["DISPLAY_PANEL<br/>GraphicSettings fields"]
        Audio["AUDIO_PANEL<br/>SoundSettings fields"]
        Hotkeys["HOTKEYS_PANEL<br/>key bindings"]
        Advanced["ADVANCED_PANEL<br/>DebugSettings fields"]
    end
    
    subgraph "Actions"
        Reset["RESET_BUTTON<br/>restore defaults"]
        Back["BACK_BUTTON<br/>save & close"]
    end
    
    SettingsPanel --> TabContainer
    SettingsPanel --> PanelContainer
    SettingsPanel --> Reset
    SettingsPanel --> Back
    
    TabContainer --> Gameplay
    TabContainer --> Input
    TabContainer --> Display
    TabContainer --> Audio
    TabContainer --> Hotkeys
    TabContainer --> Advanced
```

**Diagram: Settings Panel UI Structure**

The `SettingsLogic` class handles:
- Panel switching via tab buttons [mods/cnc/chrome/settings.yaml:3-10](), [mods/common/chrome/settings.yaml:3-10]()
- Field binding between UI widgets and settings properties via `DisplaySettingsLogic` [OpenRA.Mods.Common/Widgets/Logic/Settings/DisplaySettingsLogic.cs:151-156]()
- immediate application of changes like `Player.SetupRelationshipColors` [OpenRA.Mods.Common/Widgets/Logic/Settings/DisplaySettingsLogic.cs:163-163]()

Sources: [mods/cnc/chrome/settings.yaml:1-53](), [mods/common/chrome/settings.yaml:1-58](), [OpenRA.Mods.Common/Widgets/Logic/Settings/DisplaySettingsLogic.cs:146-186]()

## Name Sanitization

The `Settings` class provides utility methods for sanitizing user-provided names to prevent issues with special characters:

| Method | Purpose | Disallowed Characters |
|--------|---------|----------------------|
| `SanitizedName(string)` | General-purpose sanitization | `#`, `@`, `:`, `\n`, `\t`, `[`, `]`, `{`, `}`, `<`, `>`, `"`, `` ` `` [OpenRA.Game/Settings.cs:499-514]() |
| `SanitizedServerName(string)` | Server name validation | Same as above, fallback to `"PlayerName's Game"` [OpenRA.Game/Settings.cs:516-523]() |
| `SanitizedPlayerName(string)` | Player name validation | Rejects "Open" and "Closed", max 16 chars [OpenRA.Game/Settings.cs:525-537]() |

Sources: [OpenRA.Game/Settings.cs:499-537]()

---

# Page: UI Framework and Widgets

# UI Framework and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/DescAttribute.cs
- OpenRA.Game/Graphics/ChromeProvider.cs
- OpenRA.Game/Support/LaunchArguments.cs
- OpenRA.Game/Widgets/ChromeMetrics.cs
- OpenRA.Game/Widgets/Widget.cs
- OpenRA.Game/Widgets/WidgetLoader.cs
- OpenRA.Mods.Cnc/CncLoadScreen.cs
- OpenRA.Mods.Common/LoadScreens/BlankLoadScreen.cs
- OpenRA.Mods.Common/LoadScreens/LogoStripeLoadScreen.cs
- OpenRA.Mods.Common/LoadScreens/ModContentLoadScreen.cs
- OpenRA.Mods.Common/LoadScreens/SheetLoadScreen.cs
- OpenRA.Mods.Common/Traits/GivesExperience.cs
- OpenRA.Mods.Common/Traits/Player/PlayerExperience.cs
- OpenRA.Mods.Common/Traits/Player/PlayerStatistics.cs
- OpenRA.Mods.Common/Widgets/BackgroundWidget.cs
- OpenRA.Mods.Common/Widgets/ButtonWidget.cs
- OpenRA.Mods.Common/Widgets/CheckboxWidget.cs
- OpenRA.Mods.Common/Widgets/DropDownButtonWidget.cs
- OpenRA.Mods.Common/Widgets/HotkeyEntryWidget.cs
- OpenRA.Mods.Common/Widgets/LabelWidget.cs
- OpenRA.Mods.Common/Widgets/Logic/CommandHistory.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/AddFactionSuffixLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/MenuButtonsChromeLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverShroudSelectorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverStatsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/SupportPowerTooltipLogic.cs
- OpenRA.Mods.Common/Widgets/MouseAttachmentWidget.cs
- OpenRA.Mods.Common/Widgets/ObserverArmyIconsWidget.cs
- OpenRA.Mods.Common/Widgets/ObserverProductionIconsWidget.cs
- OpenRA.Mods.Common/Widgets/ObserverSupportPowerIconsWidget.cs
- OpenRA.Mods.Common/Widgets/ProductionPaletteWidget.cs
- OpenRA.Mods.Common/Widgets/ProductionTabsWidget.cs
- OpenRA.Mods.Common/Widgets/ScrollPanelWidget.cs
- OpenRA.Mods.Common/Widgets/SupportPowerTimerWidget.cs
- OpenRA.Mods.Common/Widgets/SupportPowersWidget.cs
- OpenRA.Mods.Common/Widgets/TextFieldWidget.cs
- OpenRA.Mods.Common/Widgets/TooltipContainerWidget.cs
- OpenRA.Mods.Common/Widgets/WidgetUtils.cs
- mods/cnc/chrome.yaml
- mods/cnc/chrome/ingame.yaml
- mods/cnc/metrics.yaml
- mods/cnc/uibits/chrome.png
- mods/common/metrics.yaml
- mods/d2k/chrome.yaml
- mods/d2k/chrome/ingame-observer.yaml
- mods/d2k/chrome/ingame-player.yaml
- mods/d2k/fluent/chrome.ftl
- mods/d2k/metrics.yaml
- mods/d2k/uibits/chrome.png
- mods/d2k/uibits/dialog.png
- mods/d2k/uibits/loadscreen.png
- mods/ra/chrome.yaml
- mods/ra/chrome/ingame-observer.yaml
- mods/ra/chrome/ingame-player.yaml
- mods/ra/fluent/chrome.ftl
- mods/ra/metrics.yaml
- mods/ra/uibits/dialog.png
- mods/ts/chrome.yaml
- mods/ts/chrome/ingame-observer.yaml
- mods/ts/chrome/ingame-player.yaml
- mods/ts/fluent/chrome.ftl
- mods/ts/metrics.yaml
- mods/ts/uibits/dialog.png
- mods/ts/uibits/loadscreen.png

</details>



This document provides a technical overview of OpenRA's UI framework and widget system. It covers the architecture, widget types, Chrome UI definitions, and how the interface is structured. For information about specific UI screens like lobby and menus, see page 5.3.

## Overview

OpenRA uses a widget-based UI framework where all interface elements are represented as `Widget` objects organized in a hierarchy. The UI is defined through YAML files called "Chrome" definitions, which specify the widget tree, properties, and visual layout. Behavior is implemented through C# "Logic" classes that attach to widgets.

### Key Components

The UI framework consists of:

- **Widget Classes** - C# classes inheriting from `Widget` that define UI element types. [OpenRA.Game/Widgets/Widget.cs:212-258]()
- **Chrome Definitions** - YAML files defining widget hierarchies and properties. [mods/cnc/chrome/ingame.yaml:1-46]()
- **Logic Classes** - C# classes inheriting from `ChromeLogic` implementing widget behavior. [OpenRA.Game/Widgets/Widget.cs:189-196]()
- **Chrome Provider** - Manages loading and providing UI textures and regions defined in YAML. [mods/cnc/chrome.yaml:1-13]()

```mermaid
graph TB
    subgraph "UI Framework Architecture"
        ChromeYAML["Chrome YAML Files<br/>(mods/*/chrome/*.yaml)"]
        WidgetLoader["WidgetLoader<br/>(Parses YAML)"]
        Widget["Widget Base Class<br/>(OpenRA.Widgets.Widget)"]
        LogicClass["ChromeLogic Classes<br/>(Behavior)"]
        
        ChromeYAML -->|"parsed by"| WidgetLoader
        WidgetLoader -->|"instantiates"| Widget
        Widget -->|"attached to"| LogicClass
        
        Widget --> Container["ContainerWidget"]
        Widget --> Button["ButtonWidget"]
        Widget --> Label["LabelWidget"]
        Widget --> Production["ProductionPaletteWidget"]
        
        Container -->|"contains"| ChildWidgets["Child Widgets"]
    end
```

Sources:
- [OpenRA.Game/Widgets/Widget.cs:22-196]()
- [mods/cnc/chrome/ingame.yaml:1-46]()
- [OpenRA.Mods.Common/Widgets/ProductionPaletteWidget.cs:41-103]()

## Widget System Architecture

All UI elements in OpenRA inherit from the `Widget` base class, which provides core functionality for positioning, input handling, and rendering.

### Widget Base Class

The `Widget` class defines:
- **Position and bounds**: Managed via `WidgetBounds` and `IntegerExpression` for X, Y, Width, and Height. [OpenRA.Game/Widgets/Widget.cs:198-223]()
- **Hierarchy**: Parent-child relationships through `Parent` and `Children` list. [OpenRA.Game/Widgets/Widget.cs:216-232]()
- **Visibility**: Controlled by `Visible` and `IsVisible` delegate. [OpenRA.Game/Widgets/Widget.cs:226-235]()
- **Logic**: A list of `ChromeLogic` objects attached to the widget. [OpenRA.Game/Widgets/Widget.cs:224-225]()

### Global UI State (`Ui` Static Class)

The `Ui` class acts as the central manager for the widget system:
- **Root**: The top-level `ContainerWidget` that holds all UI. [OpenRA.Game/Widgets/Widget.cs:28]()
- **Focus**: Tracks `MouseFocusWidget`, `KeyboardFocusWidget`, and `MouseOverWidget`. [OpenRA.Game/Widgets/Widget.cs:34-36]()
- **Window Management**: Maintains a `WindowList` stack for opening and closing modal windows. [OpenRA.Game/Widgets/Widget.cs:32-88]()
- **Input Routing**: Dispatches `MouseInput`, `KeyInput`, and `TextInput` to focused widgets. [OpenRA.Game/Widgets/Widget.cs:112-160]()

Sources:
- [OpenRA.Game/Widgets/Widget.cs:24-187]()
- [OpenRA.Game/Widgets/Widget.cs:212-258]()

## Chrome UI Definitions

Chrome definitions (e.g., `chrome.yaml`) define the visual skin of the UI, mapping logical names to texture regions and panel settings.

### YAML Structure and Inheritance

Chrome definitions use a hierarchical system where widgets can inherit visual properties:
- **Regions**: Define specific rectangles within a texture. [mods/cnc/chrome.yaml:7-12]()
- **PanelRegion**: Defines a 9-slice grid for resizable elements. [mods/cnc/chrome.yaml:19-21]()
- **Inheritance**: Uses `Inherits` to share properties between UI elements (e.g., `button-nod` inheriting from `button`). [mods/cnc/chrome.yaml:23-24]()

### In-game UI Structure

The in-game interface is structured as a tree of containers, often split between global, world, and player-specific elements.

```mermaid
graph TD
    UiRoot["Ui.Root<br/>(ContainerWidget)"]
    UiRoot --> INGAME_ROOT["Container@INGAME_ROOT"]
    
    INGAME_ROOT --> GLOBAL_KEYHANDLER["LogicKeyListener@GLOBAL_KEYHANDLER"]
    INGAME_ROOT --> WORLD_ROOT["Container@WORLD_ROOT"]
    INGAME_ROOT --> MENU_ROOT["Container@MENU_ROOT"]
    
    WORLD_ROOT --> INTERACTION_CONTROLLER["WorldInteractionController"]
    WORLD_ROOT --> PLAYER_ROOT["Container@PLAYER_ROOT"]
    
    PLAYER_ROOT --> SIDEBAR["Container@SIDEBAR"]
    PLAYER_ROOT --> COMMAND_BAR["Container@COMMAND_BAR"]
```

Sources:
- [mods/cnc/chrome/ingame.yaml:1-46]()
- [mods/cnc/chrome.yaml:1-309]()
- [mods/ra/chrome/ingame-player.yaml:1-57]()

## Widget Logic System

`ChromeLogic` classes implement the behavioral layer. They are decoupled from the visual representation and interact with widgets by searching for IDs.

### Logic Attachment and Discovery

When a widget is loaded, the `WidgetLoader` instantiates the classes listed in the `Logic:` YAML property. [OpenRA.Game/Widgets/Widget.cs:224-225]()
Logic classes typically use `widget.Get<T>("ID")` to find and manipulate child elements. [OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverStatsLogic.cs:117-124]()

### Example: ObserverStatsLogic

The `ObserverStatsLogic` manages the statistics panels for observers:
- **Panel Switching**: Manages visibility between Basic, Economy, and Production panels. [OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverStatsLogic.cs:25-36]()
- **Dynamic Content**: Populates `ScrollPanelWidget` with player templates. [OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverStatsLogic.cs:140-145]()
- **Input**: Listens for hotkeys to toggle specific statistics. [OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverStatsLogic.cs:104-109]()

Sources:
- [OpenRA.Mods.Common/Widgets/Logic/Ingame/ObserverStatsLogic.cs:36-190]()
- [OpenRA.Game/Widgets/Widget.cs:189-196]()

## Specialized Widgets

OpenRA includes complex widgets for RTS-specific interactions.

### ProductionPaletteWidget

This widget handles the sidebar production icons:
- **Icon Rendering**: Draws unit/building icons with overlays for progress (clocks) and status. [OpenRA.Mods.Common/Widgets/ProductionPaletteWidget.cs:27-39]()
- **Queue Interaction**: Communicates with `ProductionQueue` traits to start/cancel builds. [OpenRA.Mods.Common/Widgets/ProductionPaletteWidget.cs:108-119]()
- **Scrolling**: Supports multi-row production tabs with scroll buttons. [OpenRA.Mods.Common/Widgets/ProductionPaletteWidget.cs:194-216]()

### Viewport and Control

- **ViewportController**: A specialized widget (often covering the whole screen) that translates mouse/keyboard input into map scrolling and unit selection. [mods/cnc/chrome/ingame.yaml:82-98]()
- **WorldInteractionController**: Manages orders and selection boxes within the game world. [mods/cnc/chrome/ingame.yaml:40-42]()

Sources:
- [OpenRA.Mods.Common/Widgets/ProductionPaletteWidget.cs:41-192]()
- [mods/cnc/chrome/ingame.yaml:82-98]()

## Loading Screens

Loading screens are specialized UI components that run during engine initialization and map loading.

- **SheetLoadScreen**: A base class for screens that render using a sprite sheet. [OpenRA.Mods.Cnc/CncLoadScreen.cs:20]()
- **CncLoadScreen**: Implements the classic "EVA" loading sequence with progress blocks and faction logos. [OpenRA.Mods.Cnc/CncLoadScreen.cs:48-117]()
- **Rendering**: Directly uses `Renderer.RgbaSpriteRenderer` for drawing, as the full widget system may not be fully initialized during early boot. [OpenRA.Mods.Cnc/CncLoadScreen.cs:90-94]()

Sources:
- [OpenRA.Mods.Cnc/CncLoadScreen.cs:20-118]()

## Input and Focus Flow

Input handling follows a strict priority:
1. **Modal Windows**: If a window is open via `Ui.OpenWindow`, it intercepts input. [OpenRA.Game/Widgets/Widget.cs:46-83]()
2. **Focused Widget**: If a widget has called `TakeMouseFocus()` or `TakeKeyboardFocus()`, it receives input first. [OpenRA.Game/Widgets/Widget.cs:120-121]()
3. **Hierarchy Bubble**: Input bubbles from the root down through children until handled. [OpenRA.Game/Widgets/Widget.cs:123-124]()

Sources:
- [OpenRA.Game/Widgets/Widget.cs:112-160]()

---

# Page: Lobby and Menus

# Lobby and Menus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Game.cs
- OpenRA.Game/GameInformation.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapGenerationArgs.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/GameSave.cs
- OpenRA.Game/Network/GameServer.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/TextNotification.cs
- OpenRA.Game/TextNotificationsManager.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ServerTraits/MasterServerPinger.cs
- OpenRA.Mods.Common/ServerTraits/SkirmishLogic.cs
- OpenRA.Mods.Common/WebServices.cs
- OpenRA.Mods.Common/Widgets/Logic/ConnectionLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/DisconnectWatcherLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/GameSaveBrowserLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/IngameChatLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/IngameTransientNotificationsLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/MapPreviewLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/MainMenuLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/MapChooserLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/MapGeneratorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/MultiplayerLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/ReplayBrowserLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/ReplayUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/ServerCreationLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/ServerListLogic.cs
- OpenRA.Mods.Common/Widgets/TextNotificationsDisplayWidget.cs
- mods/cnc/chrome/connection.yaml
- mods/cnc/chrome/ingame-chat.yaml
- mods/cnc/chrome/ingame-infochat.yaml
- mods/cnc/chrome/lobby-mappreview.yaml
- mods/cnc/chrome/lobby-servers.yaml
- mods/cnc/chrome/lobby.yaml
- mods/cnc/chrome/mainmenu.yaml
- mods/cnc/chrome/mapchooser.yaml
- mods/cnc/chrome/multiplayer-browser.yaml
- mods/cnc/chrome/multiplayer-browserpanels.yaml
- mods/cnc/chrome/multiplayer-createserver.yaml
- mods/cnc/chrome/multiplayer-directconnect.yaml
- mods/common/chrome/ingame-chat.yaml
- mods/common/chrome/ingame-infochat.yaml
- mods/common/chrome/ingame-transients.yaml
- mods/common/chrome/ingame.yaml
- mods/common/chrome/lobby-mappreview.yaml
- mods/common/chrome/lobby-servers.yaml
- mods/common/chrome/lobby.yaml
- mods/common/chrome/mainmenu.yaml
- mods/common/chrome/map-chooser.yaml
- mods/common/chrome/multiplayer-browser.yaml
- mods/common/chrome/multiplayer-browserpanels.yaml
- mods/common/chrome/multiplayer-createserver.yaml
- mods/common/chrome/multiplayer-directconnect.yaml
- mods/d2k/chrome/mainmenu.yaml
- mods/d2k/chrome/multiplayer-browserpanels.yaml
- mods/ts/chrome/ingame-transients.yaml

</details>



This document describes the lobby and menu systems in OpenRA, which serve as the pre-game interface for player configuration, game setup, and multiplayer orchestration.

## Overview

The lobby and menu systems provide the transition between the initial game launch and the simulation. They are built on the widget system, where UI layouts defined in YAML (e.g., `lobby.yaml`) are bound to C# logic classes (e.g., `LobbyLogic.cs`).

**OpenRA Menu & Lobby System Diagram**

```mermaid
graph TD
    MainMenu["MainMenuLogic"] --> Settings["SettingsLogic"]
    MainMenu --> Multiplayer["MultiplayerLogic"]
    MainMenu --> SinglePlayer["MapChooserLogic"]
    
    Multiplayer --> ServerBrowser["ServerListLogic"]
    ServerBrowser --> Lobby["LobbyLogic"]
    Multiplayer --> CreateServer["ServerCreationLogic"]
    CreateServer --> MapSelection["MapChooserLogic"]
    MapSelection --> Lobby
    
    SinglePlayer --> Skirmish["LobbyLogic (skirmishMode: true)"]
    
    Lobby --> GameStart["Game.StartGame()"]
```

Sources: [OpenRA.Mods.Common/Widgets/Logic/MainMenuLogic.cs:1-50](), [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs:164-180](), [OpenRA.Mods.Common/Widgets/Logic/MapChooserLogic.cs:1-100]()

## Lobby System

The Lobby is the stateful synchronization point for all players before a match begins. It manages the `Session` data which includes map selection, slot assignments, and global game options.

### Lobby Logic and Data Flow

The `LobbyLogic` class handles the UI events and translates them into `Order` objects sent via the `OrderManager`. These orders are processed by the server-side `LobbyCommands` trait to update the global `Session` state, which is then synchronized back to all clients.

**Lobby Synchronization Flow**

```mermaid
sequenceDiagram
    participant C as LobbyLogic (Client)
    participant OM as OrderManager
    participant S as LobbyCommands (Server)
    participant SI as Session (LobbyInfo)

    C->>OM: IssueOrder(Order.Command("slot_bot..."))
    OM->>S: InterpretCommand("slot_bot")
    S->>SI: Update Slot/Client Data
    SI-->>S: SyncLobbyInfo()
    S->>OM: Broadcast updated Session
    OM->>C: Game.LobbyInfoChanged Event
    C->>C: UpdatePlayerList() / UpdateCurrentMap()
```

Sources: [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs:181-192](), [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:160-187](), [OpenRA.Game/Network/OrderManager.cs:1-50](), [OpenRA.Game/Network/Session.cs:1-100]()

### Key Components

*   **OrderManager**: Manages the network connection and the current `LobbyInfo` (Session). [OpenRA.Game/Game.cs:50-51](), [OpenRA.Game/World.cs:48-49]()
*   **LobbyLogic**: The `ChromeLogic` responsible for populating the `SERVER_LOBBY` widget. It listens for `Game.LobbyInfoChanged` to refresh the UI. [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs:25-130]()
*   **LobbyCommands**: A `ServerTrait` that validates and executes commands like `startgame`, `slot`, `map`, and `team`. [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:29-187]()
*   **MapPreview**: A lightweight representation of a map used in the lobby to show the minimap, player count, and custom rules without loading the full map. [OpenRA.Game/Map/MapPreview.cs:68-100]()

### Chat System

The lobby chat system handles both player-to-player communication and system notifications. Messages are sent as `Chat` or `Message` orders.

*   **TextNotificationsManager**: Static registry for chat lines and system notifications. [OpenRA.Game/TextNotificationsManager.cs:1-50]()
*   **UnitOrders.ProcessOrder**: Intercepts `Chat` and `FluentMessage` orders to route them to the UI. [OpenRA.Game/Network/UnitOrders.cs:48-112]()

Sources: [OpenRA.Game/Network/UnitOrders.cs:112-170](), [OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs:94-100]()

## Server and Connection Management

OpenRA supports several connection types, abstracted via the `IConnection` interface.

| Connection Type | Purpose |
| :--- | :--- |
| `NetworkConnection` | Standard TCP connection to a remote server. [OpenRA.Game/Game.cs:68-70]() |
| `EchoConnection` | Local loopback for single-player/skirmish. [OpenRA.Game/Game.cs:113-114]() |
| `ReplayConnection` | Reads orders from a file for playback. [OpenRA.Game/Game.cs:108-109]() |

### Server Lifecycle
The `OpenRA.Server.Server` class manages the lifecycle of a game host. It handles player handshakes, map synchronization, and game start orchestration.

**Server State Machine**
*   **WaitingPlayers**: Initial state where the lobby is active. [OpenRA.Server.Server.cs:35]()
*   **GameStarted**: Simulation is running; lobby commands are restricted. [OpenRA.Server.Server.cs:36]()
*   **ShuttingDown**: Server is closing. [OpenRA.Server.Server.cs:37]()

Sources: [OpenRA.Game/Server/Server.cs:33-46](), [OpenRA.Game/Game.cs:66-81]()

## Map Management and Cache

The `MapCache` is responsible for discovering maps in the mod's map folders and providing `MapPreview` objects to the UI.

*   **Map Discovery**: Scans folders defined in the mod manifest. [OpenRA.Game/Map/MapCache.cs:94-125]()
*   **UID Computation**: Maps are identified by a SHA1 hash of their contents to ensure all players have the exact same version. [OpenRA.Game/Map/Map.cs:219](), [OpenRA.Game/Map/MapCache.cs:153-154]()
*   **MapStatus**: Tracks if a map is `Available`, `Unavailable`, or needs downloading from the map server. [OpenRA.Game/Map/MapPreview.cs:31]()

Sources: [OpenRA.Game/Map/MapCache.cs:27-83](), [OpenRA.Game/Map/MapPreview.cs:68-120]()

## Settings and Configuration

Settings are persisted in `settings.yaml` and managed via the `Settings` class. They are divided into functional modules.

### Multiplayer Filtering
The `MPGameFilters` flags allow the `ServerListLogic` to filter the global master server list.

| Flag | Logic |
| :--- | :--- |
| `Waiting` | Server is in `WaitingPlayers` state. |
| `Started` | Server is in `GameStarted` state. |
| `Protected` | Server has a password set. |
| `Incompatible` | Mod version or engine version mismatch. |

Sources: [OpenRA.Game/Settings.cs:25-33](), [OpenRA.Mods.Common/Widgets/Logic/ServerListLogic.cs:1-50]()

## Data Flow: From Lobby to World

When the "Start Game" command is issued and processed:
1.  The Server sends a `StartGame` order to all clients. [OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs:225-240]()
2.  `UnitOrders.ProcessOrder` receives the order and calls `Game.StartGame`. [OpenRA.Game/Network/UnitOrders.cs:171-200]()
3.  `Game.StartGame` disposes of the lobby's `WorldRenderer` (which might be showing a shellmap). [OpenRA.Game/Game.cs:199-201]()
4.  A new `World` is instantiated using the `Map` and `Session` data. [OpenRA.Game/Game.cs:204-215]()

Sources: [OpenRA.Game/Game.cs:187-220](), [OpenRA.Game/World.cs:178-210]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/documentation.yml
- .github/workflows/itch.yml
- .github/workflows/packaging.yml
- .gitignore
- AUTHORS
- CONTRIBUTING.md
- Makefile
- OpenRA.Game/OpenRA.Game.csproj
- OpenRA.Launcher/OpenRA.Launcher.csproj
- OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj
- OpenRA.Mods.Common/OpenRA.Mods.Common.csproj
- OpenRA.Mods.Common/UpdateRules/UpdatePath.cs
- OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj
- OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj
- OpenRA.Server/OpenRA.Server.csproj
- OpenRA.Test/OpenRA.Test.csproj
- OpenRA.Utility/OpenRA.Utility.csproj
- OpenRA.WindowsLauncher/OpenRA.WindowsLauncher.csproj
- README.md
- configure-system-libraries.sh
- fetch-geoip.sh
- launch-dedicated.cmd
- launch-dedicated.sh
- launch-game.cmd
- launch-game.sh
- make.ps1
- packaging/format-docs.py
- packaging/functions.sh
- packaging/linux/AppRun.in
- packaging/linux/buildpackage.sh
- packaging/linux/gtk-dialog.py
- packaging/linux/openra-server.appimage.in
- packaging/linux/openra-utility.appimage.in
- packaging/linux/openra.appimage.in
- packaging/linux/openra.in
- packaging/macos/Info.plist.in
- packaging/macos/apphost.c
- packaging/macos/buildpackage.sh
- packaging/macos/launcher.m
- packaging/package-all.sh
- packaging/source/buildpackage.sh
- packaging/windows/OpenRA.nsi
- packaging/windows/buildpackage.sh
- utility.cmd
- utility.sh

</details>



This guide provides information for developers working on the OpenRA engine and official mods. It covers the development environment setup, project organization, build system, and common development workflows.

**Scope**: This page provides an overview of development practices for OpenRA contributors. For detailed information about:
- Project structure and assembly dependencies, see [Project Structure and Dependencies](#6.1)
- Build system internals and packaging, see [Build System and Packaging](#6.2)  
- Testing, validation, and contribution workflows, see [Development Workflow](#6.3)

For information about creating custom mods, see the OpenRA Mod SDK documentation (external).

---

## Prerequisites

OpenRA is built using the .NET SDK and requires platform-specific tools for native dependencies and packaging.

### Required Software

| Tool | Purpose | Version |
|------|---------|---------|
| .NET SDK | Compiling C# code | .NET 8.0+ |
| Git | Source control | Any recent version |
| Make / PowerShell | Build orchestration | make 3.8+ / PS 3.0+ |

### Platform-Specific Requirements

**Linux/macOS**:
- Standard POSIX shell utilities (`tar`, `sed`, `awk`) [packaging/linux/buildpackage.sh:6-7]()
- For AppImage packaging: `curl` or `wget` [packaging/linux/buildpackage.sh:7-7]()
- For macOS packaging: `clang`, Xcode Command Line Tools [packaging/macos/buildpackage.sh:19-24]()

**Windows**:
- PowerShell 3.0+ [make.ps1:219-224]()
- For packaging: NSIS [packaging/windows/OpenRA.nsi:17-20](), Python 3, Wine64 [.github/workflows/packaging.yml:113-113]()

**Development Tools** (optional):
- `luac` for Lua script validation [Makefile:117-117]()
- `zenity` or `kdialog` for Linux crash dialogs [packaging/linux/gtk-dialog.py:1-10]()

**Sources**: [Makefile:1-33](), [make.ps1:219-224](), [packaging/linux/buildpackage.sh:6-10](), [packaging/windows/OpenRA.nsi:1-26](), [packaging/macos/buildpackage.sh:19-24]()

---

## Quick Start

### Building from Source

```bash
# Clone the repository
git clone https://github.com/OpenRA/OpenRA.git
cd OpenRA

# Build the game and development tools
make

# Run Red Alert mod
./launch-game.sh Game.Mod=ra

# Or build on Windows
.\make.ps1
.\launch-game.cmd
```

The build system automatically:
- Compiles all engine and mod assemblies [Makefile:88-88]()
- Downloads the IP2Location GeoIP database [Makefile:92-92](), [make.ps1:25-31]()
- Configures platform-specific native library dependencies (on `unix-generic`) [Makefile:89-91]()

**Sources**: [Makefile:86-92](), [make.ps1:6-32](), [launch-game.sh:1-58](), [launch-game.cmd:1-42]()

### Common Development Commands

| Task | Command (Linux/macOS) | Command (Windows) |
|------|-----------------------|-------------------|
| Build (Debug) | `make CONFIGURATION=Debug` | `.\make.ps1 check` |
| Validate YAML | `make test` | `.\make.ps1 test` |
| Code Style | `make check` | `.\make.ps1 check` |
| Unit Tests | `make tests` | `.\make.ps1 tests` |
| Clean Build | `make clean` | `.\make.ps1 clean` |

**Sources**: [Makefile:95-141](), [make.ps1:34-144]()

---

## Project Structure Overview

OpenRA is organized as a multi-project solution with clear separation between engine, shared mod framework, and mod-specific implementations.

### Assembly Architecture

```mermaid
graph TB
    subgraph "Core Engine Projects"
        OpenRA_Game["OpenRA.Game<br/>Core engine, actors, traits"]
        OpenRA_Platforms_Default["OpenRA.Platforms.Default<br/>SDL2/OpenAL/FreeType"]
    end
    
    subgraph "Shared Mod Framework"
        OpenRA_Mods_Common["OpenRA.Mods.Common<br/>Shared traits, activities"]
    end
    
    subgraph "Mod-Specific Implementations"
        OpenRA_Mods_Cnc["OpenRA.Mods.Cnc<br/>C&C-specific traits"]
        OpenRA_Mods_D2k["OpenRA.Mods.D2k<br/>Dune 2000-specific traits"]
    end
    
    subgraph "Entry Points"
        OpenRA_Launcher["OpenRA.Launcher<br/>Generic game launcher"]
        OpenRA_WindowsLauncher["OpenRA.WindowsLauncher<br/>Windows mod launcher"]
        OpenRA_Server["OpenRA.Server<br/>Dedicated server"]
        OpenRA_Utility["OpenRA.Utility<br/>Development tool"]
    end
    
    subgraph "Testing"
        OpenRA_Test["OpenRA.Test<br/>Unit tests"]
    end
    
    OpenRA_Game --> OpenRA_Platforms_Default
    OpenRA_Mods_Common --> OpenRA_Game
    
    OpenRA_Mods_Cnc --> OpenRA_Mods_Common
    OpenRA_Mods_D2k --> OpenRA_Mods_Common
    
    OpenRA_Launcher --> OpenRA_Game
    OpenRA_WindowsLauncher --> OpenRA_Game
    OpenRA_Server --> OpenRA_Game
    OpenRA_Utility --> OpenRA_Game
    
    OpenRA_Test --> OpenRA_Game
    OpenRA_Test --> OpenRA_Mods_Common
```

**Sources**: [OpenRA.Game/OpenRA.Game.csproj:1-15](), [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-16](), [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:7-13](), [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:7-13]()

### Project Responsibilities

| Project | Purpose | Key Dependencies |
|---------|---------|------------------|
| `OpenRA.Game` | Core engine: Actor system, Orders, World, Networking | Eluant (Lua), Linguini (i18n), SharpZipLib [OpenRA.Game/OpenRA.Game.csproj:5-14]() |
| `OpenRA.Mods.Common` | Shared game logic: Movement, Combat, Production | FuzzyLogicLibrary, DiscordRichPresence, MP3Sharp [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:2-14]() |
| `OpenRA.Mods.Cnc` | Tiberian Dawn specific traits | OpenRA.Game, OpenRA.Mods.Common [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:7-12]() |
| `OpenRA.Mods.D2k` | Dune 2000 specific traits | OpenRA.Game, OpenRA.Mods.Common [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:7-12]() |
| `OpenRA.Utility` | CLI tool: YAML validation, map import | OpenRA.Game [OpenRA.Utility/OpenRA.Utility.csproj:1-14]() |
| `OpenRA.Test` | Unit test suite | OpenRA.Game, OpenRA.Mods.Common [OpenRA.Test/OpenRA.Test.csproj:1-16]() |

**Sources**: [OpenRA.Game/OpenRA.Game.csproj:5-14](), [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:2-14](), [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:7-13](), [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:7-13]()

---

## Build System

OpenRA uses a Makefile-based build system (Linux/macOS) with PowerShell equivalent for Windows. Both orchestrate the .NET SDK for compilation.

### Build Workflow

```mermaid
graph LR
    subgraph "Source Inputs"
        CS["C# Projects<br/>*.csproj"]
        YAML["YAML Data<br/>mods/*/mod.yaml"]
    end
    
    subgraph "Build Orchestration"
        Make["Makefile / make.ps1"]
        DotNet["dotnet build"]
        Configure["configure-system-libraries.sh"]
        FetchGeo["fetch-geoip.sh"]
    end
    
    subgraph "Build Outputs"
        Bin["bin/<br/>Compiled assemblies"]
        Assets["mods/<br/>Game data"]
        Tools["OpenRA.Utility.exe"]
    end
    
    CS --> Make
    YAML --> Make
    
    Make --> DotNet
    Make --> Configure
    Make --> FetchGeo
    
    DotNet --> Bin
    YAML --> Assets
    Bin --> Tools
```

**Sources**: [Makefile:86-141](), [make.ps1:6-144](), [configure-system-libraries.sh:1-58](), [fetch-geoip.sh:1-25]()

### Configuration Options

**Platform Targeting**:
- `TARGETPLATFORM`: Target specific platform for native dependencies (e.g., `linux-x64`, `osx-arm64`, `win-x64`) [Makefile:62-82]().
- `unix-generic`: Use system libraries instead of bundled ones [Makefile:89-91]().

**Build Configuration**:
- `CONFIGURATION`: `Debug` or `Release` (default) [Makefile:54-54]().

**Sources**: [Makefile:54-82](), [make.ps1:13-14]()

---

## Development Tools

### OpenRA.Utility

The utility tool provides commands for YAML validation and other development tasks.

```bash
# Validate YAML syntax for all mods
make test

# Check for explicit interface violations
./utility.sh all --check-explicit-interfaces
```

**Sources**: [Makefile:109-112](), [Makefile:119-135](), [make.ps1:95-115]()

### Update Rules System

OpenRA includes an automated system for upgrading YAML files when breaking changes are introduced via `UpdateRule` classes [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:18-18]().

The `UpdatePath` class defines chains of rules between releases:
```csharp
// Example from UpdatePath.cs
new("release-20231010", "release-20250303",
[
    new RemoveValidRelationsFromCapturable(),
    new ExtractResourceStorageFromHarvester(),
    // ...
])
```

**Sources**: [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:32-82]()

---

## Multi-Platform Packaging

OpenRA supports packaging for multiple platforms via scripts in the `packaging/` directory.

### Packaging Pipeline

- **Linux**: Generates AppImages using `appimagetool` [packaging/linux/buildpackage.sh:56-120]().
- **Windows**: Generates NSIS installers using `OpenRA.nsi` [packaging/windows/OpenRA.nsi:21-65]().
- **macOS**: Generates Disk Images (`.dmg`) [packaging/macos/buildpackage.sh:1-10]().
- **Source**: Generates source tarballs [packaging/source/buildpackage.sh:1-10]().

**Sources**: [packaging/package-all.sh:1-39](), [packaging/linux/buildpackage.sh:1-128](), [.github/workflows/packaging.yml:1-154]()

---

## Development Sections

For detailed information about specific development topics:

- **[Project Structure and Dependencies](#6.1)**: Detailed breakdown of assemblies and package dependencies.
- **[Build System and Packaging](#6.2)**: In-depth coverage of the Makefile and multi-platform packaging.
- **[Development Workflow](#6.3)**: Testing infrastructure, YAML validation, and update rules.

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/ExternalMods.cs
- OpenRA.Game/InstalledMods.cs
- OpenRA.Game/OpenRA.Game.csproj
- OpenRA.Game/Platform.cs
- OpenRA.Game/UtilityCommands/ClearInvalidModRegistrationsCommand.cs
- OpenRA.Game/UtilityCommands/RegisterModCommand.cs
- OpenRA.Game/UtilityCommands/UnregisterModCommand.cs
- OpenRA.Launcher/App.config
- OpenRA.Launcher/OpenRA.Launcher.csproj
- OpenRA.Launcher/Program.cs
- OpenRA.Launcher/Properties/launchSettings.json
- OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj
- OpenRA.Mods.Common/OpenRA.Mods.Common.csproj
- OpenRA.Mods.Common/UpdateRules/Rules/20250330/RemoveAlwaysVisible.cs
- OpenRA.Mods.Common/UpdateRules/UpdatePath.cs
- OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj
- OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj
- OpenRA.Server/OpenRA.Server.csproj
- OpenRA.Server/Program.cs
- OpenRA.Test/OpenRA.Test.csproj
- OpenRA.Utility/OpenRA.Utility.csproj
- OpenRA.Utility/Program.cs
- OpenRA.WindowsLauncher/App.config
- OpenRA.WindowsLauncher/OpenRA.WindowsLauncher.csproj
- OpenRA.WindowsLauncher/Program.cs
- OpenRA.sln
- mods/cnc/fluent/lua.ftl
- mods/cnc/maps/nod06c/nod06c.lua
- mods/cnc/maps/the-tiberium-strain/map.bin
- mods/cnc/maps/the-tiberium-strain/map.png
- mods/cnc/maps/the-tiberium-strain/map.yaml
- mods/cnc/maps/the-tiberium-strain/rules.yaml
- mods/cnc/maps/the-tiberium-strain/the-tiberium-strain.lua
- mods/cnc/missions.yaml
- mods/d2k/missions.yaml

</details>



This page documents the .NET project organization in OpenRA, explaining how the codebase is structured across multiple C# projects, their assembly dependencies, and how these components reference each other. For information about building the project, see page 6.2.

## .NET Project Organization

OpenRA consists of 10+ .NET SDK-style projects organized into three layers: engine core, mod implementations, and executable applications. Each project is defined by a `.csproj` file that specifies project references and NuGet package dependencies.

### Project Dependency Graph

```mermaid
graph TD
    subgraph "Core Layer"
        Game["OpenRA.Game<br/>(Engine Core)"]
    end

    subgraph "Mod Layer"
        Common["OpenRA.Mods.Common<br/>(Shared Framework)"]
        Cnc["OpenRA.Mods.Cnc<br/>(C&C Tiberian Dawn/Sun)"]
        D2k["OpenRA.Mods.D2k<br/>(Dune 2000)"]
    end

    subgraph "Platform Layer"
        Platform["OpenRA.Platforms.Default<br/>(SDL2/OpenAL/FreeType)"]
    end

    subgraph "Application Layer"
        Utility["OpenRA.Utility<br/>(CLI Tooling)"]
        Launcher["OpenRA.Launcher<br/>(Generic Entry Point)"]
        WindowsLauncher["OpenRA.WindowsLauncher<br/>(Windows WinExe)"]
        Server["OpenRA.Server<br/>(Dedicated Server)"]
        Test["OpenRA.Test<br/>(NUnit Suite)"]
    end
    
    Common -->|"ProjectReference Private=False"| Game
    Cnc -->|"ProjectReference Private=False"| Game
    Cnc -->|"ProjectReference Private=False"| Common
    D2k -->|"ProjectReference Private=False"| Game
    D2k -->|"ProjectReference Private=False"| Common
    Platform -->|"ProjectReference"| Game
    Test -->|"ProjectReference"| Game
    Test -->|"ProjectReference Private=True"| Common
    Utility -->|"ProjectReference"| Game
    Launcher -->|"ProjectReference"| Game
    WindowsLauncher -->|"ProjectReference"| Game
    Server -->|"ProjectReference"| Game
```

Sources: [OpenRA.Game/OpenRA.Game.csproj:1-14](), [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-15](), [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:1-14](), [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:1-14](), [OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj:1-13](), [OpenRA.Test/OpenRA.Test.csproj:1-16](), [OpenRA.Utility/OpenRA.Utility.csproj:1-14](), [OpenRA.Launcher/OpenRA.Launcher.csproj:1-14](), [OpenRA.WindowsLauncher/OpenRA.WindowsLauncher.csproj:1-24](), [OpenRA.Server/OpenRA.Server.csproj:1-14]()

### Project Descriptions

| Project | Type | Purpose | Key Characteristics |
|---------|------|---------|---------------------|
| `OpenRA.Game` | Class Library | Core engine containing `Game`, `World`, `Actor`, `ModData`, and configuration systems | RootNamespace=OpenRA [OpenRA.Game/OpenRA.Game.csproj:3-3]() |
| `OpenRA.Mods.Common` | Class Library | Shared trait implementations, UI widgets, and update rules used across all mods | References OpenRA.Game with Private=False [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:3-5]() |
| `OpenRA.Mods.Cnc` | Class Library | Tiberian Dawn and Tiberian Sun-specific traits and logic | Conditionally publishable via `CopyCncDll` [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:3-3]() |
| `OpenRA.Mods.D2k` | Class Library | Dune 2000-specific mechanics | Conditionally publishable via `CopyD2kDll` [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:3-3]() |
| `OpenRA.Platforms.Default` | Class Library | SDL2-based graphics, OpenAL audio, and FreeType font rendering | Implements engine platform abstractions [OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj:4-6]() |
| `OpenRA.Test` | Test Project | NUnit-based test suite | IsPublishable=false [OpenRA.Test/OpenRA.Test.csproj:3-3]() |
| `OpenRA.Utility` | Console App | CLI tools for YAML validation and asset extraction | OutputType=Exe [OpenRA.Utility/OpenRA.Utility.csproj:3-3]() |
| `OpenRA.Server` | Console App | Headless dedicated server for multiplayer hosting | Minimal dependency on engine core [OpenRA.Server/Program.cs:25-44]() |

Sources: [OpenRA.sln:6-25](), [OpenRA.Game/OpenRA.Game.csproj:1-14](), [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:1-15](), [OpenRA.Utility/OpenRA.Utility.csproj:1-14]()

### Private=False Reference Pattern

Mod assemblies use `<Private>False</Private>` in their project references to `OpenRA.Game` and `OpenRA.Mods.Common`. This prevents these assemblies from being copied to the mod project's output directory during build. Instead, mod DLLs are dynamically loaded at runtime by the engine's `ObjectCreator` system, ensuring that all mods share a single instance of the engine types.

Sources: [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:4-4](), [OpenRA.Mods.Cnc/OpenRA.Mods.Cnc.csproj:8-8](), [OpenRA.Mods.D2k/OpenRA.Mods.D2k.csproj:8-8]()

## NuGet Package Dependencies

OpenRA uses external NuGet packages for core functionality across three main categories: engine utilities, media handling, and platform bindings.

### OpenRA.Game Dependencies

The core engine project has minimal dependencies focused on configuration, scripting, and file handling:

| Package | Version | Purpose |
|---------|---------|---------|
| `Microsoft.Extensions.DependencyModel` | 9.0.0 | Runtime assembly discovery [OpenRA.Game/OpenRA.Game.csproj:6-6]() |
| `System.Runtime.Loader` | 4.3.0 | Dynamic assembly loading [OpenRA.Game/OpenRA.Game.csproj:7-7]() |
| `Linguini.Bundle` | 0.8.1 | Fluent localization system [OpenRA.Game/OpenRA.Game.csproj:8-8]() |
| `OpenRA-Eluant` | 1.0.22 | Lua scripting interface [OpenRA.Game/OpenRA.Game.csproj:9-9]() |
| `Mono.NAT` | 3.0.4 | UPnP/NAT-PMP port forwarding [OpenRA.Game/OpenRA.Game.csproj:10-10]() |
| `SharpZipLib` | 1.4.2 | ZIP archive handling [OpenRA.Game/OpenRA.Game.csproj:11-11]() |
| `System.Threading.Channels` | 9.0.0 | Asynchronous producer-consumer queues [OpenRA.Game/OpenRA.Game.csproj:12-12]() |

### OpenRA.Mods.Common Dependencies

The shared mod framework includes media processing and integration libraries:

| Package | Version | Purpose |
|---------|---------|---------|
| `OpenRA-FuzzyLogicLibrary` | 1.0.1 | Fuzzy logic for AI [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:7-7]() |
| `DiscordRichPresence` | 1.2.1.24 | Discord integration [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:8-8]() |
| `MP3Sharp` | 1.0.5 | MP3 audio decoding [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:9-9]() |
| `NVorbis` | 0.10.5 | Ogg Vorbis audio decoding [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:10-10]() |
| `TagLibSharp` | 2.3.0 | Audio metadata reading [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:11-11]() |
| `rix0rrr.BeaconLib` | 1.0.2 | LAN game discovery [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:12-12]() |
| `Pfim` | 0.11.3 | DDS/TGA texture decoding [OpenRA.Mods.Common/OpenRA.Mods.Common.csproj:13-13]() |

### OpenRA.Platforms.Default Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `OpenRA-Freetype6` | 1.0.11 | Font rendering [OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj:4-4]() |
| `OpenRA-OpenAL-CS` | 1.0.22 | Audio output [OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj:5-5]() |
| `OpenRA-SDL2-CS` | 1.0.43 | Graphics and input [OpenRA.Platforms.Default/OpenRA.Platforms.Default.csproj:6-6]() |

## Entry Points and Initialization

OpenRA provides multiple entry points depending on the execution mode (Game, Utility, or Server).

### Program Entry Points

```mermaid
graph TD
    subgraph "OpenRA.Utility.exe"
        UtilityMain["Program.Main"] --> UtilityRun["Program.Run"]
        UtilityRun --> ModDataInit["ModData Initialization"]
        ModDataInit --> CommandExec["IUtilityCommand Execution"]
    end

    subgraph "OpenRA.Server.exe"
        ServerMain["Program.Main"] --> ServerRun["Program.Run"]
        ServerRun --> DedicatedServer["Server Loop"]
    end

    UtilityRun -->|"uses"| Platform["Platform.cs (Paths)"]
    ServerRun -->|"uses"| Platform
```

Sources: [OpenRA.Utility/Program.cs:34-51](), [OpenRA.Server/Program.cs:25-44](), [OpenRA.Game/Platform.cs:24-63]()

### Platform and Support Directories

The `Platform` class handles cross-platform path resolution for user settings and game data. It identifies the operating system (`Windows`, `OSX`, `Linux`) and initializes support paths accordingly [OpenRA.Game/Platform.cs:40-63]().

- **SupportDir**: Directory for user-specific files like `settings.yaml`, maps, and replays [OpenRA.Game/Platform.cs:136-150]().
- **EngineDir**: The root directory of the engine installation, which can be overridden via environment variables or CLI arguments [OpenRA.Game/Platform.cs:225-234]().

Sources: [OpenRA.Game/Platform.cs:152-210](), [OpenRA.Utility/Program.cs:55-57](), [OpenRA.Server/Program.cs:50-56]()

## Update Rules System

The `OpenRA.Mods.Common` project contains an update system to migrate YAML configuration between engine versions. This is managed by the `UpdatePath` class [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:18-18]().

### Update Path Structure

The system defines migration paths from specific release tags to the current development version ("bleed") [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:32-83]().

| Source Tag | Target Tag | Example Rule |
|------------|------------|--------------|
| `release-20230225` | `release-20231010` | `RenameEngineerRepair` [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:37-37]() |
| `release-20231010` | `release-20250303` | `ExtractResourceStorageFromHarvester` [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:54-54]() |
| `release-20250330` | (bleed) | `RemoveAlwaysVisible` [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:77-77]() |

Rules are executed via reflection. The `UpdatePath.FromSource` method uses `ObjectCreator.FindType` to identify and instantiate `UpdateRule` subclasses [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:85-93]().

Sources: [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:18-124]()

## Utility Command Discovery

The `OpenRA.Utility` application dynamically discovers commands at runtime. It scans for types implementing the `IUtilityCommand` interface using the engine's `ObjectCreator` [OpenRA.Utility/Program.cs:94-99]().

1. **Mod Loading**: The utility requires a mod ID as the first argument (e.g., `ra`, `cnc`) [OpenRA.Utility/Program.cs:75-83]().
2. **ModData**: It initializes `ModData` for the specified mod, which sets up the assembly loading context [OpenRA.Utility/Program.cs:90-91]().
3. **Command Mapping**: Commands are mapped by their `Name` property and validated before execution [OpenRA.Utility/Program.cs:109-119]().

Sources: [OpenRA.Utility/Program.cs:53-145]()

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/documentation.yml
- .github/workflows/itch.yml
- .github/workflows/packaging.yml
- .gitignore
- AUTHORS
- CONTRIBUTING.md
- Makefile
- README.md
- configure-system-libraries.sh
- fetch-geoip.sh
- launch-dedicated.cmd
- launch-dedicated.sh
- launch-game.cmd
- launch-game.sh
- make.ps1
- packaging/format-docs.py
- packaging/functions.sh
- packaging/linux/AppRun.in
- packaging/linux/buildpackage.sh
- packaging/linux/gtk-dialog.py
- packaging/linux/openra-server.appimage.in
- packaging/linux/openra-utility.appimage.in
- packaging/linux/openra.appimage.in
- packaging/linux/openra.in
- packaging/macos/Info.plist.in
- packaging/macos/apphost.c
- packaging/macos/buildpackage.sh
- packaging/macos/launcher.m
- packaging/package-all.sh
- packaging/source/buildpackage.sh
- packaging/windows/OpenRA.nsi
- packaging/windows/buildpackage.sh
- utility.cmd
- utility.sh

</details>



This document explains OpenRA's build system, including compilation, packaging, and deployment across multiple platforms. The build system supports Linux, Windows, and macOS using both .NET and platform-specific tools.

## Overview

OpenRA uses a modern .NET-based build system with support for cross-platform development. The project follows a traditional .NET solution structure while providing platform-specific build scripts to accommodate different development environments.

### Build Data Flow

The following diagram illustrates the flow from source code to final platform-specific packages.

```mermaid
flowchart TD
    Source["Source Code (.cs, .yaml, .frag/.vert)"]
    BuildCommand["Build Command
    Makefile / make.ps1"]
    
    Source --> BuildCommand
    BuildCommand --> DotnetBuild["dotnet build
    Compile .NET Code"]
    
    DotnetBuild --> Assemblies["Compiled .NET Assemblies
    bin/OpenRA.Game.dll, etc."]
    
    Assemblies --> TestCommand["Testing & Validation
    utility.sh --check-yaml"]
    
    Assemblies --> PackageCommand["Packaging Scripts
    packaging/package-all.sh"]
    
    PackageCommand --> WindowsPackage["Windows Packages
    OpenRA.nsi -> .exe Installer"]
    
    PackageCommand --> LinuxPackage["Linux Packages
    buildpackage.sh -> .AppImage"]
    
    PackageCommand --> MacOSPackage["macOS Package
    buildpackage.sh -> .dmg"]
```

Sources: [Makefile:86-92](), [make.ps1:6-32](), [packaging/package-all.sh:18-28](), [packaging/windows/OpenRA.nsi:21-23]()

## Cross-Platform Build Commands

### Linux/macOS (Makefile)

The `Makefile` provides a Unix-friendly interface for building and packaging OpenRA. It automatically detects the `TARGETPLATFORM` (e.g., `linux-x64`, `osx-arm64`) using `uname` and `dotnet --info` [Makefile:55-82]().

| Command | Description |
|---------|-------------|
| `make` | Compiles the game in `Release` mode and fetches GeoIP data [Makefile:86-93]() |
| `make clean` | Removes `./bin` and `obj` directories [Makefile:95-98]() |
| `make check` | Compiles in `Debug` and checks for interface violations [Makefile:99-113]() |
| `make test` | Runs `OpenRA.Utility.exe --check-yaml` on all official mods [Makefile:119-136]() |
| `make tests` | Runs unit tests via `OpenRA.Test.csproj` [Makefile:137-141]() |
| `make install` | Installs assemblies and data to `gameinstalldir` [Makefile:151-154]() |
| `make version` | Sets engine and mod version strings via `packaging/functions.sh` [Makefile:143-150]() |

Sources: [Makefile:46-165]()

### Windows (PowerShell)

For Windows users, the `make.ps1` script provides equivalent functionality using PowerShell functions.

| Function | Command | Description |
|----------|---------|-------------|
| `All-Command` | `.\make.ps1 all` | Builds for `win-x64` and downloads GeoIP DB [make.ps1:6-32]() |
| `Clean-Command` | `.\make.ps1 clean` | Deletes build artifacts [make.ps1:34-45]() |
| `Version-Command` | `.\make.ps1 version` | Updates `VERSION` and `mod.yaml` files [make.ps1:47-93]() |
| `Check-Command` | `.\make.ps1 check` | Debug build with `-warnaserror` and interface checks [make.ps1:124-144]() |
| `Test-Command` | `.\make.ps1 test` | Invokes `OpenRA.Utility.exe` YAML linting [make.ps1:95-115]() |

Sources: [make.ps1:6-144]()

## Packaging System

The packaging system is orchestrated by `packaging/package-all.sh`, which triggers platform-specific scripts in subdirectories [packaging/package-all.sh:19-36]().

### Common Packaging Functions
OpenRA utilizes a shared library of shell functions in `packaging/functions.sh` to maintain consistency across platforms. Key functions include:
- `install_assemblies`: Publishes .NET binaries [Makefile:152]().
- `install_data`: Copies mod content (cnc, d2k, ra) [Makefile:153]().
- `set_engine_version`: Writes the git tag or hash to the `VERSION` file [Makefile:148]().

### Windows Packaging
The Windows build process uses **NSIS (Nullsoft Scriptable Install System)** to create installers.
1. **Launcher Creation**: `makelauncher` generates mod-specific executables (e.g., `RedAlert.exe`) and patches them with icons using `rcedit-x64.exe` [packaging/windows/buildpackage.sh:43-65]().
2. **Registry Integration**: The `OpenRA.nsi` script handles URL protocol registration for `openra-ra-`, `openra-cnc-`, and `openra-d2k-` to support "Join Server" links [packaging/windows/OpenRA.nsi:79-109]().
3. **Installation**: Files are deployed to `$PROGRAMFILES64\OpenRA` by default [packaging/windows/OpenRA.nsi:35-39]().

Sources: [packaging/windows/buildpackage.sh:43-96](), [packaging/windows/OpenRA.nsi:28-117]()

### Linux Packaging
Linux releases are distributed as **AppImages**, which bundle the engine, mods, and native dependencies.
- **build_appimage**: This function in `packaging/linux/buildpackage.sh` constructs an `AppDir` containing the assemblies, metadata, and icons [packaging/linux/buildpackage.sh:56-120]().
- **Integration**: It generates `.desktop` files and MIME metadata for system integration [packaging/linux/buildpackage.sh:77-86]().
- **Updates**: If built on GitHub Actions, it embeds update information and generates `.zsync` files for delta updates [packaging/linux/buildpackage.sh:111-117]().

Sources: [packaging/linux/buildpackage.sh:56-125]()

## Release and CI Process

OpenRA uses GitHub Actions to automate the lifecycle from commit to release.

### Code-to-Package Entity Mapping

The following diagram maps CI/CD job names to the specific scripts and code entities they execute.

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        CI[".github/workflows/ci.yml"]
        PKG[".github/workflows/packaging.yml"]
        DOCS[".github/workflows/documentation.yml"]
    end

    subgraph "Scripts & Commands"
        M_Check["make check"]
        M_Test["make test"]
        B_Win["packaging/windows/buildpackage.sh"]
        B_Lin["packaging/linux/buildpackage.sh"]
        U_Docs["utility.sh --docs"]
    end

    subgraph "Outputs"
        Linter["Code Style & Interface Checks"]
        YAML_V["YAML Validation"]
        Win_Exe["OpenRA-Release-x64.exe"]
        Lin_App["OpenRA-Mod-x86_64.AppImage"]
        Web_Docs["docs.openra.net"]
    end

    CI --> M_Check
    CI --> M_Test
    M_Check --> Linter
    M_Test --> YAML_V

    PKG --> B_Win
    PKG --> B_Lin
    B_Win --> Win_Exe
    B_Lin --> Lin_App

    DOCS --> U_Docs
    U_Docs --> Web_Docs
```

Sources: [.github/workflows/ci.yml:12-64](), [.github/workflows/packaging.yml:37-120](), [.github/workflows/documentation.yml:132-138]()

### Documentation Deployment
The `documentation.yml` workflow automatically updates the online API references and the project wiki. It uses `OpenRA.Utility.exe` to generate:
- **Trait Documentation**: via `--docs` [$.github/workflows/documentation.yml:134]().
- **Lua API**: via `--lua-docs` [$.github/workflows/documentation.yml:137]().
- **Settings**: via `--settings-docs` [$.github/workflows/documentation.yml:78]().

### Versioning
Versions are derived from git tags. The `version` target in the `Makefile` or `make.ps1` script ensures that both the engine's `VERSION` file and every `mod.yaml` manifest have synchronized version strings [Makefile:143-150](), [make.ps1:47-93]().

Sources: [Makefile:143-150](), [make.ps1:47-93](), [.github/workflows/documentation.yml:132-138]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/documentation.yml
- .github/workflows/itch.yml
- .github/workflows/packaging.yml
- CONTRIBUTING.md
- OpenRA.Game/Graphics/Sheet.cs
- OpenRA.Game/Graphics/SheetBuilder.cs
- OpenRA.Game/Graphics/Sprite.cs
- OpenRA.Game/Graphics/SpriteFont.cs
- OpenRA.Game/Graphics/SpriteRenderer.cs
- OpenRA.Game/Graphics/TerrainSpriteLayer.cs
- OpenRA.Game/Graphics/Util.cs
- OpenRA.Game/Graphics/Vertex.cs
- OpenRA.Game/Traits/LintAttributes.cs
- OpenRA.Mods.Cnc/Projectiles/DropPodImpact.cs
- OpenRA.Mods.Cnc/Traits/SupportPowers/DropPodsPower.cs
- OpenRA.Mods.Common/FileFormats/Blast.cs
- OpenRA.Mods.Common/Lint/CheckActorReferences.cs
- OpenRA.Mods.Common/Lint/CheckActors.cs
- OpenRA.Mods.Common/Lint/CheckAngle.cs
- OpenRA.Mods.Common/Lint/CheckConditions.cs
- OpenRA.Mods.Common/Lint/CheckCursors.cs
- OpenRA.Mods.Common/Lint/CheckDefaultVisibility.cs
- OpenRA.Mods.Common/Lint/CheckHitShapes.cs
- OpenRA.Mods.Common/Lint/CheckInteractable.cs
- OpenRA.Mods.Common/Lint/CheckLocomotorReferences.cs
- OpenRA.Mods.Common/Lint/CheckMapCordon.cs
- OpenRA.Mods.Common/Lint/CheckNotifications.cs
- OpenRA.Mods.Common/Lint/CheckPalettes.cs
- OpenRA.Mods.Common/Lint/CheckPlayers.cs
- OpenRA.Mods.Common/Lint/CheckRangeLimit.cs
- OpenRA.Mods.Common/Lint/CheckRevealFootprint.cs
- OpenRA.Mods.Common/Lint/CheckSequences.cs
- OpenRA.Mods.Common/Lint/CheckSyncAnnotations.cs
- OpenRA.Mods.Common/Lint/CheckTooltips.cs
- OpenRA.Mods.Common/Lint/CheckTraitPrerequisites.cs
- OpenRA.Mods.Common/Lint/CheckVoiceReferences.cs
- OpenRA.Mods.Common/Lint/LintBuildablePrerequisites.cs
- OpenRA.Mods.Common/Traits/LintAttributes.cs
- OpenRA.Mods.Common/Traits/World/MissionData.cs
- OpenRA.Mods.Common/Traits/World/TerrainLighting.cs
- OpenRA.Mods.Common/UpdateRules/UpdateRule.cs
- OpenRA.Mods.Common/UpdateRules/UpdateUtils.cs
- OpenRA.Mods.Common/UtilityCommands/CheckConditionalTraitInterfaceOverrides.cs
- OpenRA.Mods.Common/UtilityCommands/CheckExplicitInterfacesCommand.cs
- OpenRA.Mods.Common/UtilityCommands/CheckYaml.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractChromeStrings.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractYamlStrings.cs
- OpenRA.Mods.Common/UtilityCommands/LintInterfaces.cs
- OpenRA.Mods.Common/UtilityCommands/UpdateMapCommand.cs
- OpenRA.Mods.Common/UtilityCommands/UpdateModCommand.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/GameInfoBriefingLogic.cs
- OpenRA.Platforms.Default/FreeTypeFont.cs
- README.md
- glsl/combined.frag
- glsl/combined.vert
- glsl/model.frag
- glsl/model.vert
- packaging/format-docs.py
- packaging/macos/apphost.c

</details>



This page documents the development tools, testing infrastructure, YAML validation, update rules system, and contribution workflows for OpenRA. It provides technical details on how the engine maintains mod consistency and code quality across platforms.

## Overview

OpenRA uses a data-driven architecture where much of the game logic is defined in YAML. Consequently, the development workflow places heavy emphasis on automated validation of both C# code and YAML configuration.

- **Build System**: Cross-platform orchestration using `Makefile` and `make.ps1`.
- **Validation Suite**: Extensive "Lint" passes that check for broken references in YAML.
- **Update System**: A structured way to migrate mod data when engine APIs change.
- **Shader Development**: Custom GLSL pipeline for sprite and model rendering.

## Build and Environment

### IDE Configuration (VS Code)
The repository includes a `.vscode/` directory providing standardized settings for development.
- **Tasks**: Defined in `.vscode/tasks.json` to wrap `make` and `make.ps1` commands.
- **Debugger**: Configured in `.vscode/launch.json` for debugging the engine, utility, and server.
- **Extensions**: Recommended extensions for C#, YAML, and Lua are listed in `.vscode/extensions.json`.

### Build Targets
The build system provides consistent targets across Linux/macOS (`Makefile`) and Windows (`make.ps1`).

| Target | Purpose | Implementation |
| :--- | :--- | :--- |
| `all` | Compiles the engine and mods | `dotnet build` |
| `check` | Runs static analysis and style checks | `OpenRA.Utility --check-explicit-interfaces` |
| `test` | Validates all mod YAML and sequences | `OpenRA.Utility --check-yaml` |
| `tests` | Executes NUnit tests | `dotnet test OpenRA.Test` |
| `check-scripts` | Validates Lua script syntax | `luac -p` on map scripts |

**Sources**: [Makefile:1-201](), [make.ps1:1-278](), [.github/workflows/ci.yml:30-40]()

---

## Testing and Validation Infrastructure

### YAML Linting (`CheckYaml`)
The `CheckYaml` utility command is the primary tool for ensuring mod integrity. It instantiates the engine's `ModData` and runs various `ILintPass` implementations.

```mermaid
graph TD
    subgraph "Utility Entry"
        CY["CheckYaml.Run"]
    end

    subgraph "Validation Passes"
        IP["ILintPass (Generic)"]
        IRP["ILintRulesPass (Actors/Weapons)"]
        ISP["ILintSequencesPass (Sprites)"]
        IMP["ILintMapPass (Maps)"]
    end

    subgraph "Logic Entities"
        MC["CheckActors"]
        CS["CheckSequences"]
        CP["CheckPlayers"]
        CW["CheckWeaponReferences"]
    end

    CY --> IP
    CY --> IRP
    CY --> ISP
    CY --> IMP

    IRP --> MC
    ISP --> CS
    IMP --> CP
```
**Sources**: [OpenRA.Mods.Common/UtilityCommands/CheckYaml.cs:21-63](), [OpenRA.Mods.Common/Lint/CheckSequences.cs:22-35](), [OpenRA.Mods.Common/Lint/CheckPlayers.cs:22-35]()

### Key Validation Logic
- **Missing Types**: `ObjectCreator.MissingTypeAction` is hooked to catch YAML referencing non-existent C# classes [OpenRA.Mods.Common/UtilityCommands/CheckYaml.cs:74-74]().
- **Sequence Validation**: `CheckSequences` verifies that every `SequenceReference` in YAML points to a valid frame defined in the sprite sequences [OpenRA.Mods.Common/Lint/CheckSequences.cs:67-107]().
- **Map Integrity**: `CheckPlayers` ensures maps have at least one playable player and a world owner [OpenRA.Mods.Common/Lint/CheckPlayers.cs:48-85]().

---

## Update Rules System

When the engine changes (e.g., a trait is renamed or a property is moved), "Update Rules" automate the migration of mod YAML files.

### Update Flow
1. **Rule Definition**: Developers create a class inheriting from `UpdateRule` [OpenRA.Mods.Common/UpdateRules/UpdateRule.cs:15-20]().
2. **Path Registration**: The rule is added to an `UpdatePath` associated with a specific engine version [OpenRA.Mods.Common/UpdateRules/UpdatePath.cs:15-30]().
3. **Execution**: The `UpdateModCommand` or `UpdateMapCommand` utility uses `UpdateUtils` to load, transform, and save the YAML [OpenRA.Mods.Common/UpdateRules/UpdateUtils.cs:97-173]().

```mermaid
graph LR
    subgraph "Update Infrastructure"
        UT["UpdateUtils.UpdateMap"]
        UR["UpdateRule"]
        MYB["MiniYamlNodeBuilder"]
    end

    UT -->|"Calls"| UR
    UR -->|"Manipulates"| MYB
    MYB -->|"Writes to"| IWP["IReadWritePackage (map.yaml)"]
```
**Sources**: [OpenRA.Mods.Common/UpdateRules/UpdateUtils.cs:23-49](), [OpenRA.Mods.Common/UpdateRules/UpdateUtils.cs:97-114]()

---

## Graphics and Shader Development

OpenRA uses a custom GLSL-based rendering pipeline. Shaders are located in the `glsl/` directory and are loaded by the `IShader` interface.

### Shader Pipeline
- **Vertex Format**: `Vertex.cs` defines the structure passed to the GPU, including position, texture coordinates, and a bit-packed `uAttribC` for channel/palette selection [OpenRA.Game/Graphics/Vertex.cs:17-45]().
- **Sprite Rendering**: `SpriteRenderer` batches quads and sets up texture samplers. It supports up to 8 simultaneous sheets [OpenRA.Game/Graphics/SpriteRenderer.cs:19-35]().
- **Palettes**: Since classic assets are indexed-color, the shaders (`combined.frag`) perform palette lookups using a palette texture [OpenRA.Game/Graphics/SpriteRenderer.cs:213-216]().

### Sprite Creation Utility
`Util.FastCreateQuad` is a high-performance method for generating the vertex data for a sprite, handling rotation, scaling, and channel mapping [OpenRA.Game/Graphics/Util.cs:34-72]().

**Sources**: [OpenRA.Game/Graphics/SpriteRenderer.cs:42-61](), [OpenRA.Game/Graphics/Util.cs:74-105](), [glsl/combined.vert:1-50]()

---

## Contribution and CI Workflows

### GitHub Actions
The project uses GitHub Actions for automated quality assurance and packaging.
- **Continuous Integration**: Runs `make check` and `make test` on every push to ensure no regressions in code or mod data [ .github/workflows/ci.yml:17-40]().
- **Documentation**: Automatically updates the online trait and Lua API documentation when changes are merged to the `bleed` branch [ .github/workflows/documentation.yml:124-150]().
- **Packaging**: Generates installers for Windows (signed via SignPath), Linux AppImages, and macOS DMGs for every release/playtest tag [ .github/workflows/packaging.yml:1-154]().

### Formatting Documentation
The `packaging/format-docs.py` script post-processes raw utility output into Markdown for the website [packaging/format-docs.py:1-50]().

**Sources**: [README.md:25-31](), [CONTRIBUTING.md:1-50](), [ .github/workflows/ci.yml:1-70]()

---

## Summary of Tools

| Tool | File/Command | Purpose |
| :--- | :--- | :--- |
| **Utility** | `OpenRA.Utility.exe` | Multi-tool for YAML checking, documentation generation, and asset extraction. |
| **Lint** | `OpenRA.Mods.Common.Lint` | Namespace containing all semantic validation logic. |
| **Update** | `UpdateUtils.cs` | Helper methods for programmatic YAML modification. |
| **Renderer** | `SpriteRenderer.cs` | Core engine class for batching and flushing sprite draw calls. |

**Sources**: [OpenRA.Mods.Common/UtilityCommands/CheckYaml.cs:21-30](), [OpenRA.Game/Graphics/SpriteRenderer.cs:19-40]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/CPos.cs
- OpenRA.Game/CVec.cs
- OpenRA.Game/Exts.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/Graphics/SpriteCache.cs
- OpenRA.Game/MPos.cs
- OpenRA.Game/Manifest.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapGrid.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Connection.cs
- OpenRA.Game/Network/Order.cs
- OpenRA.Game/Network/OrderIO.cs
- OpenRA.Game/Network/OrderManager.cs
- OpenRA.Game/Network/ReplayConnection.cs
- OpenRA.Game/Network/ReplayRecorder.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Primitives/Int32Matrix4x4.cs
- OpenRA.Game/Primitives/float2.cs
- OpenRA.Game/Primitives/int2.cs
- OpenRA.Game/Server/Connection.cs
- OpenRA.Game/Server/ProtocolVersion.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Game/Traits/Target.cs
- OpenRA.Game/Traits/TraitsInterfaces.cs
- OpenRA.Game/WAngle.cs
- OpenRA.Game/WDist.cs
- OpenRA.Game/WPos.cs
- OpenRA.Game/WRot.cs
- OpenRA.Game/WVec.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Cnc/Graphics/ClassicSpriteSequence.cs
- OpenRA.Mods.Cnc/Graphics/ClassicTilesetSpecificSpriteSequence.cs
- OpenRA.Mods.Cnc/Traits/ClassicFacingBodyOrientation.cs
- OpenRA.Mods.Cnc/Util.cs
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/Activities/FindAndDeliverResources.cs
- OpenRA.Mods.Common/Activities/HarvestResource.cs
- OpenRA.Mods.Common/Activities/Move/Move.cs
- OpenRA.Mods.Common/Activities/Move/MoveAdjacentTo.cs
- OpenRA.Mods.Common/Activities/Move/MoveOnto.cs
- OpenRA.Mods.Common/Activities/Move/MoveWithinRange.cs
- OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs
- OpenRA.Mods.Common/Graphics/TilesetSpecificSpriteSequence.cs
- OpenRA.Mods.Common/Pathfinder/CellInfo.cs
- OpenRA.Mods.Common/Pathfinder/HierarchicalPathFinder.cs
- OpenRA.Mods.Common/Pathfinder/PathSearch.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ServerTraits/PlayerPinger.cs
- OpenRA.Mods.Common/Traits/Air/Aircraft.cs
- OpenRA.Mods.Common/Traits/BodyOrientation.cs
- OpenRA.Mods.Common/Traits/Harvester.cs
- OpenRA.Mods.Common/Traits/Mobile.cs
- OpenRA.Mods.Common/Traits/QuantizeFacingsFromSequence.cs
- OpenRA.Mods.Common/Traits/Turreted.cs
- OpenRA.Mods.Common/Traits/World/Locomotor.cs
- OpenRA.Mods.Common/Traits/World/PathFinder.cs
- OpenRA.Mods.Common/Traits/World/WeatherOverlay.cs
- OpenRA.Mods.Common/TraitsInterfaces.cs
- OpenRA.Mods.Common/Util.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/PerfDebugLogic.cs
- OpenRA.Mods.D2k/Graphics/D2kSpriteSequence.cs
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
- mods/all/mod.yaml
- mods/cnc/mod.yaml
- mods/cnc/rules/aircraft.yaml
- mods/cnc/rules/civilian-desert.yaml
- mods/cnc/rules/civilian.yaml
- mods/cnc/rules/defaults.yaml
- mods/cnc/rules/infantry.yaml
- mods/cnc/rules/ships.yaml
- mods/cnc/rules/structures.yaml
- mods/cnc/rules/tech.yaml
- mods/cnc/rules/vehicles.yaml
- mods/d2k/mod.yaml
- mods/d2k/rules/aircraft.yaml
- mods/d2k/rules/defaults.yaml
- mods/d2k/rules/infantry.yaml
- mods/d2k/rules/structures.yaml
- mods/d2k/rules/vehicles.yaml
- mods/ra/mod.yaml
- mods/ra/rules/aircraft.yaml
- mods/ra/rules/civilian.yaml
- mods/ra/rules/defaults.yaml
- mods/ra/rules/husks.yaml
- mods/ra/rules/infantry.yaml
- mods/ra/rules/ships.yaml
- mods/ra/rules/structures.yaml
- mods/ra/rules/vehicles.yaml
- mods/ts/mod.yaml
- mods/ts/rules/defaults.yaml

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the OpenRA engine and its associated mods. It serves as a technical reference for onboarding engineers to understand how natural language game concepts map to specific code entities and implementation patterns.

## Engine & Simulation Terms

### Actor
The fundamental entity in the OpenRA world. Everything from a tank to a tree or a building is an `Actor`. Actors are "empty shells" composed of **Traits** that define their behavior and **Activities** that define their current actions.
*   **Code Pointer:** `OpenRA.Game/Actor.cs` (Class `Actor`), `OpenRA.Game/ActorReference.cs`.

### Trait
A modular component attached to an `Actor` that provides specific functionality (e.g., `Health`, `Mobile`, `RenderSprites`). Traits are defined in YAML and instantiated at runtime.
*   **Code Pointer:** `OpenRA.Game/Traits/ITrait.cs`, `OpenRA.Mods.Common/Traits/`.
*   **Interfaces:** Traits often implement interfaces like `ITick` [OpenRA.Game/Traits/TraitsInterfaces.cs:109-109](), `IRender` [OpenRA.Game/Traits/TraitsInterfaces.cs:112-116](), or `INotifyCreated` [OpenRA.Game/Traits/TraitsInterfaces.cs:154-154]().

### Activity
A task or behavior being performed by an Actor (e.g., moving to a cell, attacking a target). Activities can be queued into a linked list, where the completion of one triggers the next.
*   **Code Pointer:** `OpenRA.Game/Activities/Activity.cs`.
*   **Usage:** `Actor.QueueActivity(new Move(target))` [OpenRA.Mods.Common/Activities/Move/Move.cs]().

### World
The container for the entire simulation state, including the map, all actors, and the spatial partitioner used for physics and rendering.
*   **Code Pointer:** `OpenRA.Game/World.cs`.
*   **Types:** `WorldType.Regular`, `WorldType.Shellmap` (the animated background in menus), `WorldType.Editor` [OpenRA.Game/Game.cs:187-187]().

### Locomotor
A specific trait that defines how an actor moves across different terrain types. It handles pathfinding costs and movement speeds.
*   **Code Pointer:** `OpenRA.Mods.Common/Traits/World/Locomotor.cs`.
*   **YAML Definition:** Found under the `Mobile` trait, e.g., `Locomotor: wheeled` [mods/ra/rules/vehicles.yaml:250-250]().

---

## Mod & Configuration Terms

### Mod
A self-contained game (e.g., Red Alert, Tiberian Dawn, Dune 2000) built on the OpenRA engine. Each mod has its own assets, rules, and logic.
*   **Code Pointer:** `OpenRA.Game/Manifest.cs` (Mod Manifest), `OpenRA.Game/ModData.cs`.

### Rules (YAML)
The data-driven definitions of game objects. Rules define which traits are attached to which actors and their default properties.
*   **Key Files:** `rules/defaults.yaml` [mods/ra/rules/defaults.yaml:1-1](), `rules/vehicles.yaml` [mods/ra/rules/vehicles.yaml:1-1](), `rules/structures.yaml` [mods/ra/rules/structures.yaml:1-1]().

### Inheritance (YAML)
OpenRA YAML supports a pseudo-inheritance system using the `Inherits` key, allowing actor definitions to share common trait sets (e.g., `^Vehicle`).
*   **Example:** `V2RL` inherits from `^Vehicle` [mods/ra/rules/vehicles.yaml:1-2]().

### MiniYaml
OpenRA's custom, simplified YAML-like format used for configuration. It supports hierarchical nodes and "tags" (e.g., `TraitName@Identifier`).
*   **Code Pointer:** `OpenRA.Game/MiniYaml.cs`.

---

## Networking & Order Terms

### Order
A serialized command issued by a player (e.g., "Move this unit to X, Y"). Orders are the only way to change the simulation state in a multiplayer-safe way.
*   **Code Pointer:** `OpenRA.Game/Network/Order.cs`.

### OrderManager
Manages the synchronization of orders between the local client and the server. It ensures that every client executes the same orders on the same "NetFrame."
*   **Code Pointer:** `OpenRA.Game/Network/OrderManager.cs`.
*   **Frame Handling:** Tracks `LocalFrameNumber` and `NetFrameNumber` [OpenRA.Game/Game.cs:135-136]().

### Sync Report
A diagnostic tool used to detect "desyncs" in multiplayer. It records a hash of the simulation state every tick; if hashes differ between players, the game disconnects.
*   **Implementation:** `OpenRA.Game/Sync.cs`.

---

## Technical Mapping Diagrams

### Diagram 1: From Natural Language to Code Entities
This diagram maps common RTS concepts to their specific implementation classes in the OpenRA engine.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Unit["A Tank or Soldier"]
        Action["Moving or Attacking"]
        Command["Player clicks to move"]
        Environment["The Battlefield"]
        GameRules["Unit Stats (HP, Speed)"]
    end

    subgraph "Code Entity Space"
        ActorClass["Actor"]
        ActivityClass["Activity"]
        OrderClass["Order"]
        WorldClass["World"]
        TraitClass["Trait / MiniYaml"]
    end

    Unit -.-> ActorClass
    Action -.-> ActivityClass
    Command -.-> OrderClass
    Environment -.-> WorldClass
    GameRules -.-> TraitClass

    ActorClass --> TraitClass
    ActorClass --> ActivityClass
    OrderClass --> OrderManager["OrderManager"]
    OrderManager --> ActorClass
```
*Sources: [OpenRA.Game/Actor.cs:1-30](), [OpenRA.Game/World.cs:1-50](), [OpenRA.Game/Network/Order.cs:1-20](), [OpenRA.Game/Activities/Activity.cs:1-15]()*

### Diagram 2: Order Execution Flow
This diagram shows the data flow from a User Interface interaction to the actual simulation update.

**User Interaction to Simulation Data Flow**
```mermaid
sequenceDiagram
    participant UI as "Widget / MouseHandler"
    participant OM as "OrderManager"
    participant NC as "NetworkConnection"
    participant W as "World / Simulation"
    participant A as "Actor / Activity"

    UI->>OM: IssueOrder(Order)
    Note over OM: [OpenRA.Game/Network/OrderManager.cs]
    OM->>NC: Send(Order)
    NC-->>OM: Receive(FrameData)
    OM->>W: Tick()
    W->>A: ResolveOrder(Order)
    Note over A: [OpenRA.Traits/TraitsInterfaces.cs:149-149]
    A->>A: QueueActivity(New Activity)
```
*Sources: [OpenRA.Game/Game.cs:66-81](), [OpenRA.Game/Network/OrderManager.cs:10-50](), [OpenRA.Game/Traits/TraitsInterfaces.cs:140-155]()*

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **SHP** | Sprite (Shape) | Legacy sprite format used for 2D assets. | `OpenRA.Graphics` |
| **CPos** | Cell Position | Integer coordinates representing a tile on the map grid. | `OpenRA.Game/Primitives/CPos.cs` |
| **WPos** | World Position | High-precision 3D coordinates (x, y, z) in world units. | `OpenRA.Game/Primitives/WPos.cs` |
| **WDist** | World Distance | A 1D distance measurement in world units (1024 units = 1 cell). | `OpenRA.Game/Primitives/WDist.cs` |
| **WAngle** | World Angle | Integer-based angular measurement (1024 units = 360 degrees). | `OpenRA.Game/Primitives/WAngle.cs` |
| **MCV** | Mobile Const. Vehicle | Unit that deploys into a Base Building (`FACT`). | [mods/cnc/rules/vehicles.yaml]() |

*Sources: [OpenRA.Game/Game.cs:1-100](), [OpenRA.Game/Traits/TraitsInterfaces.cs:1-200](), [mods/ra/rules/vehicles.yaml:1-300]()*