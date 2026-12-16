# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [Media/Images/LogoReimagined/LogoReimagined.blend](Media/Images/LogoReimagined/LogoReimagined.blend)
- [Media/Images/LogoReimagined/LogoReimagined.png](Media/Images/LogoReimagined/LogoReimagined.png)
- [Media/Images/LogoReimagined/LogoReimaginedBackground.png](Media/Images/LogoReimagined/LogoReimaginedBackground.png)
- [Media/Images/LogoReimagined/LogoReimaginedBackgroundTransparent.png](Media/Images/LogoReimagined/LogoReimaginedBackgroundTransparent.png)
- [Media/Images/LogoReimagined/LogoReimaginedTransparent.png](Media/Images/LogoReimagined/LogoReimaginedTransparent.png)
- [README.md](README.md)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/PremiumFeatures.md](docs/articles/PremiumFeatures.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)

</details>



This document provides a high-level introduction to AssetRipper, its core purpose as a Unity asset extraction and conversion tool, supported Unity versions, key features, Premium edition capabilities, and high-level architecture. 

For detailed installation steps and system requirements, see [Installation and Requirements](#1.1). For loading and export guides, see [Basic Usage](#1.2). For command-line arguments and headless automation, see [Command Line Interface](#1.3).

## What is AssetRipper

AssetRipper is an open-source tool designed for analyzing Unity game files, extracting serialized assets, and converting them back into editable formats compatible with the Unity Editor [README.md:8-11](), [docs/index.md:21-24](). It processes compiled Unity serialized files, resource containers, and asset bundles to reconstruct projects into native engine structures.

AssetRipper supports Unity engine versions ranging from `3.5.0` to `6000.4.X` [README.md:15](), [docs/index.md:28](). Originally created as a fork of `uTinyRipper`, the codebase incorporates heritage contributions from tools like `AssetStudio` [docs/articles/Credits.md:7-21]().

**Sources:** [README.md:8-15](), [docs/index.md:21-28](), [docs/articles/Credits.md:7-21]()

## Key Features and Capabilities

AssetRipper provides multiple core capabilities for game developers, modders, and security researchers:

| Capability | Description |
|------------|-------------|
| **Dependency Analysis** | Identify assets accidentally included in builds or locate broken references [README.md:10-13](), [docs/index.md:23-26](). |
| **Asset Conversion** | Convert compiled assets into native Unity formats (`YAML`, Prefabs, Scenes) [README.md:11](), [docs/index.md:24](). |
| **Code Identification** | Inspect and identify code blocks or symbols that could not be inlined or trimmed from builds [README.md:12](), [docs/index.md:25](). |
| **Multi-Backend Support** | Handle both **Mono** and **IL2Cpp** scripting backends for assembly reconstruction [docs/articles/PremiumFeatures.md:30-36](). |

**Sources:** [README.md:8-13](), [docs/index.md:21-26](), [docs/articles/PremiumFeatures.md:30-36]()

## High-Level Architecture

AssetRipper is organized around a multi-tier pipeline architecture separating import, processing, and export tasks across specialized namespaces and projects [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41](). Building from source requires the .NET 10 SDK and an IDE with C# 14 support [docs/articles/Requirements.md:15-24]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "UserInterfaces[User Interfaces]"
        GUI["AssetRipper.GUI.Free"]
        Web["AssetRipper.GUI.Web.Pages.IndexPage"]
    end
    
    subgraph "Pipeline[Architecture Pipeline]"
        Import["AssetRipper.Import"]
        Processing["AssetRipper.Processing"]
        Export["AssetRipper.Export"]
    end
    
    subgraph "Core[Core Models]"
        Assets["AssetRipper.Assets"]
        Logic["AssetRipper.SerializationLogic"]
    end
    
    GUI --> Web
    Web --> Import
    Import --> Processing
    Processing --> Export
    Import --> Assets
    Assets --> Logic
```

**Sources:** [README.md:8-15](), [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41](), [docs/articles/Requirements.md:15-24]()

## Assembly Management Subsystem

The assembly management subsystem handles parsing and resolving managed types from target games. It supports traditional metadata analysis for IL2Cpp builds via configurable script content levels and assembly mapping [docs/articles/PremiumFeatures.md:30-36]().

```mermaid
graph LR
    subgraph "InputSources[Input Sources]"
        MonoGame["Mono Assemblies"]
        IL2CppGame["IL2Cpp Metadata"]
    end
    
    subgraph "AssemblyManagement[Assembly Layer]"
        Dumper["AssetRipper.AssemblyDumper"]
        SLogic["AssetRipper.SerializationLogic"]
    end
    
    subgraph "OutputLayer[Target System]"
        ImportLayer["AssetRipper.Import"]
    end
    
    MonoGame --> Dumper
    IL2CppGame --> Dumper
    Dumper --> ImportLayer
    SLogic --> ImportLayer
```

**Sources:** [docs/articles/PremiumFeatures.md:30-36]()

## User Interfaces

AssetRipper provides three primary interface mechanisms:
- **Desktop GUI (`AssetRipper.GUI.Free`)**: Cross-platform desktop application hosting a local web-based interface [docs/articles/RunningOnMac.md:41-43]().
- **Web Interface (`AssetRipper.GUI.Web`)**: ASP.NET Core application managing routing, asset browsing APIs, and configuration [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41]().
- **Command Line Interface**: Headless operation and automation via command arguments.

For usage details, see [Basic Usage](#1.2) and [Command Line Interface](#1.3).

**Sources:** [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41](), [docs/articles/RunningOnMac.md:41-43]()

## Premium Edition

The Premium edition of AssetRipper introduces advanced reconstruction features designed to minimize discrepancies between ripped output and original development projects [README.md:19-22](), [docs/articles/PremiumFeatures.md:1-4](). Key features include:
- **Static Mesh Separation**: Reverses draw call batching optimizations to separate combined meshes [docs/articles/PremiumFeatures.md:6-14]().
- **Shader Decompilation**: Experimental decompiler supporting Vulkan and DirectX variants [docs/articles/PremiumFeatures.md:15-24]().
- **Prefab Outlining**: Rebuilds GameObject hierarchy repetitions into distinct prefabs [docs/articles/PremiumFeatures.md:25-29]().
- **Traditional IL2Cpp Analysis**: Advanced script and method recovery under Script Content Level 3 [docs/articles/PremiumFeatures.md:30-37]().
- **Asset Deduplication**: Reconstructs duplicated bundle assets back to single definitions [docs/articles/PremiumFeatures.md:38-52]().
- **User-Defined Package Export**: Automatically resolves references to Unity modules and packages [docs/articles/PremiumFeatures.md:54-62]().

**Sources:** [README.md:19-22](), [docs/articles/PremiumFeatures.md:1-62]()

## Getting Started

To get started with AssetRipper:
1. Review system requirements in [Installation and Requirements](#1.1).
2. Download and extract the release archive for your platform [docs/index.md:30-33]().
3. Launch the application (`AssetRipper.GUI.Free`) and load your Unity target files [docs/index.md:34-36]().
4. Configure export settings and perform your extraction.

**Sources:** [docs/index.md:30-38](), [docs/articles/Requirements.md:1-12]()

## Legal and Licensing

AssetRipper is open-source software licensed under the **GNU General Public License v3.0** [README.md:31-33](). It is an independent project not sponsored by or affiliated with Unity Technologies [README.md:34-35]().

**Sources:** [README.md:31-36]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/docfx_build.yml](.github/workflows/docfx_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj](Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)
- [nuget.config](nuget.config)

</details>



This page documents the system requirements and installation procedures for AssetRipper. It covers both running pre-built binaries and building from source, including platform-specific dependencies and Unity Editor requirements for working with exported assets.

For information about building the solution in a development context, see [Building from Source](#6.1). For basic usage after installation, see [Basic Usage](#1.2).

---

## System Requirements Overview

AssetRipper has distinct requirements depending on your use case:

| Use Case | Requirements |
|----------|--------------|
| **Running Pre-built Binaries** | No .NET installation required (NativeAOT self-contained) |
| **Building from Source** | .NET 10.0 SDK, compatible IDE with C# `latest` support |
| **Linux Desktop GUI** | `libwebkit2gtk` 4.1 or later |
| **Using Exported Assets** | Unity Editor matching the source game version (3.5.0 to 6000.4.X) |

**Sources:**
- [Source/Directory.Build.props:3-6]()
- [README.md:15-15]()

---

## NativeAOT Architecture

AssetRipper's binaries are compiled using .NET's NativeAOT (Ahead-of-Time) compilation. This produces self-contained executables that do not require a .NET runtime installation. The build process uses `PublishAot` and `IsAotCompatible` flags to ensure the codebase is compatible with static linking.

Title: "NativeAOT Compilation and Output Mapping"
```mermaid
graph LR
    subgraph "Source_Configuration"
        ["Directory.Build.props"] -- "IsAotCompatible: true" --> ["AssetRipper.GUI.Free.csproj"]
        ["Directory.Build.props"] -- "TargetFramework: net10.0" --> ["AssetRipper.GUI.Free.csproj"]
    end
    
    subgraph "Build_Process"
        ["AssetRipper.GUI.Free.csproj"] -- "dotnet publish -c Release -r {RID}" --> ["NativeAOT_Compiler"]
    end
    
    subgraph "Binary_Artifacts"
        ["NativeAOT_Compiler"] --> ["AssetRipper.GUI.Free.exe_win-x64"]
        ["NativeAOT_Compiler"] --> ["AssetRipper.GUI.Free_linux-x64"]
        ["NativeAOT_Compiler"] --> ["AssetRipper.GUI.Free_osx-arm64"]
    end

    style ["NativeAOT_Compiler"] stroke-dasharray: 5 5
```

The NativeAOT configuration is defined globally in `Directory.Build.props` [Source/Directory.Build.props:3-6]() and specifically for the GUI in its project file [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:6-6](). The GUI project also disables several framework features like `EventSourceSupport` and `MetricsSupport` to optimize for binary size [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:17-20]().

**Sources:**
- [Source/Directory.Build.props:3-6]()
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:6-22]()
- [.github/workflows/publish.yml:31-33]()

---

## Supported Platforms

AssetRipper provides native binaries for six platform/architecture combinations. These are defined in the CI build matrix within `publish.yml` [.github/workflows/publish.yml:14-22]():

| Platform | Architecture | Runtime Identifier (RID) | Executable Name |
|----------|--------------|-------------------|-----------------|
| Windows | x64 | `win-x64` | `AssetRipper.GUI.Free.exe` |
| Windows | ARM64 | `win-arm64` | `AssetRipper.GUI.Free.exe` |
| Linux | x64 | `linux-x64` | `AssetRipper.GUI.Free` |
| Linux | ARM64 | `linux-arm64` | `AssetRipper.GUI.Free` |
| macOS | x64 | `osx-x64` | `AssetRipper.GUI.Free` |
| macOS | ARM64 | `osx-arm64` | `AssetRipper.GUI.Free` |

**Sources:**
- [.github/workflows/publish.yml:14-22]()
- [docs/articles/Downloads.md:7-14]()

---

## Platform-Specific Dependencies

### Linux Requirements

The Linux desktop GUI requires `libwebkit2gtk` version 4.1 or later. This is a dependency of the web-based UI hosting layer used to render the interface in a native window.

**Installation commands by distribution:**

```bash
# Debian/Ubuntu
sudo apt install libwebkit2gtk-4.1-0

# Fedora
sudo dnf install webkit2gtk4.1

# Arch Linux
sudo pacman -S webkit2gtk-4.1
```

**Sources:**
- [.github/workflows/publish.yml:19-20]()

---

## Development Environment Setup

Building AssetRipper from source requires the following tools:

### Required Software

- **.NET 10.0 SDK** - The project targets `net10.0` as specified in [Source/Directory.Build.props:3-3]().
- **C# Latest Support** - The project uses the latest C# language features [Source/Directory.Build.props:5-5]().

### Supported IDEs

- **Visual Studio 2026** (Preview): Recommended for Windows development.
- **Visual Studio Code**: Cross-platform, requires the C# Dev Kit.
- **JetBrains Rider**: Cross-platform support for .NET 10.

### NuGet Configuration

AssetRipper relies on custom package feeds or standard NuGet configurations (`nuget.config`) to resolve all external dependencies.

**Sources:**
- [Source/Directory.Build.props:3-5]()
- [nuget.config:1-1]()

---

## Download Options and Distribution Channels

AssetRipper provides three distribution channels:

Title: "Code to Release Pipeline"
```mermaid
graph TD
    subgraph "Development"
        ["Master_Branch"] -- "Commit" --> ["GitHub_Actions"]
    end
    
    subgraph "CI_Workflows"
        ["GitHub_Actions"] -- "publish.yml" --> ["Build_Artifacts"]
    end
    
    subgraph "Channels"
        ["Build_Artifacts"] -- "Tag: v*.*.*" --> ["Stable_Release"]
        ["Build_Artifacts"] -- "Tag: *-pre" --> ["Pre_Release"]
        ["Build_Artifacts"] -- "No Tag" --> ["Nightly_Build"]
    end

    ["Stable_Release"] --- ["GitHub_Releases_Latest"]
    ["Pre_Release"] --- ["GitHub_Releases_All"]
    ["Nightly_Build"] --- ["Nightly_Link_Service"]
```

### Stable Releases
Tested versions for general use. Available at [GitHub Releases](https://github.com/AssetRipper/AssetRipper/releases/latest) [docs/articles/Downloads.md:3-14]().

### Pre-Releases
Experimental features for testing. These may be unstable [docs/articles/Downloads.md:18-22]().

### Nightly Builds
Automatic builds for every commit to `master`. Available via `nightly.link` [docs/articles/Downloads.md:24-37]().

**Sources:**
- [docs/articles/Downloads.md:1-40]()
- [.github/workflows/publish.yml:3-8]()

---

## Installation Procedures

### Windows
1. Download `AssetRipper_win_x64.zip` or `AssetRipper_win_arm64.zip` from the downloads page [docs/articles/Downloads.md:9-10]().
2. Extract the archive to a local directory [docs/index.md:33-33]().
3. Run `AssetRipper.GUI.Free.exe` [docs/index.md:34-34]().

### Linux
1. Download the appropriate ZIP or TAR archive [docs/articles/Downloads.md:13-14]().
2. Extract and grant execution permissions to the binary: `chmod +x AssetRipper.GUI.Free` [docs/articles/RunningOnMac.md:50-50]().
3. Run the executable: `./AssetRipper.GUI.Free` [docs/articles/RunningOnMac.md:42-42]().

### macOS
1. Download the matching architecture archive (`AssetRipper_mac_x64.zip` or `AssetRipper_mac_arm64.zip`) [docs/articles/RunningOnMac.md:11-12]().
2. Extract the archive [docs/articles/RunningOnMac.md:18-22]().
3. Open Terminal in the target folder and grant execution permissions: `chmod +x AssetRipper.GUI.Free` [docs/articles/RunningOnMac.md:48-51]().
4. Run the executable: `./AssetRipper.GUI.Free` [docs/articles/RunningOnMac.md:54-55]().
5. If blocked by Gatekeeper security policies, go to **System Settings > Privacy & Security** and click "Allow Anyway" [docs/articles/RunningOnMac.md:63-67]().

**Sources:**
- [docs/index.md:32-38]()
- [docs/articles/Downloads.md:7-14]()
- [docs/articles/RunningOnMac.md:9-78]()

---

## Unity Editor Requirements

To open and work with the assets exported by AssetRipper, you must have a compatible Unity Editor installed:

- **Supported Versions:** Unity `3.5.0` to `6000.4.X` [README.md:15-15]().
- **Matching Version:** It is strongly recommended to use the exact Unity version that the game was built with to avoid version serialization mismatches or import errors.

**Sources:**
- [README.md:15-15]()
- [docs/index.md:28-28]()

---

## Build Verification

The CI publish pipeline generates a `compile_time.txt` file in each artifact folder to verify build freshness [.github/workflows/publish.yml:41-41]().

Artifacts contain:
- The main native executable [.github/workflows/publish.yml:17-22]().
- Necessary runtime dynamic libraries (`.dll`, `.so`, or `.dylib`) [.github/workflows/publish.yml:50-52]().
- `compile_time.txt` [.github/workflows/publish.yml:41-41]().

**Sources:**
- [.github/workflows/publish.yml:17-53]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs](Source/AssetRipper.Export.UnityProjects/ExportHandler.cs)
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs](Source/AssetRipper.GUI.Web/GameFileLoader.cs)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs](Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs)
- [Source/AssetRipper.Processing/Assemblies/EmbeddedAssembly.cs](Source/AssetRipper.Processing/Assemblies/EmbeddedAssembly.cs)
- [Source/AssetRipper.Processing/AudioMixers/GuidIndexTable.cs](Source/AssetRipper.Processing/AudioMixers/GuidIndexTable.cs)
- [Source/AssetRipper.Processing/Notes.md](Source/AssetRipper.Processing/Notes.md)
- [docs/articles/CommonIssues.md](docs/articles/CommonIssues.md)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)

</details>



This page provides a practical technical guide for using AssetRipper to load, process, and export Unity game assets. It covers the application launch workflow, game file loading procedures, configuration setup, export operations via `ExportHandler` and `GameFileLoader`, and common troubleshooting steps for scripting backends.

---

## Application Launch

AssetRipper operates as a local web server hosted inside a native window or accessed via a browser. The desktop GUI uses `AssetRipper.GUI.Free` to launch the web interface [docs/articles/RunningOnMac.md:42]().

### Starting the Application

1.  **Download**: Obtain the latest release for your target platform (Windows, macOS, or Linux) from the [Downloads page](https://assetripper.github.io/AssetRipper/articles/Downloads.html) [docs/articles/Downloads.md:7-14]().
2.  **Execution**: Run the `AssetRipper.GUI.Free` executable.
    *   **macOS**: Grant execution permissions using `chmod +x AssetRipper.GUI.Free` and configure system security preferences [docs/articles/RunningOnMac.md:48-77]().
3.  **Unity Editor Dependency**: Ensure you have a compatible Unity Editor version installed that matches or exceeds the game version [docs/articles/Requirements.md:9-11]().

### Configuration and Arguments

Settings are automatically loaded from default paths via `GameFileLoader.LoadSettings()` [Source/AssetRipper.GUI.Web/GameFileLoader.cs:101-106]() using `FullConfiguration`. Command-line flags include:
*   `--port`: Specifies the web server port.
*   `--headless`: Disables automatic browser launching for headless or server environments [Source/AssetRipper.GUI.Web/GameFileLoader.cs:21]().
*   `--log`: Enables file logging.
*   `--logPath`: Sets a custom log directory.

Sources: [docs/articles/Downloads.md:7-14](), [docs/articles/RunningOnMac.md:42-77](), [docs/articles/Requirements.md:9-11](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:21](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:101-106]()

---

## Loading Game Files

Game file loading is managed by `GameFileLoader` and executed through `ExportHandler` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-45](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:52-57]().

### Loading Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User selects game folder or bundle files"]
    end

    subgraph "Code Entity Space"
        UI["WebGUI/API"] -- "IReadOnlyList<string> paths" --> GFL["GameFileLoader.LoadAndProcess"]
        GFL -- "paths, LocalFileSystem.Instance" --> EH["ExportHandler.LoadAndProcess"]
        EH -- "paths, fileSystem" --> EHL["ExportHandler.Load"]
        EHL -- "GameStructure.Load" --> GS["GameStructure"]
        GS --> GD["GameData.FromGameStructure"]
        EH -- "GameData" --> EHP["ExportHandler.Process"]
    end

    User --> UI
```
Sources: [docs/index.md:30-37](), [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-93](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:52-57]()

**Workflow Steps:**
1.  **Selection**: Users provide paths to game data folders or specific archive files [docs/index.md:36]().
2.  **Loading**: `GameFileLoader.LoadAndProcess` invokes `ExportHandler.LoadAndProcess`, which parses the file format structures into a `GameStructure` and constructs the `GameData` container [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-45](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:52-57]().
3.  **Processing**: `ExportHandler.Process` iterates through assembly and asset processors (`IAssetProcessor`) such as `AnimatorControllerProcessor` and `PrefabProcessor` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:47-93]().

Sources: [docs/index.md:30-37](), [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-93](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:52-57]()

---

## Common Issues and Troubleshooting

### Missing Mono Scripts
Mono scripts are typically compiled into C# assemblies (`.dll` files) rather than being stored directly in asset bundles [docs/articles/CommonIssues.md:3-7]().
*   **Resolution**: Include the folder containing game assemblies (`Managed/`) alongside the asset bundles during the import phase [docs/articles/CommonIssues.md:11-15](). Verify that the log indicates:
    ```text
    Import : Files use the 'Mono' scripting backend.
    ```
*   **IL2Cpp**: For IL2Cpp builds, use [Cpp2IL](https://github.com/SamboyCoding/Cpp2IL) to generate dummy assemblies. Modding frameworks like `Il2CppInterop` assemblies are incompatible [docs/articles/CommonIssues.md:29]().

### Duplicate and Modified Assemblies
*   **Duplicate Assemblies**: Logs showing `Could not add pe assembly to name dictionary!` indicate conflicting assembly names within subfolders [docs/articles/CommonIssues.md:31-40]().
*   **Modified Assemblies**: Publicized assemblies or attribute-stripped binaries alter field deserialization and break `MonoBehaviour` reconstruction [docs/articles/CommonIssues.md:41-50]().

### Linux File Handle Limits
*   **Too many open files**: On Linux, raise the file descriptor limit prior to execution using `ulimit -n 1048576` [docs/articles/CommonIssues.md:51-61]().

Sources: [docs/articles/CommonIssues.md:1-61]()

---

## Export Operations

Export actions are orchestrated via `ExportHandler` and `PrimaryContentExporter`, exposed through `GameFileLoader` methods [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-140](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:59-99]().

### Export Execution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User triggers 'Export Unity Project'"]
    end

    subgraph "Code Entity Space"
        UI["WebInterface"] -- "path" --> GFL["GameFileLoader.ExportUnityProject"]
        GFL -- "Validate" --> IVD["GameFileLoader.IsValidExportDirectory"]
        GFL -- "Check non-empty" --> UCD["GameFileLoader.UserConsentsToDeletion"]
        GFL -- "GameData, path" --> EH["ExportHandler.Export"]
        EH -- "Settings" --> PE["ProjectExporter.Export"]
        EH -- "Post-export" --> PPE["IPostExporter.DoPostExport"]
    end

    User --> UI
```
Sources: [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-140](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:59-142]()

### Export Modes
1.  **Export Unity Project**: Reconstructs complete directory trees (`Assets/`, `Packages/`, `ProjectSettings/`) using `ProjectExporter` followed by post-exporters like `ProjectVersionPostExporter` and `StreamingAssetsPostExporter` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-140]().
2.  **Export Primary Content**: Extracts raw asset formats (such as PNG textures or WAV audio files) directly into a flat directory without project metadata overhead via `PrimaryContentExporter` [Source/AssetRipper.GUI.Web/GameFileLoader.cs:78-99]().

### Export Safety and Validation
Before initiating file writes, `GameFileLoader.IsValidExportDirectory` ensures target paths are non-system directories [Source/AssetRipper.GUI.Web/GameFileLoader.cs:108-122](). If non-empty, `UserConsentsToDeletion` prompts the user for confirmation unless running in `--headless` mode [Source/AssetRipper.GUI.Web/GameFileLoader.cs:63-71](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:129-142]().

Sources: [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-140](), [Source/AssetRipper.GUI.Web/GameFileLoader.cs:59-142]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.GUI.Free/Program.cs](Source/AssetRipper.GUI.Free/Program.cs)
- [Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs](Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs)
- [Source/AssetRipper.GUI.Web/Arguments.cs](Source/AssetRipper.GUI.Web/Arguments.cs)
- [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj](Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj)
- [Source/AssetRipper.GUI.Web/Dialogs.cs](Source/AssetRipper.GUI.Web/Dialogs.cs)
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs](Source/AssetRipper.GUI.Web/Pages/Commands.cs)
- [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs](Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs)
- [Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js](Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js)
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs](Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs)
- [Source/AssetRipper.GUI.Web/WelcomeMessage.cs](Source/AssetRipper.GUI.Web/WelcomeMessage.cs)
- [Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs](Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs)
- [Source/AssetRipper.Tools.CabMapGenerator/AssetRipper.Tools.CabMapGenerator.csproj](Source/AssetRipper.Tools.CabMapGenerator/AssetRipper.Tools.CabMapGenerator.csproj)
- [Source/AssetRipper.Tools.CabMapGenerator/DictionarySerializerContext.cs](Source/AssetRipper.Tools.CabMapGenerator/DictionarySerializerContext.cs)
- [Source/AssetRipper.Tools.CabMapGenerator/Program.cs](Source/AssetRipper.Tools.CabMapGenerator/Program.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs](Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/DictionarySerializerContext.cs](Source/AssetRipper.Tools.DependenceGrapher/DictionarySerializerContext.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/Program.cs](Source/AssetRipper.Tools.DependenceGrapher/Program.cs)
- [Source/AssetRipper.Tools.JsonSerializer/JsonObjectSerializerContext.cs](Source/AssetRipper.Tools.JsonSerializer/JsonObjectSerializerContext.cs)
- [Source/AssetRipper.Tools.JsonSerializer/Program.cs](Source/AssetRipper.Tools.JsonSerializer/Program.cs)

</details>



AssetRipper provides a command-line interface (CLI) that enables automated Unity asset extraction and conversion. While primarily used to launch the web-based UI, the CLI supports arguments for headless operation, port configuration, and logging, allowing it to be integrated into automation workflows.

Sources: [Source/AssetRipper.GUI.Free/Program.cs:1-3](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-88]()

## Command Line Architecture

AssetRipper's CLI is built on top of an ASP.NET Core web application. When the executable is launched, it parses arguments using the `Ookii.CommandLine` library to configure the `WebApplicationLauncher`, which then hosts the internal API and UI [Source/AssetRipper.GUI.Web/Arguments.cs:1-29](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-42]().

### Natural Language to Code Entity Map

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Argument Parser** | `Arguments.Parse(args)` | Uses `[GeneratedParser]` and `Ookii.CommandLine` to transform strings into typed options [Source/AssetRipper.GUI.Web/Arguments.cs:6-8](). |
| **Application Entry** | `WebApplicationLauncher.Launch` | Orchestrates logging, localization, and the Kestrel web server [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:40-69](). |
| **Headless Mode** | `GameFileLoader.Headless` | Boolean flag that suppresses browser launching and native dialogs [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:73-73](). |
| **Command Logic** | `AssetRipper.GUI.Web.Pages.Commands` | Contains internal structs like `LoadFolder` and `ExportUnityProject` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-140](). |
| **Execution Flow** | `ICommand.Execute(HttpRequest)` | The interface for all CLI-accessible operations [Source/AssetRipper.GUI.Web/Pages/Commands.cs:36-37](). |

Title: CLI Execution and Web Server Initialization
```mermaid
graph TD
    subgraph "CLI Entry [AssetRipper.GUI.Free]"
        A["Program.cs"] --> B["WebApplicationLauncher.Launch(args)"]
    end

    subgraph "Argument Processing [AssetRipper.GUI.Web]"
        B --> C["Arguments.Parse"]
        C --> D["Arguments Object"]
        D --> |"Port"| E["builder.WebHost.UseUrls"]
        D --> |"Headless"| F["GameFileLoader.Headless = true"]
        D --> |"LogPath"| G["Logger.Add(new FileLogger(logPath))"]
        D --> |"LocalWebFiles"| H["StaticContentLoader.Add"]
    end

    subgraph "Command Dispatch [AssetRipper.GUI.Web.Pages]"
        I["HTTP POST Request"] --> J["Commands.HandleCommand<T>"]
        J --> K["T : ICommand"]
        K --> L["GameFileLoader.LoadAndProcess"]
    end
```
Sources: [Source/AssetRipper.GUI.Free/Program.cs:1-3](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-42](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:71-88](), [Source/AssetRipper.GUI.Web/Arguments.cs:6-29](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:163-168]()

## Command Line Arguments

The CLI supports several parameters to control the behavior of the underlying web server and logging systems. These are defined in the `Arguments` class using `CommandLineArgument` attributes [Source/AssetRipper.GUI.Web/Arguments.cs:10-28]().

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--port` | `int` | `0` (Random) | Sets the TCP port for the web interface [Source/AssetRipper.GUI.Web/Arguments.cs:10-12](). |
| `--headless` | `bool` | `false` | If true, prevents the application from calling `OpenUrl` to launch the browser [Source/AssetRipper.GUI.Web/Arguments.cs:26-28](). |
| `--log` | `bool` | `true` | Enables or disables file logging [Source/AssetRipper.GUI.Web/Arguments.cs:14-16](). |
| `--logPath` | `string` | `null` | Custom path for the log file. If null, a timestamped file is created [Source/AssetRipper.GUI.Web/Arguments.cs:18-20](). |
| `--local-web-file` | `string[]` | `[]` | Replaces embedded static sources (CSS/JS) with local files [Source/AssetRipper.GUI.Web/Arguments.cs:22-24](). |

Sources: [Source/AssetRipper.GUI.Web/Arguments.cs:10-28](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:32-38](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:71-85]()

## Automation and Headless Operation

AssetRipper can operate in a headless mode where no browser is launched and no native file dialogs are used. This is controlled via the `--headless` flag, which sets `GameFileLoader.Headless` to `true` [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:73-73]().

### Data Flow for Automated Commands

When operating headlessly, the system relies on `POST` requests to specific web endpoints. The `Commands` static class handles these requests by reading `Path` data from the form body instead of invoking a `NativeDialog` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:38-59]().

Title: Automated Command Flow
```mermaid
sequenceDiagram
    participant Script as "Automation Script"
    participant App as "WebApplication"
    participant Cmd as "Commands.LoadFolder"
    participant GFL as "GameFileLoader"

    Script->>App: POST /LoadFolder (Path="C:/GameData")
    App->>Cmd: Execute(HttpRequest)
    Note over Cmd: form.TryGetValue("Path", out values)
    Cmd->>GFL: LoadAndProcess(paths)
    GFL-->>Cmd: Task Completed
    Cmd-->>App: Redirect("/")
    App-->>Script: 302 Found
```
Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:73-73](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:62-88](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:163-168]()

## Available CLI Endpoints

AssetRipper uses web endpoints to execute operations, which function as the equivalent of explicit CLI action verbs when interacting via scripts:

### 1. Load Data
*   **Endpoint:** `/LoadFolder` or `/LoadFile`
*   **Method:** `POST`
*   **Payload:** `application/x-www-form-urlencoded` containing `Path` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:21-21]().
*   **Behavior:** Triggers `GameFileLoader.LoadAndProcess`. If `Path` is missing and `NativeDialog.Supported` is true, it falls back to a UI dialog [Source/AssetRipper.GUI.Web/Pages/Commands.cs:41-48]().
*   **Sources:** [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-88]()

### 2. Export Unity Project
*   **Endpoint:** `/Export/UnityProject`
*   **Method:** `POST`
*   **Payload:** `Path` (string), `CreateSubfolder` (bool).
*   **Behavior:** Calls `GameFileLoader.ExportUnityProject(path)` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:110-110]().
*   **Sources:** [Source/AssetRipper.GUI.Web/Pages/Commands.cs:90-114]()

### 3. Export Primary Content
*   **Endpoint:** `/Export/PrimaryContent`
*   **Method:** `POST`
*   **Payload:** `Path` (string), `CreateSubfolder` (bool).
*   **Behavior:** Calls `GameFileLoader.ExportPrimaryContent(path)` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:136-136]().
*   **Sources:** [Source/AssetRipper.GUI.Web/Pages/Commands.cs:116-140]()

### 4. Reset
*   **Endpoint:** `/Reset`
*   **Method:** `POST`
*   **Behavior:** Clears current bundles and resets `GameFileLoader` state via `GameFileLoader.Reset()` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:158-158]().
*   **Sources:** [Source/AssetRipper.GUI.Web/Pages/Commands.cs:154-161]()

## Implementation Details

### Logging and Log Rotation
If `--log` is enabled, `WebApplicationLauncher` initializes a `FileLogger`. If no `logPath` is provided, it generates a name using the pattern `AssetRipper_yyyyMMdd_HHmmss.log` inside `LocalFileSystem.ExecutingDirectory` [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:77-85]().
*   **Sources:** [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:77-85]()

### Static Content Overrides
The `--local-web-file` argument allows developers to inject local `.css` or `.js` files into `StaticContentLoader`. This facilitates testing UI modifications without recompiling the `AssetRipper.GUI.Web` project's embedded resources [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:49-66]().
*   **Sources:** [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:49-66]()

## Development Utility Tools

AssetRipper includes several specialized standalone CLI tools for development and analysis under the `AssetRipper.Tools` namespace, each with their own entry points and argument parsers [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:27-29]().

| Tool | Purpose |
| :--- | :--- |
| `CabMapGenerator` | Scans files and generates a JSON mapping of Serialized Files to their containing Bundles [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:28-30](). |
| `DependenceGrapher` | Analyzes asset dependencies and exports them to a text file, supporting filters by ClassID or PathID [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:52-60](). |
| `JsonSerializer` | Serializes Unity assets into JSON format for inspection. |

### CabMapGenerator Implementation
The `CabMapGenerator` iterates through target paths, loads files via `SchemeReader.LoadFile`, and maps `serializedFile.NameFixed` to `container.NameFixed` for all entries inside a `FileContainer` [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:70-85]().
*   **Sources:** [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:64-87]()

### DependenceGrapher Logic
The `DependenceGrapher` uses `asset.FetchDependencies()` to trace cross-references, leveraging `IAssetFilter` implementations (such as `ClassIDFilter` or `PathIDFilter`) to narrow down the target scope [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:132-171]().

Title: DependenceGrapher Internal Flow
```mermaid
graph LR
    subgraph "FilterSystem"
        A["ClassIDFilter"]
        B["PathIDFilter"]
        C["NameFilter"]
    end
    
    subgraph "AnalysisPipeline"
        D["SchemeReader.LoadFile"] --> E["GameAssetFactory"]
        E --> F["asset.FetchDependencies()"]
        F --> G["FileIdentifier Mapping"]
        G --> H["TextWriter Output"]
    end
    
    A & B & C -.-> F
```
Sources: [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:132-153](), [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:164-180]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/AssetRipper.AssemblyDumper.NativeEnumExtractor.csproj](Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/AssetRipper.AssemblyDumper.NativeEnumExtractor.csproj)
- [Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/Program.cs](Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/Program.cs)
- [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj](Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass998_SaveAssembly.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass998_SaveAssembly.cs)
- [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj](Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj)
- [Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj](Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj)
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs](Source/AssetRipper.Export.UnityProjects/ExportHandler.cs)
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs](Source/AssetRipper.GUI.Web/GameFileLoader.cs)
- [Source/AssetRipper.Import/AssetRipper.Import.csproj](Source/AssetRipper.Import/AssetRipper.Import.csproj)
- [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs](Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs)
- [Source/AssetRipper.Processing/Assemblies/EmbeddedAssembly.cs](Source/AssetRipper.Processing/Assemblies/EmbeddedAssembly.cs)
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs](Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs)
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj](Source/AssetRipper.Processing/AssetRipper.Processing.csproj)
- [Source/AssetRipper.Processing/AudioMixers/GuidIndexTable.cs](Source/AssetRipper.Processing/AudioMixers/GuidIndexTable.cs)
- [Source/AssetRipper.Processing/Notes.md](Source/AssetRipper.Processing/Notes.md)
- [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj](Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj)
- [Source/AssetRipper.Tools.DependenceGrapher/AssetRipper.Tools.DependenceGrapher.csproj](Source/AssetRipper.Tools.DependenceGrapher/AssetRipper.Tools.DependenceGrapher.csproj)
- [Source/AssetRipper.Tools.RawTextureExtractor/AssetRipper.Tools.RawTextureExtractor.csproj](Source/AssetRipper.Tools.RawTextureExtractor/AssetRipper.Tools.RawTextureExtractor.csproj)
- [docs/articles/CommonIssues.md](docs/articles/CommonIssues.md)

</details>



## Purpose and Scope

This document describes AssetRipper's fundamental three-tier architecture: **Import → Process → Export**. These core systems form the backbone of the application, responsible for loading Unity game files, transforming assets into a normalized representation, and generating exportable Unity projects or standalone content. AssetRipper supports Unity versions from `3.5.0` to `6000.5.X`.

For detailed information about specific subsystems, refer to the child pages:
- Internal asset representation and data structures: see [Asset Model](#2.1)
- File loading and deserialization: see [Import System](#2.2)
- Asset transformation pipeline: see [Processing System](#2.3)
- Unity project generation: see [Export System](#2.4)
- Script type resolution and assembly handling: see [Assembly Management](#2.5)

Sources:
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:1-27]()
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-165]()

## Architectural Overview

AssetRipper follows a classic three-tier pipeline architecture where each tier has distinct responsibilities and operates on well-defined data structures. The system processes Unity game files through successive transformations until they can be exported as editable Unity projects.

The high-level orchestration is managed by the `ExportHandler` class [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-25](), which coordinates the pipeline through its core methods: `Load` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-45](), `Process` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:47-55](), and `Export` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](). Additionally, the web GUI layer utilizes `GameFileLoader` [Source/AssetRipper.GUI.Web/GameFileLoader.cs:13-33]() to interface between API requests and the underlying `ExportHandler`.

### System Component Map

```mermaid
graph TB
    subgraph "ImportTier"
        Import["AssetRipper.Import"]
        GameStructure["GameStructure"]
    end
    
    subgraph "CoreDataModel"
        GameData["GameData"]
        GameBundle["GameBundle"]
        AssetCollection["AssetCollection"]
    end
    
    subgraph "ProcessingTier"
        Processing["AssetRipper.Processing"]
        IAssetProcessor["IAssetProcessor"]
        MethodStubbingProcessor["MethodStubbingProcessor"]
    end
    
    subgraph "ExportTier"
        ExportUnityProjects["AssetRipper.Export.UnityProjects"]
        ExportHandler["ExportHandler"]
        ProjectExporter["ProjectExporter"]
    end
    
    Import --> GameStructure
    GameStructure --> GameData
    GameData --> GameBundle
    GameBundle --> AssetCollection
    
    GameData --> Processing
    Processing --> IAssetProcessor
    IAssetProcessor --> MethodStubbingProcessor
    
    GameData --> ExportUnityProjects
    ExportUnityProjects --> ExportHandler
    ExportHandler --> ProjectExporter
```

Sources:
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-126]()
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:1-27]()
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:1-18]()
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs:11-35]()

### Three-Tier Pipeline Workflow

```mermaid
graph LR
    subgraph "ImportPhase"
        Paths["IReadOnlyList<string> paths"] --> Load["ExportHandler.Load"]
        Load --> GameStructure["GameStructure.Load"]
        GameStructure --> GameData["GameData.FromGameStructure"]
    end
    
    subgraph "ProcessingPhase"
        GameData --> Process["ExportHandler.Process"]
        Process --> GetProcessors["ExportHandler.GetProcessors"]
        GetProcessors --> ProcLoop["IAssetProcessor.Process"]
    end
    
    subgraph "ExportPhase"
        ProcLoop --> Export["ExportHandler.Export"]
        Export --> ProjExp["ProjectExporter.Export"]
        ProjExp --> PostExp["IPostExporter.DoPostExport"]
    end
```

Sources:
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-140]()
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs:52-75]()

---

## 2.1. Asset Model

The core data model centers around `UnityObjectBase` and `IUnityObjectBase`, representing individual Unity assets. Assets are grouped into collections (`AssetCollection`) and bundles (`GameBundle`), forming a hierarchical container structure managed globally by `GameData`. References between assets are tracked using `PPtr<TAsset>` pointers, and complex types utilize `SerializableStructure` and `SerializableValue`.

For detailed information, see [Asset Model](#2.1).

Sources:
- [Source/AssetRipper.Assets/UnityObjectBase.cs:12-30]()

---

## 2.2. Import System

The Import System handles raw file I/O, compression/decompression (supporting LZ4, LZMA, Zstandard, Brotli, and GZip), type tree parsing, and serialized file parsing. The `GameStructure` loader detects platform-specific game layouts, instantiating `SmartStream` and bundle block readers to ingest files into memory.

For detailed information, see [Import System](#2.2).

Sources:
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:1-27]()
- [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:1-17]()

---

## 2.3. Processing System

The Processing System applies semantic transformations to imported game data via a pipeline of `IAssetProcessor` implementations [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:1-18](). Processors reconstruct complex or optimized-away data structures such as lighting data, animators, audio mixers, prefab outlines, and static meshes. For example, `MethodStubbingProcessor` replaces method bodies with minimal implementations during assembly processing [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs:11-35](), and `AttributePolyfillGenerator` injects polyfills into managed assemblies [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs:17-49]().

For detailed information, see [Processing System](#2.3).

Sources:
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:1-18]()
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs:11-35]()
- [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs:17-49]()

---

## 2.4. Export System

The Export System orchestrates project generation and content extraction through `ExportHandler` and `ProjectExporter` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-126](). It supports dual export modes: full Unity project reconstruction (with YAML walkers and `.meta` file generation) and primary content extraction via `PrimaryContentExporter` [Source/AssetRipper.GUI.Web/GameFileLoader.cs:78-98](). A post-export pipeline finalizes the generated workspace using implementations of `IPostExporter` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:112-140]().

For detailed information, see [Export System](#2.4).

Sources:
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-140]()
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs:78-98]()

---

## 2.5. Assembly Management

Assembly Management handles script type resolution and assembly loading across Mono and IL2Cpp scripting backends. Using `AsmResolver.DotNet` [Source/AssetRipper.Import/AssetRipper.Import.csproj:10-10]() and `AssetRipper.Cpp2IL.Core` [Source/AssetRipper.Import/AssetRipper.Import.csproj:12-12](), the `IAssemblyManager` architecture resolves managed types, processes serialization rules via `AssetRipper.SerializationLogic` [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:1-13](), and executes assembly dumper passes.

For detailed information, see [Assembly Management](#2.5).

Sources:
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:9-17]()
- [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:1-13]()

---

# Page: Asset Model

# Asset Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.Tests/Usings.cs](Source/AssetRipper.AssemblyDumper.Tests/Usings.cs)
- [Source/AssetRipper.Assets.Tests/AccessListTests.cs](Source/AssetRipper.Assets.Tests/AccessListTests.cs)
- [Source/AssetRipper.Assets.Tests/AssetListTests.cs](Source/AssetRipper.Assets.Tests/AssetListTests.cs)
- [Source/AssetRipper.Assets.Tests/ProcessedBundleTests.cs](Source/AssetRipper.Assets.Tests/ProcessedBundleTests.cs)
- [Source/AssetRipper.Assets.Tests/SceneDefinitionTests.cs](Source/AssetRipper.Assets.Tests/SceneDefinitionTests.cs)
- [Source/AssetRipper.Assets/Bundles/Bundle.cs](Source/AssetRipper.Assets/Bundles/Bundle.cs)
- [Source/AssetRipper.Assets/Bundles/DefaultGameInitializer.cs](Source/AssetRipper.Assets/Bundles/DefaultGameInitializer.cs)
- [Source/AssetRipper.Assets/Bundles/GameBundle.FromPaths.cs](Source/AssetRipper.Assets/Bundles/GameBundle.FromPaths.cs)
- [Source/AssetRipper.Assets/Bundles/GameBundle.cs](Source/AssetRipper.Assets/Bundles/GameBundle.cs)
- [Source/AssetRipper.Assets/Bundles/IDependencyProvider.cs](Source/AssetRipper.Assets/Bundles/IDependencyProvider.cs)
- [Source/AssetRipper.Assets/Bundles/IGameInitializer.cs](Source/AssetRipper.Assets/Bundles/IGameInitializer.cs)
- [Source/AssetRipper.Assets/Bundles/IResourceProvider.cs](Source/AssetRipper.Assets/Bundles/IResourceProvider.cs)
- [Source/AssetRipper.Assets/Bundles/ProcessedBundle.cs](Source/AssetRipper.Assets/Bundles/ProcessedBundle.cs)
- [Source/AssetRipper.Assets/Bundles/SerializedBundle.cs](Source/AssetRipper.Assets/Bundles/SerializedBundle.cs)
- [Source/AssetRipper.Assets/Collections/SceneDefinition.cs](Source/AssetRipper.Assets/Collections/SceneDefinition.cs)
- [Source/AssetRipper.Assets/Generics/AccessList.cs](Source/AssetRipper.Assets/Generics/AccessList.cs)
- [Source/AssetRipper.Assets/Generics/AssetList.cs](Source/AssetRipper.Assets/Generics/AssetList.cs)
- [Source/AssetRipper.Assets/Generics/PPtrAccessList.cs](Source/AssetRipper.Assets/Generics/PPtrAccessList.cs)
- [Source/AssetRipper.Assets/IUnityAssetBase.cs](Source/AssetRipper.Assets/IUnityAssetBase.cs)
- [Source/AssetRipper.Assets/IUnityObjectBase.cs](Source/AssetRipper.Assets/IUnityObjectBase.cs)
- [Source/AssetRipper.Assets/UnityAssetBase.cs](Source/AssetRipper.Assets/UnityAssetBase.cs)
- [Source/AssetRipper.Assets/UnityObjectBase.cs](Source/AssetRipper.Assets/UnityObjectBase.cs)
- [Source/AssetRipper.Export.UnityProjects/MetaPtr.cs](Source/AssetRipper.Export.UnityProjects/MetaPtr.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ProjectYamlWalker.cs](Source/AssetRipper.Export.UnityProjects/Project/ProjectYamlWalker.cs)
- [Source/AssetRipper.Export.UnityProjects/YamlWalker.cs](Source/AssetRipper.Export.UnityProjects/YamlWalker.cs)
- [Source/AssetRipper.IO.Files/AssetType.cs](Source/AssetRipper.IO.Files/AssetType.cs)
- [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs](Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs)
- [Source/AssetRipper.Import/AssetCreation/TypeTreeObject.cs](Source/AssetRipper.Import/AssetCreation/TypeTreeObject.cs)
- [Source/AssetRipper.Import/Structure/Assembly/MonoBehaviourExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/MonoBehaviourExtensions.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/ITypeResolver.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/ITypeResolver.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/ManagedReferenceRegistryReader.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/ManagedReferenceRegistryReader.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/TypeTreeResolver.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/TypeTreeResolver.cs)
- [Source/AssetRipper.Import/Structure/GameStructure.cs](Source/AssetRipper.Import/Structure/GameStructure.cs)
- [Source/AssetRipper.Processing/AssetGroup.cs](Source/AssetRipper.Processing/AssetGroup.cs)
- [Source/AssetRipper.Processing/GeneratedObjectBase.cs](Source/AssetRipper.Processing/GeneratedObjectBase.cs)
- [Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectGroup.cs](Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectGroup.cs)
- [Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectProcessor.cs](Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectProcessor.cs)
- [Source/AssetRipper.Processing/Textures/SpriteInformationObject.cs](Source/AssetRipper.Processing/Textures/SpriteInformationObject.cs)
- [Source/AssetRipper.SerializationLogic/Notes.md](Source/AssetRipper.SerializationLogic/Notes.md)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorControllerParameterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorControllerParameterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AvatarConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AvatarConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/ClassIDTypeExtention.cs](Source/AssetRipper.SourceGenerated.Extensions/ClassIDTypeExtention.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/EnlightenSceneMappingExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/EnlightenSceneMappingExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateBehavioursPairExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateBehavioursPairExtensions.cs)
- [Source/AssetRipper.Tests/ExportTests.cs](Source/AssetRipper.Tests/ExportTests.cs)
- [Source/AssetRipper.Tests/SerializableStructureTests.cs](Source/AssetRipper.Tests/SerializableStructureTests.cs)
- [Source/AssetRipper.Yaml/YAMLDocument.cs](Source/AssetRipper.Yaml/YAMLDocument.cs)
- [Source/AssetRipper.Yaml/YAMLMappingNode.cs](Source/AssetRipper.Yaml/YAMLMappingNode.cs)
- [Source/UnityEngine/Rendering/SphericalHarmonicsL2.cs](Source/UnityEngine/Rendering/SphericalHarmonicsL2.cs)

</details>



The purpose of this page is to detail how AssetRipper represents Unity assets in memory after deserialization from binary format. The scope covers the core architectural types including `UnityAssetBase`, `UnityObjectBase`, dynamic structures (`SerializableStructure`, `SerializableValue`, `SerializableType`), asset creation via `GameAssetFactory`, collection and bundle hierarchies, and cross-reference handling (`PPtr`).

For information about how assets are initially loaded from files, see [Import System](#2.2). For information about how script types are resolved from assemblies, see [Assembly Management](#2.5).

## Asset Representation Overview

AssetRipper uses two primary strategies for representing assets in memory:

1. **Source-Generated Assets**: Concrete C# classes for known Unity types (e.g., `Texture2D`, `GameObject`, `Material`), generated from Unity's type trees and stored in `AssetRipper.SourceGenerated`. These inherit from `UnityObjectBase` [Source/AssetRipper.Assets/UnityObjectBase.cs:12-13]().
2. **Dynamic Assets**: Runtime-constructed types for MonoBehaviour scripts and unknown/type-tree-driven assets, represented by `SerializableStructure` containing values, or encapsulated within `TypeTreeObject` [Source/AssetRipper.Import/AssetCreation/TypeTreeObject.cs:14-22]().

All asset representations implement `IUnityAssetBase` and `IUnityObjectBase`, providing support for binary reading (`ReadEditor`, `ReadRelease`), binary writing (`WriteEditor`, `WriteRelease`), and visitor-based traversal (`WalkEditor`, `WalkRelease`, `WalkStandard`) for export tasks [Source/AssetRipper.Assets/IUnityAssetBase.cs:10-40](), [Source/AssetRipper.Assets/IUnityObjectBase.cs:8-29]().

Sources: [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:1-67](), [Source/AssetRipper.Assets/UnityObjectBase.cs:12-30](), [Source/AssetRipper.Assets/IUnityAssetBase.cs:10-51](), [Source/AssetRipper.Import/AssetCreation/TypeTreeObject.cs:14-22]()

## GameAssetFactory Deserialization Dispatch

The `GameAssetFactory` serves as the central dispatcher for asset deserialization. It receives an `AssetInfo` metadata record (containing ClassID, PathID, and collection context) and a byte span, routing them to the correct instantiation logic based on Unity version and ClassID [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:41-67]().

### System Mapping: Deserialization Dispatch

The following diagram bridges the logical deserialization flow to the specific code entities responsible for each branch.

Title: GameAssetFactory Deserialization Dispatch
```mermaid
graph TB
    ReadAsset["GameAssetFactory.ReadAsset()"]
    VersionCheck{"Collection.Version < 3.5?"}
    ClassIDCheck{"ClassID == MonoBehaviour?"}
    
    UnreadableObject["UnreadableObject"]
    ReadMonoBehaviour["GameAssetFactory.ReadMonoBehaviour()"]
    ReadNormalObject["GameAssetFactory.ReadNormalObject()"]
    
    CreateAsset["GameAssetFactory.CreateAsset()"]
    TypeTreeCheck{"TypeTreeNodeStruct.TryMakeFromTypeTree()"}
    UnknownObject["UnknownObject"]
    
    MonoBehaviourCreate["MonoBehaviour.Create()"]
    TypeTreeAvailable{"Type tree available?"}
    SerializableTreeType["SerializableTreeType.FromRootNode()"]
    UnloadedStructure["UnloadedStructure"]
    
    ReadAsset --> VersionCheck
    VersionCheck -->|"< 3.5"| UnreadableObject
    VersionCheck -->|">= 3.5"| ClassIDCheck
    ClassIDCheck -->|"Yes"| ReadMonoBehaviour
    ClassIDCheck -->|"No"| ReadNormalObject
    
    ReadNormalObject --> CreateAsset
    CreateAsset -->|"null"| TypeTreeCheck
    TypeTreeCheck -->|"Yes"| TypeTreeObjectCreate["TypeTreeObject.Create()"]
    TypeTreeCheck -->|"No"| UnknownObject
    
    ReadMonoBehaviour --> MonoBehaviourCreate
    MonoBehaviourCreate --> TypeTreeAvailable
    TypeTreeAvailable -->|"Yes"| SerializableTreeType
    TypeTreeAvailable -->|"No"| UnloadedStructure
```

* **UnreadableObject**: Created for assets in Unity versions below 3.5 or stripped assets, as layout structures changed significantly [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:52-58]().
* **MonoBehaviour**: Handled specially via `ReadMonoBehaviour()` to associate script types and structures [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:59-62]().
* **Normal Objects**: Routed through `CreateAsset()` to instantiate source-generated classes [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:136-138](). If creation returns null or fails, type trees or `UnknownObject` fallbacks are used [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:138-143]().

Sources: [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:41-205]()

## SerializableStructure and SerializableValue

Dynamic and script-based assets rely on `SerializableStructure` to store arbitrary field layouts defined by type metadata.

### System Mapping: Serializable Data Structures

This diagram associates the conceptual asset data model with the `SerializableValue` and `SerializableStructure` implementations.

Title: Serializable Data Hierarchy
```mermaid
graph LR
    subgraph "SerializableStructure"
        Type["SerializableType Type"]
        Depth["int Depth"]
        Fields["SerializableValue[] Fields"]
    end
    
    subgraph "SerializableValue"
        PValue["ulong PValue"]
        CValue["object CValue"]
    end
    
    subgraph "CValue Types"
        String["System.String"]
        Asset["IUnityAssetBase"]
        Structure["SerializableStructure"]
        PPtr["IPPtr"]
        Pair["SerializablePair"]
        Arrays["Primitive Arrays"]
    end
    
    Fields -.contains.-> SerializableValue
    CValue -.can be.-> String
    CValue -.can be.-> Asset
    CValue -.can be.-> Structure
    CValue -.can be.-> PPtr
    CValue -.can be.-> Pair
    CValue -.can be.-> Arrays
```

Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:14-150]()

## Lazy Loading with UnloadedStructure

`UnloadedStructure` acts as a placeholder that defers parsing of complex `MonoBehaviour` or untyped structures until required by subsequent passes or export routines [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:18-19]().

Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:14-152](), [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:69-98]()

## Asset Hierarchy and Bundles

Assets and collections are organized hierarchically within bundles and game structures [Source/AssetRipper.Assets/Bundles/Bundle.cs:13-37]().

* **Bundle**: A container that holds `AssetCollection` instances, `ResourceFile` items, and child `Bundle` objects [Source/AssetRipper.Assets/Bundles/Bundle.cs:13-37]().
* **GameBundle**: The root bundle encompassing an entire game instance, managing resource providers and initializing file dependency graphs [Source/AssetRipper.Assets/Bundles/GameBundle.cs:9-20](), [Source/AssetRipper.Assets/Bundles/GameBundle.FromPaths.cs:21-29]().
* **AssetCollection**: Represents a group of assets originating from a single serialized file [Source/AssetRipper.Assets/Collections/AssetCollection.cs:1-10]().
* **AssetInfo**: Metadata record holding `PathID`, `ClassID`, and parent collection references for each object [Source/AssetRipper.Assets/UnityObjectBase.cs:24-28]().

Sources: [Source/AssetRipper.Assets/Bundles/Bundle.cs:13-70](), [Source/AssetRipper.Assets/Bundles/GameBundle.cs:9-93](), [Source/AssetRipper.Assets/Bundles/GameBundle.FromPaths.cs:11-147](), [Source/AssetRipper.Assets/Collections/AssetCollection.cs:1-10]()

---

# Page: Import System

# Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.Downloader/AssetRipper.AssemblyDumper.Downloader.csproj](Source/AssetRipper.AssemblyDumper.Downloader/AssetRipper.AssemblyDumper.Downloader.csproj)
- [Source/AssetRipper.AssemblyDumper.Downloader/Program.cs](Source/AssetRipper.AssemblyDumper.Downloader/Program.cs)
- [Source/AssetRipper.AssemblyDumper.NuGetFixer/AssetRipper.AssemblyDumper.NuGetFixer.csproj](Source/AssetRipper.AssemblyDumper.NuGetFixer/AssetRipper.AssemblyDumper.NuGetFixer.csproj)
- [Source/AssetRipper.AssemblyDumper.NuGetFixer/Program.cs](Source/AssetRipper.AssemblyDumper.NuGetFixer/Program.cs)
- [Source/AssetRipper.Assets/AssetRipper.Assets.csproj](Source/AssetRipper.Assets/AssetRipper.Assets.csproj)
- [Source/AssetRipper.IO.Files.SourceGenerator/ParameterExtensions.cs](Source/AssetRipper.IO.Files.SourceGenerator/ParameterExtensions.cs)
- [Source/AssetRipper.IO.Files.SourceGenerator/Program.cs](Source/AssetRipper.IO.Files.SourceGenerator/Program.cs)
- [Source/AssetRipper.IO.Files.SourceGenerator/TypeExtensions.cs](Source/AssetRipper.IO.Files.SourceGenerator/TypeExtensions.cs)
- [Source/AssetRipper.IO.Files.Tests/MultiFileStreamTests.cs](Source/AssetRipper.IO.Files.Tests/MultiFileStreamTests.cs)
- [Source/AssetRipper.IO.Files.Tests/PartialStreamTests.cs](Source/AssetRipper.IO.Files.Tests/PartialStreamTests.cs)
- [Source/AssetRipper.IO.Files.Tests/SmartStreamTests.cs](Source/AssetRipper.IO.Files.Tests/SmartStreamTests.cs)
- [Source/AssetRipper.IO.Files.Tests/VirtualFileSystemTests.cs](Source/AssetRipper.IO.Files.Tests/VirtualFileSystemTests.cs)
- [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj](Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj)
- [Source/AssetRipper.IO.Files/BundleFiles/BundleHeader.cs](Source/AssetRipper.IO.Files/BundleFiles/BundleHeader.cs)
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs](Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs)
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs](Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs)
- [Source/AssetRipper.IO.Files/BundleFiles/LzmaCompression.cs](Source/AssetRipper.IO.Files/BundleFiles/LzmaCompression.cs)
- [Source/AssetRipper.IO.Files/BundleFiles/RawWeb/RawWebBundleFile.cs](Source/AssetRipper.IO.Files/BundleFiles/RawWeb/RawWebBundleFile.cs)
- [Source/AssetRipper.IO.Files/CompressedFiles/Brotli/BrotliFile.cs](Source/AssetRipper.IO.Files/CompressedFiles/Brotli/BrotliFile.cs)
- [Source/AssetRipper.IO.Files/CompressedFiles/GZip/GZipFile.cs](Source/AssetRipper.IO.Files/CompressedFiles/GZip/GZipFile.cs)
- [Source/AssetRipper.IO.Files/Exceptions/DecompressionFailedException.cs](Source/AssetRipper.IO.Files/Exceptions/DecompressionFailedException.cs)
- [Source/AssetRipper.IO.Files/Exceptions/InvalidFormatException.cs](Source/AssetRipper.IO.Files/Exceptions/InvalidFormatException.cs)
- [Source/AssetRipper.IO.Files/Exceptions/UnsupportedBundleDecompression.cs](Source/AssetRipper.IO.Files/Exceptions/UnsupportedBundleDecompression.cs)
- [Source/AssetRipper.IO.Files/FileSystem.cs](Source/AssetRipper.IO.Files/FileSystem.cs)
- [Source/AssetRipper.IO.Files/FileSystem.g.cs](Source/AssetRipper.IO.Files/FileSystem.g.cs)
- [Source/AssetRipper.IO.Files/IScheme.cs](Source/AssetRipper.IO.Files/IScheme.cs)
- [Source/AssetRipper.IO.Files/LocalFileSystem.g.cs](Source/AssetRipper.IO.Files/LocalFileSystem.g.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedReader.cs](Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedReader.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedWriter.cs](Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedWriter.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/LocalSerializedObjectIdentifier.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/LocalSerializedObjectIdentifier.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileHeader.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileHeader.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.Hash128.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.Hash128.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileBuilder.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileBuilder.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileException.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileException.cs)
- [Source/AssetRipper.IO.Files/Streams/MultiFileStream.cs](Source/AssetRipper.IO.Files/Streams/MultiFileStream.cs)
- [Source/AssetRipper.IO.Files/Streams/PartialStream.cs](Source/AssetRipper.IO.Files/Streams/PartialStream.cs)
- [Source/AssetRipper.IO.Files/Streams/Smart/SmartStream.cs](Source/AssetRipper.IO.Files/Streams/Smart/SmartStream.cs)
- [Source/AssetRipper.IO.Files/VirtualFileSystem.cs](Source/AssetRipper.IO.Files/VirtualFileSystem.cs)
- [Source/AssetRipper.IO.Files/WebFiles/WebFile.cs](Source/AssetRipper.IO.Files/WebFiles/WebFile.cs)
- [Source/AssetRipper.Import/Platforms/AndroidGameStructure.cs](Source/AssetRipper.Import/Platforms/AndroidGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/LinuxGameStructure.cs](Source/AssetRipper.Import/Platforms/LinuxGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/MacGameStructure.cs](Source/AssetRipper.Import/Platforms/MacGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/MixedGameStructure.cs](Source/AssetRipper.Import/Platforms/MixedGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/PS4GameStructure.cs](Source/AssetRipper.Import/Platforms/PS4GameStructure.cs)
- [Source/AssetRipper.Import/Platforms/PlatformChecker.cs](Source/AssetRipper.Import/Platforms/PlatformChecker.cs)
- [Source/AssetRipper.Import/Platforms/PlatformGameStructure.cs](Source/AssetRipper.Import/Platforms/PlatformGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/SwitchGameStructure.cs](Source/AssetRipper.Import/Platforms/SwitchGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/WebGLGameStructure.cs](Source/AssetRipper.Import/Platforms/WebGLGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/WebPlayerGameStructure.cs](Source/AssetRipper.Import/Platforms/WebPlayerGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/WiiUGameStructure.cs](Source/AssetRipper.Import/Platforms/WiiUGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/WindowsPhoneGameStructure.cs](Source/AssetRipper.Import/Platforms/WindowsPhoneGameStructure.cs)
- [Source/AssetRipper.Import/Platforms/iOSGameStructure.cs](Source/AssetRipper.Import/Platforms/iOSGameStructure.cs)
- [Source/AssetRipper.Import/Structure/KeyValuePairHashSetExtensions.cs](Source/AssetRipper.Import/Structure/KeyValuePairHashSetExtensions.cs)
- [Source/AssetRipper.Import/Structure/ZipExtractor.cs](Source/AssetRipper.Import/Structure/ZipExtractor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/EditorSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/EditorSettingsExtensions.cs)
- [Source/AssetRipper.Tests/LinuxGameStructureTests.cs](Source/AssetRipper.Tests/LinuxGameStructureTests.cs)
- [Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj](Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj)

</details>



## Purpose and Scope

The Import System is the first tier in AssetRipper's three-tier architecture. It provides the file I/O layer, compression handling, and binary parsing necessary to transform Unity's proprietary storage formats into an in-memory asset model. It bridges the gap between raw bytes on disk and the `AssetModel` by handling endianness, bundle block decompression, multi-file streams, and serialized file metadata parsing.

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-103]()
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs:26-33]()

---

## Architecture Overview

The Import System is primarily contained within `AssetRipper.IO.Files` and `AssetRipper.Import`. It operates by identifying file types (Bundles, Serialized Files, Archives), decompressing data blocks, and then parsing the metadata required to locate individual assets.

### Import System Data Flow

```mermaid
graph TD
    subgraph "File Identification"
        FileStream["SmartStream"]
        Detection["SerializedFile.IsSerializedFile()"]
        MultiStream["MultiFileStream.OpenRead()"]
    end

    subgraph "Container Parsing"
        BundleFile["FileStreamBundleFile"]
        BlockReader["BundleFileBlockReader"]
        Decompression["LZ4Codec / LzmaCompression / ZstdCompression"]
    end

    subgraph "Serialization Parsing"
        SerFile["SerializedFile.Read()"]
        Metadata["SerializedFileMetadata"]
        ObjectInfo["ObjectInfo"]
    end

    subgraph "Object Creation"
        Factory["GameAssetFactory"]
        Asset["UnityObjectBase"]
    end

    FileStream --> Detection
    MultiStream --> Detection
    Detection --> BundleFile
    BundleFile --> BlockReader
    BlockReader --> Decompression
    Decompression --> SerFile
    SerFile --> Metadata
    Metadata --> ObjectInfo
    ObjectInfo --> Factory
    Factory --> Asset
```

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:74-103]()
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs:26-33]()
- [Source/AssetRipper.IO.Files/Streams/MultiFileStream.cs:69-85]()

---

## File I/O and Stream Management

AssetRipper uses a specialized streaming layer to handle large Unity files efficiently without exhausting system memory.

### SmartStream and Reference Counting
The `SmartStream` class is a wrapper around `Stream` that implements reference counting. This allows multiple assets or sub-files within a bundle to point to the same underlying data source without redundant file handles or memory allocations.

- **`CreateReference()`**: Increments the internal counter and returns a reference [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:158-158]().
- **`FreeReference()`**: Decrements the counter and disposes the stream if it reaches zero [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:164-164]().
- **`PartialStream`**: Provides a windowed view into a larger stream, used for reading specific assets within a `.assets` file or uncompressed bundle block [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:145-145]().

### MultiFileStream Handling
Unity games split large asset files into numbered chunks (e.g., `.split0`, `.split1`). The `MultiFileStream` class coordinates multiple underlying file streams into a single contiguous seekable stream interface.

- **`IsMultiFile()`**: Uses regular expressions to detect split file naming patterns [Source/AssetRipper.IO.Files/Streams/MultiFileStream.cs:39-42]().
- **`OpenRead()`**: Enumerates sequence parts, orders them using `SplitNameComparer`, and opens them sequentially [Source/AssetRipper.IO.Files/Streams/MultiFileStream.cs:168-207]().

### Compression Handling
AssetRipper integrates several compression libraries to handle Unity's various storage modes:

| Format | Implementation | Usage |
| :--- | :--- | :--- |
| **LZ4** | `K4os.Compression.LZ4` | Default for modern Unity Bundles (Chunk-based) [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:12]() |
| **LZMA** | `LzmaCompression` | Legacy Unity Bundles and highly compressed metadata [Source/AssetRipper.IO.Files/BundleFiles/LzmaCompression.cs:1-10]() |
| **Zstandard** | `ZstdSharp.Port` | Modern high-performance compression used in recent Unity versions [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:14]() |
| **Brotli / GZip** | `SharpCompress` | WebGL builds and internal resource archives [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:13]() |

Sources:
- [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:9-15]()
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:89-126]()
- [Source/AssetRipper.IO.Files/Streams/MultiFileStream.cs:39-207]()

---

## Bundle File Parsing

Unity Bundle files (`.bundle`, `.unity3d`) are containers that store multiple serialized files and resource blobs.

### Bundle Block Reader
The `BundleFileBlockReader` is responsible for decompressing data chunks on-the-fly.
1. It reads the `BlocksInfo` which contains a list of `StorageBlock` definitions [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:11-16]().
2. It calculates the offset of the requested entry within the decompressed data stream [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:44-53]().
3. If a block is compressed (LZ4/LZMA/Zstd), it is decompressed into a `SmartStream`. AssetRipper uses an arbitrary 50MB limit (`MaxMemoryStreamLength`) to decide between memory-backed or temp-file-backed streams to prevent RAM exhaustion [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:172-194]().

`FileStreamBundleFile` manages reading bundle headers, parsing metadata blocks (supporting uncompressed, LZMA, and LZ4 compression modes), and mapping out the directory tree [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs:26-170]().

Sources:
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:29-159]()
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs:26-170]()

---

## Serialized File Parsing & Metadata

`SerializedFile` represents the `.assets` or `.sharedassets` format. It contains the actual binary representation of Unity objects.

### Endianness Management
Unity files can be either Little Endian (PC, Mobile) or Big Endian (Wii U, PS3). 
- The `SerializedFileHeader` contains an `Endianess` boolean for versions >= 9 [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:68-72]().
- `TransferInstructionFlags.SwapEndianess` is set if the file's endianness differs from the host architecture [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:52-55]().

### Metadata and Object Parsing
The `SerializedFileMetadata` class parses the structure of the file:
- **Types**: An array of `SerializedType` containing type tree information [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:95]().
- **ObjectInfo**: A map of every object in the file, including its `FileID` (PathID), offset, byte size, `ClassID`, and `SerializedTypeIndex` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:40-125]().
- **Externals**: A list of `FileIdentifier` dependencies (other `.assets` files) [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:109]().

#### Type Tree and Version Checks
Type trees describe the fields of a class. AssetRipper parses these into internal structures.
- **Generation Handling**: The parser checks feature flags like `HasEnableTypeTree`, `HasScriptTypes`, `HasRefTypes`, and `HasLargeFilesSupport` to determine which metadata fields are present based on the file format version [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:21-45]().

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-118]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:7-132]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:39-126]()

---

## Platform Structure Detection & Extraction

AssetRipper automatically detects game structures and platform-specific layouts to facilitate assembly loading and asset swizzling.

### Archive Extraction
The `ZipExtractor` handles mobile and console package formats by decompressing them into temporary directories using `SharpCompress`:
- **Android**: `.apk`, `.xapk`, `.apks`, `.apk+`, `.obb` [Source/AssetRipper.Import/Structure/ZipExtractor.cs:11-16]().
- **iOS**: `.ipa` [Source/AssetRipper.Import/Structure/ZipExtractor.cs:18]().
- **Consoles**: `.vpk` (PS Vita) [Source/AssetRipper.Import/Structure/ZipExtractor.cs:17]().
- **Windows**: `.appx`, `.xap` [Source/AssetRipper.Import/Structure/ZipExtractor.cs:19-20]().

### Platform Game Structure
`PlatformGameStructure` coordinates the discovery of engine files, data folders, streaming assets, and managed assembly paths (`ManagedPath`, `Il2CppGameAssemblyPath`, `Il2CppMetaDataPath`). It provides lookup functions like `RequestDependency()`, `RequestAssembly()`, and `RequestResource()` [Source/AssetRipper.Import/Platforms/PlatformGameStructure.cs:14-142]().

Sources:
- [Source/AssetRipper.Import/Structure/ZipExtractor.cs:25-52]()
- [Source/AssetRipper.Import/Platforms/PlatformGameStructure.cs:14-142]()

---

## Code Entity Mapping

The following diagrams map logical import stages to the specific classes and methods that implement them.

### Import Processing Flow Map

```mermaid
graph LR
    subgraph "AssetRipper.IO.Files"
        F_SmartStream["SmartStream.OpenRead()"]
        F_Bundle["FileStreamBundleFile.Read()"]
        F_Block["BundleFileBlockReader.ReadEntry()"]
        F_Serialized["SerializedFile.Read()"]
        F_Metadata["SerializedFileMetadata.Read()"]
        F_Object["ObjectInfo.Read()"]
    end

    subgraph "AssetRipper.Import"
        I_Zip["ZipExtractor.Process()"]
        I_GameStruct["PlatformGameStructure.CollectFiles()"]
        I_Factory["GameAssetFactory"]
    end

    I_Zip -- "Extracts to" --> F_SmartStream
    I_GameStruct -- "Uses" --> F_SmartStream
    F_SmartStream -- "Loaded into" --> F_Bundle
    F_Bundle -- "Uses" --> F_Block
    F_Block -- "Produces" --> F_SmartStream
    F_Serialized -- "Calls" --> F_Metadata
    F_Metadata -- "Reads" --> F_Object
    F_Object -- "Locates Data for" --> I_Factory
```

Sources:
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs:26-33]()
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:91-103]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:47-53]()
- [Source/AssetRipper.Import/Structure/ZipExtractor.cs:25-52]()
- [Source/AssetRipper.Import/Platforms/PlatformGameStructure.cs:144-160]()

### Stream and Decompression Pipeline

```mermaid
graph TD
    Container["FileStreamBundleFile.ReadMetadata()"] --> CheckCompress{"Header.Flags.GetCompression()"}
    CheckCompress -->|None| ReadMeta["ReadMetadata()"]
    CheckCompress -->|Lzma| DecompLzma["LzmaCompression.DecompressLzmaStream()"]
    CheckCompress -->|Lz4| DecompLz4["LZ4Codec.Decode()"]
    
    ContainerData["FileStreamBundleFile.ReadFileStreamData()"] --> BlockReader["BundleFileBlockReader.ReadEntry()"]
    BlockReader --> CheckBlock{"StorageBlocks[i].CompressionType"}
    CheckBlock -->|None| Partial["SmartStream.CreatePartial()"]
    CheckBlock -->|Lz4| DecodeBlock["LZ4Codec.Decode()"]
    CheckBlock -->|Lzma| DecodeLzma["LzmaCompression.DecompressLzmaStream()"]
    
    Partial --> OutStream["SmartStream"]
    DecodeBlock --> OutStream
    DecodeLzma --> OutStream
```

Sources:
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/FileStreamBundleFile.cs:44-103]()
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/BundleFileBlockReader.cs:29-159]()

---

# Page: Processing System

# Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/AssetsExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Project/AssetsExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/PrefabExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Project/PrefabExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/SceneYamlExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/SceneYamlExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/StrippedAssetExtensions.cs](Source/AssetRipper.Export.UnityProjects/StrippedAssetExtensions.cs)
- [Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/InformationTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/InformationTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/IAssemblyManager.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/IAssemblyManager.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs)
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs](Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs)
- [Source/AssetRipper.Processing/Editor/EditorFormatConverter.cs](Source/AssetRipper.Processing/Editor/EditorFormatConverter.cs)
- [Source/AssetRipper.Processing/Editor/EditorFormatConverterAsync.cs](Source/AssetRipper.Processing/Editor/EditorFormatConverterAsync.cs)
- [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs](Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs)
- [Source/AssetRipper.Processing/LightingDataProcessor.cs](Source/AssetRipper.Processing/LightingDataProcessor.cs)
- [Source/AssetRipper.Processing/MainAssetProcessor.cs](Source/AssetRipper.Processing/MainAssetProcessor.cs)
- [Source/AssetRipper.Processing/OriginalPathHelper.cs](Source/AssetRipper.Processing/OriginalPathHelper.cs)
- [Source/AssetRipper.Processing/Prefabs/GameObjectHierarchyObject.cs](Source/AssetRipper.Processing/Prefabs/GameObjectHierarchyObject.cs)
- [Source/AssetRipper.Processing/Prefabs/PrefabHierarchyObject.cs](Source/AssetRipper.Processing/Prefabs/PrefabHierarchyObject.cs)
- [Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs](Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs)
- [Source/AssetRipper.Processing/Prefabs/SceneHierarchyObject.cs](Source/AssetRipper.Processing/Prefabs/SceneHierarchyObject.cs)
- [Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs](Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs)
- [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs](Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AssetBundleExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AssetBundleExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PrefabInstanceExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PrefabInstanceExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PropertyNameExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PropertyNameExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/RendererExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/RendererExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StaticBatchInfoExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StaticBatchInfoExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs)

</details>



The Processing System in AssetRipper is responsible for transforming and enhancing assets after they have been imported into memory (`GameData`) but before they are passed to the export pipeline. This critical middle stage performs various modifications to improve the quality of extracted assets, fix missing editor-only data, reconstruct hierarchies, and prepare assets for proper export to a Unity project.

Sources: [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:70-71](), [Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs:16-17]()

## Overview

The Processing System takes the raw parsed `GameData` structure and applies an ordered sequence of processors implementing `IAssetProcessor`. These processors enrich the collection with generated assets (such as lighting data, audio mixer effects, and prefab/scene hierarchies) and convert runtime representations into editor-compatible formats.

```mermaid
flowchart LR
    ImportSys["ImportSystem"] --> |"GameData"| ProcSys["ProcessingSystem"]
    ProcSys --> |"Enhanced GameData"| ExportSys["ExportSystem"]
    
    subgraph "Processing Subsystems"
        IAP["IAssetProcessor"]
        EFP["EditorFormatProcessor"]
        LDP["LightingDataProcessor"]
        PP["PrefabProcessor"]
        AMP["AudioMixerProcessor"]
    end
```
Sources: [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:58-59](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-28](), [Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs:14-15](), [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-27]()

## Architecture and Processor Pipeline

The architecture centers around the `IAssetProcessor` interface, which defines a single `Process(GameData gameData)` method contract. Processors execute sequentially or in parallel depending on their design.

### Code Entity Mapping
The following diagram maps high-level processing concepts to their specific implementations in the codebase.

```mermaid
classDiagram
    class IAssetProcessor {
        <<interface>>
        +Process(GameData gameData)
    }
    
    class EditorFormatProcessor {
        -ITagManager tagManager
        -BundledAssetsExportMode bundledAssetsExportMode
        +Process(GameData gameData)
        -Convert(IUnityObjectBase asset)
        -ConvertAsync(IUnityObjectBase asset)
    }

    class LightingDataProcessor {
        +Process(GameData gameData)
        -AddRenderer(ILightingDataAsset asset, IRenderer renderer)
        -AddTerrain(ILightingDataAsset asset, ITerrain terrain)
    }

    class PrefabProcessor {
        +Process(GameData gameData)
        -AddMissingTransforms(...)
    }

    class AudioMixerProcessor {
        +Process(GameData gameData)
    }

    IAssetProcessor <|-- EditorFormatProcessor
    IAssetProcessor <|-- LightingDataProcessor
    IAssetProcessor <|-- PrefabProcessor
    IAssetProcessor <|-- AudioMixerProcessor
```
Sources: [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:58-89](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-34](), [Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs:14-16](), [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-32]()

## EditorFormatProcessor

The `EditorFormatProcessor` primarily handles "editor-only" fields. These fields exist in the Unity Editor but are stripped or omitted in compiled game release files. Without this processing, those fields default to zero or null.

```mermaid
flowchart TD
    Proc["EditorFormatProcessor.Process"] --> Seq["Sequential Processing over GetReleaseAssets"]
    Proc --> Par["Parallel.ForEach over GetReleaseAssets"]
    
    Seq --> Go["IGameObject.ConvertToEditorFormat"]
    Seq --> Rend["EditorFormatConverter.Convert(IRenderer)"]
    Seq --> Anim["AnimationClipConverter.Process"]
    Seq --> Pl["PlayerSettings TypeTreeObject"]
    
    Par --> Trans["EditorFormatConverterAsync.Convert(ITransform)"]
    Par --> Mesh["IMesh.SetMeshOptimizationFlags"]
    Par --> Terr["ITerrain.ScaleInLightmap"]
    Par --> Bundle["IAssetBundle.PreloadTable.Clear"]
```
Sources: [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:70-179](), [Source/AssetRipper.Processing/Editor/EditorFormatConverterAsync.cs:29-60]()

Key operations performed by `EditorFormatProcessor`:
*   **Transform Recovery**: Calculates root order and reconstructs `ITransform.LocalEulerAnglesHint_C4` from quaternion rotations via `EditorFormatConverterAsync.Convert(ITransform)` [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:161-163](), [Source/AssetRipper.Processing/Editor/EditorFormatConverterAsync.cs:29-44]().
*   **Player Settings Configuration**: Adjusts compatibility levels and scripting runtimes based on whether `mscorlib2` is present in the `IAssemblyManager` [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:130-152]().
*   **Preload Table Clearing**: Clears the `PreloadTable` on `IAssetBundle` assets to save memory and processing time during export [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:173-177]().

Sources: [Source/AssetRipper.Processing/Editor/EditorFormatProcessor.cs:70-179]()

## Specialized Processors

### Lighting Data Processing
The `LightingDataProcessor` implements `IAssetProcessor` to generate missing `LightingDataAsset` structures for scenes that contain lightmaps [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-37](). It associates renderers, terrains, and lights with their corresponding lightmap indices and scale/offset properties [Source/AssetRipper.Processing/LightingDataProcessor.cs:130-156]().

Sources: [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-110]()

### Audio Mixer Processing
The `AudioMixerProcessor` reconstructs `AudioMixer` components, including nested groups, effect chains, parameters, and snapshots from low-level mixer constant representations [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-54](). It ensures parameters and GUID tables are correctly mapped across mixer constants.

Sources: [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-71]()

### Animator Controller Processing
Animator reconstruction relies on classes like `AnimatorStateMachineContext` to parse controller state machine graphs, layers, states, and transition rules [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:27-72](). This handles both Unity 5+ structured states and older legacy state graphs.

Sources: [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:27-82]()

### Prefab and Hierarchy Processing
The `PrefabProcessor` organizes `GameObject` and `Component` trees into structured exportable hierarchies:
*   **Missing Transforms**: Scans for `IGameObject` instances missing a `Transform` component and automatically inserts a default `ITransform` [Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs:81-106]().
*   **Hierarchy Objects**: Creates `SceneHierarchyObject` and `PrefabHierarchyObject` instances inheriting from `GameObjectHierarchyObject` to properly group assets for YAML serialization [Source/AssetRipper.Processing/Prefabs/PrefabHierarchyObject.cs:15-46]().

Sources: [Source/AssetRipper.Processing/Prefabs/PrefabProcessor.cs:14-128](), [Source/AssetRipper.Processing/Prefabs/PrefabHierarchyObject.cs:15-46]()

### Scene and Static Mesh Processing
Scenes are processed using dedicated handlers that assemble scene definitions (`SceneDefinitionProcessor`) and structure components for export via `SceneExportCollection` [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs:11-34](). Static mesh separation and outline flags are configured during the processing phase to isolate sub-meshes and prepare them for asset separation features.

Sources: [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs:11-65]()

---

# Page: Export System

# Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.Tests/TypeSignatureNameTests.cs](Source/AssetRipper.AssemblyDumper.Tests/TypeSignatureNameTests.cs)
- [Source/AssetRipper.Assets.Tests/AssetEqualityTests.cs](Source/AssetRipper.Assets.Tests/AssetEqualityTests.cs)
- [Source/AssetRipper.Export.Modules.Textures/AssetRipper.Export.Modules.Textures.csproj](Source/AssetRipper.Export.Modules.Textures/AssetRipper.Export.Modules.Textures.csproj)
- [Source/AssetRipper.Export.PrimaryContent/AssetRipper.Export.PrimaryContent.csproj](Source/AssetRipper.Export.PrimaryContent/AssetRipper.Export.PrimaryContent.csproj)
- [Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs](Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs)
- [Source/AssetRipper.Export.PrimaryContent/JsonContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/JsonContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs](Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Textures/TextureExporter.cs](Source/AssetRipper.Export.PrimaryContent/Textures/TextureExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExporter.cs](Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/AssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/AssetRipper.Export.UnityProjects.csproj](Source/AssetRipper.Export.UnityProjects/AssetRipper.Export.UnityProjects.csproj)
- [Source/AssetRipper.Export.UnityProjects/Audio/YamlAudioExporter.cs](Source/AssetRipper.Export.UnityProjects/Audio/YamlAudioExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExporter.cs](Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/DummyAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/DummyAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/EmptyExportCollection.cs](Source/AssetRipper.Export.UnityProjects/EmptyExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs](Source/AssetRipper.Export.UnityProjects/ExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/FailExportCollection.cs](Source/AssetRipper.Export.UnityProjects/FailExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/IPostExporter.cs](Source/AssetRipper.Export.UnityProjects/IPostExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/PathIdMapping/PathIdMapExporter.cs](Source/AssetRipper.Export.UnityProjects/PathIdMapping/PathIdMapExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/DefaultYamlExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/DefaultYamlExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ManagerAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/ManagerAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ManagerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Project/ManagerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/PackageManifest.cs](Source/AssetRipper.Export.UnityProjects/Project/PackageManifest.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/PackageManifestPostExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/PackageManifestPostExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/PackageManifestSerializerContext.cs](Source/AssetRipper.Export.UnityProjects/Project/PackageManifestSerializerContext.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ProjectVersionPostExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/ProjectVersionPostExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/SceneAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Project/SceneAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/SceneAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/SceneAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/StreamingAssetsPostExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/StreamingAssetsPostExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/RawAssets/UnknownExportCollection.cs](Source/AssetRipper.Export.UnityProjects/RawAssets/UnknownExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/RawAssets/UnreadableExportCollection.cs](Source/AssetRipper.Export.UnityProjects/RawAssets/UnreadableExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs](Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/ShaderExporterBase.cs](Source/AssetRipper.Export.UnityProjects/Shaders/ShaderExporterBase.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExporter.cs](Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/SkipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/SkipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExporter.cs](Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/YamlSpriteExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/YamlSpriteExporter.cs)
- [Source/AssetRipper.Export/Configuration/ExportSettings.cs](Source/AssetRipper.Export/Configuration/ExportSettings.cs)
- [Source/AssetRipper.Export/Configuration/ImageExportFormat.cs](Source/AssetRipper.Export/Configuration/ImageExportFormat.cs)
- [Source/AssetRipper.Export/Configuration/ScriptLanguageVersion.cs](Source/AssetRipper.Export/Configuration/ScriptLanguageVersion.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptContentLevelDropDownSetting.cs](Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptContentLevelDropDownSetting.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptLanguageVersionDropDownSetting.cs](Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptLanguageVersionDropDownSetting.cs)
- [Source/AssetRipper.IO.Files.Tests/GetUniqueNameTests.cs](Source/AssetRipper.IO.Files.Tests/GetUniqueNameTests.cs)
- [Source/AssetRipper.IO.Files.Tests/RandomData.cs](Source/AssetRipper.IO.Files.Tests/RandomData.cs)
- [Source/AssetRipper.Import/Configuration/ScriptContentLevel.cs](Source/AssetRipper.Import/Configuration/ScriptContentLevel.cs)
- [Source/AssetRipper.Numerics.Tests/RangeTests.cs](Source/AssetRipper.Numerics.Tests/RangeTests.cs)
- [Source/AssetRipper.Processing/TraversalHelperMethods.cs](Source/AssetRipper.Processing/TraversalHelperMethods.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AssetRipper.SourceGenerated.Extensions.csproj](Source/AssetRipper.SourceGenerated.Extensions/AssetRipper.SourceGenerated.Extensions.csproj)
- [Source/AssetRipper.SourceGenerated.Extensions/MatrixParameterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MatrixParameterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteAtlasExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteAtlasExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VectorParameterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/VectorParameterExtensions.cs)
- [Source/AssetRipper.Tests/Traversal/CustomInjectedObjectBase.Walk.cs](Source/AssetRipper.Tests/Traversal/CustomInjectedObjectBase.Walk.cs)
- [Source/AssetRipper.Tests/Traversal/DefaultJsonWalkerTests.cs](Source/AssetRipper.Tests/Traversal/DefaultJsonWalkerTests.cs)
- [Source/AssetRipper.Tests/Traversal/DefaultYamlWalkerTests.cs](Source/AssetRipper.Tests/Traversal/DefaultYamlWalkerTests.cs)
- [Source/AssetRipper.Tests/Traversal/YamlWalkerTests.cs](Source/AssetRipper.Tests/Traversal/YamlWalkerTests.cs)
- [Source/AssetRipper.Tools.SystemTester/Program.cs](Source/AssetRipper.Tools.SystemTester/Program.cs)
- [Source/AssetRipper.Yaml/Extensions/YamlArrayExtensions.cs](Source/AssetRipper.Yaml/Extensions/YamlArrayExtensions.cs)
- [Source/AssetRipper.Yaml/YAMLSequenceNode.cs](Source/AssetRipper.Yaml/YAMLSequenceNode.cs)
- [Source/AssetRipper.Yaml/YamlScalarNode.BoolListNode.cs](Source/AssetRipper.Yaml/YamlScalarNode.BoolListNode.cs)
- [Source/AssetRipper.Yaml/YamlScalarNode.CharListNode.cs](Source/AssetRipper.Yaml/YamlScalarNode.CharListNode.cs)
- [Source/AssetRipper.Yaml/YamlScalarNode.Creation.cs](Source/AssetRipper.Yaml/YamlScalarNode.Creation.cs)
- [Source/AssetRipper.Yaml/YamlScalarNode.NumericListNode.cs](Source/AssetRipper.Yaml/YamlScalarNode.NumericListNode.cs)

</details>



The Export System is the final stage of the AssetRipper extraction pipeline, responsible for serializing internal asset graphs into readable, editable files on disk. It orchestrates project structure generation, manages metadata and `.meta` files via YAML formatting, and supports both complete Unity project generation and raw primary content extraction.

## Purpose and Scope

The Export System handles the transition from internal memory representations (`GameBundle`, `GameData`, `IUnityObjectBase`) to serialized disk outputs. Its scope encompasses:
*   Orchestrating export jobs through `ExportHandler` and `ProjectExporter` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:75-103]().
*   Managing the dual export modes: Unity Project mode and Primary Content mode [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](), [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:126-143]().
*   Grouping related assets into structured collection hierarchies via `ExportCollection` implementations [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:31-135]().
*   Walking asset trees to emit YAML documents or JSON structures using walkers like `DefaultJsonWalker` [Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs:11-264]().
*   Executing post-export tasks via `IPostExporter` implementations (such as project version files, package manifests, and path ID maps) [Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs:9-28]().

Sources: [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:75-103](), [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:31-135](), [Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs:11-264](), [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:126-143](), [Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs:9-28]()

## Overview of Export Modes

AssetRipper provides two primary export pipelines depending on target requirements:
1.  **Unity Project Export Mode**: Generates a valid Unity Editor project directory layout, including an `Assets/` folder, a `ProjectSettings/` folder, and `.meta` files for every asset. This is managed by `ExportHandler.Export` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126]() and executed by `ProjectExporter` [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:75-103]().
2.  **Primary Content Export Mode**: Extracts raw asset files (textures, audio clips, GLB models, scripts) without Unity editor metadata or project files, handled by `PrimaryContentExporter.Export` [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:126-143]().

Sources: [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](), [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:126-143](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:75-103]()

## Export Orchestration

The orchestration layer coordinates between loaded game data, registered asset exporters, and the target file system.

### ExportHandler, ProjectExporter, and PrimaryContentExporter Workflow
`ExportHandler.Export` initializes configuration properties, determines project versions, invokes `ProjectExporter.Export`, and then triggers post-export handlers [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](). 

`PrimaryContentExporter` organizes asset extraction through `CreateCollections` and iterates over each collection to export content [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:126-143](), [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:145-173]().

```mermaid
graph TD
    EH["ExportHandler.Export"] --> PE["ProjectExporter.Export"]
    PE --> CC["ProjectExporter.CreateCollections"]
    CC --> GS["ObjectHandlerStack<IAssetExporter> assetExporterStack"]
    GS --> TC["IAssetExporter.TryCreateCollection"]
    TC --> PAC["ProjectAssetContainer"]
    PAC --> Loop["For Each IExportCollection"]
    Loop --> CE["IExportCollection.Export"]
    
    PCE["PrimaryContentExporter.Export"] --> PCC["PrimaryContentExporter.CreateCollections"]
    PCC --> PLoop["For Each ExportCollectionBase"]
    PLoop --> PColl["ExportCollectionBase.Export"]
```
Title: Export Orchestration Architecture

Sources: [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:17-124](), [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs:126-173]()

## Export Collections Hierarchy

Assets are grouped into logical units of export via classes implementing `IExportCollection` or inheriting from `ExportCollection` [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:31-135]().

### Key Collection Types
| Class Name | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `ExportCollection` | Abstract base providing common meta export logic. | [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:31-135]() |
| `AssetExportCollection<T>` | Base for collections centered around a single primary asset. | [Source/AssetRipper.Export.UnityProjects/AssetExportCollection.cs:7-12]() |
| `AssetsExportCollection<T>` | Groups a primary asset with dependent sub-assets (e.g., Prefabs). | [Source/AssetRipper.Export.UnityProjects/Project/AssetsExportCollection.cs:10-15]() |
| `SceneExportCollection` | Generates `.unity` scene files from scene hierarchies. | [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs:11-34]() |
| `PrefabExportCollection` | Manages `.prefab` file generation and prefab importers. | [Source/AssetRipper.Export.UnityProjects/Project/PrefabExportCollection.cs:12-22]() |
| `ManagerExportCollection` | Handles global project settings and singleton managers. | [Source/AssetRipper.Export.UnityProjects/Project/ManagerExportCollection.cs:9-15]() |
| `EmptyExportCollection` | Represents assets that are referenced but omitted from disk output. | [Source/AssetRipper.Export.UnityProjects/EmptyExportCollection.cs:6-10]() |

Furthermore, file extension mapping is handled dynamically based on asset types within `ExportCollection.GetExportExtension` [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:94-123]().

Sources: [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:31-135](), [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs:11-34](), [Source/AssetRipper.Export.UnityProjects/Project/PrefabExportCollection.cs:12-22](), [Source/AssetRipper.Export.UnityProjects/Project/AssetsExportCollection.cs:10-15]()

## YAML and JSON Walker Pipelines

Depending on the export mode, assets are traversed and serialized into either YAML (for Unity project assets) or JSON (for primary content inspection).

### YamlWalker and YAML Generation
For Unity project exports, assets are serialized into YAML documents. `ExportCollection.ExportMeta` constructs a `Meta` instance, exports it to a `YamlDocument`, and writes it out using `YamlWriter` [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:35-48](). Walkers such as `YamlWalker` process asset structures recursively [Source/AssetRipper.Tests/Traversal/YamlWalkerTests.cs:12-16]().

### DefaultJsonWalker Pipeline
In Primary Content mode, `DefaultJsonWalker` inherits from `AssetWalker` to traverse asset graphs and output JSON strings via an `IndentedTextWriter` [Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs:11-18](). It handles primitive values, base64-encodes byte arrays, and serializes PPtr references as objects containing `m_FileID` and `m_PathID` [Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs:175-260](). `JsonContentExtractor` utilizes this walker for content extraction [Source/AssetRipper.Export.PrimaryContent/JsonContentExtractor.cs:8-55]().

```mermaid
graph LR
    subgraph "AssetWalker Implementations"
        AB["IUnityAssetBase"] --> YW["YamlWalker"]
        AB --> JW["DefaultJsonWalker"]
        JW --> JCE["JsonContentExtractor"]
    end
    subgraph "Serialized Outputs"
        YW --> YDoc["YamlDocument / .meta / .asset"]
        JCE --> JStream["IndentedTextWriter (JSON)"]
    end
```
Title: Walker and Serialization Pipeline

Sources: [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:35-48](), [Source/AssetRipper.Export.PrimaryContent/DefaultJsonWalker.cs:11-260](), [Source/AssetRipper.Tests/Traversal/YamlWalkerTests.cs:12-16](), [Source/AssetRipper.Export.PrimaryContent/JsonContentExtractor.cs:8-55]()

## Post-Export Pipeline

Once the main asset collection has been written to disk, export handlers iterate through registered post-exporters (`IPostExporter`) to finalize the environment [Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs:9-28]().

Key post-exporters include:
*   `DllPostExporter`: Saves reconstructed managed game assemblies (`.dll` files) to the auxiliary files path using `IAssemblyManager` [Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs:9-28]().
*   Other auxiliary project file generators covering versions, package manifests, and path ID mappings.

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/DllPostExporter.cs:9-28]()

## Metadata and ID Mapping

Every exported asset in Unity project mode requires an associated `.meta` file containing a unique `UnityGuid` [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:35-48](). 

### Export ID Generation
Assets within collections are assigned stable `ExportID`s. For instance, `SceneExportCollection` assigns deterministic or pseudo-random export IDs based on asset collection types and Unity versions to ensure proper referencing inside `.unity` files [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs:11-34](). Similarly, `AssetsExportCollection<T>` computes export IDs using designated handlers [Source/AssetRipper.Export.UnityProjects/Project/AssetsExportCollection.cs:10-15]().

Sources: [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:35-48](), [Source/AssetRipper.Export.UnityProjects/Project/SceneExportCollection.cs:11-34](), [Source/AssetRipper.Export.UnityProjects/Project/AssetsExportCollection.cs:10-15]()

---

# Page: Assembly Management

# Assembly Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper/AST/DictionaryNode.cs](Source/AssetRipper.AssemblyDumper/AST/DictionaryNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/FieldNode.cs](Source/AssetRipper.AssemblyDumper/AST/FieldNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/KeyNode.cs](Source/AssetRipper.AssemblyDumper/AST/KeyNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/ListNode.cs](Source/AssetRipper.AssemblyDumper/AST/ListNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/Node.cs](Source/AssetRipper.AssemblyDumper/AST/Node.cs)
- [Source/AssetRipper.AssemblyDumper/AST/PairNode.cs](Source/AssetRipper.AssemblyDumper/AST/PairNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/PrimitiveNode.cs](Source/AssetRipper.AssemblyDumper/AST/PrimitiveNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/TypeNode.cs](Source/AssetRipper.AssemblyDumper/AST/TypeNode.cs)
- [Source/AssetRipper.AssemblyDumper/AST/ValueNode.cs](Source/AssetRipper.AssemblyDumper/AST/ValueNode.cs)
- [Source/AssetRipper.AssemblyDumper/InjectedTypes/CopyValuesHelper.cs](Source/AssetRipper.AssemblyDumper/InjectedTypes/CopyValuesHelper.cs)
- [Source/AssetRipper.AssemblyDumper/InjectedTypes/EqualityComparisonHelper.cs](Source/AssetRipper.AssemblyDumper/InjectedTypes/EqualityComparisonHelper.cs)
- [Source/AssetRipper.AssemblyDumper/Methods/EqualityMethods.cs](Source/AssetRipper.AssemblyDumper/Methods/EqualityMethods.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass000_ProcessTpk.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass000_ProcessTpk.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass002_RenameSubnodes.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass002_RenameSubnodes.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass080_PPtrConversions.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass080_PPtrConversions.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass100_FillReadMethods.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass100_FillReadMethods.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass101_FillWriteMethods.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass101_FillWriteMethods.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass104_ResetMethods.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass104_ResetMethods.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass105_CopyValuesMethods.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass105_CopyValuesMethods.cs)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass400_EqualityComparison.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass400_EqualityComparison.cs)
- [Source/AssetRipper.AssemblyDumper/Program.cs](Source/AssetRipper.AssemblyDumper/Program.cs)
- [Source/AssetRipper.AssemblyDumper/SharedState.cs](Source/AssetRipper.AssemblyDumper/SharedState.cs)
- [Source/AssetRipper.AssemblyDumper/UniversalNode.cs](Source/AssetRipper.AssemblyDumper/UniversalNode.cs)
- [Source/AssetRipper.AssemblyDumper/UniversalNodeComparer.cs](Source/AssetRipper.AssemblyDumper/UniversalNodeComparer.cs)
- [Source/AssetRipper.Assets/Cloning/SingleReplacementAssetResolver.cs](Source/AssetRipper.Assets/Cloning/SingleReplacementAssetResolver.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDefinitions/AssemblyDefinitionDetails.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDefinitions/AssemblyDefinitionDetails.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDefinitions/AssemblyDefinitionExporter.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDefinitions/AssemblyDefinitionExporter.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/CommonString.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/CommonString.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/MethodOverrideNameFixer.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/MethodOverrideNameFixer.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/ModuleExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/ModuleExtensions.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs)
- [Source/AssetRipper.Processing/Assemblies/AssemblyManagerExtensions.cs](Source/AssetRipper.Processing/Assemblies/AssemblyManagerExtensions.cs)
- [Source/AssetRipper.Processing/Assemblies/CustomAttributeExtensions.cs](Source/AssetRipper.Processing/Assemblies/CustomAttributeExtensions.cs)
- [Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs](Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs)
- [Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs](Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs)
- [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs](Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs)
- [Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs](Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs)
- [Source/AssetRipper.SerializationLogic.Tests/ReferenceAssembliesTests.cs](Source/AssetRipper.SerializationLogic.Tests/ReferenceAssembliesTests.cs)
- [Source/AssetRipper.SerializationLogic/AsmUtils.cs](Source/AssetRipper.SerializationLogic/AsmUtils.cs)
- [Source/AssetRipper.SerializationLogic/EngineTypePredicates.cs](Source/AssetRipper.SerializationLogic/EngineTypePredicates.cs)
- [Source/AssetRipper.SerializationLogic/Extensions/MethodDefinitionExtensions.cs](Source/AssetRipper.SerializationLogic/Extensions/MethodDefinitionExtensions.cs)
- [Source/AssetRipper.SerializationLogic/Extensions/ResolutionExtensions.cs](Source/AssetRipper.SerializationLogic/Extensions/ResolutionExtensions.cs)
- [Source/AssetRipper.SerializationLogic/Extensions/TypeDefinitionExtensions.cs](Source/AssetRipper.SerializationLogic/Extensions/TypeDefinitionExtensions.cs)
- [Source/AssetRipper.SerializationLogic/Extensions/TypeDescriptorExtensions.cs](Source/AssetRipper.SerializationLogic/Extensions/TypeDescriptorExtensions.cs)
- [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs](Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs)
- [Source/AssetRipper.SerializationLogic/FieldSerializer.cs](Source/AssetRipper.SerializationLogic/FieldSerializer.cs)
- [Source/AssetRipper.SerializationLogic/MonoUtils.cs](Source/AssetRipper.SerializationLogic/MonoUtils.cs)

</details>



## Purpose and Scope

Assembly Management is the subsystem responsible for loading, resolving, and analyzing .NET assemblies from Unity games. It provides a unified interface for working with both **Mono** (standard .NET assemblies) and **IL2Cpp** (transpiled C++ with reconstructed metadata) scripting backends. The system creates serializable type representations that respect Unity's version-specific serialization rules, enabling `MonoBehaviour` deserialization, script export, and assembly repair.

The core of this system is the `IAssemblyManager` interface, which abstracts the differences between scripting backends and provides a consistent API for the rest of the AssetRipper pipeline.

Sources: `[Source/AssetRipper.Import/Structure/Assembly/Managers/IAssemblyManager.cs:8-31]()`, `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:11-14]()`

## Architecture Overview

The architecture follows a provider pattern where `BaseManager` implements common logic, and specialized managers handle backend-specific assembly loading.

### Assembly Management Component Diagram

```mermaid
graph TB
    subgraph "AssemblyManagerLayer[Source/AssetRipper.Import/Structure/Assembly/Managers]"
        IAssemblyManager["IAssemblyManager"]
        BaseManager["BaseManager"]
        IL2CppManager["IL2CppManager"]
    end
    
    subgraph "TypeResolution[Source/AssetRipper.SerializationLogic]"
        FieldSerializer["FieldSerializer"]
        AsmUtils["AsmUtils"]
        EngineTypePredicates["EngineTypePredicates"]
    end
    
    subgraph "ScriptExport[Source/AssetRipper.Export.UnityProjects/Scripts]"
        ScriptExportCollection["ScriptExportCollection"]
        AssemblyDefinitionExporter["AssemblyDefinitionExporter"]
    end
    
    BaseManager -.-> IAssemblyManager
    IL2CppManager --"Extends"--> BaseManager
    
    BaseManager --> FieldSerializer
    FieldSerializer --> AsmUtils
    FieldSerializer --> EngineTypePredicates
    
    ScriptExportCollection --> IAssemblyManager
    ScriptExportCollection --> AssemblyDefinitionExporter
```

Sources: `[Source/AssetRipper.Import/Structure/Assembly/Managers/IAssemblyManager.cs:8-31]()`, `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:11-11]()`, `[Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs:14-14]()`, `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-7]()`, `[Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs:14-14]()`

## IAssemblyManager and Backend Handling

The `IAssemblyManager` interface defines the contract for all assembly operations. It tracks the `ScriptingBackend` (Mono or IL2Cpp) and provides methods to retrieve `AssemblyDefinition` objects and `SerializableType` schemas.

### Mono vs IL2Cpp Backend Handling

| Feature | Mono Backend (`BaseManager` / Generic) | IL2Cpp Backend (`IL2CppManager`) |
|---------|-----------------------------|----------------------------------|
| **Source Files** | `.dll` files in `Managed` folder | `GameAssembly.dll` + `global-metadata.dat` |
| **Tooling** | `AsmResolver.DotNet` | `Cpp2IL.Core` |
| **Process** | Direct loading of CIL bytecode | Metadata parsing and dummy DLL generation |
| **Output** | Original assemblies | Reconstructed "Dummy" assemblies |

**IL2Cpp Initialization Flow:**
The `IL2CppManager` uses `Cpp2IlApi` to initialize the library and metadata `[Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs:94-94]()`. It runs a series of `Cpp2IlProcessingLayer` passes, such as `AttributeAnalysisProcessingLayer` and `MethodOverrideNameFixer`, to clean up the reconstructed metadata `[Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs:35-39]()`. Finally, it builds `AssemblyDefinition` objects using `AsmResolverDllOutputFormat` and adds them to the manager's collection `[Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs:116-122]()`.

Sources: `[Source/AssetRipper.Import/Structure/Assembly/Managers/IL2CppManager.cs:14-128]()`, `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:11-14]()`

## Script Type Resolution via SerializationLogic

The `SerializationLogic` project contains the core engine for determining if a field or type is serializable by Unity. This is primarily handled by the `FieldSerializer` struct (`[Source/AssetRipper.SerializationLogic/FieldSerializer.cs:7-7]()` and `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-7]()`).

### FieldSerializer Logic Flow

```mermaid
flowchart TD
    Start["FieldSerializer.WillUnitySerialize(FieldDefinition, TypeSignature)"] --> Visibility{"Public or [SerializeField]?"}
    Visibility -- No --> NotSerialized["Return False"]
    Visibility -- Yes --> Static{"Is Static/Const/InitOnly?"}
    Static -- Yes --> NotSerialized
    Static -- No --> TypeCheck{"Is Type Serializable?"}
    
    TypeCheck --> Primitive{"Is Primitive?"}
    Primitive -- Yes --> VersionCheck{"Check Unity Version<br/>(e.g. Int64 >= 2017)"}
    VersionCheck -- Supported --> Serialized["Return True"]
    VersionCheck -- Unsupported --> NotSerialized
    
    TypeCheck --> Complex{"Is Struct/Class?"}
    Complex -- Yes --> UnityObject{"Is UnityEngine.Object?"}
    UnityObject -- Yes --> Serialized
    UnityObject -- No --> IDese["ShouldImplementIDeserializable?"]
    IDese -- Yes --> Serialized
    IDese -- No --> NotSerialized
```

**Key Version Boundaries:**
- **Structs**: Generally serializable in Unity 4.5.0 and greater `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:12-12]()`.
- **Int16/UInt32**: Added around Unity 5.0.0 `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:20-21]()`.
- **Int64/Char**: Supported in Unity 2017.1 and later `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:29-29]()`.
- **Generic Instances**: Full support for generic types started in Unity 2020.1 `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:33-33]()`.

Sources: `[Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-108]`, `[Source/AssetRipper.SerializationLogic/FieldSerializer.cs:7-25]`, `[Source/AssetRipper.SerializationLogic/EngineTypePredicates.cs:1-10]()`

## Assembly Repair Processors

AssetRipper includes specialized processors to repair and improve assembly structures post-import, specifically targeting decompilation anomalies and explicit interface implementations.

- **`ObfuscationRepairProcessor`**: Improves decompilation of obfuscated assemblies by removing compiler-generated attributes from speakable types, renaming members, and cleaning up backing fields `[Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:16-28]()`.
- **`MonoExplicitPropertyRepairProcessor`**: Fixes explicit property implementations in Mono assemblies where Mono may omit explicit property definitions (`[Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs:8-14]()`). It explicitly checks `MethodImplementations` and constructs missing `PropertyDefinition` items (`[Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs:32-97]()`).

Sources: `[Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:16-48]`, `[Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs:15-104]()`

## AssemblyDumper Subsystem

The `AssetRipper.AssemblyDumper` is a specialized subsystem used to generate "Dummy" assemblies or provide structural information about Unity's internal classes. It uses a system of **Passes** to transform metadata.

### Transformation Passes

| Pass | Description |
|------|-------------|
| `Pass002_RenameSubnodes` | Corrects type names (e.g., `AvatarBodyMask` to `AvatarMask`) and applies regex-based renaming for valid C# identifiers `[Source/AssetRipper.AssemblyDumper/Passes/Pass002_RenameSubnodes.cs:27-36]()`. |
| `Pass100_FillReadMethods` | Populates method bodies with code to read values from Unity's serialization streams `[Source/AssetRipper.AssemblyDumper/Passes/Pass100_FillReadMethods.cs:1-5]()`. |
| `Pass400_EqualityComparison` | Generates equality comparison methods (`IEquatable<T>`, `Equals`, `GetHashCode`, and operators) for generated asset classes `[Source/AssetRipper.AssemblyDumper/Passes/Pass400_EqualityComparison.cs:11-68]()`. |
| `Pass998_SaveAssembly` | Finalizes the transformed assemblies and writes them to the output directory. |

Sources: `[Source/AssetRipper.AssemblyDumper/Passes/Pass002_RenameSubnodes.cs:6-83]`, `[Source/AssetRipper.AssemblyDumper/Passes/Pass400_EqualityComparison.cs:11-136]()`

## CSharp Decompilation Layer

AssetRipper uses `AsmResolver` as the underlying library for assembly manipulation and integrates with decompiler layers to convert .NET assemblies back into C# source code.

### Script Export Orchestration

The `ScriptExportCollection` class manages the export of scripts and assemblies. It decides whether to decompile an assembly or save it as a DLL based on `AssemblyExportType` `[Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs:66-85]()`.

- **Decompile Mode**: Uses the decompiler to generate `.cs` files in the project's script folder `[Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs:73-73]()`.
- **Save Mode**: Saves the assembly directly to the `Plugins` folder as a `.dll` `[Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs:82-82]()`.
- **Assembly Definitions**: For Unity 2017.3+, it generates `.asmdef` files using `AssemblyDefinitionExporter` `[Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs:118-129]()`.

Sources: `[Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollection.cs:14-157]()`

## Assembly Caching

To ensure performance during the processing and export phases, AssetRipper maintains several caches:

1. **Stream Cache**: `BaseManager` maintains a cache of assembly streams `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:17-17]()`. This can be cleared via `ClearStreamCache()` `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:94-97]()`.
2. **Type Cache**: `BaseManager` caches `SerializableType` instances to avoid re-running `FieldSerializer` logic for every `MonoBehaviour` instance `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:22-22]()`.
3. **Mono Type Cache**: A nested dictionary maps `FieldSerializer` and `ITypeDefOrRef` to `SerializableType` `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:19-19]()`.

Sources: `[Source/AssetRipper.Import/Structure/Assembly/Managers/BaseManager.cs:16-22]`, `[Source/AssetRipper.Import/Structure/Assembly/Managers/IAssemblyManager.cs:25-27]()`

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.GUI.Free/Program.cs](Source/AssetRipper.GUI.Free/Program.cs)
- [Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs](Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs)
- [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj](Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj)
- [Source/AssetRipper.GUI.Web/Dialogs.cs](Source/AssetRipper.GUI.Web/Dialogs.cs)
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs](Source/AssetRipper.GUI.Web/Pages/Commands.cs)
- [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs](Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs)
- [Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js](Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js)
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs](Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs)
- [Source/AssetRipper.GUI.Web/WelcomeMessage.cs](Source/AssetRipper.GUI.Web/WelcomeMessage.cs)

</details>





AssetRipper offers multiple user interface options for interacting with the application, allowing users to extract and process Unity game assets across different platforms and workflows.

## Interface Types

AssetRipper provides three primary ways to interact with its core systems:

1.  **Web Interface** - A browser-based UI running on a local ASP.NET Core web server [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj:17](). It serves as the primary engine for visual interaction and asset browsing.
2.  **Desktop GUI** - A native application window (`AssetRipper.GUI.Free`) that hosts the web interface [Source/AssetRipper.GUI.Free/Program.cs:1-3]().
3.  **Command Line Tools** - Specialized console applications and development utilities for testing, automation, and specific extraction tasks.

### Interaction Architecture

The following diagram illustrates how different interface entry points interact with the `WebApplicationLauncher` and the core `GameFileLoader`.

```mermaid
flowchart TD
    User(["User"])
    User -->|"Interacts with"| GUI["Desktop GUI Window"]
    User -->|"Interacts with"| WebBrowser["Web Browser"]
    User -->|"Interacts with"| CLI["Command Line Tools"]
    
    WebBrowser -->|"Connects to"| WebServer["WebApplicationLauncher (AssetRipper.GUI.Web)"]
    GUI -->|"Wraps"| WebServer
    
    WebServer -->|"Invokes"| GFL["GameFileLoader (Core)"]
    CLI -->|"Directly uses"| Core["AssetRipper Core Components"]
    
    subgraph "Core Components"
        GFL
        Core
    end
```

Sources:
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-69]()
- [Source/AssetRipper.GUI.Free/Program.cs:1-3]()

## Architecture Overview

The user interfaces follow a layered architecture where the `AssetRipper.GUI.Web` project provides the backend logic, routing, and HTML generation for both standalone browser usage and the desktop application.

### Code Entity Mapping

This diagram maps specific code entities within the GUI projects to their functional roles in the UI lifecycle.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        Desktop["AssetRipper.GUI.Free.Program"]
        Web["Direct Browser Access"]
    end
    
    subgraph "Web Server Layer (AssetRipper.GUI.Web)"
        Launcher["WebApplicationLauncher"]
        API["AssetAPI"]
        BasePage["DefaultPage"]
        Cmds["Commands (ICommand)"]
    end
    
    subgraph "Core Processing Layer"
        GFL["GameFileLoader"]
        Exp["ProjectExporter"]
    end
    
    Desktop -->|"Calls Launch()"| Launcher
    Web -->|"HTTP Requests"| Launcher
    
    Launcher -->|"Maps Routes to"| API
    Launcher -->|"Renders"| BasePage
    Launcher -->|"Maps POST to"| Cmds
    
    Cmds -->|"Calls LoadAndProcess()"| GFL
    Cmds -->|"Calls ExportUnityProject()"| GFL
    
    GFL -->|"Orchestrates"| Exp
```

Sources:
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:71-122]()
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-161]()

## Web Interface

The web interface is built on ASP.NET Core and uses a custom page rendering system. It provides a standard layout through backend page classes [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-167](), which include menus for file operations, viewing assets, export settings, and localization.

Key features include:
*   **Asset API**: Endpoints for retrieving images, audio, models, and font data directly from the loaded game files [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:187-194]().
*   **Vue.js Integration**: Used in `VuePage` and `CommandsPage` for dynamic UI elements like path validation and directory checks [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:5-6](), [Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js:1-109]().
*   **Configuration Management**: The `ConfigurationFilesPage` allows users to manage configurations via POST requests [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:168-177]().

For details, see [Web Interface](#3.1).

## Desktop GUI

The desktop GUI (`AssetRipper.GUI.Free`) bridges the local web server with the host operating system, particularly for native file dialogs. When `NativeDialog.Supported` is true, the application can invoke system-native "Open File" or "Select Folder" windows [Source/AssetRipper.GUI.Web/Dialogs.cs:7-16]().

Sources:
- [Source/AssetRipper.GUI.Free/Program.cs:1-3]()
- [Source/AssetRipper.GUI.Web/Dialogs.cs:9-11]()

For details, see [Desktop GUI](#3.2).

## Command System

User actions in the web-based UIs are encapsulated in the `ICommand` interface within `Commands.cs` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-161](). These commands handle the transition from HTTP requests to core library calls.

| Command | Role | Core Interaction |
| :--- | :--- | :--- |
| `LoadFolder` | Loads a directory of Unity files | `GameFileLoader.LoadAndProcess` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:84]() |
| `ExportUnityProject` | Generates a reconstructed project | `GameFileLoader.ExportUnityProject` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:110]() |
| `ExportPrimaryContent` | Exports assets without project metadata | `GameFileLoader.ExportPrimaryContent` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:136]() |
| `Reset` | Clears all loaded data | `GameFileLoader.Reset` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:158]() |

Sources:
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs:62-161]()

## Command Line Tools

In addition to the primary GUI, the codebase includes several command-line utility tools designed for development, testing, and specific extraction tasks. 

For details, see [Command Line Tools](#3.3).

## Localization

The user interface supports multiple languages. The `Localization` class loads the selected language code [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:89](), and pages render localized strings dynamically.

Sources:
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:89]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper/Passes/Pass081_CreatePPtrProperties.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass081_CreatePPtrProperties.cs)
- [Source/AssetRipper.DocExtraction/DataStructures/EnumHistory.cs](Source/AssetRipper.DocExtraction/DataStructures/EnumHistory.cs)
- [Source/AssetRipper.Export.Modules.Audio/AudioConverter.cs](Source/AssetRipper.Export.Modules.Audio/AudioConverter.cs)
- [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs](Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs)
- [Source/AssetRipper.GUI.Web.Tests/BundlePathTests.cs](Source/AssetRipper.GUI.Web.Tests/BundlePathTests.cs)
- [Source/AssetRipper.GUI.Web/DefaultPage.cs](Source/AssetRipper.GUI.Web/DefaultPage.cs)
- [Source/AssetRipper.GUI.Web/HttpClientBuilder.cs](Source/AssetRipper.GUI.Web/HttpClientBuilder.cs)
- [Source/AssetRipper.GUI.Web/OnlineDependencies.cs](Source/AssetRipper.GUI.Web/OnlineDependencies.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs](Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/AudioTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/AudioTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/DependenciesTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/DependenciesTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/DevelopmentTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/DevelopmentTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/FontTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/FontTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/HexTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/HexTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/ImageTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/ImageTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/JsonTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/JsonTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/TextTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/TextTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/ViewPage.cs](Source/AssetRipper.GUI.Web/Pages/Assets/ViewPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/YamlTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/YamlTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/Bundles/BundleAPI.cs](Source/AssetRipper.GUI.Web/Pages/Bundles/BundleAPI.cs)
- [Source/AssetRipper.GUI.Web/Pages/Bundles/ViewPage.cs](Source/AssetRipper.GUI.Web/Pages/Bundles/ViewPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Collections/CollectionAPI.cs](Source/AssetRipper.GUI.Web/Pages/Collections/CollectionAPI.cs)
- [Source/AssetRipper.GUI.Web/Pages/Collections/ViewPage.cs](Source/AssetRipper.GUI.Web/Pages/Collections/ViewPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/FailedFiles/FailedFileAPI.cs](Source/AssetRipper.GUI.Web/Pages/FailedFiles/FailedFileAPI.cs)
- [Source/AssetRipper.GUI.Web/Pages/FailedFiles/ViewPage.cs](Source/AssetRipper.GUI.Web/Pages/FailedFiles/ViewPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/HtmlTab.cs](Source/AssetRipper.GUI.Web/Pages/HtmlTab.cs)
- [Source/AssetRipper.GUI.Web/Pages/LicensesPage.cs](Source/AssetRipper.GUI.Web/Pages/LicensesPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/PremiumFeaturesPage.cs](Source/AssetRipper.GUI.Web/Pages/PremiumFeaturesPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/PrivacyPage.cs](Source/AssetRipper.GUI.Web/Pages/PrivacyPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Resources/ResourceAPI.cs](Source/AssetRipper.GUI.Web/Pages/Resources/ResourceAPI.cs)
- [Source/AssetRipper.GUI.Web/Pages/Resources/ViewPage.cs](Source/AssetRipper.GUI.Web/Pages/Resources/ViewPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Search/SearchAPI.cs](Source/AssetRipper.GUI.Web/Pages/Search/SearchAPI.cs)
- [Source/AssetRipper.GUI.Web/Pages/Search/ViewPage.cs](Source/AssetRipper.GUI.Web/Pages/Search/ViewPage.cs)
- [Source/AssetRipper.GUI.Web/Paths/BundlePath.cs](Source/AssetRipper.GUI.Web/Paths/BundlePath.cs)
- [Source/AssetRipper.GUI.Web/Paths/FailedFilePath.cs](Source/AssetRipper.GUI.Web/Paths/FailedFilePath.cs)
- [Source/AssetRipper.GUI.Web/Paths/PathExtensions.cs](Source/AssetRipper.GUI.Web/Paths/PathExtensions.cs)
- [Source/AssetRipper.GUI.Web/Paths/PathLinking.cs](Source/AssetRipper.GUI.Web/Paths/PathLinking.cs)
- [Source/AssetRipper.GUI.Web/Paths/PathSerializerContext.cs](Source/AssetRipper.GUI.Web/Paths/PathSerializerContext.cs)
- [Source/AssetRipper.GUI.Web/RoutingExtensions.cs](Source/AssetRipper.GUI.Web/RoutingExtensions.cs)
- [Source/AssetRipper.GUI.Web/StaticContentLoader.cs](Source/AssetRipper.GUI.Web/StaticContentLoader.cs)
- [Source/AssetRipper.GUI.Web/VuePage.cs](Source/AssetRipper.GUI.Web/VuePage.cs)
- [Source/AssetRipper.IO.Files/BuildTarget.cs](Source/AssetRipper.IO.Files/BuildTarget.cs)
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/StorageBlock.cs](Source/AssetRipper.IO.Files/BundleFiles/FileStream/StorageBlock.cs)
- [Source/AssetRipper.IO.Files/BundleFiles/FileStream/StorageBlockFlags.cs](Source/AssetRipper.IO.Files/BundleFiles/FileStream/StorageBlockFlags.cs)
- [Source/AssetRipper.IO.Files/Streams/RandomAccessStream.cs](Source/AssetRipper.IO.Files/Streams/RandomAccessStream.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/Shader/GPUPlatform.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/Shader/GPUPlatform.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/Shader/GpuProgramType/ShaderGpuProgramType.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/Shader/GpuProgramType/ShaderGpuProgramType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/QualitySettingExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/QualitySettingExtensions.cs)

</details>



The Web Interface is AssetRipper's cross-platform browser-based user interface built on ASP.NET Core. It uses Minimal APIs for routing, a template method pattern for server-side HTML page rendering, and Vue.js alongside custom vanilla scripts for interactive client-side functionality.

## Purpose and Scope

This page documents the internal architecture of the ASP.NET Core web UI subsystem (`AssetRipper.GUI.Web`), detailing application startup (`WebApplicationLauncher`), page rendering via `DefaultPage`, the type-safe command execution pattern, the path identification system for asset browsing, and asset streaming/viewing APIs.

Sources: [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj:1-39](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-403]()

## Architecture

The Web Interface follows a layered server-side architecture. ASP.NET Core handles incoming HTTP requests through Minimal API route mappings, delegating rendering to subclasses of `DefaultPage` and command execution to handlers implementing `ICommand`.

### ASP.NET Core Application Structure

Title: "Web UI Architecture"
```mermaid
flowchart TB
    subgraph "Entry Point"
        Program["Program.cs\nWebApplicationLauncher.Launch"]
    end
    
    subgraph "Web Server Layer"
        WebApp["WebApplication\n(ASP.NET Core)"]
        MinimalAPIs["Minimal APIs\nMapGet/MapPost"]
        Middleware["ErrorHandlingMiddleware"]
    end
    
    subgraph "Page Rendering"
        DefaultPage["DefaultPage\n(Template Method)"]
        CommandsPage["CommandsPage"]
        SettingsPage["SettingsPage"]
        IndexPage["IndexPage"]
        VuePage["VuePage\n(Vue.js base)"]
        ConfigPage["ConfigurationFilesPage"]
    end
    
    subgraph "Command System"
        ICommand["ICommand interface"]
        Commands["Commands class\n(command handler)"]
        LoadFile["LoadFile struct"]
        ExportUnityProject["ExportUnityProject struct"]
    end
    
    subgraph "Static Facades"
        GameFileLoader["GameFileLoader\n(static state)"]
        Localization["Localization\n(static i18n)"]
    end
    
    subgraph "Core Systems"
        ExportHandler["ExportHandler"]
        GameData["GameData"]
    end
    
    Program --> WebApp
    WebApp --> MinimalAPIs
    WebApp --> Middleware
    MinimalAPIs --> DefaultPage
    MinimalAPIs --> Commands
    MinimalAPIs --> GameFileLoader
    
    DefaultPage --> IndexPage
    DefaultPage --> CommandsPage
    DefaultPage --> SettingsPage
    DefaultPage --> VuePage
    DefaultPage --> ConfigPage
    VuePage --> CommandsPage
    
    Commands --> ICommand
    ICommand --> LoadFile
    ICommand --> ExportUnityProject
    
    Commands --> GameFileLoader
    GameFileLoader --> ExportHandler
    
    DefaultPage --> Localization
```
Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-194](), [Source/AssetRipper.GUI.Web/DefaultPage.cs:8-214](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:8-168]()

### Request Processing Flow

Incoming browser requests hit Minimal API endpoints defined in `WebApplicationLauncher`. Depending on the route, they either return rendered HTML pages via `DefaultPage`, execute command structures, or stream asset data via `AssetAPI`.

Title: "Web Command Execution Flow"
```mermaid
sequenceDiagram
    participant Browser
    participant MinimalAPI as "Minimal API Route"
    participant Page as "DefaultPage subclass"
    participant Facade as "GameFileLoader"
    participant Core as "ExportHandler"
    
    Browser->>MinimalAPI: GET /Commands
    MinimalAPI->>Page: CommandsPage.Instance.ToResult()
    Page->>Page: WriteInnerContent()
    Page->>Localization: Get localized strings
    Page-->>Browser: HTML Response
    
    Browser->>MinimalAPI: POST /LoadFolder
    MinimalAPI->>Commands: HandleCommand<LoadFolder>()
    Commands->>LoadFolder: Execute(request)
    LoadFolder->>Facade: GameFileLoader.LoadAndProcess()
    LoadFolder-->>Commands: redirectionTarget
    Commands-->>Browser: Redirect to /
```
Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-184](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:163-168](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:62-88]()

## Application Startup

### Command-Line Arguments

The `WebApplicationLauncher` class initializes logging, parses configuration arguments via `Arguments.Parse(args)`, and handles local web resource overrides [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:40-69]().

| Option | Description | Default |
|--------|-------------|---------|
| `--port` | Port for web server (`0` selects a random available port) | `0` (`Defaults.Port`) [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:34]() |
| `--headless` | Disables automatic operating system browser launch | `false` (`Defaults.Headless`) [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:37]() |
| `--log` | Enables writing application output to a log file | `true` (`Defaults.Log`) [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:35]() |
| `--logPath` | Custom file system path for log output | `null` (`Defaults.LogPath`) [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:36]() |
| `--local-web-file` | Overrides embedded static assets with local files | `[]` [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:49]() |

Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:32-69]()

### Startup Sequence

Title: "WebApplicationLauncher Startup Sequence"
```mermaid
sequenceDiagram
    participant Main as "Program.Main"
    participant Launcher as "WebApplicationLauncher"
    participant Builder as "WebApplicationBuilder"
    participant App as "WebApplication"
    participant Browser
    
    Main->>Launcher: Launch(args)
    Launcher->>Launcher: Setup FileLogger/ConsoleLogger
    Launcher->>Launcher: Localization.LoadLanguage()
    
    Launcher->>Builder: CreateSlimBuilder()
    Launcher->>Builder: ConfigureHttpJsonOptions()
    Note over Builder: AppJsonSerializerContext & PathSerializerContext
    Launcher->>Builder: AddOpenApi()
    
    Launcher->>App: builder.Build()
    Launcher->>App: MapGet/MapPost routes
    Launcher->>App: MapStaticFile() for site.css, site.js, etc.
    
    alt headless == false
        Launcher->>App: Register ApplicationStarted callback
        App-->>Launcher: Started event
        Launcher->>Browser: OpenUrl(serverAddress)
    end
    Launcher->>App: Run()
```
Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:71-145]()

## Page Rendering System

### Template Method Pattern

The web interface utilizes the **template method pattern** implemented in `DefaultPage` [Source/AssetRipper.GUI.Web/DefaultPage.cs:8-40](). `DefaultPage` establishes the standard HTML skeleton (including `<head>`, navigation header dropdowns, main container, footer, and script references), while concrete subclasses override `GetTitle()` and `WriteInnerContent(TextWriter writer)` to render specific views [Source/AssetRipper.GUI.Web/DefaultPage.cs:42-44]().

Title: "Web UI Page Hierarchy"
```mermaid
classDiagram
    class HtmlPage {
        <<abstract>>
        +Write(TextWriter) void
    }
    
    class DefaultPage {
        <<abstract>>
        +Write(TextWriter) void
        +GetTitle() string*
        +WriteInnerContent(TextWriter) void*
        -WriteHeader(TextWriter) void
    }
    
    class VuePage {
        <<abstract>>
        #WriteScriptReferences(TextWriter) void
    }
    
    class IndexPage {
        +Instance IndexPage
        +WriteInnerContent(TextWriter) void
    }
    
    class CommandsPage {
        +Instance CommandsPage
        +WriteInnerContent(TextWriter) void
    }
    
    class SettingsPage {
        +Instance SettingsPage
        +WriteInnerContent(TextWriter) void
    }

    class ConfigurationFilesPage {
        +Instance ConfigurationFilesPage
        +WriteInnerContent(TextWriter) void
    }
    
    HtmlPage <|-- DefaultPage
    DefaultPage <|-- VuePage
    DefaultPage <|-- IndexPage
    DefaultPage <|-- SettingsPage
    DefaultPage <|-- ConfigurationFilesPage
    VuePage <|-- CommandsPage
```
Sources: [Source/AssetRipper.GUI.Web/DefaultPage.cs:8-44](), [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:5-10](), [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-40]()

### Page Registration and Routing

Pages are exposed via Minimal API endpoint mappings in `WebApplicationLauncher` [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-185]():

| Route | Page Class / Handler | Response Type / Action |
|-------|----------------------|------------------------|
| `/` | `IndexPage.Instance` | HTML Page [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-162]() |
| `/Commands` | `CommandsPage.Instance` | HTML Page via `ToResult()` [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:163]() |
| `/Settings/Edit` | `SettingsPage.Instance` | HTML Page [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:179-183]() |
| `/ConfigurationFiles` | `ConfigurationFilesPage.Instance` | HTML Page [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:168-172]() |
| `/Settings/Update` | `SettingsPage.HandlePostRequest` | POST Form Submission [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:184]() |

Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-185]()

## Command Pattern Implementation

The web interface implements a type-safe command pattern via the `ICommand` interface and `Commands` helper class [Source/AssetRipper.GUI.Web/Pages/Commands.cs:8-168]().

### Command Implementations

- **`LoadFile`**: Loads individual game files via form upload path or native dialog [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-60]().
- **`LoadFolder`**: Loads entire game directories recursively [Source/AssetRipper.GUI.Web/Pages/Commands.cs:62-88]().
- **`ExportUnityProject`**: Reconstructs a full Unity project structure at the specified target path [Source/AssetRipper.GUI.Web/Pages/Commands.cs:90-114]().
- **`ExportPrimaryContent`**: Exports raw extracted primary assets [Source/AssetRipper.GUI.Web/Pages/Commands.cs:116-140]().
- **`Reset`**: Clears loaded game state (`GameFileLoader.Reset()`) [Source/AssetRipper.GUI.Web/Pages/Commands.cs:154-161]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-161]()

### Command Handler

The generic method `Commands.HandleCommand<T>(HttpContext context)` invokes `T.Execute(context.Request)` and redirects the browser based on the returned target path [Source/AssetRipper.GUI.Web/Pages/Commands.cs:163-168]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Commands.cs:163-168]()

## Path Identification System

AssetRipper uses a typed path identification hierarchy passed through query string parameters to locate and inspect bundles, collections, and individual assets:

- **`BundlePath`**: Identifies a specific Unity bundle container within the loaded game bundle [Source/AssetRipper.GUI.Web/Paths/BundlePath.cs:1-10]().
- **`CollectionPath`**: Identifies an `AssetCollection` (such as a `.assets` file or scene collection) [Source/AssetRipper.GUI.Web/Paths/CollectionPath.cs:1-10]().
- **`AssetPath`**: Identifies a specific `IUnityObjectBase` asset instance inside a collection via its `PathID` [Source/AssetRipper.GUI.Web/Paths/AssetPath.cs:1-10]().

These types are serialized and deserialized using `PathSerializerContext` registered in JSON options [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:106]().

Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:103-108](), [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:55-56]()

## Asset Browsing APIs

The `AssetAPI` class provides HTTP endpoints for viewing, decoding, and exporting individual assets [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:39-54]().

| Endpoint Path | Content-Type | Implementation / Function |
|---------------|--------------|---------------------------|
| `/Assets/View` | `text/html` | Renders `ViewPage` for inspecting asset metadata and properties [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:44,60-71]() |
| `/Assets/Image` | `image/*` or `application/octet-stream` | Decodes textures/sprites using `TextureConverter` or `SpriteConverter` [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:45,80-104]() |
| `/Assets/Audio` | `audio/*` | Decodes audio clips using `AudioClipDecoder` [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:46,169-197]() |
| `/Assets/Model.glb` | `model/gltf-binary` | Exports 3D meshes as GLB binary files via SharpGLTF [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:33,47]() |
| `/Assets/Json` | `application/json` | Serializes asset fields to JSON [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:50]() |
| `/Assets/Yaml` | `text/yaml` | Returns Unity YAML representation [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:51]() |

Sources: [Source/AssetRipper.GUI.Web/Pages/Assets/AssetAPI.cs:39-54]()

## Vue.js and Native Dialog Integration

### Vue.js Integration
Pages requiring reactive client-side bindings inherit from `VuePage`.
- **`CommandsPage`**: Uses Vue.js bindings (`v-model="load_path"`, `v-model="export_path"`) to validate path existence and dynamically enable or disable form submission buttons [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:5-94]().
- **Asset Collection View**: Implements client-side table filtering and pagination scripts [Source/AssetRipper.GUI.Web/Pages/Collections/ViewPage.cs:124-232]().

### Native Dialog Integration
The `Dialogs` class interfaces with `AssetRipper.NativeDialogs` to open native operating system file and folder selection dialog boxes when supported by the host environment [Source/AssetRipper.GUI.Web/Dialogs.cs:7-60]().

Sources: [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:5-94](), [Source/AssetRipper.GUI.Web/Dialogs.cs:7-60]()

## Configuration Pages

- **Settings Page (`SettingsPage`)**: Renders configuration forms tied to `FullConfiguration`, handling updates via POST requests to `/Settings/Update` [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:179-184]().
- **Configuration Files Page (`ConfigurationFilesPage`)**: Manages advanced dataset configurations and singleton/list configuration files with dedicated POST endpoints for adding, removing, and replacing entries [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:168-177]() [Source/AssetRipper.GUI.Web/Pages/Settings/ConfigurationFilesPage.cs:10-30]().

Sources: [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:168-184](), [Source/AssetRipper.GUI.Web/Pages/Settings/ConfigurationFilesPage.cs:10-30]()

---

# Page: Desktop GUI

# Desktop GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/docfx_build.yml](.github/workflows/docfx_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj](Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj)
- [Source/AssetRipper.GUI.Free/Program.cs](Source/AssetRipper.GUI.Free/Program.cs)
- [Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs](Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs)
- [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj](Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj)
- [Source/AssetRipper.GUI.Web/Dialogs.cs](Source/AssetRipper.GUI.Web/Dialogs.cs)
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs](Source/AssetRipper.GUI.Web/Pages/Commands.cs)
- [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs](Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs)
- [Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js](Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js)
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs](Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs)
- [Source/AssetRipper.GUI.Web/WelcomeMessage.cs](Source/AssetRipper.GUI.Web/WelcomeMessage.cs)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [nuget.config](nuget.config)

</details>



The Desktop GUI serves as AssetRipper's primary user interface, providing a graphical environment to extract and convert Unity game assets. It relies on a hybrid architecture combining a native application host (`AssetRipper.GUI.Free`) with an embedded web user interface powered by ASP.NET Core (`AssetRipper.GUI.Web`) and C#-based HTML generation.

## Architecture

The Desktop GUI is split into two primary projects: `AssetRipper.GUI.Free` (acting as the entry point and native execution host) [Source/AssetRipper.GUI.Free/Program.cs:1-3]() and `AssetRipper.GUI.Web` (containing the UI routing, request handling, and web pages) [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-40](). This modular design allows the interface to run either as a packaged standalone desktop application or as a local web server.

### System Components

```mermaid
flowchart TD
    subgraph AssetRipperGUIFree["AssetRipper.GUI.Free"]
        Program["Program.cs"]
        FreeProj["AssetRipper.GUI.Free.csproj"]
    end
    
    subgraph AssetRipperGUIWeb["AssetRipper.GUI.Web"]
        Launcher["WebApplicationLauncher.cs"]
        Commands["Commands.cs"]
        Dialogs["Dialogs.cs"]
        StaticFiles["StaticContent/"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        ASPNET["Microsoft.AspNetCore (Kestrel)"]
        NativeDialogs["AssetRipper.NativeDialogs"]
    end

    Program -->|"Calls Launch"| Launcher
    Launcher -->|"Configures"| ASPNET
    ASPNET -->|"Routes to"| Commands
    Commands -->|"Uses"| NativeDialogs
    Dialogs -->|"Uses"| NativeDialogs
```

Sources: [Source/AssetRipper.GUI.Free/Program.cs:1-3](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-40](), [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:28-30]()

## Application Startup and Configuration

Application initialization is managed by `WebApplicationLauncher`, which configures and starts the Kestrel web server [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-101](). Compiled with NativeAOT support via `AssetRipper.GUI.Free.csproj`, the application delivers high-performance native execution [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:6-6]().

### Startup Sequence

1.  **Entry**: `Program.Main` invokes `WebApplicationLauncher.Launch(args)`. [Source/AssetRipper.GUI.Free/Program.cs:3]()
2.  **Argument Parsing**: Parameters such as `--port`, `--log`, and `--logPath` are evaluated via the `Arguments` class. [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:42-69]()
3.  **Logging Setup**: Registers `FileLogger` and `ConsoleLogger` through the `Logger` subsystem. [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:77-87]()
4.  **Web Construction**: Instantiates a `WebApplicationBuilder` using `CreateSlimBuilder` to ensure NativeAOT compatibility. [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:91-98]()
5.  **Service Registration**: Configures JSON options using `AppJsonSerializerContext` and `PathSerializerContext` for serialization safety under trimming constraints. [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:103-108]()
6.  **Route Mapping**: Maps static content files (CSS/JS assets) and HTTP route endpoints. [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:147-184]()
7.  **Browser Launch**: Unless configured for headless mode, the server triggers the opening of the system web browser pointing to the local listener address. [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:128-138]()

### Platform-Specific Considerations
`AssetRipper.GUI.Free.csproj` defines several publishing optimizations:
*   `ServerGarbageCollection`: Enabled to handle heavy asset memory loads. [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:4-4]()
*   `InvariantGlobalization`: Set to `true` to minimize the application binary footprint. [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:18-18]()
*   `IsAotCompatible`: Defined globally to enforce full trimmer and NativeAOT compliance. [Source/Directory.Build.props:6-6]()

Sources: [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:1-22](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:71-122](), [Source/Directory.Build.props:1-13]()

## UI Implementation: C# HTML Generation

To retain strict compatibility with NativeAOT and prevent runtime view compilation issues, AssetRipper utilizes a programmatic C#-based HTML builder pattern instead of traditional `.cshtml` files.

### Command Execution Flow
User actions map to command structs implementing `ICommand`, processing incoming `HttpRequest` data and managing execution results.

```mermaid
sequenceDiagram
    participant Browser as "ClientBrowser"
    participant Srv as "WebApplicationLauncher"
    participant Cmd as "Commands.LoadFolder"
    participant Native as "OpenFolderDialog"
    participant GFL as "GameFileLoader"

    Browser->>Srv: "POST /LoadFolder"
    Srv->>Cmd: "Execute(request)"
    alt "No Path in Form"
        Cmd->>Native: "OpenFolders()"
        Native-->>Cmd: "paths"
    end
    Cmd->>GFL: "LoadAndProcess(paths)"
    GFL-->>Cmd: "Completed"
    Cmd-->>Srv: "Redirection Target"
    Srv->>Browser: "Redirect Response"
```

Sources: [Source/AssetRipper.GUI.Web/Pages/Commands.cs:64-88](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:163-167](), [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-162]()

## Native Integration

### Native Dialogs
Operating system dialog windows are integrated via the `AssetRipper.NativeDialogs` library, allowing web endpoints to invoke platform-native file and folder selection dialogs [Source/AssetRipper.GUI.Web/Dialogs.cs:1-9]().

*   **File Selection**: `Commands.LoadFile` verifies `NativeDialog.Supported` before triggering `OpenFileDialog.OpenFiles()`. [Source/AssetRipper.GUI.Web/Pages/Commands.cs:45-48]()
*   **Folder Selection**: `Commands.LoadFolder` invokes `OpenFolderDialog.OpenFolders()`. [Source/AssetRipper.GUI.Web/Pages/Commands.cs:73-76]()
*   **API Endpoints**: The `Dialogs` utility class exposes JSON routes supporting frontend interaction. [Source/AssetRipper.GUI.Web/Dialogs.cs:7-60]()

### Vue.js Integration
`CommandsPage` incorporates Vue.js directives for reactive frontend validation, path tracking, and subfolder configuration toggles. [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:5-6]()

*   **Data Binding**: Uses `v-model` directives for `load_path` and `export_path` inputs. [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:20-44]()
*   **Event Handling**: Triggers methods communicating with underlying dialog APIs. [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:29-85]()
*   **Validation Rules**: Dynamically disables export options if the target path is unassigned or malformed. [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:68-78]()

Sources: [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:11-94](), [Source/AssetRipper.GUI.Web/Dialogs.cs:7-60](), [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-114]()

## Summary of GUI Projects

| Project | Role | Key Technologies |
| :--- | :--- | :--- |
| `AssetRipper.GUI.Free` | Main desktop entry point and wrapper. | .NET 10, NativeAOT, Server GC. [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:1-11]() |
| `AssetRipper.GUI.Web` | UI framework logic, HTML generation, and REST endpoints. | ASP.NET Core, Vue.js, NativeDialogs. [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj:1-37]() |

Sources: [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:1-32](), [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj:1-39]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Assets/IO/AssetFactoryBase.cs](Source/AssetRipper.Assets/IO/AssetFactoryBase.cs)
- [Source/AssetRipper.GUI.Web/Arguments.cs](Source/AssetRipper.GUI.Web/Arguments.cs)
- [Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs](Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs)
- [Source/AssetRipper.Tools.CabMapGenerator/AssetRipper.Tools.CabMapGenerator.csproj](Source/AssetRipper.Tools.CabMapGenerator/AssetRipper.Tools.CabMapGenerator.csproj)
- [Source/AssetRipper.Tools.CabMapGenerator/DictionarySerializerContext.cs](Source/AssetRipper.Tools.CabMapGenerator/DictionarySerializerContext.cs)
- [Source/AssetRipper.Tools.CabMapGenerator/Program.cs](Source/AssetRipper.Tools.CabMapGenerator/Program.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs](Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/DictionarySerializerContext.cs](Source/AssetRipper.Tools.DependenceGrapher/DictionarySerializerContext.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/Program.cs](Source/AssetRipper.Tools.DependenceGrapher/Program.cs)
- [Source/AssetRipper.Tools.JsonSerializer/JsonAssetFactory.cs](Source/AssetRipper.Tools.JsonSerializer/JsonAssetFactory.cs)
- [Source/AssetRipper.Tools.JsonSerializer/JsonObjectSerializerContext.cs](Source/AssetRipper.Tools.JsonSerializer/JsonObjectSerializerContext.cs)
- [Source/AssetRipper.Tools.JsonSerializer/Program.cs](Source/AssetRipper.Tools.JsonSerializer/Program.cs)
- [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs](Source/AssetRipper.Tools.RawTextureExtractor/Program.cs)

</details>



This page documents the specialized development and utility tools included within the AssetRipper repository. These utilities provide targeted functionality for asset extraction, serialization testing, dependency analysis, assembly decompilation, and metadata generation, separate from the primary export pipeline.

## Overview of Development Utilities

AssetRipper includes several specialized command line projects designed for developers and power users. These tools interface with the core logic in `AssetRipper.Import`, `AssetRipper.Assets`, and `AssetRipper.IO.Files` to perform granular tasks.

### Technical Architecture and Data Flow

The following diagram maps the utility tools to the specific core library entities and classes they utilize, bridging natural language concepts to the underlying code entities.

**Utility to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "UtilityLayer"
        JS["JsonSerializer.Program"]
        DG["DependenceGrapher.Program"]
        CMG["CabMapGenerator.Program"]
        RTE["RawTextureExtractor.Program"]
    end

    subgraph "CoreEntitySpace"
        GAF["GameAssetFactory"]
        SR["SchemeReader"]
        LFS["LocalFileSystem"]
        GB["GameBundle"]
        SAC["SerializedAssetCollection"]
        PP["PPtr"]
    end

    SR --> LFS
    JS --> SR
    JS --> GAF
    DG --> SR
    DG --> PP
    CMG --> SR
    CMG --> GB
    RTE --> SR
    RTE --> SAC
```
Sources: [Source/AssetRipper.Tools.JsonSerializer/Program.cs:45-74](), [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:88-101](), [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:70-80](), [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:58-69]()

## Tool Descriptions

### CAB Map Generator (`AssetRipper.Tools.CabMapGenerator`)
This tool generates a JSON mapping of `CAB` strings to their respective container bundle names. This is essential for resolving cross-bundle dependencies in multi-file game distributions where a serialized file in one bundle references an asset in another by its CAB string.

**Implementation Details:**
- Uses `SchemeReader.LoadFile` with `LocalFileSystem.Instance` to parse input files [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:70-70]().
- Iterates through `FileContainer.FetchSerializedFiles()` to extract `NameFixed` (the CAB string) and associates it with `container.NameFixed` [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:78-81]().
- Serializes the resulting `Dictionary<string, string>` to a JSON file using `JsonSerializer` with `DictionarySerializerContext` [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:30-30](), [Source/AssetRipper.Tools.CabMapGenerator/DictionarySerializerContext.cs:5-9]().

Sources: [Source/AssetRipper.Tools.CabMapGenerator/Program.cs:9-100](), [Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs:1-17]()

### Dependence Grapher (`AssetRipper.Tools.DependenceGrapher`)
Generates a report of external references for specific assets. It identifies `PPtr` links to map how assets are interconnected across different `AssetCollection` boundaries.

**Key Features:**
- **Filtering:** Supports filtering assets by `Name`, `ClassName`, `ClassID`, and `PathID` via the `IAssetFilter` interface [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:132-153]().
- **Dependency Resolution:** Uses `asset.FetchDependencies()` to find all `PPtr` references where `pptr.FileID > 0`, indicating an external file reference [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:171-175]().
- **CAB Integration:** Can consume a map produced by `CabMapGenerator` to display the friendly bundle name for referenced files [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:183-186]().

Sources: [Source/AssetRipper.Tools.DependenceGrapher/Program.cs:27-206](), [Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs:1-50]()

### Raw Texture Extractor (`AssetRipper.Tools.RawTextureExtractor`)
A specialized tool for texture debugging. It bypasses the high-level project exporter and dumps raw pixel data along with a metadata JSON file.

**Implementation Detail:**
- Implements a custom `TextureAssetFactory` inheriting from `AssetFactoryBase` to selectively read only `Texture2D` and `Cubemap` assets [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:158-182]().
- Extracts image data using `texture.GetImageData()` [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:96-96]().
- Generates a `.json` info file containing `Format`, `Width`, `Height`, and `Mips` data [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:108-120]().
- Uses `FileSystem.FixInvalidFileNameCharacters` to ensure output paths are valid [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:101-101]().

Sources: [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:51-206]()

### JSON Serializer (`AssetRipper.Tools.JsonSerializer`)
Converts serialized Unity files into a JSON representation of their field structure using `JsonAssetFactory` [Source/AssetRipper.Tools.JsonSerializer/JsonAssetFactory.cs:11-30](). This is used for verifying the correctness of the internal data model without the overhead of a full Unity project export.

**Data Flow:**
- Loads files and identifies `SerializedFile` or `FileContainer` [Source/AssetRipper.Tools.JsonSerializer/Program.cs:46-57]().
- Uses a `JsonAssetFactory` to produce `JsonAsset` instances [Source/AssetRipper.Tools.JsonSerializer/Program.cs:74-74]().
- Traverses the `SerializedAssetCollection` and writes each asset's `PathID`, `ClassID`, and its fields to a JSON array using `JsonObjectSerializerContext` [Source/AssetRipper.Tools.JsonSerializer/Program.cs:87-98](), [Source/AssetRipper.Tools.JsonSerializer/JsonObjectSerializerContext.cs:5-9]().

Sources: [Source/AssetRipper.Tools.JsonSerializer/Program.cs:10-100](), [Source/AssetRipper.Tools.JsonSerializer/JsonAssetFactory.cs:11-30]()

### Additional Utility Tools
- **TypeTreeExtractor:** Extracts `TypeTree` metadata from serialized files to support new Unity versions and debug layout differences.
- **FileExtractor:** Low-level utility for extracting raw streams from containers like `BundleFile`.
- **SystemTester:** Primary integration testing utility for validating the full import and parsing pipeline against known assets.
- **MonoBehaviourTester:** Focuses on testing `IAssemblyManager` logic for mapping `MonoScript` assets to DLL types and verifying field deserialization rules.

Sources: [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:1-206]()

## Assembly Decompilation Pipeline

AssetRipper utilizes a customized version of ICSharpCode.Decompiler to transform CIL assemblies back into C# source code. This is orchestrated through `ScriptExportCollection` and `ScriptDecompiler`.

**Decompilation Logic:**
- `ILSpyAssemblyResolver` maps `AsmResolver` assembly definitions to `PEFile` objects for the decompiler [Source/AssetRipper.Export/Scripts/ILSpyAssemblyResolver.cs:26-34]().
- `ILSpyWholeProjectDecompiler` extends the base project decompiler to use AssetRipper's `FileSystem` abstraction for I/O [Source/AssetRipper.Export/Scripts/ILSpyWholeProjectDecompiler.cs:7-35]().
- `ProjectFileWriter` generates SDK-style `.csproj` files, explicitly setting target frameworks and disabling implicit framework references to ensure compatibility with extracted game scripts [Source/AssetRipper.Export.PrimaryContent/Scripts/ProjectFileWriter.cs:14-60]().

**Script Export Data Flow**
```mermaid
sequenceDiagram
    participant SEC as ScriptExportCollection
    participant AM as IAssemblyManager
    participant AR as ILSpyAssemblyResolver
    participant DEC as ILSpyWholeProjectDecompiler
    participant FS as FileSystem

    SEC->>AM: GetAssemblies()
    SEC->>AR: new(assemblyManager)
    SEC->>FS: Directory.Create("Scripts")
    loop ForEachAssembly
        SEC->>DEC: DecompileProject(resolvedAssembly, outputDir)
        DEC->>FS: CreateDirectory(path)
        DEC->>FS: CreateFile(path)
    end
    SEC->>FS: CreateFile("Scripts.slnx")
```
Sources: [Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptExportCollection.cs:31-123](), [Source/AssetRipper.Export/Scripts/ILSpyWholeProjectDecompiler.cs:7-35]()

## File System Abstraction

All command line tools utilize the `FileSystem` abstraction layer to handle path normalization and name conflict resolution.

### Key FileSystem Methods:
- `FixInvalidFileNameCharacters`: Uses string manipulation or regex to replace invalid characters with underscores [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:101-101]().
- `GetUniqueName`: Handles file name conflicts by appending an identifier or counter [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:104-104]().

Sources: [Source/AssetRipper.Tools.RawTextureExtractor/Program.cs:101-104]()

## Common Usage Patterns

Most utilities follow a standard CLI pattern powered by `Ookii.CommandLine`. The `Arguments` class in the Web GUI and other tool projects defines command line bindings [Source/AssetRipper.GUI.Web/Arguments.cs:6-29]().

| Tool | Positional Argument | Key Options |
| :--- | :--- | :--- |
| **DependenceGrapher** | `FilesToExport` [Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs:19-21]() | `--output`, `--cab-map`, `--class-id`, `--verbose` [Source/AssetRipper.Tools.DependenceGrapher/Arguments.cs:23-49]() |
| **CabMapGenerator** | `FilesToExport` [Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs:10-12]() | `--output` [Source/AssetRipper.Tools.CabMapGenerator/Arguments.cs:14-16]() |
| **Web UI (Headless)** | N/A | `--port`, `--log`, `--headless`, `--local-web-file` [Source/AssetRipper.GUI.Web/Arguments.cs:10-28]() |

**Example Arguments Implementation:**
```csharp
[CommandLineArgument(DefaultValue = false)]
[Description("If true, a browser window will not be launched automatically.")]
public bool Headless { get; set; }
```
Sources: [Source/AssetRipper.GUI.Web/Arguments.cs:26-28]()

---

# Page: Asset Handling

# Asset Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs)
- [Source/AssetRipper.Processing/MainAssetProcessor.cs](Source/AssetRipper.Processing/MainAssetProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs)

</details>



This page provides a high-level overview of how AssetRipper processes different Unity asset types throughout the complete pipeline—from binary file import, through specialized processing transformations, to final export in various formats. For configuration settings related to asset processing, see [Configuration System](#5). For import mechanics, see [Import System](#2.2), and for export orchestration, see [Export System](#2.4).

## Asset Processing Pipeline Overview

AssetRipper handles Unity assets through an organized multi-stage pipeline where specific asset types undergo targeted preparation. The processing system utilizes dedicated classes like `MainAssetProcessor` [Source/AssetRipper.Processing/MainAssetProcessor.cs:12-48]() to pair primary assets with their dependencies, such as font materials and terrain textures.

Title: "Asset Processing and Code Entities"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawBinary["Raw Game Files"]
        ProcessedProject["Exported Unity Project"]
    end

    subgraph "CodeEntitySpace"
        MainAssetProcessor["MainAssetProcessor<br/>Process(GameData gameData)"]
        AudioMixerExportCollection["AudioMixerExportCollection<br/>Asset Collection & Patching"]
        YamlShaderExportCollection["YamlShaderExportCollection<br/>Shader Registration"]
    end

    RawBinary --> MainAssetProcessor
    MainAssetProcessor --> AudioMixerExportCollection
    MainAssetProcessor --> YamlShaderExportCollection
    YamlShaderExportCollection --> ProcessedProject
```
**Sources:**
- [Source/AssetRipper.Processing/MainAssetProcessor.cs:12-48]()
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs:9-22]()
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs:7-13]()

## Asset Type Classification System

AssetRipper groups Unity assets into distinct categories to apply correct serialization rules, helper extensions via `AssetRipper.SourceGenerated.Extensions`, and exporter modules.

For a comprehensive catalog of supported ClassIDs and their respective extension helpers, see [Supported Asset Types](#4.1). For version compatibility rules, see [Unity Version Compatibility](#4.2).

**Sources:**
- [Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs:11-39]()

## Specialized Asset Processors

Complex Unity asset types require specialized processing to reconstruct data structures that are not directly stored in a standard exportable format. 

Title: "Specialized Asset Processing Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AudioAsset["Audio Mixer Data"]
        VideoAsset["Video Clip Data"]
        FontAsset["Font Asset Data"]
    end

    subgraph "CodeEntitySpace"
        AudioMixerExportCollection["AudioMixerExportCollection<br/>AudioMixerExportCollection(...)"]
        VideoClipExporter["VideoClipExporter<br/>TryCreateCollection(...)"]
        FontAssetExportCollection["FontAssetExportCollection<br/>CreateImporter(...)"]
    end

    AudioAsset --> AudioMixerExportCollection
    VideoAsset --> VideoClipExporter
    FontAsset --> FontAssetExportCollection
```
**Sources:**
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs:9-22]()
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs:7-21]()
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs:15-32]()

### Animation Processing
Animations, animators, and states require dedicated collection builders and state machine evaluation. For details on how controllers, clips, and blend trees are reconstructed, see [Animation Processing](#4.4.1).

### Lighting Data Processing
Lighting data assets, lightmaps, and probes require specialized collection handling. For details, see [Lighting Data Processing](#4.4.2).

### Script and Assembly Processing
MonoBehaviours and scripts involve complex script type resolution and assembly mapping. For details, see [Script and Assembly Processing](#4.4.3).

### Texture Processing
Textures undergo decoding, format conversion, and importer generation. For details, see [Texture Processing](#4.4.4).

### Audio Processing
Audio mixers, clips, and sample banks are decoded or restructured with appropriate editor postprocessors. For details, see [Audio Processing](#4.4.5).

## Child Pages

- [Supported Asset Types](#4.1) — Unity ClassIDs AssetRipper can process, organized by category, and the SourceGenerated.Extensions helpers for each.
- [Unity Version Compatibility](#4.2) — Supported Unity version range, version-specific serialization via type trees, UnityVersion struct usage, version changing, known compatibility issues.
- [Export Formats](#4.3) — Reference of export format options per asset type: audio, images, scripts, shaders, meshes/GLB, terrains, sprites.
- [Special Asset Processors](#4.4) — Overview of complex asset types requiring reconstruction. Links to grandchild pages for animations, lighting, scripts, textures, and audio.

---

# Page: Supported Asset Types

# Supported Asset Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/.editorconfig](Source/.editorconfig)
- [Source/AssetRipper.Numerics/BoneWeight4.cs](Source/AssetRipper.Numerics/BoneWeight4.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimationExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimationExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorOverrideControllerExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorOverrideControllerExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/BoneWeights4Extensions.cs](Source/AssetRipper.SourceGenerated.Extensions/BoneWeights4Extensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/BuildTargetGroupExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/BuildTargetGroupExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/CompressedMeshExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/CompressedMeshExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/GameObjectExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/GameObjectExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/GraphicsSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/GraphicsSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MeshData.cs](Source/AssetRipper.SourceGenerated.Extensions/MeshData.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MeshExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MeshExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MeshHelper.cs](Source/AssetRipper.SourceGenerated.Extensions/MeshHelper.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PackedFloatVectorExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PackedFloatVectorExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PackedIntVectorExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PackedIntVectorExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/QualitySettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/QualitySettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/RuntimeAnimatorControllerExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/RuntimeAnimatorControllerExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteMetaDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteMetaDataExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SubMeshExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SubMeshExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TransformExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TransformExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/UVInfo.cs](Source/AssetRipper.SourceGenerated.Extensions/UVInfo.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VertexDataBlob.cs](Source/AssetRipper.SourceGenerated.Extensions/VertexDataBlob.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VertexDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/VertexDataExtensions.cs)
- [Source/AssetRipper.Tests/MeshDataTests.cs](Source/AssetRipper.Tests/MeshDataTests.cs)
- [Source/AssetRipper.Tests/PackedBitVectorTests/FloatVectorTests.cs](Source/AssetRipper.Tests/PackedBitVectorTests/FloatVectorTests.cs)
- [Source/AssetRipper.Tests/StrippedAssetTests.cs](Source/AssetRipper.Tests/StrippedAssetTests.cs)
- [Source/AssetRipper.Tests/TextureImporterTests.cs](Source/AssetRipper.Tests/TextureImporterTests.cs)

</details>



AssetRipper processes Unity assets using their `ClassID`, a numeric identifier that Unity uses internally to distinguish asset types. This page provides a comprehensive reference of all ClassIDs that AssetRipper can handle, organized by functional category, alongside the corresponding `AssetRipper.SourceGenerated.Extensions` helper classes utilized during import, transformation, and export.

For information about how these assets are processed, see [Core Systems](#2). For Unity version compatibility, see [Unity Version Compatibility](#4.2).

## Understanding ClassIDs

Unity assigns each asset type a unique ClassID number. AssetRipper uses these ClassIDs during the deserialization process to determine how to read and convert each asset. Every asset instance in AssetRipper implements `IUnityObjectBase`, which provides access to its `ClassID` and `ClassName`.

**ClassID Routing in GameAssetFactory**

```mermaid
flowchart LR
    ReadAsset["GameAssetFactory.ReadAsset()"]
    ReadAsset --> CheckVersion{"Version >= 3.5?"}
    CheckVersion -->|"No"| Unreadable["UnreadableObject"]
    CheckVersion -->|"Yes"| CheckClassID{"ClassID?"}
    CheckClassID -->|"114"| MonoBehaviour["ReadMonoBehaviour()"]
    CheckClassID -->|"Other"| NormalAsset["ReadNormalObject()"]
    NormalAsset --> AssetFactory["AssetFactory.CreateSerialized()"]
    AssetFactory --> KnownType{"Known Type?"}
    KnownType -->|"Yes"| TypedAsset["Typed Asset Instance"]
    KnownType -->|"No"| TypeTree["TypeTreeObject"]
```
Sources: [Source/AssetRipper.Import/AssetCreation/GameAssetFactory.cs:50-67]()

## Core Engine Assets

These fundamental asset types form the backbone of Unity scenes and prefabs. They are typically exported using the `SceneYamlExporter`.

| ClassID | Interface | Description | Extension Helpers |
|---------|-----------|-------------|-------------------|
| 1 | `IGameObject` | Scene object container for components | `GameObjectExtensions` |
| 2 | `IComponent` | Base class for all components | N/A |
| 4 | `ITransform` | Position, rotation, and scale data | `TransformExtensions` |
| 20 | `ICamera` | Camera component for rendering | N/A |
| 1001 | `IPrefabInstance` | Instance of a prefab template | N/A |

**Hierarchy Traversal and Transformation**
AssetRipper provides extensive extensions to navigate and manipulate core types. For instance, `GameObjectExtensions.FetchHierarchy` recursively yields the GameObject, its components, and all children [Source/AssetRipper.SourceGenerated.Extensions/GameObjectExtensions.cs:175-202](). Additionally, `TransformExtensions` provides methods like `ToTransformation` and `CalculateRootOrder` [Source/AssetRipper.SourceGenerated.Extensions/TransformExtensions.cs:11-14,84-105]().

Sources: [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:71-76](), [Source/AssetRipper.SourceGenerated.Extensions/GameObjectExtensions.cs:175-202](), [Source/AssetRipper.SourceGenerated.Extensions/TransformExtensions.cs:11-106]()

## Rendering and Texture Assets

Assets related to rendering, materials, shaders, and visual appearance. AssetRipper includes specialized exporters for textures and meshes, backed by robust processing extensions.

| ClassID | Interface | Description | Extension Helpers |
|---------|-----------|-------------|-------------------|
| 21 | `IMaterial` | Material definition with shader properties | N/A |
| 28 | `ITexture2D` | 2D texture asset | N/A |
| 43 | `IMesh` | 3D mesh geometry data | `MeshExtensions`, `CompressedMeshExtensions`, `VertexDataExtensions`, `MeshData` |
| 48 | `IShader` | Compiled shader asset | N/A |
| 117 | `ITexture3D` | 3D volumetric texture | N/A |
| 187 | `ICubemapArray` | Array of cubemap textures | `CubemapArrayExtensions` |
| 188 | `ITexture2DArray`| Array of 2D textures | N/A |
| 213 | `ISprite` | 2D sprite asset | `SpriteMetaDataExtensions` |
| 687078895 | `ISpriteAtlas` | Sprite packing atlas | `SpriteMetaDataExtensions` |

**Mesh and Texture Processing Pipeline**
Mesh geometry extraction relies heavily on `MeshExtensions.ReadData`, which orchestrates raw vertex streams and compressed mesh data decoding [Source/AssetRipper.SourceGenerated.Extensions/MeshExtensions.cs:44-121](). Compressed mesh blocks are handled by `CompressedMeshExtensions.Decompress` [Source/AssetRipper.SourceGenerated.Extensions/CompressedMeshExtensions.cs:16-78](), while vertex buffer validation and channel mapping are managed via `VertexDataExtensions.IsSet` [Source/AssetRipper.SourceGenerated.Extensions/VertexDataExtensions.cs:18-21]() and `MeshData.TryMakeFromMesh` [Source/AssetRipper.SourceGenerated.Extensions/MeshData.cs:152-183](). Sprite metadata and physics shape generation are handled by `SpriteMetaDataExtensions.FillSpriteMetaData` [Source/AssetRipper.SourceGenerated.Extensions/SpriteMetaDataExtensions.cs:26-71]().

**Mesh Data Flow Architecture**

```mermaid
flowchart TD
    IMesh["IMesh Instance"] --> ReadData["MeshExtensions.ReadData()"]
    ReadData --> VertexBlob["VertexDataBlob.Create()"]
    ReadData --> Compressed["CompressedMeshExtensions.Decompress()"]
    VertexBlob --> RawStreams["Raw Vertex Stream Data"]
    Compressed --> DecompStreams["Decompressed Channels"]
    RawStreams --> MeshDataStruct["MeshData Record Struct"]
    DecompStreams --> MeshDataStruct
    MeshDataStruct --> SubMesh["SubMeshData.Create()"]
```
Sources: [Source/AssetRipper.SourceGenerated.Extensions/MeshExtensions.cs:44-121](), [Source/AssetRipper.SourceGenerated.Extensions/CompressedMeshExtensions.cs:16-78](), [Source/AssetRipper.SourceGenerated.Extensions/VertexDataExtensions.cs:18-21](), [Source/AssetRipper.SourceGenerated.Extensions/MeshData.cs:152-183](), [Source/AssetRipper.SourceGenerated.Extensions/SpriteMetaDataExtensions.cs:26-71]()

## Animation Assets

Assets for animation playback and control. AssetRipper attempts to reconstruct `AnimatorController` assets into their original state machine structures.

| ClassID | Interface | Description | Extension Helpers |
|---------|-----------|-------------|-------------------|
| 74 | `IAnimationClip` | Animation keyframe data | `AnimationExtensions` |
| 91 | `IAnimatorController`| State machine for animations | `AnimatorExtensions` |
| 95 | `IAnimator` | Animation playback component | `AnimatorExtensions` |
| 1107 | `IAnimatorStateMachine`| Internal state machine logic | N/A |

Sources: [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:172-177](), [Source/AssetRipper.SourceGenerated.Extensions/AnimatorExtensions.cs:1-10]()

## Audio Assets

Assets for audio playback and mixing. These can be exported as native files (WAV, OGG, FSB) or YAML depending on `ExportSettings`.

| ClassID | Interface | Description | Extension Helpers |
|---------|-----------|-------------|-------------------|
| 83 | `IAudioClip` | Audio data (FSB, WAV, etc.) | N/A |
| 240 | `IAudioMixer` | Audio mixing hierarchy | N/A |
| 243 | `IAudioMixerGroup` | Group within audio mixer | N/A |
| 273 | `IAudioMixerSnapshot`| Mixer state snapshot | N/A |

**Audio Export Routing**
The `ProjectExporter` selects an exporter based on the `AudioExportFormat` setting, prioritizing `AudioClipExporter` for standard conversions or `NativeAudioExporter` for raw FSB output [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:151-160]().

Sources: [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:151-168](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:121-125]()

## Scripting Assets

Assets related to custom code and MonoBehaviours. AssetRipper uses an `IAssemblyManager` to resolve types for these assets.

| ClassID | Interface | Description | Extension Helpers |
|---------|-----------|-------------|-------------------|
| 114 | `IMonoBehaviour` | Custom script component or ScriptableObject | `MonoBehaviourExtensions` |
| 115 | `IMonoScript` | Script metadata and type information | N/A |

**MonoBehaviour Type Resolution**

```mermaid
flowchart TD
    MB["IMonoBehaviour Instance"]
    MB --> TryGetScript["MonoBehaviourExtensions.TryGetScript()"]
    TryGetScript --> Success{"Script Resolved?"}
    Success -->|"Yes"| CheckType["Check Type via IMonoScript"]
    CheckType --> Timeline["IsTimelineAsset()"]
    CheckType --> PostProcess["IsPostProcessProfile()"]
    CheckType --> GUISkin["IsGuiSkin()"]
    Success -->|"No"| Unloaded["Handled as UnloadedStructure"]
```
Sources: [Source/AssetRipper.SourceGenerated.Extensions/MonoBehaviourExtensions.cs:13-56](), [Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectExporter.cs:9-19]()

## UI and Miscellaneous Assets

| ClassID | Interface | Description | Extension Helpers |
|---------|-----------|-------------|-------------------|
| 128 | `IFont` | Font asset (TTF/OTF) | N/A |
| 329 | `IVideoClip` | Modern video clip asset | N/A |
| 49 | `ITextAsset` | Binary or text data | N/A |
| 156 | `ITerrainData` | Terrain heightmap and splat data | N/A |
| 152 | `IMovieTexture` | Legacy movie texture asset | N/A |

Sources: [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:104-106](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:137-141]()

## Asset Export Orchestration

AssetRipper uses a stack-based exporter system to handle different types. The `ProjectExporter` maintains an `ObjectHandlerStack<IAssetExporter>` to route assets to their appropriate collections.

**Export Collection Flow**

```mermaid
flowchart TD
    Asset["IUnityObjectBase Asset"]
    Exporter["ProjectExporter.CreateCollection()"]
    Stack["ObjectHandlerStack.GetHandlerStack()"]
    
    Asset --> Exporter
    Exporter --> Stack
    Stack --> TryCreate["IAssetExporter.TryCreateCollection()"]
    TryCreate --> Success{"Success?"}
    Success -->|"Yes"| Collection["IExportCollection"]
    Success -->|"No"| Next["Try Next Exporter in Stack"]
    
    Collection --> ExportInner["AssetsExportCollection.ExportInner()"]
```
Sources: [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:17-26](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.cs:63-73]()

## Project Settings and Managers

Global game managers and specific registry objects are exported into the `ProjectSettings` folder using the `ManagerAssetExporter`. Extensions such as `GraphicsSettingsExtensions.ConvertToEditorFormat` ensure settings comply with editor specifications [Source/AssetRipper.SourceGenerated.Extensions/GraphicsSettingsExtensions.cs:11-59]().

| ClassID | Manager Type | Exported Name | Extension Helpers |
|---------|--------------|---------------|-------------------|
| 6 | `IGlobalGameManager` | Varies (e.g., `ProjectSettings.asset`) | `GraphicsSettingsExtensions` |
| 141 | `IBuildSettings` | `BuildSettings.asset` | N/A |
| 147 | `IResourceManager` | `ResourceManager.asset` | N/A |
| 189 | `IShaderNameRegistry`| `ShaderNameRegistry.asset` | N/A |

Sources: [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:65-84](), [Source/AssetRipper.Export.UnityProjects/Project/ManagerAssetExporter.cs:8-22](), [Source/AssetRipper.SourceGenerated.Extensions/GraphicsSettingsExtensions.cs:11-59]()

---

# Page: Unity Version Compatibility

# Unity Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [Source/AssetRipper.AssemblyDumper.Tests/VersionedListTests.cs](Source/AssetRipper.AssemblyDumper.Tests/VersionedListTests.cs)
- [Source/AssetRipper.AssemblyDumper.Utils/AssetRipper.AssemblyDumper.Utils.csproj](Source/AssetRipper.AssemblyDumper.Utils/AssetRipper.AssemblyDumper.Utils.csproj)
- [Source/AssetRipper.AssemblyDumper.Utils/VersionedListConverter.cs](Source/AssetRipper.AssemblyDumper.Utils/VersionedListConverter.cs)
- [Source/AssetRipper.AssemblyDumper.Utils/VersionedList`1.cs](Source/AssetRipper.AssemblyDumper.Utils/VersionedList`1.cs)
- [Source/AssetRipper.AssemblyDumper/GeneratedInterfaceUtils.cs](Source/AssetRipper.AssemblyDumper/GeneratedInterfaceUtils.cs)
- [Source/AssetRipper.DocExtraction/Extensions/ConstantExtensions.cs](Source/AssetRipper.DocExtraction/Extensions/ConstantExtensions.cs)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [Source/AssetRipper.IO.Files/IScheme.cs](Source/AssetRipper.IO.Files/IScheme.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedReader.cs](Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedReader.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedWriter.cs](Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedWriter.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/LocalSerializedObjectIdentifier.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/LocalSerializedObjectIdentifier.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.Hash128.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.Hash128.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileBuilder.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileBuilder.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileException.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileException.cs)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)

</details>



AssetRipper supports Unity versions from **3.5.0** to **6000.4.X** [README.md:15-15](). This page details how version compatibility is implemented, including version-specific serialization handling via type trees, the `UnityVersion` struct usage, version changing, and known compatibility issues.

## Supported Version Range

AssetRipper officially supports Unity versions from **3.5.0** to **6000.4.X** [README.md:15-15](). The minimum version threshold (3.5.0) exists because Unity's serialization format changed significantly at that point; assets from earlier versions are treated as `UnreadableObject` instances.

### Version Representation
Unity versions are represented by the `UnityVersion` struct. This struct is parsed from serialized file signatures and used for all version-gated logic throughout the import and export pipelines [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:77-87]().

Sources:
- [README.md:15-15]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:77-87]()

## Version Detection and Metadata Parsing

The `SerializedFile` class manages the high-level parsing of Unity serialized files [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-16](). Compatibility is determined by the `FormatVersion` (Generation) and the `UnityVersion` string found in the file metadata [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:23-25]().

### Serialized File Compatibility Logic
The `SerializedFileMetadata` class contains static helper methods to determine which features are available based on the file's `FormatVersion` (Generation).

| Feature | Condition (FormatVersion) | Description |
| :--- | :--- | :--- |
| **Metadata at End** | `< Unknown_9` | Metadata follows object data in older versions (pre-3.5.0) [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:16-16](). |
| **Signature** | `>= Unknown_7` | File contains a Unity version string [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:21-21](). |
| **Platform** | `>= Unknown_8` | File contains a `BuildTarget` enumeration [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:25-25](). |
| **Type Tree Hashes** | `>= HasTypeTreeHashes` | Types include 128-bit hashes for compatibility checking [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:29-29](). |
| **RefTypes** | `>= SupportsRefObject` | Support for `[SerializeReference]` (Unity 2019.2+) [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:45-45](). |
| **Large Files** | `>= LargeFilesSupport` | Support for 64-bit offsets (Unity 2020.1+) [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:37-37](). |

### Version Information Flow
The following diagram illustrates how versioning data is extracted from a `SerializedFile` and propagated through code entities, bridging natural language concepts to concrete code classes.

Title: Version Information Extraction Flow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        File["UnityAssetsFile"]
        Ver["UnityVersionString"]
        Gen["FormatGeneration"]
    end

    subgraph "Code Entity Space"
        SF["SerializedFile Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16"]
        SFH["SerializedFileHeader Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileHeader.cs:8"]
        SFM["SerializedFileMetadata Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:7"]
        UV["UnityVersionStruct"]
        FV["FormatVersionEnum"]
    end

    File --> SF
    SF -- "Read(SmartStream)" --> SFH
    SFH -- "header.Version" --> FV
    SF -- "Read(SmartStream)" --> SFM
    SFM -- "UnityVersion.TryParse(signature)" --> UV
    
    SFM -- "header.Version" --> FV
    SFM -- "metadata.UnityVersion" --> UV
```

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-25]()
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:91-118]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:7-45]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:37-37]()

## Type Tree Handling

Unity uses Type Trees to describe the layout of serialized data. AssetRipper relies on these trees to deserialize assets when hardcoded structures are unavailable, particularly for `MonoBehaviour` data.

### Version-Specific Type Parsing
The `SerializedTypeBase` class handles the reading of type information, which varies significantly between Unity versions.

Title: SerializedTypeBase Parsing Logic
```mermaid
flowchart TD
    Start["SerializedTypeBase.Read()"]
    CheckRefactor["Generation >= RefactoredClassId?"]
    ReadStripped["Read IsStrippedType (bool)"]
    ReadTypeData["Generation >= RefactorTypeData?"]
    ReadScriptIndex["Read ScriptTypeIndex (int16)"]
    CheckHashes["Generation >= HasTypeTreeHashes?"]
    ReadHashes["Read ScriptID & OldTypeHash"]
    
    Start --> CheckRefactor
    CheckRefactor -- "Yes" --> ReadStripped
    CheckRefactor -- "No" --> ReadTypeData
    ReadStripped --> ReadTypeData
    ReadTypeData -- "Yes" --> ReadScriptIndex
    ReadTypeData -- "No" --> CheckHashes
    ReadScriptIndex --> CheckHashes
    CheckHashes -- "Yes" --> ReadHashes
    CheckHashes -- "No" --> End
    ReadHashes --> End["Read TypeTree Nodes"]
```

**Key Version Milestones in Type Trees:**
1. **Unity 5.5.0a (v16):** Introduction of `IsStrippedType` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs:140-140]().
2. **Unity 5.5.0 (v17):** Introduction of `ScriptTypeIndex` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs:144-144]().
3. **Unity 2019.3 (v21):** Support for Type Dependencies [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs:152-152]().

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs:46-91]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs:137-153]()

### Type Tree Structural Mapping
The `TypeTree` class manages the parsing of node lists and the string buffer [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs:7-48](). It supports both the older recursive tree format and the newer flat node list with a string buffer [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs:11-43]().

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs:7-48]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs:6-30]()

### SerializeReference Support
For Unity 2019.2 and later, AssetRipper supports `[SerializeReference]` via the `SerializedTypeReference` class [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs:11-11](). This class stores the `ClassName`, `Namespace`, and `AsmName` required to resolve types at runtime [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs:13-16](). 

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs:11-16]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:45-45]()

## Object Deserialization Logic

The `ObjectInfo` struct contains metadata for individual objects within a serialized file [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:8-8](). Its structure is highly dependent on the file's `FormatVersion` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:39-41]().

| Logic | File Version / Unity Version | Code Reference |
| :--- | :--- | :--- |
| **Long File ID** | `>= v14` (Unity 5.0.0+) | `IsLongID(reader.Generation)` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:41-45]() |
| **Class ID** | `< v16` (Pre-Unity 5.5.0) | `HasClassID(reader.Generation)` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:86-89]() |
| **Script Type Index**| `v11` to `v17` | `HasScriptTypeIndex(reader.Generation)` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:90-93]() |
| **Stripped Object** | `v15` to `v17` | `HasStripped(reader.Generation)` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:99-103]() |
| **Large File Support**| `>= v22` (Unity 2020.1+) | `HasLargeFilesSupport(reader.Generation)` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:56-59]() |

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:8-126]()

## Version Upgrading During Import

When assets are imported into a project targeting a specific Unity version, AssetRipper uses version transformation logic to adjust data structures to match the target version.

### Differing Fields Handling
Field transformations handle differences between game build versions and export targets:
- **Renderer:** Converts between `StaticBatchInfo` and `SubsetIndices`.
- **Texture2D:** Handles migration between `WrapMode` and individual `WrapU/V/W` settings, as well as `MipMap` boolean versus `MipCount` integer settings.
- **GameObject:** Updates `ComponentPair` structures to include or exclude `ClassID` based on target version requirements.

Title: Asset Version Conversion Pipeline
```mermaid
graph LR
    subgraph "Import Logic"
        AC["AssetCollection"]
        VC["VersionChanger.ChangeVersions"]
        AF["AssetFactory.Create"]
        HDF["HandleDifferingFields"]
    end

    AC --> VC
    VC --> AF
    AF -- "replacement" --> HDF
    HDF -- "CopyValues" --> Final["AssetCollectionTargetVersion"]
```

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-25]()

## Known Compatibility Issues

1. **Pre-3.5.0 Assets:** Assets from versions earlier than 3.5.0 are not supported due to incompatible serialization formats.
2. **Missing Scripts:** If required assemblies (DLLs) are missing or mismatched, `MonoBehaviour` assets will be deserialized using `UnloadedStructure` or dummy classes.
3. **Assembly Versioning Variations:** Different minor Unity releases can introduce shifting layout signatures for standard engine components, handled via runtime compatibility layer fallbacks.

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-25]()
- [README.md:15-15]()

---

# Page: Export Formats

# Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper/Passes/Pass039_InjectEnumValues.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass039_InjectEnumValues.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbCoordinateConversion.cs](Source/AssetRipper.Export.Modules.Models/GlbCoordinateConversion.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbLevelBuilder.cs](Source/AssetRipper.Export.Modules.Models/GlbLevelBuilder.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbMeshBuilder.cs](Source/AssetRipper.Export.Modules.Models/GlbMeshBuilder.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbMeshType.cs](Source/AssetRipper.Export.Modules.Models/GlbMeshType.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbSubMeshBuilder.cs](Source/AssetRipper.Export.Modules.Models/GlbSubMeshBuilder.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbTerrainBuilder.cs](Source/AssetRipper.Export.Modules.Models/GlbTerrainBuilder.cs)
- [Source/AssetRipper.Export.Modules.Models/GlbWriter.cs](Source/AssetRipper.Export.Modules.Models/GlbWriter.cs)
- [Source/AssetRipper.Export.Modules.Models/MeshDataExtensions.cs](Source/AssetRipper.Export.Modules.Models/MeshDataExtensions.cs)
- [Source/AssetRipper.Export.Modules.Models/VertexColor1Texture8.cs](Source/AssetRipper.Export.Modules.Models/VertexColor1Texture8.cs)
- [Source/AssetRipper.Export.Modules.Models/VertexVariable.cs](Source/AssetRipper.Export.Modules.Models/VertexVariable.cs)
- [Source/AssetRipper.Export.PrimaryContent/BinaryAssetContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/BinaryAssetContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/IContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/IContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbExportCollection.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbMeshExporter.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbMeshExporter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbModelExporter.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbModelExporter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbNavMeshExporter.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbNavMeshExporter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbPrefabModelExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbPrefabModelExportCollection.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbSceneModelExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbSceneModelExportCollection.cs)
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbTerrainExporter.cs](Source/AssetRipper.Export.PrimaryContent/Models/GlbTerrainExporter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Textures/TerrainHeatmapExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Textures/TerrainHeatmapExportCollection.cs)
- [Source/AssetRipper.Export.PrimaryContent/Textures/TerrainHeatmapExporter.cs](Source/AssetRipper.Export.PrimaryContent/Textures/TerrainHeatmapExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/NativeAudioExporter.cs](Source/AssetRipper.Export.UnityProjects/Audio/NativeAudioExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/YamlAudioExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/YamlAudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/MovieTextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/MovieTextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/DummyShaderTextExporter.cs](Source/AssetRipper.Export.UnityProjects/Shaders/DummyShaderTextExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/Templates/Default.txt](Source/AssetRipper.Export.UnityProjects/Shaders/Templates/Default.txt)
- [Source/AssetRipper.Export.UnityProjects/Shaders/Templates/SingleColor.txt](Source/AssetRipper.Export.UnityProjects/Shaders/Templates/SingleColor.txt)
- [Source/AssetRipper.Export.UnityProjects/Shaders/Templates/SingleTexture.txt](Source/AssetRipper.Export.UnityProjects/Shaders/Templates/SingleTexture.txt)
- [Source/AssetRipper.Export.UnityProjects/Shaders/Templates/Templates.json](Source/AssetRipper.Export.UnityProjects/Shaders/Templates/Templates.json)
- [Source/AssetRipper.Export.UnityProjects/Shaders/Templates/TransparentDiffuse.txt](Source/AssetRipper.Export.UnityProjects/Shaders/Templates/TransparentDiffuse.txt)
- [Source/AssetRipper.SourceGenerated.Extensions/EndianWriterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/EndianWriterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/Shader/SerializedShader/SerializedPropertyType.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/Shader/SerializedShader/SerializedPropertyType.cs)

</details>



This page documents the various export formats available in AssetRipper and the technical implementation of the conversion logic per asset type. AssetRipper provides flexible options for exporting different asset types, allowing users to choose the most appropriate format based on their needs, ranging from native Unity YAML to external industry standards like GLB, PNG, or decoded audio.

## Overview of Export Format System

AssetRipper supports a wide range of export formats for different asset types, configured through settings in the GUI or command line interface. Each asset type can be exported in multiple formats, balancing compatibility, quality, and usability.

### Export Pipeline Architecture
The export system is orchestrated by `ProjectExporter` for full Unity projects and `PrimaryContentExporter` for individual asset extraction. Both systems rely on `FullConfiguration` and `ExportSettings` to determine the specific conversion logic applied to each `IUnityObjectBase`.

```mermaid
flowchart TD
    subgraph "Configuration Space"
        FullConfiguration["FullConfiguration.cs"]
        ExportSettings["ExportSettings.cs"]
    end

    subgraph "Orchestration Space"
        ProjectExporter["ProjectExporter.Overrides.cs"]
        PrimaryContentExporter["PrimaryContentExporter.cs"]
    end

    subgraph "Exporter Implementations"
        GlbModelExporter["GlbModelExporter.cs"]
        DummyShaderTextExporter["DummyShaderTextExporter.cs"]
        AudioClipExporter["AudioClipExporter.cs"]
        BinaryAssetContentExtractor["BinaryAssetContentExtractor.cs"]
    end

    FullConfiguration --> ExportSettings
    ExportSettings --> ProjectExporter
    ExportSettings --> PrimaryContentExporter
    ProjectExporter --> DummyShaderTextExporter
    ProjectExporter --> AudioClipExporter
    PrimaryContentExporter --> GlbModelExporter
    PrimaryContentExporter --> BinaryAssetContentExtractor
```

Sources:
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbModelExporter.cs:9-30]()
- [Source/AssetRipper.Export.UnityProjects/Shaders/DummyShaderTextExporter.cs:10-40]()
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-19]()
- [Source/AssetRipper.Export.PrimaryContent/BinaryAssetContentExtractor.cs:10-24]()

## Export Format Configuration

The export formats are configured through the `ExportSettings` class [Source/AssetRipper.Export/Configuration/ExportSettings.cs:1-20](). These settings determine which `IAssetExporter` or `IContentExtractor` implementation handles an asset during the export phase. The Web UI's `SettingsPage` maps user selections directly to these configuration properties.

```mermaid
classDiagram
    class ExportSettings {
        +AudioExportFormat AudioExportFormat
        +ImageExportFormat ImageExportFormat
        +LightmapTextureExportFormat LightmapTextureExportFormat
        +ScriptExportMode ScriptExportMode
        +ShaderExportMode ShaderExportMode
        +SpriteExportMode SpriteExportMode
        +TextExportMode TextExportMode
    }
    class SettingsPage {
        +WriteDropDownForAudioExportFormat(TextWriter writer)
        +WriteDropDownForImageExportFormat(TextWriter writer)
        +WriteDropDownForShaderExportMode(TextWriter writer)
        +WriteDropDownForScriptExportMode(TextWriter writer)
    }
    SettingsPage ..> ExportSettings : "Updates configuration"
```

Sources:
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:122-159]()
- [Source/AssetRipper.Export/Configuration/ExportSettings.cs:1-20]()

## Image and Texture Export Formats

The texture export system centers around `TextureConverter` and specialized exporters like `TextureAssetExporter` and `LightmapTextureAssetExporter`. Unity's internal texture formats are decoded into raw pixel buffers before being encoded into user-selected formats.

### Supported Formats & Data Flow
*   **PNG**: Lossless format supporting alpha channel. Default for most 2D textures.
*   **JPEG**: Lossy format without alpha.
*   **BMP**: Uncompressed bitmap format.
*   **EXR / HDR**: High dynamic range formats used primarily for linear lighting data and lightmaps.
*   **TGA**: Truevision TGA support.

The `ImageExportFormat` configuration globally affects image extraction, while lightmaps can be independently configured via `LightmapTextureExportFormat`.

Sources:
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs:14-60]()
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs:33-92]()
- [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs:11-30]()

## Model, Mesh, and NavMesh Export Formats

For 3D content extraction in primary content mode, AssetRipper utilizes `GlbModelExporter` and `GlbNavMeshExporter` to serialize meshes, hierarchies, and navigation data into **GLB (Binary glTF 2.0)** files via `SharpGLTF`.

### Model Extraction Architecture
```mermaid
flowchart TD
    subgraph "Asset Model Space"
        SceneHierarchyObject["SceneHierarchyObject.cs"]
        PrefabHierarchyObject["PrefabHierarchyObject.cs"]
        INavMeshData["INavMeshData.cs"]
    end

    subgraph "Exporter Space"
        GlbModelExporter["GlbModelExporter.cs"]
        GlbNavMeshExporter["GlbNavMeshExporter.cs"]
        GlbSubMeshBuilder["GlbSubMeshBuilder.cs"]
        GlbWriter["GlbWriter.cs"]
    end

    SceneHierarchyObject -->|"TryCreateCollection"| GlbModelExporter
    PrefabHierarchyObject -->|"TryCreateCollection"| GlbModelExporter
    INavMeshData -->|"TryCreateCollection"| GlbNavMeshExporter
    GlbModelExporter --> GlbSubMeshBuilder
    GlbNavMeshExporter --> GlbSubMeshBuilder
    GlbSubMeshBuilder --> GlbWriter
    GlbWriter --> File["GLB File Output"]
```

Sources:
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbModelExporter.cs:9-46]()
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbNavMeshExporter.cs:17-83]()
- [Source/AssetRipper.Export.Modules.Models/GlbSubMeshBuilder.cs:16-105]()

### Format Details:
*   **GLB (glTF Binary)**: Preferred format for primary 3D content. Encapsulates geometry, vertex attributes (positions, normals, tangents, colors, UVs), sub-meshes via `GlbSubMeshBuilder`, and skinning joints [Source/AssetRipper.Export.PrimaryContent/Models/GlbModelExporter.cs:32-45](), [Source/AssetRipper.Export.Modules.Models/GlbSubMeshBuilder.cs:16-105]().
*   **NavMesh GLB**: `INavMeshData` height meshes are converted into triangle primitives and written as standalone GLB files using `GlbNavMeshExporter` [Source/AssetRipper.Export.PrimaryContent/Models/GlbNavMeshExporter.cs:17-47]().
*   **YAML**: Native Unity `.asset` / `.mesh` format used when exporting full projects to preserve editor compatibility.

Sources:
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbModelExporter.cs:9-46]()
- [Source/AssetRipper.Export.PrimaryContent/Models/GlbNavMeshExporter.cs:17-83]()
- [Source/AssetRipper.Export.Modules.Models/GlbSubMeshBuilder.cs:16-105]()

## Shader Export Formats

Shader export is handled by `ShaderExporterBase` implementations, controlled via `ShaderExportMode`.

*   **Dummy (`DummyShaderTextExporter`)**: Generates valid ShaderLab code with properties and fallbacks intact, replacing complex or uninterpretable shader program bodies with a standard surface/fragment shader template (`FallbackDummyShader`). This prevents material-to-shader link breakage in reconstructed projects [Source/AssetRipper.Export.UnityProjects/Shaders/DummyShaderTextExporter.cs:10-99]().
*   **YAML**: Serializes the `Shader` asset directly into YAML format.
*   **Disassembly**: Experimental exporter outputting low-level shader disassembly.

Sources:
- [Source/AssetRipper.Export.UnityProjects/Shaders/DummyShaderTextExporter.cs:10-99]()

## Audio Export Formats

Audio export is managed by `AudioClipExporter` and `AudioClipDecoder`. Raw audio data extracted from Unity assets or FMOD Sound Banks (`FSB5`) is processed into standard audio containers [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-49](), [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:10-111]().

*   **Default**: Extracts audio in its embedded native format (WAV, Ogg Vorbis, etc.) [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:28-34]().
*   **PreferWav (`AudioClipExportCollection`)**: Automatically decodes FSB containers or transcodes Ogg streams into standard WAV format if requested [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:34-41](), [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs:30-44]().
*   **Raw (FSB)**: Exports raw FMOD sound banks without decoding.

Sources:
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-55]()
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:10-111]()
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs:8-50]()

## Script Export Formats and Miscellaneous Binary Assets

Scripts are handled via `ScriptExportMode`, offering decompilation (CIL to C# via a decompiler) or direct assembly DLL export. For miscellaneous binary assets like `TextAsset`, `Font`, `VideoClip`, and `MovieTexture`, `BinaryAssetContentExtractor` and `TextAssetExportCollection` manage raw byte extraction and extension resolution [Source/AssetRipper.Export.PrimaryContent/BinaryAssetContentExtractor.cs:10-128](), [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs:9-84]().

*   **TextAsset**: `TextAssetExportCollection` inspects text contents to detect JSON, plain text, or fallback binary (`.bytes`), while preventing dangerous file extensions (such as `.cs`, `.dll`, `.exe`) [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs:9-74]().
*   **Font / Video**: Extracts embedded font binary data (`.ttf`, `.otf`) and video clips directly from serialized streams [Source/AssetRipper.Export.PrimaryContent/BinaryAssetContentExtractor.cs:69-127]().

Sources:
- [Source/AssetRipper.Export.PrimaryContent/BinaryAssetContentExtractor.cs:10-128]()
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs:9-84]()

## Bundled Assets Export Modes

When processing AssetBundles, `BundledAssetsExportMode` controls output directory structure:
1.  **Direct Export**: Bundled assets are exported flatly without bundle-based grouping directories.
2.  **Group By Asset Type**: Assets are categorized into standard type-based directories.
3.  **Group By Bundle Name**: Assets are organized into subfolders matching their originating `AssetBundle` manifest name.

Sources:
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:75]()

---

# Page: Special Asset Processors

# Special Asset Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs)
- [Source/AssetRipper.Processing/MainAssetProcessor.cs](Source/AssetRipper.Processing/MainAssetProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs)

</details>



## Purpose and Scope

This page provides an overview of AssetRipper's special asset processors, which handle complex asset types requiring reconstruction or semantic transformation rather than simple format conversion. These processors implement the `IAssetProcessor` interface and operate during the processing phase of the Import → Process → Export pipeline.

For information about the overall processing system architecture, see [Processing System](#2.3). For configuration options that control processor behavior, see [Processing Settings](#5.2). For deep technical details on specific processor implementations, see the child pages under this section:
- [Animation Processing](#4.4.1)
- [Lighting Data Processing](#4.4.2)
- [Script and Assembly Processing](#4.4.3)
- [Texture Processing](#4.4.4)
- [Audio Processing](#4.4.5)

---

## IAssetProcessor Interface

All special asset processors implement the `IAssetProcessor` interface, which defines a single processing method:

```csharp
void Process(GameData gameData)
```

This method receives the entire `GameData` object, granting access to all loaded assets, collections, and the assembly manager. Processors execute sequentially in a predefined order during the processing phase as orchestrated by the export handler.

Sources: [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-33](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-34](), [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs:19-22]()

---

## Processor Categories

Special asset processors fall into two primary categories based on their transformation approach:

### Reconstruction Processors

These processors **create new assets** from serialized constant data embedded in existing assets. Unity stores complex runtime data structures in compact, optimized formats that must be expanded back into editor-friendly representations.

| Processor | Input Asset | Output Asset | Purpose |
|-----------|-------------|--------------|---------|
| `AnimatorController` Logic | `IStateMachineConstant` | `IAnimatorStateMachine`, `IAnimatorState` | Reconstructs state machines from constant data via `AnimatorStateMachineContext` [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153]() |
| `AudioMixerProcessor` | `IAudioMixerConstant` | `IAudioMixerEffectController` | Rebuilds audio mixer hierarchies with groups and effects [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:115-121]() |
| `LightingDataProcessor` | `ILightmapSettings` | `ILightingDataAsset` | Generates lighting data assets for scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:78-80]() |

Sources: [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:64-72](), [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:56-71](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:43-110]()

### Format and Data Conversion Processors

These processors **modify existing assets** to restore editor-only fields or convert runtime binary data into standard formats (like textures or animation curves).

| Processor | Target Assets | Transformation |
|-----------|---------------|----------------|
| `SceneDefinitionProcessor` | `IBuildSettings`, `IAssetBundle` | Creates `SceneDefinition` objects to map collections to scene paths [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs:110-126]() |
| `AnimationClipConverter` | `IAnimationClip` | Converts `StreamedClip` and `DenseClip` data into editor curves [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:53-76]() |
| `TextureConverter` | `ITexture2D`, `ITexture3D` | Decodes compressed hardware formats (DXT, ASTC, etc.) to `DirectBitmap` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:33-49]() |

Sources: [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs:21-52](), [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:47-51](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:183-207]()

---

## Reconstruction Architecture

### System to Code Entity Mapping

The following diagram bridges high-level reconstruction and conversion concepts to specific code entities within the codebase.

```mermaid
graph TB
    subgraph "Natural Language: Input"
        ConstantData["RuntimeConstants"]
        BinaryTexture["CompressedTextureData"]
        StreamedClip["StreamedAnimationFrames"]
    end
    
    subgraph "Code Entity Space: Processors"
        AnimatorContext["AnimatorStateMachineContext"]
        TexConv["TextureConverter"]
        AnimClipConv["AnimationClipConverter"]
        LightingProc["LightingDataProcessor"]
    end
    
    subgraph "Code Entity Space: Logic & Helpers"
        StateContext["AnimatorStateContext"]
        CustomCurveRes["CustomCurveResolver"]
        DirectBit["DirectBitmap"]
        AudioDecoder["AudioClipDecoder"]
    end
    
    subgraph "Natural Language: Output Assets"
        States["AnimatorStateMachines"]
        DecodedTex["RGBABitmaps"]
        Curves["AnimationCurves"]
        LightAsset["LightingDataAsset"]
    end
    
    ConstantData --> AnimatorContext
    BinaryTexture --> TexConv
    StreamedClip --> AnimClipConv
    
    AnimatorContext --> StateContext
    TexConv --> DirectBit
    AnimClipConv --> CustomCurveRes
    
    StateContext --> States
    DirectBit --> DecodedTex
    CustomCurveRes --> Curves
    LightingProc --> LightAsset
```

**Reconstruction Flow:**
1. Processors create `ProcessedAssetCollection` instances via `gameData.AddNewProcessedCollection()` to hold generated assets [Source/AssetRipper.Processing/LightingDataProcessor.cs:37]().
2. `AnimatorStateMachineContext` parses `IStateMachineConstant` to build `IAnimatorStateMachine` hierarchies and transitions [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153]().
3. `AnimationClipConverter` iterates through `StreamedFrame` data, using `StreamedCurveKey` to calculate slopes for animation curves [Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs:25-52]().
4. `CustomCurveResolver` uses CRC-based lookups to map attribute IDs back to property names (e.g., `m_Materials`, `blendShape.`, `m_Sprite`) [Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs:37-140]().

Sources: [Source/AssetRipper.Processing/LightingDataProcessor.cs:37](), [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:103-182](), [Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs:24-35]()

---

## Key Processing Patterns

### ProcessedAssetCollection Creation

Processors isolate generated assets from original imports to ensure proper management during export.

```csharp
ProcessedAssetCollection processedCollection = gameData.AddNewProcessedCollection("Generated Audio Mixer Effects");
```

Sources: [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:36](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:37]()

### Constant Data Expansion

Unity assets often store optimized runtime data that must be expanded.

| Constant Type | Expanded Type | Implementation |
|---------------|---------------|----------------|
| `IStateMachineConstant` | `IAnimatorStateMachine` | `AnimatorStateMachineContext.Process` [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77]() |
| `EffectConstant` | `IAudioMixerEffectController` | `AudioMixerProcessor.ProcessAudioMixerEffects` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:115-121]() |
| `StreamedClip` | `FloatCurve` | `AnimationClipConverter.ProcessStreams` [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:61-62]() |

Sources: [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153](), [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:103-186](), [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:61-62]()

---

## Scene and Lighting Association

The `LightingDataProcessor` and `SceneDefinitionProcessor` work together to reconstruct scene-specific metadata.

```mermaid
graph LR
    subgraph "Scene Discovery"
        SceneDefProc["SceneDefinitionProcessor"]
        BuildSettings["IBuildSettings"]
    end
    
    subgraph "Lighting Reconstruction"
        LightProc["LightingDataProcessor"]
        LightSettings["ILightmapSettings"]
    end
    
    BuildSettings -- "ExtractPaths" --> SceneDefProc
    SceneDefProc -- "Defines" --> Scene["SceneDefinition"]
    LightSettings -- "AssociatedWith" --> Scene
    LightProc -- "Generates" --> LightingAsset["ILightingDataAsset"]
    LightingAsset -- "LinksTo" --> Scene
```

Sources: [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs:21-61](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:43-110]()

---

## Detailed Child Pages

For deep technical details on each processor, refer to the following child pages:
- [Animation Processing](#4.4.1) — AnimatorController reconstruction, VirtualAnimationFactory, AnimatorStateMachineContext, AnimationClipConverter, blend trees, transitions.
- [Lighting Data Processing](#4.4.2) — LightingDataAsset generation, lightmap reconstruction, light probes, renderer data collection, EnlightenData via LightingDataProcessor.
- [Script and Assembly Processing](#4.4.3) — MonoBehaviour deserialization with UnloadedStructure, script export modes, Mono vs IL2Cpp, FieldSerializer rules, assembly transformation processors.
- [Texture Processing](#4.4.4) — TextureConverter, format support, CrunchHandler, SwitchSwizzle, DirectBitmap export, terrain heatmap generation, importer generation.
- [Audio Processing](#4.4.5) — AudioMixer reconstruction, group/effect/snapshot generation, audio formats (FSB, WAV, OGG), AudioMixerProcessor, AudioClipDecoder.

---

# Page: Animation Processing

# Animation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.CurveData.cs](Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.CurveData.cs)
- [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs](Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs)
- [Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs](Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs)
- [Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs](Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs)
- [Source/AssetRipper.Processing/AnimationClips/Editor/StreamedFrame.cs](Source/AssetRipper.Processing/AnimationClips/Editor/StreamedFrame.cs)
- [Source/AssetRipper.Processing/AnimationClips/PathChecksumCache.cs](Source/AssetRipper.Processing/AnimationClips/PathChecksumCache.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateContext.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateContext.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/BidirectionalDictionary.cs](Source/AssetRipper.Processing/AnimatorControllers/BidirectionalDictionary.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs](Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimationCurveExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimationCurveExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorControllerExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorControllerExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorStateMachineExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorStateMachineExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AudioClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AudioClipExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/BlendTreeExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/BlendTreeExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/BlendTreeNodeConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/BlendTreeNodeConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/ControllerConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/ControllerConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/BindingCustomType.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/BindingCustomType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/TransformType.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/TransformType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Float.cs](Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Float.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Quaternionf.cs](Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Quaternionf.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Vector3f.cs](Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Vector3f.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StreamedClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StreamedClipExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TransitionConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TransitionConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Vector3CurveExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Vector3CurveExtensions.cs)

</details>



## Purpose and Scope

Animation processing in AssetRipper is responsible for reconstructing high-level, editor-compatible animation assets—such as `AnimatorController` hierarchies, `AnimatorStateMachine`, `BlendTree`, and keyframed `AnimationClip` objects—from optimized, flat runtime structures like `ControllerConstant`, `StateMachineConstant`, and `StreamedClip`. 

This processing occurs primarily within the `AssetRipper.Processing.AnimatorControllers` and `AssetRipper.Processing.AnimationClips` namespaces, orchestrated by `AnimatorControllerProcessor` and `AnimationClipConverter`.

Sources: `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs:20-88]()`, `[Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:38-76]()`

---

## AnimatorController Reconstruction Pipeline

The `AnimatorControllerProcessor` implements `IAssetProcessor` to fetch release-mode `IAnimatorController` assets from game bundles and rebuild their editor hierarchies. It delegates state machine generation to `VirtualAnimationFactory` and `AnimatorStateMachineContext`.

**Diagram: Controller Reconstruction Code Entity Flow**
```mermaid
graph TD
    ACP["AnimatorControllerProcessor.Process()"] --> VAF["VirtualAnimationFactory.CreateRootAnimatorStateMachine()"]
    VAF --> ASMC["AnimatorStateMachineContext.Process()"]
    ASMC --> SSC["StateContext.Process()"]
    ACP --> IP["InitializeParameter()"]
    ACP --> IL["InitializeLayer()"]
    IP --> IAC["IAnimatorController"]
    IL --> IAC
    ASMC --> IAC
```
Sources: `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs:20-117]()`, `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:162-167]()`, `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153]()`

---

## VirtualAnimationFactory Asset Creation

`VirtualAnimationFactory` provides static factory routines to construct virtual animator assets inside a `ProcessedAssetCollection`.

### Key Factory Methods

| Method | Return Type | Role / Implementation |
| :--- | :--- | :--- |
| `CreateRootAnimatorStateMachine` | `IAnimatorStateMachine` | Instantiates and runs `AnimatorStateMachineContext` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:162-167]()`. |
| `CreateStateMachine` | `IAnimatorStateMachine` | Creates an individual state machine asset with `HideFlags.HideInHierarchy` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:169-172]()`. |
| `CreateBlendTree` | `IBlendTree` | Reconstructs blend trees and child parameters from `IBlendTreeNodeConstant` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:79-116]()`. |
| `CreateMotion` | `IMotion` | Resolves node bindings to either a sub-blend tree or an `AnimationClip` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:33-77]()`. |

Sources: `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:25-172]()`

---

## Blend Tree Reconstruction

Blend tree structures are unpacked recursively by inspecting `IBlendTreeNodeConstant` node arrays. Leaf nodes link to animation clips via index mappings, while internal nodes define blending types (1D, 2D, Direct) and parameters.

**Diagram: Blend Tree Node Resolution**
```mermaid
graph TD
    CM["VirtualAnimationFactory.CreateMotion()"] --> BT{"node.IsBlendTree()?"}
    BT -->|Yes| CBT["VirtualAnimationFactory.CreateBlendTree()"]
    BT -->|No| IDX["Resolve clipIndex via LeafInfoArray"]
    IDX --> AC["controller.AnimationClipsP[clipIndex]"]
    CBT --> ANC["AddAndInitializeNewChild()"]
    ANC --> CM
```
Sources: `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:33-157]()`, `[Source/AssetRipper.SourceGenerated.Extensions/BlendTreeNodeConstantExtensions.cs:9-64]()`

---

## AnimationClip Conversion & Path Checksum Recovery

`AnimationClipConverter` unpacks optimized storage formats (`StreamedClip`, `DenseClip`, `ConstantClip`) into standard animation curves. `CustomCurveResolver` resolves attribute names for custom curves such as blend shapes, materials, and sprite renderers.

**Diagram: Animation Processing Code Entity Architecture**
```mermaid
graph TD
    ACC["AnimationClipConverter.ProcessInner()"] --> ISC["GenerateFramesFromStreamedClip()"]
    ACC --> PDC["ProcessDenses()"]
    ACC --> PCC["ProcessConstant()"]
    ISC --> SRK["StreamedCurveKey.CalculateSlopes()"]
    ACC --> CCR["CustomCurveResolver.ToAttributeName()"]
    ACC --> PCCACHE["PathChecksumCache.Add()"]
```
Sources: `[Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:53-76]()`, `[Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs:37-130]()`, `[Source/AssetRipper.Processing/AnimationClips/PathChecksumCache.cs:118-129]()`

### Slope and Curve Calculations
For `StreamedClip` instances, `StreamedCurveKey.CalculateSlopes` evaluates cubic Bezier coefficients across keyframe intervals to reconstitute tangents, handling special cases like negative infinity slopes on newer Unity versions (`[Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs:52-52]()`).

Sources: `[Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs:25-52]()`, `[Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs:52-52]()`

---

## AnimatorStateMachineContext and Transitions

`AnimatorStateMachineContext` manages state machine topology resolution, resolving flat constant arrays into nested editor state machines, especially for Unity 5+ layouts using FullPath identifiers. Transition properties are evaluated via extension methods like `TransitionConstantExtensions`.

| Phase | Action | Purpose |
| :--- | :--- | :--- |
| Initialization | `StateContext.Process()` | Unpacks state constants and behaviors. |
| Topology | `AssignStateMachineNames()` | Resolves parent-child relationships and FullPaths. |
| Fallbacks | `LocateUnknownStateMachines...()` | Infers parentage via entry/exit transition links. |
| Finalization | `AssignChildStateMachines()` | Establishes state machine transitions and default states. |

Sources: `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153]()`, `[Source/AssetRipper.SourceGenerated.Extensions/TransitionConstantExtensions.cs:9-63]()`

---

# Page: Lighting Data Processing

# Lighting Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs)
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs](Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs)
- [Source/AssetRipper.Processing/LightingDataProcessor.cs](Source/AssetRipper.Processing/LightingDataProcessor.cs)
- [Source/AssetRipper.Processing/OriginalPathHelper.cs](Source/AssetRipper.Processing/OriginalPathHelper.cs)
- [Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs](Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs)
- [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs](Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs)

</details>



This page documents the `LightingDataProcessor` system, which reconstructs Unity's baked lighting data from extracted game assets. This processor generates `ILightingDataAsset` objects that contain lightmaps, light probes, and renderer lightmap data for scenes with baked lighting.

For information about other asset reconstruction systems, see [Animation Processing](4.4.1), [Script and Assembly Processing](4.4.3), [Texture Processing](4.4.4), and [Audio Processing](4.4.5). For general processing pipeline information, see [2.3 Processing System]().

## Overview

The lighting data processor operates on a scene-by-scene basis, identifying scenes that contain baked lighting information and reconstructing the associated `ILightingDataAsset` objects. Unlike simpler asset types that can be directly exported, lighting data must be synthesized from multiple sources scattered throughout the scene:

- `ILightmapSettings`: Contains lightmap texture references and configuration [Source/AssetRipper.Processing/LightingDataProcessor.cs:46-50]().
- `IRenderSettings`: Contains ambient probe data and skybox reflections [Source/AssetRipper.Processing/LightingDataProcessor.cs:52-57]().
- `IRenderer` and `ITerrain` components: Contain lightmap UV coordinates and indices [Source/AssetRipper.Processing/LightingDataProcessor.cs:99-104]().
- `ILight` components: Contain baking output metadata [Source/AssetRipper.Processing/LightingDataProcessor.cs:105-107]().

The processor creates new `ILightingDataAsset` objects in a `ProcessedAssetCollection` and populates them with aggregated data from these sources [Source/AssetRipper.Processing/LightingDataProcessor.cs:37-38]().

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:1-110]()`

## Processing Architecture

### System Flow Diagram
This diagram illustrates the data flow from scene components into the generated `ILightingDataAsset`, linking natural language concepts to concrete code entities in `LightingDataProcessor`.

```mermaid
graph TB
    subgraph Input["SceneAssets"]
        LightmapSettings["ILightmapSettings<br/>(ClassID 157)"]
        RenderSettings["IRenderSettings<br/>(ClassID 104)"]
        SceneRenderers["IRendererComponents<br/>(ClassID 25)"]
        SceneTerrains["ITerrainComponents<br/>(ClassID 218)"]
        SceneLights["ILightComponents<br/>(ClassID 108)"]
    end
    
    subgraph Processor["LightingDataProcessor"]
        Process["Process(GameData gameData)<br/>LightingDataProcessor.cs"]
        CreateLDA["CreateLightingDataAsset()<br/>ProcessedAssetCollection"]
        SetEnlightenMapping["SetEnlightenSceneMapping()"]
        SetAmbient["SetBakedAmbientProbes()"]
        AddSkybox["AddSkyboxReflection()"]
        SetLightmaps["SetLightmaps()"]
        AddRenderer["AddRenderer(ILightingDataAsset, IRenderer)"]
        AddTerrain["AddTerrain(ILightingDataAsset, ITerrain)"]
        AddLight["AddLight(ILightingDataAsset, ILight)"]
        CreateEnlighten["CreateEnlightenData(UnityVersion)"]
    end
    
    subgraph Output["GeneratedAssets"]
        LightingDataAsset["ILightingDataAsset<br/>(ClassID 1120)"]
        ProcessedCollection["ProcessedAssetCollection<br/>Generated Lighting Data Assets"]
        SceneAsset["ISceneAsset<br/>(ClassID 1032)"]
    end
    
    Process --> CreateLDA
    LightmapSettings --> Process
    RenderSettings --> Process
    
    CreateLDA --> LightingDataAsset
    LightingDataAsset --> ProcessedCollection
    
    SetEnlightenMapping --> LightingDataAsset
    SetAmbient --> LightingDataAsset
    AddSkybox --> LightingDataAsset
    SetLightmaps --> LightingDataAsset
    CreateEnlighten --> LightingDataAsset
    
    SceneRenderers --> AddRenderer
    SceneTerrains --> AddTerrain
    SceneLights --> AddLight
    
    AddRenderer --> LightingDataAsset
    AddTerrain --> LightingDataAsset
    AddLight --> LightingDataAsset
    
    LightingDataAsset --> SceneAsset
```

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:34-128](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:130-201]()`

## Core Components

### LightingDataProcessor Class

The `LightingDataProcessor` implements the `IAssetProcessor` interface and serves as the main orchestrator for lighting data reconstruction [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-34](). It processes all scenes in the game data sequentially and in parallel where appropriate.

| Component | Type | Purpose |
|-----------|------|---------|
| `Process(GameData)` | Method | Main entry point that iterates through all scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:34-110](). |
| `lightmapSettingsDictionary` | `Dictionary<ILightmapSettings, SceneDefinition>` | Maps lightmap settings to their parent scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:39](). |
| `lightProbeDictionary` | `Dictionary<ILightProbes, SceneDefinition?>` | Tracks light probe sharing between scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:40](). |
| `lightingSettingsDictionary` | `Dictionary<ILightingSettings, SceneDefinition?>` | Tracks lighting settings sharing between scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:41](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:27-128]()`

### Asset Types

The processor interacts with multiple Unity asset types defined in source generation:

| Asset Type | ClassID | Role |
|------------|---------|------|
| `ILightmapSettings` | 157 | Container for lightmap configuration and texture references [Source/AssetRipper.Processing/LightingDataProcessor.cs:13](). |
| `IRenderSettings` | 104 | Contains ambient lighting and skybox data [Source/AssetRipper.Processing/LightingDataProcessor.cs:11](). |
| `ILightingDataAsset` | 1120 | Output asset containing all baked lighting data [Source/AssetRipper.Processing/LightingDataProcessor.cs:12](). |
| `IRenderer` | 25 | Provides lightmap UV coordinates and indices [Source/AssetRipper.Processing/LightingDataProcessor.cs:15](). |
| `ITerrain` | 218 | Provides terrain-specific lightmap data [Source/AssetRipper.Processing/LightingDataProcessor.cs:14](). |
| `ILight` | 108 | Provides light baking metadata [Source/AssetRipper.Processing/LightingDataProcessor.cs:11](). |
| `ILightProbes` | 258 | Contains light probe positions and coefficients [Source/AssetRipper.Processing/LightingDataProcessor.cs:16](). |
| `ILightingSettings` | 850595691 | Contains lighting workflow settings [Source/AssetRipper.Processing/LightingDataProcessor.cs:19](). |
| `ISceneAsset` | 1032 | Reference to the parent scene [Source/AssetRipper.Processing/LightingDataProcessor.cs:8](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:8-23]()`

## Processing Pipeline

### Sequence of Operations
The following sequence diagram details the invocation flow within `LightingDataProcessor.Process`.

```mermaid
sequenceDiagram
    participant GD as GameData
    participant LP as LightingDataProcessor
    participant PC as ProcessedAssetCollection
    participant Scene as SceneDefinition
    participant LDA as ILightingDataAsset
    
    GD->>LP: Process(GameData gameData)
    
    loop For each scene in gameBundle.Scenes
        LP->>Scene: Get ILightmapSettings
        alt Scene has lightmap settings
            LP->>Scene: Get IRenderSettings
            LP->>PC: CreateLightingDataAsset()
            PC-->>LDA: New ILightingDataAsset
            
            LP->>LDA: Set LightmapsMode
            LP->>LDA: CreateEnlightenData()
            LP->>LDA: SetEnlightenSceneMapping()
            LP->>LDA: SetBakedAmbientProbes()
            LP->>LDA: AddSkyboxReflection()
            LP->>LDA: SetLightmaps()
            LP->>LDA: SetScene()
            LP->>LDA: SetLightProbes()
            LP->>LDA: SetEnlightenDataVersion()
            
            loop For each renderer in scene.Assets
                LP->>LDA: AddRenderer(lightingDataAsset, renderer)
            end
            
            loop For each terrain in scene.Assets
                LP->>LDA: AddTerrain(lightingDataAsset, terrain)
            end
            
            loop For each light in scene.Assets
                LP->>LDA: AddLight(lightingDataAsset, light)
            end
        end
    end
```

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:34-128]()`

### Scene Identification

The processor identifies all scenes containing baked lighting by searching for `ILightmapSettings` assets within `gameData.GameBundle.Scenes` [Source/AssetRipper.Processing/LightingDataProcessor.cs:43-46](). Only scenes can contain these assets, as established during asset collection structuring.

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:43-57]()`

### Asset Creation and Data Population

For each valid scene, the processor creates a new `ILightingDataAsset` in a `ProcessedAssetCollection` named "Generated Lighting Data Assets" [Source/AssetRipper.Processing/LightingDataProcessor.cs:37-38]().

| Step | Method | Data Source | Purpose |
|------|--------|-------------|---------|
| 1 | `LightmapsMode` assignment | `ILightmapSettings.LightmapsMode` | Sets directional/non-directional mode [Source/AssetRipper.Processing/LightingDataProcessor.cs:84](). |
| 2 | `CreateEnlightenData()` | Synthetic | Generates empty Enlighten bundle data [Source/AssetRipper.Processing/LightingDataProcessor.cs:85](). |
| 3 | `SetEnlightenSceneMapping()` | `ILightmapSettings.EnlightenSceneMapping` | Maps renderers to Enlighten systems [Source/AssetRipper.Processing/LightingDataProcessor.cs:87](). |
| 4 | `SetBakedAmbientProbes()` | `IRenderSettings.AmbientProbe*` | Sets global ambient lighting [Source/AssetRipper.Processing/LightingDataProcessor.cs:88](). |
| 5 | `AddSkyboxReflection()` | `IRenderSettings.GeneratedSkyboxReflection` | Adds skybox cubemap reference [Source/AssetRipper.Processing/LightingDataProcessor.cs:89](). |
| 6 | `SetLightmaps()` | `ILightmapSettings.Lightmaps` | Copies lightmap texture references [Source/AssetRipper.Processing/LightingDataProcessor.cs:90](). |
| 7 | `SetScene()` | `SceneDefinition` | Creates scene asset reference [Source/AssetRipper.Processing/LightingDataProcessor.cs:91](). |
| 8 | `SetLightProbes()` | `ILightmapSettings.LightProbes` | Links light probe data [Source/AssetRipper.Processing/LightingDataProcessor.cs:92](). |
| 9 | `SetEnlightenDataVersion()` | Constant | Sets version to `112` [Source/AssetRipper.Processing/LightingDataProcessor.cs:93](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:78-94]()`

## Renderer and Terrain Data Collection

### Renderer Processing

The processor extracts lightmap indices and UV coordinates from `IRenderer` components via `AddRenderer` [Source/AssetRipper.Processing/LightingDataProcessor.cs:130-156](). The lightmap index is retrieved using `renderer.GetLightmapIndex()` [Source/AssetRipper.Processing/LightingDataProcessor.cs:133]().

**Important Note:** The `LightmapIndexDynamic` field is explicitly set to `ushort.MaxValue` (`-1`) because non-negative dynamic indices have been observed to cause Unity Editor crashes [Source/AssetRipper.Processing/LightingDataProcessor.cs:146-147]().

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:130-156]()`

### Terrain Processing

Terrain components follow a similar pattern in `AddTerrain` but include additional terrain-specific UV data [Source/AssetRipper.Processing/LightingDataProcessor.cs:158-186]().

| Field | Source | Purpose |
|-------|--------|---------|
| `LightmapIndex` | `ITerrain.LightmapIndex` | Index into lightmap array [Source/AssetRipper.Processing/LightingDataProcessor.cs:169](). |
| `LightmapST` | `ITerrain.LightmapTilingOffset` | UV tiling and offset [Source/AssetRipper.Processing/LightingDataProcessor.cs:175](). |
| `TerrainDynamicUVST` | `ITerrain.DynamicUVST` | Terrain-specific UV data [Source/AssetRipper.Processing/LightingDataProcessor.cs:176](). |
| `TerrainChunkDynamicUVST` | `ITerrain.ChunkDynamicUVST` | Per-chunk UV data [Source/AssetRipper.Processing/LightingDataProcessor.cs:177](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:158-186]()`

## EnlightenData Generation

Unity's Enlighten middleware stores precomputed data in a proprietary format. Since this data is not easily reconstructed from binary raw streams, AssetRipper generates a synthetic, empty bundle file structure [Source/AssetRipper.Processing/LightingDataProcessor.cs:85]().

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:85]()`

## Editor Format Conversion

During processing, lighting-related assets are updated by editor processors and extension methods to include fields expected by the Unity Editor that are missing from compiled release builds.

- `ILightingSettings` are populated with default baking parameters using `ConvertToEditorFormat()` [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs:85-143]().
- `ILightmapEditorSettings` are reset to defaults to ensure project compatibility [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs:13-83]().
- `ILightmapSettings` get their `GIWorkflowMode` configured properly [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs:8-19]().

Sources: `[Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs:13-143](), [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs:8-19]()`

---

# Page: Script and Assembly Processing

# Script and Assembly Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.Recompiler/AssetRipper.AssemblyDumper.Recompiler.csproj](Source/AssetRipper.AssemblyDumper.Recompiler/AssetRipper.AssemblyDumper.Recompiler.csproj)
- [Source/AssetRipper.Assets/Collections/AssetCollection.cs](Source/AssetRipper.Assets/Collections/AssetCollection.cs)
- [Source/AssetRipper.Assets/Collections/ProcessedAssetCollection.cs](Source/AssetRipper.Assets/Collections/ProcessedAssetCollection.cs)
- [Source/AssetRipper.Assets/Collections/SerializedAssetCollection.cs](Source/AssetRipper.Assets/Collections/SerializedAssetCollection.cs)
- [Source/AssetRipper.Assets/Collections/VirtualAssetCollection.cs](Source/AssetRipper.Assets/Collections/VirtualAssetCollection.cs)
- [Source/AssetRipper.Assets/IDeepCloneable.cs](Source/AssetRipper.Assets/IDeepCloneable.cs)
- [Source/AssetRipper.Assets/NullObject.cs](Source/AssetRipper.Assets/NullObject.cs)
- [Source/AssetRipper.Assets/Traversal/AssetWalker.cs](Source/AssetRipper.Assets/Traversal/AssetWalker.cs)
- [Source/AssetRipper.Export.PrimaryContent/EmptyExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/EmptyExportCollection.cs)
- [Source/AssetRipper.Export.PrimaryContent/Scripts/ProjectFileWriter.cs](Source/AssetRipper.Export.PrimaryContent/Scripts/ProjectFileWriter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsFactory.cs](Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsFactory.cs)
- [Source/AssetRipper.Export.UnityProjects/EngineAssets/PredefinedAssetCache.cs](Source/AssetRipper.Export.UnityProjects/EngineAssets/PredefinedAssetCache.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectGroupExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectGroupExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/ProjectAssetContainer.cs](Source/AssetRipper.Export.UnityProjects/ProjectAssetContainer.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyData.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyData.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataFile.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataFile.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataSerializerContext.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataSerializerContext.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScript.cs](Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScript.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScriptExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScriptExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/MonoScriptInfo.cs](Source/AssetRipper.Export.UnityProjects/Scripts/MonoScriptInfo.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptDecompiler.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptDecompiler.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollectionBase.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollectionBase.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptHashing.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptHashing.cs)
- [Source/AssetRipper.Export.UnityProjects/SingleRedirectExportCollection.cs](Source/AssetRipper.Export.UnityProjects/SingleRedirectExportCollection.cs)
- [Source/AssetRipper.Export/AssetRipper.Export.csproj](Source/AssetRipper.Export/AssetRipper.Export.csproj)
- [Source/AssetRipper.Export/Scripts/ILSpyAssemblyResolver.cs](Source/AssetRipper.Export/Scripts/ILSpyAssemblyResolver.cs)
- [Source/AssetRipper.Export/Scripts/ILSpyWholeProjectDecompiler.cs](Source/AssetRipper.Export/Scripts/ILSpyWholeProjectDecompiler.cs)
- [Source/AssetRipper.Export/Scripts/NullAssemblyReferenceClassifier.cs](Source/AssetRipper.Export/Scripts/NullAssemblyReferenceClassifier.cs)
- [Source/AssetRipper.Export/Scripts/NullProjectFileWriter.cs](Source/AssetRipper.Export/Scripts/NullProjectFileWriter.cs)
- [Source/AssetRipper.Import/Structure/Assembly/MonoScriptExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/MonoScriptExtensions.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/EndianSpanReaderExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/EndianSpanReaderExtensions.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializablePair.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializablePair.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableValue.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableValue.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs)
- [Source/AssetRipper.Import/Structure/Assembly/TypeTrees/SerializableTreeType.cs](Source/AssetRipper.Import/Structure/Assembly/TypeTrees/SerializableTreeType.cs)
- [Source/AssetRipper.Import/Structure/Assembly/TypeTrees/TypeTreeNodeStruct.cs](Source/AssetRipper.Import/Structure/Assembly/TypeTrees/TypeTreeNodeStruct.cs)
- [Source/AssetRipper.Import/Structure/GameInitializer.EngineResourceInjector.cs](Source/AssetRipper.Import/Structure/GameInitializer.EngineResourceInjector.cs)
- [Source/AssetRipper.Processing/DeletedAssetsInformation.cs](Source/AssetRipper.Processing/DeletedAssetsInformation.cs)
- [Source/AssetRipper.Processing/Scenes/SceneHelpers.cs](Source/AssetRipper.Processing/Scenes/SceneHelpers.cs)
- [Source/AssetRipper.SerializationLogic/MonoType.cs](Source/AssetRipper.SerializationLogic/MonoType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MonoBehaviourExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MonoBehaviourExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MonoScriptExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MonoScriptExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PPtrExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PPtrExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PluginImporterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PluginImporterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/UnityVersionExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/UnityVersionExtensions.cs)
- [Source/AssetRipper.Tests/TpkTests.cs](Source/AssetRipper.Tests/TpkTests.cs)
- [Source/AssetRipper.Tests/TypeTreeNodeStructTests.cs](Source/AssetRipper.Tests/TypeTreeNodeStructTests.cs)
- [Source/AssetRipper.Tools.MonoBehaviourTester/Program.cs](Source/AssetRipper.Tools.MonoBehaviourTester/Program.cs)
- [Source/AssetRipper.Tools.SystemTester/AssetRipper.Tools.SystemTester.csproj](Source/AssetRipper.Tools.SystemTester/AssetRipper.Tools.SystemTester.csproj)

</details>



Script and Assembly Processing in AssetRipper encompasses the complete pipeline for handling Unity scripts and compiled assemblies, from deserialization of `MonoBehaviour` binary data through export as either decompiled source code or native DLL files. This system bridges Unity's asset serialization format with .NET assemblies, handling both Mono and IL2Cpp scripting backends while applying Unity-specific serialization rules via the `FieldSerializer`.

## MonoBehaviour Deserialization Overview

MonoBehaviour assets contain serialized field data that must be matched to their corresponding script type definitions. AssetRipper implements a lazy loading system using `UnloadedStructure` to handle dependencies between MonoBehaviour assets and their referenced `IMonoScript` definitions.

### Diagram: MonoBehaviour Deserialization Pipeline

```mermaid
flowchart TD
    BinaryAsset["IMonoBehaviour Binary Data"]
    ReadBase["Read Base MonoBehaviour Fields<br/>(GameObject, Enabled, Script PPtr)"]
    CheckTypeTree["Type Tree Available?"]
    UseTypeTree["Create SerializableStructure<br/>from SerializableTreeType"]
    CreateUnloaded["Create UnloadedStructure<br/>(lazy loading placeholder)"]
    TryReadStructure["SerializableStructure.TryRead()"]
    Success["MonoBehaviour.Structure = SerializableStructure"]
    Failure["MonoBehaviour.Structure = null"]
    
    BinaryAsset --> ReadBase
    ReadBase --> CheckTypeTree
    CheckTypeTree -->|Yes| UseTypeTree
    CheckTypeTree -->|No| CreateUnloaded
    UseTypeTree --> TryReadStructure
    TryReadStructure -->|Success| Success
    TryReadStructure -->|Failure| Failure
    CreateUnloaded --> Success
```
Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:136-153](), [Source/AssetRipper.Import/Structure/Assembly/TypeTrees/SerializableTreeType.cs:18-36]()

### SerializableStructure Implementation

The `SerializableStructure` class represents the deserialized data of a `MonoBehaviour` or a complex serializable field [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:14-19](). It uses a `SerializableType` to define its layout and an array of `SerializableValue` instances to store the actual field values [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:20-25]().

| Method/Property | Description | Code Reference |
|------|-------------|----------------|
| `Read` | Iterates through fields and reads values from an `EndianSpanReader`. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:32-54]() |
| `Write` | Writes field values to an `AssetWriter`. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:56-66]() |
| `WalkEditor` | Traverses the structure using an `AssetWalker` for YAML export. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:70-97]() |
| `IsAvailable` | Determines if a field should be serialized based on its depth and type. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:119-134]() |

Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:14-215](), [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableValue.cs:15-20]()

## UnloadedStructure: Lazy Loading System

`UnloadedStructure` is a placeholder asset that defers MonoBehaviour structure deserialization until after all assets have been loaded [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:14-17](). This solves the circular dependency problem where MonoBehaviours reference MonoScripts that may not yet be loaded or resolved [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:14-17]().

### Diagram: UnloadedStructure Lifecycle

```mermaid
flowchart LR
    Create["UnloadedStructure Created<br/>in GameAssetFactory"]
    Store["Stores:<br/>- IMonoBehaviour<br/>- IAssemblyManager<br/>- ReadOnlyArraySegment<byte> StructureData"]
    FirstAccess["First Access to Structure<br/>(WalkEditor, WriteEditor, etc.)"]
    LoadStructure["UnloadedStructure.LoadStructure()"]
    ResolveScript["IMonoScript.GetBehaviourType()"]
    CreateSerializable["Create SerializableStructure"]
    TryRead["SerializableStructure.TryRead()"]
    Replace["Replace UnloadedStructure with<br/>SerializableStructure"]
    
    Create --> Store
    Store --> FirstAccess
    FirstAccess --> LoadStructure
    LoadStructure --> ResolveScript
    ResolveScript --> CreateSerializable
    CreateSerializable --> TryRead
    TryRead --> Replace
```
Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:42-87]()

### UnloadedStructure Implementation

The `UnloadedStructure` class implements `IDeepCloneable` and forwards all `UnityAssetBase` operations to the actual structure by calling `LoadStructure()` on demand [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:18-152]().

- `LoadStructure()`: Resolves the behavior type via the `AssemblyManager`, creates a `SerializableStructure`, and attempts to read the binary data using `SerializableStructure.TryRead` [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:66-87]().
- `FetchDependencies()`: Lazily loads the structure to return field-level `PPtr` references [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:119-122]().

Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:18-152]()

## Mono vs IL2Cpp Backend Handling

AssetRipper supports both Unity scripting backends. The `IAssemblyManager` provides the interface for retrieving assembly definitions and streams across both Mono and IL2Cpp compiled environments.

### Diagram: Assembly Management & Script Export Code Space Bridge

```mermaid
flowchart TD
    subgraph "Assembly Management Code Space"
        IManager["IAssemblyManager"]
        MonoMgr["MonoManager"]
    end
    
    subgraph "Export Code Space"
        Exporter["ScriptExporter"]
        Decompiler["ScriptDecompiler"]
        Coll["ScriptExportCollection"]
    end
    
    IManager -->|Resolved By| Exporter
    MonoMgr -.->|Implements| IManager
    Exporter -->|Configures| Decompiler
    Exporter -->|Instantiates| Coll
```
Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-23](), [Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs]()

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-23](), [Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs]()

## FieldSerializer and Unity Serialization Rules

`FieldSerializer` determines which fields in a class are serialized by Unity. It applies version-specific logic to match the target Unity version's behavior via `WillUnitySerialize` [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-43]().

### Serialization Logic Rules
- **Accessibility**: Fields must be public, have `[SerializeField]`, or have `[SerializeReference]` attributes [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:57-63]().
- **Exclusions**: `static`, `const`, `[NonSerialized]`, and `readonly` (`IsInitOnly`) fields are skipped [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:51-54]().
- **Version Boundaries**: 
    - Structs: Supported since Unity 4.5.0 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:12]().
    - Int16/UInt32: Supported since Unity 5.0.0 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:20-21]().
    - Int64: Supported since Unity 2017 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:29]().
    - Generics: Broad support started with Unity 2020 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:33]().
    - Stable Reference IDs: Stable IDs for `[SerializeReference]` introduced in 2021.2.0a19 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:41]().

Sources: [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-116]()

## Script Export Modes

AssetRipper supports multiple export modes for scripts, managed via `ScriptExporter` and `ScriptExportCollection` [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-109]().

| Export Mode | Description | Code Reference |
|-------------|-------------|----------------|
| **Decompiled** | Uses `ScriptDecompiler` to generate `.cs` files via decompilation. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:86-88]() |
| **DLL (Save)** | Writes the compiled assembly DLL directly to the project export. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:96-98]() |
| **Hybrid** | Decompiles predefined assemblies (`Assembly-CSharp`, etc.) while saving others as DLLs. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:90-95]() |
| **Skip** | Used for framework reference assemblies that should not be exported. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:78-81]() |

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:76-100]()

### ScriptDecompiler Configuration
The `ScriptDecompiler` configures decompilation options, language versions, and script content levels, while integrating reference assemblies from `ReferenceAssemblies` [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:15-23](), [Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs:6-59]().

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-109](), [Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs:6-59]()

## Assembly Transformation Processors

During the processing phase, AssetRipper runs specialized processors to repair or prepare assemblies for the Unity Editor [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:13-28]().

| Processor | Role | File Reference |
|-----------|------|----------------|
| **ObfuscationRepairProcessor** | Fixes property/method naming inconsistencies and compiler-generated attributes on speakable types. | [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:16-48]() |
| **UnmanagedConstraintRecoveryProcessor** | Recovers `unmanaged` generic constraints lost during binary processing. | [Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs]() |
| **NullRefReturnProcessor** | Repairs methods that return null references incorrectly. | [Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs]() |
| **MonoExplicitPropertyRepairProcessor** | Fixes explicit property implementation issues in Mono assemblies. | [Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs]() |

Sources: [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:13-48](), [Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs](), [Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs](), [Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs]()

---

# Page: Texture Processing

# Texture Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.Modules.Textures/BmpWriter.cs](Source/AssetRipper.Export.Modules.Textures/BmpWriter.cs)
- [Source/AssetRipper.Export.Modules.Textures/CrunchHandler.cs](Source/AssetRipper.Export.Modules.Textures/CrunchHandler.cs)
- [Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs](Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs)
- [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs](Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs)
- [Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs](Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs)
- [Source/AssetRipper.Export.Modules.Textures/TerrainHeatmap.cs](Source/AssetRipper.Export.Modules.Textures/TerrainHeatmap.cs)
- [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs](Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs](Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs)
- [Source/AssetRipper.Numerics/VectorExtensions.cs](Source/AssetRipper.Numerics/VectorExtensions.cs)
- [Source/AssetRipper.Processing/Textures/SpriteProcessor.ObjectFactory.cs](Source/AssetRipper.Processing/Textures/SpriteProcessor.ObjectFactory.cs)
- [Source/AssetRipper.Processing/Textures/SpriteProcessor.cs](Source/AssetRipper.Processing/Textures/SpriteProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MeshOutlineGenerator.cs](Source/AssetRipper.SourceGenerated.Extensions/MeshOutlineGenerator.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs](Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Texture2DArrayExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Texture2DArrayExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Texture3DExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Texture3DExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TextureImporterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TextureImporterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TierGraphicsSettingsEditorExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TierGraphicsSettingsEditorExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TierSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TierSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TrailModuleExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TrailModuleExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/UVModuleExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/UVModuleExtensions.cs)
- [Source/AssetRipper.Tests/DirectBitmapTests.cs](Source/AssetRipper.Tests/DirectBitmapTests.cs)

</details>



## Purpose and Scope
This document covers AssetRipper's texture processing system (`AssetRipper.Export.Modules.Textures` and related extensions), which handles the conversion of Unity texture assets from their internal binary formats to standard image formats for export. The system supports a wide range of texture formats including compressed formats (DXT, ASTC, ETC, PVRTC, BC, ATC, YUY2), uncompressed formats (RGB, RGBA variants), platform-specific optimizations like Nintendo Switch swizzling (`SwitchSwizzle`), crunched compression handling (`CrunchHandler`), terrain heatmap generation, and generates corresponding metadata via `ImporterFactory`.

## System Architecture

The texture processing system follows a pipeline architecture where textures flow through format detection, decompression, conversion, and export stages.

### Texture Conversion Data Flow
```mermaid
graph TB
    subgraph "Input Layer"
        ITexture2D["ITexture2D"]
        ITexture3D["ITexture3D"]
        ITexture2DArray["ITexture2DArray"]
        ICubemapArray["ICubemapArray"]
        TextureData["Raw Texture Data<br/>GetImageData()"]
    end
    
    subgraph "Format Detection"
        FormatResolver["TextureFormat Detection<br/>Format_C28E / GraphicsFormat"]
        PlatformHandler["Platform-Specific Handling<br/>SwitchSwizzle<br/>Xbox360 Byte Swapping"]
    end
    
    subgraph "Decompression Layer"
        CrunchHandler["CrunchHandler"]
        FormatDecoders["Format-Specific Decoders<br/>ASTC, DXT, ETC, PVRTC<br/>BC, ATC, YUY2"]
        RgbConverter["RgbConverter<br/>Uncompressed Formats"]
    end
    
    subgraph "Bitmap Generation"
        DirectBitmap["DirectBitmap&lt;TColor, TChannel&gt;<br/>In-Memory Representation"]
        PostProcessing["Post-Processing<br/>FlipY(), UnpackNormal()"]
    end
    
    subgraph "Export Layer"
        ImageFormats["Export Formats<br/>PNG, JPEG, BMP<br/>EXR, HDR, TGA"]
    end
    
    ITexture2D --> FormatResolver
    ITexture3D --> FormatResolver
    ITexture2DArray --> FormatResolver
    ICubemapArray --> FormatResolver
    TextureData --> FormatResolver
    FormatResolver --> PlatformHandler
    PlatformHandler --> CrunchHandler
    CrunchHandler --> FormatDecoders
    CrunchHandler --> RgbConverter
    FormatDecoders --> DirectBitmap
    RgbConverter --> DirectBitmap
    DirectBitmap --> PostProcessing
    PostProcessing --> ImageFormats
```
Sources: [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:24-184](), [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:79-113]()

## Core Components

### TextureConverter
The `TextureConverter` class is the central dispatcher for all texture conversion operations. It contains logic to convert various Unity texture interfaces into a `DirectBitmap` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:24-49]().

*   **Entry Points:** `TryConvertToBitmap` overloads for `ITexture2D`, `ITexture3D`, `ITexture2DArray`, and `ICubemapArray` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:33-49]().
*   **Normal Map Handling:** If a texture's lightmap format is `NormalmapDXT5nm`, the system automatically calls `UnpackNormal(bitmap)` to reconstruct the blue channel [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:78-81](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:175-178]().
*   **Coordinate Correction:** Most textures (except Cubemaps) undergo a `FlipY()` operation to align Unity's bottom-left origin with standard top-left image origins [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:169-172]().

Sources: [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:24-184]()

### DirectBitmap System
`DirectBitmap` provides a high-performance, in-memory representation of image data, allowing direct manipulation of pixel buffers.

| Class | Role | Implementation Detail |
| :--- | :--- | :--- |
| `DirectBitmap` | Abstract base | Defines `FlipX`, `FlipY`, `Transpose`, and `SaveAs...` methods [Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs:5-130](). |
| `DirectBitmap<TColor, TChannel>` | Typed implementation | Uses `unmanaged` constraints for `TColor` and `TChannel` to allow `MemoryMarshal.Cast` for zero-copy pixel access and fast encoding [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:11-20](). |
| `EmptyDirectBitmap` | Null object | Returned when conversion fails or data is missing [Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs:3-54](). |

Sources: [Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs:5-130](), [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:11-20](), [Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs:3-54]()

## Format Support Matrix

AssetRipper supports a comprehensive range of texture formats through specialized decoder libraries and extension helpers (`GraphicsFormatExtensions`).

### Compressed Formats
Supported through `AssetRipper.TextureDecoder` and associated decoders:
*   **DXT/BC:** DXT1, DXT3, DXT5, BC4, BC5, BC6H, BC7 [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:13-14]().
*   **ASTC:** All block sizes from 4x4 to 12x12 [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:11]().
*   **ETC:** ETC_RGB4, ETC2_RGB, ETC2_RGBA1, ETC2_RGBA8 [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:15]().
*   **PVRTC:** RGB/RGBA 2bpp and 4bpp [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:16]().
*   **Crunch:** Handled by `CrunchHandler` which parses crunched texture compression wrappers.

### Uncompressed Formats
Handled via `RgbConverter` and mapping functions like `GraphicsFormatExtensions.ToTextureFormat()` with support for various bit depths and channel configurations:
*   **8-bit:** `Alpha8`, `R8` [Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs:20-73](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:186-205]().
*   **16-bit:** `ARGB4444`, `RGB565`, `RGBA4444`, `R16`, `RHalf`, `RG16` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:187-204]().
*   **32-bit:** `RGBA32`, `ARGB32`, `BGRA32_14`, `RG32`, `RGHalf` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:189-206]().
*   **High Dynamic Range:** `RGBAFloat`, `RGB9e5Float`, `ARGBFloat` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:191-203]().

Sources: [Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs:17-116](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:183-202]()

## Platform-Specific Handling

### Nintendo Switch Swizzle
Nintendo Switch textures are often stored in a "swizzled" (blocked) memory layout. The `SwitchSwizzle` class provides the `Unswizzle` function to reorder these bytes into a linear layout [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:41-148]().

*   **Detection:** Activated if the platform is `BuildTarget.Switch` and a `PlatformBlob` of at least 12 bytes is present [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:83-110]().
*   **Implementation:** Iterates through "Gobs" (Groups of Bytes) and reorders them based on the texture's block dimensions and padded dimensions [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:41-98]().
*   **Padding Removal:** After unswizzling, the system crops the data to remove padding added for hardware alignment [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:100-118]().

### Xbox 360 Byte Swapping
For Xbox 360, certain formats (DXT, ARGB4444, RGB565) require 16-bit byte swapping due to big-endian storage requirements [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:135-152]().

Sources: [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:79-113](), [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:41-148]()

## Export and Importer Generation

### ImporterFactory
When exporting to a Unity project, AssetRipper generates a `.meta` file containing a `TextureImporter`. The `ImporterFactory` populates this based on the original asset's properties [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:20-83]().

*   **Max Texture Size:** Calculated by rounding up the largest side to the nearest power of 2, clamped between 2048 and 16384 [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:85-94]().
*   **Texture Type:** Automatically detects `NormalMap` based on `LightmapFormat` [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:123-125]().
*   **Shape:** Detects `TextureCube` for Cubemaps vs `Texture2D` or `Texture2DArray` [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:126-144]().

Sources: [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:18-155]()

### Image Export Formats
`DirectBitmap` supports saving to multiple standard image formats:
*   **PNG:** Uses `FPng` for high-performance encoding when dimensions permit, falling back to `imageWriter` [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:179-209]().
*   **BMP:** Uses `BmpWriter` for fast, uncompressed export [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:132-154]().
*   **EXR:** Uses `ExrWriter` for high-precision HDR data [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:156-159]().
*   **TGA/JPEG/HDR:** Supported via `StbImageWriteSharp` (`imageWriter`) [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:160-217]().

Sources: [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:131-218]()

## Terrain Heatmap Generation
The `TerrainHeatmap` class provides specialized logic for generating heatmaps from terrain data, allowing visualization of heightmap or splatmap distributions for exported terrain textures.

Sources: [Source/AssetRipper.Export.Modules.Textures/TerrainHeatmap.cs]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs](Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs)
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs](Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/AudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/NativeAudioExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/NativeAudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/ShaderExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Shaders/ShaderExportCollection.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs)
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs](Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs)
- [Source/AssetRipper.Processing/LightingDataProcessor.cs](Source/AssetRipper.Processing/LightingDataProcessor.cs)
- [Source/AssetRipper.Processing/OriginalPathHelper.cs](Source/AssetRipper.Processing/OriginalPathHelper.cs)
- [Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs](Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs)
- [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs](Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs)

</details>



## Purpose and Scope

This document covers AssetRipper's audio processing subsystem, which handles two distinct operations: (1) reconstruction of `AudioMixer` assets from serialized constant data during the processing phase via `AudioMixerProcessor`, and (2) decoding and conversion of `AudioClip` assets into standard formats (WAV, OGG, FSB) during the export phase via `AudioClipDecoder` and associated exporter classes.

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-32]()
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:10-17]()

## Audio Processing Pipeline Overview

Audio processing in AssetRipper consists of two independent pipelines that execute at different stages of the extraction workflow.

Title: "Audio Processing Pipeline Architecture"
```mermaid
graph TB
    subgraph "Processing_Phase"
        RawMixer["IAudioMixer"] --> MixerProcessor["AudioMixerProcessor.Process"]
        MixerProcessor --> ReconstructedMixer["IAudioMixer"]
        MixerProcessor --> Groups["IAudioMixerGroupController[]"]
        MixerProcessor --> Effects["IAudioMixerEffectController[]"]
        MixerProcessor --> Snapshots["IAudioMixerSnapshot[]"]
    end
    
    subgraph "Export_Phase"
        RawClip["IAudioClip"] --> ClipDecoder["AudioClipDecoder.TryDecode"]
        ClipDecoder --> DecodedData["byte[] + fileExtension"]
        
        DecodedData --> ClipExporter["AudioClipExporter"]
        ClipExporter --> ClipCollection["AudioClipExportCollection"]
        DecodedData --> PrimaryExtractor["AudioContentExtractor"]
    end
```

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-54]()
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:12-34]()
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-25]()
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs:5-13]()

## AudioMixer Reconstruction

The `AudioMixerProcessor` transforms serialized `AudioMixerConstant` data into editable Unity assets [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-54](). This reconstruction is necessary because Unity stores mixer data in a compact constant format at build time, which must be expanded back into the object graph structure expected by the Unity Editor.

### Reconstruction Architecture

Title: "AudioMixerProcessor Subroutine Flow"
```mermaid
graph TB
    Mixer["IAudioMixer"] --> Constant["IAudioMixerConstant"]
    Constant --> IndexTable["GuidIndexTable"]
    
    Constant --> GroupProcessor["ProcessAudioMixerGroups"]
    Constant --> EffectProcessor["ProcessAudioMixerEffects"]
    Constant --> SnapshotProcessor["ProcessAudioMixerSnapshots"]
    
    GroupProcessor --> IndexTable
    EffectProcessor --> IndexTable
    SnapshotProcessor --> IndexTable
    
    GroupProcessor --> Groups["IAudioMixerGroupController[]"]
    EffectProcessor --> Effects["IAudioMixerEffectController[]"]
    SnapshotProcessor --> Snapshots["IAudioMixerSnapshot[]"]
    
    Groups --> MixerFinalizer["ProcessAudioMixer"]
    Effects --> MixerFinalizer
    Snapshots --> MixerFinalizer
```

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:56-71]()

### AudioMixer Groups and Effects

Group reconstruction maps `GroupConstant` data to `IAudioMixerGroupController` instances. The processor populates volume, pitch, and send parameters by linking indices to GUIDs through a `GuidIndexTable` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:73-101]().

Effect reconstruction involves:
1. **Creation**: Instantiating `IAudioMixerEffectController` objects marked with `HideFlags.HideInHierarchy` and `HideFlags.HideInInspector` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:115-120]().
2. **Naming**: Built-in effects use `AudioEffectDefinitions.EffectTypeToName`, while plugin effects are parsed from `PluginEffectNameBuffer` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:135-147]().
3. **Attenuation Injection**: The processor manually appends an `Attenuation` effect if one is missing, as Unity often strips these during build-time serialization [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:171-177]().

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:73-101]()
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:115-177]()

## AudioClip Decoding and Conversion

The `AudioClipDecoder` is the primary utility class for extracting raw audio data from `IAudioClip` assets [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:10-17](). It handles multiple legacy and modern Unity audio formats, including FSB5 sound banks.

### Decoding Logic

Title: "AudioClipDecoder Magic Byte Routing"
```mermaid
graph TD
    Input["IAudioClip"] --> RawData["AudioClipDecoder.GetAudioData"]
    RawData --> MagicCheck{"CheckMagic"}
    
    MagicCheck -->|FSB5| FSB5["FsbLoader.TryLoadFsbFromByteArray"]
    MagicCheck -->|IMPM| IMPM["FmodSoundType.It"]
    MagicCheck -->|Extended Module:| XM["FmodSoundType.Xm"]
    MagicCheck -->|SCRM| S3M["FmodSoundType.S3m"]
    MagicCheck -->|M.K. / 4CHN| MOD["FmodSoundType.Mod"]
    
    FSB5 --> Rebuild["RebuildAsStandardFileFormat"]
    IMPM --> RawExport["Return Raw Data"]
    XM --> RawExport
    S3M --> RawExport
    MOD --> RawExport
```

Sources:
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:12-111]()

### Audio Format Handling Table

| Format | Magic Bytes | Extension | Decoding Method |
|--------|-------------|-----------|-----------------|
| **FSB5** | `FSB5` | Varies | `FsbLoader.TryLoadFsbFromByteArray` [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:35-40]() |
| **IT** | `IMPM` | `.it` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:65-71]() |
| **XM** | `Extended Module:` | `.xm` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:72-78]() |
| **S3M** | `SCRM` (at offset 156) | `.s3m` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:80-86]() |
| **MOD** | `M.K.` / `4CHN` | `.mod` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:88-101]() |

Sources:
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:35-101]()

## Export Integration

Audio assets are exported via specialized `ExportCollection` implementations depending on whether the target is a full Unity project or primary asset content.

### Unity Project Export
1. **AudioClipExporter**: Orchestrates audio clip export by calling `AudioClipDecoder.TryDecode` and evaluating `AudioExportFormat.PreferWav` configurations [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-45]().
2. **AudioClipExportCollection**: Manages file writing and OGG-to-WAV conversion when `PreferWav` is enabled [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs:8-44]().

### Primary Content Export
1. **AudioContentExtractor**: Facilitates direct content extraction without Unity metadata [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs:5-13]().
2. **AudioExportCollection**: Validates non-empty audio payloads and writes raw byte streams to disk [Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs:7-53]().

Sources:
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-55]()
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs:8-50]()
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs:7-53]()
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs:5-13]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Localizations/en_US.json](Localizations/en_US.json)
- [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs](Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs)
- [Source/AssetRipper.Export/Configuration/SerializedSettings.cs](Source/AssetRipper.Export/Configuration/SerializedSettings.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs)
- [Source/AssetRipper.IO.Files/LocalFileSystem.cs](Source/AssetRipper.IO.Files/LocalFileSystem.cs)
- [Source/AssetRipper.Import/AssetRipperRuntimeInformation.cs](Source/AssetRipper.Import/AssetRipperRuntimeInformation.cs)
- [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs](Source/AssetRipper.Import/Configuration/CoreConfiguration.cs)
- [Source/AssetRipper.Import/Logging/FileLoggerBase.cs](Source/AssetRipper.Import/Logging/FileLoggerBase.cs)
- [Source/AssetRipper.Import/Logging/Logger.cs](Source/AssetRipper.Import/Logging/Logger.cs)
- [Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs](Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs)

</details>



## Purpose and Scope

The Configuration System provides centralized management of all user-configurable settings that control AssetRipper's import, processing, and export behavior. This system exposes settings through multiple interfaces (web UI, command line, saved files), maintains their persistence, and provides type-safe access for all components in the processing pipeline.

For detailed information on specific settings categories, refer to the child pages:
- For import options, see [Import Settings](#5.1).
- For asset transformation options, see [Processing Settings](#5.2).
- For output format options, see [Export Settings](#5.3).

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:9-30]()

---

## Architecture Overview

The configuration system uses a hierarchical structure where configuration data is managed by `CoreConfiguration` and split across distinct sub-models (`ImportSettings`, `ProcessingSettings`, and `ExportSettings`).

Title: Configuration Architecture
```mermaid
graph TB
    subgraph "Code Entity Space: Configuration Hierarchy"
        CoreConfig["CoreConfiguration (AssetRipper.Import.Configuration)"]
        ImportSet["ImportSettings (AssetRipper.Import.Configuration)"]
        ProcessSet["ProcessingSettings (AssetRipper.Processing.Configuration)"]
        ExportSet["ExportSettings (AssetRipper.Export.Configuration)"]
        
        CoreConfig -- "contains" --> ImportSet
        CoreConfig -- "contains" --> ProcessSet
        CoreConfig -- "contains" --> ExportSet
    end
    
    subgraph "Persistence & UI"
        SerializedSettings["SerializedSettings (AssetRipper.Export.Configuration)"]
        SettingsPage["SettingsPage (Web UI)"]
        SettingsGenerator["SettingsPageGenerator (Source Generator)"]
    end
    
    SettingsGenerator -- "generates" --> SettingsPage
    SettingsPage -- "updates" --> CoreConfig
    SerializedSettings -- "serializes/deserializes" --> CoreConfig
```

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:16-20](), [Source/AssetRipper.Export.Configuration/SerializedSettings.cs:9-10]()

---

## Core Configuration Classes

`CoreConfiguration` serves as the central container managing root paths, project settings, and storage containers such as `SingletonDataStorage` and `ListDataStorage` [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:42-45](). Settings are structured into three primary record classes:

- **`ImportSettings`**: Manages script content levels, streaming assets handling, and fallback Unity versions. For details, see [Import Settings](#5.1).
- **`ProcessingSettings`**: Governs optimization and transformation flags like prefab outlining and mesh separation. For details, see [Processing Settings](#5.2).
- **`ExportSettings`**: Controls project file formats and serialization parameters. For details, see [Export Settings](#5.3).

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:8-50]()

---

## Data Storage and Persistence

The system handles configuration persistence via `SerializedSettings`, which serializes and deserializes the configuration state to and from disk using `JsonSerializer`. 

Title: Settings Persistence Flow
```mermaid
graph LR
    subgraph "Code Entity Space: Persistence"
        SerializedSettings["SerializedSettings (AssetRipper.Export.Configuration)"]
        CoreConfig["CoreConfiguration (AssetRipper.Import.Configuration)"]
        JsonSerializer["JsonSerializer (System.Text.Json)"]
        File["AssetRipper.Settings.json"]
    end

    CoreConfig -- "gathers settings" --> SerializedSettings
    SerializedSettings -- "serializes" --> JsonSerializer
    JsonSerializer -- "writes to disk" --> File
    File -- "reads from disk" --> JsonSerializer
    JsonSerializer -- "deserializes" --> SerializedSettings
    SerializedSettings -- "applies to" --> CoreConfig
```

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:42-50]()

---

## Web UI Integration

The web interface provides an interactive configuration form implemented in `SettingsPage.cs` [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:9-10](). To maintain synchronization between configuration properties and UI controls, AssetRipper generates binding logic via source generation as seen in `SettingsPage.g.cs` [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:14-75]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:17-30](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:14-75]()

---

## Pipeline Integration

Settings flow into the processing and export pipelines by influencing how asset collections are constructed and exported. Component exporters query the configuration instance during execution to determine format conversion rules, filtering options, and directory layouts [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:61-125]().

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:64-69](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:61-125]()

---

# Page: Import Settings

# Import Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export/Configuration/SerializedSettings.cs](Source/AssetRipper.Export/Configuration/SerializedSettings.cs)
- [Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs](Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/BundledAssetsExportModeDropDownSetting.cs](Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/BundledAssetsExportModeDropDownSetting.cs)
- [Source/AssetRipper.IO.Files/LocalFileSystem.cs](Source/AssetRipper.IO.Files/LocalFileSystem.cs)
- [Source/AssetRipper.Import/AssetRipperRuntimeInformation.cs](Source/AssetRipper.Import/AssetRipperRuntimeInformation.cs)
- [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs](Source/AssetRipper.Import/Configuration/CoreConfiguration.cs)
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs](Source/AssetRipper.Import/Configuration/ImportSettings.cs)
- [Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs](Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs)
- [Source/AssetRipper.Import/Logging/FileLoggerBase.cs](Source/AssetRipper.Import/Logging/FileLoggerBase.cs)
- [Source/AssetRipper.Import/Logging/Logger.cs](Source/AssetRipper.Import/Logging/Logger.cs)
- [Source/AssetRipper.Processing/Configuration/BundledAssetsExportMode.cs](Source/AssetRipper.Processing/Configuration/BundledAssetsExportMode.cs)

</details>



This document describes the configuration properties in `ImportSettings`, which control how AssetRipper loads and interprets Unity game files during the import phase. These settings are fundamental to the asset loading pipeline and must be configured before the loading process begins [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:20-25]().

## Purpose and Scope

`ImportSettings` controls the initial asset loading behavior, including:
- Script content recovery level for IL2Cpp and Mono games.
- Unity version fallback for stripped files.
- Experimental version conversion targets.
- StreamingAssets folder handling.

These settings are managed within the `CoreConfiguration` object [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:16-20]() and are typically persisted to disk as part of the `SerializedSettings` structure [Source/AssetRipper.Export/Configuration/SerializedSettings.cs:9]().

---

## Configuration Architecture

The configuration system uses a storage-backed architecture where `ImportSettings` is stored within a `SingletonDataStorage` instance inside `CoreConfiguration` [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:16-20]().

Title: Configuration to Code Entity Mapping
```mermaid
graph TD
    subgraph "Configuration Space"
        CoreConfig["CoreConfiguration"] -- "manages" --> ImportSet["ImportSettings"]
    end

    subgraph "Code Entity Space"
        CoreConfigClass["AssetRipper.Import.Configuration.CoreConfiguration"] -- "uses" --> DataStorage["AssetRipper.Configuration.SingletonDataStorage"]
        DataStorage -- "stores" --> ImportSettingsClass["AssetRipper.Import.Configuration.ImportSettings"]
        ImportSettingsClass -- "serializes version via" --> JsonConverter["AssetRipper.Import.Configuration.UnityVersionJsonConverter"]
    end

    CoreConfigClass -- "maps to" --> CoreConfig
    ImportSettingsClass -- "maps to" --> ImportSet

    ImportSet --> SCL["ScriptContentLevel"]
    ImportSet --> DV["DefaultVersion"]
    ImportSet --> TV["TargetVersion"]
    ImportSet --> SAM["StreamingAssetsMode"]
    ImportSet --> ISA["IgnoreStreamingAssets (Proxy)"]
```

**Sources:**
- [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:16-20]()
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs:6-50]()
- [Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs:6-17]()

---

## Import Settings Properties

### ScriptContentLevel
**Type:** `enum ScriptContentLevel`  
**Default:** `Level2`  
**Implementation:** [Source/AssetRipper.Import/Configuration/ImportSettings.cs:11]()

This setting determines the depth of code recovery during the import of script assemblies. It is critical for IL2Cpp games where method bodies must be reconstructed. Disabling scripts entirely via `Level0` can allow some games to export when they otherwise would not [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:12-14]().

| Level | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Level 0** | No Script Import | `DisableScriptImport` returns `true` [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:14](). |
| **Level 1** | Method Stubbing | Methods are stubbed during processing [Source/AssetRipper.Import/Configuration/ScriptContentLevel.cs:12]() (implicit via assembly management). |
| **Level 2** | Default | Full methods for Mono; empty methods for IL2Cpp [Source/AssetRipper.Import/Configuration/ImportSettings.cs:11](). |
| **Level 3** | Safe Recovery | IL2Cpp methods recovered where possible. |
| **Level 4** | Experimental | Most aggressive recovery level. |

**Sources:**
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs:11]()
- [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:12-14]()

### DefaultVersion
**Type:** `UnityVersion`  
**Default:** `0.0.0`  
**Implementation:** [Source/AssetRipper.Import/Configuration/ImportSettings.cs:35]()

Used as a fallback when a serialized file's version has been stripped or is unreadable [Source/AssetRipper.Import/Configuration/ImportSettings.cs:32](). Serialization is handled via `UnityVersionJsonConverter` [Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs:6-17]().

**Sources:**
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs:32-35]()
- [Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs:6-17]()

### TargetVersion
**Type:** `UnityVersion`  
**Default:** `0.0.0`  
**Implementation:** [Source/AssetRipper.Import/Configuration/ImportSettings.cs:41]()

An experimental setting that directs the exporter to attempt to convert assets to a specific Unity version [Source/AssetRipper.Import/Configuration/ImportSettings.cs:38](). This influences the generated project's compatibility.

**Sources:**
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs:38-41]()

### IgnoreStreamingAssets / StreamingAssetsMode
**Type:** `bool` (Ignore) / `enum StreamingAssetsMode` (Mode)  
**Implementation:** [Source/AssetRipper.Import/Configuration/ImportSettings.cs:17-29]()

`IgnoreStreamingAssets` is a boolean proxy property for the `StreamingAssetsMode` enum [Source/AssetRipper.Import/Configuration/ImportSettings.cs:17-24]().
- **Ignore (`StreamingAssetsMode.Ignore`):** Prevents loading the `StreamingAssets` directory, which can prevent export failures in some games [Source/AssetRipper.Import/Configuration/ImportSettings.cs:14-19]().
- **Extract (`StreamingAssetsMode.Extract`):** (Default) Assets in the `StreamingAssets` folder are processed normally [Source/AssetRipper.Import/Configuration/ImportSettings.cs:22-29]().

**Sources:**
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs:14-29]()

---

## Data Flow and Persistence

Settings are managed via a `SingletonDataStorage` pattern [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:42]() and are initialized with default values from configuration context bindings [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:45-50]().

Title: Settings Persistence and Data Flow
```mermaid
graph LR
    subgraph "Persistence Layer"
        File["AssetRipper.Settings.json"] -- "JSON" --> SerializedSettings["SerializedSettings Struct"]
    end

    subgraph "Runtime Layer"
        SerializedSettings -- "maps to" --> CoreConfig["CoreConfiguration"]
        CoreConfig -- "contains" --> SingletonData["SingletonDataStorage"]
        SingletonData -- "stores" --> ImportSettings["ImportSettings"]
        WebUI["SettingsPage"] -- "updates" --> ImportSettings
    end
```

### Key Functions
- **Initialization:** `CoreConfiguration` adds `ImportSettings` to `SingletonData` using a `JsonDataInstance` bound to `ImportSettingsContext.Default.ImportSettings` [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:45-50]().
- **Persistence:** `SerializedSettings` handles saving and loading configuration collections from disk [Source/AssetRipper.Export/Configuration/SerializedSettings.cs:9-36]().
- **Logging:** `ImportSettings.Log()` outputs current configuration states using the static `Logger` infrastructure [Source/AssetRipper.Import/Configuration/ImportSettings.cs:43-49]().

**Sources:**
- [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:42-50]()
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs:43-49]()
- [Source/AssetRipper.Export/Configuration/SerializedSettings.cs:9-36]()

---

## UI Integration

Import settings are integrated into the Web UI through source-generated binding code. The `SettingsPageGenerator` creates helper methods and property switch assignments that connect UI elements to configuration instances [Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs:11-118]().

- **Dropdowns & Checkboxes:** The UI uses specialized configuration display helpers to present enum-based and boolean-based options cleanly.
- **Code Generation:** The generated settings page components process string keys from form submissions, routing them into properties on `Configuration.ImportSettings` [Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs:35-69]().

**Sources:**
- [Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs:11-118]()
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/BundledAssetsExportModeDropDownSetting.cs:5-26]()

---

# Page: Processing Settings

# Processing Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Localizations/en_US.json](Localizations/en_US.json)
- [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs](Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs](Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs)
- [Source/AssetRipper.Processing/Assemblies/AssemblyManagerExtensions.cs](Source/AssetRipper.Processing/Assemblies/AssemblyManagerExtensions.cs)
- [Source/AssetRipper.Processing/Assemblies/CustomAttributeExtensions.cs](Source/AssetRipper.Processing/Assemblies/CustomAttributeExtensions.cs)
- [Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs](Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs)
- [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs](Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs)
- [Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs](Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs)
- [Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs](Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs)
- [Source/AssetRipper.SerializationLogic/Extensions/TypeDefinitionExtensions.cs](Source/AssetRipper.SerializationLogic/Extensions/TypeDefinitionExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs)

</details>



## Purpose and Scope

This page documents `ProcessingSettings`, the subsystem responsible for configuring asset transformation and intermediate processing within the AssetRipper pipeline. These settings govern how assets are modified in memory after import and before export, including bundle organization strategies, assembly publicizing, obfuscation repair, and advanced/premium features such as static mesh separation and asset deduplication.

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:1-10](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:1-8]()

---

## 1. Configuration Structure

The `ProcessingSettings` record controls the behavior of the `IAssetProcessor` pipeline and is encapsulated within the `FullConfiguration` instance managed by `GameFileLoader`.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `EnablePrefabOutlining` | `bool` | `false` | Experimental: Enables prefab hierarchy extraction and outlining. |
| `EnableStaticMeshSeparation` | `bool` | `true` | Premium: Separates static mesh submeshes into individual assets. |
| `EnableAssetDeduplication` | `bool` | `false` | Premium: Removes duplicate assets based on content hashing. |
| `RemoveNullableAttributes` | `bool` | `false` | Removes nullable reference type annotations from recovered assemblies. |
| `PublicizeAssemblies` | `bool` | `false` | Makes assembly types and members public for easier modding and debugging. |
| `BundledAssetsExportMode` | `enum` | `DirectExport` | Controls directory organization for assets found in bundles. |

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:47-48, 94-99](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:63-70]()

---

## 2. Natural Language to Code Entity Mapping: Processor Selection

This diagram illustrates how user-facing configuration options from the web interface connect to specific processor classes and execution logic within `AssetRipper.Processing`.

```mermaid
graph TB
    subgraph "Natural Language Space (UI Labels)"
        UserOpt1["PublicizeAssemblies"]
        UserOpt2["RemoveNullableAttributes"]
        UserOpt3["BundledAssetsExportMode"]
    end

    subgraph "Code Entity Space (AssetRipper.Processing)"
        Settings["ProcessingSettings"]
        Handler["ExportHandler"]
        
        Proc1["SafeAssemblyPublicizingProcessor"]
        Proc2["NullableRemovalProcessor"]
        Proc3["EditorFormatProcessor"]
        Proc4["OriginalPathProcessor"]
    end

    UserOpt1 -.-> Settings
    UserOpt2 -.-> Settings
    UserOpt3 -.-> Settings

    Settings -- "PublicizeAssemblies" --> Handler
    Settings -- "RemoveNullableAttributes" --> Handler
    Settings -- "BundledAssetsExportMode" --> Handler

    Handler -- "yield return" --> Proc1
    Handler -- "yield return" --> Proc2
    Handler -- "yield return" --> Proc3
    Handler -- "yield return" --> Proc4
```

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:55-60](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:63-75]()

---

## 3. Bundled Assets Export Mode

The `BundledAssetsExportMode` enumeration controls directory organization for assets extracted from asset bundles. It determines whether files are written directly, grouped by bundle name, or treated uniformly by asset type.

| Mode | Value | Localization Description |
|------|-------|----------|
| `DirectExport` | 0 | Bundled assets are exported without grouping. |
| `GroupByAssetType` | 1 | Bundled assets are treated the same as assets from other files. |
| `GroupByBundleName` | 2 | Bundled assets are grouped by their asset bundle name. |

Sources: [Localizations/en_US.json:35-41](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:30-32]()

---

## 4. Assembly Modification and Repair

Assembly-level processing options modify intermediate IL structures before they are handed off to decompilation or project export tiers.

### RemoveNullableAttributes
When `RemoveNullableAttributes` is enabled, the processing pipeline strips `[Nullable]`, `[NullableContext]`, and related metadata attributes from recovered assemblies. This prevents decompilers from generating C# 8.0+ nullable annotations that may fail compilation in older target frameworks or Unity script backends.

### PublicizeAssemblies
When `PublicizeAssemblies` is set to `true`, `SafeAssemblyPublicizingProcessor` transforms private and internal types, fields, and methods into public members. This simplifies mod development and debugging by removing visibility barriers.

### Obfuscation Repair
Additionally, `ObfuscationRepairProcessor` provides routine cleanups for obfuscated assemblies by removing compiler-generated attributes from speakable types and correcting explicit interface implementation names and backing fields [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:13-28]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:55-60](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:63-75](), [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:13-28]()

---

## 5. Premium and Experimental Features

Certain features are restricted or flagged as experimental within `SettingsPage`. In the web GUI, properties such as `EnableStaticMeshSeparation` and `EnableAssetDeduplication` verify `GameFileLoader.Premium` status before allowing activation [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:47-48, 98]().

- **EnableStaticMeshSeparation**: Separates static mesh submeshes into individual standalone assets [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:47]() [Localizations/en_US.json:86]().
- **EnableAssetDeduplication**: Merges identical assets across separate bundles using content hashes to reduce project size [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:98]() [Localizations/en_US.json:84]().
- **EnablePrefabOutlining**: An experimental setting used to rebuild complex prefab hierarchies and nesting relationships [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:94]() [Localizations/en_US.json:85]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:47-48, 94-98](), [Localizations/en_US.json:84-86]()

---

## 6. Web UI Configuration and Data Flow

Settings are managed via the web UI forms in `SettingsPage`. Form submissions invoke property binding logic generated at compile time, propagating updates directly into `FullConfiguration`.

### Natural Language to Code Entity Mapping: Configuration Update Data Flow

```mermaid
graph TD
    subgraph "Web Interface (AssetRipper.GUI.Web)"
        UI["SettingsPage.cs"]
        Update["SettingsPage.Update"]
        Loader["GameFileLoader.Settings"]
    end

    subgraph "Logic Layer (Source Generated)"
        Gen["SettingsPage.g.cs"]
        SetProp["SetProperty"]
        BoolProps["booleanProperties"]
    end

    subgraph "State (AssetRipper.Processing.Configuration)"
        Config["ProcessingSettings"]
    end

    UI -- "User Clicks Save" --> Update
    Update -- "Iterates Form Keys" --> Gen
    Gen -- "key: PublicizeAssemblies" --> SetProp
    SetProp -- "Look up in" --> BoolProps
    BoolProps -- "Invoke Action" --> Config
    Config -- "Stored in" --> Loader
```

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:29-30](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:14-74]()

---

# Page: Export Settings

# Export Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Localizations/en_US.json](Localizations/en_US.json)
- [Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs](Source/AssetRipper.Export.PrimaryContent/PrimaryContentExporter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Textures/TextureExporter.cs](Source/AssetRipper.Export.PrimaryContent/Textures/TextureExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs](Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs)
- [Source/AssetRipper.Export/Configuration/ExportSettings.cs](Source/AssetRipper.Export/Configuration/ExportSettings.cs)
- [Source/AssetRipper.Export/Configuration/ImageExportFormat.cs](Source/AssetRipper.Export/Configuration/ImageExportFormat.cs)
- [Source/AssetRipper.Export/Configuration/ScriptLanguageVersion.cs](Source/AssetRipper.Export/Configuration/ScriptLanguageVersion.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptContentLevelDropDownSetting.cs](Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptContentLevelDropDownSetting.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptLanguageVersionDropDownSetting.cs](Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptLanguageVersionDropDownSetting.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs)
- [Source/AssetRipper.Import/Configuration/ScriptContentLevel.cs](Source/AssetRipper.Import/Configuration/ScriptContentLevel.cs)
- [Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs](Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs)

</details>



This page documents the `ExportSettings` class and its properties, which control the output format for each asset type during Unity project export. For import-related settings, see [Import Settings](#5.1). For processing-related settings, see [Processing Settings](#5.2).

## Purpose and Scope

The `ExportSettings` class provides fine-grained control over how AssetRipper converts Unity assets into exportable formats. Each asset type (audio, images, scripts, shaders, etc.) has one or more configurable export formats. These settings are part of the `FullConfiguration` hierarchy and are consumed by specialized extractors and exporters throughout the export pipeline, such as `TextureAssetExporter` and `ScriptContentExtractor`. The settings are exposed via the Web UI and managed by source-generated property setters in `SettingsPage.g.cs`.

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:112-181](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:1-175]()

## ExportSettings Class Structure

The `ExportSettings` class is a component of `FullConfiguration` and contains format enumerations for each supported asset type, plus general export behavior flags.

Title: ExportSettings Properties
```mermaid
graph TB
    subgraph "Configuration_Hierarchy"
    FullConfiguration["FullConfiguration"]
    ExportSettings["ExportSettings"]
    end
    
    FullConfiguration -->|contains| ExportSettings
    
    subgraph "Format_Enumerations"
    ExportSettings --> AudioExportFormat["AudioExportFormat"]
    ExportSettings --> ImageExportFormat["ImageExportFormat"]
    ExportSettings --> LightmapTextureExportFormat["LightmapTextureExportFormat"]
    ExportSettings --> ScriptExportMode["ScriptExportMode"]
    ExportSettings --> ScriptLanguageVersion["ScriptLanguageVersion"]
    ExportSettings --> ShaderExportMode["ShaderExportMode"]
    ExportSettings --> SpriteExportMode["SpriteExportMode"]
    ExportSettings --> TextExportMode["TextExportMode"]
    end

    subgraph "Behavior_Flags"
    ExportSettings --> ScriptTypesFullyQualified["ScriptTypesFullyQualified (bool)"]
    ExportSettings --> ExportUnreadableAssets["ExportUnreadableAssets (bool)"]
    ExportSettings --> SaveSettingsToDisk["SaveSettingsToDisk (bool)"]
    ExportSettings --> PreferOriginalTextureExtension["PreferOriginalTextureExtension (bool)"]
    end
```

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:33-75](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:112-193]()

## Audio Export Settings

### AudioExportFormat Enum

Controls how audio assets (`IAudioClip`) are exported. The setting is queried during primary content extraction and audio asset export overrides.

| Value | Description |
|-------|-------------|
| `Default` | Exports as the content type embedded in the source (e.g., WAV or OGG). [Localizations/en_US.json:27]() |
| `ForceWav` | Converts all audio files to WAV. [Localizations/en_US.json:29]() |
| `Native` | Raw FSB audio. [Localizations/en_US.json:31]() |
| `Yaml` | Exports as a YAML asset and `.resS` file. [Localizations/en_US.json:33]() |

**Export Pipeline Integration:**
In `ProjectExporter`, audio clips are registered for specific exporters based on the configured `AudioExportFormat` (such as `YamlAudioExporter` or `NativeAudioExporter`) [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:150-157]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:33-35](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:150-157](), [Localizations/en_US.json:25-33]()

## Image and Texture Export Settings

### ImageExportFormat Enum

Controls the export format for standard textures (`IImageTexture`). AssetRipper uses `TextureConverter` and `TextureAssetExporter` to handle these transformations.

| Format | Implementation Detail |
|--------|-----------------------|
| `Png` | Standard lossless export. |
| `Jpeg` | Lossy compression export. |
| `Bmp` | Uncompressed bitmap. |
| `Exr` | High-dynamic range (HDR) support. |
| `Tga` | Targa format support. |

**Implementation:**
The `TextureAssetExporter` class utilizes these settings alongside `PreferOriginalTextureExtension` to determine the file extension and encoding format via `DirectBitmap.Save` [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs:19-53]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:36-38](), [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs:12-60](), [Localizations/en_US.json:109-110]()

### LightmapTextureExportFormat Enum

Specialized setting for lightmap textures, allowing them to be exported in specific formats like YAML or texture representations independent of general textures through `LightmapTextureAssetExporter` [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:119-125]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:39-41](), [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs:11-20](), [Localizations/en_US.json:116-117]()

### SpriteExportMode Enum

Controls how `ISprite` and related sprite information objects are exported, determining whether sprites are exported as YAML or embedded via `TextureExportCollection` [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:113-118](), [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs:18-34]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:51-53](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:113-118](), [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs:18-34]()

## Script Export Settings

### ScriptExportMode Enum

Determines the strategy for exporting `IMonoScript` assets within the project configuration flow.

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:42-44]()

### ScriptLanguageVersion Enum

Specifies the target C# language version for the decompiler. Supported versions range from `CSharp1` to `CSharp15_0`, including `Latest`, `AutoSafe`, and `AutoExperimental` [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptLanguageVersionDropDownSetting.cs:11-33](). These configurations map to decompiler language options via extension methods.

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:45-47](), [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/ScriptLanguageVersionDropDownSetting.cs:5-38]()

## Shader Export Settings

### ShaderExportMode Enum

Controls how `IShader` assets are reconstructed and exported within the project pipeline, switching between YAML export and dummy text exporters [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:142-148]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:48-50](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:142-148]()

## Export Configuration Flow

The following diagram illustrates how configuration settings flow from the web interface through the configuration parser into primary export components.

Title: Export Settings Data Flow and Code Mapping
```mermaid
graph LR
    subgraph "UI_Layer"
        SettingsPage["SettingsPage.cs"]
        UpdateRoute["POST /Settings/Update"]
    end

    subgraph "Configuration_System"
        FullConfiguration["FullConfiguration"]
        ExportSettings["ExportSettings"]
        SetProperty["SettingsPage.g.cs: SetProperty()"]
    end

    subgraph "Export_Modules"
        ProjectExporter["ProjectExporter.Overrides.cs"]
        TextureAssetExporter["TextureAssetExporter.cs"]
        ScriptContentExtractor["PrimaryContentExporter.cs"]
    end

    UpdateRoute --> SetProperty
    SetProperty --> ExportSettings
    ExportSettings -->|Member of| FullConfiguration
    
    FullConfiguration -->|Injected into| ProjectExporter
    ProjectExporter -->|Configures| TextureAssetExporter
    FullConfiguration -->|Configures| ScriptContentExtractor
```

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:29-202](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:14-61](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:61-125]()

## General Export Behavior Flags

### ExportUnreadableAssets (bool)
When enabled, AssetRipper attempts to export unreadable or unknown objects by registering `UnknownObjectExporter` and `UnreadableObjectExporter` [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:87-96]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:72](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:87-96]()

### PreferOriginalTextureExtension (bool)
If enabled, the exporter attempts to use the original file extension of the texture if available, rather than forcing the globally configured `ImageExportFormat` [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs:16-24]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:73](), [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs:12-24]()

### ScriptTypesFullyQualified (bool)
When enabled, decompiled scripts will use fully qualified names for types to help resolve naming conflicts.

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:71]()

### SaveSettingsToDisk (bool)
Controls whether modifications to settings are persisted back to local configuration storage.

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:74]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/docfx_build.yml](.github/workflows/docfx_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AssetRipper.slnx](AssetRipper.slnx)
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj](Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [docs/docfx.json](docs/docfx.json)
- [nuget.config](nuget.config)

</details>



This section provides resources and guides for developers who want to build, modify, test, or contribute to AssetRipper. It covers the development environment setup, build system configuration, CI/CD infrastructure, testing frameworks, localization workflows, source code generation, and contribution guidelines.

For detailed build instructions, see [Building from Source](#6.1). For information about the solution structure and project organization, see [Project Structure](#6.2). For user-facing documentation, see [Overview](#1).

---

## Development Environment Requirements

AssetRipper development requires the following software:

| Component | Version | Purpose |
|-----------|---------|---------|
| .NET SDK | 10.0.x | Build and compilation [Source/Directory.Build.props:3]() |
| C# Language | Latest | Language features [Source/Directory.Build.props:5]() |
| IDE | Visual Studio 2026, VS Code, or Rider | Code editing |
| Git | Latest | Version control |

The project targets `net10.0` as specified in `Source/Directory.Build.props` [Source/Directory.Build.props:3](). All projects share common build properties including nullability enabled [Source/Directory.Build.props:4](), the latest language version [Source/Directory.Build.props:5](), and NativeAOT compatibility [Source/Directory.Build.props:6]().

Sources: [Source/Directory.Build.props:1-24]()

---

## Development Workflow Overview

The following diagram bridges the natural language concepts of the development lifecycle to the actual GitHub Actions workflows and project files in the codebase.

Title: Development Lifecycle and Code Entities
```mermaid
graph TB
    subgraph "LocalDevelopment"["Local Development"]
        Clone["git clone"] --> LocalBuild["dotnet build"]
        LocalBuild --> LocalTest["dotnet test"]
        LocalTest --> Commit["Git Commit"]
    end
    
    subgraph "Workflows"["CI/CD Workflows"]
        PublishWorkflow[".github/workflows/publish.yml"]
        TestWorkflow[".github/workflows/test.yml"]
        DocFXWorkflow[".github/workflows/docfx_build.yml"]
        AnalysisWorkflow[".github/workflows/analysis.yml"]
    end
    
    subgraph "Artifacts"["Build Artifacts"]
        Binaries["AssetRipper.GUI.Free Native Binaries"]
        Docs["docs/_site GitHub Pages"]
        AnalysisFiles[".mstat & .dgml.xml Files"]
    end
    
    Commit --> PublishWorkflow
    Commit --> TestWorkflow
    PublishWorkflow --> Binaries
    TestWorkflow --> Binaries
    DocFXWorkflow --> Docs
    AnalysisWorkflow --> AnalysisFiles
```

Sources: [.github/workflows/publish.yml:1-54](), [.github/workflows/test.yml:1-24](), [.github/workflows/docfx_build.yml:1-82](), [.github/workflows/analysis.yml:1-46]()

---

## Build System Architecture

AssetRipper uses a centralized build configuration system through MSBuild `Directory.Build.props` and project files.

Title: Build System Configuration and Code Entities
```mermaid
graph TB
    subgraph "BuildConfiguration"["Build Configuration"]
        DirBuildProps["Source/Directory.Build.props"]
    end
    
    subgraph "GlobalProperties"["Global MSBuild Properties"]
        TargetFW["TargetFramework: net10.0"]
        Nullable["Nullable: enable"]
        LangVer["LangVersion: latest"]
        AotCompat["IsAotCompatible: true"]
        OverflowCheck["CheckForOverflowUnderflow: true"]
    end
    
    subgraph "ProjectEntities"["Code Entities"]
        GUIFree["AssetRipper.GUI.Free.csproj"]
        WebGUI["AssetRipper.GUI.Web.csproj"]
        Solution["AssetRipper.slnx"]
    end
    
    DirBuildProps --> TargetFW
    DirBuildProps --> Nullable
    DirBuildProps --> LangVer
    DirBuildProps --> AotCompat
    DirBuildProps --> OverflowCheck
    
    DirBuildProps -. "imported by" .-> GUIFree
    DirBuildProps -. "imported by" .-> WebGUI
    Solution --> GUIFree
    Solution --> WebGUI
```

The `Directory.Build.props` file [Source/Directory.Build.props:1-24]() is automatically imported by all projects in the solution, ensuring consistent build settings. Key properties include:

- **NativeAOT Compatibility**: `IsAotCompatible: true` [Source/Directory.Build.props:6]() enables ahead-of-time compilation for self-contained executables.
- **Overflow Checking**: `CheckForOverflowUnderflow: true` [Source/Directory.Build.props:8]() prevents silent integer overflow bugs.
- **Global Usings**: Seven common namespaces are automatically imported [Source/Directory.Build.props:16-24]() in all files.
- **Output Paths**: The GUI project redirects output to `..\0Bins\AssetRipper.GUI.Free\$(Configuration)\` [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:9]().

Sources: [Source/Directory.Build.props:1-24](), [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:1-32](), [AssetRipper.slnx:1-108]()

---

## CI/CD Pipeline Structure

AssetRipper employs several GitHub Actions workflows for automation:

- **Test Workflow**: The `test.yml` workflow [.github/workflows/test.yml:1-24]() runs on every push and pull request to the master branch. It performs `dotnet build` [.github/workflows/test.yml:21]() followed by `dotnet test` [.github/workflows/test.yml:24]() to verify code quality across the solution.
- **Publish Workflow**: The `publish.yml` workflow [.github/workflows/publish.yml:1-68]() builds six platform-specific NativeAOT executables in parallel using a matrix strategy [.github/workflows/publish.yml:15-22](). Each build runs `dotnet publish -c Release -r [runtime]` [.github/workflows/publish.yml:32](), targeting the `AssetRipper.GUI.Free` project [.github/workflows/publish.yml:33]().
- **Analysis Workflow**: The `analysis.yml` workflow [.github/workflows/analysis.yml:1-46]() runs weekly or on manual dispatch. It generates NativeAOT diagnostics by publishing with specialized MSBuild properties [.github/workflows/analysis.yml:32](), producing `.mstat` and `.dgml.xml` files [.github/workflows/analysis.yml:44-45]().
- **Documentation Workflow**: The `docfx_build.yml` workflow [.github/workflows/docfx_build.yml:1-82]() builds and deploys documentation to GitHub Pages using DocFX [.github/workflows/docfx_build.yml:50]().

Sources: [.github/workflows/test.yml:1-24](), [.github/workflows/publish.yml:1-68](), [.github/workflows/analysis.yml:1-46](), [.github/workflows/docfx_build.yml:1-82]()

---

## Testing Infrastructure

AssetRipper includes dedicated test projects executed via the `test.yml` workflow [.github/workflows/test.yml:24](). These projects are defined in the solution file [AssetRipper.slnx:1-108]():

| Test Project | Targeted Subsystem | Project File Reference |
|--------------|--------------------|------------------------|
| `AssetRipper.Assets.Tests` | Core Asset Model | [AssetRipper.slnx:71]() |
| `AssetRipper.IO.Files.Tests` | File I/O & Compression | [AssetRipper.slnx:92]() |
| `AssetRipper.SerializationLogic.Tests` | Type Resolution | [AssetRipper.slnx:98]() |
| `AssetRipper.GUI.Web.Tests` | Web Interface Logic | [AssetRipper.slnx:88]() |
| `AssetRipper.AssemblyDumper.Tests` | Assembly Generation | [AssetRipper.slnx:68]() |
| `AssetRipper.Tests` | Integration & Primary Export | [AssetRipper.slnx:102]() |

For detailed testing documentation, see [Testing](#6.4).

Sources: [AssetRipper.slnx:68-108]()

---

## Source Code Generation

AssetRipper heavily utilizes C# source generators to reduce boilerplate and improve performance. These generators are separate projects within the solution:

- **GUI.SourceGenerator**: Automates settings page generation [AssetRipper.slnx:87]().
- **IO.Files.SourceGenerator**: Provides file system abstractions [AssetRipper.slnx:91]().
- **Localizations.SourceGenerator**: Generates type-safe localization keys from JSON files [AssetRipper.slnx:85]().
- **Processing.SourceGenerator**: Handles processing logic generation [AssetRipper.slnx:96]().
- **SourceGenerated.Extensions.SourceGenerator**: Extends functionality for generated code [AssetRipper.slnx:100]().

For implementation details, see [Source Generators](#6.6).

Sources: [AssetRipper.slnx:1-108]()

---

## Contribution Workflow

Contributors must sign a Contributor License Agreement (CLA). The `cla.yml` workflow enforces this by checking signature status.

For complete contribution guidelines, see [Contributing Guidelines](#6.7).

Sources: [AssetRipper.slnx:1-108]()

---

## Next Steps

- **Building the solution**: See [Building from Source](#6.1).
- **Understanding the codebase**: See [Project Structure](#6.2).
- **CI/CD details**: See [CI/CD Pipeline](#6.3).
- **Contributing translations**: See [Localization](#6.5).
- **Submitting changes**: See [Contributing Guidelines](#6.7).

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/docfx_build.yml](.github/workflows/docfx_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj](Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [nuget.config](nuget.config)

</details>



This document provides a technical guide for setting up the development environment and building AssetRipper from source code. It covers the environment requirements for .NET 10, global build configurations defined in `Source/Directory.Build.props`, project redirection, and NativeAOT compilation workflows.

## Prerequisites

To build AssetRipper, the following environment must be established:

### Required Software
*   **.NET 10.0 SDK**: The solution targets `net10.0` [Source/Directory.Build.props:3]().
*   **Git**: Required for repository cloning and management.

### Recommended IDEs
The codebase utilizes the latest C# features [Source/Directory.Build.props:5](). Use one of the following:
*   **Visual Studio 2026** (or latest preview versions supporting .NET 10).
*   **JetBrains Rider 2025.1+**.
*   **Visual Studio Code** with the C# Dev Kit extension.

### Specialized NuGet Sources
The solution requires a custom NuGet source for specific dependencies (e.g., specialized forks of libraries like AsmResolver or Cpp2IL):
*   **SamboyDev**: `https://nuget.samboy.dev/v3/index.json` [nuget.config:3]().

Sources: [Source/Directory.Build.props:3-5](), [nuget.config:1-5]()

## Global Build Configuration

The build behavior for all projects in the solution is governed by `Source/Directory.Build.props`. This ensures consistency across core libraries, UI projects, and test suites.

### Key Compilation Constants
| Property | Value | Description |
| :--- | :--- | :--- |
| `TargetFramework` | `net10.0` | Targets the .NET 10 runtime [Source/Directory.Build.props:3](). |
| `LangVersion` | `latest` | Enables the latest C# features [Source/Directory.Build.props:5](). |
| `IsAotCompatible` | `true` | Enforces AOT compatibility checks during compilation [Source/Directory.Build.props:6](). |
| `CheckForOverflowUnderflow` | `true` | Enables arithmetic overflow checking for safety [Source/Directory.Build.props:8](). |
| `Nullable` | `enable` | Enforces strict null reference checking [Source/Directory.Build.props:4](). |

### Global Usings
Common namespaces are automatically included in every file via implicit global usings [Source/Directory.Build.props:15-23]():
*   `System`, `System.IO`, `System.Linq`
*   `System.Collections.Generic`
*   `System.Threading`, `System.Threading.Tasks`
*   `System.Diagnostics.CodeAnalysis`

Sources: [Source/Directory.Build.props:1-24]()

## Building AssetRipper

### Standard CLI Build
To build the entire solution using the .NET CLI:
```bash
dotnet build
```
The CI environment validates this by running `dotnet build` on an Ubuntu runner [.github/workflows/test.yml:21]().

### NativeAOT and Distribution
AssetRipper is optimized for **NativeAOT (Ahead-of-Time)** compilation to provide self-contained, high-performance binaries without a runtime dependency. The `AssetRipper.GUI.Free` project explicitly enables `PublishAot` [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:6]().

The CI pipeline utilizes `dotnet publish` with specific Runtime Identifiers (RIDs) [.github/workflows/publish.yml:32-33]():
```bash
# Example for Windows x64
dotnet publish -c Release -r win-x64 ./Source/AssetRipper.GUI.Free/
```

### Build Matrix and Outputs
The build system targets six primary platform/architecture combinations via GitHub Actions [.github/workflows/publish.yml:16-22]():

| Platform | Runtime Identifier (RID) | Executable Name |
| :--- | :--- | :--- |
| Windows x64 | `win-x64` | `AssetRipper.GUI.Free.exe` |
| Windows ARM64 | `win-arm64` | `AssetRipper.GUI.Free.exe` |
| Linux x64 | `linux-x64` | `AssetRipper.GUI.Free` |
| Linux ARM64 | `linux-arm64` | `AssetRipper.GUI.Free` |
| macOS x64 | `osx-x64` | `AssetRipper.GUI.Free` |
| macOS ARM64 | `osx-arm64` | `AssetRipper.GUI.Free` |

Sources: [.github/workflows/publish.yml:16-22](), [.github/workflows/publish.yml:32-33](), [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:6]()

## NativeAOT Binary Analysis

AssetRipper includes specialized workflows for analyzing the impact of code changes on NativeAOT binaries. This is used to monitor binary size and dependency graphs.

### Analysis Workflow
The `analysis.yml` workflow generates diagnostic files during the publish process by passing specific flags to the compiler [.github/workflows/analysis.yml:31-33]():
*   **`.mstat` files**: Managed statistics providing a breakdown of binary size by type and method [.github/workflows/analysis.yml:45]().
*   **`.dgml` files**: Dependency graphs showing why specific code was included in the AOT compilation [.github/workflows/analysis.yml:44]().

Title: NativeAOT Analysis Pipeline
```mermaid
graph TD
    subgraph "NativeAOT_Analysis_Workflow"
        "AssetRipper.GUI.Free.csproj" --> MSBuild["dotnet publish -r linux-x64"]
        MSBuild --> Flag1["/p:IlcGenerateMstatFile=true"]
        MSBuild --> Flag2["/p:IlcGenerateDgmlFile=true"]
        Flag1 --> Mstat["*.mstat"]
        Flag2 --> Dgml["*.dgml.xml"]
    end
    
    Mstat --> SizeAnalysis["Size Profiling"]
    Dgml --> DependencyAnalysis["Tree Shaking Verification"]
    
    style MSBuild stroke-dasharray: 5 5
```
Sources: [.github/workflows/analysis.yml:31-46]()

## Testing Infrastructure

AssetRipper maintains a comprehensive suite of tests. Tests are executed automatically via GitHub Actions for every push to the master branch [.github/workflows/test.yml:1-24]().

### Running Tests
Execute tests via CLI:
```bash
dotnet test
```

Sources: [.github/workflows/test.yml:1-24]()

## Project Output Structure

AssetRipper uses a non-standard output path configuration to centralize all build artifacts in a `0Bins` directory relative to the source root.

Title: Output Path Logic
```mermaid
graph TD
    subgraph "Output_Path_Logic"
        "Source/Directory.Build.props" -- "AppendTargetFrameworkToOutputPath=false" --> DirProps
        "AssetRipper.GUI.Free.csproj" -- "OutputPath" --> BinsOut["Source/0Bins/AssetRipper.GUI.Free/Configuration/"]
        "AssetRipper.GUI.Free.csproj" -- "IntermediateOutputPath" --> ObjOut["Source/0Bins/obj/AssetRipper.GUI.Free/Configuration/"]
    end

    DirProps --> BinsRoot["Source/0Bins/"]
    BinsRoot --> BinsOut
    BinsRoot --> ObjOut
```

### Configuration in `.csproj`
The `AssetRipper.GUI.Free` project overrides default paths to maintain organization [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:9-10]():
*   `OutputPath`: `..\0Bins\AssetRipper.GUI.Free\$(Configuration)\`
*   `IntermediateOutputPath`: `..\0Bins\obj\AssetRipper.GUI.Free\$(Configuration)\`

Sources: [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:9-10](), [Source/Directory.Build.props:7]()

## Troubleshooting and Optimization

### Trimming and AOT Settings
The GUI project disables several runtime features to minimize binary size and ensure AOT compatibility [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:13-22]():
*   `InvariantGlobalization`: Set to `true` to reduce binary size by omitting culture-specific data.
*   `EventSourceSupport` & `MetricsSupport`: Set to `false` to trim diagnostic overhead.
*   `OptimizationPreference`: Set to `Size` for the NativeAOT compiler [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:5]().

### Common Issues
*   **Arithmetic Overflows**: Since `CheckForOverflowUnderflow` is `true` [Source/Directory.Build.props:8](), arithmetic that intentionally overflows (common in hashing or checksums) must be wrapped in `unchecked` blocks.
*   **AOT Warnings**: Projects must maintain `IsAotCompatible=true` [Source/Directory.Build.props:6](). Any code using reflection that isn't AOT-safe will trigger build-time warnings that should be resolved using `DynamicallyAccessedMembers` or similar attributes.

Sources: [Source/Directory.Build.props:6-8](), [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:5-22]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetRipper.slnx](AssetRipper.slnx)
- [Source/AssetRipper.AssemblyDumper.Downloader/AssetRipper.AssemblyDumper.Downloader.csproj](Source/AssetRipper.AssemblyDumper.Downloader/AssetRipper.AssemblyDumper.Downloader.csproj)
- [Source/AssetRipper.AssemblyDumper.Downloader/Program.cs](Source/AssetRipper.AssemblyDumper.Downloader/Program.cs)
- [Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/AssetRipper.AssemblyDumper.NativeEnumExtractor.csproj](Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/AssetRipper.AssemblyDumper.NativeEnumExtractor.csproj)
- [Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/Program.cs](Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/Program.cs)
- [Source/AssetRipper.AssemblyDumper.NuGetFixer/AssetRipper.AssemblyDumper.NuGetFixer.csproj](Source/AssetRipper.AssemblyDumper.NuGetFixer/AssetRipper.AssemblyDumper.NuGetFixer.csproj)
- [Source/AssetRipper.AssemblyDumper.NuGetFixer/Program.cs](Source/AssetRipper.AssemblyDumper.NuGetFixer/Program.cs)
- [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj](Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass998_SaveAssembly.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass998_SaveAssembly.cs)
- [Source/AssetRipper.Assets/AssetRipper.Assets.csproj](Source/AssetRipper.Assets/AssetRipper.Assets.csproj)
- [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj](Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj)
- [Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj](Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj)
- [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj](Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj)
- [Source/AssetRipper.IO.Files/FileSystem.cs](Source/AssetRipper.IO.Files/FileSystem.cs)
- [Source/AssetRipper.IO.Files/Streams/Smart/SmartStream.cs](Source/AssetRipper.IO.Files/Streams/Smart/SmartStream.cs)
- [Source/AssetRipper.Import/AssetRipper.Import.csproj](Source/AssetRipper.Import/AssetRipper.Import.csproj)
- [Source/AssetRipper.Import/Structure/ZipExtractor.cs](Source/AssetRipper.Import/Structure/ZipExtractor.cs)
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs](Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs)
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj](Source/AssetRipper.Processing/AssetRipper.Processing.csproj)
- [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj](Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj)
- [Source/AssetRipper.SourceGenerated.Extensions/EditorSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/EditorSettingsExtensions.cs)
- [Source/AssetRipper.Tools.DependenceGrapher/AssetRipper.Tools.DependenceGrapher.csproj](Source/AssetRipper.Tools.DependenceGrapher/AssetRipper.Tools.DependenceGrapher.csproj)
- [Source/AssetRipper.Tools.RawTextureExtractor/AssetRipper.Tools.RawTextureExtractor.csproj](Source/AssetRipper.Tools.RawTextureExtractor/AssetRipper.Tools.RawTextureExtractor.csproj)
- [Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj](Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj)
- [docs/docfx.json](docs/docfx.json)

</details>



This page provides a comprehensive overview of the AssetRipper codebase organization. It explains how the solution is structured, the purpose of different project categories, core projects, GUI projects, export modules, the assembly dumper subsystem, the configuration project, and inter-project dependencies.

## Overall Solution Structure

AssetRipper is organized as a .NET solution comprising multiple projects targeting `.net10.0`. The architecture follows a three-tier pipeline: **Import** (loading files), **Process** (transforming data), and **Export** (generating output).

### Core Pipeline Flow
The data flow starts with raw Unity files and ends with a reconstructed Unity project or primary content, flowing through core libraries, processing pipelines, and export modules.

Title: Core Pipeline Flow
```mermaid
flowchart TD
    subgraph "CorePipeline"
        Assets["AssetRipper.Assets.csproj"]
        Import["AssetRipper.Import.csproj"]
        Processing["AssetRipper.Processing.csproj"]
        Export["AssetRipper.Export.csproj"]
        Yaml["AssetRipper.Yaml.csproj"]
        SerLogic["AssetRipper.SerializationLogic.csproj"]
        IOFiles["AssetRipper.IO.Files.csproj"]
    end
    
    subgraph "ExportModules"
        Audio["AssetRipper.Export.Modules.Audio.csproj"]
    end
    
    subgraph "Subsystems"
        AssemblyDumper["AssetRipper.AssemblyDumper.csproj"]
        Config["AssetRipper.Configuration.csproj"]
    end
    
    Assets --> IOFiles
    Import --> Assets
    Import --> SerLogic
    Import --> Config
    Processing --> Import
    Export --> Processing
    Export --> Yaml
    Audio --> Export
    AssemblyDumper --> Assets
```
Sources: [Source/AssetRipper.Import/AssetRipper.Import.csproj:20-25](), [Source/AssetRipper.Assets/AssetRipper.Assets.csproj:9-10](), [Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj:20-21]()

## Project Categories

The solution uses a centralized build system where all build outputs are redirected to custom directories under `0Bins` to keep the source tree clean.

| Category | Description | Key Projects |
|----------|-------------|--------------|
| **Core Libraries** | Fundamental logic for asset manipulation, serialization, and pipeline orchestration. | `AssetRipper.Assets`, `AssetRipper.Import`, `AssetRipper.Processing`, `AssetRipper.Export`, `AssetRipper.IO.Files`, `AssetRipper.Yaml`, `AssetRipper.SerializationLogic` |
| **Export Modules** | Specialized logic for converting specific Unity components (Audio, Textures, Models). | `AssetRipper.Export.Modules.Audio` |
| **Assembly Management** | Subsystem for handling Mono/IL2Cpp scripting backends, script type resolution, and C# assembly dumping. | `AssetRipper.SerializationLogic`, `AssetRipper.AssemblyDumper`, `AssetRipper.AssemblyDumper.Utils`, `AssetRipper.DocExtraction` |
| **Configuration** | Centralized settings management used across import, processing, and export pipelines. | `AssetRipper.Configuration` |

Sources: [Source/AssetRipper.Import/AssetRipper.Import.csproj:4-5](), [Source/AssetRipper.Assets/AssetRipper.Assets.csproj:4-5](), [Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj:4-5](), [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:4-6]()

## Core Pipeline Implementation

### AssetRipper.IO.Files
Provides file I/O primitives, compression and decompression handlers for LZ4, Zstd, and SharpCompress archive utilities (such as `ZipExtractor` handling zip, apk, xapk, and obb archives) [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:10-15](), [Source/AssetRipper.Import/Structure/ZipExtractor.cs:25-52]().

### AssetRipper.Assets
Defines the internal asset representation and the Unity object model (`UnityObjectBase`, `UnityAssetBase`, `PPtr`). It depends directly on `AssetRipper.IO.Files` [Source/AssetRipper.Assets/AssetRipper.Assets.csproj:9-10]().

### AssetRipper.Import
The entry point for raw data processing. It handles the initial parsing of Unity bundles, serialized files, and compressed archives.
- **Dependencies**: References `AssetRipper.Assets`, `AssetRipper.Configuration`, `AssetRipper.Numerics`, `AssetRipper.SerializationLogic`, and `AssetRipper.SourceGenerated.Extensions` [Source/AssetRipper.Import/AssetRipper.Import.csproj:20-25]().
- **External Packages**: Utilizes packages such as `AsmResolver.DotNet`, `AssetRipper.Cpp2IL.Core`, `AssetRipper.Mining.PredefinedAssets`, `AssetRipper.Tpk`, and `Basic.Reference.Assemblies.Net100` [Source/AssetRipper.Import/AssetRipper.Import.csproj:10-17]().

### AssetRipper.Processing
Handles asset transformation via the `IAssetProcessor` pipeline. It performs complex operations such as static mesh separation, prefab outlining, and assembly modification.
- **Compilation**: Enables compiler-generated files and integrates with `AssetRipper.Processing.SourceGenerator` [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:6-15]().
- **Dependencies**: References `AssetRipper.Import` and uses `AssetRipper.CIL` [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:10-14]().

### AssetRipper.Yaml
Provides low-level YAML serialization primitives and writers independent of specific Unity objects [Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj:9-10]().

### AssetRipper.SerializationLogic
Handles script type resolution, serialization rules, and managed type mappings between assemblies and Unity data structures [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:8-11]().

Sources: [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:10-15](), [Source/AssetRipper.Assets/AssetRipper.Assets.csproj:9-10](), [Source/AssetRipper.Import/AssetRipper.Import.csproj:10-25](), [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:6-15](), [Source/AssetRipper.Yaml/AssetRipper.Yaml.csproj:9-10](), [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:8-11]()

## AssemblyDumper Subsystem

The `AssemblyDumper` is a specialized subsystem used to parse, analyze, and dump managed assemblies and type metadata from Unity applications.

| Project | Purpose |
|---------|---------|
| `AssetRipper.AssemblyDumper` | Standalone executable project responsible for core assembly dumping logic and execution passes like `Pass998_SaveAssembly` [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj:4-23]() |
| `AssetRipper.AssemblyDumper.Utils` | Shared utilities used across assembly extraction and documentation generation [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj:14-14]() |
| `AssetRipper.DocExtraction` | Extracts documentation and type signatures from assemblies or type tree packages [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj:1-17]() |
| `AssetRipper.AssemblyDumper.Downloader` | Utility executable for downloading dependencies and metadata required for assembly dumping [Source/AssetRipper.AssemblyDumper.Downloader/AssetRipper.AssemblyDumper.Downloader.csproj:4-11]() |
| `AssetRipper.AssemblyDumper.NuGetFixer` | Standalone tool for fixing NuGet reference paths in dumped assemblies [Source/AssetRipper.AssemblyDumper.NuGetFixer/AssetRipper.AssemblyDumper.NuGetFixer.csproj:4-11]() |

Sources: [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj:4-23](), [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj:1-17](), [Source/AssetRipper.AssemblyDumper.Downloader/AssetRipper.AssemblyDumper.Downloader.csproj:4-11](), [Source/AssetRipper.AssemblyDumper.NuGetFixer/AssetRipper.AssemblyDumper.NuGetFixer.csproj:4-11]()

## Inter-Project Dependencies (Code Entity Space)

The following diagram bridges natural language descriptions to actual code entities, mapping key projects in the solution to their specific project references and external package dependencies.

Title: Inter-Project Dependencies Map
```mermaid
graph TD
    subgraph "CoreProjects"
        Import["AssetRipper.Import.csproj"]
        Processing["AssetRipper.Processing.csproj"]
        SerLogic["AssetRipper.SerializationLogic.csproj"]
        Assets["AssetRipper.Assets.csproj"]
        IOFiles["AssetRipper.IO.Files.csproj"]
        Yaml["AssetRipper.Yaml.csproj"]
    end

    subgraph "ExportModulesAndSubsystems"
        AudioModule["AssetRipper.Export.Modules.Audio.csproj"]
        AssemblyDumperProj["AssetRipper.AssemblyDumper.csproj"]
        DocExtraction["AssetRipper.DocExtraction.csproj"]
    end

    Assets -- "ProjectReference" --> IOFiles
    Import -- "ProjectReference" --> SerLogic
    Import -- "ProjectReference" --> Assets
    Processing -- "ProjectReference" --> Import
    DocExtraction -- "ProjectReference" --> AssemblyDumperUtils["AssetRipper.AssemblyDumper.Utils.csproj"]
    AssemblyDumperProj -- "ProjectReference" --> Assets
    AssemblyDumperProj -- "ProjectReference" --> DocExtraction
    AudioModule -- "ProjectReference" --> Export["AssetRipper.Export.csproj"]
    
    subgraph "ExternalPackages"
        AsmRes["AsmResolver.DotNet"]
        Cpp2IL["AssetRipper.Cpp2IL.Core"]
        Tpk["AssetRipper.Tpk"]
        Fmod["Fmod5Sharp"]
    end
    
    Import -- "PackageReference" --> AsmRes
    Import -- "PackageReference" --> Cpp2IL
    Import -- "PackageReference" --> Tpk
    AudioModule -- "PackageReference" --> Fmod
```
Sources: [Source/AssetRipper.Import/AssetRipper.Import.csproj:10-25](), [Source/AssetRipper.Assets/AssetRipper.Assets.csproj:9-10](), [Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj:9-20](), [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj:10-23](), [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj:14-15]()

## Build Organization and Testing

- **Output Redirection**: Projects define custom output paths pointing to `..\0Bins\...` to keep build artifacts organized outside source directories [Source/AssetRipper.Import/AssetRipper.Import.csproj:4-5](), [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj:5-6]().
- **Compilation Settings**: Specific projects like `AssetRipper.Import` and `AssetRipper.Processing` enable compiler-generated file emission and unsafe code blocks to interact with native memory streams and low-level parsing structures [Source/AssetRipper.Import/AssetRipper.Import.csproj:6]() [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:6]().

Sources: [Source/AssetRipper.Import/AssetRipper.Import.csproj:4-6](), [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj:5-6](), [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:4-6]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/docfx_build.yml](.github/workflows/docfx_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj](Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [nuget.config](nuget.config)

</details>



## Purpose and Scope

This document describes AssetRipper's Continuous Integration and Continuous Deployment (CI/CD) infrastructure implemented through GitHub Actions workflows and Dependabot. It covers the automated build matrix for six platform targets, testing workflows, NativeAOT binary analysis, documentation generation, and dependency management. The pipeline is designed to support .NET 10 development and NativeAOT compatibility, ensuring that the tool remains functional across Windows, Linux, and macOS for both x64 and ARM64 architectures.

Sources:
- [.github/workflows/publish.yml:1-24]()
- [.github/workflows/test.yml:1-12]()

## Workflow Architecture

AssetRipper's CI/CD system consists of several primary workflows that execute in response to different trigger events. Most workflows target the `master` branch and utilize the latest .NET 10 SDK.

### Workflow Event Mapping

The following diagram maps GitHub Action workflows to their triggers and system outputs:

```mermaid
graph TB
    subgraph "Trigger_Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
        WorkflowDispatch["Manual Trigger<br/>(workflow_dispatch)"]
        Schedule["Weekly Schedule<br/>(Sunday 00:00 UTC)"]
    end
    
    subgraph "Workflows"
        PublishWorkflow[".github/workflows/publish.yml<br/>Multi-Platform Build"]
        TestWorkflow[".github/workflows/test.yml<br/>Build & Test"]
        AnalysisWorkflow[".github/workflows/analysis.yml<br/>NativeAOT Analysis"]
        DocFXWorkflow[".github/workflows/docfx_build.yml<br/>Documentation Build"]
    end
    
    subgraph "Outputs"
        Artifacts["Build Artifacts<br/>6 Platform Binaries"]
        TestResults["Test Results"]
        AnalysisFiles["Analysis Files<br/>.mstat & .dgml.xml"]
        DocSite["Documentation Site<br/>GitHub Pages"]
    end
    
    PushMaster --> PublishWorkflow
    PushMaster --> TestWorkflow
    PushMaster --> DocFXWorkflow
    
    PullRequest --> PublishWorkflow
    PullRequest --> TestWorkflow
    PullRequest --> DocFXWorkflow
    
    WorkflowDispatch --> PublishWorkflow
    WorkflowDispatch --> AnalysisWorkflow
    WorkflowDispatch --> DocFXWorkflow
    
    Schedule --> AnalysisWorkflow
    Schedule --> DocFXWorkflow
    
    PublishWorkflow --> Artifacts
    TestWorkflow --> TestResults
    AnalysisWorkflow --> AnalysisFiles
    DocFXWorkflow --> DocSite
```

Sources:
- [.github/workflows/publish.yml:3-9]()
- [.github/workflows/test.yml:3-7]()
- [.github/workflows/analysis.yml:3-6]()
- [.github/workflows/docfx_build.yml:3-16]()

## Publish Workflow

The `publish.yml` workflow is the primary delivery pipeline. It builds NativeAOT-compiled versions of the `AssetRipper.GUI.Free` project.

### Build Matrix Configuration

The workflow uses a matrix strategy to parallelize builds across six platform/architecture combinations:

| Configuration | OS | Runtime Identifier (RID) | Executable Name | Archive |
|--------------|----|--------------------|-----------------|---------|
| `win_x64` | `windows-latest` | `win-x64` | `AssetRipper.GUI.Free.exe` | `zip` |
| `win_arm64` | `windows-latest` | `win-arm64` | `AssetRipper.GUI.Free.exe` | `zip` |
| `linux_x64` | `ubuntu-22.04` | `linux-x64` | `AssetRipper.GUI.Free` | `tar` |
| `linux_arm64` | `ubuntu-22.04-arm` | `linux-arm64` | `AssetRipper.GUI.Free` | `tar` |
| `mac_x64` | `macos-14` | `osx-x64` | `AssetRipper.GUI.Free` | `tar` |
| `mac_arm64` | `macos-14` | `osx-arm64` | `AssetRipper.GUI.Free` | `tar` |

Sources:
- [.github/workflows/publish.yml:14-22]()

### Workflow Implementation

The workflow executes a standardized set of steps to produce artifacts in the `0Bins` directory. For non-Windows platforms, it creates a `.tar.xz` archive containing the executable, DLLs, and shared libraries.

```mermaid
graph LR
    Checkout["actions/checkout@v7<br/>Clone Repository"]
    SetupDotNet["actions/setup-dotnet@v6<br/>Install .NET 10.0.x"]
    Publish["dotnet publish<br/>-c Release<br/>-r runtime"]
    Timestamp["Generate compile_time.txt<br/>date -u"]
    ArchiveZip["Upload Zip Artifact<br/>(Windows)"]
    ArchiveTar["Create .tar.xz<br/>(Linux/Mac)"]
    Upload["actions/upload-artifact@v7"]
    
    Checkout --> SetupDotNet
    SetupDotNet --> Publish
    Publish --> Timestamp
    Timestamp --> ArchiveZip
    Timestamp --> ArchiveTar
    ArchiveZip --> Upload
    ArchiveTar --> Upload
```

Sources:
- [.github/workflows/publish.yml:24-68]()

### NativeAOT Compilation Settings

The `dotnet publish` command targets the `AssetRipper.GUI.Free` project. Global build settings from `Directory.Build.props` and project-specific settings in `AssetRipper.GUI.Free.csproj` control the compilation. The project uses `PublishAot` and optimizes for size.

| Property | Value | Source |
|----------|-------|--------|
| `TargetFramework` | `net10.0` | `Directory.Build.props` |
| `IsAotCompatible` | `true` | `Directory.Build.props` |
| `PublishAot` | `true` | `AssetRipper.GUI.Free.csproj` |
| `OptimizationPreference` | `Size` | `AssetRipper.GUI.Free.csproj` |
| `CheckForOverflowUnderflow` | `true` | `Directory.Build.props` |
| `InvariantGlobalization` | `true` | `AssetRipper.GUI.Free.csproj` |

Sources:
- [Source/Directory.Build.props:3-8]()
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:5-6]()
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:18-18]()

## Test Workflow

The `test.yml` workflow validates code integrity. It runs on `ubuntu-latest` and executes standard .NET build and test operations.

```mermaid
graph LR
    Step1["actions/checkout@v7"]
    Step2["actions/setup-dotnet@v6<br/>.NET 10.0.x"]
    Step3["dotnet build"]
    Step4["dotnet test"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
```

Sources:
- [.github/workflows/test.yml:11-24]()

## NativeAOT Binary Analysis

The `analysis.yml` workflow provides deep diagnostics into the compiled NativeAOT binary to monitor metadata overhead and dependency bloat.

### Analysis Execution

The workflow injects specific MSBuild properties into the publish command for the `linux-x64` target:
`dotnet publish -c Release -r linux-x64 "/p:IlcGenerateMstatFile=true;IlcGenerateDgmlFile=true"`

| Output Type | Extension | Description |
|-------------|-----------|-------------|
| Managed Stats | `.mstat` | Contains information about type sizes and method metadata. |
| Dependency Graph | `.dgml.xml` | A visualizable graph showing why specific code was included in the AOT binary. |

Sources:
- [.github/workflows/analysis.yml:31-33]()
- [.github/workflows/analysis.yml:44-45]()

## Documentation and Static Assets

### DocFX Build
The `docfx_build.yml` workflow generates the documentation site. It installs the `docfx` dotnet tool, restores dependencies, and processes the `docs/docfx.json` configuration. The resulting `./docs/_site` is uploaded to GitHub Pages.

Sources:
- [.github/workflows/docfx_build.yml:42-56]()
- [.github/workflows/docfx_build.yml:79-82]()

### Artifact Generation to 0Bins
AssetRipper uses a consolidated output structure. The `Directory.Build.props` file sets `AppendTargetFrameworkToOutputPath` to `false`, and the `AssetRipper.GUI.Free.csproj` file defines custom `OutputPath` and `IntermediateOutputPath` pointing to the `0Bins` directory.

```mermaid
graph TD
    subgraph "Output_Structure"
        Root["Source/0Bins/"]
        GUI["AssetRipper.GUI.Free/"]
        Config["Release/"]
        Runtime["win-x64/publish/"]
        Obj["obj/AssetRipper.GUI.Free/"]
    end
    
    Root --> GUI
    Root --> Obj
    GUI --> Config
    Config --> Runtime
    Runtime --> Binaries["AssetRipper.GUI.Free.exe + DLLs + compile_time.txt"]
```

Sources:
- [Source/Directory.Build.props:7-7]()
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:9-10]()
- [.github/workflows/publish.yml:41-53]()

## Dependency Management Workflows

### Dependabot Configuration
Managed via [.github/dependabot.yml](), Dependabot checks daily for updates across NuGet packages and GitHub Actions. It groups related packages (such as `NUnit` and `AsmResolver`) and ignores specific compiler/runtime packages like `Microsoft.NET.ILLink.Tasks`, `Microsoft.DotNet.ILCompiler`, and IL2Cpp core modules to prevent unsupported automatic updates.

Sources:
- [.github/dependabot.yml:1-34]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.Tests/AssetRipper.AssemblyDumper.Tests.csproj](Source/AssetRipper.AssemblyDumper.Tests/AssetRipper.AssemblyDumper.Tests.csproj)
- [Source/AssetRipper.Assets.Tests/AssetResolutionTests.cs](Source/AssetRipper.Assets.Tests/AssetResolutionTests.cs)
- [Source/AssetRipper.Assets.Tests/AssetRipper.Assets.Tests.csproj](Source/AssetRipper.Assets.Tests/AssetRipper.Assets.Tests.csproj)
- [Source/AssetRipper.Assets.Tests/FileResolutionTests.cs](Source/AssetRipper.Assets.Tests/FileResolutionTests.cs)
- [Source/AssetRipper.Assets.Tests/GameBundleTests.cs](Source/AssetRipper.Assets.Tests/GameBundleTests.cs)
- [Source/AssetRipper.Assets.Tests/PPtrAccessListTests.cs](Source/AssetRipper.Assets.Tests/PPtrAccessListTests.cs)
- [Source/AssetRipper.Assets.Tests/PPtrTests.cs](Source/AssetRipper.Assets.Tests/PPtrTests.cs)
- [Source/AssetRipper.GUI.Web.Tests/AssetRipper.GUI.Web.Tests.csproj](Source/AssetRipper.GUI.Web.Tests/AssetRipper.GUI.Web.Tests.csproj)
- [Source/AssetRipper.IO.Files.Tests/AssetRipper.IO.Files.Tests.csproj](Source/AssetRipper.IO.Files.Tests/AssetRipper.IO.Files.Tests.csproj)
- [Source/AssetRipper.IO.Files.Tests/FileStreamTests.cs](Source/AssetRipper.IO.Files.Tests/FileStreamTests.cs)
- [Source/AssetRipper.IO.Files.Tests/GZipFileTests.cs](Source/AssetRipper.IO.Files.Tests/GZipFileTests.cs)
- [Source/AssetRipper.IO.Files.Tests/SerializedFileTests.cs](Source/AssetRipper.IO.Files.Tests/SerializedFileTests.cs)
- [Source/AssetRipper.IO.Files.Tests/WebFileTests.cs](Source/AssetRipper.IO.Files.Tests/WebFileTests.cs)
- [Source/AssetRipper.Numerics.Tests/AssetRipper.Numerics.Tests.csproj](Source/AssetRipper.Numerics.Tests/AssetRipper.Numerics.Tests.csproj)
- [Source/AssetRipper.Numerics.Tests/Color32Tests.cs](Source/AssetRipper.Numerics.Tests/Color32Tests.cs)
- [Source/AssetRipper.Numerics.Tests/ColorFloatTests.cs](Source/AssetRipper.Numerics.Tests/ColorFloatTests.cs)
- [Source/AssetRipper.Numerics.Tests/QuaternionTests.cs](Source/AssetRipper.Numerics.Tests/QuaternionTests.cs)
- [Source/AssetRipper.Numerics.Tests/RelativeDistanceTests.cs](Source/AssetRipper.Numerics.Tests/RelativeDistanceTests.cs)
- [Source/AssetRipper.Numerics.Tests/TransformationTests.cs](Source/AssetRipper.Numerics.Tests/TransformationTests.cs)
- [Source/AssetRipper.Numerics/RelativeDistanceMethods.cs](Source/AssetRipper.Numerics/RelativeDistanceMethods.cs)
- [Source/AssetRipper.SerializationLogic.Tests/AssetRipper.SerializationLogic.Tests.csproj](Source/AssetRipper.SerializationLogic.Tests/AssetRipper.SerializationLogic.Tests.csproj)
- [Source/AssetRipper.SerializationLogic.Tests/CyclicalReferenceTests.cs](Source/AssetRipper.SerializationLogic.Tests/CyclicalReferenceTests.cs)
- [Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs](Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs)
- [Source/AssetRipper.SerializationLogic.Tests/SerializableTypes.cs](Source/AssetRipper.SerializationLogic.Tests/SerializableTypes.cs)
- [Source/AssetRipper.Tests/AssetRipper.Tests.csproj](Source/AssetRipper.Tests/AssetRipper.Tests.csproj)
- [Source/AssetRipper.Tests/DictionaryTests.cs](Source/AssetRipper.Tests/DictionaryTests.cs)
- [Source/AssetRipper.Tests/PackedBitVectorTests/QuatVectorTests.cs](Source/AssetRipper.Tests/PackedBitVectorTests/QuatVectorTests.cs)
- [Source/AssetRipper.Tests/VertexDataBlobTests.cs](Source/AssetRipper.Tests/VertexDataBlobTests.cs)
- [Source/AssetRipper.Yaml.Tests/AssetRipper.Yaml.Tests.csproj](Source/AssetRipper.Yaml.Tests/AssetRipper.Yaml.Tests.csproj)
- [Source/AssetRipper.Yaml.Tests/FlowMappingTests.cs](Source/AssetRipper.Yaml.Tests/FlowMappingTests.cs)
- [Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs](Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs)
- [Source/AssetRipper.Yaml.Tests/YamlTagTests.cs](Source/AssetRipper.Yaml.Tests/YamlTagTests.cs)
- [Source/AssetRipper.Yaml/Emitter.cs](Source/AssetRipper.Yaml/Emitter.cs)
- [Source/AssetRipper.Yaml/Extensions/ReverseHexString.cs](Source/AssetRipper.Yaml/Extensions/ReverseHexString.cs)
- [Source/AssetRipper.Yaml/YAMLNode.cs](Source/AssetRipper.Yaml/YAMLNode.cs)
- [Source/AssetRipper.Yaml/YAMLTag.cs](Source/AssetRipper.Yaml/YAMLTag.cs)
- [Source/AssetRipper.Yaml/YamlScalarNode.StringNode.cs](Source/AssetRipper.Yaml/YamlScalarNode.StringNode.cs)

</details>



This page documents the testing infrastructure in AssetRipper, explaining how tests are organized, executed using **TUnit**, and how to create new tests. For information about building the project from source, see [Building from Source]().

## Testing Framework Overview

AssetRipper uses **TUnit** Version `1.78.0` for test execution across all test assemblies. All test projects are compiled as executable console applications (`<OutputType>Exe</OutputType>`) with `<IsPackable>false</IsPackable>` to prevent them from being published as NuGet packages.

### Test Infrastructure Dependencies

The following diagram shows the relationship between the TUnit framework package and the various test projects within the solution.

```mermaid
graph TD
    subgraph "NuGet Packages"
        TUnit["TUnit 1.78.0"]
    end
    
    subgraph "Test Projects"
        AssetsTests["AssetRipper.Assets.Tests"]
        CoreTests["AssetRipper.Tests"]
        IOTests["AssetRipper.IO.Files.Tests"]
        NumericsTests["AssetRipper.Numerics.Tests"]
        SerializationTests["AssetRipper.SerializationLogic.Tests"]
        YamlTests["AssetRipper.Yaml.Tests"]
        WebTests["AssetRipper.GUI.Web.Tests"]
        DumperTests["AssetRipper.AssemblyDumper.Tests"]
    end
    
    TUnit --> AssetsTests & CoreTests & IOTests & NumericsTests & SerializationTests & YamlTests & WebTests & DumperTests
```

Sources: [Source/AssetRipper.Assets.Tests/AssetRipper.Assets.Tests.csproj:4-12](), [Source/AssetRipper.Tests/AssetRipper.Tests.csproj:4-12](), [Source/AssetRipper.IO.Files.Tests/AssetRipper.IO.Files.Tests.csproj:4-12](), [Source/AssetRipper.Numerics.Tests/AssetRipper.Numerics.Tests.csproj:4-12](), [Source/AssetRipper.SerializationLogic.Tests/AssetRipper.SerializationLogic.Tests.csproj:4-16](), [Source/AssetRipper.Yaml.Tests/AssetRipper.Yaml.Tests.csproj:4-12](), [Source/AssetRipper.GUI.Web.Tests/AssetRipper.GUI.Web.Tests.csproj:4-12](), [Source/AssetRipper.AssemblyDumper.Tests/AssetRipper.AssemblyDumper.Tests.csproj:4-12]()

## Test Project Structure

Each major module has a corresponding test project located under the `Source/` directory. Test projects follow the naming convention `AssetRipper.[ProjectName].Tests`.

### Test Projects and Their References

| Test Project | Project References | Special Configuration |
|--------------|-------------------|----------------------|
| `AssetRipper.Assets.Tests` | `AssetRipper.Assets`, `AssetRipper.SourceGenerated.Extensions` | Standard output paths |
| `AssetRipper.Tests` | `AssetRipper.Export.PrimaryContent`, `AssetRipper.Export.UnityProjects`, `UnityEngine` | `IsAotCompatible: false` |
| `AssetRipper.IO.Files.Tests` | `AssetRipper.IO.Files` | Standard output paths |
| `AssetRipper.Numerics.Tests` | `AssetRipper.Numerics` | Standard output paths |
| `AssetRipper.SerializationLogic.Tests` | `AssetRipper.SerializationLogic`, `UnityEngine` | `IsAotCompatible: false`, `AllowUnsafeBlocks`, disables CS0169/CS0649 |
| `AssetRipper.Yaml.Tests` | `AssetRipper.Yaml` | Standard output paths |
| `AssetRipper.GUI.Web.Tests` | `AssetRipper.GUI.Web` | Standard output paths |
| `AssetRipper.AssemblyDumper.Tests` | `AssetRipper.AssemblyDumper` | Standard output paths |

### Project Configuration

All test projects share a standardized build output structure:
- `OutputPath`: `..\0Bins\Other\[ProjectName]\$(Configuration)\`
- `IntermediateOutputPath`: `..\0Bins\obj\[ProjectName]\$(Configuration)\`

Projects like `AssetRipper.Tests` and `AssetRipper.SerializationLogic.Tests` explicitly disable Native AOT compatibility (`<IsAotCompatible>false</IsAotCompatible>`) because they test components that rely heavily on reflection or dynamic runtime behaviors.

Sources: [Source/AssetRipper.Assets.Tests/AssetRipper.Assets.Tests.csproj:5-7,14-17](), [Source/AssetRipper.Tests/AssetRipper.Tests.csproj:5-8,15-19](), [Source/AssetRipper.IO.Files.Tests/AssetRipper.IO.Files.Tests.csproj:5-7,14-16](), [Source/AssetRipper.Numerics.Tests/AssetRipper.Numerics.Tests.csproj:5-7,14-16](), [Source/AssetRipper.SerializationLogic.Tests/AssetRipper.SerializationLogic.Tests.csproj:5-12,18-21](), [Source/AssetRipper.Yaml.Tests/AssetRipper.Yaml.Tests.csproj:5-7,14-16](), [Source/AssetRipper.GUI.Web.Tests/AssetRipper.GUI.Web.Tests.csproj:5-7,14-16](), [Source/AssetRipper.AssemblyDumper.Tests/AssetRipper.AssemblyDumper.Tests.csproj:5-7,14-16]()

## Key Test Implementations

### YAML Scalar Node and Emitter Testing
The `AssetRipper.Yaml.Tests` project verifies the correct emission, escaping, and formatting of YAML scalar nodes through tests implemented in `YamlScalarNodeTests.cs`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Verify special character escaping like null and EOT"]
        R2["Ensure invariant decimal formatting for floats across cultures"]
        R3["Verify numeric list hex conversion and formatting"]
    end

    subgraph "Code Entity Space (Implementation)"
        YSN["YamlScalarNode"]
        EM["Emitter"]
        RHS["ReverseHexString"]
    end

    subgraph "Code Entity Space (Tests)"
        YNT["YamlScalarNodeTests.cs"]
        NC["NullCharacterIsDoubleQuotedAndEscaped()"]
        FC["FloatUsesInvariantDecimalSeparator()"]
        NLT["ByteListTest() / NumericListTest()"]
    end

    R1 --> YNT
    R2 --> YNT
    R3 --> YNT
    YSN -.-> NC
    EM -.-> FC
    RHS -.-> NLT
    YNT --> NC
    YNT --> FC
    YNT --> NLT
```

- **Special Characters and Quoting**: `NullCharacterIsDoubleQuotedAndEscaped()` and `EndOfTextCharacterCausesDoubleQuoting()` validate that control characters are correctly wrapped in double quotes and escaped [Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs:8-27]().
- **Culture Invariance**: `FloatUsesInvariantDecimalSeparator()` temporarily modifies `CultureInfo.CurrentCulture` to verify that floating-point serialization uses invariant decimal formatting [Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs:49-62]().
- **Numeric Lists**: `ByteListTest()` and other numeric list tests ensure that arrays of primitive types convert to expected hex string representations via helper routines [Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs:65-90]().

Sources: [Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs:6-90](), [Source/AssetRipper.Yaml/Emitter.cs:226-234](), [Source/AssetRipper.Yaml/Extensions/ReverseHexString.cs:11-71]()

### Field Serialization and Script Logic Testing
The `AssetRipper.SerializationLogic.Tests` project validates how fields, modifiers (`[NonSerialized]`, `[SerializeField]`), generics, and pointer-to-pointer references (`PPtr`) are discriminated and serialized across different Unity versions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Verify private and public field discrimination with attributes"]
        R2["Ensure generic type serialization respects Unity version boundaries"]
        R3["Verify PPtr reference handling across derived types"]
    end

    subgraph "Code Entity Space (Implementation)"
        ST["SerializableTypes"]
        SS["SerializableType"]
    end

    subgraph "Code Entity Space (Tests)"
        FST["FieldSerializationTests.cs"]
        PFC["PrivateFieldsAreCorrectlyDiscriminated()"]
        GSS["GenericInstanceSerializationStartedWithUnity2020()"]
        PPS["DeserializationSupportsPPtrFields()"]
    end

    R1 --> FST
    R2 --> FST
    R3 --> FST
    ST -.-> PFC
    ST -.-> GSS
    SS -.-> PPS
    FST --> PFC
    FST --> GSS
    FST --> PPS
```

- **Field Discrimination**: `PrivateFieldsAreCorrectlyDiscriminated()` and `PublicFieldsAreCorrectlyDiscriminated()` check that fields marked with `[SerializeField]` or default visibility rules are properly included or excluded in `SerializableType` structures [Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs:6-40]().
- **Version-Gated Serialization**: Tests such as `GenericInstanceSerializationStartedWithUnity2020()` and `LongIntegerSerializationStartedWithUnity2017()` use TUnit `[Arguments]` to verify that specific language features are enabled or disabled depending on the target `UnityVersion` [Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs:92-113,175-198]().
- **Pointer References**: `DeserializationSupportsPPtrFields()` confirms that various MonoBehaviour and Object reference fields correctly resolve to `SerializablePointerType.Shared` [Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs:152-167]().

Sources: [Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs:6-206]()

## Creating New Tests

To add new tests to AssetRipper using TUnit:

1. **Locate the Project**: Select the appropriate `.Tests` project (e.g., `AssetRipper.Yaml.Tests` or `AssetRipper.SerializationLogic.Tests`).
2. **Define Test Class**: Create a test class and annotate test methods with the `[Test]` attribute.
3. **Use TUnit Assertions**: Use `await Assert.That(...).IsEqualTo(...)` for assertions. Parametrized tests can be constructed using `[Arguments(...)]`.

Sources: [Source/AssetRipper.Yaml.Tests/YamlScalarNodeTests.cs:6-90](), [Source/AssetRipper.SerializationLogic.Tests/FieldSerializationTests.cs:6-206]()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Localizations/ar.json](Localizations/ar.json)
- [Localizations/de.json](Localizations/de.json)
- [Localizations/el.json](Localizations/el.json)
- [Localizations/es.json](Localizations/es.json)
- [Localizations/fa.json](Localizations/fa.json)
- [Localizations/fr.json](Localizations/fr.json)
- [Localizations/id.json](Localizations/id.json)
- [Localizations/it.json](Localizations/it.json)
- [Localizations/ja.json](Localizations/ja.json)
- [Localizations/ko.json](Localizations/ko.json)
- [Localizations/nl.json](Localizations/nl.json)
- [Localizations/pl.json](Localizations/pl.json)
- [Localizations/pt_BR.json](Localizations/pt_BR.json)
- [Localizations/ro.json](Localizations/ro.json)
- [Localizations/ru.json](Localizations/ru.json)
- [Localizations/tr.json](Localizations/tr.json)
- [Localizations/uk.json](Localizations/uk.json)
- [Localizations/zh_Hans.json](Localizations/zh_Hans.json)
- [Localizations/zh_Hant.json](Localizations/zh_Hant.json)
- [Source/AssetRipper.GUI.Licensing.SourceGenerator/LicensesGenerator.cs](Source/AssetRipper.GUI.Licensing.SourceGenerator/LicensesGenerator.cs)
- [Source/AssetRipper.GUI.Localizations.SourceGenerator/DictionarySerializerContext.cs](Source/AssetRipper.GUI.Localizations.SourceGenerator/DictionarySerializerContext.cs)
- [Source/AssetRipper.GUI.Localizations.SourceGenerator/LanguageCodesGenerator.cs](Source/AssetRipper.GUI.Localizations.SourceGenerator/LanguageCodesGenerator.cs)
- [Source/AssetRipper.GUI.Localizations.SourceGenerator/LocalizationGenerator.cs](Source/AssetRipper.GUI.Localizations.SourceGenerator/LocalizationGenerator.cs)
- [Source/AssetRipper.GUI.Web/Documentation/SortDocumentPathsTransformer.cs](Source/AssetRipper.GUI.Web/Documentation/SortDocumentPathsTransformer.cs)

</details>



This page documents AssetRipper's multi-language localization system, which provides translations for the user interface across multiple supported languages. The system utilizes compile-time source generation to transform JSON language dictionaries into type-safe C# properties, enabling runtime language switching without raw string literals.

## System Architecture

AssetRipper's localization architecture bridges JSON-based natural language dictionaries with compile-time C# code generation via Roslyn source generators.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        zhHans["zh_Hans.json"]
        ruJson["ru.json"]
        esJson["es.json"]
        ukJson["uk.json"]
    end
    
    subgraph "CodeEntitySpace"
        SourceGenProj["AssetRipper.GUI.Localizations.SourceGenerator.csproj"]
        LocalizationGen["LocalizationGenerator.cs"]
        LanguageCodesGen["LanguageCodesGenerator.cs"]
        GeneratedProps["Generated C# Properties"]
    end
    
    zhHans --> SourceGenProj
    ruJson --> SourceGenProj
    esJson --> SourceGenProj
    ukJson --> SourceGenProj
    SourceGenProj --> LocalizationGen
    SourceGenProj --> LanguageCodesGen
    LocalizationGen --> GeneratedProps
    LanguageCodesGen --> GeneratedProps
```

**Sources:**
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-25]()`
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/LocalizationGenerator.cs:1-50]()`
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/LanguageCodesGenerator.cs:1-50]()`
- `[Localizations/zh_Hans.json:1-128]()`
- `[Localizations/ru.json:1-103]()`
- `[Localizations/es.json:1-118]()`
- `[Localizations/uk.json:1-111]()`

## Language Files Structure

Language files are stored as JSON documents in the root `Localizations/` directory. Each file follows the naming convention `{languageCode}.json` where the language code uses ISO formatting with optional regional specifiers.

**Supported Language Files:**
- Simplified Chinese: `[Localizations/zh_Hans.json:1-128]()`
- Traditional Chinese: `[Localizations/zh_Hant.json:1-129]()`
- Russian: `[Localizations/ru.json:1-103]()`
- Ukrainian: `[Localizations/uk.json:1-111]()`
- French: `[Localizations/fr.json:1-99]()`
- Japanese: `[Localizations/ja.json:1-121]()`
- Spanish: `[Localizations/es.json:1-118]()`
- Portuguese (Brazil): `[Localizations/pt_BR.json:1-120]()`
- Turkish: `[Localizations/tr.json:1-105]()`
- Polish: `[Localizations/pl.json:1-103]()`
- German: `[Localizations/de.json:1-101]()`
- Korean: `[Localizations/ko.json:1-132]()`

Each JSON file contains key-value pairs representing translation identifiers and their corresponding localized text strings.

**Sources:**
- `[Localizations/zh_Hans.json:1-10]()`
- `[Localizations/ru.json:1-10]()`
- `[Localizations/es.json:1-10]()`

## Localization Source Generator

The `AssetRipper.GUI.Localizations.SourceGenerator` project implements a C# source generator targeting `netstandard2.0` that reads language JSON files at compile time `[Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-8]()`. It leverages `LocalizationGenerator.cs`, `LanguageCodesGenerator.cs`, and `DictionarySerializerContext.cs` to deserialize dictionaries and emit type-safe code.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        KeyVal["JSONKeyValues"]
    end
    
    subgraph "CodeEntitySpace"
        LocalizationGen["LocalizationGenerator.cs"]
        LanguageCodesGen["LanguageCodesGenerator.cs"]
        DictContext["DictionarySerializerContext.cs"]
        TypeSafeAccessor["TypeSafePropertyAccessors"]
    end
    
    KeyVal --> DictContext
    DictContext --> LocalizationGen
    DictContext --> LanguageCodesGen
    LocalizationGen --> TypeSafeAccessor
    LanguageCodesGen --> TypeSafeAccessor
```

**Sources:**
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-25]()`
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/LocalizationGenerator.cs:1-50]()`
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/LanguageCodesGenerator.cs:1-50]()`
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/DictionarySerializerContext.cs:1-14]()`

## Adding New Translations

To contribute new translations or add an entirely new language:
1. Create a new JSON file in the root `Localizations/` directory using the appropriate language code `[Localizations/zh_Hans.json:1-128]`.
2. Ensure schema and key alignment across files.
3. Rebuild the solution to invoke `LocalizationGenerator` and `LanguageCodesGenerator` via `[Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-25]()`.

**Sources:**
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-25]()`
- `[Source/AssetRipper.GUI.Localizations.SourceGenerator/LocalizationGenerator.cs:1-50]()`
- `[Localizations/zh_Hans.json:1-128]()`

---

# Page: Source Generators

# Source Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Assets/Cloning/AssetEqualityComparer.cs](Source/AssetRipper.Assets/Cloning/AssetEqualityComparer.cs)
- [Source/AssetRipper.Assets/Generics/AccessDictionary.cs](Source/AssetRipper.Assets/Generics/AccessDictionary.cs)
- [Source/AssetRipper.Assets/Generics/AccessDictionaryBase.cs](Source/AssetRipper.Assets/Generics/AccessDictionaryBase.cs)
- [Source/AssetRipper.Assets/Generics/AccessPairBase.cs](Source/AssetRipper.Assets/Generics/AccessPairBase.cs)
- [Source/AssetRipper.Assets/Generics/AssetDictionary.cs](Source/AssetRipper.Assets/Generics/AssetDictionary.cs)
- [Source/AssetRipper.Assets/Generics/AssetPair.cs](Source/AssetRipper.Assets/Generics/AssetPair.cs)
- [Source/AssetRipper.Assets/Generics/ReadOnlyArraySegment.cs](Source/AssetRipper.Assets/Generics/ReadOnlyArraySegment.cs)
- [Source/AssetRipper.Export.UnityProjects/IExportContainer.cs](Source/AssetRipper.Export.UnityProjects/IExportContainer.cs)
- [Source/AssetRipper.GUI.Licensing.SourceGenerator/AssetRipper.GUI.Licensing.SourceGenerator.csproj](Source/AssetRipper.GUI.Licensing.SourceGenerator/AssetRipper.GUI.Licensing.SourceGenerator.csproj)
- [Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj](Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj)
- [Source/AssetRipper.GUI.Localizations/AssetRipper.GUI.Localizations.csproj](Source/AssetRipper.GUI.Localizations/AssetRipper.GUI.Localizations.csproj)
- [Source/AssetRipper.GUI.Localizations/Localization.cs](Source/AssetRipper.GUI.Localizations/Localization.cs)
- [Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj](Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj)
- [Source/AssetRipper.GUI.SourceGenerator/DictionarySerializerContext.cs](Source/AssetRipper.GUI.SourceGenerator/DictionarySerializerContext.cs)
- [Source/AssetRipper.GUI.SourceGenerator/Paths.cs](Source/AssetRipper.GUI.SourceGenerator/Paths.cs)
- [Source/AssetRipper.GUI.SourceGenerator/Program.cs](Source/AssetRipper.GUI.SourceGenerator/Program.cs)
- [Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs](Source/AssetRipper.GUI.SourceGenerator/SettingsPageGenerator.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/BundledAssetsExportModeDropDownSetting.cs](Source/AssetRipper.GUI.Web/Pages/Settings/DropDown/BundledAssetsExportModeDropDownSetting.cs)
- [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj](Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj)
- [Source/AssetRipper.IO.Files/BundleFiles/Node.cs](Source/AssetRipper.IO.Files/BundleFiles/Node.cs)
- [Source/AssetRipper.IO.Files/FileBase.cs](Source/AssetRipper.IO.Files/FileBase.cs)
- [Source/AssetRipper.IO.Files/Streams/Smart/SmartStream.SmartRefCount.cs](Source/AssetRipper.IO.Files/Streams/Smart/SmartStream.SmartRefCount.cs)
- [Source/AssetRipper.Import/Configuration/ImportSettings.cs](Source/AssetRipper.Import/Configuration/ImportSettings.cs)
- [Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs](Source/AssetRipper.Import/Configuration/UnityVersionJsonConverter.cs)
- [Source/AssetRipper.Processing.SourceGenerator/AssetRipper.Processing.SourceGenerator.csproj](Source/AssetRipper.Processing.SourceGenerator/AssetRipper.Processing.SourceGenerator.csproj)
- [Source/AssetRipper.Processing/Configuration/BundledAssetsExportMode.cs](Source/AssetRipper.Processing/Configuration/BundledAssetsExportMode.cs)
- [Source/AssetRipper.SourceGenerated.Extensions.SourceGenerator/AssetRipper.SourceGenerated.Extensions.SourceGenerator.csproj](Source/AssetRipper.SourceGenerated.Extensions.SourceGenerator/AssetRipper.SourceGenerated.Extensions.SourceGenerator.csproj)
- [Source/AssetRipper.SourceGenerated.Extensions/MaterialExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MaterialExtensions.cs)

</details>



## Purpose and Scope

This document explains AssetRipper's C# source generator infrastructure, which performs compile-time code generation to eliminate runtime overhead and enable type-safe access to dynamic data. Source generators analyze project inputs (JSON files, file system definitions, type metadata) during compilation and emit C# code that becomes part of the consuming assembly.

AssetRipper utilizes both **Incremental Source Generators** (running within the Roslyn compiler process) and **Standalone Generator Executables** (running as pre-build steps) to maintain its complex architecture.

Sources: [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:4-7](), [Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj:4-8](), [Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-8](), [Source/AssetRipper.Processing.SourceGenerator/AssetRipper.Processing.SourceGenerator.csproj:1-9](), [Source/AssetRipper.SourceGenerated.Extensions.SourceGenerator/AssetRipper.SourceGenerated.Extensions.SourceGenerator.csproj:1-9]()

## Overview

AssetRipper employs several source generator projects that execute during compilation to generate C# code. These generators eliminate the need for reflection-based lookups, enable compile-time type checking, and improve runtime performance.

| Project | Type | Purpose | Primary Input |
|---------|------|---------|---------------|
| `AssetRipper.GUI.SourceGenerator` | Executable | Generates type-safe settings pages and cleans localization files. | `ExportSettings` metadata and `en_US.json`. |
| `AssetRipper.IO.Files.SourceGenerator` | Executable | Generates the file system abstraction layer (`FileSystem`, `LocalFileSystem`, `VirtualFileSystem`). | `System.IO` API definitions. |
| `AssetRipper.GUI.Localizations.SourceGenerator` | Incremental | Generates type-safe localization keys and language code constants. | JSON language files in `Localizations/`. |
| `AssetRipper.Processing.SourceGenerator` | Incremental | Generates processor registration and discovery code. | `IAssetProcessor` type metadata. |
| `AssetRipper.SourceGenerated.Extensions.SourceGenerator` | Incremental | Generates extension methods for autogenerated asset types. | Unity asset type metadata. |
| `AssetRipper.GUI.Licensing.SourceGenerator` | Incremental | Generates licensing-related infrastructure for the GUI. | Licensing metadata. |

Sources: [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:4-7](), [Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj:4-8](), [Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:1-8](), [Source/AssetRipper.Processing.SourceGenerator/AssetRipper.Processing.SourceGenerator.csproj:1-9](), [Source/AssetRipper.SourceGenerated.Extensions.SourceGenerator/AssetRipper.SourceGenerated.Extensions.SourceGenerator.csproj:1-9](), [Source/AssetRipper.GUI.Licensing.SourceGenerator/AssetRipper.GUI.Licensing.SourceGenerator.csproj:1-8]()

## Architecture and Dependencies

### Generator Infrastructure Comparison

AssetRipper uses two distinct generation patterns:

1. **Incremental Generators**: Implement `IIncrementalGenerator` from `Microsoft.CodeAnalysis`. They run inside the IDE and compiler, providing real-time feedback. Projects like `AssetRipper.GUI.Localizations.SourceGenerator` use `SourceGenerator.Foundations` to simplify this process [Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:16]().
2. **Executable Generators**: Console applications that target `net10.0` or `exe`. They are used when the generation logic requires heavy dependencies (like `AssetRipper.Export.UnityProjects`) that might conflict with the Roslyn analyzer environment. Examples include `AssetRipper.IO.Files.SourceGenerator` [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:4]() and `AssetRipper.GUI.SourceGenerator` [Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj:4]().

### Data Flow: Executable Generators (IO.Files)

Title: IO.Files Generator Pipeline
```mermaid
graph TD
    subgraph "GeneratorProject [AssetRipper.IO.Files.SourceGenerator]"
        Program["Program.cs [Main]"]
        Writer["IndentedTextWriter"]
        APIDict["apiDictionary [List of System.IO APIs]"]
    end

    subgraph "LogicSpace"
        WFS["WriteFileSystemClass()"]
        WLFS["WriteLocalFileSystemClass()"]
        WVFS["WriteVirtualFileSystemClass()"]
    end

    subgraph "OutputFiles [AssetRipper.IO.Files]"
        FSG["FileSystem.g.cs"]
        LFSG["LocalFileSystem.g.cs"]
        VFSG["VirtualFileSystem.g.cs"]
    end

    Program --> WFS
    Program --> WLFS
    Program --> WVFS
    
    APIDict --> WFS
    APIDict --> WLFS
    APIDict --> WVFS

    WFS --> FSG
    WLFS --> LFSG
    WVFS --> VFSG
```

Sources: [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:1-14](), [Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj:1-18]()

## IO.Files Source Generator

The `IO.Files.SourceGenerator` automates the creation of a tiered file system abstraction. This allows AssetRipper to switch between standard disk I/O and virtual/in-memory file systems seamlessly.

### Implementation Details
- **Base Class**: Generates `public abstract partial class FileSystem` with nested implementation classes.
- **Local Implementation**: Maps calls directly to `System.IO` (e.g., `System.IO.File.Exists`).
- **Virtual Implementation**: Provides hooks for in-memory file simulation used in unit tests.

Sources: [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:1-14]()

## Localization Source Generator

The localization generator transforms JSON language files into compile-time-checked C# properties and language code constants.

### Implementation Logic
The generator project references `SourceGenerator.Foundations` and `AssetRipper.Text.SourceGeneration` to assist in code emission [Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:16-21](). The consuming project, `AssetRipper.GUI.Localizations`, includes all JSON files as `AdditionalFiles` for the analyzer [Source/AssetRipper.GUI.Localizations/AssetRipper.GUI.Localizations.csproj:10-12](). `Localization.LoadLanguage` manages language switching [Source/AssetRipper.GUI.Localizations/Localization.cs:12-20]().

Title: Localization Code Generation Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        JSON["en_US.json / zh_Hans.json"]
        Key["'menu_file': 'File'"]
    end

    subgraph "CodeEntitySpace"
        Gen["LocalizationGenerator"]
        CodesGen["LanguageCodesGenerator"]
        Prop["Localization.MenuFile { get; }"]
        Const["LanguageCodes.LanguageNameDictionary"]
    end

    JSON --> Gen
    JSON --> CodesGen
    Key --> Gen
    Gen --> Prop
    CodesGen --> Const
```

Sources: [Source/AssetRipper.GUI.Localizations.SourceGenerator/AssetRipper.GUI.Localizations.SourceGenerator.csproj:10-23](), [Source/AssetRipper.GUI.Localizations/AssetRipper.GUI.Localizations.csproj:9-16](), [Source/AssetRipper.GUI.Localizations/Localization.cs:12-20]()

## GUI Source Generator

The `GUI.SourceGenerator` is responsible for generating the settings UI and cleaning localization files.

### Settings Generation
The `SettingsPageGenerator` (called via `SettingsPageGenerator.Run()` [Source/AssetRipper.GUI.SourceGenerator/Program.cs:8]()) inspects configuration classes to generate the HTML/C# code required to render configuration forms in the web UI. This ensures that adding a new setting to the core configuration automatically makes it available in the GUI.

### Localization Cleanup
The `CleanJsonLocalizationFiles` method sorts the `en_US.json` master localization file by key during the build process to maintain consistency [Source/AssetRipper.GUI.SourceGenerator/Program.cs:11-21](). It uses a custom `DictionarySerializerContext` for JSON operations [Source/AssetRipper.GUI.SourceGenerator/Program.cs:19-20]().

Sources: [Source/AssetRipper.GUI.SourceGenerator/Program.cs:1-22](), [Source/AssetRipper.GUI.SourceGenerator/AssetRipper.GUI.SourceGenerator.csproj:1-18]()

## SourceGenerated Extensions

The `SourceGenerated.Extensions` project contains manual extensions for autogenerated Unity classes. While many extensions are handwritten (e.g., `MaterialExtensions` [Source/AssetRipper.SourceGenerated.Extensions/MaterialExtensions.cs:10]()), the `SourceGenerated.Extensions.SourceGenerator` automates repetitive patterns across the autogenerated asset model.

### Example: Material Property Access
`MaterialExtensions` provides helper methods to access textures within a material's `SavedProperties` dictionary [Source/AssetRipper.SourceGenerated.Extensions/MaterialExtensions.cs:17-40](). It utilizes `AccessDictionaryBase` and `AssetDictionary` to provide a unified interface over internal storage [Source/AssetRipper.Assets/Generics/AccessDictionaryBase.cs:10-13](), [Source/AssetRipper.Assets/Generics/AssetDictionary.cs:8-11]().

Sources: [Source/AssetRipper.SourceGenerated.Extensions/MaterialExtensions.cs:1-40](), [Source/AssetRipper.Assets/Generics/AccessDictionaryBase.cs:10-13](), [Source/AssetRipper.Assets/Generics/AssetDictionary.cs:8-11]()

## Modifying Source Generators

### Development Workflow for Executables (IO.Files / GUI)
1. Modify the logic in the `.SourceGenerator` project.
2. Run the generator project (it is an `Exe`) [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:4]().
3. The generator will overwrite the `.g.cs` files in the target project.
4. Commit both the generator changes and the resulting generated code.

### Development Workflow for Incremental Generators (Localizations / Processing / Extensions)
1. Modify the generator source code in projects like `AssetRipper.Processing.SourceGenerator` [Source/AssetRipper.Processing.SourceGenerator/AssetRipper.Processing.SourceGenerator.csproj:1-29]() or `AssetRipper.SourceGenerated.Extensions.SourceGenerator` [Source/AssetRipper.SourceGenerated.Extensions.SourceGenerator/AssetRipper.SourceGenerated.Extensions.SourceGenerator.csproj:1-29]().
2. The IDE (Visual Studio/Rider) will restart the analyzer process.
3. The generated code is injected directly into the compilation of the consuming project. Consuming projects must set `EmitCompilerGeneratedFiles` to `true` to inspect output [Source/AssetRipper.GUI.Localizations/AssetRipper.GUI.Localizations.csproj:6]().

Sources: [Source/AssetRipper.IO.Files.SourceGenerator/AssetRipper.IO.Files.SourceGenerator.csproj:4-7](), [Source/AssetRipper.GUI.Localizations/AssetRipper.GUI.Localizations.csproj:6](), [Source/AssetRipper.Processing.SourceGenerator/AssetRipper.Processing.SourceGenerator.csproj:1-29]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/enhancement.yaml](.github/ISSUE_TEMPLATE/enhancement.yaml)
- [.github/ISSUE_TEMPLATE/other.yaml](.github/ISSUE_TEMPLATE/other.yaml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [Localizations/LICENSE](Localizations/LICENSE)
- [Localizations/README.md](Localizations/README.md)
- [README.md](README.md)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [Source/AssetRipper.Processing/Assemblies/ForwardingAssemblyGenerator.cs](Source/AssetRipper.Processing/Assemblies/ForwardingAssemblyGenerator.cs)
- [Source/AssetRipper.Processing/Assemblies/NullableRemovalProcessor.cs](Source/AssetRipper.Processing/Assemblies/NullableRemovalProcessor.cs)
- [Source/AssetRipper.Processing/Assemblies/SafeAssemblyPublicizingProcessor.cs](Source/AssetRipper.Processing/Assemblies/SafeAssemblyPublicizingProcessor.cs)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)

</details>



This document outlines the processes, standards, and requirements for contributing to the AssetRipper codebase. AssetRipper welcomes contributions from the community, whether through code enhancements, bug reports, documentation, or translations. Before contributing, please review the Contributor License Agreement (CLA) requirements and ensure your submissions align with project standards.

AssetRipper is a powerful tool for analyzing Unity game files, supporting Unity versions from `3.5.0` to `6000.4.X` [README.md:8-15]().

Sources: [README.md:1-36](), [docs/index.md:52-57]()

## Development Environment Setup

To contribute code to AssetRipper, you must set up your development environment with the required toolchain and dependencies:

1. **Required Software**:
   * [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0) [docs/articles/Requirements.md:18-18]()
2. **Compatible IDEs/Editors** (supporting C# 14):
   * [Visual Studio 2026](https://visualstudio.microsoft.com/downloads/) [docs/articles/Requirements.md:22-22]()
   * [Visual Studio Code](https://code.visualstudio.com/Download) with the C# extension [docs/articles/Requirements.md:23-23]()
   * [JetBrains Rider](https://www.jetbrains.com/rider/) [docs/articles/Requirements.md:24-24]()
3. **Repository Workflow**:
   * Clone the repository: `git clone https://github.com/AssetRipper/AssetRipper.git`
   * Open the solution file (`AssetRipper.slnx` or `AssetRipper.sln`) in your preferred IDE.
   * Build the solution to ensure dependencies resolve correctly.

### Development Setup Workflow

```mermaid
---
title: "Development Setup Workflow"
---
flowchart TD
    subgraph "DevelopmentSetupSpace"
        A["CloneRepository"] --> B["InstallDotNet10SDK"]
        B --> C["ConfigureIDE"]
        C --> D["OpenAssetRipperSlnx"]
        D --> E["BuildSolution"]
    end
```

Sources: [docs/articles/Requirements.md:13-24]()

## Project Heritage

AssetRipper builds upon the foundational work of several open-source extraction projects:

1. **uTinyRipper** by mafaca — AssetRipper originated as a fork of this project, licensed under the MIT license [docs/articles/Credits.md:11-13]().
2. **AssetStudio** by Perfare — Contributed code and utilities, licensed under the MIT license [docs/articles/Credits.md:15-17]().
3. **uTinyRipperExporter** by spacehamster — Contributed export logic, licensed under the MIT license [docs/articles/Credits.md:19-21]().

Sources: [docs/articles/Credits.md:7-21]()

## Project Architecture & Core Components

AssetRipper is structured into modular libraries handling file parsing, import, processing, export, and user interfaces. Understanding these assemblies helps direct contributions to the correct layer.

### AssetRipper Component Architecture

```mermaid
---
title: "AssetRipper Component Architecture"
---
flowchart TD
    subgraph "CodeEntitySpace"
        A["AssetRipper.Assets"]
        B["AssetRipper.IO.Files"]
        C["AssetRipper.Import"]
        D["AssetRipper.Processing"]
        E["AssetRipper.Export"]
    end
    
    subgraph "ProcessingSubsystem"
        F["AssetRipper.Processing.Assemblies"]
        G["ForwardingAssemblyGenerator"]
    end
    
    subgraph "UserInterfaces"
        H["AssetRipper.GUI.Free"]
        I["AssetRipper.GUI.Web"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    F --> G
    H & I --> E
```

Sources: [Source/AssetRipper.Processing/Assemblies/ForwardingAssemblyGenerator.cs:1-12](), [docs/articles/RunningOnMac.md:42-42]()

## Issue Reporting

When reporting bugs or crashes via [.github/ISSUE_TEMPLATE/bug_report.yaml](), follow these guidelines:

1. **Version Verification**: Verify you are using the latest stable, pre-release, or nightly build [.github/ISSUE_TEMPLATE/bug_report.yaml:11-19]().
2. **Environment Details**: Specify your operating system and CPU architecture (Windows/Mac/Linux x64/Arm64) [.github/ISSUE_TEMPLATE/bug_report.yaml:23-36]().
3. **Edition**: Indicate whether you are using the Free or Premium edition [.github/ISSUE_TEMPLATE/bug_report.yaml:38-47]().
4. **Target Game Data**: Provide the game name, Unity version, and scripting backend (Mono or IL2CPP) [.github/ISSUE_TEMPLATE/bug_report.yaml:49-73]().
5. **Log Output**: Attach the relevant log file generated alongside the executable [.github/ISSUE_TEMPLATE/bug_report.yaml:83-89]().

### Issue Reporting Process

```mermaid
---
title: "Issue Reporting Process"
---
flowchart TD
    subgraph "IssueReportingSpace"
        A["CheckLatestVersion"] --> B["UpdateIfOutdated"]
        B --> C["ReproduceIssue"]
        C --> D{"DoesBugPersist"}
        D -- "Yes" --> E["SearchExistingIssues"]
        D -- "No" --> F["CloseWorkflow"]
        E --> G{"AlreadyReported"}
        G -- "Yes" --> H["CommentOnExistingIssue"]
        G -- "No" --> I["GatherEnvironmentAndLogs"]
        I --> J["SubmitBugReportYaml"]
    end
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-89]()

## Pull Request Process

When submitting pull requests:

1. **Branching**: Fork the repository and create a feature branch for your changes.
2. **Target**: Target your pull request against the `master` branch [.github/workflows/cla.yml:24-24]().
3. **Automated Greetings**: First-time contributors receive an automated greeting and guidance via [.github/workflows/greetings.yml]() [.github/workflows/greetings.yml:16-16]().
4. **CLA Compliance**: Sign the Contributor License Agreement as outlined below.

Sources: [.github/workflows/cla.yml:1-36](), [.github/workflows/greetings.yml:1-16]()

## Contributor License Agreement (CLA)

Contributions require acceptance of the AssetRipper Contributor License Agreement. This is managed automatically via GitHub Actions (`cla-assistant/github-action`) [.github/workflows/cla.yml:15-15]().

### CLA Workflow

```mermaid
---
title: "CLA Workflow"
---
flowchart TD
    A["pull_request_target / issue_comment"] --> B["CLAssistantJob"]
    
    subgraph "CLAssistantJob Workflow"
        B --> C["CheckTriggerCondition"]
        C -- "SignComment / recheck" --> D["VerifySignature"]
        D -- "Not Signed" --> E["PostPRComment"]
        D -- "Signed" --> F["UpdatePRStatus"]
        F --> G["StoreSignatureInAgreementSignaturesRepo"]
    end
    
    G --> H["cla.json"]
```

### CLA Configuration Details

* **Document URL**: Hosted at [AssetRipper/ContributorLicenseAgreement](https://github.com/AssetRipper/ContributorLicenseAgreement/blob/main/ContributorLicenseAgreement.md) [.github/workflows/cla.yml:22-22]().
* **Signatures Storage**: Stored in the `AssetRipper/AgreementSignatures` repository under `signatures/version1/cla.json` [.github/workflows/cla.yml:21-29]().
* **Allowlist**: Excludes accounts such as `ds5678`, `Weblate-Samboy-Dev`, and automation bots matching `bot*` [.github/workflows/cla.yml:25-25]().
* **Trigger Phrase**: Comment `I have read the CLA Document and I hereby sign the CLA` or `recheck` on the pull request [.github/workflows/cla.yml:13-13]().

Sources: [.github/workflows/cla.yml:1-36]()

## Community Resources and Funding

AssetRipper maintains active channels for community support, development discussion, and financial sustainability.

### Community Channels
* **Discord Server**: Primary hub for developer and user communication [https://discord.gg/XqXa53W2Yh](https://discord.gg/XqXa53W2Yh) [README.md:27-29]().

### Project Funding
Financial support helps maintain and improve AssetRipper. Users supporting via eligible platforms gain access to AssetRipper Premium features [README.md:19-25](). Supported funding mechanisms defined in [.github/FUNDING.yml]() include:
* **GitHub Sponsors**: [ds5678](https://github.com/sponsors/ds5678) [.github/FUNDING.yml:3-3]()
* **Ko-fi**: `assetripper` [.github/FUNDING.yml:6-6]()
* **Buy Me a Coffee**: `assetripper` [.github/FUNDING.yml:12-12]()
* **PayPal**: [IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:33-33)() [.github/FUNDING.yml:13-13]()

Sources: [README.md:1-36](), [.github/FUNDING.yml:1-13](), [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:31-38]()

## Roadmap Alignment

Consult the [Development Roadmap](docs/articles/RoadMap.md) before undertaking major structural changes:
* **Planned Features**: Script import via type trees for assembly reconstruction, assembly renaming, and improved scene/material previews [docs/articles/RoadMap.md:5-23]().
* **Concepts**: Wwise audio extraction, built-in shader fallback replacement, and asset repackaging [docs/articles/RoadMap.md:31-68]().
* **Performance Goals**: Asynchronous import and export pipelines [docs/articles/RoadMap.md:98-98]().

Sources: [docs/articles/RoadMap.md:1-102]()

## Conclusion

Following these guidelines ensures that your contributions remain high-quality, legally compliant, and aligned with AssetRipper's architectural goals.

Sources: [docs/index.md:52-57]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [Localizations/en_US.json](Localizations/en_US.json)
- [README.md](README.md)
- [Source/AssetRipper.Assets/IUnityObjectBase.cs](Source/AssetRipper.Assets/IUnityObjectBase.cs)
- [Source/AssetRipper.Assets/UnityObjectBase.cs](Source/AssetRipper.Assets/UnityObjectBase.cs)
- [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs](Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs)
- [Source/AssetRipper.IO.Files/IScheme.cs](Source/AssetRipper.IO.Files/IScheme.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedReader.cs](Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedReader.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedWriter.cs](Source/AssetRipper.IO.Files/SerializedFiles/IO/SerializedWriter.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/LocalSerializedObjectIdentifier.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/LocalSerializedObjectIdentifier.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.Hash128.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.Hash128.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeBase.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedTypeReference.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs](Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileBuilder.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileBuilder.cs)
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileException.cs](Source/AssetRipper.IO.Files/SerializedFiles/SerializedFileException.cs)
- [Source/AssetRipper.Import/Structure/Assembly/MonoBehaviourExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/MonoBehaviourExtensions.cs)
- [Source/AssetRipper.Processing/AssetGroup.cs](Source/AssetRipper.Processing/AssetGroup.cs)
- [Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs](Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs)
- [Source/AssetRipper.Processing/GeneratedObjectBase.cs](Source/AssetRipper.Processing/GeneratedObjectBase.cs)
- [Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectGroup.cs](Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectGroup.cs)
- [Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectProcessor.cs](Source/AssetRipper.Processing/ScriptableObject/ScriptableObjectProcessor.cs)
- [Source/AssetRipper.Processing/Textures/SpriteInformationObject.cs](Source/AssetRipper.Processing/Textures/SpriteInformationObject.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs)
- [Source/AssetRipper.Tests/ExportTests.cs](Source/AssetRipper.Tests/ExportTests.cs)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)

</details>



This page provides definitions and technical context for domain-specific terminology, abbreviations, and internal class names used within the AssetRipper codebase. It serves as a reference for engineers to understand how Unity-specific concepts map to AssetRipper's implementation.

## Unity File Formats

AssetRipper handles various containers and serialized formats used by the Unity engine across different versions and platforms.

| Term | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **Serialized File** | A file containing binary Unity objects and optional run-time type information. Extensions include `.assets`, `.sharedAssets`, or `.asset`. | Implemented in `SerializedFile` class [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-17](). |
| **Asset Bundle** | A container format that wraps multiple serialized files and resource files, often using compression like LZ4 or LZMA. | Handled via file streams and block readers [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:80-84](). |
| **Type Tree** | Metadata describing the field layout of a class. Essential for reading assets when the exact class structure is unknown. | Represented by `TypeTree` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTree.cs:1-1]() and `TypeTreeNode` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/TypeTrees/TypeTreeNode.cs:1-1](). |
| **CAB** | "Content Addressable Binary." A naming convention for Unity's internal serialized files (e.g., `CAB-1234...`). | Parsed through `SerializedFile` headers and metadata [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:91-103](). |
| **Resource File** | Raw data files (like `.resource` or `.resS`) containing bulk data for textures or audio, referenced by serialized objects. | Processed via stream wrappers and object offset pointers [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:70-75](). |

### Bundle Extraction Data Flow
The following diagram illustrates how a compressed Asset Bundle is processed into individual files using the I/O layer and parsing mechanisms.

**Diagram: Bundle Decompression Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Asset Bundle File"]
        B["Compressed Storage Block"]
        C["Decompressed Entry Data"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        SerializedFile["SerializedFile"]
        SerializedFileHeader["SerializedFileHeader"]
        SerializedFileMetadata["SerializedFileMetadata"]
        SmartStream["SmartStream"]

        SerializedFile -- "reads header" --> SerializedFileHeader
        SerializedFile -- "reads metadata" --> SerializedFileMetadata
        SerializedFile -- "wraps stream" --> SmartStream
    end

    A --> SerializedFile
    B --> SerializedFileHeader
    C --> SmartStream
```
Sources: [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:91-103](), [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:47-53]()

---

## Core Architecture Terms

### Asset Model
*   **PPtr (Persistent Pointer):** A reference to another asset, consisting of a `FileID` and a `PathID`. Represented in metadata via `FileIdentifier` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/FileIdentifier.cs:1-1]().
*   **ClassID:** A numeric identifier for a Unity engine class type. Found in `ObjectInfo` [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:231-233]().
*   **UnityAssetBase:** The artificial base class for all generated Unity classes [Source/AssetRipper.Assets/UnityAssetBase.cs:11-14]().
*   **IUnityAssetBase:** The interface defining standard asset operations such as serialization, traversal, and dependency fetching [Source/AssetRipper.Assets/IUnityAssetBase.cs:10-11]().

### Scripting and Serialization
*   **SerializedType:** Represents type information within a serialized file, including the `TypeTree` if enabled [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedType.cs:1-1]().
*   **YamlWalker:** An asset walker that converts object trees into YAML representation for Unity project export [Source/AssetRipper.Export.UnityProjects/YamlWalker.cs:17-18]().
*   **IL2Cpp:** A Unity scripting backend that converts CIL to C++ before compilation. Handled via core analysis libraries.

### Export Concepts
*   **ExportCollection:** A grouping of assets to be exported together into target project folders [Source/AssetRipper.Export.UnityProjects/ExportCollection.cs:1-1]().
*   **ProjectExporter:** The main engine for orchestrating the conversion of assets into a Unity-compatible project structure.

Sources: [Source/AssetRipper.Assets/UnityAssetBase.cs:11-14](), [Source/AssetRipper.Assets/IUnityAssetBase.cs:10-11](), [Source/AssetRipper.Export.UnityProjects/YamlWalker.cs:17-18](), [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:231-233]()

---

## Compression and I/O

*   **SmartStream:** A specialized stream wrapper used to minimize memory overhead by switching between memory and temporary files based on size.
*   **Endianness:** Unity files can be Little-Endian or Big-Endian. `SerializedFile` detects this via `SerializedFileHeader` and `SerializedFileMetadata` [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:68-72]().
*   **ObjectInfo:** Contains metadata for a block of raw serialized object data, including byte offsets and sizes [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:6-9]().

Sources: [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:68-72](), [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:6-9]()

---

## Internal Class Mapping

The following diagram bridges the gap between high-level concepts (like "Reading a Serialized File") and the specific code entities that perform the work.

**Diagram: Serialized File Parsing Logic**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        BinaryData["Serialized Binary Data"]
        HeaderInfo["File Version & Endianness"]
        ObjectMetadata["Asset Pointers & Types"]
    end

    subgraph "Code_Entity_Space"
        SerializedFile["SerializedFile.Read"]
        SFHeader["SerializedFileHeader"]
        SFMetadata["SerializedFileMetadata"]
        ObjectInfo["ObjectInfo"]
        SerializedType["SerializedType"]

        SerializedFile -- "uses" --> SFHeader
        SerializedFile -- "uses" --> SFMetadata
        SFMetadata -- "contains" --> ObjectInfo
        SFMetadata -- "contains" --> SerializedType
    end

    BinaryData --> SerializedFile
    HeaderInfo --> SFHeader
    ObjectMetadata --> ObjectInfo
```
Sources: [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:91-118](), [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:47-53]()

### Key Class Definitions

| Class Name | Purpose | File Pointer |
| :--- | :--- | :--- |
| `SerializedFile` | Represents a Unity serialized file containing metadata and object pointers. | [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-17]() |
| `UnityAssetBase` | Artificial base class for all generated Unity classes. | [Source/AssetRipper.Assets/UnityAssetBase.cs:13-14]() |
| `ObjectInfo` | Contains metadata for a block of raw serialized object data. | [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:8-9]() |
| `SerializedFileMetadata` | Parses metadata sections including types, platforms, and externals. | [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:7-8]() |
| `YamlWalker` | Traverses asset structures to emit YAML documents. | [Source/AssetRipper.Export.UnityProjects/YamlWalker.cs:17-18]() |

Sources:
- [Source/AssetRipper.IO.Files/SerializedFiles/SerializedFile.cs:16-17]()
- [Source/AssetRipper.Assets/UnityAssetBase.cs:13-14]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/ObjectInfo.cs:8-9]()
- [Source/AssetRipper.IO.Files/SerializedFiles/Parser/SerializedFileMetadata.cs:7-8]()
- [Source/AssetRipper.Export.UnityProjects/YamlWalker.cs:17-18]()