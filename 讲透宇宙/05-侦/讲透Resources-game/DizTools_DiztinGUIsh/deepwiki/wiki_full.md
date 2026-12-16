# Page: Overview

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

# Page: Solution Structure

# Solution Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.PowerShell/packages.lock.json](Diz.App.PowerShell/packages.lock.json)
- [Diz.App.Winforms/packages.lock.json](Diz.App.Winforms/packages.lock.json)
- [Diz.Controllers/Diz.Controllers/packages.lock.json](Diz.Controllers/Diz.Controllers/packages.lock.json)
- [Diz.Core.Interfaces/Diz.Core.Interfaces.csproj](Diz.Core.Interfaces/Diz.Core.Interfaces.csproj)
- [Diz.Core.Interfaces/packages.lock.json](Diz.Core.Interfaces/packages.lock.json)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/packages.lock.json](Diz.Core/packages.lock.json)
- [Diz.Cpu.65816/packages.lock.json](Diz.Cpu.65816/packages.lock.json)
- [Diz.Import/packages.lock.json](Diz.Import/packages.lock.json)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [Diz.Test/packages.lock.json](Diz.Test/packages.lock.json)
- [Diz.Ui.Eto/Diz.Ui.Eto.csproj](Diz.Ui.Eto/Diz.Ui.Eto.csproj)
- [Diz.Ui.Eto/resource/diz-icon2-magenta-med32x32.ico](Diz.Ui.Eto/resource/diz-icon2-magenta-med32x32.ico)
- [DiztinGUIsh.sln](DiztinGUIsh.sln)

</details>



This page catalogs every project in the `DiztinGUIsh.sln` solution, describes its role, and documents the inter-project dependency graph. For build-level concerns such as CI/CD workflows and publish configuration, see [Building and CI/CD](#2). For runtime behavior of the dependency injection container that wires these projects together, see [Dependency Injection and Service Registration](#10).

---

## Solution File

The solution is defined in [DiztinGUIsh.sln]() and contains 16 projects organized into three solution folders: **App**, **Core**, and **UI**.

Sources: [DiztinGUIsh.sln:1-144]()

---

## Project Inventory

### Solution Folder: Core

These projects form the platform-independent domain and infrastructure layer. They carry no UI dependency.

| Project | `.csproj` path | Type | Role |
|---|---|---|---|
| `Diz.Core.Interfaces` | `Diz.Core.Interfaces/Diz.Core.Interfaces.csproj` | Library | Shared interface/contract definitions. Has **no** project references. |
| `Diz.Core` | `Diz.Core/Diz.Core.csproj` | Library | Central data model (`Data`, `RomBytes`, `RomByte`), XML serialization, project file management, label storage, migration runner, and DI service registration. |
| `Diz.Cpu.65816` | `Diz.Cpu.65816/Diz.Cpu.65816.csproj` | Library | 65816 CPU logic: instruction length, addressing modes, auto-stepping, `SnesApi`, `Cpu65C816`. |
| `Diz.LogWriter` | `Diz.LogWriter/Diz.LogWriter.csproj` | Library | Assembly disassembly export: `LogCreator`, `LogWriterSettings`, format-string column rendering. |
| `Diz.Import` | `Diz.Import/Diz.Import.csproj` | Library | ROM import pipeline and emulator trace-log importers (bsnes, BizHawk CDL). |
| `Diz.Controllers` | `Diz.Controllers/Diz.Controllers/Diz.Controllers.csproj` | Library | Orchestration layer between UI and domain: `ProjectController`, `IProjectController`, `ITraceLogImporters`. |
| `Diz.Test` | `Diz.Test/Diz.Test.csproj` | xUnit test | Core xUnit test suite. References `Diz.Controllers`, `Diz.Core`, `Diz.LogWriter`, `Diz.Cpu.65816`. |
| `Diz.Controllers.Test` | `Diz.Controllers/Diz.Controllers.Test/Diz.Controllers.Test/Diz.Controllers.Test.csproj` | xUnit test | Additional tests scoped to the controllers layer. |

Sources: [DiztinGUIsh.sln:8-35](), [Diz.Core/Diz.Core.csproj:1-49](), [Diz.Core.Interfaces/Diz.Core.Interfaces.csproj:1-15](), [Diz.Test/Diz.Test.csproj:72-77]()

---

### Solution Folder: UI

These projects implement UI components without directly housing an entry point.

| Project | `.csproj` path | Type | Role |
|---|---|---|---|
| `Diz.Ui.Views` | `Diz.Ui.Views/Diz.Ui.Views.csproj` | Library | Platform-independent view model and shared view definitions. |
| `Diz.Ui.Winforms` | `Diz.Ui.Winforms/Diz.Ui.Winforms/Diz.Ui.Winforms.csproj` | Library | WinForms-specific controls and forms. References `Diz.Controllers`. |
| `Diz.Ui.Eto` | `Diz.Ui.Eto/Diz.Ui.Eto.csproj` | Library | Eto.Forms-based UI components. References `Diz.Controllers`. Uses `Eto.Forms` 2.9.0 and `Eto.Platform.Windows`. |
| `Diz.Ui.Winforms.Test` | `Diz.Ui.Winforms/Diz.Ui.Winforms.Test/Diz.Ui.Winforms.Test.csproj` | xUnit test | WinForms UI tests. Depends on `Diz.Test`, `Diz.Ui.Winforms`, and `Diz.App.Winforms`. |

Sources: [DiztinGUIsh.sln:20-32](), [Diz.Ui.Eto/Diz.Ui.Eto.csproj:1-33]()

---

### Solution Folder: App

These projects are runnable entry points or execution hosts.

| Project | `.csproj` path | Type | Role |
|---|---|---|---|
| `Diz.App.Common` | `Diz.App.Common/Diz.App.Common.csproj` | Library | Shared bootstrapping utilities reused by multiple app entry points. |
| `Diz.App.Winforms` | `Diz.App.Winforms/Diz.App.Winforms.csproj` | Executable | Primary WinForms desktop application entry point. Published as a win-x64 self-contained single-file binary in CI. |
| `Diz.App.PowerShell` | `Diz.App.PowerShell/Diz.App.PowerShell.csproj` | PowerShell module | PowerShell cmdlet host. Uses `System.Management.Automation` 7.4.1 and `GitInfo` for version stamping. |
| `Diz.App.Eto` | `Diz.App.Eto/Diz.App.Eto.csproj` | Executable | Eto.Forms-based application entry point (cross-platform UI). |

Sources: [DiztinGUIsh.sln:6-48](), [Diz.App.PowerShell/packages.lock.json:20-42](), [Diz.App.Winforms/packages.lock.json:5-31]()

---

## Inter-Project Dependency Graph

The following diagram shows all project-to-project references. Arrows point **from dependant to dependency** (i.e., A → B means A references B). Test projects are shown with dashed borders.

**Project Dependency Graph**

```mermaid
graph TD
    subgraph "App"
        DAW["Diz.App.Winforms"]
        DAP["Diz.App.PowerShell"]
        DAE["Diz.App.Eto"]
        DAC["Diz.App.Common"]
    end

    subgraph "UI"
        DUIW["Diz.Ui.Winforms"]
        DUIE["Diz.Ui.Eto"]
        DUIV["Diz.Ui.Views"]
        DUWT["Diz.Ui.Winforms.Test"]:::testNode
    end

    subgraph "Core"
        DCTRL["Diz.Controllers"]
        DC["Diz.Core"]
        DC65816["Diz.Cpu.65816"]
        DLW["Diz.LogWriter"]
        DI["Diz.Import"]
        DCI["Diz.Core.Interfaces"]
        DT["Diz.Test"]:::testNode
        DCT["Diz.Controllers.Test"]:::testNode
    end

    DAW --> DUIW
    DAW --> DAC
    DAE --> DUIE
    DAE --> DAC
    DAP --> DCTRL

    DUIW --> DCTRL
    DUIW --> DUIV
    DUIE --> DCTRL

    DUWT --> DT
    DUWT --> DUIW
    DUWT --> DAW

    DCTRL --> DC
    DCTRL --> DI
    DCTRL --> DLW
    DCTRL --> DC65816

    DI --> DC
    DI --> DC65816
    DLW --> DC
    DC65816 --> DC
    DC --> DCI

    DT --> DCTRL
    DT --> DC
    DT --> DLW
    DT --> DC65816

    DCT --> DCTRL

    classDef testNode stroke-dasharray:5 5
```

Sources: [DiztinGUIsh.sln:1-144](), [Diz.Core/Diz.Core.csproj:39-41](), [Diz.Test/Diz.Test.csproj:72-77](), [Diz.Ui.Eto/Diz.Ui.Eto.csproj:24-27](), [DiztinGUIsh.sln:26-31]()

---

## Layer Responsibilities

**Architectural Layer Map**

```mermaid
graph LR
    subgraph "Entry Points"
        DAW["Diz.App.Winforms\n(Program.cs)"]
        DAP["Diz.App.PowerShell\n(cmdlets)"]
        DAE["Diz.App.Eto\n(Program.cs)"]
    end

    subgraph "UI Layer"
        DUIW["Diz.Ui.Winforms\n(WinForms Controls)"]
        DUIE["Diz.Ui.Eto\n(Eto.Forms Controls)"]
        DUIV["Diz.Ui.Views\n(Shared View Models)"]
    end

    subgraph "Controller Layer"
        DCTRL["Diz.Controllers\nProjectController\nIProjectController"]
    end

    subgraph "Domain Libraries"
        DC["Diz.Core\nData / RomBytes\nProjectFileManager"]
        DC65816["Diz.Cpu.65816\nCpu65C816 / SnesApi"]
        DLW["Diz.LogWriter\nLogCreator"]
        DI["Diz.Import\nBsnesTraceLogImporter\nSnesProjectFactory"]
    end

    subgraph "Contracts"
        DCI["Diz.Core.Interfaces\nISnesData\nILabelProvider"]
    end

    DAW --> DUIW
    DAE --> DUIE
    DAP --> DCTRL
    DUIW --> DCTRL
    DUIE --> DCTRL
    DCTRL --> DC
    DCTRL --> DC65816
    DCTRL --> DLW
    DCTRL --> DI
    DC --> DCI
    DC65816 --> DC
    DLW --> DC
    DI --> DC
    DI --> DC65816
```

Sources: [DiztinGUIsh.sln:1-144](), [Diz.Core/Diz.Core.csproj:1-49](), [Diz.Ui.Eto/Diz.Ui.Eto.csproj:1-33]()

---

## Target Framework and Key NuGet Dependencies

All projects target **net9.0** (or `net9.0-windows` for WinForms/Eto Windows-specific projects). All projects use `RestorePackagesWithLockFile` for reproducible NuGet restores.

| NuGet Package | Version | Used By |
|---|---|---|
| `LightInject` | 6.6.4 | `Diz.Core`, `Diz.Controllers`, `Diz.App.Winforms`, `Diz.App.PowerShell`, `Diz.Ui.Eto`, `Diz.Test` |
| `ExtendedXmlSerializer` | 3.9.6 | `Diz.Core`, `Diz.Test` (direct); most others via transitive reference |
| `FluentValidation` | 11.9.0 | `Diz.Core` (direct); others transitively |
| `SharpZipLib` | 1.4.2 | `Diz.Core` — gzip compression for `.diz` project files |
| `System.Management.Automation` | 7.4.1 | `Diz.App.PowerShell` only |
| `Eto.Forms` / `Eto.Platform.Windows` | 2.9.0 | `Diz.Ui.Eto` only |
| `GitInfo` | 3.3.3 | `Diz.App.Winforms`, `Diz.App.PowerShell` — version string generation |
| `xunit` | 2.6.6 | `Diz.Test` |
| `Moq` | 4.20.70 | `Diz.Test` |
| `FluentAssertions` | 6.12.0 | `Diz.Test` |
| `BenchmarkDotNet` | 0.13.12 | `Diz.Test` |

Sources: [Diz.Core/Diz.Core.csproj:12-34](), [Diz.Test/Diz.Test.csproj:13-70](), [Diz.App.PowerShell/packages.lock.json:5-42](), [Diz.Ui.Eto/Diz.Ui.Eto.csproj:9-22](), [Diz.App.Winforms/packages.lock.json:5-31]()

---

## Notes on Project Roles

- **`Diz.Core.Interfaces`** has zero project references and zero NuGet package references ([Diz.Core.Interfaces/packages.lock.json:1-6]()). It is a pure contract assembly. Other projects depend on it transitively through `Diz.Core`.

- **`Diz.Core`** is the single largest domain library. It owns the `Data` class, the XML serialization pipeline built on `ExtendedXmlSerializer`, the `ProjectFileManager`, migration infrastructure, and the LightInject `ICompositionRoot` registrations for core services. See [Core Data Model](#3) and [Project Files](#6) for details.

- **`Diz.Cpu.65816`** is isolated from UI and controller concerns. It only depends on `Diz.Core`. The `SnesApi` class in this project bridges the CPU logic to the `Data` model. See [65816 CPU Module](#4).

- **`Diz.Controllers`** does not directly reference any UI project; the dependency flows upward from UI to controllers. The `ICommonGui` interface (defined in `Diz.Core.Interfaces`) allows the controller to call back into UI without a direct reference. See [Application Controllers](#7).

- **`Diz.Import`** consolidates all inbound data paths: ROM byte loading, bsnes trace log import over TCP, BizHawk CDL import, and bsnes usage map import. See [ROM Import](#7.1) and [Emulator Data Import](#9).

- **`Diz.LogWriter`** is the outbound assembly export path. It has no import logic; its only dependency is `Diz.Core`. See [Assembly Export](#7.2).

- **`Diz.App.PowerShell`** is a PowerShell binary module (not a standalone executable). It exposes DiztinGUIsh functionality as PowerShell cmdlets, enabling scriptable disassembly workflows.

- **`Diz.App.Eto`** and **`Diz.Ui.Eto`** represent an in-progress cross-platform UI effort using the Eto.Forms abstraction layer. At time of writing, the WinForms application (`Diz.App.Winforms`) is the primary shipping entry point; see [WinForms User Interface](#8).

---

# Page: Building and CI/CD

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitignore](.gitignore)
- [Diz.App.Winforms/build/TidyPublishDir.targets](Diz.App.Winforms/build/TidyPublishDir.targets)
- [Diz.App.Winforms/dist/docs/HELP.md](Diz.App.Winforms/dist/docs/HELP.md)
- [Diz.App.Winforms/dist/docs/hardware_registers.csv](Diz.App.Winforms/dist/docs/hardware_registers.csv)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [README.md](README.md)

</details>



This page covers how to build DiztinGUIsh from source, run its test suite, and how the GitHub Actions pipeline automates building, versioning, testing, publishing, and releasing. It also documents the `TidyPublishDir` MSBuild target that cleans up the publish output directory.

For an overview of how the solution projects relate to each other, see [Solution Structure](#1.1). For details on the test suite itself, see [Testing](#11).

---

## Prerequisites

| Requirement | Value |
|---|---|
| .NET SDK | 9.0.x |
| Target platform (publish) | `win-x64` |
| NuGet restore mode | `--locked-mode` (requires `packages.lock.json`) |
| Build configuration | `Release` |

All `.csproj` files set `RestorePackagesWithLockFile=true`, which means the lock file is authoritative during restore. This is enforced in CI via `dotnet restore --locked-mode`.

Sources: [Diz.Core/Diz.Core.csproj:1-46](), [Diz.Test/Diz.Test.csproj:1-94]()

---

## Local Build Steps

The following commands replicate what CI does, in order:

```
dotnet restore --locked-mode
dotnet build --no-restore --configuration Release
dotnet test --no-build --configuration Release
dotnet publish -c Release -r win-x64 --self-contained true \
  /p:PublishProfile=FolderProfile \
  /p:PublishSingleFile=true \
  /p:IncludeNativeLibrariesForSelfExtract=true \
  .\Diz.App.Winforms
```

The publish command targets only `Diz.App.Winforms` and produces a **self-contained**, **single-file** executable for `win-x64`. Native libraries are bundled inline (`IncludeNativeLibrariesForSelfExtract=true`), so no separate runtime installation is required on the target machine.

The publish output lands at:

```
Diz.App.Winforms\bin\Release\net9.0-windows\publish\
```

Sources: [.github/workflows/dotnet.yml:89-100]()

---

## GitHub Actions Workflow

The workflow file is [.github/workflows/dotnet.yml:1-119](). It runs on every `push` and `pull_request` event, on a `windows-latest` runner.

### Workflow Step Diagram

**GitHub Actions Workflow: `Build App`**

```mermaid
flowchart TD
  A["Inject slug/short variables\n(github-slug-action@v3.x)"] --> B["Get current date\n(id: date)"]
  B --> C["Set version string\n(id: ver)"]
  C --> D["Print version"]
  D --> E["Checkout\n(submodules: recursive, fetch-depth: 0)"]
  E --> F{"github.ref == refs/heads/release\nAND event == push?"}
  F -- "yes" --> G["Auto-bump patch version\nand push new git tag"]
  F -- "no" --> H["Setup dotnet 9.0.x"]
  G --> H
  H --> I["dotnet restore --locked-mode"]
  I --> J["dotnet build --no-restore --configuration Release"]
  J --> K["dotnet test --no-build --configuration Release"]
  K --> L["dotnet publish -c Release -r win-x64\n--self-contained true /p:PublishSingleFile=true"]
  L --> M["vimtor/action-zip@v1.2\nZip publish output"]
  M --> N["actions/upload-artifact@v4\nUpload zip as artifact"]
  N --> O{"startsWith(github.ref,\n'refs/tags/')"}
  O -- "yes" --> P["softprops/action-gh-release@v1\nCreate GitHub Release"]
  O -- "no" --> Q["Done"]
  P --> Q
```

Sources: [.github/workflows/dotnet.yml:1-119]()

---

### Version String Generation

The version string is composed in two steps and used as the artifact and release file name.

**Step 1 — date** (`id: date`):

```
$(date +'%Y-%m-%d')
```

**Step 2 — ver** (`id: ver`):

```
DiztinGUIsh-{date}--{GITHUB_REF_SLUG}-{GITHUB_SHA_SHORT}-{owner}
```

The `{owner}` segment is `official` when the repository owner is `isofrieze`; otherwise it is the actual `GITHUB_REPOSITORY_OWNER_PART_SLUG`. This distinguishes official releases from forks.

Example output: `DiztinGUIsh-2024-11-01--release-a1b2c3d-official`

Sources: [.github/workflows/dotnet.yml:12-24]()

---

### Automatic Version Tagging on `release` Branch

When a push is made to the `release` branch (not on PRs), the workflow runs a PowerShell script that:

1. Reads the most recent git tag via `git describe --tags --abbrev=0`. Defaults to `v0.0.0.0` if no tag exists.
2. Parses the tag into four components: `major.minor.patch.build`.
3. Increments **patch** by 1 and resets **build** to 0.
4. Creates and pushes the new tag (e.g. `v0.0.3.0` → `v0.0.4.0`).

The tag push then triggers the release step later in the same run (since `github.ref` will now match `refs/tags/...` for that tag-triggered run).

```mermaid
sequenceDiagram
  participant "dev" as "Developer"
  participant "GH" as "GitHub Actions"
  participant "repo" as "Git Repository"

  "dev"->>"repo": push to release branch
  "repo"->>"GH": trigger workflow (push event)
  "GH"->>"repo": git describe --tags --abbrev=0
  "repo"-->>"GH": v0.0.3.0
  "GH"->>"GH": increment patch -> v0.0.4.0
  "GH"->>"repo": git tag v0.0.4.0 && git push origin v0.0.4.0
  "repo"->>"GH": trigger workflow (tag push, refs/tags/v0.0.4.0)
  "GH"->>"GH": build, test, publish
  "GH"->>"GH": softprops/action-gh-release creates GitHub Release
```

Sources: [.github/workflows/dotnet.yml:32-70]()

---

### GitHub Release Creation

A GitHub Release is created **only** when `github.ref` starts with `refs/tags/`. This is satisfied when the auto-bump step above pushes a new tag, which re-triggers the workflow with a tag ref.

The release attaches `${{ steps.ver.outputs.ver }}.zip` — the zipped publish output — as a release asset.

| Condition | Action |
|---|---|
| Push to any branch (non-release) | Build, test, upload artifact only |
| Push to `release` branch | Also auto-bump tag; re-trigger creates release |
| Push of any tag | Build, test, publish, create GitHub Release |

Sources: [.github/workflows/dotnet.yml:113-119]()

---

### NuGet Restore

NuGet caching is **disabled** (commented out in the workflow). Every run restores from scratch using `dotnet restore --locked-mode`. The lock files (`packages.lock.json`) committed alongside each `.csproj` guarantee reproducible restores.

Sources: [.github/workflows/dotnet.yml:77-90]()

---

## TidyPublishDir MSBuild Target

After `dotnet publish` completes, an MSBuild target defined in [Diz.App.Winforms/build/TidyPublishDir.targets:1-79]() reorganizes the publish output directory to produce a cleaner distribution layout.

### Target Declaration

```xml
<Target Name="TidyPublishDir" AfterTargets="Publish">
```

It runs automatically after every `Publish` invocation. It errors immediately if `$(PublishDir)` is unset.

### Operations

**Directory variables defined:**

| Variable | Path |
|---|---|
| `$(LibOutDir)` | `$(PublishDir)lib\` |
| `$(DocsOutDir)` | `$(PublishDir)docs\` |
| `$(NewExeName)` | `DIZ.exe` |

**Active operations, in order:**

| Operation | Source | Destination |
|---|---|---|
| Copy static dist files | `dist\**\*.*` | `$(PublishDir){recursive dir}` |
| Create `docs\` directory | — | `$(DocsOutDir)` |
| Copy markdown files | `..\README.md`, `..\LICENSE.md` | `$(DocsOutDir)` |
| Rename executable | `$(PublishDir)$(ProjectName).exe` | `$(PublishDir)DIZ.exe` |
| Delete `.pdb` files | `$(PublishDir)**\*.pdb` | — |
| Delete `.config` files | `$(PublishDir)**\*.config` | — |
| Remove empty directories | Any empty directory under `$(PublishDir)` | — |

> **Note:** A `<Move>` step that would relocate `.dll` and `.xml` files into `lib\` is present in the file but commented out. It is noted as not yet working for .NET 5+ due to manifest resolution requirements. The `lib\` directory is defined but not actively populated in the current implementation.

Sources: [Diz.App.Winforms/build/TidyPublishDir.targets:1-79]()

### Publish Output Layout (after TidyPublishDir)

**Post-publish directory structure**

```mermaid
graph TD
  root["publish/"] --> exe["DIZ.exe\n(self-contained, single-file)"]
  root --> docs["docs/"]
  root --> dist["(static dist files from dist/**)"]
  docs --> readme["README.md"]
  docs --> license["LICENSE.md"]
```

Sources: [Diz.App.Winforms/build/TidyPublishDir.targets:15-77]()

---

## Test Execution

Tests run with:

```
dotnet test --no-build --configuration Release
```

The test project is `Diz.Test` (target framework `net9.0`), using **xunit** as the test runner. It references `Diz.Controllers`, `Diz.Core`, `Diz.LogWriter`, and `Diz.Cpu.65816`.

Key test dependencies declared in `Diz.Test.csproj`:

| Package | Role |
|---|---|
| `xunit` | Test framework |
| `xunit.runner.visualstudio` | IDE runner integration |
| `FluentAssertions` | Assertion library |
| `Moq` | Mocking framework |
| `LightInject` | IoC container (for integration tests) |
| `BenchmarkDotNet` | Performance benchmarks |

For details on what the tests cover, see [Testing](#11).

Sources: [Diz.Test/Diz.Test.csproj:1-94]()

---

## Workflow-to-Code Entity Map

**CI pipeline steps mapped to solution artifacts**

```mermaid
flowchart LR
  subgraph "CI Steps (.github/workflows/dotnet.yml)"
    restore["dotnet restore --locked-mode"]
    build["dotnet build --configuration Release"]
    test["dotnet test --configuration Release"]
    publish["dotnet publish\nDiz.App.Winforms"]
    zip["action-zip\nDiz.App.Winforms/bin/Release/net9.0-windows/publish/"]
    release["action-gh-release"]
  end

  subgraph "Solution Projects"
    winforms["Diz.App.Winforms\n(entry point)"]
    diztest["Diz.Test\n(xunit suite)"]
    lockfiles["packages.lock.json\n(per project)"]
  end

  subgraph "MSBuild Targets"
    tidy["TidyPublishDir.targets\n(AfterTargets=Publish)"]
  end

  restore --> lockfiles
  build --> winforms
  test --> diztest
  publish --> winforms
  publish --> tidy
  tidy --> zip
  zip --> release
```

Sources: [.github/workflows/dotnet.yml:1-119](), [Diz.App.Winforms/build/TidyPublishDir.targets:1-79](), [Diz.Test/Diz.Test.csproj:1-94]()

---

# Page: Core Data Model

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/model/RomBytes.cs](Diz.Core/model/RomBytes.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Core/util/RomUtil.cs](Diz.Core/util/RomUtil.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)

</details>



This page documents the central data structures that represent a DiztinGUIsh disassembly project in memory: the `Data` class, the `RomBytes` collection, and the per-byte annotation system stored in each `RomByte`. These structures are the shared domain model that all other layers—controllers, CPU modules, exporters, and the UI—read from and write to.

For SNES address translation and memory mapping modes, see [SNES Memory Map and Address Conversion](#3.1). For a detailed breakdown of all `FlagType` and `InOutPoint` values and how they affect disassembly output, see [ROM Byte Flags and Metadata](#3.2). For how `Data` is serialized to and from `.diz` project files, see [Project Files](#6).

---

## Overview

A DiztinGUIsh project consists of three categories of information:

1. **ROM content** — the raw bytes loaded from the `.smc`/`.sfc` file.
2. **Per-byte annotations** — metadata attached to every byte (what it is, what CPU state was active).
3. **Global annotations** — comments, labels, and regions keyed to SNES addresses.

All of this is unified in the `Data` class ([Diz.Core/model/snes/Data.cs:13-244]()).

---

## Class Relationship Diagram

**Figure 1 — Core Data Model class relationships**

```mermaid
classDiagram
    class Data {
        +RomMapMode RomMapMode
        +RomSpeed RomSpeed
        +RomBytes RomBytes
        +SortedDictionary~int_string~ Comments
        +ObservableCollection~IRegion~ Regions
        +LabelsServiceWithTemp Labels
        +IDataStoreProvider~IArchitectureApi~ Apis
        +IDataStoreProvider~IDataTag~ Tags
        +ConvertPCtoSnes(offset) int
        +ConvertSnesToPc(address) int
        +GetComment(snesAddress) string
        +GetCommentText(snesAddress) string
        +AddComment(i, v, overwrite)
        +GetRegion(snesAddress) IRegion
        +Mark(markAction, offset, count) int
    }

    class RomBytes {
        +ObservableCollection~RomByte~ Bytes
        +int Count
        +bool SendNotificationChangedEvents
        +Add(RomByte)
        +Create(int size)
        +SetFrom(RomByte[])
        +SetBytesFrom(IReadOnlyList~byte~, int)
    }

    class RomByte {
        +byte Rom
        +FlagType TypeFlag
        +InOutPoint Point
        +bool MFlag
        +bool XFlag
        +byte DataBank
        +int DirectPage
        +Architecture Arch
    }

    class Region {
        +int StartSnesAddress
        +int EndSnesAddress
        +string RegionName
        +string ContextToApply
        +int Priority
        +bool ExportSeparateFile
    }

    class LabelsServiceWithTemp {
    }

    class IData {
        <<interface>>
    }
    class IRomBytesProvider {
        <<interface>>
    }
    class IRegionProvider {
        <<interface>>
    }

    Data ..|> IData
    Data ..|> IRomBytesProvider
    Data ..|> IRegionProvider
    Data "1" --> "1" RomBytes : romBytes
    RomBytes "1" --> "*" RomByte : Bytes
    Data "1" --> "*" Region : regions
    Data "1" --> "1" LabelsServiceWithTemp : Labels
```

Sources: [Diz.Core/model/snes/Data.cs:13-244](), [Diz.Core/model/RomBytes.cs:13-139](), [Diz.Core.Interfaces/OtherInterfaces.cs:1-34]()

---

## The `Data` Class

`Data` ([Diz.Core/model/snes/Data.cs:13-244]()) is the root object of a project. It implements `IData` and several narrower provider interfaces. Its primary fields are:

| Field | Type | Address Space | Description |
|-------|------|--------------|-------------|
| `RomBytes` | `RomBytes` | PC (file offset) | Indexed byte array; each entry is a `RomByte` with raw value + annotations |
| `Comments` | `SortedDictionary<int, string>` | SNES | User-supplied comment strings, keyed by SNES address |
| `Regions` | `ObservableCollection<IRegion>` | SNES | Named ranges used to partition the address space for export |
| `Labels` | `LabelsServiceWithTemp` | SNES | Permanent and transient labels; see [Label Management](#5) |
| `RomMapMode` | `RomMapMode` | — | LoROM, HiROM, ExHiROM, etc. |
| `RomSpeed` | `RomSpeed` | — | SlowROM or FastROM |
| `Apis` | `IDataStoreProvider<IArchitectureApi>` | — | CPU-specific API extensions (e.g. the 65816 API) |
| `Tags` | `IDataStoreProvider<IDataTag>` | — | Extensible per-project tag data |

`RomBytes` is stored using PC (file offset) addresses because ROM data is always addressable as a flat file. `Comments` and `Labels` use SNES addresses because memory constructs such as WRAM cannot be represented as PC offsets.

> **Note:** The comment in `Data.cs` acknowledges that `RomMapMode` and `RomSpeed` are SNES-specific and are candidates for eventual extraction to a subclass. The current design keeps them on `Data` for practical reasons.

Sources: [Diz.Core/model/snes/Data.cs:13-90]()

---

## `RomBytes` Collection

`RomBytes` ([Diz.Core/model/RomBytes.cs:13-139]()) wraps an `ObservableCollection<RomByte>` and implements `IRomBytes<RomByte>`. It provides:

- Integer indexer (`this[int i]`) for direct `RomByte` access
- `Create(int size)` — allocates a fixed-size collection of blank `RomByte` entries
- `SetFrom(RomByte[])` — bulk-replaces the collection and caches each byte's PC offset
- `SendNotificationChangedEvents` — a toggle that suppresses change notifications during bulk operations (e.g., trace log import)

Changes to any `RomByte` property propagate upward through `PropertyChanged` events; collection additions/removals fire `CollectionChanged`. This event chain is what triggers UI refresh in the WinForms layer.

Sources: [Diz.Core/model/RomBytes.cs:13-139]()

---

## Per-Byte Metadata: `RomByte`

Every byte in the ROM has a corresponding `RomByte` object. Its fields record both the raw data and all disassembly annotations accumulated from user edits and trace log import.

**Figure 2 — `RomByte` field mapping to disassembly concepts**

```mermaid
flowchart LR
    subgraph "RomByte fields"
        direction TB
        R["Rom (byte)\nRaw ROM value"]
        F["TypeFlag (FlagType)\nWhat the byte represents"]
        P["Point (InOutPoint)\nControl flow entry/exit"]
        M["MFlag (bool)\n65816 M register bit"]
        X["XFlag (bool)\n65816 X register bit"]
        DB["DataBank (byte)\n65816 DB register"]
        DP["DirectPage (int)\n65816 D register"]
        AR["Arch (Architecture)\nCPU architecture"]
    end

    subgraph "Used by"
        direction TB
        DIS["Disassembler\n(instruction formatting)"]
        EXP["Log exporter\n(LogCreator)"]
        UI["Main grid\n(column display)"]
        STEP["Auto-stepper\n(AutoStepper65816)"]
    end

    F --> DIS
    F --> EXP
    P --> EXP
    M --> DIS
    X --> DIS
    DB --> DIS
    DP --> DIS
    F --> UI
    P --> UI
    F --> STEP
    M --> STEP
    X --> STEP
```

Sources: [Diz.Core/model/snes/Data.cs:88-93](), [Diz.Core/util/RomUtil.cs:203-249](), [Diz.Core/util/RomUtil.cs:324-336]()

---

### `FlagType` — What a Byte Represents

`FlagType` is the primary annotation on each byte. It determines how the disassembler interprets and formats the byte and how many bytes form one logical unit.

| `FlagType` Value | Assembly Label | Byte Width | Meaning |
|-----------------|---------------|-----------|---------|
| `Unreached` | `UNREACH` | 1 | Not yet analyzed |
| `Opcode` | `CODE` | 1 | First byte of a 65816 instruction |
| `Operand` | `LOOSE_OP` | 1 | Continuation byte of an instruction |
| `Data8Bit` | `DATA8` | 1 | 8-bit data |
| `Data16Bit` | `DATA16` | 2 | 16-bit data |
| `Data24Bit` | `DATA24` | 3 | 24-bit data |
| `Data32Bit` | `DATA32` | 4 | 32-bit data |
| `Pointer16Bit` | `PTR16` | 2 | 16-bit pointer |
| `Pointer24Bit` | `PTR24` | 3 | 24-bit pointer |
| `Pointer32Bit` | `PTR32` | 4 | 32-bit pointer |
| `Text` | `TEXT` | 1 | ASCII or Shift-JIS character data |
| `Graphics` | `GFX` | 1 | Tile / sprite data |
| `Music` | `MUSIC` | 1 | Audio data |
| `Empty` | `EMPTY` | 1 | Confirmed padding / filler |

The byte width for a flag determines how many consecutive bytes are grouped in one output line during assembly export. The utility methods `RomUtil.TypeToLabel` and `RomUtil.GetByteLengthForFlag` ([Diz.Core/util/RomUtil.cs:202-249]()) implement these mappings.

Sources: [Diz.Core/util/RomUtil.cs:202-249]()

---

### `InOutPoint` — Control Flow Markers

`InOutPoint` is a bit-flag enum that marks each byte's role as a control flow entry or exit point. Multiple flags may be set simultaneously.

| Flag | Display Char | Meaning |
|------|-------------|---------|
| `InPoint` | `>` | Execution can enter this byte from a branch or call |
| `OutPoint` | `<` | Execution leaves via a branch or call from this byte |
| `EndPoint` | `X` | Execution terminates here (e.g. `RTS`, `RTI`, `BRK`) |
| `ReadPoint` | `*` | This address is read as a data reference |

These flags are set by the CPU module's `MarkInOutPoints` logic during auto-stepping and trace log import. The `RomUtil.PointToString` method ([Diz.Core/util/RomUtil.cs:324-336]()) converts the combination into the three-character string shown in the WinForms grid's flag column.

Sources: [Diz.Core/util/RomUtil.cs:324-336]()

---

### CPU State Fields

Four fields on `RomByte` record the 65816 CPU register state that was active when the byte was last analyzed. This state is required to correctly decode instruction operand widths.

| Field | 65816 Register | Size | Effect on Disassembly |
|-------|---------------|------|----------------------|
| `MFlag` | `P.M` | 1 bit | `true` = 8-bit accumulator; `false` = 16-bit accumulator |
| `XFlag` | `P.X` | 1 bit | `true` = 8-bit index registers; `false` = 16-bit index registers |
| `DataBank` | `DB` | 8 bits | High byte applied to 16-bit data addresses |
| `DirectPage` | `D` | 16 bits | Base address added for direct-page addressing |

`MFlag` and `XFlag` are toggled by `SEP`/`REP` instructions. The disassembler reads these per-byte to determine the effective length of each instruction. `DataBank` and `DirectPage` are used when computing intermediate/effective addresses for display.

Sources: [Diz.Core/model/snes/Data.cs:88-93]()

---

## Comments

Comments are stored in `Data.Comments` ([Diz.Core/model/snes/Data.cs:48-52]()) as a `SortedDictionary<int, string>` keyed by **SNES address**. Sorting by SNES address keeps the collection ordered for serialization.

Two retrieval methods exist on `Data`:

- `GetComment(int snesAddress)` — returns only the explicit comment string, or `null`.
- `GetCommentText(int snesAddress)` — returns the explicit comment if present; otherwise falls back to the comment attached to any label at the same address.

Comments are modified via `AddComment(int i, string v, bool overwrite)` ([Diz.Core/model/snes/Data.cs:111-124]()). Passing `null` for `v` removes the comment.

Sources: [Diz.Core/model/snes/Data.cs:48-52](), [Diz.Core/model/snes/Data.cs:94-124]()

---

## Regions

Regions partition the SNES address space into named sections. They are stored as `ObservableCollection<IRegion>` on `Data.Regions`. The concrete implementation is the `Region` class ([Diz.Core/model/snes/Data.cs:246-292]()).

| `Region` Field | Type | Description |
|---------------|------|-------------|
| `StartSnesAddress` | `int` | Inclusive start of the region (SNES address) |
| `EndSnesAddress` | `int` | Exclusive end of the region (SNES address) |
| `RegionName` | `string` | Human-readable name for the region |
| `ContextToApply` | `string` | Assembler context string injected at region boundaries in export |
| `Priority` | `int` | Higher values win when regions overlap |
| `ExportSeparateFile` | `bool` | If `true`, the exporter outputs this region to a separate `.asm` file |

`Data.GetRegion(int snesAddress)` ([Diz.Core/model/snes/Data.cs:235-241]()) returns the highest-priority `IRegion` that contains a given SNES address, or `null` if none applies.

Sources: [Diz.Core/model/snes/Data.cs:246-292](), [Diz.Core/model/snes/Data.cs:235-241](), [Diz.Core.Interfaces/OtherInterfaces.cs:5-12]()

---

## Address Conversion Utilities

`Data` provides two address-conversion methods that delegate to `RomUtil` ([Diz.Core/util/RomUtil.cs:63-178]()):

- `ConvertPCtoSnes(int offset)` — converts a PC (ROM file) offset to a 24-bit SNES address using the project's `RomMapMode` and `RomSpeed`.
- `ConvertSnesToPc(int address)` — converts a SNES address to a PC offset; returns `-1` for addresses with no ROM backing (WRAM, I/O registers, SRAM).

These are used throughout the codebase whenever a label, comment, or instruction reference needs to cross between the two address spaces.

For the full mapping-mode conversion logic and WRAM mirroring details, see [SNES Memory Map and Address Conversion](#3.1).

Sources: [Diz.Core/model/snes/Data.cs:175-183](), [Diz.Core/util/RomUtil.cs:63-149]()

---

## Data Lifecycle Summary

**Figure 3 — How `Data` is populated across the project lifecycle**

```mermaid
flowchart TD
    subgraph "ROM Import"
        A["SnesProjectFactoryFromRomImportSettings.Read()"]
        B["RomBytes.CreateRomBytesFromRom()"]
        C["RomUtil.GenerateHeaderFlags()"]
        A --> B
        A --> C
    end

    subgraph "Trace Log Import"
        D["BsnesTraceLogImporter"]
        E["Sets TypeFlag, DataBank,\nDirectPage, MFlag, XFlag\nper RomByte"]
        D --> E
    end

    subgraph "User Editing"
        F["WinForms main grid"]
        G["Sets TypeFlag, Comments,\nLabels via IProjectController"]
        F --> G
    end

    subgraph "Data object"
        H["Data\n(IData)"]
        I["RomBytes\n(IRomBytes)"]
        J["Comments\n(SortedDictionary)"]
        K["Labels\n(LabelsServiceWithTemp)"]
        L["Regions\n(ObservableCollection)"]
        H --> I
        H --> J
        H --> K
        H --> L
    end

    B --> I
    C --> I
    E --> I
    G --> I
    G --> J
    G --> K

    subgraph "Consumers"
        M["LogCreator\n(Assembly export)"]
        N["SnesApi\n(CPU disassembly)"]
        O["XML Serializer\n(ProjectXmlSerializer)"]
    end

    H --> M
    H --> N
    H --> O
```

Sources: [Diz.Core/model/snes/Data.cs:81-89](), [Diz.Core/model/RomBytes.cs:143-161](), [Diz.Core/util/RomUtil.cs:385-425]()

---

# Page: SNES Memory Map and Address Conversion

# SNES Memory Map and Address Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core/model/RomBytes.cs](Diz.Core/model/RomBytes.cs)
- [Diz.Core/util/RomUtil.cs](Diz.Core/util/RomUtil.cs)
- [Diz.Cpu.65816/src/CPU65C816.cs](Diz.Cpu.65816/src/CPU65C816.cs)
- [Diz.Cpu.65816/src/Cpu.cs](Diz.Cpu.65816/src/Cpu.cs)
- [Diz.Cpu.65816/src/CpuUtils.cs](Diz.Cpu.65816/src/CpuUtils.cs)
- [Diz.Cpu.65816/src/SnesData.cs](Diz.Cpu.65816/src/SnesData.cs)

</details>



## Purpose and Scope

This page documents how DiztinGUIsh models the SNES memory architecture, covering the translation between **PC offsets** (linear byte indices into the ROM file) and **SNES addresses** (24-bit addresses as the 65816 CPU sees them). It covers the supported `RomMapMode` values, the conversion formulas for each mode, WRAM and I/O region mirroring, SMC header removal, and map mode auto-detection.

For per-byte annotation flags that are stored alongside addresses, see [3.2](#3.2). For how the CPU disassembly engine uses these conversions when stepping through code, see [4](#4). For how the map mode is selected during initial ROM import, see [7.1](#7.1).

---

## Two Address Spaces

DiztinGUIsh operates in two distinct coordinate systems simultaneously.

| Term | Range | Description |
|---|---|---|
| **PC offset** | `0` … `romSize - 1` | Linear byte index into the headerless ROM file. Used to index `RomBytes`. |
| **SNES address** | `0x000000` … `0xFFFFFF` | 24-bit value as seen by the 65816 CPU. High byte is the bank number; low 16 bits are the in-bank offset. |

Conversion between the two is mode-dependent. Addresses that fall in non-ROM regions (WRAM, I/O registers, SRAM, BW-RAM) return `-1` from the SNES-to-PC direction. The `RomMapMode` and `RomSpeed` stored on `IData` govern all conversions.

Sources: [Diz.Core/util/RomUtil.cs:63-67](), [Diz.Cpu.65816/src/SnesData.cs:161-165]()

---

## ROM Mapping Modes

The `RomMapMode` enum identifies which SNES cartridge memory mapping scheme is active. The `RomSpeed` enum (`FastRom`, `SlowRom`, `Unknown`) determines whether bit 23 (`0x800000`) is set on SNES addresses, placing them in the fast-mirror region.

| `RomMapMode` | Bank Size | Header Offset Constant | Notes |
|---|---|---|---|
| `LoRom` | `0x8000` (32 KB) | `LoromSettingOffset` = `0x7FD5` | Lower-half bank mapping; ROM in upper 32 KB of each bank |
| `HiRom` | `0x10000` (64 KB) | `HiromSettingOffset` = `0xFFD5` | Full 64 KB bank mapping |
| `ExHiRom` | `0x10000` (64 KB) | `ExhiromSettingOffset` = `0x40FFD5` | Extended HiROM; used for ROMs larger than 4 MB |
| `ExLoRom` | `0x8000` (32 KB) | `ExloromSettingOffset` = `0x407FD5` | Extended LoROM variant |
| `Sa1Rom` | `0x8000` (32 KB) | `LoromSettingOffset` | SA-1 co-processor; LoROM-derived layout |
| `ExSa1Rom` | `0x8000` (32 KB) | `LoromSettingOffset` | Extended SA-1 for ROMs > 4 MB |
| `SuperFx` | `0x8000` (32 KB) | `LoromSettingOffset` | SuperFX co-processor; piecewise mapping |
| `SuperMmc` | `0x10000` (64 KB) | `LoromSettingOffset` | Treated as HiROM (partial implementation) |

> **Note:** `RomUtil.GetBankSize()` returns `0x8000` only for `LoRom` and `0x10000` for every other mode. The `// todo` comment in the source acknowledges this is incomplete for some modes.

`RomUtil.GetRomSettingOffset(RomMapMode mode)` maps each mode to its header PC offset constant. Modes not in the explicit switch default to `LoromSettingOffset`.

Sources: [Diz.Core/util/RomUtil.cs:11-14](), [Diz.Core/util/RomUtil.cs:26-29](), [Diz.Core/util/RomUtil.cs:312-322]()

---

## PC-to-SNES Conversion

`RomUtil.ConvertPCtoSnes(int offset, RomMapMode romMapMode, RomSpeed romSpeed)` converts a linear ROM file offset to its 24-bit SNES bus address.

[Diz.Core/util/RomUtil.cs:151-178]()

| Mode | Core Formula | FastRom / Address Adjustment |
|---|---|---|
| `LoRom` | `((offset & 0x3F8000) << 1) \| 0x8000 \| (offset & 0x7FFF)` | If FastRom or result ≥ `0x7E0000`: set bit 23 (`\| 0x800000`) |
| `HiRom` | `offset \| 0x400000` | If FastRom or result ≥ `0x7E0000`: set bit 23 |
| `ExHiRom` (offset < `0x40000`) | `offset \| 0xC00000` | None |
| `ExHiRom` (offset ≥ `0x40000`) | `offset` with WRAM clip | None |
| `ExSa1Rom` (offset ≥ `0x400000`) | `offset + 0x800000` | None |
| All others (fallback) | LoROM formula; if result ≥ `0x400000`, add `0x400000` | None |

`SnesApi.ConvertPCtoSnes()` is the instance-level wrapper that pulls `RomMapMode` and `RomSpeed` from the attached `IData`:

[Diz.Cpu.65816/src/SnesData.cs:161-162]()

---

## SNES-to-PC Conversion

`RomUtil.ConvertSnesToPc(int address, RomMapMode mode, int size)` converts a 24-bit SNES address to a ROM file offset, returning `-1` for non-ROM addresses.

[Diz.Core/util/RomUtil.cs:63-149]()

### Global Exclusions (All Modes)

Two checks reject addresses before the per-mode switch:

| Condition | Excluded Region | Reason |
|---|---|---|
| `(address & 0xFE0000) == 0x7E0000` | Banks `$7E`–`$7F` | Primary WRAM |
| `(address & 0x400000) == 0` AND `(address & 0x8000) == 0` | Low halves of banks `$00`–`$3F` and `$80`–`$BF` | WRAM mirror and I/O registers |

### Per-Mode Formulas

| Mode | Additional Exclusion | Formula |
|---|---|---|
| `LoRom` | SRAM: `(addr & 0x700000) == 0x700000` and `(addr & 0x8000) == 0` | `((addr & 0x7F0000) >> 1) \| (addr & 0x7FFF)` |
| `HiRom` | None | `addr & 0x3FFFFF` |
| `SuperMmc` | None | `addr & 0x3FFFFF` (same as HiROM) |
| `ExHiRom` | None | `((~addr & 0x800000) >> 1) \| (addr & 0x3FFFFF)` |
| `ExLoRom` | SRAM: same as LoROM | `(((addr ^ 0x800000) & 0xFF0000) >> 1) \| (addr & 0x7FFF)` |
| `Sa1Rom` / `ExSa1Rom` | BW-RAM: `0x400000`–`0x7FFFFF` | Piecewise; see [Diz.Core/util/RomUtil.cs:98-113]() |
| `SuperFx` | BW-RAM: `0x600000`–`0x7FFFFF` | Piecewise; see [Diz.Core/util/RomUtil.cs:115-131]() |

After computing the raw PC offset, `UnmirroredOffset(offset, size)` is applied to fold results back within the valid ROM window.

Sources: [Diz.Core/util/RomUtil.cs:63-149]()

---

## UnmirroredOffset

`RomUtil.UnmirroredOffset(int offset, int size)` handles ROM images whose byte count is not a power of two. The SNES hardware tiles such ROMs in a specific pattern.

[Diz.Core/util/RomUtil.cs:180-200]()

Algorithm:
1. If `offset < size`, return immediately (fast path for the common case).
2. Find the smallest power-of-two `repeatSize` (≥ `0x8000`) that is ≥ `size`.
3. Set `repeatedOffset = offset % repeatSize`.
4. If `repeatedOffset < size`, return it (handles exact power-of-two sizes).
5. For non-power-of-two sizes: find the size of the "smaller section" and subtract it repeatedly until `repeatedOffset < size`.

Sources: [Diz.Core/util/RomUtil.cs:180-200]()

---

## Address Conversion – Call Chain

**Figure: Address Conversion – Natural Language to Code Entities**

```mermaid
graph LR
    subgraph "Callers"
        Cpu65C816Step["Cpu65C816.Step()"]
        Cpu65C816IA["Cpu65C816.GetIntermediateAddress()"]
        LogCreator["LogCreator (assembly export)"]
        TraceImport["BsnesTraceLogImporter"]
    end

    subgraph "SnesData.cs (Diz.Cpu._65816)"
        SnesApiPC["SnesApi.ConvertPCtoSnes()"]
        SnesApiSnes["SnesApi.ConvertSnesToPc()"]
        SnesApiBank["SnesApi.GetBankSize()"]
    end

    subgraph "RomUtil.cs (Diz.Core.util)"
        RU_PC["ConvertPCtoSnes(offset, mapMode, speed)"]
        RU_Snes["ConvertSnesToPc(address, mapMode, size)"]
        RU_Raw["ConvertSnesToPcRaw()"]
        RU_Unmirror["UnmirroredOffset()"]
        RU_BankSize["GetBankSize(RomMapMode)"]
    end

    Cpu65C816Step -->|"uses"| SnesApiSnes
    Cpu65C816IA -->|"uses"| SnesApiPC
    Cpu65C816IA -->|"uses"| SnesApiSnes
    LogCreator -->|"uses"| SnesApiPC
    LogCreator -->|"uses"| SnesApiSnes
    TraceImport -->|"uses"| SnesApiSnes
    SnesApiPC --> RU_PC
    SnesApiSnes --> RU_Snes
    SnesApiBank --> RU_BankSize
    RU_Snes --> RU_Raw
    RU_Raw --> RU_Unmirror
```

Sources: [Diz.Core/util/RomUtil.cs:63-200](), [Diz.Cpu.65816/src/SnesData.cs:161-165](), [Diz.Cpu.65816/src/CPU65C816.cs:27-46]()

---

## WRAM Mirroring

WRAM (Working RAM) appears at multiple locations in the SNES bus. DiztinGUIsh tracks two distinct mirror regions.

### Primary WRAM

Banks `$7E`–`$7F`, addresses `$7E0000`–`$7FFFFF` (128 KB total). This is the canonical WRAM region. `ConvertSnesToPcRaw` excludes it with the check `(address & 0xFE0000) == 0x7E0000`.

### Low-Page WRAM Mirror

The first 8 KB of WRAM (`$0000`–`$1FFF`) is mirrored into the low addresses of banks `$00`–`$3F` and `$80`–`$BF`. These are non-ROM regions; `ConvertSnesToPcRaw` excludes them via the general low-half check.

### WRAM Helper Functions in RomUtil

| Function | Input | Output |
|---|---|---|
| `GetWramAddressFromSnesAddress(snesAddress)` | Any SNES address | 17-bit WRAM offset (`0x0000`–`0x1FFFF`), or `-1` if not WRAM |
| `GetSnesAddressFromWramAddress(wramAddress)` | 17-bit WRAM offset | Canonical SNES address (`0x7E0000 + wramAddress`), or `-1` if out of range |
| `NormalizeSnesWramAddress(snesAddress)` | Any SNES address | Canonical `$7Exxxx` form if WRAM-mapped, else original address |
| `AreSnesAddressesSameMirroredWramAddresses(a, b)` | Two SNES addresses | `true` if both map to the same WRAM offset |

Sources: [Diz.Core/util/RomUtil.cs:479-556]()

**Figure: WRAM Region Mapping**

```mermaid
graph TD
    PrimaryWRAM["Banks 7E-7F\n0x7E0000 - 0x7FFFFF\n(128 KB, primary WRAM)"]
    MirrorLow["Banks 00-3F and 80-BF\nAddresses 0x0000 - 0x1FFF per bank\n(8 KB low-page mirror)"]
    WramSpace["WRAM Offset Space\n0x0000 - 0x1FFFF"]
    SNESCanon["Canonical SNES WRAM Address\n0x7E0000 - 0x7FFFFF"]

    PrimaryWRAM -->|"GetWramAddressFromSnesAddress()"| WramSpace
    MirrorLow -->|"GetWramAddressFromSnesAddress()"| WramSpace
    WramSpace -->|"GetSnesAddressFromWramAddress()"| SNESCanon
```

Sources: [Diz.Core/util/RomUtil.cs:479-556]()

---

## I/O Region Mirroring

In banks `$00`–`$3F` and `$80`–`$BF`, the address range `$0000`–`$7FFF` contains both the WRAM mirror (at `$0000`–`$1FFF`) and hardware I/O registers (at `$2000`–`$7FFF`). These addresses are mirrors of each other across the two bank ranges.

`RomUtil.GetUnmirroredIoRegionFromBank(int snesAddress)` extracts the `$0000`–`$7FFF` offset for any address in those bank ranges, returning `-1` for addresses outside this region:

[Diz.Core/util/RomUtil.cs:566-585]()

`RomUtil.AreSnesAddressesSameMirroredIoRegion(int, int)` returns `true` if two SNES addresses refer to the same I/O register offset across bank mirrors:

[Diz.Core/util/RomUtil.cs:558-564]()

`RomUtil.AreLabelsSameMirror(int snesAddress, int labelAddress)` is the top-level predicate used by label lookup code in `Cpu65C816`. It first checks whether the low 16 bits differ (fast exit), then checks both WRAM and I/O mirrors:

[Diz.Core/util/RomUtil.cs:524-547]()

This function is called in `Cpu65C816.SearchForMirroredLabel()` and `Cpu65C816.GetUnmirroredLabelNameAndDisplacement()` during assembly text export to match labels defined at one mirror to instructions that reference another.

Sources: [Diz.Core/util/RomUtil.cs:524-585](), [Diz.Cpu.65816/src/CPU65C816.cs:657-792]()

---

## SMC Header Removal

ROM files in `.smc` format often include a 512-byte (`0x200`) header before the actual ROM data. `RomUtil.ReadRomFileBytes(string filename)` calls the private `RemoveSmcHeader(byte[])` to strip this before constructing `RomBytes`:

[Diz.Core/util/RomUtil.cs:356-383]()

| Condition on raw file length | Action |
|---|---|
| `(length & 0x3FF) == 0x200` | Header present; skip first `0x200` bytes |
| `(length & 0x3FF) == 0` | No header; use file as-is |
| `(length & 0x3FF)` is any other value | Throw `InvalidDataException` ("unusual size") |
| Cleaned ROM < `0x8000` bytes | Throw `InvalidDataException` ("too small") |

All subsequent PC offset arithmetic operates on the stripped bytes. The `RomBytes` collection is 0-indexed from the first post-header byte.

Sources: [Diz.Core/util/RomUtil.cs:356-383]()

---

## Map Mode Auto-Detection

`RomUtil.DetectRomMapMode(IReadOnlyList<byte> romBytes, out bool detectedValidRomMapType)` inspects header bytes at the known offsets to infer the map mode:

[Diz.Core/util/RomUtil.cs:251-284]()

| Priority | Check | Result |
|---|---|---|
| 1 | `romBytes[LoromSettingOffset] & 0xEF == 0x23` | `Sa1Rom` (or `ExSa1Rom` if ROM > 4 MB) |
| 2 | `romBytes[LoromSettingOffset] & 0xEC == 0x20` | `SuperFx` or `LoRom` (based on chip type byte) |
| 3 | `romBytes[HiromSettingOffset] & 0xEF == 0x21` | `HiRom` |
| 4 | `romBytes[HiromSettingOffset] & 0xE7 == 0x22` | `SuperMmc` |
| 5 | `romBytes[ExhiromSettingOffset] & 0xEF == 0x25` | `ExHiRom` |
| Fallback | None matched | `LoRom`, sets `detectedValidRomMapType = false` |

A secondary method, `RomUtil.DetectRomMapModeBustedGames(...)`, handles ROMs with known corrupt headers (e.g., Contra III, which overflowed its cartridge title into the map mode byte):

[Diz.Core/util/RomUtil.cs:286-310]()

`RomUtil.GetRomSpeed(RomMapMode, IReadOnlyList<byte>)` reads bit 4 of the mode byte at the header offset to determine `FastRom` vs `SlowRom`:

[Diz.Core/util/RomUtil.cs:32-38]()

Sources: [Diz.Core/util/RomUtil.cs:251-322]()

---

## ROM Header Flags

`RomUtil.GenerateHeaderFlags(int romSettingsOffset, IReadOnlyList<byte> romBytes)` produces a `Dictionary<int, FlagType>` keyed by PC offset, pre-annotating the header region with meaningful `FlagType` values on first import:

[Diz.Core/util/RomUtil.cs:385-425]()

| Header Region | Size | `FlagType` Assigned |
|---|---|---|
| Cartridge title (Shift-JIS encoded) | `0x15` bytes | `Text` |
| Map mode, ROM type, ROM/SRAM size, country, developer ID, version | 7 bytes | `Data8Bit` |
| Checksum complement + checksum | 4 bytes | `Data16Bit` |
| CPU vector table (16 entries × 2 bytes) | `0x20` bytes | `Pointer16Bit` |
| Extended header (maker code, game code; when byte at `romSettingsOffset+5` == `0x33`) | 6 bytes text + 10 bytes data | `Text` / `Data8Bit` |

The `romSettingsOffset` argument is obtained from `RomUtil.GetRomSettingOffset(mode)`, giving the PC offset of the map mode byte (not the SNES address).

Sources: [Diz.Core/util/RomUtil.cs:385-427]()

---

## Code Entity Map

**Figure: RomUtil and SnesApi – Full Address Utility Surface**

```mermaid
graph TD
    subgraph "ISnesAddressConverter (interface)"
        IConvPC["ConvertPCtoSnes(int offset)"]
        IConvSnes["ConvertSnesToPc(int address)"]
    end

    subgraph "SnesApi in SnesData.cs"
        SA_ConvPC["ConvertPCtoSnes()"]
        SA_ConvSnes["ConvertSnesToPc()"]
        SA_GetBank["GetBankSize()"]
        SA_GetNumBanks["GetNumberOfBanks()"]
        SA_GetBankName["GetBankName(int bankIndex)"]
    end

    subgraph "RomUtil in RomUtil.cs"
        RU_PCtoSnes["ConvertPCtoSnes(offset,mapMode,speed)"]
        RU_SnesToPC["ConvertSnesToPc(address,mapMode,size)"]
        RU_SnesToPCRaw["ConvertSnesToPcRaw() (private)"]
        RU_Unmirror["UnmirroredOffset(offset,size)"]
        RU_GetBankSize["GetBankSize(RomMapMode)"]
        RU_GetSettingOff["GetRomSettingOffset(RomMapMode)"]
        RU_DetectMode["DetectRomMapMode(bytes)"]
        RU_DetectBusted["DetectRomMapModeBustedGames()"]
        RU_GetSpeed["GetRomSpeed(mode,bytes)"]
        RU_ReadRom["ReadRomFileBytes(filename)"]
        RU_GenHdrFlags["GenerateHeaderFlags(offset,bytes)"]
        RU_WramFrom["GetWramAddressFromSnesAddress()"]
        RU_WramTo["GetSnesAddressFromWramAddress()"]
        RU_NormWram["NormalizeSnesWramAddress()"]
        RU_SameMirror["AreLabelsSameMirror(a,b)"]
    end

    SA_ConvPC -->|"delegates"| RU_PCtoSnes
    SA_ConvSnes -->|"delegates"| RU_SnesToPC
    SA_GetBank -->|"delegates"| RU_GetBankSize
    SA_ConvPC -->|"implements"| IConvPC
    SA_ConvSnes -->|"implements"| IConvSnes
    RU_SnesToPC -->|"calls"| RU_SnesToPCRaw
    RU_SnesToPCRaw -->|"calls"| RU_Unmirror
    RU_SameMirror -->|"calls"| RU_WramFrom
    RU_NormWram -->|"calls"| RU_WramFrom
    RU_NormWram -->|"calls"| RU_WramTo
```

Sources: [Diz.Core/util/RomUtil.cs:1-620](), [Diz.Cpu.65816/src/SnesData.cs:90-170]()

---

# Page: ROM Byte Flags and Metadata

# ROM Byte Flags and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core/model/RomBytes.cs](Diz.Core/model/RomBytes.cs)
- [Diz.Core/util/RomUtil.cs](Diz.Core/util/RomUtil.cs)
- [Diz.Cpu.65816/src/CPU65C816.cs](Diz.Cpu.65816/src/CPU65C816.cs)
- [Diz.Cpu.65816/src/Cpu.cs](Diz.Cpu.65816/src/Cpu.cs)
- [Diz.Cpu.65816/src/CpuUtils.cs](Diz.Cpu.65816/src/CpuUtils.cs)
- [Diz.Cpu.65816/src/SampleRomData.cs](Diz.Cpu.65816/src/SampleRomData.cs)
- [Diz.Cpu.65816/src/SnesData.cs](Diz.Cpu.65816/src/SnesData.cs)
- [Diz.Test/Tests/LogCreatorTests/LogCreator.cs](Diz.Test/Tests/LogCreatorTests/LogCreator.cs)
- [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs](Diz.Test/Tests/RomInterfaceTests/AccessTests.cs)
- [Diz.Test/Tests/SerializationTests/RomByteTests.cs](Diz.Test/Tests/SerializationTests/RomByteTests.cs)

</details>



This page describes the per-byte annotation system that is the foundation of DiztinGUIsh's disassembly. Every byte in a loaded ROM is wrapped in a `RomByte` object that carries not just the raw byte value but a set of metadata fields that classify what that byte is, how control flow passes through it, and what CPU register state was active when it was executed.

For context on the overall data model that holds these bytes, see page [3](). For the address conversion logic that maps ROM offsets to SNES addresses, see page [3.1](). For how the 65816 CPU module reads and writes these flags during disassembly stepping, see page [4]().

---

## The `RomByte` Object

Each element in the `RomBytes` collection is a `RomByte` instance. Together they form a parallel array over the raw ROM data: index `i` in `RomBytes` corresponds to PC offset `i` in the ROM file.

**Fields on `RomByte`:**

| Field | Type | Description |
|---|---|---|
| `Rom` | `byte` | The raw ROM byte value. |
| `TypeFlag` | `FlagType` | Classification of what this byte represents (opcode, data, pointer, etc.). |
| `Point` | `InOutPoint` | Bit flags indicating control-flow entry/exit points. |
| `MFlag` | `bool` | State of the 65816 M flag (accumulator width) when this byte was active. |
| `XFlag` | `bool` | State of the 65816 X flag (index register width) when this byte was active. |
| `DataBank` | `byte` | Value of the 65816 Data Bank Register (DBR) when this byte was active. |
| `DirectPage` | `ushort` | Value of the 65816 Direct Page Register (D) when this byte was active. |
| `Arch` | `Architecture` | Which CPU architecture governs this byte (65C816, SPC700, SuperFX). |

Sources: [Diz.Test/Tests/SerializationTests/RomByteTests.cs:13-26](), [Diz.Cpu.65816/src/SnesData.cs:136-159]()

---

## `FlagType` Enum

`FlagType` is the primary classification for each ROM byte. It tells the disassembler and log writer what kind of output to generate for this byte.

**Complete `FlagType` values and their assembly labels:**

| `FlagType` | Label string | Byte width | Meaning |
|---|---|---|---|
| `Unreached` | `UNREACH` | 1 | Not yet analyzed; unknown content. |
| `Opcode` | `CODE` | 1 | The opcode byte of a CPU instruction. |
| `Operand` | `LOOSE_OP` | 1 | A subsequent byte of a multi-byte instruction. |
| `Data8Bit` | `DATA8` | 1 | Raw 8-bit data (`.db` in output). |
| `Data16Bit` | `DATA16` | 2 | Raw 16-bit little-endian data (`.dw`). |
| `Data24Bit` | `DATA24` | 3 | Raw 24-bit little-endian data (`.dl`). |
| `Data32Bit` | `DATA32` | 4 | Raw 32-bit little-endian data (`.dd`). |
| `Pointer16Bit` | `PTR16` | 2 | 16-bit pointer to a SNES address. |
| `Pointer24Bit` | `PTR24` | 3 | 24-bit pointer to a SNES address. |
| `Pointer32Bit` | `PTR32` | 4 | 32-bit pointer to a SNES address. |
| `Text` | `TEXT` | 1 | Character data (`.db` with text semantics). |
| `Graphics` | `GFX` | 1 | Tile/sprite graphics data. |
| `Music` | `MUSIC` | 1 | Audio/SPC data. |
| `Empty` | `EMPTY` | 1 | Padding or unused space. |

The `Label string` column is produced by `RomUtil.TypeToLabel` and appears in the `%type%` column of the assembly log output. The `Byte width` column drives grouping: multi-byte types require that the flag be repeated across consecutive bytes to form a coherent group.

Sources: [Diz.Core/util/RomUtil.cs:203-248]()

---

## `FlagType` in the Data Model

**FlagType and RomByte field relationships:**

```mermaid
classDiagram
    class RomByte {
        +byte Rom
        +FlagType TypeFlag
        +InOutPoint Point
        +bool MFlag
        +bool XFlag
        +byte DataBank
        +ushort DirectPage
        +Architecture Arch
    }

    class FlagType {
        <<enumeration>>
        Unreached
        Opcode
        Operand
        Data8Bit
        Data16Bit
        Data24Bit
        Data32Bit
        Pointer16Bit
        Pointer24Bit
        Pointer32Bit
        Text
        Graphics
        Music
        Empty
    }

    class InOutPoint {
        <<flags enumeration>>
        None
        InPoint
        OutPoint
        EndPoint
        ReadPoint
    }

    RomByte --> FlagType : "TypeFlag"
    RomByte --> InOutPoint : "Point"
```

Sources: [Diz.Cpu.65816/src/SnesData.cs:136-159](), [Diz.Core/util/RomUtil.cs:203-248]()

---

## `InOutPoint` Bit Flags

`InOutPoint` is a bit-flag enum stored in the `Point` field of each `RomByte`. Unlike `TypeFlag` (which is exclusive), multiple `InOutPoint` flags can be combined on a single byte using bitwise OR.

| Flag | Character | Meaning |
|---|---|---|
| `None` | `  ` | No control-flow annotation. |
| `InPoint` | `>` | Control flow arrives here (branch target, jump target, subroutine entry). |
| `OutPoint` | `<` | Control flow departs from here (branch instruction, jump, call). |
| `EndPoint` | `X` | Execution terminates here (RTI, RTS, RTL, JMP, JML, BRA, BRL, STP). |
| `ReadPoint` | `*` | This byte's intermediate address is read/written by a nearby instruction. |

The `PointToString` method in `RomUtil` converts these to the display string shown in the main window's in/out column. Priority order for the leading character is: `EndPoint` > `OutPoint` > `(space)`. The `ReadPoint` and `InPoint` characters are appended independently.

Sources: [Diz.Core/util/RomUtil.cs:324-336]()

---

## `InOutPoint` Assignment Logic

`InOutPoint` flags are set by `Cpu65C816.MarkInOutPoints`, which calls `CalculateInOutPointsFromOffset` and then writes the results via `data.SetInOutPoint`. The assignments are OR-ed into existing data, never replacing it.

**Rules applied per opcode:**

| Condition | Flag set on offset | Flag set on IA |
|---|---|---|
| RTI / JMP / JML / RTS / RTL / BRA / BRL / STP | `EndPoint` | — |
| JMP / JML / BRA / BRL / JSR / JSL / all conditional branches | `OutPoint` | `InPoint` |
| Read/write/math instructions (various bit patterns) | — | `ReadPoint` |

The IA (intermediate address) refers to the effective SNES address the instruction resolves to. For branches, this is the branch target. For `JSR`/`JSL`, it is the called subroutine. For data instructions, it is the effective memory address being accessed.

Sources: [Diz.Cpu.65816/src/CPU65C816.cs:49-100](), [Diz.Cpu.65816/src/CPU65C816.cs:440-448]()

---

## CPU State Fields: M, X, DataBank, DirectPage

The four fields `MFlag`, `XFlag`, `DataBank`, and `DirectPage` record a snapshot of the 65816 processor state at the time that byte was active. This information is essential for:

1. **Correct instruction length**: the 65816's `M` flag determines whether accumulator instructions use 1 or 2 operand bytes; the `X` flag does the same for index register instructions. Without these flags, `GetInstructionLength` cannot reliably determine where one instruction ends and the next begins.

2. **Intermediate address calculation**: `DataBank` is used to form 24-bit addresses from 16-bit operands in `Address`-mode instructions. `DirectPage` is used to resolve direct-page addressing modes to their effective SNES addresses.

3. **Assembly output expression generation**: When the `D` register is known and a direct-page instruction targets a labeled address, the log writer can emit an arithmetic expression (e.g. `player_health-$100`) that assembles to the correct byte value.

**Accessor methods on `SnesApi`:**

| Method | Reads/writes field |
|---|---|
| `GetFlag(i)` / `SetFlag(i, flag)` | `RomBytes[i].TypeFlag` |
| `GetInOutPoint(i)` / `SetInOutPoint(i, point)` | `RomBytes[i].Point` |
| `GetMFlag(i)` / `SetMFlag(i, m)` | `RomBytes[i].MFlag` |
| `GetXFlag(i)` / `SetXFlag(i, x)` | `RomBytes[i].XFlag` |
| `GetDataBank(i)` / `SetDataBank(i, db)` | `RomBytes[i].DataBank` |
| `GetDirectPage(i)` / `SetDirectPage(i, dp)` | `RomBytes[i].DirectPage` |
| `GetMxFlags(i)` / `SetMxFlags(i, mx)` | Both M and X flags packed into one int |

Sources: [Diz.Cpu.65816/src/SnesData.cs:136-159]()

---

## Flag Propagation During Stepping

When `Cpu65C816.MarkAsOpcodeAndOperandsStartingAt` processes an instruction, it iterates over all bytes belonging to that instruction (the opcode byte plus its operands) and writes the CPU state fields to each byte. This means every operand byte carries the same `DataBank`, `DirectPage`, `MFlag`, and `XFlag` as its opcode byte.

**Step through `MarkAsOpcodeAndOperandsStartingAt`:**

```mermaid
flowchart TD
    A["MarkAsOpcodeAndOperandsStartingAt(offset)"]
    B["Write DataBank, DirectPage, XFlag, MFlag to current byte"]
    C["Set TypeFlag = Opcode (first iteration) or Operand (subsequent)"]
    D["Call GetInstructionLength (only on first byte, after flags are set)"]
    E["Advance to next byte"]
    F["All bytes processed?"]
    G["Return instruction length"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "No" --> B
    F -- "Yes" --> G
```

Note that `GetInstructionLength` is called *after* the M and X flags are written to the opcode byte, because the instruction length depends on those flags.

Sources: [Diz.Cpu.65816/src/CPU65C816.cs:102-142]()

---

## How Flags Drive Disassembly Output

The `FlagType` of the first byte of a group determines what the log writer emits for that group:

- `Opcode`: the full instruction string is generated (mnemonic + operand, e.g. `LDA.W $2116`).
- `Operand`: the byte belongs to the preceding opcode; no separate output line is generated.
- `Data8/16/24/32Bit`: emits `.db`/`.dw`/`.dl`/`.dd` directives grouping bytes up to `DataPerLine`.
- `Pointer16/24/32Bit`: emits a pointer value, potentially replacing the hex value with a label name if one exists at the resolved target address.
- `Text`: emits `.db` with character literals.
- `Graphics`, `Music`, `Empty`: emit `.db` directives with a type-specific comment.
- `Unreached`: emits a placeholder `UNREACH` marker.

**FlagType to assembly directive mapping:**

```mermaid
flowchart LR
    subgraph "FlagType Values"
        OP["Opcode"]
        OPERAND["Operand"]
        D8["Data8Bit"]
        D16["Data16Bit"]
        D24["Data24Bit"]
        D32["Data32Bit"]
        P16["Pointer16Bit"]
        P24["Pointer24Bit"]
        P32["Pointer32Bit"]
        TXT["Text"]
        GFX["Graphics"]
        MUS["Music"]
        EMP["Empty"]
        UNR["Unreached"]
    end

    subgraph "Assembly Output"
        INSTR["Instruction string (e.g. LDA.W)"]
        SKIP["No output (part of preceding opcode)"]
        DB[".db directive"]
        DW[".dw directive"]
        DL[".dl directive"]
        DD[".dd directive"]
        PTR16["Pointer value / label (16-bit)"]
        PTR24["Pointer value / label (24-bit)"]
        PTR32["Pointer value / label (32-bit)"]
        UNREACH["UNREACH marker"]
    end

    OP --> INSTR
    OPERAND --> SKIP
    D8 --> DB
    TXT --> DB
    GFX --> DB
    MUS --> DB
    EMP --> DB
    D16 --> DW
    D24 --> DL
    D32 --> DD
    P16 --> PTR16
    P24 --> PTR24
    P32 --> PTR32
    UNR --> UNREACH
```

Sources: [Diz.Core/util/RomUtil.cs:203-248](), [Diz.Cpu.65816/src/CPU65C816.cs:339-411]()

---

## How Flags Drive Auto-Stepping

`AutoStepSafe` (implemented by `AutoStepper65816`) and `AutoStepHarsh` both use `FlagType` to decide how to advance through the ROM:

- `AutoStepSafe` inspects each byte's `TypeFlag`. When it encounters an `Opcode` byte, it calls `Step` to determine the instruction length and advance past the full instruction. If the instruction is a terminal opcode (`EndPoint`) or if the next byte is already annotated, stepping halts.
- `AutoStepHarsh` ignores `EndPoint` flags and forces sequential stepping regardless of control flow, using the `force` parameter of `Step`.

The `Step` method itself reads `MFlag`, `XFlag`, `DataBank`, and `DirectPage` from the previous instruction's offset (via `GetCpuStateFor`) and copies them to the current instruction's bytes before computing the next offset.

Sources: [Diz.Cpu.65816/src/CPU65C816.cs:27-47](), [Diz.Cpu.65816/src/Cpu.cs:48-61]()

---

## Multi-byte Flag Groups

For `Data16Bit`, `Data24Bit`, `Data32Bit`, `Pointer16Bit`, `Pointer24Bit`, and `Pointer32Bit`, every byte of the group must carry the same `FlagType`. `RomUtil.GetByteLengthForFlag` returns the expected width for each type. The `FixMisalignedFlags` method in `SnesApi` enforces consistency: if a multi-byte type starts at offset `i`, it sets the same flag on offsets `i+1` through `i+width-1`.

Similarly, for an `Opcode` byte at offset `i`, all following operand bytes through `i + GetInstructionLength(i) - 1` must be `Operand`. `FixMisalignedFlags` also repairs these.

Sources: [Diz.Cpu.65816/src/SnesData.cs:485-533](), [Diz.Core/util/RomUtil.cs:225-248]()

---

## Concrete Example

The following is taken from `SnesSampleRomDataFactory` and illustrates typical flag combinations on real instruction bytes:

```
offset 0x00: Rom=0x78, TypeFlag=Opcode,     MFlag=true, XFlag=true, Point=InPoint
offset 0x01: Rom=0xA9, TypeFlag=Opcode,     MFlag=true, XFlag=true
offset 0x02: Rom=0x01, TypeFlag=Operand
offset 0x06: Rom=0x5C, TypeFlag=Opcode,     MFlag=true, XFlag=true, Point=EndPoint
offset 0x07: Rom=0x0A, TypeFlag=Operand
...
offset 0x32: Rom=0x10, TypeFlag=Opcode,     MFlag=true, Point=OutPoint, DataBank=0x80, DirectPage=0x2100
offset 0x33: Rom=0xF4, TypeFlag=Operand,    DataBank=0x80, DirectPage=0x2100
...
offset 0x50: Rom=0x00, TypeFlag=Data16Bit,  Point=ReadPoint, DataBank=0x80, DirectPage=0x2100
offset 0x51: Rom=0x00, TypeFlag=Data16Bit,  DataBank=0x80, DirectPage=0x2100
...
offset 0x5C: Rom=0x44, TypeFlag=Pointer16Bit, Point=ReadPoint, DataBank=0x80, DirectPage=0x2100
offset 0x5D: Rom=0x80, TypeFlag=Pointer16Bit, DataBank=0x80, DirectPage=0x2100
```

The `OutPoint` on offset `0x32` (a `BPL` branch) and the matching `InPoint` on offset `0x00` are set by `MarkInOutPoints`. The `ReadPoint` on the `Data16Bit` group at `0x50` was set because an instruction earlier in the ROM has an intermediate address pointing to it.

Sources: [Diz.Cpu.65816/src/SampleRomData.cs:29-120]()

---

# Page: 65816 CPU Module

# 65816 CPU Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Cpu.65816/src/CPU65C816.cs](Diz.Cpu.65816/src/CPU65C816.cs)
- [Diz.Cpu.65816/src/Cpu.cs](Diz.Cpu.65816/src/Cpu.cs)
- [Diz.Cpu.65816/src/CpuUtils.cs](Diz.Cpu.65816/src/CpuUtils.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)
- [Diz.Cpu.65816/src/SnesData.cs](Diz.Cpu.65816/src/SnesData.cs)

</details>



## Purpose and Scope

This page documents the `Diz.Cpu.65816` project, which provides the 65C816 CPU logic used during SNES ROM disassembly. It covers the abstract `Cpu<TByteSource>` base class, the `Cpu65C816<TByteSource>` concrete implementation, all 65816 addressing modes, instruction length and intermediate address calculation, in/out point marking, the instruction formatting pipeline, both auto-stepping modes, and the `SnesApi` facade that binds the CPU logic to the core data model.

For the per-byte annotation fields (`FlagType`, `InOutPoint`, `MFlag`, `XFlag`, `DataBank`, `DirectPage`) that the CPU reads and writes, see [ROM Byte Flags and Metadata](#3.2). For the label lookup used during operand formatting, see [Label Management](#5). For how this module is wired into the application container, see [Dependency Injection and Service Registration](#10).

---

## Class Hierarchy

The module defines an abstract `Cpu<TByteSource>` base in [`Diz.Cpu.65816/src/Cpu.cs`]() and a concrete `Cpu65C816<TByteSource>` in [`Diz.Cpu.65816/src/CPU65C816.cs`](). `CpuSpc700` and `CpuSuperFx` are declared stubs with no implementation.

**CPU type hierarchy and virtual interface**

```mermaid
classDiagram
    class Cpu_TByteSource["Cpu~TByteSource~"] {
        +Step(data, offset, branch, force, prevOffset) int
        +GetInstructionLength(data, offset) int
        +GetIntermediateAddress(data, offset, resolve) int
        +MarkInOutPoints(data, offset) void
        +CalculateInOutPointsFromOffset(data, offset, out ia, out offset) int
        +GetInstructionStr(data, offset) string
        +GetInstructionData(data, offset) CpuInstructionDataFormatted
        +AutoStepSafe(byteSource, offset) int
        +AutoStepHarsh(byteSource, offset, amount) int
    }
    class Cpu65C816_TByteSource["Cpu65C816~TByteSource~"] {
        +AttemptToUseDirectPageArithmeticInFinalOutput bool
        +AttemptToUnmirrorLabels bool
        +MarkAsOpcodeAndOperandsStartingAt(...) int
    }
    class CpuSpc700_TByteSource["CpuSpc700~TByteSource~"] {
        <<stub>>
    }
    class CpuSuperFx_TByteSource["CpuSuperFx~TByteSource~"] {
        <<stub>>
    }
    Cpu_TByteSource <|-- Cpu65C816_TByteSource
    Cpu_TByteSource <|-- CpuSpc700_TByteSource
    Cpu_TByteSource <|-- CpuSuperFx_TByteSource
```

Sources: [`Diz.Cpu.65816/src/Cpu.cs`](), [`Diz.Cpu.65816/src/CPU65C816.cs:8-22`]()

---

## The `Cpu<TByteSource>` Base Class

All methods are `virtual` with minimal or no-op defaults. `AutoStepHarsh` is the only non-trivial implementation in the base — it calls `byteSource.Step(newOffset, false, true, prevOffset)` in a loop, advancing linearly through `amount` bytes regardless of control flow.

| Method | Default return | Purpose |
|---|---|---|
| `Step` | `offset` (unchanged) | Mark opcode+operands, return next offset |
| `GetInstructionLength` | `1` | Byte count of instruction at offset |
| `GetIntermediateAddress` | `-1` | Compute effective/indirect SNES address |
| `MarkInOutPoints` | no-op | Annotate branch/jump flow points |
| `CalculateInOutPointsFromOffset` | `-1` | Compute `InOutPoint` flags without writing them |
| `GetInstructionStr` | `""` | Formatted instruction text (short form) |
| `GetInstructionData` | empty record | Full `CpuInstructionDataFormatted` |
| `AutoStepSafe` | `offset` | Trace-safe auto-step |
| `AutoStepHarsh` | next offset after N bytes | Force-step N bytes, ignoring control flow |

Sources: [`Diz.Cpu.65816/src/Cpu.cs`]()

---

## `Cpu65C816<TByteSource>`: Type Constraints

The generic parameter `TByteSource` must implement all of the following interfaces. In production, this is always `SnesApi`.

```mermaid
graph LR
    TByteSource["TByteSource (constraint)"]
    TByteSource --> A["IRomByteFlagsGettable"]
    TByteSource --> B["IRomByteFlagsSettable"]
    TByteSource --> C["IRomSize"]
    TByteSource --> D["ISnesAddressConverter"]
    TByteSource --> E["ISteppable"]
    TByteSource --> F["IReadOnlyByteSource"]
    TByteSource --> G["ISnesIntermediateAddress"]
    TByteSource --> H["IInOutPointSettable"]
    TByteSource --> I["IInOutPointGettable"]
    TByteSource --> J["IReadOnlyLabels"]
    TByteSource --> K["ICommentTextProvider"]
    TByteSource --> L["IRegionProvider"]
```

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:8-22`]()

---

## Addressing Modes and Instruction Lengths

All 65816 addressing modes are defined in `Cpu65C816Constants.AddressMode`. Byte lengths are returned by the private `GetInstructionLength(AddressMode)` overload in [`Diz.Cpu.65816/src/CPU65C816.cs:450-487`]().

| Bytes | Addressing Modes |
|---|---|
| 1 | `Implied`, `Accumulator` |
| 2 | `Constant8`, `Immediate8`, `DirectPage`, `DirectPageXIndex`, `DirectPageYIndex`, `DirectPageSIndex`, `DirectPageIndirect`, `DirectPageXIndexIndirect`, `DirectPageIndirectYIndex`, `DirectPageSIndexIndirectYIndex`, `DirectPageLongIndirect`, `DirectPageLongIndirectYIndex`, `Relative8` |
| 3 | `Immediate16`, `Address`, `AddressXIndex`, `AddressYIndex`, `AddressIndirect`, `AddressXIndexIndirect`, `AddressLongIndirect`, `BlockMove`, `Relative16` |
| 4 | `Long`, `LongXIndex` |

Whether an immediate operand is `Immediate8` or `Immediate16` depends on the M and X CPU state flags stored per-byte. This is why `MarkAsOpcodeAndOperandsStartingAt` writes `MFlag` and `XFlag` to a byte **before** calling `GetInstructionLength` — the length result would differ otherwise. See [`Diz.Cpu.65816/src/CPU65C816.cs:129-135`]().

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:450-487`]()

---

## Intermediate Address Calculation

`GetIntermediateAddress(data, offset, resolve)` returns a **SNES address** (not a PC offset). When `resolve` is `true`, Direct Page modes add `GetDirectPage(offset)` into the result.

| Mode Group | Result (`resolve=false`) | Result (`resolve=true`) |
|---|---|---|
| `DirectPage` and variants | 1-byte operand as-is | `DirectPage + operand` |
| `DirectPageSIndex`, `DirectPageSIndexIndirectYIndex` | 1-byte operand | 1-byte operand (same) |
| `Address` / `AddressXIndex` / `AddressYIndex` / `AddressXIndexIndirect` | `(bank << 16) | word operand`; JSR/JMP use current PC bank, others use `DataBank` | same |
| `AddressIndirect`, `AddressLongIndirect` | 2-byte operand | same |
| `Long`, `LongXIndex` | 3-byte operand | same |
| `Relative8` | `(bank << 16) | ((PC+2 + (sbyte)operand) & 0xFFFF)` | same |
| `Relative16` | `(bank << 16) | ((PC+3 + (short)operand) & 0xFFFF)` | same |

Opcodes `0x20` (JSR), `0x4C` (JMP), `0x7C` (JMP X indirect), and `0xFC` (JSR X indirect) use the current instruction's bank rather than the Data Bank register.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:146-241`]()

---

## The `Step` Function

`Step` is the main forward-walk entry point.

```mermaid
flowchart TD
    A["Step(data, offset, branch, force, prevOffset)"]
    A --> B["GetCpuStateFor(offset, prevOffset)\nreturns opcode, dataBank, directPage, xFlag, mFlag"]
    B --> C["MarkAsOpcodeAndOperandsStartingAt(data, offset, ...)"]
    C --> D["MarkInOutPoints(data, offset)"]
    D --> E{"force == true\nOR opcode is not a jump/branch?"}
    E -- "yes" --> F["return offset + length (nextOffset)"]
    E -- "no" --> G["GetIntermediateAddress(data, offset, resolve=true)"]
    G --> H["ConvertSnesToPc(ia)"]
    H --> I{"iaNextOffsetPc >= 0?"}
    I -- "yes" --> J["return iaNextOffsetPc"]
    I -- "no" --> F
```

`GetCpuStateFor` (in [`Diz.Cpu.65816/src/SnesData.cs:701-743`]()) propagates CPU state forward by copying `DataBank`, `DirectPage`, `MFlag`, `XFlag` from `prevOffset` when available. It also handles `REP` (0xC2) and `SEP` (0xE2) inline to update the M/X flags immediately after the instruction at `offset`.

Opcodes that cause a branch/jump to be followed:

| Condition | Opcodes |
|---|---|
| Always followed | `0x4C` JMP, `0x5C` JML, `0x80` BRA, `0x82` BRL |
| Only when `branch=true` | `0x10` BPL, `0x30` BMI, `0x50` BVC, `0x70` BVS, `0x90` BCC, `0xB0` BCS, `0xD0` BNE, `0xF0` BEQ, `0x20` JSR, `0x22` JSL |

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:27-47`](), [`Diz.Cpu.65816/src/SnesData.cs:701-743`]()

---

## `MarkAsOpcodeAndOperandsStartingAt`

For each byte in the instruction at `offsetToMarkAsOpcode` [`Diz.Cpu.65816/src/CPU65C816.cs:102-142`]():

1. Writes the supplied `DataBank`, `DirectPage`, `XFlag`, `MFlag` to that byte's metadata (if non-null).
2. Sets `FlagType.Opcode` on the first byte, then `FlagType.Operand` on all subsequent bytes.
3. Calls `GetInstructionLength` **only after** writing flags to the opcode byte, because M/X flags affect the length result.

Returns the total instruction byte count.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:102-142`]()

---

## `MarkInOutPoints` and `CalculateInOutPointsFromOffset`

`MarkInOutPoints` calls `CalculateInOutPointsFromOffset` then ORs the resulting flags into existing values via `data.SetInOutPoint` — flags are never cleared here.

`CalculateInOutPointsFromOffset` in [`Diz.Cpu.65816/src/CPU65C816.cs:49-100`]() sets:

| Flag | Applied to | Triggering condition |
|---|---|---|
| `ReadPoint` | IA offset | Opcode is a read/write/math instruction (opcode bit patterns `0x04`, `0x0F==0x01`, etc.) and not a jump |
| `EndPoint` | Current offset | RTI (`0x40`), JMP (`0x4C`), JML (`0x5C`), RTS (`0x60`), RTL (`0x6B`), JMP (`0x6C`/`0x7C`), BRA (`0x80`), BRL (`0x82`), STP (`0xDB`), JML (`0xDC`) |
| `OutPoint` | Current offset | Any jump/call/branch opcode with a valid IA |
| `InPoint` | IA offset | Same condition as `OutPoint` |

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:49-100`](), [`Diz.Cpu.65816/src/CPU65C816.cs:440-448`]()

---

## Instruction Formatting Pipeline

`GetInstructionStr` is a shortcut returning `GetInstructionData(...).FullGeneratedText`. `GetInstructionData` builds a `CpuInstructionDataFormatted` record containing `FullGeneratedText`, `OriginalNonOverridenOperand1/2`, and `OverriddenOperand1/2`.

```mermaid
flowchart TD
    A["GetInstructionData(data, offset)"]
    A --> B["GetAddressMode(data, offset)"]
    A --> C["GetInstructionFormatString(data, offset)"]
    A --> D["GetMnemonic(data, offset)"]
    B --> E{"AddressMode?"}
    E -- "BlockMove" --> F["op1 = byte at offset+1\nop2 = byte at offset+2\nnumDigits = 2 each"]
    E -- "Constant8/Immediate8/Immediate16" --> G["op1 = byte or word at offset+1\noverridesAllowed = true"]
    E -- "all others" --> H["FormatOperandAddress(data, offset)"]
    G --> I{"overridesAllowed\nAND special directive in comment?"}
    I -- "yes: text override" --> J["operandFinalStr1 = directive.TextToOverride"]
    I -- "yes: decimal format" --> K["operandFinalStr1 = operandValue.ToString()"]
    I -- "no" --> L["CreateHexStr(operandValue, numDigits)"]
    H --> M["GetFinalLabelExpressionToUse\nOR GetFormattedRawHexIa"]
    F --> N["string.Format(format, mnemonic, op1, op2)"]
    J --> N
    K --> N
    L --> N
    M --> N
    N --> O{"FlagType is Pointer16Bit\nor Pointer24Bit or Pointer32Bit?"}
    O -- "yes" --> P["GetPointerStr(data, offset)\noverrides finalStr"]
    O -- "no" --> Q["CpuInstructionDataFormatted\n(FullGeneratedText, ...)"]
    P --> Q
```

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:243-337`]()

### Mnemonic Size Hints

`GetMnemonic` appends a suffix based on `GetNumBytesToShow(mode)`. `Constant8`, `Relative8`, and `Relative16` modes never get a suffix.

| Bytes shown | Suffix appended |
|---|---|
| 1 | `.B` |
| 2 | `.W` |
| 3 | `.L` |
| other | (none) |

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:794-816`]()

### `FormatOperandAddress` — Priority Order

Used for all modes other than immediate and block-move. Evaluated in order:

1. **Special directive** — if the comment at this SNES address starts with `!!`, `CpuUtils.ParseCommentSpecialDirective` may inject raw text or suppress label lookup.
2. **Label expression** — `GetFinalLabelExpressionToUse`, which handles: direct label match at the IA, mirrored label search via `SearchForMirroredLabel`, Direct Page displacement expressions (`label-$100`), and context-aware label name overrides via `IRegion.ContextMappings`.
3. **Raw hex fallback** — `GetFormattedRawHexIa` prints the intermediate address as a hex constant.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:490-530`]()

### Comment Special Directives (`!!` Syntax)

`CpuUtils.ParseCommentSpecialDirective` in [`Diz.Cpu.65816/src/CpuUtils.cs`]() parses `!!`-prefixed strings from a byte's comment field, returning a `CpuUtils.OperandOverride` record:

| Directive | Effect |
|---|---|
| `!!o <text>` | Replace operand with literal `<text>` verbatim; no validation |
| `!!n` | Suppress label lookup; always print raw hex |
| `!!is` | Mark as `incsrc` region start |
| `!!ie` | Mark as `incsrc` region end |
| `!!fd` | Format the constant operand as decimal instead of hex |

Anything after a `;` in the comment is treated as a trailing comment and stripped before parsing.

Sources: [`Diz.Cpu.65816/src/CpuUtils.cs`]()

### Pointer Table Display

When the current byte has `FlagType.Pointer16Bit`, `Pointer24Bit`, or `Pointer32Bit`, `GetPointerStr` in [`Diz.Cpu.65816/src/CPU65C816.cs:363-411`]() overrides the formatted instruction text:

1. Walks backward to find the start of the contiguous pointer block (`SearchForRomOffsetBoundsOfPointerTableFrom`).
2. At bytes that fall on a stride boundary (every 2/3/4 bytes), shows the label at the IA if one exists, otherwise shows the raw hex pointer value.
3. Returns an empty string `""` (not `null`) for non-first bytes of a multi-byte pointer entry, suppressing any text output for those bytes.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:339-411`]()

---

## Auto-Stepping Modes

### `AutoStepSafe`

Delegates to `AutoStepper65816<TByteSource>` in [`Diz.Cpu.65816/src/CPU65C816.cs:413-418`]():

```csharp
var cmd = new AutoStepper65816<TByteSource>(byteSource);
cmd.Run(offset);
return cmd.Offset;
```

`AutoStepper65816` follows control flow conservatively. It stops when it reaches a terminating opcode (RTS, RTL, RTI, unconditional JMP/JML/BRA/BRL) or revisits already-marked code. Safe for use during interactive disassembly.

### `AutoStepHarsh`

Implemented in `Cpu<TByteSource>` in [`Diz.Cpu.65816/src/Cpu.cs:48-61`]():

```
while newOffset < offset + amount:
    nextOffset = byteSource.Step(newOffset, branch=false, force=true, prevOffset)
    prevOffset = newOffset
    newOffset = nextOffset
```

`force=true` means jumps and branches are never followed — the disassembler advances linearly. Use when the boundary of a known code block is already established.

Sources: [`Diz.Cpu.65816/src/Cpu.cs:48-61`](), [`Diz.Cpu.65816/src/CPU65C816.cs:413-418`]()

---

## The `SnesApi` Class

`SnesApi` (in [`Diz.Cpu.65816/src/SnesData.cs:90-610`]()) is the concrete `TByteSource` used throughout production code. It wraps an `IData` instance and implements `ISnesData`, the full aggregate interface.

**`SnesApi` and its interface hierarchy**

```mermaid
classDiagram
    class ISnesApi_TData["ISnesApi~TData~"] {
        <<interface>>
        +Data : TData
        +CacheVerificationInfoFor(cache) void
    }
    class ISnesData {
        <<interface>>
    }
    class SnesApi {
        +Data : IData
        +GetFlag(i) FlagType
        +SetFlag(i, flag) void
        +GetDataBank(i) int
        +SetDataBank(i, dBank) void
        +GetDirectPage(i) int
        +GetMFlag(i) bool
        +GetXFlag(i) bool
        +ConvertPCtoSnes(offset) int
        +ConvertSnesToPc(address) int
        +Step(offset, branch, force, prevOffset) int
        +AutoStepSafe(offset) int
        +AutoStepHarsh(offset, count) int
        +GetIntermediateAddress(offset, resolve) int
        +GetInstructionStr(offset) string
        +GetInstructionData(offset) CpuInstructionDataFormatted
        +RescanInOutPoints() void
        +FixMisalignedFlags() int
        +NormalizeWramLabels() void
        +FindNextUnreachedBranchPointAfter(...) ValueTuple
        +DetectNextPointerTableFromAddressingModeUsageAfter(...) int
    }
    class IData {
        <<interface>>
    }
    ISnesApi_TData <|-- ISnesData
    ISnesData <|.. SnesApi
    SnesApi --> IData : "wraps Data"
```

Sources: [`Diz.Cpu.65816/src/SnesData.cs:55-97`]()

### `SnesApi` Delegation Table

| Method / Property | Delegates to |
|---|---|
| `GetFlag` / `SetFlag` | `Data.RomBytes[i].TypeFlag` |
| `GetDataBank` / `SetDataBank` | `Data.RomBytes[i].DataBank` |
| `GetDirectPage` / `SetDirectPage` | `Data.RomBytes[i].DirectPage` |
| `GetMFlag` / `SetMFlag` | `Data.RomBytes[i].MFlag` |
| `GetXFlag` / `SetXFlag` | `Data.RomBytes[i].XFlag` |
| `ConvertPCtoSnes` / `ConvertSnesToPc` | `RomUtil` static methods |
| `Step`, `AutoStepSafe`, `AutoStepHarsh` | `CpuDispatcher.Cpu(this, offset)` → `Cpu<SnesApi>` subclass |
| `GetIntermediateAddress` | `CpuDispatcher.Cpu(this, offset).GetIntermediateAddress(...)` |
| `GetInstructionStr` / `GetInstructionData` | `CpuDispatcher.Cpu(this, offset).GetInstructionStr/Data(...)` |
| `GetRomByte` / `GetRomWord` / `GetRomLong` | `Data.GetRomByte/Word/Long(offset)` |
| `Labels` | `Data.Labels` (as `IReadOnlyLabelProvider`) |

Sources: [`Diz.Cpu.65816/src/SnesData.cs:136-247`]()

### SNES-Specific Header Properties

| Property | Formula |
|---|---|
| `RomSettingsOffset` | `RomUtil.GetRomSettingOffset(RomMapMode)` |
| `RomComplementOffset` | `RomSettingsOffset + 0x07` |
| `RomChecksumOffset` | `RomComplementOffset + 2` |
| `CartridgeTitleStartingOffset` | `RomUtil.GetCartridgeTitleStartingRomOffset(RomSettingsOffset)` |
| `CartridgeTitleName` | Reads 21 bytes from `CartridgeTitleStartingOffset` via `RomUtil.GetCartridgeTitleFromBuffer` |
| `RomChecksum` | `GetRomWord(RomChecksumOffset)` |
| `RomComplement` | `GetRomWord(RomComplementOffset)` |

Sources: [`Diz.Cpu.65816/src/SnesData.cs:99-134`]()

---

## `SnesApiExtensions`

Static extension methods on `ISnesApi<IData>` in [`Diz.Cpu.65816/src/SnesData.cs:639-698`]() for bulk-marking a range of bytes:

| Method | Action |
|---|---|
| `MarkTypeFlag(offset, type, count)` | Sets `FlagType` on N bytes; also sets `DataBank` to the byte's own SNES bank for pointer types |
| `MarkDataBank(offset, db, count)` | Sets `DataBank` on N bytes |
| `MarkDirectPage(offset, dp, count)` | Sets `DirectPage` on N bytes |
| `MarkXFlag(offset, x, count)` | Sets `XFlag` on N bytes |
| `MarkMFlag(offset, m, count)` | Sets `MFlag` on N bytes |
| `MarkArchitecture(offset, arch, count)` | Sets `Architecture` on N bytes |
| `SetCartridgeTitle(utf8Title)` | Encodes to Shift-JIS, pads to 21 bytes, writes into ROM header |

Sources: [`Diz.Cpu.65816/src/SnesData.cs:639-698`]()

---

## Navigation Utilities

`SnesApi` exposes two `IMiscNavigable` search methods used by the GUI to help the user locate interesting areas:

**`FindNextUnreachedBranchPointAfter`** — Scans forward or backward from a starting offset looking for unreached bytes that are either:
- Immediately following a conditional branch or JSR/JSL opcode (the "untaken path"), or
- Flagged as `InPoint` with a confirmed `OutPoint` source that jumps to them.

Returns `(unreachedOffsetFound, iaSourceAddress)`.

**`DetectNextPointerTableFromAddressingModeUsageAfter`** — Scans for `Opcode`-marked bytes using `AddressXIndexIndirect` addressing mode (the typical pattern for `JSR (#table,X)`) whose IA is not yet marked as `Pointer16Bit`. Returns the PC offset of the first candidate pointer table found, or `-1`.

Sources: [`Diz.Cpu.65816/src/SnesData.cs:280-459`]()

---

## Utility Operations: `FixMisalignedFlags` and `NormalizeWramLabels`

Both are exposed on `SnesApi` as `IDataUtilities`.

**`FixMisalignedFlags`** (in [`Diz.Cpu.65816/src/SnesData.cs:485-533`]()) performs a single linear pass over all ROM bytes and corrects inconsistencies:

- `Opcode` byte whose following bytes are not `Operand` → re-marks them as `Operand`.
- `Operand` byte with no preceding `Opcode` → re-marks it as `Opcode` and re-scans from that position.
- Non-instruction multi-byte types (`Data16Bit`, `Pointer16Bit`, etc.) → fills all `n` bytes with the same flag.

Returns the number of bytes changed.

**`NormalizeWramLabels`** (in [`Diz.Cpu.65816/src/SnesData.cs:535-556`]()) moves labels defined at non-canonical WRAM mirror addresses to the canonical `$7E`/`$7F` equivalent, skipping any that would collide with an existing label.

Sources: [`Diz.Cpu.65816/src/SnesData.cs:485-556`]()

---

## Service Registration

`DizCpu65816ServiceRoot` in [`Diz.Cpu.65816/src/ServiceRegistration.cs`]() is the LightInject `ICompositionRoot` for this module. It registers:

| Service | Implementation | Notes |
|---|---|---|
| `IAddRomDataCommand` | `AddRomDataCommand` | |
| `IDataFactory` | `DataAddSnesApiDecorator` | Decorator — wraps existing `IDataFactory` to attach `SnesApi` to every created `IData` |
| `IData → ISnesData` | `SnesApi(data)` | Factory binding |
| `ImportRomSettings → IProjectFactoryFromRomImportSettings` | `SnesProjectFactoryFromRomImportSettings` | |
| `IProjectImportDefaultSettingsFactory` | `SnesDefaultSettingsFactory` | |
| `ISnesRomImportSettingsBuilder` | `SnesRomImportSettingsBuilder` | |
| `ISnesRomAnalyzer` | `SnesRomAnalyzer` | |
| `IVectorTableCache` | `CachedVectorTableEntries` | |
| `IMigration` (named `migrate_100_to_101`) | `MigrationBugfix050JapaneseText` | |
| `IMigration` (named `migrate_101_to_104`) | `MigrationNoOp` (×3) | Version chain no-ops |
| `ISampleDataFactory` | `SnesSampleRomDataFactory` | |
| `ISnesSampleProjectFactory` | `SnesSampleProjectFactory` | |

The `DataAddSnesApiDecorator` is the key registration: it ensures that any `IData` instance created through the container automatically has a `SnesApi` registered as its `IArchitectureApi`, making CPU operations available through the data model without requiring callers to hold a direct `SnesApi` reference.

Sources: [`Diz.Cpu.65816/src/ServiceRegistration.cs`]()

---

# Page: Label Management

# Label Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/LabelInterfaces.cs](Diz.Core.Interfaces/LabelInterfaces.cs)
- [Diz.Core.Interfaces/ModelInterfaces.cs](Diz.Core.Interfaces/ModelInterfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/model/LabelProvider.cs](Diz.Core/model/LabelProvider.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs](Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)

</details>



## Purpose and Scope

This page documents the label system in DiztinGUIsh: the interfaces that define label contracts, the concrete storage classes, the dual permanent/temporary label model, and the mirrored-address lookup cache used during assembly export.

Labels are SNES-address-keyed annotations that map a numeric address to a symbolic name (and optional comment). They appear as the `%label%` column in exported assembly output. For how labels appear in the WinForms UI, see [WinForms User Interface](#8). For how labels are populated during trace log import, see [Emulator Data Import](#9). For how labels are serialized into `.diz` project files, see [Project Files](#6).

---

## Interface Hierarchy

The label system is defined in `Diz.Core.Interfaces/LabelInterfaces.cs` and `Diz.Core.Interfaces/ModelInterfaces.cs`. The hierarchy separates read-only access from mutation, and standard mutation from temporary-label management.

**Label interfaces — type diagram:**

```mermaid
classDiagram
    class IReadOnlyLabel {
        +string Name
        +string Comment
        +IEnumerable~IReadOnlyContextMapping~ ContextMappings
    }
    class IAnnotationLabel {
        +string Name
        +string Comment
        +ObservableCollection~IContextMapping~ ContextMappings
        +string GetName(string contextName)
    }
    class IReadOnlyLabelProvider {
        +IEnumerable~KVP~ Labels
        +GetLabel(snesAddress) IAnnotationLabel
        +GetLabelName(snesAddress) string
        +GetLabelComment(snesAddress) string
        +IMirroredLabelCacheSearch MirroredLabelCacheSearch
    }
    class ILabelProvider {
        +AddLabel(snesAddress, label, overwrite)
        +DeleteAllLabels()
        +RemoveLabel(snesAddress)
        +SetAll(newLabels)
        +AppendLabels(newLabels, smartMerge)
        +SortLabels()
    }
    class ILabelService
    class ITemporaryLabelProvider {
        +AddOrReplaceTemporaryLabel(snesAddress, label)
        +ClearTemporaryLabels()
        +LockLabelsCache()
        +UnlockLabelsCache()
    }
    class ILabelServiceWithTempLabels
    class IMirroredLabelCacheSearch {
        +SearchOptimizedForMirroredLabel(snesAddress)
    }

    IReadOnlyLabel <|-- IAnnotationLabel
    IReadOnlyLabelProvider <|-- ILabelProvider
    ILabelProvider <|-- ILabelService
    IReadOnlyLabelProvider <|-- ILabelService
    ILabelProvider <|-- ITemporaryLabelProvider
    ILabelService <|-- ILabelServiceWithTempLabels
    ITemporaryLabelProvider <|-- ILabelServiceWithTempLabels
    IReadOnlyLabelProvider --> IMirroredLabelCacheSearch : "exposes"
```

Sources: [Diz.Core.Interfaces/LabelInterfaces.cs:48-100](), [Diz.Core.Interfaces/ModelInterfaces.cs:163-185]()

---

## Label Data Types

### `IAnnotationLabel`

Defined in [Diz.Core.Interfaces/LabelInterfaces.cs:56-68](). Represents a single label attached to a SNES address. Key members:

| Member | Type | Description |
|--------|------|-------------|
| `Name` | `string` | Default label name, used in assembly output |
| `Comment` | `string` | Optional comment attached to this label |
| `ContextMappings` | `ObservableCollection<IContextMapping>` | Per-context name overrides (see Regions) |
| `GetName(contextName)` | `string` | Returns context-specific name if one matches, else `Name` |

Context mappings allow the same address to have different label names depending on which `IRegion` the export is currently processing — useful when different game modes reuse the same RAM address for different purposes.

### `IContextMapping` / `IReadOnlyContextMapping`

Defined in [Diz.Core.Interfaces/LabelInterfaces.cs:35-45](). A pairing of `Context` (a string matching a region's `ContextToApply`) with `NameOverride` (the alternate label name to use in that context).

---

## Storage Classes

All concrete label storage classes extend `LabelProviderBase` [Diz.Core/model/LabelProvider.cs:78-87](), which provides `GetLabelName` and `GetLabelComment` as convenience wrappers over `GetLabel`.

### `LabelsCollection`

[Diz.Core/model/LabelProvider.cs:362-471]()

The basic dictionary-backed label store. Holds a `Dictionary<int, IAnnotationLabel>` keyed by SNES address. Implements `ILabelService`.

**Key operations:**

| Method | Behavior |
|--------|----------|
| `AddLabel(addr, label, overwrite)` | Adds if not present; removes first if `overwrite=true` |
| `AppendLabels(dict, smartMerge)` | Bulk-add; with `smartMerge=true`, merges non-empty fields into existing entries rather than failing |
| `SortLabels()` | Re-creates the dictionary ordered by address key |
| `DeleteAllLabels()` | Clears the dictionary |

`LabelsCollection` does **not** fire any change events — it is a passive store. Change notification lives in `LabelsServiceWithTemp`.

Sources: [Diz.Core/model/LabelProvider.cs:362-471]()

---

### `LabelsServiceWithTemp`

[Diz.Core/model/LabelProvider.cs:89-278]()

The primary label service exposed by `Data`. Wraps two `LabelsCollection` instances:

- **`NormalProvider`** — permanent, user-created labels. Serialized to disk.
- **`TemporaryProvider`** — auto-generated labels that only exist during a single export operation (e.g., auto-labeled code entry points created during trace log import). Marked `[XmlIgnore]` and never saved.

Fires `OnLabelChanged` after any mutation to the permanent store.

**Class relationship diagram:**

```mermaid
classDiagram
    class LabelsServiceWithTemp {
        -ILabelService NormalProvider
        -ILabelService TemporaryProvider
        -Dictionary cachedLabels
        -IMirroredLabelCacheSearch mirroredLabelCacheSearch
        +event OnLabelChanged
        +AddLabel(snesAddress, label, overwrite)
        +AddOrReplaceTemporaryLabel(snesAddress, label)
        +ClearTemporaryLabels()
        +LockLabelsCache()
        +UnlockLabelsCache()
        +GetLabel(snesAddress) IAnnotationLabel
        +IEnumerable Labels
    }
    class LabelsCollection {
        +Dictionary~int,IAnnotationLabel~ Labels
        +AddLabel()
        +AppendLabels()
        +SortLabels()
        +DeleteAllLabels()
        +GetLabel(snesAddress)
    }
    class LabelProviderBase {
        <<abstract>>
        +GetLabel(snesAddress)*
        +GetLabelName(snesAddress)
        +GetLabelComment(snesAddress)
    }
    class Data {
        +LabelsServiceWithTemp Labels
        +Dictionary LabelsSerialization
    }

    LabelProviderBase <|-- LabelsServiceWithTemp
    LabelProviderBase <|-- LabelsCollection
    LabelsServiceWithTemp o-- LabelsCollection : "NormalProvider"
    LabelsServiceWithTemp o-- LabelsCollection : "TemporaryProvider"
    Data o-- LabelsServiceWithTemp : "owns"
```

Sources: [Diz.Core/model/LabelProvider.cs:89-278](), [Diz.Core/model/snes/Data.cs:81-86](), [Diz.Core/model/snes/Data.cs:231-232]()

---

## Permanent vs. Temporary Labels

The two-tier model exists to support assembly export. During export, the `LogCreator` (see [Assembly Export](#7.2)) auto-generates labels for code and data addresses that the user hasn't yet named. These must be visible during the export run but must **not** be saved to the project file.

| Property | Permanent (`NormalProvider`) | Temporary (`TemporaryProvider`) |
|----------|-----------------------------|---------------------------------|
| User-created | Yes | No |
| Serialized to disk | Yes | No (`[XmlIgnore]`) |
| Added via | `AddLabel()` | `AddOrReplaceTemporaryLabel()` |
| Removed via | `RemoveLabel()` / `DeleteAllLabels()` | `ClearTemporaryLabels()` |
| Priority | Higher — always returned first | Lower — only used if no permanent label exists |

The guard in `AddOrReplaceTemporaryLabel` [Diz.Core/model/LabelProvider.cs:120-129]() ensures a temporary label can never silently shadow a permanent label: if `NormalProvider.GetLabel(snesAddress) != null`, the temporary add is skipped.

`GetLabel` [Diz.Core/model/LabelProvider.cs:169-175]() always returns the permanent label first, falling back to the temporary store only when no permanent entry exists at that address.

---

## Cache Lock / Unlock Mechanism

During assembly export, the full label collection is iterated many times. Calling `NormalProvider.Labels.Concat(TemporaryProvider.Labels)` for every lookup is prohibitively slow. The cache mechanism solves this.

```mermaid
sequenceDiagram
    participant "LogCreator" as exporter
    participant "LabelsServiceWithTemp" as svc
    participant "LabelsMirroredLabelCacheSearch" as cache

    exporter->>svc: "LockLabelsCache()"
    svc->>svc: "cachedLabels = ConcatNormalAndTempLabels().ToDictionary()"
    svc->>cache: "new LabelsMirroredLabelCacheSearch(cachedLabels)"
    svc-->>exporter: "cache locked"

    loop "per exported line"
        exporter->>svc: "GetLabel(snesAddress)"
        svc-->>exporter: "cachedLabels[snesAddress]"
        exporter->>cache: "SearchOptimizedForMirroredLabel(snesAddress)"
        cache-->>exporter: "(labelAddress, labelEntry)"
    end

    exporter->>svc: "UnlockLabelsCache()"
    svc->>svc: "cachedLabels = null"
    svc->>svc: "mirroredLabelCacheSearch = null"
```

**Rules enforced while the cache is locked:**
Any call to `AddLabel`, `RemoveLabel`, `DeleteAllLabels`, `AddOrReplaceTemporaryLabel`, `ClearTemporaryLabels`, `AppendLabels`, `SetAll`, or `SortLabels` will throw `InvalidOperationException("Cannot modify labels while cache is locked")`.

Sources: [Diz.Core/model/LabelProvider.cs:140-164](), [Diz.Core/model/LabelProvider.cs:120-138]()

---

## `LabelsMirroredLabelCacheSearch`

[Diz.Core/model/LabelProvider.cs:17-67]()

SNES memory has mirrored address regions: WRAM at `$7E`/`$7F` is accessible via page-zero mirrors in banks `$00`–`$3F`, and I/O registers have similar aliasing. When generating assembly output, the exporter must check whether a referenced address's label already exists at a different (mirrored) address, to avoid emitting redundant labels.

Naively searching all labels for every candidate address is O(N²). `LabelsMirroredLabelCacheSearch` pre-filters the full label set at lock time to include only:

- Labels that are **not** `+`/`-` relative labels (`RomUtil.IsValidPlusMinusLabel`)
- Labels that are **not** auto-generated prefixes: `UNREACH_`, `CODE_`, `DATA_`, `DATA8_`, `DATA16_`, `DATA24_`, `LOOSE_OP_`, `TEXT_`
- Labels whose address is a WRAM or I/O mirror (`RomUtil.GetWramAddressFromSnesAddress != -1` or `RomUtil.GetUnmirroredIoRegionFromBank != -1`)

This produces a small subset of the full label dictionary. `SearchOptimizedForMirroredLabel` then iterates only that subset, calling `RomUtil.AreLabelsSameMirror(snesAddress, kvp.Key)` to find a match.

```mermaid
flowchart TD
    A["Full label set\n(NormalProvider + TemporaryProvider)"] --> B["Filter pass at LockLabelsCache()"]
    B --> C{"Is WRAM or\nIO mirror address?"}
    C -- "No" --> D["Excluded"]
    C -- "Yes" --> E{"Auto-generated\nprefix?"}
    E -- "Yes\n(CODE_, DATA_, etc.)" --> D
    E -- "No" --> F{"Is +/- label?"}
    F -- "Yes" --> D
    F -- "No" --> G["Included in\nexporterLabelsSubset"]
    G --> H["LabelsMirroredLabelCacheSearch\n(small subset)"]
    H --> I["SearchOptimizedForMirroredLabel()\niterates subset only"]
```

Sources: [Diz.Core/model/LabelProvider.cs:17-67]()

---

## Integration with `Data`

`Data` [Diz.Core/model/snes/Data.cs:81-86]() constructs a `LabelsServiceWithTemp` in its constructor and exposes it as:

- `Data.Labels` — typed as `LabelsServiceWithTemp` (concrete, for internal use)
- `IData.Labels` — typed as `ILabelServiceWithTempLabels` (interface, for injection consumers)

For XML serialization, `Data` exposes `LabelsSerialization` [Diz.Core/model/snes/Data.cs:57-61]() — a plain `Dictionary<int, IAnnotationLabel>` property that gets/sets only the permanent (`NormalProvider`) labels. This property is what the XML serializer reads and writes; temporary labels are never persisted.

```mermaid
classDiagram
    class Data {
        +LabelsServiceWithTemp Labels
        +Dictionary LabelsSerialization
    }
    class IData {
        +ILabelServiceWithTempLabels Labels
    }
    class LabelsServiceWithTemp {
        +ILabelService NormalProvider
        +ILabelService TemporaryProvider
    }

    Data ..|> IData
    Data --> LabelsServiceWithTemp : "Labels (concrete)"
    IData --> ILabelServiceWithTempLabels : "Labels (interface)"
    Data ..> "Dictionary~int,IAnnotationLabel~" : "LabelsSerialization\n(serialization only)"
```

Sources: [Diz.Core/model/snes/Data.cs:57-86](), [Diz.Core/model/snes/Data.cs:231-232]()

---

## Summary: Responsibility Table

| Class / Interface | File | Role |
|---|---|---|
| `IAnnotationLabel` | `Diz.Core.Interfaces/LabelInterfaces.cs` | Label data contract (name, comment, context mappings) |
| `IReadOnlyLabelProvider` | `Diz.Core.Interfaces/LabelInterfaces.cs` | Read-only label lookup contract |
| `ILabelProvider` | `Diz.Core.Interfaces/LabelInterfaces.cs` | Mutation contract (add, remove, set) |
| `ITemporaryLabelProvider` | `Diz.Core.Interfaces/ModelInterfaces.cs` | Temp label + cache lock/unlock contract |
| `ILabelServiceWithTempLabels` | `Diz.Core.Interfaces/ModelInterfaces.cs` | Combined service interface used by `IData` |
| `LabelProviderBase` | `Diz.Core/model/LabelProvider.cs` | Abstract base; `GetLabelName` / `GetLabelComment` helpers |
| `LabelsCollection` | `Diz.Core/model/LabelProvider.cs` | Dictionary-backed flat store; no event firing |
| `LabelsServiceWithTemp` | `Diz.Core/model/LabelProvider.cs` | Dual permanent+temp store; fires `OnLabelChanged`; manages cache |
| `LabelsMirroredLabelCacheSearch` | `Diz.Core/model/LabelProvider.cs` | Pre-filtered subset for fast mirrored-address label lookups |

---

# Page: Project Files

# Project Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core.Interfaces/Enums.cs](Diz.Core.Interfaces/Enums.cs)
- [Diz.Core/app.config](Diz.Core/app.config)
- [Diz.Core/model/Annotation.cs](Diz.Core/model/Annotation.cs)
- [Diz.Core/model/Project.cs](Diz.Core/model/Project.cs)
- [Diz.Core/serialization/ProjectFileManager.cs](Diz.Core/serialization/ProjectFileManager.cs)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs](Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/serialization/xml_serializer/XmlSerializerFactory.cs](Diz.Core/serialization/xml_serializer/XmlSerializerFactory.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Core/util/ByteUtil.cs](Diz.Core/util/ByteUtil.cs)
- [Diz.Core/util/ChecksumUtil.cs](Diz.Core/util/ChecksumUtil.cs)
- [Diz.Core/util/Util.cs](Diz.Core/util/Util.cs)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/app.config](Diz.Test/app.config)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)

</details>



This page covers the design of DiztinGUIsh's project file system: the file formats used, the interfaces and classes that manage opening and saving, and the process of re-linking an external ROM file at load time. For details on the internal XML serialization format and byte encoding, see [XML Serialization and RomBytes Encoding](#6.1). For the migration system that upgrades older project files, see [Project File Migration System](#6.2).

---

## Overview

A DiztinGUIsh project file stores all disassembly metadata (labels, comments, per-byte flags, CPU state) but **never** the ROM bytes themselves. This is a deliberate copyright protection decision: the ROM must be supplied separately by the user. On load, the manager locates the ROM on disk, verifies it matches stored checksums and cartridge title, then marries the ROM bytes to the loaded metadata.

---

## File Formats

Three file extensions are recognized:

| Extension | Format | Compression |
|-----------|--------|-------------|
| `.diz` | XML | gzip-compressed |
| `.dizraw` | XML | None (plain text) |
| `.dizdir` | XML (multi-file) | None |

The `.diz` extension is the default for saves. `.dizraw` is useful for version control diffs since the XML is human-readable. `.dizdir` routes I/O through a multi-file provider instead of a single file.

Compression detection is handled in `ProjectFileManager` by checking the file extension against a fixed list of uncompressed extensions [Diz.Core/serialization/ProjectFileManager.cs:226-232](). If the extension is not in that list, the raw bytes are passed through `Util.TryUnzip` (GZip) after reading [Diz.Core/serialization/ProjectFileManager.cs:178-187](), and through `Util.TryZip` before writing [Diz.Core/serialization/ProjectFileManager.cs:277-285]().

A legacy **binary serializer** (versions 1–2) also exists in `BinarySerializer`. Loading support for it is compiled in only when the `ENABLE_LEGACY_BINARY_SERIALIZER` preprocessor symbol is defined; saving is disabled unconditionally [Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs:1-5](). Any attempt to open a binary-format file without that flag throws `InvalidDataException` [Diz.Core/serialization/ProjectFileManager.cs:211-224]().

**Binary format detection** uses a watermark string `"DiztinGUIsh"` stored at offset 1 of the file header [Diz.Core/serialization/ProjectFileManager.cs:199-209]().

---

## Key Interfaces

**File format decision (format detection):**

```mermaid
flowchart TD
    A["Open(filename)"] --> B["ReadAllBytes(filename)"]
    B --> C{"IsLikelyCompressed?"}
    C -- "yes (.diz)" --> D["TryUnzip(bytes)"]
    C -- "no (.dizraw / .dizdir)" --> E["bytes unchanged"]
    D --> F{"IsBinaryFileFormat?"}
    E --> F
    F -- "yes (watermark match)" --> G["BinarySerializer (legacy)"]
    F -- "no" --> H["IProjectXmlSerializer"]
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:170-224]()*

---

### Interface Summary

**Key interfaces and their roles:**

| Interface | Defined in | Purpose |
|-----------|-----------|---------|
| `IProjectFileManager` | `ProjectFileManager.cs` | Top-level Open/Save entry point |
| `IProjectSerializer` | `ProjectFileManager.cs` | Format-agnostic Load/Save of raw bytes |
| `IProjectXmlSerializer` | `ProjectFileManager.cs` | XML-specific serializer; adds `BeforeSerialize` / `AfterDeserialize` events |
| `IAddRomDataCommand` | `ProjectFileManager.cs` | Links ROM bytes to deserialized project metadata |
| `IFileByteProvider` | `ProjectFileManager.cs` | Abstracts raw file I/O (composes `IFileByteReader` + `IFileByteWriter`) |
| `IProjectFileUserPrefs` | `ProjectFileManager.cs` | Load/save the `.dizprefs` user preferences file |
| `IMigrationRunner` | `PostSerializeMigrations.cs` | Runs version upgrade migrations after deserialization |

**Interface hierarchy:**

```mermaid
classDiagram
    class IProjectFileManager {
        +RomPromptFn: Func~string,string~
        +Open(filename) ProjectOpenResult
        +Save(project, filename) string
    }
    class IProjectSerializer {
        +Load(rawBytes) ProjectOpenResult
        +Save(project) byte[]
        +MigrationRunner IMigrationRunner
    }
    class IProjectXmlSerializer {
        +BeforeSerialize event
        +AfterDeserialize event
    }
    class IAddRomDataCommand {
        +ShouldProjectCartTitleMatchRomBytes bool
        +Root ProjectXmlSerializer.Root
        +GetNextRomFileToTry Func~string,string~
        +MigrationRunner IMigrationRunner
        +TryReadAttachedProjectRom()
    }
    class IFileByteProvider {
    }
    class IFileByteReader {
        +ReadAllBytes(filename) byte[]
    }
    class IFileByteWriter {
        +WriteBytes(filename, data)
    }
    class IProjectFileUserPrefs {
        +LoadUserPreferences(filename, project)
        +SaveUserPreferences(filename, settings)
    }

    IProjectXmlSerializer --|> IProjectSerializer
    IFileByteProvider --|> IFileByteReader
    IFileByteProvider --|> IFileByteWriter
    IProjectFileManager ..> IProjectSerializer : uses
    IProjectFileManager ..> IAddRomDataCommand : uses
    IProjectFileManager ..> IFileByteProvider : uses
    IProjectFileManager ..> IProjectFileUserPrefs : uses
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:16-56]()*

---

## ProjectFileManager

`ProjectFileManager` is the concrete implementation of `IProjectFileManager` [Diz.Core/serialization/ProjectFileManager.cs:115-295](). It is constructed with four injected dependencies:

```
Func<IProjectXmlSerializer>    projectXmlSerializerCreate
Func<IAddRomDataCommand>       addRomDataCommandCreate
Func<string, IFileByteProvider> fileByteProviderFactory
IProjectFileUserPrefs?          userPrefsLoader
```

The `Func<>` wrappers allow lazy instantiation of the serializer and ROM command on each operation. `fileByteProviderFactory` receives either `"Single"` or `"Multiple"` as a key to select between `FileByteProviderSingleFile` and `FileByteProviderMultipleFiles` [Diz.Core/services/CoreServices.cs:52-60]().

`RomPromptFn` is a `Func<string, string>` property that the manager calls if it cannot automatically locate the ROM file at load time. The UI layer sets this to a file-picker dialog. If `null`, the auto-locate step is skipped.

---

### Open Lifecycle

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant PFM as "ProjectFileManager"
    participant IO as "IFileByteProvider"
    participant SER as "IProjectXmlSerializer"
    participant ROM as "IAddRomDataCommand"
    participant PREFS as "IProjectFileUserPrefs"

    C->>PFM: "Open(filename)"
    PFM->>IO: "ReadAllBytes(filename)"
    IO-->>PFM: "raw bytes"
    PFM->>PFM: "TryUnzip (if .diz)"
    PFM->>PFM: "GetSerializerForFormat"
    PFM->>SER: "Load(bytes)"
    SER-->>PFM: "ProjectOpenResult (no ROM bytes)"
    PFM->>PFM: "VerifyIntegrityDeserialized"
    PFM->>PREFS: "LoadUserPreferences(filename, project)"
    Note over PREFS: "AttachedRomFilename stored in .dizprefs"
    PFM->>ROM: "TryReadAttachedProjectRom()"
    Note over ROM: "Locate ROM, verify checksum + cart title, copy bytes in"
    PFM-->>C: "ProjectOpenResult"
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:124-161]()*

Integrity verification after deserialization asserts that `Labels`, `Comments`, and `RomBytes` (with `Count > 0`) are all present on the loaded `Data` object [Diz.Core/serialization/ProjectFileManager.cs:163-168]().

---

### Save Lifecycle

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant PFM as "ProjectFileManager"
    participant SER as "IProjectXmlSerializer"
    participant IO as "IFileByteProvider"
    participant PREFS as "IProjectFileUserPrefs"

    C->>PFM: "Save(project, filename)"
    PFM->>SER: "Save(project) → byte[]"
    SER-->>PFM: "XML bytes"
    PFM->>PFM: "TryZip (if .diz)"
    PFM->>IO: "WriteBytes(filename, data)"
    PFM->>PFM: "Update ProjectFileName, clear UnsavedChanges"
    PFM->>PREFS: "SaveUserPreferences(filename, ProjectUserSettings)"
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:234-285]()*

The session's `UnsavedChanges` flag is only cleared **after** the file has been successfully written to disk [Diz.Core/serialization/ProjectFileManager.cs:268]().

---

## ROM Linking and Verification

Because the ROM bytes are not saved in the project file, every project open operation must locate and validate the original ROM. The `Project` class stores two verification fields that are serialized to XML:

| Field | Type | Purpose |
|-------|------|---------|
| `InternalRomGameName` | `string` | Cart title read from ROM header (Shift-JIS encoded, 21 bytes) |
| `InternalCheckSum` | `uint` | 4-byte checksum+complement stored in ROM header |

These are defined on `Project` [Diz.Core/model/Project.cs:106-116]() and described in comments there:

> "The rom 'Game name' and 'Checksum' are copies of certain bytes from the ROM which get stored with the project file. If we load a ROM, and then its checksum and name don't match what we have stored in the XML, then we have an issue."

The `IAddRomDataCommand` encapsulates the logic of finding the ROM file, performing these checks, and copying the bytes in. Its `GetNextRomFileToTry` delegate is set by `ProjectFileManager` from `RomPromptFn` [Diz.Core/serialization/ProjectFileManager.cs:157](). If the automatically located ROM does not pass verification and no prompt function is provided, the load fails.

The `AttachedRomFilename` is **not** stored in the main project XML. It lives in `ProjectUserSettings.AttachedRomFilename` [Diz.Core/model/Project.cs:55-58](), which is persisted to the separate `.dizprefs` file. This prevents file system paths from leaking into shared repositories.

---

## User Preferences File

The `.dizprefs` file is a separate, user-local XML file. It is stored alongside the project file, named `<projectbasename>.dizprefs` [Diz.Core/serialization/ProjectFileManager.cs:96-100]().

It serializes `ProjectUserSettings`, which contains:

| Property | Purpose |
|----------|---------|
| `CurrentViewOffset` | Last scroll position in the disassembly UI |
| `AttachedRomFilename` | Path to the external ROM on this user's machine |

`ProjectUserSettings` is tagged `[XmlIgnore]` on `Project` [Diz.Core/model/Project.cs:137-143]() so it is never written to the main project XML. The `ProjectFileUserPrefs` class handles both reading and writing using ExtendedXmlSerializer with implicit typing [Diz.Core/serialization/ProjectFileManager.cs:58-106]().

A `StubProjectFileUserPrefs` no-op implementation is provided for unit tests [Diz.Core/serialization/ProjectFileManager.cs:109-112]().

If loading preferences fails for any reason, the error is silently swallowed with a console warning and defaults are used — preferences are considered non-critical [Diz.Core/serialization/ProjectFileManager.cs:61-74]().

---

## Project and Session State

The `Project` class holds a transient `IProjectSession` (never serialized) that tracks the current open file name, working directory, and the `UnsavedChanges` flag [Diz.Core/model/Project.cs:159-181](). `ProjectSession` computes `AttachedRomFileFullPath` dynamically from `ProjectDirectory` + `AttachedRomFilename` [Diz.Core/model/Project.cs:305-307]().

```mermaid
classDiagram
    class Project {
        +InternalRomGameName string
        +InternalCheckSum uint
        +AttachedRomFilename string
        +Data Data
        +ProjectSettings ProjectSettings
        +ProjectUserSettings ProjectUserSettings
        +Session IProjectSession
        +LogWriterSettings LogWriterSettings
    }
    class ProjectSettings {
        +RomBytesOutputFormatSettings RomBytesOutputFormatSettings
        +BsnesUsageMapImportOnlyChangedUnmarked bool
    }
    class ProjectUserSettings {
        +CurrentViewOffset int
        +AttachedRomFilename string
    }
    class ProjectSession {
        +ProjectFileName string
        +UnsavedChanges bool
        +ProjectDirectory string
        +AttachedRomFileFullPath string
    }

    Project "1" *-- "1" ProjectSettings : "serialized with project"
    Project "1" *-- "1" ProjectUserSettings : "serialized to .dizprefs"
    Project "1" o-- "1" ProjectSession : "transient, XmlIgnore"
```

*Sources: [Diz.Core/model/Project.cs:60-264]()*

---

## Dependency Injection Wiring

`ProjectFileManager` is registered in the DI container by `DizCoreServicesCompositionRoot` [Diz.Core/services/CoreServices.cs:23-73](). The relevant registrations are:

| Service | Implementation |
|---------|---------------|
| `IProjectFileManager` | `ProjectFileManager` |
| `IProjectXmlSerializer` | `ProjectXmlSerializer` (with `IXmlSerializerFactory` + `IMigrationRunner`) |
| `IProjectFileUserPrefs` | `ProjectFileUserPrefs` |
| `IFileByteProvider` | `FileByteProviderSingleFile` (default) |
| `Func<string, IFileByteProvider>` | Factory: `"Single"` → `FileByteProviderSingleFile`, `"Multiple"` → `FileByteProviderMultipleFiles` |
| `IMigrationRunner` | `MigrationRunner` |

The `IAddRomDataCommand` is registered separately and injected via `Func<IAddRomDataCommand>` for lazy instantiation per open operation.

---

## Related Pages

- [XML Serialization and RomBytes Encoding](#6.1) — how `RomBytes` are encoded inside the XML, compression of repeated byte sequences, and format versioning.
- [Project File Migration System](#6.2) — how older `.diz` files are upgraded through the `IMigration` / `MigrationRunner` pipeline.
- [Core Data Model](#3) — the `Data`, `RomBytes`, and per-byte metadata that the project file ultimately stores.
- [Application Controllers](#7) — how `ProjectFileManager` is invoked from the controller layer in response to user actions.

---

# Page: XML Serialization and RomBytes Encoding

# XML Serialization and RomBytes Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core.Interfaces/LabelInterfaces.cs](Diz.Core.Interfaces/LabelInterfaces.cs)
- [Diz.Core.Interfaces/ModelInterfaces.cs](Diz.Core.Interfaces/ModelInterfaces.cs)
- [Diz.Core/model/LabelProvider.cs](Diz.Core/model/LabelProvider.cs)
- [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs](Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs)
- [Diz.Core/serialization/xml_serializer/RepeaterCompression.cs](Diz.Core/serialization/xml_serializer/RepeaterCompression.cs)
- [Diz.Core/serialization/xml_serializer/RomByteEncoding.cs](Diz.Core/serialization/xml_serializer/RomByteEncoding.cs)
- [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs](Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs)
- [Diz.Core/serialization/xml_serializer/SubstitutionCompression.cs](Diz.Core/serialization/xml_serializer/SubstitutionCompression.cs)
- [Diz.Core/serialization/xml_serializer/XMLSerializerSupport.cs](Diz.Core/serialization/xml_serializer/XMLSerializerSupport.cs)

</details>



## Purpose and Scope

This page describes the XML serialization pipeline used to save and load DiztinGUIsh project files. It covers how the overall `Project` object is serialized via `ExtendedXmlSerializer`, how the `RomBytes` collection is encoded into a custom compact text format, and how two optional compression layers (`RepeaterCompression` and `SubstitutionCompression`) reduce file size while preserving text-based mergeability.

For information on the project file lifecycle (open/save/ROM linking, `.diz`/`.dizraw` extensions, gzip wrapping), see [Project Files](#6). For the migration system that upgrades older project files on load, see [Project File Migration System](#6.2).

---

## High-Level Architecture

The serialization system lives in `Diz.Core/serialization/xml_serializer/`. The main entry point is `ProjectXmlSerializer`, which delegates the heavy-lifting of XML configuration to `IXmlSerializerFactory`. The `RomBytes` collection uses a fully custom `ISerializer<RomBytes>` implementation rather than the default `ExtendedXmlSerializer` reflection-based path.

**Serialization class overview:**

```mermaid
classDiagram
    direction TB
    class ProjectXmlSerializer {
        +Save(Project) : byte[]
        +Load(byte[]) : ProjectOpenResult
        +CurrentSaveFormatVersion : int
        -GetSerializerConfig(RomBytesOutputFormatSettings) : IConfigurationContainer
        -RunPreDeserializeIntegrityChecks(string) : int
        -DeserializeProjectXml(string) : Root
    }
    class Root {
        +SaveVersion : int
        +Watermark : string
        +Extra1 : string
        +Extra2 : string
        +Project : Project
    }
    class IXmlSerializerFactory {
        <<interface>>
        +GetSerializer(RomBytesOutputFormatSettings) : IConfigurationContainer
    }
    class RomBytesSerializer {
        +FormatSettings : RomBytesOutputFormatSettings
        +NumTasksToUse : int
        +Get(IFormatReader) : RomBytes
        +Write(IFormatWriter, RomBytes)
        -PostProcessOutputData(options, lines)
        -DecodeAllBytes(lines) : RomByte[]
    }
    class RomByteEncoding {
        +EncodeByte(RomByte) : string
        +DecodeRomByte(string) : RomByte
        -FlagEncodeTable : IReadOnlyDictionary~char,FlagType~
    }
    class RomBytesOutputFormatSettings {
        +CompressGroupBlock : bool
        +CompressUsingTable1 : bool
        +InsertCommentIntoOutputLinesEveryNBytes : int
    }
    class RepeaterCompression {
        +Compress(lines)
        +Decompress(lines)
    }
    class SubstitutionCompression {
        +EncodeCompression_Table1(lines)
        +DecodeCompression_Table1(lines)
        -Table1 : List~CompressionEntry~
    }
    class ProjectOpenResult {
        +Root : Root
        +OpenResult : Result
    }

    ProjectXmlSerializer --> Root : "wraps Project in"
    ProjectXmlSerializer --> IXmlSerializerFactory : "uses"
    ProjectXmlSerializer --> ProjectOpenResult : "returns on Load"
    IXmlSerializerFactory --> RomBytesSerializer : "registers as custom serializer for RomBytes"
    RomBytesSerializer --> RomByteEncoding : "encodes each RomByte"
    RomBytesSerializer --> RomBytesOutputFormatSettings : "controls output"
    RomBytesSerializer --> RepeaterCompression : "optional RLE pass"
    RomBytesSerializer --> SubstitutionCompression : "optional substitution pass"
```

Sources: [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:46-228](), [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:109-378](), [Diz.Core/serialization/xml_serializer/RomByteEncoding.cs:1-200](), [Diz.Core/serialization/xml_serializer/XMLSerializerSupport.cs:1-9]()

---

## ProjectXmlSerializer and the Root Wrapper

`ProjectXmlSerializer` implements `IProjectXmlSerializer` and extends `ProjectSerializer`. On save, the `Project` is wrapped in a `Root` object before being serialized.

The `Root` class [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:84-99]() contains:

| Field | Type | Purpose |
|---|---|---|
| `SaveVersion` | `int` | XML-level format version (100–104) |
| `Watermark` | `string` | Must equal `DizWatermark`; used to reject non-Diz files |
| `Extra1`, `Extra2` | `string` | Reserved for future use |
| `Project` | `Project` | The actual project data |

On **save** [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:111-134]():
1. Labels are sorted (for deterministic diff output).
2. A `Root` is constructed with `SaveVersion` and `Watermark`.
3. `BeforeSerialize` event fires.
4. `IXmlSerializerFactory.GetSerializer(romBytesOutputFormat)` returns the configured `IConfigurationContainer`.
5. `IExtendedXmlSerializer.Serialize(XmlWriterSettings{Indent=true}, root)` produces an indented XML string.
6. The string is returned as UTF-8 bytes.

On **load** [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:141-176]():
1. Bytes are UTF-8 decoded to a string.
2. `RunPreDeserializeIntegrityChecks`: manually parses the root element via `XDocument.Parse` to extract and validate `SaveVersion` and `Watermark` *before* full deserialization.
3. `MigrationRunner` is configured with the on-disk version.
4. Full deserialization via `DeserializeProjectXml`.
5. `AfterDeserialize` event fires.
6. A `ProjectOpenResult` is returned, carrying the `Root` and any version-upgrade warnings.

Sources: [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:46-228]()

---

## Format Version System

There are **two independent version numbers** in the file format:

### XML-level version (Root.SaveVersion)

Defined in `ProjectXmlSerializer`:

| Constant | Value | Meaning |
|---|---|---|
| `FirstSaveFormatVersion` | 100 | Original XML format (Diz 2.0, ~2020) |
| `LatestSaveFormatVersion` | 104 | Current version |
| `EarliestSupportedSaveFormatVersion` | 100 | Oldest version the current build will open |

Version history [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:50-59]():
- **100**: Original XML format.
- **101**: Fix for Japanese characters in cartridge title.
- **102**: Added comments to RomBytes section; RomBytes data format bumped from v200→v201.
- **103**: Added `context` fields to labels, added `Regions`.
- **104**: Added `ExportSeparateFile` to regions.

### RomBytes section version

Defined in `RomBytesSerializer`:

| Constant | Value |
|---|---|
| `MaxSupportedDataFormatVersion` | 201 |
| `OldestAllowedDataFormatVersion` | 200 |

This version is stored in the header line of the `RomBytes` XML text content, not as an XML attribute. It is read by `CheckForCompatibleVersion` during load [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:236-293]().

Migration from v200→v201 requires no data transformation; v201 merely added the ability to include `;comment` suffixes on lines, which v200 files never contained.

Sources: [Diz.Core/serialization/xml_serializer/ProjectXMLSerializer.cs:48-79](), [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:118-124]()

---

## RomBytes Custom Serializer

The `RomBytes` collection is large (one entry per ROM byte). Rather than letting `ExtendedXmlSerializer` generate verbose XML for each element, a custom `ISerializer<RomBytes>` named `RomBytesSerializer` is registered with the `IConfigurationContainer`. This reduces a 4 MB ROM's project file from ~45 MB to ~1.5 MB.

### Section wire format

The XML content of the `RomBytes` element is plain text with the following structure:

```
\n
{version:NNN},{flag1},{flag2},...\n
{encoded_line_0}\n
{encoded_line_1}\n
...
```

- **Line 1**: blank (from the leading `\n`).
- **Line 2**: comma-separated options header, e.g. `version:201,compress_groupblocks,compress_table_1`.
- **Lines 3+**: one encoded string per `RomByte`, subject to compression.

The options header is written by `Write` and parsed by `ReadMainDataRaw` / `ReadHeader` [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:201-233]().

### Parallel decode

On load, `DecodeAllBytes` splits the line list across `NumTasksToUse` (default: 5) parallel `Task<RomByte[]>` instances, then concatenates the results [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:138-161]().

Sources: [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:109-378]()

---

## Per-Byte Encoding: RomByteEncoding

Each `RomByte` is encoded to a compact ASCII string of up to 9 characters by `RomByteEncoding.EncodeByte`. Trailing `'0'` characters are stripped to reduce the average line length.

**Encode/decode:**

```mermaid
flowchart LR
    rb["RomByte\n(TypeFlag, XFlag, MFlag,\nPoint, DataBank,\nDirectPage, Arch)"]
    enc["EncodeByte(RomByte)\n→ string (1–9 chars)"]
    dec["DecodeRomByte(string)\n→ RomByte"]
    rb --> enc
    enc --> dec
```

### Encoded byte layout

| Position | Length | Field | Encoding |
|---|---|---|---|
| 0 | 1 char | `TypeFlag` | Single letter from `FlagEncodeTable` |
| 1 | 1 char | `XFlag`, `MFlag`, `Point` (InOutPoint) | Custom "hacky base64" (`Fake64Encoding`) |
| 2–3 | 2 hex chars | `DataBank` | Uppercase hex |
| 4–7 | 4 hex chars | `DirectPage` | Uppercase hex |
| 8 | 1 hex char | `Arch` (Architecture) | Uppercase hex |

Trailing `'0'` characters from position 8 down to position 1 are stripped. The minimum output is 1 character (position 0 is always written). This means a byte with `DataBank=0`, `DirectPage=0`, `Arch=0` encodes as a 2-character string.

### FlagType encoding table

| Char | FlagType |
|---|---|
| `U` | `Unreached` |
| `+` | `Opcode` |
| `.` | `Operand` |
| `G` | `Graphics` |
| `M` | `Music` |
| `X` | `Empty` |
| `T` | `Text` |
| `A` | `Data8Bit` |
| `B` | `Data16Bit` |
| `C` | `Data24Bit` |
| `D` | `Data32Bit` |
| `E` | `Pointer16Bit` |
| `F` | `Pointer24Bit` |
| `H` | `Pointer32Bit` |

The `otherFlags1` byte at position 1 packs three fields [Diz.Core/serialization/xml_serializer/RomByteEncoding.cs:139-147]():
- bits 2: `XFlag`
- bit 3: `MFlag`
- bits 4–7: `Point` (4-bit `InOutPoint` flags)

Sources: [Diz.Core/serialization/xml_serializer/RomByteEncoding.cs:1-200]()

---

## Compression Pipeline

Two optional compression passes can be applied after encoding and before writing to the file. They are applied in order during **save** and reversed during **load**.

**Save pipeline:**

```mermaid
flowchart TD
    A["For each RomByte:\nRomByteEncoding.EncodeByte(rb)"]
    B["Optional: Insert\n;pos=XXXXXX comment\nevery N bytes"]
    C{"CompressGroupBlock\nenabled?"}
    D["RepeaterCompression.Compress(lines)\n(RLE: r {count} {line})"]
    E{"CompressUsingTable1\nenabled?"}
    F["SubstitutionCompression.EncodeCompression_Table1(lines)\n(pattern substitution)"]
    G["Write header line:\nversion:201,flag1,flag2,..."]
    H["Write lines to XML content"]

    A --> B --> C
    C -- "yes" --> D --> E
    C -- "no" --> E
    E -- "yes" --> F --> G
    E -- "no" --> G
    G --> H
```

**Load pipeline (reverse order):**

```mermaid
flowchart TD
    A["Read XML text content"]
    B["ReadHeader: parse options line\n(version, flags)"]
    C["CheckForCompatibleVersion"]
    D{"compress_table_1\nin options?"}
    E["SubstitutionCompression.DecodeCompression_Table1(lines)"]
    F{"compress_groupblocks\nin options?"}
    G["RepeaterCompression.Decompress(lines)"]
    H["Strip ;comments, blank lines"]
    I["DecodeAllBytes (parallel)\nRomByteEncoding.DecodeRomByte per line"]

    A --> B --> C --> D
    D -- "yes" --> E --> F
    D -- "no" --> F
    F -- "yes" --> G --> H
    F -- "no" --> H
    H --> I
```

Sources: [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:201-377]()

### RepeaterCompression (RLE)

Defined in `Diz.Core/serialization/xml_serializer/RepeaterCompression.cs`.

- **Compress**: Scans for runs of identical lines. If a run is ≥ 8 lines (controlled by `minNumberRepeatsBeforeWeBother`), replaces them with a single directive: `r {count} {line_content}`.
- **Decompress**: Expands any line starting with `r` back to `count` copies of the payload.

SNES ROMs often contain large unbroken blocks of graphics, music, or unanalyzed data where all `RomByte` metadata is identical. This makes RLE extremely effective in practice.

| Scenario | Effect |
|---|---|
| 8+ identical lines | Replaced with 1 `r N ...` line |
| Fewer than 8 | Lines written verbatim |
| Different line | Run ends; lines flushed |

Sources: [Diz.Core/serialization/xml_serializer/RepeaterCompression.cs:1-97]()

### SubstitutionCompression (Table1)

Defined in `Diz.Core/serialization/xml_serializer/SubstitutionCompression.cs`.

A static lookup table (`Table1`) of 10 entries replaces common substrings with shorter two-character codes. The codes use a `Z` prefix to avoid collision with normal hex characters.

| Original pattern | Short code |
|---|---|
| `0001E` | `ZQ` |
| `B0001` | `Zq` |
| `C0001` | `ZX` |
| `B7E` | `Zx` |
| `07F01` | `ZY` |
| `0001D` | `Zy` |
| `C7E` | `ZZ` |
| `07E` | `Zz` |
| `00001` | `ZS` |
| `0001` | `Zs` |

These patterns reflect common `DataBank`/`DirectPage` values seen in analyzed SNES ROMs. Unlike RLE, substitution does not change the number of lines, keeping the file merge-friendly while still reducing per-line character count.

Decoding applies the table in **reverse** order to correctly undo nested substitutions [Diz.Core/serialization/xml_serializer/SubstitutionCompression.cs:29-39]().

Sources: [Diz.Core/serialization/xml_serializer/SubstitutionCompression.cs:1-59]()

---

## RomBytesOutputFormatSettings

`RomBytesOutputFormatSettings` is serialized with the project itself (inside `Project.ProjectSettings`), so a project's compression preferences are preserved across saves. Settings only affect **save** behavior; the load path always handles all encoding variants.

| Property | Default | Effect |
|---|---|---|
| `CompressGroupBlock` | `true` | Enables `RepeaterCompression` RLE pass |
| `CompressUsingTable1` | `true` | Enables `SubstitutionCompression` pattern substitution pass |
| `InsertCommentIntoOutputLinesEveryNBytes` | `0x800` (2048) | Inserts `;pos=XXXXXX` lines as git merge anchors; `0` to disable |

The `InsertCommentIntoOutputLinesEveryNBytes` comments are stripped during load by [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:219-222]() before any byte decoding occurs. They serve only as human-readable and merge-tool-friendly anchors inside the text.

Setting `CompressGroupBlock = false` and `CompressUsingTable1 = false` produces a maximally merge-friendly file where every line corresponds 1:1 with a ROM byte. The tradeoff is roughly a 10× increase in file size.

Sources: [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:31-106]()

---

## Design Goals Summary

The encoding system makes explicit tradeoffs documented in the source comments:

| Goal | Mechanism |
|---|---|
| Human readability | One line per ROM byte; ASCII-only encoding; `;pos=` comments |
| Git merge friendliness | Line-oriented format; comment anchors; substitution that doesn't change line count |
| File size reduction | Trailing-zero stripping in `RomByteEncoding`; RLE for large identical blocks; pattern substitution |
| Parallel load performance | `DecodeAllBytes` splits work across `NumTasksToUse` (default 5) tasks |
| Forward/backward compatibility | Versioned header in RomBytes section; version checks before deserialization |

Sources: [Diz.Core/serialization/xml_serializer/RomBytesXMLSerializer.cs:1-29](), [Diz.Core/serialization/xml_serializer/RomByteEncoding.cs:106-198]()

---

# Page: Project File Migration System

# Project File Migration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core.Interfaces/Enums.cs](Diz.Core.Interfaces/Enums.cs)
- [Diz.Core/model/Annotation.cs](Diz.Core/model/Annotation.cs)
- [Diz.Core/model/Project.cs](Diz.Core/model/Project.cs)
- [Diz.Core/serialization/ProjectFileManager.cs](Diz.Core/serialization/ProjectFileManager.cs)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs](Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/serialization/xml_serializer/XmlSerializerFactory.cs](Diz.Core/serialization/xml_serializer/XmlSerializerFactory.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Core/util/ByteUtil.cs](Diz.Core/util/ByteUtil.cs)
- [Diz.Core/util/ChecksumUtil.cs](Diz.Core/util/ChecksumUtil.cs)
- [Diz.Core/util/Util.cs](Diz.Core/util/Util.cs)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)

</details>



This page covers the system that upgrades older `.diz` project files to newer format versions when they are opened. It documents the `IMigration` interface, `MigrationRunner`, the two migration hook points, error handling via `DizMigrationException`, and the testing override on `IProjectXmlSerializer`.

For the XML serialization format itself (version numbering, encoding, compression), see [6.1](#6.1). For the overall project file load/save lifecycle (`ProjectFileManager`, ROM linking), see [6](#6).

---

## Overview

DiztinGUIsh uses an integer save-version field embedded in every project file (`ProjectXmlSerializer.Root.SaveVersion`). When a file is opened, the deserializer compares the file's version against the current supported range. If the file is older, the migration system runs a sequenced set of upgrade steps before returning the fully-loaded project.

Binary serializer files (versions < 100) are no longer supported. XML-based versions start at 100 and increase from there.

Sources: [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs:1-27](), [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:1-30](), [Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs:44-46]()

---

## Interface Hierarchy

**Interface hierarchy diagram**

```mermaid
classDiagram
    class IMigrationEvents {
        +OnLoadingBeforeAddLinkedRom(IAddRomDataCommand)
        +OnLoadingAfterAddLinkedRom(IAddRomDataCommand)
    }

    class IMigration {
        +AppliesToSaveVersion int
    }

    class IMigrationRunner {
        +Migrations IReadOnlyList~IMigration~
        +StartingSaveVersion int
        +TargetSaveVersion int
    }

    class MigrationRunner {
        +Migrations List~IMigration~
        +StartingSaveVersion int
        +TargetSaveVersion int
        -PreMigrationChecks()
        -RunAllMigrations(Action~IMigration~)
        -FinalChecks(int)
        -ValidateVersionForNext(int, int) bool
        -EnsureVersionIsSameOrNext(int, int) bool
    }

    IMigrationEvents <|-- IMigration
    IMigrationEvents <|-- IMigrationRunner
    IMigrationRunner <|.. MigrationRunner
```

Sources: [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs:1-27](), [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:1-118]()

---

## `IMigration`

Defined in [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs:14-19]().

| Member | Type | Description |
|---|---|---|
| `AppliesToSaveVersion` | `int` | The save-file version this migration upgrades *from*. |
| `OnLoadingBeforeAddLinkedRom` | method | Called before the linked ROM file is read from disk. |
| `OnLoadingAfterAddLinkedRom` | method | Called after the linked ROM bytes have been merged into the project. |

Both hook methods are inherited from `IMigrationEvents` and have default empty implementations, so a concrete migration only overrides the hook(s) it needs.

The `AppliesToSaveVersion` determines when the migration runs. A migration with `AppliesToSaveVersion = 100` upgrades data *at version 100* and produces data compatible with version 101.

Sources: [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs:5-27]()

---

## `MigrationRunner`

`MigrationRunner` is the concrete implementation of `IMigrationRunner`. It is registered as a transient service and injected into `ProjectXmlSerializer`.

### Version range filtering

The runner is configured with two version boundary properties:

| Property | Purpose |
|---|---|
| `StartingSaveVersion` | The version of the file being opened (set from `Root.SaveVersion`). |
| `TargetSaveVersion` | The current supported version the file should be upgraded to. |

Only migrations whose `AppliesToSaveVersion` falls in the range `[StartingSaveVersion, TargetSaveVersion)` are applied.

### Sequencing constraints

`PreMigrationChecks()` enforces these rules before running any migrations:

- Every `IMigration` in the list must be non-null.
- The list must be sorted in ascending order of `AppliesToSaveVersion`.
- Multiple entries at the same version are permitted; they are applied in their list position order.
- `StartingSaveVersion` must not exceed `TargetSaveVersion`.

If any constraint is violated, a `DizMigrationException` is thrown immediately.

### `FinalChecks`

After the migration loop, `FinalChecks` verifies that the last version applied is exactly `TargetSaveVersion - 1`. If there is a gap (a missing migration step), a `DizMigrationException` is thrown.

Sources: [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:35-117]()

---

## Hook Points

**Hook execution flow diagram**

```mermaid
sequenceDiagram
    participant PFM as "ProjectFileManager"
    participant ARC as "IAddRomDataCommand"
    participant MR as "MigrationRunner"
    participant M as "IMigration (each)"

    PFM->>ARC: "TryReadAttachedProjectRom()"
    ARC->>MR: "OnLoadingBeforeAddLinkedRom(romAddCmd)"
    MR->>M: "migration.OnLoadingBeforeAddLinkedRom(romAddCmd)"
    Note over ARC: "ROM bytes loaded from disk and merged"
    ARC->>MR: "OnLoadingAfterAddLinkedRom(romAddCmd)"
    MR->>M: "migration.OnLoadingAfterAddLinkedRom(romAddCmd)"
```

Sources: [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:108-117](), [Diz.Core/serialization/ProjectFileManager.cs:136-161]()

### `OnLoadingBeforeAddLinkedRom`

Runs before the ROM file is located and merged. At this point, `IAddRomDataCommand.Root` holds the deserialized `ProjectXmlSerializer.Root` with all project metadata, but `Root.Project.Data.RomBytes` contains no ROM data (only the disassembly annotations). Migrations here can fix metadata stored in the XML (labels, checksums, cached names) before ROM validation runs.

### `OnLoadingAfterAddLinkedRom`

Runs after the ROM bytes have been read from disk and merged into the project. At this point, ROM bytes are available on `Root.Project.Data`. Migrations here can compare or repair data that requires the actual ROM content.

Both hooks receive the `IAddRomDataCommand` instance, which exposes `Root` (the full deserialized tree) and `MigrationRunner` itself.

Sources: [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs:9-12](), [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:108-117]()

---

## How Migrations Are Wired Into the Load Path

**Load path and migration integration diagram**

```mermaid
flowchart TD
    A["ProjectFileManager.Open(filename)"]
    B["Deserialize(filename)"]
    C["projectXmlSerializerCreate()"]
    D["IProjectXmlSerializer.Load(rawBytes)"]
    E["ProjectOpenResult + Root"]
    F["OnPostProjectDeserialized(filename, Root, serializer)"]
    G["addRomDataCommandCreate()"]
    H["romAddCmd.MigrationRunner = serializer.MigrationRunner"]
    I["romAddCmd.TryReadAttachedProjectRom()"]
    J["MigrationRunner.OnLoadingBeforeAddLinkedRom(romAddCmd)"]
    K["ROM file located and bytes loaded"]
    L["MigrationRunner.OnLoadingAfterAddLinkedRom(romAddCmd)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

`ProjectXmlSerializer.Load` is responsible for setting `MigrationRunner.StartingSaveVersion` (from `Root.SaveVersion`) and `MigrationRunner.TargetSaveVersion` (from the current application's supported format constant) before the runner is handed off to `IAddRomDataCommand`.

Sources: [Diz.Core/serialization/ProjectFileManager.cs:124-161](), [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:22-23]()

---

## `DizMigrationException`

Defined in [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:120-131]().

`DizMigrationException` extends `Exception` and is thrown for any internal consistency violation in the migration sequence. It is not thrown for expected data problems in the project file itself (those are handled by the individual migration implementations).

Conditions that raise it:

| Condition | Message pattern |
|---|---|
| Null migration in list | `"internal: all migrations must be non-null"` |
| Migrations out of order | `"internal: all migrations must >= other migrations in the sequence"` |
| `StartingSaveVersion > TargetSaveVersion` | `"internal: starting migration version is greater than target version"` |
| Out-of-sequence migration applied | `"internal: migration out of sequence..."` |
| Gap between applied migrations and target | `"migration failed. we were trying to upgrade to vN, but the final version# achieved was vM"` |

Sources: [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:35-86](), [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:120-131]()

---

## Testing Override: `migrateLoadedXmlToVersion`

`IProjectXmlSerializer` accepts an optional `migrateLoadedXmlToVersion` constructor argument (visible in `ProjectXmlSerializer`). When set, it overrides the `TargetSaveVersion` used by the runner, allowing tests to migrate only to a specific intermediate version rather than the full current version.

This is used in `Bug050Fixture.ConfigureAndRegisterServiceContainer()`, which re-registers `IProjectXmlSerializer` with `migrateLoadedXmlToVersion: 101` to test only the v100→v101 migration in isolation:

```
container.Register<IProjectXmlSerializer>(factory =>
    new ProjectXmlSerializer(
        xmlSerializerFactory: factory.GetInstance<IXmlSerializerFactory>(),
        migrationRunner: factory.GetInstance<IMigrationRunner>(),
        migrateLoadedXmlToVersion: 101
    ));
```

Sources: [Diz.Test/bugs/Bug050_JapaneseText.cs:181-196]()

---

## Real-World Example: Bug 050 (v100 → v101 Cart Name Fix)

The only currently active migration in the codebase addresses a serialization bug in v100 where the cached cartridge title (`Project.InternalRomGameName`) was encoded incorrectly when the ROM had Shift-JIS characters in its header.

**Migration scenario matrix**

| File version | Cart name in XML | Expected outcome |
|---|---|---|
| v100 | Correct (ASCII game) | No fix needed; loads normally. |
| v100 | Corrupt (Shift-JIS mismatch) | `OnLoadingBeforeAddLinkedRom` detects mismatch via checksum; re-reads the title from ROM bytes and overwrites the cached name. |
| v101+ | Mismatched (any reason) | No mitigation; loader throws `InvalidOperationException` (the name legitimately differs from the linked ROM). |

The test fixture `Bug050Fixture` exercises all three scenarios:

- Scenario 1: `forceOlderVersion100: true, overrideGameName: null` → passes without exception
- Scenario 2: `forceOlderVersion100: true, overrideGameName: "BUGGY_NAME"` → migration fixes name; passes
- Scenario 3: `forceOlderVersion100: false, overrideGameName: "LEGIT_PROB"` → no migration; throws `InvalidOperationException`

The `BeforeSerialize` event on `Bug50ProjectFileManager` is used to inject the corrupt game name and override the save version at serialization time, simulating a file written by the older buggy code.

Sources: [Diz.Test/bugs/Bug050_JapaneseText.cs:85-161](), [Diz.Test/bugs/Bug050_JapaneseText.cs:200-221]()

---

## Dependency Injection Registration

`MigrationRunner` and its dependencies are registered in `DizCoreServicesCompositionRoot`:

```
serviceRegistry.Register<IMigrationRunner, MigrationRunner>();

serviceRegistry.Register<IProjectXmlSerializer>(factory => new ProjectXmlSerializer(
    xmlSerializerFactory: factory.GetInstance<IXmlSerializerFactory>(),
    migrationRunner: factory.GetInstance<IMigrationRunner>()
));
```

`MigrationRunner` receives `IEnumerable<IMigration>` through its constructor. LightInject resolves all registered `IMigration` implementations automatically by scanning `Diz*.dll` assemblies, so adding a new migration requires only implementing `IMigration` and registering the class — no changes to `MigrationRunner` itself.

Sources: [Diz.Core/services/CoreServices.cs:31-45](), [Diz.Core/serialization/xml_serializer/MigrationRunner.cs:25-33]()

---

# Page: Application Controllers

# Application Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs](Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs](Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)

</details>



This page documents the **Diz.Controllers** layer — the orchestration tier that sits between the UI and domain libraries. Controllers receive user intent from views, invoke domain operations, and notify views of resulting state changes.

For details on the domain model that controllers operate on, see [Core Data Model](#3). For the WinForms UI layer that drives these controllers, see [WinForms User Interface](#8). For ROM import workflows triggered through these controllers, see [ROM Import](#7.1). For assembly export, see [Assembly Export](#7.2).

---

## Architectural Position

The controller layer decouples the UI from the domain. Views depend on controller interfaces; controllers depend on domain service interfaces. Neither side needs to know the concrete type of the other.

**Controller layer position in the solution**

```mermaid
graph TD
    UI["Diz.App.Winforms / Diz.App.Eto"]
    Controllers["Diz.Controllers\n(IProjectController / ProjectController)"]
    Domain["Diz.Core / Diz.Cpu.65816 / Diz.LogWriter / Diz.Import"]
    DI["LightInject IoC Container"]

    UI -->|"calls via interface"| Controllers
    Controllers -->|"calls via interface"| Domain
    DI -->|"wires together"| Controllers
    DI -->|"wires together"| UI
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:1-35](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:1-66]()

---

## Interface Hierarchy

`IProjectController` is a composite interface that extends three sub-interfaces, grouping responsibilities by concern.

**IProjectController interface composition**

```mermaid
classDiagram
    class IProjectController {
        +Project Project
        +IProjectView ProjectView
        +event ProjectChangedEvent ProjectChanged
        +OpenProject(filename) bool
        +SaveProject(filename) string
        +ImportRomAndCreateNewProject(romFilename) bool
        +ImportLabelsCsv(labelEditor, replaceAll)
        +SelectOffset(offset, historyArgs)
        +ConfirmSettingsThenExportAssembly() bool
        +ExportAssemblyWithCurrentSettings() bool
        +MarkChanged()
    }

    class ITraceLogImporters {
        +ImportBizHawkCdl(filename)
        +ImportBsnesUsageMap(fileName) long
        +ImportBsnesTraceLogs(fileNames) long
    }

    class IFixInstructionUtils {
        +RescanForInOut() bool
    }

    class IDataUtilities {
        <<defined elsewhere>>
    }

    IProjectController --|> ITraceLogImporters
    IProjectController --|> IFixInstructionUtils
    IProjectController --|> IDataUtilities
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:25-95]()

---

## ProjectController: Constructor Dependencies

`ProjectController` is constructed entirely through constructor injection. All dependencies are interfaces or `Func` factories, keeping the class testable and avoiding premature instantiation.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:27-34]()

| Parameter | Type | Role |
|---|---|---|
| `commonGui` | `ICommonGui` | Show confirm/error/warning dialogs without knowing the UI toolkit |
| `fs` | `IFilesystemService` | Filesystem operations (used to validate export path settings) |
| `controllerFactory` | `IControllerFactory` | Creates sub-controllers (ROM import dialog, export settings, large file reader) |
| `projectImporterFactoryCreate` | `Func<ImportRomSettings, IProjectFactoryFromRomImportSettings>` | Lazy factory: builds a project from ROM import settings |
| `projectFileManagerCreate` | `Func<IProjectFileManager>` | Lazy factory: creates a file manager for open/save |
| `progressViewFactoryCreate` | `Func<IProgressView>` | Lazy factory: creates a progress bar view for long-running tasks |

The `Func<>` wrapping defers instantiation to the point of use, which is important for objects that own UI resources.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:27-56](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:25-65]()

---

## IControllerFactory and IViewFactory

Two autofactory interfaces are resolved by the DI container to produce controllers and views on demand. See [Dependency Injection and Service Registration](#10) for how these are wired.

```mermaid
classDiagram
    class IControllerFactory {
        +GetAssemblyExporterSettingsController() ILogCreatorSettingsEditorController
        +GetImportRomDialogController() IImportRomDialogController
        +GetLargeFileReaderProgressController() ILargeFilesReaderController
    }

    class IViewFactory {
        +GetImportRomView() IImportRomDialogView
        +GetProgressBarView() IProgressView
        +GetExportDisassemblyView() ILogCreatorSettingsEditorView
        +GetLabelEditorView() ILabelEditorView
        +GetMainGridWindowView() IMainGridWindowView
        +GetAboutView() IFormViewer
        +GetRegionEditorView() IRegionListView
    }

    class ProjectController {
        -controllerFactory IControllerFactory
    }

    ProjectController --> IControllerFactory
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs:62-78]()

---

## The ProjectChangedEvent System

`ProjectController` exposes `event ProjectChangedEvent ProjectChanged` which fires whenever the project lifecycle changes. Subscribers (typically the main window) react by updating their UI state.

**ProjectChangedEventArgs.ProjectChangedType values:**

| Value | When fired |
|---|---|
| `Opened` | After a project is successfully opened or imported |
| `Saved` | Reserved (not explicitly fired in current code; `OnProjectSaved` on the view is called instead) |
| `Imported` | After a BizHawk CDL import completes |
| `Closing` | Just before a project is set to `null` in `CloseProject` |

The event signature is defined at [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:50-51]() and the invocations are at [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:107-113](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:151-157](), and [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:359-365]().

```mermaid
sequenceDiagram
    participant View as "IProjectView"
    participant PC as "ProjectController"
    participant PM as "IProjectFileManager"

    View->>PC: "OpenProject(filename)"
    PC->>PM: "Open(filename)"
    PM-->>PC: "ProjectOpenResult"
    PC->>PC: "OnProjectOpenSuccess(...)"
    PC-->>View: "ProjectChanged (Opened)"
    PC-->>View: "ProjectView.Project = project"
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:58-113](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:34-51]()

---

## DoLongRunningTask Pattern

Any operation that may take noticeable time is wrapped in `DoLongRunningTask`. This method:

1. Creates an `IProgressView` via the `progressViewFactoryCreate` factory.
2. Passes the task `Action` and a description string to `ProjectView.TaskHandler`.
3. Falls back to calling the task directly if `ProjectView.TaskHandler` is `null`.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:44-56]()

The `IProjectView.TaskHandler` delegate is the seam where the UI decides how to display progress (modal dialog, status bar, etc.) without the controller needing to know the mechanism.

**Operations wrapped in DoLongRunningTask:**

| Method | Description string |
|---|---|
| `OpenProject` | `"Opening {filename}..."` |
| `SaveProject` | `"Saving {filename}..."` |
| `WriteAssemblyOutput` (private) | `"Exporting assembly source code..."` |
| `ImportBsnesUsageMap` | `"Import usage map + fixup flags + rescan IN/Out"` |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:44-56](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:63-79](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:130-133](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:223-226](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:288-302]()

---

## ICommonGui: Platform-Agnostic Dialogs

`ICommonGui` abstracts the three most common modal interactions so controllers never reference a UI-toolkit type directly.

[Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:110-117]()

| Method | Usage in ProjectController |
|---|---|
| `PromptToConfirmAction(msg)` | Confirm WRAM label normalization; confirm aborting/retrying invalid export settings |
| `ShowError(msg)` | (Available; used in other parts of the codebase) |
| `ShowWarning(msg)` | (Available) |
| `ShowMessage(msg)` | (Available) |

---

## Key Workflows

### Open Project

```mermaid
flowchart TD
    A["OpenProject(filename)"] --> B["DoLongRunningTask"]
    B --> C["CreateProjectFileManager()"]
    C --> D["IProjectFileManager.Open(filename)"]
    D -->|"success"| E["OnProjectOpenSuccess()"]
    D -->|"exception"| F["ProjectView.OnProjectOpenFail(errorMsg)"]
    E --> G["fire ProjectChanged (Opened)"]
    E --> H["ProjectView.Project = project"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:58-113]()

---

### ROM Import and New Project

```mermaid
flowchart TD
    A["ImportRomAndCreateNewProject(romFilename)"] --> B["SetupImportController()"]
    B --> C["IControllerFactory.GetImportRomDialogController()"]
    C --> D["IImportRomDialogController.PromptUserForImportOptions(romFilename)"]
    D -->|"null = cancelled"| Z["return false"]
    D -->|"ImportRomSettings"| E["CloseProject()"]
    E --> F["projectImporterFactoryCreate(importSettings)"]
    F --> G["IProjectFactoryFromRomImportSettings.Read()"]
    G --> H["OnProjectOpenSuccess()"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:159-187]()

---

### Assembly Export

The export flow has two entry points:

- `ExportAssemblyWithCurrentSettings()` — uses existing `Project.LogWriterSettings`; if invalid, falls back to `ConfirmSettingsThenExportAssembly()`.
- `ConfirmSettingsThenExportAssembly()` — shows the settings editor in a loop until settings are valid or the user aborts.

```mermaid
flowchart TD
    A["ExportAssemblyWithCurrentSettings()"] --> B{"WriteAssemblyOutputIfSettingsValid()"}
    B -->|"valid"| C["WriteAssemblyOutput()"]
    B -->|"invalid"| D["ConfirmSettingsThenExportAssembly()"]
    D --> E["ShowSettingsEditorUntilValid()"]
    E --> F["IControllerFactory.GetAssemblyExporterSettingsController()"]
    F --> G["ILogCreatorSettingsEditorController.PromptSetupAndValidateExportSettings()"]
    G -->|"invalid, user continues"| E
    G -->|"valid"| H["WriteAssemblyOutputIfSettingsValid(newSettings)"]
    H --> I["UpdateExportSettings()"]
    I --> J["SaveProject(...)"]
    J --> C
    C --> K["LogCreator.CreateLog()"]
    K --> L["ProjectView.OnExportFinished(result)"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:371-451]()

---

### Trace Log and CDL Import

`ProjectController` implements `ITraceLogImporters` with three methods. Each delegates to a domain-layer importer class and calls `MarkChanged()` if bytes were modified.

| Method | Importer class | Notes |
|---|---|---|
| `ImportBizHawkCdl` | `BizHawkCdlImporter.Import(...)` | Static import; fires `ProjectChanged (Imported)` |
| `ImportBsnesTraceLogs` | `BsnesTraceLogImporter` | Text-format; uses `ILargeFilesReaderController` for progress |
| `ImportBsnesTraceLogsBinary` | `BsnesTraceLogImporter` | Binary 22-byte packet format; reads files directly |
| `ImportBsnesUsageMap` | `BsnesUsageMapImporter` | Runs `FixMisalignedFlags` + `RescanForInOut` as cleanup |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-352]()

---

## IProjectView Contract

`ProjectController` interacts back with the UI through `IProjectView`. The controller holds a reference via `ProjectView { get; set; }`.

Relevant callbacks on `IProjectView` that `ProjectController` calls:

| Callback | Triggered by |
|---|---|
| `OnProjectOpenFail(errorMsg)` | `OpenProject` on exception |
| `OnProjectOpenWarnings(warnings)` | `OpenProject` when warnings list is non-empty |
| `OnProjectSaved()` | `SaveProject` on success |
| `OnExportFinished(result)` | `WriteAssemblyOutput` after `LogCreator.CreateLog()` |
| `SelectOffset(offset, historyArgs)` | `SelectOffset` delegation |
| `AskToSelectNewRomFilename(...)` | ROM re-link prompt during file open |
| `TaskHandler(task, description, progressView)` | Inside `DoLongRunningTask` |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:44-56](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:81-93](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:121-145](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:207-227]()

---

## Utility Operations on Project Data

Several smaller methods delegate directly to the domain (`ISnesData` via `Project.Data.GetSnesApi()`):

| Method | Domain call | Side-effect |
|---|---|---|
| `FixMisalignedFlags()` | `ISnesData.FixMisalignedFlags()` | Calls `MarkChanged()` if count > 0 |
| `RescanForInOut()` | `ISnesData.RescanInOutPoints()` | Always calls `MarkChanged()` |
| `NormalizeWramLabels()` | `ISnesData.NormalizeWramLabels()` | Prompts via `ICommonGui` first |
| `MarkChanged()` | Sets `Project.Session.UnsavedChanges = true` | Tracks unsaved state |
| `UpdateExportSettings(settings)` | Sets `Project.LogWriterSettings` | Sets `UnsavedChanges` if settings differ |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:243-308]()

---

# Page: ROM Import

# ROM Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Controllers/Diz.Controllers.Test/Diz.Controllers.Test/src/ImportRomDialogontroller.cs](Diz.Controllers/Diz.Controllers.Test/Diz.Controllers.Test/src/ImportRomDialogontroller.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/IImportRomDialogController.cs](Diz.Controllers/Diz.Controllers/src/controllers/IImportRomDialogController.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs](Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs)
- [Diz.Core/serialization/ImportSettings.cs](Diz.Core/serialization/ImportSettings.cs)
- [Diz.Cpu.65816/src/CPU65C816.cs](Diz.Cpu.65816/src/CPU65C816.cs)
- [Diz.Cpu.65816/src/Cpu.cs](Diz.Cpu.65816/src/Cpu.cs)
- [Diz.Cpu.65816/src/CpuUtils.cs](Diz.Cpu.65816/src/CpuUtils.cs)
- [Diz.Cpu.65816/src/CpuVectorTable.cs](Diz.Cpu.65816/src/CpuVectorTable.cs)
- [Diz.Cpu.65816/src/SnesData.cs](Diz.Cpu.65816/src/SnesData.cs)
- [Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs](Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs)
- [Diz.Cpu.65816/src/import/ImportUtils.cs](Diz.Cpu.65816/src/import/ImportUtils.cs)
- [Diz.Cpu.65816/src/import/SnesVectorNames.cs](Diz.Cpu.65816/src/import/SnesVectorNames.cs)

</details>



## Purpose and Scope

This page covers the end-to-end process of importing a raw SNES ROM file into a new DiztinGUIsh project. It describes how the ROM is read and analyzed, how the user is presented with import options, how those options are assembled into `ImportRomSettings`, and how those settings are consumed to construct an initial `Project` object with populated ROM bytes, labels, and header flags.

This page is focused on the *initial project creation path*. For loading an existing saved `.diz` project file (including ROM re-linking and checksum verification), see [Project Files](#6). For emulator trace log import into an existing project, see [Emulator Data Import](#9).

---

## High-Level Workflow

**ROM Import End-to-End Flow**

```mermaid
flowchart TD
    A["User selects ROM filename"] --> B["ImportRomDialogController\n.PromptUserForImportOptions(romFilename)"]
    B --> C["SnesRomImportSettingsBuilder\n.Analyze(romFilename)"]
    C --> D["IReadFromFileBytes\n.ReadRomFileBytes()"]
    D --> E["ISnesRomAnalyzer\n.Analyze(rawRomBytes, filename)"]
    E --> F["Auto-detect RomMapMode,\nRomSpeed, RomSettingsOffset"]
    F --> G["RegenerateCachedVectorTableEntries()"]
    G --> H["IImportRomDialogView\n.ShowAndWaitForUserToConfirmSettings()"]
    H --> I["SyncVectorTableEntriesFromGui()"]
    I --> J["ImportRomDialogController\n.Submit() - validation warnings"]
    J --> K["SnesRomImportSettingsBuilder\n.GenerateSettings()"]
    K --> L["ImportRomSettings"]
    L --> M["SnesProjectFactoryFromRomImportSettings\n.Read()"]
    M --> N["Project with RomBytes,\nRomMapMode, RomSpeed,\nInitialLabels, InitialHeaderFlags"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs:75-102](), [Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs:87-151](), [Diz.Cpu.65816/src/import/ImportUtils.cs:13-51]()

---

## Key Classes and Their Roles

**Class and Interface Relationships**

```mermaid
classDiagram
    class IImportRomDialogController {
        +PromptUserForImportOptions(romFilename) ImportRomSettings
        +Submit() bool
        +Builder ISnesRomImportSettingsBuilder
        +View IImportRomDialogView
        +CartridgeTitle string
        +RomSpeedText string
        +GetDetectionMessage() string
    }
    class ImportRomDialogController {
        -commonGui ICommonGui
        +RomSettingsOffset int
        +IsProbablyValidDetection() bool
        -ReAnalyze()
        -SyncVectorTableEntriesFromGui()
        -Refresh()
    }
    class ISnesRomImportSettingsBuilder {
        +Input ISnesRomAnalyzerData
        +OptionGenerateHeaderFlags bool
        +OptionSelectedRomMapMode RomMapMode
        +OptionGenerateSelectedVectorTableLabels bool
        +Analyze(filename)
        +GenerateSettings() ImportRomSettings
        +OptionClearGenerateVectorTableLabels()
        +OptionSetGenerateVectorTableLabelFor(name, bool)
    }
    class SnesRomImportSettingsBuilder {
        -fileReader IReadFromFileBytes
        -VectorTableForCurrentMapMode IVectorTableCache
        -EnabledVectorEntries List~string~
        -GenerateVectorLabels() Dictionary
        -RegenerateCachedVectorTableEntries()
    }
    class ImportRomSettings {
        +RomFilename string
        +RomBytes List~byte~
        +RomMapMode RomMapMode
        +RomSpeed RomSpeed
        +RomSettingsOffset int
        +InitialLabels Dictionary~int Label~
        +InitialHeaderFlags Dictionary~int FlagType~
    }
    class SnesProjectFactoryFromRomImportSettings {
        +Read() Project
        -baseProjectFactory IProjectFactory
        -importSettings IRomImportSettings
    }

    IImportRomDialogController <|.. ImportRomDialogController
    IImportRomDialogController --> ISnesRomImportSettingsBuilder : "Builder"
    ISnesRomImportSettingsBuilder <|.. SnesRomImportSettingsBuilder
    SnesRomImportSettingsBuilder --> ImportRomSettings : "GenerateSettings()"
    SnesProjectFactoryFromRomImportSettings --> ImportRomSettings : "consumes"
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/IImportRomDialogController.cs:1-23](), [Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs:16-181](), [Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs:13-179](), [Diz.Core/serialization/ImportSettings.cs:1-72](), [Diz.Cpu.65816/src/import/ImportUtils.cs:8-51]()

---

## Entry Point: `IImportRomDialogController`

`IImportRomDialogController` is the top-level interface for the ROM import dialog. The concrete implementation is `ImportRomDialogController`.

**Primary method:**

```
ImportRomSettings PromptUserForImportOptions(string romFilename)
```

Internally, `PromptUserForImportOptions` calls `PromptUserForOptions`, which:

1. Calls `Builder.Analyze(romFilename)` to read the file and run analysis.
2. Fires `OnBuilderInitialized` so the UI can set up initial state.
3. Calls `View.ShowAndWaitForUserToConfirmSettings()` — this is a blocking call that waits for user interaction.
4. On close, calls `Builder.GenerateSettings()` and returns the result.

`Submit()` is called when the user confirms. It runs validation and shows warning prompts via `ICommonGui.PromptToConfirmAction` if:
- `DetectedRomMapModeCorrectly` is `false` (map mode could not be auto-detected).
- The user-selected map mode differs from the auto-detected one.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs:75-171]()

---

## ROM Analysis: `SnesRomImportSettingsBuilder`

`SnesRomImportSettingsBuilder` implements `ISnesRomImportSettingsBuilder` and is the core analysis and configuration component.

### File Reading and Analysis

`Analyze(string romFilename)` uses the injected `IReadFromFileBytes` to load raw bytes, then delegates to `ISnesRomAnalyzer.Analyze(rawRomBytes, filename)`.

After analysis completes, `OnAnalyzed()` is called, which sets `OptionSelectedRomMapMode` to the detected value and triggers `RegenerateCachedVectorTableEntries()`.

`ISnesRomAnalyzer` (accessible via `Builder.Input`) exposes:

| Property | Description |
|---|---|
| `AnalysisResults.RomMapMode` | Auto-detected memory map mode |
| `AnalysisResults.RomSpeed` | Detected ROM speed (SlowROM/FastROM) |
| `AnalysisResults.DetectedRomMapModeCorrectly` | Whether auto-detection succeeded |
| `RomBytes` | Raw byte array of the loaded ROM |
| `RomSettingsOffset` | Computed offset to the SNES header settings block |
| `Filename` | The filename that was analyzed |

Sources: [Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs:53-110]()

### User-Configurable Options

| Property | Default | Description |
|---|---|---|
| `OptionGenerateHeaderFlags` | `true` | Whether to pre-populate `InitialHeaderFlags` from the ROM header region |
| `OptionSelectedRomMapMode` | Auto-detected | Overridable map mode for cases where auto-detect fails |
| `OptionGenerateSelectedVectorTableLabels` | `true` | Whether to generate labels for selected CPU vector table entries |

Sources: [Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs:16-51]()

---

## `ImportRomSettings` Data Model

`ImportRomSettings` is the plain data record produced by `GenerateSettings()` and consumed by `SnesProjectFactoryFromRomImportSettings.Read()`. It implements `IRomImportSettings`.

```
ImportRomSettings
├── RomFilename            string          – path to the source .sfc/.smc file
├── RomBytes               List<byte>      – raw ROM byte content
├── RomMapMode             RomMapMode      – LoRom / HiRom / ExHiRom / etc.
├── RomSpeed               RomSpeed        – SlowROM / FastROM / Unknown
├── RomSettingsOffset      int             – computed via RomUtil.GetRomSettingOffset(RomMapMode)
├── InitialLabels          Dictionary<int, Label>      – keyed by ROM PC offset
└── InitialHeaderFlags     Dictionary<int, FlagType>   – keyed by ROM PC offset
```

> **Note:** `InitialLabels` keys are ROM PC offsets, not SNES addresses. `SnesProjectFactoryFromRomImportSettings.Read()` converts each key via `snesApi.ConvertPCtoSnes()` before inserting into `Data.Labels`.

Sources: [Diz.Core/serialization/ImportSettings.cs:1-72]()

---

## Vector Table Label Generation

When `OptionGenerateSelectedVectorTableLabels` is `true`, `GenerateSettings()` calls `GenerateVectorLabels()`, which filters `VectorTableForCurrentMapMode.Entries` to only those in `EnabledVectorEntries` and creates a `Label` for each.

### Vector Table Layout

The SNES CPU vector table is a fixed-layout structure. `CpuVectorTable` defines 16 entries, grouped into native and emulation modes:

```
RomSettingsOffset
  + 11 (VectorTableSettingsOffset)
  + (index × 2)
= absolute ROM offset of that vector entry
```

**SNES Vector Table Entries**

| Index | Name (from `SnesVectorNames`) | SNES Address | Used by SNES? |
|---|---|---|---|
| 0 | `Native_Reserved1__ignored` | $FFE0 | No |
| 1 | `Native_Reserved2__ignored` | $FFE2 | No |
| 2 | `Native_COP` | $FFE4 | Yes |
| 3 | `Native_BRK` | $FFE6 | Yes |
| 4 | `Native_ABORT__ignored` | $FFE8 | No |
| 5 | `Native_NMI` | $FFEA | Yes |
| 6 | `Native_RESET__ignored` | $FFEC | No |
| 7 | `Native_IRQ` | $FFEE | Yes |
| 8 | `Emulation_Reserved1__ignored` | $FFF0 | No |
| 9 | `Emulation_Reserved2__ignored` | $FFF2 | No |
| 10 | `Emulation_COP` | $FFF4 | No |
| 11 | `Emulation_Reserved3__ignored` | $FFF6 | No |
| 12 | `Emulation_ABORT__ignored` | $FFF8 | No |
| 13 | `Emulation_NMI` | $FFFA | No |
| 14 | `Emulation_RESET` | $FFFC | **Yes** — main entry point |
| 15 | `Emulation_IRQBRK` | $FFFE | Yes |

The label name stored in `InitialLabels` matches the string constant from `SnesVectorNames`, e.g. `"Emulation_RESET"`.

Sources: [Diz.Cpu.65816/src/CpuVectorTable.cs:1-56](), [Diz.Cpu.65816/src/import/SnesVectorNames.cs:1-30](), [Diz.Cpu.65816/src/import/ImportRomSettingsBuilder.cs:153-177]()

### Vector Entry Sync with the View

`ImportRomDialogController` keeps builder state synchronized with the UI view. Each time the view changes, `SyncVectorTableEntriesFromGui()` calls `Builder.OptionClearGenerateVectorTableLabels()` then re-adds each entry from `View.EnabledVectorTableEntries`.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs:128-135]()

---

## Project Construction: `SnesProjectFactoryFromRomImportSettings`

`SnesProjectFactoryFromRomImportSettings` takes a completed `IRomImportSettings` and a `IProjectFactory`, and builds an initial `Project` object.

**`Read()` sequence:**

```mermaid
sequenceDiagram
    participant C as "caller"
    participant F as "SnesProjectFactoryFromRomImportSettings"
    participant P as "IProjectFactory.Create()"
    participant S as "snesApi (SnesApi)"
    participant D as "project.Data"

    C->>F: "Read()"
    F->>P: "Create()"
    P-->>F: "project (Project)"
    F->>S: "RomMapMode = importSettings.RomMapMode"
    F->>S: "RomSpeed = importSettings.RomSpeed"
    F->>D: "RomBytes.CreateRomBytesFromRom(importSettings.RomBytes)"
    loop "each InitialLabel (romOffset, label)"
        F->>S: "ConvertPCtoSnes(romOffset)"
        F->>D: "Labels.AddLabel(snesAddress, label)"
    end
    loop "each InitialHeaderFlag (offset, flagType)"
        F->>S: "SetFlag(offset, flagType)"
    end
    F->>S: "CacheVerificationInfoFor(project)"
    Note over S: "stores RomCheckSumsFromRomBytes\nand CartridgeTitleName into project"
    F-->>C: "project"
```

`CacheVerificationInfoFor(project)` records the computed ROM checksum and cartridge title into the project's `ISnesCachedVerificationInfo` fields. These are serialized with the `.diz` file and used later to verify the correct ROM is reattached on project load (see [Project Files](#6)).

Sources: [Diz.Cpu.65816/src/import/ImportUtils.cs:8-51](), [Diz.Cpu.65816/src/SnesData.cs:594-605]()

---

## View Interface

The dialog UI is abstracted behind `IImportRomDialogView`. The controller interacts with it through:

| Member | Purpose |
|---|---|
| `ShowAndWaitForUserToConfirmSettings()` | Displays the dialog; returns `true` if user confirms |
| `RefreshUi()` | Called by controller when builder state changes |
| `EnabledVectorTableEntries` | `IReadOnlyList<string>` of currently checked vector entry names |

The controller registers to `Builder.PropertyChanged` during the dialog lifetime and calls `Refresh()` on any change, which in turn calls both `View.RefreshUi()` and `SyncVectorTableEntriesFromGui()`.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ImportROMDialogController.cs:108-135]()

---

## Testing

`ImportRomDialogControllerTest` in `Diz.Controllers.Test` uses `ContainerFixture` (LightInject-based) with a mock `IImportRomDialogView` and a mock `IReadFromFileBytes` backed by `SampleRomTestDataFixture`. Key test cases:

| Test | What it verifies |
|---|---|
| `Defaults` | `generatedSettings.RomBytes` matches sample ROM; filename is preserved |
| `WithNoLabels` | Calling `OptionClearGenerateVectorTableLabels()` produces empty `InitialLabels` |
| `WithTwoLabels` | View returning two enabled entries produces exactly two labels |
| `LabelGenerationDisable` | `OptionGenerateSelectedVectorTableLabels = false` produces zero labels regardless of view state |
| `ControllerProperties` | `CartridgeTitle`, `RomSettingsOffset`, detected `RomMapMode` and `RomSpeed` all match expected sample values |

Sources: [Diz.Controllers/Diz.Controllers.Test/Diz.Controllers.Test/src/ImportRomDialogontroller.cs:1-146]()

---

# Page: Assembly Export

# Assembly Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs](Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs](Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs)
- [Diz.Core/export/LogWriterSettings.cs](Diz.Core/export/LogWriterSettings.cs)
- [Diz.Core/export/LogWriterSettingsValidator.cs](Diz.Core/export/LogWriterSettingsValidator.cs)
- [Diz.Test/Resources/asartestrun.asm](Diz.Test/Resources/asartestrun.asm)
- [Diz.Test/Resources/emptyrom.asm](Diz.Test/Resources/emptyrom.asm)
- [Diz.Test/Resources/serialize-dictionary-test.xml](Diz.Test/Resources/serialize-dictionary-test.xml)
- [Diz.Test/Utils/LogWriterHelper.cs](Diz.Test/Utils/LogWriterHelper.cs)
- [Diz.Test/Utils/TestUtil.cs](Diz.Test/Utils/TestUtil.cs)

</details>



## Purpose and Scope

This page documents the assembly disassembly export subsystem: the format-string language that controls output layout, the `LogWriterSettings` record, the validation system, the `LogCreator` class that performs the actual assembly generation, and the `ProjectController` methods that orchestrate the export workflow.

This page focuses on the export data pipeline. For the UI dialog that configures export settings, see [WinForms User Interface](#8). For how per-byte flags drive what gets emitted per line, see [ROM Byte Flags and Metadata](#3.2). For the application controller layer in general, see [Application Controllers](#7).

---

## Format String Language

`LogWriterSettings.Format` is a single string that defines the column layout of every emitted line. Each column is expressed as a percent-delimited token of the form `%token:width%`, where `width` is optional and controls minimum field width (negative = left-align).

The default format string is defined in [`Diz.Core/export/LogWriterSettings.cs:24`]():

```
%label:-22% %code:37%;%pc%|%bytes%|%ia%; %comment%
```

### Available Tokens

| Token | Description |
|---|---|
| `%label%` | Label name at this address, or blank |
| `%code%` | Assembled instruction or data directive |
| `%pc%` | SNES program counter in hex |
| `%bytes%` | Raw ROM bytes in hex |
| `%ia%` | Intermediate/effective address in hex |
| `%comment%` | User-supplied comment annotation |

Width is appended after a colon inside the token: `%label:-22%` means left-align in a 22-character field.

### Example Output

The following output (from [`Diz.Test/Resources/asartestrun.asm`]()) illustrates the default format:

```
                       STA.W SNES_VMADDL                    ;C00000|8D1621  |002116;
```

Broken down:

| Column | Value |
|---|---|
| `%label:-22%` | *(empty, 22 chars)* |
| `%code:37%` | `STA.W SNES_VMADDL` (padded to 37) |
| `%pc%` | `C00000` |
| `%bytes%` | `8D1621` |
| `%ia%` | `002116` |
| `%comment%` | *(empty)* |

Sources: [`Diz.Core/export/LogWriterSettings.cs:24`](), [`Diz.Test/Resources/asartestrun.asm:1-9`]()

---

## LogWriterSettings

`LogWriterSettings` is a C# `record` type defined in [`Diz.Core/export/LogWriterSettings.cs`](). Being a record, it supports `with`-expression copying, which is used in the controller when making an editable copy of the current settings.

### Properties

| Property | Type | Default | Serialized |
|---|---|---|---|
| `Format` | `string` | `DefaultStr` | Yes |
| `DataPerLine` | `int` | `8` | Yes |
| `Unlabeled` | `FormatUnlabeled` | `ShowInPoints` | Yes |
| `Structure` | `FormatStructure` | `OneBankPerFile` | Yes |
| `FileOrFolderOutPath` | `string` | `"export\\"` | Yes |
| `OutputToString` | `bool` | `false` | Yes |
| `ErrorFilename` | `string` | `"errors.txt"` | Yes |
| `BaseOutputPath` | `string?` | `null` | **No** (`[XmlIgnore]`) |
| `SuppressSingleFileModeDisabledError` | `bool` | `false` | **No** (`[XmlIgnore]`) |
| `AppendFlagTypeToComment` | `bool` | `false` | **No** (`[XmlIgnore]`) |
| `RomSizeOverride` | `int` | `-1` | Yes |
| `NewLine` | `bool` | `false` | Yes |
| `OutputExtraWhitespace` | `bool` | `true` | Yes |
| `GenerateFullLine` | `bool` | `true` | Yes |
| `IncludeUnusedLabels` | `bool` | `false` | Yes |
| `PrintLabelSpecificComments` | `bool` | `false` | Yes |
| `GeneratePlusMinusLabels` | `bool` | `true` | Yes |

### Enumerations

**`FormatUnlabeled`** — controls which unlabeled bytes are emitted:

| Value | Meaning |
|---|---|
| `ShowAll` | Emit all bytes regardless of labels |
| `ShowInPoints` | Only emit bytes that are branch/call targets |
| `ShowNone` | Suppress all unlabeled output |

**`FormatStructure`** — controls output file layout:

| Value | Meaning |
|---|---|
| `SingleFile` | Everything into one `.asm` file |
| `OneBankPerFile` | One file per SNES ROM bank |

### Path Resolution

`BuildFullOutputPath()` ([`Diz.Core/export/LogWriterSettings.cs:85-103`]()) resolves the final output path by combining `BaseOutputPath` (not serialized; set at runtime relative to the project directory) and `FileOrFolderOutPath` (serialized; relative path stored in the project file). If `FileOrFolderOutPath` is already an absolute path, `BaseOutputPath` is ignored.

`WithPathRelativeTo()` ([`Diz.Core/export/LogWriterSettings.cs:78-83`]()) returns a new copy of the settings with `FileOrFolderOutPath` converted to a relative path and `BaseOutputPath` set.

Sources: [`Diz.Core/export/LogWriterSettings.cs:1-113`]()

---

## Validation

`LogWriterSettingsValidator` ([`Diz.Core/export/LogWriterSettingsValidator.cs:8-16`]()) uses FluentValidation's `AbstractValidator<T>` and branches based on the `OutputToString` flag.

**Diagram: Validator Class Hierarchy**

```mermaid
classDiagram
    class LogWriterSettingsValidator {
        +LogWriterSettingsValidator(IFilesystemService fs)
        branches on OutputToString
    }
    class LogWriterSettingsOutputString {
        +validates Structure != OneBankPerFile
        +validates FileOrFolderOutPath empty
    }
    class LogWriterSettingsOutputMultipleFiles {
        -IFilesystemService fs
        +validates FileOrFolderOutPath not empty
        +validates output directory exists on disk
        +validates path looks like a directory
    }
    LogWriterSettingsValidator --> LogWriterSettingsOutputString : "when OutputToString == true"
    LogWriterSettingsValidator --> LogWriterSettingsOutputMultipleFiles : "when OutputToString == false"
```

### Rules by Mode

**String output mode** (`OutputToString == true`):
- `Structure` must not be `OneBankPerFile`
- `FileOrFolderOutPath` must be empty

**File output mode** (`OutputToString == false`):
- `FileOrFolderOutPath` must not be empty
- The resolved output directory must exist on disk (checked via `IFilesystemService.DirectoryExists`)
- When `Structure == OneBankPerFile`, the path must look like a directory (no file extension)

`LogWriterSettings.Validate(IFilesystemService)` and `IsValid(IFilesystemService)` are convenience wrappers that instantiate the validator and return the result ([`Diz.Core/export/LogWriterSettings.cs:106-112`]()).

Sources: [`Diz.Core/export/LogWriterSettingsValidator.cs:1-71`](), [`Diz.Core/export/LogWriterSettings.cs:106-112`]()

---

## LogCreator and LogCreatorByteSource

`LogCreator` lives in the `Diz.LogWriter` project and is the core engine that walks ROM bytes and emits formatted assembly text. It is constructed directly (not through DI) at the point of use.

**Diagram: LogCreator Data Flow**

```mermaid
flowchart LR
    A["Data (IData)"] --> B["LogCreatorByteSource"]
    C["LogWriterSettings"] --> D["LogCreator"]
    B --> D
    D -- "CreateLog()" --> E["LogCreatorOutput.OutputResult"]
    E --> F["AssemblyOutputStr (string)"]
    E --> G["ErrorCount (int)"]
    E --> H["LogCreator (back-reference)"]
```

Key code objects:

| Class/Member | Role |
|---|---|
| `LogCreator` | Iterates all ROM bytes, applies format string, emits lines |
| `LogCreator.Settings` | `LogWriterSettings` controlling format and output target |
| `LogCreator.Data` | `LogCreatorByteSource` wrapping `IData` |
| `LogCreatorByteSource` | Adapter from `IData` (project data model) to the log writer |
| `LogCreatorOutput.OutputResult` | Returned by `CreateLog()`; holds string output or file handles |
| `OutputResult.AssemblyOutputStr` | Populated when `OutputToString == true` |
| `OutputResult.ErrorCount` | Count of errors encountered during export |

Usage pattern (as seen in tests at [`Diz.Test/Utils/LogWriterHelper.cs:127-141`]()):

```csharp
var logCreator = new LogCreator
{
    Data = new LogCreatorByteSource(inputRom),
    Settings = new LogWriterSettings {
        OutputToString = true,
        Structure = LogWriterSettings.FormatStructure.SingleFile,
    }
};
var result = logCreator.CreateLog();
```

Sources: [`Diz.Test/Utils/LogWriterHelper.cs:126-141`](), [`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:215-227`]()

---

## Export Workflow in ProjectController

`ProjectController` ([`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs`]()) owns all export orchestration. Settings are stored on `Project.LogWriterSettings` and persisted with the project file.

**Diagram: Export Method Call Graph**

```mermaid
flowchart TD
    A["ExportAssemblyWithCurrentSettings()"] --> B{"current settings valid?"}
    B -- "yes" --> E["WriteAssemblyOutputIfSettingsValid(settings)"]
    B -- "no" --> C["ConfirmSettingsThenExportAssembly()"]
    C --> D["ShowSettingsEditorUntilValid()"]
    D --> F["ShowExportSettingsEditor()"]
    F --> G["ILogCreatorSettingsEditorController\n.PromptSetupAndValidateExportSettings()"]
    G -- "user confirms" --> H{"settings.IsValid(fs)?"}
    H -- "no" --> I["PromptUserTryAgainOrAbortExport()"]
    I -- "retry" --> F
    I -- "abort" --> Z["return null"]
    H -- "yes" --> E
    E --> J["UpdateExportSettings(settings)"]
    J --> K["SaveProject(filename)"]
    K --> L["WriteAssemblyOutput()"]
    L --> M["new LogCreator { Settings, Data }"]
    M --> N["DoLongRunningTask: lc.CreateLog()"]
    N --> O["ProjectView.OnExportFinished(result)"]
```

Sources: [`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:210-451`]()

### Key Methods

| Method | Signature | Purpose |
|---|---|---|
| `ExportAssemblyWithCurrentSettings` | `bool` | Tries current saved settings; falls back to settings editor if invalid |
| `ConfirmSettingsThenExportAssembly` | `bool` | Always shows settings editor first, then exports |
| `ShowSettingsEditorUntilValid` | `LogWriterSettings?` | Loops the settings editor until valid or user aborts |
| `WriteAssemblyOutputIfSettingsValid` | `bool` | Guards export behind settings validity check |
| `WriteAssemblyOutput` | `void` | Constructs `LogCreator`, runs `CreateLog()` via `DoLongRunningTask` |
| `UpdateExportSettings` | `void` | Saves new settings to `Project.LogWriterSettings`, marks project changed |

The private `WriteAssemblyOutput(LogWriterSettings, bool)` ([`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:215-227`]()) is the terminal step. It constructs `LogCreator` with the current `Project.Data` wrapped in `LogCreatorByteSource`, calls `CreateLog()`, and dispatches the result to `ProjectView.OnExportFinished`.

Sources: [`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:371-451`]()

---

## Settings Editor Controller

The settings editor dialog is abstracted behind `ILogCreatorSettingsEditorController` ([`Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:143-155`]()).

| Member | Type | Description |
|---|---|---|
| `Settings` | `LogWriterSettings` | The settings being edited |
| `KeepPathsRelativeToThisPath` | `string` | Project directory; paths stored relative to this |
| `View` | `ILogCreatorSettingsEditorView` | The UI dialog view |
| `PromptSetupAndValidateExportSettings()` | `bool` | Shows dialog; returns true if user confirmed valid settings |
| `EnsureSelectRealOutputDirectory(bool)` | `bool` | Prompts for a real output directory if not set |
| `GetSampleOutput()` | `string` | Generates a preview of the current format string |

`ProjectController` creates this controller via `controllerFactory.GetAssemblyExporterSettingsController()` and operates on a `with`-copy of the project settings to avoid mutating state until the user confirms ([`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:441-451`]()).

Sources: [`Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:143-155`](), [`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:432-451`]()

---

## Component Relationships

**Diagram: Assembly Export Component Map**

```mermaid
classDiagram
    class ProjectController {
        +WriteAssemblyOutput()
        +UpdateExportSettings(LogWriterSettings)
        +ConfirmSettingsThenExportAssembly() bool
        +ExportAssemblyWithCurrentSettings() bool
        -ShowSettingsEditorUntilValid() LogWriterSettings
        -WriteAssemblyOutputIfSettingsValid(LogWriterSettings) bool
    }
    class LogWriterSettings {
        +Format string
        +DataPerLine int
        +Structure FormatStructure
        +Unlabeled FormatUnlabeled
        +FileOrFolderOutPath string
        +BaseOutputPath string
        +OutputToString bool
        +IsValid(IFilesystemService) bool
        +BuildFullOutputPath() string
        +WithPathRelativeTo(string, string) LogWriterSettings
    }
    class LogWriterSettingsValidator {
        +Validate(LogWriterSettings) ValidationResult
    }
    class LogWriterSettingsOutputString {
    }
    class LogWriterSettingsOutputMultipleFiles {
    }
    class LogCreator {
        +Settings LogWriterSettings
        +Data LogCreatorByteSource
        +CreateLog() OutputResult
    }
    class LogCreatorByteSource {
        +LogCreatorByteSource(IData data)
    }
    class OutputResult {
        +AssemblyOutputStr string
        +ErrorCount int
        +LogCreator LogCreator
    }
    class ILogCreatorSettingsEditorController {
        +Settings LogWriterSettings
        +KeepPathsRelativeToThisPath string
        +PromptSetupAndValidateExportSettings() bool
        +GetSampleOutput() string
    }

    ProjectController --> LogWriterSettings : "reads/writes Project.LogWriterSettings"
    ProjectController --> LogCreator : "constructs and calls CreateLog()"
    ProjectController --> ILogCreatorSettingsEditorController : "via controllerFactory"
    LogCreator --> LogCreatorByteSource : "reads bytes from"
    LogCreator --> LogWriterSettings : "uses for format/output"
    LogCreator --> OutputResult : "produces"
    LogWriterSettings --> LogWriterSettingsValidator : "validated by"
    LogWriterSettingsValidator --> LogWriterSettingsOutputString : "includes when OutputToString"
    LogWriterSettingsValidator --> LogWriterSettingsOutputMultipleFiles : "includes otherwise"
```

Sources: [`Diz.Core/export/LogWriterSettings.cs`](), [`Diz.Core/export/LogWriterSettingsValidator.cs`](), [`Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs`](), [`Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs`]()

---

## Output Modes Summary

| Mode | `OutputToString` | `Structure` | Output destination |
|---|---|---|---|
| In-memory string | `true` | `SingleFile` | `OutputResult.AssemblyOutputStr` |
| Single file on disk | `false` | `SingleFile` | One `.asm` file at `BuildFullOutputPath()` |
| One file per bank | `false` | `OneBankPerFile` | One `.asm` file per ROM bank in output directory |

The `SuppressSingleFileModeDisabledError` flag ([`Diz.Core/export/LogWriterSettings.cs:45`]()) is an `[XmlIgnore]` workaround used in tests to allow `SingleFile` mode without triggering the validator error that would normally block it.

Sources: [`Diz.Core/export/LogWriterSettings.cs:36-47`](), [`Diz.Test/Utils/LogWriterHelper.cs:131-135`]()

---

# Page: WinForms User Interface

# WinForms User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitignore](.gitignore)
- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.App.Winforms/build/TidyPublishDir.targets](Diz.App.Winforms/build/TidyPublishDir.targets)
- [Diz.App.Winforms/dist/docs/HELP.md](Diz.App.Winforms/dist/docs/HELP.md)
- [Diz.App.Winforms/dist/docs/hardware_registers.csv](Diz.App.Winforms/dist/docs/hardware_registers.csv)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [README.md](README.md)

</details>



This page documents the `Diz.App.Winforms` application from a user and developer perspective: the main window's column layout, menus, modal dialogs, keyboard shortcuts, and the supporting UI infrastructure (interfaces and view factory). It covers end-to-end workflows such as creating a new project, stepping through code, marking data, and exporting a disassembly.

For the controller layer that backs these views, see [Application Controllers](#7). For the assembly export format options surfaced through the Export Disassembly dialog, see [Assembly Export](#7.2). For ROM import settings, see [ROM Import](#7.1). For project file handling, see [Project Files](#6).

---

## Application Entry Point

The entry point project is `Diz.App.Winforms`. Version metadata is assembled by `AppVersionInfo` ([Diz.App.Winforms/AppVersionInfo.cs:8-40]()), which reads Git tag, branch, commit, and repo URL via `ThisAssembly.Git.*` at startup, and exposes both a short version string and a multi-line build description through the `IAppVersionInfo` interface.

On publish, the `TidyPublishDir` MSBuild target ([Diz.App.Winforms/build/TidyPublishDir.targets:10-78]()) reorganises the output directory: the main executable is renamed to `DIZ.exe`, Markdown docs are placed in `docs\`, and empty directories are removed.

---

## UI Architecture Overview

The WinForms layer is structured around a factory interface (`IViewFactory`) and corresponding controller factory (`IControllerFactory`). Every dialog or panel is accessed through a typed factory method, keeping the controller layer decoupled from concrete WinForms types.

**Diagram: View Factory and View Interface Hierarchy**

```mermaid
graph TD
    IViewFactory["IViewFactory"]
    IControllerFactory["IControllerFactory"]

    IViewFactory -->|"GetMainGridWindowView()"| IMainGridWindowView["IMainGridWindowView"]
    IViewFactory -->|"GetImportRomView()"| IImportRomDialogView["IImportRomDialogView"]
    IViewFactory -->|"GetProgressBarView()"| IProgressView["IProgressView"]
    IViewFactory -->|"GetExportDisassemblyView()"| ILogCreatorSettingsEditorView["ILogCreatorSettingsEditorView"]
    IViewFactory -->|"GetLabelEditorView()"| ILabelEditorView["ILabelEditorView"]
    IViewFactory -->|"GetAboutView()"| IFormViewer["IFormViewer"]
    IViewFactory -->|"GetRegionEditorView()"| IRegionListView["IRegionListView"]

    IControllerFactory -->|"GetAssemblyExporterSettingsController()"| ILogCreatorSettingsEditorController["ILogCreatorSettingsEditorController"]
    IControllerFactory -->|"GetImportRomDialogController()"| IImportRomDialogController["IImportRomDialogController"]
    IControllerFactory -->|"GetLargeFileReaderProgressController()"| ILargeFilesReaderController["ILargeFilesReaderController"]

    IProgressView --> IFormViewer
    IProgressView --> IModalDialog["IModalDialog"]
    ILabelEditorView --> IFormViewer
    IRegionListView --> IFormViewer
    ILogCreatorSettingsEditorView --> IFormViewer
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs:62-79](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:1-138]()

---

## Main Grid Window

The main window contains a single large scrollable table where **one row equals one ROM byte**. Instructions span multiple rows (opcode row plus one row per operand byte). All annotation work is done directly in this grid.

### Column Layout

| Column | Header | Description |
|--------|--------|-------------|
| 1 | **Label** | User-editable label for this SNES address. Exported as an assembler label. |
| 2 | **PC** | SNES address (program counter) of this byte, in hex. |
| 3 | **@** | ASCII character representation of the raw byte value. |
| 4 | **#** | Raw byte value. Display base (hex/dec/bin) is configurable via Tools → Constants. |
| 5 | **\<\*\>** | `InOutPoint` flags: `>` = in-point, `<` = out-point, `X` = end-point, `*` = read-point. |
| 6 | **Instruction** | Decoded instruction mnemonic for the byte if treated as an opcode. Highlighted yellow if DiztinGUIsh considers the instruction risky. |
| 7 | **IA** | Intermediate address calculated from the instruction and current register state. For pointer types, shows the pointer value directly. |
| 8 | **Flag** | `FlagType` assigned to this byte (Unreached, Opcode, Operand, Data8/16/24/32, Pointer16/24/32, Text, Graphics, Empty, etc.). |
| 9 | **B** | `DataBank` register value assumed at this byte. Yellow = byte stores B (PHB); red = byte writes B (PLB/MVP/MVN). |
| 10 | **D** | `DirectPage` register value. Yellow = byte stores D (PHD/TDC); red = byte writes D (PLD/TCD). |
| 11 | **M** | `MFlag` state. Yellow = byte stores P (PHP); red = byte writes P (PLP/REP/SEP). |
| 12 | **X** | `XFlag` state. Same highlighting rules as M. |
| 13 | **Comment** | User-editable comment text. Output in disassembly only on bytes that start a line. |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:72-188]()

### Cell Highlighting

- **Green** — cell is currently editable (Label or Comment column selected).
- **Pink** — cells whose SNES address matches the intermediate address of the currently selected instruction, and vice versa.
- **Yellow** — instruction is flagged as risky (rare opcode suggesting potential desync).

### Status Bar

Displays the count of bytes reached and the currently selected marking `FlagType`.

---

## Flag Types

The Flag column directly corresponds to the `FlagType` (also called `TypeFlag`) enum in the core data model (see [ROM Byte Flags and Metadata](#3.2) for the full enum definition).

| Flag | Meaning |
|------|---------|
| `Unreached` | Default. Byte not yet classified. |
| `Opcode` | Start of a 65816 instruction. |
| `Operand` | Continuation byte of the preceding opcode. |
| `Data8` | Generic 8-bit data. |
| `Graphics` | 8-bit data interpreted as tile graphics. |
| `Music` | 8-bit data interpreted as audio. |
| `Empty` | 8-bit filler/padding. |
| `Data16` | Generic 16-bit (2-byte) data. |
| `Pointer16` | Lower 16 bits of a pointer; bank from `DataBank`. |
| `Data24` | Generic 24-bit (3-byte) data. |
| `Pointer24` | Full 24-bit pointer. |
| `Data32` | Generic 32-bit (4-byte) data. |
| `Pointer32` | 24-bit pointer followed by a filler byte. |
| `Text` | 8-bit ASCII text data. |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:128-147]()

---

## Menus

### File Menu

| Item | Action |
|------|--------|
| New Project | Opens ROM selection dialog → Import ROM dialog |
| Open Project | Opens an existing `.diz` or `.dizraw` project file |
| Save / Save As | Saves the current project |
| Export Disassembly | Opens `ILogCreatorSettingsEditorView` |
| Exit | Closes the application |

### Tools Menu

| Item | Action |
|------|--------|
| Visual Map | Opens the Visual Map view |
| Constants | Changes the display base for the raw byte column (hex / decimal / binary) |
| Options → Move With Step | Toggle: when enabled, the selection advances to the byte after the last modified byte after auto-step or mark-many |

### Edit Menu

Accessible options include selecting the active `FlagType` marker via **Edit → Select Marker**, and the misalignment/in-out-point utilities described below.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:26-36]()

---

## New Project Workflow

```mermaid
sequenceDiagram
    participant User
    participant MainWindow["MainWindow"]
    participant ImportRomDialog["IImportRomDialogView"]
    participant IImportRomDialogController
    participant SnesRomImportSettingsBuilder["ISnesRomImportSettingsBuilder"]
    participant SnesProjectFactory["SnesProjectFactoryFromRomImportSettings"]

    User->>MainWindow: "File → New Project"
    MainWindow->>ImportRomDialog: "ShowAndWaitForUserToConfirmSettings()"
    ImportRomDialog->>IImportRomDialogController: "PromptUserForImportOptions()"
    IImportRomDialogController->>SnesRomImportSettingsBuilder: "auto-detect RomMapMode"
    SnesRomImportSettingsBuilder-->>ImportRomDialog: "populate ROM name, mode, vectors"
    User->>ImportRomDialog: "select map mode, check vector table entries"
    ImportRomDialog-->>IImportRomDialogController: "confirmed settings"
    IImportRomDialogController->>SnesProjectFactory: "Read(ImportRomSettings)"
    SnesProjectFactory-->>MainWindow: "new Project with RomBytes, labels, header flags"
```

Steps from the user's perspective:

1. **Select ROM file** — file picker dialog opens.
2. **Import ROM dialog** — shows ROM internal name, auto-detected mapping mode (LoROM, HiROM, ExHiROM, ExLoROM, SA-1, SuperFX), and a table of CPU vector table entries.
3. **Mapping mode** — user can override if auto-detection is wrong. The internal ROM name updates to confirm the correct mode.
4. **Vector table checkboxes** — checking a vector auto-generates a label at the vector's target address (e.g. `Native_NMI`).
5. **Header flags checkbox** — if checked, flags the entire SNES internal header region automatically.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:48-66](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:101-108]()

---

## Keyboard Shortcuts

### Stepping

| Key | Action |
|-----|--------|
| `S` | **Step** — mark current byte as opcode + operands, advance to next instruction |
| `I` | **Step In** — step and jump to the intermediate address of the current instruction |
| `A` | **Auto Step (Safe)** — step automatically, follow jumps/calls, stop on ambiguity |
| `Ctrl+A` | **Auto Step (Harsh)** — step linearly through bytes regardless of jumps, asks for a count |

**Auto Step (Safe)** (`AutoStepSafe` / `AutoStepper65816`) simulates execution: follows jumps, saves/restores the call stack and P register, stops at indirect jumps, infinite loops, risky opcodes, or already-marked bytes.

**Auto Step (Harsh)** (`AutoStepHarsh`) marks bytes linearly without regard to control flow. It updates M and X flags on REP/SEP, overwrites existing flags, and requires a user-specified byte count.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:204-250]()

### Navigation (Goto)

| Key | Action |
|-----|--------|
| `Ctrl+G` | Open Goto dialog (enter SNES address or ROM offset, hex or decimal) |
| `T` | Jump to the intermediate address of the selected instruction |
| `U` | Jump to the first unreached byte in the ROM |
| `H` | Jump to the nearest unreached block before the current address |
| `N` | Jump to the nearest unreached block after the current address |
| `F3` | Jump to the next **Unreached In Point** (useful after tracelog import) |
| `Alt+←` / `Alt+→` | Navigate backward/forward through address history |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:254-274]()

### Marking

| Key | Action |
|-----|--------|
| `K` | Mark current byte (and implied continuation bytes) with the selected `FlagType` |
| `Ctrl+K` | Open **Mark Many** window — mark a range by SNES address or ROM offset |
| `B` | Jump cursor to the Data Bank cell of the selected row |
| `D` | Jump cursor to the Direct Page cell |
| `M` | Jump cursor to the M flag cell |
| `X` | Jump cursor to the X flag cell |
| `Ctrl+B/D/M/X` | Open Mark Many with that register pre-selected |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:277-292]()

### Labels and Comments

| Key | Action |
|-----|--------|
| `L` | Move cursor focus to the Label cell of the selected row |
| `C` | Move cursor focus to the Comment cell |

Valid label characters are `a-z A-Z 0-9 _`. Invalid characters are converted to `_`. Sublabels (`.foo`) and relative labels (`+`/`-`) are not supported.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:296-314]()

### Maintenance Utilities

| Key | Action |
|-----|--------|
| `Ctrl+F` | Open **Fix Misaligned Flags** window — scans for or auto-fixes flag misalignments |
| `Ctrl+P` | Open **Rescan for In/Out Points** window — clears all `InOutPoint` flags and regenerates from current `FlagType` assignments |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:318-358]()

---

## Secondary Windows

### Goto Window

Accepts a SNES address or ROM file offset in either hex or decimal. Navigates the main grid to that byte.

### Mark Many Window (`IMarkManyView`)

Opened via `Ctrl+K` or `Ctrl+B/D/M/X`. Configures a `MarkCommand.MarkManyProperty` and a target value, then applies it across a user-specified address range. Range endpoints can be given as start+end or start+length. The view interface is `IMarkManyView<TDataSource>` ([Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:43-52]()).

### Label List Window (`ILabelEditorView`)

Shows all labels in the project as a sortable two-column table (SNES address, label name). Supports:

- **Jump to** — navigates the main window to the label's address.
- **Import** — loads labels from a `.csv` file (format: `snes_address,label_name`) or from a BSNES symbol file.
- **Export** — writes all labels to a `.csv` file in the same format.
- **Inline editing** — double-click a row to edit; `Del` to remove; append a row to add new labels.
- **Duplicate detection** — rows with duplicate label names are highlighted in yellow.

The `ILabelEditorView` interface exposes `PromptForCsvFilename()`, `ShowLineItemError()`, `SetProjectController()`, `RepopulateFromData()`, `RebindProject()`, and several `FocusOrCreateLabel*` methods ([Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:79-93]()).

### Export Disassembly Window (`ILogCreatorSettingsEditorView`)

Configures `LogWriterSettings` and invokes the `LogCreator` pipeline. Key options:

- **Output format string** — percent-delimited column tokens (`%label%`, `%code%`, `%pc%`, `%bytes%`, `%ia%`, `%comment%`, `%b%`, `%d%`, `%m%`, `%x%`) with optional `:length` alignment suffixes.
- **Unlabeled instructions** — Create All / In Points Only / None.
- **Bank structure** — single file or one file per bank (generates `main.asm` + `labels.asm`).
- **Max data bytes per line** — controls line grouping of data directives.
- **Generate all labels** — outputs `labels.csv` and `all-labels.txt` for labels not referenced in code.

See [Assembly Export](#7.2) for the full format specification.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:473-530](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:119-131]()

### Visual Map Window

A graphical overview of the entire ROM showing which bytes are marked as which `FlagType`. Used to judge disassembly coverage at a glance and to observe real-time updates during live tracelog capture (see [Emulator Data Import](#9)).

### About Window

Displays the multi-line build description from `AppVersionInfo.GetVersionInfo(FullDescription)`, including git tag, branch, commit date, and save-format version ([Diz.App.Winforms/AppVersionInfo.cs:13-29]()).

### Region Editor Window (`IRegionListView`)

Lists the project's `IRegion` objects (SNES address ranges with names, export-to-separate-file flags, and priority). Bound to the `Data.Regions` observable collection ([Diz.Core/model/snes/Data.cs:71-76]()).

---

## hardware_registers.csv Label Import

The distribution package ships a pre-built label file at [Diz.App.Winforms/dist/docs/hardware_registers.csv](). Its format matches the Label List import format exactly:

```
snes_address,label_name
002100,SNES_INIDISP
002101,SNES_OBJSEL
...
```

Importing this file via the Label List window's **Import** button populates all standard SNES hardware register addresses ($2100–$437A) with their canonical names. This is an optional convenience step, not automatic.

Sources: [Diz.App.Winforms/dist/docs/hardware_registers.csv:1-192](), [Diz.App.Winforms/dist/docs/HELP.md:445-458]()

---

## Comment Special Directives

Comments support a `!!` prefix for special code-generation directives. These are parsed at export time by the `LogCreator` pipeline.

| Directive | Effect |
|-----------|--------|
| `!!n` | Suppress label generation for this line and its IA destination |
| `!!o [text]` | Override the instruction operand text in the output with `[text]` |
| `!!is` | Mark the start of an `incsrc` region (requires a label on the same line) |
| `!!ie` | Mark the end of an `incsrc` region |

These directives are experimental and have minimal validation.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:575-640]()

---

## Window Relationship Diagram

The diagram below maps user-visible window names to their controller and view interfaces in code.

```mermaid
graph LR
    MainGrid["Main Grid Window"]
    VisualMap["Visual Map"]
    LabelList["Label List Window"]
    GotoWin["Goto Window"]
    MarkMany["Mark Many Window"]
    ExportDis["Export Disassembly Window"]
    ImportRom["Import ROM Dialog"]
    RegionEdit["Region Editor"]
    About["About Window"]

    MainGrid --> IMainGridWindowView["IMainGridWindowView"]
    LabelList --> ILabelEditorView["ILabelEditorView"]
    ExportDis --> ILogCreatorSettingsEditorView["ILogCreatorSettingsEditorView"]
    ExportDis --> ILogCreatorSettingsEditorController["ILogCreatorSettingsEditorController"]
    ImportRom --> IImportRomDialogView["IImportRomDialogView"]
    ImportRom --> IImportRomDialogController["IImportRomDialogController"]
    MarkMany --> IMarkManyView["IMarkManyView"]
    RegionEdit --> IRegionListView["IRegionListView"]
    About --> IFormViewer["IFormViewer"]

    IViewFactory["IViewFactory"] --> IMainGridWindowView
    IViewFactory --> ILabelEditorView
    IViewFactory --> ILogCreatorSettingsEditorView
    IViewFactory --> IImportRomDialogView
    IViewFactory --> IRegionListView
    IViewFactory --> IFormViewer

    IControllerFactory["IControllerFactory"] --> ILogCreatorSettingsEditorController
    IControllerFactory --> IImportRomDialogController
    IControllerFactory --> ILargeFilesReaderController["ILargeFilesReaderController"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs:62-79](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:79-131]()

---

## Project File Formats

The **File** menu save options produce two file extensions:

| Extension | Format |
|-----------|--------|
| `.diz` | Gzip-compressed XML (equivalent to `.xml.gz`) |
| `.dizraw` | Plain XML (human-readable, git-diff-friendly) |

Neither format embeds the ROM binary. The project file stores a link to the ROM; at load time the ROM is located and verified by checksum and cartridge title. See [Project Files](#6) for the full serialization pipeline.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:551-565]()

---

# Page: Emulator Data Import

# Emulator Data Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs](Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs](Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs)
- [Diz.Core/util/WorkerTaskManager.cs](Diz.Core/util/WorkerTaskManager.cs)
- [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs](Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs)
- [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs](Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs)
- [Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs](Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs)
- [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs](Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs)
- [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs](Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs)
- [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Stats.cs](Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Stats.cs)
- [Diz.Test/Tests/TracelogTests/TraceLogTests.cs](Diz.Test/Tests/TracelogTests/TraceLogTests.cs)

</details>



## Purpose and Scope

This page documents the systems for importing runtime execution data from external emulators into an open DiztinGUIsh project. Imported data annotates `RomByte` entries with execution-observed CPU state (flags, register values, opcode/operand markers).

Three distinct import sources are supported: bsnes real-time TCP trace capture, bsnes offline trace log files (text and binary), bsnes usage maps, and BizHawk Code/Data Logs (CDL). For background on the data model being modified, see the Core Data Model page ([3]()) and ROM byte flags ([3.2]()). For the controller layer that triggers these imports, see Application Controllers ([7]()).

---

## Import Source Overview

| Source | Format | Entry Point | Underlying Importer |
|---|---|---|---|
| BizHawk CDL file | Binary CDL | `ImportBizHawkCdl()` | `BizHawkCdlImporter` |
| bsnes usage map file | Raw byte array | `ImportBsnesUsageMap()` | `BsnesUsageMapImporter` |
| bsnes trace log (text) | Text lines | `ImportBsnesTraceLogs()` | `BsnesTraceLogImporter` |
| bsnes trace log (binary file) | Binary packets | `ImportBsnesTraceLogsBinary()` | `BsnesTraceLogImporter` |
| bsnes real-time (TCP) | Compressed TCP stream | `BsnesTraceLogCaptureController` | `BsnesTraceLogImporter` |

All paths ultimately write to an `ISnesData` instance that wraps the active project's `Data` object.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-352](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:90-95]()

---

## ITraceLogImporters Interface

`ITraceLogImporters` is the public contract surface for trace/CDL imports, extended by `IProjectController`:

```
IProjectController : ITraceLogImporters, IFixInstructionUtils, IDataUtilities
```

```csharp
interface ITraceLogImporters {
    void ImportBizHawkCdl(string filename);
    long ImportBsnesUsageMap(string fileName);
    long ImportBsnesTraceLogs(string[] fileNames);
}
```

`ImportBsnesTraceLogsBinary` and live TCP capture are implemented directly on `ProjectController` but are not part of this interface.

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:90-95](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:25-29]()

---

## Import Paths Diagram

**All import entry points and their downstream classes**

```mermaid
flowchart TD
    PC["ProjectController"]

    subgraph Iface["ITraceLogImporters"]
        M1["ImportBizHawkCdl()"]
        M2["ImportBsnesUsageMap()"]
        M3["ImportBsnesTraceLogs()"]
    end

    M4["ImportBsnesTraceLogsBinary()"]
    M5["BsnesTraceLogCaptureController\n(live TCP)"]

    PC --> M1
    PC --> M2
    PC --> M3
    PC --> M4
    PC --> M5

    M1 --> BHC["BizHawkCdlImporter.Import()"]
    M2 --> BUM["BsnesUsageMapImporter"]
    M3 --> BTLI_T["BsnesTraceLogImporter\nImportTraceLogLine()"]
    M4 --> BTLI_B["BsnesTraceLogImporter\nImportTraceLogLineBinary()"]
    M5 --> BTLC["BsnesImportStreamProcessor\n+ WorkerTaskManager"]
    BTLC --> BTLI_B

    BHC --> ISnesData["ISnesData"]
    BUM --> ISnesData
    BTLI_T --> ISnesData
    BTLI_B --> ISnesData
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-352]()

---

## bsnes Real-Time TCP Capture

### Overview

`BsnesTraceLogCaptureController` connects to a running bsnes instance on localhost TCP port `27015` and processes a continuous compressed stream of CPU execution trace data. It is designed for very high throughput: even a few seconds of SNES execution can produce over 1 GB of uncompressed trace data.

### TCP Connection

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:69-90]()

`OpenNetworkStream()` resolves `localhost` via DNS (rather than `IPAddress.Loopback`, which can resolve inconsistently) and opens a `TcpClient` on port `27015`. The resulting `NetworkStream` is passed directly into the stream processor.

### Compressed Stream Packet Format

Each packet arriving over TCP has the following layout, read by `BsnesImportStreamProcessor.ReadPacketFromStream()`:

| Offset | Size | Content |
|---|---|---|
| 0 | 1 byte | Marker byte `'Z'` (0x5A) |
| 1 | 4 bytes | `UncompressedSize` (int32) |
| 5 | 4 bytes | `CompressedSize` (int32) |
| 9 | N bytes | gzip-compressed trace data |

The compressed payload is decompressed using `InflaterInputStream` from SharpZipLib into a pre-allocated `UncompressedBuffer`. After decompression, the buffer contains a sequence of individual SNES trace items.

### Uncompressed Item Format

Each item in the decompressed buffer begins with a 2-byte header:

| Offset | Size | Content |
|---|---|---|
| 0 | 1 byte | `workItemId`: `0xEE` = abridged (8 bytes), `0xEF` = full (21 bytes) |
| 1 | 1 byte | `workItemLen`: length of following data |
| 2 | N bytes | Trace data (see binary format table below) |

Sources: [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:57-76](), [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:136-205](), [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:343-364]()

### Processing Pipeline

**Real-time TCP capture data flow**

```mermaid
flowchart TD
    A["BsnesTraceLogCaptureController.Run()"]
    A --> B["OpenNetworkStream(port=27015)"]
    B --> C["BsnesImportStreamProcessor\n.GetCompressedWorkItems()"]
    C -->|"WorkItemDecompressSnesTraces\n(from ObjPool)"| D["CaptureSettings\nstamped at queue time"]
    D --> E["WorkerTaskManager.Run()\ncompressedWorkersLimit=4"]
    E --> F["ProcessCompressedSnesTracesWorkItem()"]
    F --> G["DecompressWorkItem()\nInflaterInputStream"]
    G --> H["CreateSnesTraceWorkQueues()\n6000 items per partition"]
    H -->|"WorkItemSnesTrace linked lists"| I["DispatchWorkersForSnesTraceProcessing()\nuncompressedWorkersLimit=4"]
    I --> J["ProcessWorkItemsLinkedList()"]
    J --> K["BsnesTraceLogImporter\n.ImportTraceLogLineBinary()"]
    K --> L["ConsumeAndFreeTraceData()"]
    L --> M["ModificationData\n.ApplyModificationIfNeeded()"]
    M --> N["ISnesData RomBytes"]
    F -->|"all workers done"| O["CopyTempGeneratedComments\nIntoMainSnesData()"]
    O --> N
```

Sources: [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:44-59](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:137-183](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:185-222](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:271-331]()

### Concurrency and Throttling

Two `SemaphoreSlim` instances limit parallel task counts independently:

| Semaphore | Limit | Purpose |
|---|---|---|
| `compressedWorkersLimit` | 4 | Concurrent decompression tasks |
| `uncompressedWorkersLimit` | 4 | Concurrent trace-processing worker tasks |

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:115-116]()

The work queue partitioner splits each decompressed buffer into linked lists of up to `6000` items, each handled by a separate worker task. This balances task granularity against task-creation overhead. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:282]()

`WorkerTaskManager` manages the underlying `Task` pool. A synchronous reference implementation `WorkerTaskManagerSynchronous` exists for testing. [Diz.Core/util/WorkerTaskManager.cs:9-136]()

### ObjPool and Memory Allocation

Both `WorkItemDecompressSnesTraces` and `WorkItemSnesTrace` are obtained from `ObjPool<T>` instances rather than allocated fresh per packet. `ObjPool<T>` is backed by a `ConcurrentStack<T>` and requires items to extend `PoolItem`.

```
ObjPool<T>.Get()    -> pops from ConcurrentStack or allocates new T
ObjPool<T>.Return() -> pushes back onto stack, sets item = null
```

Large byte buffers inside work items (`CompressedBuffer`, `UncompressedBuffer`) are intentionally retained across pool returns to avoid repeated allocation. [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:15-53](), [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:95-107]()

### TraceLogCaptureSettings

`TraceLogCaptureSettings` is a struct that controls what the importer does with each traced instruction during live capture:

| Field | Type | Effect |
|---|---|---|
| `CaptureLabelsOnly` | `bool` | Skip `RomByte` flag updates; only process comments |
| `AddTracelogLabel` | `bool` | Write a `TLC:`-prefixed comment at each traced address |
| `CommentTextToAdd` | `string` | Text embedded after `TLC:` in generated comments |
| `RemoveTracelogLabels` | `bool` | Queue removal of any existing `TLC:` comments |

Settings are copied onto each `WorkItemDecompressSnesTraces` at the moment the packet is queued — not when it is processed — so that mid-capture setting changes do not affect in-flight packets. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:151-155](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:119-133]()

---

## BsnesTraceLogImporter — Parsing and Application

`BsnesTraceLogImporter` handles both text and binary trace log formats and is the single class responsible for writing parsed data into `ISnesData`. It is safe to call from multiple threads concurrently.

### Binary Trace Format (Abridged, 8 bytes)

Parsed by `ParseBinary()` with `abridgedFormat = true`:

| Offset | Size | Field |
|---|---|---|
| 0–2 | 3 bytes | SNES address |
| 3 | 1 byte | Opcode byte length (1–4) |
| 4–5 | 2 bytes | Direct Page register |
| 6 | 1 byte | Data Bank register |
| 7 | 1 byte | CPU flags (bit 4 = X flag, bit 5 = M flag) |

The full (non-abridged) format is 21 bytes and additionally contains the A, X, Y, S registers and emulation mode flag, though these are skipped during parsing.

Sources: [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs:89-160]()

### Text Trace Format

`ImportTraceLogLine()` handles text-format trace logs. Lines must be at least 80 characters in the fixed bsnes trace format:

```
028cde rep #$30               A:0004 X:0000 Y:0004 S:1fdd D:0000 DB:02 nvMxdiZC V:133 H: 654 F:36
```

Column positions are located by scanning the first line and cached in `CachedTraceLineTextIndex`. Subsequent lines at the same length reuse the cached indices rather than re-scanning. Fields extracted:

| Field | Index Source |
|---|---|
| SNES address | Fixed: column 0, 6 hex chars |
| Direct Page (`D`) | `CachedTraceLineTextIndex.D` |
| Data Bank (`DB`) | `CachedTraceLineTextIndex.Db` |
| X flag | `CachedTraceLineTextIndex.FX`: `'X'` or `'B'` = 8-bit |
| M flag | `CachedTraceLineTextIndex.FM`: `'M'` or `'1'` = 8-bit |

Sources: [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs:55-87](), [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs:27-35]()

### ModificationData and Writing to ISnesData

`ModificationData` (also a pooled `PoolItem`) carries parsed state from a single traced instruction through to the `RomByte` update. It extends `PoolItem` and is managed by a dedicated `ObjPool<ModificationData>`.

**Fields written to `IRomByte` via `ModificationData.ApplyModificationIfNeeded()`**

```mermaid
flowchart LR
    ParseBinary["ParseBinary()\nor ParseTextLine()"] -->|"fills"| MD["ModificationData"]

    subgraph MDFields["ModificationData fields"]
        F1["SnesAddress"]
        F2["DirectPage"]
        F3["DataBank"]
        F4["XFlagSet"]
        F5["MFlagSet"]
        F6["FlagType\n(Opcode / Operand)"]
    end

    MD --> MDFields

    MDFields -->|"ApplyModificationIfNeeded()\nwrite lock"| RB["IRomByte"]

    subgraph RBFields["IRomByte fields set"]
        R1["TypeFlag"]
        R2["DirectPage"]
        R3["DataBank"]
        R4["XFlag"]
        R5["MFlag"]
    end

    RB --> RBFields
```

`ApplyModificationIfNeeded` uses a `ReaderWriterLockSlim` upgradeable read lock: it first compares all fields to existing values under a read lock, and only upgrades to a write lock if any field has actually changed. This avoids unnecessary write contention. [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs:63-76]()

### Opcode and Operand Traversal

`ConsumeAndFreeTraceData()` traverses from the traced opcode address forward through its operands. For each byte in the instruction:

1. Convert SNES address to PC offset via `ConvertSnesToPc()`
2. Reject non-ROM addresses (RAM execution, I/O, etc.)
3. Assign `FlagType.Opcode` for offset 0, `FlagType.Operand` for offsets 1–3
4. Call `modData.ApplyModificationIfNeeded(romByte)` under the per-byte lock
5. Advance to the next SNES address

If `instructionByteLen` is not provided (text format), the loop stops at the first byte not already marked as `Operand` — a conservative safe-stop heuristic. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:35-88]()

---

## Comment Buffering

Writing directly to `snesData.Data.Comments` during high-throughput capture is too slow because the underlying `SortedDictionary` requires locking. Instead, `BsnesTraceLogImporter` accumulates generated comments in a `ConcurrentDictionary<int, string>`:

```csharp
private ConcurrentDictionary<int, string> tracelogCommentsGenerated = new();
```

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:15-16]()

`UpdateTracelogComments()` writes to this dictionary during processing. The special sentinel value `"XX*-remove-*XX"` marks a key for deletion rather than insertion. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:95-112]()

`CopyTempGeneratedCommentsIntoMainSnesData()` is called once after all workers complete. It merges the temporary dictionary into `snesData.Data.Comments` with these rules:

- A comment at a given address is only overwritten if the existing value starts with `"TLC:"` (i.e., a prior tracelog comment). User-defined comments are never overwritten.
- Keys with value `"XX*-remove-*XX"` cause the existing comment to be deleted.

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:205-239]()

---

## Offline File Import (bsnes Trace Logs)

### Text Format

`ProjectController.ImportBsnesTraceLogs()` uses a `LargeFileReaderProgressController` (retrieved via `IControllerFactory`) to read potentially multi-gigabyte text trace log files line by line. Each line is passed to `BsnesTraceLogImporter.ImportTraceLogLine()`.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:310-330]()

### Binary Format

`ProjectController.ImportBsnesTraceLogsBinary()` reads binary trace files in 22-byte chunks and passes each buffer directly to `ImportTraceLogLineBinary()` with `abridgedFormat = true`. After all files are processed, it calls `CopyTempGeneratedCommentsIntoMainSnesData()` to flush buffered comments.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:332-352]()

---

## bsnes Usage Map Import

`ProjectController.ImportBsnesUsageMap()` reads the entire usage map file as a raw byte array and passes it to `BsnesUsageMapImporter`. After import, it automatically runs `FixMisalignedFlags()` and `RescanForInOut()` to clean up any flag misalignments introduced. The `BsnesUsageMapImportOnlyChangedUnmarked` project setting controls whether only previously-unreached bytes are updated.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:281-308]()

---

## BizHawk CDL Import

`ProjectController.ImportBizHawkCdl()` delegates directly to the static method `BizHawkCdlImporter.Import(filename, snesData)`. No special post-processing is run. A `ProjectChangedEvent` with type `Imported` is fired on completion.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-157]()

---

## Import Statistics

`BsnesTraceLogImporter` tracks modification counts in a thread-safe `Stats` struct, protected by a `ReaderWriterLockSlim`. `CurrentStats` returns a copy of the struct (value semantics) to avoid requiring external locking.

| Field | Meaning |
|---|---|
| `NumRomBytesAnalyzed` | Total byte positions examined |
| `NumRomBytesModified` | Bytes where at least one field changed |
| `NumMarksModified` | `TypeFlag` changes |
| `NumDbModified` | `DataBank` changes |
| `NumDpModified` | `DirectPage` changes |
| `NumXFlagsModified` | X flag changes |
| `NumMFlagsModified` | M flag changes |
| `NumCommentsMarked` | Entries in `tracelogCommentsGenerated` |

Sources: [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Stats.cs:5-47](), [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs:82-104]()

---

# Page: Dependency Injection and Service Registration

# Dependency Injection and Service Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.PowerShell/packages.lock.json](Diz.App.PowerShell/packages.lock.json)
- [Diz.App.Winforms/packages.lock.json](Diz.App.Winforms/packages.lock.json)
- [Diz.Controllers/Diz.Controllers/packages.lock.json](Diz.Controllers/Diz.Controllers/packages.lock.json)
- [Diz.Core.Interfaces/Diz.Core.Interfaces.csproj](Diz.Core.Interfaces/Diz.Core.Interfaces.csproj)
- [Diz.Core.Interfaces/packages.lock.json](Diz.Core.Interfaces/packages.lock.json)
- [Diz.Core/packages.lock.json](Diz.Core/packages.lock.json)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Cpu.65816/packages.lock.json](Diz.Cpu.65816/packages.lock.json)
- [Diz.Import/packages.lock.json](Diz.Import/packages.lock.json)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)
- [Diz.Test/packages.lock.json](Diz.Test/packages.lock.json)

</details>



This page documents how DiztinGUIsh uses [LightInject](https://www.lightinject.net/) for inversion of control (IoC) across all Diz projects. It covers the assembly-scanning bootstrap mechanism, all service registrations in `DizCoreServicesCompositionRoot`, the CPU-module registrations, `Func`-based factory patterns for deferred instantiation, and how the test infrastructure participates in the container.

For details on specific services registered here, see the pages that describe them: project file management ([6]()), XML serialization ([6.1]()), migration ([6.2]()), controllers ([7]()), and testing utilities ([11]()).

---

## IoC Container

All Diz projects use **LightInject** (v6.6.4) as their IoC container. LightInject is a lightweight, high-performance container that supports `ICompositionRoot`-based registration, assembly scanning, delegate factories, and decorators.

The central entry point for container construction in tests is `DizServiceProvider.CreateServiceContainer()`, called from `ContainerFixture.CreateServiceContainer()` in [Diz.Test/Utils/ServiceContainerFixture.cs:85-86]().

---

## Assembly Auto-Scanning

**Bootstrap diagram — how `RegisterAssembly` triggers composition roots:**

```mermaid
flowchart TD
    A["DizCoreServicesDllRegistration\n.RegisterServicesInDizDlls(IServiceRegistry)"]
    B["serviceRegistry.RegisterAssembly(\"Diz*.dll\")"]
    C["Diz.Core.dll\nICompositionRoot implementations"]
    D["Diz.Cpu.65816.dll\nICompositionRoot implementations"]
    E["Diz.Controllers.dll\nICompositionRoot implementations"]
    F["Other Diz*.dll assemblies"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F

    C --> G["DizCoreServicesCompositionRoot.Compose()"]
    D --> H["DizCpu65816ServiceRoot.Compose()"]
```

Sources: [Diz.Core/services/CoreServices.cs:14-19]()

`DizCoreServicesDllRegistration.RegisterServicesInDizDlls` is a single static method that calls `serviceRegistry.RegisterAssembly("Diz*.dll")`. LightInject scans all loaded DLLs whose name matches the glob pattern, finds every class implementing `ICompositionRoot`, and calls `Compose(IServiceRegistry)` on each one.

This means adding a new DLL named `Diz.Something.dll` with its own `ICompositionRoot` implementation is sufficient to register its services — no manual wiring to the bootstrap call is needed.

---

## `DizCoreServicesCompositionRoot` Registrations

Defined in [Diz.Core/services/CoreServices.cs:22-73](). Decorated with `[UsedImplicitly]` because LightInject discovers and instantiates it through reflection.

**Registration map:**

| Interface | Concrete Type | Notes |
|---|---|---|
| `IFilesystemService` | `FilesystemService` | Standard file I/O abstraction |
| `IData` | `Data` | Core ROM data model |
| `IMigrationRunner` | `MigrationRunner` | Receives `IEnumerable<IMigration>` via constructor injection |
| `IProjectFactory` | `ProjectFactory` | Constructs `Project` instances |
| `IProjectImportSettingsFactory` | `ProjectImportSettingsFactory` | Builds import settings |
| `IProjectImporter` | `ProjectImporter` | Orchestrates ROM import |
| `IProjectFileUserPrefs` | `ProjectFileUserPrefs` | User-preference file model |
| `IProjectFileManager` | `ProjectFileManager` | Open/Save lifecycle for `.diz` files |
| `IXmlSerializerFactory` | `XmlSerializerFactory` | Creates configured ExtendedXmlSerializer instances |
| `IProjectXmlSerializer` | factory lambda | See factory section below |
| `IDataFactory` | `DataFactory` | Default `IData` factory |
| `IDataFactory` | `XmlSerializerFactory.SnesDataInterceptor` | Decorator over `DataFactory` |
| `IFileByteProvider` | `FileByteProviderSingleFile` | Default single-file provider |
| `FileByteProviderSingleFile` | `FileByteProviderSingleFile` | Registered as concrete type for factory use |
| `FileByteProviderMultipleFiles` | `FileByteProviderMultipleFiles` | Registered as concrete type for factory use |
| `ILinkedRomBytesProvider` | `LinkedRomBytesFileSearchProvider` | Locates the ROM file on disk when loading a project |

Sources: [Diz.Core/services/CoreServices.cs:22-73]()

---

## `IProjectXmlSerializer` Factory Registration

`IProjectXmlSerializer` is registered using an explicit factory lambda rather than a simple type mapping. This is because its constructor takes two already-registered services by interface:

```
IProjectXmlSerializer  ←  new ProjectXmlSerializer(
    xmlSerializerFactory: IXmlSerializerFactory,
    migrationRunner:      IMigrationRunner
)
```

[Diz.Core/services/CoreServices.cs:42-45]()

This pattern is used when a constructor argument cannot be matched by type alone (e.g., it requires a specific overloaded constructor or a non-default parameter).

---

## `Func`-Based Factory Registrations

Two factory patterns appear in `DizCoreServicesCompositionRoot`.

### `Func<string, IFileByteProvider>`

[Diz.Core/services/CoreServices.cs:52-60]()

A `Func<string, IFileByteProvider>` delegate is registered that dispatches on a string type key:

| Key string | Returns |
|---|---|
| `"Single"` | `FileByteProviderSingleFile` |
| `"Multiple"` | `FileByteProviderMultipleFiles` |
| anything else | throws `InvalidOperationException` |

Callers inject this delegate and invoke it with the appropriate key string, deferring the choice of implementation to call-time. This is how `ProjectFileManager` (and the controller layer — see [7]()) can select a file byte reading strategy without taking a direct dependency on either concrete type.

### Fallback: `IReadFromFileBytes`

[Diz.Core/services/CoreServices.cs:68-70]()

A `RegisterFallback` handler returns a new `ReadFromFileBytes` instance whenever `IReadFromFileBytes` is requested and no explicit registration is found. In tests, this default is overridden with a mock.

---

## `DataAddSnesApiDecorator` and the CPU Service Root

The `Diz.Cpu.65816` project provides `DizCpu65816ServiceRoot`, its own `ICompositionRoot`. It is discovered automatically by the assembly scan because its DLL matches `Diz*.dll`.

This composition root registers CPU-specific services including `DataAddSnesApiDecorator`, which wraps `IData` instances to attach SNES-specific API methods. For full details on what the CPU module registers, see [4]().

---

## Service Dependency Graph

**Diagram — key interface-to-implementation relationships in the container:**

```mermaid
flowchart LR
    subgraph "Diz.Core registrations"
        IFilesystemService["IFilesystemService"] --> FilesystemService["FilesystemService"]
        IData["IData"] --> Data["Data"]
        IMigrationRunner["IMigrationRunner"] --> MigrationRunner["MigrationRunner"]
        IProjectFileManager["IProjectFileManager"] --> ProjectFileManager["ProjectFileManager"]
        IXmlSerializerFactory["IXmlSerializerFactory"] --> XmlSerializerFactory["XmlSerializerFactory"]
        IProjectXmlSerializer["IProjectXmlSerializer"] --> ProjectXmlSerializer["ProjectXmlSerializer"]
        IFileByteProvider["IFileByteProvider"] --> FileByteProviderSingleFile["FileByteProviderSingleFile"]
        ILinkedRomBytesProvider["ILinkedRomBytesProvider"] --> LinkedRomBytesFileSearchProvider["LinkedRomBytesFileSearchProvider"]
        FuncFileBytes["Func(string, IFileByteProvider)"] --> FileByteProviderSingleFile
        FuncFileBytes --> FileByteProviderMultipleFiles["FileByteProviderMultipleFiles"]
        IDataFactory["IDataFactory"] --> DataFactory["DataFactory"]
        IDataFactory --> SnesDataInterceptor["XmlSerializerFactory.SnesDataInterceptor"]
    end

    subgraph "Constructor dependencies"
        ProjectXmlSerializer --> IXmlSerializerFactory
        ProjectXmlSerializer --> IMigrationRunner
        MigrationRunner --> IMigrations["IEnumerable(IMigration)"]
    end
```

Sources: [Diz.Core/services/CoreServices.cs:22-73]()

---

## Test Infrastructure

The `ContainerFixture` base class in [Diz.Test/Utils/ServiceContainerFixture.cs]() provides a self-contained LightInject scope for each test class. It:

1. Creates a `ServiceContainer` via `DizServiceProvider.CreateServiceContainer()`.
2. Calls `DizCoreServicesDllRegistration.RegisterServicesInDizDlls(container)` to perform the same assembly scan used in production.
3. Calls the virtual `Configure(IServiceRegistry)` method, allowing subclasses to override or add registrations.
4. Opens a scope and injects any private fields decorated with `[Inject]` by resolving them from the container.

**Diagram — test fixture service container lifecycle:**

```mermaid
sequenceDiagram
    participant T as "Test class\n(ContainerFixture subclass)"
    participant CF as "ContainerFixture"
    participant SP as "DizServiceProvider"
    participant REG as "DizCoreServicesDllRegistration"
    participant C as "IServiceContainer"

    T->>CF: constructor()
    CF->>SP: CreateServiceContainer()
    SP-->>CF: IServiceContainer
    CF->>REG: RegisterServicesInDizDlls(container)
    REG->>C: RegisterAssembly("Diz*.dll")
    CF->>T: Configure(container) [virtual override]
    T->>C: Register<IFoo, Bar>() [overrides]
    CF->>CF: BeginScope()
    CF->>CF: InjectPrivateFields()
    Note over CF: Resolves [Inject]-tagged fields\nfrom the container scope
```

Sources: [Diz.Test/Utils/ServiceContainerFixture.cs:21-91]()

### The `[Inject]` Attribute

Fields on a `ContainerFixture` subclass annotated with `[Inject]` are automatically resolved from the container after construction. Example from tests:

```csharp
[Inject] private readonly IProjectXmlSerializer serializer = null!;
[Inject] private readonly ISnesSampleProjectFactory sampleProjectCreator = null!;
```

[Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs:16-17]()

If `injectOnlyTaggedFields` is `true` (the default), only `[Inject]`-tagged fields are resolved. If `injectFieldsOnlyIfNull` is `true` (the default), fields that have already been assigned are left alone.

### Overriding Registrations in Tests

`ContainerFixture` subclasses can override `Configure(IServiceRegistry)` to replace registrations. They can also override `ConfigureAndRegisterServiceContainer()` to re-register services after the global scan has run, since later registrations overwrite earlier ones in LightInject.

The `Bug050Fixture` test class in [Diz.Test/bugs/Bug050_JapaneseText.cs:162-197]() demonstrates both patterns:

- `Configure()` replaces `IReadFromFileBytes` with a mock.
- `ConfigureAndRegisterServiceContainer()` re-registers `IProjectXmlSerializer` with a custom `migrateLoadedXmlToVersion` argument to restrict which migrations run during the test.

---

## Summary of Composition Roots

| Class | DLL | Purpose |
|---|---|---|
| `DizCoreServicesCompositionRoot` | `Diz.Core.dll` | All core domain services |
| `DizCpu65816ServiceRoot` | `Diz.Cpu.65816.dll` | CPU emulation services, `DataAddSnesApiDecorator` |
| *(controller root)* | `Diz.Controllers.dll` | Controller and factory registrations |

All are discovered automatically by `DizCoreServicesDllRegistration.RegisterServicesInDizDlls` via `serviceRegistry.RegisterAssembly("Diz*.dll")`.

Sources: [Diz.Core/services/CoreServices.cs:14-19](), [Diz.Test/Utils/ServiceContainerFixture.cs:44-48]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Cpu.65816/src/SampleRomData.cs](Diz.Cpu.65816/src/SampleRomData.cs)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [Diz.Test/Resources/asartestrun.asm](Diz.Test/Resources/asartestrun.asm)
- [Diz.Test/Resources/emptyrom.asm](Diz.Test/Resources/emptyrom.asm)
- [Diz.Test/Resources/serialize-dictionary-test.xml](Diz.Test/Resources/serialize-dictionary-test.xml)
- [Diz.Test/Tests/LogCreatorTests/LogCreator.cs](Diz.Test/Tests/LogCreatorTests/LogCreator.cs)
- [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs](Diz.Test/Tests/RomInterfaceTests/AccessTests.cs)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Tests/SerializationTests/RomByteTests.cs](Diz.Test/Tests/SerializationTests/RomByteTests.cs)
- [Diz.Test/Utils/LogWriterHelper.cs](Diz.Test/Utils/LogWriterHelper.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/Utils/TestUtil.cs](Diz.Test/Utils/TestUtil.cs)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)

</details>



This page documents the `Diz.Test` project: its xUnit-based test suite structure, shared testing infrastructure, sample data factories, embedded resource files, and the patterns used across test categories.

For background on the systems under test, see: [Core Data Model](#3), [XML Serialization](#6.1), [Project File Migration System](#6.2), [65816 CPU Module](#4), and [Assembly Export](#7.2).

---

## Project Setup

`Diz.Test` targets `net9.0` and does not reference any WinForms UI projects, keeping it headless.

**Project references:**

| Dependency | Role in Tests |
|---|---|
| `Diz.Core` | Data model, serialization, migration |
| `Diz.Cpu.65816` | CPU logic, `SnesSampleRomDataFactory` |
| `Diz.LogWriter` | Assembly export logic under test |
| `Diz.Controllers` | Controller-layer integration tests |

**NuGet packages:**

| Package | Purpose |
|---|---|
| `xunit` / `xunit.runner.visualstudio` | Test runner |
| `FluentAssertions` | Assertion DSL |
| `Moq` | Mocking framework |
| `LightInject` | IoC container reused from production code |
| `BenchmarkDotNet` | Performance benchmarks (in separate benchmark files) |

Sources: [Diz.Test/Diz.Test.csproj:1-95]()

---

## Test Infrastructure

### `ContainerFixture` and `[Inject]`

Most test classes inherit from `ContainerFixture` ([Diz.Test/Utils/ServiceContainerFixture.cs:21-91]()). This base class bootstraps the full production IoC container (via `DizCoreServicesDllRegistration.RegisterServicesInDizDlls`) and injects services into private fields annotated with `[Inject]`.

**Fixture lifecycle:**

```mermaid
sequenceDiagram
    participant "Test class constructor" as T
    participant "ContainerFixture" as CF
    participant "DizCoreServicesDllRegistration" as REG
    participant "LightInject Scope" as LI

    T->>CF: "base() call"
    CF->>CF: "ConfigureAndRegisterServiceContainer()"
    CF->>REG: "RegisterServicesInDizDlls(container)"
    REG->>LI: "RegisterAssembly(\"Diz*.dll\")"
    CF->>LI: "BeginScope()"
    CF->>CF: "InjectPrivateFields()"
    LI-->>CF: "resolve [Inject] fields"
    CF-->>T: "fields populated"
```

Sources: [Diz.Test/Utils/ServiceContainerFixture.cs:21-91]()

The `[Inject]` attribute ([Diz.Test/Utils/ServiceContainerFixture.cs:12-17]()) marks which private fields should be populated. Fields of type `ITestOutputHelper` are skipped so xUnit can manage them directly.

Subclasses override `Configure(IServiceRegistry)` to register test-specific fakes before the standard assemblies are scanned:

```
protected override void Configure(IServiceRegistry serviceRegistry)
{
    base.Configure(serviceRegistry);
    serviceRegistry.Register<IReadFromFileBytes>(factory => ...);
}
```

To override a *post-scan* registration (e.g., replace `IProjectXmlSerializer` with a test variant), subclasses override `ConfigureAndRegisterServiceContainer()` and re-register after the base call. See [Diz.Test/bugs/Bug050_JapaneseText.cs:174-197]().

### `FileIoFixture`

A Moq-based mock that intercepts file reads and writes in tests that exercise `ProjectFileManager`. Referenced in `Bug050Fixture` ([Diz.Test/bugs/Bug050_JapaneseText.cs:91-97]()) — the fixture captures serialized bytes in memory and replays them on deserialization without touching the filesystem.

### `TheoryDataGenerator`

A helper in `TestUtil` ([Diz.Test/Utils/TestUtil.cs:39-51]()) that converts an `IEnumerable<Func<T>>` into an xUnit `TheoryData<T>` for parameterized tests.

---

## Test Utilities

### `LogWriterHelper`

[Diz.Test/Utils/LogWriterHelper.cs:1-155]()

Provides two static entry points used throughout assembly-export tests:

| Method | Description |
|---|---|
| `ExportAssembly(Data, Action<LogCreator>)` | Constructs a `LogCreator` with `OutputToString=true` and `SingleFile` structure, invokes an optional post-init hook, and returns `LogCreatorOutput.OutputResult` |
| `AssertAssemblyOutputEquals(string, OutputResult, ITestOutputHelper)` | Parses both expected and actual strings into `ParsedOutput` objects (label, instruction, PC comment, raw bytes comment, IA comment, text comment), asserts element-by-element via `TestUtil.AssertCollectionEqual`, then asserts raw string equality |

The two-pass assertion strategy means failures report *which field* mismatched before falling back to a full string diff for whitespace/newline (`CRLF` vs `LF`) issues.

**`ParsedOutput` fields parsed from each assembly line:**

```mermaid
flowchart LR
    line["raw line"]
    semi["split on ';'"]
    main["main part"]
    comment["comment part"]
    label["ParsedOutput.Label"]
    instr["ParsedOutput.Instr"]
    pipe["split on '|'"]
    pc["ParsedOutput.CommentPc"]
    raw["ParsedOutput.CommentRawBytes"]
    ia_and_text["ia + text part"]
    ia["ParsedOutput.CommentIa"]
    text["ParsedOutput.CommentActualText"]

    line --> semi
    semi --> main
    semi --> comment
    main --> label
    main --> instr
    comment --> pipe
    pipe --> pc
    pipe --> raw
    pipe --> ia_and_text
    ia_and_text --> ia
    ia_and_text --> text
```

Sources: [Diz.Test/Utils/LogWriterHelper.cs:56-154]()

### `TestUtil`

[Diz.Test/Utils/TestUtil.cs:53-86]()

| Member | Description |
|---|---|
| `AssertCollectionEqual<T>` | Iterates both lists in parallel, asserting `BeEquivalentTo` at each index, then checks list lengths. Provides per-element failure messages. |
| `CreateReadFromFileMock(byte[])` | Returns a `Mock<IReadFromFileBytes>` whose `ReadRomFileBytes` always returns the supplied byte array, used to bypass real disk access. |

### `SnesSampleRomDataFactory`

[Diz.Cpu.65816/src/SampleRomData.cs:1-297]()

Registered as `ISampleDataFactory` (and `ISnesSampleProjectFactory` via a separate wrapper). Produces a realistic `Data` object used across many tests. Key characteristics:

- **Map mode**: `LoRom` / `FastRom`
- **ROM bytes**: ~120 hand-crafted bytes covering opcodes, operands, `Data8Bit`, `Data16Bit`, `Pointer16Bit`, `InOutPoint` flags
- **Labels**: Six named labels (`Emulation_RESET`, `FastRESET`, `Test_Indices`, `Pointer_Table`, `First_Routine`, `Test_Data`)
- **Comments**: Four SNES-address-keyed comment strings
- **Cartridge title**: UTF-8 string `"｢ﾎ｣ abcｦｧｨ TEST123"` (mixed ASCII + Shift-JIS half-width katakana) injected via `SetCartridgeTitle`
- **Checksum**: Computed and fixed via `snesApi.FixChecksum()` so the header is consistent
- **Padding**: Padded to 32 KB (0x8000 bytes); `SampleDataGenerationTag` records the original pre-padding size

The static method `GetSampleUtf8CartridgeTitle()` ([Diz.Cpu.65816/src/SampleRomData.cs:18]()) returns the expected title string for assertion in multiple test files.

---

## Embedded Resource Files

The `.csproj` embeds four resource files as `EmbeddedResource` items, loaded in tests via `[EmbeddedResourceData("...")]` attributes.

| Resource file | Used in | Purpose |
|---|---|---|
| `Resources/asartestrun.asm` | `AccessTests.cs` (skipped) | Expected assembly output for the `hirom STA.W` sample |
| `Resources/emptyrom.asm` | `LogCreatorTests.TestEmptyRom` | Expected output when exporting a completely empty `Data` object |
| `Resources/samplerom-a-few-lines.asm` | `LogCreatorTests` (skipped) | Expected multi-line output for a small LoRom sample |
| `Resources/serialize-dictionary-test.xml` | Serialization tests | Fixture XML for `ExtendedXmlSerializer` dictionary round-trip |

Sources: [Diz.Test/Diz.Test.csproj:78-87](), [Diz.Test/Resources/emptyrom.asm:1-7](), [Diz.Test/Resources/asartestrun.asm:1-9]()

---

## Test Categories

**Directory layout:**

```mermaid
graph TD
    root["Diz.Test/"]
    bugs["bugs/"]
    tests["Tests/"]
    utils["Utils/"]
    resources["Resources/"]
    rom["Tests/RomInterfaceTests/"]
    serial["Tests/SerializationTests/"]
    log["Tests/LogCreatorTests/"]
    asar["Tests/AsarTests/ (empty)"]
    ctrl["Tests/Controllers/ (empty)"]

    root --> bugs
    root --> tests
    root --> utils
    root --> resources
    tests --> rom
    tests --> serial
    tests --> log
    tests --> asar
    tests --> ctrl
```

Sources: [Diz.Test/Diz.Test.csproj:88-93]()

### Serialization Round-Trip Tests

**`LoadSaveTest`** ([Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs:14-63]())

Extends `ContainerFixture`. Injects `IProjectXmlSerializer` and `ISnesSampleProjectFactory`.

Steps:
1. Creates a sample `Project` via `sampleProjectCreator.Create()`
2. Serializes it to `byte[]` via `serializer.Save(project)`
3. Deserializes back with `serializer.Load(outputBytes)`
4. Manually re-injects ROM file bytes (which are excluded from the XML by design)
5. Asserts `BeEquivalentTo` on `RomBytes`, `Comments`, `Labels`, and the full `Project`
6. Calls `CartNameTests.TestRomCartTitle` to verify the cartridge title survived the round-trip

**`RomByteTests`** ([Diz.Test/Tests/SerializationTests/RomByteTests.cs:1-86]())

Tests `RomByte` equality semantics: `Equals` (includes the `.Rom` byte value) vs `EqualsButNoRomByte` (ignores the raw byte). Also tests `GetIntermediateAddressOrPointer` and `GetAddressMode` on sample data, including behavior past the `OriginalRomSizeBeforePadding` boundary.

### ROM Interface Tests

**`CpuTests`** ([Diz.Test/Tests/RomInterfaceTests/AccessTests.cs:13-109]())

Constructs a minimal `Data` object inline (HiRom, 3-byte `STA.W` instruction) and tests:
- `GetRomByte` at known offsets
- `GetRomSize`
- `Labels.GetLabel` by SNES address
- `GetIntermediateAddressOrPointer` with different `DataBank` values (`IA1`, `IA2`)

Contains one `[Fact(Skip = "Relies on external tool that isn't yet setup")]` test (`RunTestRom`) that would perform a full round-trip: export to assembly text → `AsarRunner.AssembleToRom` → byte comparison.

**`CartNameTests`** ([Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs:26-147]())

Tests the Shift-JIS ↔ UTF-8 encoding pipeline for SNES cart titles:

| Test | Verifies |
|---|---|
| `TestTitleFilenameConversions` | Raw Shift-JIS bytes → UTF-8 string → back to Shift-JIS round-trips cleanly |
| `TestTitleRead` | `RomUtil.GetCartridgeTitleFromRom` reads the correct title from a fake ROM byte array |
| `TestXmlCycle3` | `ExtendedXmlSerializer` can serialize/deserialize a string containing half-width katakana |
| `CartNameInHeader` | Sample project's `InternalRomGameName` matches `CartridgeTitleName` from the SNES API |
| `TestCartChecksumInHeader` | `RomChecksum` equals `ComputeChecksum()` for the sample project |

Two tests are gated behind `[FactOnlyIfFilePresent]` and require local ROM files at hardcoded paths (`CartNameData.ExampleHiRomFile`, `ExampleLoRomFile`) — these will be automatically skipped if the files are absent.

### Log Creator Tests

**`LogCreatorTests`** ([Diz.Test/Tests/LogCreatorTests/LogCreator.cs:14-119]())

Extends `ContainerFixture`. Injects `IDataFactory`.

| Test | Status | Verifies |
|---|---|---|
| `TestEmptyRom` | Active | Exporting an empty `Data` matches `emptyrom.asm` |
| `TestLabelCount` | Active | Sample `Data` produces exactly 2 labels |
| `TestAFewLines` | Skipped | Multi-line export matches `samplerom-a-few-lines.asm` |
| `TestOneLine` | Skipped | Single-line export matches expected constant string |

The `TestEmptyRom` test constructs a bare `Data` object with a `SnesApi` attached but no ROM bytes, then verifies the header directives (`lorom`, spacing) match the embedded resource exactly.

### Bug Regression Tests

**`Bug050JapaneseText`** ([Diz.Test/bugs/Bug050_JapaneseText.cs:56-287]())

Regression for [GitHub issue #50](https://github.com/Dotsarecool/DiztinGUIsh/issues/50): incorrect `InternalRomGameName` caching when the game uses Shift-JIS characters that contain bytes resembling ANSI control characters.

Uses a parameterized `[Theory]` over a `TheoryData<Bug050Fixture>` with three scenarios:

| Scenario | `forceOlderVersion100` | `overrideGameName` | Expected outcome |
|---|---|---|---|
| 1 | `true` | `null` | Normal load, no exception |
| 2 | `true` | `"BUGGY_NAME"` | Migration detects bad cached name, fixes it |
| 3 | `false` | `"LEGIT_PROB"` | Newer format — mismatched name throws `InvalidOperationException` |

`Bug050Fixture` extends `ContainerFixture` with two customizations:
- Overrides `IProjectXmlSerializer` registration to pin `migrateLoadedXmlToVersion = 101`, ensuring only the v100→v101 migration runs
- Registers a `Mock<IReadFromFileBytes>` that returns the in-memory ROM bytes, bypassing disk I/O

The `Bug50ProjectFileManager` subclass of `ProjectFileManager` exposes `BeforeSerialize` and `AfterDeserialize` events so the fixture can intercept the serialization pipeline to inject a bad game name before writing and capture state before migrations run on load.

---

## Test Architecture Overview

The following diagram maps high-level test concerns to the concrete classes that implement them.

```mermaid
graph LR
    subgraph "Test Infrastructure"
        ContainerFixture["ContainerFixture"]
        InjectAttr["[Inject] attribute"]
        TestUtil["TestUtil"]
        LogWriterHelper["LogWriterHelper"]
        FileIoFixture["FileIoFixture (Moq)"]
        SampleFactory["SnesSampleRomDataFactory"]
    end

    subgraph "Test Classes"
        LoadSaveTest["LoadSaveTest"]
        RomByteTests["RomByteTests"]
        CpuTests["CpuTests"]
        CartNameTests["CartNameTests"]
        LogCreatorTests["LogCreatorTests"]
        Bug050["Bug050JapaneseText"]
    end

    subgraph "Production SUT"
        ProjectXmlSerializer["ProjectXmlSerializer"]
        LogCreator["LogCreator"]
        MigrationRunner["MigrationRunner"]
        ProjectFileManager["ProjectFileManager"]
        SnesApi["SnesApi"]
        RomUtil["RomUtil"]
    end

    ContainerFixture --> LoadSaveTest
    ContainerFixture --> RomByteTests
    ContainerFixture --> CartNameTests
    ContainerFixture --> LogCreatorTests
    ContainerFixture --> Bug050

    InjectAttr --> ContainerFixture
    SampleFactory --> LoadSaveTest
    SampleFactory --> RomByteTests
    SampleFactory --> CartNameTests
    SampleFactory --> Bug050

    LogWriterHelper --> LogCreatorTests
    LogWriterHelper --> CpuTests
    TestUtil --> LogWriterHelper

    FileIoFixture --> Bug050

    LoadSaveTest --> ProjectXmlSerializer
    Bug050 --> MigrationRunner
    Bug050 --> ProjectFileManager
    LogCreatorTests --> LogCreator
    CartNameTests --> SnesApi
    CartNameTests --> RomUtil
    CpuTests --> SnesApi
```

Sources: [Diz.Test/Utils/ServiceContainerFixture.cs:1-92](), [Diz.Test/Utils/TestUtil.cs:1-86](), [Diz.Test/Utils/LogWriterHelper.cs:1-155](), [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs:1-63](), [Diz.Test/bugs/Bug050_JapaneseText.cs:1-287](), [Diz.Test/Tests/LogCreatorTests/LogCreator.cs:1-119](), [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs:1-109](), [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs:1-147]()

---

## Skipped and Conditional Tests

| Test | Class | Reason skipped |
|---|---|---|
| `RunTestRom` | `CpuTests` | Requires `AsarRunner` external assembler binary not yet integrated into CI |
| `TestAFewLines` | `LogCreatorTests` | Embedded `.asm` reference file needs regeneration |
| `TestOneLine` | `LogCreatorTests` | Same as above |
| `TestFamicheckTool` | `CartNameTests` | Requires `SuperFamiCheckTool.Exe` and local ROM file |
| `TestInternalChecksumVsExternal` | `TestChecksums` | Requires `SuperFamiCheckTool.Exe` and local ROM file |

The `[FactOnlyIfFilePresent]` custom attribute skips tests gracefully when required external files are missing, allowing the CI pipeline to pass without those tools present.

Sources: [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs:94-108](), [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs:137-146](), [Diz.Test/Tests/LogCreatorTests/LogCreator.cs:32-43]()