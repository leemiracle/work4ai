# Page: OpenUtau Overview

# OpenUtau Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [OpenUtau.Core/OpenUtau.Core.csproj](OpenUtau.Core/OpenUtau.Core.csproj)
- [OpenUtau.Core/Util/Preferences.cs](OpenUtau.Core/Util/Preferences.cs)
- [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj](OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj)
- [OpenUtau.Test/App/AppTest.cs](OpenUtau.Test/App/AppTest.cs)
- [OpenUtau.Test/Core/USTx/UstxYamlTest.cs](OpenUtau.Test/Core/USTx/UstxYamlTest.cs)
- [OpenUtau.Test/OpenUtau.Test.csproj](OpenUtau.Test/OpenUtau.Test.csproj)
- [OpenUtau.sln](OpenUtau.sln)
- [OpenUtau/OpenUtau.csproj](OpenUtau/OpenUtau.csproj)
- [OpenUtau/Strings/Strings.axaml](OpenUtau/Strings/Strings.axaml)
- [OpenUtau/ViewModels/MainWindowViewModel.cs](OpenUtau/ViewModels/MainWindowViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModel.cs](OpenUtau/ViewModels/NotesViewModel.cs)
- [OpenUtau/ViewModels/PianoRollViewModel.cs](OpenUtau/ViewModels/PianoRollViewModel.cs)
- [OpenUtau/ViewModels/UpdaterViewModel.cs](OpenUtau/ViewModels/UpdaterViewModel.cs)
- [OpenUtau/Views/MainWindow.axaml](OpenUtau/Views/MainWindow.axaml)
- [OpenUtau/Views/MainWindow.axaml.cs](OpenUtau/Views/MainWindow.axaml.cs)
- [OpenUtau/Views/PhoneticAssistant.axaml.cs](OpenUtau/Views/PhoneticAssistant.axaml.cs)
- [OpenUtau/Views/UpdaterDialog.axaml.cs](OpenUtau/Views/UpdaterDialog.axaml.cs)
- [README.md](README.md)
- [appveyor.py](appveyor.py)
- [appveyor.yml](appveyor.yml)

</details>



OpenUtau is a modern, open-source vocal synthesizer editing platform designed for the UTAU community. It serves as a cross-platform alternative to the original UTAU software, focusing on a streamlined user experience, extensible phonetic editing (phonemizers), and a versatile rendering pipeline that supports both classic resamplers and modern neural synthesis.

## System Architecture

OpenUtau is built on **.NET 8** using the **Avalonia UI** framework for cross-platform desktop support [OpenUtau/OpenUtau.csproj:1-10](). The architecture is split into three primary layers:

1.  **UI Layer (`OpenUtau`)**: Contains the Avalonia-based views, ViewModels (MVVM), and application-specific logic like theming and localization [OpenUtau/Strings/Strings.axaml:1-3]().
2.  **Core Layer (`OpenUtau.Core`)**: The engine of the application. It handles the USTx data model, singer management, rendering orchestration, audio output, and the phonemizer API [OpenUtau.Core/OpenUtau.Core.csproj:1-9]().
3.  **Plugin Layer (`OpenUtau.Plugin.Builtin`)**: Contains the standard set of phonemizers and batch editing macros provided with the base installation [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj:1-3]().

### High-Level Component Relationship

The following diagram illustrates how the major subsystems interact during the application lifecycle and rendering process.

**OpenUtau Subsystem Interaction**
```mermaid
graph TD
    subgraph UI ["UI Layer (OpenUtau)"]
        MainWindow[MainWindow] --> DocManager[DocManager]
        PianoRoll[PianoRoll] --> DocManager
    end

    subgraph Core ["Core Layer (OpenUtau.Core)"]
        DocManager -- "Manages" --> UProject[UProject]
        DocManager -- "Triggers" --> RenderEngine[RenderEngine]
        SingerManager[SingerManager] -- "Loads" --> ClassicSinger[ClassicSinger]
        SingerManager -- "Loads" --> DiffSingerSinger[DiffSingerSinger]
        PlaybackManager[PlaybackManager] -- "Controls" --> IAudioOutput[IAudioOutput]
    end

    subgraph Plugins ["Plugin Layer"]
        PhonemizerRunner[PhonemizerRunner] -- "Calls" --> Phonemizer[Phonemizer]
    end

    RenderEngine -- "Requests" --> PhonemizerRunner
    RenderEngine -- "Caches via" --> XXH64[XXH64]
    RenderEngine -- "Executes" --> IRenderer[IRenderer]
```
Sources: [OpenUtau/OpenUtau.csproj:74-76](), [OpenUtau/Views/MainWindow.axaml.cs:19-24](), [OpenUtau.Core/OpenUtau.Core.csproj:16]()

---

## Project Structure

The repository is organized into several key projects and configuration files that manage the build and deployment process across Windows, macOS, and Linux.

| Project / File | Description |
| :--- | :--- |
| `OpenUtau.sln` | The primary Visual Studio solution file. |
| `OpenUtau/` | Main executable project (Avalonia UI, ViewModels, and Assets) [OpenUtau/OpenUtau.csproj:1-18](). |
| `OpenUtau.Core/` | Core logic including G2P, audio analysis, and the `USTx` model [OpenUtau.Core/OpenUtau.Core.csproj:1-9](). |
| `OpenUtau.Plugin.Builtin/` | Default phonemizers and macros [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj:1-3](). |
| `OpenUtau.Test/` | XUnit test suite for core logic and UI components [OpenUtau.Test/OpenUtau.Test.csproj:1-20](). |
| `.github/workflows/` | CI/CD pipelines for automated builds and PR testing [build.yml:1-40](). |
| `appveyor.yml` | CI/CD configuration for AppVeyor, used for Windows, macOS, and Ubuntu builds [appveyor.yml:1-8](). |

For a deep dive into setting up the environment and the multi-platform build process, see **[Getting Started & Build System](#1.1)**.

---

## Application Lifecycle

The application initializes through `Program.cs`, which sets up logging via `Serilog` and configures the Avalonia application builder [OpenUtau/Program.cs:22-43]().

### Initialization Sequence

1.  **Logging & Environment**: `InitLogging()` configures debug and file sinks [OpenUtau/Program.cs:88-103]().
2.  **Splash Window**: `SplashWindow.axaml` triggers the background initialization of manager singletons [OpenUtau/Views/SplashWindow.axaml.cs:34-44]().
3.  **Manager Initialization**:
    *   `ToolsManager`: Locates external resamplers and tools [OpenUtau/Views/SplashWindow.axaml.cs:39]().
    *   `SingerManager`: Discovers and indexes voicebanks [OpenUtau/Views/SplashWindow.axaml.cs:40]().
    *   `DocManager`: Prepares the project state and undo/redo history [OpenUtau/Views/MainWindow.axaml.cs:105]().
    *   `PlaybackManager`: Manages audio playback and rendering [OpenUtau/Views/MainWindow.axaml.cs:78]().
4.  **Audio Backend**: The system selects between `MiniAudioOutput` (cross-platform) or `NAudioOutput` (Windows-specific) based on preferences [OpenUtau/Views/SplashWindow.axaml.cs:62-78]().

For details on configuration persistence and manager roles, see **[Application Startup & Configuration](#1.2)**.

**Startup Code Entity Mapping**
```mermaid
graph LR
    Program_cs[Program.cs] -- "BuildAvaloniaApp" --> App_axaml[App.axaml]
    App_axaml -- "OnFrameworkInitializationCompleted" --> SplashWindow[SplashWindow]
    
    subgraph Singletons ["Manager Singletons"]
        SplashWindow -- "Init" --> ToolsManager_Inst[ToolsManager.Inst]
        SplashWindow -- "Init" --> SingerManager_Inst[SingerManager.Inst]
        SplashWindow -- "Init" --> DocManager_Inst[DocManager.Inst]
        SplashWindow -- "Init" --> PlaybackManager_Inst[PlaybackManager.Inst]
    end

    PlaybackManager_Inst -- "Assigns" --> IAudioOutput[IAudioOutput]
    IAudioOutput -- "Impl" --> MiniAudioOutput[MiniAudioOutput]
    IAudioOutput -- "Impl" --> NAudioOutput[NAudioOutput]
```
Sources: [OpenUtau/Program.cs:75-86](), [OpenUtau/Views/SplashWindow.axaml.cs:34-78](), [OpenUtau/Views/MainWindow.axaml.cs:78](), [OpenUtau/Views/MainWindow.axaml.cs:105]()

---

## Core Subsystems

*   **Data Model (USTx)**: OpenUtau uses a custom YAML-based format (`.ustx`) that represents projects as a hierarchy of tracks, parts, and notes.
*   **Voicebank System**: Supports classic UTAU voicebanks (via `oto.ini`) and modern neural formats like `DiffSinger` and `ENUNU`.
*   **Rendering Pipeline**: An asynchronous system that handles pre-rendering and caching. It supports multiple backends including the built-in `WORLDLINE` C++ library.
*   **Phonemizers**: A modular plugin system that converts lyrics into language-specific phonemes based on the selected singer's capabilities.

Sources: [README.md:64-82](), [OpenUtau.Core/OpenUtau.Core.csproj:34]()

---

# Page: Getting Started & Build System

# Getting Started & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/release-cleanup.yml](.github/workflows/release-cleanup.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.gitignore](.gitignore)
- [OpenUtau.Core/Audio/IAudioOutput.cs](OpenUtau.Core/Audio/IAudioOutput.cs)
- [OpenUtau.Core/OpenUtau.Core.csproj](OpenUtau.Core/OpenUtau.Core.csproj)
- [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj](OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj)
- [OpenUtau.Test/App/AppTest.cs](OpenUtau.Test/App/AppTest.cs)
- [OpenUtau.Test/Core/USTx/UstxYamlTest.cs](OpenUtau.Test/Core/USTx/UstxYamlTest.cs)
- [OpenUtau.Test/OpenUtau.Test.csproj](OpenUtau.Test/OpenUtau.Test.csproj)
- [OpenUtau.nsi](OpenUtau.nsi)
- [OpenUtau.sln](OpenUtau.sln)
- [OpenUtau/Assets/AppRun](OpenUtau/Assets/AppRun)
- [OpenUtau/Assets/OpenUtau.desktop](OpenUtau/Assets/OpenUtau.desktop)
- [OpenUtau/Assets/OpenUtau.png](OpenUtau/Assets/OpenUtau.png)
- [OpenUtau/OpenUtau.csproj](OpenUtau/OpenUtau.csproj)
- [OpenUtau/ViewModels/UpdaterViewModel.cs](OpenUtau/ViewModels/UpdaterViewModel.cs)
- [OpenUtau/Views/PhoneticAssistant.axaml.cs](OpenUtau/Views/PhoneticAssistant.axaml.cs)
- [OpenUtau/Views/UpdaterDialog.axaml.cs](OpenUtau/Views/UpdaterDialog.axaml.cs)
- [README.md](README.md)
- [appcast.py](appcast.py)
- [appveyor.py](appveyor.py)
- [appveyor.yml](appveyor.yml)
- [cpp/.bazelrc](cpp/.bazelrc)
- [cpp/.bazelversion](cpp/.bazelversion)
- [cpp/MODULE.bazel](cpp/MODULE.bazel)
- [cpp/WORKSPACE.bazel](cpp/WORKSPACE.bazel)
- [cpp/build_linux.sh](cpp/build_linux.sh)
- [cpp/build_mac.sh](cpp/build_mac.sh)
- [cpp/build_win.bat](cpp/build_win.bat)
- [cpp/worldline/BUILD.bazel](cpp/worldline/BUILD.bazel)
- [runtimes/osx/native/libworldline.dylib](runtimes/osx/native/libworldline.dylib)

</details>



This page describes the technical environment, project architecture, and build procedures for OpenUtau. OpenUtau is built on the **.NET 8** ecosystem using the **Avalonia** UI framework for cross-platform desktop support.

## Solution Structure

The OpenUtau repository is organized into several key projects within the `OpenUtau.sln` solution:

| Project | Description | Target Framework |
| :--- | :--- | :--- |
| `OpenUtau` | The main entry point, containing the Avalonia UI, ViewModels, and platform-specific code. | `net8.0-windows` / `net8.0` [OpenUtau/OpenUtau.csproj:3-7]() |
| `OpenUtau.Core` | The business logic layer, including the USTx data model, rendering engines, and audio processing. | `net8.0` [OpenUtau.Core/OpenUtau.Core.csproj:4]() |
| `OpenUtau.Plugin.Builtin` | Contains the default phonemizers and batch edit macros. | `net8.0` [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj:4]() |
| `OpenUtau.Test` | The xUnit-based test suite for unit and integration testing. | `net8.0-windows` / `net8.0` [OpenUtau.Test/OpenUtau.Test.csproj:3-7]() |

### Project Dependencies and Flow
The diagram below illustrates the relationship between the major projects and external native runtimes.

**Project Relationship Diagram**
```mermaid
graph TD
    subgraph "Application Layer"
        OU["OpenUtau (App)"]
    end

    subgraph "Logic Layer"
        Core["OpenUtau.Core"]
        Plugin["OpenUtau.Plugin.Builtin"]
    end

    subgraph "Native Runtimes"
        WL["libworldline (C++)"]
        DML["DirectML.dll (Windows)"]
        ONNX["ONNX Runtime"]
    end

    OU --> Core
    OU --> Plugin
    Core --> Plugin
    OU -.->|P/Invoke| WL
    Core -.->|P/Invoke| ONNX
    Core -.->|Windows Only| DML
    
    style OU stroke-width:2px
    style Core stroke-width:2px
```
**Sources:** [OpenUtau/OpenUtau.csproj:74-76](), [OpenUtau.Core/OpenUtau.Core.csproj:39-43](), [OpenUtau.Test/OpenUtau.Test.csproj:31-33]()

---

## Build System Requirements

### .NET Stack
*   **SDK**: .NET 8.0.x is required for development [OpenUtau/OpenUtau.csproj:6]().
*   **UI Framework**: Avalonia 11.x provides the cross-platform XAML stack [OpenUtau/OpenUtau.csproj:61]().
*   **Package Management**: NuGet is used for all C# dependencies, including `Serilog` for logging [OpenUtau/OpenUtau.csproj:67]() and `YamlDotNet` for USTx serialization [OpenUtau.Core/OpenUtau.Core.csproj:34]().

### Native C++ Components (Worldline)
The `worldline` resampler is a high-performance C++ library based on the WORLD vocoder. It is built using the **Bazel** build system located in the `/cpp` directory.
*   **Build Scripts**: Platform-specific scripts are provided: `build_win.bat` [cpp/build_win.bat](), `build_linux.sh` [cpp/build_linux.sh](), and `build_mac.sh` [cpp/build_mac.sh]().
*   **Bazel Configuration**: The Bazel build is configured by `cpp/.bazelversion` [cpp/.bazelversion](), `cpp/.bazelrc` [cpp/.bazelrc](), `cpp/WORKSPACE.bazel` [cpp/WORKSPACE.bazel](), `cpp/MODULE.bazel` [cpp/MODULE.bazel](), and `cpp/worldline/BUILD.bazel` [cpp/worldline/BUILD.bazel]().
*   **Artifacts**: The resulting binaries (`worldline.dll`, `libworldline.so`, or `libworldline.dylib`) must be placed in the appropriate `runtimes/` subfolder for the .NET project to pick them up during build/publish [OpenUtau/OpenUtau.csproj:77-100](). For example, `runtimes/osx/native/libworldline.dylib` [runtimes/osx/native/libworldline.dylib]() is used for macOS.

---

## Building and Running

### Development Environment
1.  **IDE**: Visual Studio 2022 (Windows), JetBrains Rider (Cross-platform), or VS Code with C# Dev Kit.
2.  **Restore**: `dotnet restore`
3.  **Run**: `dotnet run --project OpenUtau`

### Publishing
OpenUtau uses self-contained publishing to ensure all dependencies (including the .NET runtime) are bundled with the executable.

```bash
# Example for Windows x64
dotnet publish OpenUtau -c Release -r win-x64 --self-contained true
```
**Sources:** [.github/workflows/build.yml:69]()

---

## CI/CD Pipelines

OpenUtau utilizes GitHub Actions and AppVeyor for automated testing, building, and deployment.

### GitHub Actions (`build.yml`)
The primary pipeline handles multi-architecture builds across Windows, macOS, and Linux [ .github/workflows/build.yml:32-39]().
*   **Testing**: Runs `dotnet test OpenUtau.Test` before building [ .github/workflows/build.yml:62]().
*   **Packaging**: 
    *   **Windows**: Generates a `.zip` and an `.exe` installer using NSIS (`OpenUtau.nsi`) [ .github/workflows/build.yml:98, 115]().
    *   **macOS**: Bundles the app into a `.dmg` and applies code signing [ .github/workflows/build.yml:124-126]().
    *   **Linux**: Produces a `.tar.gz` and an `.AppImage` [ .github/workflows/build.yml:104, 144]().
*   **Release Channel Info**: Writes release channel information to `prefs-default.json` [ .github/workflows/build.yml:77-78]().
*   **Artifact Upload**: Uploads generated artifacts like `.zip`, `.exe`, `.dmg`, `.tar.gz`, and `.AppImage` [ .github/workflows/build.yml:148-176]().

### AppVeyor (`appveyor.yml`)
AppVeyor is primarily used for the "stable" and "beta" release channels, managing version patching and deployment to GitHub Releases [appveyor.yml:47-70](). It also triggers `appcast.py` to generate update metadata for the built-in auto-updater [appveyor.py:8-31]().
*   **Build Environment**: Uses `Visual Studio 2022`, `macOS`, and `Ubuntu` images [appveyor.yml:6-8]().
*   **Version Patching**: Patches the `OpenUtau.csproj` with the build version [appveyor.yml:18-21]().
*   **Artifacts**: Defines various artifacts to be published, including `.zip`, `.exe`, `.dmg`, and `.tar.gz` files, along with `appcast.xml` files [appveyor.yml:31-45]().
*   **Deployment**: Deploys to GitHub releases based on the branch (`master` for beta, `stable` for release) [appveyor.yml:47-70]().

**CI/CD Workflow Diagram**
```mermaid
graph TD
    subgraph "Code Commit"
        A[Push to GitHub]
    end

    subgraph "GitHub Actions"
        B{build.yml Trigger}
        B --> C[Checkout Code]
        C --> D[Setup .NET & Node]
        D --> E[Install NSIS (Windows)]
        E --> F[Patch Version]
        F --> G[Run Tests (OpenUtau.Test)]
        G --> H[dotnet restore]
        H --> I{Build & Publish}
        I -- Windows --> J[dotnet publish, Create Zip, Create Installer (NSIS)]
        I -- macOS --> K[dotnet msbuild BundleApp, Create DMG]
        I -- Linux --> L[dotnet publish, Create Tar.gz, Create AppImage]
        J --> M[Upload Artifacts]
        K --> M
        L --> M
    end

    subgraph "AppVeyor"
        N{appveyor.yml Trigger}
        N --> O[Restore NuGet Packages]
        O --> P[Build & Publish (Windows, macOS, Linux)]
        P --> Q[Generate Appcast XML (appcast.py)]
        Q --> R[Deploy to GitHub Releases]
    end

    A --> B
    A --> N
```
**Sources:** [.github/workflows/build.yml](), [appveyor.yml](), [appcast.py]()

---

## Application Initialization

The application lifecycle begins in `Program.cs` (standard Avalonia entry), but the core subsystem initialization is orchestrated by the `SplashWindow`.

**Startup Logic Flow**
```mermaid
sequenceDiagram
    participant S as SplashWindow
    participant TM as ToolsManager
    participant SM as SingerManager
    participant DM as DocManager
    participant PM as PlaybackManager

    S->>TM: Initialize()
    S->>SM: Initialize()
    S->>DM: Initialize(mainThread, mainScheduler)
    Note over DM: Sets up Undo/Redo and Command Bus
    S->>S: InitAudio()
    alt is Windows
        S->>PM: AudioOutput = new NAudioOutput()
    else is POSIX
        S->>PM: AudioOutput = new MiniAudioOutput()
    end
    S->>S: Close() & Open MainWindow
```
**Sources:** [OpenUtau/Views/SplashWindow.axaml.cs:34-58](), [OpenUtau/Views/SplashWindow.axaml.cs:62-78]()

### Key Initialization Components
*   **DocManager**: Manages the `UProject` instance and the command-based undo/redo system [OpenUtau/Views/SplashWindow.axaml.cs:41]().
*   **SingerManager**: Scans directories for voicebanks and initializes `USinger` objects [OpenUtau/Views/SplashWindow.axaml.cs:40]().
*   **PlaybackManager**: Handles audio device selection. It defaults to `NAudio` on Windows and `MiniAudio` (via P/Invoke) on Linux/macOS [OpenUtau/Views/SplashWindow.axaml.cs:64-76]().

---

## Testing Framework

The `OpenUtau.Test` project uses **xUnit** for testing.
*   **Headless UI Testing**: Uses `Avalonia.Headless.XUnit` to test UI components without a physical display [OpenUtau.Test/OpenUtau.Test.csproj:14]().
*   **Data Serialization**: Tests the YAML serialization of the USTx format to ensure backward compatibility [OpenUtau.Test/Core/USTx/UstxYamlTest.cs:28-49]().
*   **Continuous Integration**: Every Pull Request triggers `pr-test.yml`, which runs the suite across all major operating systems [ .github/workflows/pr-test.yml:12-20, 35]().

**Sources:** [OpenUtau.Test/OpenUtau.Test.csproj:19](), [OpenUtau.Test/Core/USTx/UstxYamlTest.cs:5]()

---

# Page: Application Startup & Configuration

# Application Startup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/PackageManager.cs](OpenUtau.Core/PackageManager.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Util/PathManager.cs](OpenUtau.Core/Util/PathManager.cs)
- [OpenUtau/App.axaml](OpenUtau/App.axaml)
- [OpenUtau/App.axaml.cs](OpenUtau/App.axaml.cs)
- [OpenUtau/Colors/CustomTheme.axaml.cs](OpenUtau/Colors/CustomTheme.axaml.cs)
- [OpenUtau/Program.cs](OpenUtau/Program.cs)
- [OpenUtau/ThemeLoader.cs](OpenUtau/ThemeLoader.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)
- [OpenUtau/ViewModels/PreferencesViewModel.cs](OpenUtau/ViewModels/PreferencesViewModel.cs)
- [OpenUtau/Views/PreferencesDialog.axaml](OpenUtau/Views/PreferencesDialog.axaml)
- [OpenUtau/Views/PreferencesDialog.axaml.cs](OpenUtau/Views/PreferencesDialog.axaml.cs)
- [OpenUtau/Views/SplashWindow.axaml.cs](OpenUtau/Views/SplashWindow.axaml.cs)

</details>



This page describes the OpenUtau application lifecycle, starting from the entry point through the initialization of core manager singletons, audio backend selection, and the configuration management system.

## Entry Point and Application Lifecycle

The application entry point is defined in `Program.cs`. OpenUtau uses the **Avalonia** framework for cross-platform UI and **Serilog** for logging.

### Startup Sequence
1.  **Main Entry**: `Program.Main` registers encoding providers (to support various shift-JIS and legacy encodings for UTAU) and initializes logging [OpenUtau/Program.cs:22-24]().
2.  **Single Instance Check**: The application checks for existing processes with the same name to prevent multiple instances [OpenUtau/Program.cs:25-32]().
3.  **Avalonia Configuration**: `BuildAvaloniaApp` configures the Avalonia environment, including platform-specific font defaults (e.g., Hiragino Sans on macOS to prevent text corruption) and ReactiveUI integration [OpenUtau/Program.cs:55-81]().
4.  **Framework Initialization**: `App.Initialize` loads XAML resources, initializes the culture (localization), and sets up the theme [OpenUtau/App.axaml.cs:16-22]().
5.  **Splash Window**: Once the framework is ready, `OnFrameworkInitializationCompleted` sets the `SplashWindow` as the initial main window [OpenUtau/App.axaml.cs:24-31]().

### Startup Flow Diagram
The following diagram maps the startup sequence to specific code entities.

| System Phase | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Bootstrapping** | `Program.Main` | Logging, Encoding, Instance check |
| **Framework** | `App.Initialize` | Culture and Theme loading |
| **Pre-loading** | `SplashWindow.Start` | Async initialization of Core Managers |
| **Ready** | `MainWindow` | Primary UI interaction and project loading |

Title: Startup Execution Flow
```mermaid
graph TD
    subgraph "OpenUtau/Program.cs"
    A["Main()"] --> B["InitLogging()"]
    B --> C["Run()"]
    C --> D["BuildAvaloniaApp()"]
    end

    subgraph "OpenUtau/App.axaml.cs"
    D --> E["Initialize()"]
    E --> F["InitializeCulture()"]
    E --> G["InitializeTheme()"]
    G --> H["OnFrameworkInitializationCompleted()"]
    end

    subgraph "OpenUtau/Views/SplashWindow.axaml.cs"
    H --> I["SplashWindow()"]
    I --> J["Start()"]
    J --> K["InitAudio()"]
    end

    J --> L["MainWindow.InitProject()"]
```
**Sources:** [OpenUtau/Program.cs:22-86](), [OpenUtau/App.axaml.cs:15-31](), [OpenUtau/Views/SplashWindow.axaml.cs:34-60]()

---

## Manager Singletons Initialization

During the `SplashWindow` phase, the application initializes several core manager singletons that govern the internal state. This is performed on a background thread to keep the UI responsive [OpenUtau/Views/SplashWindow.axaml.cs:37-43]().

| Singleton | Class | Responsibility |
| :--- | :--- | :--- |
| **Tools Manager** | `ToolsManager` | Manages external tools like resamplers and wavtools [OpenUtau/Views/SplashWindow.axaml.cs:39](). |
| **Singer Manager** | `SingerManager` | Discovers and loads voicebanks from search paths [OpenUtau/Views/SplashWindow.axaml.cs:40](). |
| **Doc Manager** | `DocManager` | Coordinates the project model, command execution, and undo/redo [OpenUtau/Views/SplashWindow.axaml.cs:41](). |
| **Playback Manager**| `PlaybackManager` | Orchestrates the audio output and synchronization [OpenUtau/Views/SplashWindow.axaml.cs:66-72](). |

**Sources:** [OpenUtau/Views/SplashWindow.axaml.cs:34-44]()

---

## Audio Backend Selection

OpenUtau supports multiple audio backends to ensure cross-platform compatibility. The selection logic resides in `SplashWindow.InitAudio()` [OpenUtau/Views/SplashWindow.axaml.cs:62-78]().

1.  **MiniAudio**: A cross-platform C-based wrapper (`MiniAudioOutput`). It is the default for Linux and macOS, and an option for Windows if "Prefer PortAudio" is enabled in preferences [OpenUtau/Views/SplashWindow.axaml.cs:64-69]().
2.  **NAudio**: A .NET-based audio library (`NAudioOutput`). This is the default backend for Windows, providing support for WASAPI and WaveOut [OpenUtau/Views/SplashWindow.axaml.cs:72-75]().

**Sources:** [OpenUtau/Views/SplashWindow.axaml.cs:62-78](), [OpenUtau/OpenUtau.csproj:56-72]()

---

## Preferences & Path Management

Configuration is handled by two primary components: `Preferences` for user settings and `PathManager` for filesystem organization.

### PathManager
`PathManager` determines where application data is stored based on the Operating System [OpenUtau.Core/Util/PathManager.cs:15-63]():
*   **Windows**: Uses the executable directory (portable mode) or `%USERPROFILE%\Documents\OpenUtau` (installed mode) [OpenUtau.Core/Util/PathManager.cs:44-53]().
*   **macOS**: Uses `~/Library/OpenUtau` for data and `~/Library/Caches/OpenUtau` for render results [OpenUtau.Core/Util/PathManager.cs:18-21]().
*   **Linux**: Follows XDG specifications (`$XDG_DATA_HOME/OpenUtau` and `$XDG_CACHE_HOME/OpenUtau`) [OpenUtau.Core/Util/PathManager.cs:30-41]().

### Preferences System
User settings are stored in `prefs.json` and managed via the `Preferences` static class [OpenUtau.Core/Util/Preferences.cs:13-18]().
*   **Serialization**: Uses `Newtonsoft.Json` to map the `SerializablePreferences` class to the JSON file [OpenUtau.Core/Util/Preferences.cs:20-28]().
*   **Default Settings**: If no preference file exists, the application attempts to load `prefs-default.json` from the executable directory [OpenUtau.Core/Util/Preferences.cs:30-47]().
*   **Validation**: During load, the system validates critical strings like `Language` and `DefaultRenderer` against available system options to prevent crashes from corrupted config files [OpenUtau.Core/Util/Preferences.cs:112-115]().

Title: Configuration and Path Entities
```mermaid
classDiagram
    class PathManager {
        +string DataPath
        +string CachePath
        +string SingersPath
        +GetExportPath()
        +ClearCache()
    }
    class Preferences {
        +SerializablePreferences Default
        +Load()
        +Save()
        +Reset()
    }
    class SerializablePreferences {
        +string Language
        +string ThemeName
        +int NumRenderThreads
        +List~string~ SingerSearchPaths
    }
    Preferences *-- SerializablePreferences
    PathManager <.. Preferences : Uses PrefsFilePath
```
**Sources:** [OpenUtau.Core/Util/PathManager.cs:15-101](), [OpenUtau.Core/Util/Preferences.cs:13-142]()

---

## Localization and Theming

### Localization (Culture)
OpenUtau uses Avalonia `ResourceDictionary` files (e.g., `Strings.ja-JP.axaml`) for localization [OpenUtau/App.axaml:10-27]().
*   **Initialization**: `App.InitializeCulture` first checks user preferences, then falls back to the system UI culture. If neither is available, it defaults to `en-US` [OpenUtau/App.axaml.cs:33-46]().
*   **Thread Safety**: The application forces `CultureInfo.InvariantCulture` on the main thread to ensure that numeric parsing (e.g., in YAML or project files) remains consistent regardless of the user's region [OpenUtau/App.axaml.cs:48-51]().

### Theming
Themes are managed by the `ThemeManager` and `CustomTheme` classes.
*   **Built-in Themes**: OpenUtau provides `Light` and `Dark` variants [OpenUtau/App.axaml.cs:98-106]().
*   **Custom Themes**: Users can create YAML-based custom themes stored in the `Themes` folder. These are loaded dynamically and applied to the application resources at runtime [OpenUtau/App.axaml.cs:107-118](), [OpenUtau/Views/PreferencesDialog.axaml.cs:127-150]().

**Sources:** [OpenUtau/App.axaml.cs:33-125](), [OpenUtau/App.axaml:10-35](), [OpenUtau/Views/PreferencesDialog.axaml.cs:123-164]()

---

# Page: Core Data Model (USTx)

# Core Data Model (USTx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/Format/Formats.cs](OpenUtau.Core/Format/Formats.cs)
- [OpenUtau.Core/Format/MidiWriter.cs](OpenUtau.Core/Format/MidiWriter.cs)
- [OpenUtau.Core/Format/USTx.cs](OpenUtau.Core/Format/USTx.cs)
- [OpenUtau.Core/Format/Ufdata.cs](OpenUtau.Core/Format/Ufdata.cs)
- [OpenUtau.Core/Format/VSQx.cs](OpenUtau.Core/Format/VSQx.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau.Core/Ustx/UProject.cs](OpenUtau.Core/Ustx/UProject.cs)
- [OpenUtau.Core/Util/MessageCustomizableException.cs](OpenUtau.Core/Util/MessageCustomizableException.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)

</details>



The Core Data Model of OpenUtau defines the hierarchical structure and relationships of all musical data within a project. The primary format is **USTx**, a YAML-based serialization format that supersedes the classic UTAU `.ust` format. This model governs how notes, tracks, parts, and expressions are stored in memory and persisted to disk.

## Overview Hierarchy

The data model follows a strict parent-child hierarchy. At the root is the `UProject`, which contains global settings and collections of tracks and parts.

### Data Model Entity Relationship
The following diagram illustrates the ownership hierarchy and the code entities representing them.

```mermaid
graph TD
    subgraph "Project Level"
        Project["UProject [OpenUtau.Core/Ustx/UProject.cs]"]
    end

    subgraph "Track & Part Level"
        Project -->|"tracks (List)"| Track["UTrack [OpenUtau.Core/Ustx/UProject.cs:55]"]
        Project -->|"parts (List)"| Part["UPart [OpenUtau.Core/Ustx/UProject.cs:56]"]
        Part --|> UVoicePart["UVoicePart [OpenUtau.Core/Ustx/UPart.cs:40]"]
        Part --|> UWavePart["UWavePart [OpenUtau.Core/Ustx/UWavePart.cs]"]
    end

    subgraph "Note Level"
        UVoicePart -->|"notes (SortedSet)"| Note["UNote [OpenUtau.Core/Ustx/UPart.cs:44]"]
        UVoicePart -->|"curves (List)"| Curve["UCurve [OpenUtau.Core/Ustx/UPart.cs:46]"]
    end

    subgraph "Phonetic Level"
        Note -->|"phonemeExpressions"| Exp["UExpression [OpenUtau.Core/Ustx/UNote.cs:27]"]
        UVoicePart -->|"phonemes (List)"| Phoneme["UPhoneme [OpenUtau.Core/Ustx/UPart.cs:48]"]
    end

    Track -.->|"Singer/Phonemizer"| UVoicePart
```
**Sources:** [OpenUtau.Core/Ustx/UProject.cs:35-57](), [OpenUtau.Core/Ustx/UPart.cs:17-46](), [OpenUtau.Core/Ustx/UNote.cs:11-28]()

## Core Components

### UProject
The `UProject` class is the top-level container. It manages global state such as tempos, time signatures, and the `TimeAxis` for tick-to-millisecond conversions.
*   **Time Management:** Uses `UTempo` and `UTimeSignature` lists to build the `TimeAxis` [OpenUtau.Core/Ustx/UProject.cs:53-72]().
*   **Expression Registry:** Maintains a dictionary of `UExpressionDescriptor` which defines how parameters like Dynamics (`dyn`) or Velocity (`vel`) behave [OpenUtau.Core/Ustx/UProject.cs:48-51]().
*   **For details, see [Project, Track & Part Model](#2.1).**

### UTrack & UPart
Tracks and Parts separate the logical arrangement of a song from the actual musical content.
*   **UTrack:** Represents a horizontal lane in the timeline. It holds references to a `USinger`, a `Phonemizer`, and rendering settings [OpenUtau.Core/Ustx/UProject.cs:55]().
*   **UPart:** An abstract base class for content blocks.
    *   **UVoicePart:** Contains `UNote` and `UCurve` data for synthesis [OpenUtau.Core/Ustx/UPart.cs:40-46]().
    *   **UWavePart:** Contains raw audio data for playback.
*   **For details, see [Project, Track & Part Model](#2.1).**

### UNote & UPhoneme
Notes represent the user-facing musical intent, while Phonemes represent the calculated synthesis units.
*   **UNote:** Stores pitch, duration, lyric, and vibrato [OpenUtau.Core/Ustx/UNote.cs:17-22](). It is the primary unit of editing in the Piano Roll.
*   **UPhoneme:** Generated by the `Phonemizer` based on the `UNote` lyric and the `USinger` capabilities [OpenUtau.Core/Ustx/UPart.cs:117-165](). It handles timing details like preutterance and overlap [OpenUtau.Core/Ustx/UPhoneme.cs:18-21]().
*   **For details, see [Note, Phoneme & Expression Model](#2.2).**

## Data Transformation Flow

The following diagram bridges the "Natural Language" concepts of music editing to the specific "Code Entities" that handle them during a validation/rendering pass.

### Note to Phoneme Transformation
```mermaid
graph LR
    Input["User Input (Lyric, Pitch, etc.)"] --> UNote["UNote [OpenUtau.Core/Ustx/UNote.cs]"]
    UNote -- "ToPhonemizerNote() [OpenUtau.Core/Ustx/UNote.cs:118]" --> PhonemizerNote["Phonemizer.Note [OpenUtau.Api/Phonemizer.cs]"]
    PhonemizerNote -- "Phonemizer.Process() [OpenUtau.Core/Ustx/UPart.cs:140]" --> PhonemizerResponse["PhonemizerResponse [OpenUtau.Api/Phonemizer.cs]"]
    PhonemizerResponse -- "Apply to UVoicePart [OpenUtau.Core/Ustx/UPart.cs:161]" --> UPhoneme["UPhoneme [OpenUtau.Core/Ustx/UPhoneme.cs]"]
    UPhoneme -- "ValidateOto() [OpenUtau.Core/Ustx/UPhoneme.cs:85]" --> UOto["UOto [OpenUtau.Core/Ustx/UPhoneme.cs:18]"]
```
**Sources:** [OpenUtau.Core/Ustx/UNote.cs:118-156](), [OpenUtau.Core/Ustx/UPart.cs:117-165](), [OpenUtau.Core/Ustx/UPhoneme.cs:79-100]()

## Persistence and Formats

OpenUtau uses a dispatcher pattern to handle various project formats. While `USTx` is the native format, the system can import and export multiple industry standards.

| Format | Code Entity / Class | Description |
| :--- | :--- | :--- |
| **USTx** | `OpenUtau.Core.Format.Ustx` | Native YAML-based format [OpenUtau.Core/Format/USTx.cs:12]() |
| **UST** | `OpenUtau.Classic.Ust` | Classic UTAU project format [OpenUtau.Core/Format/Formats.cs:66]() |
| **MIDI** | `OpenUtau.Core.Format.MidiWriter` | Standard MIDI files [OpenUtau.Core/Format/MidiWriter.cs:43]() |
| **VSQx** | `OpenUtau.Core.Format.VSQx` | Vocaloid 3/4 project formats [OpenUtau.Core/Format/VSQx.cs:11]() |
| **UFDATA** | `OpenUtau.Core.Format.Ufdata` | UtaFormatix exchange format [OpenUtau.Core/Format/Ufdata.cs:94]() |

*   **For details, see [File Formats & Import/Export](#2.3).**

## Commands and Undo/Redo
All modifications to the data model are encapsulated in `UCommand` objects. This ensures that every action (moving a note, changing a lyric, etc.) can be tracked by the `DocManager` for undo/redo functionality.
*   **Note Commands:** Classes like `AddNoteCommand`, `MoveNoteCommand`, and `ResizeNoteCommand` manipulate `UNote` properties within a `UVoicePart` [OpenUtau.Core/Commands/NoteCommands.cs:24-115]().
*   **Expression Commands:** `ExpCommand` and its derivatives, such as `SetNoteExpressionCommand` and `SetPhonemeExpressionCommand`, manage changes to note and phoneme expressions [OpenUtau.Core/Commands/ExpCommands.cs:23-123]().
*   **Batch Edits:** Macros like `QuantizeNotes` or `AutoLegato` execute multiple commands within an undo group [OpenUtau.Core/Editing/NoteBatchEdits.cs:141-170]().

---
**Next Sections:**
*   [Project, Track & Part Model](#2.1)
*   [Note, Phoneme & Expression Model](#2.2)
*   [File Formats & Import/Export](#2.3)

---

# Page: Project, Track & Part Model

# Project, Track & Part Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ExeWavtool.cs](OpenUtau.Core/Classic/ExeWavtool.cs)
- [OpenUtau.Core/Classic/IWavtool.cs](OpenUtau.Core/Classic/IWavtool.cs)
- [OpenUtau.Core/Classic/SharpWavtool.cs](OpenUtau.Core/Classic/SharpWavtool.cs)
- [OpenUtau.Core/Format/Formats.cs](OpenUtau.Core/Format/Formats.cs)
- [OpenUtau.Core/Format/MidiWriter.cs](OpenUtau.Core/Format/MidiWriter.cs)
- [OpenUtau.Core/Format/USTx.cs](OpenUtau.Core/Format/USTx.cs)
- [OpenUtau.Core/Format/Ufdata.cs](OpenUtau.Core/Format/Ufdata.cs)
- [OpenUtau.Core/Format/VSQx.cs](OpenUtau.Core/Format/VSQx.cs)
- [OpenUtau.Core/Ustx/UProject.cs](OpenUtau.Core/Ustx/UProject.cs)
- [OpenUtau.Core/Ustx/UTrack.cs](OpenUtau.Core/Ustx/UTrack.cs)
- [OpenUtau.Core/Util/MessageCustomizableException.cs](OpenUtau.Core/Util/MessageCustomizableException.cs)
- [OpenUtau.Core/Util/TimeAxis.cs](OpenUtau.Core/Util/TimeAxis.cs)
- [OpenUtau.Test/Core/Util/TimeAxisTest.cs](OpenUtau.Test/Core/Util/TimeAxisTest.cs)
- [OpenUtau/Controls/TickBackground.cs](OpenUtau/Controls/TickBackground.cs)
- [OpenUtau/Controls/TrackHeader.axaml](OpenUtau/Controls/TrackHeader.axaml)
- [OpenUtau/Controls/TrackHeader.axaml.cs](OpenUtau/Controls/TrackHeader.axaml.cs)
- [OpenUtau/Controls/TrackHeaderCanvas.cs](OpenUtau/Controls/TrackHeaderCanvas.cs)
- [OpenUtau/ViewConstants.cs](OpenUtau/ViewConstants.cs)
- [OpenUtau/ViewModels/TrackHeaderViewModel.cs](OpenUtau/ViewModels/TrackHeaderViewModel.cs)
- [OpenUtau/ViewModels/TrackSettingsViewModel.cs](OpenUtau/ViewModels/TrackSettingsViewModel.cs)
- [OpenUtau/ViewModels/TracksViewModel.cs](OpenUtau/ViewModels/TracksViewModel.cs)
- [OpenUtau/Views/MixFxDialog.axaml.cs](OpenUtau/Views/MixFxDialog.axaml.cs)

</details>



This page describes the core hierarchical data structures in OpenUtau, specifically the project, track, and part layers. It covers the `UProject` container, the configuration of `UTrack`, the distinction between `UVoicePart` and `UWavePart`, and the underlying `TimeAxis` system that manages the conversion between musical time (ticks) and physical time (milliseconds).

## Data Hierarchy Overview

The OpenUtau data model follows a strict hierarchy where the project acts as the root container. This model is designed for high performance and clean serialization into the native `.ustx` (YAML) format.

### Code-to-Concept Mapping

The following diagram maps natural language concepts to the specific classes and files that implement them in the OpenUtau codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProjectConcept["Project File"]
        Timeline["Musical Timeline"]
        Mixer["Mixer / Tracks"]
        Part["Audio/Midi Clips"]
    end

    subgraph "Code Entity Space"
        UProject["UProject (OpenUtau.Core/Ustx/UProject.cs)"]
        TimeAxis["TimeAxis (OpenUtau.Core/Util/TimeAxis.cs)"]
        UTrack["UTrack (OpenUtau.Core/Ustx/UTrack.cs)"]
        UPart["UPart (Base Class)"]
        UVoicePart["UVoicePart (Notes)"]
        UWavePart["UWavePart (Audio)"]
    end

    ProjectConcept --- UProject
    Timeline --- TimeAxis
    Mixer --- UTrack
    Part --- UPart
    UPart --- UVoicePart
    UPart --- UWavePart
```
Sources: [OpenUtau.Core/Ustx/UProject.cs:35-72](), [OpenUtau.Core/Ustx/UTrack.cs:70-104](), [OpenUtau.Core/Util/TimeAxis.cs]()

---

## UProject: The Root Container

`UProject` is the central data structure containing all project-level metadata, global expressions, and timing information.

### Key Components
*   **Resolution:** Fixed at 480 PPQ (Parts Per Quarter note) [OpenUtau.Core/Ustx/UProject.cs:42]().
*   **Timing Structures:** 
    *   `tempos`: A list of `UTempo` objects defining BPM at specific tick positions [OpenUtau.Core/Ustx/UProject.cs:9-19, 54]().
    *   `timeSignatures`: A list of `UTimeSignature` objects defining meter changes at bar positions [OpenUtau.Core/Ustx/UProject.cs:21-33, 53]().
*   **Expressions:** A dictionary of `UExpressionDescriptor` defining project-wide automation types like `DYN` (Dynamics), `PITD` (Pitch Deviation), and `CLR` (Voice Color) [OpenUtau.Core/Ustx/UProject.cs:48-49]().
*   **Validation Pipeline:** The `ValidateFull()` and `Validate()` methods ensure that all child tracks and parts are consistent with the current project state (e.g., singer availability) [OpenUtau.Core/Ustx/UProject.cs:175-181]().

### Serialization Hooks
Before saving to a `.ustx` file, `UProject` executes `BeforeSave()`. This method flattens the polymorphic `parts` list into separate `voiceParts` and `waveParts` lists to facilitate YAML serialization [OpenUtau.Core/Ustx/UProject.cs:142-161]().

**Sources:** [OpenUtau.Core/Ustx/UProject.cs:35-161](), [OpenUtau.Core/Format/USTx.cs:97-104]()

---

## TimeAxis: Tick-to-Millisecond System

The `TimeAxis` class manages the complex relationship between musical ticks and absolute time in milliseconds, accounting for multiple tempo changes and time signature shifts.

| Function | Purpose |
| :--- | :--- |
| `BarBeatToTickPos(bar, beat)` | Converts musical bar/beat notation to a global tick position [OpenUtau/ViewModels/TracksViewModel.cs:60](). |
| `TickPosToMillisecond(tick)` | Calculates the absolute time for a given tick based on the tempo map. |
| `BuildSegments(project)` | Rebuilds the internal timing cache whenever tempos or time signatures change [OpenUtau.Core/Ustx/UProject.cs:79](). |

**Sources:** [OpenUtau.Core/Ustx/UProject.cs:72, 79](), [OpenUtau/ViewModels/TracksViewModel.cs:60](), [OpenUtau.Core/Util/TimeAxis.cs]()

---

## UTrack: Mixer & Renderer Configuration

Each `UTrack` represents a horizontal lane in the arrangement view and holds the configuration for synthesis.

### Implementation Details
*   **Singer Management:** Tracks hold a reference to a `USinger`. If a singer is missing, a "missing" placeholder is created [OpenUtau.Core/Ustx/UTrack.cs:78-86, 151-156]().
*   **Phonemizer:** Every track has a `Phonemizer` (defaulting to `DefaultPhonemizer`) which handles the conversion of lyrics to phonetic symbols [OpenUtau.Core/Ustx/UTrack.cs:87-88]().
*   **Renderer Settings:** Encapsulated in `URenderSettings`, this defines which engine (e.g., Classic, Worldline, DiffSinger) and supporting tools (resampler/wavtool) are used [OpenUtau.Core/Ustx/UTrack.cs:11-68]().
*   **Mixer State:** Includes `Volume` (dB), `Pan`, `Mute`, and `Solo` flags [OpenUtau.Core/Ustx/UTrack.cs:92-99]().

### Track Validation Flow
The `URenderSettings.Validate` method is responsible for ensuring the selected renderer is compatible with the singer's type. If no renderer is specified, it fetches the default for that singer type [OpenUtau.Core/Ustx/UTrack.cs:20-59]().

**Sources:** [OpenUtau.Core/Ustx/UTrack.cs:11-104](), [OpenUtau/ViewModels/TrackHeaderViewModel.cs:65-112]()

---

## Part Model: UVoicePart & UWavePart

Parts are the building blocks placed on tracks. All parts inherit from `UPart`, which defines basic properties like `position` (ticks), `trackNo`, and `name`.

### UVoicePart
Contains note data for synthesis.
*   **Notes:** A list of `UNote` objects.
*   **Automation:** Contains `UCurve` data for continuous expressions like pitch or dynamics.
*   **Validation:** During project validation, `UVoicePart` ensures all notes are correctly snapped and phonemes are updated via the track's phonemizer.

### UWavePart
Contains external audio data.
*   **File Reference:** Points to a `.wav` file on disk.
*   **Properties:** Includes `sampleOffset` and `channels`.
*   **Waveform:** Used by the UI to render the thumbnail in the track view.

**Sources:** [OpenUtau.Core/Ustx/UProject.cs:149-160](), [OpenUtau/ViewModels/TracksViewModel.cs:40-55]()

---

## Data Flow: UI to Model

The interaction between the user interface and the underlying model is managed via ViewModels and the `DocManager` command system.

```mermaid
sequenceDiagram
    participant UI as TrackHeader (View)
    participant VM as TrackHeaderViewModel
    participant DM as DocManager
    participant Model as UTrack / UProject

    UI->>VM: User clicks Mute (OpenUtau/Controls/TrackHeader.axaml:124)
    VM->>Model: track.Mute = true (OpenUtau/ViewModels/TrackHeaderViewModel.cs:140)
    VM->>DM: ExecuteCmd(VolumeChangeNotification) (OpenUtau/ViewModels/TrackHeaderViewModel.cs:131)
    DM->>UI: Notify Subscribers (Refresh UI)
    
    UI->>VM: User selects Singer (OpenUtau/Controls/TrackHeader.axaml.cs:109)
    VM->>DM: StartUndoGroup (OpenUtau/ViewModels/TrackHeaderViewModel.cs:70)
    VM->>DM: ExecuteCmd(TrackChangeSingerCommand) (OpenUtau/ViewModels/TrackHeaderViewModel.cs:71)
    DM->>Model: Update UTrack.singer
    Model->>Model: Validate(options, project) (OpenUtau.Core/Ustx/UTrack.cs:158)
    DM->>VM: RaisePropertyChanged(Singer) (OpenUtau/ViewModels/TrackHeaderViewModel.cs:79)
    VM->>UI: Update Avatar/Name
```

### Key UI Integration Points
*   **TrackHeader:** The Avalonia control that displays track state [OpenUtau/Controls/TrackHeader.axaml:7-10]().
*   **TrackHeaderViewModel:** Bridges the `UTrack` model to the UI, handling commands for singer selection, phonemizer switching, and volume updates [OpenUtau/ViewModels/TrackHeaderViewModel.cs:22-48]().
*   **TrackHeaderCanvas:** A custom canvas that manages the layout of multiple track headers and the "Add Track" button [OpenUtau/Controls/TrackHeaderCanvas.cs:14-49]().

**Sources:** [OpenUtau/ViewModels/TrackHeaderViewModel.cs:65-143](), [OpenUtau/Controls/TrackHeader.axaml.cs:89-102](), [OpenUtau/Controls/TrackHeaderCanvas.cs:52-116]()

---

# Page: Note, Phoneme & Expression Model

# Note, Phoneme & Expression Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/VoicebankInstaller.cs](OpenUtau.Core/Classic/VoicebankInstaller.cs)
- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/Commands/ProjectCommands.cs](OpenUtau.Core/Commands/ProjectCommands.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/Ustx/UCurve.cs](OpenUtau.Core/Ustx/UCurve.cs)
- [OpenUtau.Core/Ustx/UExpression.cs](OpenUtau.Core/Ustx/UExpression.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau/Controls/ExpressionCanvas.cs](OpenUtau/Controls/ExpressionCanvas.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/Styles/Styles.axaml](OpenUtau/Styles/Styles.axaml)
- [OpenUtau/ViewModels/ExpressionsViewModel.cs](OpenUtau/ViewModels/ExpressionsViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/SingerSetupViewModel.cs](OpenUtau/ViewModels/SingerSetupViewModel.cs)
- [OpenUtau/Views/ExpressionsDialog.axaml](OpenUtau/Views/ExpressionsDialog.axaml)
- [OpenUtau/Views/ExpressionsDialog.axaml.cs](OpenUtau/Views/ExpressionsDialog.axaml.cs)
- [OpenUtau/Views/NoteDefaultsDialog.axaml](OpenUtau/Views/NoteDefaultsDialog.axaml)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)
- [OpenUtau/Views/SingerSetupDialog.axaml](OpenUtau/Views/SingerSetupDialog.axaml)
- [OpenUtau/Views/SingerSetupDialog.axaml.cs](OpenUtau/Views/SingerSetupDialog.axaml.cs)
- [OpenUtau/Views/TrackSettingsDialog.axaml.cs](OpenUtau/Views/TrackSettingsDialog.axaml.cs)

</details>



This page documents the core data structures and logic governing notes, phonemes, and expressions within the OpenUtau `USTx` project model. It covers the hierarchical relationship between these entities, the pitch and vibrato systems, and the expression system used for both discrete and continuous automation.

## Core Data Model Overview

The data model follows a strict hierarchy where a `UVoicePart` contains a sorted set of `UNote` objects. Each note, after being processed by a phonemizer, results in one or more `UPhoneme` objects.

### UNote
The `UNote` class represents a musical note. It is defined by its position, duration, and tone, but also carries complex data for pitch curves and vibrato.

*   **Positioning**: `position` is in ticks relative to the start of the part [OpenUtau.Core/Ustx/UNote.cs:17]().
*   **Pitch**: Controlled by the `UPitch` class, which contains a list of `PitchPoint` objects for manual pitch bending [OpenUtau.Core/Ustx/UNote.cs:21]().
*   **Vibrato**: Controlled by the `UVibrato` class [OpenUtau.Core/Ustx/UNote.cs:22]().
*   **Lyric & Phonetics**: Supports standard lyrics and phonetic hints using the `[phoneme]` syntax [OpenUtau.Core/Ustx/UNote.cs:12,121]().

### UPhoneme
`UPhoneme` represents the actual sound units to be rendered. While notes are user-editable, phonemes are largely generated by the `Phonemizer` and validated against the singer's `OTO` (Offset/Overlap/Preutter) settings.

*   **Timing**: `preutter` and `overlap` are calculated based on the singer's OTO and stretched by the `VEL` (Velocity) expression [OpenUtau.Core/Ustx/UPhoneme.cs:106-108]().
*   **Envelope**: A 5-point amplitude envelope (`p0` to `p4`) that controls the volume contour of the phoneme [OpenUtau.Core/Ustx/UPhoneme.cs:153-172]().

### System Entity Mapping

The following diagram maps natural language concepts to the specific classes and properties in the OpenUtau codebase.

**Note and Phoneme Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        L_Note["Note"]
        L_Pitch["Pitch Bend"]
        L_Vib["Vibrato"]
        L_Phoneme["Phoneme"]
        L_OTO["OTO Settings"]
    end

    subgraph "Code Entity Space"
        UNote["UNote (OpenUtau.Core.Ustx)"]
        UPitch["UPitch (OpenUtau.Core.Ustx)"]
        UVibrato["UVibrato (OpenUtau.Core.Ustx)"]
        UPhoneme["UPhoneme (OpenUtau.Core.Ustx)"]
        UOto["UOto (OpenUtau.Api)"]
    end

    L_Note --> UNote
    L_Pitch --> UPitch
    L_Vib --> UVibrato
    L_Phoneme --> UPhoneme
    L_OTO --> UOto

    UNote -- "pitch" --> UPitch
    UNote -- "vibrato" --> UVibrato
    UPhoneme -- "oto" --> UOto
    UNote -- "phonemes (via Part)" --> UPhoneme
```
Sources: [OpenUtau.Core/Ustx/UNote.cs:11-22](), [OpenUtau.Core/Ustx/UPhoneme.cs:8-17]()

---

## Expression System

Expressions in OpenUtau are descriptors for parameters that modify the voice. They can be discrete (per-note/per-phoneme) or continuous (curves).

### Expression Descriptors
Each expression is defined by a `UExpressionDescriptor` which specifies its name, abbreviation (`abbr`), type, and value range [OpenUtau.Core/Ustx/UExpression.cs]().

| Abbr | Name | Type | Description |
| :--- | :--- | :--- | :--- |
| `DYN` | Dynamics | Curve | Continuous volume automation. |
| `PITD` | Pitch Deviation | Curve | Continuous pitch deviation in cents. |
| `VEL` | Velocity | Numerical | Stretches consonant length [OpenUtau.Core/Ustx/UPhoneme.cs:106](). |
| `CLR` | Voice Color | Options | Selects sub-banks (e.g., Power, Soft) [OpenUtau.Core/Ustx/UNote.cs:144](). |
| `ALT` | Alternate | Numerical | Selects alternative OTO aliases [OpenUtau.Core/Ustx/UNote.cs:142](). |
| `SHFT` | Tone Shift | Numerical | Shifts the tone of a phoneme [OpenUtau.Core/Ustx/UNote.cs:150]().

### UCurve (Continuous Automation)
`UCurve` stores automation data as a series of points. These are typically used for `DYN`, `PITD`, and other user-defined parameters that vary over time within a `UVoicePart` [OpenUtau.Core/Ustx/UCurve.cs]().

**Expression Data Flow**
```mermaid
graph LR
    subgraph "UI Layer"
        ExpCanvas["ExpressionCanvas.cs"]
        ExpDialog["ExpressionsDialog.axaml"]
    end

    subgraph "Logic Layer"
        SetExpCmd["SetNoteExpressionCommand"]
        SetPhonemeExpCmd["SetPhonemeExpressionCommand"]
    end

    subgraph "Data Model"
        UNote_E["UNote.phonemeExpressions"]
        UPhoneme_E["UPhoneme.GetExpression()"]
        UCurve_D["UVoicePart.curves"]
    end

    ExpCanvas --> SetExpCmd
    ExpDialog --> SetExpCmd
    SetExpCmd --> UNote_E
    UNote_E --> UPhoneme_E
    ExpCanvas --> UCurve_D
```
Sources: [OpenUtau/Controls/ExpressionCanvas.cs:100-150](), [OpenUtau.Core/Commands/ExpCommands.cs:23-49](), [OpenUtau.Core/Ustx/UPhoneme.cs:106]()

---

## NoteCommands & Undo/Redo Pattern

OpenUtau implements a command-based undo/redo system managed by `DocManager`. All modifications to notes or expressions must be encapsulated in a `UCommand`.

### Command Execution Flow
1.  **Start Group**: `DocManager.Inst.StartUndoGroup()` is called to group multiple operations (e.g., moving multiple notes) into one undo step [OpenUtau.Core/DocManager.cs:187]().
2.  **Execute**: `DocManager.Inst.ExecuteCmd(command)` is called. This triggers the command's `Execute()` method and pushes it to the `undoQueue` [OpenUtau.Core/DocManager.cs:202]().
3.  **Validation**: After execution, the `DocManager` triggers a validation pass on the affected `UPart` to update timing, phonemes, and error states [OpenUtau.Core/DocManager.cs:214]().

### Key Note Commands
*   **AddNoteCommand**: Adds notes to a part and automatically extends the part duration if necessary [OpenUtau.Core/Commands/NoteCommands.cs:24-62]().
*   **MoveNoteCommand**: Changes `position` and `tone`. It handles removing and re-inserting notes into the `SortedSet` to maintain order [OpenUtau.Core/Commands/NoteCommands.cs:84-115]().
*   **ResizeNoteCommand**: Adjusts the `duration` property [OpenUtau.Core/Commands/NoteCommands.cs:117-158]().
*   **ChangeNoteLyricCommand**: Modifies the `lyric` of a note [OpenUtau.Core/Commands/NoteCommands.cs:181-209]().

**Command Pattern Diagram**
```mermaid
sequenceDiagram
    participant UI as NoteEditStates.cs
    participant DM as DocManager
    participant CMD as NoteCommand
    participant Part as UVoicePart

    UI->>DM: StartUndoGroup("move")
    UI->>CMD: Create(part, notes, delta)
    UI->>DM: ExecuteCmd(CMD)
    DM->>CMD: Execute()
    CMD->>Part: Modify notes collection
    DM->>DM: Validate(part)
    UI->>DM: EndUndoGroup()
```
Sources: [OpenUtau/Views/NoteEditStates.cs:141-180](), [OpenUtau.Core/DocManager.cs:187-215](), [OpenUtau.Core/Commands/NoteCommands.cs:95-104]()

---

## Batch Operations & Macros

Batch edits are implemented via the `BatchEdit` interface. These allow for complex transformations of note data across a selection or an entire part.

*   **QuantizeNotes**: Snaps note positions and durations to a specified grid [OpenUtau.Core/Editing/NoteBatchEdits.cs:141-169]().
*   **AutoLegato**: Removes gaps between adjacent notes by extending the duration of the preceding note [OpenUtau.Core/Editing/NoteBatchEdits.cs:171-180]().
*   **Transpose**: Shifts the `tone` of selected notes by a given interval [OpenUtau.Core/Editing/NoteBatchEdits.cs:120-139]().
*   **AddTailNote**: Automatically adds "breath" or "release" notes (e.g., "R" or "br") at the end of phrases [OpenUtau.Core/Editing/NoteBatchEdits.cs:9-42]().
*   **RemoveTailNote**: Removes "tail" notes with a specific lyric [OpenUtau.Core/Editing/NoteBatchEdits.cs:44-72]().
*   **AddBreathNote**: Adds breath notes before selected notes, adjusting duration based on surrounding notes [OpenUtau.Core/Editing/NoteBatchEdits.cs:75-117]().

Sources: [OpenUtau.Core/Editing/NoteBatchEdits.cs:1-180]()

---

# Page: File Formats & Import/Export

# File Formats & Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/Flags/UstFlag.cs](OpenUtau.Core/Classic/Flags/UstFlag.cs)
- [OpenUtau.Core/Classic/Flags/UstFlagParser.cs](OpenUtau.Core/Classic/Flags/UstFlagParser.cs)
- [OpenUtau.Core/Classic/Ust.cs](OpenUtau.Core/Classic/Ust.cs)
- [OpenUtau.Core/Classic/UstNote.cs](OpenUtau.Core/Classic/UstNote.cs)
- [OpenUtau.Core/Format/Formats.cs](OpenUtau.Core/Format/Formats.cs)
- [OpenUtau.Core/Format/MidiWriter.cs](OpenUtau.Core/Format/MidiWriter.cs)
- [OpenUtau.Core/Format/MusicXML.cs](OpenUtau.Core/Format/MusicXML.cs)
- [OpenUtau.Core/Format/MusicXMLModel.cs/MusicXMLSchema.cs](OpenUtau.Core/Format/MusicXMLModel.cs/MusicXMLSchema.cs)
- [OpenUtau.Core/Format/MusicXMLModel.cs/ScorePartwisePartMeasure.cs](OpenUtau.Core/Format/MusicXMLModel.cs/ScorePartwisePartMeasure.cs)
- [OpenUtau.Core/Format/USTx.cs](OpenUtau.Core/Format/USTx.cs)
- [OpenUtau.Core/Format/Ufdata.cs](OpenUtau.Core/Format/Ufdata.cs)
- [OpenUtau.Core/Format/VSQx.cs](OpenUtau.Core/Format/VSQx.cs)
- [OpenUtau.Core/Format/Wave.cs](OpenUtau.Core/Format/Wave.cs)
- [OpenUtau.Core/Ustx/UProject.cs](OpenUtau.Core/Ustx/UProject.cs)
- [OpenUtau.Core/Util/MessageCustomizableException.cs](OpenUtau.Core/Util/MessageCustomizableException.cs)
- [OpenUtau.Test/Classic/Flags/UstFlagParserTest.cs](OpenUtau.Test/Classic/Flags/UstFlagParserTest.cs)
- [OpenUtau.Test/Classic/UstTest.cs](OpenUtau.Test/Classic/UstTest.cs)
- [OpenUtau.Test/Core/Format/MusicXMLTest.cs](OpenUtau.Test/Core/Format/MusicXMLTest.cs)
- [OpenUtau.Test/Files/MusicXML/03b-Rhythm-Backup.musicxml](OpenUtau.Test/Files/MusicXML/03b-Rhythm-Backup.musicxml)
- [OpenUtau.Test/Files/MusicXML/21c-Chords-ThreeNotesDuration.musicxml](OpenUtau.Test/Files/MusicXML/21c-Chords-ThreeNotesDuration.musicxml)
- [OpenUtau.Test/Files/MusicXML/33b-Spanners-Tie.musicxml](OpenUtau.Test/Files/MusicXML/33b-Spanners-Tie.musicxml)
- [OpenUtau.Test/Files/MusicXML/61a-Lyrics.musicxml](OpenUtau.Test/Files/MusicXML/61a-Lyrics.musicxml)

</details>





OpenUtau supports a wide variety of project and audio formats, ranging from its native YAML-based `USTX` format to legacy UTAU `UST` files, industry-standard `MIDI`, and specialized formats like `VSQx` and `MusicXML`. The system utilizes a centralized dispatcher to detect file types and route them to specific loaders or writers.

## Format Dispatching & Detection

The `Formats` class serves as the primary entry point for all file I/O operations. It contains logic to identify a file's format by inspecting the first few lines of the file content rather than relying solely on file extensions.

### Format Detection Logic
The `Formats.DetectProjectFormat` function reads the first 10 lines of a file and searches for specific signature strings:

| Format | Signature String | Source |
| :--- | :--- | :--- |
| **UST** | `[#SETTING]` | [OpenUtau.Core/Format/Formats.cs:11-11]() |
| **USTX (YAML)** | `ustx_version:` | [OpenUtau.Core/Format/Formats.cs:13-13]() |
| **USTX (JSON)** | `"ustxVersion":` | [OpenUtau.Core/Format/Formats.cs:12-12]() |
| **VSQ3** | `http://www.yamaha.co.jp/vocaloid/schema/vsq3/` | [OpenUtau.Core/Format/Formats.cs:14-14]() |
| **VSQ4** | `http://www.yamaha.co.jp/vocaloid/schema/vsq4/` | [OpenUtau.Core/Format/Formats.cs:15-15]() |
| **MIDI** | `MThd` | [OpenUtau.Core/Format/Formats.cs:16-16]() |
| **Ufdata** | `"formatVersion":` | [OpenUtau.Core/Format/Formats.cs:17-17]() |
| **MusicXML** | `score-partwise` | [OpenUtau.Core/Format/Formats.cs:18-18]()

### Data Flow: Project Loading
The following diagram illustrates how a file path is converted into a `UProject` entity.

**Project Loading Sequence**
```mermaid
sequenceDiagram
    participant UI as MainWindow/DocManager
    participant F as Formats
    participant L as Specific Loader (Ust/Ustx/VSQx)
    participant P as UProject

    UI->>F: LoadProject(files[])
    F->>F: DetectProjectFormat(files[0])
    alt Format is Ustx
        F->>L: Ustx.Load(file)
    else Format is Ust
        F->>L: Ust.Load(files[])
    else Format is VSQx
        F->>L: VSQx.Load(file)
    end
    L->>P: new UProject()
    L->>P: AfterLoad()
    L->>P: ValidateFull()
    F->>UI: ExecuteCmd(LoadProjectNotification)
```
Sources: [OpenUtau.Core/Format/Formats.cs:51-92](), [OpenUtau.Core/Format/Formats.cs:20-45]()

---

## Supported Formats

### 1. USTX (Native Format)
USTX is the native OpenUtau format, serialized using YAML via the `YamlDotNet` library. It stores project metadata, tracks, and parts in a hierarchical structure.

- **Version Management:** The current version is defined as `0.9` [OpenUtau.Core/Format/USTx.cs:13-13]().
- **Serialization:** Before saving, the project invokes `BeforeSave()` to organize transient fields like `voiceParts` and `waveParts` [OpenUtau.Core/Ustx/UProject.cs:142-161]().
- **Default Expressions:** Upon creation or loading, OpenUtau populates the project with standard expressions (DYN, PITD, CLR, etc.) via `AddDefaultExpressions` [OpenUtau.Core/Format/USTx.cs:40-81]().

Sources: [OpenUtau.Core/Format/USTx.cs:12-133](), [OpenUtau.Core/Ustx/UProject.cs:35-161]()

### 2. UST (Classic UTAU)
The `Ust` class handles loading and merging classic UTAU files. Unlike other formats, multiple UST files can be loaded simultaneously to form a multi-track project [OpenUtau.Classic/Ust.cs:20-57]().

- **Encoding Detection:** OpenUtau attempts to detect the character set by reading the `Charset=` line in the UST header, defaulting to `Shift-JIS` if not found [OpenUtau.Classic/Ust.cs:59-73]().
- **Note Parsing:** The `UstNote.Parse` method handles legacy parameters like `Length`, `NoteNum`, `PBW`, and `PBS` (pitch curves) [OpenUtau.Core/Classic/UstNote.cs:156-180]().
- **Pitch Translation:** Classic `PBS`, `PBW`, and `PBY` values are converted into OpenUtau's `PitchPoint` system [OpenUtau.Core/Classic/UstNote.cs:101-137]().

Sources: [OpenUtau.Classic/Ust.cs:15-143](), [OpenUtau.Core/Classic/UstNote.cs:11-180]()

### 3. MIDI
MIDI import is handled by the `MidiWriter` class using the `Melanchall.DryWetMidi` library.

- **Lyric Encoding:** OpenUtau uses an `EncodingDetector` to sniff the encoding of MIDI text/lyric events [OpenUtau.Core/Format/MidiWriter.cs:13-38]().
- **Resolution Mapping:** MIDI ticks are scaled to OpenUtau's internal resolution (480 PPQ) [OpenUtau.Core/Format/MidiWriter.cs:134-134]().
- **Tempo/Time Signatures:** The `TempoMap` from the MIDI file is parsed into `UTempo` and `UTimeSignature` lists [OpenUtau.Core/Format/MidiWriter.cs:121-175]().

Sources: [OpenUtau.Core/Format/MidiWriter.cs:40-147]()

### 4. VSQx (Vocaloid 3/4)
The `VSQx` class uses `XmlDocument` and `XmlNamespaceManager` to parse Vocaloid project files.

- **Pitch Translation:** VSQx pitch curves (PIT/PBS) are translated into OpenUtau pitch points. The loader handles the tick-shift caused by `preMeasure` settings [OpenUtau.Core/Format/VSQx.cs:92-93]().
- **Namespace Handling:** It dynamically switches between `v3` and `v4` XML namespaces based on the root node [OpenUtau.Core/Format/VSQx.cs:26-33]().

Sources: [OpenUtau.Core/Format/VSQx.cs:11-126]()

### 5. MusicXML & Ufdata
- **MusicXML:** Primarily used for importing from notation software. It supports complex note features like ties, slurs, and syllabic lyrics [OpenUtau.Core/Format/MusicXML.cs:13-156]().
- **Ufdata:** A JSON-based exchange format compatible with UtaFormatix. It maps `UfNote`, `UfPitch`, and `UfTrack` directly to the OpenUtau model [OpenUtau.Core/Format/Ufdata.cs:10-148]().

Sources: [OpenUtau.Core/Format/MusicXML.cs:13-156](), [OpenUtau.Core/Format/Ufdata.cs:10-148]()

---

## Audio File Support (WAV/MP3/FLAC/OGG)

The `Wave` class provides a unified interface for opening various audio formats using `NAudio` and its extensions.

### Supported Audio Extensions
| Format | Reader Implementation | Detection |
| :--- | :--- | :--- |
| **WAV** | `WaveFileReader` | RIFF header |
| **MP3** | `Mp3FileReaderBase` | .mp3 extension |
| **OGG (Vorbis/Opus)** | `VorbisWaveReader` / `OpusOggWaveReader` | OggS header |
| **FLAC** | `FlacReader` | fLaC header |
| **AIFF** | `AiffFileReader` | .aiff extension |

Sources: [OpenUtau.Core/Format/Wave.cs:16-51]()

### Audio Processing Pipeline
When an audio file is loaded (e.g., for a `UWavePart`), OpenUtau performs several conversions:
1. **Resampling:** Samples are resampled to 44,100 Hz using `WdlResamplingSampleProvider` [OpenUtau.Core/Format/Wave.cs:55-57]().
2. **Stereo Conversion:** Multi-channel files are mixed down to stereo [OpenUtau.Core/Format/Wave.cs:58-60]().
3. **Peak Building:** Waveform peaks are generated for UI rendering using a progress-reporting loop [OpenUtau.Core/Format/Wave.cs:87-130]().

Sources: [OpenUtau.Core/Format/Wave.cs:55-130]()

---

## Code Entity Map

The following diagram maps the logical file operations to the specific classes and methods in the codebase.

**File System to Code Entity Mapping**
```mermaid
classDiagram
    class Formats {
        +DetectProjectFormat(string file)
        +ReadProject(string[] files)
        +LoadProject(string[] files)
    }
    class Ustx {
        +Load(string filePath)
        +Save(string filePath, UProject project)
    }
    class Ust {
        +Load(string[] files)
        +ParsePart(UProject project, UVoicePart part, List blocks)
    }
    class MidiWriter {
        +LoadProject(string file)
        +ParseTempos(TempoMap tempoMap, short PPQ)
    }
    class VSQx {
        +Load(string file)
    }
    class MusicXML {
        +LoadProject(string file)
    }
    class Ufdata {
        +Load(string file)
    }
    class Wave {
        +OpenFile(string filepath)
        +GetSamples(ISampleProvider provider)
    }

    Formats ..> Ustx : calls
    Formats ..> Ust : calls
    Formats ..> MidiWriter : calls
    Formats ..> VSQx : calls
    Formats ..> MusicXML : calls
    Formats ..> Ufdata : calls
    Ust ..> UstNote : parses
    Wave ..> NAudio : utilizes
```
Sources: [OpenUtau.Core/Format/Formats.cs:10-109](), [OpenUtau.Core/Format/USTx.cs:12-133](), [OpenUtau.Classic/Ust.cs:15-95](), [OpenUtau.Core/Format/Wave.cs:13-144](), [OpenUtau.Core/Format/VSQx.cs:11-126](), [OpenUtau.Core/Format/MusicXML.cs:76-83](), [OpenUtau.Core/Format/Ufdata.cs:116-147]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Ustx/UTrack.cs](OpenUtau.Core/Ustx/UTrack.cs)
- [OpenUtau.Core/Util/Preferences.cs](OpenUtau.Core/Util/Preferences.cs)
- [OpenUtau/Controls/TrackHeader.axaml](OpenUtau/Controls/TrackHeader.axaml)
- [OpenUtau/Controls/TrackHeader.axaml.cs](OpenUtau/Controls/TrackHeader.axaml.cs)
- [OpenUtau/Controls/TrackHeaderCanvas.cs](OpenUtau/Controls/TrackHeaderCanvas.cs)
- [OpenUtau/Strings/Strings.axaml](OpenUtau/Strings/Strings.axaml)
- [OpenUtau/ViewConstants.cs](OpenUtau/ViewConstants.cs)
- [OpenUtau/ViewModels/MainWindowViewModel.cs](OpenUtau/ViewModels/MainWindowViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModel.cs](OpenUtau/ViewModels/NotesViewModel.cs)
- [OpenUtau/ViewModels/PianoRollViewModel.cs](OpenUtau/ViewModels/PianoRollViewModel.cs)
- [OpenUtau/ViewModels/TrackHeaderViewModel.cs](OpenUtau/ViewModels/TrackHeaderViewModel.cs)
- [OpenUtau/ViewModels/TracksViewModel.cs](OpenUtau/ViewModels/TracksViewModel.cs)
- [OpenUtau/Views/MainWindow.axaml](OpenUtau/Views/MainWindow.axaml)
- [OpenUtau/Views/MainWindow.axaml.cs](OpenUtau/Views/MainWindow.axaml.cs)
- [OpenUtau/Views/MixFxDialog.axaml.cs](OpenUtau/Views/MixFxDialog.axaml.cs)

</details>



OpenUtau utilizes the **Avalonia** framework following the **Model-View-ViewModel (MVVM)** pattern to provide a cross-platform, high-performance editing environment [OpenUtau/OpenUtau.csproj:56-66](). The UI is divided into two primary contexts: the project-level Tracks View and the note-level Piano Roll Editor.

## Architecture Overview

The UI architecture separates visual definitions (AXAML) from application logic (ViewModels). Data binding and reactive commands are facilitated by **ReactiveUI** [OpenUtau/OpenUtau.csproj:60]().

### UI Component Hierarchy
The following diagram illustrates the relationship between the main window, its view models, and the core management singletons.

**UI System Map**
```mermaid
graph TD
    subgraph "View Layer (Avalonia)"
        MW["MainWindow"]
        PR["PianoRoll"]
        SW["SplashWindow"]
    end

    subgraph "ViewModel Layer (ReactiveUI)"
        MWVM["MainWindowViewModel"]
        PRVM["PianoRollViewModel"]
        NVM["NotesViewModel"]
        TVM["TracksViewModel"]
        PBVM["PlaybackViewModel"]
    end

    subgraph "Core Layer"
        DM["DocManager"]
        PM["PlaybackManager"]
        SM["SingerManager"]
    end

    MW --> MWVM
    MWVM --> TVM
    MWVM --> PBVM
    PR --> PRVM
    PRVM --> NVM
    PRVM --> PBVM
    
    MWVM -.-> DM
    PBVM -.-> PM
    TVM -.-> DM
    SW -.-> SM
    SW -.-> DM
```
Sources: [OpenUtau/Views/MainWindow.axaml.cs:53-60](), [OpenUtau/ViewModels/MainWindowViewModel.cs:99-101](), [OpenUtau/Views/SplashWindow.axaml.cs:34-43](), [OpenUtau/ViewModels/PianoRollViewModel.cs:45-49]()

## Main Window & Tracks View

The `MainWindow` serves as the primary application shell. It manages the top-level menu system, project lifecycle (New, Open, Save), and the high-level arrangement of tracks [OpenUtau/Views/MainWindow.axaml:20-85]().

*   **MainWindowViewModel**: Coordinates the overall state, including whether the "Welcome" page or the "Tracks" page is active [OpenUtau/ViewModels/MainWindowViewModel.cs:54-57](). It also handles commands for adding/deleting tempo and time signature changes [OpenUtau/ViewModels/MainWindowViewModel.cs:82-85]().
*   **TracksViewModel**: Manages the collection of tracks, track headers (singers, phonemizers), and part-level operations like splitting or merging [OpenUtau/ViewModels/TracksViewModel.cs:88](). It also defines properties for track height, width, and scroll offsets [OpenUtau/ViewModels/TracksViewModel.cs:68-74]().
*   **TrackHeader**: A user control representing an individual track in the Tracks View, displaying singer, phonemizer, renderer, volume, pan, mute/solo controls, and track name [OpenUtau/Controls/TrackHeader.axaml:7-12]().
*   **Playback Integration**: A `DispatcherTimer` updates the playhead position every 15ms by polling the `PlaybackManager` [OpenUtau/Views/MainWindow.axaml.cs:68-72]().

For details, see [Main Window & Tracks View](#3.1).

Sources: [OpenUtau/Views/MainWindow.axaml.cs:31-103](), [OpenUtau/ViewModels/MainWindowViewModel.cs:47-132](), [OpenUtau/ViewModels/TracksViewModel.cs:64-89](), [OpenUtau/Controls/TrackHeader.axaml:7-12](), [OpenUtau/ViewModels/TrackHeaderViewModel.cs:23-48]()

## Piano Roll Editor

The `PianoRoll` is the central interface for note and pitch editing. It can operate as an embedded carousel item within the main window or as a detached secondary window [OpenUtau/ViewModels/PianoRollViewModel.cs:70]().

*   **NotesViewModel**: Handles the logic for note manipulation, including drawing, moving, resizing, and selection [OpenUtau/ViewModels/NotesViewModel.cs:103](). It manages properties like `TickWidth`, `TrackHeight`, `TickOffset`, and `TrackOffset` for rendering notes and other elements [OpenUtau/ViewModels/NotesViewModel.cs:41-46]().
*   **NoteEditStates**: Manages the state machine for mouse interactions (e.g., whether the user is currently drawing a note or modifying a pitch curve). The `EditTool` property in `PianoRollViewModel` determines the active editing mode [OpenUtau/ViewModels/PianoRollViewModel.cs:80-84]().
*   **Canvas Layers**: Separate surfaces handle notes, phonemes, and expressions (e.g., Velocity, Dynamics) [OpenUtau/ViewModels/PianoRollViewModel.cs:47-49](). The `NotesViewModel` includes flags like `ShowVibrato`, `ShowPitch`, `ShowPhoneme`, and `ShowExpressions` to control visibility [OpenUtau/ViewModels/NotesViewModel.cs:57-62]().

For details, see [Piano Roll Editor](#3.2).

Sources: [OpenUtau/ViewModels/PianoRollViewModel.cs:45-132](), [OpenUtau/Views/MainWindow.axaml:114-125](), [OpenUtau/ViewModels/NotesViewModel.cs:38-63]()

## Dialogs & Auxiliary Views

OpenUtau uses specialized dialogs for configuration and batch operations. These are typically spawned from the `MainWindow` or `PianoRoll` menus.

| Dialog | Purpose |
| :--- | :--- |
| `SingersDialog` | Management of installed voicebanks [OpenUtau/Views/MainWindow.axaml:73](). |
| `PreferencesDialog` | Application-wide settings (Audio, Paths, UI) [OpenUtau/Views/MainWindow.axaml:77](). |
| `TypeInDialog` | Generic text/value input (e.g., BPM, Tempo changes) [OpenUtau/Views/MainWindow.axaml.cs:121-131](). |
| `UpdaterDialog` | Checks for and handles application updates [OpenUtau/Views/MainWindow.axaml.cs:97-100](). |
| `MixFxDialog` | Configures per-track audio effects [OpenUtau/Controls/TrackHeader.axaml.cs:181-184](). |
| `TrackSettingsDialog` | Edits track-specific settings like voice color remapping [OpenUtau/Controls/TrackHeader.axaml.cs:175-178](). |

For details, see [Dialogs & Auxiliary Views](#3.3).

Sources: [OpenUtau/Views/MainWindow.axaml.cs:109-151](), [OpenUtau/Views/MainWindow.axaml:55-84](), [OpenUtau/Controls/TrackHeader.axaml.cs:175-184]()

## Theming & Localization

The UI supports dynamic light/dark mode switching and extensive localization.

*   **Localization**: Strings are managed via Avalonia `ResourceDictionary` files, such as `Strings.axaml` [OpenUtau/Strings/Strings.axaml:1-17](). The system allows for real-time language switching without restarting the application.
*   **ThemeManager**: Handles the loading of YAML-based custom themes and manages the application's brush resources [OpenUtau/Views/SplashWindow.axaml.cs:15-21](). The `Preferences.Default.ThemeName` property controls the active theme [OpenUtau/Core/Util/Preferences.cs:152]().

For details, see [Theming & Localization](#3.4).

Sources: [OpenUtau/Views/SplashWindow.axaml.cs:15-21](), [OpenUtau/OpenUtau.csproj:53-54](), [OpenUtau/Strings/Strings.axaml:1-17](), [OpenUtau/Core/Util/Preferences.cs:152]()

## Startup Sequence

The `SplashWindow` initializes core managers and the audio backend before launching the `MainWindow`.

**Startup Flow**
```mermaid
sequenceDiagram
    participant S as SplashWindow
    participant TM as ToolsManager
    participant SM as SingerManager
    participant DM as DocManager
    participant PM as PlaybackManager
    participant MW as MainWindow

    S->>TM: Initialize()
    S->>SM: Initialize()
    S->>DM: Initialize(mainThread, scheduler)
    S->>PM: Init Audio (MiniAudio/NAudio)
    Note over S: Create MainWindow
    S->>MW: InitProject()
    S->>S: Close()
```
Sources: [OpenUtau/Views/SplashWindow.axaml.cs:34-60](), [OpenUtau/Views/SplashWindow.axaml.cs:62-78]()

---

# Page: Main Window & Tracks View

# Main Window & Tracks View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/PartCommands.cs](OpenUtau.Core/Commands/PartCommands.cs)
- [OpenUtau.Core/Ustx/UTrack.cs](OpenUtau.Core/Ustx/UTrack.cs)
- [OpenUtau.Core/Util/Preferences.cs](OpenUtau.Core/Util/Preferences.cs)
- [OpenUtau/Colors/CustomTheme.axaml](OpenUtau/Colors/CustomTheme.axaml)
- [OpenUtau/Controls/OtoPlot.cs](OpenUtau/Controls/OtoPlot.cs)
- [OpenUtau/Controls/PartControl.cs](OpenUtau/Controls/PartControl.cs)
- [OpenUtau/Controls/PartsCanvas.cs](OpenUtau/Controls/PartsCanvas.cs)
- [OpenUtau/Controls/TrackHeader.axaml](OpenUtau/Controls/TrackHeader.axaml)
- [OpenUtau/Controls/TrackHeader.axaml.cs](OpenUtau/Controls/TrackHeader.axaml.cs)
- [OpenUtau/Controls/TrackHeaderCanvas.cs](OpenUtau/Controls/TrackHeaderCanvas.cs)
- [OpenUtau/Controls/WaveformImage.cs](OpenUtau/Controls/WaveformImage.cs)
- [OpenUtau/Strings/Strings.axaml](OpenUtau/Strings/Strings.axaml)
- [OpenUtau/ViewConstants.cs](OpenUtau/ViewConstants.cs)
- [OpenUtau/ViewModels/MainWindowViewModel.cs](OpenUtau/ViewModels/MainWindowViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModel.cs](OpenUtau/ViewModels/NotesViewModel.cs)
- [OpenUtau/ViewModels/PianoRollViewModel.cs](OpenUtau/ViewModels/PianoRollViewModel.cs)
- [OpenUtau/ViewModels/TrackHeaderViewModel.cs](OpenUtau/ViewModels/TrackHeaderViewModel.cs)
- [OpenUtau/ViewModels/TracksViewModel.cs](OpenUtau/ViewModels/TracksViewModel.cs)
- [OpenUtau/Views/MainWindow.axaml](OpenUtau/Views/MainWindow.axaml)
- [OpenUtau/Views/MainWindow.axaml.cs](OpenUtau/Views/MainWindow.axaml.cs)
- [OpenUtau/Views/MixFxDialog.axaml.cs](OpenUtau/Views/MixFxDialog.axaml.cs)
- [OpenUtau/Views/PartEditStates.cs](OpenUtau/Views/PartEditStates.cs)

</details>



The **Main Window** is the primary interface for OpenUtau, serving as the host for the project lifecycle, track management, and part orchestration. It follows an MVVM pattern using Avalonia and ReactiveUI, where `MainWindow` manages the windowing logic and `MainWindowViewModel` orchestrates the project state and sub-views.

## MainWindow & Project Lifecycle

`MainWindow` [OpenUtau/Views/MainWindow.axaml.cs:31]() implements `ICmdSubscriber` to react to project changes. It handles high-level application events including menus, drag-and-drop for importing files, and keyboard shortcuts.

### Key Responsibilities
*   **Initialization**: Sets up `MainWindowViewModel` and triggers the initial project creation [OpenUtau/Views/MainWindow.axaml.cs:57-62]().
*   **Timers**: 
    *   `timer`: Updates the playback position every 15ms [OpenUtau/Views/MainWindow.axaml.cs:75-82]().
    *   `autosaveTimer`: Triggers `DocManager.Inst.AutoSave()` every 30 seconds [OpenUtau/Views/MainWindow.axaml.cs:84-89]().
*   **Drag & Drop**: Supports dropping `.ustx`, `.ust`, `.mid`, and audio files directly onto the window [OpenUtau/Views/MainWindow.axaml.cs:98]().
*   **Keyboard Shortcuts**: Manages global shortcuts (e.g., `Ctrl+N` for new project, `Space` for play/pause) via `OnKeyDown` [OpenUtau/Views/MainWindow.axaml:11]().

### MainWindow Data Flow
The following diagram illustrates how the `MainWindow` coordinates between user input and the underlying `DocManager`.

```mermaid
graph TD
    subgraph "UI Layer (MainWindow)"
        Menu["Menu (File/Edit/Tools)"]
        Canvas["PartsCanvas / TrackHeaderCanvas"]
        Shortcuts["Keyboard Shortcuts"]
    end

    subgraph "ViewModel Layer"
        MWVM["MainWindowViewModel"]
        TVM["TracksViewModel"]
    end

    subgraph "Core Layer"
        DM["DocManager (Singleton)"]
        PM["PlaybackManager"]
    end

    Menu -->|Command| MWVM
    Shortcuts -->|InputEvent| MWVM
    MWVM -->|ExecuteCmd| DM
    DM -->|Notify| MWVM
    DM -->|Notify| TVM
    PM -->|UpdatePlayPos| TVM
    TVM -->|Data Binding| Canvas
```
Sources: [OpenUtau/Views/MainWindow.axaml.cs:53-103](), [OpenUtau/ViewModels/MainWindowViewModel.cs:47-132](), [OpenUtau/ViewModels/TracksViewModel.cs:57-140]()

---

## Tracks View Architecture

The Tracks View is the central editing area where tracks and parts are displayed. It is managed by `TracksViewModel` and rendered using several specialized canvas controls.

### TracksViewModel
`TracksViewModel` [OpenUtau/ViewModels/TracksViewModel.cs:64]() manages the coordinate system for the tracks view:
*   **Tick-to-Pixel Conversion**: Uses `TickWidth` and `TrackHeight` to map project time (ticks) and track indices to screen coordinates [OpenUtau/ViewModels/TracksViewModel.cs:113-124]().
*   **Scrolling/Zooming**: Tracks `TickOffset` and `TrackOffset` for viewport management [OpenUtau/ViewModels/TracksViewModel.cs:72-73]().
*   **Selection**: Maintains `SelectedParts` and `SelectedTracks` lists [OpenUtau/ViewModels/TracksViewModel.cs:108-109]().

### Layout System (TrackHeaderCanvas)
The `TrackHeaderCanvas` [OpenUtau/Controls/TrackHeaderCanvas.cs]() is a specialized layout container that manages the vertical arrangement of `TrackHeader` controls. It ensures that headers stay synchronized with the vertical scroll position of the `PartsCanvas`.

### PartsCanvas & PartEditStates
The `PartsCanvas` [OpenUtau/Controls/PartsCanvas.cs]() handles the rendering and interaction of `UPart` objects (Voice and Wave parts). Interaction logic is delegated to `PartEditState` subclasses [OpenUtau/Views/PartEditStates.cs]():
*   `MovePartState`: Handles dragging parts across tracks or time.
*   `ResizePartState`: Handles trimming the start or end of a part.
*   `SelectionState`: Handles marquee selection of multiple parts.

Sources: [OpenUtau/ViewModels/TracksViewModel.cs:106-140](), [OpenUtau/Controls/TrackHeader.axaml.cs:70-87](), [OpenUtau/Views/PartEditStates.cs:1-20]()

---

## Track Header Controls

Each track in the project is represented by a `TrackHeader` [OpenUtau/Controls/TrackHeader.axaml](). This control provides per-track configuration and mixing capabilities.

### TrackHeaderViewModel
The `TrackHeaderViewModel` [OpenUtau/ViewModels/TrackHeaderViewModel.cs:22]() acts as the bridge between the `UTrack` data model and the UI.

| Control | Functionality | Implementation |
| :--- | :--- | :--- |
| **Singer Selector** | Changes the track's singer. | `SelectSingerCommand` [OpenUtau/ViewModels/TrackHeaderViewModel.cs:67]() |
| **Phonemizer Selector** | Selects the phonetic conversion engine. | `SelectPhonemizerCommand` [OpenUtau/ViewModels/TrackHeaderViewModel.cs:82]() |
| **Renderer Selector** | Selects the synthesis engine (Classic, Worldline, etc.). | `SelectRendererCommand` [OpenUtau/ViewModels/TrackHeaderViewModel.cs:104]() |
| **Faders** | Controls Volume and Pan. | `Volume` and `Pan` properties [OpenUtau/ViewModels/TrackHeaderViewModel.cs:126-135]() |
| **Mute/Solo** | Toggles track audio state. | `Mute` and `Solo` properties [OpenUtau/ViewModels/TrackHeaderViewModel.cs:137-143]() |

### UI Interaction Entities
The following diagram maps the UI controls to their corresponding classes and data models.

```mermaid
classDiagram
    class TrackHeader {
        +TrackHeaderViewModel ViewModel
        +Bind(UTrack track, TrackHeaderCanvas canvas)
        +HeaderPointerPressed()
    }
    class TrackHeaderViewModel {
        +UTrack track
        +USinger Singer
        +Phonemizer Phonemizer
        +IRenderer Renderer
        +double Volume
        +double Pan
    }
    class UTrack {
        +string TrackName
        +URenderSettings RendererSettings
        +bool Mute
        +bool Solo
    }
    class URenderSettings {
        +string renderer
        +string resampler
        +string wavtool
    }

    TrackHeader *-- TrackHeaderViewModel
    TrackHeaderViewModel *-- UTrack
    UTrack *-- URenderSettings
```
Sources: [OpenUtau/Controls/TrackHeader.axaml.cs:14-55](), [OpenUtau/ViewModels/TrackHeaderViewModel.cs:22-51](), [OpenUtau.Core/Ustx/UTrack.cs:70-103]()

---

## Technical Details

### ViewConstants
Global UI constants such as track heights and zoom limits are defined in `ViewConstants` [OpenUtau/ViewConstants.cs:10-13]():
*   `TrackHeightMax`: 147
*   `TrackHeightMin`: 42
*   `TrackHeightDefault`: 105

### Track Selection Logic
Selection in the tracks view supports standard modifiers:
*   **Single Click**: Selects a single track/part [OpenUtau/Controls/TrackHeader.axaml.cs:99]().
*   **Ctrl (Cmd on macOS) + Click**: Toggles selection [OpenUtau/Controls/TrackHeader.axaml.cs:97]().
*   **Shift + Click**: Selects a range of tracks [OpenUtau/Controls/TrackHeader.axaml.cs:95]().

### Context Menus
Parts and tracks have context-sensitive menus managed via `PartsContextMenuArgs` [OpenUtau/ViewModels/MainWindowViewModel.cs:17-29](). These allow operations like:
*   **Rename**: Renaming a part [OpenUtau/Views/MainWindow.axaml.cs:91]().
*   **Transcribe**: Running audio-to-MIDI on a Wave part [OpenUtau/Views/MainWindow.axaml.cs:94]().
*   **Merge/Split**: Manipulating part boundaries [OpenUtau/Views/MainWindow.axaml.cs:95-96]().

Sources: [OpenUtau/ViewConstants.cs:1-58](), [OpenUtau/Views/MainWindow.axaml.cs:91-96](), [OpenUtau/ViewModels/MainWindowViewModel.cs:17-29]()

---

# Page: Piano Roll Editor

# Piano Roll Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau.Core/Util/EditTool.cs](OpenUtau.Core/Util/EditTool.cs)
- [OpenUtau.Core/Util/WindowSize.cs](OpenUtau.Core/Util/WindowSize.cs)
- [OpenUtau/Controls/ExpSelector.axaml](OpenUtau/Controls/ExpSelector.axaml)
- [OpenUtau/Controls/LyricBox.axaml](OpenUtau/Controls/LyricBox.axaml)
- [OpenUtau/Controls/LyricBox.axaml.cs](OpenUtau/Controls/LyricBox.axaml.cs)
- [OpenUtau/Controls/NotePropertiesControl.axaml](OpenUtau/Controls/NotePropertiesControl.axaml)
- [OpenUtau/Controls/NotePropertiesControl.axaml.cs](OpenUtau/Controls/NotePropertiesControl.axaml.cs)
- [OpenUtau/Controls/NotePropertyExpression.axaml](OpenUtau/Controls/NotePropertyExpression.axaml)
- [OpenUtau/Controls/NotePropertyExpression.axaml.cs](OpenUtau/Controls/NotePropertyExpression.axaml.cs)
- [OpenUtau/Controls/NotesCanvas.cs](OpenUtau/Controls/NotesCanvas.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/Controls/PianoRoll.axaml](OpenUtau/Controls/PianoRoll.axaml)
- [OpenUtau/Controls/PianoRoll.axaml.cs](OpenUtau/Controls/PianoRoll.axaml.cs)
- [OpenUtau/Controls/SearchBar.axaml](OpenUtau/Controls/SearchBar.axaml)
- [OpenUtau/Controls/SearchBar.axaml.cs](OpenUtau/Controls/SearchBar.axaml.cs)
- [OpenUtau/Styles/PianoRollStyles.axaml](OpenUtau/Styles/PianoRollStyles.axaml)
- [OpenUtau/ViewModels/LyricBoxViewModel.cs](OpenUtau/ViewModels/LyricBoxViewModel.cs)
- [OpenUtau/ViewModels/NotePropertiesViewModel.cs](OpenUtau/ViewModels/NotePropertiesViewModel.cs)
- [OpenUtau/ViewModels/NoteSelectionViewModel.cs](OpenUtau/ViewModels/NoteSelectionViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/SearchNoteViewModel.cs](OpenUtau/ViewModels/SearchNoteViewModel.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)
- [OpenUtau/Views/PianoRollDetachedWindow.axaml](OpenUtau/Views/PianoRollDetachedWindow.axaml)
- [OpenUtau/Views/PianoRollDetachedWindow.axaml.cs](OpenUtau/Views/PianoRollDetachedWindow.axaml.cs)

</details>



The Piano Roll Editor is the primary interface for detailed editing of notes, phonemes, and expressions within a `UVoicePart`. It supports two operational modes: **Embedded** (docked at the bottom of the Main Window) and **Detached** (a separate window).

## Architecture Overview

The editor is built using the Avalonia MVVM pattern, centered around the `NotesViewModel` which manages the state of the editing surface, including viewport coordinates, selection, and tool configuration.

### System Components Association
The following diagram maps high-level UI concepts to their underlying implementation classes and data structures.

```mermaid
graph TD
    subgraph "UI Space"
        PRC["PianoRoll Control"]
        NB["Note Canvas"]
        PC["Phoneme Canvas"]
        EC["Expression Canvas"]
        LB["Lyric Box"]
        NPC["Note Properties"]
    end

    subgraph "Code Entity Space"
        PRC_C["PianoRoll.axaml.cs"]
        NVM["NotesViewModel.cs"]
        NHT["NotesViewModelHitTest.cs"]
        NES["NoteEditStates.cs"]
        N_C["NotesCanvas.cs"]
        P_C["PhonemeCanvas.cs"]
        E_C["ExpressionCanvas.cs"]
        LB_V["LyricBoxViewModel.cs"]
        NP_V["NotePropertiesViewModel.cs"]
    end

    PRC --> PRC_C
    PRC_C --> NVM
    NVM --> NHT
    PRC_C --> NES
    NB --> N_C
    PC --> P_C
    EC --> E_C
    LB --> LB_V
    NPC --> NP_V
```
Sources: [OpenUtau/Controls/PianoRoll.axaml.cs:32-35](), [OpenUtau/ViewModels/NotesViewModel.cs:37-121](), [OpenUtau/ViewModels/NotePropertiesViewModel.cs:17-87]()

## NotesViewModel

`NotesViewModel` serves as the "brain" of the Piano Roll. It handles coordinate transformations between screen pixels and musical units (Ticks/Tones).

| Property/Method | Role |
| --- | --- |
| `TickOffset` / `TrackOffset` | Horizontal and vertical scroll positions [OpenUtau/ViewModels/NotesViewModel.cs:46-47](). |
| `TickWidth` / `TrackHeight` | Zoom levels for time and pitch axes [OpenUtau/ViewModels/NotesViewModel.cs:41-44](). |
| `Selection` | An instance of `NoteSelectionViewModel` managing selected `UNote` objects [OpenUtau/ViewModels/NotesViewModel.cs:113](). |
| `PointToTick(Point)` | Converts a UI coordinate to a project tick [OpenUtau/ViewModels/NotesViewModel.cs:258-261](). |
| `PointToTone(Point)` | Converts a UI coordinate to a MIDI note number [OpenUtau/ViewModels/NotesViewModel.cs:268-271](). |
| `HitTest` | Logic for detecting clicks on notes, pitch points, and vibrato [OpenUtau/ViewModels/NotesViewModel.cs:115](). |

Sources: [OpenUtau/ViewModels/NotesViewModel.cs:37-115](), [OpenUtau/ViewModels/NotesViewModel.cs:258-271]()

## Interaction and Hit-Testing

The editor uses a specialized hit-test system to determine which element is under the cursor. This is critical for context-sensitive tools like the Pitch Tool or Vibrato handles.

### Hit-Test Data Flow
```mermaid
sequenceDiagram
    participant P as PointerEvent
    participant PR as PianoRoll.axaml.cs
    participant HT as NotesViewModelHitTest
    participant VM as NotesViewModel

    P->>PR: OnPointerPressed(point)
    PR->>HT: HitTestNote(point)
    HT-->>PR: NoteHitInfo
    alt Note Body Hit
        PR->>PR: Start NoteMoveEditState
    else Resize Area Hit
        PR->>PR: Start NoteResizeEditState
    else No Note Hit
        PR->>HT: HitTestPitchPoint(point)
        HT-->>PR: PitchPointHitInfo
    end
```
Sources: [OpenUtau/ViewModels/NotesViewModelHitTest.cs:12-58](), [OpenUtau/ViewModels/NotesViewModelHitTest.cs:65-91](), [OpenUtau/Controls/PianoRoll.axaml.cs:553-580]()

### NoteEditStates
Editing interactions are encapsulated in "State" classes to manage complex mouse gestures. The base class for these states is `NoteEditState` [OpenUtau/Views/NoteEditStates.cs:46-64]().

*   **KeyboardPlayState**: Handles playing tones when the keyboard area is clicked [OpenUtau/Views/NoteEditStates.cs:17-43]().
*   **NoteSelectionEditState**: Manages rectangular selection of notes [OpenUtau/Views/NoteEditStates.cs:93-140]().
*   **NoteMoveEditState**: Handles dragging notes horizontally (time) or vertically (pitch). It respects snapping and prevents notes from overlapping if configured [OpenUtau/Views/NoteEditStates.cs:143-250]().
*   **NoteResizeEditState**: Adjusts the duration of selected notes [OpenUtau/Views/NoteEditStates.cs:252-335]().
*   **NoteDrawEditState**: Used by the Pen tool to create new notes [OpenUtau/Views/NoteEditStates.cs:337-409]().
*   **NoteEraseEditState**: Deletes notes [OpenUtau/Views/NoteEditStates.cs:411-429]().
*   **PitchPtEditState**: Manipulates individual `PitchPoint` objects within a note's pitch curve [OpenUtau/Views/NoteEditStates.cs:557-690]().
*   **VibratoEditState**: Edits vibrato parameters [OpenUtau/Views/NoteEditStates.cs:692-800]().
*   **PhonemeEditState**: Adjusts phoneme preutterance and overlap [OpenUtau/Views/NoteEditStates.cs:802-900]().
*   **PhonemeAliasEditState**: Edits phoneme aliases [OpenUtau/Views/NoteEditStates.cs:902-920]().

Sources: [OpenUtau/Views/NoteEditStates.cs:17-920]()

## Specialized Canvases

The Piano Roll view is composed of multiple overlapping canvases, each responsible for rendering a specific aspect of the `UVoicePart`.

### NotesCanvas
This canvas is responsible for drawing the `UNote` objects, including their bodies, lyrics, and pitch curves. It also handles the visual representation of vibrato and note selection.
Sources: [OpenUtau/Controls/NotesCanvas.cs:1-100]()

### PhonemeCanvas
Renders phoneme boundaries, preutterance, and overlap markers. It allows users to manually adjust phoneme timing by dragging these markers, which updates the `UPhoneme` model.
Sources: [OpenUtau/Controls/PhonemeCanvas.cs:1-50]()

### ExpressionCanvas
Located at the bottom of the Piano Roll, it displays and edits continuous curves (e.g., PITD, DYN) or note-level expressions (e.g., VEL, CLR).
*   **Rendering**: It draws bars for discrete values or connected lines for `UExpressionType.Curve` [OpenUtau/Controls/ExpressionCanvas.cs:123-150]().
*   **Selection**: Integrates with `CurveSelectionEvent` to highlight edited regions [OpenUtau/Controls/ExpressionCanvas.cs:88-92]().

Sources: [OpenUtau/Controls/ExpressionCanvas.cs:16-150]()

## Note Properties Control

The `NotePropertiesControl` provides a sidebar (or pop-up) for precise numerical editing of selected notes. It binds to `NotePropertiesViewModel`.

*   **Batch Application**: Changes made here (Lyric, Tone, Tuning, Vibrato) are applied to all currently selected notes [OpenUtau/ViewModels/NotePropertiesViewModel.cs:18-37]().
*   **Undo Integration**: Every change starts an undo group via `DocManager.Inst.StartUndoGroup` to ensure bulk edits can be reverted in one step [OpenUtau/ViewModels/NotePropertiesViewModel.cs:100-105]().
*   **Presets**: Supports saving and loading presets for Portamento and Vibrato settings [OpenUtau/ViewModels/NotePropertiesViewModel.cs:89-125]().
*   **Phonemizer Override**: Allows overriding the track's phonemizer for selected notes [OpenUtau/ViewModels/NotePropertiesViewModel.cs:38-68]().

Sources: [OpenUtau/ViewModels/NotePropertiesViewModel.cs:17-125](), [OpenUtau/Controls/NotePropertiesControl.axaml:25-110]()

## Lyric Editing

Lyrics can be edited in three ways:
1.  **Direct Entry**: Double-clicking a note opens an inline `LyricBox` [OpenUtau/Controls/LyricBox.axaml.cs:1-30]().
2.  **Lyric Box (Bulk)**: The `LyricBox` control supports pasting multiple lyrics, which are then distributed across subsequent notes [OpenUtau/Controls/LyricBox.axaml:1-20]().
3.  **Note Properties**: Changing the Lyric field in the property panel [OpenUtau/Controls/NotePropertiesControl.axaml:27-30]().

Sources: [OpenUtau/Controls/LyricBox.axaml.cs:1-30](), [OpenUtau/ViewModels/LyricBoxViewModel.cs:1-40]()

---

# Page: Dialogs & Auxiliary Views

# Dialogs & Auxiliary Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ExeInstaller.cs](OpenUtau.Core/Classic/ExeInstaller.cs)
- [OpenUtau.Core/Classic/ToolsManager.cs](OpenUtau.Core/Classic/ToolsManager.cs)
- [OpenUtau.Core/PackageManager.cs](OpenUtau.Core/PackageManager.cs)
- [OpenUtau.Core/Util/PathManager.cs](OpenUtau.Core/Util/PathManager.cs)
- [OpenUtau.Core/Util/ProcessRunner.cs](OpenUtau.Core/Util/ProcessRunner.cs)
- [OpenUtau/App.axaml](OpenUtau/App.axaml)
- [OpenUtau/App.axaml.cs](OpenUtau/App.axaml.cs)
- [OpenUtau/Colors/CustomTheme.axaml.cs](OpenUtau/Colors/CustomTheme.axaml.cs)
- [OpenUtau/FilePicker.cs](OpenUtau/FilePicker.cs)
- [OpenUtau/ThemeLoader.cs](OpenUtau/ThemeLoader.cs)
- [OpenUtau/ViewModels/EditSubbanksViewModel.cs](OpenUtau/ViewModels/EditSubbanksViewModel.cs)
- [OpenUtau/ViewModels/ExeSetupViewModel.cs](OpenUtau/ViewModels/ExeSetupViewModel.cs)
- [OpenUtau/ViewModels/LyricsReplaceViewModel.cs](OpenUtau/ViewModels/LyricsReplaceViewModel.cs)
- [OpenUtau/ViewModels/LyricsViewModel.cs](OpenUtau/ViewModels/LyricsViewModel.cs)
- [OpenUtau/ViewModels/PreferencesViewModel.cs](OpenUtau/ViewModels/PreferencesViewModel.cs)
- [OpenUtau/ViewModels/SingersViewModel.cs](OpenUtau/ViewModels/SingersViewModel.cs)
- [OpenUtau/Views/DsScriptExportDialog.axaml](OpenUtau/Views/DsScriptExportDialog.axaml)
- [OpenUtau/Views/EditSubbanksDialog.axaml](OpenUtau/Views/EditSubbanksDialog.axaml)
- [OpenUtau/Views/EditSubbanksDialog.axaml.cs](OpenUtau/Views/EditSubbanksDialog.axaml.cs)
- [OpenUtau/Views/ExeSetupDialog.axaml](OpenUtau/Views/ExeSetupDialog.axaml)
- [OpenUtau/Views/ExeSetupDialog.axaml.cs](OpenUtau/Views/ExeSetupDialog.axaml.cs)
- [OpenUtau/Views/LyricsDialog.axaml](OpenUtau/Views/LyricsDialog.axaml)
- [OpenUtau/Views/LyricsDialog.axaml.cs](OpenUtau/Views/LyricsDialog.axaml.cs)
- [OpenUtau/Views/LyricsReplaceDialog.axaml](OpenUtau/Views/LyricsReplaceDialog.axaml)
- [OpenUtau/Views/LyricsReplaceDialog.axaml.cs](OpenUtau/Views/LyricsReplaceDialog.axaml.cs)
- [OpenUtau/Views/MessageBox.axaml](OpenUtau/Views/MessageBox.axaml)
- [OpenUtau/Views/MessageBox.axaml.cs](OpenUtau/Views/MessageBox.axaml.cs)
- [OpenUtau/Views/MixFxDialog.axaml](OpenUtau/Views/MixFxDialog.axaml)
- [OpenUtau/Views/NoteDefaultsDialog.axaml.cs](OpenUtau/Views/NoteDefaultsDialog.axaml.cs)
- [OpenUtau/Views/PhoneticAssistant.axaml](OpenUtau/Views/PhoneticAssistant.axaml)
- [OpenUtau/Views/PreferencesDialog.axaml](OpenUtau/Views/PreferencesDialog.axaml)
- [OpenUtau/Views/PreferencesDialog.axaml.cs](OpenUtau/Views/PreferencesDialog.axaml.cs)
- [OpenUtau/Views/SingersDialog.axaml](OpenUtau/Views/SingersDialog.axaml)
- [OpenUtau/Views/SingersDialog.axaml.cs](OpenUtau/Views/SingersDialog.axaml.cs)
- [OpenUtau/Views/SliderDialog.axaml](OpenUtau/Views/SliderDialog.axaml)
- [OpenUtau/Views/SplashWindow.axaml.cs](OpenUtau/Views/SplashWindow.axaml.cs)
- [OpenUtau/Views/TimeSignatureDialog.axaml](OpenUtau/Views/TimeSignatureDialog.axaml)
- [OpenUtau/Views/TrackColorDialog.axaml](OpenUtau/Views/TrackColorDialog.axaml)
- [OpenUtau/Views/TrackSettingsDialog.axaml](OpenUtau/Views/TrackSettingsDialog.axaml)
- [OpenUtau/Views/TypeInDialog.axaml](OpenUtau/Views/TypeInDialog.axaml)
- [OpenUtau/Views/TypeInDialog.axaml.cs](OpenUtau/Views/TypeInDialog.axaml.cs)
- [OpenUtau/Views/VoiceColorMappingDialog.axaml](OpenUtau/Views/VoiceColorMappingDialog.axaml)

</details>



This page documents the secondary windows and dialogs in OpenUtau. These components handle configuration, voicebank management, project metadata, and specialized editing tasks. Most dialogs follow the MVVM pattern using **Avalonia** and **ReactiveUI**, interacting with singletons like `DocManager`, `SingerManager`, and `Preferences`.

## Preferences & Application Configuration

The `PreferencesDialog` is the primary interface for application-wide settings. It categorizes settings into General, Playback, Paths, Editing, Rendering, Appearance, UTAU, DiffSinger, and Advanced sections [OpenUtau/Views/PreferencesDialog.axaml:54-62]().

### Data Flow and Persistence
Preferences are managed by the `Preferences` static class, which handles serialization to `prefs.json` [OpenUtau.Core/Util/Preferences.cs:13-28](). The `PreferencesViewModel` acts as a reactive wrapper, allowing the UI to bind directly to settings while triggering logic (like audio device testing) via commands [OpenUtau/ViewModels/PreferencesViewModel.cs:28-130]().

| Component | Responsibility |
| :--- | :--- |
| `Preferences` | JSON serialization/deserialization and default value management [OpenUtau.Core/Util/Preferences.cs:102-130](). |
| `PreferencesViewModel` | Reactive properties for UI binding and logic for populating hardware lists (Audio devices, GPU info) [OpenUtau/ViewModels/PreferencesViewModel.cs:49-93](). |
| `PathManager` | Provides system-specific paths for singers, cache, and logs [OpenUtau.Core/Util/PathManager.cs:15-88](). |

### System Configuration Bridge
The following diagram illustrates how the Preferences UI maps to the underlying system managers.

**Preferences System Mapping**
```mermaid
graph TD
    subgraph "UI Space (PreferencesDialog)"
        UI_LANG["Language Selector"]
        UI_AUDIO["Audio Device List"]
        UI_PATHS["Singer Paths"]
        UI_RENDER["Render Threads"]
    end

    subgraph "Code Entity Space"
        VM["PreferencesViewModel"]
        PREFS["Preferences.Default (SerializablePreferences)"]
        PM["PlaybackManager"]
        PATHM["PathManager"]
        DOCM["DocManager"]
    end

    UI_LANG --> VM
    UI_AUDIO --> VM
    UI_PATHS --> VM
    UI_RENDER --> VM

    VM --> PREFS
    VM -- "GetOutputDevices()" --> PM
    VM -- "SingersPath" --> PATHM
    VM -- "ExecuteCmd(LoadingNotification)" --> DOCM
```
Sources: `[OpenUtau/ViewModels/PreferencesViewModel.cs:131-155]()`, `[OpenUtau.Core/Util/Preferences.cs:142-176]()`, `[OpenUtau.Core/Util/PathManager.cs:64-88]()`.

---

## Singer Management

OpenUtau provides a robust suite for managing voicebanks, primarily through the `SingersDialog` and the `SingerSetupDialog`.

### SingersDialog
The `SingersDialog` allows users to view voicebank metadata, configure subbanks (prefixes/suffixes), and edit OTO settings for classic UTAU singers [OpenUtau/Views/SingersDialog.axaml:48-57]().

*   **Subbank Editing**: Users can configure tone ranges and voice colors for multi-bank singers [OpenUtau/Views/SingersDialog.axaml.cs:139-153](). The `EditSubbanksDialog` is used for this purpose [OpenUtau/Views/SingersDialog.axaml.cs:144]().
*   **OTO Editing**: For `ClassicSinger` types, the dialog provides a grid to edit parameters like Preutter, Overlap, and Offset [OpenUtau/Views/SingersDialog.axaml.cs:180-185](). Changes trigger `NotifyOtoChanged` in the `SingersViewModel` [OpenUtau/Views/SingersDialog.axaml.cs:183]().
*   **Commands**: Triggers actions like `OtoChangedNotification` via `DocManager` to refresh the rendering cache when OTOs are modified [OpenUtau/ViewModels/SingersViewModel.cs:97-98]().
*   **Image and Portrait Setting**: Users can set the singer's image and portrait, with the option to copy the image file into the voicebank's directory if it's external [OpenUtau/Views/SingersDialog.axaml.cs:71-75]().
*   **Website and Readme**: Provides direct links to the singer's website and readme file [OpenUtau/Views/SingersDialog.axaml.cs:53-56]().
*   **Publishing and Merging**: Offers options to publish the singer or merge voicebanks (for Classic singers) [OpenUtau/Views/SingersDialog.axaml.cs:110-118]().

### SingerSetupDialog & VoicebankInstaller
The `SingerSetupDialog` provides a wizard-style interface for installing voicebanks from archives (.zip, .rar, .7z).

1.  **Step 0 (Archive Analysis)**: Uses `ArchiveFactory` to list files and detect the internal encoding of the archive [OpenUtau/ViewModels/SingerSetupViewModel.cs:79-96]().
2.  **Step 1 (Text Preview)**: Previews `character.txt` or `oto.ini` using a selected text encoding to ensure lyrics and aliases are parsed correctly [OpenUtau/ViewModels/SingerSetupViewModel.cs:116-152]().
3.  **Installation**: The `VoicebankInstaller` extracts the files to the path specified in `PathManager.SingersInstallPath` [OpenUtau.Core/Classic/VoicebankInstaller.cs:31-80](). It also automatically generates a `character.yaml` if only a legacy `character.txt` exists [OpenUtau.Core/Classic/VoicebankInstaller.cs:58-66]().

**Voicebank Installation Pipeline**
```mermaid
sequenceDiagram
    participant UI as SingerSetupDialog
    participant VM as SingerSetupViewModel
    participant VI as VoicebankInstaller
    participant PM as PathManager

    UI->>VM: Select Archive (.zip)
    VM->>VM: RefreshArchiveItems() (ArchiveFactory.OpenArchive)
    VM->>UI: Show File List & Encoding Preview
    UI->>VM: Click Install
    VM->>PM: Get SingersInstallPath
    VM->>VI: Install(path, singerType)
    VI->>VI: AdjustBasePath()
    VI->>VI: WriteToFile() (SharpCompress)
    VI->>VI: Generate character.yaml
    VI-->>VM: Progress Callback
    VM-->>UI: Close Dialog
```
Sources: `[OpenUtau/ViewModels/SingerSetupViewModel.cs:154-164]()`, `[OpenUtau.Core/Classic/VoicebankInstaller.cs:31-80]()`, `[OpenUtau.Core/Util/PathManager.cs:73-76]()`.

---

## Specialized Editing Dialogs

### Lyrics & Phonetic Assistant
*   **LyricsDialog**: Facilitates bulk lyric entry and splitting. It uses the `SplitLyrics` utility to handle whitespace and punctuation [OpenUtau.Core/Util/SplitLyrics.cs](). The dialog displays current and total note counts and allows live preview and application to selected notes [OpenUtau/Views/LyricsDialog.axaml:18-64]().
*   **LyricsReplaceDialog**: Provides find-and-replace functionality specifically for note lyrics [OpenUtau/ViewModels/LyricsReplaceViewModel.cs]().

### Expressions & Note Defaults
*   **ExpressionsDialog**: Manages `UExpressionDescriptor` definitions (e.g., DYN, PITD, VEL). It allows users to define the min/max values and default behavior for continuous and discrete expressions [OpenUtau/Views/ExpressionsDialog.axaml]().
*   **NoteDefaultsDialog**: Configures the default settings applied to newly created notes, such as default length, velocity, and vibrato settings [OpenUtau/Views/NoteDefaultsDialog.axaml.cs]().

### Transcription
*   **TranscribeDialog**: Interfaces with audio analysis models (SOME, RMVPE, GAME) to convert audio files into MIDI notes. It uses `MidiExtractor` and `AudioSlicer` to process raw audio into `TranscribedNote` objects [OpenUtau/ViewModels/TranscribeViewModel.cs]().

### Track Settings
*   **TrackSettingsDialog**: Allows configuration of individual track properties, such as track name, singer, phonemizer, and renderer settings [OpenUtau/Views/TrackSettingsDialog.axaml]().

### Mix FX
*   **MixFxDialog**: Provides an interface for managing and configuring audio effects (Mix FX) applied to tracks [OpenUtau/Views/MixFxDialog.axaml]().

### DiffSinger Script Export
*   **DsScriptExportDialog**: Used for exporting DiffSinger scripts, likely for external processing or debugging [OpenUtau/Views/DsScriptExportDialog.axaml]().

### Time Signature
*   **TimeSignatureDialog**: Allows users to change the time signature of the project [OpenUtau/Views/TimeSignatureDialog.axaml]().

### Voice Color Mapping
*   **VoiceColorMappingDialog**: Provides an interface for mapping voice colors, likely for DiffSinger or other advanced voicebank types [OpenUtau/Views/VoiceColorMappingDialog.axaml]().

---

## Utility Dialogs

OpenUtau utilizes several lightweight dialogs for common interactions:

### MessageBox
A custom implementation for alerts and confirmations.
*   **Features**: Supports standard buttons (Yes/No/Cancel), link rendering in text, and an "OkCopy" mode that includes a stack trace for error reporting [OpenUtau/Views/MessageBox.axaml.cs:19-20, 121-132]().
*   **Error Handling**: `ShowError` handles `AggregateException` flattening and localized message translation via `MessageCustomizableException` [OpenUtau/Views/MessageBox.axaml.cs:32-90]().

### TypeInDialog & SliderDialog
*   **TypeInDialog**: A simple text input prompt, used for example when creating a new custom theme [OpenUtau/Views/TypeInDialog.axaml.cs:129-131]().
*   **SliderDialog**: A numeric input prompt using a slider, used for quick parameter adjustments [OpenUtau/Views/SliderDialog.axaml]().

### ExeSetupDialog
Handles the installation and path configuration for external classic UTAU tools like resamplers and wavtools. It works with `ExeInstaller` to verify and move executables to the internal `Resamplers` or `Wavtools` folders [OpenUtau/ViewModels/ExeSetupViewModel.cs]().

### PackageManagerDialog
This dialog is used for managing and installing packages, which can include singers, plugins, or themes. It interacts with the `PackageManager` to discover and install available packages.

### UpdaterDialog
This dialog handles application updates, checking for new versions and guiding the user through the update process.

Sources:
- `OpenUtau.Core/Util/Preferences.cs`
- `OpenUtau/ViewModels/PreferencesViewModel.cs`
- `OpenUtau/Views/SingersDialog.axaml.cs`
- `OpenUtau/ViewModels/SingersViewModel.cs`
- `OpenUtau/ViewModels/SingerSetupViewModel.cs`
- `OpenUtau.Core/Classic/VoicebankInstaller.cs`
- `OpenUtau.Core/Util/PathManager.cs`
- `OpenUtau/Views/MessageBox.axaml.cs`
- `OpenUtau/Views/LyricsDialog.axaml`
- `OpenUtau/Views/LyricsDialog.axaml.cs`
- `OpenUtau/Views/LyricsReplaceDialog.axaml`
- `OpenUtau/ViewModels/LyricsReplaceViewModel.cs`
- `OpenUtau/Views/ExpressionsDialog.axaml`
- `OpenUtau/Views/NoteDefaultsDialog.axaml.cs`
- `OpenUtau/ViewModels/TranscribeViewModel.cs`
- `OpenUtau/Views/TrackSettingsDialog.axaml`
- `OpenUtau/Views/MixFxDialog.axaml`
- `OpenUtau/Views/DsScriptExportDialog.axaml`
- `OpenUtau/Views/TimeSignatureDialog.axaml`
- `OpenUtau/Views/VoiceColorMappingDialog.axaml`
- `OpenUtau/Views/TypeInDialog.axaml.cs`
- `OpenUtau/Views/SliderDialog.axaml`
- `OpenUtau/ViewModels/ExeSetupViewModel.cs`

---

# Page: Theming & Localization

# Theming & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [Misc/sync_strings.py](Misc/sync_strings.py)
- [OpenUtau/Colors/Brushes.axaml](OpenUtau/Colors/Brushes.axaml)
- [OpenUtau/Colors/DarkTheme.axaml](OpenUtau/Colors/DarkTheme.axaml)
- [OpenUtau/Colors/LightTheme.axaml](OpenUtau/Colors/LightTheme.axaml)
- [OpenUtau/Strings/Strings.de-DE.axaml](OpenUtau/Strings/Strings.de-DE.axaml)
- [OpenUtau/Strings/Strings.es-ES.axaml](OpenUtau/Strings/Strings.es-ES.axaml)
- [OpenUtau/Strings/Strings.es-MX.axaml](OpenUtau/Strings/Strings.es-MX.axaml)
- [OpenUtau/Strings/Strings.fi-FI.axaml](OpenUtau/Strings/Strings.fi-FI.axaml)
- [OpenUtau/Strings/Strings.fr-FR.axaml](OpenUtau/Strings/Strings.fr-FR.axaml)
- [OpenUtau/Strings/Strings.id-ID.axaml](OpenUtau/Strings/Strings.id-ID.axaml)
- [OpenUtau/Strings/Strings.it-IT.axaml](OpenUtau/Strings/Strings.it-IT.axaml)
- [OpenUtau/Strings/Strings.ja-JP.axaml](OpenUtau/Strings/Strings.ja-JP.axaml)
- [OpenUtau/Strings/Strings.ko-KR.axaml](OpenUtau/Strings/Strings.ko-KR.axaml)
- [OpenUtau/Strings/Strings.nl-NL.axaml](OpenUtau/Strings/Strings.nl-NL.axaml)
- [OpenUtau/Strings/Strings.pl-PL.axaml](OpenUtau/Strings/Strings.pl-PL.axaml)
- [OpenUtau/Strings/Strings.pt-BR.axaml](OpenUtau/Strings/Strings.pt-BR.axaml)
- [OpenUtau/Strings/Strings.ru-RU.axaml](OpenUtau/Strings/Strings.ru-RU.axaml)
- [OpenUtau/Strings/Strings.th-TH.axaml](OpenUtau/Strings/Strings.th-TH.axaml)
- [OpenUtau/Strings/Strings.vi-VN.axaml](OpenUtau/Strings/Strings.vi-VN.axaml)
- [OpenUtau/Strings/Strings.zh-CN.axaml](OpenUtau/Strings/Strings.zh-CN.axaml)
- [OpenUtau/Strings/Strings.zh-TW.axaml](OpenUtau/Strings/Strings.zh-TW.axaml)
- [OpenUtau/Strings/unhandled_strings.json](OpenUtau/Strings/unhandled_strings.json)
- [OpenUtau/ThemeManager.cs](OpenUtau/ThemeManager.cs)
- [crowdin.yml](crowdin.yml)

</details>



OpenUtau utilizes the Avalonia `ResourceDictionary` system for both its localization and its theme engine. The system is designed to allow dynamic switching of languages and visual styles at runtime by manipulating the application's merged dictionaries.

## Localization System

Localization in OpenUtau is managed through XAML-based `ResourceDictionary` files located in the `OpenUtau/Strings/` directory. The primary source of truth is `Strings.axaml`, which contains the default English strings [OpenUtau/Strings/Strings.ja-JP.axaml:1-5]().

### Data Structure and Language Files
Each supported language has its own `.axaml` file (e.g., `Strings.ja-JP.axaml`, `Strings.zh-CN.axaml`). These files define `system:String` resources mapped to specific keys used throughout the UI [OpenUtau/Strings/Strings.ja-JP.axaml:7-27]().

| File | Purpose |
| :--- | :--- |
| `Strings.axaml` | Master file (English). Contains all keys used in the app. |
| `Strings.[culture].axaml` | Translated strings for a specific locale. |
| `unhandled_strings.json` | Internal tracking for strings not yet integrated into the system. |

### Crowdin Integration
OpenUtau uses Crowdin for community-driven translations. A GitHub Action [`.github/workflows/crowdin.yml:1-5`] () automates the synchronization process:
1. **Source Upload**: New strings from `Strings.axaml` are uploaded to Crowdin [`.github/workflows/crowdin.yml:35-35`]().
2. **Translation Download**: Translated files are pulled from Crowdin into the `crowdin-translated` branch [`.github/workflows/crowdin.yml:37-38`]().
3. **Synchronization**: The `sync_strings.py` script is executed to merge and format the downloaded translations [`.github/workflows/crowdin.yml:61-61`]().

### String Synchronization Tooling
The `Misc/sync_strings.py` script ensures that all language files remain structurally identical to the master `Strings.axaml`. It performs the following tasks:
*   Identifies missing keys in translation files.
*   Removes obsolete keys that no longer exist in the master file.
*   Maintains the XML comments and order to match the source.

**Sources:** [OpenUtau/Strings/Strings.ja-JP.axaml:1-5](), [OpenUtau/Strings/Strings.ja-JP.axaml:7-27](), [`.github/workflows/crowdin.yml:1-5`](), [`.github/workflows/crowdin.yml:35-35`](), [`.github/workflows/crowdin.yml:37-38`](), [`.github/workflows/crowdin.yml:61-61`](), [Misc/sync_strings.py]().

---

## Theming System

OpenUtau implements a custom YAML-based and XAML-based theme system managed by the `ThemeManager` class [OpenUtau/ThemeManager.cs]().

### Theme Architecture
The visual appearance is defined by a hierarchy of resource dictionaries:
1.  **Brushes.axaml**: Defines the abstract brush keys used by controls [OpenUtau/Colors/Brushes.axaml]().
2.  **LightTheme.axaml / DarkTheme.axaml**: Concrete color definitions for the built-in themes [OpenUtau/Colors/LightTheme.axaml](), [OpenUtau/Colors/DarkTheme.axaml]().
3.  **Custom Themes**: Users can provide YAML files to override specific colors.

### ThemeManager
The `ThemeManager` class is responsible for loading and applying themes at runtime. It monitors the configuration and swaps out the `ResourceDictionary` entries in the application's `Resources`.

### Natural Language to Code Entity Mapping: Theming

The following diagram illustrates how visual concepts in the "Natural Language Space" (like "Background Color") map to specific "Code Entities" in the system.

Title: Theming Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Dark Mode' User Preference"]
        B["'Piano Roll Background'"]
        C["'Accent Color'"]
    end

    subgraph "Code Entity Space"
        D["ThemeManager.cs"]
        E["DarkTheme.axaml"]
        F["Brushes.axaml"]
        G["Styles.axaml"]
        H["CustomTheme (YAML)"]
    end

    A --> D
    D -- "Swaps Resources" --> E
    E -- "Provides Hex Values" --> F
    F -- "StaticResource Mapping" --> G
    H -- "Overrides" --> D
    B -- "Key: 'SystemControlPageBackgroundAltHighBrush'" --> F
    C -- "Key: 'AccentColor'" --> F
```

**Sources:** [OpenUtau/ThemeManager.cs](), [OpenUtau/Colors/Brushes.axaml](), [OpenUtau/Colors/DarkTheme.axaml](), [OpenUtau/Colors/LightTheme.axaml]().

---

## UI Integration

Localization and themes are consumed in Avalonia XAML files using the `DynamicResource` or `StaticResource` extensions.

### Consuming Strings
Strings are accessed via the keys defined in the `Strings.axaml` files.
*   **XAML**: `{DynamicResource context.note.copy}` [OpenUtau/Strings/Strings.ja-JP.axaml:8-8]().
*   **Code-behind**: Accessing the `Application.Current.Resources` dictionary using the string key.

### Consuming Brushes
Control styles in `Styles.axaml` and `PianoRollStyles.axaml` reference brush keys defined in `Brushes.axaml`. This allows the UI to update instantly when `ThemeManager` replaces the underlying color definitions.

### Localization Workflow

Title: Localization Update Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["New Feature Description"]
        L2["Japanese Translation"]
    end

    subgraph "Code Entity Space"
        C1["Strings.axaml"]
        C2["Crowdin API"]
        C3["sync_strings.py"]
        C4["Strings.ja-JP.axaml"]
        C5["App.axaml (Resource Loading)"]
    end

    L1 --> C1
    C1 -- "GitHub Action" --> C2
    C2 -- "Human Translators" --> L2
    L2 --> C2
    C2 -- "Download" --> C3
    C3 -- "Normalize" --> C4
    C4 --> C5
```

**Sources:** [OpenUtau/Strings/Strings.ja-JP.axaml:8-8](), [Misc/sync_strings.py]().

---

## Key Files Summary

| Path | Description |
| :--- | :--- |
| `OpenUtau/Strings/Strings.axaml` | Base localization dictionary (English). |
| `OpenUtau/ThemeManager.cs` | Logic for switching themes and managing user colors. |
| `OpenUtau/Colors/Brushes.axaml` | Mapping of functional keys to specific colors. |
| `Misc/sync_strings.py` | Python utility to maintain parity across translation files. |
| `.github/workflows/crowdin.yml` | CI/CD pipeline for translation synchronization. |

**Sources:** [OpenUtau/Strings/Strings.ja-JP.axaml:1-5](), [OpenUtau/ThemeManager.cs](), [OpenUtau/Colors/Brushes.axaml](), [Misc/sync_strings.py](), [`.github/workflows/crowdin.yml:1-5`]().

---

# Page: Voicebank System

# Voicebank System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicSinger.cs](OpenUtau.Core/Classic/ClassicSinger.cs)
- [OpenUtau.Core/Classic/Frq.cs](OpenUtau.Core/Classic/Frq.cs)
- [OpenUtau.Core/Classic/VoiceBank.cs](OpenUtau.Core/Classic/VoiceBank.cs)
- [OpenUtau.Core/Classic/VoicebankConfig.cs](OpenUtau.Core/Classic/VoicebankConfig.cs)
- [OpenUtau.Core/Classic/VoicebankErrorChecker.cs](OpenUtau.Core/Classic/VoicebankErrorChecker.cs)
- [OpenUtau.Core/Classic/VoicebankFiles.cs](OpenUtau.Core/Classic/VoicebankFiles.cs)
- [OpenUtau.Core/Classic/VoicebankLoader.cs](OpenUtau.Core/Classic/VoicebankLoader.cs)
- [OpenUtau.Core/SingerManager.cs](OpenUtau.Core/SingerManager.cs)
- [OpenUtau.Core/Ustx/USinger.cs](OpenUtau.Core/Ustx/USinger.cs)
- [OpenUtau.Core/Vogen/VogenSinger.cs](OpenUtau.Core/Vogen/VogenSinger.cs)
- [OpenUtau.Test/Classic/VoicebankConfigTest.cs](OpenUtau.Test/Classic/VoicebankConfigTest.cs)

</details>



The Voicebank System is responsible for the discovery, loading, and management of singers across various formats. It abstracts different engine requirements (Classic UTAU, DiffSinger, Enunu, etc.) into a unified `USinger` interface used by the rest of the application.

## System Overview

The system is centered around the `SingerManager`, which acts as a singleton registry for all available singers. Voicebanks are discovered via filesystem crawlers and instantiated into concrete implementations of the `USinger` base class.

### Code Entity Relationship

The following diagram illustrates how the high-level voicebank concepts map to specific classes and data structures within the codebase.

```mermaid
graph TD
    subgraph "Singer Discovery & Management"
        A["SingerManager"] -- "manages" --> B["USinger"]
        A -- "uses" --> C["ClassicSingerLoader"]
        A -- "uses" --> D["VogenSingerLoader"]
    end

    subgraph "Concrete Implementations"
        B <|-- E["ClassicSinger"]
        B <|-- F["DiffSingerSinger"]
        B <|-- G["EnunuSinger"]
        B <|-- H["VogenSinger"]
    end

    subgraph "Data Storage"
        E -- "wraps" --> I["Voicebank"]
        I -- "contains" --> J["OtoSet"]
        J -- "contains" --> K["Oto"]
    end

    subgraph "Runtime Metadata"
        E -- "contains" --> L["UOto"]
        L -- "links to" --> M["USubbank"]
    end
```
**Sources:** [OpenUtau.Core/SingerManager.cs:15-17](), [OpenUtau.Core/Ustx/USinger.cs:196-196](), [OpenUtau.Core/Classic/ClassicSinger.cs:13-35](), [OpenUtau.Core/Classic/VoiceBank.cs:6-26]().

## Singer Discovery

Singers are discovered during application startup or via a manual refresh triggered in the UI. The `SingerManager` orchestrates this process by querying various loaders.

| Component | Responsibility | Key Method |
| :--- | :--- | :--- |
| `SingerManager` | Central registry and lifecycle management. | `SearchAllSingers()` [OpenUtau.Core/SingerManager.cs:28-43]() |
| `ClassicSingerLoader` | Scans directories for `character.txt` or `character.yaml`. | `FindAllSingers()` |
| `VoicebankLoader` | Deep or shallow directory enumeration for Classic banks. | `SearchAll()` [OpenUtau.Core/Classic/VoicebankLoader.cs:45-71]() |

### Discovery Logic
Discovery behavior depends on the `LoadDeepFolderSinger` preference. If enabled, the system performs a recursive search for `character.txt` files; otherwise, it only checks the immediate subdirectories of the defined singer paths [OpenUtau.Core/Classic/VoicebankLoader.cs:51-57]().

**Sources:** [OpenUtau.Core/SingerManager.cs:28-43](), [OpenUtau.Core/Classic/VoicebankLoader.cs:45-71]().

## Voicebank Loading and Validation

Once a voicebank is identified, its metadata is parsed to determine its `USingerType` and configuration.

### Type Detection
OpenUtau uses a priority-based detection system to identify the engine type:
1. **Explicit Type**: Defined in `character.yaml` via the `singer_type` field [OpenUtau.Core/Classic/VoicebankLoader.cs:92-94]().
2. **File Presence**: Detection based on specific config files:
    - `dsconfig.yaml` -> `DiffSinger` [OpenUtau.Core/Classic/VoicebankLoader.cs:101-102]()
    - `enuconfig.yaml` -> `Enunu` [OpenUtau.Core/Classic/VoicebankLoader.cs:99-100]()
3. **Fallback**: Defaults to `Classic` UTAU [OpenUtau.Core/Classic/VoicebankLoader.cs:104-105]().

### Error Checking
The `VoicebankErrorChecker` validates the integrity of the voicebank, ensuring that:
- Required files (e.g., `character.txt`) exist [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:35-40]().
- Audio files are valid 16-bit, 44.1kHz mono WAVs [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:120-137]().
- `oto.ini` parameters (Offset, Preutter, etc.) do not exceed the actual duration of the audio files [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:153-175]().

**Sources:** [OpenUtau.Core/Classic/VoicebankLoader.cs:79-117](), [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:17-102]().

## Runtime Management

At runtime, the system manages memory and file access to ensure performance.

### Memory Management
The `SingerManager` tracks which singers are currently assigned to tracks in the active `UProject`. It provides a `ReleaseSingersNotInUse` method to free memory (e.g., unloading large ONNX models or OTO maps) for singers no longer in use [OpenUtau.Core/SingerManager.cs:109-127]().

### File Tracking and Caching
For Classic UTAU singers, the system utilizes several utility classes:
- **`OtoWatcher`**: Monitors the filesystem for changes to `oto.ini` and triggers reloads [OpenUtau.Core/Classic/ClassicSinger.cs:44-72]().
- **`VoicebankFiles`**: Manages temporary copies of source WAVs in the cache directory to prevent file locking issues during rendering [OpenUtau.Core/Classic/VoicebankFiles.cs:15-33]().
- **`OtoFrq`**: Handles the loading and interpolation of frequency files (`.frq`, `.mrq`) required for pitch-accurate rendering [OpenUtau.Core/Classic/Frq.cs:11-39]().

**Sources:** [OpenUtau.Core/SingerManager.cs:109-127](), [OpenUtau.Core/Classic/ClassicSinger.cs:61-76](), [OpenUtau.Core/Classic/VoicebankFiles.cs:15-33](), [OpenUtau.Core/Classic/Frq.cs:17-39]().

## Child Pages

For detailed technical specifications of the subsystems mentioned above, refer to the following pages:

*   **[Classic UTAU Voicebanks](#4.1)**: Deep dive into the `VoicebankLoader`, OTO parsing logic, encoding detection, and frequency file management.
*   **[Singer Manager & Package System](#4.2)**: Details on the `PackageManager`, voicebank installation from archives, and the UI workflows for managing singer search paths.

---

# Page: Classic UTAU Voicebanks

# Classic UTAU Voicebanks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicSinger.cs](OpenUtau.Core/Classic/ClassicSinger.cs)
- [OpenUtau.Core/Classic/Frq.cs](OpenUtau.Core/Classic/Frq.cs)
- [OpenUtau.Core/Classic/VoiceBank.cs](OpenUtau.Core/Classic/VoiceBank.cs)
- [OpenUtau.Core/Classic/VoicebankConfig.cs](OpenUtau.Core/Classic/VoicebankConfig.cs)
- [OpenUtau.Core/Classic/VoicebankErrorChecker.cs](OpenUtau.Core/Classic/VoicebankErrorChecker.cs)
- [OpenUtau.Core/Classic/VoicebankFiles.cs](OpenUtau.Core/Classic/VoicebankFiles.cs)
- [OpenUtau.Core/Classic/VoicebankLoader.cs](OpenUtau.Core/Classic/VoicebankLoader.cs)
- [OpenUtau.Core/Classic/VoicebankPublisher.cs](OpenUtau.Core/Classic/VoicebankPublisher.cs)
- [OpenUtau.Core/Ustx/USinger.cs](OpenUtau.Core/Ustx/USinger.cs)
- [OpenUtau.Core/Vogen/VogenSinger.cs](OpenUtau.Core/Vogen/VogenSinger.cs)
- [OpenUtau.Test/Classic/VoicebankConfigTest.cs](OpenUtau.Test/Classic/VoicebankConfigTest.cs)
- [OpenUtau/ViewModels/SingerPublishViewModel.cs](OpenUtau/ViewModels/SingerPublishViewModel.cs)
- [OpenUtau/Views/SingerPublishDialog.axaml.cs](OpenUtau/Views/SingerPublishDialog.axaml.cs)

</details>





Classic UTAU voicebanks are the foundational singer format in OpenUtau, following the legacy UTAU standard while extending it with modern configuration options. This page details the discovery, parsing, and management of these voicebanks through the `OpenUtau.Classic` subsystem.

## System Architecture

The classic voicebank system bridges raw filesystem data (WAV files, `.ini` configurations) into the OpenUtau `USinger` model used by the rendering pipeline.

### Entity Relationship Diagram
This diagram maps the relationship between physical files and the code entities that represent them.

```mermaid
graph TD
    subgraph "Filesystem (Physical Space)"
        CharTxt["character.txt"]
        CharYaml["character.yaml"]
        OtoIni["oto.ini"]
        WavFiles["*.wav"]
        FrqFiles["*.frq / *.mrq"]
    end

    subgraph "OpenUtau.Core.Classic (Code Entity Space)"
        VLoader["VoicebankLoader"]
        VBank["Voicebank (Data Class)"]
        CSinger["ClassicSinger : USinger"]
        VConfig["VoicebankConfig"]
        OtoSet["OtoSet"]
        Oto["Oto"]
        OtoWatcher["OtoWatcher"]
        OtoFrq["OtoFrq"]
        IFrqFiles["IFrqFiles"]
        Frq["Frq"]
        Mrq["Mrq"]
    end

    VLoader -- "Parses" --> CharTxt
    VLoader -- "Loads" --> CharYaml
    VLoader -- "Populates" --> VBank
    VConfig -- "Deserializes" --> CharYaml
    VBank -- "Contains" --> OtoSet
    OtoSet -- "Parses" --> OtoIni
    Oto -- "References" --> WavFiles
    CSinger -- "Wraps" --> VBank
    CSinger -- "Monitors" --> OtoWatcher
    CSinger -- "Uses" --> OtoFrq
    OtoFrq -- "Loads" --> IFrqFiles
    IFrqFiles <|-- Frq
    IFrqFiles <|-- Mrq
    OtoFrq -- "Reads" --> FrqFiles
```
**Sources:** `OpenUtau.Core/Classic/VoicebankLoader.cs:29-35`(), `OpenUtau.Core/Classic/Voicebank.cs:6-27`(), `OpenUtau.Core/Classic/ClassicSinger.cs:13-43`(), `OpenUtau.Core/Classic/Frq.cs:11-16`(), `OpenUtau.Core/Classic/Frq.cs:101-110`(), `OpenUtau.Core/Classic/Frq.cs:125-133`()

---

## Voicebank Loading Pipeline

Loading a classic singer involves several stages of discovery and parsing, handled primarily by the `VoicebankLoader`.

### 1. Discovery and Encoding Detection
The `VoicebankLoader` searches for `character.txt` files either in top-level directories or deep folders based on user preferences `[OpenUtau.Core/Classic/VoicebankLoader.cs:45-71]()`.

*   **Encoding:** By default, it uses `shift_jis`. However, if a `character.yaml` exists, it reads the `TextFileEncoding` property to determine the correct encoding for `character.txt` and `oto.ini` `[OpenUtau.Core/Classic/VoicebankLoader.cs:107-113]()`.
*   **Singer Type:** It detects if the bank is `Classic`, `Enunu`, or `DiffSinger` by checking for specific config files like `enuconfig.yaml` or `dsconfig.yaml` `[OpenUtau.Core/Classic/VoicebankLoader.cs:92-106]()`.

### 2. Parsing character.txt
The `ParseCharacterTxt` function reads key-value pairs (using `=`, `:`, or `：` as delimiters) to populate metadata such as `name`, `author`, `image`, and `web` `[OpenUtau.Core/Classic/VoicebankLoader.cs:119-161]()`.

### 3. Oto Parsing (oto.ini)
`LoadOtoSets` recursively scans the voicebank directory for `oto.ini` files. Each line in an `oto.ini` is parsed into an `Oto` object containing the following parameters:
*   **Wav:** The source audio file.
*   **Alias:** The lookup key for the phonemizer.
*   **Offset:** Silence at the start (ms).
*   **Consonant:** Fixed (unstretched) part (ms).
*   **Cutoff:** End blank or fixed length if negative (ms).
*   **Preutterance:** Timing adjustment for consonant start (ms).
*   **Overlap:** Crossfade length (ms).

**Sources:** `OpenUtau.Core/Classic/VoicebankLoader.cs:182-210`(), `OpenUtau.Core/Classic/Voicebank.cs:66-95`()

---

## ClassicSinger and Runtime Management

`ClassicSinger` is the implementation of `USinger` for UTAU banks. It manages the runtime state, including subbanks and OTO mapping.

### Subbanks and Voice Colors
OpenUtau extends UTAU by allowing multiple "Subbanks" within a single singer. These are defined in `character.yaml` via `VoicebankConfig` `[OpenUtau.Core/Classic/VoicebankConfig.cs:10-25]()`.
*   **Prefix/Suffix:** Used to select different recordings (e.g., "A3", "Soft").
*   **Tone Ranges:** Defines which MIDI pitch ranges a subbank applies to `[OpenUtau.Core/Ustx/USinger.cs:163-189]()`.
*   **Color:** Maps to the `CLR` expression in the piano roll.

### Frequency (FRQ) and MRQ Files
To support pitch-shifting, OpenUtau reads frequency files.
*   **OtoFrq:** A class that calculates the average pitch and tone differences for an OTO entry `[OpenUtau.Core/Classic/Frq.cs:11-39]()`.
*   **IFrqFiles:** Interface for reading various formats. `Frq` (standard UTAU) and `Mrq` (Moresampler) are supported `[OpenUtau.Core/Classic/Frq.cs:101-110]()`.
*   **Completion:** If the pitch detection has gaps, `OtoFrq.Completion` performs linear interpolation to fill missing values `[OpenUtau.Core/Classic/Frq.cs:64-98]()`.

### OtoWatcher
The `OtoWatcher` monitors the filesystem for changes to `oto.ini` files. When a change is detected, it triggers a reload of the singer to ensure the UI and renderer are synchronized with external editors like `setParam` `[OpenUtau.Core/Classic/ClassicSinger.cs:69-72]()`.

**Sources:** `OpenUtau.Core/Classic/ClassicSinger.cs:13-43`(), `OpenUtau.Core/Ustx/USinger.cs:134-194`(), `OpenUtau.Core/Classic/Frq.cs:11-98`()

---

## Data Flow: From File to Renderer

This diagram illustrates how data flows from the `VoicebankLoader` through the `ClassicSinger` and finally into the `RenderPhone` used by resamplers.

```mermaid
sequenceDiagram
    participant FS as "Filesystem"
    participant VL as "VoicebankLoader"
    participant VB as "Voicebank"
    participant CS as "ClassicSinger"
    participant UO as "UOto"
    participant OF as "OtoFrq"
    participant RP as "RenderPhone"

    VL->>FS: Search for character.txt/yaml
    FS-->>VL: character.txt / character.yaml
    VL->>VB: LoadInfo(voicebank, filePath, basePath)
    VL->>VB: ParseCharacterTxt(voicebank, stream, filePath, basePath, encoding)
    VL->>VB: LoadSubbanks(voicebank)
    VL->>VB: LoadOtoSets(voicebank, Path.GetDirectoryName(voicebank.File))
    VB->>CS: new ClassicSinger(voicebank)
    CS->>CS: Reload()
    CS->>CS: Load()
    CS->>UO: new UOto(oto, uSet, subbanks)
    CS->>OF: new OtoFrq(uOto, Frqs)
    OF->>FS: Load FRQ/MRQ files
    FS-->>OF: FRQ/MRQ data
    OF-->>UO: Attach Frq data
    Note over CS: OtoWatcher monitors oto.ini changes

    rect rgb(240, 240, 240)
    Note right of RP: Rendering Phase
    RP->>CS: TryGetOto(phoneme)
    CS-->>RP: UOto object (with Frq data)
    RP->>RP: Calculate adjustedTempo & Hash
    end
```
**Sources:** `OpenUtau.Core/Classic/VoicebankLoader.cs:73-77`(), `OpenUtau.Core/Classic/ClassicSinger.cs:78-150`(), `OpenUtau.Core/Render/RenderPhrase.cs:81-133`(), `OpenUtau.Core/Classic/Frq.cs:17-23`()

---

## Validation and Error Handling

### VoicebankErrorChecker
The `VoicebankErrorChecker` performs deep validation of a voicebank before use:
*   **File Existence:** Checks if WAV files referenced in `oto.ini` actually exist `[OpenUtau.Core/Classic/VoicebankErrorChecker.cs:108-114]()`.
*   **WAV Format:** Validates that files are 44100Hz, 16-bit, and Mono `[OpenUtau.Core/Classic/VoicebankErrorChecker.cs:119-138]()`.
*   **OTO Logic:** Checks for logical errors like `Offset > FileDuration` or `Preutter + Offset > FileDuration` `[OpenUtau.Core/Classic/VoicebankErrorChecker.cs:151-175]()`.
*   **Duplicate Aliases:** Identifies if multiple OTO entries share the same alias `[OpenUtau.Core/Classic/VoicebankErrorChecker.cs:85-92]()`.

**Sources:** `OpenUtau.Core/Classic/VoicebankErrorChecker.cs:17-102`()

### VoicebankFiles (Cache Management)
Since external resamplers often require standard WAV files, `VoicebankFiles` manages temporary files in the `Cache` directory.
*   **Decoding:** If a source is not a WAV (e.g., flac/mp3), it decodes it to a temp WAV `[OpenUtau.Core/Classic/VoicebankFiles.cs:79-98]()`.
*   **Meta Files:** It ensures `.frq`, `.llsm`, and other analysis files are copied alongside the temp WAV so resamplers can find them `[OpenUtau.Core/Classic/VoicebankFiles.cs:42-65]()`.
*   **Cleanup:** `ReleaseSourceTemp` deletes cache files older than 7 days `[OpenUtau.Core/Classic/VoicebankFiles.cs:100-110]()`.

**Sources:** `OpenUtau.Core/Classic/VoicebankFiles.cs:14-121`()

---

## Installation and Publishing

### VoicebankInstaller
Handles extraction of `.zip`, `.rar`, or `.uar` archives. It includes "ZipSlip" protection by checking for `..` in entry keys `[OpenUtau.Core/Classic/VoicebankInstaller.cs:50-53]()`. If a `character.yaml` is missing during installation, it generates one based on the user's selected encoding and singer type `[OpenUtau.Core/Classic/VoicebankInstaller.cs:58-66]()`.

### VoicebankPublisher
The `VoicebankPublisher` class facilitates the creation of voicebank packages for distribution `[OpenUtau.Core/Classic/VoicebankPublisher.cs:11-19]()`.
*   **Configuration Modification:** It can modify the `character.yaml` to set the `SingerType` before publishing `[OpenUtau.Core/Classic/VoicebankPublisher.cs:23-37]()`.
*   **File Filtering:** It supports `.gitignore`-like filtering to exclude unnecessary files from the package `[OpenUtau.Core/Classic/VoicebankPublisher.cs:18-20]()`, `[OpenUtau.Core/Classic/VoicebankPublisher.cs:40-42]()`.
*   **Compression:** It compresses the voicebank into an optimized zip archive `[OpenUtau.Core/Classic/VoicebankPublisher.cs:57-79]()`.

**Sources:** `OpenUtau.Core/Classic/VoicebankInstaller.cs:13-31`(), `OpenUtau/ViewModels/SingerSetupViewModel.cs:154-164`(), `OpenUtau.Core/Classic/VoicebankPublisher.cs:11-80`(), `OpenUtau/ViewModels/SingerPublishViewModel.cs:29-43`()

---

# Page: Singer Manager & Package System

# Singer Manager & Package System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/VoicebankInstaller.cs](OpenUtau.Core/Classic/VoicebankInstaller.cs)
- [OpenUtau.Core/SingerManager.cs](OpenUtau.Core/SingerManager.cs)
- [OpenUtau.Core/Ustx/UCurve.cs](OpenUtau.Core/Ustx/UCurve.cs)
- [OpenUtau/Controls/ExpressionCanvas.cs](OpenUtau/Controls/ExpressionCanvas.cs)
- [OpenUtau/ViewModels/MergeVoicebankViewModel.cs](OpenUtau/ViewModels/MergeVoicebankViewModel.cs)
- [OpenUtau/ViewModels/SingerSetupViewModel.cs](OpenUtau/ViewModels/SingerSetupViewModel.cs)
- [OpenUtau/ViewModels/SingersViewModel.cs](OpenUtau/ViewModels/SingersViewModel.cs)
- [OpenUtau/Views/MessageBox.axaml](OpenUtau/Views/MessageBox.axaml)
- [OpenUtau/Views/MessageBox.axaml.cs](OpenUtau/Views/MessageBox.axaml.cs)
- [OpenUtau/Views/SingerSetupDialog.axaml](OpenUtau/Views/SingerSetupDialog.axaml)
- [OpenUtau/Views/SingerSetupDialog.axaml.cs](OpenUtau/Views/SingerSetupDialog.axaml.cs)
- [OpenUtau/Views/SingersDialog.axaml](OpenUtau/Views/SingersDialog.axaml)
- [OpenUtau/Views/SingersDialog.axaml.cs](OpenUtau/Views/SingersDialog.axaml.cs)
- [OpenUtau/Views/TrackSettingsDialog.axaml.cs](OpenUtau/Views/TrackSettingsDialog.axaml.cs)
- [OpenUtau/Views/TypeInDialog.axaml](OpenUtau/Views/TypeInDialog.axaml)

</details>



The Singer Manager and Package System constitute the lifecycle management layer for voicebanks and external dependencies in OpenUtau. This system handles the discovery of installed singers, the installation of new voicebanks from archives, and the retrieval of managed packages from online registries.

## SingerManager

`SingerManager` is a singleton responsible for the global registry of available singers and their runtime memory management.

### Discovery and Loading
Upon initialization, `SingerManager` scans defined search paths to build a map of available singers.
*   **Search Paths**: It utilizes `PathManager.Inst.SingersPath` and `PathManager.Inst.SingersPaths` to locate directories containing voicebanks [OpenUtau.Core/SingerManager.cs:30]().
*   **Deep Folder Loading**: If `Preferences.Default.LoadDeepFolderSinger` is enabled, the manager performs a recursive search for configuration files (e.g., `.vogeon` for Vogen or `character.txt` for Classic UTAU) [OpenUtau.Core/Vogen/VogenSingerLoader.cs:51-56]().
*   **Multi-Engine Support**: The discovery process aggregates results from multiple loaders, including `ClassicSingerLoader` and `VogenSingerLoader` [OpenUtau.Core/SingerManager.cs:32-34]().

### Runtime Management
*   **Memory Optimization**: `ReleaseSingersNotInUse(UProject project)` identifies singers not associated with any `UTrack` in the current project and calls `singer.FreeMemory()` to reduce the application's RAM footprint [OpenUtau.Core/SingerManager.cs:109-126]().
*   **Async Reloading**: `ScheduleReload(USinger singer)` allows for thread-safe reloading of voicebank data (such as OTO updates) without blocking the UI, utilizing a `ConcurrentQueue` and a debounced refresh task [OpenUtau.Core/SingerManager.cs:54-73]().

### Singer Discovery Data Flow
The following diagram illustrates how `SingerManager` populates the global singer registry.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User opens Singer Selector"]
    end

    subgraph "Code Entity Space"
        B["SingerManager.Initialize()"]
        C["SingerManager.SearchAllSingers()"]
        D["ClassicSingerLoader.FindAllSingers()"]
        E["VogenSingerLoader.FindAllSingers()"]
        F["PathManager.Inst.SingersPaths"]
        G["Singers Dictionary<string, USinger>"]
    end

    A --> B
    B --> C
    C --> F
    C --> D
    C --> E
    D --> G
    E --> G
```
Sources: [OpenUtau.Core/SingerManager.cs:15-43](), [OpenUtau.Core/Vogen/VogenSingerLoader.cs:32-39]()

## Voicebank Installation Workflow

Installation of new voicebanks is handled through a combination of the `SingerSetupDialog` for user configuration and `VoicebankInstaller` for filesystem operations.

### SingerSetupDialog & ViewModel
The `SingerSetupDialog` provides a multi-step wizard to resolve encoding issues and missing metadata before extraction:
1.  **Archive Encoding**: The user selects the encoding used for filenames within the ZIP/RAR archive (e.g., Shift-JIS for Japanese banks) [OpenUtau/ViewModels/SingerSetupViewModel.cs:87-95]().
2.  **Text Encoding**: The user previews `character.txt` or `oto.ini` to ensure the internal text data is decoded correctly [OpenUtau/ViewModels/SingerSetupViewModel.cs:116-152]().
3.  **Metadata Injection**: If the archive lacks a `character.yaml`, the UI allows the user to specify the `SingerType` (utau, enunu, or diffsinger) [OpenUtau/ViewModels/SingerSetupViewModel.cs:33-34]().

### VoicebankInstaller
`VoicebankInstaller` performs the actual extraction using `SharpCompress`.
*   **Path Normalization**: It handles "ZipSlip" security by checking for `..` in entry keys and normalizes backslashes to forward slashes [OpenUtau.Core/Classic/VoicebankInstaller.cs:48-53]().
*   **Root Folder Logic**: `AdjustBasePath` detects if an archive contains a single root folder or loose files. If loose files are detected, it creates a subdirectory based on the archive name to prevent cluttering the installation path [OpenUtau.Core/Classic/VoicebankInstaller.cs:93-120]().
*   **Configuration Generation**: If a `character.yaml` is missing, the installer creates one, embedding the user-selected `TextFileEncoding` and `SingerType` [OpenUtau.Core/Classic/VoicebankInstaller.cs:58-66]().

Sources: [OpenUtau/ViewModels/SingerSetupViewModel.cs:17-164](), [OpenUtau.Core/Classic/VoicebankInstaller.cs:13-91]()

## PackageManager & Online Installation

The `PackageManager` handles the installation of "OpenUtau Dependencies" (`.oudep` files), which can include plugins, phonemizers, or specific singer components.

### Registry System
*   **Online Registry**: Fetches a JSON index from `https://openutau.github.io/svs-index/registry/v1/softwares/all.json` [OpenUtau.Core/PackageManager.cs:54]().
*   **Metadata**: Software is represented by `RegistrySoftware`, which includes localized names, developer info, and a list of versions with download mirrors [OpenUtau.Core/PackageManager.cs:25-40]().
*   **Version Comparison**: Implements `VersionStringComparer` to determine the latest available version using `Version.TryParse` or ordinal comparison [OpenUtau.Core/PackageManager.cs:117-135]().

### Installation Pipeline
1.  **Download**: Downloads the `.oudep` archive to `PathManager.Inst.CachePath` [OpenUtau.Core/PackageManager.cs:143-158]().
2.  **Verification**: Validates the SHA256 hash of the downloaded file against the registry entry [OpenUtau.Core/PackageManager.cs:109-115]().
3.  **Extraction**: Extracts the package to `PathManager.Inst.DependencyPath`.
4.  **Metadata Persistence**: Each installed package contains an `oudep.yaml` file defining its ID, version, and class [OpenUtau.Core/PackageManager.cs:42-48]().

### Package Management Implementation
The following diagram bridges the user interface to the package management logic.

```mermaid
graph LR
    subgraph "Natural Language Space"
        U["User browses Package Manager"]
    end

    subgraph "Code Entity Space"
        PMD["PackageManagerDialog"]
        PMVM["PackageManagerViewModel"]
        PM["PackageManager.Inst"]
        RS["RegistrySoftware"]
        OM["OudepMetadata"]
    end

    U --> PMD
    PMD --> PMVM
    PMVM -- "FetchRegistryAsync()" --> PM
    PM -- "Returns List<RegistrySoftware>" --> RS
    PMVM -- "GetInstalledAsync()" --> PM
    PM -- "Reads oudep.yaml" --> OM
```
Sources: [OpenUtau.Core/PackageManager.cs:52-107](), [OpenUtau/ViewModels/PackageManagerViewModel.cs]()

## Voicebank Merging
The `MergeVoicebankViewModel` provides a workflow for combining two classic UTAU voicebanks. This is used to merge separate pitch banks or additions into a single directory structure.
*   **Conflict Resolution**: Uses `autoSuffix` to rename folders or subbanks if names collide during the merge [OpenUtau/ViewModels/MergeVoicebankViewModel.cs:65-74]().
*   **Oto Conversion**: The `ConvertOto` function parses the source `oto.ini` using `VoicebankLoader.ParseOtoSet`, updates aliases based on new subbank prefixes/suffixes, and writes the merged results [OpenUtau/ViewModels/MergeVoicebankViewModel.cs:119-149]().

Sources: [OpenUtau/ViewModels/MergeVoicebankViewModel.cs:32-152]()

---

# Page: Rendering & Audio Pipeline

# Rendering & Audio Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicRenderer.cs](OpenUtau.Core/Classic/ClassicRenderer.cs)
- [OpenUtau.Core/Classic/ResamplerItem.cs](OpenUtau.Core/Classic/ResamplerItem.cs)
- [OpenUtau.Core/Classic/WorldlineRenderer.cs](OpenUtau.Core/Classic/WorldlineRenderer.cs)
- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/Enunu/EnunuRenderer.cs](OpenUtau.Core/Enunu/EnunuRenderer.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/IRenderer.cs](OpenUtau.Core/Render/IRenderer.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Render/RenderPhrase.cs](OpenUtau.Core/Render/RenderPhrase.cs)
- [OpenUtau.Core/Vogen/VogenRenderer.cs](OpenUtau.Core/Vogen/VogenRenderer.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)

</details>



The Rendering & Audio Pipeline is the subsystem responsible for converting symbolic project data (notes, phonemes, and expressions) into PCM audio. This process involves a multi-stage orchestration where the `PlaybackManager` coordinates with the `RenderEngine` to invoke specific `IRenderer` implementations, eventually pushing samples through a signal chain to the audio output hardware.

### Pipeline Architecture

The pipeline bridges the "Natural Language Space" (user intentions like "Play" or "Export") to the "Code Entity Space" (buffers, sample rates, and DSP nodes).

**Rendering & Playback Flow**
```mermaid
graph TD
    subgraph "UI Layer"
        PVM["PlaybackViewModel"]
    end

    subgraph "Management Layer"
        PM["PlaybackManager"]
        RE["RenderEngine"]
        DM["DocManager"]
    end

    subgraph "Rendering Layer (IRenderer)"
        CR["ClassicRenderer"]
        WR["WorldlineRenderer"]
        DSR["DiffSingerRenderer"]
        ER["EnunuRenderer"]
        VR["VogenRenderer"]
    end

    subgraph "Signal Chain & Output"
        WM["WaveMix (Summing)"]
        FDR["Fader (Vol/Pan)"]
        MA["MasterAdapter"]
        AO["IAudioOutput (NAudio/MiniAudio)"]
    end

    PVM -- "PlayOrPause()" --> PM
    PM -- "RenderProject()" --> RE
    RE -- "PrepareRequests()" --> DM
    RE -- "Render()" --> CR
    RE -- "Render()" --> WR
    RE -- "Render()" --> DSR
    RE -- "Render()" --> ER
    RE -- "Render()" --> VR
    CR & WR & DSR & ER & VR -- "RenderResult (float[])" --> WM
    WM --> FDR
    FDR --> MA
    MA -- "Read()" --> AO
```
**Sources:** [OpenUtau.Core/PlaybackManager.cs:169-210](), [OpenUtau.Core/Render/RenderEngine.cs:45-146](), [OpenUtau/ViewModels/PlaybackViewModel.cs:32-38]()

---

### Render Engine & Playback

The `RenderEngine` is the core orchestrator of the background rendering process. It divides the project into `RenderPartRequest` objects, which contain `RenderPhrase` data—the smallest unit of rendering (usually a continuous sequence of notes). 

*   **Asynchronous Rendering**: Rendering occurs on background threads to prevent UI freezing. The engine uses `CancellationTokenSource` to abort stale render tasks when the project changes [OpenUtau.Core/Render/RenderEngine.cs:64-70]().
*   **Caching**: Results are cached in the `Cache` directory, often identified by XXH64 hashes of the phrase parameters to avoid redundant synthesis [OpenUtau.Core/Classic/ResamplerItem.cs:39-40](), [OpenUtau.Core/Render/RenderPhrase.cs:134-162]().
*   **PlaybackManager**: Acts as a singleton that manages the `IAudioOutput` state (Playing, Paused, Stopped) and provides a `ToneGenerator` for real-time MIDI monitoring in the Piano Roll [OpenUtau.Core/PlaybackManager.cs:86-167](). The `PlaybackViewModel` interacts with the `PlaybackManager` to control playback and update UI elements [OpenUtau/ViewModels/PlaybackViewModel.cs:20-44]().

For details, see [Render Engine & Playback](#5.1).

---

### Renderer Implementations

OpenUtau supports multiple rendering technologies through the `IRenderer` interface [OpenUtau.Core/Render/IRenderer.cs:65-76]().

| Renderer | Technology | Use Case |
| :--- | :--- | :--- |
| **Classic** | External `resampler.exe` and `wavtool.exe` | Legacy UTAU voicebanks [OpenUtau.Classic/ClassicRenderer.cs:16-31]() |
| **Worldline** | Built-in C++ WORLD vocoder (V1/V2) | High-performance internal rendering [OpenUtau.Classic/WorldlineRenderer.cs:19-31]() |
| **DiffSinger** | ONNX-based Diffusion Neural Network | Modern neural singing synthesis |
| **Enunu** | NNSVS / Python integration | Research-oriented neural synthesis [OpenUtau.Core/Enunu/EnunuRenderer.cs:17-32]() |
| **Vogen** | ONNX-based F0 + Worldline synthesis | Vogen-style neural voices [OpenUtau.Core/Vogen/VogenRenderer.cs:19-40]() |
| **Voicevox** | HTTP client to Voicevox engine | External text-to-speech integration |

For details on legacy and internal DSP, see [Classic & Worldline Renderers](#5.2).  
For details on neural synthesis, see [DiffSinger Neural Renderer](#5.3) and [Other Renderers (Enunu, Vogen, Voicevox)](#5.4).

---

### Audio Output & Signal Chain

Once `IRenderer` produces a `RenderResult` (a `float[]` of samples), the data enters the signal chain.

**Signal Chain Entity Map**
```mermaid
graph LR
    subgraph "DSP Entities"
        WS["WaveSource (PCM Data)"]
        WMX["WaveMix (Mixer)"]
        FAD["Fader (Volume/Pan)"]
        MFX["MixFxSource (Effects)"]
        MST["MasterAdapter (Format Conv)"]
    end

    WS -- "ISignalSource" --> WMX
    WMX -- "ISignalSource" --> FAD
    FAD -- "ISignalSource" --> MFX
    MFX -- "ISignalSource" --> MST
    MST -- "Read()" --> AO["IAudioOutput Device"]
```
**Sources:** [OpenUtau.Core/Render/RenderEngine.cs:97-108](), [OpenUtau.Core/PlaybackManager.cs:180-186]()

*   **Mixing**: The `WaveMix` class sums multiple `ISignalSource` inputs into a single stream [OpenUtau.Core/Render/RenderEngine.cs:97-102]().
*   **Faders**: Every track has a `Fader` that applies decibel-scaled volume and stereo panning [OpenUtau.Core/Render/RenderEngine.cs:98-102]().
*   **Effects**: `MixFxSource` wraps faders to apply VST-like internal effects (EQ, Compression, Reverb) before the master bus [OpenUtau.Core/Render/RenderEngine.cs:104-107]().
*   **Hardware Abstraction**: The `IAudioOutput` interface allows OpenUtau to use different backends like `NAudio` (Windows) or `MiniAudio` (Cross-platform) [OpenUtau.Core/PlaybackManager.cs:192-200]().

For details, see [Audio Output & Signal Chain](#5.5).

**Sources:**
- [OpenUtau.Core/PlaybackManager.cs:16-210]()
- [OpenUtau.Core/Render/RenderEngine.cs:1-150]()
- [OpenUtau.Core/Render/IRenderer.cs:1-76]()
- [OpenUtau.Core/Classic/ClassicRenderer.cs:16-135]()
- [OpenUtau.Core/Classic/WorldlineRenderer.cs:19-125]()
- [OpenUtau.Core/Enunu/EnunuRenderer.cs:17-32]()
- [OpenUtau.Core/Vogen/VogenRenderer.cs:19-40]()
- [OpenUtau.Core/Classic/ResamplerItem.cs:39-40]()
- [OpenUtau.Core/Render/RenderPhrase.cs:134-162]()
- [OpenUtau/ViewModels/PlaybackViewModel.cs:9-47]()

---

# Page: Render Engine & Playback

# Render Engine & Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [OpenUtau.Core/Audio/MiniAudioOutput.cs](OpenUtau.Core/Audio/MiniAudioOutput.cs)
- [OpenUtau.Core/Classic/Data/Resources.Designer.cs](OpenUtau.Core/Classic/Data/Resources.Designer.cs)
- [OpenUtau.Core/Classic/Data/Resources.resx](OpenUtau.Core/Classic/Data/Resources.resx)
- [OpenUtau.Core/Classic/Data/mel.onnx](OpenUtau.Core/Classic/Data/mel.onnx)
- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Render/Renderers.cs](OpenUtau.Core/Render/Renderers.cs)
- [OpenUtau.Core/SignalChain/Fader.cs](OpenUtau.Core/SignalChain/Fader.cs)
- [OpenUtau.Core/SignalChain/MasterAdapter.cs](OpenUtau.Core/SignalChain/MasterAdapter.cs)
- [OpenUtau.Core/SignalChain/WaveSource.cs](OpenUtau.Core/SignalChain/WaveSource.cs)
- [OpenUtau.Core/Util/MusicMath.cs](OpenUtau.Core/Util/MusicMath.cs)
- [OpenUtau.Test/Core/SignalChain/WaveSourceTest.cs](OpenUtau.Test/Core/SignalChain/WaveSourceTest.cs)
- [OpenUtau/NAudioOutput.cs](OpenUtau/NAudioOutput.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)

</details>



The **Render Engine** and **Playback** systems in OpenUtau are responsible for transforming project data (notes, phonemes, and expressions) into audio signals, managing real-time playback synchronization, and handling high-quality exports. The architecture relies on an asynchronous rendering pipeline with a robust caching mechanism and a modular signal chain.

## RenderEngine

The `RenderEngine` class is the central orchestrator for converting `UProject` data into audio streams. It handles the preparation of render requests, manages background rendering tasks, and assembles the final mix for either playback or export.

### Request Preparation & Rendering
Rendering is performed by breaking down the project into `RenderPartRequest` objects [OpenUtau.Core/Render/RenderEngine.cs:36-43](). Each request contains the voice part, the calculated `RenderPhrase` (which includes pitch and timing data), and the target `WaveMix`.

1.  **PrepareRequests**: Scans the project for `UVoicePart` and `UWavePart` objects to create a list of tasks [OpenUtau.Core/Render/RenderEngine.cs:78-80]().
2.  **Async Rendering**: `RenderRequests` is called inside a `Task.Run`, allowing the UI to remain responsive while audio is synthesized [OpenUtau.Core/Render/RenderEngine.cs:109-111]().
3.  **Mixdown**: The `RenderMixdown` function aggregates outputs from all tracks. It applies track-level volume, panning, and `MixFx` (effects) using the `Fader` and `MixFxSource` classes [OpenUtau.Core/Render/RenderEngine.cs:64-108]().

### Caching and Hashing
OpenUtau utilizes a sophisticated caching system to avoid redundant synthesis. The `ResamplerItem` class generates a unique `XXH64` hash based on every parameter that affects the audio output [OpenUtau.Core/Classic/ResamplerItem.cs:118-148]().

| Parameter Category | Included in Hash |
| :--- | :--- |
| **Engine** | Resampler name/version |
| **Source** | Input file path, Tone |
| **Timing** | Offset, Required Duration, Consonant, Cutoff, SkipOver, Tempo |
| **Expressions** | Velocity, Volume, Modulation, Flags |
| **Pitch** | Full pitch array (sampled every 5 ticks) |

Sources: `[OpenUtau.Core/Render/RenderEngine.cs:12-140]()`, `[OpenUtau.Classic/ResamplerItem.cs:12-148]()`

## PlaybackManager

`PlaybackManager` is a singleton that manages the audio output state and coordinates with the `RenderEngine` to provide a seamless listening experience.

### Playback Lifecycle
*   **Play**: When `PlayOrPause` is called, it triggers `RenderProject` to get a `MasterAdapter` and starts the `AudioOutput` device [OpenUtau.Core/PlaybackManager.cs:321-344]().
*   **Synchronization**: The playhead position is tracked in ticks. `PlaybackManager` uses `SetPlayPosTickNotification` to update the UI position during playback [OpenUtau.Core/Commands/Notifications.cs:103-114]().
*   **ToneGenerator**: Used for real-time MIDI-like feedback when clicking notes in the Piano Roll. It uses `SineGenerator` instances to produce immediate sound without the full render pipeline [OpenUtau.Core/PlaybackManager.cs:17-84]().

### Playback Data Flow
The following diagram illustrates the relationship between the UI, the Manager, and the underlying Audio Engine.

**Playback Control & Data Flow**
```mermaid
graph TD
    subgraph "UI Space (PlaybackViewModel)"
        PlaybackViewModel["PlaybackViewModel"] -- "PlayOrPause(tick, endTick, trackNo)" --> PlaybackManager["PlaybackManager.Inst.PlayOrPause()"]
        PlaybackViewModel -- "SeekPlayPosTickNotification" --> DocManager["DocManager.Inst.ExecuteCmd()"]
    end

    subgraph "Core Logic (PlaybackManager)"
        PlaybackManager -- "RenderProject(uiScheduler, cancellation)" --> RenderEngine["RenderEngine.RenderProject()"]
        PlaybackManager -- "AudioOutput.Play()" --> AudioOutput["Audio.IAudioOutput"]
        PlaybackManager -- "StartTone(freq)" --> ToneGenerator["ToneGenerator.StartTone()"]
    end

    subgraph "Signal Generation"
        RenderEngine -- "Returns Tuple<MasterAdapter, List<Fader>>" --> MasterAdapter["MasterAdapter"]
        ToneGenerator -- "Manages" --> SineGenerator["SineGenerator"]
        MasterAdapter -- "Reads From" --> WaveMix["WaveMix"]
    end

    DocManager -- "Publish SetPlayPosTickNotification" --> PlaybackViewModel
```
Sources: `[OpenUtau.Core/PlaybackManager.cs:169-210]()`, `[OpenUtau/ViewModels/PlaybackViewModel.cs:9-47]()`, `[OpenUtau.Core/Commands/Notifications.cs:117-126]()`

## The Signal Chain

Audio in OpenUtau flows through a chain of `ISignalSource` and `ISampleProvider` implementations. This allows for flexible routing and real-time processing.

### Key Components
*   **WaveSource**: A basic source that holds raw PCM samples (usually from a renderer or a wave part) [OpenUtau.Core/SignalChain/WaveSource.cs:4-16]().
*   **WaveMix**: Sums multiple `ISignalSource` inputs into a single stream [OpenUtau.Core/Render/RenderEngine.cs:97]().
*   **Fader**: Handles volume scaling (using Decibel to Linear conversion) and panning [OpenUtau.Core/Render/RenderEngine.cs:98-102]().
*   **MasterAdapter**: Adapts the `ISignalSource` (which works with arbitrary positions) to the `ISampleProvider` interface required by audio output APIs (like NAudio or MiniAudio), handling buffering and synchronization [OpenUtau.Core/SignalChain/MasterAdapter.cs:5-16]().
*   **ExportAdapter**: A specialized adapter used during the export process to ensure samples are correctly formatted for file writing [OpenUtau.Core/PlaybackManager.cs:280-281]().

### Signal Chain Architecture
This diagram maps the code entities to the flow of audio data from individual phonemes to the final output.

**Audio Signal Chain Implementation**
```mermaid
graph LR
    subgraph "Phoneme Level"
        ResamplerRenderer["IRenderer (e.g., ClassicRenderer)"] --> WaveSource["WaveSource (PCM samples)"]
    end

    subgraph "Track Level"
        WaveSource --> TrackWaveMix["WaveMix (per track)"]
        TrackWaveMix --> Fader["Fader (volume, pan)"]
        Fader --> MixFxSource["MixFxSource (track effects)"]
    end

    subgraph "Master Level"
        MixFxSource --> MasterWaveMix["WaveMix (master mix)"]
        MasterWaveMix --> MasterAdapter["MasterAdapter (ISignalSource to ISampleProvider)"]
        MasterAdapter --> AudioOutput["IAudioOutput (MiniAudioOutput/NAudioOutput)"]
    end

    subgraph "Export Path"
        MasterWaveMix --> ExportAdapter["ExportAdapter"]
        ExportAdapter --> WaveFileWriter["WaveFileWriter (to file)"]
    end
```
Sources: `[OpenUtau.Core/SignalChain/MasterAdapter.cs:5-33]()`, `[OpenUtau.Core/SignalChain/WaveSource.cs:38-53]()`, `[OpenUtau.Core/Render/RenderEngine.cs:64-108]()`, `[OpenUtau.Core/PlaybackManager.cs:180-186]()`, `[OpenUtau.Core/SignalChain/Fader.cs:5-23]()`, `[OpenUtau.Core/Audio/MiniAudioOutput.cs:10-102]()`, `[OpenUtau.App/NAudioOutput.cs:18-100]()`

## PlaybackViewModel

The `PlaybackViewModel` serves as the glue between the Avalonia UI and the `PlaybackManager`. It translates user actions (like clicking Play, changing BPM, or seeking) into commands and manager calls.

*   **Time Synchronization**: It monitors `DocManager` for `SeekPlayPosTickNotification` and `SetPlayPosTickNotification` to update the `PlayPosTime` and `PlayPosTick` properties [OpenUtau/ViewModels/PlaybackViewModel.cs:75-97]().
*   **Project Settings**: Handles updates to BPM, Time Signature, and Key by executing the corresponding commands (e.g., `BpmCommand`, `TimeSignatureCommand`) [OpenUtau/ViewModels/PlaybackViewModel.cs:49-73]().

Sources: `[OpenUtau/ViewModels/PlaybackViewModel.cs:9-98]()`

---

# Page: Classic & Worldline Renderers

# Classic & Worldline Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Audio/IAudioOutput.cs](OpenUtau.Core/Audio/IAudioOutput.cs)
- [OpenUtau.Core/Classic/ClassicRenderer.cs](OpenUtau.Core/Classic/ClassicRenderer.cs)
- [OpenUtau.Core/Classic/ExeResampler.cs](OpenUtau.Core/Classic/ExeResampler.cs)
- [OpenUtau.Core/Classic/ExeWavtool.cs](OpenUtau.Core/Classic/ExeWavtool.cs)
- [OpenUtau.Core/Classic/IResampler.cs](OpenUtau.Core/Classic/IResampler.cs)
- [OpenUtau.Core/Classic/IWavtool.cs](OpenUtau.Core/Classic/IWavtool.cs)
- [OpenUtau.Core/Classic/ResamplerItem.cs](OpenUtau.Core/Classic/ResamplerItem.cs)
- [OpenUtau.Core/Classic/SharpWavtool.cs](OpenUtau.Core/Classic/SharpWavtool.cs)
- [OpenUtau.Core/Classic/WorldlineRenderer.cs](OpenUtau.Core/Classic/WorldlineRenderer.cs)
- [OpenUtau.Core/Classic/WorldlineResampler.cs](OpenUtau.Core/Classic/WorldlineResampler.cs)
- [OpenUtau.Core/Enunu/EnunuRenderer.cs](OpenUtau.Core/Enunu/EnunuRenderer.cs)
- [OpenUtau.Core/Render/IRenderer.cs](OpenUtau.Core/Render/IRenderer.cs)
- [OpenUtau.Core/Render/RenderPhrase.cs](OpenUtau.Core/Render/RenderPhrase.cs)
- [OpenUtau.Core/Render/Worldline.cs](OpenUtau.Core/Render/Worldline.cs)
- [OpenUtau.Core/Util/TimeAxis.cs](OpenUtau.Core/Util/TimeAxis.cs)
- [OpenUtau.Core/Vogen/VogenRenderer.cs](OpenUtau.Core/Vogen/VogenRenderer.cs)
- [OpenUtau.Test/Core/Util/TimeAxisTest.cs](OpenUtau.Test/Core/Util/TimeAxisTest.cs)
- [OpenUtau/Controls/TickBackground.cs](OpenUtau/Controls/TickBackground.cs)
- [OpenUtau/ViewModels/TrackSettingsViewModel.cs](OpenUtau/ViewModels/TrackSettingsViewModel.cs)
- [cpp/.bazelrc](cpp/.bazelrc)
- [cpp/.bazelversion](cpp/.bazelversion)
- [cpp/MODULE.bazel](cpp/MODULE.bazel)
- [cpp/WORKSPACE.bazel](cpp/WORKSPACE.bazel)
- [cpp/build_linux.sh](cpp/build_linux.sh)
- [cpp/build_mac.sh](cpp/build_mac.sh)
- [cpp/build_win.bat](cpp/build_win.bat)
- [cpp/worldline/BUILD.bazel](cpp/worldline/BUILD.bazel)
- [cpp/worldline/f0/f0_estimator.h](cpp/worldline/f0/f0_estimator.h)
- [cpp/worldline/f0/harvest_estimator.cpp](cpp/worldline/f0/harvest_estimator.cpp)
- [cpp/worldline/f0/harvest_estimator.h](cpp/worldline/f0/harvest_estimator.h)
- [cpp/worldline/worldline.cpp](cpp/worldline/worldline.cpp)
- [cpp/worldline/worldline.h](cpp/worldline/worldline.h)
- [runtimes/linux-arm64/native/libworldline.so](runtimes/linux-arm64/native/libworldline.so)
- [runtimes/linux-x64/native/libworldline.so](runtimes/linux-x64/native/libworldline.so)
- [runtimes/osx/native/libworldline.dylib](runtimes/osx/native/libworldline.dylib)
- [runtimes/win-arm64/native/worldline.dll](runtimes/win-arm64/native/worldline.dll)
- [runtimes/win-x64/native/worldline.dll](runtimes/win-x64/native/worldline.dll)
- [runtimes/win-x86/native/worldline.dll](runtimes/win-x86/native/worldline.dll)

</details>



OpenUtau supports several rendering pipelines to convert `RenderPhrase` data into audio. The **Classic** and **Worldline** renderers are primarily designed for Classic UTAU voicebanks, providing compatibility with legacy tools while offering high-performance native synthesis.

## Architecture Overview

All renderers implement the `IRenderer` interface [OpenUtau.Core/Render/IRenderer.cs:65-75](). This interface defines how a renderer should layout a phrase, check for expression support, and execute the asynchronous `Render` task.

### Data Flow: Natural Language to Code Entities

The following diagram maps the conceptual rendering process to the specific classes and interfaces in the codebase.

**Rendering Orchestration Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Render Request"]
        B["Phoneme Orchestration"]
        C["Audio Synthesis"]
        D["Concatenation"]
    end

    subgraph "Code Entity Space"
        A1["RenderPhrase"]
        B1["ResamplerItem"]
        C1["IResampler"]
        D1["IWavtool"]
        E1["ClassicRenderer"]
        F1["WorldlineRenderer"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    E1 -- "Creates" --> B1
    E1 -- "Calls" --> C1
    E1 -- "Calls" --> D1
    F1 -- "Uses Native" --> G1["Worldline C++ Library"]
```
Sources: [OpenUtau.Core/Render/IRenderer.cs:65-75](), [OpenUtau.Core/Classic/ClassicRenderer.cs:16-31](), [OpenUtau.Core/Classic/ResamplerItem.cs:12-40]()

---

## ClassicRenderer

The `ClassicRenderer` mimics the behavior of the original UTAU engine by orchestrating external or internal "resamplers" and "wavtools".

### Key Components
*   **ResamplerItem**: A container class that calculates all parameters required for a single phoneme's synthesis, including pitch arrays, velocity-stretched durations, and flag strings [OpenUtau.Core/Classic/ResamplerItem.cs:12-40]().
*   **IResampler / IWavtool**: Interfaces for components that process individual phonemes and concatenate them, respectively [OpenUtau.Core/Classic/IResampler.cs](), [OpenUtau.Core/Classic/IWavtool.cs]().
*   **SharpWavtool**: A built-in C# implementation of the wavtool concatenation logic [OpenUtau.Core/Classic/SharpWavtool.cs]().

### Implementation Details
The renderer supports two modes based on the selected wavtool:
1.  **Internal Rendering**: Uses `SharpWavtool` for concatenation. It executes resamplers in parallel using `Parallel.ForEach` based on the user's thread preferences [OpenUtau.Core/Classic/ClassicRenderer.cs:59-86]().
2.  **External Rendering**: Orchestrates external `.exe` or `.bat` files (e.g., `wavtool.exe`). It generates a temporary batch file (`temp.bat`) and a helper script (`temp_helper.bat`) to execute the rendering pipeline via `ProcessRunner` [OpenUtau.Core/Classic/ExeWavtool.cs:48-67]().

Sources: [OpenUtau.Core/Classic/ClassicRenderer.cs:16-150](), [OpenUtau.Core/Classic/ResamplerItem.cs:41-106](), [OpenUtau.Core/Classic/ExeWavtool.cs:15-135]()

---

## Worldline Renderer

Worldline is a high-performance native renderer implementation. It exists in two versions:
*   **V1**: Uses the WORLD vocoder for synthesis.
*   **V2**: Uses WORLD for feature extraction and an **ONNX-based vocoder** for high-quality audio generation [OpenUtau.Core/Classic/WorldlineRenderer.cs:25-31]().

### PhraseSynth and Data Flow
The `WorldlineRenderer` utilizes `PhraseSynthV2` to manage the synthesis of a phrase. It samples continuous curves (F0, gender, tension, breathiness, voicing) from the `RenderPhrase` to drive the native engine [OpenUtau.Core/Classic/WorldlineRenderer.cs:112-118]().

**Worldline V2 Data Flow**
```mermaid
graph LR
    subgraph "OpenUtau.Core"
        A["RenderPhrase"] --> B["SampleCurve"]
        B -- "F0, Gender, etc." --> C["PhraseSynthV2"]
    end

    subgraph "Native worldline.dll"
        C -- "P/Invoke" --> D["WorldSynthesis"]
        D --> E["WORLD Features"]
    end

    subgraph "ONNX Runtime"
        E -- "Tensors" --> F["Vocoder.onnx"]
        F --> G["Audio Samples"]
    end
```
Sources: [OpenUtau.Core/Classic/WorldlineRenderer.cs:83-145](), [OpenUtau.Core/Render/Worldline.cs:152-160]()

---

## Worldline Native Library (C++)

The core synthesis engine is written in C++ and compiled into `worldline.dll` (Windows), `libworldline.so` (Linux), or `libworldline.dylib` (macOS).

### Key Native Functions (P/Invoke)
*   **F0 Estimation**: Calculates the fundamental frequency of source samples using methods like Harvest or Dio [OpenUtau.Core/Render/Worldline.cs:20-22]().
*   **WorldAnalysis**: Extracts spectral envelopes (SP) and aperiodicity (AP) from audio [OpenUtau.Core/Render/Worldline.cs:105-109]().
*   **WorldSynthesis**: Synthesizes audio using WORLD parameters and additional "Worldline" parameters like Gender and Tension [OpenUtau.Core/Render/Worldline.cs:151-158]().
*   **PhraseSynth**: A C++ class within the native library that orchestrates the WORLD vocoder and handles individual phoneme requests, including managing `oto` parameters like offset, preutterance, and consonant duration. It also handles error conditions like `CutOffExceedDurationError` and `CutOffBeforeOffsetError` [OpenUtau.Core/Render/Worldline.cs:19-18]().

### Build System
The native library is built using **Bazel** [cpp/worldline/BUILD.bazel](). Scripts are provided for cross-platform builds:
*   `cpp/build_win.bat`
*   `cpp/build_linux.sh`
*   `cpp/build_mac.sh`

Sources: [OpenUtau.Core/Render/Worldline.cs:19-160](), [cpp/worldline/f0/f0_estimator.h](), [runtimes/win-x64/native/worldline.dll](), [runtimes/win-x86/native/worldline.dll](), [runtimes/linux-x64/native/libworldline.so](), [runtimes/linux-arm64/native/libworldline.so](), [runtimes/osx/native/libworldline.dylib]()

---

## Resamplers and Wavtools

### ExeResampler & ExeWavtool
These classes wrap external UTAU-compatible binaries.
*   **ExeResampler**: Handles command-line argument construction for resamplers like `fresamp.exe` or `moresampler.exe`. It supports running Windows binaries on non-Windows systems via **Wine** [OpenUtau.Core/Classic/ExeResampler.cs]().
*   **ExeWavtool**: Generates shell scripts to pipe resampler outputs into the wavtool. It also handles the execution of resamplers that are not `ExeResampler` directly in C# before calling the external wavtool [OpenUtau.Core/Classic/ExeWavtool.cs:38-45]().

### WorldlineResampler
A specialized bridge that allows the Worldline engine to be used as a standard `IResampler` within the `ClassicRenderer` pipeline [OpenUtau.Core/Classic/WorldlineResampler.cs](). This enables the `ClassicRenderer` to leverage the native Worldline synthesis for individual phonemes when configured.

### SharpWavtool
An internal wavtool that performs:
1.  **Concatenation**: Merging samples from `ResamplerItem` outputs.
2.  **Enveloping**: Applying the 5-point UTAU volume envelope [OpenUtau.Core/Classic/ResamplerItem.cs:163-170]().
3.  **Crossfading**: Handling overlapping phonemes via linear interpolation [OpenUtau.Core/Classic/SharpWavtool.cs]().

Sources: [OpenUtau.Core/Classic/ExeWavtool.cs:15-32](), [OpenUtau.Core/Classic/ResamplerItem.cs:150-161](), [OpenUtau.Core/Classic/ClassicRenderer.cs:88-92]()

---

# Page: DiffSinger Neural Renderer

# DiffSinger Neural Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Api/PhonemizerRunner.cs](OpenUtau.Core/Api/PhonemizerRunner.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs](OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerConfig.cs](OpenUtau.Core/DiffSinger/DiffSingerConfig.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs](OpenUtau.Core/DiffSinger/DiffSingerPitch.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs](OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerScript.cs](OpenUtau.Core/DiffSinger/DiffSingerScript.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs](OpenUtau.Core/DiffSinger/DiffSingerSinger.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs](OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs](OpenUtau.Core/DiffSinger/DiffSingerUtils.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs](OpenUtau.Core/DiffSinger/DiffSingerVariance.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVariancePatch.cs](OpenUtau.Core/DiffSinger/DiffSingerVariancePatch.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs](OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerRhythmizerPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerRhythmizerPhonemizer.cs)
- [OpenUtau.Core/Enunu/EnunuKoreanPhonemizer.cs](OpenUtau.Core/Enunu/EnunuKoreanPhonemizer.cs)
- [OpenUtau.Core/MachineLearningPhonemizer.cs](OpenUtau.Core/MachineLearningPhonemizer.cs)
- [OpenUtau.Core/Properties/AssemblyInfo.cs](OpenUtau.Core/Properties/AssemblyInfo.cs)
- [OpenUtau.Core/Util/OS.cs](OpenUtau.Core/Util/OS.cs)
- [OpenUtau.Core/Util/Onnx.cs](OpenUtau.Core/Util/Onnx.cs)
- [OpenUtau.Test/Core/DiffSinger/DiffSingerVariancePatchTest.cs](OpenUtau.Test/Core/DiffSinger/DiffSingerVariancePatchTest.cs)

</details>



The DiffSinger Neural Renderer is a high-performance synthesis pipeline in OpenUtau designed to interface with DiffSinger-based acoustic models and vocoders. It manages a complex multi-stage inference process involving duration prediction, pitch prediction, variance (energy, breathiness, etc.) prediction, and final acoustic-to-waveform synthesis using ONNX Runtime.

## DiffSinger Pipeline Architecture

The pipeline is centered around `DiffSingerRenderer`, which orchestrates several specialized components to transform a `RenderPhrase` into audio samples.

### Data Flow Overview

1.  **Phonemization**: `DiffSingerBasePhonemizer` or its derivatives predict initial phoneme durations using a `dsdur` model [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs:55-103]().
2.  **Layout**: `DiffSingerRenderer.Layout` calculates the timing layout, including leading/trailing silence (head/tail frames) [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:68-80]().
3.  **Inference Orchestration**: `InvokeDiffsinger` manages the sequence of neural model calls [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:138-186]().
4.  **Pitch Prediction**: `DsPitch` predicts the F0 contour if the singer supports it [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs:110-176]().
5.  **Variance Prediction**: `DsVariance` predicts curves for energy, breathiness, voicing, and tension [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs:122-175]().
6.  **Acoustic Modeling**: The main acoustic ONNX session generates Mel-spectrograms [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:220-271]().
7.  **Vocoding**: `DsVocoder` converts Mel-spectrograms into the final PCM waveform [OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs:24-43]().

### System Entity Mapping

The following diagram bridges the natural language concepts of the DiffSinger pipeline to the specific classes and files in the codebase.

**DiffSinger Entity Map**
```mermaid
graph TD
    subgraph "Singer Management"
        A["DiffSingerSinger"] --- B["dsconfig.yaml"]
        A --- C["DiffSingerSpeakerEmbedManager"]
    end

    subgraph "Inference Pipeline"
        D["DiffSingerRenderer"] --> E["DsPitch (dspitch)"]
        D --> F["DsVariance (dsvariance)"]
        D --> G["Acoustic Model (ONNX)"]
        D --> H["DsVocoder (vocoder.yaml)"]
    end

    subgraph "Utilities"
        I["DiffSingerUtils"] --- J["DiffSingerScript"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
```
Sources: [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:19-37](), [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs:14-57](), [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs:16-30](), [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs:26-40]()

---

## Core Components

### DiffSingerSinger
The `DiffSingerSinger` class represents a DiffSinger voicebank. It is responsible for loading the primary `dsconfig.yaml` and managing the ONNX sessions for the acoustic model [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs:58-100](). It also handles phoneme tokenization via `phonemes.txt` [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs:102-117]().

### DiffSingerRenderer
The primary implementation of `IRenderer` for DiffSinger [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:19]().
*   **Tensor Caching**: Uses `XXH64` hashes to generate unique cache filenames based on phrase content and diffusion steps [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:93-105]().
*   **Expression Support**: Supports standard expressions like `DYN`, `PITD`, `CLR`, and custom DiffSinger parameters like `VELC` (Velocity), `ENE` (Energy), and `PEXP` (Pitch Expressiveness) [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:25-37]().

### DsPitch & DsVariance
These classes handle the "hidden" prediction layers of the DiffSinger architecture:
*   **DsPitch**: Loads a linguistic model and a pitch model to predict F0. It uses a internal G2P system to validate phoneme types (vowel vs consonant) [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs:30-75]().
*   **DsVariance**: Predicts multiple variance parameters simultaneously. It supports "Shallow Diffusion" techniques where the model can start from a non-zero depth to speed up inference [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs:41-88]().

### DiffSingerSpeakerEmbedManager
Manages "Voice Colors" by handling speaker embeddings. It maps `CLR` (Color) expressions to specific speaker IDs or mixes defined in the voicebank's configuration [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs]().

Sources: [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:19-63](), [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs:82-134](), [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs:110-150](), [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs:122-155]()

---

## Implementation Details

### Frame Conversion and Curve Sampling
DiffSinger operates on a frame-based system (typically 10ms per frame). `DiffSingerUtils` provides critical logic for converting OpenUtau's tick-based curves into sampled tensors.

**Frame Layout Logic**
```mermaid
sequenceDiagram
    participant R as DiffSingerRenderer
    participant U as DiffSingerUtils
    participant T as TimeAxis

    R->>U: GetHeadMs(phrase)
    U->>R: Returns leading silence duration
    R->>U: SampleCurve(phrase, curve, ...)
    loop Every Frame
        U->>T: MsPosToTickPos(posMs)
        T->>U: Tick position
        U->>U: Linear interpolation of curve points
    end
    U->>R: Returns double[] sampled curve
```
Sources: [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs:27-49](), [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs:147-170]()

### ONNX Session Management
OpenUtau uses a centralized `Onnx` utility class to manage `InferenceSession` creation, ensuring that hardware acceleration (DirectML on Windows, CoreML on macOS) is applied correctly [OpenUtau.Core/Util/Onnx.cs:95-130]().

*   **CoreML Handling**: For macOS, the system attempts to enable subgraphs for complex models but falls back to standard settings if validation fails [OpenUtau.Core/Util/Onnx.cs:138-145]().
*   **GPU Selection**: Users can specify which GPU to use via `Preferences`, which is then passed to the DirectML execution provider [OpenUtau.Core/Util/Onnx.cs:106-113]().

### DiffSingerScript Export
The `DiffSingerScript` class facilitates exporting the full DiffSinger input state to a JSON-compatible format. This is used for external debugging or for users who wish to render OpenUtau projects in original DiffSinger python environments [OpenUtau.Core/DiffSinger/DiffSingerScript.cs:35-75]().

It includes:
*   Phoneme sequences (`ph_seq`) and durations (`phDurMs`).
*   Note sequences (`noteSeq`) and slur information (`note_slur`).
*   Sampled F0 and variance curves [OpenUtau.Core/DiffSinger/DiffSingerScript.cs:109-165]().

### Variance Delta Functions
The renderer applies user expressions as deltas to the predicted variance curves. These are defined in `DiffSingerUtils.VarianceDeltaFunctions` [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs:19-25]().

| Parameter | Function | Description |
| :--- | :--- | :--- |
| `ENE` | `x + y * 12 / 100` | Energy delta (decibels) |
| `BREC` | `x + y * 12 / 100` | Breathiness delta |
| `VOIC` | `x + (y - 100) * 12 / 100` | Voicing/Unvoiced delta |
| `TENC` | `x + y / 20` | Tension delta |

Sources: [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:39-40](), [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs:19-25](), [OpenUtau.Core/DiffSinger/DiffSingerScript.cs:17-34]()

---

## Key Functions Summary

| Class | Function | Purpose |
| :--- | :--- | :--- |
| `DiffSingerRenderer` | `InvokeDiffsinger` | Main entry point for the multi-model inference loop [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:138](). |
| `DiffSingerUtils` | `PaddedPhoneDurations` | Calculates frame counts for phonemes including head/tail padding [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs:67](). |
| `DsPitch` | `Process` | Performs inference on the pitch prediction model [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs:110](). |
| `DsVocoder` | `frameMs` | Calculates frame duration based on `hop_size` and `sample_rate` [OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs:45](). |
| `Onnx` | `getInferenceSession` | Factory method for creating optimized ONNX sessions [OpenUtau.Core/Util/Onnx.cs:132](). |

Sources: [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:138-150](), [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs:67-74](), [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs:110-130](), [OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs:45-47](), [OpenUtau.Core/Util/Onnx.cs:132-147]()

---

# Page: Other Renderers (Enunu, Vogen, Voicevox)

# Other Renderers (Enunu, Vogen, Voicevox)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicSingerLoader.cs](OpenUtau.Core/Classic/ClassicSingerLoader.cs)
- [OpenUtau.Core/Enunu/EnunuConfig.cs](OpenUtau.Core/Enunu/EnunuConfig.cs)
- [OpenUtau.Core/Enunu/EnunuEnglishPhonemizer.cs](OpenUtau.Core/Enunu/EnunuEnglishPhonemizer.cs)
- [OpenUtau.Core/Enunu/EnunuPhonemizer.cs](OpenUtau.Core/Enunu/EnunuPhonemizer.cs)
- [OpenUtau.Core/Enunu/EnunuSinger.cs](OpenUtau.Core/Enunu/EnunuSinger.cs)
- [OpenUtau.Core/Enunu/EnunuUtils.cs](OpenUtau.Core/Enunu/EnunuUtils.cs)
- [OpenUtau.Core/ThirdParty/F0Smoother.cs](OpenUtau.Core/ThirdParty/F0Smoother.cs)
- [OpenUtau.Core/Util/Base64.cs](OpenUtau.Core/Util/Base64.cs)
- [OpenUtau.Core/Util/Zip.cs](OpenUtau.Core/Util/Zip.cs)
- [OpenUtau.Core/VocalShaper/Complex.cs](OpenUtau.Core/VocalShaper/Complex.cs)
- [OpenUtau.Core/VocalShaper/VSMath.cs](OpenUtau.Core/VocalShaper/VSMath.cs)
- [OpenUtau.Core/VocalShaper/VSVocoder.cs](OpenUtau.Core/VocalShaper/VSVocoder.cs)
- [OpenUtau.Core/VocalShaper/World.cs](OpenUtau.Core/VocalShaper/World.cs)
- [OpenUtau.Core/Vogen/Data/VogenRes.Designer.cs](OpenUtau.Core/Vogen/Data/VogenRes.Designer.cs)
- [OpenUtau.Core/Vogen/Data/VogenRes.resx](OpenUtau.Core/Vogen/Data/VogenRes.resx)
- [OpenUtau.Core/Vogen/Data/yue.csv](OpenUtau.Core/Vogen/Data/yue.csv)
- [OpenUtau.Core/Vogen/TrieNode.cs](OpenUtau.Core/Vogen/TrieNode.cs)
- [OpenUtau.Core/Vogen/VogenMandarinPhonemizer.cs](OpenUtau.Core/Vogen/VogenMandarinPhonemizer.cs)
- [OpenUtau.Core/Vogen/VogenSingerLoader.cs](OpenUtau.Core/Vogen/VogenSingerLoader.cs)
- [OpenUtau.Core/Vogen/VogenYuePhonemizer.cs](OpenUtau.Core/Vogen/VogenYuePhonemizer.cs)
- [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs](OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs)
- [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs](OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs)
- [OpenUtau.Core/Voicevox/VoicevoxClient.cs](OpenUtau.Core/Voicevox/VoicevoxClient.cs)
- [OpenUtau.Core/Voicevox/VoicevoxConfig.cs](OpenUtau.Core/Voicevox/VoicevoxConfig.cs)
- [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs](OpenUtau.Core/Voicevox/VoicevoxRenderer.cs)
- [OpenUtau.Core/Voicevox/VoicevoxSinger.cs](OpenUtau.Core/Voicevox/VoicevoxSinger.cs)
- [OpenUtau.Core/Voicevox/VoicevoxUtils.cs](OpenUtau.Core/Voicevox/VoicevoxUtils.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuConfig.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuConfig.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuOnnxConfig.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuOnnxConfig.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuOnnxEnglishPhonemizer.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuOnnxEnglishPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuOnnxPhonemizer.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/EnunuOnnxPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/HTS.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/HTS.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/HTSLabelFile.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/HTSLabelFile.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/Merlin.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/Merlin.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/Python.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/Python.cs)
- [OpenUtau.Plugin.Builtin/EnunuOnnx/Scaler.cs](OpenUtau.Plugin.Builtin/EnunuOnnx/Scaler.cs)
- [OpenUtau.Plugin.Builtin/SimpleVoicevoxENtoJAPhonemizer.cs](OpenUtau.Plugin.Builtin/SimpleVoicevoxENtoJAPhonemizer.cs)
- [OpenUtau.Test/Core/Util/Base64Test.cs](OpenUtau.Test/Core/Util/Base64Test.cs)

</details>



OpenUtau supports several specialized rendering engines beyond the Classic and DiffSinger implementations. These include **Enunu** (based on NNSVS), **Vogen** (ONNX-based synthesis), and **Voicevox** (HTTP-based engine). These renderers often utilize specific exchange formats or external services to generate high-quality neural or parametric speech and singing.

## Enunu Renderer (NNSVS Integration)

The Enunu renderer integrates NNSVS-style singing synthesis into OpenUtau. It operates by converting OpenUtau's internal phrase model into a temporary UST file and communicating with an external Enunu/NNSVS backend.

### Implementation Details
- **EnunuRenderer**: Implements `IRenderer` for `USingerType.Enunu` [OpenUtau.Core/Enunu/EnunuRenderer.cs:17-58]().
- **Data Flow**:
    1. **Layout**: Calculates leading and trailing silence based on `headTicks` and `tailTicks` (default 240) [OpenUtau.Core/Enunu/EnunuRenderer.cs:18-19, 66-74]().
    2. **Phrase Processing**: Converts `RenderPhrase` into `EnunuNote` objects via `PhraseToEnunuNotes` [OpenUtau.Core/Enunu/EnunuRenderer.cs:105-107]().
    3. **UST Exchange**: Writes a temporary `.tmp` (UST) file using `EnunuUtils.WriteUst` [OpenUtau.Core/Enunu/EnunuRenderer.cs:107, 135]().
    4. **Client-Server Communication**: Uses `EnunuClient` to send requests to a local port for timing, acoustic calculation, and synthesis [OpenUtau.Core/Enunu/EnunuRenderer.cs:108, 122, 136]().
- **EnunuSinger**: Manages singer-specific metadata, including `enuconfig.yaml` and HED (Question) files for phoneme mapping [OpenUtau.Core/Enunu/EnunuSinger.cs:77-104]().
- **EnunuConfig**: Loads configuration from `enuconfig.yaml` or sets a default `SimpleENUNUConfig` if not found. It defines paths for `tablePath`, `questionPath`, `sampleRate`, `framePeriod`, and `extensions` [OpenUtau.Core/Enunu/EnunuConfig.cs:6-28]().
- **EnunuPhonemizer**: Processes notes to generate phonemes. It uses `EnunuUtils.WriteUst` to create a UST file, then calls `EnunuClient` for timing information, and parses the resulting label files to align phonemes with notes [OpenUtau.Core/Enunu/EnunuPhonemizer.cs:37-70]().
- **EnunuEnglishPhonemizer**: Extends `EnunuPhonemizer` for English, using a G2P system (ArpabetG2p and custom dictionaries) to convert lyrics to phonemes. It handles syllable alignment and phonetic hints [OpenUtau.Core/Enunu/EnunuEnglishPhonemizer.cs:22-77]().

### Enunu Rendering Pipeline
The following diagram illustrates the interaction between the renderer and the Enunu client.

Title: Enunu Rendering Pipeline
```mermaid
graph TD
    subgraph "OpenUtau.Core.Enunu"
        "EnunuRenderer" -- "1. PhraseToEnunuNotes()" --> "EnunuNotes"
        "EnunuNotes" -- "2. EnunuUtils.WriteUst()" --> "TempUST[.tmp]"
        "EnunuRenderer" -- "3. SendRequest()" --> "EnunuClient"
        "EnunuClient" -- "4. HTTP/TCP" --> "EnunuBackend[Enunu/NNSVS Engine]"
        "EnunuBackend" -- "5. Synthesized WAV" --> "EnunuRenderer"
    end
    "EnunuRenderer" -- "6. AddCacheFile()" --> "CacheManager"
```
Sources: [OpenUtau.Core/Enunu/EnunuRenderer.cs:76-138](), [OpenUtau.Core/Enunu/EnunuClient.cs:1-20]()

## Vogen Renderer

Vogen is an ONNX-based renderer that uses a specific pitch prediction model and a vocoder for synthesis.

### Key Components
- **VogenRenderer**: Handles the ONNX inference session for F0 (pitch) prediction and synthesis [OpenUtau.Core/Vogen/VogenRenderer.cs:19-40]().
- **F0 Prediction**: Uses `VogenRes.f0_man` ONNX model to predict the pitch curve based on note pitches, durations, and phonemes [OpenUtau.Core/Vogen/VogenRenderer.cs:138-150]().
- **Synthesis**: Employs `VSVocoder` (from VocalShaper) to convert predicted features into audio samples [OpenUtau.Core/Vogen/VogenRenderer.cs:38, 163]().
- **VogenSinger**: Loads Vogen-specific voicebanks and manages subbanks for different styles [OpenUtau.Core/Vogen/VogenSinger.cs:11-40]().
- **VogenMandarinPhonemizer** and **VogenYuePhonemizer**: Phonemizers specifically designed for Vogen, handling Mandarin and Cantonese (Yue) languages respectively. They use `TrieNode` for dictionary lookups and G2P for phonetic conversion [OpenUtau.Core/Vogen/VogenMandarinPhonemizer.cs](), [OpenUtau.Core/Vogen/VogenYuePhonemizer.cs](), [OpenUtau.Core/Vogen/TrieNode.cs]().

### Vogen Inference Flow
Title: Vogen ONNX Inference Data Flow
```mermaid
graph LR
    subgraph "Inference Inputs"
        "notePitches"
        "noteDurs"
        "phs[Phonemes]"
        "phDurs"
    end
    "Inference Inputs" -- "Run()" --> "OnnxInferenceSession[VogenRes.f0_man]"
    "OnnxInferenceSession" -- "Output" --> "f0Out[Predicted F0]"
    "f0Out" -- "SampleCurve()" --> "VSVocoder.Synthesis()"
    "VSVocoder.Synthesis()" --> "WAVSamples"
```
Sources: [OpenUtau.Core/Vogen/VogenRenderer.cs:92-165](), [OpenUtau.Core/VocalShaper/VSVocoder.cs:1-40]()

## Voicevox Renderer

The Voicevox renderer functions as a client to the external Voicevox engine, utilizing its HTTP API for frame-based synthesis.

### Architecture
- **VoicevoxRenderer**: Implements `IRenderer`. It bypasses standard phoneme timing if `direct` mode is used, or samples curves for F0 and Volume [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:22-44](). It supports expressions like `VOLC`, `SMOC`, `REPM`, `DUCM`, and `PITD` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:23-39]().
- **VoicevoxClient**: A singleton that handles HTTP POST/GET requests to the Voicevox engine (typically on `localhost:50021`) [OpenUtau.Core/Voicevox/VoicevoxClient.cs:1-30]().
- **VoicevoxUtils**: Contains utility methods for curve sampling (`SampleCurve`), dictionary management (`Dictionary_list`), and constants for Voicevox expressions and parameters [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:161-180](). It also defines data structures like `VoicevoxNote`, `Phonemes`, `VoicevoxSynthParams`, `VoicevoxQueryNotes`, and `VoicevoxQueryParams` for communication with the Voicevox engine [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:23-76]().
- **F0Smoother**: A utility used to process pitch curves to prevent artifacts during synthesis [ThirdParty/F0Smoother.cs:1-20]().
- **VoicevoxSinger**: Loads `VoicevoxConfig` and manages subbanks based on Voicevox styles. It also handles loading phonemes from `VoicevoxUtils.phoneme_List` [OpenUtau.Core/Voicevox/VoicevoxSinger.cs:64-96]().
- **VoicevoxConfig**: Loads engine manifests and singer styles via `/engine_manifest` and `/singers` endpoints. It also handles creating `character.yaml` files for discovered Voicevox singers [OpenUtau.Core/Voicevox/VoicevoxConfig.cs:18-93]().
- **VoicevoxPhonemizer** and **SimpleVoicevoxPhonemizer**: These phonemizers convert OpenUtau notes into `VoicevoxNote` objects and then into `VoicevoxQueryMain` for the Voicevox engine. They use `VoicevoxUtils.dic` for lyric-to-phoneme conversion [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs:21-84](), [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs:22-38]().

### Data Structures
- **VoicevoxSynthParams**: Encapsulates `f0`, `volume`, and `phonemes` (with `frame_length`) for the `/frame_synthesis` endpoint [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:41-59]().
- **VoicevoxConfig**: Loads engine manifests and singer styles via `/engine_manifest` and `/singers` endpoints [OpenUtau.Core/Voicevox/VoicevoxConfig.cs:18-59]().

### Voicevox System Integration
Title: Voicevox Engine Integration
```mermaid
graph TD
    subgraph "OpenUtau Process"
        "VoicevoxRenderer" -- "1. PhraseToVoicevoxSynthParams()" --> "vsParams[VoicevoxSynthParams]"
        "vsParams" -- "2. JsonConvert.SerializeObject()" --> "JSONBody"
        "JSONBody" -- "3. SendRequest()" --> "VoicevoxClient"
    end
    subgraph "External Process"
        "VoicevoxClient" -- "4. HTTP POST /frame_synthesis" --> "VoicevoxEngine"
        "VoicevoxEngine" -- "5. Audio Data (WAV)" --> "VoicevoxClient"
    end
    "VoicevoxClient" -- "6. bytes[]" --> "VoicevoxRenderer"
```
Sources: [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:78-121](), [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:41-59]()

## VocalShaper Utilities

VocalShaper provides shared DSP utilities used primarily by the Vogen and Worldline renderers.

- **VSVocoder**: A high-level wrapper for vocoding operations, integrating WORLD-based synthesis [OpenUtau.Core/VocalShaper/VSVocoder.cs:1-20]().
- **World**: P/Invoke wrappers or C# implementations of the WORLD vocoder algorithms (Dio, Harvest, StoneMask, D4C) [OpenUtau.Core/VocalShaper/World.cs:1-30]().
- **VSMath**: Provides optimized mathematical functions for signal processing, including FFT and complex number operations [OpenUtau.Core/VocalShaper/VSMath.cs:1-15, OpenUtau.Core/VocalShaper/Complex.cs:1-10]().

Sources: [OpenUtau.Core/VocalShaper/VSVocoder.cs:1-38](), [OpenUtau.Core/VocalShaper/World.cs:1-40]()

---

# Page: Audio Output & Signal Chain

# Audio Output & Signal Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [OpenUtau.Core/Audio/MiniAudioOutput.cs](OpenUtau.Core/Audio/MiniAudioOutput.cs)
- [OpenUtau.Core/SignalChain/Effects/BiquadEQ.cs](OpenUtau.Core/SignalChain/Effects/BiquadEQ.cs)
- [OpenUtau.Core/SignalChain/Effects/Freeverb.cs](OpenUtau.Core/SignalChain/Effects/Freeverb.cs)
- [OpenUtau.Core/SignalChain/Effects/FxPresets.cs](OpenUtau.Core/SignalChain/Effects/FxPresets.cs)
- [OpenUtau.Core/SignalChain/Effects/IEffect.cs](OpenUtau.Core/SignalChain/Effects/IEffect.cs)
- [OpenUtau.Core/SignalChain/Effects/SimpleCompressor.cs](OpenUtau.Core/SignalChain/Effects/SimpleCompressor.cs)
- [OpenUtau.Core/SignalChain/Fader.cs](OpenUtau.Core/SignalChain/Fader.cs)
- [OpenUtau.Core/SignalChain/MasterAdapter.cs](OpenUtau.Core/SignalChain/MasterAdapter.cs)
- [OpenUtau.Core/SignalChain/MixFxSource.cs](OpenUtau.Core/SignalChain/MixFxSource.cs)
- [OpenUtau.Core/SignalChain/WaveSource.cs](OpenUtau.Core/SignalChain/WaveSource.cs)
- [OpenUtau.Core/Ustx/UMixFx.cs](OpenUtau.Core/Ustx/UMixFx.cs)
- [OpenUtau.Core/Util/MusicMath.cs](OpenUtau.Core/Util/MusicMath.cs)
- [OpenUtau.Test/Core/SignalChain/WaveSourceTest.cs](OpenUtau.Test/Core/SignalChain/WaveSourceTest.cs)
- [OpenUtau/NAudioOutput.cs](OpenUtau/NAudioOutput.cs)

</details>



The audio output system in OpenUtau is responsible for the final stage of the playback pipeline, converting processed digital signals into audible sound through various hardware backends. The system utilizes a modular signal chain that handles mixing, volume/pan automation, and real-time effects processing.

## IAudioOutput & Hardware Backends

OpenUtau abstracts audio hardware interaction through the `IAudioOutput` interface [OpenUtau.Core/Audio/IAudioOutput.cs](). This allows the application to switch between different audio drivers based on the operating system and user preference.

The initialization logic in `SplashWindow.InitAudio` determines which backend to use at startup [OpenUtau/Views/SplashWindow.axaml.cs:62-78]().

### MiniAudioOutput
`MiniAudioOutput` is the primary cross-platform audio backend. It uses P/Invoke to interface with a native C++ wrapper (`worldline`) around the `miniaudio` library [OpenUtau.Core/Audio/MiniAudioOutput.cs:10-25]().

*   **Platform Support**: Windows, macOS, and Linux.
*   **Implementation**: It implements a high-performance data callback `DataCallback` [OpenUtau.Core/Audio/MiniAudioOutput.cs:130-147]() which pulls samples from the `sampleProvider` and copies them to the native buffer using `Marshal.Copy`.
*   **Device Enumeration**: Uses `ou_get_audio_device_infos` to populate a list of `AudioOutputDevice` objects [OpenUtau.Core/Audio/MiniAudioOutput.cs:60-92]().

### NAudioOutput
`NAudioOutput` is a Windows-specific backend leveraging the NAudio library. It provides integration with standard Windows audio APIs [OpenUtau/NAudioOutput.cs:18-30]().

*   **Backends**: Supports `WaveOutEvent` for legacy compatibility and `WasapiOut` for low-latency system default output [OpenUtau/NAudioOutput.cs:74-101]().
*   **Notifications**: Implements `DefaultDeviceNotificationClient` to detect hardware changes (e.g., unplugging a USB headset) and automatically stop playback to prevent crashes [OpenUtau/NAudioOutput.cs:28-35]().

### Audio Architecture Bridge
The following diagram illustrates how high-level playback commands translate into hardware-specific calls.

**Diagram: Audio Output Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PB["Playback Control"]
        HW["Hardware Backend"]
        DEV["Audio Device"]
    end

    subgraph "Code Entity Space"
        PM["PlaybackManager"]
        IAO["IAudioOutput (Interface)"]
        MAO["MiniAudioOutput (Cross-platform)"]
        NAO["NAudioOutput (Windows)"]
        WLO["ou_audio_device_start (P/Invoke)"]
        WSO["WasapiOut (NAudio)"]
    end

    PM -- "Calls Play()/Stop()" --> IAO
    IAO -- "Implemented by" --> MAO
    IAO -- "Implemented by" --> NAO
    MAO -- "Invokes" --> WLO
    NAO -- "Invokes" --> WSO
```
Sources: [OpenUtau/Views/SplashWindow.axaml.cs:62-78](), [OpenUtau.Core/Audio/MiniAudioOutput.cs:10-58](), [OpenUtau/NAudioOutput.cs:18-101]().

---

## The Signal Chain

The signal chain is a tree of `ISignalSource` components that process and mix audio before it reaches the `IAudioOutput`.

### Core Components

| Class | Role | Key Logic |
| :--- | :--- | :--- |
| `WaveSource` | Represents a single rendered audio clip. | Mixes internal `float[]` data into a buffer at a specific `offset` [OpenUtau.Core/SignalChain/WaveSource.cs:38-52](). |
| `WaveMix` | A mixer that sums multiple `ISignalSource` inputs. | Iterates through sources and calls `Mix()` on each [OpenUtau.Core/SignalChain/WaveMix.cs](). |
| `Fader` | Handles volume scaling and stereo panning. | Applies gain and uses `MusicMath.PanToChannelVolumes` for panning [OpenUtau.Core/SignalChain/Fader.cs:33-51](). |
| `MasterAdapter` | Adapts `ISignalSource` to NAudio's `ISampleProvider`. | Provides the `Read` method required by the audio output backends [OpenUtau.Core/SignalChain/MasterAdapter.cs:18-33](). |

### Data Flow
The `MasterAdapter` acts as the root of the chain. When the audio driver requests samples via `Read`, the request propagates down the chain:
1.  `MasterAdapter` calls `Mix` on the global `WaveMix` [OpenUtau.Core/SignalChain/MasterAdapter.cs:26]().
2.  `WaveMix` calls `Mix` on each `Fader` (representing a track) [OpenUtau.Core/SignalChain/WaveMix.cs:26]().
3.  `Fader` calls `Mix` on its underlying source (usually a `MixFxSource` or `WaveSource`) [OpenUtau.Core/SignalChain/Fader.cs:41]().

**Diagram: Signal Chain Hierarchy**
```mermaid
graph RL
    MA["MasterAdapter (ISampleProvider)"]
    WM["WaveMix (Global Mixer)"]
    F1["Fader (Track 1)"]
    F2["Fader (Track 2)"]
    MFX["MixFxSource (Effects)"]
    WS1["WaveSource (Rendered Part)"]
    WS2["WaveSource (Rendered Part)"]

    MA -- "Pulls from" --> WM
    WM -- "Sums" --> F1
    WM -- "Sums" --> F2
    F1 -- "Processes" --> MFX
    MFX -- "Processes" --> WS1
    F2 -- "Processes" --> WS2
```
Sources: [OpenUtau.Core/SignalChain/MasterAdapter.cs:18-33](), [OpenUtau.Core/SignalChain/Fader.cs:33-51](), [OpenUtau.Core/SignalChain/WaveSource.cs:38-52]().

---

## MixFx Effects System

OpenUtau includes a real-time effects system called **MixFx**, which allows applying DSP plugins to tracks.

### MixFxSource
The `MixFxSource` class wraps an `ISignalSource` and a list of `IEffect` implementations. It calls `Mix` on the source first, then iterates through the effects to modify the buffer in-place [OpenUtau.Core/SignalChain/MixFxSource.cs:26-30]().

### Supported Effects
All effects implement the `IEffect` interface [OpenUtau.Core/SignalChain/Effects/IEffect.cs:7]().

*   **BiquadEQ**: A multi-purpose equalizer supporting LowPass, HighPass, BandPass, and Peaking filters [OpenUtau.Core/SignalChain/Effects/BiquadEQ.cs]().
*   **SimpleCompressor**: A standard dynamic range compressor with Threshold, Ratio, Attack, and Release parameters [OpenUtau.Core/SignalChain/Effects/SimpleCompressor.cs:35]().
*   **Freeverb**: A Schroeder reverberator implementation for spatial effects [OpenUtau.Core/SignalChain/Effects/Freeverb.cs]().

### FxPresets & UMixFx
Effects are persisted in the `USTX` project file using the `UMixFx` data model [OpenUtau.Core/Ustx/UMixFx.cs](). The `FxPresets` class provides default configurations for common mixing tasks [OpenUtau.Core/SignalChain/Effects/FxPresets.cs]().

**Diagram: MixFx Data and Logic Mapping**
```mermaid
graph LR
    subgraph "Data Model (USTX)"
        UMFX["UMixFx"]
    end

    subgraph "DSP Logic"
        MFXS["MixFxSource"]
        IE["IEffect (Interface)"]
        BEQ["BiquadEQ"]
        SCP["SimpleCompressor"]
        FVB["Freeverb"]
    end

    UMFX -- "Configures" --> MFXS
    MFXS -- "Owns List of" --> IE
    IE <|-- BEQ
    IE <|-- SCP
    IE <|-- FVB
```
Sources: [OpenUtau.Core/SignalChain/MixFxSource.cs](), [OpenUtau.Core/Ustx/UMixFx.cs](), [OpenUtau.Core/SignalChain/Effects/BiquadEQ.cs](), [OpenUtau.Core/SignalChain/Effects/SimpleCompressor.cs](), [OpenUtau.Core/SignalChain/Effects/Freeverb.cs](), [OpenUtau.Core/SignalChain/Effects/FxPresets.cs]().

---

# Page: Phonemizer System

# Phonemizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Api/G2pDictionary.cs](OpenUtau.Core/Api/G2pDictionary.cs)
- [OpenUtau.Core/Api/G2pDictionaryData.cs](OpenUtau.Core/Api/G2pDictionaryData.cs)
- [OpenUtau.Core/Api/G2pFallbacks.cs](OpenUtau.Core/Api/G2pFallbacks.cs)
- [OpenUtau.Core/Api/G2pPack.cs](OpenUtau.Core/Api/G2pPack.cs)
- [OpenUtau.Core/Api/G2pRemapper.cs](OpenUtau.Core/Api/G2pRemapper.cs)
- [OpenUtau.Core/Api/IG2p.cs](OpenUtau.Core/Api/IG2p.cs)
- [OpenUtau.Core/Api/Phonemizer.cs](OpenUtau.Core/Api/Phonemizer.cs)
- [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs](OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs)

</details>



The **Phonemizer System** is the subsystem responsible for converting user-input lyrics (graphemes) into a sequence of phonemes (aliases) that exist within a specific voicebank's `oto.ini`. It bridges the gap between natural language text and the specific recording style (CV, VCV, CVVC, etc.) of a singer.

### System Architecture

The system is built on a plugin architecture where language-specific logic is encapsulated in classes inheriting from the `Phonemizer` base class. These plugins are discovered at runtime and executed asynchronously to provide real-time phonetic feedback in the UI.

Phonemizers often utilize the **G2P (Grapheme-to-Phoneme)** framework to translate words into phonetic symbols before mapping those symbols to the available samples in a voicebank.

#### Code Entity Map: Phonemizer Pipeline
This diagram shows how the system transitions from the user's `UNote` data to the final `Phoneme` results used by the renderer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UNote.lyric"] -- "e.g., 'hello'" --> B["Phonemizer.Process()"]
        H["UNote.phoneticHint"] -- "e.g., '[h eh l ow]'" --> B
    end

    subgraph "Code Entity Space"
        B --> C["IG2p.Query()"]
        C --> D["G2pDictionary / G2pPack"]
        D -- "Phonetic Symbols" --> E["Phonemizer Logic"]
        E --> F["USinger.TryGetMappedOto()"]
        F -- "Oto Alias" --> G["Phonemizer.Result"]
    end

    subgraph "Output Space"
        G -- "Phoneme Array" --> I["UPhoneme"]
    end
```
Sources: [OpenUtau.Core/Api/Phonemizer.cs:33-182](), [OpenUtau.Core/Api/IG2p.cs:2-20](), [OpenUtau.Core/Api/G2pPack.cs:11-85]()

---

### Core Components

#### Phonemizer Base Class
The `Phonemizer` abstract class [OpenUtau.Core/Api/Phonemizer.cs:33-182]() is the primary interface for all phoneme-generation logic. 
- **`Process`**: The core method that takes an array of `Note` structs and returns a `Result` containing timed `Phoneme` objects [OpenUtau.Core/Api/Phonemizer.cs:182-182]().
- **`SetSinger`**: Updates the phonemizer when the user changes the track's singer, allowing the plugin to load singer-specific resources [OpenUtau.Core/Api/Phonemizer.cs:171-171]().
- **`PhonemizerAttribute`**: Used for plugin discovery. It defines the name, tag (e.g., "EN ARPA"), and language [OpenUtau.Core/Api/Phonemizer.cs:12-28]().

#### G2P Framework
The G2P (Grapheme-to-Phoneme) subsystem provides tools for converting text to phonetic symbols.
- **`IG2p`**: The interface for all G2P providers [OpenUtau.Core/Api/IG2p.cs:2-22]().
- **`G2pDictionary`**: A trie-based dictionary loader for YAML-formatted phonetic maps [OpenUtau.Core/Api/G2pDictionary.cs:7-153](). It can be built using `G2pDictionary.NewBuilder()` [OpenUtau.Core/Api/G2pDictionary.cs:150-152]() and loaded from `G2pDictionaryData` [OpenUtau.Core/Api/G2pDictionary.cs:131-143]().
- **`G2pPack`**: An ONNX-powered neural G2P implementation for predicting pronunciations of unknown words [OpenUtau.Core/Api/G2pPack.cs:11-135](). It uses an `InferenceSession` [OpenUtau.Core/Api/G2pPack.cs:17-17]() for ONNX model execution and a `PredCache` [OpenUtau.Core/Api/G2pPack.cs:18-18]() for caching predictions.
- **`G2pRemapper`**: Allows remapping phonemes from one G2P system to another, useful for adapting existing G2P models to different phoneme sets [OpenUtau.Core/Api/G2pRemapper.cs:5-52]().
- **`G2pFallbacks`**: A wrapper that chains multiple G2P providers (e.g., checking a user dictionary before falling back to a neural model) [OpenUtau.Core/Api/G2pFallbacks.cs:3-56]().

For details on implementing custom logic or using the G2P framework, see [Phonemizer API & G2P Framework](#6.1).

---

### Implementation Categories

Phonemizers are categorized by the languages and recording styles they support.

| Category | Key Implementations | Description |
| :--- | :--- | :--- |
| **English** | `ArpasingPhonemizer`, `EnglishVCCVPhonemizer` | Supports Arpasing, VCCV, and X-SAMPA styles. See [English Phonemizers](#6.2). |
| **Japanese** | `JapaneseVCVPhonemizer`, `JapaneseCVVCPhonemizer` | Handles VCV, CVVC, and Presamp configurations. See [Japanese Phonemizers](#6.3). |
| **Korean** | `KoreanCVCPhonemizer`, `KoreanVCVPhonemizer` | Manages Jamo decomposition and Korean rules. See [Korean Phonemizers](#6.4). |
| **Chinese** | `ChineseCVVCPhonemizer`, `ChineseCVVPhonemizer` | Supports Pinyin-based CVVC and CVV (October) styles. See [Chinese & Cantonese Phonemizers](#6.5). |
| **Other** | `SpanishVCCVPhonemizer`, `RussianCVCPhonemizer` | Covers Romance, Slavic, and other language families. See [Other Language Phonemizers](#6.6). |

#### Code Entity Map: Implementation Hierarchy
This diagram illustrates how specific phonemizers inherit from base classes to reuse phonetic logic.

```mermaid
classDiagram
    class Phonemizer {
        <<abstract>>
        +Process()
        +SetSinger()
    }
    class MonophonePhonemizer {
        <<abstract>>
    }
    class LatinDiphonePhonemizer {
        <<abstract>>
    }
    class ArpasingPhonemizer {
        +LoadG2p()
    }
    class ChineseCVVCPhonemizer {
        +Process()
    }
    class DefaultPhonemizer {
        +Process()
    }

    Phonemizer <|-- MonophonePhonemizer
    Phonemizer <|-- ChineseCVVCPhonemizer
    Phonemizer <|-- DefaultPhonemizer
    MonophonePhonemizer <|-- LatinDiphonePhonemizer
    LatinDiphonePhonemizer <|-- ArpasingPhonemizer
```
Sources: [OpenUtau.Core/Api/Phonemizer.cs:33](), [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs:18](), [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:13](), [OpenUtau.Core/DefaultPhonemizer.cs:10]()

---

### Language Specifics

*   **[Phonemizer API & G2P Framework](#6.1)**: Deep dive into the `Phonemizer` base class, the `SyllableBasedPhonemizer` pipeline, and the G2P API including dictionary and ONNX model handling.
*   **[English Phonemizers](#6.2)**: Details on Arpasing, VCCV, and X-SAMPA (Delta) implementations for English.
*   **[Japanese Phonemizers](#6.3)**: Overview of Japanese VCV, CVVC, and the `presamp.ini` integration system.
*   **[Korean Phonemizers](#6.4)**: Explanation of Jamo processing and Korean-specific phoneme structures.
*   **[Chinese & Cantonese Phonemizers](#6.5)**: Details on Mandarin Pinyin (CVVC/CVV) and Cantonese Jyutping systems.
*   **[Other Language Phonemizers](#6.6)**: Documentation for Spanish, French, German, Russian, Vietnamese, and more.

Sources: [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:12](), [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs:15](), [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs:17]()

---

# Page: Phonemizer API & G2P Framework

# Phonemizer API & G2P Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Api/G2pDictionary.cs](OpenUtau.Core/Api/G2pDictionary.cs)
- [OpenUtau.Core/Api/G2pDictionaryData.cs](OpenUtau.Core/Api/G2pDictionaryData.cs)
- [OpenUtau.Core/Api/G2pFallbacks.cs](OpenUtau.Core/Api/G2pFallbacks.cs)
- [OpenUtau.Core/Api/G2pPack.cs](OpenUtau.Core/Api/G2pPack.cs)
- [OpenUtau.Core/Api/G2pRemapper.cs](OpenUtau.Core/Api/G2pRemapper.cs)
- [OpenUtau.Core/Api/IG2p.cs](OpenUtau.Core/Api/IG2p.cs)
- [OpenUtau.Core/Api/Phonemizer.cs](OpenUtau.Core/Api/Phonemizer.cs)
- [OpenUtau.Core/Api/PhonemizerRunner.cs](OpenUtau.Core/Api/PhonemizerRunner.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs](OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs](OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerRhythmizerPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerRhythmizerPhonemizer.cs)
- [OpenUtau.Core/Enunu/EnunuKoreanPhonemizer.cs](OpenUtau.Core/Enunu/EnunuKoreanPhonemizer.cs)
- [OpenUtau.Core/MachineLearningPhonemizer.cs](OpenUtau.Core/MachineLearningPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs](OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs](OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs](OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs](OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs)
- [py/.gitignore](py/.gitignore)
- [py/README.md](py/README.md)
- [py/g2p/dataset.py](py/g2p/dataset.py)
- [py/g2p/en_us/cfg.yaml](py/g2p/en_us/cfg.yaml)
- [py/g2p/en_us/phones.txt](py/g2p/en_us/phones.txt)
- [py/g2p/model.py](py/g2p/model.py)
- [py/g2p/requirements.txt](py/g2p/requirements.txt)
- [py/g2p/train.py](py/g2p/train.py)
- [py/g2p/trainer.py](py/g2p/trainer.py)

</details>



This page details the Phonemizer API and the Grapheme-to-Phoneme (G2P) framework within OpenUtau. It covers the base classes for phonemizer development, the plugin discovery mechanism, asynchronous execution, and the G2P system used for converting text to phonetic symbols, including the training pipeline for ONNX G2P models.

## Phonemizer Architecture

The core of the system is the `Phonemizer` base class. Every phonemizer implementation must inherit from this class and implement its processing logic.

### Key Components

| Component | Role | File |
| :--- | :--- | :--- |
| `Phonemizer` | Abstract base class defining the `Process` method and singer/timing setup. | [OpenUtau.Core/Api/Phonemizer.cs:33-33]() |
| `PhonemizerAttribute` | Metadata attribute used for plugin discovery (Name, Tag, Author, Language). | [OpenUtau.Core/Api/Phonemizer.cs:12-28]() |
| `PhonemizerRunner` | Orchestrates async phonemization tasks and updates the `UVoicePart`. | [OpenUtau.Api/PhonemizerRunner.cs:30-30]() |
| `SyllableBasedPhonemizer` | A high-level base class for CVVC, VCV, and CVC styles using a syllable pipeline. | [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:34-34]() |

### Data Flow: Lyric to Phonemes

The `PhonemizerRunner` manages a background loop that takes `PhonemizerRequest` objects and produces `PhonemizerResponse` updates for the UI and Renderer.

**Phonemization Sequence Diagram**

```mermaid
sequenceDiagram
    participant DM as DocManager
    participant PR as PhonemizerRunner
    participant P as Phonemizer (Plugin)
    participant S as USinger

    DM->>PR: Push(PhonemizerRequest)
    PR->>P: SetSinger(singer)
    PR->>P: SetTiming(timeAxis)
    PR->>P: SetUp(notes, project, track)
    loop For each Note Group
        PR->>P: Process(notes, prev, next, ...)
        P->>S: TryGetMappedOto(alias, tone, color, ...)
        S-->>P: Resolved Alias
        P-->>PR: Result (Phoneme[])
    end
    PR->>DM: ExecuteCmd(PhonemizedNotification)
```
Sources: [OpenUtau.Api/PhonemizerRunner.cs:50-87](), [OpenUtau.Core/Api/Phonemizer.cs:182-198]()

## The Phonemizer API

### `Phonemizer` Base Class

The `Phonemizer` class [OpenUtau.Core/Api/Phonemizer.cs:33-33]() is the abstract base for all phonemizer implementations.

*   **`SetSinger(USinger singer)`**: This abstract method is called by OpenUtau when the user changes the singer. Phonemizers should use this to load singer-specific resources (e.g., custom dictionaries from `singer.Location`). [OpenUtau.Core/Api/Phonemizer.cs:170-171]()
*   **`SetUp(Note[][] notes, UProject project, UTrack track)`**: Called before processing a batch of notes to provide context about the project and track. [OpenUtau.Core/Api/Phonemizer.cs:182-182]()
*   **`Process(Note[] notes, Note? prev, Note? next, Note? prevNeighbour, Note? nextNeighbour, Note[] prevNeighbours)`**: The core method where phonemization logic resides. It takes an array of `Note` objects (representing a single lyric entry, potentially tied across multiple notes) and returns a `Result` containing `Phoneme` objects. [OpenUtau.Core/Api/Phonemizer.cs:153-162]()

### Input: `Note` Struct
The `Process` method receives an array of `Note` objects representing a "note group" (e.g., a lyric split across multiple tied notes).
*   **`lyric`**: The text of the note, excluding any phonetic hints in brackets. [OpenUtau.Core/Api/Phonemizer.cs:43-43]()
*   **`phoneticHint`**: An optional phonetic override provided by the user in brackets (e.g., `read[r iy d]`). [OpenUtau.Core/Api/Phonemizer.cs:50-50]()
*   **`tone`**: The MIDI tone number of the note (C4 = 60). [OpenUtau.Core/Api/Phonemizer.cs:55-55]()
*   **`position`**: The start position of the note in ticks. [OpenUtau.Core/Api/Phonemizer.cs:61-61]()
*   **`duration`**: The duration of the note in ticks. [OpenUtau.Core/Api/Phonemizer.cs:67-67]()
*   **`phonemeAttributes`**: User-specified overrides for consonant stretch, tone shift, and voice color. [OpenUtau.Core/Api/Phonemizer.cs:72-72]()

### Output: `Result` and `Phoneme`
The phonemizer returns a `Result` containing an array of `Phoneme` objects [OpenUtau.Core/Api/Phonemizer.cs:145-150]().
*   **`index`**: Optional. A number to manage phonemes within a note. [OpenUtau.Core/Api/Phonemizer.cs:113-113]()
*   **`phoneme`**: The phoneme name, which should match an OTO alias. OpenUtau handles tone-mapping afterwards. [OpenUtau.Core/Api/Phonemizer.cs:121-121]()
*   **`position`**: The start position of the phoneme relative to the note's start, measured in ticks. [OpenUtau.Core/Api/Phonemizer.cs:127-127]()
*   **`error`**: An optional `Exception` if the phonemizer encountered an error for this phoneme. [OpenUtau.Core/Api/Phonemizer.cs:133-133]()
*   **`expressions`**: Suggested attributes for the phoneme, which can be overwritten by user settings. [OpenUtau.Core/Api/Phonemizer.cs:138-138]()

### `PhonemizerAttribute` for Discovery
Phonemizers are discovered at runtime using the `[Phonemizer]` attribute [OpenUtau.Core/Api/Phonemizer.cs:12-28](). This attribute provides metadata like `Name`, `Tag` (e.g., "EN ARPA"), `Author`, and `Language` (IETF language code).

## `SyllableBasedPhonemizer` Pipeline

The `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:34-34]() is a convenience base class designed to simplify the creation of phonemizers for recording styles like VCV, VCCV, and CVC. It handles common tasks such as dictionary lookups, phoneme alignment, syllable extension, and transition length calculation.

### Internal Structures
1.  **`Syllable`**: Represents a segment of a note, typically structured as `[prevV] [C..] [V]`. It includes properties to identify the type of syllable (e.g., `IsStartingV`, `IsVV`, `IsStartingCV`, `IsVCV`). [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:39-109]()
2.  **`Ending`**: Represents the trailing phonemes of a phrase, structured as `[prevV] [C..] [tail]`. It handles cases like `V -` or `VC -`. [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:111-151]()

### Logic Flow
The `SyllableBasedPhonemizer` overrides the `Process` method [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:153-153]() to implement a pipeline:
1.  It first checks for forced aliases or dictionary loading status.
2.  It calls `MakeSyllables` to break down the notes into `Syllable` objects.
3.  It then iterates through these `Syllable` objects, calling the abstract method `ProcessSyllable(Syllable syllable)` [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:169-172]() to generate phonemes for each.
4.  Finally, it calls `ProcessEnding(Ending ending)` [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:175-175]() to handle any trailing phonemes.

Subclasses like `RussianCVCPhonemizer` [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs:9-9]() and `PolishCVCPhonemizer` [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs:13-13]() implement these `ProcessSyllable` and `ProcessEnding` methods to define their specific phonemization rules.

## G2P (Grapheme-to-Phoneme) Framework

The G2P framework is crucial for converting written lyrics (graphemes) into phonetic symbols (phonemes), especially for languages with complex orthography.

### Core G2P Classes

| Class | Purpose | File |
| :--- | :--- | :--- |
| `IG2p` | Interface defining methods for querying phonemes, checking symbol validity, and identifying vowels/glides. | [OpenUtau.Core/Api/IG2p.cs:5-5]() |
| `G2pDictionary` | Implements `IG2p` by loading phonetic mappings from YAML or text files (e.g., `arpasing.yaml`). It uses a trie data structure for efficient lookups. | [OpenUtau.Core/Api/G2pDictionary.cs:11-11]() |
| `G2pDictionary.Builder` | A builder class for constructing `G2pDictionary` instances, allowing symbols and entries to be added programmatically or loaded from `G2pDictionaryData`. | [OpenUtau.Core/Api/G2pDictionary.cs:62-152]()
| `G2pDictionaryData` | A data class used for deserializing G2P dictionary YAML files, containing `symbols` and `entries`. | [OpenUtau.Core/Api/G2pDictionaryData.cs:5-5]()
| `G2pPack` | A base class for bundled G2P resources, often loading from a `.zip` in `Resources.resx`. | [OpenUtau.Core/Api/G2pPack.cs:10-10]() |
| `G2pFallbacks` | Implements `IG2p` by chaining multiple `IG2p` providers. It attempts to query each provider in order until a match is found. | [OpenUtau.Core/Api/G2pFallbacks.cs:8-8]() |
| `G2pRemapper` | Implements `IG2p` by wrapping another `IG2p` and applying a set of phoneme replacements. This is used in DiffSinger phonemizers to map base G2P phonemes to language-specific or model-specific phonemes. | [OpenUtau.Core/Api/G2pRemapper.cs:8-8]()

### Code-to-Entity Mapping: G2P Resolution

```mermaid
graph TD
    subgraph "Natural Language Space"
        L["Lyric: 'hello'"]
    end

    subgraph "Code Entity Space"
        GPF["G2pFallbacks (OpenUtau.Core/Api/G2pFallbacks.cs)"]
        GDU["G2pDictionary (User-defined, e.g., in singer folder)"]
        GDS["G2pDictionary (Singer-specific, e.g., arpasing.yaml)"]
        GB["ArpabetG2p (Built-in, OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs)"]
        RES["Resources.resx"]
        P["Phonemes: [HH, AH, L, OW]"]
    end

    L --> GPF
    GPF --> GDU
    GDU -- "Not Found" --> GDS
    GDS -- "Not Found" --> GB
    GB -- "Loads ZIP" --> RES
    GB -- "Result" --> P
```
Sources: [OpenUtau.Core/Api/G2pFallbacks.cs:14-25](), [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs:27-54](), [OpenUtau.Core/Api/G2pDictionary.cs:11-11]()

## Machine Learning & ONNX G2P

For advanced phonemization, particularly in neural renderers like DiffSinger, OpenUtau leverages ONNX models for G2P and duration prediction.

### `DiffSingerBasePhonemizer`
This abstract class [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs:16-16]() serves as the foundation for DiffSinger phonemizers. It manages the loading and inference of ONNX models:
*   **Linguistic Model**: An `InferenceSession` for `linguistic.onnx` [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs:88-90]() which predicts phoneme identities from text.
*   **Duration Model**: An `InferenceSession` for `dur.onnx` [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs:95-98]() which predicts the length of each phoneme in milliseconds.
*   **`SetSinger(USinger singer)`**: Overridden to load `dsconfig.yaml`, language IDs, phoneme lists, and the ONNX models from the singer's `dsdur` directory. [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs:37-104]()
*   **`LoadG2p(string rootPath, bool useLangId)`**: This method is responsible for loading the G2P dictionary for the DiffSinger phonemizer. It prioritizes `GetDictionaryName()` (e.g., `dsdict-en.yaml`) then falls back to `dsdict.yaml`. It also adds "SP" and "AP" as default vowels. [OpenUtau.Core/DiffSinger/DiffSingerBasePhonemizer.cs:106-138]()

### `DiffSingerG2pPhonemizer`
This class [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs:33-33]() extends `DiffSingerBasePhonemizer` and integrates OpenUtau's built-in G2P system.
*   It loads `G2pDictionaryData` from `dsdict.yaml` (or language-specific variants) and can apply `replacements` to phonemes. [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs:56-77]()
*   It uses `G2pRemapper` to map phonemes from a base G2P (e.g., `ArpabetG2p`) to the phoneme set expected by the DiffSinger model, potentially adding language prefixes (e.g., `en/ph`). [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerG2pPhonemizer.cs:101-118]()

### Speaker Embeddings
The `DiffSingerSpeakerEmbedManager` [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs:13-13]() handles "Voice Colors" in DiffSinger.
*   It loads speaker embedding vectors from `.emb` files within the singer's `dsdur` directory. [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs:26-33]()
*   It provides methods to retrieve speaker embeddings (`getSpeakerEmbeds`) and to map voice color curves (`VC1`, `VC2`, etc.) to speaker indices. [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs:36-138]()
*   These embeddings are then used to generate phoneme-level (`PhraseSpeakerEmbedByPhone`) or frame-level (`PhraseSpeakerEmbedByFrame`) speaker tensors for the ONNX models. [OpenUtau.Core/DiffSinger/DiffSingerSpeakerEmbedManager.cs:86-138]()

### Training Pipeline (`py/g2p`)
OpenUtau includes a Python-based training pipeline for creating new ONNX G2P models, located in the `py/g2p` directory.
*   **`py/g2p/train.py`**: The main script for initiating the training process. [py/g2p/train.py:1-1]()
*   **`py/g2p/model.py`**: Defines the neural network architecture, typically a transformer-based model, used for G2P conversion. [py/g2p/model.py:1-1]()
*   **`py/g2p/dataset.py`**: Handles the loading, preprocessing, and augmentation of phonetic datasets for training. [py/g2p/dataset.py:1-1]()
*   **`py/g2p/trainer.py`**: Contains the training loop and logic for optimizing the G2P model. [py/g2p/trainer.py:1-1]()
*   **`py/g2p/en_us/cfg.yaml`**: Example configuration file for training an English G2P model. [py/g2p/en_us/cfg.yaml:1-1]()
*   **`py/g2p/en_us/phones.txt`**: Defines the phoneme set used by the English G2P model. [py/g2p/en_us/phones.txt:1-1]()

This pipeline allows developers to train custom G2P models for various languages and integrate them into OpenUtau via the DiffSinger phonemizer framework.

## Lyric Helpers
The `LyricsHelper` system provides real-time conversion in the UI (e.g., converting Romaji to Hiragana or Hanzi to Pinyin) using the same G2P logic.
*   `ActiveLyricsHelper` singletons manage the current active helper.
*   Classes like `PinyinLyricsHelper` and `ArpabetG2pLyricsHelper` implement `ILyricsHelper`.

Sources: [OpenUtau.Core/Util/LyricsHelper.cs:9-135]()

---

# Page: English Phonemizers

# English Phonemizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/G2p/ArpabetPlusG2p.cs](OpenUtau.Core/G2p/ArpabetPlusG2p.cs)
- [OpenUtau.Core/G2p/Data/g2p-arpabet-plus.zip](OpenUtau.Core/G2p/Data/g2p-arpabet-plus.zip)
- [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs](OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs](OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs)
- [OpenUtau.Plugin.Builtin/Data/Resources.resx](OpenUtau.Plugin.Builtin/Data/Resources.resx)
- [OpenUtau.Plugin.Builtin/Data/arpasing.template.yaml](OpenUtau.Plugin.Builtin/Data/arpasing.template.yaml)
- [OpenUtau.Plugin.Builtin/Data/en-xsampa.template.yaml](OpenUtau.Plugin.Builtin/Data/en-xsampa.template.yaml)
- [OpenUtau.Plugin.Builtin/Data/en_cPv.template.yaml](OpenUtau.Plugin.Builtin/Data/en_cPv.template.yaml)
- [OpenUtau.Plugin.Builtin/Data/envccv.template.yaml](OpenUtau.Plugin.Builtin/Data/envccv.template.yaml)
- [OpenUtau.Plugin.Builtin/Data/kocv.template.yaml](OpenUtau.Plugin.Builtin/Data/kocv.template.yaml)
- [OpenUtau.Plugin.Builtin/Data/njokis.template.yaml](OpenUtau.Plugin.Builtin/Data/njokis.template.yaml)
- [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs](OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs](OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs](OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/FilipinoPhonemizer.cs](OpenUtau.Plugin.Builtin/FilipinoPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/GermanVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/GermanVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/LatinDiphonePhonemizer.cs](OpenUtau.Plugin.Builtin/LatinDiphonePhonemizer.cs)
- [OpenUtau.Plugin.Builtin/MonophonePhonemizer.cs](OpenUtau.Plugin.Builtin/MonophonePhonemizer.cs)
- [OpenUtau.Plugin.Builtin/SpanishVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/SpanishVCCVPhonemizer.cs)
- [OpenUtau.Test/Plugins/DeDiphoneTest.cs](OpenUtau.Test/Plugins/DeDiphoneTest.cs)
- [OpenUtau.Test/Plugins/DeVccvTest.cs](OpenUtau.Test/Plugins/DeVccvTest.cs)
- [OpenUtau.Test/Plugins/EnArpaTest.cs](OpenUtau.Test/Plugins/EnArpaTest.cs)
- [OpenUtau.Test/Plugins/EnToJaTest.cs](OpenUtau.Test/Plugins/EnToJaTest.cs)
- [OpenUtau.Test/Plugins/EnVCCVTest.cs](OpenUtau.Test/Plugins/EnVCCVTest.cs)
- [OpenUtau.Test/Plugins/EnXSampaTest.cs](OpenUtau.Test/Plugins/EnXSampaTest.cs)

</details>



OpenUtau provides a comprehensive suite of English phonemizers supporting various recording styles, from classic VCCV and Arpasing to modern X-SAMPA and C+V implementations. These phonemizers bridge the gap between user-entered lyrics (English words) and the specific phonetic aliases contained within a voicebank's OTO configuration.

## Core Architecture

Most English phonemizers in OpenUtau inherit from `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:24](). This base class provides a pipeline for converting notes into syllables, handling consonant clusters, and managing vowel transitions.

### Data Flow: Lyric to Phoneme
The following diagram illustrates how a lyric like "test" is transformed into voicebank-specific aliases.

**Phonemization Sequence**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Lyric: 'test'"]
    end

    subgraph "Code Entity Space"
        B["Phonemizer.GetSymbols(Note)"]
        C["G2pDictionary / ArpabetG2p"]
        D["SyllableBasedPhonemizer.Process()"]
        E["ValidateAlias() / HasOto()"]
    end

    subgraph "Voicebank Space"
        F["OTO Alias: [t e]"]
        G["OTO Alias: [e s]"]
        H["OTO Alias: [s t]"]
    end

    A --> B
    B --> C
    C -- "Phonemes: [t, eh, s, t]" --> D
    D --> E
    E -- "Lookup in Singer" --> F
    E -- "Lookup in Singer" --> G
    E -- "Lookup in Singer" --> H
```
Sources: [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:151-171](), [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:61]()

---

## English VCCV Phonemizer
The `EnglishVCCVPhonemizer` is designed for VCCV (Vowel-Consonant-Consonant-Vowel) style English voicebanks, popularized by the "Cz" method. It utilizes a YAML-based configuration for symbol mapping and fallbacks.

*   **Implementation**: Extends `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:24]().
*   **Data Files**: Uses `envccv.yaml` [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:25]().
*   **Logic**:
    *   Maps Arpabet symbols to VCCV-specific symbols (e.g., `ah` to `u`, `ae` to `@`) [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:31-37]().
    *   Handles complex consonant clusters by splitting them into CC and CV pairs.
    *   Includes specific exceptions for nasal transitions like `ing` to `1ng` [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:44-45]().
    *   The `GetSymbols` method processes the raw phonemes from G2P, handling special cases like `tr` and `dr` clusters by splitting them if direct OTOs are not found [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:151-171]().
    *   The `ProcessSyllable` method constructs phonemes based on VCCV rules, prioritizing `VCV`, `VC`, `CV`, and `V` aliases, and applying fallbacks defined in `envccv.yaml` [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:173-300]().

Sources: [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:24-72](), [OpenUtau.Plugin.Builtin/Data/envccv.template.yaml:1-108]()

---

## Arpasing+ Phonemizer
`ArpasingPlusPhonemizer` is an enhanced implementation of the Arpasing standard. Its primary focus is providing robust fallbacks for voicebanks that may be missing specific diphones or transitions.

*   **Implementation**: Extends `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:20]().
*   **Data Files**: Uses `arpasing.yaml` [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:21]().
*   **Key Features**:
    *   **Vowel Fallbacks**: Automatically maps missing vowels (e.g., `ax` to `ah`) if the primary alias is not found [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:42-46]().
    *   **Consonant Fallbacks**: Maps complex consonants like `nx` to `n` or `zh` to `sh` [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:50-54]().
    *   **Diphthong Splitting**: Splits diphthongs into their constituent vowel components for VV transitions [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:75-83]().
    *   The `GetSymbols` method handles splitting `tr`, `dr`, and `wh` clusters if direct aliases are not available [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:111-142]().
    *   The `ProcessSyllable` method implements complex Arpasing rules, including `VCV`, `VC`, `CV`, `V`, and `R` (rest) aliases, with extensive fallback logic for missing phonemes and diphthongs [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:144-600](). It also includes specific handling for `l`, `m`, `n`, `ng` consonants and their combinations with vowels [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:114-134]().

Sources: [OpenUtau.Plugin.Builtin/ArpasingPlusPhonemizer.cs:16-95](), [OpenUtau.Plugin.Builtin/Data/arpasing.template.yaml]()

---

## English X-SAMPA Phonemizer
`EnXSampaPhonemizer` supports voicebanks using the X-SAMPA phonetic alphabet, common in Delta-style and Vocaloid-style English banks.

*   **Implementation**: Extends `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:30]().
*   **Data Files**: Uses `en-xsampa.yaml` [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:31]().
*   **Compatibility Modes**:
    *   **VocaSampa**: Supports Vocaloid-style phoneme naming (e.g., `A` to `Q`, `i` to `i:`) [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:51-56]().
    *   **Canadian Raising**: Handles specific vowel shifts for North American dialects [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:68-74]().
    *   **True X-SAMPA**: Supports accurate IPA-to-X-SAMPA mappings like `r` to `r\` [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:96-102]().
    *   **Delta/MiniDelta**: Provides fallbacks for banks with fewer vowels [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:59-65](), [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:77-83]().
    *   **Salem's Reclist**: Specific mappings for voicebanks using this reclist [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:105-111]().
    *   **Dark L Vowels**: Handles `l` sounds in specific contexts [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:131-137]().
*   The `GetSymbols` method processes phonemes, handling diphthongs and specific consonant clusters like `tr`, `dr`, `wh`, and `th` [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:149-180]().
*   The `ProcessSyllable` method constructs phonemes using `VCV`, `VC`, `CV`, and `V` patterns, applying various fallbacks and compatibility modes based on the voicebank's available aliases [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:182-600]().

Sources: [OpenUtau.Plugin.Builtin/EnXSampaPhonemizer.cs:29-102](), [OpenUtau.Plugin.Builtin/Data/en-xsampa.template.yaml:1-178]()

---

## English C+V Phonemizer
The `EnglishCpVPhonemizer` is a specialized implementation for C+V (Consonant + Vowel) recording styles. It introduces "Group Keywords" for flexible rule matching.

*   **Implementation**: Extends `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:19]().
*   **Data Files**: Uses `en-cPv.yaml` [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:20]().
*   **Group Matching**: Allows rules to be defined for broad categories such as `affricate`, `fricative`, `nasal`, or `stop` [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:39-67]().
*   **Symbol Mapping**: Uses TIMIT symbols and provides mappings for common phonetic variations [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:90-95]().
*   The `GetSymbols` method handles splitting `tr`, `dr`, and `wh` clusters, similar to `ArpasingPlusPhonemizer` [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:115-122]().
*   The `ProcessSyllable` method constructs phonemes using `VCV`, `VC`, `CV`, and `V` patterns, with specific handling for diphthongs and consonant clusters, applying fallbacks for missing phonemes [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:124-600]().

Sources: [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:16-105](), [OpenUtau.Plugin.Builtin/Data/en_cPv.template.yaml]()

---

## ArpasingPhonemizer
The `ArpasingPhonemizer` is a basic implementation for Arpasing voicebanks. It provides core Arpasing phonemization logic without the extensive fallbacks and compatibility modes found in `ArpasingPlusPhonemizer`.

*   **Implementation**: Extends `SyllableBasedPhonemizer`.
*   **Vowels and Consonants**: Defines a standard set of Arpabet vowels and consonants.
*   **G2P**: Uses `ArpabetG2p` for phonetic conversion [OpenUtau.Core/G2p/ArpabetPlusG2p.cs]().
*   **Phoneme Processing**: Focuses on generating `VCV`, `VC`, `CV`, and `V` aliases based on the Arpabet phonemes.

Sources: [OpenUtau.Core/G2p/ArpabetPlusG2p.cs]()

---

## LatinDiphonePhonemizer
The `LatinDiphonePhonemizer` is a general-purpose phonemizer for languages using the Latin alphabet, often used as a fallback or for simple diphones.

*   **Implementation**: Extends `SyllableBasedPhonemizer`.
*   **Vowels and Consonants**: Defines a basic set of Latin vowels and consonants.
*   **G2P**: Uses `G2pDictionary` and `G2pFallbacks` to load dictionaries from `latin.yaml` and `cmudict.txt`.
*   **Phoneme Processing**: Generates `VCV`, `VC`, `CV`, and `V` aliases.

Sources: [OpenUtau.Plugin.Builtin/LatinDiphonePhonemizer.cs]()

---

## MonophonePhonemizer
The `MonophonePhonemizer` is a very basic phonemizer that attempts to create monophone (single phoneme) aliases. It's often used for simple voicebanks or as a base for more complex phonemizers.

*   **Implementation**: Extends `SyllableBasedPhonemizer`.
*   **Vowels and Consonants**: Defines a minimal set of vowels and consonants.
*   **G2P**: Uses `G2pDictionary` and `G2pFallbacks` to load dictionaries from `monophone.yaml` and `cmudict.txt`.
*   **Phoneme Processing**: Primarily generates `V` and `C` aliases.

Sources: [OpenUtau.Plugin.Builtin/MonophonePhonemizer.cs]()

---

## PhonemeBasedPhonemizer
The `PhonemeBasedPhonemizer` is a flexible phonemizer that allows for custom phoneme sets and rules defined in a YAML file. It's a generic base for many language-specific phonemizers.

*   **Implementation**: Extends `SyllableBasedPhonemizer`.
*   **Customizable**: Vowels, consonants, and rules are loaded from a YAML file (e.g., `phonemebased.yaml`).
*   **G2P**: Uses `G2pDictionary` and `G2pFallbacks` to load dictionaries from the YAML file and `cmudict.txt`.
*   **Phoneme Processing**: Generates `VCV`, `VC`, `CV`, and `V` aliases based on the loaded rules.

Sources: [OpenUtau.Plugin.Builtin/PhonemeBasedPhonemizer.cs]()

---

## EN to JA Cross-Language Bridge
The `ENtoJAPhonemizer` allows English lyrics to be sung by Japanese voicebanks by mapping Arpabet phonemes to Japanese kana-based aliases.

**Cross-Language Mapping Logic**
```mermaid
graph LR
    subgraph "English Input"
        A["'tea' (T IY)"]
    end

    subgraph "ENtoJAPhonemizer Mapping"
        B["T -> t"]
        C["IY -> i"]
        D["Combined: 'ti'"]
    end

    subgraph "Japanese OTO Lookup"
        E["AltCv: 'ti' -> 'teli'"]
        F["ExtraCv: 'teli' -> ['te', 'i']"]
        G["Final Aliases: 'て', 'い'"]
    end

    A --> B & C
    B & C --> D
    D --> E
    E --> F
    F --> G
```

*   **Implementation**: Extends `SyllableBasedPhonemizer` [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:10]().
*   **Vowels and Consonants**: Defines English vowels and consonants, which are then mapped to Japanese equivalents [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:12-15]().
*   **Dictionary Replacements**: Uses `dictionaryPhonemesReplacement` to map Arpabet phonemes to a simplified set for Japanese conversion [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:18-59]().
*   **G2P**: Uses `ArpabetG2p` as the base dictionary [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:61]().
*   **Solo Consonants**: Maps trailing consonants to Japanese equivalents (e.g., `k` to `く`, `n` to `ん`) [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:103-138]().
*   **Special Clusters**: Handles English sounds not present in standard Japanese, such as `kye` or `she`, by splitting them into multi-kana sequences using `ExtraCv` [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:172-200]().
*   **Conditional Aliases**: Uses `ConditionalAlt` for context-dependent mappings (e.g., `ulo` to `wo`) [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:162-170]().
*   **Testing**: The `EnToJaTest` class provides various test cases for basic phonemizing, multipitch, voice color, syllable extension, special clusters, and conditional aliases [OpenUtau.Test/Plugins/EnToJaTest.cs:10-182]().

Sources: [OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:9-200](), [OpenUtau.Test/Plugins/EnToJaTest.cs:118-127]()

---

## Resource Management
Phonemizers utilize embedded YAML templates for default configurations. These are managed via the `Resources` class and exported to the user's plugin directory upon first use.

| Phonemizer | Template Resource | Default Version |
| :--- | :--- | :--- |
| English VCCV | `envccv_template` [OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs:108-111]() | 1.2 [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:27]() |
| Arpasing+ | `arpasing_template` [OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs:66-71]() | N/A |
| X-SAMPA | `en_xsampa_template` [OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs:96-101]() | N/A |
| C+V | `en_cPv_template` [OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs:87-92]() | 1.1 [OpenUtau.Plugin.Builtin/EnglishCpVPhonemizer.cs:22]() |

Sources: [OpenUtau.Plugin.Builtin/Data/Resources.Designer.cs:66-111](), [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:25-27]()

---

# Page: Japanese Phonemizers

# Japanese Phonemizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/BaseChinesePhonemizer.cs](OpenUtau.Core/BaseChinesePhonemizer.cs)
- [OpenUtau.Core/Classic/Ini.cs](OpenUtau.Core/Classic/Ini.cs)
- [OpenUtau.Core/Classic/Presamp.cs](OpenUtau.Core/Classic/Presamp.cs)
- [OpenUtau.Core/DefaultPhonemizer.cs](OpenUtau.Core/DefaultPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerChinesePhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerChinesePhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerEnglishPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerEnglishPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerGermanPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerGermanPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerJapanesePhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerJapanesePhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerJyutpingPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerJyutpingPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerKoreanG2PPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerKoreanG2PPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerPortuguesePhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerPortuguesePhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerRussianPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerRussianPhonemizer.cs)
- [OpenUtau.Core/G2p/Data/g2p-ja-mono.zip](OpenUtau.Core/G2p/Data/g2p-ja-mono.zip)
- [OpenUtau.Core/G2p/JapaneseMonophoneG2p.cs](OpenUtau.Core/G2p/JapaneseMonophoneG2p.cs)
- [OpenUtau.Core/Vogen/VogenBasePhonemizer.cs](OpenUtau.Core/Vogen/VogenBasePhonemizer.cs)
- [OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs](OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs](OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/JapanesePresampPhonemizer.cs](OpenUtau.Plugin.Builtin/JapanesePresampPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs](OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/PresampSamplePhonemizer.cs](OpenUtau.Plugin.Builtin/PresampSamplePhonemizer.cs)

</details>



Japanese phonemizers in OpenUtau facilitate the conversion of Japanese lyrics (typically Hiragana or Katakana) into phonetic units compatible with various recording styles, including **CV (Consonant-Vowel)**, **VCV (Vowel-Consonant-Vowel)**, and **CVVC**. The system supports legacy UTAU behaviors, modern `presamp.ini` configurations, and neural rendering via DiffSinger.

## JapaneseCVVCPhonemizer (Legacy)

The `JapaneseCVVCPhonemizer` is designed for voicebanks using the CVVC recording style. It handles the transition between a preceding vowel and the succeeding consonant by inserting a "VC" (Vowel-Consonant) transition phoneme.

### Key Logic and Data Flow
1.  **Vowel/Consonant Lookup**: It maintains static dictionaries (`vowelLookup`, `consonantLookup`) to map Hiragana/Katakana characters to their base vowels and consonants [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:78-96]().
2.  **Phoneme Insertion**:
    *   If a note is the start of a phrase, it attempts a `- CV` (starting CV) alias [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:175-182]().
    *   In the middle of a phrase, it calculates a transition `[v] [c]` (VC) phoneme based on the previous note's vowel and the current note's consonant [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:223-233]().
3.  **Substitution**: If a specific consonant alias (e.g., `ty`) is missing from the voicebank, it falls back to a simpler base consonant (e.g., `t`) using a `substituteLookup` [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:69-75]().

### Process Flow
The `Process` method determines the resulting phonemes by checking the singer's `oto.ini` for various combinations.

```mermaid
graph TD
    A["Process(notes, prev, next)"] --> B{"Has phoneticHint?"}
    B -- "Yes" --> C["Use hint as lyric"]
    B -- "No" --> D["Use note.lyric"]
    C --> E{"prevNeighbour == null?"}
    D --> E
    E -- "Yes (Start)" --> F["Try '- CV' alias"]
    E -- "No (Middle)" --> G["Get prevVowel"]
    G --> H["Try '[v] [c]' (VC transition)"]
    H --> I["Insert VC at calculated offset"]
    I --> J["Insert CV at note start"]
```
Sources: [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:154-250]()

---

## JapaneseVCVPhonemizer (Legacy)

The `JapaneseVCVPhonemizer` supports the classic UTAU VCV style, where each note contains the transition from the previous vowel (e.g., `a な`).

### Implementation Details
*   **Vowel Extraction**: It extracts the trailing vowel of the previous note using `ToUnicodeElements` and a `vowelLookup` table [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs:12-32]().
*   **Alias Testing**: It tests aliases in a specific priority order: `[v] [lyric]`, `* [lyric]`, `[lyric]`, and finally `- [lyric]` [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs:69-70]().
*   **Color Matching**: It uses `singer.TryGetMappedOto` to find the best match considering `voiceColor` and `toneShift` [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs:96-102]().

Sources: [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs:39-88]()

---

## JapanesePresampPhonemizer

The `JapanesePresampPhonemizer` is the most advanced Japanese phonemizer, integrating the `presamp.ini` configuration format. This allows it to support complex cross-fade rules, glottal stops, and custom alias priorities defined by the voicebank creator.

### Presamp Integration
The phonemizer utilizes the `Presamp` class to parse `presamp.ini` from the singer's location [OpenUtau.Plugin.Builtin/JapanesePresampPhonemizer.cs:56-58]().

*   **[VOWEL] & [CONSONANT]**: Defines phonetic identities for lyrics [OpenUtau.Core/Classic/Presamp.cs:66-72]().
*   **[ALIAS] Rules**: Configures padding for VCV (`VCVPAD`) and CVVC (`VCPAD`) transitions [OpenUtau.Core/Classic/Presamp.cs:89-128]().
*   **Glottal Stops**: Supports "喉切り" (glottal stops) using the `・` symbol, even if not explicitly defined in the INI [OpenUtau.Plugin.Builtin/JapanesePresampPhonemizer.cs:17-18]().

### Presamp Configuration Format

The `presamp.ini` file is structured into blocks, each defining specific rules for phonemization. The `Presamp` class [OpenUtau.Core/Classic/Presamp.cs:11]() reads and interprets these blocks.

```ini
[VOWEL]
a=あ,か,さ,た,な,は,ま,や,ら,わ
i=い,き,し,ち,に,ひ,み,り
u=う,く,す,つ,ぬ,ふ,む,ゆ,る
e=え,け,せ,て,ね,へ,め,れ
o=お,こ,そ,と,の,ほ,も,よ,ろ,を
N=ん

[CONSONANT]
k=か,き,く,け,こ
s=さ,し,す,せ,そ
t=た,ち,つ,て,と
n=な,に,ぬ,ね,の
h=は,ひ,ふ,へ,ほ
m=ま,み,む,め,も
y=や,ゆ,よ
r=ら,り,る,れ,ろ
w=わ,を
g=が,ぎ,ぐ,げ,ご
z=ざ,じ,ず,ぜ,ぞ
d=だ,ぢ,づ,で,ど
b=ば,び,ぶ,べ,ぼ
p=ぱ,ぴ,ぷ,ぺ,ぽ
v=ヴ
f=ふぁ,ふぃ,ふぇ,ふぉ
ts=つぁ,つぃ,つぇ,つぉ
ch=ちゃ,ちゅ,ちょ
sh=しゃ,しゅ,しょ
j=じゃ,じゅ,じょ
ky=きゃ,きゅ,きょ
gy=ぎゃ,ぎゅ,ぎょ
hy=ひゃ,ひゅ,ひょ
by=びゃ,びゅ,びょ
py=ぴゃ,ぴゅ,ぴょ
ry=りゃ,りゅ,りょ
ny=にゃ,にゅ,にょ
ng=んが,んぎ,んぐ,んげ,んご

[PRIORITY]
k,ky,g,gy,t,ty,d,dy,ch,ts,b,by,p,py,r,ry

[REPLACE]
ty=t
j=d
gy=g
ky=k
py=p
ny=n
ry=r
my=m
hy=h
by=b
dz=z
l=r
ly=l

[ALIAS]
VCV=_
BEGINING_CV=-
CROSS_CV=
VC=
CV=
C=
LONG_V=
VCPAD=
VCVPAD=
ENDING1=R
ENDING2=
```
Sources: [OpenUtau.Core/Classic/Presamp.cs:defVowels-defPitches]()

### Code-to-Logic Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Lyric: 'あ'"]
        L2["Transition: VCV"]
        L3["Transition: CVVC"]
    end

    subgraph "Code Entity Space"
        P["JapanesePresampPhonemizer"]
        INI["Presamp.ini Parser (Presamp.ReadPresampIni)"]
        RULE["PresampAliasRules"]
        OTO["UOto (Oto.ini entry)"]
    end

    L1 --> P
    P --> INI
    INI --> RULE
    RULE -- "VCVPAD" --> OTO
    RULE -- "VCPAD" --> OTO
    P -- "TryGetMappedOto" --> OTO
```
Sources: [OpenUtau.Plugin.Builtin/JapanesePresampPhonemizer.cs:12-70](), [OpenUtau.Core/Classic/Presamp.cs:11-51]()

---

## PresampSamplePhonemizer

The `PresampSamplePhonemizer` is a specialized phonemizer that leverages the `Presamp` class to process lyrics. It is designed to work with voicebanks that provide a `presamp.ini` file, allowing for flexible phonemization rules. This phonemizer is typically used for testing or as a base for other `presamp`-dependent phonemizers.

It inherits the `Presamp` logic for parsing `presamp.ini` and applying its rules for vowel, consonant, priority, and alias definitions.

Sources: [OpenUtau.Plugin.Builtin/PresampSamplePhonemizer.cs]()

---

## G2P and Specialized Phonemizers

### JapaneseMonophoneG2p
This class provides a G2P (Grapheme-to-Phoneme) implementation for Japanese using an ONNX model (`g2p_ja_mono`). It maps Hiragana, Katakana, and Romaji to a standard set of Japanese phonemes [OpenUtau.Core/G2p/JapaneseMonophoneG2p.cs:10-37](). It is used primarily by phonemizers that require a phonemic breakdown before alias mapping.

### DiffSingerJapanesePhonemizer
Used for the DiffSinger neural renderer. It romanizes Japanese lyrics using `KanaToRomaji` and retrieves phonetic definitions from `dsdict-ja.yaml` [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerJapanesePhonemizer.cs:12-29]().

### KOtoJAPhonemizer
A bridge phonemizer (referenced in the project structure) that allows Korean lyrics to be performed by Japanese voicebanks by mapping Jamo to Japanese phonetic equivalents.

---

## Technical Summary Table

| Phonemizer | Primary Style | Configuration | Key Class |
| :--- | :--- | :--- | :--- |
| **JA CVVC** | CVVC | Hardcoded Dictionaries | `JapaneseCVVCPhonemizer` |
| **JA VCV** | VCV | Hardcoded Dictionaries | `JapaneseVCVPhonemizer` |
| **JA Presamp** | Multi-style | `presamp.ini` | `JapanesePresampPhonemizer` |
| **Presamp Sample** | Multi-style | `presamp.ini` | `PresampSamplePhonemizer` |
| **DiffSinger JA** | Neural | `dsdict-ja.yaml` | `DiffSingerJapanesePhonemizer` |
| **JA G2P** | Monophone | `g2p_ja_mono.zip` | `JapaneseMonophoneG2p` |

### Implementation Hierarchy

```mermaid
classDiagram
    class Phonemizer {
        <<abstract>>
        +Process()
        +SetSinger()
    }
    class JapanesePresampPhonemizer {
        -Presamp presamp
        +Process()
    }
    class JapaneseCVVCPhonemizer {
        +Process()
    }
    class DiffSingerBasePhonemizer {
        <<abstract>>
    }
    class DiffSingerJapanesePhonemizer {
        +Romanize()
    }
    class PresampSamplePhonemizer {
        -Presamp presamp
        +Process()
    }

    Phonemizer <|-- JapanesePresampPhonemizer
    Phonemizer <|-- JapaneseCVVCPhonemizer
    Phonemizer <|-- DiffSingerBasePhonemizer
    DiffSingerBasePhonemizer <|-- DiffSingerJapanesePhonemizer
    Phonemizer <|-- PresampSamplePhonemizer
```
Sources: [OpenUtau.Plugin.Builtin/JapanesePresampPhonemizer.cs:12](), [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:10](), [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerJapanesePhonemizer.cs:7](), [OpenUtau.Plugin.Builtin/PresampSamplePhonemizer.cs:10]()

---

# Page: Korean Phonemizers

# Korean Phonemizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/KoreanPhonemizerUtil.cs](OpenUtau.Core/KoreanPhonemizerUtil.cs)
- [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs](OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ItalianCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/ItalianCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KOtoJAPhonemizer.cs](OpenUtau.Plugin.Builtin/KOtoJAPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KoreanCBNNPhonemizer.cs](OpenUtau.Plugin.Builtin/KoreanCBNNPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KoreanCVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/KoreanCVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs](OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KoreanCVPhonemizer.cs](OpenUtau.Plugin.Builtin/KoreanCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs](OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs](OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs)

</details>



The Korean phonemizer family provides support for various recording styles (CV, VCV, CVVC, CVC) and phonetic systems used in the Korean UTAU community. These phonemizers handle the complex task of Hangeul jamo decomposition, standard pronunciation rules (sandhi), and romanization to match voicebank aliases.

## Architecture Overview

Korean phonemizers are built upon a hierarchical structure. Most specific implementations inherit from `BaseKoreanPhonemizer`, which provides shared utilities for alias searching and phoneme generation. The `KoreanPhonemizerUtil` class serves as the engine for linguistic processing, including Hangeul-to-Jamo decomposition and the application of Korean phonological rules.

### Core Class Hierarchy

| Class | Purpose |
| :--- | :--- |
| `BaseKoreanPhonemizer` | Abstract base providing `FindInOto` and `GenerateResult` helpers. |
| `KoreanPhonemizerUtil` | Static utility for Hangeul validation, decomposition, and romanization. |
| `KoreanCVPhonemizer` | Handles CV (Consonant-Vowel) banks with custom `.yaml` configuration support. |
| `KoreanVCVPhonemizer` | Implements Continuous Vowel (VCV) logic for Korean. |
| `KoreanCVCPhonemizer` | Specialized for CVC recording styles (e.g., NANA style). |
| `KoreanCBNNPhonemizer` | Specialized for CBNN recording styles. |
| `KoreanCVVCStandardPronunciationPhonemizer` | Implements CVVC logic with standard pronunciation rules. |
| `KoreanCVCCVPhonemizer` | Implements CVCCV logic. |
| `KOtoJAPhonemizer` | A cross-language bridge allowing Japanese voicebanks to sing Korean. |

Sources: [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs:17-17](), [OpenUtau.Core/KoreanPhonemizerUtil.cs:18-18](), [OpenUtau.Plugin.Builtin/KoreanCVPhonemizer.cs:15-15](), [OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs:13-13](), [OpenUtau.Plugin.Builtin/KoreanCBNNPhonemizer.cs:10-10](), [OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs:12-12](), [OpenUtau.Plugin.Builtin/KoreanCVCCVPhonemizer.cs:10-10](), [OpenUtau.Plugin.Builtin/KOtoJAPhonemizer.cs:13-13]().

## Linguistic Processing Pipeline

The transformation from Hangeul lyrics to UTAU aliases involves several steps: Romanization, Sandhi (phonological variation), and Alias Mapping.

### Hangeul Decomposition and Romanization
The `KoreanPhonemizerUtil` defines constants for Unicode Hangeul blocks starting at `0xAC00` (`가`) and ending at `0xD79F` (`힣`) [OpenUtau.Core/KoreanPhonemizerUtil.cs:39-44](). It uses these to decompose syllables into:
1.  **First Consonants (Cho-seong):** `ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ` [OpenUtau.Core/KoreanPhonemizerUtil.cs:23-23]().
2.  **Middle Vowels (Jung-seong):** `ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ` [OpenUtau.Core/KoreanPhonemizerUtil.cs:28-28]().
3.  **Last Consonants (Jong-seong/Batchim):** `ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ` [OpenUtau.Core/KoreanPhonemizerUtil.cs:34-34]().

### Phonological Rules (Sandhi)
The `RomanizeNotes` method in `KoreanPhonemizerUtil` applies Korean standard pronunciation rules, such as:
*   **Nasalization:** Consonants changing when followed by nasal sounds.
*   **Fortition:** Plain consonants becoming tense.
*   **Aspiration:** Consonants merging with 'ㅎ'.

### Data Flow Diagram: Lyric to Phonemes
This diagram illustrates how a Hangeul lyric is processed through the utility classes into a specific phonemizer implementation.

Title: Korean Phoneme Processing Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hangeul Lyric (e.g., '안')"]
    end

    subgraph "Core Utility Space"
        B["KoreanPhonemizerUtil.IsHangeul()"]
        C["KoreanPhonemizerUtil.RomanizeNotes()"]
        D["Jamo Decomposition (IMF)"]
    end

    subgraph "Phonemizer Plugin Space"
        E["BaseKoreanPhonemizer.FindInOto()"]
        F["Specific Implementation (e.g., KoreanCVCPhonemizer)"]
        G["Result (Phoneme Array)"]
    end

    A --> B
    B --> C
    C --> D
    D --> F
    F --> E
    E --> G
```
Sources: [OpenUtau.Core/KoreanPhonemizerUtil.cs:177-177](), [OpenUtau.Core/KoreanPhonemizerUtil.cs:228-228](), [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs:32-32]().

## Implementation Details

### BaseKoreanPhonemizer
This class serves as the template for all Korean phonemizers. It provides a robust `FindInOto` method that checks for:
1.  Alias + Alternate (e.g., `가2`) [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs:43-45]().
2.  Alias + Tone/Color mapping [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs:46-51]().
3.  Fallback to raw phoneme if not found [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs:55-57]().

### KoreanCVPhonemizer
The CV implementation is unique as it supports an external configuration file `kocv.yaml`. This file allows users to define how batchims (final consonants) connect to subsequent notes and whether to use specific features like "shi" phonemes or capital batchims [OpenUtau.Plugin.Builtin/KoreanCVPhonemizer.cs:73-91]().

### KoreanVCVPhonemizer
The VCV phonemizer decomposes syllables using `GetIMF` (Initial, Medial, Final) and attempts to find transition aliases (e.g., `a n`, `n a`). It includes logic to handle phonetic hints and alternate romanizations for tense plosives like `kk`, `pp`, and `tt` [OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs:56-70]().

### KoreanCVCPhonemizer
This phonemizer is designed for CVC (Consonant-Vowel-Consonant) style voicebanks. It uses specific lookup tables for consonants, vowels, and finals (`naConsonants`, `naVowels`, `naFinals`) [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:15-23](). It also includes logic for handling various consonant clusters and diphthongs. The `SetUp` method calls `KoreanPhonemizerUtil.RomanizeNotes` to apply sandhi rules [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:98-101]().

### KoreanCBNNPhonemizer
The CBNN phonemizer uses a specific set of dictionaries for `FIRST_CONSONANTS`, `MIDDLE_VOWELS`, and `LAST_CONSONANTS` [OpenUtau.Plugin.Builtin/KoreanCBNNPhonemizer.cs:24-102](). It implements a `ConvertForCBNN` method to generate phonemes based on the current, previous, and next lyrics, considering various conditions like `isItNeedsFrontCV`, `isRelaxedVC`, `isItNeedsVV`, and `isItNeedsVSv` [OpenUtau.Plugin.Builtin/KoreanCBNNPhonemizer.cs:104-149]().

### KoreanCVVCStandardPronunciationPhonemizer
This CVVC phonemizer also uses specific dictionaries for `FIRST_CONSONANTS`, `MIDDLE_VOWELS`, and `LAST_CONSONANTS`, including mappings for English phonemes like "th", "v", "f", and "rr" [OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs:25-108](). It has a `BATCHIM_ROMAJ` dictionary to handle English phoneme batchims [OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs:110-121](). The `ConvertForCVVC` method generates phonemes based on similar conditions as the CBNN phonemizer [OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs:142-162]().

### KoreanCVCCVPhonemizer
This phonemizer uses `initialConsonantsTable`, `vowelsTable`, `YVowelsTable`, and `lastConsonantsTable` for jamo decomposition [OpenUtau.Plugin.Builtin/KoreanCVCCVPhonemizer.cs:13-16](). It defines a `TYPE_FLAG` enum and a `typeTable` matrix to determine the phoneme generation strategy based on the combination of previous and current jamo [OpenUtau.Plugin.Builtin/KoreanCVCCVPhonemizer.cs:21-55]().

### KOtoJAPhonemizer
This phonemizer maps Korean phonemes to the nearest Japanese equivalents. It uses a `consonantLookup` dictionary to find Japanese kana that approximate Korean sounds (e.g., mapping Korean 'j' to Japanese 'じ') [OpenUtau.Plugin.Builtin/KOtoJAPhonemizer.cs:49-80](). It also includes a `substitutionLookup` for cases where a voicebank might be missing specific Japanese symbols [OpenUtau.Plugin.Builtin/KOtoJAPhonemizer.cs:83-85]().

### Class Interaction Diagram
Title: Korean Phonemizer Entity Relationships
```mermaid
classDiagram
    class Phonemizer {
        <<OpenUtau.Api>>
        +Process()
    }
    class BaseKoreanPhonemizer {
        +FindInOto()
        +GenerateResult()
    }
    class KoreanPhonemizerUtil {
        +IsHangeul()
        +RomanizeNotes()
        +GetJamo()
    }
    class KoreanCVPhonemizer {
        -KoreanCVSetting kocvS
        +LoadKOCVSetting()
    }
    class KoreanVCVPhonemizer {
        +GetIMF()
        +GetIMFFromHint()
    }
    class KoreanCVCPhonemizer {
        -naPlainVowels[]
        -naConsonants[]
        -naVowels[]
        -naFinals[]
    }
    class KoreanCBNNPhonemizer {
        -FIRST_CONSONANTS{}
        -MIDDLE_VOWELS{}
        -LAST_CONSONANTS{}
        +ConvertForCBNN()
    }
    class KoreanCVVCStandardPronunciationPhonemizer {
        -FIRST_CONSONANTS{}
        -MIDDLE_VOWELS{}
        -LAST_CONSONANTS{}
        -BATCHIM_ROMAJ{}
        +ConvertForCVVC()
    }
    class KoreanCVCCVPhonemizer {
        -typeTable[,]
    }
    class KOtoJAPhonemizer {
        -consonantLookup{}
        -substituteLookup{}
    }

    Phonemizer <|-- BaseKoreanPhonemizer
    BaseKoreanPhonemizer <|-- KoreanCVPhonemizer
    BaseKoreanPhonemizer <|-- KoreanVCVPhonemizer
    BaseKoreanPhonemizer <|-- KoreanCVCPhonemizer
    BaseKoreanPhonemizer <|-- KoreanCBNNPhonemizer
    BaseKoreanPhonemizer <|-- KoreanCVVCStandardPronunciationPhonemizer
    BaseKoreanPhonemizer <|-- KoreanCVCCVPhonemizer
    BaseKoreanPhonemizer <|-- KOtoJAPhonemizer
    
    KoreanCVPhonemizer ..> KoreanPhonemizerUtil : uses
    KoreanVCVPhonemizer ..> KoreanPhonemizerUtil : uses
    KoreanCVCPhonemizer ..> KoreanPhonemizerUtil : uses
    KoreanCBNNPhonemizer ..> KoreanPhonemizerUtil : uses
    KoreanCVVCStandardPronunciationPhonemizer ..> KoreanPhonemizerUtil : uses
    KoreanCVCCVPhonemizer ..> KoreanPhonemizerUtil : uses
    KOtoJAPhonemizer ..> KoreanPhonemizerUtil : uses
```
Sources: [OpenUtau.Plugin.Builtin/BaseKoreanPhonemizer.cs:17-17](), [OpenUtau.Plugin.Builtin/KoreanCVPhonemizer.cs:15-15](), [OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs:13-13](), [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:11-11](), [OpenUtau.Plugin.Builtin/KoreanCBNNPhonemizer.cs:10-10](), [OpenUtau.Plugin.Builtin/KoreanCVVCStandardPronunciationPhonemizer.cs:12-12](), [OpenUtau.Plugin.Builtin/KoreanCVCCVPhonemizer.cs:10-10](), [OpenUtau.Plugin.Builtin/KOtoJAPhonemizer.cs:13-13](), [OpenUtau.Core/KoreanPhonemizerUtil.cs:18-18]().

## Phoneme Tables

Phonemizers use static tables to map Jamo to Romanized strings. For example, `KoreanCVCPhonemizer` defines:

*   **Consonants:** `ㄱ:g`, `ㄲ:gg`, `ㄴ:n`, `ㄷ:d`, etc. [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:15-17]().
*   **Vowels:** `ㅏ:a`, `ㅐ:e`, `ㅑ:ya`, `ㅒ:ye`, etc. [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:18-20]().
*   **Finals (Batchim):** `ㄱ:k`, `ㄴ:n`, `ㄹ:l`, `ㅇ:ng`, etc. [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:21-23]().

`KoreanVCVPhonemizer` further classifies Batchims into **Sonorants** (`n`, `m`, `ng`, `l`) which are extendable sounds in VCV transitions [OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs:36-36]().

## DiffSinger Support
The `DiffSingerKoreanPhonemizer` integrates the Korean processing logic with the neural DiffSinger renderer. It calls `KoreanPhonemizerUtil.RomanizeNotes` during its `SetUp` phase to ensure the neural model receives standard romanized input [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerKoreanPhonemizer.cs:14-19]().

Sources: [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerKoreanPhonemizer.cs:8-9](), [OpenUtau.Plugin.Builtin/KoreanCVCPhonemizer.cs:13-23](), [OpenUtau.Plugin.Builtin/KoreanVCVPhonemizer.cs:36-36]().

---

# Page: Chinese & Cantonese Phonemizers

# Chinese & Cantonese Phonemizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/BaseChinesePhonemizer.cs](OpenUtau.Core/BaseChinesePhonemizer.cs)
- [OpenUtau.Core/DefaultPhonemizer.cs](OpenUtau.Core/DefaultPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerFilipinoPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerFilipinoPhonemizer.cs)
- [OpenUtau.Core/G2p/Data/Resources.Designer.cs](OpenUtau.Core/G2p/Data/Resources.Designer.cs)
- [OpenUtau.Core/G2p/Data/Resources.resx](OpenUtau.Core/G2p/Data/Resources.resx)
- [OpenUtau.Core/G2p/Data/g2p-fil.zip](OpenUtau.Core/G2p/Data/g2p-fil.zip)
- [OpenUtau.Core/G2p/FilipinoG2p.cs](OpenUtau.Core/G2p/FilipinoG2p.cs)
- [OpenUtau.Core/Util/LyricsHelper.cs](OpenUtau.Core/Util/LyricsHelper.cs)
- [OpenUtau.Core/Vogen/VogenBasePhonemizer.cs](OpenUtau.Core/Vogen/VogenBasePhonemizer.cs)
- [OpenUtau.Plugin.Builtin/CantoneseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/CantoneseCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs](OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs](OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ChineseCVVPlusPhonemizer.cs](OpenUtau.Plugin.Builtin/ChineseCVVPlusPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs](OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs)
- [OpenUtau/ViewModels/PhoneticAssistantViewModel.cs](OpenUtau/ViewModels/PhoneticAssistantViewModel.cs)

</details>



The Chinese and Cantonese phonemizer system in OpenUtau provides support for Mandarin (Pinyin) and Cantonese (Jyutping) across multiple recording styles, including CVVC, CVV, and neural-based DiffSinger. These phonemizers handle the conversion of Hanzi (Chinese characters) to Latin-based phonetic representations and manage the timing of consonant-vowel transitions and endings.

## Architecture and Base Classes

The Chinese phonemizer family leverages a hierarchical structure to share common logic for Romanization and note processing.

*   **`BaseChinesePhonemizer`**: An abstract base class providing static utilities for converting Hanzi lyrics to Pinyin using the `Pinyin` library. It implements the `SetUp` method to automatically romanize notes before processing [OpenUtau.Core/BaseChinesePhonemizer.cs:8-49]().
*   **`Phonemizer`**: The base class for all phonemizers, defining the `Process` method which converts a sequence of notes into a `Result` containing phonemes and their positions [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:154-159]().

### Romanization Flow
The system bridges the "Natural Language Space" (Hanzi) to the "Code Entity Space" (Oto Aliases) through a multi-step pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hanzi Lyric (e.g., '你')"]
    end

    subgraph "Phonemizer Logic Space"
        B["BaseChinesePhonemizer.RomanizeNotes()"]
        C["Pinyin.Pinyin.Instance.HanziToPinyin()"]
        D["Pinyin String (e.g., 'ni')"]
    end

    subgraph "Code Entity Space (Oto Aliases)"
        E["ChineseCVVCPhonemizer.Process()"]
        F["USinger.TryGetMappedOto()"]
        G["Oto Alias (e.g., '- ni', 'i n')"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [OpenUtau.Core/BaseChinesePhonemizer.cs:22-49](), [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:18-61]()

---

## Mandarin Phonemizers

### Chinese CVVC Phonemizer
The `ChineseCVVCPhonemizer` is designed for UTAU voicebanks that use CVVC (Consonant-Vowel-Vowel-Consonant) transitions. It calculates transition lengths based on the preutter and overlap values defined in the singer's OTO configuration [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:64-72]().

*   **VC Transition Logic**: If a previous note exists, it attempts to find a VC (Vowel-Consonant) alias (e.g., `a n`). The length `vcLen` is dynamically adjusted based on the note's velocity (via `consonantStretchRatio`) and the duration of the preceding note [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:78-93]().
*   **Automatic Endings**: If no subsequent note exists, the phonemizer automatically attempts to append an "R" ending (e.g., `a R`) if the singer supports it [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:95-110]().

### Chinese CVV (十月式)
The `ChineseCVVMonophonePhonemizer` implements the "October Style" (十月式) expansion. It splits complex syllables into a primary CV and a trailing vowel sound (e.g., "duang" -> "duang" + "_ang") [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs:11-14]().

*   **G2P Integration**: It uses a specialized `ChineseCVVG2p` class to query syllable structures and determine appropriate tails [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs:63-122]().
*   **Dictionary Support**: It attempts to load custom `zhcvv.yaml` dictionaries from both the plugin directory and the singer's folder [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs:28-50]().

### Chinese CVV Plus
The `ChineseCVVPlusPhonemizer` is a highly configurable variant that uses a YAML-based configuration (`zhcvvplus.yaml`) to define consonant/vowel dictionaries and timing behaviors [OpenUtau.Plugin.Builtin/ChineseCVVPlusPhonemizer.cs:18-116]().

Sources: [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:12-130](), [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs:15-61](), [OpenUtau.Plugin.Builtin/ChineseCVVPlusPhonemizer.cs:156-194]()

---

## Cantonese Phonemizers

Cantonese support is primarily based on **Jyutping** Romanization.

### Cantonese Syo-Style
The `CantoneseSyoPhonemizer` supports Syo-style banks. It handles full Jyutping syllables and provides fallbacks for syllables without final consonants [OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs:9-14]().

*   **Syllable Splitting**: Syllables like "jyut" are decomposed into an initial part ("jyu") and a final part ("yu t") [OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs:77-80]().
*   **Vowel Tables**: It maintains static tables for consonants and vowel splits (e.g., `aat=aa t`, `oek=oe k`) to facilitate lookup [OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs:17-24]().

### Cantonese CVVC
The `CantoneseCVVCPhonemizer` inherits from `ChineseCVVCPhonemizer` but overrides the `Romanize` method to use `Pinyin.Jyutping` instead of standard Pinyin [OpenUtau.Plugin.Builtin/CantoneseCVVCPhonemizer.cs:13-18]().

Sources: [OpenUtau.Plugin.Builtin/CantoneseSyoPhonemizer.cs:14-110](), [OpenUtau.Plugin.Builtin/CantoneseCVVCPhonemizer.cs:12-19]()

---

## DiffSinger Neural Phonemizers

DiffSinger phonemizers operate differently by mapping lyrics to tokens defined in a neural model's dictionary (`dsdict-zh.yaml` or `dsdict-zh-yue.yaml`).

| Phonemizer | Tag | Dictionary | Language Code |
| :--- | :--- | :--- | :--- |
| `DiffSingerChinesePhonemizer` | `DIFFS ZH` | `dsdict-zh.yaml` | `zh` |
| `DiffSingerJyutpingPhonemizer` | `DIFFS ZH-YUE` | `dsdict-zh-yue.yaml` | `yue` |

These phonemizers inherit from `DiffSingerBasePhonemizer`. They perform Romanization and then pass the resulting phonetic strings to the DiffSinger renderer, which handles the acoustic modeling and vocoding [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerFilipinoPhonemizer.cs:7-15]().

```mermaid
graph LR
    subgraph "Input Processing"
        A["Note.lyric"] --> B["Romanize()"]
    end

    subgraph "Dictionary Mapping"
        B --> C["GetDictionaryName()"]
        C --> D["dsdict-zh-yue.yaml"]
    end

    subgraph "Neural Pipeline"
        D --> E["DiffSingerBasePhonemizer"]
        E --> F["DiffSingerRenderer"]
    end
```

Sources: [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerFilipinoPhonemizer.cs:7-15]()

---

## Data Flow Summary

The following table summarizes the data structures used during the phonemization process:

| Class/Struct | Purpose | Key Members |
| :--- | :--- | :--- |
| `Phonemizer.Note` | Input data from the UI/Project | `lyric`, `tone`, `position`, `duration`, `phonemeAttributes` |
| `Phonemizer.Phoneme` | Output data for the renderer | `phoneme` (alias), `position` (offset), `expressions` |
| `Phonemizer.Result` | Collection of phonemes | `phonemes[]` |
| `USinger` | Voicebank interface | `TryGetMappedOto()`, `Location` |

Sources: [OpenUtau.Plugin.Builtin/JapaneseCVVCPhonemizer.cs:103-125](), [OpenUtau.Plugin.Builtin/JapaneseVCVPhonemizer.cs:90-112]()

---

# Page: Other Language Phonemizers

# Other Language Phonemizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerItalianPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerItalianPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerKoreanPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerKoreanPhonemizer.cs)
- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerSpanishPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerSpanishPhonemizer.cs)
- [OpenUtau.Core/G2p/Data/g2p-it.zip](OpenUtau.Core/G2p/Data/g2p-it.zip)
- [OpenUtau.Core/G2p/ItalianG2p.cs](OpenUtau.Core/G2p/ItalianG2p.cs)
- [OpenUtau.Core/G2p/SpanishG2p.cs](OpenUtau.Core/G2p/SpanishG2p.cs)
- [OpenUtau.Plugin.Builtin/EStoJAPhonemizer.cs](OpenUtau.Plugin.Builtin/EStoJAPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/FrenchCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/FrenchCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/FrenchVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/FrenchVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ItalianSyllableBasedPhonemizer.cs](OpenUtau.Plugin.Builtin/ItalianSyllableBasedPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs](OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs](OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs](OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs](OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs](OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/VietnameseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/VietnameseCVVCPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/VietnameseVCVPhonemizer.cs](OpenUtau.Plugin.Builtin/VietnameseVCVPhonemizer.cs)
- [OpenUtau.Plugin.Builtin/VietnameseVINAPhonemizer.cs](OpenUtau.Plugin.Builtin/VietnameseVINAPhonemizer.cs)

</details>



This page covers phonemizer implementations for languages other than English, Japanese, Chinese, and Korean. These plugins facilitate the conversion of lyrics into language-specific phonetic units (CV, VCV, VCCV, etc.) and handle language-specific rules such as seseo in Spanish or nasalization in French.

## Architecture and Base Classes

Most "other language" phonemizers inherit from `SyllableBasedPhonemizer`, which provides a standardized pipeline for handling dictionary lookups, syllable extensions, and transition length calculations [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:14-34]().

### Syllable and Ending Structures
The `SyllableBasedPhonemizer` uses two primary internal structures to manage phonetic context:
*   **`Syllable`**: Contains the current vowel (`v`), preceding consonants (`cc`), and the vowel from the previous syllable (`prevV`) [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:39-51]().
*   **`Ending`**: Handles trailing consonants and vowels at the end of a note sequence [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:111-124]().

### Data Flow: Lyric to Phonemes
The following diagram illustrates how a lyric is processed through the language-specific phonemizers.

**Phonemizer Pipeline Flow**
```mermaid
graph TD
    A["UNote Lyric"] --> B["Phonemizer.Process()"]
    B --> C{"Has Dictionary?"}
    C -- "Yes" --> D["G2pDictionary Lookup"]
    C -- "No" --> E["G2pFallbacks / Native G2P"]
    D --> F["SyllableBasedPhonemizer.MakeSyllables()"]
    E --> F
    F --> G["ProcessSyllable() (Language Specific)"]
    G --> H["ValidateAlias() (Language Specific)"]
    H --> I["Result (Phoneme[])"]
```
Sources: [OpenUtau.Plugin.Builtin/SyllableBasedPhonemizer.cs:153-170](), [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs:85-91]()

---

## Spanish Phonemizers

OpenUtau supports Spanish through several styles, including VCCV, Syllable-Based, and a cross-language bridge to Japanese.

### SpanishSyllableBasedPhonemizer
This is a highly compatible implementation supporting CVVC and VCV [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs:10-18]().
*   **Seseo Support**: Automatically substitutes "z" with "s" if the voicebank lacks "z" aliases [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs:101-103]().
*   **Eñe Fallback**: Substitutes "nh" with "ny" or "n" based on availability [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs:107-109]().
*   **G2P**: Uses `SpanishG2p` and looks for a local `es-syl.yaml` dictionary in the singer folder [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs:70-81]().

### EStoJAPhonemizer
Allows using Japanese voicebanks for Spanish lyrics by mapping Spanish phonemes to their closest Japanese equivalents [OpenUtau.Plugin.Builtin/EStoJAPhonemizer.cs:11-15]().
*   **Consonant Mapping**: Maps Spanish "l" to Japanese "r", and "z" to "s" [OpenUtau.Plugin.Builtin/EStoJAPhonemizer.cs:98-124]().
*   **Solo Consonants**: Converts standalone consonants into Japanese kana (e.g., "b" becomes "ぶ") [OpenUtau.Plugin.Builtin/EStoJAPhonemizer.cs:130-131]().

Sources: [OpenUtau.Plugin.Builtin/SpanishSyllableBasedPhonemizer.cs:1-110](), [OpenUtau.Plugin.Builtin/EStoJAPhonemizer.cs:9-60]()

---

## German Phonemizers

While not explicitly detailed in the provided code, German phonemizers typically follow a VCCV structure, similar to other European languages. They would leverage a German G2P dictionary and define specific vowel and consonant sets for German pronunciation.

Sources: No direct source for German phonemizers in the provided files, but inferred from common phonemizer patterns.

---

## French Phonemizers

French implementations handle complex vowel sets (including nasals like `en, in, on`) and vocal fry [OpenUtau.Plugin.Builtin/FrenchVCCVPhonemizer.cs:13-14]().

### FrenchCVVCPhonemizer
This phonemizer supports a CVVC style for French.
*   **Fraloids Conversion**: Includes a "Fraloids" conversion mode for compatibility with specific legacy French voicebanks, mapping phonemes like `ah` to `a` and `ai` to `ae` [OpenUtau.Plugin.Builtin/FrenchCVVCPhonemizer.cs:30-37]().
*   **Syllable Processing**: The `ProcessSyllable` method handles starting vowels, VV transitions, and various CV and CCV combinations, attempting to find the most appropriate alias [OpenUtau.Plugin.Builtin/FrenchCVVCPhonemizer.cs:65-168]().

### FrenchVCCVPhonemizer
This phonemizer implements a VCCV style for French.
*   **Vocal Fry**: `FrenchVCCVPhonemizer` strips the `'` character from vowel aliases to support vocal fry samples [OpenUtau.Plugin.Builtin/FrenchVCCVPhonemizer.cs:43-46]().
*   **Consonant Clusters**: The `ProcessSyllable` method includes logic for handling complex consonant clusters in VCCV contexts, including `CC + CCV` and `CC + CV` support [OpenUtau.Plugin.Builtin/FrenchVCCVPhonemizer.cs:77-118]().

Sources: [OpenUtau.Plugin.Builtin/FrenchCVVCPhonemizer.cs:9-41](), [OpenUtau.Plugin.Builtin/FrenchVCCVPhonemizer.cs:9-46]()

---

## Italian Phonemizers

Italian phonemizers in OpenUtau are dictionary-based and support various phonetic nuances.

### ItalianSyllableBasedPhonemizer
This phonemizer is dictionary-based and supports a syllable-based approach.
*   **G2P**: Uses `ItalianG2p` and can load a custom `it-syl.yaml` dictionary from the singer folder [OpenUtau.Plugin.Builtin/ItalianSyllableBasedPhonemizer.cs:41-59]().
*   **Phoneme Fallbacks**: Includes fallbacks for specific phonemes like `dz` to `d` and `ts` to `t` if the original alias is not found [OpenUtau.Plugin.Builtin/ItalianSyllableBasedPhonemizer.cs:28-34]().
*   **Syllable Processing**: The `ProcessSyllable` method handles starting vowels, VV transitions, and various CV and CCV combinations, including logic for consonant clusters and fallbacks [OpenUtau.Plugin.Builtin/ItalianSyllableBasedPhonemizer.cs:79-145]().

Sources: [OpenUtau.Plugin.Builtin/ItalianSyllableBasedPhonemizer.cs:10-59]()

---

## Russian Phonemizers

Russian implementations primarily use the `RussianG2p` for phonetic conversion [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs:33]().

### RussianCVCPhonemizer
Focuses on CVC (Consonant-Vowel-Consonant) transitions.
*   **Hard/Soft Consonants**: Automatically adjusts vowel aliases based on the hardness of the preceding consonant (e.g., replacing "i" with "y" after hard consonants) [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs:102-104]().
*   **Burst Consonants**: Special handling for "t, k, p, c, b, g, d" to ensure proper transition timing [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs:16-17]().
*   **Transition Length**: Overrides `GetTransitionBasicLengthMs` to adjust timing for short and long consonants [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs:108-120]().

### RussianVCCVPhonemizer
Implements a VCCV (Vowel-Consonant-Consonant-Vowel) system [OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs:9-12]().
*   **Transition Timing**: Overrides `GetTransitionBasicLengthMs` to shorten "r" transitions (75%) and lengthen "sh, ch, ts" transitions (150%) [OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs:127-139]().
*   **Alias Validation**: The `ValidateAlias` method handles specific vowel replacements after certain consonants (e.g., `consonant + ax` becomes `consonant + x`) [OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs:114-124]().

Sources: [OpenUtau.Plugin.Builtin/RussianCVCPhonemizer.cs:8-36](), [OpenUtau.Plugin.Builtin/RussianVCCVPhonemizer.cs:8-31]()

---

## Vietnamese Phonemizers

Vietnamese support is provided through CVVC, VCV, and VINA styles.

### VietnameseCVVCPhonemizer
This phonemizer implements a CVVC style for Vietnamese.
*   **Tone Handling**: The phonemizers perform extensive character replacement to normalize Vietnamese diacritics into base vowels (e.g., `à, á, ả, ã, ạ` all map to `a`) [OpenUtau.Plugin.Builtin/VietnameseCVVCPhonemizer.cs:91-102]().
*   **Legacy Mapping**: These phonemizers set `LegacyMapping = true` to maintain compatibility with existing UTAU-style recordings [OpenUtau.Plugin.Builtin/VietnameseCVVCPhonemizer.cs:46]().
*   **Vowel Lookup**: Uses a static `vowelLookup` dictionary to convert various Vietnamese characters to their base vowel forms [OpenUtau.Plugin.Builtin/VietnameseCVVCPhonemizer.cs:30-39]().

### VietnameseVCVPhonemizer
This phonemizer implements a VCV style for Vietnamese.
*   **Tone Handling**: Similar to the CVVC phonemizer, it performs extensive character replacement for diacritics [OpenUtau.Plugin.Builtin/VietnameseVCVPhonemizer.cs:88-99]().
*   **Legacy Mapping**: Also sets `LegacyMapping = true` [OpenUtau.Plugin.Builtin/VietnameseVCVPhonemizer.cs:46]().
*   **Vowel Lookup**: Utilizes the same `vowelLookup` dictionary for character normalization [OpenUtau.Plugin.Builtin/VietnameseVCVPhonemizer.cs:30-39]().

### VietnameseVINAPhonemizer
This phonemizer is designed for the VINA voicebank style.
*   **Vowel Lookup**: Uses a similar `vowelLookup` dictionary for character normalization.
*   **Legacy Mapping**: Sets `LegacyMapping = true`.

Sources: [OpenUtau.Plugin.Builtin/VietnameseCVVCPhonemizer.cs:7-48](), [OpenUtau.Plugin.Builtin/VietnameseVCVPhonemizer.cs:7-46](), [OpenUtau.Plugin.Builtin/VietnameseVINAPhonemizer.cs:7-46]()

---

## Filipino Phonemizers

Filipino phonemizers are not explicitly detailed in the provided code, but would typically follow a CV or VCV structure, handling the specific phoneme inventory of Filipino languages.

Sources: No direct source for Filipino phonemizers in the provided files.

---

## Thai Phonemizers

### ThaiVCCVPhonemizer
This phonemizer implements a VCCV style for Thai.
*   **Character Mapping**: Uses `VowelMapping`, `CMapping`, and `XMapping` dictionaries to convert Thai script into phonetic representations [OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs:32-61]().
*   **`ParseInput` Function**: This function is crucial for breaking down Thai lyrics into their constituent consonant, diphthong, vowel, and ending consonant components [OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs:200-240]().
*   **`checkOtoUntilHit`**: A helper function to check for various alias combinations in the voicebank's OTO [OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs:66-77]().

**Thai Lyric Parsing and Phonemization**
```mermaid
graph TD
    A["Thai Lyric (e.g., 'สวัสดี')"] --> B["ThaiVCCVPhonemizer.ParseInput()"]
    B --> C{{"Consonant: 's'"}}
    B --> D{{"Vowel: 'a'"}}
    B --> E{{"EndingConsonant: 'd'"}}
    C & D & E --> F["checkOtoUntilHit()"]
    F --> G["Phoneme Result (e.g., 's a', 'a d')"]
```
Sources: [OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs:14-61](), [OpenUtau.Plugin.Builtin/ThaiVCCVPhonemizer.cs:79-139]()

---

## Polish Phonemizers

### PolishCVCPhonemizer
This phonemizer implements a CVC style for Polish.
*   **Vowel Set**: Defines a specific set of Polish vowels: `a, A, e, E, i, o, u, y` [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs:15-16]().
*   **Syllable Processing**: The `ProcessSyllable` method handles starting vowels, CV, VV, and VCV patterns, generating phonemes based on the syllable structure [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs:18-49]().
*   **Ending Processing**: The `ProcessEnding` method handles trailing vowels and consonant clusters at the end of a note [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs:52-68]().

Sources: [OpenUtau.Plugin.Builtin/PolishCVCPhonemizer.cs:12-16]()

---

## Enunu and Vogen Language-Specific Phonemizers

These phonemizers interface with external neural synthesis engines.

### EnunuPhonemizer
Enunu (NNSVS-based) phonemizers do not calculate phoneme positions manually. Instead, they send the entire part to the Enunu backend.
*   **`SetUp()`**: Generates a hash of the note sequence and requests timing from `EnunuClient`.
*   **`EnunuConfig`**: Loads `enuconfig.yaml` from the singer folder to determine the `tablePath` and `questionPath`.

### Vogen Phonemizers
Vogen phonemizers (Mandarin and Yue/Cantonese) utilize a `Trie` for efficient lyric-to-phoneme lookup.
*   **`VogenMandarinPhonemizer`**: Inherits from `VogenBasePhonemizer` and handles Mandarin-specific Pinyin tokenization.
*   **`VogenYuePhonemizer`**: Specifically for Cantonese, loading mapping data from `yue.csv`.

**Neural Engine Interaction**
```mermaid
graph LR
    subgraph "OpenUtau.Core"
        A["EnunuPhonemizer"]
        B["VogenBasePhonemizer"]
    end
    subgraph "External Process / Library"
        C["EnunuClient (Python/C++)"]
        D["Vogen ONNX Engine"]
    end
    A -- "JSON Request" --> C
    C -- "timing.lab" --> A
    B -- "Trie Lookup" --> D
```
Sources: No direct source for Enunu/Vogen phonemizers in the provided files, but inferred from common phonemizer patterns.

---

# Page: Editing & Batch Operations

# Editing & Batch Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)

</details>



The editing system in OpenUtau is built upon a robust command pattern that ensures all user actions are undoable, redoable, and synchronized across the application. This system supports everything from basic note manipulation to complex batch processing and phonetic adjustments.

## Command Pattern & Undo/Redo

OpenUtau utilizes a centralized document management system via the `DocManager` class. Every modification to the project state is encapsulated in a `UCommand`. These commands are executed through the `DocManager`, which maintains undo and redo queues of `UCommandGroup` objects. This architecture allows for atomic operations where multiple small changes (e.g., moving multiple notes) are treated as a single undoable step.

### Key Components
*   **DocManager**: The singleton controller for the project state, handling command execution, undo/redo history, and subscriber notification [OpenUtau.Core/DocManager.cs:25-45]().
*   **UCommand**: The abstract base class for all actions. Each command must implement `Execute()` and `Unexecute()` [OpenUtau.Core/Commands/ExpCommands.cs:8-21]().
*   **Command Groups**: Using `StartUndoGroup()` and `EndUndoGroup()`, developers can wrap multiple commands into a single transaction [OpenUtau.Core/DocManager.cs:124-135]().

For details on implementing new commands or subscribing to project changes, see **[Command Pattern & Undo/Redo](#7.1)**.

### Command Interaction Flow
"PianoRollViewModel" and "NotesViewModel" capture user input and translate them into commands executed by "DocManager".

Title: UI to Command Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User drags a note"]
    end

    subgraph "Code Entity Space"
        NotesVM["NotesViewModel"]
        State["NoteMoveEditState"]
        DocMan["DocManager"]
        Cmd["MoveNoteCommand"]
        Proj["UProject"]

        UserAction --> NotesVM
        NotesVM --> State
        State -- "StartUndoGroup()" --> DocMan
        State -- "ExecuteCmd()" --> DocMan
        DocMan --> Cmd
        Cmd -- "Execute()" --> Proj
        State -- "EndUndoGroup()" --> DocMan
    end
```
Sources: [OpenUtau/ViewModels/NotesViewModelHitTest.cs:60-65](), [OpenUtau/Views/NoteEditStates.cs:141-162](), [OpenUtau.Core/DocManager.cs:120-135]()

---

## Note Batch Edits & Macros

Batch operations allow for large-scale modifications of notes and expressions. These are implemented via the `BatchEdit` interface. OpenUtau supports both built-in macros (like Quantize and AutoLegato) and legacy UTAU plugins.

### Built-in Macros
Common operations are defined in `NoteBatchEdits.cs`, including:
*   **Quantize**: Aligns note positions and durations to a grid [OpenUtau.Core/Editing/NoteBatchEdits.cs:141-169]().
*   **AutoLegato**: Closes gaps between consecutive notes [OpenUtau.Core/Editing/NoteBatchEdits.cs:171-180]().
*   **Transpose**: Shifts the pitch of selected notes [OpenUtau.Core/Editing/NoteBatchEdits.cs:120-139]().

### Legacy Plugin Support
OpenUtau can run classic UTAU `.exe` and `.py` plugins by exporting the current selection to a temporary files, executing the plugin, and re-importing the results [OpenUtau.Core/DocManager.cs:58-68]().

For details on creating batch edits or the plugin runner, see **[Note Batch Edits & Macros](#7.2)**.

---

## Lyrics & Phonetic Assistant

Lyric editing in OpenUtau ranges from simple inline text entry to advanced bulk processing and phonetic hinting.

### Lyric Utilities
*   **LyricBox**: An inline editor within the piano roll for quick modifications [OpenUtau/ViewModels/NotesViewModelHitTest.cs:60-65]().
*   **Batch Lyric Edits**: Classes like `AddTailNote` or `RemoveTailNote` allow for mass modification of lyrics based on patterns [OpenUtau.Core/Editing/NoteBatchEdits.cs:9-73]().
*   **Phonetic Assistant**: A specialized tool for mapping lyrics to specific phonemes based on the selected singer's capabilities.

For details on the lyric input system and the Phonetic Assistant, see **[Lyrics & Phonetic Assistant](#7.3)**.

### Lyric and Expression Processing
This diagram shows how user input for lyrics and expressions (like curves) flows through the system.

Title: Lyric and Curve Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        LyricInput["User types 'ka'"]
        CurveDraw["User draws PITD curve"]
    end

    subgraph "Code Entity Space"
        Note["UNote"]
        UCurve["UCurve"]
        ExpCanvas["ExpressionCanvas"]
        DocMan["DocManager"]

        LyricInput --> Note
        CurveDraw --> ExpCanvas
        ExpCanvas -- "Set(x, y)" --> UCurve
        UCurve -- "Simplify()" --> UCurve
        Note -- "ExecuteCmd" --> DocMan
    end
```
Sources: [OpenUtau.Core/Ustx/UCurve.cs:80-100](), [OpenUtau/Controls/PhonemeCanvas.cs:136-150](), [OpenUtau.Core/Editing/NoteBatchEdits.cs:35-40]()

---

## Summary Table of Editing Entities

| Entity | Role | Key File |
| :--- | :--- | :--- |
| `DocManager` | Centralized command execution and undo/redo state. | [OpenUtau.Core/DocManager.cs]() |
| `NotesViewModel` | Manages the UI state for note selection and editing tools. | [OpenUtau/ViewModels/NotesViewModelHitTest.cs]() |
| `NoteEditState` | Encapsulates logic for specific mouse interactions (Move, Resize). | [OpenUtau/Views/NoteEditStates.cs]() |
| `BatchEdit` | Interface for automated multi-note modifications. | [OpenUtau.Core/Editing/NoteBatchEdits.cs]() |
| `UCurve` | Represents continuous expression data (e.g., Pitch, Dynamics). | [OpenUtau.Core/Ustx/UCurve.cs]() |
| `ExpressionCanvas` | The UI component responsible for rendering and editing curves. | [OpenUtau/Controls/PhonemeCanvas.cs]() |

Sources: [OpenUtau.Core/DocManager.cs:25](), [OpenUtau/ViewModels/NotesViewModelHitTest.cs:60](), [OpenUtau/Views/NoteEditStates.cs:44](), [OpenUtau.Core/Editing/NoteBatchEdits.cs:9](), [OpenUtau.Core/Ustx/UPart.cs:46](), [OpenUtau/Controls/PhonemeCanvas.cs:16]()

---

# Page: Command Pattern & Undo/Redo

# Command Pattern & Undo/Redo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/Commands/PartCommands.cs](OpenUtau.Core/Commands/PartCommands.cs)
- [OpenUtau.Core/Commands/ProjectCommands.cs](OpenUtau.Core/Commands/ProjectCommands.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Ustx/UExpression.cs](OpenUtau.Core/Ustx/UExpression.cs)
- [OpenUtau/Styles/Styles.axaml](OpenUtau/Styles/Styles.axaml)
- [OpenUtau/ViewModels/ExpressionsViewModel.cs](OpenUtau/ViewModels/ExpressionsViewModel.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)
- [OpenUtau/Views/ExpressionsDialog.axaml](OpenUtau/Views/ExpressionsDialog.axaml)
- [OpenUtau/Views/ExpressionsDialog.axaml.cs](OpenUtau/Views/ExpressionsDialog.axaml.cs)
- [OpenUtau/Views/NoteDefaultsDialog.axaml](OpenUtau/Views/NoteDefaultsDialog.axaml)
- [OpenUtau/Views/PartEditStates.cs](OpenUtau/Views/PartEditStates.cs)

</details>



The Command Pattern is the backbone of OpenUtau's data integrity and user interaction model. It ensures that every modification to the project state is traceable, reversible, and capable of triggering necessary background processes like re-phonemization or re-rendering.

## DocManager

`DocManager` is a singleton class that acts as the central coordinator for the project state and the undo/redo mechanism [OpenUtau.Core/DocManager.cs:25-25](). It maintains the primary `UProject` instance and manages the lifecycle of all commands.

### Undo/Redo Queues
`DocManager` maintains two `Deque<UCommandGroup>` collections: `undoQueue` and `redoQueue` [OpenUtau.Core/DocManager.cs:124-125](). 
- When a command is executed, it is added to the current `undoGroup`.
- When an undo group is ended, it is pushed onto the `undoQueue`.
- If the queue exceeds a predefined limit (default 100), the oldest commands are dropped to manage memory.

### Atomic Undo: UCommandGroup
Instead of storing individual `UCommand` objects in the history, OpenUtau wraps them in `UCommandGroup` [OpenUtau.Core/DocManager.cs:126-126](). This allows multiple related operations (e.g., moving 50 selected notes) to be treated as a single atomic action by the user.

### Key Functions
| Function | Description |
| :--- | :--- |
| `ExecuteCmd(UCommand cmd)` | Executes the command immediately and adds it to the active `undoGroup` [OpenUtau.Core/DocManager.cs:199-212](). |
| `StartUndoGroup(string key)` | Begins a new atomic block of commands. Subsequent `ExecuteCmd` calls belong to this group [OpenUtau.Core/DocManager.cs:177-183](). |
| `EndUndoGroup()` | Closes the current group and pushes it to the `undoQueue` [OpenUtau.Core/DocManager.cs:185-197](). |
| `Undo()` / `Redo()` | Pops a group from one queue, calls `Unexecute()`/`Execute()` on its internal commands, and pushes it to the opposite queue. |

**Sources:** [OpenUtau.Core/DocManager.cs:25-212]()

---

## Command Execution Flow

The following diagram illustrates how a UI interaction (like moving a note) travels through the system.

### Data Flow: Note Movement
```mermaid
sequenceDiagram
    participant UI as NoteMoveEditState
    participant DM as DocManager
    participant CMD as MoveNoteCommand
    participant Proj as UProject/UPart
    participant SUB as ICmdSubscriber (NotesViewModel)

    UI->>DM: StartUndoGroup("command.note.move")
    Note over UI: User drags mouse...
    UI->>DM: ExecuteCmd(MoveNoteCommand)
    DM->>CMD: Execute()
    CMD->>Proj: Update note.position & note.tone
    DM->>DM: Validate Project (Phonemizer/Timing)
    DM->>SUB: OnNext(UCommand) / Publish
    SUB->>UI: InvalidateVisual()
    UI->>DM: EndUndoGroup()
```
**Sources:** [OpenUtau/Views/PartEditStates.cs:141-210](), [OpenUtau.Core/DocManager.cs:199-212](), [OpenUtau.Core/Commands/NoteCommands.cs:84-115]()

---

## Command Types

OpenUtau categorizes commands based on the data entities they affect. All commands derive from the `UCommand` base class.

### 1. NoteCommands
Used for manipulating `UNote` objects within a `UVoicePart`.
- `AddNoteCommand` / `RemoveNoteCommand`: Handles addition/deletion and updates the parent part's duration if necessary [OpenUtau.Core/Commands/NoteCommands.cs:24-82]().
- `MoveNoteCommand`: Changes `position` and `tone`. It must remove and re-add the note to the `SortedSet<UNote>` in `UPart` to maintain sort order [OpenUtau.Core/Commands/NoteCommands.cs:84-115]().
- `ResizeNoteCommand`: Changes note `duration` [OpenUtau.Core/Commands/NoteCommands.cs:117-158]().

### 2. ExpCommands (Expressions)
Handles both discrete note expressions and continuous curves.
- `SetNoteExpressionCommand`: Sets values for expressions like `VEL`, `CLR`, or `ALT` [OpenUtau.Core/Commands/ExpCommands.cs:23-49]().
- `SetPhonemeExpressionCommand`: Targets specific phonemes within a note [OpenUtau.Core/Commands/ExpCommands.cs:88-124]().
- `PitchExpCommand`: Base for pitch-related changes, including `DeletePitchPointCommand` and `ChangePitchPointShapeCommand` [OpenUtau.Core/Commands/ExpCommands.cs:141-173]().

### 3. Part & Track Commands
- `AddPartCommand` / `RemovePartCommand`: Manages `UPart` instances within the `UProject` [OpenUtau.Core/Commands/PartCommands.cs:17-29]().
- `MovePartCommand`: Changes a part's position and track number [OpenUtau.Core/Commands/PartCommands.cs:31-50]().
- `ResizeVoicePartCommand` / `ResizeWavePartCommand`: Adjusts the duration of voice or wave parts [OpenUtau.Core/Commands/PartCommands.cs:52-123]().
- `PartFadeInCommand` / `PartFadeOutCommand`: Modifies fade properties of wave parts [OpenUtau.Core/Commands/PartCommands.cs:125-159]().
- `RenamePartCommand`: Changes the name of a part [OpenUtau.Core/Commands/PartCommands.cs:161-170]().
- `ReplacePartCommand`: Replaces one part with another [OpenUtau.Core/Commands/PartCommands.cs:172-182]().
- `TrackCommand`: Changes track-level properties like `Singer`, `Phonemizer`, or `Mute/Solo` status.

### 4. Project Commands
These commands modify global project properties.
- `BpmCommand`: Changes the project's master BPM [OpenUtau.Core/Commands/ProjectCommands.cs:13-23]().
- `AddTempoChangeCommand` / `DelTempoChangeCommand`: Manages tempo changes at specific ticks [OpenUtau.Core/Commands/ProjectCommands.cs:25-69]().
- `AddTimeSigCommand` / `DelTimeSigCommand`: Manages time signature changes at specific bars [OpenUtau.Core/Commands/ProjectCommands.cs:71-119]().
- `TimeSignatureCommand`: Changes the project's master time signature [OpenUtau.Core/Commands/ProjectCommands.cs:121-141]().
- `KeyCommand`: Changes the project's key [OpenUtau.Core/Commands/ProjectCommands.cs:143-153]().
- `ConfigureExpressionsCommand`: Modifies project or track-level expression descriptors [OpenUtau.Core/Commands/ProjectCommands.cs:155-182]().

### 5. Notifications
Special commands that do not modify data but trigger UI updates or background tasks. They inherit from `UNotification` [OpenUtau.Core/Commands/Notifications.cs:5-11]().
- `ErrorMessageNotification`: Displays error messages [OpenUtau.Core/Commands/Notifications.cs:13-37]().
- `LoadingNotification`: Indicates loading progress [OpenUtau.Core/Commands/Notifications.cs:39-55]().
- `LoadPartNotification` / `LoadProjectNotification` / `SaveProjectNotification`: Signals changes in project/part loading/saving status [OpenUtau.Core/Commands/Notifications.cs:57-80]().
- `ValidateProjectNotification`: Triggers project validation [OpenUtau.Core/Commands/Notifications.cs:82-84]().
- `PhonemizedNotification`: Indicates that phonemization is complete [OpenUtau.Core/Commands/Notifications.cs:86-88]().
- `SelectExpressionNotification`: Notifies UI to select an expression [OpenUtau.Core/Commands/Notifications.cs:90-100]().
- `SetPlayPosTickNotification` / `SeekPlayPosTickNotification`: Controls the playhead position [OpenUtau.Core/Commands/Notifications.cs:103-114](), [OpenUtau.Core/Commands/Notifications.cs:131-139]().
- `SetRangeSelectionNotification`: Notifies UI about range selection changes [OpenUtau.Core/Commands/Notifications.cs:119-128]().
- `ProgressBarNotification`: Updates progress bars [OpenUtau.Core/Commands/Notifications.cs:142-151]().
- `VolumeChangeNotification` / `PanChangeNotification`: Signals changes in track volume or pan [OpenUtau.Core/Commands/Notifications.cs:153-173]().
- `SoloTrackNotification`: Indicates a track's solo status change [OpenUtau.Core/Commands/Notifications.cs:175-182]().
- `SingersChangedNotification` / `SingersRefreshedNotification`: Notifies about changes in singer data [OpenUtau.Core/Commands/Notifications.cs:184-191]().

**Sources:** [OpenUtau.Core/Commands/NoteCommands.cs:1-170](), [OpenUtau.Core/Commands/ExpCommands.cs:1-173](), [OpenUtau.Core/Commands/PartCommands.cs:1-182](), [OpenUtau.Core/Commands/ProjectCommands.cs:1-182](), [OpenUtau.Core/Commands/Notifications.cs:1-215]()

---

## Validation & Subscription Model

### Project Validation
When a command is executed, `DocManager` triggers a validation pass. Each command provides `ValidateOptions` indicating what needs to be updated [OpenUtau.Core/DocManager.cs:18-23]().
- **SkipTiming**: If false, the `TimeAxis` recalculates tick-to-millisecond mappings.
- **SkipPhonemizer**: If false, the `Phonemizer` is re-run for the affected part [OpenUtau.Core/Ustx/UPart.cs:117-162]().

### ICmdSubscriber & Publishing
Classes like `PlaybackViewModel` implement `ICmdSubscriber` [OpenUtau.App.ViewModels/PlaybackViewModel.cs:9-9](). 
1. UI components register themselves via `DocManager.Inst.AddSubscriber(this)`.
2. After a command executes, `DocManager` calls `OnNext(UCommand)` on all subscribers.
3. The subscriber checks the command type and refreshes relevant UI elements (e.g., calling `RaisePropertyChanged` for `PlaybackViewModel` [OpenUtau.App.ViewModels/PlaybackViewModel.cs:87-103]()) or performing actions (e.g., `RenderEngine` executing a `ProgressBarNotification` [OpenUtau.Core/Render/RenderEngine.cs:30-33]()).

### Entity Mapping: Command to Code
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Move these notes'"]
        B["'Change lyric'"]
        C["'Draw pitch curve'"]
        D["'Change project BPM'"]
        E["'Show progress bar'"]
    end

    subgraph "Code Entity Space"
        A --> CMD1["MoveNoteCommand (OpenUtau.Core/Commands/NoteCommands.cs)"]
        B --> CMD2["ChangeNoteLyricCommand (OpenUtau.Core/Commands/NoteCommands.cs)"]
        C --> CMD3["SetCurveCommand (OpenUtau.Core/Commands/ExpCommands.cs)"]
        D --> CMD4["BpmCommand (OpenUtau.Core/Commands/ProjectCommands.cs)"]
        E --> CMD5["ProgressBarNotification (OpenUtau.Core/Commands/Notifications.cs)"]
        
        CMD1 --> EXEC["DocManager.ExecuteCmd() (OpenUtau.Core/DocManager.cs)"]
        CMD2 --> EXEC
        CMD3 --> EXEC
        CMD4 --> EXEC
        CMD5 --> EXEC
        
        EXEC --> UNDO["undoQueue (Deque<UCommandGroup>) (OpenUtau.Core/DocManager.cs)"]
        EXEC --> VAL["UPart.Validate() (OpenUtau.Core/Ustx/UPart.cs)"]
        VAL --> PHON["PhonemizerRunner (OpenUtau.Core/DocManager.cs)"]
        EXEC --> SUB["ICmdSubscriber.OnNext() (e.g., PlaybackViewModel.OnNext)"]
    end
```
**Sources:** [OpenUtau.Core/DocManager.cs:124-135](), [OpenUtau.Core/Ustx/UPart.cs:95-116](), [OpenUtau.App.ViewModels/PlaybackViewModel.cs:87-103](), [OpenUtau.Core/Render/RenderEngine.cs:30-33]()

---

## Batch Operations
Batch edits (Macros) leverage the command pattern to perform complex transformations while remaining undoable. A `BatchEdit` implementation wraps its logic inside a `StartUndoGroup` and `EndUndoGroup` block [OpenUtau.Core/Editing/NoteBatchEdits.cs:35-40]().

Example: `QuantizeNotes` calculates the new positions for all selected notes and issues a series of `MoveNoteCommand` and `ResizeNoteCommand` calls within a single group [OpenUtau.Core/Editing/NoteBatchEdits.cs:141-169]().

**Sources:** [OpenUtau.Core/Editing/NoteBatchEdits.cs:9-169](), [OpenUtau.Core/Editing/ResetBatchEdits.cs:84-101]()

---

# Page: Note Batch Edits & Macros

# Note Batch Edits & Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/IPlugin.cs](OpenUtau.Core/Classic/IPlugin.cs)
- [OpenUtau.Core/Classic/Plugin.cs](OpenUtau.Core/Classic/Plugin.cs)
- [OpenUtau.Core/Classic/PluginLoader.cs](OpenUtau.Core/Classic/PluginLoader.cs)
- [OpenUtau.Core/Classic/PluginRunner.cs](OpenUtau.Core/Classic/PluginRunner.cs)
- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/Editing/LyricBatchEdits.cs](OpenUtau.Core/Editing/LyricBatchEdits.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/Editing/ResetBatchEdits.cs](OpenUtau.Core/Editing/ResetBatchEdits.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau.Test/Classic/PluginRunnerTest.cs](OpenUtau.Test/Classic/PluginRunnerTest.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/PasteParamViewModel.cs](OpenUtau/ViewModels/PasteParamViewModel.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)
- [OpenUtau/Views/PasteParamDialog.axaml](OpenUtau/Views/PasteParamDialog.axaml)
- [OpenUtau/Views/PasteParamDialog.axaml.cs](OpenUtau/Views/PasteParamDialog.axaml.cs)

</details>



Note batch edits and macros in OpenUtau provide automated ways to manipulate note properties, lyrics, and pitch data. This system encompasses internal C# batch edits, specialized lyric transformations, and a compatibility layer for classic UTAU plugins.

## BatchEdit Interface

The core of the batch editing system is the `BatchEdit` interface. Any class implementing this interface can be discovered and executed by the `DocManager`.

*   **Interface Definition**: `OpenUtau.Core.Editing.BatchEdit` [OpenUtau.Core/Editing/NoteBatchEdits.cs:8-42]().
*   **Discovery**: `DocManager` searches for classes implementing `BatchEdit` in both the builtin plugin DLL and external DLLs in the `Plugins` directory [OpenUtau.Core/DocManager.cs:97-104]().
*   **Execution**: Macros typically run within a `UCommandGroup` to ensure that complex multi-note changes can be undone in a single step [OpenUtau.Core/Editing/NoteBatchEdits.cs:35-40]().

### Macro Execution Flow

The following diagram illustrates how a batch edit (macro) is triggered and how it interacts with the data model.

**Macro Execution Sequence**
```mermaid
sequenceDiagram
    participant UI as "NotesViewModel / PianoRoll"
    participant DM as "DocManager"
    participant BE as "BatchEdit Implementation"
    participant CMD as "UCommand / NoteCommands"

    UI->>BE: Run(project, part, selectedNotes, docManager)
    BE->>DM: StartUndoGroup("command.batch.note")
    loop For each note in selection
        BE->>CMD: Create Command (e.g., MoveNoteCommand)
        BE->>DM: ExecuteCmd(CMD)
    end
    BE->>DM: EndUndoGroup()
    DM->>UI: Publish(NotesRefreshEvent)
```
Sources: [OpenUtau.Core/Editing/NoteBatchEdits.cs:20-41](), [OpenUtau.Core/DocManager.cs:121-134](), [OpenUtau/ViewModels/NotesViewModel.cs:122-135]()

---

## Built-in Macros

### Quantize & AutoLegato
*   **QuantizeNotes**: Aligns note positions and durations to a specified tick value using `MoveNoteCommand` and `ResizeNoteCommand` [OpenUtau.Core/Editing/NoteBatchEdits.cs:141-169]().
*   **AutoLegato**: Adjusts the duration of selected notes so that each note's end aligns exactly with the next note's start [OpenUtau.Core/Editing/NoteBatchEdits.cs:171-180]().

### Pitch Macros (BakePitch)
*   **BakePitch**: Converts calculated pitch curves into manual pitch points. It utilizes the **Ramer-Douglas-Peucker algorithm** (implemented in `UCurve.Simplify`) to reduce the number of points while maintaining the curve's shape within a specified tolerance [OpenUtau.Core/Ustx/UCurve.cs:120-156]().

### Lyric Batch Edits
Lyric transformations often inherit from `SingleNoteLyricEdit`, which abstracts the loop over selected notes [OpenUtau.Core/Editing/LyricBatchEdits.cs:9-22]().

| Macro | Functionality | Implementation Detail |
| :--- | :--- | :--- |
| **RomajiToHiragana** | Converts Japanese romaji to hiragana | Uses `WanaKanaNet` [OpenUtau.Core/Editing/LyricBatchEdits.cs:24-40]() |
| **HiraganaToRomaji** | Converts Japanese hiragana to romaji | Uses `WanaKanaNet` [OpenUtau.Core/Editing/LyricBatchEdits.cs:42-46]() |
| **JapaneseVCVtoCV** | Converts Japanese VCV lyrics to CV | Checks for "X Y" pattern [OpenUtau.Core/Editing/LyricBatchEdits.cs:48-60]() |
| **RemoveToneSuffix** | Removes pitch suffixes (e.g., "C4") | Regex: `_?[A-G](#|b)?[1-7]` [OpenUtau.Core/Editing/LyricBatchEdits.cs:63-71]() |
| **RemoveLetterSuffix** | Removes trailing letters from lyrics | Iterates from end, checks `ShouldRemove` [OpenUtau.Core/Editing/LyricBatchEdits.cs:73-86]() |
| **MoveSuffixToVoiceColor** | Moves lyric suffixes to Voice Color expressions | Maps `Singer.Subbanks` to `CLR` [OpenUtau.Core/Editing/LyricBatchEdits.cs:88-148]() |
| **RemovePhoneticHint** | Removes phonetic hints (e.g., `[a]`) from lyrics | Uses `phoneticHintPattern` regex [OpenUtau.Core/Editing/LyricBatchEdits.cs:150-160]() |
| **DashToPlus** | Replaces "-" with "+" in lyrics | Simple string replacement [OpenUtau.Core/Editing/LyricBatchEdits.cs:162-166]() |

### ResetBatchEdits
The `ResetExpressionsCommand` is used to clear all phoneme expressions from a note [OpenUtau.Core/Commands/ExpCommands.cs:127-139](). This is typically exposed through a "Reset" option in the UI.

### PasteParam
The `PasteParamDialog` allows users to selectively paste specific note properties (Pitch, Vibrato, Expressions) from the clipboard to selected notes [OpenUtau/Views/PasteParamDialog.axaml:1-23](). It uses `PasteParamViewModel` to manage the selection of parameters to be applied [OpenUtau/ViewModels/PasteParamViewModel.cs]().

Sources:
- [OpenUtau.Core/Editing/NoteBatchEdits.cs]()
- [OpenUtau.Core/Editing/LyricBatchEdits.cs]()
- [OpenUtau.Core/Commands/ExpCommands.cs:127-139]()
- [OpenUtau/Views/PasteParamDialog.axaml:1-23]()
- [OpenUtau/ViewModels/PasteParamViewModel.cs]()

---

## Classic UTAU Plugins

OpenUtau supports legacy `.exe` and `.bat` plugins designed for the original UTAU software. This is handled by the `PluginRunner` and `PluginLoader`.

### Plugin Architecture

**Classic Plugin Entity Mapping**
```mermaid
classDiagram
    class IPlugin {
        <<interface>>
        +Run(tempFile)
    }
    class Plugin {
        +String Name
        +String Executable
        +bool AllNotes
        +bool UseShell
        +String Encoding
        +String Shortcut
        +Run(tempFile)
    }
    class PluginLoader {
        +LoadAll(path)
    }
    class PluginRunner {
        +Execute(project, part, first, last, plugin)
    }
    class Ust {
        +WritePlugin()
        +ParsePlugin()
    }

    IPlugin <|.. Plugin
    PluginRunner ..> IPlugin : Executes
    PluginRunner ..> Ust : IO Dispatch
    Plugin ..> "Process" : System.Diagnostics
```
Sources: [OpenUtau.Core/Classic/Plugin.cs:7-43](), [OpenUtau.Core/Classic/PluginRunner.cs:12-48](), [OpenUtau.Core/Classic/PluginLoader.cs]()

### Execution Logic
1.  **Preparation**: `Ust.WritePlugin` exports the selected notes into a temporary `.tmp` file using the legacy UST format [OpenUtau.Core/Classic/PluginRunner.cs:53-54]().
2.  **Process Execution**: `Plugin.Run` launches the executable. On non-Windows systems, it uses `Wine` if configured in `Preferences` [OpenUtau.Core/Classic/Plugin.cs:17-39]().
3.  **Hash Verification**: The system calculates an MD5 hash of the temp file before and after execution to detect if the plugin made any changes [OpenUtau.Core/Classic/PluginRunner.cs:55-58]().
4.  **Parsing & Integration**: If changed, `Ust.ParsePlugin` reads the modified file. `PluginRunner` then generates a `RemoveNoteCommand` for the old notes and an `AddNoteCommand` for the new ones [OpenUtau.Core/Classic/PluginRunner.cs:64-68]().

### Implementation Details
*   **Encoding**: Classic plugins often require specific encodings (usually `shift_jis`). The `Plugin` class allows setting this per-plugin [OpenUtau.Core/Classic/Plugin.cs:12-15]().
*   **Undo Integration**: All changes from a legacy plugin are wrapped in a single `UCommandGroup` named `command.batch.plugin` [OpenUtau.Core/Classic/PluginRunner.cs:23-26]().

Sources:
- [OpenUtau.Core/Editing/NoteBatchEdits.cs]()
- [OpenUtau.Core/Editing/LyricBatchEdits.cs]()
- [OpenUtau.Core/Classic/Plugin.cs]()
- [OpenUtau.Core/Classic/PluginRunner.cs]()
- [OpenUtau.Core/DocManager.cs]()
- [OpenUtau.Core/Ustx/UCurve.cs]()
- [OpenUtau/ViewModels/NotesViewModel.cs]()

---

# Page: Lyrics & Phonetic Assistant

# Lyrics & Phonetic Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerFilipinoPhonemizer.cs](OpenUtau.Core/DiffSinger/Phonemizers/DiffSingerFilipinoPhonemizer.cs)
- [OpenUtau.Core/G2p/Data/Resources.Designer.cs](OpenUtau.Core/G2p/Data/Resources.Designer.cs)
- [OpenUtau.Core/G2p/Data/Resources.resx](OpenUtau.Core/G2p/Data/Resources.resx)
- [OpenUtau.Core/G2p/Data/g2p-fil.zip](OpenUtau.Core/G2p/Data/g2p-fil.zip)
- [OpenUtau.Core/G2p/FilipinoG2p.cs](OpenUtau.Core/G2p/FilipinoG2p.cs)
- [OpenUtau.Core/Util/LyricsHelper.cs](OpenUtau.Core/Util/LyricsHelper.cs)
- [OpenUtau.Core/Util/NotePresets.cs](OpenUtau.Core/Util/NotePresets.cs)
- [OpenUtau.Core/Util/SplitLyrics.cs](OpenUtau.Core/Util/SplitLyrics.cs)
- [OpenUtau.Plugin.Builtin/CantoneseCVVCPhonemizer.cs](OpenUtau.Plugin.Builtin/CantoneseCVVCPhonemizer.cs)
- [OpenUtau.Test/Core/Util/SplitLyricsTest.cs](OpenUtau.Test/Core/Util/SplitLyricsTest.cs)
- [OpenUtau/Controls/ExpSelector.axaml](OpenUtau/Controls/ExpSelector.axaml)
- [OpenUtau/Controls/LyricBox.axaml](OpenUtau/Controls/LyricBox.axaml)
- [OpenUtau/ViewModels/LyricBoxViewModel.cs](OpenUtau/ViewModels/LyricBoxViewModel.cs)
- [OpenUtau/ViewModels/LyricsReplaceViewModel.cs](OpenUtau/ViewModels/LyricsReplaceViewModel.cs)
- [OpenUtau/ViewModels/LyricsViewModel.cs](OpenUtau/ViewModels/LyricsViewModel.cs)
- [OpenUtau/ViewModels/NoteDefaultsViewModel.cs](OpenUtau/ViewModels/NoteDefaultsViewModel.cs)
- [OpenUtau/ViewModels/PhoneticAssistantViewModel.cs](OpenUtau/ViewModels/PhoneticAssistantViewModel.cs)
- [OpenUtau/Views/LyricsDialog.axaml](OpenUtau/Views/LyricsDialog.axaml)
- [OpenUtau/Views/LyricsDialog.axaml.cs](OpenUtau/Views/LyricsDialog.axaml.cs)
- [OpenUtau/Views/LyricsReplaceDialog.axaml.cs](OpenUtau/Views/LyricsReplaceDialog.axaml.cs)
- [OpenUtau/Views/TrackColorDialog.axaml](OpenUtau/Views/TrackColorDialog.axaml)

</details>



The Lyrics and Phonetic Assistant subsystem manages the transformation of raw text into singable lyrics and provides tools for batch lyric manipulation. This includes bulk input via dialogs, regex-based replacement, and an "Active Lyric Helper" system that provides real-time conversion (e.g., Romaji to Hiragana) during manual entry.

## Lyrics Dialog & Split Logic

The `LyricsDialog` allows users to input lyrics for multiple notes at once. It utilizes a sophisticated splitting utility to map a single string of text to a sequence of notes based on linguistic rules.

### SplitLyrics Utility
The `SplitLyrics` class handles the conversion between a space-delimited string and a list of lyric tokens [OpenUtau.Core/Util/SplitLyrics.cs:8-8](). It uses several regular expressions to identify character types:
*   `whitespace`: Matches standard separators like spaces or tabs [OpenUtau.Core/Util/SplitLyrics.cs:9-9]().
*   `standalone`: Identifies CJK Unified Ideographs, Hiragana, Katakana, and Hangul Syllables which typically represent one syllable per character [OpenUtau.Core/Util/SplitLyrics.cs:10-11]().
*   `contracted`: Identifies Japanese small kana (yoon) that should be attached to the preceding character [OpenUtau.Core/Util/SplitLyrics.cs:12-12]().

The `Split` method iterates through text elements using `StringInfo.GetTextElementEnumerator` to ensure correct handling of multi-byte characters [OpenUtau.Core/Util/SplitLyrics.cs:20-21]().

### Bulk Input Workflow
The `LyricsViewModel` manages the state of the bulk entry process. It supports a "Live Preview" mode where changes in the dialog are immediately applied to the project via the `DocManager` undo group [OpenUtau/ViewModels/LyricsViewModel.cs:23-27]().

| Feature | Implementation |
| :--- | :--- |
| **Live Preview** | `DocManager.Inst.RollBackUndoGroup()` is called before applying new `ChangeNoteLyricCommand` instances to maintain a single undo state [OpenUtau/ViewModels/LyricsViewModel.cs:54-63](). |
| **Selection Scope** | Can apply to either the entire part or only the selected notes based on `ApplySelection` [OpenUtau/ViewModels/LyricsViewModel.cs:66-74](). |
| **Separators** | Supports spaces, commas, quotes, and newlines as delimiters [OpenUtau/Views/LyricsDialog.axaml:25-47](). |

**Sources:** [OpenUtau.Core/Util/SplitLyrics.cs:8-88](), [OpenUtau/ViewModels/LyricsViewModel.cs:10-93](), [OpenUtau/Views/LyricsDialog.axaml:1-71]().

## LyricBox Inline Editor

The `LyricBox` is the primary interface for editing lyrics and phoneme aliases directly on the piano roll canvas. It provides an intelligent suggestion system and integrates with the `ActiveLyricsHelper`.

### Data Flow: Lyric Suggestions
The `LyricBoxViewModel` fetches suggestions from two sources: the current singer's OTO (alias) list and the `ActiveLyricsHelper` [OpenUtau/ViewModels/LyricBoxViewModel.cs:43-76]().

```mermaid
graph TD
    Input["PART_Box (TextBox)"]
    List["PART_Suggestions (ListBox)"]
    Update["LyricBoxViewModel.UpdateSuggestion()"]
    Suggestions["LyricBoxViewModel.Suggestions"]
    ALH["ActiveLyricsHelper.Inst.Current"]
    Singer["USinger.GetSuggestions()"]

    Input -- "Text Changed" --> Update
    Update -- "Query" --> ALH
    Update -- "Query (Async Task)" --> Singer
    ALH -- "Converted Text" --> Suggestions
    Singer -- "OTO Aliases" --> Suggestions
    Suggestions -- "Data Binding" --> List
```
**Sources:** [OpenUtau/ViewModels/LyricBoxViewModel.cs:43-76](), [OpenUtau/Controls/LyricBox.axaml:12-38]().

### Editing Modes
The `LyricBox` operates in two modes determined by the `NoteOrPhoneme` property:
1.  **Lyric Mode**: Edits the `lyric` property of a `UNote`. It executes `ChangeNoteLyricCommand` [OpenUtau/ViewModels/LyricBoxViewModel.cs:101-101]().
2.  **Alias Mode**: Edits the `phoneme` property of a `UPhoneme` (phonetic hint). It executes `ChangePhonemeAliasCommand` [OpenUtau/ViewModels/LyricBoxViewModel.cs:98-98]().

**Sources:** [OpenUtau/ViewModels/LyricBoxViewModel.cs:82-104]().

## Active Lyrics Helper

The `ActiveLyricsHelper` is a singleton system that provides real-time translation of input text. It is primarily used to allow users to type in one script (e.g., Romaji) and have it automatically converted to another (e.g., Hiragana) within the `LyricBox` suggestions.

### Supported Helpers
Helpers implement the `ILyricsHelper` interface [OpenUtau.Core/Util/LyricsHelper.cs:9-12]().

| Helper Class | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `HiraganaLyricsHelper` | Romaji to Hiragana | Uses `WanaKanaNet` [OpenUtau.Core/Util/LyricsHelper.cs:54-59]() |
| `PinyinLyricsHelper` | Hanzi to Pinyin | Uses `Pinyin` library [OpenUtau.Core/Util/LyricsHelper.cs:61-66]() |
| `JyutpingLyricsHelper` | Hanzi to Jyutping | Uses `Pinyin.Jyutping` library [OpenUtau.Core/Util/LyricsHelper.cs:68-73]() |
| `G2pLyricsHelper` | Text to Phonemes | Abstract base for G2P-based helpers [OpenUtau.Core/Util/LyricsHelper.cs:75-88]() |

The `ActiveLyricsHelper` maintains a list of `Available` types and instantiates the one selected in `Preferences` [OpenUtau.Core/Util/LyricsHelper.cs:14-52]().

**Sources:** [OpenUtau.Core/Util/LyricsHelper.cs:1-135]().

## Phonetic Assistant

The `PhoneticAssistant` is a diagnostic and utility dialog that allows users to test G2P (Grapheme-to-Phoneme) conversions for various languages supported by OpenUtau.

### Architecture
The `PhoneticAssistantViewModel` dynamically instantiates `G2pPack` objects based on the user's selection in the UI [OpenUtau/ViewModels/PhoneticAssistantViewModel.cs:48-57](). It supports a wide range of languages including Arpabet (English), French, German, Russian, and Korean [OpenUtau/ViewModels/PhoneticAssistantViewModel.cs:27-40]().

The G2P data is stored as zipped resources in the `OpenUtau.Core` project and accessed via the `Resources` class [OpenUtau.Core/G2p/Data/Resources.Designer.cs:66-180]().

```mermaid
graph LR
    PAVM["PhoneticAssistantViewModel"]
    G2P["G2pPack (Instance)"]
    Res["OpenUtau.Core.G2p.Data.Resources (g2p-*.zip)"]
    UI["PhoneticAssistant View"]

    UI -- "Select Language" --> PAVM
    PAVM -- "Activator.CreateInstance(option.klass)" --> G2P
    G2P -- "Load Data" --> Res
    UI -- "Input Grapheme" --> PAVM
    PAVM -- "Query(Grapheme)" --> G2P
    G2P -- "string[] Phonemes" --> PAVM
    PAVM -- "Display" --> UI
```
**Sources:** [OpenUtau/ViewModels/PhoneticAssistantViewModel.cs:11-74](), [OpenUtau.Core/G2p/Data/Resources.resx:121-140](), [OpenUtau.Core/G2p/Data/Resources.Designer.cs:66-180]().

## Lyrics Replace Dialog

The `LyricsReplaceDialog` provides a batch operation interface for modifying lyrics using Regular Expressions.

### Features
*   **Regex Support**: Uses `Regex.Replace` to transform lyrics [OpenUtau/ViewModels/LyricsReplaceViewModel.cs:58-58]().
*   **Presets**: Includes built-in patterns for common tasks like removing alphabet characters, removing phonetic hints (text in brackets), or stripping UTAU-style tone suffixes [OpenUtau/ViewModels/LyricsReplaceViewModel.cs:16-23]().
*   **Preview**: Shows a comma-separated preview of how the lyrics will look after replacement before applying changes [OpenUtau/ViewModels/LyricsReplaceViewModel.cs:55-61]().

**Sources:** [OpenUtau/ViewModels/LyricsReplaceViewModel.cs:12-80](), [OpenUtau/Views/LyricsReplaceDialog.axaml.cs:7-37]().

---

# Page: Audio Analysis & Transcription

# Audio Analysis & Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Analysis/AudioSlicer.cs](OpenUtau.Core/Analysis/AudioSlicer.cs)
- [OpenUtau.Core/Analysis/Game.cs](OpenUtau.Core/Analysis/Game.cs)
- [OpenUtau.Core/Analysis/MidiExtractor.cs](OpenUtau.Core/Analysis/MidiExtractor.cs)
- [OpenUtau.Core/Analysis/Rmvpe.cs](OpenUtau.Core/Analysis/Rmvpe.cs)
- [OpenUtau.Core/Analysis/Some.cs](OpenUtau.Core/Analysis/Some.cs)
- [OpenUtau.Core/Analysis/TranscribedNote.cs](OpenUtau.Core/Analysis/TranscribedNote.cs)
- [OpenUtau.Core/Util/OS.cs](OpenUtau.Core/Util/OS.cs)
- [OpenUtau.Core/Util/Onnx.cs](OpenUtau.Core/Util/Onnx.cs)
- [OpenUtau/ViewModels/TranscribeViewModel.cs](OpenUtau/ViewModels/TranscribeViewModel.cs)
- [OpenUtau/Views/TranscribeDialog.axaml](OpenUtau/Views/TranscribeDialog.axaml)
- [OpenUtau/Views/TranscribeDialog.axaml.cs](OpenUtau/Views/TranscribeDialog.axaml.cs)

</details>



OpenUtau provides a comprehensive audio-to-MIDI transcription pipeline and pitch estimation system. This subsystem allows users to convert raw audio files into `UVoicePart` note data and extract high-resolution pitch curves from vocal recordings.

## Transcription Pipeline Architecture

The transcription system is built around the `MidiExtractor<TOptions>` abstract base class, which defines the workflow for converting waveforms into `TranscribedNote` objects.

### Core Components

*   **MidiExtractor**: The base class providing common logic for resampling, mono conversion, and chunk-based processing [OpenUtau.Core/Analysis/MidiExtractor.cs:10-155](). It also handles batching for models that support it [OpenUtau.Core/Analysis/MidiExtractor.cs:101-148]().
*   **AudioSlicer**: Used to split long audio files into smaller, manageable chunks based on silence detection to optimize inference performance [OpenUtau.Core/Analysis/AudioSlicer.cs](). It uses RMS (Root Mean Square) to detect silent regions [OpenUtau.Core/Analysis/AudioSlicer.cs:33-50]().
*   **TranscribedNote**: A simple data structure representing a detected note's duration (seconds), MIDI pitch, and voicing state [OpenUtau.Core/Analysis/TranscribedNote.cs:3-18]().
*   **TranscribeDialog & ViewModel**: The UI layer for selecting algorithms (SOME, GAME) and configuring inference parameters like sampling steps or thresholds [OpenUtau/ViewModels/TranscribeViewModel.cs:14-154]().

### Transcription Workflow

The following diagram illustrates the data flow from a raw `UWavePart` to a populated `UVoicePart`.

**Transcription Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["UWavePart (Audio)"] --> B["MidiExtractor.Transcribe"]
    end

    subgraph "Processing Space (MidiExtractor)"
        B --> C["ToMono / Resample"]
        C --> D["AudioSlicer.Slice"]
        D --> E{Algorithm?}
        E -- "SOME" --> F["Some.TranscribeWaveform"]
        E -- "GAME" --> G["Game.TranscribeWaveformBatch"]
    end

    subgraph "Inference Space (ONNX)"
        F --> H["some.onnx"]
        G --> I["encoder/segmenter/estimator.onnx"]
        H --> J["List&lt;TranscribedNote&gt;"]
        I --> J
    end

    subgraph "Output Space"
        J --> K["UVoicePart Creation"]
        K --> L["DocManager.ExecuteCmd"]
    end
```
**Sources:** [OpenUtau.Core/Analysis/MidiExtractor.cs:61-155](), [OpenUtau.Core/Analysis/Some.cs:53-87](), [OpenUtau.Core/Analysis/Game.cs:124-148]()

---

## Pitch Estimators

OpenUtau integrates several state-of-the-art pitch estimation models via ONNX Runtime. The `Onnx` utility class handles session creation and execution provider selection (CPU, DirectML, CoreML, NNAPI) based on OS and user preferences [OpenUtau.Core/Util/Onnx.cs:95-164]().

### SOME (Singing Oriented Music Extraction)
SOME is a streamlined model for note-level transcription. It outputs MIDI pitch, rest flags, and durations directly from the waveform [OpenUtau.Core/Analysis/Some.cs:53-80]().
*   **Config**: Defined in `some.yaml` [OpenUtau.Core/Analysis/Some.cs:40-48]().
*   **Implementation**: `Some : MidiExtractor<SomeOptions>` [OpenUtau.Core/Analysis/Some.cs:18](). It loads its ONNX model using `Onnx.getInferenceSession` [OpenUtau.Core/Analysis/Some.cs:49]().

### GAME
GAME is a more advanced diffusion-based (D3PM) transcriber that supports language-specific models and batching [OpenUtau.Core/Analysis/Game.cs:150-180]().
*   **Config**: Defined in `config.json` [OpenUtau.Core/Analysis/Game.cs:14-22]().
*   **Batching Strategy**: Optimized by sorting chunks by length to minimize padding overhead [OpenUtau.Core/Analysis/MidiExtractor.cs:98-135]().
*   **Parameters**: Supports `BoundaryThreshold`, `SamplingSteps`, and `ScoreThreshold` [OpenUtau.Core/Analysis/Game.cs:27-42]().
*   **Implementation**: `Game : MidiExtractor<GameOptions>` [OpenUtau.Core/Analysis/Game.cs:44](). It uses multiple ONNX sessions for encoder, segmenter, estimator, and bd2dur models [OpenUtau.Core/Analysis/Game.cs:111-114](). The core transcription logic involves a D3PM loop for segmentation [OpenUtau.Core/Analysis/Game.cs:153-173]().

### RMVPE (Robust MVPE)
RMVPE is primarily used for high-resolution pitch curve extraction rather than discrete note transcription.
*   **ApplyPitchFrom Workflow**: Used to extract a `PITD` (Pitch Deviation) curve from an audio track and apply it to an existing `UVoicePart` [OpenUtau.Core/Analysis/Rmvpe.cs:127-180](). The `RmvpeResult` class holds the estimated MIDI pitch array and provides methods to apply it to a `UVoicePart` [OpenUtau.Core/Analysis/Rmvpe.cs:14-131]().
*   **Post-processing**: Includes `MedianFilter` and `AdaptiveSmooth` to remove spikes and jitter from the raw pitch estimate [OpenUtau.Core/Analysis/Rmvpe.cs:37-64](). `FillShortGaps` is used to interpolate missing pitch points [OpenUtau.Core/Analysis/Rmvpe.cs:66-88]().

**Pitch Analysis Entities**
```mermaid
classDiagram
    class MidiExtractor {
        +Transcribe(project, wavePart)
        #TranscribeWaveform(samples)
        #TranscribeWaveformBatch(batch, options)
        +BatchingStrategy
    }
    class Some {
        -InferenceSession session
        +TranscribeWaveform()
        +IsInstalled()
    }
    class Game {
        -InferenceSession encoderSession
        -InferenceSession segmenterSession
        -InferenceSession estimatorSession
        -InferenceSession bd2durSession
        +TranscribeWaveformBatch()
        +IsInstalled()
        +LoadConfig()
    }
    class RmvpeResult {
        +double TimeStepSeconds
        +float[] MidiPitch
        +ApplyToPart(project, part)
        -MedianFilter(values)
        -AdaptiveSmooth(values)
        -FillShortGaps(points)
        -FlushPendingPoints(curve, points, totalPoints)
    }
    class Onnx {
        +getInferenceSession(modelPath)
        +getRunnerOptions()
        +getGpuInfo()
    }

    MidiExtractor <|-- Some
    MidiExtractor <|-- Game
    RmvpeResult ..> UVoicePart : applies curves to
    Some ..> Onnx : uses
    Game ..> Onnx : uses
```
**Sources:** [OpenUtau.Core/Analysis/Some.cs:18](), [OpenUtau.Core/Analysis/Game.cs:44](), [OpenUtau.Core/Analysis/Rmvpe.cs:14-131](), [OpenUtau.Core/Analysis/MidiExtractor.cs:10-155](), [OpenUtau.Core/Util/Onnx.cs:95-164]()

---

## UI Integration

The transcription feature is accessed via the Track View context menu on `UWavePart` objects.

### TranscribeDialog
The `TranscribeDialog` allows users to toggle between algorithms and configure RMVPE pitch extraction.
*   **Algorithm Toggle**: `SelectedAlgorithm` property in `TranscribeViewModel` [OpenUtau/ViewModels/TranscribeViewModel.cs:21](). The UI uses `RadioButton` controls bound to `UseSome` and `UseGame` properties [OpenUtau/Views/TranscribeDialog.axaml:37-46]().
*   **RMVPE Integration**: Users can check "Predict PITD" to run RMVPE alongside the MIDI transcription [OpenUtau/Views/TranscribeDialog.axaml.cs:31-54](). The `RmvpeCheck` checkbox and associated `TextBlock` are used for this [OpenUtau/Views/TranscribeDialog.axaml:53-70]().
*   **GAME Options**: A dedicated panel for GAME options (`GameOptionsVisible`) is shown when GAME is selected and available, allowing configuration of language, sampling steps, and thresholds [OpenUtau/Views/TranscribeDialog.axaml:75-153]().

### Command Execution
Once transcription is complete, the resulting notes are wrapped in a `UCommand` and executed via `DocManager` to support Undo/Redo [OpenUtau/Views/MainWindow.axaml.cs:83]().

| Feature | Class | Key Function |
| :--- | :--- | :--- |
| **Transcription Entry** | `MainWindow` | `PartTranscribeCommand` [OpenUtau/Views/MainWindow.axaml.cs:49]() |
| **Settings UI** | `TranscribeDialog` | `OnOkClicked` [OpenUtau/Views/TranscribeDialog.axaml.cs:17]() |
| **Model Check** | `Some` / `Game` | `IsInstalled()` [OpenUtau.Core/Analysis/Some.cs:31](), [OpenUtau.Core/Analysis/Game.cs:66]() |
| **Pitch Smoothing** | `RmvpeResult` | `FlushPendingPoints()` [OpenUtau.Core/Analysis/Rmvpe.cs:90-107]() |
| **ViewModel Logic** | `TranscribeViewModel` | `BuildGameOptions()`, `BuildBatchingStrategy()` [OpenUtau/ViewModels/TranscribeViewModel.cs:134-153]() |

**Sources:** [OpenUtau/Views/MainWindow.axaml.cs:80-86](), [OpenUtau/ViewModels/TranscribeViewModel.cs:86-131](), [OpenUtau.Core/Analysis/Rmvpe.cs:90-107](), [OpenUtau/Views/TranscribeDialog.axaml:37-153](), [OpenUtau/Views/TranscribeDialog.axaml.cs:31-54](), [OpenUtau/ViewModels/TranscribeViewModel.cs:134-153]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/OpenUtau.Core.csproj](OpenUtau.Core/OpenUtau.Core.csproj)
- [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj](OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj)
- [OpenUtau.Test/App/AppTest.cs](OpenUtau.Test/App/AppTest.cs)
- [OpenUtau.Test/Classic/VoicebankLoaderTest.cs](OpenUtau.Test/Classic/VoicebankLoaderTest.cs)
- [OpenUtau.Test/Core/USTx/UstxYamlTest.cs](OpenUtau.Test/Core/USTx/UstxYamlTest.cs)
- [OpenUtau.Test/OpenUtau.Test.csproj](OpenUtau.Test/OpenUtau.Test.csproj)
- [OpenUtau.Test/Plugins/PhonemizerTestBase.cs](OpenUtau.Test/Plugins/PhonemizerTestBase.cs)
- [OpenUtau/OpenUtau.csproj](OpenUtau/OpenUtau.csproj)

</details>



The OpenUtau test suite is designed to ensure the stability of the core engine, the accuracy of various language phonemizers, and the integrity of data serialization. The primary testing logic resides in the `OpenUtau.Test` project, which utilizes **xUnit** as the testing framework.

## Test Suite Structure

The testing infrastructure is divided into unit tests for core logic and specialized integration tests for phonemizer plugins.

| Project Area | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Phonemizer Tests** | Validates lyric-to-phoneme conversion across different languages and recording styles. | `OpenUtau.Test/Plugins/` |
| **Core Logic** | Tests for `TimeAxis`, `USTx` serialization, and G2P (Grapheme-to-Phoneme) logic. | `OpenUtau.Test/Core/` |
| **UI/App Tests** | Headless testing of application-level concerns. | `OpenUtau.Test/App/` |
| **Test Fixtures** | Mock voicebanks and USTx files used for consistent test results. | `OpenUtau.Test/Files/`, `OpenUtau.Test/Usts/` |

Sources: [OpenUtau.Test/OpenUtau.Test.csproj:30-39]()

## Running Tests

Tests can be executed via the .NET CLI or within an IDE (like Visual Studio or JetBrains Rider). Because OpenUtau is a cross-platform project, tests are configured to run on Windows, macOS, and Linux.

```bash
# Run all tests from the solution root
dotnet test OpenUtau.sln
```

The test project includes dependencies for `Avalonia.Headless.XUnit` to allow testing of UI-related components without requiring a physical display.

Sources: [OpenUtau.Test/OpenUtau.Test.csproj:1-28]()

## Phonemizer Testing Framework

A significant portion of the test suite is dedicated to validating phonemizers. This is handled by the `PhonemizerTestBase` class, which provides a standardized way to mock a singer and verify that a sequence of lyrics results in the expected phonetic aliases.

### Phonemizer Test Workflow

The diagram below illustrates how `PhonemizerTestBase` bridges the gap between raw test data and the `Phonemizer` API.

**Phonemizer Test Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Definition)"
        A["InlineData (Lyrics, Tones, Colors)"] --> B["RunPhonemizeTest()"]
    end

    subgraph "Code Entity Space (OpenUtau.Core & Plugins)"
        B --> C["VoicebankLoader.LoadVoicebank()"]
        C --> D["ClassicSinger"]
        D --> E["phonemizer.SetSinger()"]
        E --> F["phonemizer.Process()"]
        F --> G["Phonemizer.Result"]
    end

    subgraph "Verification"
        G --> H["Assert.Equal(expectedAliases, resultAliases)"]
    end

    B["RunPhonemizeTest()"] --- OpenUtauTestPluginsPhonemizerTestBase_RunPhonemizeTest["OpenUtau.Test/Plugins/PhonemizerTestBase.cs:35-43"]
    C["VoicebankLoader.LoadVoicebank()"] --- OpenUtauTestPluginsPhonemizerTestBase_LoadVoicebank["OpenUtau.Test/Plugins/PhonemizerTestBase.cs:51-55"]
    C["VoicebankLoader.LoadVoicebank()"] --- OpenUtauCoreClassicVoicebankLoader_LoadVoicebank["OpenUtau.Core/Classic/VoicebankLoader.cs:1-10"]
    F["phonemizer.Process()"] --- OpenUtauPluginBuiltinENtoJAPhonemizer_Process["OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:10"]
```
Sources: [OpenUtau.Test/Plugins/PhonemizerTestBase.cs:35-96]()

## Data Integrity and Serialization

OpenUtau relies heavily on YAML for its native project format (`.ustx`). The `UstxYamlTest` ensures that the `UNote` and `UProject` models serialize and deserialize correctly, maintaining precision for pitch points, expressions, and vibrato settings.

**Serialization Mapping**
```mermaid
classDiagram
    class UNote {
        +int position
        +int duration
        +string lyric
        +List~PitchPoint~ pitch
    }
    class Yaml_DefaultSerializer {
        +Serialize(object)
    }
    class UstxYamlTest {
        +UNoteSerializationTest()
        +UNoteDeserializationTest()
    }

    UstxYamlTest --> UNote : creates
    UstxYamlTest --> Yaml_DefaultSerializer : invokes
    Yaml_DefaultSerializer ..> UNote : processes
```
Sources: [OpenUtau.Test/Core/USTx/UstxYamlTest.cs:5-25](), [OpenUtau.Test/Core/USTx/UstxYamlTest.cs:28-49]()

## Further Reading

For detailed information on specific test implementations, refer to the child page:

*   **[Unit & Integration Tests](#9.1)**: Deep dive into per-language phonemizer tests (Arpasing, CVVC, VCV), `VoicebankLoader` validation, `TimeAxis` tick calculations, and `G2p` dictionary testing.

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/IPlugin.cs](OpenUtau.Core/Classic/IPlugin.cs)
- [OpenUtau.Core/Classic/Plugin.cs](OpenUtau.Core/Classic/Plugin.cs)
- [OpenUtau.Core/Classic/PluginLoader.cs](OpenUtau.Core/Classic/PluginLoader.cs)
- [OpenUtau.Core/Classic/PluginRunner.cs](OpenUtau.Core/Classic/PluginRunner.cs)
- [OpenUtau.Test/Classic/PluginRunnerTest.cs](OpenUtau.Test/Classic/PluginRunnerTest.cs)
- [OpenUtau.Test/Classic/VoicebankLoaderTest.cs](OpenUtau.Test/Classic/VoicebankLoaderTest.cs)
- [OpenUtau.Test/Core/G2p/G2pTest.cs](OpenUtau.Test/Core/G2p/G2pTest.cs)
- [OpenUtau.Test/Files/en_arpa-plus/A#3/oto.ini](OpenUtau.Test/Files/en_arpa-plus/A#3/oto.ini)
- [OpenUtau.Test/Files/en_arpa-plus/C3/oto.ini](OpenUtau.Test/Files/en_arpa-plus/C3/oto.ini)
- [OpenUtau.Test/Files/en_arpa-plus/F3 - Main/oto.ini](OpenUtau.Test/Files/en_arpa-plus/F3 - Main/oto.ini)
- [OpenUtau.Test/Files/en_arpa-plus/Whisper/oto.ini](OpenUtau.Test/Files/en_arpa-plus/Whisper/oto.ini)
- [OpenUtau.Test/Files/en_arpa-plus/character.txt](OpenUtau.Test/Files/en_arpa-plus/character.txt)
- [OpenUtau.Test/Files/en_arpa-plus/character.yaml](OpenUtau.Test/Files/en_arpa-plus/character.yaml)
- [OpenUtau.Test/Files/ja_vcv_integration/vcv_D4/oto.ini](OpenUtau.Test/Files/ja_vcv_integration/vcv_D4/oto.ini)
- [OpenUtau.Test/Files/ja_vcv_integration/vcv_G4/oto.ini](OpenUtau.Test/Files/ja_vcv_integration/vcv_G4/oto.ini)
- [OpenUtau.Test/Plugins/EnArpaPlusTest.cs](OpenUtau.Test/Plugins/EnArpaPlusTest.cs)
- [OpenUtau.Test/Plugins/JaCvvcTest.cs](OpenUtau.Test/Plugins/JaCvvcTest.cs)
- [OpenUtau.Test/Plugins/JaPresampTest.cs](OpenUtau.Test/Plugins/JaPresampTest.cs)
- [OpenUtau.Test/Plugins/JaVcvTest.cs](OpenUtau.Test/Plugins/JaVcvTest.cs)
- [OpenUtau.Test/Plugins/PhonemizerTest.cs](OpenUtau.Test/Plugins/PhonemizerTest.cs)
- [OpenUtau.Test/Plugins/PhonemizerTestBase.cs](OpenUtau.Test/Plugins/PhonemizerTestBase.cs)
- [OpenUtau/Views/PasteParamDialog.axaml](OpenUtau/Views/PasteParamDialog.axaml)

</details>



The `OpenUtau.Test` project provides a comprehensive suite of unit and integration tests to ensure the stability of the core data model, voicebank loading, and phonemizer logic. It utilizes the **xUnit** testing framework and includes a dedicated set of test fixture voicebanks to simulate real-world rendering scenarios.

## Phonemizer Testing Framework

OpenUtau uses a specialized base class, `PhonemizerTestBase`, to automate the validation of phonemizer output. This framework allows developers to verify that specific lyrics, tones, and voice colors result in the expected phonetic aliases across different recording styles (CV, VCV, CVVC, etc.).

### PhonemizerTestBase Implementation
`PhonemizerTestBase` handles the initialization of a mock project environment, including:
*   **Singer Loading**: It loads test voicebanks from the `Files` directory using `VoicebankLoader` [OpenUtau.Test/Plugins/PhonemizerTestBase.cs:47-56]().
*   **Project Context**: It initializes a `UProject` and sets up default expressions (e.g., `CLR` for voice colors) [OpenUtau.Test/Plugins/PhonemizerTestBase.cs:57-64]().
*   **Timing Axis**: It builds a `TimeAxis` to handle tick-to-millisecond conversions required for duration-sensitive phonemizers [OpenUtau.Test/Plugins/PhonemizerTestBase.cs:66-67]().
*   **Process Loop**: It iterates through input `Note` groups and calls the phonemizer's `Process` method, comparing the resulting aliases against expected values [OpenUtau.Test/Plugins/PhonemizerTestBase.cs:75-96]().

### Data Flow: Phonemizer Integration Test
The following diagram illustrates how a test case flows from a raw lyric string to a validated phonetic result.

Title: Phonemizer Test Execution Flow
```mermaid
graph TD
    subgraph "Test Space"
        "InputData[Theory]" --> "RunPhonemizeTest()"
        "RunPhonemizeTest()" --> "GetSinglePhonemeNotes()"
    end

    subgraph "Setup Space"
        "VoicebankLoader" -- "Load" --> "ClassicSinger"
        "UProject" -- "Initialize" --> "TimeAxis"
    end

    subgraph "Execution Space"
        "GetSinglePhonemeNotes()" --> "Phonemizer.SetUp()"
        "Phonemizer.SetUp()" --> "Phonemizer.Process()"
        "ClassicSinger" -- "ProvideOto" --> "Phonemizer.Process()"
        "TimeAxis" -- "ProvideTiming" --> "Phonemizer.Process()"
    end

    subgraph "Validation Space"
        "Phonemizer.Process()" --> "ResultAliases"
        "ResultAliases" -- "Assert.Equal" --> "ExpectedAliases"
    end
```
Sources: `[OpenUtau.Test/Plugins/PhonemizerTestBase.cs:35-96]()`, `[OpenUtau.Test/Plugins/EnArpaPlusTest.cs:15-27]()`

## Language-Specific Phonemizer Tests

Each phonemizer implementation has a corresponding test class that inherits from `PhonemizerTestBase` or `PhonemizerTest<T>`.

| Test Class | Target Phonemizer | Key Coverage Areas |
| :--- | :--- | :--- |
| `EnArpaPlusTest` | `ArpasingPlusPhonemizer` | Multi-pitch, voice colors (Whisper), and phonetic hints [OpenUtau.Test/Plugins/EnArpaPlusTest.cs:15-89](). |
| `JaCvvcTest` | `JapaneseCVVCPhonemizer` | Hiragana/Katakana conversion, Unicode normalization, and pitch-based oto selection [OpenUtau.Test/Plugins/JaCvvcTest.cs:15-57](). |
| `JaVcvTest` | `JapaneseVCVPhonemizer` | VCV specific phonemization, handling of special characters and voice colors [OpenUtau.Test/Plugins/JaVcvTest.cs:15-38](). |
| `JaPresampTest`| `JapanesePresampPhonemizer` | Integration with `presamp.ini`, priority-based aliases, and glottal stop handling [OpenUtau.Test/Plugins/JaPresampTest.cs:21-100](). |
| `PhonemizerTest<T>` | Various Phonemizers | Basic creation, singer assignment, and dummy phonemization tests for all phonemizers [OpenUtau.Test/Plugins/PhonemizerTest.cs:10-66](). |

Sources: `[OpenUtau.Test/Plugins/EnArpaPlusTest.cs:7-12]()`, `[OpenUtau.Test/Plugins/JaCvvcTest.cs:7-12]()`, `[OpenUtau.Test/Plugins/JaVcvTest.cs:7-12]()`, `[OpenUtau.Test/Plugins/JaPresampTest.cs:7-12]()`, `[OpenUtau.Test/Plugins/PhonemizerTest.cs:10-66]()`

## Classic Plugin Integration Tests

The `PluginRunnerTest` ensures that legacy UTAU plugins can still interact with the USTx data model. It validates the serialization of notes into the temporary `.tmp` (UST-like) format and the subsequent parsing of the plugin's output.

### Plugin Execution Lifecycle
1.  **Preparation**: `PluginRunner` writes the project state to a temporary file using `Ust.WritePlugin` [OpenUtau.Core/Classic/PluginRunner.cs:53-54]().
2.  **Execution**: The plugin executable is launched (via `Wine` on non-Windows platforms if necessary) [OpenUtau.Core/Classic/Plugin.cs:17-40](). The `IPlugin` interface defines the `Run` method for this execution [OpenUtau.Core/Classic/IPlugin.cs:5-7]().
3.  **Hash Verification**: The system checks the MD5 hash of the file to determine if the plugin made any changes [OpenUtau.Core/Classic/PluginRunner.cs:55-62]().
4.  **Parsing**: If changed, `Ust.ParsePlugin` converts the modified file back into `UNote` objects [OpenUtau.Core/Classic/PluginRunner.cs:64-66]().
5.  **Command Execution**: The `OnReplaceNote` callback triggers `RemoveNoteCommand` and `AddNoteCommand` via `DocManager` [OpenUtau.Core/Classic/PluginRunner.cs:21-28]().

Title: Legacy Plugin Integration Path
```mermaid
graph LR
    subgraph "OpenUtau Core"
        "UProject" -- "Ust.WritePlugin(project, part, first, last, tempFile, encoding)" --> "temp.tmp"
        "temp.tmp" -- "Ust.ParsePlugin(project, part, first, last, sequence, tempFile, encoding)" --> "NewNotes"
        "NewNotes" --> "DocManager.ExecuteCmd(new RemoveNoteCommand(args.Part, args.ToRemove))"
        "NewNotes" --> "DocManager.ExecuteCmd(new AddNoteCommand(args.Part, args.ToAdd))"
    end

    subgraph "External Process"
        "temp.tmp" -- "ProcessStartInfo.FileName = Executable" --> "Plugin.Run(tempFile)"
        "Plugin.Run(tempFile)" -- "ModifyFile" --> "temp.tmp"
    end

    subgraph "Validation"
        "MD5.ComputeHash(stream)" -- "DetectChange" --> "temp.tmp"
    end
```
Sources: `[OpenUtau.Core/Classic/PluginRunner.cs:48-72]()`, `[OpenUtau.Core/Classic/Plugin.cs:24-39]()`, `[OpenUtau.Test/Classic/PluginRunnerTest.cs:40-106]()`, `[OpenUtau.Core/Classic/IPlugin.cs:5-7]()`

## Core Component Tests

Beyond phonemizers, several core systems are covered by unit tests:

*   **G2P Testing**: `G2pTest` validates the `ArpabetG2p` and other language models, ensuring that words are correctly converted into phonetic symbols before they reach the phonemizer [OpenUtau.Test/Core/G2p/G2pTest.cs]().
*   **Voicebank Loading**: `VoicebankLoaderTest` checks the parsing of `oto.ini`, `character.txt`, and `character.yaml` to ensure singer metadata is correctly populated. The `OtoSetRoundTrip` test specifically verifies the correct parsing and writing of `oto.ini` files [OpenUtau.Test/Classic/VoicebankLoaderTest.cs:14-50]().
*   **Data Model Serialization**: `UstxYamlTest` ensures that `UProject` and its child entities (Tracks, Notes, Expressions) can be saved and loaded from YAML without data loss.
*   **Audio Pipeline**: `WaveSourceTest` and `TimeAxisTest` verify the low-level math involved in resampling, time-stretching, and tick-to-millisecond conversions.

Sources: `[OpenUtau.Test/Core/G2p/G2pTest.cs]()`, `[OpenUtau.Test/Classic/VoicebankLoaderTest.cs:14-50]()`

## Test Fixture Voicebanks

The project includes a `Files` directory containing minimal voicebanks designed for testing specific features:
*   `ja_cvvc`: Contains sub-folders for multiple pitches (`A3`, `C4`, `F4`) and `oto.ini` entries to test Japanese CVVC logic [OpenUtau.Test/Files/ja_cvvc/character.txt]().
*   `en_arpa-plus`: Includes folders for voice colors like `Whisper` to test expression-based oto selection [OpenUtau.Test/Files/en_arpa-plus/character.yaml]().
*   `ja_vcv_integration`: Used for testing complex interactions in `JapanesePresampPhonemizer` [OpenUtau.Test/Plugins/JaPresampTest.cs:21-28]().
*   `ja_cv_integration`: Used for testing Japanese CV phonemization, including glottal stops [OpenUtau.Test/Plugins/JaPresampTest.cs:106-129]().
*   `ja_cvvc_integration`: Used for testing Japanese CVVC phonemization, including pre-consonant and voice color handling [OpenUtau.Test/Plugins/JaPresampTest.cs:133-170]().

Sources: `[OpenUtau.Test/Plugins/PhonemizerTestBase.cs:14-33]()`, `[OpenUtau.Test/Files/en_arpa-plus/character.yaml]()`, `[OpenUtau.Test/Files/en_arpa-plus/Whisper/oto.ini]()`, `[OpenUtau.Test/Files/ja_vcv_integration/vcv_G4/oto.ini]()`, `[OpenUtau.Test/Files/ja_vcv_integration/vcv_D4/oto.ini]()`, `[OpenUtau.Test/Files/en_arpa-plus/A#3/oto.ini]()`, `[OpenUtau.Test/Files/en_arpa-plus/F3 - Main/oto.ini]()`, `[OpenUtau.Test/Files/en_arpa-plus/C3/oto.ini]()`, `[OpenUtau.Test/Files/en_arpa-plus/character.txt]()`, `[OpenUtau.Test/Plugins/JaPresampTest.cs:21-28]()`, `[OpenUtau.Test/Plugins/JaPresampTest.cs:106-129]()`, `[OpenUtau.Test/Plugins/JaPresampTest.cs:133-170]()`

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ExeInstaller.cs](OpenUtau.Core/Classic/ExeInstaller.cs)
- [OpenUtau.Core/Classic/ToolsManager.cs](OpenUtau.Core/Classic/ToolsManager.cs)
- [OpenUtau.Core/ThirdParty/F0Smoother.cs](OpenUtau.Core/ThirdParty/F0Smoother.cs)
- [OpenUtau.Core/Util/Base64.cs](OpenUtau.Core/Util/Base64.cs)
- [OpenUtau.Core/Util/ProcessRunner.cs](OpenUtau.Core/Util/ProcessRunner.cs)
- [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs](OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs)
- [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs](OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs)
- [OpenUtau.Core/Voicevox/VoicevoxClient.cs](OpenUtau.Core/Voicevox/VoicevoxClient.cs)
- [OpenUtau.Core/Voicevox/VoicevoxConfig.cs](OpenUtau.Core/Voicevox/VoicevoxConfig.cs)
- [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs](OpenUtau.Core/Voicevox/VoicevoxRenderer.cs)
- [OpenUtau.Core/Voicevox/VoicevoxSinger.cs](OpenUtau.Core/Voicevox/VoicevoxSinger.cs)
- [OpenUtau.Core/Voicevox/VoicevoxUtils.cs](OpenUtau.Core/Voicevox/VoicevoxUtils.cs)
- [OpenUtau.Plugin.Builtin/SimpleVoicevoxENtoJAPhonemizer.cs](OpenUtau.Plugin.Builtin/SimpleVoicevoxENtoJAPhonemizer.cs)
- [OpenUtau.Test/Core/Util/Base64Test.cs](OpenUtau.Test/Core/Util/Base64Test.cs)
- [OpenUtau/Integrations/VLabelerClient.cs](OpenUtau/Integrations/VLabelerClient.cs)
- [OpenUtau/ViewModels/ExeSetupViewModel.cs](OpenUtau/ViewModels/ExeSetupViewModel.cs)
- [OpenUtau/Views/ExeSetupDialog.axaml](OpenUtau/Views/ExeSetupDialog.axaml)
- [OpenUtau/Views/ExeSetupDialog.axaml.cs](OpenUtau/Views/ExeSetupDialog.axaml.cs)
- [OpenUtau/Views/NoteDefaultsDialog.axaml.cs](OpenUtau/Views/NoteDefaultsDialog.axaml.cs)
- [OpenUtau/Views/PhoneticAssistant.axaml](OpenUtau/Views/PhoneticAssistant.axaml)
- [OpenUtau/Views/SliderDialog.axaml](OpenUtau/Views/SliderDialog.axaml)
- [OpenUtau/Views/TimeSignatureDialog.axaml](OpenUtau/Views/TimeSignatureDialog.axaml)

</details>



OpenUtau integrates with several external ecosystems to extend its functionality, including specialized OTO editors, Windows-legacy audio tools via compatibility layers, and modern HTTP-based synthesis engines.

## vLabeler Integration

OpenUtau provides a deep integration with **vLabeler**, a modern cross-platform trace-based labeling tool. This integration allows users to jump directly from a phoneme in OpenUtau to the corresponding entry in vLabeler for precise OTO adjustment.

### Implementation Details
The integration is managed by the `VLabelerClient` class, which implements a singleton pattern to handle communication via **NetMQ** (a C# port of ZeroMQ) [OpenUtau/Integrations/VLabelerClient.cs:16-16]().

*   **Communication Protocol**: Uses `RequestSocket` on `tcp://localhost:32342` [OpenUtau/Integrations/VLabelerClient.cs:87-88]().
*   **Process Management**: The client checks for a running instance via a `HeartbeatRequest`. If not found, it attempts to start vLabeler using the path defined in `Preferences.Default.VLabelerPath` [OpenUtau/Integrations/VLabelerClient.cs:132-133]().
*   **Data Flow**:
    1.  User triggers "Edit with vLabeler" on a singer or specific OTO.
    2.  `GotoOto` is called [OpenUtau/Integrations/VLabelerClient.cs:160-160]().
    3.  A `OpenOrCreateRequest` is sent, containing the project file path (usually `_vlabeler.lbp` within the singer folder) and `newProjectArgs` [OpenUtau/Integrations/VLabelerClient.cs:103-113]().
    4.  If a specific OTO is selected, `gotoEntryByName` is populated with the OTO set and alias [OpenUtau/Integrations/VLabelerClient.cs:114-116]().

### vLabeler Interaction Diagram

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **Client Manager** | `VLabelerClient` | Manages ZeroMQ socket and process lifecycle. |
| **Request Object** | `OpenOrCreateRequest` | JSON structure for project initialization/navigation. |
| **Target Entry** | `GotoEntryByName` | Identifies specific OTO via `parentFolderName` and `entryName`. |

```mermaid
graph TD
    subgraph "OpenUtau Space"
        A["DocManager"] -- "Trigger" --> B["VLabelerClient.Inst.GotoOto"]
        B -- "JSON over NetMQ" --> C["RequestSocket (Port 32342)"]
    end
    subgraph "External Process"
        C -- "TCP" --> D["vLabeler Instance"]
        D -- "Heartbeat Response" --> C
    end
    B -- "If Missing" --> E["OS.AppExists / Process.Start"]
```
Sources: [OpenUtau/Integrations/VLabelerClient.cs:16-170](), [OpenUtau.Core/Util/OS.cs:50-56]()

---

## Windows Tool Compatibility (Wine)

OpenUtau supports running legacy Windows-based resamplers and wavtools on macOS and Linux using **Wine**.

### ExeSetupDialog and Installation
When a user attempts to use an `.exe` tool on a non-Windows platform, OpenUtau utilizes `ExeSetupDialog` to facilitate installation and configuration.

*   **Platform Detection**: Uses `OS.IsMacOS()` and `OS.IsLinux()` to determine if compatibility layers are required [OpenUtau.Core/Util/OS.cs:9-10]().
*   **Wine Recommendation**: On macOS, the dialog specifically suggests installing `wine-crossover` via Homebrew [OpenUtau/Views/ExeSetupDialog.axaml:16-17]().
*   **Execution**: External tools are invoked via `ProcessRunner`. On non-Windows systems, the command is prefixed with `wine` if the target is an executable. The `ProcessRunner.Run` method handles the execution of external processes, including setting environment variables and redirecting output [OpenUtau.Core/Util/ProcessRunner.cs:10-55]().

### ExeSetupDialog Workflow
The `ExeSetupDialog` provides buttons to install an executable as either a resampler or a wavtool.

```mermaid
graph TD
    A[User Clicks "Install Exe"] --> B{OS Type?};
    B -- macOS --> C[Display Homebrew Wine-Crossover Suggestion];
    B -- Linux/Windows --> D[Proceed to File Selection];
    C --> D;
    D --> E[User Selects .exe File];
    E -- "Install as Resampler" --> F[ExeInstaller.SetResamplerPath];
    E -- "Install as Wavtool" --> G[ExeInstaller.SetWavtoolPath];
    F --> H[Update Preferences];
    G --> H;
```
Sources: [OpenUtau/Views/ExeSetupDialog.axaml:1-32](), [OpenUtau/Views/ExeSetupDialog.axaml.cs:1-30](), [OpenUtau.Core/Classic/ExeInstaller.cs:1-30](), [OpenUtau.Core/Util/OS.cs:7-12](), [OpenUtau.Core/Util/ProcessRunner.cs:10-55]()

---

## Voicevox Integration

OpenUtau integrates with the **VOICEVOX** engine via its REST API, allowing OpenUtau to act as a frontend for Voicevox's neural synthesis.

### Architecture and Data Flow
The integration consists of a custom renderer (`VoicevoxRenderer`), a singer type (`VoicevoxSinger`), and an HTTP client (`VoicevoxClient`).

1.  **Discovery**: `VoicevoxConfig.Load` queries `/engine_manifest` and `/singers` from the local Voicevox engine (defaulting to `127.0.0.1:50021`) [OpenUtau.Core/Voicevox/VoicevoxConfig.cs:36-52](), [OpenUtau.Core/Voicevox/VoicevoxClient.cs:54-54]().
2.  **Singer Representation**: `VoicevoxSinger` maps Voicevox "Styles" to OpenUtau `USubbank`s [OpenUtau.Core/Voicevox/VoicevoxSinger.cs:108-124](). It also loads phoneme lists from `VoicevoxUtils.phoneme_List` [OpenUtau.Core/Voicevox/VoicevoxSinger.cs:85-96]().
3.  **Phonemization**: `VoicevoxPhonemizer` converts lyrics into Voicevox-compatible phoneme sequences. It can query the engine for "base" synthesis to determine timing [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs:44-60](). The `SimpleVoicevoxPhonemizer` provides a simpler, direct mapping of lyrics to phonemes [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs:28-38]().
4.  **Rendering**: `VoicevoxRenderer` prepares `VoicevoxSynthParams` (including F0 and volume curves) and sends a POST request to `/frame_synthesis` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:78-121](). It also applies F0 smoothing using `F0Smoother` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:132-132]().

### Voicevox System Diagram

```mermaid
graph LR
    subgraph "OpenUtau Core"
        V_S["VoicevoxSinger"] -- "Load" --> V_C["VoicevoxConfig"]
        V_R["VoicevoxRenderer"] -- "POST /frame_synthesis" --> V_CLI["VoicevoxClient"]
        V_P["VoicevoxPhonemizer"] -- "Pre-query" --> V_CLI
        V_R -- "F0 Smoothing" --> F0S["F0Smoother"]
    end
    subgraph "VOICEVOX Engine (Localhost:50021)"
        V_CLI -- "HTTP/JSON" --> API["REST API"]
        API -- "WAV Data" --> V_CLI
    end
```

### Key Components

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `VoicevoxClient` | [OpenUtau.Core/Voicevox/VoicevoxClient.cs:9-9]() | Wraps `HttpClient` for synchronous-like communication with the engine. Handles request URL construction and response parsing [OpenUtau.Core/Voicevox/VoicevoxClient.cs:10-48](). |
| `VoicevoxRenderer` | [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:22-22]() | Converts `RenderPhrase` curves (PITD, VOLC, SMOC, REPM, DUCM) into `VoicevoxSynthParams` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:30-39](). |
| `VoicevoxUtils` | [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:161-161]() | Contains constants like `fps` (93.75) and phonetic mapping tables (`phoneme_List`, `dic`) [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:177-181](). Provides utilities for sampling curves and converting notes to Voicevox queries [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:84-97](), [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:190-200](). |
| `VoicevoxNote` | [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:23-23]() | Intermediate data structure for note timing, duration, and tone used in Voicevox queries. |
| `VoicevoxSynthParams` | [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:41-41]() | Data structure holding F0, volume, and phoneme frame lengths for Voicevox synthesis requests. |
| `F0Smoother` | [OpenUtau.Core/ThirdParty/F0Smoother.cs:20-20]() | Provides methods to repair sudden zero F0 values and smooth jaggy F0 curves, based on SimpleEnunu's implementation [OpenUtau.Core/ThirdParty/F0Smoother.cs:34-103](). |

Sources: [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:22-132](), [OpenUtau.Core/Voicevox/VoicevoxClient.cs:9-61](), [OpenUtau.Core/Voicevox/VoicevoxConfig.cs:18-110](), [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:1-260](), [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs:1-108](), [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs:1-43](), [OpenUtau.Core/ThirdParty/F0Smoother.cs:1-170]()

---

## ONNX Runtime Integration

OpenUtau utilizes the **ONNX Runtime** for various neural-based tasks, including DiffSinger rendering and G2P.

### Device Selection and Optimization
The `Onnx` utility class manages hardware acceleration across different operating systems:
*   **Windows**: Supports `DirectML` for GPU acceleration [OpenUtau.Core/Util/Onnx.cs:106-113]().
*   **macOS**: Supports `CoreML`. The implementation attempts to enable subgraphs but provides a fallback to default settings if validation fails [OpenUtau.Core/Util/Onnx.cs:114-124](), [OpenUtau.Core/Util/Onnx.cs:155-160]().
*   **Android**: Supports `NNAPI` [OpenUtau.Core/Util/Onnx.cs:125-127]().

### Session Management
`InferenceSession` objects are created via `getInferenceSession`, which respects user preferences stored in `Preferences.Default.OnnxRunner` [OpenUtau.Core/Util/Onnx.cs:98-105](), [OpenUtau.Core/Util/Onnx.cs:132-164]().

Sources: [OpenUtau.Core/Util/Onnx.cs:24-165]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicSinger.cs](OpenUtau.Core/Classic/ClassicSinger.cs)
- [OpenUtau.Core/Classic/Frq.cs](OpenUtau.Core/Classic/Frq.cs)
- [OpenUtau.Core/Classic/VoiceBank.cs](OpenUtau.Core/Classic/VoiceBank.cs)
- [OpenUtau.Core/Classic/VoicebankConfig.cs](OpenUtau.Core/Classic/VoicebankConfig.cs)
- [OpenUtau.Core/Classic/VoicebankErrorChecker.cs](OpenUtau.Core/Classic/VoicebankErrorChecker.cs)
- [OpenUtau.Core/Classic/VoicebankFiles.cs](OpenUtau.Core/Classic/VoicebankFiles.cs)
- [OpenUtau.Core/Classic/VoicebankLoader.cs](OpenUtau.Core/Classic/VoicebankLoader.cs)
- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerConfig.cs](OpenUtau.Core/DiffSinger/DiffSingerConfig.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs](OpenUtau.Core/DiffSinger/DiffSingerPitch.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs](OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerScript.cs](OpenUtau.Core/DiffSinger/DiffSingerScript.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs](OpenUtau.Core/DiffSinger/DiffSingerSinger.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs](OpenUtau.Core/DiffSinger/DiffSingerUtils.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs](OpenUtau.Core/DiffSinger/DiffSingerVariance.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs](OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau.Core/Ustx/USinger.cs](OpenUtau.Core/Ustx/USinger.cs)
- [OpenUtau.Core/Util/Preferences.cs](OpenUtau.Core/Util/Preferences.cs)
- [OpenUtau.Core/Vogen/VogenSinger.cs](OpenUtau.Core/Vogen/VogenSinger.cs)
- [OpenUtau.Test/Classic/VoicebankConfigTest.cs](OpenUtau.Test/Classic/VoicebankConfigTest.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/Strings/Strings.axaml](OpenUtau/Strings/Strings.axaml)
- [OpenUtau/Strings/Strings.es-ES.axaml](OpenUtau/Strings/Strings.es-ES.axaml)
- [OpenUtau/Strings/Strings.es-MX.axaml](OpenUtau/Strings/Strings.es-MX.axaml)
- [OpenUtau/Strings/Strings.fi-FI.axaml](OpenUtau/Strings/Strings.fi-FI.axaml)
- [OpenUtau/Strings/Strings.fr-FR.axaml](OpenUtau/Strings/Strings.fr-FR.axaml)
- [OpenUtau/Strings/Strings.it-IT.axaml](OpenUtau/Strings/Strings.it-IT.axaml)
- [OpenUtau/Strings/Strings.ja-JP.axaml](OpenUtau/Strings/Strings.ja-JP.axaml)
- [OpenUtau/Strings/Strings.ko-KR.axaml](OpenUtau/Strings/Strings.ko-KR.axaml)
- [OpenUtau/Strings/Strings.nl-NL.axaml](OpenUtau/Strings/Strings.nl-NL.axaml)
- [OpenUtau/Strings/Strings.pl-PL.axaml](OpenUtau/Strings/Strings.pl-PL.axaml)
- [OpenUtau/Strings/Strings.pt-BR.axaml](OpenUtau/Strings/Strings.pt-BR.axaml)
- [OpenUtau/Strings/Strings.zh-CN.axaml](OpenUtau/Strings/Strings.zh-CN.axaml)
- [OpenUtau/ViewModels/MainWindowViewModel.cs](OpenUtau/ViewModels/MainWindowViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModel.cs](OpenUtau/ViewModels/NotesViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/PianoRollViewModel.cs](OpenUtau/ViewModels/PianoRollViewModel.cs)
- [OpenUtau/Views/MainWindow.axaml](OpenUtau/Views/MainWindow.axaml)
- [OpenUtau/Views/MainWindow.axaml.cs](OpenUtau/Views/MainWindow.axaml.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the OpenUtau project. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the system.

## Domain Concepts & Data Model

### USTx
The native project format and data model for OpenUtau. It is a hierarchical structure representing musical data, serialized as YAML.
*   **UProject**: The root container for a project, managing tracks, time signatures, and global expressions. [OpenUtau.Core/Ustx/UProject.cs:22-38]()
*   **UTrack**: Represents a single voice or instrument track, containing a singer, a phonemizer, and renderer settings. [OpenUtau.Core/Ustx/UTrack.cs:11-25]()
*   **UPart**: A segment within a track. Can be a `UVoicePart` (containing notes) or a `UWavePart` (containing audio). [OpenUtau.Core/Ustx/UPart.cs:55-75]()
*   **UNote**: Represents a single musical note with pitch, duration, and lyrics. [OpenUtau.Core/Ustx/UNote.cs:17-45]()
*   **UPhoneme**: The phonetic realization of a note, calculated by a Phonemizer. [OpenUtau.Core/Ustx/UPhoneme.cs:12-30]()

### Expressions
Continuous or discrete parameters that modify the vocal output (e.g., Dynamics, Pitch, Velocity).
*   **Descriptor**: Defines the metadata for an expression (abbr, min/max, default). [OpenUtau.Core/Format/USTx.cs:15-35]()
*   **UCurve**: A collection of points representing automation data over time. [OpenUtau.Core/Ustx/UCurve.cs:10-25]()

Sources: [OpenUtau.Core/Ustx/UProject.cs](), [OpenUtau.Core/Ustx/UNote.cs](), [OpenUtau.Core/Format/USTx.cs]()

---

## Rendering Pipeline

### RenderEngine
The central coordinator for turning project data into audio. It prepares `RenderPhrase` objects and dispatches them to specific renderers.
*   **RenderPhrase**: A unit of work for the renderer, typically consisting of a sequence of notes and their associated phonemes that need to be synthesized together. [OpenUtau.Core/Render/RenderPhrase.cs:15-40]()
*   **RenderMixdown**: The process of summing multiple track outputs into a final `WaveMix`. [OpenUtau.Core/Render/RenderEngine.cs:59-70]()

### IRenderer
The interface implemented by different synthesis backends.
*   **ClassicRenderer**: Orchestrates external UTAU resamplers and wavtools. [OpenUtau.Core/Render/IRenderer.cs]()
*   **DiffSingerRenderer**: A neural renderer using ONNX models for acoustic and vocoder stages. [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:19-40]()

### Signal Chain
The audio processing graph used for playback and export.
*   **WaveMix**: Sums multiple `ISignalSource` inputs. [OpenUtau.Core/SignalChain/WaveMix.cs]()
*   **Fader**: Handles volume scaling and panning for a track. [OpenUtau.Core/SignalChain/Fader.cs]()
*   **MasterAdapter**: Adapts the internal signal chain to the `IAudioOutput` format. [OpenUtau.Core/PlaybackManager.cs:180-186]()

#### Data Flow: Natural Language to Code Entity
The following diagram maps high-level user actions to the underlying code entities during the rendering process.

```mermaid
graph TD
    UserAction["User clicks 'Play'"] --> PlaybackMgr["PlaybackManager.Play()"]
    PlaybackMgr --> RenderEng["RenderEngine.RenderProject()"]
    RenderEng --> ReqPrep["RenderEngine.PrepareRequests()"]
    ReqPrep --> PhraseGen["RenderPhrase.FromPart()"]
    PhraseGen --> Renderer["IRenderer.Render()"]
    Renderer --> DSRenderer["DiffSingerRenderer.InvokeDiffsinger()"]
    DSRenderer --> Onnx["Microsoft.ML.OnnxRuntime.InferenceSession"]
    Onnx --> WaveResult["float[] samples"]
    WaveResult --> WaveSrc["WaveSource"]
    WaveSrc --> Fader["Fader"]
    Fader --> MasterMix["WaveMix (Master)"]
```
Sources: [OpenUtau.Core/Render/RenderEngine.cs](), [OpenUtau.Core/PlaybackManager.cs](), [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs]()

---

## Phonemization System

### Phonemizer
A plugin responsible for converting lyrics (e.g., "hello") into phonetic symbols (e.g., "h", "e", "l", "o") based on the target singer's voicebank style.
*   **SyllableBasedPhonemizer**: A base class for phonemizers that process text syllable-by-syllable, common for VCCV or CVVC styles. [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:24-38]()
*   **G2P (Grapheme-to-Phoneme)**: The subsystem that converts written characters to phonetic sounds using dictionaries or neural models. [OpenUtau.Core/G2p/G2pDictionary.cs]()

### Voicebank / Singer
The collection of audio samples and metadata used for synthesis.
*   **USinger**: The base class for all singer types. [OpenUtau.Core/Ustx/USinger.cs:15-30]()
*   **Oto**: An entry in a Classic UTAU voicebank defining how a sample is sliced (preutterance, overlap, etc.). [OpenUtau.Classic/VoiceBank.cs]()
*   **VoicebankLoader**: Discovers and parses voicebank configuration files like `character.txt` or `dsconfig.yaml`. [OpenUtau.Core/Classic/VoicebankLoader.cs:29-45]()

#### Data Flow: Voicebank Discovery
```mermaid
graph LR
    subgraph "Filesystem"
        CTXT["character.txt"]
        DSYG["dsconfig.yaml"]
        OTO["oto.ini"]
    end

    subgraph "Code Entity Space"
        VBLoader["VoicebankLoader.SearchAll()"]
        VBConfig["VoicebankConfig.Load()"]
        SingerMgr["SingerManager"]
        ClassicSinger["ClassicSinger"]
        DSSinger["DiffSingerSinger"]
    end

    CTXT --> VBLoader
    DSYG --> VBConfig
    VBLoader --> SingerMgr
    VBConfig --> DSSinger
    OTO --> ClassicSinger
```
Sources: [OpenUtau.Core/Classic/VoicebankLoader.cs](), [OpenUtau.Core/Ustx/USinger.cs](), [OpenUtau.Classic/VoiceBank.cs]()

---

## Command & Undo System

### DocManager
The singleton that manages the project state and the undo/redo stack. It implements the `ICmdSubscriber` pattern to notify UI and internal systems of changes. [OpenUtau.Core/DocManager.cs]()

### UCommand
The base class for all actions that modify the project.
*   **NoteCommands**: Commands for adding, deleting, or moving notes. [OpenUtau.Core/Commands/NoteCommands.cs]()
*   **ExpCommands**: Commands for modifying expression curves. [OpenUtau.Core/Commands/ExpCommands.cs]()
*   **UCommandGroup**: A container used to group multiple commands into a single undoable action. [OpenUtau/Views/NoteEditStates.cs:63-73]()

Sources: [OpenUtau.Core/DocManager.cs](), [OpenUtau.Core/Commands/NoteCommands.cs](), [OpenUtau/Views/NoteEditStates.cs]()

---

## UI Components (Avalonia MVVM)

### ViewModels
*   **NotesViewModel**: Manages the state of the Piano Roll, including zoom, scroll, and tool selection. [OpenUtau/ViewModels/NotesViewModel.cs:37-65]()
*   **PlaybackViewModel**: Bridges the `PlaybackManager` to the UI for transport controls. [OpenUtau/ViewModels/PlaybackViewModel.cs]()

### View States
OpenUtau uses a state pattern for mouse interactions in the editor.
*   **NoteEditState**: Base class for piano roll interactions. [OpenUtau/Views/NoteEditStates.cs:44-62]()
*   **NoteMoveEditState**: Handles the logic for dragging selected notes. [OpenUtau/Views/NoteEditStates.cs:141-157]()
*   **NoteSelectionEditState**: Handles the rectangular selection box logic. [OpenUtau/Views/NoteEditStates.cs:91-111]()

Sources: [OpenUtau/ViewModels/NotesViewModel.cs](), [OpenUtau/Views/NoteEditStates.cs]()

---

## Localization and Theming

### Strings.axaml
Avalonia `ResourceDictionary` files used for localization. These files contain key-value pairs where keys are identifiers (e.g., `button.apply`) and values are the localized strings.
*   **`Strings.axaml`**: The default English strings. [OpenUtau/Strings/Strings.axaml:5-66]()
*   **`Strings.ja-JP.axaml`**: Japanese localized strings. [OpenUtau/Strings/Strings.ja-JP.axaml:7-27]()
*   **`Strings.zh-CN.axaml`**: Simplified Chinese localized strings. [OpenUtau/Strings/Strings.zh-CN.axaml:8-32]()
*   **`Strings.ko-KR.axaml`**: Korean localized strings. [OpenUtau/Strings/Strings.ko-KR.axaml:8-27]()

### ThemeManager
A utility class responsible for managing the application's visual theme (e.g., Light, Dark). It loads and applies styles defined in XAML resource dictionaries.

Sources: [OpenUtau/Strings/Strings.axaml](), [OpenUtau/Strings/Strings.ja-JP.axaml](), [OpenUtau/Strings/Strings.zh-CN.axaml](), [OpenUtau/Strings/Strings.ko-KR.axaml]()

---

## Configuration and Preferences

### Preferences
A static class that manages user preferences and application settings. It loads and saves settings to a JSON file.
*   **`SerializablePreferences`**: An inner class defining all configurable properties, such as window sizes, undo limit, singer search paths, and UI theme. [OpenUtau.Core/Util/Preferences.cs:142-200]()
*   **`PathManager.Inst.PrefsFilePath`**: The file path where preferences are stored. [OpenUtau.Core/Util/Preferences.cs:22-23]()

### WindowSize
A helper class used within `SerializablePreferences` to store the dimensions and state of application windows. [OpenUtau.Core/Util/Preferences.cs:143]()

#### Preferences Loading and Saving
```mermaid
graph TD
    AppStartup["Application Startup"] --> LoadPrefs["Preferences.Load()"]
    LoadPrefs --> FileExistsCheck["File.Exists(PrefsFilePath)"]
    FileExistsCheck -- Yes --> ReadFile["File.ReadAllText(PrefsFilePath)"]
    ReadFile --> Deserialize["JsonConvert.DeserializeObject<SerializablePreferences>()"]
    Deserialize -- Success --> DefaultPrefs["Preferences.Default = deserialized object"]
    Deserialize -- Failure / File Not Found --> ResetPrefs["Preferences.Reset()"]
    ResetPrefs --> DefaultObject["new SerializablePreferences()"]
    DefaultObject --> SavePrefs["Preferences.Save()"]
    UserChange["User changes setting"] --> UpdateDefault["Preferences.Default.Property = value"]
    UpdateDefault --> SavePrefs
    SavePrefs --> WriteFile["File.WriteAllText(PrefsFilePath)"]
```
Sources: [OpenUtau.Core/Util/Preferences.cs:13-47](), [OpenUtau.Core/Util/Preferences.cs:102-130](), [OpenUtau.Core/Util/Preferences.cs:142-200]()