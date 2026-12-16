<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 1 OpenRA Overview · fetched 2026-11-12 -->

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

