<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 1 OpenUtau Overview · fetched 2026-12-09 -->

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

