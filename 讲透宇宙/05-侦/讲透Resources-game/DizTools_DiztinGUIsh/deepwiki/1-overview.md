<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitignore](.gitignore)
- [Diz.App.Winforms/build/TidyPublishDir.targets](Diz.App.Winforms/build/TidyPublishDir.targets)
- [Diz.App.Winforms/dist/docs/HELP.md](Diz.App.Winforms/dist/docs/HELP.md)
- [Diz.App.Winforms/dist/docs/hardware_registers.csv](Diz.App.Winforms/dist/docs/hardware_registers.csv)
- [Diz.App.Winforms/packages.lock.json](Diz.App.Winforms/packages.lock.json)
- [Diz.Controllers/Diz.Controllers/packages.lock.json](Diz.Controllers/Diz.Controllers/packages.lock.json)
- [Diz.Core.Interfaces/Diz.Core.Interfaces.csproj](Diz.Core.Interfaces/Diz.Core.Interfaces.csproj)
- [Diz.Core.Interfaces/packages.lock.json](Diz.Core.Interfaces/packages.lock.json)
- [Diz.Core/packages.lock.json](Diz.Core/packages.lock.json)
- [Diz.Cpu.65816/packages.lock.json](Diz.Cpu.65816/packages.lock.json)
- [Diz.Import/packages.lock.json](Diz.Import/packages.lock.json)
- [Diz.Ui.Eto/Diz.Ui.Eto.csproj](Diz.Ui.Eto/Diz.Ui.Eto.csproj)
- [Diz.Ui.Eto/resource/diz-icon2-magenta-med32x32.ico](Diz.Ui.Eto/resource/diz-icon2-magenta-med32x32.ico)
- [DiztinGUIsh.sln](DiztinGUIsh.sln)
- [README.md](README.md)

</details>



This page describes what DiztinGUIsh is, who it is for, what it does at a high level, and how the codebase is organized into layers and projects. For a full breakdown of each project's role and the inter-project dependency graph, see [Solution Structure](#1.1).

---

## What Is DiztinGUIsh?

DiztinGUIsh (shortened to "Diz") is a **Super NES ROM disassembler and tracelog analysis tool** written in C# on .NET 9. Its primary purpose is to help reverse engineers annotate SNES ROM files byte-by-byte — marking each byte as code or data, attaching labels and comments, and then exporting the result as `.asm` files that can be reassembled with [Asar](https://github.com/RPGHacker/asar/releases) to reproduce the original binary.

The tool specifically targets the **65C816 CPU** used by the SNES, which presents challenges for automated disassembly: instruction length depends on runtime processor flag state (M and X flags), and effective addresses require knowledge of runtime bank and direct page registers. DiztinGUIsh manages that context per-byte.

Sources: [README.md:1-60](), [Diz.App.Winforms/dist/docs/HELP.md:1-20]()

---

## Primary Features

| Feature | Description |
|---|---|
| **Manual and auto stepping** | Step through instructions one at a time or let auto-step advance through safe sequences |
| **Per-byte metadata** | Each ROM byte carries a flag type, CPU register state (M, X, DB, DP), in/out point markers, and optional label/comment |
| **Tracelog capture** | Real-time TCP connection to a modified BSNES instance captures CPU execution data at full emulation speed |
| **Tracelog file import** | Static import of BSNES and BizHawk tracelog files; BizHawk CDL and BSNES usage map import |
| **Assembly export** | Customizable column-format output producing `.asm` files assembled by Asar |
| **Merge-friendly project files** | `.diz` (gzip-compressed XML) and `.dizraw` (plain XML) formats designed for git collaboration |
| **ROM visualizer** | Graphical view of which ROM sections are marked code vs. data |
| **Hardware register labels** | Pre-loaded SNES hardware register names from `hardware_registers.csv` |
| **Multiple front-ends** | Primary WinForms UI, an Eto.Forms UI in progress, and a PowerShell entry point |

Sources: [README.md:13-80](), [Diz.App.Winforms/dist/docs/HELP.md:1-200]()

---

## Target Audience

DiztinGUIsh is aimed at **SNES ROM hackers and disassembly project contributors** who need to reverse-engineer game code. It is specifically useful for:

- Teams collaborating on a shared disassembly (merge-friendly file format).
- Individuals who want to use live emulator data to accelerate annotation rather than manually tracing execution.
- Developers who want to extend the tool — the codebase is structured as a layered C# solution with DI-friendly interfaces.

---

## Architectural Layers

The codebase is divided into four broad layers. Each layer only depends on layers below it.

**Architectural Layer Diagram**

```mermaid
graph TD
    appLayer["App Layer"]
    uiLayer["UI Layer"]
    controllerLayer["Controller Layer"]
    domainLayer["Domain / Core Layer"]
    interfaceLayer["Interface / Contract Layer"]

    appLayer --> uiLayer
    appLayer --> controllerLayer
    uiLayer --> controllerLayer
    uiLayer --> domainLayer
    controllerLayer --> domainLayer
    domainLayer --> interfaceLayer
```

| Layer | Projects | Role |
|---|---|---|
| **App** | `Diz.App.Winforms`, `Diz.App.Eto`, `Diz.App.PowerShell`, `Diz.App.Common` | Entry points; bootstraps DI container and launches the UI |
| **UI** | `Diz.Ui.Winforms`, `Diz.Ui.Eto`, `Diz.Ui.Views` | Forms, panels, dialogs; delegates all logic to controllers |
| **Controller** | `Diz.Controllers` | Orchestration between UI and domain; owns project lifecycle, import/export workflows |
| **Domain** | `Diz.Core`, `Diz.Cpu.65816`, `Diz.LogWriter`, `Diz.Import` | Data model, CPU logic, log writer, emulator importers |
| **Interfaces** | `Diz.Core.Interfaces` | Shared interface contracts; no implementation, no external dependencies |
| **Tests** | `Diz.Test`, `Diz.Ui.Winforms.Test`, `Diz.Controllers.Test` | xUnit test suites |

Sources: [DiztinGUIsh.sln:1-145](), [Diz.Core.Interfaces/Diz.Core.Interfaces.csproj:1-15](), [Diz.Ui.Eto/Diz.Ui.Eto.csproj:1-33]()

---

## Project Dependency Diagram

This diagram maps each project name to its direct project-level dependencies as declared in the solution and project files.

**Project Dependency Graph (`DiztinGUIsh.sln`)**

```mermaid
graph TD
    DizAppWinforms["Diz.App.Winforms"]
    DizAppEto["Diz.App.Eto"]
    DizAppPowerShell["Diz.App.PowerShell"]
    DizAppCommon["Diz.App.Common"]

    DizUiWinforms["Diz.Ui.Winforms"]
    DizUiEto["Diz.Ui.Eto"]
    DizUiViews["Diz.Ui.Views"]

    DizControllers["Diz.Controllers"]
    DizControllersTest["Diz.Controllers.Test"]

    DizCore["Diz.Core"]
    DizCoreInterfaces["Diz.Core.Interfaces"]
    DizCpu65816["Diz.Cpu.65816"]
    DizLogWriter["Diz.LogWriter"]
    DizImport["Diz.Import"]
    DizTest["Diz.Test"]

    DizUiWinformsTest["Diz.Ui.Winforms.Test"]

    DizAppWinforms --> DizUiWinforms
    DizAppWinforms --> DizAppCommon
    DizAppEto --> DizUiEto
    DizAppEto --> DizAppCommon
    DizAppPowerShell --> DizAppCommon

    DizUiWinforms --> DizControllers
    DizUiWinforms --> DizUiViews
    DizUiEto --> DizControllers
    DizUiEto --> DizUiViews

    DizControllers --> DizCore
    DizControllers --> DizCpu65816
    DizControllers --> DizLogWriter
    DizControllers --> DizImport

    DizCpu65816 --> DizCore
    DizLogWriter --> DizCore
    DizImport --> DizCore

    DizCore --> DizCoreInterfaces

    DizTest --> DizCore
    DizTest --> DizCpu65816
    DizTest --> DizLogWriter
    DizTest --> DizImport
    DizControllersTest --> DizControllers
    DizUiWinformsTest --> DizUiWinforms
    DizUiWinformsTest --> DizTest
```

Sources: [DiztinGUIsh.sln:1-145](), [Diz.Ui.Eto/Diz.Ui.Eto.csproj:24-27]()

---

## Key Domain Concepts

The following table maps the major user-facing concepts to the code entities that implement them.

| Concept | Implementing Type / Location |
|---|---|
| Project file (`.diz` / `.dizraw`) | `ProjectFileManager` in `Diz.Core` |
| Per-byte annotation | `RomByte` struct in `Diz.Core` |
| ROM data model | `Data` class in `Diz.Core` |
| CPU disassembly logic | `Cpu65C816` in `Diz.Cpu.65816` |
| Assembly text export | `LogCreator` in `Diz.LogWriter` |
| BSNES live capture | `BsnesTraceLogCaptureController` in `Diz.Import` |
| BizHawk CDL import | `BizHawkCdlImporter` in `Diz.Import` |
| Project orchestration | `ProjectController` in `Diz.Controllers` |
| IoC container setup | `DizCoreServicesDllRegistration` in `Diz.Core` |
| Label storage | `LabelsCollection` / `LabelsServiceWithTemp` in `Diz.Core` |

Sources: [README.md:13-80](), [Diz.App.Winforms/dist/docs/HELP.md:1-120]()

---

## High-Level Workflow

**End-to-end disassembly workflow**

```mermaid
flowchart LR
    ROM["SNES ROM file (.sfc/.smc)"]
    Import["ROM Import\n(ISnesRomImportSettingsBuilder)"]
    Annotate["Manual annotation\n+ Auto-step\n(Diz.Cpu.65816 / ProjectController)"]
    TraceCapture["Tracelog capture/import\n(BsnesTraceLogCaptureController\nor BizHawkCdlImporter)"]
    Project["Project file\n(.diz / .dizraw)"]
    Export["Assembly export\n(LogCreator)"]
    ASM[".asm output\n(asar-compatible)"]

    ROM --> Import
    Import --> Project
    TraceCapture --> Annotate
    Project --> Annotate
    Annotate --> Project
    Project --> Export
    Export --> ASM
```

Sources: [README.md:13-80](), [Diz.App.Winforms/dist/docs/HELP.md:40-200]()

---

## Build and Distribution

The CI/CD pipeline is defined in [`.github/workflows/dotnet.yml`](.github/workflows/dotnet.yml:1-119)(). On every push it:

1. Restores NuGet packages with `--locked-mode`.
2. Builds and tests in `Release` configuration.
3. Publishes `Diz.App.Winforms` as a self-contained single-file `win-x64` executable.
4. Zips the publish output and uploads it as an artifact.
5. Creates a GitHub Release when pushed to a tag.

For full CI/CD details, see [Building and CI/CD](#2).

---

## Further Reading

| Topic | Wiki Page |
|---|---|
| All projects, roles, and inter-project dependency details | [Solution Structure](#1.1) |
| `Data`, `RomByte`, and per-byte metadata fields | [Core Data Model](#3) |
| SNES memory map and address conversion | [SNES Memory Map and Address Conversion](#3.1) |
| 65816 CPU disassembly logic | [65816 CPU Module](#4) |
| Project file format and XML serialization | [Project Files](#6) |
| Controller layer and project lifecycle | [Application Controllers](#7) |
| WinForms UI usage | [WinForms User Interface](#8) |
| Emulator tracelog import | [Emulator Data Import](#9) |
| Dependency injection setup | [Dependency Injection and Service Registration](#10) |
| Test suite | [Testing](#11) |

---

