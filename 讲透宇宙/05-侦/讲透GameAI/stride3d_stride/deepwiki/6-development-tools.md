<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 6 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/Stride.AssetCompiler.csproj
- sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj
- sources/editor/Stride.Assets.Presentation.Wpf/Stride.Assets.Presentation.Wpf.csproj
- sources/editor/Stride.GameStudio/Stride.GameStudio.csproj
- sources/engine/Stride.Graphics/Direct3D12/D3D12Runtime.Direct3D12.cs
- sources/launcher/Stride.Cli/Program.cs
- sources/launcher/Stride.Cli/Stride.Cli.csproj
- sources/launcher/Stride.Launcher.Tests/NuGetResolverCacheTests.cs
- sources/launcher/Stride.Launcher.Tests/Stride.Launcher.Tests.csproj
- sources/launcher/Stride.Launcher/Launcher.cs
- sources/launcher/Stride.Launcher/Program.cs
- sources/launcher/Stride.Launcher/Stride.Launcher.csproj
- sources/launcher/Stride.VisualStudio.Commands.Interfaces.Client/Stride.VisualStudio.Commands.Interfaces.Client.csproj
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.MultiGraphicsApiHost.targets
- sources/shared/Stride.NuGetResolver.Targets/NuGetResolverModuleInitializer.cs
- sources/shared/Stride.NuGetResolver.Targets/Stride.NuGetResolver.Targets.projitems
- sources/shared/Stride.NuGetResolver.UI/NuGetAssemblyResolver.private.cs
- sources/shared/Stride.NuGetResolver.UI/SplashScreenWindow.axaml
- sources/shared/Stride.NuGetResolver.UI/SplashScreenWindow.axaml.cs
- sources/shared/Stride.NuGetResolver.UI/Stride.NuGetResolver.UI.csproj
- sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs
- sources/shared/Stride.NuGetResolver/NuGetResolverCache.cs
- sources/shared/Stride.NuGetResolver/RestoreHelper.cs
- sources/shared/Stride.NuGetResolver/Stride.NuGetResolver.csproj
- sources/tools/Stride.ConnectionRouter/Stride.ConnectionRouter.csproj

</details>



## Purpose and Scope

This document provides a high-level overview of the development tools provided by the Stride game engine for creating, managing, building, and diagnosing game projects. These tools encompass visual editors, command-line interfaces, launcher applications, IDE extensions, template engines, and diagnostic utilities. 

As a parent page, this section introduces each sub-topic and links to dedicated child pages for deep technical details:
- **GameStudio Editor**: For details on the WPF-based IDE, architecture, and asset editing, see [GameStudio Editor](#6.1).
- **Stride Launcher**: For details on the Avalonia launcher, version management, and self-updates, see [Stride Launcher](#6.2).
- **Visual Studio Integration**: For details on the VSIX extension and NuGet assembly resolvers, see [Visual Studio Integration](#6.3).
- **Project Templates and Code Upgraders**: For details on `dotnet new` integration and upgrade tooling, see [Project Templates and Code Upgraders](#6.4).
- **Crash Reporting and Diagnostics**: For details on native exception handling, minidumps, and Sentry integration, see [Crash Reporting and Diagnostics](#6.5).

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:1-35](), [sources/launcher/Stride.Launcher/Stride.Launcher.csproj:1-38]()

---

## Development Tools Architecture

The Stride toolchain integrates several independent applications and shared libraries to support development across Windows and cross-platform targets.

Diagram: Development Tools System Architecture
```mermaid
graph TB
    subgraph "Interface_Layer"
        StrideLauncher["Stride.Launcher (Launcher.Main)"]
        GameStudio["Stride.GameStudio (Program)"]
        StrideCli["Stride.Cli (Program.Main)"]
    end
    
    subgraph "Core_Services"
        NugetStore["Stride.Core.Packages (NugetStore)"]
        NuGetResolver["Stride.NuGetResolver (NuGetAssemblyResolver)"]
        ConnectionRouter["Stride.ConnectionRouter"]
    end
    
    subgraph "Diagnostics_And_Setup"
        CrashReport["Stride.CrashReport (CliCrashHandler)"]
        AssetCompiler["Stride.AssetCompiler"]
    end
    
    StrideLauncher --> NugetStore
    StrideLauncher --> GameStudio
    GameStudio --> ConnectionRouter
    StrideCli --> NugetStore
    NuGetResolver --> RestoreHelper
    GameStudio --> CrashReport
    StrideLauncher --> CrashReport
    AssetCompiler --> CrashReport
```
Sources: [sources/launcher/Stride.Launcher/Stride.Launcher.csproj:1-98](), [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:1-107](), [sources/launcher/Stride.Cli/Stride.Cli.csproj:1-63](), [sources/tools/Stride.ConnectionRouter/Stride.ConnectionRouter.csproj:1-66](), [sources/shared/Stride.NuGetResolver/RestoreHelper.cs:1-30]()

---

## GameStudio Editor

`Stride.GameStudio` is the core desktop IDE for the Stride engine, built as a Windows Presentation Foundation (WPF) application (`sources/editor/Stride.GameStudio/Stride.GameStudio.csproj`) [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:5-29](). It manages asset databases, visual scene composition, shader editing, and entity hierarchy manipulation through a modular MVVM architecture.

GameStudio relies heavily on asset managers for loading YAML-serialized assets and orchestrating asset compilation tasks via internal compiler workers. It also embeds real-time graphics viewports and connects to companion processes such as the `Stride.ConnectionRouter` (`sources/tools/Stride.ConnectionRouter/Stride.ConnectionRouter.csproj`) [sources/tools/Stride.ConnectionRouter/Stride.ConnectionRouter.csproj:4-14]() to deploy and debug games across mobile and desktop devices.

For a comprehensive breakdown of the WPF presentation layers, view model architectures, and UI testing infrastructure, see [GameStudio Editor](#6.1).

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:1-107](), [sources/tools/Stride.ConnectionRouter/Stride.ConnectionRouter.csproj:1-66]()

---

## Stride Launcher

The Stride Launcher is a cross-platform desktop application built with Avalonia (`sources/launcher/Stride.Launcher/Stride.Launcher.csproj`) [sources/launcher/Stride.Launcher/Stride.Launcher.csproj:1-38](). It serves as the primary hub for developers to discover, download, and manage multiple parallel installations of the Stride SDK and GameStudio.

The launcher communicates directly with NuGet package repositories via `Stride.Core.Packages` (`sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj`) [sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj:1-17]() to resolve engine versions, fetch release metadata, and manage local package caches. It handles self-updating routines and coordinates execution through `Launcher` (`sources/launcher/Stride.Launcher/Launcher.cs`) [sources/launcher/Stride.Launcher/Launcher.cs:23-46]().

For detailed information on the `MainViewModel`, NuGet feed interaction, and packaging pipelines, see [Stride Launcher](#6.2).

Sources: [sources/launcher/Stride.Launcher/Stride.Launcher.csproj:1-38](), [sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj:1-41](), [sources/launcher/Stride.Launcher/Launcher.cs:23-46]()

---

## Visual Studio Integration

Visual Studio integration is provided via extension components that hook into project build systems, MSBuild targets, and the Roslyn workspace. It collaborates with version resolvers to ensure that loaded projects match the correct engine SDK version installed on the developer's machine.

Additionally, the `NuGetAssemblyResolver` (`sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs`) [sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:14-38]() component resolves runtime dependencies dynamically from NuGet feeds using `RestoreHelper`, allowing design-time tools and extensions to load required binaries without cluttering local output directories.

For specifics on VSIX deployment, MSBuild target integration, and automated package installations, see [Visual Studio Integration](#6.3).

Sources: [sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:1-140](), [sources/shared/Stride.NuGetResolver/RestoreHelper.cs:1-40]()

---

## Project Templates and Code Upgraders

Stride features a template management system built on top of the .NET template engine and integrated into both the CLI (`sources/launcher/Stride.Cli/Stride.Cli.csproj`) [sources/launcher/Stride.Cli/Stride.Cli.csproj:1-29]() and asset libraries. 

The `stride` command-line tool (`Stride.Cli`) exposes `new`, `sdk`, `upgrade`, and `studio` commands (`sources/launcher/Stride.Cli/Program.cs`) [sources/launcher/Stride.Cli/Program.cs:46-60](), allowing developers to generate projects from templates, instantiate sample games, and upgrade outdated project structures or code patterns automatically using preprocessing tools.

For details on template package structures, `TemplatePreprocessor`, and upgrade automation, see [Project Templates and Code Upgraders](#6.4).

Sources: [sources/launcher/Stride.Cli/Stride.Cli.csproj:1-63](), [sources/launcher/Stride.Cli/Program.cs:1-79]()

---

## Crash Reporting and Diagnostics

To maintain reliability across headless tools, GameStudio, and exported games, Stride implements a dedicated diagnostics and crash reporting subsystem (`Stride.CrashReport`). 

The crash handler uses native and managed exception handling paths (`CliCrashHandler` in `Stride.Cli`, `Launcher` in `Stride.Launcher`) to intercept unhandled exceptions, capture minidumps, and interface with Sentry for telemetry and automated reporting. A consent UI handles user privacy preferences before submitting error reports back to the development team.

For deep technical documentation on minidump capture, vectored exception handling, and crash collector processes, see [Crash Reporting and Diagnostics](#6.5).

Sources: [sources/launcher/Stride.Cli/Program.cs:66-79](), [sources/launcher/Stride.Launcher/Launcher.cs:33-46]()

---

