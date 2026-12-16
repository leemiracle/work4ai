<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 6 Development Guide · fetched 2026-11-12 -->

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

