# Page: Stride Game Engine Overview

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

# Page: Getting Started with Stride

# Getting Started with Stride

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Stride.slnx
- build/dev-packages.cs
- docs/build/SDK-GUIDE.md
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
- sources/engine/Stride.Assets/Templates/ContentTemplateResolver.cs
- sources/sdk/README.md
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.props

</details>



## Purpose and Scope

This page covers the prerequisites, installation methods, building from source using `Stride.slnx` and `compile.bat`, configure options via `Stride.Local.props.template`, and initial setup for the Stride game engine. It provides step-by-step technical instructions and data-flow mappings for both end-users consuming Stride via command-line tools and developers building the engine from source.

---

## Overview & Installation Pathways

Stride can be acquired and run via the command-line interface (`Stride.Cli`), installed through desktop workflows, or built directly from source code (`Stride.slnx`). 

The following diagram bridges natural language concepts (CLI commands, build steps) to their concrete code entities (`Program.cs`, MSBuild solution files, and shell scripts):

**Installation and Setup Workflow**

```mermaid
graph TB
    Developer["Developer/User"]
    
    subgraph "CLI & Launcher Path [Stride.Cli]"
        CliTool["dotnet tool install -g Stride.Cli\nsources/launcher/Stride.Cli/Program.cs"]
        CliNew["stride new / sdk install\nStride.Cli.Core/NewCommand.cs"]
        LaunchStudio["stride studio\nStride.Cli.Core/ToolCommands.cs"]
    end
    
    subgraph "Source Build Path [Stride.slnx]"
        CloneRepo["git clone stride3d/stride\nREADME.md"]
        InstallPrereq["Install Prerequisites\n.NET 10.0 SDK & VS 2026\nglobal.json"]
        OpenSln["Open Stride.slnx\nStride.slnx"]
        BuildScript["Run compile.bat\nbuild/compile.bat"]
    end
    
    Developer -->|"CLI Tools"| CliTool
    Developer -->|"From Source"| CloneRepo
    
    CliTool --> CliNew
    CliNew --> LaunchStudio
    
    InstallPrereq --> CloneRepo
    CloneRepo --> OpenSln
    OpenSln --> BuildScript
```

**Sources:** [README.md:26-40](), [sources/launcher/Stride.Cli/Program.cs:47-53](), [global.json:1-12](), [Stride.slnx:1-7]()

---

## Prerequisites for Source Build

Building Stride from source requires specific toolchains and SDK components as mandated by the engine's multi-targeting build setup:

1. **Git & Git LFS**: Latest version of Git with Git LFS enabled for tracking large binary assets [README.md:66]().
2. **Visual Studio 2026**: Community edition or higher [README.md:67](), equipped with:
   - **.NET desktop development** workload (includes the .NET 10.0 SDK specified in `global.json`) [README.md:68](), [global.json:3]().
   - **Desktop development with C++** workload (Windows SDK, MSVC Build Tools for x64/x86) needed for native library compilation (`Stride.Native.csproj`) [sources/slnx:87]().

**Sources:** [README.md:64-70](), [global.json:1-12](), [Stride.slnx:87-87]()

---

## Installation & CLI Management

For quick usage without cloning the entire repository, Stride provides the `Stride.Cli` dotnet tool [README.md:33-40]():

```bash
dotnet tool install -g Stride.Cli

stride sdk install                   # install latest Stride engine version via StrideVersionManager
stride new fps -n MyShooter          # create project from templates (fps, topdownrpg, vrsandbox, ...)
cd MyShooter && dotnet run --project MyShooter.Windows

stride studio                        # open Game Studio, the visual editor
```

The CLI entry point is defined in `sources/launcher/Stride.Cli/Program.cs`, which sets up command routing for `sdk`, `new`, `upgrade`, `studio`, and `asset` actions [sources/launcher/Stride.Cli/Program.cs:47-53]().

**Sources:** [README.md:33-40](), [sources/launcher/Stride.Cli/Program.cs:47-53]()

---

## Building from Source

### Using Visual Studio
1. Clone the repository: `git clone https://github.com/stride3d/stride.git` [README.md:75]()
2. Open the solution file `Stride.slnx` at the repository root in Visual Studio 2026 [Stride.slnx:1]().
3. Set `Stride.GameStudio` as the startup project and build/run [sources/README.md:77-78]().

### Using `compile.bat` (Command Line)
Stride provides a batch script `build/compile.bat` to automate command-line compilation using MSBuild [build/compile.bat:1]()`:

```batch
cd build
compile.bat debug
```

The script verifies that an MSBuild version 17 or greater is present in the system `PATH` [build/compile.bat:47-59](), then compiles `Stride.slnx` along with target platform subsets such as `Stride.Android.slnf` or `Stride.Runtime.slnf` [sources/Stride.Runtime.slnf:1-36]().

**Sources:** [README.md:75-78](), [Stride.slnx:1-5](), [sources/Stride.Runtime.slnf:1-36]()

---

## Build System Architecture & Local Settings

Stride's build system relies on custom MSBuild SDKs located under `sources/sdk/` [sources/README.md:8-16](). Developers can customize local build flags (such as graphics APIs and dev package staging) by copying `sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template` to `build/Stride.Local.props` [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template:1-36](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.props:52-60]().

**Build Logic and SDK Data Flow**

```mermaid
graph TD
    Sln[Stride.slnx] --> ProjectFile[".csproj files"]
    ProjectFile --> SdkProps["sources/sdk/Stride.Build.Sdk/Sdk/Sdk.props"]
    SdkProps --> LocalProps["build/Stride.Local.props\n(from Stride.Local.props.template)"]
    LocalProps --> Dispatcher["sources/sdk/Stride.Build.Sdk/Sdk/Stride.GraphicsApi.InnerBuild.targets"]
    Dispatcher -->|"Multi-API Inner Build"| InnerBuild["InnerBuild [TFM x GraphicsApi]"]
    InnerBuild --> AssemblyProc["Stride.AssemblyProcessor\nsources/core/Stride.Core.AssemblyProcessor"]
    
    subgraph "Graphics API Targets [Stride.Graphics.props]"
        InnerBuild -->|"Direct3D11"| D3D11["STRIDE_GRAPHICS_API_DIRECT3D11"]
        InnerBuild -->|"Direct3D12"| D3D12["STRIDE_GRAPHICS_API_DIRECT3D12"]
        InnerBuild -->|"Vulkan"| VK["STRIDE_GRAPHICS_API_VULKAN"]
    end
```

**Key Build Entities:**
*   **`Stride.Build.Sdk`**: Core MSBuild SDK providing platform detection, configuration defaults, and dependency wiring [sources/README.md:12](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.props:20-46]().
*   **`Stride.Local.props.template`**: Template file used to bootstrap local developer configurations (`StridePlatforms`, `StrideGraphicsApis`, `StrideDevPackages`) [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template:1-36]().
*   **`Stride.GraphicsApi.InnerBuild.targets`**: Manages multi-targeting dispatch across graphics APIs (Vulkan, Direct3D11, Direct3D12) for rendering projects [Stride.slnx:29]().
*   **`Stride.AssemblyProcessor`**: Post-compilation patching tool that injects serialization code, module initializers, and memory pinning helpers [sources/README.md:32-33]().

**Sources:** [sources/README.md:4-16](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template:1-36](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.props:20-64](), [Stride.slnx:27-36]()

---

## Initial Setup & Verification

### Graphics API Selection
By default, Windows projects target Direct3D11, Direct3D12, and Vulkan through multi-API inner builds configured in `Stride.Local.props.template` [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template:31-35](). Mobile platforms default to Vulkan [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.props:41-46]().

### Solution Filters
To speed up development when working on subsets of the engine, Stride provides solution filter (`.slnf`) files such as `sources/Stride.Runtime.slnf` and `sources/Stride.Tests.Simple.slnf` [sources/Stride.Runtime.slnf:1-36](), [sources/Stride.Tests.Simple.slnf:1-22](). Opening these in Visual Studio loads only the required core and runtime projects.

**Sources:** [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Local.props.template:31-35](), [sources/Stride.Runtime.slnf:1-36](), [sources/Stride.Tests.Simple.slnf:1-22]()

---

## Troubleshooting

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| **Missing Native DLLs** | MSVC toolset or C++ workload not installed | Ensure "Desktop development with C++" workload is selected in Visual Studio 2026 [README.md:69](). |
| **MSBuild Version Error** | Older MSBuild version resolved first in `PATH` | Ensure Visual Studio 2026 MSBuild is prioritized in environment variables [docs/build/README.md:100](). |
| **Assembly Processor Failure** | Stale NuGet cache or locked assemblies | Clear local cache via `dotnet nuget locals all --clear` and rebuild [docs/build/README.md:103](). |

**Sources:** [README.md:67-70]()

---

# Page: Contributing to Stride

# Contributing to Stride

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/CODE_OF_CONDUCT.md
- .github/CONTRIBUTING.md
- .github/actions/setup-lavapipe-linux/action.yml
- .github/workflows/changes.yml
- .github/workflows/pr-draft-welcome.yml
- .github/workflows/pr-label-suites.yml
- .github/workflows/pr-screenshot-vision-gate.yml
- .github/workflows/release-samples.yml
- .github/workflows/test-enduser.yml
- .github/workflows/test-gold-gen.yml
- .github/workflows/test-windows-editor.yml
- .gitignore
- .vscode/settings.json
- README.md
- THIRD-PARTY-NOTICES.md
- build/tools/Stride.TestSuites/Program.cs
- docs/build/README.md
- docs/build/versioning.md
- sources/editor/Stride.GameStudio/View/AboutPage.xaml.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateBridge.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateRegistry.cs
- sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.PackageInfo.targets
- sources/sdk/Stride.Build.Sdk/Stride.PackageMetadata.props
- sources/shared/SharedAssemblyInfo.cs
- sources/templates/README.md
- sources/templates/Stride.Templates.Common.targets
- sources/templates/StrideSamplesVersion.props
- sources/tools/Stride.TemplateGenerator/Program.cs
- sources/tools/Stride.TemplateGenerator/Stride.TemplateGenerator.csproj
- sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs
- tests/enduser/Stride.Packaging.Tests/AssetPluginPackagingTests.cs
- tests/enduser/Stride.Packaging.Tests/CompanionPackageTests.cs
- tests/enduser/Stride.Packaging.Tests/Fixtures/Consumer/Consumer.csproj
- tests/enduser/Stride.Packaging.Tests/Fixtures/Plugin/StrideAssetPlugin.csproj
- tests/enduser/Stride.Packaging.Tests/NuGetConsumerTests.cs
- tests/enduser/Stride.Packaging.Tests/Stride.Packaging.Tests.csproj
- tests/enduser/Stride.Packaging.Tests/TestEnvironment.cs

</details>



## Purpose and Scope

This page provides comprehensive guidelines for contributing to the Stride game engine repository (`https://github.com/stride3d/stride`), including community channels, bug reporting, code contribution workflows, pull request automation, continuous integration gates, versioning mechanics, and contributor recognition. 

For instructions on building the engine from source, see Getting Started with Stride. For details on the Stride CLI tool (`Stride.Cli`), refer to Stride CLI and Command-Line Tools.

Sources: [README.md:1-105]()

---

## Community Channels and Resources

The Stride project coordinates community interaction, development discussions, and issue tracking across several official platforms.

### Communication Channels

| Channel | Purpose | URL |
|---------|---------|-----|
| **Discord** | Real-time chat, community questions, and support | `https://discord.gg/f6aerfE` |
| **GitHub Discussions** | Proposals, long-form design discussions, and Q&A | `https://github.com/stride3d/stride/discussions` |
| **GitHub Issues** | Bug reports, feature tracking, and technical tasks | `https://github.com/stride3d/stride/issues` |
| **Open Collective** | Financial sponsorship and funded bounty tracking | `https://opencollective.com/stride3d` |

**Diagram: Community Resource Architecture (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph "Community Channels (Natural Language Space)"
        Discord["Discord Server<br/>discord.gg/f6aerfE"]
        Discussions["GitHub Discussions<br/>stride3d/stride/discussions"]
        Issues["GitHub Issues<br/>stride3d/stride/issues"]
    end
    
    subgraph "Code Entities & Repository Configuration"
        ContribMD["Contribution Guidelines<br/>.github/CONTRIBUTING.md"]
        CodeConduct["Code of Conduct<br/>.github/CODE_OF_CONDUCT.md"]
        ContributorsRC["Contributor Registry<br/>.all-contributorsrc"]
        Readme["Main Readme<br/>README.md"]
    end
    
    subgraph "Automation & Tooling"
        CliTool["Stride CLI Tool<br/>sources/launcher/Stride.Cli/Program.cs"]
        Workflows["CI Workflows<br/>.github/workflows/main.yml"]
    end
    
    Discord -->|"Direct Support"| Discussions
    Discussions -->|"Issue Creation"| Issues
    ContribMD -->|"Governs"| Issues
    ContribMD -->|"References"| Discord
    CodeConduct -->|"Enforced across"| Discord
    CodeConduct -->|"Enforced across"| Discussions
    ContributorsRC -->|"Generates Badges"| Readme
    Workflows -->|"Automates PRs"| Issues
```
Sources: [README.md:11-16](), [.all-contributorsrc:1-239]()

---

## Asking Questions and Getting Help

When seeking assistance or discussing engine architecture:
1. **Discord**: Use for immediate real-time troubleshooting and queries [README.md:12-12]().
2. **GitHub Discussions**: Use for design proposals or questions that benefit from persistent, searchable threads.
3. **Documentation**: Consult official documentation prior to opening issues.

Do **not** use GitHub Issues for general support questions [README.md:26-29]().

Sources: [README.md:12-24]()

---

## Code Contribution & PR Workflow Automation

Code contributions follow a fork-and-pull-request workflow. Pull requests are validated automatically by GitHub Actions workflows managing compilation across operating systems, graphics APIs, and automated UI/regression test suites.

### Versioning and Worktree Isolation

Stride manages versioning through `sources/shared/SharedAssemblyInfo.cs`, which establishes `MajorMinor` and `Patch` versions alongside prerelease tags [sources/shared/SharedAssemblyInfo.cs:30-55](). To prevent local checkouts from colliding in shared NuGet caches, `Stride.WorktreeVersion.targets` assigns a unique worktree suffix (e.g., `-devN`) based on local ledger state [docs/build/versioning.md:30-42]().

### CI Orchestration and Test Suites

The primary CI orchestrator triggers path-filtered compilation and test jobs across Windows and Linux environments [.github/workflows/test-windows-editor.yml:35-59](). Optional screenshot suites and end-user sample verifications ensure rendering fidelity [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:20-84]().

**Diagram: PR Workflow Automation and Testing Architecture**

```mermaid
graph TB
    subgraph "Pull Request Trigger Space"
        PR["GitHub Pull Request<br/>.github/workflows/test-windows-editor.yml"]
        Labels["Workflow Dispatch<br/>.github/workflows/test-enduser.yml"]
    end
    
    subgraph "Code Entity Space - Orchestration & Verification"
        EditorWorkflow["Editor Tests Job<br/>.github/workflows/test-windows-editor.yml"]
        AutoTesting["GameStudio AutoTesting Host<br/>Stride.GameStudio.AutoTesting"]
        VisionGate["Vision Gate Workflow<br/>.github/workflows/pr-screenshot-vision-gate.yml"]
        VersionTargets["Worktree Versioning Targets<br/>Stride.WorktreeVersion.targets"]
    end
    
    PR --> EditorWorkflow
    EditorWorkflow --> AutoTesting
    AutoTesting -->|"Captured Frames"| VisionGate
    Labels --> VersionTargets
```
Sources: [.github/workflows/test-windows-editor.yml:35-125](), [.github/workflows/test-enduser.yml:32-63](), [.github/workflows/pr-screenshot-vision-gate.yml:20-65](), [docs/build/versioning.md:30-42]()

### Screenshot Regression and Vision Gate

Visual changes in GameStudio or samples are validated through automated screenshot tests:
- **Editor Screenshot Tests**: Orchestrated by workflows spawning `Stride.GameStudio.AutoTesting` instances to render fixtures and compare against baselines [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:110-128]().
- **Vision Gate Workflow**: When LPIPS scores exceed acceptable thresholds without an explicit API key (such as on fork PRs), borderline frames are deferred [.github/workflows/pr-screenshot-vision-gate.yml:3-44](). The trusted workflow `.github/workflows/pr-screenshot-vision-gate.yml` re-judges deferred frames using `Stride.ScreenshotComparator.VisionGate` with the `ANTHROPIC_API_KEY` secret [.github/workflows/pr-screenshot-vision-gate.yml:65-130]().

Sources: [.github/workflows/test-windows-editor.yml:40-72](), [.github/workflows/pr-screenshot-vision-gate.yml:21-140](), [docs/build/versioning.md:30-42]()

---

## Contributor Recognition and Financial Support

### Contributor Registry
Stride tracks project contributions using the `all-contributors` specification configured in `.all-contributorsrc`, recognizing code contributions (`code`), documentation (`doc`), and UI/UX design (`design`) [.all-contributorsrc:7-239]().

### Sponsorship
The project is sustained financially via Open Collective, funding bug bounties and feature implementations [README.md:14-14]().

Sources: [.all-contributorsrc:7-239](), [README.md:12-16]()

---

## Code of Conduct

As a .NET Foundation project, Stride strictly enforces the Contributor Covenant. All participants are expected to uphold inclusive, professional conduct across all community channels [README.md:16-16]().

Sources: [README.md:16-16]()

---

# Page: Stride CLI and Command-Line Tools

# Stride CLI and Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/Stride.AssetCompiler.csproj
- sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj
- sources/crashreport/Stride.CrashReport/CrashReportJsonContext.cs
- sources/editor/Stride.Assets.Presentation.Wpf/Stride.Assets.Presentation.Wpf.csproj
- sources/editor/Stride.GameStudio/Stride.GameStudio.csproj
- sources/engine/Stride.Graphics/Direct3D12/D3D12Runtime.Direct3D12.cs
- sources/launcher/README.md
- sources/launcher/Stride.Cli/CliJsonContext.cs
- sources/launcher/Stride.Cli/CliVersion.cs
- sources/launcher/Stride.Cli/Core/InstallProgress.cs
- sources/launcher/Stride.Cli/Core/ManagedVersionStore.cs
- sources/launcher/Stride.Cli/Core/StrideVersion.cs
- sources/launcher/Stride.Cli/Core/StrideVersionManager.cs
- sources/launcher/Stride.Cli/NewCommand.cs
- sources/launcher/Stride.Cli/Program.cs
- sources/launcher/Stride.Cli/SdkCommand.cs
- sources/launcher/Stride.Cli/Stride.Cli.csproj
- sources/launcher/Stride.Cli/ToolCommands.cs
- sources/launcher/Stride.Cli/Tools.cs
- sources/launcher/Stride.Cli/UpgradeCommand.cs
- sources/launcher/Stride.Cli/Wine.cs
- sources/launcher/Stride.Launcher.Tests/DevRedirectStubTests.cs
- sources/launcher/Stride.Launcher.Tests/NuGetResolverCacheTests.cs
- sources/launcher/Stride.Launcher.Tests/Stride.Launcher.Tests.csproj
- sources/launcher/Stride.Launcher/Constants.cs
- sources/launcher/Stride.Launcher/Launcher.cs
- sources/launcher/Stride.Launcher/PackageFilterExtensions.cs
- sources/launcher/Stride.Launcher/Program.cs
- sources/launcher/Stride.Launcher/Stride.Launcher.csproj
- sources/launcher/Stride.VisualStudio.Commands.Interfaces.Client/Stride.VisualStudio.Commands.Interfaces.Client.csproj
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.MultiGraphicsApiHost.targets
- sources/shared/GameStudioEditor.cs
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

This page covers the architecture, implementation, and workflows of the cross-platform `stride` command-line interface tool (`Stride.Cli`), distributed as a .NET tool. The CLI provides headless management of Stride engine versions via `StrideVersionManager`, template-based project generation (`NewCommand`), project migrations to newer engine versions (`UpgradeCommand`), and execution routing for auxiliary tools such as GameStudio and the Asset Compiler.

---

## Architecture and Command Routing (`Stride.Cli`)

The `Stride.Cli` entry point initializes a global `StrideVersionManager` instance and constructs a command hierarchy using `System.CommandLine` [sources/launcher/Stride.Cli/Program.cs:12-60](). Unhandled exceptions are intercepted by `CliCrashHandler`, ensuring clean error presentation or interactive crash reporting [sources/launcher/Stride.Cli/Program.cs:66-79]().

### Diagram: Command Mapping (Natural Language Space to Code Entity Space)

The following diagram bridges user-facing command-line inputs to their corresponding implementation classes and handler routines within the `Stride.Cli` namespace.

```mermaid
graph TD
    UserCLI["User CLI Input"] --> Root["RootCommand (Program.cs)"]
    
    Root -->|stride sdk| Sdk["SdkCommand.Create() (SdkCommand.cs)"]
    Root -->|stride new| New["NewCommand.Create() (NewCommand.cs)"]
    Root -->|stride upgrade| Upgrade["UpgradeCommand.Create() (UpgradeCommand.cs)"]
    Root -->|stride studio| Studio["ToolCommands.CreateStudio() (ToolCommands.cs)"]
    Root -->|stride asset| Asset["ToolCommands.CreateAsset() (ToolCommands.cs)"]
    Root -->|stride self update| Self["SelfUpdateCommand (Program.cs)"]
    Root -->|stride version| Version["VersionCommand (Program.cs)"]

    subgraph CodeSpace ["Code Entity Space"]
        Sdk
        New
        Upgrade
        Studio
        Asset
        Self
        Version
    end
```
Sources: [sources/launcher/Stride.Cli/Program.cs:22-59](), [sources/launcher/Stride.Cli/ToolCommands.cs:15-70]()

---

## Version Management (`StrideVersionManager`)

`StrideVersionManager` coordinates locally installed Stride versions using the shared NuGet package store (`NugetStore`) [sources/launcher/Stride.Cli/Core/StrideVersionManager.cs:16-21](). It provides APIs for enumerating local installs, querying available server versions, installing specific engine packages with progress reporting, and safely managing engine instances by resolving dependency closures.

### Data Flow: Version Resolution and Installation

```mermaid
sequenceDiagram
    participant CLI as "NewCommand / UpgradeCommand"
    participant SVM as "StrideVersionManager"
    participant NS as "NugetStore"
    participant Feed as "NuGet Package Source"

    CLI->>SVM: Install(versionSpec, includePrerelease, progress)
    SVM->>Feed: FindSourcePackagesById("Stride.GameStudio")
    Feed-->>SVM: IReadOnlyList<NugetServerPackage>
    SVM->>SVM: Resolve(available, versionSpec)
    SVM->>NS: InstallPackage(target.Id, target.Version)
    NS->>Feed: Download Package & Dependencies
    Feed-->>NS: Transfer Archives
    NS-->>SVM: NugetLocalPackage
    SVM-->>CLI: StrideVersion
```
Sources: [sources/launcher/Stride.Cli/Core/StrideVersionManager.cs:43-110]()

---

## Project Generation (`stride new`)

The `new` subcommand handles the instantiation of new projects and item templates from an installed Stride version's template catalog. It supports template short names, custom project names, output paths, parameter injection, and non-empty directory checks.

Key mechanisms include:
* **Template Discovery:** Loads template definitions from resolved Stride version packages.
* **Parameter Forwarding:** Unmatched command-line tokens are parsed as template parameters (e.g., `--platforms windows,linux`).
* **Instantiation:** Delegates actual file generation to template engine APIs, returning status codes.

Sources: [sources/launcher/Stride.Cli/Program.cs:49]()

---

## Project Upgrading (`stride upgrade`)

The `upgrade` subcommand migrates existing project and solution files to a newer installed Stride version.

```mermaid
graph TD
    Start["stride upgrade [path]"] --> ResolvePath["Find solution or project via manager.FindSolution()"]
    ResolvePath --> ResolveTarget["Resolve target Stride version (--version or newest installed)"]
    ResolveTarget --> CheckCompiler["LocateAssetCompiler(target)"]
    CheckCompiler -->|Missing| AutoInstall["Install target Stride version via StrideVersionManager"]
    AutoInstall --> RunCompiler
    CheckCompiler -->|Present| RunCompiler["Invoke Asset Compiler 'upgrade' verb"]
    RunCompiler --> Backup["Create automatic file backups (unless --no-backup)"]
    Backup --> Complete["Finish Migration"]
```
Sources: [sources/launcher/Stride.Cli/Program.cs:50]()

---

## SDK and Tool Integration (`sdk`, `studio`, `asset`)

* **`sdk` Commands:** Managed via `SdkCommand`, allowing users to `list`, `install`, `uninstall`, and `update` Stride SDK packages from configured NuGet sources [sources/launcher/Stride.Cli/Program.cs:48]().
* **`studio` Command:** Handled by `ToolCommands.CreateStudio()`, which resolves the correct version of GameStudio for the active project or directory context, chooses between Avalonia and WPF implementations via `ChooseEditor`, and spawns the editor process natively or under Wine [sources/launcher/Stride.Cli/ToolCommands.cs:15-70](), [sources/launcher/Stride.Cli/Tools.cs:13-80]().
* **`asset` Command:** Handled by `ToolCommands.CreateAsset()`, acting as a direct execution wrapper over the underlying Stride Asset Compiler for headless asset building and content processing [sources/launcher/Stride.Cli/Program.cs:52]().

Sources: [sources/launcher/Stride.Cli/Program.cs:48-52](), [sources/launcher/Stride.Cli/ToolCommands.cs:15-70](), [sources/launcher/Stride.Cli/Tools.cs:13-80]()

---

# Page: Core Engine Architecture

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.Core.Assets.Quantum/Templates/QuantumGraphTemplateGenerator.cs
- sources/assets/Stride.Core.Assets.Quantum/Templates/QuantumTemplateRegistration.cs
- sources/assets/Stride.Core.Assets/PackageSaveParameters.cs
- sources/assets/Stride.Core.Assets/Templates/SessionTemplateGenerator.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/Stride.Core.BuildEngine.Common.csproj
- sources/core/Stride.Core.Design/Properties/AssemblyInfo.cs
- sources/core/Stride.Core.Mathematics/Stride.Core.Mathematics.csproj
- sources/core/Stride.Core.Reflection/Stride.Core.Reflection.csproj
- sources/core/Stride.Core.Translation/Stride.Core.Translation.csproj
- sources/core/Stride.Core.Yaml/Stride.Core.Yaml.csproj
- sources/core/Stride.Core/IService.cs
- sources/core/Stride.Core/IServiceRegistry.cs
- sources/core/Stride.Core/ServiceRegistry.cs
- sources/core/Stride.Core/Stride.Core.csproj
- sources/engine/Stride.Assets/Templates/AddPluginGenerator.cs
- sources/engine/Stride.Debugger/Stride.Debugger.csproj
- sources/engine/Stride.Engine.NoAssets.Tests/StaleTypesTests.cs
- sources/engine/Stride.Engine.Tests/TestEntityManager.cs
- sources/engine/Stride.Engine/Engine/EntityManager.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IComponent.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IDrawProcessor.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IProcessorBase.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IUpdateProcessor.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs
- sources/engine/Stride.Engine/Engine/Game.cs
- sources/engine/Stride.Engine/Properties/AssemblyInfo.cs
- sources/presentation/Stride.Core.Quantum/Stride.Core.Quantum.csproj
- sources/tools/Stride.EffectCompilerServer/Stride.EffectCompilerServer.csproj
- sources/tools/Stride.TestRunner/Stride.TestRunner.csproj
- sources/tools/Stride.VisualStudio.Commands/Stride.VisualStudio.Commands.csproj
- tests/enduser/Stride.Packaging.Tests/PluginTemplateTests.cs

</details>



## Purpose and Scope

This document describes the foundational architecture of the Stride engine runtime, including its module layering, Entity-Component System (ECS), scene management, graphics, shaders, and core runtime services. As a parent page, it provides a high-level overview of Stride's core systems and delegates detailed technical explanations to its designated child pages.

**Related Child Pages:**
- For graphics hardware abstraction, devices, and command lists, see [Graphics System](#2.1).
- For render systems, render features, and materials, see [Rendering Pipeline](#2.2).
- For entities, components, entity processors, and the game loop, see [Entity Component System](#2.3).
- For the Stride Shader Language and effect compilation, see [Shader System (SDSL)](#2.4).
- For platform windowing, SDL/WinForms backends, and input management, see [Platform, Windowing and Input](#2.5).
- For mathematics, dispatcher threading, and serialization, see [Core Runtime Services](#2.6).
- For UI element trees, audio/video backends, and VR integration, see [UI, Audio, Video and VR Subsystems](#2.7).

---

## Core Module Layering

The Stride engine is organized into a layered assembly structure where foundational libraries provide low-level primitives, mathematics, and serialization capabilities to higher-level engine frameworks and application layers.

Diagram: Core Module Dependencies
```mermaid
graph TB
    StrideCore["Stride.Core<br/>sources/core/Stride.Core/Stride.Core.csproj"]
    StrideMath["Stride.Core.Mathematics<br/>sources/core/Stride.Core.Mathematics/Stride.Core.Mathematics.csproj"]
    StrideGraphics["Stride.Graphics<br/>sources/engine/Stride.Graphics/Stride.Graphics.csproj"]
    StrideGames["Stride.Games<br/>sources/engine/Stride.Games/Stride.Games.csproj"]
    StrideEngine["Stride.Engine<br/>sources/engine/Stride.Engine/Stride.Engine.csproj"]

    StrideCore --> StrideMath
    StrideMath --> StrideGraphics
    StrideGraphics --> StrideGames
    StrideGames --> StrideEngine
```

Sources: `Stride.Core` [sources/core/Stride.Core/Stride.Core.csproj:1-87](), `Stride.Graphics` [sources/engine/Stride.Graphics/Stride.Graphics.csproj:1-51](), `Stride.Engine` [sources/engine/Stride.Engine/Stride.Engine.csproj:1-37]().

---

## Game Loop and Lifecycle

The `GameBase` and `Game` classes serve as the core entry point and orchestrator for the engine's execution loop, managing timing, platform updates, and frame rendering. Services are coordinated via `ServiceRegistry` [sources/core/Stride.Core/ServiceRegistry.cs:32-165]().

### The Game Loop Sequence

The game loop is driven by the `Tick()` method, which updates game time, executes component and script updates, and triggers the rendering pipeline.

Diagram: Game Loop Sequence
```mermaid
sequenceDiagram
    participant GamePlatform as "GamePlatform"
    participant GameBase as "GameBase"
    participant SceneSystem as "SceneSystem"
    participant RenderSystem as "RenderSystem"

    GamePlatform->>GameBase: "Tick()"
    GameBase->>GameBase: "UpdateTime.Update()"
    GameBase->>GameBase: "Update(gameTime)"
    GameBase->>SceneSystem: "Update(gameTime)"
    SceneSystem->>SceneSystem: "SceneInstance.Update()"
    GameBase->>GameBase: "BeginDraw()"
    GameBase->>GameBase: "Draw(gameTime)"
    GameBase->>SceneSystem: "Draw() via RenderSystem"
    GameBase->>GameBase: "EndDraw()"
    GameBase->>GameBase: "Present()"
```

Sources: `GameBase.Tick` [sources/engine/Stride.Games/GameBase.cs:185](), `GamePlatform.OnRunCallback` [sources/engine/Stride.Games/GamePlatform.cs:135-157](), `SceneSystem.Update` [sources/engine/Stride.Engine/Engine/SceneSystem.cs:157-162]().

---

## Entity-Component System (ECS)

Stride implements a robust Entity-Component System (ECS) where entities act as containers for components, and `EntityManager` [sources/engine/Stride.Engine/Engine/EntityManager.cs:26-736]() and `ProcessorManager` [sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs:17-226]() coordinate processors to execute logic over matching component sets.

For detailed information on the scene graph, component lifecycles, transform hierarchies, and update engines, see [Entity Component System](#2.3).

Sources: `Entity` [sources/engine/Stride.Engine/Engine/Entity.cs:31-66](), `SceneSystem` [sources/engine/Stride.Engine/Engine/SceneSystem.cs:20-41]().

---

## Graphics System

The graphics subsystem provides a low-overhead, multi-API abstraction layer supporting Vulkan, Direct3D 11, and Direct3D 12. It manages device creation, command recording via `CommandList`, swap chains, and hardware resource barriers.

For detailed information on graphics devices, command lists, swap chains, and multi-API presentation, see [Graphics System](#2.1). For rendering features, materials, and post-processing, see [Rendering Pipeline](#2.2).

Sources: `Stride.Graphics.csproj` [sources/engine/Stride.Graphics/Stride.Graphics.csproj:1-51](), `GraphicsDeviceManager` [sources/engine/Stride.Games/GraphicsDeviceManager.cs:40-62]().

---

## Shader System (SDSL)

Stride utilizes the Stride Shader Language (SDSL), which introduces object-oriented shader programming through shader classes, inheritance, mixing, and automatic composition. The shader compiler translates SDSL into intermediate representations (such as SPIR-V) before targeting specific graphics APIs.

For detailed information on the SDSL parser, AST generation, shader mixing (`ShaderMixer`), and effect compilation pipelines, see [Shader System (SDSL)](#2.4).

Sources: `Stride.EffectCompilerServer` [sources/tools/Stride.EffectCompilerServer/Stride.EffectCompilerServer.csproj:1-27]().

---

## Platform, Windowing and Input

Platform integration handles OS-specific initialization, window management, and message loops through `GamePlatform` and `GameWindow` abstractions (supporting SDL, WinForms, Android, and iOS). The `InputManager` coordinates input data gathered from raw input, XInput, and DirectInput sources.

For detailed information on windowing backends, raw input, and device management, see [Platform, Windowing and Input](#2.5).

Sources: `Game` [sources/engine/Stride.Engine/Engine/Game.cs:36-121](), `InputSourceWindowsDirectInput` [sources/engine/Stride.Input/Windows/InputSourceWindowsDirectInput.cs:19-35]().

---

## Core Runtime Services

The foundational layer (`Stride.Core`) provides core runtime utilities including vector/matrix mathematics (`Stride.Core.Mathematics`), service registries (`ServiceRegistry`), cooperative multitasking via micro-threading, binary serialization, and assembly registry mechanisms.

For detailed information on foundational core runtime services, see [Core Runtime Services](#2.6).

Sources: `Stride.Core.csproj` [sources/core/Stride.Core/Stride.Core.csproj:1-87](), `ServiceRegistry` [sources/core/Stride.Core/ServiceRegistry.cs:32-165]().

---

## UI, Audio, Video and VR Subsystems

Stride provides specialized high-level subsystems for user interfaces (`Stride.UI`), spatial audio and video playback, and VirtualReality integration supporting OpenXR and OpenVR backends.

For detailed information on the UI element tree, sprite fonts, audio/video backends, and VR integration, see [UI, Audio, Video and VR Subsystems](#2.7).

Sources: `Game` [sources/engine/Stride.Engine/Engine/Game.cs:36-121]().

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/engine/Stride.Assets/Effect/EffectCompileCommand.cs
- sources/engine/Stride.Engine/Shaders.Compiler/EffectCompilerFactory.cs
- sources/engine/Stride.Engine/Shaders.Compiler/RemoteEffectCompiler.cs
- sources/engine/Stride.Engine/Stride.Engine.csproj
- sources/engine/Stride.Engine/buildTransitive/Stride.Engine.targets
- sources/engine/Stride.Games/Stride.Games.csproj
- sources/engine/Stride.Graphics.Regression/Stride.Graphics.Regression.csproj
- sources/engine/Stride.Graphics.Tests/TestBindlessTier.cs
- sources/engine/Stride.Graphics.Tests/TestFormatMultisampleSupport.cs
- sources/engine/Stride.Graphics/BindlessTier.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsDeviceFeatures.Direct3D12.cs
- sources/engine/Stride.Graphics/GraphicsDevice.cs
- sources/engine/Stride.Graphics/GraphicsDeviceFeatures.Bindless.cs
- sources/engine/Stride.Graphics/GraphicsDeviceFeatures.cs
- sources/engine/Stride.Graphics/Stride.Graphics.csproj
- sources/engine/Stride.Graphics/Vulkan/GraphicsDeviceFeatures.Vulkan.cs
- sources/engine/Stride.Input/Stride.Input.csproj
- sources/engine/Stride.Input/Windows/InputSourceWindowsDirectInput.cs
- sources/engine/Stride.Rendering/Stride.Rendering.csproj
- sources/shaders/Stride.Shaders.Effects/EffectBytecode.cs
- sources/shaders/Stride.Shaders.Effects/EffectReflection.cs
- sources/shaders/Stride.Shaders.Effects/ShaderMixinObjectId.cs
- sources/tools/Stride.EffectCompilerServer/EffectCompilerServer.cs
- sources/tools/Stride.Graphics.RenderDocPlugin/Stride.Graphics.RenderDocPlugin.csproj

</details>



## Purpose and Scope

The Graphics System provides a unified, cross-platform abstraction layer for rendering operations in Stride. It exposes a high-level API that applications use to create graphics resources, record rendering commands, and present images to the screen. The system abstracts over multiple low-level graphics APIs including Vulkan, Direct3D 11, and Direct3D 12, allowing the same application code to run across different platforms and graphics backends [sources/engine/Stride.Graphics/GraphicsDevice.cs:15-103](), [sources/engine/Stride.Graphics/Stride.Graphics.csproj:1-53]().

This document covers the core graphics rendering pipeline, command recording, resource management, and presentation at a high level. For specific details on device creation and hardware interfaces, see the child sections.

---

## Architecture Overview

The Graphics System bridges high-level rendering concepts to specific graphics API backends through a layered architecture involving `GraphicsDevice`, `GraphicsDeviceFeatures`, and backend-specific feature implementations.

Diagram Title: Graphics System Abstraction Architecture
```mermaid
graph TB
    subgraph "Natural Language Space: Core Systems"
        DeviceManagement["Device Management"]
        FeatureQuery["Feature Enumeration"]
        ResourceAllocation["Resource Allocation"]
    end

    subgraph "Code Entity Space: Classes & Backends"
        GraphicsDevice["GraphicsDevice<br/>sources/engine/Stride.Graphics/GraphicsDevice.cs"]
        GraphicsDeviceFeatures["GraphicsDeviceFeatures<br/>sources/engine/Stride.Graphics/GraphicsDeviceFeatures.cs"]
        D3D12Features["Direct3D12 Features<br/>sources/engine/Stride.Graphics/Direct3D12/GraphicsDeviceFeatures.Direct3D12.cs"]
        VulkanFeatures["Vulkan Features<br/>sources/engine/Stride.Graphics/Vulkan/GraphicsDeviceFeatures.Vulkan.cs"]
    end

    DeviceManagement --> GraphicsDevice
    FeatureQuery --> GraphicsDeviceFeatures
    ResourceAllocation --> GraphicsDevice
    GraphicsDeviceFeatures -.-> D3D12Features
    GraphicsDeviceFeatures -.-> VulkanFeatures
```
Sources: [sources/engine/Stride.Graphics/GraphicsDevice.cs:15-104](), [sources/engine/Stride.Graphics/GraphicsDeviceFeatures.cs:26-67](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDeviceFeatures.Direct3D12.cs:38-88](), [sources/engine/Stride.Graphics/Vulkan/GraphicsDeviceFeatures.Vulkan.cs:16-57]()

---

## Graphics Device and Command Lists

The `GraphicsDevice` class serves as the central management object for the graphics system, handling device initialization, resource allocation, and state caching such as `CachedPipelineStates` and `CachedSamplerStates` [sources/engine/Stride.Graphics/GraphicsDevice.cs:16-28](). It exposes queries for allocated GPU memory (`BuffersMemory`, `TextureMemory`) and adapter details (`RendererName`) [sources/engine/Stride.Graphics/GraphicsDevice.cs:83-104]().

Command recording is managed via `CommandList` instances, which abstract command buffers across Vulkan, D3D11, and D3D12.

For details, see [Graphics Device and Command Lists](#2.1.1).

Sources: [sources/engine/Stride.Graphics/GraphicsDevice.cs:16-104]()

---

## Graphics Hardware Abstraction

Stride abstracts physical hardware capabilities through `GraphicsAdapter`, `GraphicsOutput`, and backend-specific feature validation structures [sources/engine/Stride.Graphics/GraphicsDeviceFeatures.cs:26-67](). The system queries hardware capabilities such as format support, multi-sampling quality levels, and descriptor indexing tiers (`GpuBindless`) across different graphics backends [sources/engine/Stride.Graphics/Direct3D12/GraphicsDeviceFeatures.Direct3D12.cs:60-105](), [sources/engine/Stride.Graphics/Vulkan/GraphicsDeviceFeatures.Vulkan.cs:33-57]().

Presentation is handled via swap chains and presenters that manage back-buffer rotation and synchronization.

For details, see [Graphics Hardware Abstraction](#2.1.2).

Sources: [sources/engine/Stride.Graphics/GraphicsDeviceFeatures.cs:26-67](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDeviceFeatures.Direct3D12.cs:60-105](), [sources/engine/Stride.Graphics/Vulkan/GraphicsDeviceFeatures.Vulkan.cs:33-57]()

---

# Page: Graphics Device and Command Lists

# Graphics Device and Command Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/core/Stride.Core.Tests/TestSerialization.cs
- sources/core/Stride.Core/Serialization/DataSerializer.cs
- sources/engine/Stride.Engine.Tests/SpriteTestGame.cs
- sources/engine/Stride.Graphics.Tests.10_0/MaterialTransparencyTests.cs
- sources/engine/Stride.Graphics.Tests.10_0/NextGen/NextGenTest1.cs
- sources/engine/Stride.Graphics.Tests.11_0/Assets/BufferBarrierReadTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/BufferBarrierTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/BufferHazardReadTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/MipDownsampleTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/UnorderedAccessReverseIncrementTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/UnorderedAccessSlowWriteTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/TestBufferBarrier.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestComputeReadMipWriteNextMip.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestSyncValidationBufferHazard.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestUnorderedAccessAfterShaderResource.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestUnorderedAccessBarrier.cs
- sources/engine/Stride.Graphics.Tests/TestBufferTypedUnorderedAccess.cs
- sources/engine/Stride.Graphics.Tests/TestCaptureState.cs
- sources/engine/Stride.Graphics.Tests/TestCustomEffect.cs
- sources/engine/Stride.Graphics.Tests/TestGeometricPrimitives.cs
- sources/engine/Stride.Graphics.Tests/TestGpuProfiling.cs
- sources/engine/Stride.Graphics.Tests/TestRenderOutputDescription.cs
- sources/engine/Stride.Graphics.Tests/TestRenderToTexture.cs
- sources/engine/Stride.Graphics.Tests/TestSprite.cs
- sources/engine/Stride.Graphics.Tests/TestSubmittedLayouts.cs
- sources/engine/Stride.Graphics.Tests/TestSubresourceLayoutTracker.cs
- sources/engine/Stride.Graphics.Tests/TestTextureViewBarriers.cs
- sources/engine/Stride.Graphics.Tests/TestTimestampQueries.cs
- sources/engine/Stride.Graphics.Tests/TestUnorderedAccessTransitionUnbind.cs
- sources/engine/Stride.Graphics.Tests/TestVulkanBarrierBatching.cs
- sources/engine/Stride.Graphics/BarrierAccess.cs
- sources/engine/Stride.Graphics/BarrierLayout.cs
- sources/engine/Stride.Graphics/BarrierSync.cs
- sources/engine/Stride.Graphics/BlendStateDescription.cs
- sources/engine/Stride.Graphics/BlendStateRenderTargetDescription.cs
- sources/engine/Stride.Graphics/BlendStates.cs
- sources/engine/Stride.Graphics/Buffer.Argument.cs
- sources/engine/Stride.Graphics/Buffer.Constant.cs
- sources/engine/Stride.Graphics/Buffer.Index.cs
- sources/engine/Stride.Graphics/Buffer.Raw.cs
- sources/engine/Stride.Graphics/Buffer.Structured.cs
- sources/engine/Stride.Graphics/Buffer.Typed.cs
- sources/engine/Stride.Graphics/Buffer.Vertex.cs
- sources/engine/Stride.Graphics/Buffer.cs
- sources/engine/Stride.Graphics/BufferDescription.cs
- sources/engine/Stride.Graphics/BufferFlags.cs
- sources/engine/Stride.Graphics/DepthStencilStateDescription.cs
- sources/engine/Stride.Graphics/DepthStencilStates.cs
- sources/engine/Stride.Graphics/DepthStencilStencilOpDescription.cs
- sources/engine/Stride.Graphics/Direct3D11/Buffer.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/CommandList.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D12/BarrierMapping.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/Buffer.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/CompiledCommandList.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/DescriptorPool.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/DescriptorSet.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/DescriptorSetLayout.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/EnhancedBarriers.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsResource.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsResourceBase.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/MappedResource.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/PipelineState.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/QueryPool.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs
- sources/engine/Stride.Graphics/GraphicsResource.cs
- sources/engine/Stride.Graphics/GraphicsResourceAllocator.cs
- sources/engine/Stride.Graphics/GraphicsResourceBase.cs
- sources/engine/Stride.Graphics/GraphicsResourceFactoryBase.cs
- sources/engine/Stride.Graphics/GraphicsResourceLifetimeState.cs
- sources/engine/Stride.Graphics/GraphicsResourceLink.cs
- sources/engine/Stride.Graphics/GraphicsResourceRecyclePolicyDelegate.cs
- sources/engine/Stride.Graphics/GraphicsResourceState.cs
- sources/engine/Stride.Graphics/GraphicsResourceUsage.cs
- sources/engine/Stride.Graphics/MutablePipelineState.cs
- sources/engine/Stride.Graphics/Null/CommandList.Null.cs
- sources/engine/Stride.Graphics/PipelineStateDescription.cs
- sources/engine/Stride.Graphics/RasterizerStateDescription.cs
- sources/engine/Stride.Graphics/RasterizerStates.cs
- sources/engine/Stride.Graphics/RenderOutputDescription.cs
- sources/engine/Stride.Graphics/ResourceBarrierDescription.cs
- sources/engine/Stride.Graphics/ResourceBinder.cs
- sources/engine/Stride.Graphics/SubmittedLayoutReplay.cs
- sources/engine/Stride.Graphics/SubresourceLayoutTracker.cs
- sources/engine/Stride.Graphics/Texture.cs
- sources/engine/Stride.Graphics/TextureFlags.cs
- sources/engine/Stride.Graphics/TextureSubresourceRange.cs
- sources/engine/Stride.Graphics/VertexDeclaration.cs
- sources/engine/Stride.Graphics/Vulkan/BarrierMapping.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Buffer.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/CompiledCommandList.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/DescriptorPool.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/DescriptorSet.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/DescriptorSetLayout.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsAdapterFactory.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsResource.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/PipelineBarriers.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/PipelineState.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/QueryPool.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/SamplerState.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/SwapChainGraphicsPresenter.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Texture.Android.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Texture.Apple.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Texture.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/VulkanConvertExtensions.cs
- sources/engine/Stride.Rendering/Rendering/Compositing/MSAAResolver.cs
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/ComputeEffectShader.cs
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/GGXPrefiltering/RadiancePrefilteringGGX.cs

</details>



## Purpose and Scope

This document covers the core graphics abstraction layer in Stride, focusing on `GraphicsDevice` and `CommandList` — the fundamental components for rendering operations. The `GraphicsDevice` manages the graphics hardware and resources, while `CommandList` records rendering commands for deferred execution. Together, they provide a unified API across multiple graphics backends (Vulkan, Direct3D 12, Direct3D 11).

For information about graphics resource types like textures and buffers, see their respective documentation. For pipeline state and shader management, see the Pipeline State documentation. For presentation and swap chains, see [Graphics Hardware Abstraction](#2.1.2).

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:19-25](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:24-28]()

---

## GraphicsDevice Architecture

The `GraphicsDevice` class serves as the central interface to the graphics hardware, managing device initialization, resource allocation, command execution, and synchronization. It abstracts the underlying graphics API (Vulkan, D3D12, D3D11) through conditional compilation.

### Device Initialization and Lifecycle

`GraphicsDevice` initialization occurs in platform-specific partial methods. The device is created with a requested graphics profile, which determines feature level and capabilities.

**Device Initialization Code Mapping:**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DeviceInit["Device Initialization and Hardware Setup"]
    end
    subgraph "CodeEntitySpace"
        DeviceInit --> VulkanFile["GraphicsDevice.Vulkan.cs"]
        DeviceInit --> D3D12File["GraphicsDevice.Direct3D12.cs"]
        VulkanFile --> VkDeviceField["VkDevice nativeDevice"]
        VulkanFile --> VkQueueField["VkQueue NativeCommandQueue"]
        D3D12File --> D3DDeviceField["ID3D12Device* nativeDevice"]
        D3D12File --> D3DQueueField["ID3D12CommandQueue* nativeCommandQueue"]
    end
```
Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:48-55](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-85]()

### Key Device Properties and State

| Property | Type | Purpose |
|----------|------|---------|
| `NativeDevice` | `VkDevice` / `ID3D12Device*` | Platform-specific device handle [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:51-51](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-82]() |
| `NativeCommandQueue` | `VkQueue` / `ID3D12CommandQueue*` | Main graphics command queue [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:53-53](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:83-83]() |
| `IsDeferred` | `bool` | Always true; command lists execute deferred |
| `FrameFence` | `FenceHelper` | Tracks frame completion [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:72-72]() |
| `CommandListFence` | `FenceHelper` | Tracks command list execution [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:73-73]() |
| `CopyFence` | `FenceHelper` | Tracks copy operations [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:74-74]() |

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:51-77](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-101]()

### Resource Management

The device manages pools for efficient resource allocation and reuse:

**Vulkan Resource Pools:**
- `DescriptorPools` (`HeapPool`): Manages `VkDescriptorPool` objects [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:77-77]()
- `NativeCopyCommandPools` (`ThreadLocal<CommandBufferPool>`): Per-thread command buffers for copy operations [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:56-56]()
- `DescriptorPoolLists` / `StagingResourceLists`: Concurrent pools for temporary lists [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:28-30]()

**Direct3D 12 Resource Pools:**
- `CommandAllocators` (`CommandAllocatorPool`): Reuses `ID3D12CommandAllocator` objects [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:121-125]()
- `DescriptorHeapLists` (`ConcurrentPool`): Manages native Direct3D 12 Descriptor Heaps [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:76-76]()
- `StagingResourceLists` (`ConcurrentPool`): Pool for staging resource lists [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:68-68]()

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:27-77](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:67-77]()

---

## CommandList Recording and Execution

`CommandList` provides the API for recording graphics commands. Commands are recorded into a platform-specific native command buffer and executed later as a batch.

### CommandList Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: New(device)
    Created --> Recording: Reset()
    Recording --> Recording: Draw/Clear/SetXXX
    Recording --> Closed: Close()
    Closed --> Executed: ExecuteCommandList()
    Executed --> Recording: Reset()
    Executed --> [*]: Destroy
    
    note right of Recording
        Commands recorded to
        native command buffer
    end note
    
    note right of Closed
        CompiledCommandList
        ready for submission
    end note
```
Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:79-152]()

### Command Recording Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CmdRec["Command List Recording and Buffer Management"]
    end
    subgraph "CodeEntitySpace"
        CmdRec --> VulkanCL["CommandList.Vulkan.cs"]
        CmdRec --> D3D12CL["CommandList.Direct3D12.cs"]
        VulkanCL --> VkBuffPool["CommandBufferPool CommandBufferPool"]
        VulkanCL --> VkCmdBuf["CompiledCommandList currentCommandList"]
        D3D12CL --> D12Queue["Queue<ComPtr<ID3D12GraphicsCommandList7>> NativeCommandLists"]
        D12CL --> SrvHeapWrap["DescriptorHeapWrapper srvHeap"]
    end
```
Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:24-78](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:31-66]()

### Reset and Begin Recording

**Vulkan:**
The `Reset()` method increments `CommandListId` to force barrier re-issuance, clears layout dictionaries, and acquires a native command buffer from `CommandBufferPool`, initializing it via `vkBeginCommandBuffer` [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:103-134]().

**Direct3D 12:**
`Reset()` flushes resource barriers, resets SRV and sampler heaps, clears descriptor mappings, and acquires a fresh command allocator [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:146-166]().

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:103-141](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:146-166]()

### Close and Compile

`Close()` finalizes recording and returns a `CompiledCommandList`:

**Vulkan Close:**
1. Call `CleanupRenderPass()` to end any active render pass.
2. Call `vkEndCommandBuffer()`.
3. Clear updating command lists on staging resources and return `CompiledCommandList`.

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:150-160]()

---

## Synchronization and Fences

Stride uses fences (timeline semaphores in Vulkan, `ID3D12Fence` in D3D12) for GPU-GPU and CPU-GPU synchronization.

### Fence Types and Usage

| Fence | Purpose | Signaled When |
|-------|---------|---------------|
| `FrameFence` | Tracks frame completion | End of frame / Swapchain presentation [sources/engine/Stride.Graphics/Vulkan/SwapChainGraphicsPresenter.Vulkan.cs:148-161]() |
| `CommandListFence` | Tracks command list execution | Command list submitted to queue |
| `CopyFence` | Tracks copy operations | Copy command buffer submitted |

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:72-76]()

---

## Resource State Management

Graphics resources transition between states (layouts in Vulkan, resource states in D3D12) to satisfy hardware requirements for different operations.

### Resource State Tracking and Barriers

Stride tracks resource layouts per command list using dictionaries such as `currentCbLayouts` and `currentCbBufferLayouts` in Vulkan [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:35-63](), and `cbLayouts` and `pendingBarriers` in Direct3D 12 [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:41-59]().
- **Vulkan:** Uses `VkImageLayout`, `VkAccessFlags`, and `VkPipelineStageFlags` converted via `BarrierMapping` [sources/engine/Stride.Graphics/Vulkan/BarrierMapping.Vulkan.cs:13-87]().
- **Direct3D 12:** Uses `ResourceStates` enum and explicit `ResourceBarrierTransition` calls, coalesced via internal barrier maps.

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:35-63](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:41-59]()

---

## Descriptor Management

### Descriptor Sets (Vulkan)
Vulkan uses `VkDescriptorPool` and `VkDescriptorSet`. The `CommandList` tracks allocated type counts and sets to manage descriptor allocation dynamically during command recording [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:70-74]().

### Descriptor Heaps (Direct3D 12)
D3D12 manages heaps per command list for Shader Resource Views, Constant Buffers, Unordered Access Views, and Samplers, caching CPU/GPU handle mappings to avoid redundant copies [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:31-63]().

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:70-74](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:31-63]()

---

## Resource Recreations

Resources such as `Texture` and `Buffer` provide a `Recreate` method. This is typically used during device reset scenarios or when initial data needs to be re-uploaded to the GPU.

**Buffer Initialization:**
`Buffer.InitializeFromImpl` creates native buffers and allocates device memory according to `BufferDescription` and view flags (VertexBuffer, IndexBuffer, UniformBuffer, StorageBuffer) [sources/engine/Stride.Graphics/Vulkan/Buffer.Vulkan.cs:23-156](), [sources/engine/Stride.Graphics/Direct3D12/Buffer.Direct3D12.cs:47-114]().

**Texture Initialization:**
Textures are initialized via `InitializeFromImpl`, mapping pixel formats and configuring `VkImageAspectFlags` and subresource ranges [sources/engine/Stride.Graphics/Vulkan/Texture.Vulkan.cs:126-146](), [sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs:118-130]().

Sources: [sources/engine/Stride.Graphics/Vulkan/Buffer.Vulkan.cs:23-156](), [sources/engine/Stride.Graphics/Vulkan/Texture.Vulkan.cs:126-146]()

---

## Performance Considerations

- **Command List Recycling:** Stride reuses native command buffer objects and allocation pools to minimize per-frame allocation overhead [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:91-98]().
- **Concurrent Execution:** `QueueLock` serializes native queue submissions across threads [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:54-54](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:107-107]().
- **Alignment:** Constant buffers and uniform allocations respect hardware alignment constraints.

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:54-54](), [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:91-98]()

---

# Page: Graphics Hardware Abstraction

# Graphics Hardware Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/LogListenerRedirectToAction.cs
- sources/core/Stride.Core/Diagnostics/ConsoleLogListener.cs
- sources/core/Stride.Core/Diagnostics/DebugLogListener.cs
- sources/core/Stride.Core/Diagnostics/LogListener.cs
- sources/core/Stride.Core/ThreadThrottler.cs
- sources/engine/Stride.Assets.Tests/TestMaterialGenerator.cs
- sources/engine/Stride.Assets/Materials/MaterialAssetCompiler.cs
- sources/engine/Stride.Foundation/Effects/ParameterCollectionExtensions.cs
- sources/engine/Stride.Games/GameBase.cs
- sources/engine/Stride.Games/GameGraphicsParameters.cs
- sources/engine/Stride.Games/GameSystemBase.cs
- sources/engine/Stride.Games/GameWindowRenderer.cs
- sources/engine/Stride.Games/GraphicsDeviceManager.cs
- sources/engine/Stride.Games/IDrawable.cs
- sources/engine/Stride.Games/IGameSystemBase.cs
- sources/engine/Stride.Graphics/CommandList.DebugScope.cs
- sources/engine/Stride.Graphics/DebugScopeFrame.cs
- sources/engine/Stride.Graphics/Direct3D/ComPtrEqualityComparer.cs
- sources/engine/Stride.Graphics/Direct3D/ComPtrHelpers.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/DisplayMode.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/DxgiConstants.cs
- sources/engine/Stride.Graphics/Direct3D/GraphicsAdapter.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsDevice.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsOutput.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsResource.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsResourceBase.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/QueryPool.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/SamplerState.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/Texture.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsOutput.Direct3D12.cs
- sources/engine/Stride.Graphics/DisplayMode.cs
- sources/engine/Stride.Graphics/GraphicsAdapter.cs
- sources/engine/Stride.Graphics/GraphicsAdapterFactory.cs
- sources/engine/Stride.Graphics/GraphicsDevice.DebugScope.cs
- sources/engine/Stride.Graphics/GraphicsDeviceException.cs
- sources/engine/Stride.Graphics/GraphicsOutput.cs
- sources/engine/Stride.Graphics/GraphicsPresenter.cs
- sources/engine/Stride.Graphics/PresentInterval.cs
- sources/engine/Stride.Graphics/PresentationParameters.cs
- sources/engine/Stride.Graphics/Rational.cs
- sources/engine/Stride.Graphics/RenderTargetGraphicsPresenter.cs
- sources/engine/Stride.Graphics/Vulkan/DisplayMode.Vulkan.cs
- sources/engine/Stride.Graphics/WindowHandle.cs
- sources/engine/Stride.Rendering/Rendering/EffectSystem.cs
- sources/engine/Stride.Rendering/Rendering/Lights/LightShaderGroupDynamic.cs
- sources/engine/Stride.Rendering/Rendering/Material.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialBlendLayer.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialClearCoatFeature.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialGeneratorContext.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialSpecularThinGlassModelFeature.cs
- sources/engine/Stride.Rendering/Rendering/QueryManager.cs

</details>



## Purpose and Scope

This document describes Stride's hardware abstraction layer for graphics adapters (GPUs), their attached outputs (monitors/displays), and display mode management. It covers adapter enumeration, output discovery, display mode querying, debug helpers, swap chain presentation, and how these components integrate with the graphics presentation system and windowing platforms.

For information about graphics device initialization and command recording, see Graphics Device and Command Lists. For information about the overall graphics system architecture, see Graphics System.

---

## Architecture Overview

Stride's graphics hardware abstraction is organized into three primary layers that represent the physical hardware hierarchy, integrated with `GameBase` and `GraphicsDeviceManager` for lifecycle management.

```mermaid
graph TB
    subgraph "Hardware Discovery Layer"
        Factory["GraphicsAdapterFactory<br/>(Static Factory)"]
    end
    
    subgraph "Adapter Layer"
        Adapter1["GraphicsAdapter<br/>(GPU/Display Subsystem)"]
        Adapter2["GraphicsAdapter<br/>(Integrated GPU)"]
    end
    
    subgraph "Output Layer"
        Output1["GraphicsOutput<br/>(Primary Monitor)"]
        Output2["GraphicsOutput<br/>(Secondary Monitor)"]
    end
    
    subgraph "Presentation Layer"
        GDM["GraphicsDeviceManager"]
        Presenter["SwapChainGraphicsPresenter"]
        Window["GameWindow<br/>(SDL/WinForms)"]
    end
    
    Factory -->|"Enumerate"| Adapter1
    Factory -->|"Enumerate"| Adapter2
    
    Adapter1 -->|"Attached to"| Output1
    Adapter1 -->|"Attached to"| Output2
    
    GDM -->|"Manages"| Presenter
    Presenter -->|"Presents to"| Window
    GDM -->|"Uses"| Adapter1
```

**Sources:** [sources/engine/Stride.Graphics/GraphicsAdapterFactory.cs:9-97](), [sources/engine/Stride.Graphics/GraphicsAdapter.cs:8-39](), [sources/engine/Stride.Graphics/GraphicsOutput.cs:9-66](), [sources/engine/Stride.Games/GraphicsDeviceManager.cs:40-113]()

---

## Graphics Adapter Factory

### Factory Initialization

The `GraphicsAdapterFactory` class provides static access to all graphics adapters. On Direct3D, it initializes a native `IDXGIFactory1` and uses it to enumerate hardware.

```mermaid
graph LR
    subgraph "GraphicsAdapterFactory.Direct3D.cs"
        Initialize["InitializeInternal()"]
        CreateFactory["CreateDxgiFactory()"]
        Enum["EnumerateAdapters()"]
    end

    subgraph "Native DXGI"
        DXGI_API["DXGI.GetApi()"]
        IDXGIFactory["IDXGIFactory1/2/6"]
    end

    Initialize --> CreateFactory
    CreateFactory --> DXGI_API
    DXGI_API -->|"Returns"| IDXGIFactory
    Initialize --> Enum
    Enum -->|"Calls"| IDXGIFactory
```

**Key Logic:**
- **Software Rendering:** If the environment variable `STRIDE_GRAPHICS_SOFTWARE_RENDERING` is "1", it attempts to enumerate WARP adapters [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:61-64]().
- **GPU Preference:** On systems supporting DXGI 1.6+, it uses `GpuPreference.HighPerformance` to sort adapters [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:65-66]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:53-102](), [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:153-181]()

---

## Graphics Adapter and Output Management

### Adapter Properties and Memory
Each `GraphicsAdapter` exposes detailed memory statistics retrieved from `AdapterDesc1` [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapter.Direct3D.cs:133-145]():
- `DedicatedVideoMemory`: Physical VRAM.
- `DedicatedSystemMemory`: System RAM reserved for the GPU.
- `SharedSystemMemory`: Dynamic system RAM shared between CPU/GPU.

### Output and HDR Support
A `GraphicsOutput` (representing a monitor) tracks HDR capabilities via `IDXGIOutput6` [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:117-154]().
- **HDR Detection:** `SupportsHDR` is true if `ColorSpace` is `Rgb_Full_G2084_None_P2020` [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:123-123]().
- **Luminance:** Exposes `MinLuminance`, `MaxLuminance`, and `MaxFullFrameLuminance` in nits [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:136-154]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapter.Direct3D.cs:81-111](), [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:103-123]()

---

## Swap Chain and Presentation

The `SwapChainGraphicsPresenter` is the concrete implementation of `GraphicsPresenter` for windowed or fullscreen display.

### Implementation Flow

```mermaid
graph TD
    subgraph "SwapChainGraphicsPresenter.Direct3D.cs"
        Constructor["Constructor"]
        CreateSC["CreateSwapChain()"]
        Present["Present()"]
    end

    subgraph "DXGI SwapChain"
        IDXGISC["IDXGISwapChain1"]
        SC_Desc["SwapChainDesc1"]
    end

    Constructor --> CreateSC
    CreateSC -->|"Fills"| SC_Desc
    CreateSC -->|"Calls Factory"| IDXGISC
    Present -->|"Calls"| IDXGISC
```

**Key Features:**
- **Flip Model Support:** The presenter checks for `flipModelSupport` and `tearingSupport` to enable modern DXGI features [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:131-131]().
- **Back Buffer Management:** It initializes a `Texture` object from the native swap chain's back buffer using `InitializeFromImpl` [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:139-147]().
- **Vertical Sync:** Managed via `PresentInterval` and the `Present` call to DXGI [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:129-129]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:53-157](), [sources/engine/Stride.Graphics/GraphicsPresenter.cs:46-112]()

---

## Debug Helpers

Stride includes platform-specific debugging utilities for native graphics APIs to assist developers in tracking resource lifetimes and naming objects in graphics debuggers (such as PIX or RenderDoc).

### Direct3D Debug Naming (`DebugHelpers`)
The `DebugHelpers` class provides extension methods on `ComPtr<T>` to assign debug names using `WKPDID_D3DDebugObjectName` for DXGI objects and D3D11/D3D12 device children [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:30-96]().

```mermaid
graph TD
    subgraph "DebugHelpers.Direct3D.cs"
        SetDebugName["SetDebugName<T>()"]
        CheckVtbl["Switch on COM Vtbl"]
        DXGIObj["IDXGIObject.SetPrivateData"]
        D3D11Obj["ID3D11DeviceChild.SetPrivateData"]
        D3D12Obj["ID3D12DeviceChild.SetName"]
    end

    SetDebugName --> CheckVtbl
    CheckVtbl -->|"IDXGIObject"| DXGIObj
    CheckVtbl -->|"ID3D11DeviceChild"| D3D11Obj
    CheckVtbl -->|"ID3D12DeviceChild"| D3D12Obj
```

- **`LogDebugNames`:** A static flag (`DebugHelpers.LogDebugNames`) allowing verbose logging of debug object name assignments to the debug output window [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:26-26], [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:101-107]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:20-109]()

---

## Platform-Specific Details

Platform backends configure adapter enumeration and presentation differently depending on the underlying OS and windowing integration.

### Vulkan Adapter and Output Details
Under Vulkan (`Stride.Graphics.API_VULKAN`), physical devices are enumerated using `vkEnumeratePhysicalDevices`, and driver details are mapped to `AdapterDriverInfo` structures [sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs:53-72](). Software rasterizers like LLVMpipe or SwiftShader are detected via `VkPhysicalDeviceType.Cpu` [sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs:141-141]().

### Mobile Lifecycle Marshalling
On mobile platforms (`GamePlatformAndroid`, `GamePlatformiOS`), application lifecycle events (such as suspension and activation) are marshalled from the UI thread to the game thread inside `GamePlatform` to ensure graphics device operations and GPU resource flushing execute safely [sources/engine/Stride.Games/GamePlatform.cs:47-55]().

**Sources:** [sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs:21-80](), [sources/engine/Stride.Games/GamePlatform.cs:35-76]()

---

## Display Mode Selection

Applications query for display modes using `FindClosestMatchingDisplayMode`. This is implemented separately for D3D11 and D3D12.

### Direct3D 12 Selection Logic
In D3D12, the system creates a temporary device with the requested `GraphicsProfile` to validate compatibility before calling `dxgiOutput->FindClosestMatchingMode` [sources/engine/Stride.Graphics/Direct3D12/GraphicsOutput.Direct3D12.cs:107-132]().

```mermaid
graph TB
    subgraph "FindClosestMatchingDisplayMode"
        ProfileLoop["Iterate GraphicsProfiles"]
        CreateDev["D3D12.CreateDevice"]
        FindMode["dxgiOutput->FindClosestMatchingMode"]
        Convert["DisplayMode.FromDescription"]
    end

    ProfileLoop --> CreateDev
    CreateDev -->|"On Success"| FindMode
    FindMode --> Convert
```

**Sources:** [sources/engine/Stride.Graphics/Direct3D12/GraphicsOutput.Direct3D12.cs:91-139](), [sources/engine/Stride.Graphics/GraphicsOutput.cs:43-66]()

---

## Graphics Device Manager Lifecycle

The `GraphicsDeviceManager` coordinates between the `GameBase` and the graphics hardware.

1. **Window Creation:** Subscribes to `game.WindowCreated` to handle resizing and orientation changes [sources/engine/Stride.Games/GraphicsDeviceManager.cs:112-152]().
2. **Device Creation:** Uses `IGraphicsDeviceFactory` (implemented by `GamePlatform`) to create the initial `GraphicsDevice` [sources/engine/Stride.Games/GraphicsDeviceManager.cs:109-110]().
3. **Resizing:** When `Window_ClientSizeChanged` is triggered, it marks `isBackBufferToResize` to update the swap chain in the next frame [sources/engine/Stride.Games/GraphicsDeviceManager.cs:84-85]().

**Sources:** [sources/engine/Stride.Games/GraphicsDeviceManager.cs:40-158](), [sources/engine/Stride.Games/GameBase.cs:98-108]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/core/Stride.Core.Serialization/Serialization/Contents/ContentManagerException.cs
- sources/engine/Stride.Assets.Models/PrefabModelAssetCompiler.cs
- sources/engine/Stride.Assets/Skyboxes/SkyboxAssetCompiler.cs
- sources/engine/Stride.Assets/Skyboxes/SkyboxGenerator.cs
- sources/engine/Stride.Engine.NoAssets.Tests/Stride.Engine.NoAssets.Tests.csproj
- sources/engine/Stride.Engine/Engine/IInstancing.cs
- sources/engine/Stride.Engine/Engine/InstanceComponent.cs
- sources/engine/Stride.Engine/Engine/InstancingComponent.cs
- sources/engine/Stride.Engine/Engine/InstancingUserArray.cs
- sources/engine/Stride.Engine/Engine/InstancingUserBuffer.cs
- sources/engine/Stride.Engine/Engine/ModelComponent.cs
- sources/engine/Stride.Engine/Engine/Processors/InstanceProcessor.cs
- sources/engine/Stride.Engine/Engine/Processors/InstancingProcessor.cs
- sources/engine/Stride.Engine/Rendering/Compositing/ForwardRenderer.LightProbes.cs
- sources/engine/Stride.Engine/Rendering/ModelRenderProcessor.cs
- sources/engine/Stride.Graphics.Tests.10_0/CelShadingTests.cs
- sources/engine/Stride.Graphics.Tests.10_0/Stride.Graphics.Tests.10_0.csproj
- sources/engine/Stride.Graphics.Tests.11_0/Stride.Graphics.Tests.11_0.csproj
- sources/engine/Stride.Graphics.Tests.11_0/TestRadiancePrefilteringGgxFaceContinuity.cs
- sources/engine/Stride.Graphics.Tests/Stride.Graphics.Tests.csproj
- sources/engine/Stride.Graphics.Tests/TestFixedSizeUI.cs
- sources/engine/Stride.Graphics.Tests/TestGeometricPrimitiveSubdivisions.cs
- sources/engine/Stride.Graphics/CommandList.cs
- sources/engine/Stride.Graphics/DepthStencilAccess.cs
- sources/engine/Stride.Graphics/GeometricPrimitives/GeometricPrimitive.Capsule.cs
- sources/engine/Stride.Graphics/GeometricPrimitives/GeometricPrimitive.Cube.cs
- sources/engine/Stride.Graphics/GeometricPrimitives/GeometricPrimitive.Cylinder.cs
- sources/engine/Stride.Graphics/GeometricPrimitives/GeometricPrimitive.GeoSphere.cs
- sources/engine/Stride.Graphics/GeometricPrimitives/GeometricPrimitive.cs
- sources/engine/Stride.Graphics/VertexHelper.cs
- sources/engine/Stride.Rendering/Extensions/IndexExtensions.cs
- sources/engine/Stride.Rendering/Extensions/VertexExtensions.cs
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/GGXPrefiltering/CubemapFaceResampleShader.sdsl
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/GGXPrefiltering/Hammersley.sdsl
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/GGXPrefiltering/RadiancePrefilteringGGXNoCompute.cs
- sources/engine/Stride.Rendering/Rendering/Core/NormalFromMeshInstanced.sdsl
- sources/engine/Stride.Rendering/Rendering/Core/NormalFromNormalMappingInstanced.sdsl
- sources/engine/Stride.Rendering/Rendering/Core/NormalFromNormalMappingTessellation.sdsl
- sources/engine/Stride.Rendering/Rendering/Core/NormalFromNormalMappingTessellationInstanced.sdsl
- sources/engine/Stride.Rendering/Rendering/Images/ColorTransforms/ColorTransformGroup.cs
- sources/engine/Stride.Rendering/Rendering/Images/ColorTransforms/ToneMap/ToneMapACESOperator.cs
- sources/engine/Stride.Rendering/Rendering/Images/ColorTransforms/ToneMap/ToneMapACESOperatorShader.sdsl
- sources/engine/Stride.Rendering/Rendering/Images/Fog/Fog.cs
- sources/engine/Stride.Rendering/Rendering/Images/Fog/FogEffect.cs
- sources/engine/Stride.Rendering/Rendering/Images/Fog/FogEffect.sdsl
- sources/engine/Stride.Rendering/Rendering/Images/ImageEffect.cs
- sources/engine/Stride.Rendering/Rendering/Images/ImageEffectShader.cs
- sources/engine/Stride.Rendering/Rendering/Images/LightShafts/LightShafts.cs
- sources/engine/Stride.Rendering/Rendering/Images/Outline/Outline.cs
- sources/engine/Stride.Rendering/Rendering/Images/Outline/OutlineEffect.cs
- sources/engine/Stride.Rendering/Rendering/Images/Outline/OutlineEffect.sdsl
- sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs
- sources/engine/Stride.Rendering/Rendering/InstancingRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/LightProbes/LightProbeShader.sdsl
- sources/engine/Stride.Rendering/Rendering/Lights/DirectLightGroup.sdsl
- sources/engine/Stride.Rendering/Rendering/Lights/LightPoint.sdsl
- sources/engine/Stride.Rendering/Rendering/Lights/LightSkyboxShader.sdsl
- sources/engine/Stride.Rendering/Rendering/Lights/LightSpot.sdsl
- sources/engine/Stride.Rendering/Rendering/Lights/LightStream.sdsl
- sources/engine/Stride.Rendering/Rendering/MaterialPass.cs
- sources/engine/Stride.Rendering/Rendering/Materials/CelShading/IMaterialCelShadingLightFunction.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/CelShading/MaterialSurfaceShadingDiffuseCelShading.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/CelShading/MaterialSurfaceShadingSpecularCelShading.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/Hair/MaterialSurfaceShadingDiffuseHair.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/Hair/MaterialSurfaceShadingSpecularHair.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialAttributes.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialTransparencyAdditiveFeature.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialTransparencyBlendFeature.cs
- sources/engine/Stride.Rendering/Rendering/Materials/Shaders/MaterialKeys.cs
- sources/engine/Stride.Rendering/Rendering/Materials/Shaders/MaterialPixelStream.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/Shaders/MaterialSurfaceShadingDiffuseLambert.sdsl
- sources/engine/Stride.Rendering/Rendering/Materials/SubsurfaceScattering/MaterialSurfaceSubsurfaceScatteringShading.sdsl
- sources/engine/Stride.Rendering/Rendering/MeshPipelineProcessor.cs
- sources/engine/Stride.Rendering/Rendering/MeshRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/Nodes/RenderNode.cs
- sources/engine/Stride.Rendering/Rendering/ProceduralModels/CapsuleProceduralModel.cs
- sources/engine/Stride.Rendering/Rendering/ProceduralModels/CubeProceduralModel.cs
- sources/engine/Stride.Rendering/Rendering/ProceduralModels/CylinderProceduralModel.cs
- sources/engine/Stride.Rendering/Rendering/ProceduralModels/PrimitiveProceduralModelBase.cs
- sources/engine/Stride.Rendering/Rendering/Properties.cs
- sources/engine/Stride.Rendering/Rendering/RenderEffect.cs
- sources/engine/Stride.Rendering/Rendering/RenderInstancing.cs
- sources/engine/Stride.Rendering/Rendering/RenderModel.cs
- sources/engine/Stride.Rendering/Rendering/RenderStage.cs
- sources/engine/Stride.Rendering/Rendering/RenderSystem.cs
- sources/engine/Stride.Rendering/Rendering/RenderView.cs
- sources/engine/Stride.Rendering/Rendering/RenderViewStage.cs
- sources/engine/Stride.Rendering/Rendering/RootEffectRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/RootRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/Shadows/ShadowMapAtlasTexture.cs
- sources/engine/Stride.Rendering/Rendering/Shadows/ShadowMapCaster.sdfx
- sources/engine/Stride.Rendering/Rendering/Shadows/ShadowMapCasterAlphaDiscard.sdsl
- sources/engine/Stride.Rendering/Rendering/Shadows/ShadowMapCasterAlphaDithered.sdsl
- sources/engine/Stride.Rendering/Rendering/Shadows/ShadowMapCasterCubeMap.sdfx
- sources/engine/Stride.Rendering/Rendering/Skinning/NormalVSSkinningNormalMappingTessellation.sdsl
- sources/engine/Stride.Rendering/Rendering/Skinning/TransformationSkinningInstanced.sdsl
- sources/engine/Stride.Rendering/Rendering/SkinningRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/StrideEffectBase.sdfx
- sources/engine/Stride.Rendering/Rendering/StrideEffectBaseKeys.cs
- sources/engine/Stride.Rendering/Rendering/Transformation/TransformationInstancing.sdsl
- sources/engine/Stride.Rendering/Rendering/Transformation/TransformationWAndVPInstanced.sdsl
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/LauncherGame.Application.Android.cs
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/LauncherSimple.Application.Android.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Platform.targets

</details>



The Stride rendering pipeline is a high-performance, data-oriented architecture designed to handle complex scene graphs, multi-threaded data extraction, and advanced material effects. It centers around the `RenderSystem`, which orchestrates the lifecycle of rendering from entity data extraction to final GPU command submission.

## 1. RenderSystem and Lifecycle

The `RenderSystem` [sources/engine/Stride.Rendering/Rendering/RenderSystem.cs:20-21]() is the primary facility for performing rendering. It manages `RenderFeatures`, `RenderStages`, and `RenderViews`. The pipeline follows a distinct multi-phase lifecycle to maximize CPU-GPU throughput.

### Execution Phases

| Phase | Description | Key Methods |
| :--- | :--- | :--- |
| **Collect** | Populates visibility groups and enumerates views. | `RenderSystem.Collect` [sources/engine/Stride.Rendering/Rendering/RenderSystem.cs:99-105]() |
| **Extract** | Copies data from entities/components to render-specific structures. Designed to be fast to avoid blocking the simulation loop. | `RenderSystem.Extract` [sources/engine/Stride.Rendering/Rendering/RenderSystem.cs:110-111]() |
| **Prepare** | Performs heavy computations (matrices, constant buffers) and prepares GPU resources. | `RootRenderFeature.Prepare` [sources/engine/Stride.Rendering/Rendering/RootEffectRenderFeature.cs:25]() |
| **Draw** | Records commands into `CommandList` objects for GPU execution. | `RenderSystem.Draw` [sources/engine/Stride.Rendering/Rendering/RenderSystem.cs:43]() |

### Core Pipeline Flow
This diagram illustrates the flow from the high-level `RenderSystem` through the specialized features that process mesh data.

```mermaid
graph TD
    subgraph "Render Loop"
        RS["RenderSystem"] -- "1. Collect()" --> RF["RenderFeature.Collect()"]
        RS -- "2. Extract()" --> MM["ModelRenderProcessor.Draw()"]
        MM -- "Registers" --> RO["RenderObject / RenderMesh"]
        RS -- "3. Prepare()" --> RRF["RootEffectRenderFeature.Prepare()"]
        RS -- "4. Draw()" --> FR["ForwardRenderer.DrawCore()"]
    end

    subgraph "Entity Space"
        EC["Entity"] --> MC["ModelComponent"]
        MC --> M["Model / Meshes"]
    end

    MC -.-> MM
    RO -.-> RRF
```
**Sources:** [sources/engine/Stride.Rendering/Rendering/RenderSystem.cs:99-150](), [sources/engine/Stride.Engine/Rendering/ModelRenderProcessor.cs:70-83](), [sources/engine/Stride.Rendering/Rendering/Compositing/ForwardRenderer.cs:29]()

---

## 2. Render Features and Materials

Stride uses a modular "Feature" system to handle different types of rendering logic (e.g., meshes, sprites, lights).

### RootRenderFeature and SubRenderFeature
- **RootRenderFeature**: Manages a specific category of renderable objects. `MeshRenderFeature` is the primary implementation for 3D geometry [sources/engine/Stride.Rendering/Rendering/MeshRenderFeature.cs:22]().
- **SubRenderFeature**: Plugs into a Root feature to add specific functionality. For example, `MaterialRenderFeature` [sources/engine/Stride.Rendering/Rendering/Materials/MaterialRenderFeature.cs:21-22]() handles shader permutations and material data uploading.

### Material Processing
The `MaterialRenderFeature` manages `MaterialPass` instances. It performs shader mixing and permutation based on material attributes (diffuse, normal maps, etc.).

- **Shader Permutations**: Uses `PrepareEffectPermutations` [sources/engine/Stride.Rendering/Rendering/Materials/MaterialRenderFeature.cs:138-140]() to validate and select the correct shader mixins.
- **Data Upload**: Manages `LayoutVariant` [sources/engine/Stride.Rendering/Rendering/Materials/MaterialRenderFeature.cs:35-46]() structures to map C# material parameters to GPU constant buffers.

**Sources:** [sources/engine/Stride.Rendering/Rendering/Materials/MaterialRenderFeature.cs:16-124](), [sources/engine/Stride.Rendering/Rendering/RootEffectRenderFeature.cs:25-26](), [sources/engine/Stride.Rendering/Rendering/MeshRenderFeature.cs:22-23]()

---

## 3. Forward Rendering Pipeline

The `ForwardRenderer` [sources/engine/Stride.Rendering/Rendering/Compositing/ForwardRenderer.cs:26-27]() is the default scene renderer. It organizes rendering into logical stages.

### Render Stages
Render stages define how and when groups of objects are drawn:
1.  **OpaqueRenderStage**: For solid geometry.
2.  **TransparentRenderStage**: For alpha-blended objects.
3.  **ShadowMapRenderStages**: For rendering depth information from light perspectives [sources/engine/Stride.Rendering/Rendering/Compositing/ForwardRenderer.cs:74]().
4.  **GBufferRenderStage**: Optional stage for depth/normals used by post-effects [sources/engine/Stride.Rendering/Rendering/Compositing/ForwardRenderer.cs:79]().

### Pipeline Integration Diagram
This diagram shows how `ForwardRenderer` interacts with the `RenderSystem` and `GraphicsDevice`.

```mermaid
sequenceDiagram
    participant FR as ForwardRenderer
    participant RS as RenderSystem
    participant CL as CommandList
    participant PE as PostProcessingEffects

    FR->>RS: Collect(Context)
    FR->>RS: Extract(Context)
    FR->>RS: Prepare(RenderDrawContext)
    Note over FR, RS: Prepare includes ShadowMap and Light updates
    FR->>CL: SetRenderTargets
    FR->>RS: Draw(OpaqueRenderStage)
    FR->>RS: Draw(TransparentRenderStage)
    FR->>PE: Draw(Context, Source, Destination)
```
**Sources:** [sources/engine/Stride.Engine/Rendering/Compositing/ForwardRenderer.cs:53-128](), [sources/engine/Stride.Rendering/Rendering/RenderSystem.cs:110-150]()

---

## 4. Instancing System

Stride supports hardware instancing to render multiple instances of the same mesh with a single draw call.

### Key Components
- **InstancingComponent**: Attached to an entity to define it as an instancing master [sources/engine/Stride.Engine/Engine/InstancingComponent.cs]().
- **InstancingProcessor**: Updates world matrices and bounding boxes for all instances [sources/engine/Stride.Engine/Engine/Processors/InstancingProcessor.cs:13-14]().
- **InstancingRenderFeature**: A `SubRenderFeature` that injects instancing data into the shader pipeline [sources/engine/Stride.Rendering/Rendering/InstancingRenderFeature.cs:30-31]().

### Implementation Detail
The `InstancingRenderFeature.PrepareEffectPermutations` [sources/engine/Stride.Rendering/Rendering/InstancingRenderFeature.cs:108-110]() method sets the `StrideEffectBaseKeys.HasInstancing` shader parameter, which triggers the use of instancing-specific SDSL mixins like `TransformationInstancing` [sources/engine/Stride.Rendering/Rendering/Transformation/TransformationInstancing.sdsl]().

**Sources:** [sources/engine/Stride.Engine/Processors/InstancingProcessor.cs:35-43](), [sources/engine/Stride.Rendering/Rendering/InstancingRenderFeature.cs:132-136]()

---

## 5. Post-Processing Effects

Post-processing is handled by the `PostProcessingEffects` class [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:20](), which manages a chain of `ImageEffect` objects.

### Common Effects
- **Ambient Occlusion**: `AmbientOcclusion` [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:103]().
- **Bloom**: `Bloom` [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:140]().
- **Anti-Aliasing**: Supports `FXAAEffect` and other screen-space techniques [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:60]().
- **Color Grading**: Managed via `ColorTransformGroup` [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:167]().

**Sources:** [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:42-64](), [sources/engine/Stride.Rendering/Rendering/Images/PostProcessingEffects.cs:181-195]()

---

## 6. Virtual Reality (VR) Support

The pipeline integrates VR through the `VRDeviceSystem` and `VRRendererSettings` [sources/engine/Stride.Rendering/Compositing/VRRendererSettings.cs]().

- **OpenXR Integration**: `OpenXRHmd` [sources/engine/Stride.VirtualReality/OpenXR/OpenXRHmd.cs:23]() implements the `VRDevice` interface for OpenXR-compatible hardware.
- **Stereoscopic Rendering**: The `ForwardRenderer` detects VR devices and adjusts `ViewCount` [sources/engine/Stride.Engine/Rendering/Compositing/ForwardRenderer.cs:49]() to render separate passes for the left and right eyes.

**Sources:** [sources/engine/Stride.VirtualReality/OpenXR/OpenXRHmd.cs:160-196](), [sources/engine/Stride.Engine/Rendering/Compositing/ForwardRenderer.cs:37-38]()

---

# Page: Entity Component System

# Entity Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.Core.Assets.Quantum/Templates/QuantumGraphTemplateGenerator.cs
- sources/assets/Stride.Core.Assets.Quantum/Templates/QuantumTemplateRegistration.cs
- sources/assets/Stride.Core.Assets/Bundle.cs
- sources/assets/Stride.Core.Assets/OverrideUpgraderHint.cs
- sources/assets/Stride.Core.Assets/PackageSaveParameters.cs
- sources/assets/Stride.Core.Assets/Templates/SessionTemplateGenerator.cs
- sources/core/Stride.Core.Design/Properties/AssemblyInfo.cs
- sources/core/Stride.Core.Design/Settings/AppSettingsProvider.cs
- sources/core/Stride.Core.Design/Yaml/YamlSerializer.cs
- sources/core/Stride.Core.Serialization/Serialization/Contents/ReferenceSerializer.cs
- sources/core/Stride.Core.Serialization/Streaming/ContentChunk.cs
- sources/core/Stride.Core.Tests/TestLogger.cs
- sources/core/Stride.Core/Diagnostics/GlobalLogger.cs
- sources/core/Stride.Core/Diagnostics/Logger.cs
- sources/core/Stride.Core/Diagnostics/LoggerConfig.cs
- sources/core/Stride.Core/IService.cs
- sources/core/Stride.Core/IServiceRegistry.cs
- sources/core/Stride.Core/Serialization/Serializers/PropertyKeySerializer.cs
- sources/core/Stride.Core/ServiceRegistry.cs
- sources/core/Stride.Core/Settings/AppSettings.cs
- sources/core/Stride.Core/Settings/AppSettingsManager.cs
- sources/core/Stride.Core/Settings/IAppSettingsProvider.cs
- sources/core/Stride.Core/Utilities.cs
- sources/engine/Stride.Assets.Tests/TestModelComponentMorphs.cs
- sources/engine/Stride.Assets/Templates/AddPluginGenerator.cs
- sources/engine/Stride.Engine.NoAssets.Tests/StaleTypesTests.cs
- sources/engine/Stride.Engine.Tests/TestCameraProcessor.cs
- sources/engine/Stride.Engine.Tests/TestEntityManager.cs
- sources/engine/Stride.Engine/Animations/AnimationBlender.cs
- sources/engine/Stride.Engine/Animations/AnimationClip.cs
- sources/engine/Stride.Engine/Animations/AnimationCurve.cs
- sources/engine/Stride.Engine/Animations/AnimationCurveEvaluatorDirectGroup.cs
- sources/engine/Stride.Engine/Animations/AnimationCurveEvaluatorOptimizedGroup.cs
- sources/engine/Stride.Engine/Animations/AnimationData.cs
- sources/engine/Stride.Engine/Animations/AnimationUpdater.cs
- sources/engine/Stride.Engine/Engine/Design/EffectCompilationMode.cs
- sources/engine/Stride.Engine/Engine/Design/ModelMorphWeightResolver.cs
- sources/engine/Stride.Engine/Engine/Design/ParameterCollectionResolver.cs
- sources/engine/Stride.Engine/Engine/Entity.cs
- sources/engine/Stride.Engine/Engine/EntityManager.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IComponent.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IDrawProcessor.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IProcessorBase.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IUpdateProcessor.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs
- sources/engine/Stride.Engine/Engine/Game.cs
- sources/engine/Stride.Engine/Engine/ModelComponent.Morphs.cs
- sources/engine/Stride.Engine/Engine/ModelMorphLayout.cs
- sources/engine/Stride.Engine/Engine/ModelMorphSettings.cs
- sources/engine/Stride.Engine/Engine/Processors/CameraProcessor.cs
- sources/engine/Stride.Engine/Engine/SceneSystem.cs
- sources/engine/Stride.Engine/Properties/AssemblyInfo.cs
- sources/engine/Stride.Engine/Rendering/Compositing/GraphicsCompositor.cs
- sources/engine/Stride.Engine/Rendering/Compositing/SceneCameraRenderer.cs
- sources/engine/Stride.Engine/Updater/UpdateEngine.cs
- sources/engine/Stride.Engine/Updater/UpdateEngineHelper.cs
- sources/engine/Stride.Graphics/SurfaceRotation.cs
- sources/engine/Stride.Rendering/Extensions/SplitExtensions.cs
- sources/engine/Stride.Rendering/Properties/AssemblyInfo.cs
- sources/engine/Stride.Rendering/Rendering/Mesh.cs
- sources/engine/Stride.Rendering/Rendering/MeshMorphData.cs
- sources/engine/Stride.Rendering/Rendering/MeshMorphEntry.cs
- sources/engine/Stride.Rendering/Rendering/Morph/MeshMorphBuffers.cs
- sources/engine/Stride.Rendering/Rendering/RenderMesh.cs
- tests/enduser/Stride.Packaging.Tests/PluginTemplateTests.cs

</details>



The Entity Component System (ECS) is the architectural backbone of the Stride engine. It decouples data (`EntityComponent`) from logic (`EntityProcessor`) and organizes them within a hierarchical structure (`Entity` and `Scene`). This page details the implementation of entities, components, processors, the `SceneSystem`, transform hierarchies, the animation pipeline, the `UpdateEngine`, and the game loop lifecycle.

---

## 1. Core ECS Abstractions

The ECS architecture rests upon three primary abstractions: `Entity`, `EntityComponent`, and `EntityProcessor`, coordinated by `EntityManager` and `ProcessorManager`.

### Entity and Components
An `Entity` acts as a lightweight container for components [sources/engine/Stride.Engine/Engine/Entity.cs:19-22](). Every entity holds a unique identifier (`Id`), a reference to its container `Scene`, and a default `TransformComponent` (`TransformValue`) [sources/engine/Stride.Engine/Engine/Entity.cs:31-80](). Components are stored in an `EntityComponentCollection` (`Components`) [sources/engine/Stride.Engine/Engine/Entity.cs:141-145]().

### Entity Processors and Flexible Processing
`EntityProcessor` instances encapsulate the behavior and update logic for specific sets of components. Processors collect relevant components across all active scenes and perform batch updates during the engine tick phase via `EntityManager.Update` [sources/engine/Stride.Engine/Engine/EntityManager.cs:117-131](). In addition, Stride provides a flexible processing model through `ProcessorManager` which inspects component interfaces like `IComponent<TProcessor>` to automatically instantiate and dispatch custom processors [sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs:17-37]().

### Diagram: ECS Architecture Mapping
This diagram bridges conceptual ECS terminology to concrete code symbols in the `Stride.Engine` namespace.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept_Entity["Game Object Container"]
        Concept_Data["Component Data Storage"]
        Concept_System["Behavior Processor"]
        Concept_World["Scene Container"]
    end

    subgraph "Code Entity Space"
        EntityClass["Stride.Engine.Entity"]
        ComponentClass["Stride.Engine.EntityComponent"]
        ProcessorClass["Stride.Engine.EntityProcessor"]
        SceneClass["Stride.Engine.Scene"]
        EntityManager["Stride.Engine.EntityManager"]
        ProcessorManager["Stride.Engine.FlexibleProcessing.ProcessorManager"]
    end

    Concept_Entity --> EntityClass
    Concept_Data --> ComponentClass
    Concept_System --> ProcessorClass
    Concept_World --> SceneClass
    
    EntityClass -- "stores collection" --> ComponentClass
    EntityManager -- "dispatches updates" --> ProcessorClass
    EntityManager -- "delegates flexible processing" --> ProcessorManager
    SceneClass -- "contains roots" --> EntityClass
    EntityManager -- "manages entities" --> EntityClass
```
Sources: [sources/engine/Stride.Engine/Engine/Entity.cs:31-80](), [sources/engine/Stride.Engine/Engine/Entity.cs:141-145](), [sources/engine/Stride.Engine/Engine/EntityManager.cs:117-131](), [sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs:17-37]()

---

## 2. Scene System and Transform Hierarchy

Scene management and spatial transformations establish the spatial relationship between entities.

### Scene Management
`SceneSystem` is a core `GameSystemBase` implementation that initializes, updates, and renders the scene tree [sources/engine/Stride.Engine/Engine/SceneSystem.cs:20-48](). It manages the `SceneInstance`, which controls active entity managers and render visibility groups during `SceneSystem.Update()` [sources/engine/Stride.Engine/Engine/SceneSystem.cs:157-162]().

### Transform Hierarchy
The `TransformComponent` (`Transform`) manages local and world matrices [sources/engine/Stride.Engine/Engine/Entity.cs:138](). By assigning a `Parent` `TransformComponent`, a hierarchical tree is formed:
*   **Local Space**: Position (`Position`), rotation (`Rotation`), and scale (`Scale`) relative to the parent transform [sources/engine/Stride.Engine/Engine/Entity.cs:64]().
*   **World Space**: Absolute transformation matrix calculated recursively or via batched matrix propagation processors.

Sources: [sources/engine/Stride.Engine/Engine/Entity.cs:64](), [sources/engine/Stride.Engine/Engine/Entity.cs:138](), [sources/engine/Stride.Engine/Engine/SceneSystem.cs:20-48](), [sources/engine/Stride.Engine/Engine/SceneSystem.cs:157-162]()

---

## 3. Game Loop Lifecycle and UpdateEngine

The game loop coordinates updates across the engine subsystems, driving entity processors, component lifecycles, and property bindings.

### Execution Flow
1.  **Platform Tick**: The platform windowing system drives the main loop and calls `Game.Tick()`.
2.  **Scene Update**: `SceneSystem.Update(gameTime)` invokes `SceneInstance.Update(gameTime)`, which iterates through registered entity processors and updates entity managers [sources/engine/Stride.Engine/Engine/SceneSystem.cs:157-162](), [sources/engine/Stride.Engine/Engine/EntityManager.cs:117-131]().
3.  **Property Binding and Animation Updates**: Property changes and skeletal animations are evaluated and applied efficiently via the `UpdateEngine` runtime [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:19-36]().

### UpdateEngine Implementation
`UpdateEngine` provides reflection-less, high-performance property path compilation and value application [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:17-20](). Members are registered via `UpdateEngine.RegisterMember()` [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:33-36](), and animation/update paths are compiled into `CompiledUpdate` structures using `UpdateEngine.Compile()` [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:134-145]().

### Diagram: Game Loop and Property Update Execution
This diagram associates natural language execution phases with internal Stride class methods.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Tick["Game Tick"]
        NL_Update["Scene Update Phase"]
        NL_Bind["Property Path Binding"]
    end

    subgraph "Code Entity Space"
        GameTick["Stride.Games.GameBase.Tick"]
        SceneSysUp["Stride.Engine.SceneSystem.Update"]
        SceneInstUp["Stride.Engine.SceneInstance.Update"]
        EntityManagerUp["Stride.Engine.EntityManager.Update"]
        UpdateEngComp["Stride.Updater.UpdateEngine.Compile"]
        UpdateEngRun["Stride.Updater.UpdateEngine.Run"]
    end

    NL_Tick --> GameTick
    GameTick --> SceneSysUp
    SceneSysUp --> SceneInstUp
    SceneInstUp --> EntityManagerUp
    EntityManagerUp --> UpdateEngComp
    UpdateEngComp --> UpdateEngRun
```
Sources: [sources/engine/Stride.Engine/Engine/SceneSystem.cs:157-162](), [sources/engine/Stride.Engine/Engine/EntityManager.cs:117-131](), [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:17-36](), [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:134-145]()

---

## 4. Animation Subsystem and Morph Target Integration

Animations and runtime deformations integrate directly with the ECS via property paths, model components, and morph targets.

*   `ModelComponent`: Manages rendering state for meshes, including skeletal hierarchies and blend shapes (morph targets) [sources/engine/Stride.Engine/Engine/ModelComponent.Morphs.cs:12-54]().
*   `ModelMorphSettings`: Holds authored morph weights by name (`ModelMorphSettings.Weights`), allowing curves to drive target weights via property paths such as `[ModelComponent.Key].MorphWeights[TargetName]` [sources/engine/Stride.Engine/Engine/ModelComponent.Morphs.cs:22-42]().
*   `UpdateEngine`: Evaluates and applies animation channels directly to component slot weights or properties without recurring reflection overhead [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:17-36]().

Sources: [sources/engine/Stride.Engine/Engine/ModelComponent.Morphs.cs:12-54](), [sources/engine/Stride.Engine/Updater/UpdateEngine.cs:17-36]()

---

# Page: Shader System (SDSL)

# Shader System (SDSL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/engine/Stride.Graphics/Shaders.Bytecodes/SpriteBatch.bytecode.Direct3D11.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/SpriteBatch.bytecode.Vulkan.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/SpriteBatch.bytecodeSRgb.Direct3D11.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/SpriteBatch.bytecodeSRgb.Vulkan.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/SpriteEffect.bytecode.Direct3D11.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/SpriteEffect.bytecode.Vulkan.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/UIEffect.bytecode.Direct3D11.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/UIEffect.bytecode.Vulkan.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/UIEffect.bytecodeSRgb.Direct3D11.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders.Bytecodes/UIEffect.bytecodeSRgb.Vulkan.Level_9_1.cs
- sources/engine/Stride.Graphics/Shaders093.Bytecodes/SignedDistanceFieldFontShader.signedDistanceFieldFontBytecode.Direct3D11.Level_9_3.cs
- sources/engine/Stride.Graphics/Shaders093.Bytecodes/SignedDistanceFieldFontShader.signedDistanceFieldFontBytecode.Vulkan.Level_9_3.cs
- sources/engine/Stride.Graphics/Shaders093.Bytecodes/SpriteSignedDistanceFieldFontShader.spriteSignedDistanceFieldFontBytecode.Direct3D11.Level_9_3.cs
- sources/engine/Stride.Graphics/Shaders093.Bytecodes/SpriteSignedDistanceFieldFontShader.spriteSignedDistanceFieldFontBytecode.Vulkan.Level_9_3.cs
- sources/shaders/Stride.Shaders.Compilers/Stride.Shaders.Compilers.csproj
- sources/shaders/Stride.Shaders.Experiments/Stride.Shaders.Experiments.csproj
- sources/shaders/Stride.Shaders.Generators/Stride.Shaders.Generators.csproj
- sources/shaders/Stride.Shaders.Parsers/Stride.Shaders.Parsers.csproj
- sources/shaders/Stride.Shaders.Tests/FrameRenderer.D3D11.cs
- sources/shaders/Stride.Shaders.Tests/FrameRenderer.Vulkan.cs
- sources/shaders/Stride.Shaders.Tests/FrameRenderer.cs
- sources/shaders/Stride.Shaders.Tests/Module.cs
- sources/shaders/Stride.Shaders.Tests/RenderingTests.cs
- sources/shaders/Stride.Shaders.Tests/SpirvProbe.cs
- sources/shaders/Stride.Shaders.Tests/Stride.Shaders.Tests.csproj
- sources/shaders/Stride.Shaders/ShaderClassCode.cs
- sources/shaders/Stride.Shaders/ShaderClassSource.cs
- sources/shaders/Stride.Shaders/ShaderClassString.cs
- sources/shaders/Stride.Shaders/ShaderMacro.cs
- sources/shaders/Stride.Shaders/ShaderStreamOutputDeclarationEntry.cs
- sources/shaders/Stride.Shaders/Stride.Shaders.csproj
- sources/shaders/assets/SDSL/Common/QuadVS.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSInterlockedByteAddressSigned.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSInterlockedCompareExchangeLoop.sdsl
- sources/shaders/assets/SDSL/RenderTests/MatrixLayoutColumnMajorStructMember.sdsl
- sources/shaders/assets/SDSL/RenderTests/MatrixLayoutRowMajorLocalStruct.sdsl
- sources/shaders/assets/SDSL/RenderTests/MatrixLayoutRowMajorStructMember.sdsl
- sources/shaders/assets/SDSL/StreamOutTests/GeometryWithoutInputs.sdsl

</details>



The Stride Shader System provides a modular, object-oriented shader development model built around the **Stride Shader Language (SDSL)** [sources/shaders/Stride.Shaders/ShaderClassSource.cs:17-20](). SDSL extends HLSL with inheritance, mixins, and compositions. The compilation pipeline processes these high-level shaders into **SPIR-V** as an intermediate representation before translating them into platform-specific graphics backends such as Direct3D (DXIL/HLSL) and Vulkan [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:41-51]().

## System Architecture

The shader system bridges the gap between high-level SDSL source code and hardware-ready bytecode through parsing, abstract syntax tree (AST) generation, SPIR-V building, shader mixing, and final translation.

**Shader Compilation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SDSL["ShaderClassSource (.sdsl)"]
        SDFX["Effect Definition (.sdfx)"]
    end

    subgraph "Code Entity Space"
        Mixer["ShaderMixer"]
        Compiler["EffectCompiler"]
        Translator["SpirvTranslator"]
    end

    subgraph "Intermediate Representation"
        AST["Abstract Syntax Tree"]
        SPV["SpirvBytecode (.spv)"]
    end

    SDSL --> Mixer
    SDFX --> Compiler
    Mixer -->|MergeSDSL| SPV
    SPV -->|LegalizeForHlsl| Translator
    Translator --> Target["DXIL / HLSL / SPIR-V"]
```
Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:45-88](), [sources/shaders/Stride.Shaders/ShaderClassSource.cs:17-20]()

## SDSL Language Features

SDSL introduces object-oriented principles to shader programming to maximize code reuse:
*   **Mixins:** Shader classes can inherit from multiple base classes, allowing features to be combined modularly [sources/shaders/Stride.Shaders/ShaderClassSource.cs:17-20]().
*   **Compositions:** Instances of other shaders can be embedded as properties within a shader class, supporting dynamic material layering.
*   **Generics:** Supports template-like parameters for static specialization of shader routines [sources/shaders/Stride.Shaders/ShaderClassSource.cs:43-47]().

Sources: [sources/shaders/Stride.Shaders/ShaderClassSource.cs:17-47]()

## Core Subsystems

The shader subsystem is structured into modular components handling parsing, building, mixing, and translation:

### 1. SDSN Parsing and AST
The parser translates raw SDSL source files into an Abstract Syntax Tree (AST), performing type analysis, intrinsic implementations, constant evaluation, and setting up internal structures for the SPIR-V builder.

For details, see [SDSL Parsing and AST](#2.4.1).

Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:76-88]()

### 2. SPIR-V Building
Once parsed, the compiler generates SPIR-V bytecode. This intermediate format enables uniform validation via `Spv.ValidateFile` and serves as the single source of truth for cross-compilation [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:93-96]().

Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:90-96]()

### 3. Shader Mixing and Effect Compilation
The `ShaderMixer` resolves inheritance graphs, flattens interface and stream processing, and merges constant buffers (`cbuffers`) across multiple classes [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:45-88]().

For details, see [Shader Mixing and Effect Compilation](#2.4.2).

Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:45-88]()

### 4. Translation and Backend
For non-Vulkan targets (such as Direct3D 11), SPIR-V is legalized and translated into HLSL using `SpirvTranslator` or native tools like `spirv_to_dxil.dll` [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:100-106](), [sources/shaders/Stride.Shaders.Compilers/Stride.Shaders.Compilers.csproj:43-47]().

Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:100-106](), [sources/shaders/Stride.Shaders.Compilers/Stride.Shaders.Compilers.csproj:43-47]()

## Code Entity Mapping

The following diagram associates runtime and compile-time C# entities with their respective processing stages.

**Code Entity Mappings**
```mermaid
graph LR
    subgraph "Input Classes"
        SCS["ShaderClassSource"]
        SMS["ShaderMixinManager"]
    end

    subgraph "Compilers and Mixers"
        SM["ShaderMixer"]
        ST["SpirvTranslator"]
    end

    subgraph "Runtime Utilities"
        FR["FrameRenderer"]
        VR["VulkanFrameRenderer"]
        DR["D3D11FrameRenderer"]
    end

    SCS --> SM
    SMS --> SM
    SM --> ST
    ST --> DR
    SM --> VR
    FR --> DR
    FR --> VR
```
Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:60-115](), [sources/shaders/Stride.Shaders.Tests/FrameRenderer.cs:5-26]()

| Component | Role | File Path |
| :--- | :--- | :--- |
| `ShaderMixer` | Resolves mixins and merges SDSL into SPIR-V bytecode | [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:62-88]() |
| `SpirvTranslator` | Translates SPIR-V intermediate representation to HLSL/DXIL | [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:104-106]() |
| `FrameRenderer` | Base test harness for executing compute and render pipelines | [sources/shaders/Stride.Shaders.Tests/FrameRenderer.cs:6-26]() |
| `VulkanFrameRenderer` | Headless Vulkan test runner consuming mixer SPIR-V directly | [sources/shaders/Stride.Shaders.Tests/FrameRenderer.Vulkan.cs:20-22]() |
| `D3D11FrameRenderer` | D3D11 test runner using translated HLSL shaders via D3DCompiler | [sources/shaders/Stride.Shaders.Tests/FrameRenderer.D3D11.cs:21-43]() |

Sources: [sources/shaders/Stride.Shaders.Tests/RenderingTests.cs:62-106](), [sources/shaders/Stride.Shaders.Tests/FrameRenderer.cs:6-26](), [sources/shaders/Stride.Shaders.Tests/FrameRenderer.Vulkan.cs:20-22](), [sources/shaders/Stride.Shaders.Tests/FrameRenderer.D3D11.cs:21-43]()

---

# Page: SDSL Parsing and AST

# SDSL Parsing and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/shaders/Stride.Shaders.Compilers/FileShaderCache.cs
- sources/shaders/Stride.Shaders.Compilers/FileShaderLoader.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/SDSLC.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.IntegerMatrices.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.SampleOffsets.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.ShaderInfo.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.ShaderSourceEvaluator.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Switch.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs
- sources/shaders/Stride.Shaders.Effects/ShaderCompilerVersion.cs
- sources/shaders/Stride.Shaders.Generators.Internal/IntrinsicGenerator.cs
- sources/shaders/Stride.Shaders.Generators.Internal/Intrinsics/Parser.cs
- sources/shaders/Stride.Shaders.Generators.Internal/Stride.Shaders.Generators.Internal.csproj
- sources/shaders/Stride.Shaders.Parsers/Core/ConstantEvaluator.cs
- sources/shaders/Stride.Shaders.Parsers/Core/ConstantExpression.cs
- sources/shaders/Stride.Shaders.Parsers/Core/SymbolTypes.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/Analysis/SymbolTable.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDFX/Parsers/EffectStatementParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDFX/ShaderWriter.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/AppendStructuredBufferMethodsImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/BufferMethodsImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicCall.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicTemplateExpander.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/LocalStructs.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderMember.IntegerMatrices.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Statements.Control.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Statements.Flow.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Statements.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/TextureMethodsImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/Common/CommonParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ExpressionParsers/BinaryParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ExpressionParsers/UnaryParsers.Postfix.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ExpressionParsers/UnaryParsers.Prefix.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/LiteralParsers/LiteralParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/LiteralParsers/NumberParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderBufferParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderClassParser.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderDataParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderFileParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderMethodParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/StatementParsers/StatementParsers.Control.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/StatementParsers/StatementParsers.Flow.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/StatementParsers/StatementParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSLERR.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Class.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Expressions.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Flow.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.ExtractBuffers.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/ExpressionExtensions.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/ReadWriteAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/SemanticAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/BuiltinProcessor.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/StageStreamLayout.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/StreamVariableInfo.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/Dis.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/Program.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/SPVGenerator.Helpers.Preprocessing.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/SPVGenerator.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/SpvIO.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/Stride.Shaders.Spirv.Generators.csproj
- sources/shaders/Stride.Shaders.Spirv/Extensions/spirv.sdsl.grammar-ext.json
- sources/shaders/Stride.Shaders.Spirv/Generated/InstructionInfo.gen.cs
- sources/shaders/Stride.Shaders.Spirv/Generated/Instructions.gen.cs
- sources/shaders/Stride.Shaders.Spirv/Generated/SpecificationOp.gen.cs
- sources/shaders/Stride.Shaders.Tests/CodedErrorTests.cs
- sources/shaders/Stride.Shaders.Tests/CompileMessageTests.cs
- sources/shaders/Stride.Shaders.Tests/ComposeAsValueTests.cs
- sources/shaders/Stride.Shaders.Tests/ComposeInBufferTests.cs
- sources/shaders/Stride.Shaders.Tests/ConstantEvaluatorTests.cs
- sources/shaders/Stride.Shaders.Tests/IgnoredHlslAnnotationTests.cs
- sources/shaders/Stride.Shaders.Tests/IntegerLiteralSuffixTests.cs
- sources/shaders/Stride.Shaders.Tests/IntegerMatrixTests.cs
- sources/shaders/Stride.Shaders.Tests/KeywordPrefixNameTests.cs
- sources/shaders/Stride.Shaders.Tests/NumberLiteralParsingTests.cs
- sources/shaders/Stride.Shaders.Tests/OneComponentTypeTests.cs
- sources/shaders/Stride.Shaders.Tests/ParseErrorMessageTests.cs
- sources/shaders/Stride.Shaders.Tests/ParsingTests.cs
- sources/shaders/Stride.Shaders.Tests/SampleOffsetTests.cs
- sources/shaders/Stride.Shaders.Tests/SemanticErrorFileTests.cs
- sources/shaders/Stride.Shaders.Tests/ShaderDiskCacheTests.cs
- sources/shaders/Stride.Shaders.Tests/ShaderLoader.cs
- sources/shaders/Stride.Shaders.Tests/StrideShaderTests.cs
- sources/shaders/Stride.Shaders.Tests/Texture1DTests.cs
- sources/shaders/assets/SDSL/CompilerTests/ConstInherited.sdsl
- sources/shaders/assets/SDSL/CompilerTests/EffectDoWhile.sdfx
- sources/shaders/assets/SDSL/CompilerTests/IgnoredRegisterMembers.sdsl
- sources/shaders/assets/SDSL/CompilerTests/LoopControlRoot.sdsl
- sources/shaders/assets/SDSL/CompilerTests/OneRowMatrix.sdsl
- sources/shaders/assets/SDSL/CompilerTests/PSCoverage.sdsl
- sources/shaders/assets/SDSL/CompilerTests/QualifiedNonStageBase.sdsl
- sources/shaders/assets/SDSL/CompilerTests/QualifiedNonStageRoot.sdsl
- sources/shaders/assets/SDSL/CompilerTests/StaticCallRoot.sdsl
- sources/shaders/assets/SDSL/CompilerTests/StaticCallUtils.sdsl
- sources/shaders/assets/SDSL/CompilerTests/SwitchContinueOutsideLoop.sdsl
- sources/shaders/assets/SDSL/CompilerTests/TextureConstantOffset.sdsl
- sources/shaders/assets/SDSL/CompilerTests/VectorExtension.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSBufferLoad.sdsl
- sources/shaders/assets/SDSL/ParserTests/AssignmentWithSpaces.sdsl
- sources/shaders/assets/SDSL/ParserTests/MatrixLiteralArgumentWithBinaryExpression.sdsl
- sources/shaders/assets/SDSL/ParserTests/ShaderWithAttributes.sdsl
- sources/shaders/assets/SDSL/ParserTests/ShaderWithAttributesNamespace.sdsl
- sources/shaders/assets/SDSL/ParserTests/TrailingDotFloatLiteral.sdsl
- sources/shaders/assets/SDSL/RenderTests/AnyAllScalar.sdsl
- sources/shaders/assets/SDSL/RenderTests/ConstVectorMath.sdsl
- sources/shaders/assets/SDSL/RenderTests/ContinueInSwitch.sdsl
- sources/shaders/assets/SDSL/RenderTests/DoWhile.sdsl
- sources/shaders/assets/SDSL/RenderTests/EmptyStatements.sdsl
- sources/shaders/assets/SDSL/RenderTests/IgnoredHlslAnnotations.sdsl
- sources/shaders/assets/SDSL/RenderTests/IntegerLiteralSuffixes.sdsl
- sources/shaders/assets/SDSL/RenderTests/Lit.sdsl
- sources/shaders/assets/SDSL/RenderTests/LocalStruct.sdsl
- sources/shaders/assets/SDSL/RenderTests/OneComponentTypes.sdsl
- sources/shaders/assets/SDSL/RenderTests/StaticFromMember.sdsl
- sources/shaders/assets/SDSL/RenderTests/SwitchEveryCaseReturns.sdsl
- sources/shaders/assets/SDSL/RenderTests/TextureOffsetAfterUnroll.sdsl
- sources/shaders/assets/SDSL/RenderTests/TextureSampleLevelOffset.sdsl
- sources/shaders/assets/SDSL/RenderTests/UnsignedInt.sdsl

</details>



The Stride Shader Language (SDSL) parsing pipeline transforms high-level shader code into a structured Abstract Syntax Tree (AST) and eventually into SPIR-V intermediate representation. This process involves complex symbol resolution, intrinsic expansion, constant evaluation, and a sophisticated SPIR-V builder that handles hardware-specific alignment and instruction emission.

## Pipeline Overview and Mixin Resolution

The transition from SDSL source code to executable SPIR-V is coordinated by `ShaderMixer` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:22-23] and `ShaderLoaderBase` [sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs:17-19], which handle file loading, macro expansion, inheritance evaluation, and compilation caching.

### Data Flow: Source to SPIR-V Binary

The following diagram bridges natural language concepts to the exact code entities responsible for compilation stages.

**Shader Compilation and Mixing Flow**
```mermaid
graph TD
    A["ShaderSource"] -->|Calls| B["ShaderMixer.MergeSDSL"]
    B -->|Uses| C["ShaderLoaderBase.LoadExternalBuffer"]
    C -->|Compiles via| D["ShaderClassParser"]
    D -->|Builds AST| E["SymbolTable"]
    E -->|Expands Overloads| F["IntrinsicTemplateExpander"]
    F -->|Emits via| G["SpirvBuilder"]
    G -->|Manages Types| H["SpirvContext"]
    H -->|Produces| I["SpirvBuffer"]
    I -->|Post-Processes| J["InterfaceProcessor"]
    J -->|Generates Bytecode| K["EffectReflection"]
```
Sources: [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:35-144](), [sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs:17-35]()

## Parsing, AST Nodes, and Expressions

SDSL code is parsed into an AST rooted around `ShaderClass` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs:62-70] and various `Expression` nodes [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:22-23].

### Expression Evaluation and Compilation
Expressions implement two-phase processing: `ProcessSymbol` for type inference and validation against the `SymbolTable`, and `CompileImpl` for emitting SPIR-V instructions via `CompilerUnit` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:25-58].
- **`AssignExpression`**: Handles simple and compound assignments (`+=`, `*=`, etc.), applying binary operations and type conversions before storing to l-values [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:99-144].
- **`ParenthesisExpression`**: Preserves grouping structure and forwards symbol processing, compilation, and l-value assignments [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:149-163].
- **Literals (`IntegerLiteral`, `FloatLiteral`, `StringLiteral`)**: Literal expressions compute their types dynamically via `SpirvContext.ComputeLiteralType` or expected type contexts [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs:24-170]. `IntegerLiteral.FromUnsuffixed` infers integer widths and signedness based on value ranges [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs:106-120].

### Shader Symbol and Type Registration
`ShaderClass.ProcessNameAndTypes` parses emitted SPIR-V instructions to reconstruct `SymbolType` instances (such as `ScalarType`, `VectorType`, `MatrixType`, and structured types) and maps them in `SpirvContext.ReverseTypes` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs:91-173].

Sources: [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:22-163](), [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs:24-170](), [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs:91-173]()

## Intrinsic Implementations and Expansion

SDSL provides built-in functions and samplers that map directly to SPIR-V instructions or GLSL extended instructions.

### Intrinsic Template Expander and Implementations
- **`IntrinsicImplementations`**: Implements specialized math, cast, and bit manipulation routines [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/IntrinsicImplementations.cs:9-12]. For instance, `CompileAsdouble` packs component pairs from `uint` or `uint2` vectors into a `uint2` composite and issues an `OpBitcast` to `double` or `double2` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/IntrinsicImplementations.cs:27-56].
- **`ShaderSamplerState`**: Compiles inline sampler state declarations, encoding fields (filtering, addressing modes, LOD bias, anisotropy, border colors) into `OpDecorate` instructions with `SamplerStateSDSL` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs:46-140].

### Intrinsic Mapping Architecture
```mermaid
graph TD
    A["MethodCall"] -->|Resolves Symbol| B["IntrinsicCallHelper"]
    B -->|Matches Overload| C["IntrinsicTemplateExpander"]
    C -->|Invokes Implementation| D["IntrinsicImplementations"]
    D -->|Emits Opcode| E["SpirvBuilder"]
    E -->|Writes Instruction| F["SpirvBuffer"]
```
Sources: [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/IntrinsicImplementations.cs:9-12](), [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs:46-140]()

## SPIR-V Builder and Constant Evaluation

The `SpirvBuilder` and `SpirvContext` manage instruction emission, type deduplication, and constant folding.

### Type and Shader Import Registration
`SpirvContext.GetOrRegister` and `SpirvContext.GetOrImportShader` manage type caching and deduplication [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs:35-88]. When importing shaders or generic mixins, `GetOrImportShader` builds string keys (e.g., `Shader<3,true>`) to prevent duplicate `OpImportShaderSDSL` declarations [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs:70-88].

### Constant Evaluation
`SpirvContext.TryGetConstantValue` evaluates constant expressions, composite constants, and specialization constant operations (`OpSpecConstantOp`) at compile time [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs:25-97]. It uses `ConstantEvaluator` to compute unary and binary folding operations when operands are known [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs:81-97].

Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs:35-88](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs:25-97]()

## Interface Processing and Cleanup

The `InterfaceProcessor` is responsible for final shader assembly, including entry point wrapping and dead code elimination.

### Entry Point Wrapping
SDSL uses a "Stream" concept that does not exist natively in SPIR-V. The `EntryPointWrapperGenerator` creates a `_Wrapper` function for entry points (e.g., `VSMain_Wrapper`).

1. **Variable Initialization**: It calls method initializers for SDSL variables [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:35-53]().
2. **Semantic Mapping**: It maps user semantics to SPIR-V Built-ins using `BuiltinProcessor` [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:61-80]().
3. **Input/Output Handling**: For stages like Geometry Shaders, it handles the conversion of input arrays to the internal stream structures [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:115-123]().

### Optimization and Cleanup
- **Dead Code Removal**: The `DeadCodeRemover` traverses the `SpirvBuffer` and replaces unreferenced functions and variables with `OpNop` instructions [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-43]().
- **Resource Group Preservation**: It ensures that if one member of a logical resource group (or `cbuffer`) is used, the entire group is preserved to maintain register layout consistency [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:46-75]().

**Interface Processing Entity Map**
```mermaid
classDiagram
    class InterfaceProcessor {
        +Process(table, buffer, context)
    }
    class StreamAnalyzer {
        +Analyze(buffer, context)
    }
    class EntryPointWrapperGenerator {
        +GenerateWrapper()
    }
    class DeadCodeRemover {
        +RemoveUnreferencedCode()
    }
    class BuiltinProcessor {
        +ProcessBuiltinsDecoration()
    }

    InterfaceProcessor ..> StreamAnalyzer : "identifies streams"
    InterfaceProcessor ..> EntryPointWrapperGenerator : "creates main()"
    InterfaceProcessor ..> DeadCodeRemover : "cleans output"
    EntryPointWrapperGenerator ..> BuiltinProcessor : "maps SV_ semantics"
```
Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:25-111](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:35-80](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-75]()

---

# Page: Shader Mixing and Effect Compilation

# Shader Mixing and Effect Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/core/Stride.Core.Mathematics.Tests/TestToString.cs
- sources/engine/Stride.Graphics/Effects/Effect.cs
- sources/engine/Stride.Graphics/Properties/AssemblyInfo.cs
- sources/engine/Stride.Rendering/Rendering/Materials/Hair/MaterialHairShared.cs
- sources/shaders/Stride.Shaders.Compilers/Direct3D/ShaderCompiler.cs
- sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs
- sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs
- sources/shaders/Stride.Shaders.Compilers/Properties/AssemblyInfo.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Decorations.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Reflection.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderSourceComparer.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderSourceManager.cs
- sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs
- sources/shaders/Stride.Shaders.Compilers/native/spirv_to_dxil.VERSION.txt
- sources/shaders/Stride.Shaders.Compilers/native/spirv_to_dxil.dll
- sources/shaders/Stride.Shaders.Generators/EffectCodeWriter.cs
- sources/shaders/Stride.Shaders.Generators/EffectGenerator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.CBuffer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/StreamAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/LiveAnalysis.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/ResourceInfo.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Transformation/MethodDuplicator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/Validator.cs
- sources/shaders/Stride.Shaders.Tests/InitializerListTests.cs
- sources/shaders/Stride.Shaders.Tests/KeysGeneratorTests.cs
- sources/shaders/Stride.Shaders.Tests/Spv2DxilTests.cs
- sources/shaders/Stride.Shaders.Tests/TightStructuredBufferTests.cs
- sources/shaders/Stride.Shaders/ShaderSourceToCode.cs
- sources/shaders/assets/SDSL/CompilerTests/InitializerListErrors.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSBufferAsParameter.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSByteAddressBuffer.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSEarlyReturnUndefPhi.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSExecModeOverride.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSHalfTexture.sdsl
- sources/shaders/assets/SDSL/RenderTests/BraceInitializers.sdsl
- sources/shaders/assets/SDSL/RenderTests/BufferParameterTwoStages.sdsl
- sources/shaders/assets/SDSL/RenderTests/PixelShaderUav.sdsl
- sources/shaders/assets/SDSL/RenderTests/StageMethodControlFlow.sdsl
- sources/shaders/assets/SDSL/RenderTests/UsingNamespace.sdsl

</details>



This page details the technical pipeline that transforms high-level Stride Shader Language (SDSL) mixins into optimized GPU bytecode, covering inheritance and composition resolution in `ShaderMixer`, interface and stream processing via `InterfaceProcessor`, the `EffectCompiler` pipeline, translation from SPIR-V to DXIL and HLSL via `SpirvTranslator` and native shims, and multi-layered shader caching.

## Effect Compilation Pipeline

The compilation process is orchestrated by the `EffectCompiler` class. It manages the transition from a tree of `ShaderSource` objects (representing mixins and compositions) to a final `EffectBytecode`.

### High-Level Workflow
1. **Macro Initialization**: The compiler injects platform-specific macros (e.g., `STRIDE_GRAPHICS_API_VULKAN` or `STRIDE_GRAPHICS_API_DIRECT3D11`) and profile macros based on the target `GraphicsPlatform` and `GraphicsProfile` [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:125-155]().
2. **Shader Mixing**: The `ShaderMixer` is invoked to resolve the mixin inheritance hierarchy and merge multiple SPIR-V modules into a single logical unit [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:105-175]().
3. **Validation**: If enabled, the resulting SPIR-V bytecode is validated using `spirv-val` via the `SpirvTools` wrapper [sources/shaders/Stride.Shenders.Compilers/EffectCompiler.cs:54-58](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175]().
4. **Translation**: For non-Vulkan platforms, the SPIR-V is translated. For Direct3D 11, it is translated to HLSL via `SpirvTranslator` (utilizing SPIRV-Cross) [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:64-101]().

### Code Entity Space: EffectCompiler
| Entity | Role |
| :--- | :--- |
| `EffectCompiler` | Main entry point for compiling `ShaderMixinSource` into `EffectBytecode` [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:37](). |
| `ShaderMixer` | Resolves SDSL inheritance and performs SPIR-V module merging [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:18](). |
| `FileShaderLoader` | Handles loading `.sdsl` files from the virtual file system and manages source-level caching [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:89-103](). |
| `SpirvTranslator` | Bridge to `SPIRV-Cross` for generating HLSL/GLSL from SPIR-V [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:15-24](). |

Sources: [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:37-175](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175](), [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:15-101]()

## ShaderMixer and Mixin Resolution

The `ShaderMixer` is responsible for the mixing phase of SDSL. Unlike traditional text-concatenation shader systems, Stride merges shaders at the SPIR-V intermediate representation level.

### MergeSDSL Process
The mixing process combines inherited classes and composition trees:
1. **Inheritance and Composition Evaluation**: It evaluates `ShaderMixinSource` and `ShaderClassSource` to build a flat list of inherited classes and compositions [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:105-175]().
2. **Module Merging**: It iterates through mixin nodes, merging their instructions into a global `SpirvContext` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-50]().
3. **Interface Processing**: The `InterfaceProcessor` analyzes input/output attributes and generates entry point wrappers [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:24-155]().
4. **CBuffer Generation**: Any non-static variables are automatically moved into a `Globals` constant buffer if not explicitly assigned to one [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-47]().

### Mixin Resolution Architecture
Title: "SDSL Mixin Resolution Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        A["ShaderSourceSDSL"] --> B["MixinInheritanceResolution"]
        B --> C["CompositionResolution"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        B --> D["EvaluateInheritanceAndCompositions"]
        C --> E["ProcessClasses"]
        D --> F["ShaderMixinInstantiation"]
        E --> G["SpirvBuilder.GetOrLoadShader"]
        F --> H["SpirvContext"]
    end

    G --> H
    H --> I["MergedSpirvBuffer"]
```
Sources: [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:105-175](), [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-50](), [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Reflection.cs:20-66]()

## Interface and Stream Processing

Once modules are merged, the `InterfaceProcessor` (`Stride.Shaders.Spirv.Processing.Interfaces.InterfaceProcessor`) processes entry points, stream variables, and compositions [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:24-155]().

### Key Steps in Interface Processing
1. **Composition Function Collection**: Identifies functions declared inside compositions, preventing them from being incorrectly picked as shader entry points [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:66-92]().
2. **Entry Point Resolution**: Resolves entry points like `VSMain`, `PSMain`, or `CSMain`, tracking override chains [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:96-134]().
3. **Stream Analysis and Merging**: `StreamAnalyzer` analyzes stream usage per stage, and `VariableMerger` merges variables carrying identical semantics [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:154-155]().
4. **Dead Code Elimination**: `DeadCodeRemover` strips unreferenced methods, resources, and unneeded constant buffer entries to ensure optimal binding layouts [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-154]().

Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:24-155](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-154]()

## Constant Buffer Generation and Layout

When global variables are defined outside explicit constant buffers (`cbuffer`), `ShaderMixer` automatically generates a default constant buffer named `Globals` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-50]().

### CBuffer Generation Steps
1. **Member Collection**: Scans temporary instructions for `OpVariableSDSL` with `Uniform` storage class that are not part of an explicit block [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:29-43]().
2. **Constant Buffer Declaration**: Registers a new `ConstantBufferSymbol` with the collected members and assigns binding slots using `SpirvContext.DeclareCBuffer` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:49-67]().
3. **Access Rewriting**: Replaces direct loads and stores of individual global variables with `OpAccessChain` instructions indexing into the new `Globals` constant buffer [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:73-118]().
4. **Buffer Alignment Rules**: Layout and padding are computed via `SpirvBuilder.TypeSizeInBuffer` supporting `AlignmentRules.CBuffer`, `AlignmentRules.StructuredBuffer`, and `AlignmentRules.StructuredBufferTight` [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.CBuffer.cs:25-68]().

Sources: [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-135](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.CBuffer.cs:25-68]()

## SPIR-V Validation and Translation

Stride uses SPIR-V as its common interchange format. Platform-specific backends consume or translate this bytecode.

### Translation and Validation Flow
Title: "Spirv Validation and Translation Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        A["MergedSpirvBytecode"] --> B["SpirvValidation"]
        A --> C["TargetBackendSelection"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        B --> D["SpirvTools.Validate"]
        C --> E["SpirvTranslator.Translate"]
        E --> F["Backend.Hlsl (SpirvCross)"]
        E --> G["Direct3D 12 (Spv2DXIL)"]
    end

    D --> H["ValidationDiagnosticResult"]
    F --> I["HlslShaderSource"]
    G --> J["DxilBytecode"]
```
Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175](), [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:64-101](), [sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs:173-185]()

1. **Vulkan**: Consumes the generated SPIR-V bytecode directly without translation.
2. **Direct3D 11**: Uses `SpirvTranslator` to interface with `SPIRV-Cross`, configuring option flags such as `EmitLineDirectives` and `HlslShaderModel` (Model 50), and remapping user semantics [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:90-140]().
3. **Direct3D 12**: Leverages native translation pipelines via `Spv2DXIL.spirv_to_dxil` to convert SPIR-V directly into DXIL bytecode [sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs:173-185]().

Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175](), [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:64-140](), [sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs:173-185]()

## Shader Caching

To avoid recompiling complex mixin graphs on every startup, Stride caches compiled shader artifacts.

- **Cache Invalidation**: The system tracks file dependencies and computes source hashes using `EffectCompiler.GetShaderSourceHash` and `ShaderSourceManager` lookups [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:75-78]().
- **Resetting Cache**: When source files are modified at runtime or in editor workflows, `EffectCompiler.ResetCache` deletes obsolete cache entries via `FileShaderLoader` [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:84-87]().

Sources: [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:75-87]()

---

# Page: Platform, Windowing and Input

# Platform, Windowing and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/engine/Stride.Engine.NoAssets.Tests/GameWindowMinimizeTest.cs
- sources/engine/Stride.Games/Android/GamePlatformAndroid.cs
- sources/engine/Stride.Games/Desktop/GameForm.cs
- sources/engine/Stride.Games/Desktop/GamePlatformDesktop.cs
- sources/engine/Stride.Games/Desktop/GameWindowWinforms.cs
- sources/engine/Stride.Games/Desktop/Win32Native.cs
- sources/engine/Stride.Games/GameContext.cs
- sources/engine/Stride.Games/GameContextAndroid.cs
- sources/engine/Stride.Games/GameContextFactory.cs
- sources/engine/Stride.Games/GameContextHeadless.cs
- sources/engine/Stride.Games/GameContextSDL.cs
- sources/engine/Stride.Games/GameContextUWP.cs
- sources/engine/Stride.Games/GameContextWinforms.cs
- sources/engine/Stride.Games/GamePlatform.cs
- sources/engine/Stride.Games/GameWindow.cs
- sources/engine/Stride.Games/GameWindowHeadless.cs
- sources/engine/Stride.Games/Platforms/Android/Resources/Layout/stride_popup_edittext.xml
- sources/engine/Stride.Games/Properties/AssemblyInfo.cs
- sources/engine/Stride.Games/SDL/GameFormSDL.cs
- sources/engine/Stride.Games/SDL/GameWindowSDL.cs
- sources/engine/Stride.Games/Starter/StrideActivity.cs
- sources/engine/Stride.Games/Starter/StrideApplicationDelegate.cs
- sources/engine/Stride.Games/WindowsStore/GameWindowUWP.cs
- sources/engine/Stride.Games/iOS/GamePlatformiOS.cs
- sources/engine/Stride.Graphics.Regression/AndroidGameTestActivity.cs
- sources/engine/Stride.Graphics.Regression/GameTester.cs
- sources/engine/Stride.Graphics.Tests/TestGraphicsAdapterUid.cs
- sources/engine/Stride.Graphics/AppContextType.cs
- sources/engine/Stride.Graphics/HeadlessGraphicsPresenter.cs
- sources/engine/Stride.Graphics/SDL/Application.cs
- sources/engine/Stride.Graphics/SDL/Window.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs
- sources/engine/Stride.Input/Android/InputSourceAndroid.cs
- sources/engine/Stride.Input/InputManager.cs
- sources/engine/Stride.Input/InputSourceFactory.cs
- sources/engine/Stride.Input/PointerDeviceBase.cs
- sources/engine/Stride.Input/SDL/InputSourceSDL.cs
- sources/engine/Stride.Input/SDL/MouseSDL.cs
- sources/engine/Stride.Input/SDL/PointerSDL.cs
- sources/engine/Stride.Input/Simulated/KeyboardSimulated.cs
- sources/engine/Stride.Input/Simulated/MouseSimulated.cs
- sources/engine/Stride.Input/Simulated/PointerSimulated.cs
- sources/engine/Stride.Input/UWP/InputSourceUWP.cs
- sources/engine/Stride.Input/VirtualButton/VirtualButtonBinding.cs
- sources/engine/Stride.Input/VirtualButton/VirtualButtonConfig.cs
- sources/engine/Stride.Input/VirtualButton/VirtualButtonConfigSet.cs
- sources/engine/Stride.Input/Windows/InputSourceWindowsRawInput.cs
- sources/engine/Stride.Input/Windows/InputSourceWinforms.cs
- sources/engine/Stride.Input/Windows/MouseWinforms.cs
- sources/engine/Stride.Input/Windows/PointerWinforms.cs
- sources/engine/Stride.Input/Windows/RawInput/ModeFlags.cs
- sources/engine/Stride.Input/Windows/RawInput/RawInput.cs
- sources/engine/Stride.Input/Windows/RawInput/RawInputDataType.cs
- sources/engine/Stride.Input/Windows/RawInput/RawInputMessageFilter.cs
- sources/engine/Stride.Input/Windows/RawInput/RawInputMouse.cs
- sources/engine/Stride.Input/Windows/RawInput/RawInputMouseEventArgs.cs
- sources/engine/Stride.Input/Windows/RawInput/Rect.cs
- sources/engine/Stride.Input/Windows/RawInput/UsageId.cs
- sources/engine/Stride.Input/Windows/RawInput/UsagePage.cs
- sources/engine/Stride.Input/Windows/RawInput/Win32.cs

</details>



## Purpose and Scope
This section covers the technical architecture of Stride's platform abstraction layer, windowing management across multiple operating systems and windowing backends (such as SDL and Windows Forms), and the input subsystem centered around `InputManager` and platform-specific input sources (including raw input, Win32 window message hooks, and SDL input drivers).

---

## 1. Platform and Context Abstraction (`GamePlatform` and `GameContext`)

Stride decouples game initialization and lifecycle from the underlying operating system by using the `GamePlatform` and `GameContext` hierarchies. 

- **`GameContext`**: Represents the parameters and control handles required to instantiate a game session for a specific target environment (`AppContextType`).
- **`GameContextFactory`**: Inspects platform features and runtime settings (such as feature switches like `Stride.Games.WinFormsBackendEnabled` and `Stride.Games.SDLBackendEnabled`) to construct the appropriate context [sources/engine/Stride.Games/GameContextFactory.cs:16-30]().
- **`GamePlatform`**: Manages native platform integration, application directory resolution, power/suspend events, and display profile querying. Platform-specific subclasses include `GamePlatformDesktop` [sources/engine/Stride.Games/Desktop/GamePlatformDesktop.cs:46-110]() and `GamePlatformiOS` [sources/engine/Stride.Games/iOS/GamePlatformiOS.cs:15-139]().

```mermaid
graph TD
    A["GameContextFactory"] -->|NewGameContext| B["AppContextType"]
    B -->|DesktopWinForms| C["GameContextWinforms"]
    B -->|DesktopSDL| D["GameContextSDL"]
    B -->|Android| E["GameContextAndroid"]
    B -->|iOS| F["GameContextiOS"]
    
    C --> G["GamePlatformDesktop"]
    D --> G
    E --> H["GamePlatformAndroid"]
    F --> I["GamePlatformiOS"]
```
*Sources: `sources/engine/Stride.Games/GameContextFactory.cs:13-74](), sources/engine/Stride.Games/Desktop/GamePlatformDesktop.cs:46-110](), sources/engine/Stride.Games/iOS/GamePlatformiOS.cs:15-139]()`

---

## 2. Windowing Subsystem (`GameWindow`, SDL, and WinForms)

The `GameWindow` class provides an abstract windowing interface supporting resizing, fullscreen transitions, client bounds calculations, and activation events [sources/engine/Stride.Games/GameWindow.cs:35-165](). Stride implements this interface primarily through two major windowing backends:

1. **SDL (`GameWindowSDL`)**: Used across Linux, macOS, Android, iOS, and optionally on Windows via Silk.NET bindings. It wraps `Stride.Graphics.SDL.Window` [sources/engine/Stride.Games/SDL/GameWindowSDL.cs:20-47]() and drives the message pump using `SDLMessageLoop`.
2. **Windows Forms (`GameWindowWinforms`)**: Used on Windows desktop setups using `Direct3D` or `Vulkan` graphics APIs with `System.Windows.Forms` (`GameForm`) [sources/engine/Stride.Games/Desktop/GameWindowWinforms.cs:20-51]().

### Fullscreen and Screen Device Changes
When toggling fullscreen mode, `BeginScreenDeviceChange` caches window geometry and border states, while `EndScreenDeviceChange` adjusts client sizes, window bounds, and border decorations across backends [sources/engine/Stride.Games/SDL/GameWindowSDL.cs:49-92](), [sources/engine/Stride.Games/Desktop/GameWindowWinforms.cs:53-124]().

```mermaid
graph TD
    A["GameWindow"] --> B["GameWindowSDL"]
    A --> C["GameWindowWinforms"]
    A --> D["GameWindowHeadless"]
    
    B --> E["Stride.Graphics.SDL.Window"]
    C --> F["Stride.Games.GameForm"]
    
    E --> G["SDLMessageLoop"]
    F --> H["WindowsMessageLoop"]
```
*Sources: `sources/engine/Stride.Games/GameWindow.cs:35-165](), sources/engine/Stride.Games/SDL/GameWindowSDL.cs:20-186](), sources/engine/Stride.Games/Desktop/GameWindowWinforms.cs:20-170]()`

---

## 3. Input Management and Input Sources

The input subsystem revolves around `InputManager`, which aggregates connected input devices (`IInputDevice`) via registered input sources (`IInputSource`) [sources/engine/Stride.Input/InputManager.cs:19-109]().

### Input Sources and Event Routing
- **`InputSourceWinforms`**: Hooks the Win32 window procedure (`WndProc`) of the target control to intercept `WM_KEYDOWN`, `WM_KEYUP`, and device change messages [sources/engine/Stride.Input/Windows/InputSourceWinforms.cs:21-141](). It delegates events to concrete device implementations like `KeyboardWinforms`, `MouseWinforms`, and `PointerWinforms`.
- **SDL Input Sources**: On SDL-backed platforms, input events are gathered through `KeyboardSDL`, `MouseSDL`, and `PointerSDL`.
- **Virtual Buttons**: `InputManager` maps raw physical device states and axes to logical actions using `VirtualButtonConfigSet`.
- **Gesture Recognition**: High-level gestures (taps, drags, pinches) are processed continuously from pointer events via gesture recognizers.

```mermaid
graph TD
    A["InputManager"] -->|Manages Sources| B["IInputSource"]
    B -->|InputSourceWinforms| C["WndProc / Win32Native"]
    C --> D["KeyboardWinforms"]
    C --> E["MouseWinforms"]
    C --> F["PointerWinforms"]
    
    A --> G["VirtualButtonConfigSet"]
    A --> H["GestureRecognizer"]
```
*Sources: `sources/engine/Stride.Input/InputManager.cs:19-109](), sources/engine/Stride.Input/Windows/InputSourceWinforms.cs:21-67]()`

---

# Page: Core Runtime Services

# Core Runtime Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.Core.Assets.Quantum/AssetQuantumRegistry.cs
- sources/assets/Stride.Core.Assets.Tests/TestAssetInheritance.cs
- sources/assets/Stride.Core.Assets/Diagnostics/AssetLogMessage.cs
- sources/assets/Stride.Core.Assets/Yaml/AssetObjectSerializerBackend.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/BuildStepLogger.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/BuildTransaction.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/Builder.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/BuilderContext.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/CommandBuildStep.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/Stride.Core.BuildEngine.Common.csproj
- sources/core/Stride.Core.CompilerServices/AnalyzerReleases.Unshipped.md
- sources/core/Stride.Core.CompilerServices/Analyzers/STRDIAG011UndeclaredProjectAssetExtension.cs
- sources/core/Stride.Core.CompilerServices/Common/CompilationExtensions.cs
- sources/core/Stride.Core.CompilerServices/Common/DiagnosticCategory.cs
- sources/core/Stride.Core.CompilerServices/Common/EquatableArray.cs
- sources/core/Stride.Core.CompilerServices/Common/EquatableSet.cs
- sources/core/Stride.Core.CompilerServices/Common/IncrementalValuesProviderExtensions.cs
- sources/core/Stride.Core.CompilerServices/Common/SymbolExtensions.cs
- sources/core/Stride.Core.CompilerServices/Common/SyntaxNodeExtensions.cs
- sources/core/Stride.Core.CompilerServices/Common/WellKnownReferences.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.AssemblyDefinition.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.BaseDefinition.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.NamespaceDefinition.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.OrderedModuleInitializerMethod.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.ScanTargetData.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.TypeData.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.TypeDefinition.cs
- sources/core/Stride.Core.CompilerServices/Generators/UnifiedGenerator.cs
- sources/core/Stride.Core.IO/IVirtualFileProvider.cs
- sources/core/Stride.Core.IO/NamespaceDoc.cs
- sources/core/Stride.Core.Mathematics/Double2.cs
- sources/core/Stride.Core.Mathematics/Double3.cs
- sources/core/Stride.Core.Mathematics/Double4.cs
- sources/core/Stride.Core.Mathematics/Int2.cs
- sources/core/Stride.Core.Mathematics/Int3.cs
- sources/core/Stride.Core.Mathematics/Int4.cs
- sources/core/Stride.Core.Mathematics/Matrix.cs
- sources/core/Stride.Core.Mathematics/Quaternion.cs
- sources/core/Stride.Core.Mathematics/Stride.Core.Mathematics.csproj
- sources/core/Stride.Core.Mathematics/UInt4.cs
- sources/core/Stride.Core.Mathematics/Vector2.cs
- sources/core/Stride.Core.Mathematics/Vector3.cs
- sources/core/Stride.Core.Mathematics/Vector4.cs
- sources/core/Stride.Core.Reflection/Stride.Core.Reflection.csproj
- sources/core/Stride.Core.Serialization/IO/DatabaseFileProvider.cs
- sources/core/Stride.Core.Serialization/Serialization/Contents/ContentManager.cs
- sources/core/Stride.Core.Serialization/Storage/FileOdbBackend.cs
- sources/core/Stride.Core.Serialization/Storage/IOdbBackend.cs
- sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs
- sources/core/Stride.Core.Tests/IO/DatabaseFileProviderTests.cs
- sources/core/Stride.Core.Tests/NativeLibraryHelperTests.cs
- sources/core/Stride.Core.Tests/TestContentManager.cs
- sources/core/Stride.Core.Tests/TestProfiler.cs
- sources/core/Stride.Core.Translation/Stride.Core.Translation.csproj
- sources/core/Stride.Core.Yaml/Stride.Core.Yaml.csproj
- sources/core/Stride.Core/Collections/PoolListStruct.cs
- sources/core/Stride.Core/Diagnostics/ILogMessage.cs
- sources/core/Stride.Core/Diagnostics/LogMessage.cs
- sources/core/Stride.Core/Diagnostics/Profiler.cs
- sources/core/Stride.Core/Diagnostics/ProfilingCustomValue.cs
- sources/core/Stride.Core/Diagnostics/ProfilingEvent.cs
- sources/core/Stride.Core/Diagnostics/ProfilingEventMessage.cs
- sources/core/Stride.Core/Diagnostics/ProfilingKey.cs
- sources/core/Stride.Core/Diagnostics/ProfilingMessage.cs
- sources/core/Stride.Core/Diagnostics/ProfilingState.cs
- sources/core/Stride.Core/Extensions/TimeSpanExtensions.cs
- sources/core/Stride.Core/Native/NativeLibraryHelper.cs
- sources/core/Stride.Core/Reflection/AssemblyRegistry.cs
- sources/core/Stride.Core/Stride.Core.csproj
- sources/core/Stride.Core/Threading/ConcurrentCollector.cs
- sources/core/Stride.Core/Threading/Dispatcher.cs
- sources/core/Stride.Core/Threading/PooledAttribute.cs
- sources/core/Stride.Core/Threading/ThreadPool.SemaphoreW.cs
- sources/core/Stride.Core/Threading/ThreadPool.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/AssetCompositeGameEditor/ViewModels/AssetCompositeHierarchyEditorViewModel.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/AssetHighlighters/AssetHighlighterAttribute.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/EntityHierarchyEditor/EntityFactories/EntityFactoryCategory.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/EntityHierarchyEditor/EntityFactories/IEntityFactory.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/EntityHierarchyEditor/ViewModels/AddAssetPolicies/AddModelAssetPolicy.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/EntityHierarchyEditor/ViewModels/AddAssetPolicies/IAddAssetPolicy.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/EntityHierarchyEditor/ViewModels/EntityHierarchyItemViewModel.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/GameEditor/Services/EditorGameController.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/GameEditor/Services/EditorGameCursor.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/Gizmos/ModelGizmo.cs
- sources/editor/Stride.Assets.Presentation.Wpf/StrideDefaultAssetsPlugin.cs
- sources/editor/Stride.Editor.Wpf/Preview/GameStudioPreviewService.cs
- sources/editor/Stride.GameStudio.Tests/TestDiscoveryIndex.cs
- sources/engine/Stride.Debugger/Stride.Debugger.csproj
- sources/engine/Stride.Engine/Engine/Gizmos/GizmoComponentAttribute.cs
- sources/engine/Stride.Engine/Engine/Processors/TransformProcessor.cs
- sources/engine/Stride.Engine/Profiling/GCProfiling.cs
- sources/engine/Stride.Engine/Profiling/GameProfilingSorting.cs
- sources/engine/Stride.Engine/Profiling/GameProfilingSystem.cs
- sources/engine/Stride.Graphics/BatchBase.cs
- sources/engine/Stride.Graphics/Data/BufferSerializer.cs
- sources/engine/Stride.Graphics/Data/ImageTextureSerializer.cs
- sources/engine/Stride.Graphics/Data/TextureContentSerializer.cs
- sources/engine/Stride.Graphics/Data/TextureImageSerializer.cs
- sources/engine/Stride.Graphics/Font/FontCacheManager.cs
- sources/engine/Stride.Graphics/GraphicsDeviceExtensions.cs
- sources/engine/Stride.Graphics/PrimitiveQuad.cs
- sources/engine/Stride.Graphics/Texture.Extensions.cs
- sources/engine/Stride.Graphics/TextureDescription.cs
- sources/engine/Stride.Input/PointerDeviceState.cs
- sources/engine/Stride.Rendering/Rendering/RenderContext.cs
- sources/engine/Stride.Rendering/Rendering/TransformRenderFeature.cs
- sources/engine/Stride.Rendering/Rendering/ViewportState.cs
- sources/engine/Stride.Rendering/Streaming/StreamingTexture.cs
- sources/presentation/Stride.Core.Quantum/Stride.Core.Quantum.csproj
- sources/tools/Stride.EffectCompilerServer/Stride.EffectCompilerServer.csproj
- sources/tools/Stride.TestRunner/Stride.TestRunner.csproj
- sources/tools/Stride.TextureConverter/Backend/Requests/LoadingRequest.cs
- sources/tools/Stride.TextureConverter/Backend/TexLibraries/AstcTexLib.cs
- sources/tools/Stride.TextureConverter/Backend/TexLibraries/ImageSharpTexLib.cs
- sources/tools/Stride.TextureConverter/Backend/TexLibraries/StrideTexLibrary.cs
- sources/tools/Stride.TextureConverter/Backend/Wrappers/AstcEnc/AstcEncNative.cs
- sources/tools/Stride.TextureConverter/Frontend/TextureTool.cs
- sources/tools/Stride.VisualStudio.Commands/Stride.VisualStudio.Commands.csproj

</details>



The `Stride.Core` and supporting foundational libraries provide the low-level architecture upon which the entire Stride game engine is built. These services abstract platform discrepancies, manage high-performance math, handle custom thread pools and work distribution, provide content-addressable storage and serialization, implement hierarchical profiling, and handle native library resolution alongside dynamic assembly registration.

---

## 1. Mathematics Foundation (`Stride.Core.Mathematics`)

The mathematics module provides vector, matrix, quaternion, and geometric structures tailored for high-performance graphics and physics calculations. Structures like `Vector3` [sources/core/Stride.Core.Mathematics/Vector3.cs:39-42]() use explicit layout packing (`[StructLayout(LayoutKind.Sequential, Pack = 4)]`) to guarantee memory layout compatibility with native interop (such as graphics buffer uploads and physics engine structures).

Key characteristics of the mathematical primitives include:
- **Serialization Attributes**: Decorated with `[DataContract]` and `[DataMember]` to allow direct mapping to the Stride object database and YAML serialization pipelines [sources/core/Stride.Core.Mathematics/Vector3.cs:39-41](), [sources/core/Stride.Core.Mathematics/Vector3.cs:77-90]().
- **SIMD and Interop**: Designed to integrate with `System.Numerics` and span-based formatting (`ISpanFormattable`) [sources/core/Stride.Core.Mathematics/Vector3.cs:42]().
- **Zero-Allocation Helpers**: Frequent utility constants (`Vector3.Zero`, `Vector3.One`, `Vector3.UnitX`) are exposed as static readonly fields to prevent runtime allocation overhead [sources/core/Stride.Core.Mathematics/Vector3.cs:52-67]().

Sources:
- `sources/core/Stride.Core.Mathematics/Vector3.cs`
- `sources/core/Stride.Core.Mathematics/Int3.cs`

---

## 2. Threading, Concurrency, and Dispatcher (`Stride.Core.Threading`)

Stride implements a specialized concurrency model centered around a custom, low-allocation `ThreadPool` [sources/core/Stride.Core.Threading/ThreadPool.cs:12-16]() and a high-throughput work-stealing `Dispatcher` [sources/core/Stride.Core.Threading/Dispatcher.cs:18]().

### ThreadPool and Custom Semaphores
Unlike the default .NET thread pool, Stride's `ThreadPool` is optimized for sub-millisecond, high-frequency task scheduling [sources/core/Stride.Core.Threading/ThreadPool.cs:13](). It uses custom LIFO semaphores (`SemaphoreW`) [sources/core/Stride.Core.Threading/ThreadPool.SemaphoreW.cs:16]() that incorporate adaptive spin-waiting to minimize kernel transition overhead on both x86 and ARM architectures [sources/core/Stride.Core.Threading/ThreadPool.cs:53-68](). Worker threads run at `ThreadPriority.Highest` [sources/core/Stride.Core.Threading/ThreadPool.cs:173]() to ensure deterministic execution for engine subsystems.

### Dispatcher and Batched Parallel Execution
The `Dispatcher` exposes parallel loop constructs such as `ForBatched` [sources/core/Dispatcher.cs]() which divide monolithic iteration spaces into dynamic batches assigned across thread pool workers. If work items block or take longer than expected, calling threads participate in work-stealing via `ThreadPool.TryCooperate()` [sources/core/Stride.Core.Threading/ThreadPool.cs:145]() to prevent deadlocks and optimize CPU core utilization.

Title: Thread Pool Execution and Work Stealing Flow
```mermaid
graph TD
    Caller["Caller Thread"] -->|Calls QueueWorkItem| TP["Stride.Core.Threading.ThreadPool.Instance"]
    TP -->|QueueWorkItemInner| WQ["ConcurrentQueue WorkItems"]
    TP -->|Releases Semaphore| Sem["Stride.Core.Threading.ThreadPool.SemaphoreW.Release"]
    Sem -->|Wakes Up Worker| Worker["WorkerThreadScope"]
    Worker -->|Calls TryCooperate| WQ
    Worker -->|Executes Handler| Job["WorkHandler Data Action"]
    Caller -->|Optional TryCooperate Work Stealing| WQ
```
Sources:
- `sources/core/Stride.Core/Threading/ThreadPool.cs`
- `sources/core/Stride.Core/Threading/ThreadPool.SemaphoreW.cs`

---

## 3. Serialization and Object Database (`Stride.Core.Storage`)

Content-addressable storage in Stride is managed by the `ObjectDatabase` [sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs](), which provides unified access to raw binary blobs indexed by cryptographic hashes (`ObjectId`).

### Database Architecture and Backends
`ObjectDatabase` coordinates multiple storage backends to handle read and write operations:
- **File Backends**: Manages file-system-based object storage under application data paths, tracking objects with content index maps [sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs]().
- **Bundle Backends**: Handles packed read-only archive bundles (e.g., `.pak` archives) which allow fast asset loading from compressed package files on disk or within mobile APKs [sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs]().
- **Content Aliases**: Supports bare-to-rooted URL name resolution via alias files to map short asset names to fully qualified package paths [sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs]().

Sources:
- `sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs`

---

## 4. Profiling Infrastructure (`Stride.Core.Diagnostics`)

Stride features a hierarchical profiling system designed to measure CPU timings, memory allocations, garbage collection metrics, and custom diagnostic markers without inducing heavy runtime penalties.

### Core Profiling Components
- **`Profiler`**: Static entry point providing methods like `Profiler.Begin(ProfilingKey)` which return an `IDisposable` profiling scope [sources/core/Stride.Core/Diagnostics/Profiler.cs]().
- **`ProfilingKey`**: Identifies distinct profiling scopes with flags that control logging, accumulation, and conditional collection [sources/core/Stride.Core/Diagnostics/ProfilingState.cs]().
- **`GameProfilingSystem`**: A `GameSystemBase` implementation that aggregates profiling events, tracks draw calls, vertex counts, and frame rates, and renders diagnostic overlays directly onto the game viewport [sources/engine/Stride.Engine/Profiling/GameProfilingSystem.cs:19](), [sources/engine/Stride.Engine/Profiling/GameProfilingSystem.cs:64-67]().

Sources:
- `sources/engine/Stride.Engine/Profiling/GameProfilingSystem.cs`
- `sources/core/Stride.Core/Diagnostics/Profiler.cs`

---

## 5. Native Library Loading and Assembly Registry

Managing platform-specific native binaries and dynamic plugin assemblies across various operating systems is handled by `NativeLibraryHelper` and `AssemblyRegistry`.

### Native Library Resolution (`NativeLibraryHelper`)
`NativeLibraryHelper` abstracts platform differences when loading dynamic libraries (`.dll` on Windows, `.so` on Linux/Android, `.dylib` on macOS) [sources/core/Stride.Core/Native/NativeLibraryHelper.cs:44-52](). It automatically resolves NuGet runtime layout folders (e.g., `runtimes/win-x64/native`) and manages thread-safe handles for preloading and registering native dependencies before managed interop calls occur [sources/core/Stride.Core/Native/NativeLibraryHelper.cs:33-34](), [sources/core/Stride.Core/Native/NativeLibraryHelper.cs:78-79]().

### Assembly Registry and Dynamic Type Lookup (`AssemblyRegistry`)
The `AssemblyRegistry` class tracks registered assemblies, categories, and type lookup tables [sources/core/Stride.Core/Reflection/AssemblyRegistry.cs:16-24](). It provides methods like `AssemblyRegistry.GetType(string, bool)` [sources/core/Stride.Core/Reflection/AssemblyRegistry.cs:76]() and `AssemblyRegistry.FindAll()` [sources/core/Stride.Core/Reflection/AssemblyRegistry.cs:45]() to query loaded modules across the engine and editor.

Title: Native Library Loading and Assembly Registry Code Entity Flow
```mermaid
graph TD
    CallerCode["Managed Caller Code"] -->|Calls LocateLibrary| NLH["Stride.Core.NativeLibraryHelper.LocateLibrary"]
    NLH -->|Resolves runtimes/win-x64/native| FS["FileSystem / NuGet Runtimes"]
    AppInit["Application Startup"] -->|Registers Assembly| AR["Stride.Core.Reflection.AssemblyRegistry.Register"]
    AR -->|Updates MapAssemblyToCategories| Cache["AssemblyRegistry Maps"]
    UserQuery["Type Lookup"] -->|Calls GetType| AR
    AR -->|Queries AssemblyNameToAssembly| Cache
```
Sources:
- `sources/core/Stride.Core/Native/NativeLibraryHelper.cs`
- `sources/core/Stride.Core/Reflection/AssemblyRegistry.cs`

---

# Page: UI, Audio, Video and VR Subsystems

# UI, Audio, Video and VR Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deps/OpenXR/openxr_loader.dll
- sources/engine/Stride.Assets/SpriteFont/Compiler/BitmapImporter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/BitmapUtils.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/CharacterRegionTypeConverter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/FontNotFoundException.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/Glyph.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/GlyphCropper.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/GlyphPacker.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/OfflineRasterizedFontCompiler.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/OfflineRasterizedSpriteFontWriter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontCompiler.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontWriter.cs
- sources/engine/Stride.Engine.NoAssets.Tests/GameWindowTest.cs
- sources/engine/Stride.Engine.Tests/SpriteRenderer3DTests.cs
- sources/engine/Stride.Engine.Tests/TesselationTest.cs
- sources/engine/Stride.Engine/Rendering/Compositing/ForwardRenderer.cs
- sources/engine/Stride.Engine/Rendering/Compositing/VRDeviceDescription.cs
- sources/engine/Stride.Engine/Rendering/Compositing/VRRendererSettings.cs
- sources/engine/Stride.Graphics.Regression/AllowGpuValidationErrorAttribute.cs
- sources/engine/Stride.Graphics.Tests.10_0/LightingTests.cs
- sources/engine/Stride.Graphics.Tests.10_0/MaterialTests.cs
- sources/engine/Stride.Graphics.Tests/TestFontManager.cs
- sources/engine/Stride.Graphics.Tests/TestImage.cs
- sources/engine/Stride.Graphics.Tests/TestTexture.cs
- sources/engine/Stride.Graphics/Font/FontManager.cs
- sources/engine/Stride.Graphics/Font/FontSystem.cs
- sources/engine/Stride.Graphics/Font/RuntimeFontProvider.cs
- sources/engine/Stride.Graphics/Font/RuntimeRasterizedSpriteFont.cs
- sources/engine/Stride.Graphics/GraphicsMarshal.cs
- sources/engine/Stride.VirtualReality/OculusOVR/OculusOverlay.cs
- sources/engine/Stride.VirtualReality/OculusOVR/OculusOvrHmd.cs
- sources/engine/Stride.VirtualReality/OpenVR/OpenVR.cs
- sources/engine/Stride.VirtualReality/OpenVR/OpenVrHmd.cs
- sources/engine/Stride.VirtualReality/OpenVR/openvr_api.cs
- sources/engine/Stride.VirtualReality/OpenXR/OpenXRException.cs
- sources/engine/Stride.VirtualReality/OpenXR/OpenXRExt_FB_passthrough.cs
- sources/engine/Stride.VirtualReality/OpenXR/OpenXRHmd.cs
- sources/engine/Stride.VirtualReality/OpenXR/OpenXRUtils.cs
- sources/engine/Stride.VirtualReality/Stride.VirtualReality.csproj
- sources/engine/Stride.VirtualReality/VRApi.cs
- sources/engine/Stride.VirtualReality/VRDevice.cs
- sources/engine/Stride.VirtualReality/VRDeviceSystem.cs
- sources/tools/Stride.Graphics.RenderDocPlugin/RenderDocManager.cs

</details>



## Purpose and Scope
This wiki page provides full technical documentation for Stride's high-level user interface (`Stride.UI`), sprite font compilation pipelines (`FontManager`, `SignedDistanceFieldFontImporter`), audio and video playback backends (`Stride.Audio` and `Stride.Video`), and Virtual Reality integration (`Stride.VirtualReality` via OpenXR and OpenVR). It details the core classes, data structures, rendering pipelines, native library integrations, and lifecycle models for each subsystem.

---

## 1. UI Subsystem and Rendering Architecture (`Stride.UI`, `UIRenderFeature`)

Stride’s UI system combines a hierarchical element tree (`UIElement`, `UIPage`) with an Entity Component System (ECS) integration layer. UI components are attached to entities via `UIComponent`, processed by `UIRenderProcessor`, and rendered through the root render feature `UIRenderFeature`.

### Core Architectural Entities
- **`UIComponent`**: The ECS component [sources/engine/Stride.UI/Engine/UIComponent.cs:16-22]() that attaches a `UIPage` to an `Entity`. It configures properties such as `Resolution`, `Size`, `IsFullScreen`, `ResolutionStretch`, `IsBillboard`, `SnapText`, and `Sampler` [sources/engine/Stride.UI/Engine/UIComponent.cs:34-123]().
- **`UIRenderProcessor`**: Manages the mapping between `UIComponent` instances and `RenderUIElement` representations, updating world matrices, visibilities, and render groups during the draw phase [sources/engine/Stride.UI/Rendering/UI/UIRenderProcessor.cs:13-67]().
- **`UIRenderFeature`**: A `RootRenderFeature` [sources/engine/Stride.UI/Rendering/UI/UIRenderFeature.cs:18-19]() responsible for sorting, picking [sources/engine/Stride.UI/Rendering/UI/UIRenderFeature.Picking.cs:25-48](), and batch rendering all active `RenderUIElement` items into target viewports.

### UI Rendering & Picking Data Flow

```mermaid
title "UI Subsystem Processing and Rendering Pipeline"
graph TD
    Entity["Entity"] -->|Has| UIComp["UIComponent"]
    UIComp -->|Processed by| UIRProc["UIRenderProcessor"]
    UIRProc -->|Generates / Updates| RenderUI["RenderUIElement"]
    RenderUI -->|Submitted to| UIRenderFeat["UIRenderFeature"]
    UIRenderFeat -->|Executes Picking| Picking["CompactPointerEvents & Hit Testing"]
    UIRenderFeat -->|Executes Draw| BatchDraw["UIBatch & RenderingContext"]
    BatchDraw -->|Renders to| GraphicsTarget["GraphicsDevice / BackBuffer"]
```
Sources: [sources/engine/Stride.UI/Engine/UIComponent.cs:16-148](), [sources/engine/Stride.UI/Rendering/UI/UIRenderProcessor.cs:13-94](), [sources/engine/Stride.UI/Rendering/UI/UIRenderFeature.cs:18-81](), [sources/engine/Stride.UI/Rendering/UI/UIRenderFeature.Picking.cs:25-48]()

---

## 2. Sprite Fonts and Font Compilation (`msdfgen`, FreeType, Rasterized vs. SDF)

Stride provides robust font compilation capabilities, supporting both traditional offline rasterized sprite fonts and modern Signed Distance Field (SDF) fonts for crisp rendering at arbitrary scales.

### Signed Distance Field Font Generation
The `SignedDistanceFieldFontImporter` utilizes native FreeType bindings and `stride_msdfgen` to extract font geometries and render multi-channel signed distance field textures.

- **Initialization**: Preloads native libraries (`freetype` and `stride_msdfgen`) via `NativeLibraryHelper.PreloadLibrary`, initializes the FreeType library, and creates an `msdfgen` context [sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs:44-56]().
- **Glyph Metric Extraction**: Reads font files into memory, maps TrueType/OpenType font faces using `FreeTypeNative.FT_New_Memory_Face`, and calculates line spacing, ascenders, descenders, and scale factors (`units_per_EM`) [sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs:69-92]().
- **Rasterization**: Generates individual glyph bitmaps using `MsdfgenNative.msdfgenGenerateGlyph`, converting raw byte buffers into `Image<Rgba32>` instances with configurable padding margins and pixel ranges [sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs:122-156]().

### Font Manager & Runtime Caching
The runtime `FontManager` coordinates thread-safe glyph rasterization via a background builder thread (`bitmapBuilderThread`), handling both asynchronous glyph queuing and synchronous fallbacks [sources/engine/Stride.Graphics/Font/FontManager.cs:19-140]().

```mermaid
title "Signed Distance Field Font Import Pipeline"
graph TD
    FontAsset["SpriteFontAsset"] -->|Extracts Font Path| Importer["SignedDistanceFieldFontImporter"]
    Importer -->|Preloads| NativeLibs["FreeType & stride_msdfgen DLLs"]
    NativeLibs -->|Initializes| FT["FreeType Library (FT_Init_FreeType)"]
    NativeLibs -->|Initializes| MSDF["msdfgen Context"]
    FT & MSDF -->|Loads Face Data| FaceRec["FT_FaceRec Metrics & Glyph Outlines"]
    FaceRec -->|Generates SDF Glyphs| GlyphGen["msdfgenGenerateGlyph"]
    GlyphGen -->|Marshals Pixels| ImageSharp["Image<Rgba32> Bitmap Output"]
    ImageSharp -->|Bundled into| SpriteFont["Compiled SpriteFont Asset"]
```
Sources: [sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs:18-156](), [sources/engine/Stride.Graphics/Font/FontManager.cs:19-140]()

---

## 3. Audio and Video Playback Backends (`Stride.Audio`, `Stride.Video`)

Stride implements modular multimedia backends to handle multi-channel audio mixing and hardware-accelerated video decoding across various platforms.

### Video Decoding Architecture
- **`MediaEngineVideoBackend`**: Leverages platform-native media engines (e.g., Windows Media Foundation) for high-performance hardware decoding.
- **`FFmpegVideoBackend`**: Provides cross-platform software and hardware-assisted decoding using FFmpeg bindings.
- **`MediaCodecVideoBackend` & `MediaCodecExtractorBase`**: On Android, `MediaCodecExtractorBase` coordinates asynchronous media extraction (`MediaExtractor`) and decoding (`MediaCodec`) across worker threads, managing synchronization, track selection, seeking, and surface rendering targets [sources/engine/Stride.Video/Android/MediaCodecExtractorBase.cs:17-145]().

Sources: [sources/engine/Stride.Video/Android/MediaCodecExtractorBase.cs:17-145]()

---

## 4. Virtual Reality Integration (OpenXR, OpenVR, `VRDeviceSystem`)

The `Stride.VirtualReality` assembly provides an abstract VR layer supporting OpenXR, OpenVR (SteamVR), Oculus OVR, and Windows Mixed Reality.

### Key Components
- **`VRDeviceSystem`**: A `GameSystemBase` implementation that manages the lifecycle of active VR devices (`VRDevice`), handles fallback behavior (such as `DummyDevice`), and orchestrates frame updates and drawing routines [sources/engine/Stride.VirtualReality/VRDeviceSystem.cs:12-167]().
- **`OpenXRHmd`**: Implements OpenXR runtime integration using `Silk.NET.OpenXR`. It manages session states (`SessionState`), reference spaces, swapchains, composition layers (`CompositionLayerProjectionView`), and extension support such as `XR_FB_passthrough` [sources/engine/Stride.VirtualReality/OpenXR/OpenXRHmd.cs:23-158]().
- **`VRRendererSettings`**: Composing settings configured within rendering pipelines (`ForwardRenderer`) to control stereoscopic render views, mirror texture copying (`CopyMirror`), and overlay renderers [sources/engine/Stride.Engine/Rendering/Compositing/VRRendererSettings.cs:11-56]().
- **Native Link Dependencies**: The `Stride.VirtualReality` project conditionally includes native loader binaries (e.g., `openxr_loader.dll`, `openvr_api.*`) depending on the active graphics API (`Direct3D11`, `Direct3D12`, or `Vulkan`) [sources/engine/Stride.VirtualReality/Stride.VirtualReality.csproj:13-28]().

### VR Device Initialization & Frame Lifecycle

```mermaid
title "VR Device System Initialization and Update Lifecycle"
graph TD
    GameStart["Game Initialization"] -->|Adds| VRSystem["VRDeviceSystem"]
    VRSystem -->|OnEnabledChanged| CheckAPI["Evaluate PreferredApis Array"]
    
    CheckAPI -->|OpenXR| OpenXRInit["OpenXRHmd.New() / CreateRuntime"]
    CheckAPI -->|OpenVR| OpenVRInit["OpenVRHmd Initialization"]
    CheckAPI -->|Fallback| DummyInit["DummyDevice Initialization"]

    OpenXRInit & OpenVRInit & DummyInit -->|Device Validated| EnableDevice["VRDevice.Enable(GraphicsDevice, Manager)"]
    
    subgraph "Per-Frame Game Loop"
        VRSystem -->|Update| UpdateDevice["VRDevice.Update(GameTime)"]
        VRSystem -->|Draw| DrawDevice["VRDevice.Draw(GameTime)"]
        DrawDevice -->|Submits Swapchain| HMDDisplay["HMD Display / Stereo Views"]
    end
```
Sources: [sources/engine/Stride.VirtualReality/VRDeviceSystem.cs:12-167](), [sources/engine/Stride.VirtualReality/OpenXR/OpenXRHmd.cs:23-158](), [sources/engine/Stride.VirtualReality/Stride.VirtualReality.csproj:1-51](), [sources/engine/Stride.Engine/Rendering/Compositing/VRRendererSettings.cs:11-56]()

---

# Page: Physics Systems

# Physics Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByCode.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByEditor.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/CollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/Teleport.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastPenetratingDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/ProjectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/UnprojectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncWebApi.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadChildScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/07_Animation/AnimationBasics.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/AudioDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/LoadMusic.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/CharacterMovement.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/11_Navigation/NavigateCharacter.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/Utils/OmniDirectionMovement.cs

</details>



This document provides a high-level overview of the physics systems available in the Stride game engine. Stride integrates two distinct physics engines to simulate physical interactions, collisions, and dynamics:

1. **BepuPhysics** - A modern, .NET-native physics engine integration designed for high performance and C# ergonomics.
2. **Bullet Physics** (via BulletSharp) - The legacy physics engine integration providing a stable, industry-standard backend.

For specific implementation details of the BepuPhysics integration, see [BepuPhysics Integration](#3.1) and [BepuPhysics Components and Processors](#3.2). For details about the Bullet Physics integration, see [Legacy Bullet Physics](#3.3).

## Architecture Overview

Stride's physics systems integrate with the engine's entity-component architecture through specific processors and components. While they share conceptual similarities, they exist as parallel stacks within the engine.

### Physics System Hierarchy

```mermaid
graph TD
    subgraph "StridePhysicsStack"
        Engine["Stride.Engine"] --> BepuStack["BepuIntegration"]
        Engine --> BulletStack["BulletIntegration"]
        
        BepuStack --> BepuSim["BepuSimulation"]
        BepuStack --> BepuProc["CollidableProcessor"]
        
        BulletStack --> BulletSim["Simulation"]
        BulletStack --> BulletProc["PhysicsProcessor"]
        BulletSim --> NativeBullet["BulletSharp.DiscreteDynamicsWorld"]
    end
```

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:24-25]()
- [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:15-15]()

### Component Mapping

The following diagram maps high-level physics concepts to their specific code entities within the Bullet physics integration, bridging natural language terminology to concrete code symbols.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DynBody["DynamicBody"]
        StaticBody["StaticBody"]
        CharCont["CharacterController"]
        Shape["CollisionShape"]
    end

    subgraph "BulletCodeEntities"
        DynBody --- RB["RigidbodyComponent"]
        StaticBody --- SC["StaticColliderComponent"]
        CharCont --- BCC["CharacterComponent"]
        Shape --- PCS["PhysicsComponent.ColliderShape"]
    end
```

Sources:
- [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:27-27]()
- [sources/engine/Stride.Physics/Collision.cs:16-16]()

## BepuPhysics Integration

### BepuSimulation
The `BepuSimulation` class manages the native `BepuPhysics.Simulation` instance. It handles fixed time-stepping logic, gravity, and thread dispatching across custom simulation steps.

For details on core simulation mechanics, narrow-phase callbacks, raycasting, and overlap queries, see [BepuPhysics Integration](#3.1).

### Bepu Components and Processors
Bepu physics objects are defined by container components and processed via dedicated entity processors. These include dynamic bodies (`BodyComponent`), static geometry (`StaticComponent`), and character controllers (`CharacterComponent`). Soft body simulations are also supported via components such as `SoftBodyComponent` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Soft/SoftBodyComponent.cs:18-18]().

For details on container components, component lifecycles, collider shapes, debug rendering, and navigation integration, see [BepuPhysics Components and Processors](#3.2).

Sources:
- [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Soft/SoftBodyComponent.cs:18-18]()

## Legacy Bullet Physics

The `Stride.Physics` namespace contains the integration with the Bullet Physics engine via the `BulletSharp` wrapper (`BulletSharp.NetStandard.dll`).

- **Simulation**: Managed by the `Simulation` class, which wraps `BulletSharp.DiscreteDynamicsWorld` and `BulletSharp.CollisionWorld` [sources/engine/Stride.Physics/Simulation.cs:24-25]().
- **Processor**: The `PhysicsProcessor` handles the lifecycle of `PhysicsComponent` entities, manages transforms, and coordinates debug shape rendering [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:15-27]().
- **Collisions**: Tracked via the `Collision` struct, providing access to contact pairs, collision states, and individual `ContactPoint` impulse measurements [sources/engine/Stride.Physics/Collision.cs:16-35](), [sources/engine/Stride.Physics/ContactPoint.cs:11-33]().

For details, see [Legacy Bullet Physics](#3.3).

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:24-35]()
- [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:15-27]()
- [sources/engine/Stride.Physics/Collision.cs:16-35]()
- [sources/engine/Stride.Physics/ContactPoint.cs:11-33]()

## Physics Queries

Both systems support standard spatial queries for raycasting, sweep tests, and overlap testing:

| Feature | BepuPhysics Approach | Bullet Physics Approach |
| :--- | :--- | :--- |
| **Raycast** | Custom ray callbacks | `Simulation.Raycast` |
| **Sweep** | Sweep cast implementation | `Simulation.ShapeSweep` |
| **Overlap** | Overlap test routines | `Simulation.OverlapTest` |

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:18-35]()

## Comparison Summary

| Feature | BepuPhysics | Bullet Physics |
| :--- | :--- | :--- |
| **Language** | 100% C# / .NET | C++ (Native) with C# Wrapper (`BulletSharp`) |
| **Performance** | Optimized for modern .NET SIMD | Industry standard, stable |
| **Threading** | Native .NET Threading | Native C++ Threading / Sequential |
| **Complexity** | High (Direct Buffer Access) | Moderate (Object Oriented) |

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:24-35]()
- [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Stride.BepuPhysics.csproj:1-25]()

---

# Page: BepuPhysics Integration

# BepuPhysics Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByCode.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByEditor.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/CollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/Teleport.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastPenetratingDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/ProjectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/UnprojectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncWebApi.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadChildScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/07_Animation/AnimationBasics.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/AudioDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/LoadMusic.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/CharacterMovement.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/11_Navigation/NavigateCharacter.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/Utils/OmniDirectionMovement.cs
- sources/Directory.Packages.props
- sources/assets/Stride.Core.Assets.Quantum/Stride.Core.Assets.Quantum.csproj
- sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj
- sources/core/Stride.Core.CompilerServices.Tests/Stride.Core.CompilerServices.Tests.csproj
- sources/core/Stride.Core.Design/Stride.Core.Design.csproj
- sources/core/Stride.Core.Tasks/Stride.Core.Tasks.csproj
- sources/engine/Stride.Assets/Stride.Assets.csproj
- sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj
- sources/tools/Stride.PackageInstall/Program.cs
- sources/tools/Stride.PackageInstall/Stride.PackageInstall.csproj
- sources/tools/Stride.VisualStudio.Commands.Interfaces/Stride.VisualStudio.Commands.Interfaces.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.nuspec
- sources/tools/Stride.VisualStudio.PackageInstall/Program.cs
- sources/tools/Stride.VisualStudio.PackageInstall/Stride.VisualStudio.PackageInstall.csproj

</details>



This page documents the core architecture, stepping logic, narrow-phase callbacks, collision detection, and spatial query mechanisms of Stride's integration with BepuPhysics (`Stride.BepuPhysics`).

## Overview

The BepuPhysics integration provides a modern, high-performance physics simulation pipeline for Stride, utilizing the BepuPhysics v2 engine. It bridges the Stride Entity Component System (ECS) with Bepu's native simulation, colliders, and constraint solvers.

```mermaid
graph TD
    subgraph "StrideEngine"
        StrideEngine_Game["Game"]
    end
    
    subgraph "Stride.BepuPhysics.Systems"
        CollidableProcessor["CollidableProcessor"]
    end
    
    subgraph "Stride.BepuPhysics"
        BepuSimulation["BepuSimulation"]
        ContactEventsManager["ContactEventsManager"]
    end
    
    subgraph "Stride.BepuPhysics.Definitions"
        StrideNarrowPhaseCallbacks["StrideNarrowPhaseCallbacks"]
    end
    
    StrideEngine_Game --> BepuSimulation
    BepuSimulation --> CollidableProcessor
    BepuSimulation --> ContactEventsManager
    BepuSimulation --> StrideNarrowPhaseCallbacks
```
*Figure: High-level architecture linking Stride systems to BepuPhysics integration entities.*

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:32-33](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/CollidableProcessor.cs:30-50](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/StrideNarrowPhaseCallbacks.cs:13-15]()

## Core Components

The BepuPhysics integration centers around several key components that map Stride entities to Bepu simulation elements.

```mermaid
classDiagram
    class BepuSimulation {
        +Simulation Simulation
        +BufferPool BufferPool
        +ContactEventsManager ContactEvents
        +CollisionMatrix CollisionMatrix
        +TimeSpan FixedTimeStep
        +Update()
        +RayCast()
        +SweepCast()
    }
    
    class CollidableComponent {
        +ICollider Collider
        +CollisionLayer CollisionLayer
        +CollisionGroup CollisionGroup
        +BepuSimulation Simulation
    }
    
    class BodyComponent {
        +BodyReference BodyReference
        +bool Kinematic
        +bool Gravity
        +InterpolationMode InterpolationMode
    }
    
    class StaticComponent {
        +StaticReference StaticReference
    }
    
    class CharacterComponent {
        +float Speed
        +float JumpForce
        +bool IsGrounded
        +TryJump()
    }
    
    CollidableComponent <|-- BodyComponent
    CollidableComponent <|-- StaticComponent
    BodyComponent <|-- CharacterComponent
    BepuSimulation "1" -- "*" CollidableComponent : Manages
```
*Figure: Core BepuPhysics component hierarchy and relationship to `BepuSimulation`.*

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:32-67](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:30-70](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:17-50](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:20-43]()

### BepuSimulation

The `BepuSimulation` class manages the lifecycle of the physics simulation [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:32-70](). It handles stepping, threading buffers, and spatial queries.

*   **FixedTimeStep**: Defines the duration of each deterministic physics update tick [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:40-40]().
*   **ParallelUpdate**: Enables multi-threaded processing for entity synchronization [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:125-126]().
*   **UsePerBodyAttributes**: Allows configuring individual gravity and material flags per body [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:174-175]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:32-175]()

### CollidableComponent and Rigid Bodies

*   `CollidableComponent`: Abstract base class linking a Stride `Entity` with a physical shape definition (`ICollider`) [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:30-80]().
*   `BodyComponent`: Represents a dynamic or kinematic rigid body [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:17-52](). Supports transform interpolation via `InterpolationMode` to prevent visual jitter between fixed physics ticks [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:113-125]().
*   `CharacterComponent`: Specialized body component implementing character controller logic, including grounding tests and jump handling [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:20-170]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:30-94](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:17-125](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:20-170]()

## Collision System

Collision filtering and event dispatching are handled via Bepu callback interfaces and manager classes.

### Collision Filtering

Collision filtering uses three levels of configuration:
1.  **CollisionMatrix**: A global bit-matrix defining allowed interactions between `CollisionLayer` pairs [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:64-64]().
2.  **CollisionLayer**: Assigned per component (Layer0 through Layer31) [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:44-44]().
3.  **CollisionGroup**: Sub-filtering rules to prevent self-collision within complex multi-part entities [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:45-45]().

The `StrideNarrowPhaseCallbacks` struct implements Bepu's `INarrowPhaseCallbacks` interface, querying the `CollisionMatrix` within `AllowContactGeneration` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/StrideNarrowPhaseCallbacks.cs:13-38]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/StrideNarrowPhaseCallbacks.cs:13-55]()

### Contact Event System

`ContactEventsManager` tracks collision entry, persistence, and exit states [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Contacts/ContactEventsManager.cs:19-20](). Collidables must be registered with the manager to raise trigger or collision events.

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Contacts/ContactEventsManager.cs:19-90]()

## Collider Definitions

Shapes are defined through implementations of `ICollider` assigned to `CollidableComponent.Collider` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:76-94]().
*   **CompoundCollider**: Combines multiple child colliders using `CompoundBuilder` to evaluate center of mass and inertia tensors [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/CompoundCollider.cs:17-95]().
*   **EmptyCollider**: Provides a placeholder shape with a default bounding representation [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/EmptyCollider.cs:16-27]().
*   **Primitive Colliders**: Standard shapes including boxes, spheres, capsules, cylinders, and triangles.

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/CompoundCollider.cs:17-114](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/EmptyCollider.cs:16-27]()

## Physics Stepping and Integration

The simulation runs on a fixed time step accumulator to decouple rendering frame rates from physics update frequencies [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:40-44]().

```mermaid
sequenceDiagram
    participant GameLoop as Game Loop
    participant BepuSim as BepuSimulation
    participant Tick as Simulation Tick
    participant BodyComp as BodyComponent

    GameLoop->>BepuSim: Update(TimeSpan)
    BepuSim->>BepuSim: Accumulate DeltaTime
    loop "Fixed Time Step"
        BepuSim->>Tick: SimulationUpdate / Pre-tick
        BepuSim->>BepuSim: Simulation.Timestep(FixedTimeStep)
        Tick->>BepuSim: Post-tick updates
    end
    BepuSim->>BodyComp: Interpolate / Synchronize Transforms
```
*Figure: Sequence of execution during a simulation update step.*

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:40-51](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:170-175]()

### Synchronization

Following each simulation tick, transforms are synchronized back to Stride's transform hierarchy:
*   **Statics**: Managed via `CollidableProcessor.Draw` when static transformations are modified [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/CollidableProcessor.cs:51-82]().
*   **Dynamic Bodies**: Synchronized per frame, applying interpolation if enabled on `BodyComponent` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:113-125]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/CollidableProcessor.cs:51-82](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:113-125]()

## Physics Queries

`BepuSimulation` exposes spatial query APIs leveraging Bepu's native raycasting, shape sweeping, and overlap test routines [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:32-70]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BepuSimulation.cs:32-70]()

---

# Page: BepuPhysics Components and Processors

# BepuPhysics Components and Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByCode.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByEditor.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/CollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/Teleport.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastPenetratingDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/ProjectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/UnprojectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncWebApi.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadChildScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/07_Animation/AnimationBasics.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/AudioDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/LoadMusic.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/CharacterMovement.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/11_Navigation/NavigateCharacter.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/Utils/OmniDirectionMovement.cs
- sources/assets/Stride.Core.Assets/Bundle.cs
- sources/assets/Stride.Core.Assets/OverrideUpgraderHint.cs
- sources/engine/Stride.Engine/Animations/AnimationBlender.cs
- sources/engine/Stride.Engine/Animations/AnimationClip.cs
- sources/engine/Stride.Engine/Animations/AnimationCurve.cs
- sources/engine/Stride.Engine/Animations/AnimationCurveEvaluatorDirectGroup.cs
- sources/engine/Stride.Engine/Animations/AnimationCurveEvaluatorOptimizedGroup.cs
- sources/engine/Stride.Engine/Animations/AnimationData.cs
- sources/engine/Stride.Engine/Engine/Design/EffectCompilationMode.cs
- sources/engine/Stride.Engine/Engine/Entity.cs

</details>



## Purpose and Scope

This document describes the component and processor architecture that connects Stride's Entity-Component System to BepuPhysics simulations. It covers container components, processors, component lifecycle, collider shapes, debug rendering, navigation integration, and the `ISimulationUpdate` system.

For information about the core `BepuSimulation` system and physics stepping, see BepuPhysics Integration.

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:29-31]()

---

## Component Architecture Overview

BepuPhysics integration in Stride uses a component-based architecture where entities contain physics components managed by specialized processors. This architecture bridges Stride's entity system with BepuPhysics' handle-based simulation.

### Component Types

Physics components in Stride fall into several categories:

| Component Type | Purpose | Examples | Managed By |
|---------------|---------|----------|------------|
| **Container Components** | Store physics data and maintain references to BepuPhysics handles | `BodyComponent`, `StaticComponent`, `CharacterComponent` | `CollidableProcessor` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:29]() |
| **Constraint Components** | Define joints and motors between bodies | `HingeConstraintComponent`, `BallSocketConstraintComponent` | `ConstraintProcessor` |
| **Behavior Components** | Implement game logic that interacts with physics | `CharacterComponent`, `Simulation2DComponent` | `SimUpdateProcessor` |
| **Debug Components** | Visualize physics shapes in the editor or at runtime | `DebugRenderComponent` | `DebugRenderProcessor` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Debug/DebugRenderProcessor.cs:17]() |

### Integration with Entity System

```mermaid
graph TB
    subgraph "StrideEntitySystem"
        Entity["Entity"]
        EntityManager["EntityManager"]
    end
    
    subgraph "ComponentLayer"
        BodyComp["BodyComponent"]
        StaticComp["StaticComponent"]
        SimUpdateComp["ISimulationUpdate"]
    end
    
    subgraph "ProcessorLayer"
        CollidableProc["CollidableProcessor"]
        SimUpdateProc["SimUpdateProcessor"]
        DebugProc["DebugRenderProcessor"]
    end
    
    subgraph "BepuPhysicsSpace"
        BepuSim["BepuSimulation"]
        Simulation["Simulation"]
    end
    
    Entity --> BodyComp
    Entity --> StaticComp
    Entity --> SimUpdateComp
    
    EntityManager --> CollidableProc
    EntityManager --> SimUpdateProc
    EntityManager --> DebugProc
    
    BodyComp --> CollidableProc
    StaticComp --> CollidableProc
    SimUpdateComp --> SimUpdateProc
    
    CollidableProc --> BepuSim
    SimUpdateProc --> BepuSim
    DebugProc --> CollidableProc
    
    BepuSim --> Simulation
```
*Figure 1: Component and Processor Architecture mapping Stride entities to BepuPhysics simulation nodes.*

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:29-31](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Debug/DebugRenderProcessor.cs:17-27]()

---

## Container Components

### CollidableComponent
The base class for all components that can collide (`CollidableComponent`). It manages material properties like `FrictionCoefficient`, `SpringFrequency`, and `SpringDampingRatio` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:109-148](). It also holds the `ICollider` definition [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:79]().

### BodyComponent
Represents a dynamic or kinematic physics body (`BodyComponent`).
- **Kinematic**: When true, the body is not affected by forces but pushes others [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:50-67]().
- **InterpolationMode**: Controls transform smoothing between physics ticks [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:114-125]().
- **SleepThreshold**: Controls when a body goes to sleep to save CPU [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:132-149]().

### CharacterComponent
A specialized `BodyComponent` implementing `ISimulationUpdate` and `IContactHandler` for player/NPC movement [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:20]().
- **GroundTest**: Uses contact data to determine if the character is supported by a surface [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:143-163]().
- **SimulationUpdate**: Automatically applies movement velocity and jumps during the physics tick [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:84-101]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:17-25](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:20-45]()

---

## Collider Shapes and ShapeCacheSystem

Stride defines colliders through the `ICollider` interface. The `ShapeCacheSystem` manages the underlying Bepu shapes and mesh data to avoid redundant computations.

### Collider Types
- **Primitive Colliders**: `BoxCollider`, `SphereCollider`, `CapsuleCollider`, `CylinderCollider` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/CylinderCollider.cs:14](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/SphereCollider.cs:14]().
- **CompoundCollider**: Combines multiple child colliders into one [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/CompoundCollider.cs:21]().
- **ConvexHullCollider**: Uses `DecomposedHulls` to represent complex convex shapes [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/ConvexHullCollider.cs:17]().
- **MeshCollider**: Uses a Stride `Model` to create a complex concave mesh shape [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/ShapeCacheSystem.cs:140]().

### ShapeCacheSystem Implementation
This system caches mesh data and Bepu `Shape` indices. It provides methods to extract triangles from Stride models for use in the simulation [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/ShapeCacheSystem.cs:140-161]().

```mermaid
graph LR
    subgraph "ShapeCacheSystemSpace"
        CacheMap["_bepuMeshCache"]
        HullMap["_hullShapeData"]
    end
    
    Model["Stride.Rendering.Model"] --> CacheMap
    Hulls["DecomposedHulls"] --> HullMap
    
    CacheMap --> BepuMesh["BepuPhysics.Collidables.Mesh"]
    HullMap --> BasicMesh["BasicMeshBuffers"]
```
*Figure 2: ShapeCacheSystem mapping Stride rendering models and hulls to Bepu geometry buffers.*

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/ShapeCacheSystem.cs:19-40](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/CompoundCollider.cs:68-103](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Definitions/Colliders/ConvexHullCollider.cs:17-85]()

---

## ISimulationUpdate System

The `ISimulationUpdate` interface enables components to receive callbacks synchronized with the physics simulation stepping, rather than the standard frame update.

### Interface Callbacks
| Method | Timing |
|--------|--------|
| `SimulationUpdate` | Called immediately before the Bepu simulation ticks [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:84](). |
| `AfterSimulationUpdate` | Called immediately after the Bepu simulation ticks [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:108](). |

### SimUpdateProcessor
This processor manages all `ISimulationUpdate` components. It handles the registration of components into specific `BepuSimulation` instances based on their `SimulationSelector`.

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CharacterComponent.cs:84-122]()

---

## Navigation and Debugging

### Recast Navigation Integration
Stride integrates with DotRecast for navigation. The `StrideGeomProvider` bridges physics/graphics mesh data into a format Recast can use to generate NavMeshes [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Navigation/StrideGeomProvider.cs:10-23]().

### Debug Rendering
The `DebugRenderProcessor` generates wireframe overlays for physics colliders.
- **SynchronizationMode**: Can show shapes at their `Physics` position (from the simulation) or `Entity` position (from the transform) to help debug sync issues [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Debug/DebugRenderProcessor.cs:19-138]().
- **WireFrameRenderObject**: Uses `ShapeCacheSystem` to retrieve mesh buffers for rendering [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Debug/DebugRenderProcessor.cs:160-182]().

```mermaid
sequenceDiagram
    participant Proc as DebugRenderProcessor
    participant Coll as CollidableComponent
    participant Cache as ShapeCacheSystem
    participant Render as SinglePassWireframeRenderFeature

    Proc->>Coll: OnFeaturesUpdated
    Proc->>Cache: BorrowHull / BuildCapsule
    Cache-->>Proc: BasicMeshBuffers
    Proc->>Proc: Create WireFrameRenderObject
    Proc->>Render: Add to VisibilityGroup
```
*Figure 3: Sequence of operations in DebugRenderProcessor during debug mesh generation.*

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Debug/DebugRenderProcessor.cs:89-146](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Systems/ShapeCacheSystem.cs:77-102]()

---

## Component Lifecycle and Re-attachment

When a `CollidableComponent` is modified (e.g., changing the `Collider` or `SimulationSelector`), it must be re-attached to the Bepu simulation.

1. **ReAttach**: Triggered when the `SimulationSelector` changes [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:180]().
2. **TryUpdateFeatures**: Called when the `Collider` is swapped [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:95]().
3. **AttachInner**: The internal method that calls `Simulation.Bodies.Add` or `Simulation.Statics.Add` with the new shape index [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:51-56]().

Sources: [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/CollidableComponent.cs:170-182](), [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/BodyComponent.cs:51-67]()

---

# Page: Legacy Bullet Physics

# Legacy Bullet Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/dep-dxtwrapper.yml
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByCode.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByEditor.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/CollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/Teleport.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastPenetratingDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/ProjectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/UnprojectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncWebApi.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadChildScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/07_Animation/AnimationBasics.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/AudioDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/LoadMusic.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/CharacterMovement.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/11_Navigation/NavigateCharacter.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/Utils/OmniDirectionMovement.cs
- sources/engine/Stride.Assets.Models/Stride.Assets.Models.csproj
- sources/tools/Stride.Importer.3D/Stride.Importer.3D.csproj
- sources/tools/Stride.Importer.Common/Stride.Importer.Common.csproj
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/.gitignore
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/CMakeLists.txt
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/build.ps1
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.h
- sources/tools/Stride.TextureConverter/Backend/TexLibraries/DxtTexLib.cs
- sources/tools/Stride.TextureConverter/Backend/Wrappers/DxtNetWrapper.cs
- sources/tools/Stride.TextureConverter/Stride.TextureConverter.csproj

</details>



## Purpose and Scope

The Legacy Bullet Physics system in Stride provides a full-featured physical simulation backend using the **Bullet Physics** engine via the **BulletSharp** .NET wrapper `[sources/engine/Stride.Physics/Simulation.cs:1-15]()`. It handles rigid body dynamics, character movement controllers, joint constraints, raycasting, and collider shape management within the Stride Entity Component System (ECS).

Sources: `[sources/engine/Stride.Physics/Simulation.cs:1-15]()`

---

## System Architecture

The physics integration bridges Stride ECS components with native BulletSharp structures (`BulletSharp.CollisionObject`, `BulletSharp.RigidBody`, `BulletSharp.KinematicCharacterController`, and `BulletSharp.TypedConstraint`). The global entry point is managed by `Bullet2PhysicsSystem`, which exposes the active `Simulation` world.

**Physics Entity to Code Mapping**
```mermaid
graph TD
    subgraph "Stride ECS Space"
        Entity["Entity"]
        PC["PhysicsComponent"]
        RB["RigidbodyComponent"]
        CC["CharacterComponent"]
        PCC["PhysicsConstraintComponent"]
    end

    subgraph "BulletSharp / Native Space"
        BS_CO["BulletSharp.CollisionObject"]
        BS_RB["BulletSharp.RigidBody"]
        BS_KC["BulletSharp.KinematicCharacterController"]
        BS_IC["BulletSharp.TypedConstraint"]
    end

    PC -- "wraps" --> BS_CO
    RB -- "inherits from" --> PC
    RB -- "manages" --> BS_RB
    CC -- "inherits from" --> PC
    CC -- "manages" --> BS_KC
    PCC -- "builds" --> BS_IC
    
    Entity -- "contains" --> PC
    Entity -- "contains" --> PCC
```
Sources: `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:33-48]()`, `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:14-20]()`, `[sources/engine/Stride.Physics/Elements/CharacterComponent.cs:14-17]()`, `[sources/engine/Stride.Physics/Engine/PhysicsConstraintComponent.cs:12-23]()`

---

## Simulation Lifecycle

The `Simulation` class initializes the Bullet discrete dynamics world, broadphase collision detection algorithms, and contact constraint solvers. The step update is driven by the Entity Component System processors.

### Data Flow: Physics Update Loop
1. **Pre-Step**: Kinematic objects and component transforms are synchronized into Bullet.
2. **Simulation Step**: Bullet evaluates collision detection, narrowphase queries, and impulse resolution.
3. **Motion State Synchronization**: `StrideMotionState` updates Stride's `TransformComponent` matrices for dynamic rigid bodies.
4. **Collision Dispatches**: Events are pushed through channels (`Channel<Collision>`) to notify subscriber scripts.

**Simulation Step Sequence**
```mermaid
sequenceDiagram
    participant PP as PhysicsProcessor
    participant SIM as Simulation
    participant BW as BulletWorld
    participant SMS as StrideMotionState
    participant TC as TransformComponent

    PP->>SIM: Step(deltaTime)
    SIM->>BW: stepSimulation(fixedTimeStep)
    loop Internal Sub-Steps
        BW->>BW: ResolveConstraints()
        BW->>BW: IntegratePositions()
        BW->>SMS: SetWorldTransform(matrix)
        SMS->>TC: UpdateLocalAndWorldMatrix()
    end
    SIM->>PP: DispatchCollisionEvents()
```
Sources: `[sources/engine/Stride.Physics/Simulation.cs:100-160]()`, `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:18-23]()`, `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:40-45]()`

---

## Key Components

### PhysicsComponent
`PhysicsComponent` serves as the abstract base class for all physics entities `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:33-34]()`. It maintains an internal `NativeCollisionObject`, a collection of `ColliderShapes`, and filtering settings via `CollisionGroup` and `CanCollideWith` `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:47-90]()`. It also controls activation state and sleeping thresholds via `CanSleep` and `Enabled` flags `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:115-183]()`.

### RigidbodyComponent
`RigidbodyComponent` inherits from `PhysicsComponent` and manages `InternalRigidBody` instances representing dynamic, kinematic, or static physical bodies `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:16-20]()`. Key configurable properties include:
* **`Mass`**: Sets body mass and calculates local inertia tensors using `ColliderShape.InternalShape.CalculateLocalInertia(value)` `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:73-98]()`.
* **`LinearDamping` & `AngularDamping`**: Controls velocity decay over simulation time `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:150-186]()`.
* **`IsKinematic`**: Toggles whether the rigid body responds exclusively to transform modifications rather than forces `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:53-60]()`.

### CharacterComponent
`CharacterComponent` wraps Bullet's kinematic character controller, exposing gameplay functions like `Jump()` and `Teleport(Vector3)` `[sources/engine/Stride.Physics/Elements/CharacterComponent.cs:16-49]()`. It manages step heights, maximum climbable slopes, and fall speeds `[sources/engine/Stride.Physics/Elements/CharacterComponent.cs:52-120]()`.

Sources: `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:33-183]()`, `[sources/engine/Stride.Physics/Elements/RigidbodyComponent.cs:16-186]()`, `[sources/engine/Stride.Physics/Elements/CharacterComponent.cs:14-212]()`

---

## Physics Constraints

Constraints link two `RigidbodyComponents` or connect a single rigid body to a fixed world point. They are managed by `PhysicsConstraintProcessor` `[sources/engine/Stride.Physics/Engine/PhysicsConstraintProcessor.cs:13]()`.

| Constraint Type | Description | Key Descriptors & Classes |
| :--- | :--- | :--- |
| **Hinge** | Restricts relative rotation to a single rotational axis. | `HingeConstraintDesc` `[sources/engine/Stride.Physics/Constraints/HingeConstraintDesc.cs:14]()` |
| **Slider** | Restricts movement to translation along a defined linear axis. | `SliderConstraintDesc` `[sources/engine/Stride.Physics/Constraints/SliderConstraintDesc.cs:15]()` |
| **Point2Point** | Implements a ball-and-socket joint. | `Point2PointConstraintDesc` |
| **ConeTwist** | Limits rotation inside a conical boundary for ragdoll articulation. | `ConeTwistConstraintDesc` |

`PhysicsConstraintProcessor` evaluates component lifecycle states every frame, invoking `Recreate(PhysicsConstraintComponent, bool)` when targets change or constraints become detached `[sources/engine/Stride.Physics/Engine/PhysicsConstraintProcessor.cs:43-122]()`.

Sources: `[sources/engine/Stride.Physics/Engine/PhysicsConstraintProcessor.cs:13-135]()`, `[sources/engine/Stride.Physics/Constraints/HingeConstraintDesc.cs:14-102]()`, `[sources/engine/Stride.Physics/Constraints/SliderConstraintDesc.cs:14-79]()`

---

## Collider Shapes

Collider shapes define the physical boundaries of components. The shape hierarchy roots from `ColliderShape`, supporting primitive shapes (box, sphere, cylinder, capsule) and complex geometry such as `StaticMeshColliderShape` `[sources/engine/Stride.Physics/Shapes/StaticMeshColliderShape.cs:20]()`.

`StaticMeshColliderShape` builds optimized bounding volume hierarchies (`BulletSharp.BvhTriangleMeshShape`) using shared mesh caches (`MeshSharingCache`) to avoid redundant vertex buffer processing across identical model assets `[sources/engine/Stride.Physics/Shapes/StaticMeshColliderShape.cs:26-53]()`.

Sources: `[sources/engine/Stride.Physics/Shapes/StaticMeshColliderShape.cs:20-76]()`

---

## Navigation and Meshing

Stride integrates physics collision geometry with navigation mesh generation:
* **`NavigationMeshBuilder`**: Extracts vertex and index arrays from `StaticMeshColliderShape` components across the scene.
* **Recast/Detour Integration**: Processes raw mesh geometry via `RecastNavigationMesh` to generate navigable tiles (`NavigationMeshTile`).
* **Dynamic Navigation**: Handled by `DynamicNavigationMeshSystem` for runtime obstacle updates.

Sources: `[sources/engine/Stride.Navigation/NavigationMeshBuilder.cs]()`, `[sources/engine/Stride.Navigation/Processors/RecastNavigationMesh.cs]()`, `[sources/engine/Stride.Navigation/DynamicNavigationMeshSystem.cs]()`

---

## Debugging and Tools

### Physics Debug Rendering
The physics system supports wireframe debug visualization of collision shapes and contact points. Processors interact with simulation debug drawers to render collision volumes inside the Stride GameStudio viewport.

Sources: `[sources/engine/Stride.Physics/Engine/PhysicsComponent.cs:149-150]()`, `[sources/engine/Stride.Physics.Tests/ColliderShapesTest.cs:11-56]()`

---

# Page: Asset Pipeline

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs
- sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs
- sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs
- sources/assets/Stride.AssetCompiler/build/Stride.AssetCompiler.targets
- sources/assets/Stride.Core.Assets.Tests/Compilers/TestUnloadableAssetCompile.cs
- sources/assets/Stride.Core.Assets.Tests/TestBuildManifestSession.cs
- sources/assets/Stride.Core.Assets.Tests/TestCompanionDependencies.cs
- sources/assets/Stride.Core.Assets/AssetBuildManifest.cs
- sources/assets/Stride.Core.Assets/CompanionPackage.cs
- sources/assets/Stride.Core.Assets/Compiler/AssetDependenciesCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/ItemListCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/PackageCompiler.cs
- sources/assets/Stride.Core.Assets/Package.cs
- sources/assets/Stride.Core.Assets/PackageLoadParameters.cs
- sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs
- sources/assets/Stride.Core.Assets/PackageSession.CompanionPackages.cs
- sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs
- sources/assets/Stride.Core.Assets/PackageSession.cs
- sources/core/Stride.Core.Tasks/Program.cs
- sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets
- sources/editor/Stride.Core.Assets.Editor.Tests/TestFixupAssetContextUndoRedo.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/FixupAssetContext.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/SessionViewModel.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets

</details>



The Asset Pipeline in Stride transforms raw game assets (models, textures, shaders, etc.) into optimized, platform-specific formats for runtime use. It bridges development assets and runtime-ready engine data.

## Purpose and Scope

The Asset Pipeline manages asset representation, dependency tracking, incremental compilation, and content conversion. For broader build system details, see [Build System](#5).

Key responsibilities include:
- Managing packages, sessions, and solutions via `PackageSession` [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]().
- Defining assets, metadata, and serialization formats through `Package` [sources/assets/Stride.Core.Assets/Package.cs:48-55]().
- Generating derived asset build manifests (`.sdbuild`) via `AssetBuildManifest` [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]().
- Orchestrating multi-platform compilation via `PackageBuilderApp` [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]().

Sources:
- [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]()
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## Asset Pipeline Architecture

```mermaid
graph TD
    subgraph "Asset Sources"
        CSPROJ["Project.csproj"]
        SDPKG["Package.sdpkg"]
        Assets["AssetFiles"]
    end
    
    subgraph "Core Management"
        PackageSession["PackageSession"]
        PackageContainer["PackageContainer"]
        Package["Package"]
    end
    
    subgraph "Compilation & Build"
        AssetBuildManifest["AssetBuildManifest"]
        PackageBuilderApp["PackageBuilderApp"]
        PackageCompiler["PackageCompiler"]
    end
    
    CSPROJ --> PackageSession
    SDPKG --> PackageSession
    Assets --> PackageSession
    
    PackageSession --> PackageContainer
    PackageContainer --> Package
    PackageSession --> AssetBuildManifest
    AssetBuildManifest --> PackageBuilderApp
    PackageBuilderApp --> PackageCompiler
```

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Session Management | `PackageSession` [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]() | Manages loaded packages, dependencies, and build manifests. |
| Package Container | `PackageContainer` [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]() | Associates packages with solutions or projects. |
| Package Definition | `Package` [sources/assets/Stride.Core.Assets/Package.cs:48-55]() | Defines asset collections, bundles, and metadata. |
| Build Manifest | `AssetBuildManifest` [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]() | Describes project assets, host assemblies, and compiler requirements. |
| Build Application | `PackageBuilderApp` [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]() | Executes packaging, building, and asset upgrading commands. |

Sources:
- [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]()
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## Asset Compilation Process

```mermaid
sequenceDiagram
    participant MSBuild as "MSBuild"
    participant Manifest as "AssetBuildManifest"
    participant BuilderApp as "PackageBuilderApp"
    participant Compiler as "PackageCompiler"
    
    MSBuild->>Manifest: "Generate .sdbuild manifest"
    Manifest->>BuilderApp: "LoadManifestAndPackages"
    BuilderApp->>Compiler: "PrepareBuildSteps"
    Compiler-->>BuilderApp: "ReturnBuildSteps"
    BuilderApp-->>MSBuild: "CompileAssets"
```

Sources:
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## 4.1 Package and Session Management

Stride manages packages and dependency sessions through `PackageSession` and `Package`. Packages define asset namespaces, local folders, root assets, and dependent libraries, serialized via YAML configuration.

For detailed information, see [Package and Session Management](#4.1).

Sources:
- [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]()
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()

## 4.2 Asset Compilation Pipeline

The asset compilation pipeline processes build manifests (`.sdbuild`) and coordinates `PackageBuilder` to generate optimized bundles and cache outputs.

For detailed information, see [Asset Compilation Pipeline](#4.2).

Sources:
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## 4.3 Content Importers and Converters

Stride provides importer toolchains for 3D meshes (via Assimp/MeshConverter), textures, fonts, and shaders, turning raw source files into runtime-ready binary formats.

For detailed information, see [Content Importers and Converters](#4.3).

Sources:
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()

---

# Page: Package and Session Management

# Package and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs
- sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs
- sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs
- sources/assets/Stride.AssetCompiler/build/Stride.AssetCompiler.targets
- sources/assets/Stride.Core.Assets.Tests/Compilers/TestUnloadableAssetCompile.cs
- sources/assets/Stride.Core.Assets.Tests/TestBuildManifestSession.cs
- sources/assets/Stride.Core.Assets.Tests/TestCompanionDependencies.cs
- sources/assets/Stride.Core.Assets.Tests/TestLocalBuildSwitch.cs
- sources/assets/Stride.Core.Assets.Tests/TestPackage.cs
- sources/assets/Stride.Core.Assets/AssetBuildManifest.cs
- sources/assets/Stride.Core.Assets/AssetFileSerializer.cs
- sources/assets/Stride.Core.Assets/CompanionPackage.cs
- sources/assets/Stride.Core.Assets/Compiler/AssetDependenciesCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/ItemListCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/PackageCompiler.cs
- sources/assets/Stride.Core.Assets/Package.cs
- sources/assets/Stride.Core.Assets/PackageLoadParameters.cs
- sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs
- sources/assets/Stride.Core.Assets/PackageSession.CompanionPackages.cs
- sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs
- sources/assets/Stride.Core.Assets/PackageSession.cs
- sources/assets/Stride.Core.Assets/PackageSessionHelper.Solution.cs
- sources/assets/Stride.Core.Assets/Serializers/AssetReferenceSerializer.cs
- sources/assets/Stride.Core.Assets/Serializers/ContentReferenceSerializer.cs
- sources/assets/Stride.Core.Assets/Serializers/IAssetSerializer.cs
- sources/assets/Stride.Core.Assets/Serializers/ReferenceSerializationHelper.cs
- sources/assets/Stride.Core.Assets/Serializers/SourceCodeAssetSerializer.cs
- sources/assets/Stride.Core.Assets/Serializers/UrlReferenceSerializer.cs
- sources/assets/Stride.Core.Assets/Serializers/YamlAssetSerializer.cs
- sources/assets/Stride.Core.Assets/VSProjectHelper.cs
- sources/assets/Stride.Core.Assets/Yaml/AttachedYamlAssetMetadata.cs
- sources/core/Stride.Core.Design.Tests/TestPackageVersion.cs
- sources/core/Stride.Core.Design.Tests/TestSolutionSerialization.cs
- sources/core/Stride.Core.Design/PackageVersion.cs
- sources/core/Stride.Core.Design/Solutions/KnownProjectTypeGuid.cs
- sources/core/Stride.Core.Design/Solutions/Solution.cs
- sources/core/Stride.Core.Design/Solutions/SolutionSerialization.cs
- sources/core/Stride.Core.Tasks/Program.cs
- sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets
- sources/editor/Stride.Core.Assets.Editor.Tests/TestFixupAssetContextUndoRedo.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Components/Properties/PropertiesViewModel.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Services/AssetsPlugin.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Services/IAssetsPluginService.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Services/IEditorDialogService.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/View/EditorDialogService.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/FixupAssetContext.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/SessionViewModel.cs
- sources/editor/Stride.GameStudio/View/GameStudioWindow.xaml.cs
- sources/launcher/Stride.Launcher.Tests/ProjectVersionReaderTests.cs
- sources/launcher/Stride.Launcher.Tests/RecentProjectTests.cs
- sources/presentation/Stride.Core.Presentation.Wpf.Tests/TestWindowsManager.cs
- sources/presentation/Stride.Core.Presentation.Wpf/Interop/NativeHelper.cs
- sources/presentation/Stride.Core.Presentation.Wpf/Windows/WindowManager.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets
- sources/shared/Stride.NuGetResolver/DotNetHostSelector.cs
- sources/shared/Stride.NuGetResolver/ProjectVersionReader.cs
- sources/tools/Stride.VisualStudio.Package/StrideVersionResolver.cs

</details>



## Purpose and Scope

This document describes Stride's package system, session management, dependency resolution via MSBuild and build manifests (`.sdbuild`), YAML asset serialization, and automated package/code upgrader workflows. Packages serve as the primary units for organizing game assets, metadata, compilation outputs, and dependencies. The `PackageSession` class coordinates project solutions, MSBuild integration, and asset lifecycles, while Roslyn-driven upgraders handle automated source migrations across engine version boundaries.

---

## Package System Architecture

### Overview and States

The Stride package system (`Stride.Core.Assets`) provides a hierarchical organization model for game content and code projects. Packages are represented by the `Package` class, which tracks its lifecycle progression via the `PackageState` enum [sources/assets/Stride.Core.Assets/Package.cs:20-43]().

| State | Description |
|-------|-------------|
| `Raw` | Package has been deserialized; references and assets are not yet ready. |
| `DependenciesReady` | All package and project dependencies have been resolved. |
| `UpgradeFailed` | Package upgrade failed (either due to an error or denial by the user). |
| `AssetsReady` | Assembly references and assets have all been fully loaded. |

**Sources**: [sources/assets/Stride.Core.Assets/Package.cs:20-55]()

### Code Entity Space: Package Structure

The following diagram maps the logical package hierarchy to code entities within `Stride.Core.Assets`.

```mermaid
graph TD
    subgraph "Stride.Core.Assets"
        Pkg["Package Sources/Files (Package.cs)"]
        PkgMeta["PackageMeta (Package.cs)"]
        AssetColl["PackageAssetCollection (Package.cs)"]
        AssetItm["AssetItem (Package.cs)"]
        PkgCont["PackageContainer (PackageSession.cs)"]
        SolProj["SolutionProject (PackageSession.cs)"]
    end

    Pkg -->|"Meta"| PkgMeta
    Pkg -->|"Assets"| AssetColl
    AssetColl -->|"Contains"| AssetItm
    Pkg -->|"Container"| PkgCont
    PkgCont <|-- SolProj

    style Pkg stroke-width:2px
    style AssetItm stroke-width:2px
```

**Sources**: [sources/assets/Stride.Core.Assets/Package.cs:54-187](), [sources/assets/Stride.Core.Assets/PackageSession.cs:26-32]()

---

## PackageSession and Solution Management

### Responsibilities of `PackageSession`

The `PackageSession` class manages the aggregate state of a game project, bridging asset containers, solution files, and MSBuild projects using helper utilities like `VSProjectHelper`.

- **Lifecycle Coordination**: Orchestrates package loading, dependency traversal, and state transitions from `Raw` to `AssetsReady` [sources/assets/Stride.Core.Assets/Package.cs:20-43]().
- **Caching**: Employs internal caches such as `projectLoadCache` and `processingProjects` to avoid redundant MSBuild evaluation and infinite recursion [sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs:17-19]().
- **Solution Persistence**: Reads and writes solution files (`.sln`, `.slnx`) using `SolutionSerialization` [sources/core/Stride.Core.Design/Solutions/SolutionSerialization.cs:11-36]().

### MSBuild Integration and Project Helpers

Through `VSProjectHelper`, the session evaluates project properties, determines project types (`ProjectType.Executable` vs `Library`), retrieves target paths, and manages asynchronous builds via `CancellableAsyncBuild` and `BuildManager` [sources/assets/Stride.Core.Assets/VSProjectHelper.cs:27-138]().

**Sources**: [sources/assets/Stride.Core.Assets/PackageSession.cs:26-32](), [sources/assets/Stride.Core.Assets/VSProjectHelper.cs:27-169]()

---

## Dependency Management and Resolution

### Dependency Resolution Workflow

The session resolves project-to-project and package references recursively. When loading a package container, `PackageSession` inspects MSBuild project references (`ProjectReference`) and NuGet package references (`PackageReference`), as well as processing derived build manifests (`.sdbuild`) via `LoadFromBuildManifest` [sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs:85-117](), [sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs:27-88]().

```mermaid
sequenceDiagram
    participant PS as PackageSession
    participant MSB as Microsoft.Build.Evaluation.Project
    participant AR as AssetRegistry

    PS->>MSB: LoadOrGetCachedProject(projectPath)
    MSB-->>PS: MSBuild Project Model
    PS->>PS: Extract PackageReferences & ProjectReferences
    loop For each ProjectReference
        PS->>PS: PreLoadPackageDependencies (Recursive)
    end
    loop For each PackageReference
        PS->>AR: GetPackageUpgrader(dependencyName)
        AR-->>PS: PackageUpgrader
        PS->>PS: DetectPendingCodeUpgrades
    end
```

**Sources**: [sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs:17-138](), [sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs:27-106]()

### Build Manifest Chaining (`.sdbuild`)

During builds, projects emit asset-build manifests (`.sdbuild`) into their `obj/` directories via `Stride.AssetBuildManifest.targets` [sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets:8-34](). `PackageSession.LoadFromBuildManifest` parses these files to reconstruct project packages, host assemblies, and asset closures without requiring full MSBuild evaluation in lightweight or packaged contexts [sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs:27-88]().

**Sources**: [sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets:8-34](), [sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs:27-120]()

---

## Package Upgraders and Symbol-Driven Code Upgrades

### Package Upgrader Architecture

When projects reference older Stride package versions, the asset pipeline detects pending upgrades via `DetectPendingCodeUpgrades` and invokes package upgraders [sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs:87-136](). Upgraders perform two primary actions:
1. **Package Version Upgrades**: Rewriting `Stride.*` `PackageReference` version strings in `.csproj` files.
2. **Source Code Migrations**: Utilizing a Roslyn-based semantic rewrite engine (`SymbolRewriteEngine`) to automatically refactor user C# code when engine APIs change across major/minor releases.

### Code Entity Space: Upgrader and Rewriter Pipeline

```mermaid
graph LR
    subgraph "Stride.Assets"
        Upgrader["StridePackageUpgrader"]
        Registry["UpgradeRegistry"]
        CodeUps["CodeUpgrades Factory"]
        Engine["SymbolRewriteEngine"]
    end

    subgraph "Microsoft.CodeAnalysis"
        Comp["Compilation"]
        Finder["SymbolFinder.FindReferencesAsync"]
        Editor["DocumentEditor"]
    end

    Upgrader -->|"DeclareUpgrades"| Registry
    Registry --> CodeUps
    CodeUps --> Engine
    Engine --> Comp
    Engine --> Finder
    Finder --> Editor
```

**Sources**: [sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs:110-142]()

---

## Asset Organization, Persistence, and Namespacing

### Asset Namespaces

Packages support asset namespacing (`AssetNamespace`). Unqualified asset URLs are automatically qualified under the package's namespace root (e.g., `/Namespace/AssetName`) using `PackageContainer.Qualify` and `PackageContainer.Unqualify` [sources/assets/Stride.Core.Assets/PackageSession.cs:32-65]().

### Saving and Deletion Mechanics

When saving packages through `PackageContainer.Save`:
1. **Path Normalization**: `PackageAnalysis` converts paths to relative formats (`UPathType.Relative`) [sources/assets/Stride.Core.Assets/PackageSession.cs:90-97]().
2. **Asset Serialization**: Dirty assets are serialized via YAML backends (`SaveSingleAsset_NoUpdateSourceFolder`) [sources/assets/Stride.Core.Assets/PackageSession.cs:154-162]().
3. **Obsolete File Cleanup**: When assets are moved or renamed, previous file paths are tracked in `FilesToDelete` and purged from disk, with snapshots registered for undo/backup support [sources/assets/Stride.Core.Assets/PackageSession.cs:107-148]().

**Sources**: [sources/assets/Stride.Core.Assets/Package.cs:54-187](), [sources/assets/Stride.Core.Assets/PackageSession.cs:78-148]()

---

# Page: Asset Compilation Pipeline

# Asset Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .github/workflows/nightly.yml
- sources/assets/Stride.AssetCompiler/CompilerCrashCapture.cs
- sources/assets/Stride.AssetCompiler/PackageBuilder.cs
- sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs
- sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs
- sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs
- sources/assets/Stride.AssetCompiler/build/Stride.AssetCompiler.targets
- sources/assets/Stride.Core.Assets.Tests/Compilers/TestUnloadableAssetCompile.cs
- sources/assets/Stride.Core.Assets.Tests/TestAssetInheritance.cs
- sources/assets/Stride.Core.Assets.Tests/TestBuildManifestSession.cs
- sources/assets/Stride.Core.Assets.Tests/TestCompanionDependencies.cs
- sources/assets/Stride.Core.Assets/AssetBuildManifest.cs
- sources/assets/Stride.Core.Assets/CompanionPackage.cs
- sources/assets/Stride.Core.Assets/Compiler/AssetDependenciesCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/ItemListCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/PackageCompiler.cs
- sources/assets/Stride.Core.Assets/Package.cs
- sources/assets/Stride.Core.Assets/PackageLoadParameters.cs
- sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs
- sources/assets/Stride.Core.Assets/PackageSession.CompanionPackages.cs
- sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs
- sources/assets/Stride.Core.Assets/PackageSession.cs
- sources/assets/Stride.Core.Assets/Yaml/AssetObjectSerializerBackend.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/BuildStepLogger.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/Builder.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/BuilderContext.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/CommandBuildStep.cs
- sources/core/Stride.Core.IO/IVirtualFileProvider.cs
- sources/core/Stride.Core.IO/NamespaceDoc.cs
- sources/core/Stride.Core.Serialization/IO/DatabaseFileProvider.cs
- sources/core/Stride.Core.Serialization/Storage/FileOdbBackend.cs
- sources/core/Stride.Core.Serialization/Storage/IOdbBackend.cs
- sources/core/Stride.Core.Serialization/Storage/ObjectDatabase.cs
- sources/core/Stride.Core.Tasks/Program.cs
- sources/core/Stride.Core.Tests/IO/DatabaseFileProviderTests.cs
- sources/core/Stride.Core.Tests/TestContentManager.cs
- sources/core/Stride.Core/Collections/PoolListStruct.cs
- sources/core/Stride.Core/Threading/ConcurrentCollector.cs
- sources/core/Stride.Core/Threading/PooledAttribute.cs
- sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets
- sources/crashreport/Stride.CrashReport.TestProbe/Program.cs
- sources/crashreport/Stride.CrashReport.TestProbe/Stride.CrashReport.TestProbe.csproj
- sources/crashreport/Stride.CrashReport.Tests/CrashCaptureTests.cs
- sources/crashreport/Stride.CrashReport.Tests/ReporterStoreTests.cs
- sources/crashreport/Stride.CrashReport/CrashPolicy.cs
- sources/crashreport/Stride.CrashReport/CrashReportAnonymizer.cs
- sources/crashreport/Stride.CrashReport/CrashReportData.cs
- sources/crashreport/Stride.CrashReport/CrashReportSender.cs
- sources/crashreport/Stride.CrashReport/CrashReportText.cs
- sources/crashreport/Stride.CrashReport/CrashSignature.cs
- sources/crashreport/Stride.CrashReport/CrashStore.cs
- sources/crashreport/Stride.CrashReport/DumpStackWalk.cs
- sources/crashreport/Stride.CrashReport/MinidumpReader.cs
- sources/crashreport/Stride.CrashReport/MinidumpWriter.cs
- sources/crashreport/Stride.CrashReport/Native/StrideCrash.cpp
- sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs
- sources/crashreport/Stride.CrashReport/NativeInvoke.cs
- sources/crashreport/Stride.CrashReport/StoredCrash.cs
- sources/crashreport/Stride.CrashReport/Stride.CrashReport.csproj
- sources/crashreport/Stride.CrashReport/ThreadSnapshot.cs
- sources/crashreport/Stride.CrashReporter/App.axaml
- sources/crashreport/Stride.CrashReporter/App.axaml.cs
- sources/crashreport/Stride.CrashReporter/Assets/CrashReportImage.png
- sources/crashreport/Stride.CrashReporter/CrashGroupViewModel.cs
- sources/crashreport/Stride.CrashReporter/CrashReporterViewModel.cs
- sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml
- sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml.cs
- sources/crashreport/Stride.CrashReporter/CrashSession.cs
- sources/crashreport/Stride.CrashReporter/Mvvm.cs
- sources/crashreport/Stride.CrashReporter/NativeCapture.cs
- sources/crashreport/Stride.CrashReporter/Program.cs
- sources/crashreport/Stride.CrashReporter/Stride.CrashReporter.csproj
- sources/crashreport/StrideCrashReporterVersion.props
- sources/editor/Stride.Core.Assets.Editor.Tests/TestFixupAssetContextUndoRedo.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/FixupAssetContext.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/SessionViewModel.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets
- sources/shared/NativeCrashHandler.cs

</details>



This page details Stride's asset compilation pipeline architecture, covering `PackageBuilder`, session loading from `.sdbuild` manifests, build engine orchestration, bundle packing, and compiler crash capture mechanisms.

For information on package format and session management, see [Package and Session Management](#4.1). For MSBuild integration and build properties, see [Build Configuration and Targets](#5.1).

---

## Architecture and `PackageBuilder`

The compilation pipeline is managed by the `PackageBuilder` class located in `sources/assets/Stride.AssetCompiler/PackageBuilder.cs` [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:27-30](), entry-pointed by `PackageBuilderApp` in `sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs` [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-55](). It handles master execution or slave worker distribution based on `PackageBuilderOptions` [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:43-54]().

### Compiler Code Entity Architecture

The following diagram maps high-level compilation concepts to their concrete C# classes and file locations across the codebase, bridging natural language system components to code entities.

```mermaid
graph TB
    subgraph "Stride.AssetCompiler Namespace"
        PBApp["PackageBuilderApp sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31"]
        PBOpts["PackageBuilderOptions sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs"]
        PB["PackageBuilder sources/assets/Stride.AssetCompiler/PackageBuilder.cs:29"]
        PackHelper["PackAssets sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:18"]
    end
    
    subgraph "Stride.Core.Assets Namespace"
        PS["PackageSession sources/core/Stride.Core.Assets/PackageSession.BuildManifest.cs:19"]
        ABM["AssetBuildManifest sources/core/Stride.Core.Assets/AssetBuildManifest.cs:14"]
    end

    PBApp -->|parses args into| PBOpts
    PBApp -->|invokes Build| PB
    PB -->|LoadFromBuildManifest| PS
    PS -->|deserializes YAML| ABM
    PB -->|packs assets via| PackHelper
```
**Sources:** [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:27-57](), [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-55](), [sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs](), [sources/core/Stride.Core.Assets/PackageSession.BuildManifest.cs:19-28](), [sources/core/Stride.Core.Assets/AssetBuildManifest.cs](), [sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:18-21]()

---

## Build Manifests and Session Loading

Asset compilation is driven by `.sdbuild` build manifests generated by MSBuild during project build phases [sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets:3-6](). 

### Manifest Generation and Deserialization

MSBuild evaluates project references, asset files, and NuGet lock files (`project.assets.json`), writing an `AssetBuildManifest` structure to the intermediate output directory (`obj/`) [sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets:30-32](). 

The `PackageSession.LoadFromBuildManifest` method parses this manifest chain recursively:
1. Reads the root `.sdbuild` manifest file using the YAML serializer [sources/core/Stride.Core.Assets/PackageSession.BuildManifest.cs:46-64]().
2. Collects referenced manifests and populates asset assemblies [sources/core/Stride.Core.Assets/PackageSession.BuildManifest.cs:65-86]().
3. Resolves NuGet package dependencies directly from lock files without invoking MSBuild [sources/core/Stride.Core.Assets/PackageSession.BuildManifest.cs:88-104]().

### Build Manifest Data Flow

```mermaid
sequenceDiagram
    participant MSBuild as Stride.AssetBuildManifest.targets
    participant Manifest as .sdbuild File
    participant Session as PackageSession.LoadFromBuildManifest
    participant PB as PackageBuilder

    MSBuild->>Manifest: StrideWriteAssetBuildManifest task writes YAML
    Manifest->>Session: YamlSerializer.Load<AssetBuildManifest>(rootManifestFile)
    Session->>Session: Traverse ReferencedManifests queue
    Session->>Session: LoadPackageDependenciesFromLockFile NuGet closure
    Session-->>PB: Populated PackageSession root package
    PB->>PB: AssetReplacementAnalysis and GameSettings init
```
**Sources:** [sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets:3-118](), [sources/core/Stride.Core.Assets/AssetBuildManifest.cs](), [sources/core/Stride.Core.Assets/PackageSession.BuildManifest.cs:27-123](), [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:79-138]()

---

## Build Engine and Workflow Execution

Once the `PackageSession` and root `Package` are loaded, `PackageBuilder.BuildMaster()` configures the compilation context and invokes the build engine [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:59-148]().

### Key Execution Steps
1. **Cache Redirection**: `VirtualFileSystem.ApplicationCache` is redirected to `build/cache` to isolate shader and intermediate caches per project [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:105-106]().
2. **Asset Replacement Analysis**: `AssetReplacementAnalysis.TryCollect` and `Substitute` evaluate replaced assets so id- and URL-based resolution use replacement content [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:108-113]().
3. **Game Settings Setup**: Retrieves or generates a default `GameSettingsAsset` [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:115-121]().
4. **Context Construction**: Populates an `AssetCompilerContext` with platform targets, build configurations, command line properties, and game settings [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:123-138]().
5. **Compilation Preparation**: Instantiates a `PackageCompiler` with a `RootPackageAssetEnumerator` and prepares build nodes (`BuildAssetNode.VisitRuntimeTypes`) [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:140-147]().

**Sources:** [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:59-148]()

---

## Bundle Packing and Output Generation

Compiled assets are packed into bundle files or output directories via helper utilities such as `PackAssets` [sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:18-21]().

### Resource and Asset Copying
`PackAssetsHelper.Run` performs the following operations:
- Loads the package with project compilation and temporary asset loading disabled [sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:22-27]().
- Copies resource folders recursively while ignoring excluded file patterns using Microsoft FileSystem Globbing [sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:45-63]().
- Enumerates asset files, rewrites content paths in YAML serialization streams (`!file` tags) to absolute paths or resources, and registers generated items [sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:100-142]().

**Sources:** [sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs:18-142]()

---

## Compiler Crash Capture and Diagnostics

To diagnose compiler failures reliably across master and slave processes, Stride implements robust crash capture mechanisms [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:149-152](), [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:82-90]().

### Crash Handling Architecture
- **Unhandled Exceptions**: `AppDomain.CurrentDomain.UnhandledException` captures unhandled exceptions on worker threads, snapshots thread state via `ThreadSnapshot.CaptureAtCurrentThread`, and invokes `CompilerCrashCapture.CaptureTopLevel` [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:79-86]().
- **Slave Isolation**: Slave compiler processes write minidumps and crash reports into a shared run directory (`CrashRunDirectory`) specified in `PackageBuilderOptions` [sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs:37-38](), which the master process collects [sources/assets/Stride.AssetCompiler/PackageBuilder.cs:149-152]().
- **Native Crash Capture**: On Windows, `NativeCrashReporting.Install` arms a record-only vectored exception handler via `Stride.NativeCrashHandler` to record native access violations in external libraries or GPU drivers [sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:30-63]().

### Crash Capture Code Entity Architecture

```mermaid
graph TB
    subgraph "Stride.AssetCompiler Namespace"
        CCC["CompilerCrashCapture sources/assets/Stride.AssetCompiler/CompilerCrashCapture.cs:24"]
        PBApp["PackageBuilderApp sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:79"]
    end

    subgraph "Stride.CrashReport Namespace"
        NCR["NativeCrashReporting sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:20"]
        CRS["CrashReportSender sources/crashreport/Stride.CrashReport/CrashReportSender.cs:13"]
        CS["CrashStore sources/crashreport/Stride.CrashReport/CrashStore.cs"]
    end

    PBApp -->|reports unhandled to| CCC
    CCC -->|stores dumps in| CS
    NCR -->|captures native faults via| CS
    CRS -->|submits reports to Sentry| CS
```
**Sources:** [sources/assets/Stride.AssetCompiler/CompilerCrashCapture.cs:24-58](), [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:79-90](), [sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:20-63](), [sources/crashreport/Stride.CrashReport/CrashReportSender.cs:13-37](), [sources/crashreport/Stride.CrashReport/CrashStore.cs]()

---

# Page: Content Importers and Converters

# Content Importers and Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/dep-dxtwrapper.yml
- sources/engine/Stride.Assets.Models/ImportModelCommand.Animation.cs
- sources/engine/Stride.Assets.Models/ImportModelCommand.Model.cs
- sources/engine/Stride.Assets.Models/ImportModelCommand.cs
- sources/engine/Stride.Assets.Models/ImportThreeDCommand.cs
- sources/engine/Stride.Assets.Models/ModelAsset.cs
- sources/engine/Stride.Assets.Models/ModelAssetCompiler.cs
- sources/engine/Stride.Assets.Models/ModelAssetImporter.cs
- sources/engine/Stride.Assets.Models/Stride.Assets.Models.csproj
- sources/engine/Stride.Assets.Tests/TestMorphImport.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/BitmapImporter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/BitmapUtils.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/CharacterRegionTypeConverter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/FontNotFoundException.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/Glyph.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/GlyphCropper.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/GlyphPacker.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/OfflineRasterizedFontCompiler.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/OfflineRasterizedSpriteFontWriter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontCompiler.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs
- sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontWriter.cs
- sources/tools/Stride.Importer.3D/MeshConverter.cs
- sources/tools/Stride.Importer.3D/MorphFrameGenerator.cs
- sources/tools/Stride.Importer.3D/Stride.Importer.3D.csproj
- sources/tools/Stride.Importer.Common/EntityInfo.cs
- sources/tools/Stride.Importer.Common/Stride.Importer.Common.csproj
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/.gitignore
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/CMakeLists.txt
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/build.ps1
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp
- sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.h
- sources/tools/Stride.TextureConverter/Backend/TexLibraries/DxtTexLib.cs
- sources/tools/Stride.TextureConverter/Backend/Wrappers/DxtNetWrapper.cs
- sources/tools/Stride.TextureConverter/Stride.TextureConverter.csproj

</details>



This page details the implementation and architecture of Stride's asset import and conversion pipelines. It covers 3D model parsing via Assimp (`Stride.Importer.3D`), the multi-library texture conversion toolchain backed by DirectXTex and ImageSharp (`Stride.TextureConverter`), and sprite font compilation leveraging FreeType and `stride_msdfgen`.

---

## 1. 3D Model Import and Assimp Integration

Stride imports 3D models, meshes, skins, skeletons, and animations using the Open Asset Import Library (Assimp) exposed via `Silk.NET.Assimp`. The primary orchestration class for 3D model processing is `MeshConverter` (`[sources/tools/Stride.Importer.3D/MeshConverter.cs:29-30]()`).

### Native Library Loading and Initialization
`MeshConverter` statically inspects the running platform (`[sources/tools/Stride.Importer.3D/MeshConverter.cs:31-37]()`) to preload the correct native Assimp binaries (`Assimp64.dll` on Windows, `libassimp` on Linux/macOS). On non-Windows platforms, it queries `NativeLibraryHelper` to locate the highest-version shared object and constructs the Assimp API context explicitly (`[sources/tools/Stride.Importer.3D/MeshConverter.cs:55-68]()`).

### Core Extraction Pipeline and Model Compilation
The conversion pipeline parses raw assets into Stride-native structures through several entry points:
* `ExtractEntity(...)`: Extracts materials, meshes, node hierarchies, animations, and optional texture dependencies (`[sources/tools/Stride.Importer.3D/MeshConverter.cs:93-154]()`).
* `Convert(...)`: Processes a model scene into a Stride `Model` object (`[sources/tools/Stride.Importer.3D/MeshConverter.cs:163-169]()`).
* `ModelAssetImporter`: Coordinates the high-level asset import workflow, producing `ModelAsset`, `SkeletonAsset`, `AnimationAsset`, and associated `MaterialAsset` entries (`[sources/engine/Stride.Assets.Models/ModelAssetImporter.cs:24-127]()`).
* `ModelAssetCompiler`: Prepares build steps and sets up `ImportModelCommand` instances during content compilation (`[sources/engine/Stride.Assets.Models/ModelAssetCompiler.cs:16-89]()`).

```mermaid
graph TD
    InputFile["Input File (.fbx, .gltf, .obj)"] --> MeshConverterClass["MeshConverter.ExtractEntity"]
    MeshConverterClass --> SilkScene["Silk.NET.Assimp.Scene"]
    SilkScene --> ExtMat["ExtractMaterials"]
    SilkScene --> ExtModel["ExtractModels (Meshes)"]
    SilkScene --> ExtNode["ExtractNodeHierarchy"]
    SilkScene --> ExtAnim["ExtractAnimations"]
    ExtMat --> ModelInfo["EntityInfo"]
    ExtModel --> ModelInfo
    ExtNode --> ModelInfo
    ExtAnim --> ModelInfo
    ModelInfo --> ModelAssetImp["ModelAssetImporter"]
    ModelAssetImp --> Compiler["ModelAssetCompiler"]
    Compiler --> Cmd["ImportModelCommand"]
```
*Bridging Natural Language Space to Code Entity Space for 3D Model Import.*  
Sources: `[sources/tools/Stride.Importer.3D/MeshConverter.cs:29-169]`, `[sources/engine/Stride.Assets.Models/ModelAssetImporter.cs:24-127]`, `[sources/engine/Stride.Assets.Models/ModelAssetCompiler.cs:16-89]()`.

---

## 2. Texture Conversion Toolchain (`Stride.TextureConverter`)

Texture processing, resizing, format conversion, compression, and mipmap generation are managed by `Stride.TextureConverter`. The central driver coordinates a modular collection of image processing libraries implementing `ITexLibrary`.

### Texture Library Architecture
The toolchain registers specialized backend libraries (`[sources/tools/Stride.TextureConverter/Backend/TexLibraries/DxtTexLib.cs:43-164]()`):
* `DxtTexLib`: Handles DXT1–5, BC6H, BC7 compression/decompression and DDS file I/O via DirectXTex.
* `ImageSharpTexLib`: Manages common uncompressed bitmap formats (PNG, JPEG, BMP, TGA) using `SixLabors.ImageSharp`.
* `AstcTexLib`: Compresses and decompresses ASTC LDR texture blocks via `astcenc`.
* Additional helper libraries handle native Stride texture containers, color keying, atlases, and texture arrays.

```mermaid
graph TD
    Tool["TextureTool (Frontend)"] --> DxtLib["DxtTexLib"]
    Tool --> ImgSharp["ImageSharpTexLib"]
    Tool --> Astc["AstcTexLib"]
    Tool --> Other["StrideTexLibrary / Atlas / Array"]
    DxtLib --> NativeWrapper["stride_directxtex Native Wrapper"]
    Astc --> AstcEnc["astcenc Native Library"]
```
*Bridging Natural Language Space to Code Entity Space for Texture Conversion.*  
Sources: `[sources/tools/Stride.TextureConverter/Backend/TexLibraries/DxtTexLib.cs:43-164]`, `[sources/tools/Stride.TextureConverter/Stride.TextureConverter.csproj:1-29]()`.

### DirectXTex Native Interop (`stride_directxtex`)
Performance-critical texture operations and block compressions are delegated to Microsoft's `DirectXTex` library, wrapped in a thin C++ shared library (`stride_directxtex`) (`[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/CMakeLists.txt:1-40]()`). 

The wrapper exposes a clean C interface (`dxt_wrapper.cpp`, `dxt_wrapper.h`) wrapping `DirectX::ScratchImage` handles (`[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp:10-50]()`):
* `dxtLoadDDS(...)`, `dxtLoadTGA(...)`: Load image files into scratch image sets (`[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp:64-78]()`).
* `dxtCompress(...)`: Compresses uncompressed texture formats into BC/DXT formats (`[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp:112-119]()`).
* `dxtGenerateMips(...)`: Generates full mipmap chains with filtering options (`[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp:149-157]()`).

Sources: `[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/dxt_wrapper.cpp:1-169]`, `[sources/tools/Stride.TextureConverter.Wrappers/DxtWrapper/CMakeLists.txt:1-40]()`.

---

## 3. Font and Sprite-Font Compilation

Stride compiles fonts into optimized sprite-font assets via FreeType bindings and font provider classes, supporting both rasterized bitmaps and Signed Distance Field (SDF) generation.

### Font Importers and MSDF Generation
The `SignedDistanceFieldFontImporter` class implements `IFontImporter` to parse font files using FreeType and generate high-quality vector-based distance fields via `stride_msdfgen` (`[sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs:18-117]()`).

```mermaid
graph TD
    Options["SpriteFontAsset Options"] --> Importer["SignedDistanceFieldFontImporter.Import"]
    Importer --> FreeTypeInit["FreeTypeNative.FT_Init_FreeType"]
    Importer --> MsdfContext["MsdfgenNative.msdfgenContextCreate"]
    MsdfContext --> LoadFont["MsdfgenNative.msdfgenLoadFont"]
    LoadFont --> Glyphs["ImportGlyph Loop"]
    Glyphs --> MsdfGenGlyph["MsdfgenNative.msdfgenGenerateGlyph"]
    MsdfGenGlyph --> Bitmap["Image<Rgba32> Generation"]
```
Sources: `[sources/engine/Stride.Assets/SpriteFont/Compiler/SignedDistanceFieldFontImporter.cs:18-157]()`.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/Directory.Build.props
- sources/Directory.Packages.props
- sources/assets/Stride.Core.Assets.Quantum/Stride.Core.Assets.Quantum.csproj
- sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj
- sources/core/Stride.Core.CompilerServices.Tests/Stride.Core.CompilerServices.Tests.csproj
- sources/core/Stride.Core.Design/Stride.Core.Design.csproj
- sources/core/Stride.Core.Serialization/Serialization/AttachedReferenceManager.cs
- sources/core/Stride.Core.Tasks/Stride.Core.Tasks.csproj
- sources/core/Stride.Core/PlatformFolders.cs
- sources/core/Stride.Core/Reflection/ModuleRuntimeHelpers.cs
- sources/core/Stride.Core/Reflection/ObjectFactoryRegistry.cs
- sources/core/Stride.Core/build/Stride.Core.NativeLibraries.targets
- sources/engine/Stride.Assets.Tests/TestSceneUpgrader.cs
- sources/engine/Stride.Assets/Stride.Assets.csproj
- sources/engine/Stride.Engine/Engine/SceneInstance.cs
- sources/engine/Stride.Graphics/SilkNetResolverFix.cs
- sources/engine/Stride.Graphics/build/Stride.Graphics.targets
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Frameworks.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Frameworks.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Graphics.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Graphics.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.GraphicsApi.InnerBuild.targets
- sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj
- sources/tools/Stride.PackageInstall/Program.cs
- sources/tools/Stride.PackageInstall/Stride.PackageInstall.csproj
- sources/tools/Stride.VisualStudio.Commands.Interfaces/Stride.VisualStudio.Commands.Interfaces.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.nuspec
- sources/tools/Stride.VisualStudio.PackageInstall/Program.cs
- sources/tools/Stride.VisualStudio.PackageInstall/Stride.VisualStudio.PackageInstall.csproj

</details>



This document describes the high-level architecture of the Stride build system, explaining how MSBuild integration, platform-specific configurations, and compilation pipelines operate across the engine repository. For deep technical details on specific subsystems, refer to the child pages listed below.

## Build System Architecture

The Stride build system extends MSBuild with custom SDKs, tasks, and targets designed to handle cross-platform compilation of both managed C# assemblies and native dependencies. 

### SDK-Based Architecture

Stride uses a modern MSBuild SDK approach where projects import custom SDK definitions located in `sources/sdk/` [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-36]().

```mermaid
graph TD
    subgraph "Code Entity Space: sources/sdk/Stride.Build.Sdk/Sdk/"
        SdkProps["Sdk.props"]
        SdkTargets["Sdk.targets"]
        GraphicsTargets["Stride.Graphics.targets"]
        AssProcTargets["Stride.AssemblyProcessor.targets"]
    end
    
    subgraph "Specialized SDKs"
        EditorSdk["Stride.Build.Sdk.Editor"]
        TestsSdk["Stride.Build.Sdk.Tests"]
    end

    SdkProps --> SdkTargets
    SdkTargets --> GraphicsTargets
    SdkTargets --> AssProcTargets
```
Sources:
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-36]()
- [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props:1-6]()

## Multi-API Build Dispatching

A core capability of the Stride build system is building the same project for multiple graphics APIs (such as `Direct3D11`, `Direct3D12`, or `Vulkan`) within a single Target Framework Moniker (TFM) [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.GraphicsApi.InnerBuild.targets:1-25]().

```mermaid
sequenceDiagram
    participant Outer as "MSBuild Outer Build"
    participant SGA as "Sdk.GraphicsApi.InnerBuild.targets"
    participant Inner as "InnerBuild Dispatcher"

    Outer->>SGA: "_ComputeTargetFrameworkItems"
    SGA->>SGA: "_StrideQueryGraphicsApis"
    Note over SGA: "Queries StrideGraphicsApi matrix"
    SGA->>Inner: "Dispatch Build (StrideGraphicsApi=Direct3D11)"
    SGA->>Inner: "Dispatch Build (StrideGraphicsApi=Vulkan)"
```
Sources:
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.GraphicsApi.InnerBuild.targets:1-60]()
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:96]()

## Assembly Processor Integration

Post-compilation processing is managed by `Stride.Core.AssemblyProcessor`, which performs IL weaving to enable serialization metadata generation and automatic module initializations [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:5-15](). Projects opt into this behavior via MSBuild properties defined in their project files [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:23-26]().

Sources:
- [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:1-29]()
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:34]()

## Sub-Topic Overviews

The build system is further detailed in the following child pages:

- **[Build Configuration and Targets](#5.1)** — Covers `Stride.Build.Sdk` properties and targets, assembly processor configuration, platform and graphics API selection, and NuGet resolver bootstrapping [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-34]().
- **[Build Orchestration and Packaging](#5.2)** — Details high-level orchestration, versioning via `SharedAssemblyInfo`, worktree suffixes, release workflows, native code compilation, and dependency packages.
- **[Testing Infrastructure](#5.3)** — Explains unit test projects, `xunit.runner.stride`, GPU regression tests, image comparison workflows, and `GameTestBase` [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props:10-46]().
- **[Continuous Integration Workflows](#5.4)** — Documents GitHub Actions build/test pipelines across target platforms, Lavapipe software rendering integration, crash dump handling, and PR automation gates.

---

# Page: Build Configuration and Targets

# Build Configuration and Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deps/AssemblyProcessor/net10.0/Stride.Core.AssemblyProcessor.dll
- deps/AssemblyProcessor/net10.0/Stride.Core.AssemblyProcessor.dll.hash
- deps/AssemblyProcessor/netstandard2.0/Stride.Core.AssemblyProcessor.deps.json
- deps/AssemblyProcessor/netstandard2.0/Stride.Core.AssemblyProcessor.dll
- deps/AssemblyProcessor/netstandard2.0/Stride.Core.AssemblyProcessor.dll.hash
- sources/Directory.Build.props
- sources/assets/Stride.AssetCompiler/Stride.AssetCompiler.csproj
- sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj
- sources/core/Readme.md
- sources/core/Stride.Core.AssemblyProcessor.Tests/Stride.Core.AssemblyProcessor.Tests.csproj
- sources/core/Stride.Core.AssemblyProcessor/AssemblyProcessorApp.cs
- sources/core/Stride.Core.AssemblyProcessor/AssemblyProcessorProgram.cs
- sources/core/Stride.Core.AssemblyProcessor/ILBuilder.cs
- sources/core/Stride.Core.AssemblyProcessor/ProfileSerializerProcessor.cs
- sources/core/Stride.Core.AssemblyProcessor/ResolveGenericsVisitor.cs
- sources/core/Stride.Core.AssemblyProcessor/SerializationHelpers.cs
- sources/core/Stride.Core.AssemblyProcessor/SerializationProcessor.cs
- sources/core/Stride.Core.AssemblyProcessor/Serializers/CecilDataContractSerializerProcessor.cs
- sources/core/Stride.Core.AssemblyProcessor/Serializers/CecilSerializerContext.cs
- sources/core/Stride.Core.AssemblyProcessor/Serializers/PropertyKeySerializerProcessor.cs
- sources/core/Stride.Core.AssemblyProcessor/Serializers/ReferencedAssemblySerializerProcessor.cs
- sources/core/Stride.Core.AssemblyProcessor/Serializers/SerializerDescriptor.cs
- sources/core/Stride.Core.AssemblyProcessor/Stride.Core.AssemblyProcessor.csproj
- sources/core/Stride.Core.AssemblyProcessor/UpdateEngineProcessor.IL.cs
- sources/core/Stride.Core.AssemblyProcessor/UpdateEngineProcessor.cs
- sources/core/Stride.Core.Serialization/Serialization/AttachedReferenceManager.cs
- sources/core/Stride.Core/PlatformFolders.cs
- sources/core/Stride.Core/Reflection/ModuleRuntimeHelpers.cs
- sources/core/Stride.Core/Reflection/ObjectFactoryRegistry.cs
- sources/core/Stride.Core/build/Stride.Core.NativeLibraries.targets
- sources/core/Stride.Core/build/Stride.Core.targets
- sources/editor/Stride.Assets.Presentation.Wpf/Stride.Assets.Presentation.Wpf.csproj
- sources/editor/Stride.GameStudio/Stride.GameStudio.csproj
- sources/engine/Stride.Assets.Tests/TestSceneUpgrader.cs
- sources/engine/Stride.Engine/Engine/SceneInstance.cs
- sources/engine/Stride.Graphics/Direct3D12/D3D12Runtime.Direct3D12.cs
- sources/engine/Stride.Graphics/SilkNetResolverFix.cs
- sources/engine/Stride.Graphics/build/Stride.Graphics.targets
- sources/launcher/Stride.Cli/Program.cs
- sources/launcher/Stride.Cli/Stride.Cli.csproj
- sources/launcher/Stride.Launcher.Tests/NuGetResolverCacheTests.cs
- sources/launcher/Stride.Launcher.Tests/Stride.Launcher.Tests.csproj
- sources/launcher/Stride.Launcher/Launcher.cs
- sources/launcher/Stride.Launcher/Program.cs
- sources/launcher/Stride.Launcher/Stride.Launcher.csproj
- sources/launcher/Stride.VisualStudio.Commands.Interfaces.Client/Stride.VisualStudio.Commands.Interfaces.Client.csproj
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Frameworks.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Frameworks.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Graphics.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Graphics.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.GraphicsApi.InnerBuild.targets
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

This document describes Stride's MSBuild integration system, which controls how projects are compiled, processed, and packaged. The build configuration system handles platform detection, graphics API selection, target framework management, assembly processing, and dependency resolution through a series of MSBuild SDK files (`.props` and `.targets`) imported into project files.

Stride utilizes a custom SDK approach where projects import `Stride.Build.Sdk` to receive standardized build logic. This system handles the complexity of multi-targeting multiple platforms and graphics APIs while providing specialized IL processing via the Assembly Processor and runtime NuGet resolver bootstrapping.

Sources: [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:1-38](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:1-18]()

---

## MSBuild SDK Architecture

Stride's build system is organized into MSBuild SDK packages located in `sources/sdk/`. These SDKs provide the core build logic for all projects in the Stride ecosystem.

### SDK Packages
| Package | Purpose |
|---------|---------|
| **Stride.Build.Sdk** | Core SDK for all projects—handles platform detection, graphics API multi-targeting, assembly processor, and dependencies [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-37](). |
| **Stride.Build.Sdk.Editor** | Additional properties for editor and presentation projects [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:2-63](). |
| **Stride.Build.Sdk.Tests** | Test infrastructure, including xunit integration and test launcher code generation [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props:6-91](). |

### Build File Import Chain
Projects import the Stride MSBuild SDK files directly from source or via package references. The import sequence is split into a "Props" phase and a "Targets" phase.

```mermaid
graph TB
    Project["StrideGameStudioCsproj"]
    
    subgraph "PropsPhase"
        SdkProps["StrideBuildSdkProps"]
        PlatformProps["StridePlatformProps"]
        FrameworkProps["StrideFrameworksProps"]
    end
    
    subgraph "StandardSDK"
        NetSdk["MicrosoftNETSdk"]
    end
    
    subgraph "TargetsPhase"
        SdkTargets["StrideBuildSdkTargets"]
        PlatformTargets["StridePlatformTargets"]
        GraphicsTargets["StrideGraphicsTargets"]
        InnerBuildTargets["StrideGraphicsApiInnerBuildTargets"]
        AssemblyProcTargets["StrideAssemblyProcessorTargets"]
    end
    
    Project -->|Import| SdkProps
    SdkProps --> PlatformProps
    SdkProps --> FrameworkProps
    
    Project -->|Import| NetSdk
    
    Project -->|Import| SdkTargets
    SdkTargets --> PlatformTargets
    SdkTargets --> GraphicsTargets
    SdkTargets --> InnerBuildTargets
    SdkTargets --> AssemblyProcTargets
```
**Diagram Bridge:** Connects natural-language build phases to code entities (`sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets`, `sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets`).

Sources: [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-36](), [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props:6-6](), [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:1-32]()

---

## Platform and Framework Detection

### Platform Detection Logic
The build system automatically detects the target platform based on `TargetPlatformIdentifier` and `RuntimeIdentifier`. This detection sets the `StridePlatform` property, which influences preprocessor defines and asset selection.

| TargetPlatformIdentifier / RID | StridePlatform |
|--------------------------------|----------------|
| Windows (`TargetPlatformIdentifier == 'Windows'`) | Windows |
| macOS (`TargetPlatformIdentifier == 'macOS'` or `osx*`) | macOS |
| UAP (`TargetPlatformIdentifier == 'UAP'`) | UWP |
| Android (`TargetPlatformIdentifier == 'Android'`) | Android |
| iOS (`TargetPlatformIdentifier == 'iOS'`) | iOS |
| Linux (`linux*`) | Linux |

Sources: [sources/core/Stride.Core/build/Stride.Core.targets:36-46](), [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.targets:45-63]()

### Native Build Configuration & Runtime Checks
Stride checks for native runtime dependencies during early evaluation. For instance, the Visual C++ Redistributable requirement on Windows is validated via `_StrideCheckVisualCRuntime` in `Stride.Core.targets` [sources/core/Stride.Core/build/Stride.Core.targets:1-29]().

Sources: [sources/core/Stride.Core/build/Stride.Core.targets:1-29]()

---

## Graphics API Configuration

### Graphics API Inner Build System
Stride employs an Inner Build system to support multiple graphics APIs (Direct3D11, Direct3D12, Vulkan, OpenGL, etc.) within a single project. The system overrides standard .NET SDK tasks to dispatch multiple builds per Target Framework Moniker (TFM).

- **Multi-API Dispatch:** The system overrides target hooks to create multiple inner build entries—one per graphics API [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:27-36]().
- **Asset Trimming:** Per-native-asset trimming ensures only relevant native binaries and wrappers (such as `Silk.NET` components) are included in the final output [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:98-107]().

Sources: [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:27-36](), [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:98-107]()

---

## Assembly Processor

The Assembly Processor is an internal tool used to patch compiled assemblies (`Stride.Core.AssemblyProcessor.dll`). It adds features such as serialization auto-generation, module initializers, and memory pinning operations via `Mono.Cecil` [sources/core/Stride.Core.AssemblyProcessor/SerializationProcessor.cs:37-49](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:3-17]().

### Serialization Processing
The `SerializationProcessor` inspects types and generates IL for serializers.

- **Hash Generation:** It computes a serialization hash based on the assembly's types and `DataSerializer.BinaryFormatVersion` [sources/core/Stride.Core.AssemblyProcessor/SerializationProcessor.cs:54-72]().
- **Caching & Temp Isolation:** To avoid file locking during parallel MSBuild executions, the processor executes from a temporary directory derived from the assembly hash (`StrideAssemblyProcessorTempPath`) [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:55-114]().

### Processor Workflow
1. **Detection:** `StrideRunAssemblyProcessor` identifies assemblies requiring processing after `ResolveAssemblyReferences` [sources/core/Stride.Core/build/Stride.Core.targets:78-88]().
2. **Context Setup:** `CecilSerializerContext` initializes with platform, assembly, and log streams, executing serializers such as `ReferencedAssemblySerializerProcessor` [sources/core/Stride.Core.AssemblyProcessor/Serializers/CecilSerializerContext.cs:14-54]().
3. **IL Injection:** Serialization code is emitted directly into the module [sources/core/Stride.Core.AssemblyProcessor/SerializationProcessor.cs:54-72]().
4. **Finalization:** The modified assembly is saved, and a `.sdserializationhash` file is written [sources/core/Stride.Core/build/Stride.Core.targets:71-79]().

Sources: [sources/core/Stride.Core.AssemblyProcessor/SerializationProcessor.cs:37-72](), [sources/core/Stride.Core/build/Stride.Core.targets:78-90](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:55-114]()

---

## NuGet Resolver Bootstrapping and Native Dependencies (.ssdeps)

### NuGet Resolver Bootstrapping
Stride includes a NuGet resolver subsystem to handle assembly loading at runtime across un-restored package references or dynamic tool loads.
- **Resolver Project Integration:** `Stride.NuGetResolver.Targets.projitems` references `Stride.NuGetResolver` and generates a module initializer (`NuGetResolverModuleInitializerGenerate`) embedding target framework, package ID, and package version [sources/shared/Stride.NuGetResolver.Targets/Stride.NuGetResolver.Targets.projitems:11-37]().
- **Runtime Resolution:** `NuGetAssemblyResolver.SetupNuGet` intercepts missing assembly resolution events, evaluates target frameworks via `RestoreHelper.Restore`, and establishes local package source directories [sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:35-138](), [sources/shared/Stride.NuGetResolver/RestoreHelper.cs:26-88]().

### Native Dependencies (.ssdeps)
Native libraries accompanying managed assemblies are tracked via `.ssdeps` manifest files processed by `Stride.Dependencies.targets`.

```mermaid
graph TD
    RefAssembly["ReferencePath"] --> ListDeps["_StrideListDepsFiles"]
    ListDeps --> ReadDeps["_StrideReadDepsFiles"]
    ReadDeps --> FilterApi["_StrideFilterTransitiveCopyToOutputDirectoryItems"]
    FilterApi --> PlatformTarget{"StridePlatform"}
    
    PlatformTarget -->|Desktop| CopyNative["CopyToOutputDirectory"]
    PlatformTarget -->|iOS| NativeRefIOS["NativeReference Kind=Static"]
    PlatformTarget -->|Android| NativeRefAndroid["AndroidNativeLibrary"]
```
**Diagram Bridge:** Connects natural-language native dependency flow to MSBuild targets (`_StrideListDepsFiles`, `_StrideReadDepsFiles`, `_StrideFilterTransitiveCopyToOutputDirectoryItems`).

Sources: [sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:35-138](), [sources/shared/Stride.NuGetResolver/RestoreHelper.cs:26-88](), [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets:1-61](), [sources/shared/Stride.NuGetResolver.Targets/Stride.NuGetResolver.Targets.projitems:11-37]()

---

# Page: Build Orchestration and Packaging

# Build Orchestration and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/CODE_OF_CONDUCT.md
- .github/actions/ai-release-notes/action.yml
- .github/actions/ai-release-notes/release-notes-prompt.md
- .github/actions/stride-checkout/action.yml
- .github/workflows/changes.yml
- .github/workflows/dep-lavapipe.yml
- .github/workflows/dep-llvm-windows.yml
- .github/workflows/dep-spirv-cross.yml
- .github/workflows/dep-spirv-to-dxil.yml
- .github/workflows/dep-spirv-tools.yml
- .github/workflows/release-cli.yml
- .github/workflows/release-deploy.yml
- .github/workflows/release-launcher.yml
- .github/workflows/release-notes-apply.yml
- .github/workflows/release-notes.yml
- .github/workflows/release-samples.yml
- .github/workflows/release-vspackage.yml
- .github/workflows/release.yml
- .github/workflows/test-samples-baselines.yml
- README.md
- THIRD-PARTY-NOTICES.md
- build/tools/ParallelBuildAuditor/ParallelBuildAuditor.csproj
- build/tools/ParallelBuildAuditor/Program.cs
- deps/lavapipe/Lavapipe.cs
- deps/lavapipe/Stride.Dependencies.Lavapipe.csproj
- deps/llvm-windows/Stride.Dependencies.LLVM.Windows.nuspec
- deps/spirv-cross/Stride.Dependencies.SpirvCross.nuspec
- deps/spirv-cross/buildTransitive/Stride.Dependencies.SpirvCross.targets
- deps/spirv-to-dxil/.gitattributes
- docs/build/README.md
- docs/build/versioning.md
- sources/editor/Stride.GameStudio/View/AboutPage.xaml.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateBridge.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateRegistry.cs
- sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs
- sources/engine/Stride.Native/Stride.Native.Libs.targets
- sources/engine/Stride.Native/Stride.Native.csproj
- sources/engine/Stride.Native/StrideNative.cpp
- sources/engine/Stride.VirtualReality/Stride.Native.Libs.targets
- sources/launcher/Setup/setup.aip
- sources/native/Stride.Native.Windows.Lld.targets
- sources/native/Stride.Native.targets
- sources/native/WindowsProjects/UWP/UWP.vcxproj
- sources/native/WindowsProjects/WindowsDesktop/WindowsDesktop.vcxproj
- sources/prerequisites/prerequisites.aip
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.PackageInfo.targets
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

This page documents the build orchestration system that coordinates compilation, versioning, code signing, native code compilation, packaging, and release workflows for the Stride Game Engine. It covers MSBuild-based orchestration via `build/Stride.build`, version management through `sources/shared/SharedAssemblyInfo.cs` and worktree suffixes, CI/CD release workflows, the native compilation pipeline using Clang/LLVM, and native dependency packaging.

Sources: [build/Stride.build:1-53](), [sources/shared/SharedAssemblyInfo.cs:1-92](), [sources/native/Stride.Native.targets:1-50]()

---

## Build Orchestration System

### Stride.build Entry Point

The `build/Stride.build` file serves as the core MSBuild orchestration script for building, packaging, and signing Stride from the command line or CI pipelines. 

**Key Orchestration Targets:**

| Target | Purpose | Dependencies / Details |
|--------|---------|------------------------|
| `Help` | Prints available targets and common properties [build/Stride.build:51-53]() | Default target |
| `VSIXPlugin` | Builds and packs the Visual Studio extension [build/Stride.build:58-77]() | Restores `Stride.VisualStudio.slnx` [build/Stride.build:65-66]() |
| `_SignFiles` | Code-signs NuGet packages in a designated directory [build/Stride.build:34-41]() | Invokes `StrideSignTool` with Azure Key Vault credentials [build/Stride.build:28-40]() |
| `_BuildAdvancedInstaller` | Builds Advanced Installer setup packages (.aip) [build/Stride.build:46-49]() | Passes key vault parameters and runs scripts [build/Stride.build:47-48]() |

**Common Orchestration Properties:**

Properties defined in `build/Stride.build` configure platform selection, signing flags, and store endpoints:
- `StrideRoot`: Resolves to the repository root directory [build/Stride.build:8-8]().
- `StridePlatforms`: Target platforms (default: `Windows`) [build/Stride.build:12-12]().
- `StrideSign`: Controls whether code signing is enforced (`true`/`false`) [build/Stride.build:14-14]().
- `StrideSignTool` and `StrideSignArgs`: Configures Azure Key Vault code signing arguments and executable path [build/Stride.build:28-30]().

Sources: [build/Stride.build:1-53]()

### Orchestration and Packaging Architecture

```mermaid
graph TB
    subgraph "OrchestrationLayer"
        BuildScript["Stride.build<br/>build/Stride.build"]
        Help["HelpTarget<br/>[build/Stride.build:51]"]
        VSIXTarget["VSIXPluginTarget<br/>[build/Stride.build:58]"]
    end

    subgraph "SigningAndPackaging"
        SignFiles["_SignFilesTarget<br/>[build/Stride.build:34]"]
        AdvInstaller["_BuildAdvancedInstallerTarget<br/>[build/Stride.build:46]"]
        SignTool["StrideSignTool<br/>AzureKeyVault"]
    end

    subgraph "NativeAndSharedCode"
        NativeTargets["Stride.Native.targets<br/>sources/native/Stride.Native.targets"]
        SharedInfo["SharedAssemblyInfo.cs<br/>sources/shared/SharedAssemblyInfo.cs"]
    end

    BuildScript --> Help
    BuildScript --> VSIXTarget
    BuildScript --> SignFiles
    BuildScript --> AdvInstaller
    
    SignFiles --> SignTool
    AdvInstaller --> SignTool
    
    VSIXTarget --> SharedInfo
    NativeTargets --> BuildScript
```

Sources: [build/Stride.build:1-53](), [sources/shared/SharedAssemblyInfo.cs:1-15](), [sources/native/Stride.Native.targets:1-10]()

---

## Versioning and Dev Packages

### Engine Versioning Model

Stride's versioning source of truth is defined in `sources/shared/SharedAssemblyInfo.cs` [sources/shared/SharedAssemblyInfo.cs:21-27](). Unlike systems that derive versioning strictly from git tags, Stride commits its major, minor, and patch numbers directly in code [sources/shared/SharedAssemblyInfo.cs:21-22]().

**Core Version Fields (`StrideVersion`):**

| Field | Example | Description |
|---|---|---|
| `MajorMinor` | `"4.5"` | Release line; pins `AssemblyVersion` [sources/shared/SharedAssemblyInfo.cs:40-40]() |
| `Patch` | `"0"` | Patch version within release line; bumps per stable release or asset format change [sources/shared/SharedAssemblyInfo.cs:43-46]() |
| `NuGetVersionSuffix` | `"-beta01"` | Prerelease tag (empty for stable releases) [sources/shared/SharedAssemblyInfo.cs:53-54]() |
| `PublicVersion` | `"4.5.65534"` | Sentinel public build version overlaid during compilation [sources/shared/SharedAssemblyInfo.cs:70-70]() |

Both dev and release generators overlay these values into `SharedAssemblyInfo.Generated.cs` at compile time [docs/build/versioning.md:18-18](). The checked-in `SharedAssemblyInfo.cs` contains an implausible sentinel (`65534`) to ensure un-overlaid builds fail noisily rather than shipping with ambiguous versions [docs/build/versioning.md:18-18]().

Sources: [sources/shared/SharedAssemblyInfo.cs:1-92](), [docs/build/versioning.md:1-20]()

### Per-Checkout Dev Versions (`-devN`)

To prevent multiple local checkouts or git worktrees from clobbering shared packages in `%LocalAppData%/stride/nugetdev` and the global NuGet cache, Stride assigns checkout-specific suffixes [docs/build/versioning.md:30-34]().

- `sources/sdk/Stride.Build.Sdk/Sdk/Stride.WorktreeVersion.targets` queries a per-machine ledger at `<LocalAppData>/stride/worktree-ids.txt` [docs/build/versioning.md:33-34]().
- The first registered checkout receives the `dev` suffix (`-dev`), while subsequent checkouts receive `dev2`, `dev3`, etc [docs/build/versioning.md:33-34]().
- **Dev Package Stubs**: `build/GenerateDevPackages.cs` generates stub `.nupkg` files that redirect to local dev-built binaries, bypassing full NuGet packing overhead on incremental builds [build/GenerateDevPackages.cs:1-13]().

Sources: [docs/build/versioning.md:30-42]()

---

## Release GitHub Workflows

Stride automates releases, packaging, launcher distributions, and NuGet deployments through GitHub Actions workflows.

### Release Workflows Overview

| Workflow File | Purpose | Key Inputs / Triggers |
|---|---|---|
| `.github/workflows/release.yml` | Full engine build, packaging, signing, and release flow [.github/workflows/release.yml:1-42]() | `workflow_dispatch` with platform toggles, `sign`, `deploy`, `bump-version` [.github/workflows/release.yml:4-41]() |
| `.github/workflows/release-launcher.yml` | Builds, signs, and deploys the Stride Launcher [.github/workflows/release-launcher.yml:1-28]() | `workflow_dispatch` with `sign`, `deploy`, `version-suffix`, `checkpoint` [.github/workflows/release-launcher.yml:5-27]() |
| `.github/workflows/release-deploy.yml` | Standalone or integrated NuGet deployment & GitHub release creation [.github/workflows/release-deploy.yml:1-36]() | `workflow_call` or `workflow_dispatch` with `run-id` [.github/workflows/release-deploy.yml:16-35]() |

- **Security & Permissions**: Release workflows enforce team membership checks against `stride-release-managers` via the GitHub API before allowing signing or publishing operations [.github/workflows/release.yml:61-75]().
- **AI Release Notes**: Release notes generation is automated using Claude models scoped to specific repository paths via `.github/actions/ai-release-notes/action.yml` [.github/actions/ai-release-notes/action.yml:1-31]().

Sources: [.github/workflows/release.yml:1-75](), [.github/workflows/release-launcher.yml:1-30](), [.github/workflows/release-deploy.yml:1-36](), [.github/actions/ai-release-notes/action.yml:1-35]()

---

## Native Code Compilation Pipeline

### Multi-Platform Native Compilation (`Stride.Native.targets`)

Stride includes low-level native components compiled via `sources/native/Stride.Native.targets` [sources/native/Stride.Native.targets:1-15](). It leverages Clang, LLD, and LLVM-AR across Windows, macOS, Linux, and mobile platforms [sources/native/Stride.Native.targets:18-36]().

**Native Toolchain Properties:**
- **Clang/LLD Routing**: On Windows hosts, toolchains are fetched from the NuGet dependency package `Stride.Dependencies.LLVM.Windows` [sources/native/Stride.Native.targets:18-26](). Non-Windows hosts use system-installed `clang` and `lld` [sources/native/Stride.Native.targets:18-19]().
- **Archiving**: Static archives (`.a`) for iOS are built using `ar` or `llvm-ar` with BSD-format flags [sources/native/Stride.Native.targets:28-36]().
- **Optimization flags**: Debug builds default to `-O0 -g` (or `-Od` for UWP), while Release builds apply `-O3` (or `-O2` for UWP) with C++11 constraints (`-std=c++11 -fno-rtti -fno-exceptions`) [sources/native/Stride.Native.targets:38-95]().

Sources: [sources/native/Stride.Native.targets:1-95]()

### Native Compilation Flow

```mermaid
graph TB
    subgraph "SourceSpace"
        CFiles["StrideNativeCFile<br/>sources/native/**/*.c, **/*.cpp"]
        HFiles["StrideNativeHFile<br/>sources/native/**/*.h, **/*.hpp"]
    end

    subgraph "CompilationEngine"
        NativeTargets["Stride.Native.targets<br/>[sources/native/Stride.Native.targets:1]"]
        Arm64Resolve["_StrideResolveWindowsArm64Toolchain<br/>[sources/native/Stride.Native.targets:48]"]
        ClangExec["StrideNativeClangCommand<br/>[sources/native/Stride.Native.targets:25]"]
    end

    subgraph "OutputArtifacts"
        WinDLL["runtimes/win-x64/native/*.dll"]
        iOSLib["runtimes/ios/native/*.a"]
        AndroidSO["runtimes/android-*/native/*.so"]
    end

    CFiles --> NativeTargets
    HFiles --> NativeTargets
    NativeTargets --> Arm64Resolve
    Arm64Resolve --> ClangExec
    
    ClangExec --> WinDLL
    ClangExec --> iOSLib
    ClangExec --> AndroidSO
```

Sources: [sources/native/Stride.Native.targets:1-95](), [sources/native/Stride.Native.targets:48-76]()

---

## Native Dependency Packages and Manifests (`.ssdeps`)

Managed assemblies that rely on native binaries travel alongside `.ssdeps` JSON manifest files [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets:5-15](). 

### Dependency Management (`Stride.Dependencies.targets`)

- **Reading**: When building consumer projects, `_StrideListDepsFiles` scans reference paths for matching `.ssdeps` files and copies native dependencies or registers them as `NativeReference` or `AndroidNativeLibrary` items depending on the target platform [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets:8-26]().
- **Graphics API Filtering**: To prevent race conditions or collisions when multiple graphics APIs are evaluated, `_StrideListDepsFiles` and `_StrideFilterTransitiveCopyToOutputDirectoryItems` filter out candidate paths belonging to non-active graphics API folders (e.g., filtering out Direct3D11 when building for Vulkan) [sources/sdk/Stride.Dependencies.targets:45-79]().

Sources: [sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets:1-85]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deps/MoltenVK/dotnet/osx-arm64/MoltenVK_icd.json
- docs/build/aot.md
- docs/debugging/crash-reporting.md
- docs/debugging/native-crashes.md
- sources/assets/Stride.Core.Assets.Quantum.Tests/Stride.Core.Assets.Quantum.Tests.csproj
- sources/assets/Stride.Core.Assets.Tests/Stride.Core.Assets.Tests.csproj
- sources/buildengine/Stride.Core.BuildEngine.Common/ServiceWireSyncInfoSerializer.cs
- sources/buildengine/Stride.Core.BuildEngine.Tests/Stride.Core.BuildEngine.Tests.csproj
- sources/core/Stride.Core.CompilerServices.Tests/GeneratorTests/AttributeInheritanceTests.cs
- sources/core/Stride.Core.CompilerServices.Tests/GeneratorTests/DerivedClassTests.cs
- sources/core/Stride.Core.CompilerServices.Tests/GeneratorTests/KeywordTypeTests.cs
- sources/core/Stride.Core.CompilerServices.Tests/GeneratorTests/NestedTypeTests.cs
- sources/core/Stride.Core.CompilerServices.Tests/GeneratorTests/UnifiedGeneratorTestBase.cs
- sources/core/Stride.Core.Design.Tests/Stride.Core.Design.Tests.csproj
- sources/core/Stride.Core.Mathematics.Tests/Stride.Core.Mathematics.Tests.csproj
- sources/core/Stride.Core.Tests/Stride.Core.Tests.csproj
- sources/core/Stride.Core.Yaml.Tests/Stride.Core.Yaml.Tests.csproj
- sources/data/tests/MorphDonut/donut.bin
- sources/data/tests/MorphDonut/donut.gltf
- sources/editor/Stride.Core.Assets.Editor.Tests/Stride.Core.Assets.Editor.Tests.csproj
- sources/editor/Stride.GameStudio.Tests/Stride.GameStudio.Tests.csproj
- sources/engine/Stride.Assets.Tests2/Stride.Assets.Tests2.csproj
- sources/engine/Stride.Engine.Tests/AnimatedModelTests.cs
- sources/engine/Stride.Engine.Tests/DeformationBasisColor.sdsl
- [sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut Animation.sdanim](sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut Animation.sdanim)
- [sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut Model.sdm3d](sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut Model.sdm3d)
- [sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut Skeleton.sdskel](sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut Skeleton.sdskel)
- sources/engine/Stride.Engine.Tests/GameAssets/MorphDonut.sdmat
- sources/engine/Stride.Engine.Tests/MorphTargetTests.cs
- sources/engine/Stride.Engine.Tests/Properties/launchSettings.json
- sources/engine/Stride.Engine.Tests/Stride.Engine.Tests.csproj
- sources/engine/Stride.Engine.Tests/Stride.Engine.Tests.sdpkg
- sources/engine/Stride.Games.AutoTesting/ScreenshotTestRunner.cs
- sources/engine/Stride.Games.AutoTesting/Stride.Games.AutoTesting.csproj
- sources/engine/Stride.Graphics.Regression/FrameGameSystem.cs
- sources/engine/Stride.Graphics.Regression/GameTestBase.cs
- sources/engine/Stride.Graphics.Regression/GoldVariant.cs
- sources/engine/Stride.Graphics.Regression/HostEnvironment.cs
- sources/engine/Stride.Graphics.Regression/ImageTester.cs
- sources/engine/Stride.Graphics.Regression/Module.cs
- sources/engine/Stride.Graphics.Regression/TestGraphicsDeviceManager.cs
- sources/engine/Stride.Graphics.Tests.10_0/Properties/launchSettings.json
- sources/engine/Stride.Graphics.Tests.11_0/Assets/UnorderedAccessOnlyTextureShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Properties/launchSettings.json
- sources/engine/Stride.Graphics.Tests.11_0/TestHammersley.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestLambertPrefilteringSH.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestLambertPrefilteringSHPass2.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestRadiancePrefilteringGgx.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestUnorderedAccessOnlyTexture.cs
- sources/engine/Stride.Graphics.Tests/FixedAspectRatioTests.cs
- sources/engine/Stride.Graphics.Tests/GraphicTestGameBase.cs
- sources/engine/Stride.Graphics.Tests/Properties/launchSettings.json
- sources/engine/Stride.Graphics.Tests/TestDynamicSpriteFont.cs
- sources/engine/Stride.Graphics.Tests/TestDynamicSpriteFontJapanese.cs
- sources/engine/Stride.Graphics.Tests/TestPrecompiledSpriteFont.cs
- sources/engine/Stride.Graphics.Tests/TestSpriteFont.cs
- sources/engine/Stride.Graphics.Tests/TestStaticSpriteFont.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.Fence.cs
- sources/engine/Stride.Graphics/Vulkan/BundledMoltenVK.cs
- sources/launcher/Stride.Launcher.Tests/Helpers/FakeDialogService.cs
- sources/presentation/Stride.Core.Presentation.Quantum.Tests/Stride.Core.Presentation.Quantum.Tests.csproj
- sources/presentation/Stride.Core.Quantum.Tests/Stride.Core.Quantum.Tests.csproj
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/LauncherGame.Android.cs
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/LauncherGame.Desktop.cs
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/LauncherSimple.Android.cs
- sources/shared/tests/xunit/LauncherGame.Desktop.cs
- sources/tests/xunit.runner.stride/App.axaml
- sources/tests/xunit.runner.stride/App.axaml.cs
- sources/tests/xunit.runner.stride/StrideXunitRunner.cs
- sources/tests/xunit.runner.stride/TrimmerRoots.cs
- sources/tests/xunit.runner.stride/ViewModels/ImageComparisonViewModel.cs
- sources/tests/xunit.runner.stride/ViewModels/TestCaseViewModel.cs
- sources/tests/xunit.runner.stride/ViewModels/TestGroupViewModel.cs
- sources/tests/xunit.runner.stride/ViewModels/TestNodeViewModel.cs
- sources/tests/xunit.runner.stride/ViewModels/TestsViewModel.cs
- sources/tests/xunit.runner.stride/ViewModels/XSink.cs
- sources/tests/xunit.runner.stride/Views/MainView.axaml
- sources/tests/xunit.runner.stride/Views/MainView.axaml.cs
- sources/tests/xunit.runner.stride/Views/MainWindow.axaml
- sources/tests/xunit.runner.stride/xunit.runner.stride.csproj
- tests/GPU-TESTING.md
- tests/README.md
- tests/compare-gold.cmd
- tests/gpu.runsettings

</details>



Stride's testing infrastructure provides a robust framework for validating engine core logic, asset processing, and graphics rendering. It encompasses unit test projects, a custom xUnit runner (`xunit.runner.stride`), GPU regression tests utilizing `GameTestBase` and `ImageTester`, precise screenshot comparison with sidecar telemetry, and a gold image review and promotion workflow documented in `tests/GPU-TESTING.md`.

---

## 1. Unit Testing Framework and `StrideXunitRunner`

Stride uses **xUnit** as its primary testing framework. To handle cross-platform execution (including desktop, mobile, and custom test hosts), Stride provides the `xunit.runner.stride` project (`sources/tests/xunit.runner.stride/StrideXunitRunner.cs`) [sources/tests/xunit.runner.stride/StrideXunitRunner.cs:14-122]().

### Headless Execution and Test Discovery
When executed in headless mode (such as in continuous integration pipelines or via `App` initialization in `sources/tests/xunit.runner.stride/App.axaml.cs` [sources/tests/xunit.runner.stride/App.axaml.cs:108-128]()), `StrideXunitRunner.RunHeadless` discovers test assemblies containing `.Tests` in their names, handles test filtering via VSTest filters, and supports iteration repetition (`--repeat=N`) for flake hunting [sources/tests/xunit.runner.stride/StrideXunitRunner.cs:49-110]().

Diagram: Unit Test Execution Flow bridging natural language to code entities.
```mermaid
graph TD
    EntryPoint["StrideXunitRunner.Main"] --> CheckHeadless{IsHeadless?}
    CheckHeadless -->|Yes| RunHeadless["StrideXunitRunner.RunHeadless"]
    CheckHeadless -->|No| AvaloniaUI["App.OnFrameworkInitializationCompleted"]
    
    RunHeadless --> Discover["StrideXunitRunner.DiscoverTestAssemblies"]
    Discover --> LoadAssembly["Assembly.LoadFrom"]
    LoadAssembly --> Controller["StrideTestController"]
    Controller --> FindTests["TestDiscoverySink.Find"]
    FindTests --> RunTests["StrideTestController.RunTests"]
    RunTests --> TrxOutput["TrxWriter.WriteTo"]
```
Sources: [sources/tests/xunit.runner.stride/StrideXunitRunner.cs:19-134](), [sources/tests/xunit.runner.stride/App.axaml.cs:59-101]()

---

## 2. GPU Regression Tests and `GameTestBase`

The GPU regression system catches rendering bugs and visual discrepancies across graphics backends (Direct3D11, Direct3D12, and Vulkan) using `GameTestBase` (`sources/engine/Stride.Graphics.Regression/GameTestBase.cs`) [sources/engine/Stride.Graphics.Regression/GameTestBase.cs:47-48]().

### Core Components of `GameTestBase`
- **`FrameGameSystem`**: Manages frame-indexed actions and schedules screenshot captures during specific update or draw ticks [sources/engine/Stride.Graphics.Regression/GameTestBase.cs:67-73]().
- **Input Simulation**: Emulates keyboard and mouse inputs via `InputSourceSimulated`, `MouseSimulated`, and `KeyboardSimulated` without requiring physical hardware [sources/engine/Stride.Graphics.Regression/GameTestBase.cs:91-102]().
- **RenderDoc Integration**: Controlled via the `STRIDE_TESTS_RENDERDOC` environment variable (`error` or `always`) to capture frames for debugging regression failures [sources/engine/Stride.Graphics.Regression/GameTestBase.cs:115-133]().

### Defining Tests in Derived Classes
Derived test classes inherit from `GameTestBase` and override test setup logic to register frame actions and screenshot captures, running inside multi-platform test assemblies like `Stride.Engine.Tests` (`sources/engine/Stride.Engine.Tests/Stride.Engine.Tests.csproj`) [sources/engine/Stride.Engine.Tests/Stride.Engine.Tests.csproj:1-20]().

Diagram: Game Test Execution Lifecycle mapping to code components.
```mermaid
graph LR
    subgraph "Test Definition Space"
        DerivedTest["GameTestBase Subclass"] --> FGS["FrameGameSystem.Draw"]
    end
    subgraph "Execution Space"
        FGS --> GTB["GameTestBase.Update / Draw"]
        GTB --> IT["ImageTester.RaiseImageComparison"]
        IT --> SC["SidecarAttempt / Results JSON"]
    end
```
Sources: [sources/engine/Stride.Graphics.Regression/GameTestBase.cs:71-93](), [sources/engine/Stride.Engine.Tests/Stride.Engine.Tests.csproj:1-20]()

---

## 3. ImageTester, Comparison Stats, and Sidecar Telemetry

When a screenshot test executes, visual verification is handled by `ImageTester` (`sources/engine/Stride.Graphics.Regression/ImageTester.cs`) [sources/engine/Stride.Graphics.Regression/ImageTester.cs:36]().

### Comparison Statistics and Histograms
`ImageTester.ComparisonStats` computes metrics including total pixels, different pixels, Mean Squared Error (MSE), Peak Signal-to-Noise Ratio (PSNR), and a detailed per-channel difference histogram stored in `DiffCountsBuffer` [sources/engine/Stride.Graphics.Regression/ImageTester.cs:66-126]().

- **Sidecar Telemetry**: Every test run writes a `.results.json` sidecar file containing `SidecarAttempt` records [sources/engine/Stride.Graphics.Regression/ImageTester.cs:128-144](). These capture individual comparison results against reference golds or fallback variants, enabling offline analysis without re-running tests.

Diagram: Screenshot Comparison Sequence.
```mermaid
sequenceDiagram
    participant GT as GameTestBase
    participant IT as ImageTester
    participant FS as FileSystem

    GT->>IT: Compare(renderOutput, goldReference)
    IT->>IT: Compute ComparisonStats (MSE, PSNR, DiffCounts)
    alt Pass or ForceSave
        IT->>FS: Write Current Image (.png)
    else Fail
        IT->>FS: Write Actual & Diff Images
    end
    IT->>FS: Write Sidecar Telemetry (.results.json)
    IT->>GT: Raise ImageComparisonCompleted(ImageComparisonEventArgs)
```
Sources: [sources/engine/Stride.Graphics.Regression/ImageTester.cs:14-144]()

---

## 4. Gold Image Workflow and `Stride.CompareGold`

Management of reference gold images is centralized in the tooling and workflows detailed in `tests/GPU-TESTING.md` [tests/GPU-TESTING.md:1-118]().

### Tool Features and Workflow
- **Visual Comparison Tool (`Stride.CompareGold`)**: A web-based utility launched via `tests\compare-gold.cmd` that opens at `http://localhost:5505` to review diffs side-by-side with color-coded overlays and pixel inspectors [tests/GPU-TESTING.md:46-66]().
- **Gold Generation**: Generated using software renderers (WARP/Lavapipe) to ensure deterministic outputs across different hardware platforms in CI environments [tests/GPU-TESTING.md:75-103]().
- **Multi-Platform CI**: Automated workflows like `test-gold-gen.yml` gather outputs across platforms to create comprehensive gold test archives [tests/GPU-TESTING.md:81-91]().

Sources: [tests/GPU-TESTING.md:1-118]()

---

## 5. Software Rendering, CI Environments, and Crash Protection

To ensure reproducible test execution across local developer workstations and headless CI runners (GitHub Actions), the regression assembly initializes environment parameters upon startup (`sources/engine/Stride.Graphics.Regression/Module.cs`) [sources/engine/Stride.Graphics.Regression/Module.cs:9-40]().

### Module Initialization (`Module.Initialize`)
- **Crash Handler**: Installs `NativeCrashHandler` to capture minidumps silently without opening interactive error popups during automated runs [sources/engine/Stride.Graphics.Regression/Module.cs:11-20]().
- **Software Rasterization**: Automatically configures software rendering when `STRIDE_TESTS_GPU=1` is absent [sources/engine/Stride.Graphics.Regression/Module.cs:22-30]():
  - Sets `STRIDE_GRAPHICS_SOFTWARE_RENDERING=1` [sources/engine/Stride.Graphics.Regression/Module.cs:31]().
  - Configures **Lavapipe** (`Stride.Dependencies.Lavapipe`) on desktop platforms to provide a consistent CPU-based Vulkan implementation [sources/engine/Stride.Graphics.Regression/Module.cs:42-55]().
  - Uses software rasterization fallbacks for Direct3D and Vulkan pipelines [tests/GPU-TESTING.md:26-45]().

Diagram: Software Rendering Configuration Map.
```mermaid
graph LR
    subgraph "Module Initialization"
        ModInit["Module.Initialize"] --> Crash["NativeCrashHandler.Install"]
        ModInit --> CheckGPU["Check STRIDE_TESTS_GPU env"]
        CheckGPU -->|Not Set / != 1| SetSoft["Set STRIDE_GRAPHICS_SOFTWARE_RENDERING=1"]
        SetSoft --> ConfigureLVP["ConfigureLavapipe()"]
    end
```
Sources: [sources/engine/Stride.Graphics.Regression/Module.cs:9-56](), [tests/GPU-TESTING.md:26-45]()

---

# Page: Continuous Integration Workflows

# Continuous Integration Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CONTRIBUTING.md
- .github/actions/setup-lavapipe-linux/action.yml
- .github/workflows/build-android.yml
- .github/workflows/build-assembly-processor.yml
- .github/workflows/build-ios.yml
- .github/workflows/build-launcher.yml
- .github/workflows/build-linux-runtime.yml
- .github/workflows/build-windows-full-msbuild.yml
- .github/workflows/build-windows-full.yml
- .github/workflows/build-windows-runtime.yml
- .github/workflows/check-parallel-build.yml
- .github/workflows/main.yml
- .github/workflows/pr-draft-welcome.yml
- .github/workflows/pr-label-suites.yml
- .github/workflows/pr-screenshot-vision-gate.yml
- .github/workflows/test-android-game.yml
- .github/workflows/test-enduser.yml
- .github/workflows/test-gold-gen.yml
- .github/workflows/test-ios-game.yml
- .github/workflows/test-linux-game.yml
- .github/workflows/test-linux-simple.yml
- .github/workflows/test-macos-game.yml
- .github/workflows/test-windows-editor.yml
- .github/workflows/test-windows-game-api-neutral.yml
- .github/workflows/test-windows-game.yml
- .github/workflows/test-windows-simple.yml
- .gitignore
- .vscode/settings.json
- build/tools/Stride.TestSuites/Program.cs
- tests/enduser/Stride.Packaging.Tests/AssetPluginPackagingTests.cs
- tests/enduser/Stride.Packaging.Tests/CompanionPackageTests.cs
- tests/enduser/Stride.Packaging.Tests/Fixtures/Consumer/Consumer.csproj
- tests/enduser/Stride.Packaging.Tests/Fixtures/Plugin/StrideAssetPlugin.csproj
- tests/enduser/Stride.Packaging.Tests/NuGetConsumerTests.cs
- tests/enduser/Stride.Packaging.Tests/Stride.Packaging.Tests.csproj
- tests/enduser/Stride.Packaging.Tests/TestEnvironment.cs

</details>



## Purpose and Scope

The Stride Continuous Integration (CI) infrastructure manages automated build validation, cross-platform compilation, graphics API matrix testing, software rendering fallback, flake detection, and diagnostic crash dump collection across Windows, Linux, macOS, Android, and iOS. Powered by GitHub Actions, the pipeline leverages path filtering, modular composite actions, and automated quality gates to ensure regression-free contributions across the engine runtime, GameStudio editor, asset compiler, and test suites.

---

## 1. CI Orchestration and PR Automation Gates

The primary entry point for repository validation is `.github/workflows/main.yml`, which evaluates triggers from pushes to `master`, pull requests, and manual dispatches `[.github/workflows/main.yml:1-38]`. To optimize runner utilization, the workflow starts with a change-detection job (`changes.yml`) that inspects modified paths and sets boolean outputs for runtime, full desktop builds, and mobile platforms `[.github/workflows/main.yml:59-64]`.

Draft pull requests skip automatic execution by default unless explicitly overridden with the `ci-run-on-draft` label or suite-specific labels managed by `pr-label-suites.yml` `[.github/workflows/main.yml:66-68]`.

Title: CI Workflow Orchestration and Path Filtering
```mermaid
graph TD
    A["GitHubEvent"] --> B["ChangesJob[.github/workflows/changes.yml:59-64]"]
    B --> C{{"Draft PR & No Override?"}}
    C -- Yes --> D["SkipExecution"]
    C -- No --> E["DispatchMatrixJobs"]
    E --> F["AssemblyProcessor[.github/workflows/main.yml:70-76]"]
    E --> G["WindowsRuntimeD3D11[.github/workflows/main.yml:108-115]"]
    E --> H["LinuxRuntime[.github/workflows/main.yml:101-107]"]
    E --> I["WindowsTestsApiNeutral[.github/workflows/main.yml:153-162]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: `[.github/workflows/main.yml:1-68]()`

---

## 2. Multi-Platform and Multi-Graphics API Workflows

Platform and API-specific jobs build the engine core and run targeted test suites. For instance, Windows game tests execute across a matrix of graphics APIs (`Direct3D11`, `Direct3D12`, and `Vulkan`) on `windows-2025-vs2026` runners `[.github/workflows/test-windows-game.yml:89-96]`.

API-independent suites (such as physics, audio, and core serialization) run once via `Windows-Tests-Game-ApiNeutral` following successful completion of the D3D11 runtime build `[.github/workflows/main.yml:152-162]`. Non-Windows platforms maintain dedicated workflows:
- **Linux**: Uses `ubuntu-24.04` with Vulkan and Lavapipe `[.github/workflows/test-linux-game.yml:68-71]`.
- **macOS**: Targets `macos-26` running Xcode toolchain overrides and MoltenVK `[.github/workflows/test-macos-game.yml:68-74]`.
- **Android**: Dispatches an x86_64 KVM-accelerated emulator on Linux hosts `[.github/workflows/test-android-game.yml:78-85]`.
- **iOS**: Executes against iOS Simulator runtimes on macOS runners `[.github/workflows/test-ios-game.yml:79-90]`.

Sources: `[.github/workflows/test-windows-game.yml:89-96](), [.github/workflows/main.yml:108-141]()`

---

## 3. Lavapipe Software Rendering and Hardware Abstraction

Because GitHub-hosted runners lack dedicated physical GPUs, Stride's graphics tests rely on **Lavapipe** (`libvulkan_lvp.so`), the Mesa-based Vulkan software rasterizer.

In Linux and Android host environments, software rendering is enabled by setting `STRIDE_GRAPHICS_SOFTWARE_RENDERING: "1"` `[.github/workflows/test-linux-game.yml:72-74], [.github/workflows/test-android-game.yml:86-88]`. The workflows dynamically register Lavapipe as an Installable Client Driver (ICD) by locating the NuGet package `Stride.Dependencies.Lavapipe`, extracting its native library path, and generating a local `lvp_icd.json` configuration file pointed to by the `VK_DRIVER_FILES` environment variable `[.github/workflows/test-linux-game.yml:105-120]`.

Title: Lavapipe Driver Registration Pipeline
```mermaid
graph TD
    A["NuGetCache[.github/workflows/test-linux-game.yml:108-109]"] --> B["LocateLibVulkanLvp[.github/workflows/test-linux-game.yml:114]"]
    B --> C["GenerateIcdJson[.github/workflows/test-linux-game.yml:117-118]"]
    C --> D["SetVkDriverFiles[.github/workflows/test-linux-game.yml:119]"]
    D --> E["InitializeGraphicsDevice"]
    E --> F["OffscreenSoftwareRendering"]

    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: `[.github/workflows/test-linux-game.yml:72-124](), [.github/workflows/test-android-game.yml:86-157]()`

---

## 4. Flake Hunting and Test Iteration Framework

To diagnose intermittent test failures (flakiness) caused by timing or resource contention, test workflows such as `test-linux-simple.yml` and `test-windows-simple.yml` accept a `repeat` input parameter `[.github/workflows/test-linux-simple.yml:17-20], [.github/workflows/test-windows-simple.yml:17-20]`.

When `repeat` exceeds `1`, the test execution step loops over `dotnet test`, passing filter expressions and aborting immediately on the first non-zero exit code `[.github/workflows/test-linux-simple.yml:69-76], [.github/workflows/test-windows-simple.yml:64-76]`.

Title: Flake Hunting Loop Execution
```mermaid
graph TD
    A["WorkflowInputRepeat[.github/workflows/test-windows-simple.yml:17-20]"] --> B["LoopInitialization"]
    B --> C["DotnetTestExecution[.github/workflows/test-windows-simple.yml:66-71]"]
    C --> D{{"ExitCode == 0?"}}
    D -- Yes --> E{{"Remaining Iterations?"}}
    E -- Yes --> B
    E -- No --> F["SuiteSuccess"]
    D -- No --> G["AbortImmediately[.github/workflows/test-windows-simple.yml:72-75]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: `[.github/workflows/test-linux-simple.yml:17-77](), [.github/workflows/test-windows-simple.yml:17-76]()`

---

## 5. Crash Dump Collection and Diagnostics Architecture

When unhandled exceptions, managed crashes, or native faults occur during testing or editor screenshot rendering (`test-windows-editor.yml`), comprehensive diagnostic dumps are gathered across three separate mechanisms:
1. **.NET Runtime Dumps**: Configured via `DOTNET_DbgEnableMiniDump="1"` with `DOTNET_DbgMiniDumpType="4"` (Full Memory) and output paths directed to `TestResults/dotnet_%p.dmp` `[.github/workflows/test-windows-game.yml:107-109]`.
2. **Native Faults (Windows Error Reporting)**: Windows `LocalDumps` registry keys are configured to capture process memory into `TestResults/` upon unhandled native exceptions `[.github/workflows/test-windows-game.yml:122-132]`.
3. **Stride Crash Stores**: Asset compiler and GameStudio crashes are caught by `Stride.CrashReport` and stored in `STRIDE_CRASH_DIR` `[.github/workflows/test-windows-game.yml:106], [.github/workflows/test-windows-editor.yml:71]`.

Title: Crash Dump Capture Architecture
```mermaid
graph TD
    A["ProcessFault"] --> B{{"FaultCategory"}}
    B -- ManagedException --> C["DotnetCreateDump[.github/workflows/test-windows-game.yml:107-109]"]
    B -- NativeSEHFault --> D["WindowsErrorReporting[.github/workflows/test-windows-game.yml:125-132]"]
    B -- ApplicationCrash --> E["StrideCrashReport[.github/workflows/test-windows-game.yml:106]"]
    C --> F["SaveDumpToTestResults"]
    D --> F
    E --> F
    F --> G["UploadArtifactsGithubActions"]

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `[.github/workflows/test-windows-game.yml:102-132](), [.github/workflows/test-windows-editor.yml:67-91]()`

---

# Page: Development Tools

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

# Page: GameStudio Editor

# GameStudio Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/actions/setup-vulkan-windows/action.yml
- docs/build/plugins.md
- docs/editor/editors.md
- docs/editor/projects.md
- sources/assets/Stride.Core.Assets.Tests/Compilers/TestCompilerDeclaration.cs
- sources/assets/Stride.Core.Assets.Tests/TestAssetUpgrade.cs
- sources/assets/Stride.Core.Assets.Tests/TestDependencyVersionChanges.cs
- sources/assets/Stride.Core.Assets/AssetItemExtensions.cs
- sources/assets/Stride.Core.Assets/AssetMigration.cs
- sources/assets/Stride.Core.Assets/Compiler/AssetCompilerRegistry.cs
- sources/assets/Stride.Core.Assets/Editor/Annotations/DeclaredResources.cs
- sources/assets/Stride.Core.Assets/Editor/Annotations/EnumImageAttribute.cs
- sources/assets/Stride.Core.Assets/Editor/Annotations/StaticThumbnailAttribute.cs
- sources/assets/Stride.Core.Assets/Editor/Annotations/TypeImageAttribute.cs
- sources/assets/Stride.Core.Assets/PackageLoadingAssetFile.cs
- sources/assets/Stride.Core.Assets/PackageSession.DependencyVersions.cs
- sources/assets/Stride.Core.Assets/PackageSessionPublicHelper.cs
- sources/assets/Stride.Core.Assets/Serializers/AssetItemSerializer.cs
- sources/core/Stride.Core.Design.Tests/TestAssemblyContainer.cs
- sources/core/Stride.Core.Design/Reflection/AssemblyContainer.cs
- sources/core/Stride.Core.Tests/AssemblyRegistryTests.cs
- sources/core/Stride.Core.Tests/IO/DirectoryWatcherTests.cs
- sources/core/Stride.Core/Platform.cs
- sources/core/Stride.Core/Unsafe/StringMarshal.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssemblyReloading/GameStudioAssemblyReloader.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssemblyReloading/ReloadAssembliesOperation.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/AssetCompositeGameEditor/ViewModels/AssetCompositeEditorViewModel.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/AssetCompositeGameEditor/Views/AssetCompositeHierarchyTreeViewHelper.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/EntityHierarchyEditor/Game/EntityHierarchyEditorGame.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/GameEditor/Services/EditorGameController.DragDrop.cs
- sources/editor/Stride.Assets.Presentation.Wpf/AssetEditors/ProjectWatcher.cs
- sources/editor/Stride.Assets.Presentation.Wpf/Stride.Assets.Presentation.Wpf.sdpkg
- sources/editor/Stride.Assets.Presentation.Wpf/View/ImageDictionary.xaml
- sources/editor/Stride.Assets.Presentation.Wpf/ViewModel/CodeViewModel.cs
- sources/editor/Stride.Core.Assets.Editor.Tests/TestAssetsPluginDiscovery.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/CoreAssetsEditorPlugin.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Services/AssetsEditorPlugin.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Services/DeclaredImages.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Services/IEditorView.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Settings/InternalSettings.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/Themes/generic.xaml
- sources/editor/Stride.Core.Assets.Editor.Wpf/View/Controls/GridLogViewer.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/View/ValueConverters/TypeToResource.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/AssetViewModel.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/IAssetEditorViewModel.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/Logs/AssetLogScope.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/Logs/AssetLogSourceViewModel.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/Logs/AssetLogViewModel.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/PackageViewModel.cs
- sources/editor/Stride.Editor.Wpf/EditorGame/Game/EditorServiceGame.cs
- sources/editor/Stride.Editor.Wpf/Stride.Editor.Wpf.csproj
- sources/editor/Stride.Editor.Wpf/Thumbnails/GameStudioThumbnailService.cs
- sources/editor/Stride.Editor.Wpf/Thumbnails/ThumbnailBuiltEventArgs.cs
- sources/editor/Stride.Editor.Wpf/Thumbnails/ThumbnailCompilerBase.cs
- sources/editor/Stride.Editor.Wpf/Thumbnails/ThumbnailCompilerContext.cs
- sources/editor/Stride.Editor.Wpf/Thumbnails/ThumbnailGenerator.cs
- sources/editor/Stride.GameStudio.AutoTesting/GameStudioWindowNames.cs
- sources/editor/Stride.GameStudio.AutoTesting/GraphicsCaptureClient.cs
- sources/editor/Stride.GameStudio.AutoTesting/IUITestContext.cs
- sources/editor/Stride.GameStudio.AutoTesting/Program.cs
- sources/editor/Stride.GameStudio.AutoTesting/Stride.GameStudio.AutoTesting.csproj
- sources/editor/Stride.GameStudio.AutoTesting/UITestHost.cs
- sources/editor/Stride.GameStudio/AssetsEditors/AssetEditorsManager.cs
- sources/editor/Stride.GameStudio/Logs/BuildLogViewModel.cs
- sources/editor/Stride.GameStudio/Logs/GlobalLogBuffer.cs
- sources/editor/Stride.GameStudio/Plugin/StrideEditorPlugin.cs
- sources/editor/Stride.GameStudio/Program.cs
- sources/editor/Stride.GameStudio/Services/PluginService.cs
- sources/editor/Stride.GameStudio/View/GameStudioWindow.xaml
- sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs
- sources/engine/Stride.Assets.Tests/Stride.Assets.Tests.csproj
- sources/engine/Stride.Assets.Tests/TestAssetFileExtensionDeclarations.cs
- sources/engine/Stride.Assets.Tests/TestPluginPackageUpgrade.cs
- sources/engine/Stride.Graphics/Direct3D/Win32.cs
- sources/engine/Stride.Graphics/Direct3D12/SwapChainGraphicsPresenter.PresentThroughD3D11.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/WinPixNative.cs
- sources/engine/Stride.Graphics/DisplayRotation.cs
- sources/presentation/Stride.Core.Presentation.Wpf.Tests/TestDispatcher.cs
- tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj

</details>



## Purpose and Scope

This document details the architecture and implementation of **Stride GameStudio**, the primary integrated development environment (IDE) for creating and managing Stride game projects. GameStudio is a WPF-based Windows application providing visual editing tools, asset management, scene composition, debugging view models, and UI automation testing capabilities.

For details on the Stride Launcher, see [Stride Launcher](#6.2). For Visual Studio integration, see [Visual Studio Integration](#6.3). For asset compilation pipelines, see [Asset Compilation Pipeline](#4.2).

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:1-140]()

---

## Startup Architecture and `Program.cs`

The execution flow of GameStudio starts in `Program.Main`, which handles early safety checks, graphics API resolution, and delegates to `Program.Run` to initialize the WPF application instance and host window.

```mermaid
graph TB
    subgraph "Startup Flow"
        Main["Program.Main<br/>sources/editor/Stride.GameStudio/Program.cs:95"] --> GraphicsCheck["GraphicsApiSelector / HostResolver<br/>sources/editor/Stride.GameStudio/Program.cs:98-116"]
        GraphicsCheck --> Run["Program.Run<br/>sources/editor/Stride.GameStudio/Program.cs:126"]
        Run --> NativeCrash["NativeCrashReporting.Install<br/>sources/editor/Stride.GameStudio/Program.cs:134"]
        NativeCrash --> Mutex["HostInstanceMutex.Hold<br/>sources/editor/Stride.GameStudio/Program.cs:138"]
        Mutex --> AppInit["App Initialization & Dispatcher"]
    end
```
Sources: [sources/editor/Stride.GameStudio/Program.cs:72-141]()

Key features of the startup sequence include:
- **Startup Failure Dialog:** A module initializer (`ArmStartupFailureDialog` with `int.MinValue`) hooks `AppDomain.CurrentDomain.UnhandledException` prior to assembly resolution to guarantee an OS-level Win32 message box (`MessageBoxW`) if a critical assembly (such as MSBuild or Roslyn dependencies) fails to load [sources/editor/Stride.GameStudio/Program.cs:79-92]().
- **Graphics API Validation:** Validates persisted graphics API preferences and falls back safely if the preferred API is unavailable in the current build [sources/editor/Stride.GameStudio/Program.cs:98-116]().
- **Native Crash Hook:** Installs `Stride.CrashReport.NativeCrashReporting` to capture native access violations or GPU driver crashes that bypass managed exception handlers [sources/editor/Stride.GameStudio/Program.cs:133-134]().
- **Host Instance Mutex:** Acquires an instance mutex via `HostInstanceMutex.Hold` so that the Stride Launcher can track the running editor instance during uninstallation or updates [sources/editor/Stride.GameStudio/Program.cs:138]().

Sources: [sources/editor/Stride.GameStudio/Program.cs:72-141]()

---

## UI Framework, Theming, and AvalonDock Integration

GameStudio uses Windows Presentation Foundation (WPF) combined with **AvalonDock** for dockable tool windows and document panes.

### Window Initialization and Layout Management
The main editor window is represented by `GameStudioWindow`, which binds to a `GameStudioViewModel` instance [sources/editor/Stride.GameStudio/View/GameStudioWindow.xaml:20-22](). It initializes docking managers and asset editor services during startup.

```mermaid
graph TB
    subgraph "UI Shell Architecture"
        Window["GameStudioWindow.xaml<br/>Window / EditorWindow"] --> DataContext["EditorViewModel / GameStudioViewModel"]
        Window --> AvalonDock["AvalonDock DockingManager<br/>xcad:DockingManager"]
        AvalonDock --> LayoutMgr["DockingLayoutManager<br/>sources/editor/Stride.GameStudio/Layout/DockingLayoutManager.cs"]
        AvalonDock --> AssetMgr["AssetEditorsManager<br/>sources/editor/Stride.GameStudio/AssetsEditors/AssetEditorsManager.cs"]
        LayoutMgr --> ThemeSelect["ThemeSelector.xaml<br/>ExpressionDark / DarkSteel / Divided"]
    end
```
Sources: [sources/editor/Stride.GameStudio/View/GameStudioWindow.xaml:1-66]()

### Theming System
The UI utilizes resource dictionaries to apply themes and style data templates for modified assets. XAML data triggers and templates control tab styling and dirty indicators (`*`) for modified assets directly inside header templates [sources/editor/Stride.GameStudio/View/GameStudioWindow.xaml:28-66]().

Sources: [sources/editor/Stride.GameStudio/View/GameStudioWindow.xaml:1-66]()

---

## Asset and Scene Editors Management

The `AssetEditorsManager` class manages opened asset editors, coordinating between the dock layout system and active asset view models [sources/editor/Stride.GameStudio/AssetsEditors/AssetEditorsManager.cs:1-177]().

- **Opened Assets Tracking:** Maintains a dictionary mapping `AssetViewModel` instances to active editor view models [sources/editor/Stride.GameStudio/AssetsEditors/AssetEditorsManager.cs:30-45]().
- **Editor Instantiation:** Dynamically opens specialized editors for curves, prefabs, scenes, materials, and scripts inside AvalonDock anchorables.
- **Cleanup and Closure:** Handles workspace cleanup when asset windows are closed or project sessions are destroyed [sources/editor/Stride.GameStudio/AssetsEditors/AssetEditorsManager.cs:133-177]().

Sources: [sources/editor/Stride.GameStudio/AssetsEditors/AssetEditorsManager.cs:1-177]()

---

## Debugging, Live Scripting, and Project Building (`DebuggingViewModel`)

The `DebuggingViewModel` manages script compilation, assembly reloading, project building, and output logging within GameStudio [sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs:40-60]().

```mermaid
graph TB
    subgraph "Debugging and Build Flow"
        DebugVM["DebuggingViewModel<br/>sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs"] --> BuildCmd["BuildProjectCommand / StartProjectCommand"]
        DebugVM --> LivePlay["LivePlayProjectCommand"]
        DebugVM --> ReloadAsm["ReloadAssembliesCommand"]
        BuildCmd --> VSProjectHelper["VSProjectHelper.GetOrCompileProjectAssembly<br/>sources/assets/Stride.Core.Assets/VSProjectHelper.cs:85"]
        VSProjectHelper --> MSBuild["Microsoft.Build Engine"]
    end
```
Sources: [sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs:40-96]()

- **Logging Streams:** Exposes separate `BuildLog`, `ProjectLog`, and `LiveScriptingLog` view models to aggregate compiler diagnostics and assembly reload messages [sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs:65-70]().
- **Project Building:** Integrates with MSBuild helpers to trigger out-of-process builds and track assembly target outputs [sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs:77-80]().

Sources: [sources/editor/Stride.GameStudio/ViewModels/DebuggingViewModel.cs:40-96]()

---

## UI Automation Testing (`Stride.GameStudio.AutoTesting`)

Stride includes an automated UI testing framework (`Stride.GameStudio.AutoTesting`) that hosts GameStudio in-process to run integration and visual regression tests [sources/editor/Stride.GameStudio.AutoTesting/Program.cs:12-19]().

```mermaid
graph TB
    subgraph "UI Automation Architecture"
        AutoTestProg["Stride.GameStudio.AutoTesting.Program<br/>sources/editor/Stride.GameStudio.AutoTesting/Program.cs:24"] --> RunCall["Stride.GameStudio.Program.Run<br/>sources/editor/Stride.GameStudio.AutoTesting/Program.cs:136"]
        RunCall --> UITestHost["UITestHost<br/>sources/editor/Stride.GameStudio.AutoTesting/UITestHost.cs:49"]
        UITestHost --> Polling["HasReadyWindow Polling Loop<br/>sources/editor/Stride.GameStudio.AutoTesting/UITestHost.cs:98"]
        Polling --> TestFixture["RunTest / IUITest Fixtures"]
    end
```
Sources: [sources/editor/Stride.GameStudio.AutoTesting/Program.cs:23-143]()

- **Headless Software Rendering:** Sets environment variables (`STRIDE_GRAPHICS_SOFTWARE_RENDERING=1`) during initialization to allow execution on CI runners lacking physical GPU outputs [sources/editor/Stride.GameStudio.AutoTesting/Program.cs:23-29]().
- **Window Polling:** The `UITestHost` polls the WPF `Application.Current.Windows` collection until a recognized ready window (`GameStudioWindow` or `ProjectSelectionWindow`) appears [sources/editor/Stride.GameStudio.AutoTesting/UITestHost.cs:60-147]().
- **Fixture Execution:** Loads user test assemblies via reflection, locates `[UITest]` attributes, and executes test routines against the live UI dispatcher context [sources/editor/Stride.GameStudio.AutoTesting/UITestHost.cs:149-161]().

Sources: [sources/editor/Stride.GameStudio.AutoTesting/Program.cs:23-143](), [sources/editor/Stride.GameStudio.AutoTesting/UITestHost.cs:49-147]()

---

## Crash Reporting and Diagnostics

When an unhandled exception or critical failure occurs within GameStudio, diagnostic reporting helpers gather session metadata before submitting crash information.

- **Diagnostic Payload:** Collects application metadata, current Stride and GameStudio versions, rendering profiles, open assets, recent user action history, and active transaction stacks via reflection.
- **Environment Details:** Appends current directory, command-line arguments, OS description, CPU specifications, memory metrics, and graphics adapter details.

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:1-140]()

---

# Page: Stride Launcher

# Stride Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/launcher/README.md
- docs/launcher/cross-platform.md
- docs/launcher/lifecycle.md
- docs/launcher/packaging.md
- docs/launcher/port-status.md
- docs/launcher/self-update.md
- docs/launcher/settings.md
- docs/launcher/versions.md
- docs/launcher/viewmodels.md
- docs/launcher/views.md
- sources/assets/Stride.Core.Packages/NugetStore.cs
- sources/launcher/Stride.Launcher.Release.targets
- sources/launcher/Stride.Launcher.Tests/Helpers/InMemoryLauncherSettings.cs
- sources/launcher/Stride.Launcher.Tests/SelfUpdaterTests.cs
- sources/launcher/Stride.Launcher.Tests/StrideDevVersionTests.cs
- sources/launcher/Stride.Launcher.Tests/UninstallTests.cs
- sources/launcher/Stride.Launcher/App.axaml
- sources/launcher/Stride.Launcher/Assets/Images/robot-sunset.png
- sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs
- sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx
- sources/launcher/Stride.Launcher/LauncherArguments.cs
- sources/launcher/Stride.Launcher/PackageLauncher-Debug.bat
- sources/launcher/Stride.Launcher/Services/GameStudioSettings.cs
- sources/launcher/Stride.Launcher/Services/ILauncherSettingsService.cs
- sources/launcher/Stride.Launcher/Services/LauncherHttpClient.cs
- sources/launcher/Stride.Launcher/Services/LauncherSettings.cs
- sources/launcher/Stride.Launcher/Services/LauncherSettingsService.cs
- sources/launcher/Stride.Launcher/Services/SelfUpdater.cs
- sources/launcher/Stride.Launcher/Services/StridePackageReferences.cs
- sources/launcher/Stride.Launcher/Services/UninstallHelper.cs
- sources/launcher/Stride.Launcher/Stride.Launcher.nuspec
- sources/launcher/Stride.Launcher/ViewModels/DocumentationPageViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/NewsPageViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/OpenWithOption.cs
- sources/launcher/Stride.Launcher/ViewModels/PackageVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/RecentProjectViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/ReleaseNotesViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideDevVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideStoreVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/VsixVersionViewModel.cs
- sources/launcher/Stride.Launcher/Views/Icons.axaml
- sources/launcher/Stride.Launcher/Views/MainView.axaml
- sources/launcher/Stride.Launcher/Views/MainWindow.axaml
- sources/launcher/Stride.Launcher/Views/MainWindow.axaml.cs

</details>





## Purpose and Scope

The Stride Launcher is a standalone, cross-platform Avalonia-based desktop application (`Stride.Launcher`) that manages multiple Stride game engine installations, orchestrates NuGet version management, handles Visual Studio extension (VSIX) deployment, tracks recent projects, and implements an automated self-update mechanism [sources/launcher/Stride.Launcher/Launcher.cs:23-46](), [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:20-24](), [docs/launcher/port-status.md:1-15](). It serves as the primary entry point for developers using the Stride engine, abstracting complex package dependency resolution into a reactive UI interface.

Sources: [sources/launcher/Stride.Launcher/Launcher.cs:23-46](), [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:20-24](), [docs/launcher/port-status.md:1-15]()

---

## Architecture Overview

The launcher architecture is built upon Avalonia 12 MVVM patterns, separating the application lifecycle (`Launcher.cs`), presentation views (`MainView.axaml`), business logic controllers (`MainViewModel.cs`), and NuGet infrastructure integrations (`NugetStore.cs`) [sources/launcher/Stride.Launcher/Launcher.cs:30-79](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:1-15](), [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:23-84](), [sources/assets/Stride.Core.Packages/NugetStore.cs:34-85]().

Diagram: "LauncherArchitectureAndDataFlow"
```mermaid
graph TB
    subgraph "Application Entry & Lifecycle"
        LauncherMain["Launcher.Main(string[] args)<br/>sources/launcher/Stride.Launcher/Launcher.cs"]
        FileLockMutex["FileLock.TryLock<br/>Single-Instance Mutex"]
        AppLifecycle["Program.RunNewApp&lt;App&gt;<br/>Avalonia Lifecycle"]
    end

    subgraph "UI & Presentation Layer"
        MainView["MainView.axaml<br/>UserControl"]
        MainViewModel["MainViewModel<br/>sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs"]
        SelfUpdateWin["SelfUpdateWindow<br/>Progress & Lock"]
    end

    subgraph "Services & Engines"
        NugetStore["NugetStore<br/>sources/assets/Stride.Core.Packages/NugetStore.cs"]
        SelfUpdater["SelfUpdater<br/>sources/launcher/Stride.Launcher/Services/SelfUpdater.cs"]
        UninstallHelper["UninstallHelper<br/>Cleanup Service"]
    end

    subgraph "External Stores & Storage"
        NuGetRepo["NuGet.org / Local Cache<br/>Global Packages Folder"]
        SettingsService["ILauncherSettingsService<br/>User Configurations"]
    end

    LauncherMain --> FileLockMutex
    FileLockMutex --> AppLifecycle
    AppLifecycle --> MainView
    MainView --> MainViewModel
    MainViewModel --> NugetStore
    MainViewModel --> SelfUpdater
    MainViewModel --> UninstallHelper
    MainViewModel --> SettingsService
    NugetStore --> NuGetRepo
    SelfUpdater --> NugetStore
```

Sources: [sources/launcher/Stride.Launcher/Launcher.cs:30-79](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:1-15](), [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:23-84](), [sources/assets/Stride.Core.Packages/NugetStore.cs:34-85](), [sources/launcher/Stride.Launcher/Services/SelfUpdater.cs:18-73]()

---

## Core Components and MainViewModel

The root controller of the application is `MainViewModel`, inheriting from `DispatcherViewModel` and implementing `IPackagesLogger` [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:20-24](). It manages state regarding engine versions, VSIX integration extensions (`VsixPackage2019`, `VsixPackage2022`), online status, and recent project bindings [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:48-84]().

### Key Properties and Commands

| Property / Command | Type | Role / Implementation |
|---|---|---|
| `ActiveVersion` | `StrideVersionViewModel?` | Tracks currently selected engine build; controls `StartStudioCommand` availability [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:118-132]() |
| `StrideVersions` | `IEnumerable<StrideVersionViewModel>` | Observable collection of local store and development engine versions [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:26-112]() |
| `InstallLatestVersionCommand` | `ICommandBase` | Triggers download and installation of the latest engine release [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:64]() |
| `StartStudioCommand` | `ICommandBase` | Launches GameStudio using the active engine build [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:72]() |
| `ReconnectCommand` | `ICommandBase` | Resets offline status and re-runs `FetchOnlineData()` [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:66-71]() |

Sources: [sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs:20-132]()

---

## NuGet Version Management and NugetStore

Package version management is heavily dependent on `NugetStore`, which acts as an abstraction over NuGet client libraries (`NuGet.Protocol`, `NuGet.Packaging`, `NuGet.Configuration`) [sources/assets/Stride.Core.Packages/NugetStore.cs:4-22]().

### Initialization and Package Source Management

Upon initialization, `NugetStore` loads default settings, filters obsolete or deleted local development sources, and locates the user packages folder [sources/assets/Stride.Core.Packages/NugetStore.cs:63-73]().

Diagram: "NugetStoreInitializationFlow"
```mermaid
graph LR
    NugetStoreInit["NugetStore constructor<br/>sources/assets/Stride.Core.Packages/NugetStore.cs"] --> LoadSettings["NuGet.Configuration.Settings.LoadDefaultSettings"]
    LoadSettings --> CleanSources["RemoveDeletedSources & RemoveSources<br/>Prunes obsolete Xenko / Stride Dev items"]
    CleanSources --> ResolvePath["SettingsUtility.GetGlobalPackagesFolder<br/>Locates ~/.nuget/packages"]
    ResolvePath --> InitResolver["FallbackPackagePathResolver<br/>Configures Fallback Paths"]
    InitResolver --> SourceProvider["NugetSourceRepositoryProvider<br/>V3 Protocol Integration"]
```

Sources: [sources/assets/Stride.Core.Packages/NugetStore.cs:58-85]()

### Main Package Identifiers

`NugetStore` tracks main product packages and extension components, such as `Stride.GameStudio`, `Stride.GameStudio.Avalonia.Desktop`, and `Stride.VisualStudio.Package` [sources/assets/Stride.Core.Packages/NugetStore.cs:155-164]().

Sources: [sources/assets/Stride.Core.Packages/NugetStore.cs:155-164]()

---

## Self-Update Mechanism

The `SelfUpdater` service coordinates self-updates for the launcher executable by querying package metadata, enforcing update rules, downloading staging assets, and swapping binaries [sources/launcher/Stride.Launcher/Services/SelfUpdater.cs:18-73]().

### Update Workflow and Rules

`SelfUpdater` parses update configurations embedded within package descriptions using regular expressions, supporting checkpoints, forced re-installs, and pre-release tracking [sources/launcher/Stride.Launcher/Services/SelfUpdater.cs:143-170]().

Diagram: "SelfUpdateExecutionSequence"
```mermaid
sequenceDiagram
    participant MainVM as "MainViewModel"
    participant Updater as "SelfUpdater"
    participant Store as "NugetStore"
    participant FileSys as "FileSystem / .old"

    MainVM->>Updater: SelfUpdate(services, store, includePrerelease)
    Updater->>FileSys: DeleteOldFiles() (Removes .old binaries)
    Updater->>Store: GetUpdates("Stride.Launcher", currentVersion)
    Store-->>Updater: Candidate Version & Description Rules
    
    alt Update Available
        Updater->>Store: InstallPackage("Stride.Launcher", candidateVersion)
        alt Reinstall Required (reinstall-below)
            Updater->>Updater: DownloadAndInstallNewVersion(strideInstallerUrl)
        else Binary Swap
            Updater->>FileSys: Rename current exe to exe.old
            Updater->>FileSys: Copy new files into place
            Updater->>Updater: RestartApplication() (/UpdateTargets)
        end
    end
```

Sources: [sources/launcher/Stride.Launcher/Services/SelfUpdater.cs:57-131](), [sources/launcher/Stride.Launcher/Stride.Launcher.nuspec:11-18]()

---

## Cross-Platform Single-Instance and Lifecycle

To enforce single-instance execution across supported operating systems (Windows and Linux), the launcher uses a cross-platform `FileLock` instead of legacy Win32 named mutexes [docs/launcher/port-status.md:13, 31]().

- **Lock Mechanism**: Acquired via `FileLock.TryLock()` inside `EditorPath.DefaultTempPath` (`launcher.lock`) [sources/launcher/Stride.Launcher/Launcher.cs:66-68]().
- **Process Arguments**: Handled by `Launcher.ProcessArguments(args)`, supporting `/Uninstall`, `/Quiet`, and update routing flags [sources/launcher/Stride.Launcher/Launcher.cs:108-132]().
- **Uninstallation**: Managed via `Launcher.Uninstall()` or quiet uninstallation (`UninstallQuiet`), which skips single-instance locks and cleans up leftover files without displaying blocking windows if running non-interactively (e.g., via Intune or system accounts) [sources/launcher/Stride.Launcher/Launcher.cs:56-59, 142-154]().

Sources: [sources/launcher/Stride.Launcher/Launcher.cs:56-154](), [docs/launcher/port-status.md:13, 31]()

---

# Page: Visual Studio Integration

# Visual Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/Directory.Packages.props
- sources/assets/Stride.AssetCompiler/Stride.AssetCompiler.csproj
- sources/assets/Stride.Core.Assets.Quantum/Stride.Core.Assets.Quantum.csproj
- sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj
- sources/assets/Stride.Core.Packages/Stride.Core.Packages.csproj
- sources/core/Stride.Core.CompilerServices.Tests/Stride.Core.CompilerServices.Tests.csproj
- sources/core/Stride.Core.Design/Stride.Core.Design.csproj
- sources/core/Stride.Core.Tasks/Stride.Core.Tasks.csproj
- sources/editor/Stride.Assets.Presentation.Wpf/Stride.Assets.Presentation.Wpf.csproj
- sources/editor/Stride.GameStudio/Stride.GameStudio.csproj
- sources/engine/Stride.Assets/Stride.Assets.csproj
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
- sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj
- sources/tools/Stride.PackageInstall/Program.cs
- sources/tools/Stride.PackageInstall/Stride.PackageInstall.csproj
- sources/tools/Stride.VisualStudio.Commands.Interfaces/Stride.VisualStudio.Commands.Interfaces.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.nuspec
- sources/tools/Stride.VisualStudio.PackageInstall/Program.cs
- sources/tools/Stride.VisualStudio.PackageInstall/Stride.VisualStudio.PackageInstall.csproj

</details>



## Purpose and Scope

The Visual Studio Integration system provides out-of-process Visual Studio extensions (`Stride.VisualStudio.Package`) built on the `Microsoft.VisualStudio.Extensibility` SDK. It bridges modern IDE workflows with Stride projects by managing version resolution via `ProjectVersionReader`, bundling the `Stride.Cli` framework-dependent toolset, automating package/prerequisite installation via `Stride.PackageInstall`, and resolving engine assemblies dynamically through `NuGetAssemblyResolver` and `RestoreHelper`.

For details on the Stride CLI toolset, see [Stride CLI and Command-Line Tools](#1.3). For information on MSBuild integration and targets, see [Build Configuration and Targets](#5.1).

---

## System Architecture and VSIX Package Structure

The Visual Studio extension is implemented in `sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj`. Unlike legacy in-process VSIX extensions, modern Stride extensions target `.NET 8` (`net8.0-windows8.0`) to run on the out-of-process Visual Studio Extensibility host runtime [sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:4-6].

### Natural Language Space to Code Entity Space Mapping (Extension Structure)

```mermaid
graph TD
    subgraph NaturalLanguage ["Natural Language Space"]
        A["Visual Studio Extension Package"]
        B["CLI Tool Bundling Target"]
        C["Version Reader Component"]
        D["Package Installer Utility"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["Stride.VisualStudio.Package.csproj"]
        F["BundleStrideCli"]
        G["ProjectVersionReader.cs"]
        H["Stride.PackageInstall / Program.cs"]
    end

    A -->|"implemented in"| E
    B -->|"defined by"| F
    C -->|"shared via"| G
    D -->|"orchestrated by"| H
```
Sources: `sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:1-68`, `sources/shared/Stride.NuGetResolver/ProjectVersionReader.cs:1-40`, `sources/tools/Stride.PackageInstall/Program.cs:1-51`

### VSIX Compilation and CLI Bundling Pipeline

During build time, the extension bundles the `Stride.Cli` tool into the VSIX package under `tools/stride/`. This is orchestrated by the `BundleStrideCli` MSBuild target inside `sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj`, which invokes `dotnet publish` on `Stride.Cli` targeting `.NET 10` [sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:54-68].

```mermaid
graph TD
    Start["Build Stride.VisualStudio.Package"] --> Resolve["ResolveProjectReferences"]
    Resolve --> Publish["Exec: dotnet publish Stride.Cli (-f net10.0)"]
    Publish --> Bundle["Gather Output Files into Intermediate Directory"]
    Bundle --> Embed["IncludeInVSIX = true under tools/stride/"]
    Embed --> VSIX["Generate Stride.vsix Output"]
```
Sources: `sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:44-68`

---

## Version Resolution and Project Integration

To interact correctly with multi-version Stride workspaces, the extension leverages shared components like `ProjectVersionReader` to inspect solution files and project configurations using `Microsoft.VisualStudio.SolutionPersistence` [sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:33-36].

* **`ProjectVersionReader`**: Parses project files and solution structures to identify the targeted Stride engine version [sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:38-38].
* **Embedded UI Elements**: The extension embeds custom XAML user controls such as `VersionPickerControl.xaml` and `ShaderRegenControl.xaml` as embedded resources to render extension tool windows and dialogs inside Visual Studio [sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:25-28].

Sources: `sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj:21-39`, `sources/shared/Stride.NuGetResolver/ProjectVersionReader.cs:1-45`

---

## Package Installation Automation (`Stride.PackageInstall`)

The `Stride.PackageInstall` utility (`sources/tools/Stride.PackageInstall/Program.cs`) automates the setup, repair, and prerequisites deployment for Stride extensions and dependencies.

### Installation Flow and Error Handling

```mermaid
sequenceDiagram
    participant CLI as "Package Installer CLI"
    participant Prog as "Stride.PackageInstall / Program.cs"
    participant Prereq as "install-prerequisites.exe"
    
    CLI->>Prog: Main(args: [/install | /repair])
    Prog->>Prereq: Check File.Exists(prerequisitesInstallerPath)
    alt Prereq Exists
        Prog->>Prereq: RunProgramAndAskUntilSuccess()
        Prereq-->>Prog: Process ExitCode != 0 or Win32Exception (UAC 1223)
        Prog->>Prog: Handle UAC / Exit Code Error
        Prog-->>CLI: Prompt User via MessageBox / Retry
    end
```
Sources: `sources/tools/Stride.PackageInstall/Program.cs:1-87`

Key implementation behaviors in `Program.cs`:
* **Argument Parsing**: Evaluates command-line parameters (`/install`, `/repair`, `/uninstall`) [sources/tools/Stride.PackageInstall/Program.cs:23-42]().
* **Prerequisite Execution**: Locates and executes `install-prerequisites.exe`, wrapping process execution with robust error management.
* **UAC Handling**: Catches `Win32Exception` (specifically native error code `1223` representing user cancellation or UAC decline/timeout) and presents retry dialogs through `MessageBox` [sources/tools/Stride.PackageInstall/Program.cs:73-81]().

Sources: `sources/tools/Stride.PackageInstall/Program.cs:1-87`

---

## NuGet Assembly Resolver and Dependency Management

The IDE integration and editor tools rely on `Stride.NuGetResolver` (shared across `Stride.Launcher`, `Stride.Cli`, and editor components) to resolve missing assembly references dynamically at runtime via NuGet package graphs.

### Natural Language Space to Code Entity Space Mapping (Resolver Subsystem)

```mermaid
graph TD
    subgraph NaturalLanguage ["Natural Language Space"]
        A["Assembly Resolver Core"]
        B["Package Restore Helper"]
        C["MSBuild Targets & Bootstrap"]
        D["Dev-Redirect Evaluator"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["NuGetAssemblyResolver.cs"]
        F["RestoreHelper.cs"]
        G["Stride.NuGetResolver.Targets"]
        H["TryResolveDevRedirect()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:14-80`, `sources/shared/Stride.NuGetResolver/RestoreHelper.cs:24-88`, `sources/shared/Stride.NuGetResolver.Targets/Stride.NuGetResolver.Targets.projitems:1-37`

### Assembly Resolution and Restore Flow

`NuGetAssemblyResolver` hooks into `AssemblyLoadContext.Default.Resolving` to intercept missing assembly requests, initializing a fallback mechanism that evaluates target frameworks and restores required packages synchronously [sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:35-81].

```mermaid
sequenceDiagram
    participant App as "App / Extension Runtime"
    participant ALC as "AssemblyLoadContext.Default"
    participant NAR as "NuGetAssemblyResolver.cs"
    participant RH as "RestoreHelper.cs"
    
    App->>ALC: Resolving missing assembly (AssemblyName)
    ALC->>NAR: Trigger Resolving event handler
    NAR->>NAR: Check assembliesResolved flag & lock
    NAR->>RH: RestoreHelper.Restore(logger, nugetFramework, rid, packageName, versionRange)
    RH-->>NAR: Return RestoreResult & LockFile
    NAR->>RH: ListAssemblies(lockFile, graphicsApi)
    RH->>HGuideline: TryResolveDevRedirect() checks local build stubs
    HGuideline-->>RH: Resolved HintPath or Package Assembly Path
    RH-->>NAR: Complete assembly paths list
    NAR-->>ALC: Load and return resolved Assembly
```
Sources: `sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:79-138`, `sources/shared/Stride.NuGetResolver/RestoreHelper.cs:26-153`

* **`RestoreHelper.ListAssemblies`**: Iterates through lock file libraries, checking for graphics API-specific dependencies or local development redirects (`TryResolveDevRedirect`) to correctly load assemblies from source trees or package caches [sources/shared/Stride.NuGetResolver/RestoreHelper.cs:26-88].
* **`TryResolveDevRedirect`**: Inspects package build props (e.g., `build/<PackageId>.props`) for `StrideDevRedirect` flags, mapping MSBuild properties like `$(StrideDevRoot)` and `$(StrideGraphicsApi)` to actual binaries on disk [sources/shared/Stride.NuGetResolver/RestoreHelper.cs:90-153].
* **`Stride.NuGetResolver.Targets`**: MSBuild target file that automates module initializer generation (`NuGetResolverModuleInitializerGenerate`) and aggregates resolver bootstrap assemblies into the NuGet package structure (`_StrideIncludeNuGetResolver` and `_StrideIncludeNuGetResolverInTools`) [sources/shared/Stride.NuGetResolver.Targets/Stride.NuGetResolver.Targets.projitems:25-78].

Sources: `sources/shared/Stride.NuGetResolver/NuGetAssemblyResolver.cs:1-138`, `sources/shared/Stride.NuGetResolver/RestoreHelper.cs:1-153`, `sources/shared/Stride.NuGetResolver.Targets/Stride.NuGetResolver.Targets.projitems:1-79`

---

# Page: Project Templates and Code Upgraders

# Project Templates and Code Upgraders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/CODE_OF_CONDUCT.md
- .github/workflows/changes.yml
- .github/workflows/release-samples.yml
- README.md
- THIRD-PARTY-NOTICES.md
- docs/build/README.md
- docs/build/versioning.md
- sources/assets/Stride.Core.Assets/CodeUpgrade/CodeUpgradeRunner.cs
- sources/assets/Stride.Core.Assets/UpgradeBackup.cs
- sources/editor/Stride.GameStudio/View/AboutPage.xaml.cs
- sources/engine/Stride.Assets.Tests/TestAudioProjectUpgrade.cs
- sources/engine/Stride.Assets.Tests/TestCodeUpgrade.cs
- sources/engine/Stride.Assets/CodeUpgrade/CodePackageUpgrader.cs
- sources/engine/Stride.Assets/CodeUpgrade/CodeUpgradeApi.cs
- sources/engine/Stride.Assets/CodeUpgrade/CodeUpgrades.cs
- sources/engine/Stride.Assets/CodeUpgrade/ProjectUpgrades.cs
- sources/engine/Stride.Assets/CodeUpgrade/RoslynCodeUpgradeRunner.cs
- sources/engine/Stride.Assets/CodeUpgrade/SymbolRewriteEngine.cs
- sources/engine/Stride.Assets/StridePackageUpgrader.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateBridge.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateRegistry.cs
- sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.PackageInfo.targets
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

This page documents the architecture and implementation of Stride's project template packages, the `dotnet new` template integration bridge, the `TemplatePreprocessor` build-time tool, and the Roslyn-driven code and project upgrade tooling (`StridePackageUpgrader` and `SymbolRewriteEngine`). These systems allow Stride to package games, starters, samples, and asset packs for standard .NET tooling while providing automated, semantic source-code migrations when upgrading projects across engine versions.

---

## 1. Project Templates Architecture and the `dotnet new` Bridge

Stride packages its game templates, starters, tutorials, and asset packs as standard NuGet packages (`Stride.Templates.Games`, `Stride.Templates.Games.Starters`, `Stride.Templates.Samples`, and `Stride.Templates.AssetPacks`) that integrate directly into the .NET `dotnet new` template engine. 

The editor (`GameStudio`) interacts with this ecosystem through an in-process host wrapper called `DotNetNewTemplateRegistry`, which instantiates templates via `DotNetNewTemplateGenerator`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Sample Directory"] -->|"--preprocess-template"| B["Staged Template Package (.nupkg)"]
        B -->|"dotnet new install"| C["Isolated Template Engine Registry"]
        C -->|"New Project Dialog"| D["Generated Game Project"]
    end

    subgraph "Code Entity Space"
        A --> E["Stride.TemplateGenerator.TemplatePreprocessor"]:::cls
        E -->|Writes template.json & files| B
        B --> F["Stride.Assets.Templates.DotNetNewTemplateRegistry"]:::cls
        F -->|Bootstrapper API| C
        C --> G["Stride.Assets.Templates.DotNetNewTemplateGenerator"]:::cls
        G -->|InstantiateFiles & Upgrade| D
    end

    classDef cls fill:none,stroke:#000,stroke-width:2px;
```
**Sources:**
- `sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:20-153` [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:20-153]()
- `sources/templates/README.md:1-53` [sources/templates/README.md:1-53]()

---

## 2. Template Preprocessing (`TemplatePreprocessor`)

Raw sample directories inside the Stride repository cannot be consumed directly by `dotnet new` due to hardcoded namespace names, specific project GUIDs, and engine version bindings. The `Stride.TemplateGenerator` console tool executes a preprocessing step via `TemplatePreprocessor` to transform raw inputs into staged template directories.

### Preprocessing Pipeline Steps
1. **GUID Replacement**: Scans text files using `TemplatePreprocessor.GuidRegex` to replace static project GUIDs with unique dynamic placeholders, preserving reserved .NET solution/project type GUIDs defined in `TemplatePreprocessor.ReservedGuids` [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:25-41]().
2. **Source Name Normalization**: Renames project-specific literal namespaces and references (e.g., `CSharpBeginner`) to `MyTemplate` across all source files, directories, and configuration manifests [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:105-115]().
3. **Engine Version Stamping**: Stamps the target engine version into staged `.csproj` files via the `EngineVersion` property (`$EngineVersion$`) and updates `Stride.*` package references [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:84-93]().
4. **Platform Template Injection**: Optionally merges platform-specific executable subdirectories (`MyTemplate.Windows`, `MyTemplate.Linux`, etc.) from a reference template if the source sample lacks them [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:124-129]().

```mermaid
graph TD
    RawSample["Raw Sample Directory"] --> Scan["TemplatePreprocessor.GuidRegex Scan"]
    Scan --> Replace["ReservedGuids Filtering"]
    Replace --> Norm["Source Name Normalization"]
    Norm --> Stamp["EngineVersion Stamping"]
    Stamp --> Inject["Platform Template Injection"]
    Inject --> Staged["Staged dotnet new Package"]

    classDef cls fill:none,stroke:#000,stroke-width:2px;
```
**Sources:**
- `sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:23-153` [sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs:23-153]()
- `sources/tools/Stride.TemplateGenerator/Program.cs:59-81` [sources/tools/Stride.TemplateGenerator/Program.cs:59-81]()

---

## 3. Template Instantiation and Session Integration

When instantiating a template, `DotNetNewTemplateGenerator` executes a three-phase generation sequence defined in its main instantiation pipeline:

| Phase | Method | Description |
| :--- | :--- | :--- |
| **1. File Instantiation** | `InstantiateFiles` | Invokes the underlying `dotnet new` engine via `DotNetNewTemplateRegistry` to extract files to disk. |
| **2. Project Upgrading** | `UpgradeGeneratedProjects` | Runs package upgraders on older content to migrate assets and code structures. |
| **3. Session Integration** | `IntegrateIntoSession` | Loads the generated `.sdpkg` and its sub-projects into the active `PackageSession`. |

### Platform Management (`UpdatePlatformsGenerator`)
The `UpdatePlatformsGenerator` class manages platform-specific executable projects (e.g., Android, iOS, Windows) by driving the `stride-game` template with an `updateOnly` parameter [sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs:17-25](). It computes differences between installed and selected platforms, invoking project addition, removal, or forced regeneration [sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs:97-124]().

**Sources:**
- `sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs:32-133` [sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs:32-133]()
- `sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs:17-125` [sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs:17-125]()

---

## 4. Code Upgraders and Roslyn-Driven Refactoring Engine

When a Stride project is loaded with an older engine version, `StridePackageUpgrader` coordinates package and code migrations. While asset migrations handle YAML structure changes, source-code migrations are driven by a Roslyn-based semantic refactoring engine (`SymbolRewriteEngine`) defined in `StridePackageUpgrader.DeclareUpgrades` [sources/engine/Stride.Assets/StridePackageUpgrader.cs:31-94]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    H["Old Project Source (.cs)"] -->|"StridePackageUpgrader.DeclareUpgrades"| I["Version-Gated Code Migration"]
    I -->|"Refactored Code"| J["Updated Project Compilation"]
    end

    subgraph "Code Entity Space"
    H --> K["Microsoft.CodeAnalysis.Solution"]:::cls
    K --> L["Stride.Assets.SymbolRewriteEngine"]:::cls
    L -->|"SymbolFinder.FindReferencesAsync"| M["Microsoft.CodeAnalysis.Editing.DocumentEditor"]
    M --> J
    end

    classDef cls fill:none,stroke:#000,stroke-width:2px;
```
**Sources:**
- `sources/engine/Stride.Assets/StridePackageUpgrader.cs:31-129` [sources/engine/Stride.Assets/StridePackageUpgrader.cs:31-129]()

### Key Classes and Fluent API Helpers
- **`StridePackageUpgrader`**: Inherits from `CodePackageUpgrader`, mapping version boundaries (e.g., `4.4.0.0`) to specific symbol rewrites [sources/engine/Stride.Assets/StridePackageUpgrader.cs:31-94]().
- **`CodeUpgrades`**: Provides a fluent factory API (`PropertyToMethod`, `MethodToProperty`, `ParameterRename`, `StaticMemberMove`) for declaring symbol transformations without relying on fragile string replacements.
- **`SymbolRewriteEngine`**: Resolves old symbols against target project compilations, tracks references across user source files using `SymbolFinder.FindReferencesAsync`, and applies batch edits transactionally via `DocumentEditor`.

**Sources:**
- `sources/engine/Stride.Assets/StridePackageUpgrader.cs:31-129` [sources/engine/Stride.Assets/StridePackageUpgrader.cs:31-129]()

---

# Page: Crash Reporting and Diagnostics

# Crash Reporting and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .github/workflows/nightly.yml
- sources/assets/Stride.AssetCompiler/CompilerCrashCapture.cs
- sources/assets/Stride.AssetCompiler/PackageBuilder.cs
- sources/core/Stride.Core.Design/Windows/AppHelper.cs
- sources/crashreport/Stride.CrashReport.TestProbe/Program.cs
- sources/crashreport/Stride.CrashReport.TestProbe/Stride.CrashReport.TestProbe.csproj
- sources/crashreport/Stride.CrashReport.Tests/CrashCaptureTests.cs
- sources/crashreport/Stride.CrashReport.Tests/ReporterStoreTests.cs
- sources/crashreport/Stride.CrashReport/CrashPolicy.cs
- sources/crashreport/Stride.CrashReport/CrashReportAnonymizer.cs
- sources/crashreport/Stride.CrashReport/CrashReportData.cs
- sources/crashreport/Stride.CrashReport/CrashReportSender.cs
- sources/crashreport/Stride.CrashReport/CrashReportText.cs
- sources/crashreport/Stride.CrashReport/CrashSignature.cs
- sources/crashreport/Stride.CrashReport/CrashStore.cs
- sources/crashreport/Stride.CrashReport/DumpStackWalk.cs
- sources/crashreport/Stride.CrashReport/MinidumpReader.cs
- sources/crashreport/Stride.CrashReport/MinidumpWriter.cs
- sources/crashreport/Stride.CrashReport/Native/StrideCrash.cpp
- sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs
- sources/crashreport/Stride.CrashReport/NativeInvoke.cs
- sources/crashreport/Stride.CrashReport/StoredCrash.cs
- sources/crashreport/Stride.CrashReport/Stride.CrashReport.csproj
- sources/crashreport/Stride.CrashReport/ThreadSnapshot.cs
- sources/crashreport/Stride.CrashReporter/App.axaml
- sources/crashreport/Stride.CrashReporter/App.axaml.cs
- sources/crashreport/Stride.CrashReporter/Assets/CrashReportImage.png
- sources/crashreport/Stride.CrashReporter/CrashGroupViewModel.cs
- sources/crashreport/Stride.CrashReporter/CrashReporterViewModel.cs
- sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml
- sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml.cs
- sources/crashreport/Stride.CrashReporter/CrashSession.cs
- sources/crashreport/Stride.CrashReporter/Mvvm.cs
- sources/crashreport/Stride.CrashReporter/NativeCapture.cs
- sources/crashreport/Stride.CrashReporter/Program.cs
- sources/crashreport/Stride.CrashReporter/Stride.CrashReporter.csproj
- sources/crashreport/StrideCrashReporterVersion.props
- sources/editor/Stride.GameStudio/Helpers/CrashReportHelper.cs
- sources/launcher/Stride.Cli/CliCrashHandler.cs
- sources/launcher/Stride.Cli/CrashCommand.cs
- sources/launcher/Stride.Launcher/App.axaml.cs
- sources/launcher/Stride.Launcher/Crash/CrashReportArgs.cs
- sources/launcher/Stride.Launcher/Crash/CrashReportViewModel.cs
- sources/launcher/Stride.Launcher/Crash/CrashReportWindow.axaml
- sources/shared/NativeCrashHandler.cs

</details>



This page documents the architecture and implementation of Stride's crash reporting, diagnostics, and out-of-process error handling systems, located primarily in `Stride.CrashReport`, `Stride.CrashReporter`, and shared helper modules (`sources/crashreport/Stride.CrashReport/Stride.CrashReport.csproj:1-50()`).

---

## 1. Crash Reporting Architecture & Subsystems

Stride's crash reporting infrastructure is split into UI-agnostic runtime components (`Stride.CrashReport`) and an out-of-process graphical triage application (`Stride.CrashReporter`). Because fatal hardware faults, graphics driver crashes (such as Vulkan/Direct3D access violations), and native interop failures can corrupt the managed runtime state or instantly terminate the process, managed `try/catch` blocks and `AppDomain.UnhandledException` handlers are insufficient.

The architecture decouples the crashing host process from the consent and submission UI. When a fatal native or unhandled managed crash occurs:
1. An in-process trigger or vectored exception handler intercepts the fault (`[sources/editor/Stride.GameStudio/Program.cs]()`, `[sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:30-63]()`).
2. A triage minidump and a structured crash descriptor (`StoredCrash`) are written to a shared on-disk directory via `CrashStore` (`[sources/crashreport/Stride.CrashReport/CrashStore.cs:21-42]()`).
3. The crashing host spawns the out-of-process `Stride.CrashReporter` GUI, passing run-specific parameters via command-line arguments (`[sources/crashreport/Stride.CrashReporter/NativeCapture.cs:23-77]()`).
4. The user reviews the crash data, optionally enters feedback, and submits the report to Sentry via `CrashReportSender` (`[sources/crashreport/Stride.CrashReport/CrashReportSender.cs:13-51]()`).

Title: Crash Reporting Data Flow Architecture
```mermaid
graph TD
    subgraph "Hosting Process (e.g. GameStudio / AssetCompiler)"
        A["Program.Run sources/editor/Stride.GameStudio/Program.cs"] --> B["NativeCrashReporting.Install sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs"]
        B --> C["NativeCrashHandler sources/shared/NativeCrashHandler.cs"]
        C -->|Access Violation| D["NativeCapture sources/crashreport/Stride.CrashReporter/NativeCapture.cs"]
        D -->|Writes Dump & Json| E["CrashStore sources/crashreport/Stride.CrashReport/CrashStore.cs"]
    end
    subgraph "Out-of-Process Reporting"
        E --> F["Stride.CrashReporter sources/crashreport/Stride.CrashReporter/Program.cs"]
        F --> G["CrashReporterWindow.axaml sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml"]
        G --> H["CrashReportSender sources/crashreport/Stride.CrashReport/CrashReportSender.cs"]
    end
    H --> I["Sentry DSN endpoint"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `[sources/editor/Stride.GameStudio/Program.cs:134-134]()`, `[sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:30-63]()`, `[sources/crashreport/Stride.CrashReporter/NativeCapture.cs:23-77]()`, `[sources/crashreport/Stride.CrashReport/CrashStore.cs:21-42]()`, `[sources/crashreport/Stride.CrashReport/CrashReportSender.cs:13-51]()`

---

## 2. Native Vectored Exception Handling (VEH) & Minidump Capture

In modern .NET runtimes (.NET 8+), pure native access violations (such as null pointer dereferences inside GPU drivers, audio backends like XAudio2, or native asset importers) are treated as corrupted-state exceptions that bypass standard managed exception dispatchers without raising `AppDomain.FirstChanceException` (`[sources/shared/NativeCrashHandler.cs:22-28]()`).

To capture these, Stride registers a Vectored Exception Handler (VEH) via Windows Win32 APIs (`AddVectoredExceptionHandler`) (`[sources/shared/NativeCrashHandler.cs:39-42]()`).

### Implementation Details
* **In-Process Arming**: `NativeCrashReporting.Install()` initializes the native crash hook for applications such as Game Studio, passing the target reporter path and reserved dump directory (`[sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:30-63]()`).
* **Asset Compiler Integration**: The asset compiler (`Stride.AssetCompiler`) uses `CompilerCrashCapture`, wiring into `Builder.CommandFailed` and installing a record-only native fault recorder to capture command contexts during parallel builds (`[sources/assets/Stride.AssetCompiler/CompilerCrashCapture.cs:18-98]()`).
* **Out-of-Process Capture**: When a native exception triggers `NativeCapture`, the helper freezes the failing process, uses `MinidumpWriter.TryWriteTargetProcess()` to generate a clean triage minidump from a healthy external context, performs a managed stack walk using `ClrMD` (`DumpStackWalk.Enrich`), and writes a `StoredCrash` instance (`[sources/crashreport/Stride.CrashReporter/NativeCapture.cs:23-66]()`).

Title: Native Exception Capture Pipeline
```mermaid
graph TD
    subgraph "Native Fault Path"
        J["CPU Access Violation 0xC0000005"] --> K["AddVectoredExceptionHandler sources/shared/NativeCrashHandler.cs"]
        K --> L["NativeCapture.Capture sources/crashreport/Stride.CrashReporter/NativeCapture.cs"]
        L --> M["MinidumpWriter.TryWriteTargetProcess sources/crashreport/Stride.CrashReport/MinidumpWriter.cs"]
        M --> N["DumpStackWalk.Enrich sources/crashreport/Stride.CrashReport/DumpStackWalk.cs"]
        N --> O["CrashStore.Add sources/crashreport/Stride.CrashReport/CrashStore.cs"]
    end

    classDef default stroke:#000,fill:#fff;
```
Sources: `[sources/shared/NativeCrashHandler.cs:39-42]()`, `[sources/crashreport/Stride.CrashReporter/NativeCapture.cs:23-66]()`, `[sources/crashreport/Stride.CrashReport/CrashStore.cs:67-72]()`

---

## 3. Crash Store & Run Management

Crash data produced by headless tools or background tasks is organized hierarchically on disk by `CrashStore` and serialized via `StoredCrash` (`[sources/crashreport/Stride.CrashReport/CrashStore.cs:11-21]()`).

### Directory Layout
The default base directory is located under user application data (`<LocalApplicationData>/stride/crash-reports`), overrideable via the `STRIDE_CRASH_DIR` environment variable (`[sources/crashreport/Stride.CrashReport/CrashStore.cs:18-23]()`).

```
<STRIDE_CRASH_DIR>/
  <application-name>/
    run-<UTC-timestamp>-<pid>/
      crash-<signature>.json
      native-<pid>.dmp
```

### Key Classes and Operations
* `CrashStore`: Manages run directories (`ReserveRunPath`, `CreateRun`), lists pending unsent runs (`ListRuns`), and implements disk cleanup policies via `Prune(TimeSpan)` (`[sources/crashreport/Stride.CrashReport/CrashStore.cs:66-143]()`).
* `StoredCrash`: Serializable data container holding schema version, Sentry environment tags, scrubbed affected assets, structured exception chains (`StoredException`), and thread snapshots (`StoredThread`) (`[sources/crashreport/Stride.CrashReport/StoredCrash.cs:15-70]()`).

Sources: `[sources/crashreport/Stride.CrashReport/CrashStore.cs:11-143]()`, `[sources/crashreport/Stride.CrashReport/StoredCrash.cs:15-70]()`

---

## 4. Sentry Integration and Telemetry Submission

Crash reports are submitted to Sentry using the official Sentry .NET SDK encapsulated by `CrashReportSender` (`[sources/crashreport/Stride.CrashReport/CrashReportSender.cs:9-14]()`).

### DSN and Environment Resolution
* **Dev Channel vs Release**: Official builds bake their Sentry DSN via the `StrideSentryDsn` MSBuild property (`BuildDsn`). Unspecified builds fall back to `DevChannelDsn`, ensuring local test telemetry is isolated from production metrics (`[sources/crashreport/Stride.CrashReport/CrashReportSender.cs:15-36]()`).
* **Anonymization**: Before sending, `CrashReportAnonymizer` scrubs user paths, machine names, and Windows user identities from report metadata (`[sources/crashreport/Stride.CrashReport/NativeCapture.cs:97-104]()`).
* **Attachments**: Optional triage minidumps (`.dmp`) and asset definition files are attached when authorized by the user through the consent UI (`[sources/crashreport/Stride.CrashReport/CrashReportSender.cs:38-69]()`).

Title: Sentry Submission Flow
```mermaid
graph TD
    subgraph "Submission Pipeline"
        P["CrashReportSender.SendAsync sources/crashreport/Stride.CrashReport/CrashReportSender.cs"] --> Q["CrashReportSender.ResolveDsn sources/crashreport/Stride.CrashReport/CrashReportSender.cs"]
        Q --> R["SentrySdk.Init sources/crashreport/Stride.CrashReport/CrashReportSender.cs"]
        R --> S["CrashReportAnonymizer.Scrub sources/crashreport/Stride.CrashReport/NativeCapture.cs"]
        S --> T["UploadOutcome HTTP Client sources/crashreport/Stride.CrashReport/CrashReportSender.cs"]
        T --> U["Sentry Endpoint"]
    end

    classDef default stroke:#000,fill:#fff;
```
Sources: `[sources/crashreport/Stride.CrashReport/CrashReportSender.cs:13-110]()`, `[sources/crashreport/Stride.CrashReport/NativeCapture.cs:97-104]()`

---

## 5. Consent UI and Crash Reporter Application

When a crash occurs in an interactive application (such as Game Studio), `NativeCrashReporting` or host error handlers spawn `Stride.CrashReporter`, presenting an Avalonia-based consent window defined by `CrashReporterWindow.axaml` and bound to `CrashReporterViewModel` (`[sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml:1-12]()`).

### User Interface Features
* **Consent & Feedback**: Users can input optional contact info (`FeedbackName`, `FeedbackEmail`) and a description of actions leading to the crash (`FeedbackMessage`) (`[sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml:44-56]()`).
* **Report Inspection**: Provides a "View Report" toggle exposing the raw scrubbed diagnostic dictionary and stack traces (`[sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml:66-100]()`).
* **Full Memory Dump Export**: Allows power users to export a full, unscrubbed memory dump (`SaveFullDumpCommand`) locally for offline debugging, which is explicitly never transmitted to Sentry (`[sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml:77-81]()`).

Sources: `[sources/crashreport/Stride.CrashReporter/CrashReporterWindow.axaml:1-109]()`, `[sources/crashreport/Stride.CrashReport/NativeCrashReporting.cs:110-118]()`

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/Directory.Packages.props
- sources/assets/Stride.Core.Assets.Quantum/Stride.Core.Assets.Quantum.csproj
- sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj
- sources/assets/Stride.Core.Packages/NugetStore.cs
- sources/core/Stride.Core.CompilerServices.Tests/Stride.Core.CompilerServices.Tests.csproj
- sources/core/Stride.Core.Design/Stride.Core.Design.csproj
- sources/core/Stride.Core.Tasks/Stride.Core.Tasks.csproj
- sources/engine/Stride.Assets/Stride.Assets.csproj
- sources/launcher/Stride.Launcher.Tests/StrideDevVersionTests.cs
- sources/launcher/Stride.Launcher/App.axaml
- sources/launcher/Stride.Launcher/Assets/Images/robot-sunset.png
- sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs
- sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx
- sources/launcher/Stride.Launcher/Services/GameStudioSettings.cs
- sources/launcher/Stride.Launcher/Services/UninstallHelper.cs
- sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/OpenWithOption.cs
- sources/launcher/Stride.Launcher/ViewModels/PackageVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/RecentProjectViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideDevVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideStoreVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/VsixVersionViewModel.cs
- sources/launcher/Stride.Launcher/Views/Icons.axaml
- sources/launcher/Stride.Launcher/Views/MainView.axaml
- sources/launcher/Stride.Launcher/Views/MainWindow.axaml
- sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj
- sources/tools/Stride.PackageInstall/Program.cs
- sources/tools/Stride.PackageInstall/Stride.PackageInstall.csproj
- sources/tools/Stride.VisualStudio.Commands.Interfaces/Stride.VisualStudio.Commands.Interfaces.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.nuspec
- sources/tools/Stride.VisualStudio.PackageInstall/Program.cs
- sources/tools/Stride.VisualStudio.PackageInstall/Stride.VisualStudio.PackageInstall.csproj

</details>



## Purpose and Scope

The Localization System in Stride provides multi-language support for the GameStudio editor, tools, and runtime applications. This system handles the extraction of translatable strings from source code, manages translation files via standard gettext catalogs (`.po` / `.pot`), and supports localized resources across tools like the Stride Launcher (`Stride.Launcher`) and GameStudio (`Stride.GameStudio`) [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22]().

This document covers:
- String extraction workflow and tooling (`Stride.Core.Translation.Extractor`) [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1]()
- Translation file format and organization (`.pot` templates and `.po` catalogs)
- Supported languages and domain structure
- Integration with .NET Resource (`.resx`) files for specific tools and components (e.g., `Stride.Launcher`) [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Stride.Launcher.csproj:68-91](), [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

---

## System Overview

The localization system uses a hybrid approach: the **gettext** internationalization framework powers the editor UI and tools, while standard .NET `.resx` resources handle strongly-typed components such as the Stride Launcher (`Stride.Launcher`) [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]() and directory structures [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](). Translatable strings are extracted from `.xaml` and `.cs` source files, generating `.pot` (Portable Object Template) files and updating `.po` (Portable Object) files for each target language.

### Supported Languages

The localization system supports multiple target languages across the editor and tool suite:

| Language Code | Language |
|---------------|----------|
| `ja` | Japanese |
| `fr` | French |
| `es` | Spanish |
| `de` | German |
| `ru` | Russian |
| `zh_HANS-CN` | Simplified Chinese |
| `it` | Italian |
| `ko` | Korean |

### Localized Modules

Key projects and modules participate in localization or resource generation:
- `Stride.GameStudio`: Main editor executable with localized UI components [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22]()
- `Stride.Launcher`: Avalonia-based launcher utilizing embedded resource dictionaries (`Strings.resx`, `Urls.resx`) [sources/launcher/Stride.Launcher/Views/MainView.axaml:8]()
- `Stride.Core.Assets`: Core asset management and message definitions (`AssetMessageStrings.resx`) [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## Architecture

### Component Overview

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        XamlFiles["XAML UI Files (*.xaml)"]
        CsSource["C# Source Files (*.cs)"]
        ResxFiles[".ResX Resource Files (Strings.resx)"]
    end
    
    subgraph "ExtractionAndCompilationTooling"
        Extractor["Stride.Core.Translation.Extractor"]
        ResGen["StronglyTypedResourceBuilder / MSBuild"]
    end
    
    subgraph "TranslationArtifacts"
        PotTemplates[".pot Template Files"]
        PoCatalogs[".po Language Catalogs"]
        DesignerFiles["*.Designer.cs Generated Classes"]
    end
    
    subgraph "CodeEntitySpace"
        ITranslationProvider["ITranslationProvider (Stride.Core.Translation)"]
        ResourceManager["System.Resources.ResourceManager (Stride.Launcher)"]
    end
    
    XamlFiles --> Extractor
    CsSource --> Extractor
    Extractor --> PotTemplates
    PotTemplates --> PoCatalogs
    PoCatalogs --> ITranslationProvider
    
    ResxFiles --> ResGen
    ResGen --> DesignerFiles
    DesignerFiles --> ResourceManager
```

**Diagram: Localization System Data Flow and Code Bridge**

The system bridges natural language strings in source files to runtime code entities via Gettext catalog parsers (`ITranslationProvider`) and .NET resource managers (`ResourceManager`).

Sources: [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## String Extraction Workflow

### Extraction Process

The string extraction process scans source trees for translatable string literals, emitting template files (`.pot`) which are subsequently merged into language-specific catalogs.

```mermaid
sequenceDiagram
    participant CLI as "Extraction Tool / Script"
    participant Extractor as "Stride.Core.Translation.Extractor"
    participant SourceCode as "Source Files (.xaml, .cs)"
    participant PotOut as "Module.pot"
    participant MsgMerge as "msgmerge Utility"
    participant PoFiles as "Language Catalogs (.po)"
    
    CLI->>Extractor: "Run extraction task over module"
    Extractor->>SourceCode: "Parse AST / XAML markup"
    SourceCode-->>Extractor: "Return extracted string tokens"
    Extractor->>PotOut: "Write / update .pot template"
    
    loop For each supported language
        CLI->>MsgMerge: "Merge template with catalog"
        MsgMerge->>PotOut: "Read .pot"
        MsgMerge->>PoFiles: "Read existing .po translation"
        MsgMerge->>PoFiles: "Update keys and flag fuzzy entries"
    end
```

**Diagram: String Extraction and Merge Sequence**

Sources: [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1]()

### Resource-Based Localization (Launcher and Assets)

Components such as `Stride.Launcher` and `Stride.Core.Assets` compile `.resx` files into strongly-typed C# wrapper classes (e.g., `Strings.Designer.cs`, `AssetMessageStrings.Designer.cs`) at build time using MSBuild resource generators [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]().

```csharp
// Example generated resource property accessor pattern
public static string Discord {
    get {
        return ResourceManager.GetString("Discord", resourceCulture);
    }
}
```

Sources: [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## Directory Structure

### File Organization

Localization assets and resource definitions are segregated by module and file type across the repository:

```
sources/
├── launcher/
│   └── Stride.Launcher/
│       └── Assets/
│           └── Localization/
│               ├── Strings.resx
│               ├── Strings.Designer.cs
│               └── Urls.resx
├── assets/
│   └── Stride.Core.Assets/
│       └── Diagnostics/
│           ├── AssetMessageStrings.resx
│           └── AssetMessageStrings.Designer.cs
└── editor/
    └── Stride.GameStudio/
        └── Stride.GameStudio.csproj
```

Sources: [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40](), [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22]()

---

## Translation Update Workflow

### Catalog Merging

Translation maintenance relies on merging template changes into existing catalogs:
1. **Extraction**: New strings are gathered into `.pot` templates.
2. **Merging**: The `msgmerge` utility reconciles `.pot` templates with language `.po` files.
3. **Fuzzy Marking**: Modified source strings are flagged as `#, fuzzy` in `.po` files to prompt human review by translators.
4. **Compilation**: Catalogs are loaded at runtime by translation providers.

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

---

## Tools and Dependencies

### Tooling Packages

- **GNU Gettext Utilities**: Used via `Stride.GNU.Gettext` and `Stride.GNU.Getopt` for parsing and merging translation catalogs [sources/Directory.Packages.props:81-82]().
- **StronglyTypedResourceBuilder**: Integrated into MSBuild targets for compiling `.resx` files into static C# classes in projects like `Stride.Launcher` and `Stride.Core.Assets` [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]().

Sources: [sources/Directory.Packages.props:81-82](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## Workflow for Contributors

### Adding Translatable Strings

1. **Source Code Updates**: Insert user-facing strings in C# files or XAML views.
2. **Resource Generation**: For resx-based modules, update the corresponding `.resx` file (e.g., `Strings.resx`) in projects like `Stride.Launcher` [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]().
3. **Template Extraction**: Run translation extraction scripts via `Stride.Core.Translation.Extractor` to update `.pot` files [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1]().
4. **Catalog Translation**: Update language-specific `.po` or `.resx` files with target translations.
5. **Build & Verify**: Compile the solution (`Stride.GameStudio.csproj`, `Stride.Launcher`) to verify resource embedding and formatting [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8]().

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](), [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

---

# Page: Samples and Tutorials

# Samples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj
- samples/Games/SpaceEscape/SpaceEscape.Game/SpaceEscape.Game.csproj
- samples/Graphics/AnimatedModel/AnimatedModel.Game/AnimatedModel.Game.csproj
- samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj
- samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj
- samples/Graphics/SpriteFonts/SpriteFonts.Game/SpriteFonts.Game.csproj
- samples/Input/TouchInputs/TouchInputs.Game/TouchInputs.Game.csproj
- samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj
- samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj
- samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj
- samples/Templates/ThirdPersonPlatformer/ThirdPersonPlatformer/ThirdPersonPlatformer.Game/ThirdPersonPlatformer.Game.csproj
- samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj
- samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj
- samples/UI/GameMenu/GameMenu.Game/GameMenu.Game.csproj
- samples/UI/UIElementLink/UIElementLink.Game/UIElementLink.Game.csproj
- samples/UI/UIParticles/UIParticles.Game/UIParticles.Game.csproj

</details>



Stride provides a comprehensive suite of sample projects and tutorial series designed to bridge the gap between engine architecture and practical game development. These resources are organized into structured learning paths for C# scripting and production-ready game templates.

## Tutorial Series

The tutorial series are designed to teach the Stride API incrementally. They are split into two main packages: Beginner and Intermediate.

### C# Beginner Tutorials
The Beginner series focuses on the fundamental interaction between C# code and the Stride GameStudio editor. It covers essential topics such as:
*   **Editor Properties**: Using `[DataMember]` and `[DataMemberIgnore]` to control how variables appear in the GameStudio property grid [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-57]().
*   **Entity Manipulation**: Methods for cloning entities via `Entity.Clone()` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:26-32](), managing hierarchies with `AddChild` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:38-38](), and instantiating `Prefab` assets [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/InstantiatingPrefabsDemo.cs:18-21]().
*   **Input Handling**: Processing `Input.IsMouseButtonDown` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/MouseInputDemo.cs:31-31]() and configuring `VirtualButtonConfigSet` for hardware-agnostic input [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:20-38]().

For details, see [C# Beginner and Intermediate Tutorials](#8.1).

Sources: [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-57](), [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:26-32]()

### C# Intermediate Tutorials
The Intermediate series moves into complex systems required for gameplay mechanics:
*   **Camera Systems**: Implementation of `FirstPersonCamera` [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/09_FirstPersonCamera/FirstPersonCamera.cs:10-10]() and `ThirdPersonCamera` using raycasting for collision avoidance [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:75-88]().
*   **Physics Integration**: Utilizing `Simulation.Raycast` [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:79-79]() and `CharacterComponent` for movement [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:40-40]().

For details, see [C# Beginner and Intermediate Tutorials](#8.1).

Sources: [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:40-88]()

## Game Templates and Sample Projects

Stride includes several full-game templates and specialized feature samples to demonstrate production-level project structure.

### Project Templates
These templates provide a starting point for specific genres, including pre-configured physics, UI, and rendering settings:
*   **First Person Shooter**: Demonstrates weapon systems, crosshairs, and environment interaction [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-18]().
*   **Top Down RPG**: Showcases pathfinding and click-to-move mechanics [samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj:1-19]().
*   **VR Sandbox**: A template for virtual reality development using Stride's VR input abstractions [samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj:1-16]().
*   **Third Person Platformer**: Platformer mechanics leveraging prototyping blocks and character animation [samples/Templates/ThirdPersonPlatformer/ThirdPersonPlatformer/ThirdPersonPlatformer.Game/ThirdPersonPlatformer.Game.csproj:1-16]().

Sources: [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-18](), [samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj:1-19](), [samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj:1-16]()

### Feature Samples
Smaller, focused projects demonstrate specific engine subsystems:
*   **Graphics**: Custom effects, material shaders, and animated models [samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj:1-13](), [samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj:1-13](), [samples/Graphics/AnimatedModel/AnimatedModel.Game/AnimatedModel.Game.csproj:1-13]().
*   **Physics**: Collision triggers, constraints, and physics integration [samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj:1-14]().
*   **Particles**: Complex GPU and CPU particle systems [samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj:1-14]().
*   **Audio**: Simple audio playback and sound effect triggers [samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj:1-13]().

For details, see [Game Templates and Sample Projects](#8.2).

Sources: [samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj:1-13](), [samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj:1-14](), [samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj:1-13]()

## Scripting Integration Overview

The following diagram illustrates how sample scripts interact with the core engine components frequently used across all tutorials.

### Script-to-Engine Mapping
| Script Entity | Engine System / Component | Usage Example |
| :--- | :--- | :--- |
| `SyncScript` | `Stride.Engine` | Base class for logic updated every frame [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-16]() |
| `Input` | `Stride.Input` | Querying `MouseDelta` or `VirtualButtons` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:47-47]() |
| `Entity` | `Stride.Engine` | Accessing `Transform` or `Scene` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:33-33]() |
| `Simulation` | `Stride.Physics` | Performing `Raycast` operations [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:79-79]() |

### Code-to-System Relationship
This diagram shows how tutorial code (`CSharpBeginner` / `CSharpIntermediate`) interfaces with the `Stride.Engine` and `Stride.Input` namespaces.

Title: "CodeToSystemRelationship"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserScript"]
        B["EditorProperty"]
        C["InputEvent"]
    end

    subgraph "Code Entity Space"
        A --> D["Stride.Engine.SyncScript"]
        D --> E["Update()"]
        
        B --> F["Stride.Core.DataMemberAttribute"]
        F --> G["GameStudio PropertyGrid"]
        
        C --> H["Stride.Input.InputManager"]
        H --> I["GetVirtualButton()"]
    end
    
    E -- "Uses" --> H
```
Sources: [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-23](), [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:13-47]()

### Entity Lifecycle in Samples
The following diagram maps the common operations found in `CloneEntityDemo` and `RemoveEntitiesDemo` to the underlying `Entity` and `Scene` management.

Title: "EntityLifecycleInSamples"
```mermaid
graph LR
    subgraph "Entity Management"
        Start["Start()"] --> Clone["Entity.Clone()"]
        Clone --> AddToScene["Scene.Entities.Add()"]
        Clone --> AddToChild["Entity.AddChild()"]
    end

    subgraph "Lifecycle"
        Update["Update()"] --> Remove["Scene.Entities.Remove()"]
        Update --> Nullify["Entity = null"]
    end

    AddToScene -.-> Update
    AddToChild -.-> Update
```
Sources: [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:21-55](), [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:26-68]()

---

# Page: C# Beginner and Intermediate Tutorials

# C# Beginner and Intermediate Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/GraphicsCompositor.sdgfxcomp
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Adding a component.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Adding a component.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Child entities.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Child entities.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Cloning entities.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Cloning entities.sdscene)
- samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/DeltaTime.sdscene
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Getting a component.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Getting a component.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Getting the entity.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Getting the entity.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Instantiating prefabs.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Instantiating prefabs.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Keyboard input.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Keyboard input.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Linear Interpolation.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Linear Interpolation.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Loading content.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Loading content.sdscene)
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Mouse input.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Mouse input.sdscene)
- samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Properties.sdscene
- samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/TransformPosition.sdscene
- [samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Virtual buttons.sdscene](samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/Basics/Virtual buttons.sdscene)
- samples/Tutorials/CSharpBeginner/CSharpBeginner/Assets/Scenes/MainScene.sdscene
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/AddingAComponentDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/AmmoComponent.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/ChildEntitiesDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/DeltaTimeDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/GettingAComponentDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/GettingTheEntityDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/InstantiatingPrefabsDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/KeyboardInputDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/LerpDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/LoadingContentDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/MouseInputDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/TransformPositionDemo.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/TutorialUI.cs
- samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/Assets/GameSettings.sdgamesettings
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByCode.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByEditor.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/CollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/Teleport.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastPenetratingDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/ProjectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/UnprojectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncWebApi.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadChildScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/07_Animation/AnimationBasics.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/AudioDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/LoadMusic.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/CharacterMovement.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/11_Navigation/NavigateCharacter.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/CSharpIntermediate.Game.csproj
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/Utils/OmniDirectionMovement.cs

</details>



The Stride engine provides a comprehensive set of tutorial series designed to bridge the gap between engine concepts and practical C# implementation. These tutorials are organized into two primary projects: `CSharpBeginner` and `CSharpIntermediate`. They cover the full spectrum of game development, from basic entity manipulation and input handling to advanced topics like asynchronous scripting, raycasting, and camera systems.

## 1. Core Scripting Fundamentals

Stride's scripting system is built on the `SyncScript` and `AsyncScript` classes. The beginner tutorials focus on the lifecycle of these scripts and how they interact with the Entity Component System (ECS).

### 1.1 Property Exposure to GameStudio
Properties in Stride are exposed to the GameStudio editor using standard C# access modifiers and specific attributes. This allows designers to modify script parameters without recompiling code.

*   **Public Fields**: Automatically show up in the editor [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:19-20]().
*   **Ordering**: Use `[DataMember(order)]` to control the display sequence in the Property Grid [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:23-27]().
*   **Ranges**: `[DataMemberRange]` creates slider UI for float/int values [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:39-40]().
*   **Collections**: `List<T>` and `Dictionary<K, V>` are supported but must be initialized in the script [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:48-53]().

Sources:
* [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-87]()

### 1.2 Entity Manipulation and Cloning
Scripts interact with the `Entity` they are attached to through the `Entity` property. This includes finding components, managing children, and cloning entities at runtime.

| Operation | Code Implementation |
| :--- | :--- |
| **Get Component** | `Entity.Get<T>()` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/GettingAComponentDemo.cs:22]() |
| **Remove Component** | `Entity.Remove<T>()` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/GettingAComponentDemo.cs:28]() |
| **Clone Entity** | `Entity.Clone()` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:36]() |
| **Add to Scene** | `Entity.Scene.Entities.Add(newEntity)` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:46]() |

Sources:
* [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/GettingAComponentDemo.cs:14-49]()
* [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:12-100]()

## 2. Input Systems

Stride offers multiple ways to handle user input, ranging from direct hardware polling to abstracted virtual buttons.

### 2.1 Mouse and Keyboard Polling
The `Input` manager provides state checking for specific hardware devices within `SyncScript.Update()` loops.
*   **Keyboard**: `Input.IsKeyDown(Keys.W)` or `Input.IsKeyPressed(Keys.Escape)`.
*   **Mouse**: `Input.IsMouseButtonDown(MouseButton.Left)` and `Input.MouseWheelDelta` for scrolling [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/MouseInputDemo.cs:31-54]().

Sources:
* [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/MouseInputDemo.cs:13-64]()

### 2.2 Virtual Buttons
Virtual buttons allow mapping multiple physical inputs (Keyboard, Mouse, Gamepad) to a single named action using `VirtualButtonBinding` and `VirtualButtonConfigSet`.

```mermaid
graph TD
    subgraph "Hardware Input Source"
        KB["VirtualButton.Keyboard.W"]
        MS["VirtualButton.Mouse.Left"]
        GP["VirtualButton.GamePad.LeftTrigger"]
    end

    subgraph "Stride Input Abstraction Layer"
        VB_BIND["VirtualButtonBinding"]
        VB_CONFIG["VirtualButtonConfig"]
        VB_SET["VirtualButtonConfigSet"]
    end

    subgraph "Execution Entity Space"
        SCRIPT["VirtualButtonsDemo.Update"]
    end

    KB --> VB_BIND
    MS --> VB_BIND
    GP --> VB_BIND
    VB_BIND --> VB_CONFIG
    VB_CONFIG --> VB_SET
    VB_SET -- "Input.GetVirtualButton" --> SCRIPT
```
*Diagram 1: Bridging physical input sources to `VirtualButtonBinding` and `VirtualButtonConfigSet` structures in `VirtualButtonsDemo`.*

Sources:
* [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:13-59]()

## 3. Physics, Raycasting, and Collisions

The intermediate tutorials introduce spatial queries and physics-based movement.

### 3.1 Raycasting and Physics Simulation
Raycasting is performed via the `Simulation` object, accessible through `this.GetSimulation()`. It is used for line-of-sight checks and distance calculations.
*   **Basic Raycast**: Returns a `HitResult` containing the hit point and the collider hit [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:79-82]().

Sources:
* [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:10-98]()

### 3.2 Character Controller and Async Triggers
The `CharacterComponent` is used for physics-based movement, handling slopes and step heights. Additionally, `AsyncScript` implementations utilize `StaticColliderComponent.NewCollision()` to handle trigger entry and exit events asynchronously [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs:25-36]().

Sources:
* [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs:10-51]()

## 4. Camera Systems

The tutorials provide implementations for both First-Person and Third-Person cameras.

### 4.1 Camera Implementation Logic
Both systems rely on a pivot hierarchy to manage rotation independently (e.g., rotating the character on the Y-axis and the camera pivot on the X-axis).

```mermaid
graph LR
    subgraph "Entity Component Hierarchy"
        TRANSFORM["TransformComponent"]
        PIVOT_TRANS["TransformComponent_Pivot"]
        CAM_COMP["CameraComponent"]
    end

    subgraph "Code Entity Space"
        FIRST_PERSON["FirstPersonCamera"]
        THIRD_PERSON["ThirdPersonCamera"]
    end

    TRANSFORM --- PIVOT_TRANS
    PIVOT_TRANS --- CAM_COMP
    CAM_COMP --- FIRST_PERSON
    CAM_COMP --- THIRD_PERSON
```
*Diagram 2: Camera hierarchy integration mapping entity transform relationships to `FirstPersonCamera` and `ThirdPersonCamera` scripts.*

*   **Third-Person Logic**: Uses a raycast from the first-person pivot to the third-person pivot. If geometry is hit, the camera position adjusts closer to the player to prevent clipping [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:75-94]().

Sources:
* [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/09_FirstPersonCamera/FirstPersonCamera.cs:10-71]()
* [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:10-98]()

## 5. Content Management and Prefabs

### 5.1 Prefab Instantiation and Content Loading
Prefabs are templates that can be instantiated at runtime. Unlike cloning an entity, instantiating a prefab returns a list of entities defined in that prefab asset. Assets are loaded dynamically using `Content.Load<T>("AssetPath")` and unloaded via `Content.Unload(asset)` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/LoadingContentDemo.cs:26-36]().

Sources:
* [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/LoadingContentDemo.cs:16-84]()

## 6. Advanced Scripting and Navigation

### 6.1 Asynchronous Scripting
Intermediate tutorials cover `AsyncScript`, which allows using `await` for time-based logic or waiting for physics events without blocking the main game loop thread.

### 6.2 Navigation
The navigation system uses configuration settings defined in `GameSettings.sdgamesettings` to generate navmeshes for specific agent sizes, such as `RegularCharacters` and `TinyCharacters` [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/Assets/GameSettings.sdgamesettings:39-53]().

Sources:
* [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/Assets/GameSettings.sdgamesettings:19-53]()
* [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs:10-51]()

---

# Page: Game Templates and Sample Projects

# Game Templates and Sample Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/build/plugins.md
- docs/editor/editors.md
- docs/editor/projects.md
- samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj
- samples/Games/SpaceEscape/SpaceEscape.Game/SpaceEscape.Game.csproj
- samples/Graphics/AnimatedModel/AnimatedModel.Game/AnimatedModel.Game.csproj
- samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj
- samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj
- samples/Graphics/SpriteFonts/SpriteFonts.Game/SpriteFonts.Game.csproj
- samples/Input/TouchInputs/TouchInputs.Game/TouchInputs.Game.csproj
- samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj
- samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj
- samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj
- samples/Templates/ThirdPersonPlatformer/ThirdPersonPlatformer/ThirdPersonPlatformer.Game/ThirdPersonPlatformer.Game.csproj
- samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj
- samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj
- samples/UI/GameMenu/GameMenu.Game/GameMenu.Game.csproj
- samples/UI/UIElementLink/UIElementLink.Game/UIElementLink.Game.csproj
- samples/UI/UIParticles/UIParticles.Game/UIParticles.Game.csproj
- sources/editor/Stride.Assets.Presentation.Wpf/Stride.Assets.Presentation.Wpf.sdpkg
- sources/editor/Stride.Assets.Presentation.Wpf/View/ImageDictionary.xaml
- sources/editor/Stride.Editor.Wpf/Stride.Editor.Wpf.csproj
- sources/engine/Stride.Assets.Tests/Stride.Assets.Tests.csproj
- sources/engine/Stride.Assets.Tests/TestAssetFileExtensionDeclarations.cs
- sources/engine/Stride.Assets.Tests/TestPluginPackageUpgrade.cs
- tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj

</details>



Stride provides a comprehensive suite of game templates and sample projects designed to demonstrate the engine's capabilities across various genres and technical domains. These projects serve as both learning resources and foundational starting points for production development, backed by robust automated screenshot and regression testing infrastructure.

## Template Architecture and Versioning

Templates and samples are managed as part of the Stride ecosystem and are versioned to account for their size and update cycles. Projects reference core engine packages via standard NuGet dependencies and project references, ensuring compatibility with the Stride MSBuild SDK [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-18]().

Sources:
- [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-18]()

---

## Game Templates

Stride includes high-level templates that implement genre-specific logic, including character controllers, camera systems, and game state management. These templates rely on shared asset packs such as `PrototypingBlocks`, `mannequinModel`, and `VFXPackage` [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:13-16]().

### First-Person Shooter (FPS)
The FPS template demonstrates a complete combat loop. It integrates `Stride.Physics` for projectile and environment collisions and `Stride.Particles` for muzzle flashes and impact effects [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:10-11]().

### Third-Person Platformer
Focuses on character movement, jumping mechanics, and camera orbital control. It utilizes character models for animations and prototyping blocks for level geometry.

### VR Sandbox
A template specifically configured for Virtual Reality development using OpenXR/OpenVR integrations, handling object interaction and scale reference via physics components.

### Top-Down RPG
Implements click-to-move navigation, pathfinding via `Stride.Navigation`, and a top-down camera system.

### Dependency Mapping

The following diagram illustrates how game templates consume core engine modules and shared asset packages.

**Template to Code Entity Mapping**
```mermaid
graph TD
    subgraph "GameTemplates"
        FPS["FirstPersonShooter.Game"]
        TPP["ThirdPersonPlatformer.Game"]
        VR["VRSandbox.Game"]
    end

    subgraph "EngineModulesNuGet"
        S_Core["Stride.Core"]
        S_Eng["Stride.Engine"]
        S_Phys["Stride.Physics"]
        S_Part["Stride.Particles"]
        S_UI["Stride.UI"]
    end

    subgraph "SharedAssetPacks"
        PB["PrototypingBlocks.csproj"]
        MM["mannequinModel.csproj"]
        VFX["VFXPackage.csproj"]
        SAP["SamplesAssetPackage.csproj"]
    end

    FPS --> S_Phys
    FPS --> S_Part
    FPS --> VFX
    FPS --> MM

    TPP --> S_Phys
    TPP --> PB
    TPP --> MM

    VR --> S_Phys
    VR --> MM
    VR --> SAP
```

Sources:
- [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:6-17]()

---

## Feature Samples

Feature samples are targeted projects that isolate specific engine systems. Unlike templates, which provide a game-ready framework, samples are minimal implementations of specific APIs.

### Graphics and Shaders
* **CustomEffect**: Demonstrates how to implement low-level rendering using custom `SDSL` (Stride Shader Language) shaders [samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj:1-13]().
* **MaterialShader**: Focuses on extending the material system with custom shader attributes [samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj:1-13]().
* **AnimatedModel**: Showcases the skeletal animation system and `AnimationComponent` usage.

### Physics and Particles
* **PhysicsSample**: A demonstration of rigid bodies, colliders, and triggers using `Stride.Physics` [samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj:1-14]().
* **ParticlesSample**: Demonstrates the `Stride.Particles` engine, including emitters, initializers, and updaters [samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj:1-14]().

### UI and Audio
* **GameMenu**: An implementation of complex UI hierarchies and navigation using `Stride.UI`.
* **SimpleAudio**: Demonstrates the `Stride.Audio` system, covering sound effect playback and spatial audio [samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj:1-13]().

### Sample Implementation Workflow

The following diagram shows the typical data flow for a feature sample from asset definition to engine execution.

**Sample Data Flow**
```mermaid
graph LR
    subgraph "AssetPipeline"
        A_Source["ParticleAsset.sdpart"]
        A_Comp["Stride.AssetCompiler"]
    end

    subgraph "GameLogicCSharp"
        G_Proj["ParticlesSample.Game.csproj"]
        G_Script["ParticleScript.cs"]
    end

    subgraph "EngineRuntime"
        R_Eng["Stride.Engine"]
        R_Part["Stride.Particles"]
    end

    A_Source --> A_Comp
    A_Comp --> R_Eng
    G_Proj --> G_Script
    G_Script --> R_Part
    R_Part --> R_Eng
```

Sources:
- [samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj:1-13]()
- [samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj:1-13]()
- [samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj:1-13]()
- [samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj:1-14]()
- [samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj:1-14]()

---

## End-User Sample Screenshot Testing and Regression Pipeline

To ensure sample projects and game templates remain free of visual regressions across engine updates, Stride implements an automated end-user testing and screenshot regression pipeline via `Stride.Samples.Tests` [tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj:1-118]().

### Test Orchestration Architecture

The test pipeline is driven by xUnit test suites configured with dependencies on MSBuild tools, screenshot comparators, and auto-testing packages [tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj:25-49](). Each sample is built, executed in a separate process for crash isolation, and forced to capture rendered frames.

Key components of the pipeline:
* **`Stride.Samples.Tests`**: xUnit harness project coordinating sample execution, test discovery, and asset integration [tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj:31-36]().
* **`Stride.ScreenshotComparator`**: Evaluates new captures against committed baselines to output a perceptual distance score [tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj:39]().
* **Template and Plugin References**: Integrates dependencies like `Stride.Templates.Games`, `Stride.BepuPhysics.Assets`, and `Stride.Video.Assets` to simulate complete build-and-run scenarios [tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj:60-108]().

### Test Execution and Verification Data Flow

The diagram below maps the screenshot regression pipeline from test initiation to visual validation.

**Screenshot Regression Pipeline Mapping**
```mermaid
graph TD
    subgraph "TestOrchestration"
        SST["Stride.Samples.Tests"]
        SR["Stride.Games.AutoTesting"]
    end

    subgraph "PerceptualScoring"
        SC["Stride.ScreenshotComparator"]
        ORNNX["InferenceSession"]
    end

    SST --> SR
    SR --> SC
    SC --> ORNNX
```

Sources:
- [tests/enduser/Stride.Samples.Tests/Stride.Samples.Tests.csproj:1-118]()

---

## Project Configuration

All templates and samples target modern .NET (e.g., `net10.0`) and utilize the Stride MSBuild SDK for asset processing and assembly weaving [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-9]().

Key MSBuild properties found across samples:
* `TargetFramework`: Set to `net10.0` for cross-platform compatibility [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:3]().
* `Stride.AssetCompiler`: Included as a package reference with build-time assets enabled to ensure assets are compiled into binary bundles during build [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:8]().

Sources:
- [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/CODE_OF_CONDUCT.md
- .github/workflows/changes.yml
- .github/workflows/release-samples.yml
- README.md
- THIRD-PARTY-NOTICES.md
- docs/build/README.md
- docs/build/versioning.md
- sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs
- sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs
- sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs
- sources/assets/Stride.AssetCompiler/build/Stride.AssetCompiler.targets
- sources/assets/Stride.Core.Assets.Tests/Compilers/TestUnloadableAssetCompile.cs
- sources/assets/Stride.Core.Assets.Tests/TestBuildManifestSession.cs
- sources/assets/Stride.Core.Assets.Tests/TestCompanionDependencies.cs
- sources/assets/Stride.Core.Assets/AssetBuildManifest.cs
- sources/assets/Stride.Core.Assets/CompanionPackage.cs
- sources/assets/Stride.Core.Assets/Compiler/AssetDependenciesCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/ItemListCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/PackageCompiler.cs
- sources/assets/Stride.Core.Assets/Package.cs
- sources/assets/Stride.Core.Assets/PackageLoadParameters.cs
- sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs
- sources/assets/Stride.Core.Assets/PackageSession.CompanionPackages.cs
- sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs
- sources/assets/Stride.Core.Assets/PackageSession.cs
- sources/core/Stride.Core.Tasks/Program.cs
- sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets
- sources/editor/Stride.Core.Assets.Editor.Tests/TestFixupAssetContextUndoRedo.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/FixupAssetContext.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/SessionViewModel.cs
- sources/editor/Stride.GameStudio/View/AboutPage.xaml.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateBridge.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateGenerator.cs
- sources/engine/Stride.Assets/Templates/DotNetNewTemplateRegistry.cs
- sources/engine/Stride.Assets/Templates/UpdatePlatformsGenerator.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.PackageInfo.targets
- sources/sdk/Stride.Build.Sdk/Stride.PackageMetadata.props
- sources/shaders/Stride.Shaders.Compilers/FileShaderCache.cs
- sources/shaders/Stride.Shaders.Compilers/FileShaderLoader.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/SDSLC.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.IntegerMatrices.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.ShaderInfo.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.ShaderSourceEvaluator.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs
- sources/shaders/Stride.Shaders.Effects/ShaderCompilerVersion.cs
- sources/shaders/Stride.Shaders.Generators.Internal/Intrinsics/Parser.cs
- sources/shaders/Stride.Shaders.Parsers/Core/SymbolTypes.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicCall.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicTemplateExpander.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderMember.IntegerMatrices.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSLERR.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Class.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Expressions.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.ExtractBuffers.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/ReadWriteAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/SemanticAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/BuiltinProcessor.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/StageStreamLayout.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/StreamVariableInfo.cs
- sources/shaders/Stride.Shaders.Tests/CodedErrorTests.cs
- sources/shaders/Stride.Shaders.Tests/IntegerMatrixTests.cs
- sources/shaders/Stride.Shaders.Tests/SemanticErrorFileTests.cs
- sources/shaders/Stride.Shaders.Tests/ShaderDiskCacheTests.cs
- sources/shaders/Stride.Shaders.Tests/ShaderLoader.cs
- sources/shaders/Stride.Shaders.Tests/StrideShaderTests.cs
- sources/shaders/assets/SDSL/CompilerTests/PSCoverage.sdsl
- sources/shaders/assets/SDSL/RenderTests/AnyAllScalar.sdsl
- sources/shaders/assets/SDSL/RenderTests/Lit.sdsl
- sources/shaders/assets/SDSL/RenderTests/StaticFromMember.sdsl
- sources/shared/SharedAssemblyInfo.cs
- sources/templates/README.md
- sources/templates/Stride.Templates.Common.targets
- sources/templates/StrideSamplesVersion.props
- sources/tools/Stride.TemplateGenerator/Program.cs
- sources/tools/Stride.TemplateGenerator/Stride.TemplateGenerator.csproj
- sources/tools/Stride.TemplateGenerator/TemplatePreprocessor.cs

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Stride Game Engine. It serves as a comprehensive technical reference for navigating architectural patterns, compilation pipelines, asset management systems, and test infrastructures.

---

## Core Engine & Graphics

### Graphics Abstraction Layer (GAL)
Stride uses a graphics abstraction layer to support multiple backends (Vulkan, Direct3D 11, Direct3D 12) through unified interfaces.
*   **GraphicsDevice**: The primary hardware context interface for resource creation, pipeline state management, and command queue scheduling.
    *   Direct3D 12 Implementation: `[sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:24-25]()`
    *   Vulkan Implementation: `[sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:18-19]()`
*   **CommandList**: Represents a recorded sequence of GPU operations (draw calls, resource barriers, state changes) translated into native command buffers before execution.
    *   Direct3D 12 Implementation: `[sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:54-54]()`
    *   Vulkan Implementation: `[sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:95-95]()`

### Natural Language to Code Entity: Graphics System
The following diagram maps high-level graphics concepts to their specific implementations in the Stride codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["GPU Interface"]
        B["Recorded Instructions"]
        C["Texture Resource"]
    end

    subgraph "Code Entity Space"
        A --> E["GraphicsDevice"]
        B --> F["CommandList"]
        C --> H["Texture"]
    end

    E -- "D3D12" --> E1["ID3D12Device"]
    E -- "Vulkan" --> E2["VkDevice"]
    F -- "Native List" --> F1["CompiledCommandList"]
    H -- "Descriptor" --> H1["CpuDescriptorHandle"]
```
Sources: `[sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-82]()`, `[sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:161-164]()`, `[sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:41-48]()`, `[sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs:52-56]()`

---

## Shader System (SDSL, Mixins & Compilers)

### SDSL (Stride Shading Language)
An extension of HLSL that introduces object-oriented concepts such as classes, single inheritance, composition, and shader mixins into GPU shaders.
*   **ShaderMixer**: The core compilation engine component responsible for taking multiple SDSL shader sources, resolving inheritance hierarchies, flattening compositions, and merging them into a unified intermediate representation (`SpirvBuffer`).
    *   Definition and Options: `[sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:21-33]()`
    *   Merge Entry Point: `[sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:37-38]()`
*   **SpirvContext**: Manages the instruction stream, capability declarations, type registries (`ReverseTypes`), and symbol naming maps during SPIR-V generation.
    *   Context Initialization: `[sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:48-51]()`
*   **SymbolTable**: Stores metadata regarding variables, functions, scopes, and types during SDSL parsing and AST analysis.
    *   Symbol Analysis: `[sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:27-29]()`

### Natural Language to Code Entity: Shader Pipeline
This diagram illustrates how a shader source file progresses through the Stride compilation pipeline.

```mermaid
graph LR
    subgraph "Input"
        S[".sdsl File"]
    end

    subgraph "Parsing & Analysis"
        P["SDSL Parser"] --> AST["Expression Tree"]
        AST --> ST["SymbolTable"]
    end

    subgraph "Mixing & Generation"
        SM["ShaderMixer"] --> EVAL["EvaluateInheritanceAndCompositions"]
        EVAL --> SPIRV["SpirvBuffer"]
    end

    subgraph "Final Output"
        SPIRV --> BC["SpirvBytecode"]
    end

    S --> P
    ST --> SM
```
Sources: `[sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:50-63]()`, `[sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:31-36]()`, `[sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:37-38]()`

---

## Build, Packaging & Platform Systems

### TFM & RID
*   **TFM (Target Framework Moniker)**: Specifies the target .NET runtime and API surface for a project (e.g., `net10.0-windows`, `net10.0-android`). Stride's build targets map TFMs to appropriate engine assemblies.
    *   TFM Derivation: `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:42-49]()`
*   **RID (Runtime Identifier)**: Specifies the target operating system and hardware architecture (e.g., `win-x64`, `linux-x64`, `android-x64`) for native assets and self-contained deployments.
    *   RID Configuration: `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:114-117]()`

### StridePlatform & Dev Packages
*   **StridePlatform**: An internal MSBuild property derived from target frameworks or explicit build switches (`Windows`, `Android`, `iOS`, `macOS`, `Game`) that dictates platform-specific compilation behaviors and asset output folder structures.
    *   Platform Resolution: `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:92-97]()`
*   **Dev Packages**: Local NuGet packages built dynamically from the engine source tree during development, enabling seamless testing and iteration across solution projects without requiring manual package version bumps. Version numbers are managed centrally via `SharedAssemblyInfo.cs` `[sources/shared/SharedAssemblyInfo.cs:40-54]()`.

Sources: `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:42-97]()`, `[sources/shared/SharedAssemblyInfo.cs:40-54]()`

---

## Data Management & Serialization

### Quantum & Odb
*   **Quantum**: Stride's high-performance data-driven property system and view model architecture used extensively in GameStudio to synchronize editor UI actions with underlying engine state changes and undo/redo stacks.
*   **Odb (Object Database)**: Stride's content-addressable storage layer that serializes assets into YAML files, tracks references via unique identifiers (`AssetId`), and manages fast caching during asset compilation. Packages (`Package`) define asset collections and serialization rules `[sources/assets/Stride.Core.Assets/Package.cs:48-55]()`.

Sources: `[sources/assets/Stride.Core.Assets/Package.cs:48-55]()`

---

## Testing & Continuous Integration

### Gold Images & Lavapipe
*   **Gold Images**: Reference master renderings used by the visual regression test suite (`GameTestBase`, `ImageTester`). Automated tests compare live rendered output against these gold screenshots to detect graphical regressions.
*   **Lavapipe**: An open-source Vulkan software implementation (`LLVMpipe`) utilized in continuous integration (CI) environments (GitHub Actions) to execute GPU rendering tests headless without requiring physical hardware accelerators.

Sources: `[README.md:101-105]()`

---

## Jargon & Abbreviations Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CBV** | Constant Buffer View. Passes uniform block data to shaders. | `[sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:30-32]()` |
| **SRV** | Shader Resource View. Exposes textures and buffers to shaders. | `[sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:30-32]()` |
| **UAV** | Unordered Access View. Enables read/write access for compute/pixel shaders. | `[sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:30-32]()` |
| **DSV** | Depth Stencil View. Manages depth and stencil buffer attachments. | `[sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs:54-56]()` |
| **RTV** | Render Target View. Binds color attachment surfaces for rendering. | `[sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs:50-52]()` |
| **SDSL** | Stride Shading Language. Object-oriented shader extension for C#. | `[sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:1-2]()` |
| **SDFX** | Stride Shader Effect. Collection of bundled shader passes and parameters. | `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:90-92]()` |
| **TFM** | Target Framework Moniker representing target .NET APIs. | `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:42-46]()` |
| **RID** | Runtime Identifier specifying target OS and architecture. | `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:114-117]()` |
| **Odb** | Object Database for asset content storage and serialization. | `[sources/assets/Stride.Core.Assets/Package.cs:48-55]()` |

Sources: `[sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:30-32]()`, `[sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs:50-56]()`, `[sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:42-92]()`, `[sources/assets/Stride.Core.Assets/Package.cs:48-55]()`