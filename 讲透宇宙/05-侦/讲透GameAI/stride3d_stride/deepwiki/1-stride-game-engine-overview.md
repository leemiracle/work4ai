<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 1 Stride Game Engine Overview · fetched 2026-11-12 -->

# Stride Game Engine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/CODE_OF_CONDUCT.md
- .github/workflows/changes.yml
- .github/workflows/release-samples.yml
- BACKERS.md
- README.md
- Stride.slnx
- THIRD-PARTY-NOTICES.md
- build/dev-packages.cs
- docs/build/README.md
- docs/build/SDK-GUIDE.md
- docs/build/versioning.md
- global.json
- sources/README.md
- sources/Stride.Android.slnf
- sources/Stride.Runtime.slnf
- sources/Stride.Tests.Game.Android.slnf
- sources/Stride.Tests.Game.Desktop.slnf
- sources/Stride.Tests.Game.GPU.slnf
- sources/Stride.Tests.Game.Runtime.slnf
- sources/Stride.Tests.Game.iOS.slnf
- sources/Stride.Tests.Game.slnf
- sources/Stride.Tests.Simple.Linux.slnf
- sources/Stride.Tests.Simple.slnf
- sources/editor/Stride.GameStudio/View/AboutPage.xaml.cs
- sources/engine/Stride.Assets/Templates/ContentTemplateResolver.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateBridge.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateRegistry.cs
- sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs
- sources/sdk/README.md
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.PackageInfo.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.props
- sources/sdk/Stride.Build.Sdk/Stride.PackageMetadata.props
- sources/shared/SharedAssemblyInfo.cs
- sources/templates/README.md
- sources/templates/Stride.Templates.Common.targets
- sources/templates/StrideSamplesVersion.props
- sources/tools/Stride.TemplateGenerator/Program.cs
- sources/tools/Stride.TemplateGenerator/Stride.TemplateGenerator.csproj
- sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs

</details>



## Purpose and Scope

This document provides a high-level introduction to the Stride game engine, its architecture, repository layout, and core capabilities as an open-source C# game engine. It serves as a starting point for developers and contributors to understand how the engine's various systems interact.

For detailed installation, building from source (`Stride.slnx`), and initial setup, see [Getting Started with Stride](#1.1).
For community guidelines, contribution workflows, and communication channels, see [Contributing to Stride](#1.2).
For managing engine versions, SDK tools (`Stride.Cli`), and project creation from the command line, see [Stride CLI and Command-Line Tools](#1.3).

Sources: [README.md:18-24](), [sources/README.md:20-55]()

---

## What is Stride

Stride is an open-source, highly modular C# game engine designed for realistic rendering and virtual reality [README.md:18-20](). It is supported by the .NET Foundation and distributed under the MIT license [README.md:15]().

**Key Technical Pillars:**
- **Pure C#:** Written entirely in C#, targeting the modern .NET SDK [README.md:68]().
- **Modular Architecture:** Decoupled systems for graphics, physics, assets, and shaders [README.md:20](), [sources/README.md:20-55]().
- **Cross-Platform:** Supports Windows, Linux, iOS, and Android targets [README.md:102-104]().
- **Advanced Rendering:** Multi-API graphics abstraction supporting Vulkan and Direct3D 11/12 [sources/sdk/Stride.Build.Sdk/Stride.PackageMetadata.props:17]().
- **Visual Tooling:** Includes **Game Studio**, a comprehensive WPF-based visual editor [README.md:20]().

Sources: [README.md:15-20](), [sources/README.md:20-55]()

---

## Core Architecture Layers

Stride's codebase is organized into functional layers ranging from low-level runtime foundations and MSBuild SDKs to high-level visual tools and editors [sources/README.md:6-55]().

```mermaid
graph TD
    subgraph "Development Tools"
        GS["Stride.GameStudio"]
        Launcher["Stride.Launcher"]
        Cli["Stride.Cli"]
    end
    
    subgraph "Asset Pipeline"
        BuildEngine["Stride.Core.BuildEngine"]
        AssetCompiler["Stride.Core.Assets"]
    end
    
    subgraph "Engine Runtime"
        Engine["Stride.Engine"]
        Graphics["Stride.Graphics"]
        Physics["Stride.BepuPhysics"]
    end
    
    subgraph "Foundation"
        Core["Stride.Core"]
        Math["Stride.Core.Mathematics"]
        AssemblyProc["Stride.Core.AssemblyProcessor"]
    end

    GS --> AssetCompiler
    AssetCompiler --> BuildEngine
    Engine --> Graphics
    Engine --> Physics
    Graphics --> Core
    Physics --> Core
    Core --> Math
    Engine -.-> AssemblyProc
    Cli --> Launcher
```
Sources: [sources/README.md:20-55]()

### 1. Foundation (`Stride.Core`)
The bedrock of the engine, providing low-level services used across all modules:
- `Stride.Core`: Implements reference counting, dependency property containers (`PropertyContainer`/`PropertyKey`), low-level serialization, and memory utilities [sources/README.md:23-24]().
- `Stride.Core.IO`: Implements the Virtual File System (VFS) and `IVirtualFileProvider` abstractions [sources/README.md:26-28]().
- `Stride.Core.Mathematics`: A standalone high-performance math library for vectors, matrices, and geometry [sources/README.md:25-26]().
- `Stride.Core.AssemblyProcessor`: A build-time IL patching tool that automates serialization code generation and module initializers [sources/README.md:33-35]().

Sources: [sources/README.md:20-35]()

### 2. Presentation and Build Engine
- `Stride.Core.Presentation`: A WPF UI library providing themes, controls (such as `PropertyGrid`), and MVVM behaviors [sources/README.md:37-38]().
- `Stride.Core.Quantum`: An advanced ViewModel synchronization library that enables data binding and synchronization without UI dependencies [sources/README.md:38-40]().
- `Stride.Core.BuildEngine`: The build orchestration system handling parallelized asset and dependency compilation tasks [sources/README.md:42-45]().

Sources: [sources/README.md:36-45]()

### 3. Engine Runtime and Subsystems
- `Stride.Engine`: Manages the Entity-Component System (ECS), scene graphs, and game loop execution.
- `Stride.Graphics`: Graphics abstraction layer providing multi-API resource management.
- `Stride.BepuPhysics` & `BulletSharp`: Physics integration layers supporting `BEPUphysics2` and legacy `Bullet` physics [sources/README.md:55]().

Sources: [sources/README.md:18-55]()

---

## System to Code Entity Mapping

To bridge natural language concepts with concrete implementation details, the following diagrams map core engine subsystems to their defining code entities and source locations:

```mermaid
graph LR
    subgraph "Subsystem Space"
        VirtualFileSystem["Virtual File System"]
        AssemblyPatching["Assembly Processor"]
        CliTool["Command-Line Interface"]
        ShaderPipeline["Shader Parsing System"]
    end

    subgraph "Code Entity Space"
        VFS["Stride.Core.IO.IVirtualFileProvider"]
        Proc["Stride.Core.AssemblyProcessor"]
        CliMain["Stride.Cli.Program"]
        Shaders["Stride.Core.Shaders"]
    end

    VirtualFileSystem -->|"Implemented by"| VFS
    AssemblyPatching -->|"Executed via"| Proc
    CliTool -->|"Root Entry"| CliMain
    ShaderPipeline -->|"Parsed in"| Shaders
```
Sources: [sources/README.md:23-50]()

```mermaid
graph LR
    subgraph "Engine System"
        Versioning["Engine Versioning"]
        TemplateGen["Template Preprocessor"]
        BuildSdk["MSBuild Build SDK"]
    end

    subgraph "Code Entity Space"
        Ver["Stride.StrideVersion"]
        Prep["Stride.TemplateGenerator.TemplatePreprocessor"]
        Sdk["Stride.Build.Sdk"]
    end

    Versioning -->|"Managed by"| Ver
    TemplateGen -->|"Implemented in"| Prep
    BuildSdk -->|"Located in"| Sdk
```
Sources: [sources/shared/SharedAssemblyInfo.cs:28-40](), [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:23-25](), [sources/README.md:8-16]()

---

## Child Pages

For comprehensive details on specific areas of Stride development and usage, refer to the following child pages:

- **[Getting Started with Stride](#1.1)** — Covers prerequisites (Visual Studio 2026, .NET 10 SDK), installation workflows, building from source via `Stride.slnx`, and executing sample projects [README.md:62-78](), [docs/build/README.md:7-58]().
- **[Contributing to Stride](#1.2)** — Outlines contributor guidelines, the .NET Foundation code of conduct, community channels (Discord), and PR workflow automation [README.md:12-16]().
- **[Stride CLI and Command-Line Tools](#1.3)** — Details the cross-platform `stride` dotnet tool (`Stride.Cli`), SDK management (`stride sdk`), project templating (`stride new`), upgrades, and process entry points [README.md:26-42]().

Sources: [README.md:12-78](), [docs/build/README.md:7-58]()

---

