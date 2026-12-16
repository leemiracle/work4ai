# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CHANGELOG.txt
- CMakeLists.txt
- CONTRIBUTING.md
- INSTALL
- README.md
- SetupConfigure.cmake
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/linux/ci_build_utests.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- ci_build.cmake
- generate_sln.bat
- help/CMakeLists.txt
- help/audacity.appdata.xml
- images/CMakeLists.txt
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp

</details>





## Purpose and Scope

This page provides a technical introduction to Audacity 4, its purpose as a cross-platform audio editor, key features, licensing, and high-level architecture. It outlines the architectural evolution from the legacy Audacity 3 codebase to a modern, modular design based on the Muse Framework and a Qt/QML frontend.

## What is Audacity

Audacity is a multi-track audio editor and recorder that runs on Windows, macOS, and GNU/Linux [README.md:5-5](). It supports recording live audio, converting analog tapes to digital, editing various audio file formats such as WAV, AIFF, FLAC, MP2, MP3, and Ogg Vorbis, and applying a comprehensive range of audio effects [help/audacity.appdata.xml:11-20]().

### Licensing

Audacity is open-source software licensed under the **GNU General Public License version 3 (GPLv3)** [CMakeLists.txt:10-11](). Most source files use GPLv2-or-later, with exceptions including third-party code in `/au3/lib-src` and certain VST3-related code [README.md:13-15]().

### Core Capabilities

| Category           | Features                                                                                                      |
|--------------------|---------------------------------------------------------------------------------------------------------------|
| **Recording**      | Live audio capture, supporting multiple sample rates and bit depths                                          |
| **Editing**        | Non-destructive editing with a clip-based workflow and multi-track mixing                                    |
| **Effects**        | Realtime and destructive effects including new Compressor, Limiter, and Master effects                       |
| **Plugin Support** | Supports VST3, VST2, LV2, Audio Units (macOS), LADSPA, and Nyquist scripting effects                         |
| **Analysis**       | Spectrogram views, frequency analysis, and wavelet analysis                                                 |
| **Cloud Integration** | Project saving and sharing via the AudioCom service for cloud backup and synchronization                    |

Sources: [help/audacity.appdata.xml:8-21](), [CHANGELOG.txt:3-10](), [CMakeLists.txt:123-134](), [README.md:13-15]()

## Architectural Evolution: Audacity 4

Audacity 4 represents a major redesign of the application’s architecture to modernize the user interface while leveraging a proven audio engine from Audacity 3.

### Dual-Codebase Architecture

Audacity 4 consists of two primary layers:

1.  **Frontend (Qt/QML + Muse Framework):**  
    - A modern UI built with Qt 6 and QML, leveraging the Muse Framework, which provides dependency injection, action routing, modularity, and UI infrastructure.  
    - This layer includes modules for the application shell, project scene (track timeline), and user interaction handling.

2.  **Backend (Legacy Audacity 3):**  
    - The existing, well-established Audacity 3 C++ codebase remains the core audio engine, handling low-level audio IO, project file SQLite management, and legacy effects.  
    - This code is located in the `au3/` directory (~2900 files).  
    - The backend is accessed via bridge modules `au3wrap` and `au3audio`, which provide wrappers and converters to integrate legacy functionality into the new frontend environment.

This split facilitates gradual migration, allowing the new frontend to call into legacy code safely and reuse decades of development.

### High-Level System Component Map

This diagram maps natural language components to code entities illustrating the layered design and bridging strategy:

```mermaid
graph TD
    subgraph "Frontend (Qt/QML + Muse Framework)"
        App["au::app::GuiApp<br/>(src/app/guiapp.cpp)"]
        Shell["au::appshell::AppShellModule<br/>(src/appshell/)"]
        Scene["au::projectscene::ProjectSceneModule<br/>(src/projectscene/)"]
    end

    subgraph "Domain Logic & State"
        Context["au::context::ContextModule<br/>(src/context/)"]
        Project["au::project::ProjectModule<br/>(src/project/)"]
        TrackEdit["au::trackedit::TrackeditModule<br/>(src/trackedit/)"]
    end

    subgraph "Legacy Bridge (The 'Wrap' Layer)"
        Wrap["au::au3::Au3WrapModule<br/>(src/au3wrap/au3wrapmodule.cpp)"]
        AudioBridge["au::au3audio::Au3AudioModule<br/>(src/au3audio/)"]
        DomConv["au::au3::DomConverter<br/>(src/au3wrap/internal/domconverter.cpp)"]
    end

    subgraph "Backend (Legacy C++)"
        AU3["Legacy Audacity 3 Core<br/>(au3/ directory)"]
        Sqlite["SQLite Project DB<br/>(src/au3wrap/thirdparty/sqlite)"]
    end

    App --> Shell
    App --> Context
    Shell --> Project
    Scene --> TrackEdit
    TrackEdit --> Wrap
    Wrap --> DomConv
    DomConv --> AU3
    AudioBridge --> AU3
    AU3 --> Sqlite
```

Sources:  
[src/CMakeLists.txt:22-75](), [README.md:7-11](), [src/au3wrap/CMakeLists.txt:1-70](), [src/app/CMakeLists.txt:180-195]()

## Core Framework: Muse Framework Integration

The Muse Framework provides the foundational architecture for Audacity 4's UI and logic layers. It supplies:

- **Modularity and IoC (Inversion of Control):** Automated dependency management across modules.
- **Action Dispatch System:** Centralized user command routing with extensibility.
- **UI Infrastructure:** Qt/QML integration and custom UI components.
- **Logging and Diagnostics:** Centralized logging and crash reporting hooks.

Modules in the codebase link extensively to the `muse::*` namespaces for these services, forming the backbone of the new frontend [src/app/CMakeLists.txt:20-60]().

Sources: [src/app/CMakeLists.txt:19-60](), [CMakeLists.txt:27-41]()

## Application Lifecycle and Startup

The entry point of Audacity 4 is in `src/app/main.cpp`. On launch, it parses command-line options, initializes the application via `au::app::AppFactory`, and instantiates the main QML application `au::app::GuiApp` [src/app/CMakeLists.txt:180-195]().

The startup flow:

```mermaid
sequenceDiagram
    participant M as "main.cpp"
    participant P as "CommandLineParser"
    participant F as "AppFactory"
    participant A as "GuiApp"
    participant Q as "Qt Framework"

    M->>P: "Parse command line args"
    P-->>M: "Argument results"
    M->>F: "Create application instance"
    F->>A: "Instantiate GuiApp"
    M->>A: "Set up application"
    A->>Q: "Start event loop"
```

Sources:  
[src/app/CMakeLists.txt:180-195](), [src/app/appfactory.cpp:1-50](), [src/app/guiapp.cpp:1-70]()

## Module Organization

The Audacity 4 codebase is modular, defined primarily in `src/CMakeLists.txt`. Key modules include:

| Module             | Responsibilities                                               |
|--------------------|---------------------------------------------------------------|
| `app`              | Main executable, application startup, and assembly             |
| `appshell`         | Application shell, main window, and application-level UI logic |
| `projectscene`     | QML-based track timeline, clip, and label visualization        |
| `trackedit`        | Edit logic for tracks and clips; interaction controller         |
| `au3wrap`          | Bridge wrapper to legacy Audacity 3 codebase                    |
| `au3audio`         | Audio engine bridging and playback/recording support           |
| `effects`          | Effects system and plugins management                           |
| `context`          | Central application context and state management                |
| `project`          | Project management and file I/O                                 |
| `spectrogram`      | Spectrogram rendering and frequency analysis                    |

Several conditional and test modules exist as well, controlled by CMake options [src/CMakeLists.txt:21-78]().

Sources: [src/CMakeLists.txt:22-75]()

## Build System

Audacity 4 uses **CMake** (minimum version 3.24) as its build system, orchestrating multi-platform builds on Windows, macOS, and Linux.

- The top-level `CMakeLists.txt` sets essential build options including modules, build mode (`dev`, `testing`, `release`), and features such as VST/Nyquist plugin support and cloud integration [CMakeLists.txt:1-162]().
- Qt 6.10 or newer (with compatibility modules) is required.
- The build supports building tests, code coverage, and crash reporting integration.
- Dependency management and integration with the Muse Framework are handled through included CMake files and submodules.
- Build instructions and environment setup are detailed externally in the `BUILDING.md` file [BUILDING.md:1-87]().

Sources:  
[CMakeLists.txt:1-162](), [BUILDING.md:1-87]()

## Further Reading

This page serves as a high-level introduction. Detailed technical documentation and codebase mappings are provided in the following child pages:

- **[Repository Layout and Codebase Map](#1.1):** Detailed mapping of repository directories and module location.  
- **[Localization and Translations](#1.2):** Overview of translation files, pipeline, and tools.  
- **[System Architecture](#2):** Comprehensive architecture description including legacy bridge, audio pipeline, and build system.  
- **[Core Functionality](#3):** Core audio editing, effects, playback, and project management subsystems.  
- **[User Interface](#4):** The Qt/QML UI components and interaction areas.  
- **[Cloud and Sharing](#5):** Integration with cloud services and AudioCom.  
- **[Development Guide](#6):** Building, testing, platform-specific notes, and contributor guidelines.  
- **[Nyquist Scripting and Plug-ins](#7):** Nyquist runtime, scripting, and bundled plug-ins.  
- **[Built-in Effects Collection](#8):** Built-in effects architecture and implementations.  
- **[Tracks Panel and Realtime Effects](#9):** UI and realtime effect management details.  
- **[Glossary](#10):** Key terms and domain concepts with code pointers.

---

**End of Overview**

---

Sources:  
[src/CMakeLists.txt:1-78](), [CMakeLists.txt:1-162](), [BUILDING.md:1-87](), [help/audacity.appdata.xml:2-44](), [README.md:3-15](), [CHANGELOG.txt:3-10]()

---

# Page: Repository Layout and Codebase Map

# Repository Layout and Codebase Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .tx/config
- CMakeLists.txt
- SetupConfigure.cmake
- au3/au3defs.cmake
- au3/libraries/CMakeLists.txt
- au3/libraries/au3-utility/PackedArray.h
- au3/libraries/au3-vst3/AudacityVst3HostApplication.cpp
- au3/libraries/au3-wave-track-settings/CMakeLists.txt
- au3/modules/import-export/RegisterExportPlugins.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.h
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- buildscripts/cmake/DependencyManifest.cmake
- buildscripts/cmake/SetupBuildEnvironment.cmake
- buildscripts/cmake/SetupDependencies.cmake
- ci_build.bat
- ci_build.cmake
- help/CMakeLists.txt
- images/CMakeLists.txt
- share/CMakeLists.txt
- share/locale/CMakeLists.txt
- share/locale/audacity_en.ts
- share/locale/languages.json
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp
- src/au3wrap/CMakeLists.txt
- src/au3wrap/au3wrapDefs.cmake
- src/uicomponents/qml/Audacity/UiComponents/components/ArrowButton.qml
- src/uicomponents/qml/Audacity/UiComponents/components/TimeSignature.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/TimeSignaturePopup.qml
- src/uicomponents/tests/CMakeLists.txt
- tools/translations/extract_nyquist_strings.py
- tools/translations/process_source_ts_files.py
- tools/translations/run_lupdate.sh

</details>



This page presents a detailed overview of the Audacity repository layout and the organization of its codebase. It maps the key directories and modules, describing their responsibilities, implementation aspects, data flow where applicable, and key code entities. The goal is to help developers and maintainers quickly locate code relevant to different subsystems and understand the architectural layering between new and legacy code components.

---

## Overview and Scope

Audacity's codebase is structured to support a major transition from legacy Audacity 3 (AU3) libraries toward the modern Audacity 4 (AU4) architecture using Qt/QML for the frontend. The repository contains both:

- **src/** — Contains the new AU4 modules, implemented as C++ libraries and QML components, coordinated via CMake.
- **au3/** — Contains the legacy codebase from Audacity 3 (approx. 2900 files), representing core audio processing, project management, and plugin functionality.
- **muse/** — A submodule containing the Muse Framework that provides foundational services like dependency injection, actions, and UI utilities used extensively in AU4 modules.
- Other directories such as **buildscripts/**, **share/**, **thirdparty/**, **tools/**, **docs/**, and **.vscode/** provide build automation, resources, external dependencies, developer tools, documentation, and IDE configuration respectively.

The repository emphasizes modularity, backward compatibility via bridging layers, and cross-platform capabilities. The legacy AU3 code is consumed and wrapped by new AU4 modules, enabling gradual migration while preserving functionality.

---

## Top-Level Repository Directories

```plaintext
/
├─ src/
├─ au3/
├─ muse/
├─ buildscripts/
├─ share/
├─ thirdparty/
├─ tools/
├─ docs/
├─ .vscode/
├─ CMakeLists.txt
├─ etc.
```

### 1. `src/`

- Contains all **Audacity 4 modules** (the new architecture).
- These are generally modern C++ libraries, QML UI elements, and application logic coordinated by `src/CMakeLists.txt`.
- Examples of AU4 modules present:
  - `appshell/` — Application shell and main window.
  - `audio/` — Core audio modules.
  - `context/`, `project/`, `preferences/` — Core application state and configuration.
  - `projectscene/` — The project scene/view system.
  - `spectrogram/`, `automation/`, `trackedit/`, `effects/` — Audio visualizations and processing.
  - `playback/`, `record/` — Audio playback and recording.
  - `importexport/` — Import/export of audio and project data.
  - `uicomponents/` — QML components used by the UI.
  - `toast/`, `stubs/`, `app/` — Supporting modules and application entry point.

- The top-level AU4 modules are conditionally included by variables such as `AU_BUILD_APPSHELL_MODULE` in the `src/CMakeLists.txt`, enabling modular build configuration.

- Key roles for these modules include GUI, audio processing frontend, playback controls, effects, and project management.

- The `src/CMakeLists.txt` sets up the build of these modules sequentially and manages dependencies between them.

---

### 2. `au3/`

- Contains the legacy **Audacity 3 libraries and modules**.
- This is a large directory structure (~2900 files) implementing core audio processing, file handling, UI abstractions via wxWidgets, plugin management, and project I/O.

- The legacy code is wrapped and consumed by the AU4 frontend via the **au3wrap** module in `src/au3wrap/`.

- AU3 libraries are separately built and linked as static libraries, exposing their APIs via specially configured CMake macros and compatibility layers declared in `au3defs.cmake`.

- Examples of important AU3 libraries:
  - `WaveTrack` — Audio data and track abstractions.
  - `ProjectFileIO` — SQLite-based project file reading/writing.
  - `PluginManager` — Handling VST, LV2, Audio Unit, and Nyquist plugins.
  - `AudioIO` — Audio device management and driver controllers.
  - `au3audio` — Audio engine interaction layers.

- The bridging to AU4 is achieved by `au3wrap` sources which wrap AU3 APIs into modern interfaces. This allows the new Qt-based GUI and front-end functionality to remain responsive and modern while leveraging well-tested legacy audio backends.

---

### 3. `muse/` (Submodule)

- This submodule is the **Muse Framework**, a shared framework initially developed for MuseScore but here used extensively by Audacity 4.

- Provides foundational libraries and services:
  - Dependency Injection and Inversion of Control (IoC).
  - Action handling and dispatch systems.
  - Interactive utilities.
  - Modular UI components and extensions.
  
- AU4 modules depend on the Muse Framework for core infrastructure, providing a stable scaffolding for application startup, event routing, and service management.

- The framework provides a modern, extensible, and testable backbone for AU4, contrasting with the more monolithic legacy au3 code.

---

### 4. `buildscripts/`

- Contains build automation scripts and CMake helper modules.

- Includes platform-specific CI build scripts (`ci/`), and common CMake modules like `SetupDependencies.cmake` and `DependencyManifest.cmake` that manage external dependencies and setup.

- Coordinates third-party dependencies, test configurations, and packaging details.

- The main CMake entry `CMakeLists.txt` and `src/CMakeLists.txt` depend on these helper scripts.

---

### 5. `share/`

- Contains **shared resources and localization data**:
  - `locale/` — Translation `.ts` files supporting multi-language interfaces.
  - `nyquist-plug-ins/` — Nyquist effect scripts as built-in plugins.
  - `testflowscripts/` — Scripts for automated UI and code testing.
  - `workspaces/` — QML workspace configuration files.

- Contains various user-facing resources loaded at runtime and packaging time.

---

### 6. `thirdparty/`

- Contains **external libraries and SDKs** bundled or referenced:
  - LV2 plugin SDK, VST3 SDK, rapidjson, pffft, portmixer, among others.

- Used by both AU3 and AU4 modules to support audio processing, plugin hosting, and audio APIs.

- Dependency management and integration is orchestrated via CMake scripts in `buildscripts/SetupDependencies.cmake`.

---

### 7. `tools/`

- Developer and build tools:
  - Translation pipeline helpers (`run_lupdate.sh`, `process_source_ts_files.py`, `extract_nyquist_strings.py`).
  - AU3 to AU4 migration helpers.
  
- Supports workflows like localization extraction, code generation, and plugin discovery.

---

### 8. `docs/`

- Project documentation including technical design documents, coding guidelines, change logs, and contribution instructions.

- Useful for developer onboarding and reference.

---

### 9. `.vscode/`

- Visual Studio Code editor configuration:
  - Workspace settings.
  - Debug configurations.
  - Build tasks.

- Facilitates cross-platform development using VSCode.

---

## Build System and Module Inclusion

Audacity uses CMake to coordinate building the complex codebase. Configuration is layered:

- **Root `CMakeLists.txt`**: Configures project-wide options, modules, build modes, platform specifics, and external dependencies. It includes `SetupConfigure.cmake` for build mode and revision setup.

- **`src/CMakeLists.txt`**: Responsible for building individual AU4 modules. It adds subdirectories conditionally, e.g. appshell, audio, au3wrap, playback, etc.

- **Legacy `src/au3wrap/CMakeLists.txt`**: Builds the au3wrap module with global AU3 state and wraps legacy libraries. It also manages linking with third party libraries such as pffft and portmixer, and includes AU3 libraries as subdirectories.

- AU3 libraries have their own cmake under `au3/libraries/CMakeLists.txt`, aggregating all legacy libraries like `au3-wave-track`, `au3-project`, `au3-effects`, and others — exposing them for linkage.

### Module Build Selection

Build modules are controlled by CMake options, e.g.:

- `AU_BUILD_APPSHELL_MODULE` for frontend shell.
- `AU_BUILD_PLAYBACK_MODULE` includes `au3audio` and `playback`.
- `AU_BUILD_RECORD_MODULE` for recording support.
- `AU_BUILD_EFFECTS_MODULE` for the effects framework.
- `AU_BUILD_CLOUD_AUDIOCOM` for cloud integration features.

---

## Meridian Diagram: Repository Directory Structure to Major Systems

```mermaid
graph TD
    Root["Root Directory"]
    Src["src/ (Audacity 4 modules)"]
    Au3["au3/ (Audacity 3 legacy codebase)"]
    Muse["muse/ (Muse Framework submodule)"]
    BuildScripts["buildscripts/ (Build automation & CMake helpers)"]
    Share["share/ (locale, nyquist plugins, testflows, workspaces)"]
    ThirdParty["thirdparty/ (External libs)"]
    Tools["tools/ (developer tools, translation scripts)"]
    Docs["docs/ (documentation)"]
    Vscode[".vscode/ (IDE config)"]

    Root --> Src
    Root --> Au3
    Root --> Muse
    Root --> BuildScripts
    Root --> Share
    Root --> ThirdParty
    Root --> Tools
    Root --> Docs
    Root --> Vscode

    Src -->|Contains AU4 modules| Appshell["appshell (app shell & UI)"]
    Src --> Audio["audio (audio processing)"]
    Src --> Au3wrap["au3wrap (legacy bridge)"]
    Src --> Playback["playback (playback controls)"]
    Src --> Record["record (recording)"]
    Src --> Effects["effects (effects framework)"]
    Src --> ProjectScene["projectscene (project view)"]
    Src --> Preferences["preferences (app settings)"]
    Src --> ImportExport["importexport (import/export audio/files)"]
    Src --> Uicomponents["uicomponents (QML components)"]
    Src --> App["app (main app entry)"]

    Au3 --> Libraries["Legacy libraries (wave track, project, plugin, etc.)"]
    Muse --> Framework["Provides dependency injection, action dispatch, UI foundation"]
    BuildScripts --> BuildHelpers["CMake helper files, dependency manifests"]
    Share --> Locale["Localization files (TS)"]
    Share --> NyquistPlugins["Nyquist built-in plugins"]
    Share --> TestFlows["UI/Code test scripts"]
    Share --> Workspaces["Workspace config files"]

    ThirdParty --> SDKs["Plugin SDKs, JSON, FFT, PortMixer"]
```

**Sources:**  
- `src/CMakeLists.txt:1-79`  
- `src/au3wrap/CMakeLists.txt:1-145`  
- `au3/libraries/CMakeLists.txt:1-155`  
- `buildscripts/cmake/SetupDependencies.cmake:1-34`  
- `.gitignore:1-280` (to identify resource file locations)  

---

## AU4 Modules and Legacy AU3 Integration

The **src/** directory hosts the new modules following the AU4 architecture. The legacy AU3 libraries inside `au3/` integrate into AU4 primarily through the **au3wrap** module located in `src/au3wrap/`. This wrapping layer:

- Manages global state for legacy components.
- Bridges data types (e.g., WxWidgets types) between AU3 and Qt.
- Uses DomConverter and DomAccessor patterns to translate legacy DOM model state into modern front-end representations.
- Wraps legacy audio processing libraries to provide interfaces usable by new modules.

This allows a stepwise migration — existing legacy modules provide stable functionality while new code develops around them with modern UI and module boundaries.

### Key Bridge Components in `au3wrap/`:

- `au3wrapmodule.cpp/h` — Main interface and bridge logic.
- `internal/domconverter.*` – Logic for converting legacy DOM data to AU4 representation.
- `internal/wxtypes_convert.h` – Conversions for wxWidgets data types.
- `internal/au3project.*` — Legacy project handling wrappers.
- Other utilities for logging, progress dialogs, audiometer, and track color management.

---

## Code Entity to System Map Diagram

```mermaid
graph TD
    AU4_Modules["src/ Audacity 4 Modules"]
    AU3wrap["src/au3wrap (Legacy bridge)"]
    Legacy_AU3["au3/ Audacity 3 Legacy Codebase"]
    MuseFW["muse/ Muse Framework"]
    BuildSys["buildscripts/ Build & Dependency Scripts"]
    ShareRes["share/ Resource & Localization"]
    ThirdPartyLibs["thirdparty/ External SDKs"]

    AU4_Modules -->|DependsOn| AU3wrap
    AU3wrap -->|Wraps| Legacy_AU3
    AU4_Modules -.->|Uses| MuseFW
    AU4_Modules -->|ConfiguredBy| BuildSys
    AU3wrap -->|LinksTo| ThirdPartyLibs
    AU4_Modules -->|Loads| ShareRes

    subgraph AU4_Modules
        Appshell["appshell/"]
        Audio["audio/"]
        Playback["playback/"]
        Record["record/"]
        Effects["effects/"]
        ProjectScene["projectscene/"]
        Preferences["preferences/"]
        ImportExport["importexport/"]
        UIComp["uicomponents/"]
        AppMain["app/"]
    end

    subgraph Legacy_AU3
        WaveTrack["WaveTrack lib"]
        ProjectFileIO["ProjectFileIO"]
        PluginManager["PluginManager"]
        AudioIO["AudioIO"]
        OtherLibs["Other core libs"]
    end

    subgraph MuseFW
        IoC["IoC & Dependency Injection"]
        Actions["Action Dispatching"]
        UI["UI Foundation & QML"]
    end

    subgraph BuildSys
        SetupDeps["SetupDependencies.cmake"]
        DependencyManifest["DependencyManifest.cmake"]
    end
```

This diagram highlights the dependency flow: AU4 modules depend on the legacy AU3 backend via au3wrap, utilize Muse Framework for infrastructure, and rely on build scripts and resource directories to complete configuration and runtime data.

**Sources:**  
- `src/CMakeLists.txt:21-79`  
- `src/au3wrap/CMakeLists.txt:22-145`  
- `au3/libraries/CMakeLists.txt:1-155`  
- `buildscripts/cmake/SetupDependencies.cmake:1-34`  

---

## Directory-Level Descriptions with Key Files and Classes

| Directory       | Description                                                                                   | Key Files / Classes                              |
|-----------------|-----------------------------------------------------------------------------------------------|-------------------------------------------------|
| `src/appshell`  | Main application shell implementation. Manages window, menus, startup, sessions, and toolbars.| `appshellmodule.cpp`, mainwindowtitleprovider.cpp  |
| `src/audio`     | Core audio processing modules.                                                               | Audio engine abstractions, audio buffers         |
| `src/au3wrap`   | Bridge module wrapping legacy AU3 code. Provides compatibility and conversion utilities.     | `au3wrapmodule.cpp/h`, `domconverter.cpp/h`, `wxtypes_convert.h` |
| `src/playback`  | Playback control and scheduling. Interfaces with legacy audio io.                             | `PlaybackController`, `Au3Player`                |
| `src/record`    | Recording subsystem.                                                                           | `RecordController`, `Au3Record`                   |
| `src/effects`   | Effects framework and UI integration.                                                        | `effects_base/`, plugin scanning and execution   |
| `src/project`   | Project management including file I/O, metadata, autosave.                                   | `AudacityProject`, projectfileio wrappers        |
| `src/projectscene`| Project scene and track view system.                                                        | `TracksItemsView.qml`, `TrackClipsContainer`, selection controllers |
| `src/preferences`| Preferences dialog, persistence, and application of user settings.                           | `PreferencesDialog.qml`, model classes            |
| `src/importexport`| Audio and label import/export subsystem.                                                    | `Au3Exporter`, `Au3Importer`                       |
| `src/uicomponents`| Reusable QML UI components and theming system.                                             | Custom QML widgets like KnobControl.qml          |
| `muse/`         | Muse Framework submodule providing foundational layers.                                      | Dependency injection, action framework            |
| `au3/libraries` | Legacy AU3 static libraries implementing core legacy functionality.                          | `au3-wave-track/`, `au3-project/` lib directories|
| `buildscripts/` | CMake helper scripts for dependency setup, build orchestration, CI integration.              | `SetupDependencies.cmake`, `DependencyManifest.cmake` |
| `share/`        | Application resources and localization files.                                                | `locale/*.ts` translation files, `nyquist-plug-ins/` |
| `thirdparty/`   | External libraries and plugin SDKs.                                                          | LV2 SDK, VST3 SDK, RapidJSON                      |
| `tools/`        | Development and translation tooling.                                                        | `run_lupdate.sh`, `process_source_ts_files.py`   |
| `docs/`         | Documentation files.                                                                          | User and developer guides                          |
| `.vscode/`      | IDE workspace and debugging configuration files.                                            | `settings.json`, `launch.json`                     |

---

## Integration and Data Flow Highlights

- **Legacy AU3 libraries** perform heavy-lifting audio logic and file I/O.

- **au3wrap** acts as a translation and adaptation layer — converting legacy DOM structures via `DomConverter` and interfacing with legacy wxWidgets types.

- **Muse Framework** provides actions dispatching and dependency injection to manage command routing and modular services within AU4 modules.

- **AU4 frontend modules** rely on these services to build a reactive, modern, Qt/QML user interface.

### Example: Audio Playback Data Flow

1. User triggers playback via app shell UI (`appshell` module).  
2. Playback routed through `playback` module, interfacing with legacy audio engine wrappers in `au3audio` (part of `playback` build conditionally included).  
3. `au3wrap` forwards commands to AU3 audio libraries for device management (`AudioIO`), scheduling (`PlaybackSchedule`), and metering (`au3audiometer`).  
4. Audio buffer flows through legacy audio graph before producing output.  
5. Metering and playback state feed back into AU4 UI components via signals and observers.  

---

## Summary

This repository consists of a layered architecture with clear segmentation:

- `src/` contains new, modular AU4 components mostly written in C++ and QML.

- `au3/` preserves the legacy core logic, interfaced via the `au3wrap` compatibility bridge.

- The `muse/` submodule offers reuse of proven framework features developed for modularity and UI.

- Build scripts and resource directories support cross-platform builds, localization, and tooling.

Understanding this layout is crucial for navigating the complex migration of Audacity from legacy codebase to a modern architecture.

---

If you intend to explore specific subsystems such as localization, build system, or core functionality, please refer to their corresponding child pages linked from the main documentation index.

---

**Sources:**  
- `src/CMakeLists.txt:1-79`  
- `CMakeLists.txt:1-183`  
- `src/au3wrap/CMakeLists.txt:1-145`  
- `au3/libraries/CMakeLists.txt:1-155`  
- `buildscripts/cmake/SetupDependencies.cmake:1-34`  
- `buildscripts/cmake/DependencyManifest.cmake:1-57`  
- `au3/au3defs.cmake:1-189`  
- `.gitignore:1-280`  
- `share/locale/audacity_en.ts:1-151`

---

# Page: Localization and Translations

# Localization and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/au4_build_linux.yml
- .github/workflows/au4_build_macos.yml
- .github/workflows/au4_build_windows.yml
- .github/workflows/au4_check_codestyle.yml
- .github/workflows/au4_check_submodules.yml
- .github/workflows/au4_check_unit_tests.yml
- .github/workflows/au4_deps_matrix.yml
- .github/workflows/au4_testflow.yml
- .github/workflows/au4_update_learn_playlists.yml
- .github/workflows/cleanup_ccache.yml
- .github/workflows/translate_lupdate.yml
- .github/workflows/translate_tx_pull_to_s3.yml
- .github/workflows/translate_tx_push.yml
- buildscripts/ci/checkcodestyle/check_qml_codestyle.cmake
- buildscripts/ci/tools/list_testflow_scripts.sh
- buildscripts/ci/tools/run_testflow_case.sh
- buildscripts/ci/translation/s3_packandsend.py
- buildscripts/ci/translation/s3_packandsend.sh
- buildscripts/cmake/SetupDevEnvironment.cmake
- share/locale/audacity_ar.ts
- share/locale/audacity_co.ts
- share/locale/audacity_cs.ts
- share/locale/audacity_da.ts
- share/locale/audacity_de.ts
- share/locale/audacity_el.ts
- share/locale/audacity_es.ts
- share/locale/audacity_et.ts
- share/locale/audacity_eu.ts
- share/locale/audacity_fi.ts
- share/locale/audacity_fr.ts
- share/locale/audacity_gl.ts
- share/locale/audacity_hy.ts
- share/locale/audacity_id.ts
- share/locale/audacity_it.ts
- share/locale/audacity_ja.ts
- share/locale/audacity_ka.ts
- share/locale/audacity_ko.ts
- share/locale/audacity_mr.ts
- share/locale/audacity_nb.ts
- share/locale/audacity_nl.ts
- share/locale/audacity_nn.ts
- share/locale/audacity_pl.ts
- share/locale/audacity_pt_BR.ts
- share/locale/audacity_pt_PT.ts
- share/locale/audacity_ro.ts
- share/locale/audacity_ru.ts
- share/locale/audacity_sk.ts
- share/locale/audacity_sl.ts
- share/locale/audacity_sv.ts
- share/locale/audacity_tr.ts
- share/locale/audacity_uk.ts
- share/locale/audacity_vi.ts
- share/locale/audacity_zh_CN.ts
- share/locale/audacity_zh_TW.ts
- share/testflowscripts/disabled.json

</details>



This page documents the localization and translation pipeline of Audacity 4. It covers how language translations are managed, implemented, extracted from source, integrated with external translation services (Transifex), and packaged for deployment. This involves source translation files (*.ts), configuration files, custom tooling scripts in the `tools/` directory, and cloud packaging workflows using S3 and CI pipelines.

---

## Key Components of the Translation Pipeline

- **Translation Source Files (`share/locale/*.ts`)**:  
  Audacity stores translation source files in the `share/locale/` directory. Each translation is a `.ts` file named with the pattern `audacity_<language_code>.ts` (e.g., `audacity_ja.ts` for Japanese). These XML-based Qt Linguist TS files contain all translatable strings extracted from the source code and UI QML files as contexts and messages. They hold original strings and their translations.

- **Language Metadata (`languages.json`)**:  
  This JSON file (`share/locale/languages.json`) maintains metadata about supported languages, mapping language codes to human-readable names and other properties. It guides the processing scripts in managing the existing translations and helps in packaging and deployment.

- **Translation Tools (`tools/translations`)**:  
  The `tools/translations/` folder contains scripts and helpers essential for managing Audacity's translations. These include tools for updating source translation files, migrating legacy translation formats, extracting strings from specialized code like Nyquist scripts, and processing the source `.ts` files to generate the deployable `.qm` binaries.

---


## Translation Extraction and Source `.ts` Maintenance

### `run_lupdate.sh`
This shell script automates running `lupdate`, the Qt tool used to extract translatable strings from source files and update the `.ts` files. It processes both C++ and QML source code to generate/update the TS files under `share/locale/`.

- It ensures `.ts` files are synchronized with the latest string changes from the codebase.
- This process is usually triggered during the development cycle before pushing updates to translations or extracting new strings.

### `process_source_ts_files.py`
This Python script processes the `.ts` files after extraction to clean up or modify the translation source files as needed. It may be used for bulk operations such as migrating structure or ensuring consistent schema across `.ts` files.

### `extract_nyquist_strings.py`
Nyquist plug-ins (Lisp-like scripting extensions) have their own translation strings embedded in scripts. This tool extracts those specialized strings and prepares them in a format that can be merged into the primary `.ts` files.

### AU3-to-AU4 Migration Helpers
These helpers assist in migrating translation resources from the legacy Audacity 3 codebase (AU3) to the new Audacity 4 codebase (AU4), aligning translation keys and sources with the new Qt/QML frontend.

---

## Translation File Details

- **`.ts` File Structure**: Each TS file comprises multiple `<context>` elements corresponding to UI components and logical groups. Within contexts, `<message>` elements contain source strings and their translations. Locations indicate original source files and lines.

- Example excerpt from `share/locale/audacity_ja.ts`:
  ```xml
  <context>
    <name>Playback</name>
    <message>
      <location filename="../../src/playback/qml/Audacity/Playback/toolbars/PlaybackMeterCustomisePopup.qml" line="72"/>
      <source>Meter style</source>
      <translation>メーターのスタイル</translation>
    </message>
  </context>
  ```
- These translations are loaded by Qt at runtime based on the user's locale settings, enabling UI localization.

---

## Integration with Transifex

Audacity uses **Transifex**, a cloud-based localization platform, to manage translations collaboratively.

- The CI workflow `.github/workflows/translate_tx_pull_to_s3.yml` automates:
  - Pulling translations from Transifex with the command `tx pull -a -f`.
  - Updating local `.ts` files under `share/locale/`.
  - Optionally creating a pull request on GitHub for in-repo translations updates.
  - Optionally packaging translation files and pushing to an S3 bucket for distribution.

- This workflow is triggered on schedules (weekday mornings UTC) or manually via workflow dispatch with inputs controlling PR creation and S3 pushing behavior.

- Transifex API tokens and S3 credentials are stored as GitHub secrets and validated before workflow execution.

---

## Packaging Translations for Deployment

Translation files are packaged and uploaded as deployable artifacts to an AWS S3 bucket. This enables clients or installers to download precompiled translation binaries (`.qm` files) efficiently.

### Packaging Process (`buildscripts/ci/translation/s3_packandsend.py`)

- The script scans the `share/locale/` folder, processing each language `.ts` file named with the `audacity_<lang>.ts` pattern.
- Checks timestamps of `.ts` and `.qm` files to decide which need recompilation.
- Compiles `.ts` files to `.qm` binary translation files using `lrelease`.
- Generates a ZIP archive per language (`locale_<lang>.zip`) containing the `.qm` file.
- Calculates SHA1 hashes and file sizes for integrity verification.
- Uploads ZIP files and a `details.json` manifest describing available language packages to the configured S3 URL.
- Updates the `details.json` with metadata including file names, size, hashes, and language names from `languages.json`.

This packaging script is integrated into the GitHub Actions translation workflow if pushing to S3 is enabled.

---

## Data Flow Diagram: Localization Source to Deployment Package

```mermaid
flowchart LR
  A[Source code (C++ & QML)] -->|run_lupdate.sh| B[share/locale/*.ts files]
  C[Nyquist scripts] -->|extract_nyquist_strings.py| B
  B -->|process_source_ts_files.py| B
  B -->|tx push/pull| D[Transifex platform]
  D --> |tx pull| B
  B -->|lrelease| E[.qm files]
  E -->|zip| F[locale_<lang>.zip archives]
  F --> |Upload| G[S3 Bucket (audacity-updates/languages/4.0/)]
  G --> H[Installer/Clients download & load translations at runtime]
```

Sources:  
- `share/locale/audacity_ja.ts` (example translation file)  
- `.github/workflows/translate_tx_pull_to_s3.yml` (Transifex pull & package workflow)  
- `buildscripts/ci/translation/s3_packandsend.py` (S3 packaging script)  
- `tools/translations/run_lupdate.sh`, `process_source_ts_files.py`, `extract_nyquist_strings.py` (implied names and roles)  

---

## Code Entity Mapping to Natural Language Elements

This diagram connects system names in the translation domain to their corresponding codebase artifacts and workflows:

```mermaid
graph TD
  subgraph TranslationFiles
    LAT[TS Files: share/locale/audacity_*.ts]
    QM[QM Binary Files: share/locale/audacity_*.qm]
    LANGJSON[Languages JSON: share/locale/languages.json]
  end

  subgraph ToolsScripts
    RUNLUP[run_lupdate.sh]
    PROCTS[process_source_ts_files.py]
    EXTRNYQ[extract_nyquist_strings.py]
    S3PACK[s3_packandsend.py]
  end

  subgraph CIWorkflows
    TXPULL[translate_tx_pull_to_s3.yml]
  end

  LAT -->|processed by| PROCTS
  LAT -->|compiled by lrelease| QM
  QM -->|archived, hashed, uploaded by| S3PACK
  LANGJSON -->|read by| S3PACK
  LAT -->|generated/updated by| RUNLUP
  EXTRNYQ -->|injects strings into| LAT
  TXPULL -->|invokes| RUNLUP
  TXPULL -->|executes| S3PACK
  TXPULL -->|syncs| LAT
```

Sources: Same as previous section.

---

## Summary of Localization Workflow

1. **Extraction:** Developers modify source code and run `run_lupdate.sh` to update `.ts` files with new strings. Nyquist scripts are separately scanned.

2. **Translation:** Translators contribute translations on Transifex platform.

3. **Synchronization:** CI workflow pulls updated translations from Transifex, updating `.ts` files in the repo, optionally creating PRs for review.

4. **Compilation:** `.ts` files are compiled into `.qm` binary files with `lrelease`.

5. **Packaging:** `.qm` files are zipped per language, checksummed, metadata generated or updated in `details.json`.

6. **Distribution:** Language packages uploaded to S3 and used by client builds or installers to provide localized UI at runtime.

---

## Additional Notes

- Qt Linguist tools are the standard for `.ts` file manipulation.
- Transifex handles translation versioning and collaboration.
- The packaging script relies on timestamps to optimize recompilation and upload effort.
- The language JSON file catalogs supported translations and links codes to names.
- S3 bucket and credentials URLs are configured via environment or config files (`languages.cfg`).
- Translation upkeep is automated frequently (every weekday morning) by CI workflows for freshness.
- The Audacity UI fetches and applies translations dynamically based on the system locale or user selection.

---

This documentation gives a comprehensive technical overview of how Audacity manages internationalization and localization in its transition to the Qt/QML frontend with automated cloud-enabled translation workflows and robust packaging for multilingual UI delivery.

---

# References

- share/locale/audacity_ja.ts (lines 1-150)  
- .github/workflows/translate_tx_pull_to_s3.yml (lines 1-132)  
- buildscripts/ci/translation/s3_packandsend.py (lines 1-140)  
- tools/translations/run_lupdate.sh (script, implied)  
- tools/translations/process_source_ts_files.py (script, implied)  
- tools/translations/extract_nyquist_strings.py (script, implied)  

Sources: share/locale/audacity_ja.ts, .github/workflows/translate_tx_pull_to_s3.yml, buildscripts/ci/translation/s3_packandsend.py

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- SetupConfigure.cmake
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- buildscripts/cmake/PrepareDepsSources.cmake
- ci_build.cmake
- help/CMakeLists.txt
- images/CMakeLists.txt
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/app_config.h.in
- src/app/appfactory.cpp
- src/app/cmdoptions.h
- src/app/commandlineparser.cpp
- src/app/commandlineparser.h
- src/app/guiapp.cpp
- src/app/guiapp.h
- src/app/main.cpp
- src/app/pluginregistrationapp.cpp
- src/app/pluginregistrationapp.h
- src/app/windows_version.rc.in
- src/appshell/appshelltypes.h
- src/appshell/internal/startupscenario.cpp
- src/appshell/internal/startupscenario.h
- src/appshell/istartupscenario.h
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp

</details>





## Purpose and Scope

This document provides a high-level overview of Audacity's system architecture, including its layered design, modular organization, and framework integration. It explains how the major components relate to each other and how the build system orchestrates compilation.

For detailed information about specific aspects of the architecture:
- Build system configuration and CMake options: see [Build System and Configuration](#2.1)
- Individual module responsibilities and structure: see [Module Organization](#2.2)
- Muse Framework services and integration: see [Muse Framework Integration](#2.3)
- Legacy Audacity 3 code bridge: see [Legacy Audacity 3 Bridge](#2.4)
- Audio signal flow and processing: see [Audio Pipeline and Processing](#2.5)


## Architectural Overview

Audacity 4 employs a layered, modular architecture built on top of the Muse Framework (borrowed from MuseScore Studio). The system is organized into distinct layers with clear separation of concerns, supporting conditional compilation for flexible build configurations.

### Core Architectural Principles

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        app["app/ [src/app]"]
        appshell["appshell/ [src/appshell]"]
        context["context/ [src/context]"]
    end
    
    subgraph DomainLayer["Domain Layer"]
        audio["audio/ [src/audio]"]
        project["project/ [src/project]"]
        trackedit["trackedit/ [src/trackedit]"]
        spectrogram["spectrogram/ [src/spectrogram]"]
        playback["playback/ [src/playback]"]
        record["record/ [src/record]"]
        effects["effects/ [src/effects]"]
    end
    
    subgraph PresentationLayer["Presentation Layer"]
        projectscene["projectscene/ [src/projectscene]"]
        uicomponents["uicomponents/ [src/uicomponents]"]
    end
    
    subgraph InfrastructureLayer["Infrastructure Layer"]
        importexport["importexport/ [src/importexport]"]
        au3wrap["au3wrap/ [src/au3wrap]"]
        au3audio["au3audio/ [src/au3audio]"]
        stubs["stubs/ [src/stubs]"]
    end
    
    subgraph FrameworkLayer["Muse Framework Layer"]
        MuseGlobal["muse::global"]
        MuseUI["muse::ui"]
        MuseActions["muse::actions"]
        MuseAudioPlugins["muse::audioplugins"]
    end
    
    app --> appshell
    app --> context
    appshell --> projectscene
    projectscene --> trackedit
    trackedit --> audio
    audio --> playback
    audio --> record
    effects --> audio
    project --> importexport
    importexport --> au3wrap
    playback --> au3audio
    au3audio --> au3wrap
    
    app --> MuseGlobal
    appshell --> MuseUI
    trackedit --> MuseActions
    effects --> MuseAudioPlugins
    
    classDef optional stroke-dasharray: 5 5
    class appshell,projectscene,playback,record,effects,au3audio optional
```

**Sources:** [CMakeLists.txt:208-210](), [src/CMakeLists.txt:21-75]()


The architecture consists of five primary layers:

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| **Application Layer** | Application lifecycle, global state, UI shell | `app`, `appshell`, `context` |
| **Presentation Layer** | User interface components and visualization | `projectscene`, `uicomponents` |
| **Domain Layer** | Core business logic for audio, editing, effects | `audio`, `project`, `trackedit`, `playback`, `record`, `effects`, `spectrogram` |
| **Infrastructure Layer** | Technical services, I/O, legacy bridge | `importexport`, `au3wrap`, `au3audio`, `stubs` |
| **Framework Layer** | Foundational services from Muse Framework | `muse::global`, `muse::ui`, `muse::actions`, etc. |

**Sources:** [src/CMakeLists.txt:21-75]()


## Module Compilation Control

The build system divides modules into two categories based on compilation requirements:

### Always-Compiled Core Modules

```mermaid
graph LR
    CMake["src/CMakeLists.txt"] --> AlwaysBuilt["Always Built"]
    AlwaysBuilt --> au3wrap["au3wrap"]
    AlwaysBuilt --> audio["audio"]
    AlwaysBuilt --> context["context"]
    AlwaysBuilt --> project["project"]
    AlwaysBuilt --> spectrogram["spectrogram"]
    AlwaysBuilt --> trackedit["trackedit"]
    AlwaysBuilt --> importexport["importexport"]
    AlwaysBuilt --> uicomponents["uicomponents"]
    AlwaysBuilt --> stubs["stubs"]
```

These modules are always included in every build configuration. They provide essential functionality that cannot be disabled.

**Sources:** [src/CMakeLists.txt:21-75]()


### Conditionally-Compiled Optional Modules

```mermaid
graph TB
    BuildFlags["Build Configuration Flags"] --> Conditional["Conditionally Built"]
    
    Conditional -->|AU_BUILD_APPSHELL_MODULE| appshell["appshell"]
    Conditional -->|AU_BUILD_PROJECTSCENE_MODULE| projectscene["projectscene"]
    Conditional -->|AU_BUILD_PLAYBACK_MODULE| playback["playback + au3audio"]
    Conditional -->|AU_BUILD_RECORD_MODULE| record["record"]
    Conditional -->|AU_BUILD_EFFECTS_MODULE| effects["effects"]
    
    appshell -.->|default: ON| ON1[ON]
    projectscene -.->|default: ON| ON2[ON]
    playback -.->|default: ON| ON3[ON]
    record -.->|default: ON| ON4[ON]
    effects -.->|default: ON| ON5[ON]
```

These modules can be disabled via CMake options to create lightweight builds (e.g., for unit testing or minimal installations). While they default to `ON`, they can be disabled by setting the corresponding `AU_BUILD_*` flag to `OFF`.

**Sources:** [CMakeLists.txt:22-63](), [CMakeLists.txt:103-121]()


## Build Configuration System

### Build Variables and Their Effects

The root `CMakeLists.txt` defines several key configuration variables that control the build:

```mermaid
graph TD
    RootCMake["Root CMakeLists.txt"] --> BuildMode["AU4_BUILD_MODE"]
    RootCMake --> BuildConfig["AU4_BUILD_CONFIGURATION"]
    RootCMake --> ModuleFlags["Module Control Flags"]
    
    BuildMode --> dev["dev<br/>Development/Nightly"]
    BuildMode --> testing["testing<br/>Alpha/Beta/RC"]
    BuildMode --> release["release<br/>Stable Release"]
    
    BuildConfig --> app["app<br/>Desktop Application"]
    BuildConfig --> portable["app-portable<br/>Portable App (Windows)"]
    BuildConfig --> utest["utest<br/>Unit Tests Only"]
    
    ModuleFlags --> AU_BUILD_APPSHELL["AU_BUILD_APPSHELL_MODULE"]
    ModuleFlags --> AU_BUILD_EFFECTS["AU_BUILD_EFFECTS_MODULE"]
    ModuleFlags --> AU_BUILD_PLAYBACK["AU_BUILD_PLAYBACK_MODULE"]
    ModuleFlags --> AU_BUILD_RECORD["AU_BUILD_RECORD_MODULE"]
    ModuleFlags --> AU_BUILD_PROJECTSCENE["AU_BUILD_PROJECTSCENE_MODULE"]
```

| Variable | Purpose | Values |
|----------|---------|--------|
| `AU4_BUILD_MODE` | Controls optimization and features | `dev`, `testing`, `release` |
| `AU4_BUILD_CONFIGURATION` | Defines build target type | `app`, `app-portable`, `utest` |
| `AU_BUILD_*_MODULE` | Enables/disables optional modules | `ON` or `OFF` (default: `ON`) |

**Sources:** [CMakeLists.txt:57-121](), [SetupConfigure.cmake:24-66]()


### Dependency Integration Points

```mermaid
graph TB
    subgraph ExternalDeps["External Dependencies"]
        Qt["Qt 6.2.4+<br/>QT_MIN_VERSION"]
        Au3Root["Audacity 3 Codebase<br/>AUDACITY_ROOT"]
        ThirdParty["Third Party<br/>sqlite, soxr, pffft, etc."]
    end
    
    subgraph MuseIntegration["Muse Framework Integration"]
        MusePath["MUSE_FRAMEWORK_PATH"]
        MuseSrc["MUSE_FRAMEWORK_SRC_PATH"]
        MuseModules["15+ Muse Modules<br/>MUSE_MODULE_*"]
    end
    
    subgraph BuildOutput["Build Output"]
        Executable["audacity [src/app/main.cpp]"]
        Tests["Unit Tests<br/>MUSE_ENABLE_UNIT_TESTS"]
    end
    
    Qt --> Executable
    ThirdParty --> Executable
    Au3Root --> au3wrap["au3wrap [src/au3wrap]"]
    au3wrap --> Executable
    
    MusePath --> MuseSrc
    MuseSrc --> MuseModules
    MuseModules --> Executable
    
    Executable --> Tests
```

**Sources:** [CMakeLists.txt:30-31](), [CMakeLists.txt:47](), [CMakeLists.txt:194-209](), [src/au3wrap/CMakeLists.txt:64-72]()



## Framework Services Integration

Audacity integrates with the Muse Framework, which provides foundational services. The integration is controlled through `MUSE_MODULE_*` flags:

| Muse Module | State | Purpose |
|-------------|-------|---------|
| `muse::global` | ON | Core framework services |
| `muse::ui` | ON | UI infrastructure and QML support |
| `muse::actions` | ON | Action dispatch system |
| `muse::audioplugins` | ON | Plugin management |
| `muse::network` | ON | HTTP/Cloud services |
| `muse::workspace` | ON | Settings and layout persistence |
| `muse::shortcuts` | ON | Keyboard binding system |
| `muse::languages` | ON | Internationalization |
| `muse::diagnostics` | ON | Logging and diagnostics |
| `muse::accessibility` | ON | Accessibility support |
| `muse::cloud` | ON | Cloud integration |
| `muse::draw` | ON | Drawing utilities |
| `muse::extensions` | ON | Extension system |
| `muse::learn` | ON | Tutorial/learning system |
| `muse::testflow` | ON | Automated testing |
| `muse::audio` | OFF | Not used (Audacity has its own) |

**Sources:** [CMakeLists.txt:71-101]()



## Legacy Audacity 3 Bridge Architecture

Audacity 4 maintains compatibility with the Audacity 3 codebase through a bridge architecture:

```mermaid
graph LR
    subgraph AU4["Audacity 4 Modules"]
        playback["playback/"]
        importexport["importexport/"]
        trackedit["trackedit/"]
    end
    
    subgraph Bridge["Bridge Modules"]
        au3audio["au3audio/ [src/au3audio]"]
        au3wrap["au3wrap/ [src/au3wrap]"]
    end
    
    subgraph AU3["Audacity 3 Codebase"]
        au3dir["au3/ [AUDACITY_ROOT]"]
        au3libs["au3/libraries/"]
    end
    
    playback --> au3audio
    importexport --> au3wrap
    trackedit --> au3wrap
    au3audio --> au3dir
    au3wrap --> au3libs
```

The `AUDACITY_ROOT` variable points to the `au3/` directory containing the legacy codebase. The `au3wrap` module provides general-purpose bridging, including core utility classes like `DomConverter` and `DomAccessor` for converting between legacy wxWidgets types and new Qt types, and encapsulates legacy services. The `au3audio` module bridges audio playback and recording functionalities from Audacity 3 to the new architecture.

**Sources:** [CMakeLists.txt:47](), [src/CMakeLists.txt:28](), [src/CMakeLists.txt:58-60](), [src/au3wrap/CMakeLists.txt:20-54]()


## Cross-Platform Architecture

The build system supports multiple platforms through platform-specific configurations primarily in `src/app/CMakeLists.txt`, handling differences such as resource compilation and bundle settings:

| Platform | Compiler | Platform Specifics |
|----------|----------|-------------------|
| Windows  | MSVC/MinGW | Resource files `windows_icons.rc`, `windows_version.rc` handled with custom commands and conditional compilation |
| macOS    | Clang     | Uses `MACOSX_BUNDLE` for app bundle settings; configures Info.plist values and directories |
| Linux    | GCC/Clang | Adjusts RPATH for libraries; enforces GTK3 platform theme integration for Qt |

**Sources:** [src/app/CMakeLists.txt:16-75]()


## Module Dependency Graph

This graph summarizes the key module dependencies to visualize the interaction among Audacity's layers and bridge to the legacy codebase:

```mermaid
graph TD
    app["app/"] --> context["context/"]
    app --> appshell["appshell/"]
    
    appshell --> projectscene["projectscene/"]
    appshell --> uicomponents["uicomponents/"]
    
    projectscene --> trackedit["trackedit/"]
    projectscene --> spectrogram["spectrogram/"]
    
    trackedit --> project["project/"]
    trackedit --> audio["audio/"]
    
    audio --> playback["playback/"]
    audio --> record["record/"]
    
    playback --> au3audio["au3audio/"]
    
    effects["effects/"] --> audio
    
    project --> importexport["importexport/"]
    
    importexport --> au3wrap["au3wrap/"]
    au3audio --> au3wrap
    
    au3wrap -.->|bridges to| au3["au3/ Legacy Codebase"]
    
    stubs["stubs/"] -.->|test doubles| project
    stubs -.->|test doubles| audio
    
    classDef optional stroke-dasharray: 5 5
    class appshell,projectscene,playback,record,effects,au3audio optional
```

Dashed arrows from `stubs` indicate test double implementations used for unit testing or modules disabled in certain build configurations.

**Sources:** [src/CMakeLists.txt:21-75](), [src/app/CMakeLists.txt:131-155]()


## Key Architectural Characteristics

### Modular Design
- Clear separation of concerns with dedicated modules for application shell (`appshell`), project management (`project`), audio processing (`audio`), playback (`playback`), recording (`record`), editing (`trackedit`), effects (`effects`), and UI presentation (`projectscene`, `uicomponents`).
- Optional modules controlled by build flags (`AU_BUILD_*`) enable lightweight or specialized builds.
- Legacy code integration isolated behind bridge modules (`au3wrap`, `au3audio`), facilitating incremental migration.

### Framework Leverage
- The Muse Framework underpins foundational services: dependency injection, action dispatch, multi-window management, UI components, and plugin infrastructure.
- Qt 6 provides cross-platform UI foundations with QML for modern interfaces.
- Modern CMake 3.24+ manages build orchestration, platform differences, and dependency integration.

### Migration Strategy
- Bridge modules `au3wrap` and `au3audio` encapsulate legacy Audacity 3 code, enabling stable coexistence and incremental refactoring.
- Patterns such as `DomConverter` and `DomAccessor` convert between legacy and new data representations.
- The repository structure clearly separates legacy (`au3/`) from new codebase (`src/`).

**Sources:** [CMakeLists.txt:1-210](), [src/CMakeLists.txt:1-76](), [src/au3wrap/CMakeLists.txt:1-145]()


---

This page provides a comprehensive overview while delegating in-depth technical details to its child pages:
- See [Build System and Configuration](#2.1) for details on CMake build variables, dependency management, and platform packaging.
- See [Module Organization](#2.2) for module responsibilities and their layered arrangement.
- See [Muse Framework Integration](#2.3) for how Muse modules enable core services and UI routing.
- See [Legacy Audacity 3 Bridge](#2.4) for the bridging strategy to the legacy codebase.
- See [Audio Pipeline and Processing](#2.5) for the detailed audio signal processing architecture.

This layered and modular architecture makes Audacity 4 robust, maintainable, and extensible while enabling a gradual transition from legacy code to modern implementations.

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- SetupConfigure.cmake
- au3/au3defs.cmake
- au3/libraries/CMakeLists.txt
- au3/libraries/au3-exceptions/AudacityException.h
- au3/libraries/au3-track/Track.cpp
- au3/libraries/au3-track/Track.h
- au3/libraries/au3-utility/PackedArray.h
- au3/libraries/au3-vst3/AudacityVst3HostApplication.cpp
- au3/libraries/au3-wave-track-settings/CMakeLists.txt
- au3/modules/import-export/RegisterExportPlugins.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.h
- buildscripts/ci/linux/check_self_contained.sh
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/linux/make_appimage.sh
- buildscripts/ci/linux/package.cmake
- buildscripts/ci/linux/setup.sh
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/macos/package.cmake
- buildscripts/ci/macos/setup.sh
- buildscripts/ci/windows/PfxSign.ps1
- buildscripts/ci/windows/ci_all.cmake
- buildscripts/ci/windows/ci_build.cmake
- buildscripts/ci/windows/package.cmake
- buildscripts/cmake/DependencyManifest.cmake
- buildscripts/cmake/SetupDependencies.cmake
- buildscripts/packaging/prune_qt_runtime.cmake
- ci_build.cmake
- help/CMakeLists.txt
- images/CMakeLists.txt
- share/CMakeLists.txt
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp
- src/au3wrap/CMakeLists.txt
- src/au3wrap/au3wrapDefs.cmake
- src/projectscene/internal/au3/trackheightattachment.cpp
- src/projectscene/internal/au3/trackheightattachment.h

</details>



## Purpose and Scope

This page documents Audacity's CMake-based build system, including configuration variables, module compilation control, and the orchestration of the build process across platforms. It covers the root build configuration in `CMakeLists.txt`, module organization in `src/CMakeLists.txt`, dependency management via `buildscripts/cmake/DependencyManifest.cmake`, platform-specific packaging scripts, and the CI workflows. The page also explains integration with the Muse Framework and the legacy Audacity 3 backend.

Audacity 4 represents a major structural change, utilizing a dual-codebase architecture: a new Qt/QML frontend (within `src/`) and the legacy Audacity 3 backend (within `au3/`). The build system manages both, integrating the Muse Framework for foundational services and bridging to legacy libraries via the `au3wrap` module.

**Sources:** [CMakeLists.txt:7-211](), [src/CMakeLists.txt:22-76](), [buildscripts/cmake/SetupDependencies.cmake:1-33](), [buildscripts/cmake/DependencyManifest.cmake:1-56]()

---

## Build System Overview

Audacity uses **CMake 3.24+** as its build system generator. The build orchestration is primarily handled in two major CMakeLists files:

- The **root `CMakeLists.txt`** configures global project settings, sets up the Muse Framework, handles dependency management, platform identification, compiler options, and global build options.

- The **`src/CMakeLists.txt`** controls the compilation of application modules conditionally based on the flags set during configuration.

Additional specialized CMake fragments configure dependency fetching, extension libraries, and build environment tweaks.

### Root Build Configuration Flow

```mermaid
graph TD
    Developer["Developer Initiates Build\ncmake -S . -B build/"]
    RootCMake["CMakeLists.txt\nRoot Configuration"]

    BuildVars["Build Configuration Variables\nAU4_BUILD_MODE\nAU4_BUILD_CONFIGURATION\nAU4_REVISION"]
    MuseSetup["Muse Framework Setup\nMUSE_FRAMEWORK_PATH\nMUSE_MODULE_* flags"]
    Au3Setup["Audacity 3 Setup\nAUDACITY_ROOT = au3/"]
    QtSetup["Qt 6 Setup\nQT_MIN_VERSION = 6.10.1\nSetupQt6"]
    CompilerSetup["Compiler & Environment\nSetupBuildEnvironment\nSetupDevEnvironment"]

    SrcTree["Source Tree\nadd_subdirectory(src)"]

    PackagingSetup["Platform Packaging\nLinux: AppImage\nWindows: MSI/Installer\nmacOS: DMG/Notarization"]

    Developer --> RootCMake
    RootCMake --> BuildVars
    RootCMake --> MuseSetup
    RootCMake --> Au3Setup
    RootCMake --> QtSetup
    RootCMake --> CompilerSetup

    BuildVars --> SrcTree
    MuseSetup --> SrcTree
    Au3Setup --> SrcTree
    QtSetup --> SrcTree
    CompilerSetup --> SrcTree

    SrcTree --> PackagingSetup
```

This flow shows how CMake configuration begins with the developer invoking CMake, which processes the root `CMakeLists.txt`. This file sets build mode and configuration variables, initializes the Muse Framework paths and options, sets up legacy Audacity 3 backend build parameters, configures Qt, and sets environment variables. Then it proceeds into the source subdirectory where application-specific modules are enabled and built. Finally, platform packaging and installation rules are applied.

**Sources:** [CMakeLists.txt:7-211](), [src/CMakeLists.txt:1-78]()

---

## Configuration Variables

The build system is driven by several key configuration variables, which are passed either as cache variables to CMake or set in included configuration fragments.

### Primary Build Configuration Variables

| Variable                   | Type   | Possible Values                      | Default | Description                                         |
|----------------------------|--------|------------------------------------|---------|-----------------------------------------------------|
| `AU4_BUILD_MODE`            | STRING | `dev`, `testing`, `release`        | `dev`   | Controls optimization level and release channel      |
| `AU4_BUILD_CONFIGURATION`  | STRING | `app`, `app-portable`, `utest`     | `app`   | Specifies the build target (app, portable app, tests)|
| `AU4_REVISION`             | STRING | Any string                        | `""`    | Build revision identifier (e.g. commit hash)        |
| `CMAKE_OSX_ARCHITECTURES`  | STRING | `x86_64`, `arm64`, `x86_64;arm64` | `x86_64;arm64` | macOS target architectures                            |

These variables influence which modules and features are compiled and how the build is processed.

---

### Build Mode and Configuration Types

- **`AU4_BUILD_MODE`**

  Controls how the application is built with respect to debug/release optimizations and application naming/prefixes.

  - `dev`: Developer builds with unstable flags enabled. Sets `MUSE_APP_UNSTABLE=ON` and `MUSE_APP_RELEASE_CHANNEL=dev`.
  - `testing`: For alpha/beta versions, sets prerelease flags, channel = testing.
  - `release`: Stable releases, disables prerelease features.

- **`AU4_BUILD_CONFIGURATION`**

  Controls the target product variant:

  - `app`: Standard desktop application (default).
  - `app-portable`: Portable version, primarily used on Windows.
  - `utest`: Unit test builds for CI environments.

On Windows, if building portable (`app-portable`), the update module is disabled, ensuring standalone operation.

---

### Example of Build Mode and Configuration Setup Logic

Build mode flags and version strings are set in `SetupConfigure.cmake`. For example:

```cmake
if(BUILD_MODE MATCHES "DEV")
    set(MUSE_APP_UNSTABLE ON)
    set(MUSE_APP_RELEASE_CHANNEL "dev")
    set(MUSE_APP_NAME_VERSION "${MUSE_APP_NAME_VERSION} ${MUSE_APP_RELEASE_CHANNEL}")
    set(MUSE_APP_IS_PRERELEASE ON)
    set(AU4_ALLOW_UPDATE_ON_PRERELEASE OFF)
endif()
```

This snippet progressively configures application flags, version naming, and update allowances based on the chosen build mode.

**Sources:** [SetupConfigure.cmake:20-211](), [CMakeLists.txt:51-75]()

---

## Module Control Flags

Audacity's build system enables selective building of modules using boolean CMake options.

### Application Module Flags

The following flags control whether key application modules are compiled. These flags are declared and defaulted in the root `CMakeLists.txt` and respected in `src/CMakeLists.txt`.

| Flag                      | Default | Description                             |
|---------------------------|---------|-----------------------------------------|
| `AU_BUILD_APPSHELL_MODULE`      | `ON`    | Main application UI shell               |
| `AU_BUILD_PROJECTSCENE_MODULE`  | `ON`    | Project scene/module UI                  |
| `AU_BUILD_PLAYBACK_MODULE`      | `ON`    | Playback system and `au3audio` backend  |
| `AU_BUILD_RECORD_MODULE`        | `ON`    | Recording module                        |
| `AU_BUILD_EFFECTS_MODULE`       | `ON`    | Effects processing infrastructure       |
| `AU_BUILD_CLOUD_AUDIOCOM`       | `ON`    | Cloud audio integration via au3cloud    |
| `AU_BUILD_USAGEINFO_MODULE`     | `ON`    | Usage info telemetry and diagnostics    |

These options directly gate the corresponding `add_subdirectory()` calls inside `src/CMakeLists.txt`.

Example snippet from `src/CMakeLists.txt`:

```cmake
if (AU_BUILD_APPSHELL_MODULE)
    add_subdirectory(appshell)
endif()

if (AU_BUILD_PLAYBACK_MODULE)
    add_subdirectory(au3audio)
    add_subdirectory(playback)
endif()

if (AU_BUILD_EFFECTS_MODULE)
    add_subdirectory(effects)
endif()
```

---

### Test Module Flags

Unit test modules are conditionally enabled via `AU_BUILD_..._TESTS` options, usually controlled by the global `MUSE_ENABLE_UNIT_TESTS` flag. These test modules correspond to main modules for targeted testing.

| Flag                      | Default | Description                        |
|---------------------------|---------|----------------------------------|
| `AU_BUILD_AUTOMATION_TESTS` | Matches `MUSE_ENABLE_UNIT_TESTS` | Automation module tests             |
| `AU_BUILD_CONTEXT_TESTS`    | Matches `MUSE_ENABLE_UNIT_TESTS` | Context module tests                |
| `AU_BUILD_EFFECTS_TESTS`    | Matches `MUSE_ENABLE_UNIT_TESTS` | Effects module tests                |
| `AU_BUILD_PLAYBACK_TESTS`   | Matches `MUSE_ENABLE_UNIT_TESTS` | Playback module tests              |
| `AU_BUILD_PROJECT_TESTS`    | Matches `MUSE_ENABLE_UNIT_TESTS` | Project module tests               |
| `AU_BUILD_TRACKEDIT_TESTS`  | Matches `MUSE_ENABLE_UNIT_TESTS` | Track editing module tests         |

The build system relies on these switches to prevent unnecessary test builds in production or release contexts.

**Sources:** [CMakeLists.txt:22-87](), [SetupConfigure.cmake:132-152]()

---

## Plugin and Library Flags

### Plugin Format Support Flags

Audacity selectively enables support for various plugin formats depending on platform and configuration:

| Flag                      | Platform  | Default | Description                   |
|---------------------------|-----------|---------|-------------------------------|
| `AU_MODULE_EFFECTS_VST`        | All       | ON      | VST2/VST3 plugin support       |
| `AU_MODULE_EFFECTS_NYQUIST`    | All       | ON      | Nyquist scripting support      |
| `AU_MODULE_EFFECTS_LV2`        | Linux     | ON      | LV2 plugin support             |
| `AU_MODULE_EFFECTS_AUDIO_UNIT` | macOS     | ON      | Apple Audio Units support      |

Additional flags control libraries for pitch/time stretching and network support:

| Flag              | Default | Description                            |
|-------------------|---------|--------------------------------------|
| `AU_USE_SBSMS`    | ON      | SBSMS time-stretching library support |
| `AU_USE_SOUNDTOUCH`| ON      | SoundTouch pitch and tempo library support |
| `AU_USE_LIBCURL`  | OFF     | libcurl HTTP networking support       |
| `AU_USE_PORTMIXER`| ON      | PortMixer for audio device management |

These flags mostly originate in the root `CMakeLists.txt` and influence both AU4 and AU3 backend builds.

---

## Muse Framework Configuration

Audacity integrates the **Muse Framework**, which provides many foundational services such as dependency injection, action routing, UI infrastructure, and diagnostics.

### Enabled Muse Modules

The following Muse modules are enabled:

- Core and UI:

  - `MUSE_MODULE_ACTIONS`
  - `MUSE_MODULE_UI`
  - `MUSE_MODULE_GLOBAL`
  - `MUSE_MODULE_DRAW`
  - `MUSE_MODULE_SHORTCUTS`
  - `MUSE_MODULE_ACCESSIBILITY`
  - `MUSE_MODULE_WORKSPACE`

- Connectivity and Plugins:

  - `MUSE_MODULE_NETWORK`
  - `MUSE_MODULE_CLOUD` (enabled if cloud audio built)
  - `MUSE_MODULE_AUDIOPLUGINS`
  - `MUSE_MODULE_VST`
  - `MUSE_MODULE_VST_QML`

- Development and Diagnostics:

  - `MUSE_MODULE_DIAGNOSTICS`
  - `MUSE_MODULE_LANGUAGES`
  - `MUSE_MODULE_TESTFLOW`

### Disabled Muse Modules

To keep the focus on Audacity's audio-specific code, some MuseScore-specific modules are disabled:

- `MUSE_MODULE_AUDIO` (Audacity replaces this)
- `MUSE_MODULE_MIDI`, `MUSE_MODULE_MPE` (MIDI sequencing features)
- `MUSE_MODULE_MUSESAMPLER` (sampler)

This module configuration informs the build of the Muse Framework and ensures unnecessary components are not built.

---

## Compilation and Optimization Settings

The build system provides options for compiler environment tweaks:

| Option                      | Default | Description                                  |
|-----------------------------|---------|----------------------------------------------|
| `MUSE_COMPILE_USE_UNITY`     | ON      | Enable unity build for faster compilation    |
| `MUSE_COMPILE_USE_CCACHE`    | ON      | Use ccache when available to cache build artifacts |
| `MU_COMPILE_INSTALL_QTQML_FILES` | ON      | Bundle QML files for macOS installations       |

These options can be toggled to optimize local and CI builds.

---

## Source Tree Module Compilation

The `src/CMakeLists.txt` orchestrates the compilation of application modules. The module building respects the configuration flags set at the root.

### Module Structure and Conditional Compilation

```mermaid
graph LR
    subgraph "Core Modules (Always Compiled)"
        shared["shared"]
        au3wrap["au3wrap"]
        audio["audio"]
        context["context"]
        project["project"]
        preferences["preferences"]
        spectrogram["spectrogram"]
        automation["automation"]
        trackedit["trackedit"]
        importexport["importexport"]
        uicomponents["uicomponents"]
        toast["toast"]
        stubs["stubs"]
        app["app (Main)"]
    end

    subgraph "Conditional Modules (Gated by Build Flags)"
        appshell["appshell\n(AU_BUILD_APPSHELL_MODULE)"]
        projectscene["projectscene\n(AU_BUILD_PROJECTSCENE_MODULE)"]
        playback["playback + au3audio\n(AU_BUILD_PLAYBACK_MODULE)"]
        record["record\n(AU_BUILD_RECORD_MODULE)"]
        effects["effects\n(AU_BUILD_EFFECTS_MODULE)"]
        au3cloud["au3cloud\n(AU_BUILD_CLOUD_AUDIOCOM)"]
        usageinfo["usageinfo\n(AU_BUILD_USAGEINFO_MODULE)"]
    end
```

Modules like `appshell` (UI shell) or `au3cloud` (cloud audio) are included in the build only if their respective flags are enabled. Fundamental modules such as `shared`, `audio`, and `app` (main application) are always built.

This modular architecture allows flexible builds for different platforms and packaging needs.

**Sources:** [src/CMakeLists.txt:22-78]()

---

## Audacity 3 Backend Integration

The legacy Audacity 3 codebase (about 2900 files) is built under `au3/` and wrapped by the `au3wrap` C++ module.

- The `au3wrap` module acts as a bridge, exposing legacy backend functionalities to the new frontend [src/au3wrap/CMakeLists.txt:20-145]().
- AU3 libraries are built as static libraries and selectively linked.
- `au3wrapDefs.cmake` provides compatibility macros, include directories, and dependency linkage for base wxWidgets and platform-specific options [src/au3wrap/au3wrapDefs.cmake:1-67]().

Legacy code integration is critical to maintain functionality during the transition from Audacity 3 to 4.

---

## Dependency Management

External dependencies are managed using the `buildscripts/cmake/DependencyManifest.cmake` and `buildscripts/cmake/SetupDependencies.cmake`:

- `DependencyManifest.cmake` declares libraries and tools required by the build: audio codecs (flac, lame), plugin SDKs (vst3sdk, lv2sdk), networking (openssl, libcurl), and others [buildscripts/cmake/DependencyManifest.cmake:1-56]().
- `SetupDependencies.cmake` includes `manifest.cmake` and external dependency manifests, orchestrates external dependency installation and RPATH handling to embed runtime libraries [buildscripts/cmake/SetupDependencies.cmake:1-33]().

This layered dependency setup ensures all third-party libraries are fetched, built, and linked correctly across platforms.

---

## CI Build and Packaging

Continuous Integration builds are orchestrated mostly through GitHub Actions workflows, invoking scripts that:

- Configure, compile, and package respective platform builds.
- Use `ci_build.cmake` to automate configuration and building with compatibility for different build types and setups (debug, release, appimage, installers) [buildscripts/ci/linux/ci_build.cmake:1-67]().

Platform-specific packaging scripts handle:

- **Linux**: `make_appimage.sh` packs AppImage bundles, handling Qt dependencies and bundling required libraries [buildscripts/ci/linux/make_appimage.sh:1-179]().

- **Windows**: `package.cmake` script creates MSI installers with signing support via PowerShell scripts and WiX tools, managing upgrade UUIDs and build variables [buildscripts/ci/windows/package.cmake:1-219]().

This CI infrastructure ensures consistent and reproducible builds with platform-specific packaging and signing.

---

## Summary

The Audacity 4 build system leverages modern CMake practices along with the Muse Framework to orchestrate a modular, configurable, and cross-platform build. It supports incremental adoption of legacy Audacity 3 backend libraries, flexible module enabling via build flags, and seamless third-party dependency management. Continuous Integration workflows enable automated builds, testing, and packaging across Windows, Linux, and macOS.

---

# References and Key Files

| File                               | Description                                  |
|-----------------------------------|----------------------------------------------|
| `CMakeLists.txt`                  | Root project configuration and build options |
| `src/CMakeLists.txt`              | Source tree module compilation control        |
| `SetupConfigure.cmake`            | Build mode, platform path and version config  |
| `src/au3wrap/CMakeLists.txt`      | Build rules for legacy Audacity 3 bridge      |
| `src/au3wrap/au3wrapDefs.cmake`   | Compatibility macros and include/link setup   |
| `buildscripts/cmake/DependencyManifest.cmake` | External dependency declarations           |
| `buildscripts/cmake/SetupDependencies.cmake`   | Dependency setup and runtime bundling        |
| `buildscripts/ci/linux/make_appimage.sh`         | Linux AppImage packaging script               |
| `buildscripts/ci/windows/package.cmake`          | Windows MSI packaging and signing             |
| `.github/workflows/`             | CI workflow YAML files (not shown here)       |

---

# Additional Mermaid Diagram

## Mapping Build System Components to CMake Entities

```mermaid
graph TD
    Root["Root CMakeLists.txt"]
    Src["src/CMakeLists.txt"]
    SetupConf["SetupConfigure.cmake"]
    DepMan["DependencyManifest.cmake"]
    SetupDeps["SetupDependencies.cmake"]
    Au3Wrap["au3wrap module"]
    CI["CI workflows & scripts"]
    PackagingLinux["Linux AppImage Scripts"]
    PackagingWin["Windows MSI Packaging"]

    Root --> SetupConf
    Root --> DepMan
    Root --> SetupDeps
    Root --> Src
    Src --> Au3Wrap
    CI --> Root
    CI --> PackagingLinux
    CI --> PackagingWin

    note right of Root
        - Defines build modes and options
        - Enables/disables modules
        - Sets Muse Framework flags
    end

    note right of SetupConf
        - Sets version and platform variables
        - Defines build configuration types
    end

    note right of DepMan
        - Declares required dependencies
        - Handles source libs and system libs
    end

    note right of SetupDeps
        - Prepares dependencies
        - Manages runtime library bundling
    end

    note right of Au3Wrap
        - Bridges legacy code into AU4
    end

    note right of CI
        - Automates build/test/package runs
    end

    note right of PackagingLinux
        - Bundles AppImage for Linux
    end

    note right of PackagingWin
        - Creates MSI installers with signing
    end
```

---

# End of Build System and Configuration Page

**Sources:**  
[CMakeLists.txt:1-211](),  
[src/CMakeLists.txt:1-78](),  
[SetupConfigure.cmake:1-211](),  
[src/au3wrap/CMakeLists.txt:1-145](),  
[src/au3wrap/au3wrapDefs.cmake:1-67](),  
[buildscripts/cmake/DependencyManifest.cmake:1-56](),  
[buildscripts/cmake/SetupDependencies.cmake:1-33](),  
[buildscripts/ci/linux/make_appimage.sh:1-179](),  
[buildscripts/ci/windows/package.cmake:1-219](),  
[buildscripts/ci/linux/ci_build.cmake:1-67]()

---

# Page: Module Organization

# Module Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- SetupConfigure.cmake
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- ci_build.cmake
- help/CMakeLists.txt
- images/CMakeLists.txt
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp
- src/projectscene/CMakeLists.txt
- src/projectscene/projectscene.qrc
- src/projectscene/projectscenemodule.cpp
- src/projectscene/qml/Audacity/ProjectScene/qmldir
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml
- src/record/CMakeLists.txt
- src/record/internal/recordcommandsregister.cpp
- src/record/internal/recordcommandsregister.h
- src/record/internal/recordcommandsstate.cpp
- src/record/internal/recordcommandsstate.h
- src/record/qml/Audacity/Record/CMakeLists.txt
- src/record/qml/Audacity/Record/internal/RecordLevelPopup.qml
- src/record/qml/Audacity/Record/leadinrecordingindicatormodel.cpp
- src/record/qml/Audacity/Record/leadinrecordingindicatormodel.h
- src/record/qml/Audacity/Record/playbacktoolbarrecordlevelitem.cpp
- src/record/qml/Audacity/Record/playbacktoolbarrecordlevelitem.h
- src/record/qml/Audacity/Record/recordmetermodel.cpp
- src/record/qml/Audacity/Record/recordmetermodel.h
- src/record/recordcommands.h
- src/record/recordmodule.cpp
- src/record/recordmodule.h
- src/trackedit/CMakeLists.txt
- src/trackedit/trackeditmodule.cpp
- src/trackedit/trackeditmodule.h
- src/uicomponents/CMakeLists.txt
- src/uicomponents/uicomponentsmodule.cpp

</details>



## Purpose and Scope

This document details the modular structure of Audacity as defined primarily in `src/CMakeLists.txt`. It explains how the source code is divided into modular components, grouped into always-built core modules and conditionally built modules, as controlled by CMake build flags. Furthermore, it details responsibilities of each module, dependencies between them, and how stubs are used for testing. This structure supports Audacity’s hybrid architecture bridging the legacy C++ backend of Audacity 3 with a modern Qt/QML frontend (Audacity 4), while allowing flexible builds for different targets and development scenarios.

**Sources:** [src/CMakeLists.txt:1-78](), [CMakeLists.txt:103-122]()

## Module Categories

Audacity's modules are organized into groups based on whether they are built always or conditionally:

### Always-Built Core Modules

These modules form the stable core foundation and are included in all build configurations:

| Module Name | Directory | Core Responsibility & Notes |
|-------------|-----------|-----------------------------|
| `app`       | `src/app/` | Main application entry, lifecycle and `main.cpp`. Integrates all modules into final executable. [src/app/CMakeLists.txt:77-79]() |
| `au3wrap`   | `src/au3wrap/` | Legacy backend bridge: Includes `DomConverter` and `DomAccessor` to translate project data and support legacy APIs and data models. Hosts link to Audacity 3 code and dependencies like SQLite, soxr, portmixer. [src/au3wrap/CMakeLists.txt:33-76]() |
| `audio`     | `src/audio/` | Core audio engine and DSP frameworks including buffers and format handling. [src/CMakeLists.txt:30]() |
| `context`   | `src/context/` | Global application runtime context, service registry, and state objects. [src/CMakeLists.txt:34]() |
| `project`   | `src/project/` | Project file format handling, including `AudacityProject` domain model, file I/O, session management. [src/project/internal/audacityproject.h] (partial) |
| `preferences` | `src/preferences/` | Persistence of user preferences and settings, model for application preferences. [src/CMakeLists.txt:36]() |
| `spectrogram` | `src/spectrogram/` | Spectral audio visualization and analysis engine. [src/CMakeLists.txt:46]() |
| `automation` | `src/automation/` | Automation envelopes and related data structures. [src/CMakeLists.txt:48]() |
| `trackedit` | `src/trackedit/` | Core editing model for tracks, clips, and labels. Handles editing actions, undo/redo, selection, and interaction APIs that bridge UI and legacy backend. [src/trackedit/CMakeLists.txt:11-108](), [src/trackedit/trackeditmodule.cpp:120-153]() |
| `importexport` | `src/importexport/` | Audio file import/export handling, format adapters for common codecs. [src/CMakeLists.txt:65]() |
| `uicomponents` | `src/uicomponents/` | Reusable Qt/QML UI components library and widget set. [src/CMakeLists.txt:72]() |
| `toast` | `src/toast/` | Notification and user feedback system via popup messages. [src/CMakeLists.txt:73]() |
| `stubs`    | `src/stubs/` | Mock/stub implementations of modules for unit testing and partial compilation. [src/CMakeLists.txt:75]() |

**Sources:** [src/CMakeLists.txt:22-78](), [src/trackedit/trackeditmodule.cpp:120-153]()

### Conditionally-Built Modules

These build only when explicitly enabled via CMake options. This allows custom builds for testing, lightweight, or portable distributions.

| Module Name    | Directory         | Build Flag                    | Description & Dependency Notes                              |
|----------------|-------------------|-------------------------------|-------------------------------------------------------------|
| `appshell`     | `src/appshell/`   | `AU_BUILD_APPSHELL_MODULE`    | Main application window shell, startup dialogs, navigation, menus. [src/CMakeLists.txt:22-24]() |
| `projectscene` | `src/projectscene/` | `AU_BUILD_PROJECTSCENE_MODULE` | Project timeline UI, track views, clip rendering, toolbars. [src/projectscene/CMakeLists.txt:5-87]() |
| `playback`     | `src/playback/`   | `AU_BUILD_PLAYBACK_MODULE`    | Playback controller, toolbar controls, audio scheduling. [src/CMakeLists.txt:58-60]() |
| `au3audio`     | `src/au3audio/`   | `AU_BUILD_PLAYBACK_MODULE`    | Legacy audio I/O wrapper, required for playback. [src/CMakeLists.txt:58]() |
| `record`       | `src/record/`     | `AU_BUILD_RECORD_MODULE`      | Audio recording controls and meter support. [src/record/CMakeLists.txt:5-56]() |
| `effects`      | `src/effects/`    | `AU_BUILD_EFFECTS_MODULE`     | Effects processing, plugin scanning/management UI. [src/CMakeLists.txt:66-67]() |
| `au3cloud`     | `src/au3cloud/`   | `AU_BUILD_CLOUD_AUDIOCOM`     | Cloud integration for project upload/download with Audio.com. [src/CMakeLists.txt:31-33]() |
| `usageinfo`    | `src/usageinfo/`  | `AU_BUILD_USAGEINFO_MODULE`   | Usage information collection for telemetry or diagnostics. [src/CMakeLists.txt:38-40]() |
| `extensions`   | `src/extensions/` and `src/extensions/native/` | `MUSE_MODULE_EXTENSIONS` | Additional extension modules for plug-ins and native code. [src/CMakeLists.txt:50-55]() |

### Summary Table of Modules

| Module          | Build Always | Conditional Build Flag                  | Purpose                              |
|-----------------|--------------|---------------------------------------|------------------------------------|
| `app`           | Yes          | —                                     | Main application, entry point      |
| `au3wrap`       | Yes          | —                                     | Legacy bridge + DomConverter logic |
| `audio`         | Yes          | —                                     | Core audio engine components       |
| `context`       | Yes          | —                                     | Global application context         |
| `project`       | Yes          | —                                     | Project data/model management      |
| `preferences`   | Yes          | —                                     | Preferences persistence and model  |
| `spectrogram`   | Yes          | —                                     | Spectrogram visualization          |
| `automation`    | Yes          | —                                     | Automation envelopes               |
| `trackedit`     | Yes          | —                                     | Track and clip editing             |
| `importexport`  | Yes          | —                                     | Audio import/export plugins        |
| `uicomponents`  | Yes          | —                                     | Shared QML/Qt UI components        |
| `toast`         | Yes          | —                                     | User notifications                 |
| `stubs`         | Yes          | —                                     | Mocks for unit testing             |
| `appshell`      | No           | `AU_BUILD_APPSHELL_MODULE`             | Application shell UI               |
| `projectscene`  | No           | `AU_BUILD_PROJECTSCENE_MODULE`         | Project timeline UI and track view |
| `playback`      | No           | `AU_BUILD_PLAYBACK_MODULE`              | Playback engine                   |
| `au3audio`      | No           | `AU_BUILD_PLAYBACK_MODULE`              | Legacy audio I/O wrapper          |
| `record`        | No           | `AU_BUILD_RECORD_MODULE`                | Recording support                 |
| `effects`       | No           | `AU_BUILD_EFFECTS_MODULE`               | Audio effects and plugins         |
| `au3cloud`      | No           | `AU_BUILD_CLOUD_AUDIOCOM`               | Cloud project sync                |
| `usageinfo`     | No           | `AU_BUILD_USAGEINFO_MODULE`             | Usage data collection             |
| `extensions`    | No           | `MUSE_MODULE_EXTENSIONS`                | External extensions               |

**Sources:** [src/CMakeLists.txt:22-78](), [CMakeLists.txt:65-121]()

## Implementation Overview of Key Modules

### app Module

- Location: `src/app/`
- Contains the main executable target `audacity` that links libraries from all included modules.
- Provides platform-specific entry points (`main()`) and application lifecycle via class `GuiApp`.
- Registers modules via `IModuleSetup` interface of Muse Framework modularity system.
  
**Role in initialization:**
- Calls `registerResources()`, `registerExports()`, `registerUiTypes()`, `resolveImports()`, and `onInit()` methods of each loaded module.
- Central orchestration of application startup.

**Sources:** [src/app/CMakeLists.txt:77-79]()

### au3wrap Module

- Location: `src/au3wrap/`
- Contains code to bridge Audacity 4 frontend modules with the legacy Audacity 3 backend.
- Implements classes like `DomConverter` and `DomAccessor` for XML project data translation.
- Provides bindings and API facades for legacy backend objects.
- Links against third-party dependencies required by legacy code (SQLite, soxr, PortMixer).

**Sources:** [src/au3wrap/CMakeLists.txt:33-76]()

### trackedit Module

- Location: `src/trackedit/`
- Key domain code defining types for tracks, clips, and labels.
- Contains interaction interfaces for editing (ITrackeditInteraction, ITracksInteraction, IClipsInteraction, ILabelsInteraction).
- Implements `TrackeditActionsController` for editing commands and undo management.
- Bridges to backend via `Au3TrackeditProject` for legacy backend calls.
- Registers UI models and QML types (e.g. `DeleteBehaviorPanelModel`).
- Depends on multiple legacy au3 libraries for track data, project history, and interactions.

**Key classes and files:**
- `TrackeditModule` - module setup and lifecycle.
- `TrackeditActionsController` - command dispatch.
- `Au3ProjectHistory` - legacy undo/redo implementation.
- `Au3SelectionController` - manages user selection state.

**Sources:** [src/trackedit/trackeditmodule.cpp:64-155](), [src/trackedit/CMakeLists.txt:5-133]()

### projectscene Module

- Location: `src/projectscene/`
- Implements the main project timeline UI with QML views for tracks, clips, labels, and toolbars.
- Defines types like `TrackTypes`, `ClipKey`, and UI components for enhanced interactivity.
- Registers QML modules and URIs for dialogs like pitch/speed editing, insert silence, label editors.
- Manages selection models, track navigation, realtime effects UI, and playback cursor.
- Bridges to legacy backend similarly to trackedit module.

**Key files:**
- `projectscenemodule.cpp` - module registration and resource handling.
- QML files under `qml/Audacity/ProjectScene` define UI components.

**Sources:** [src/projectscene/projectscenemodule.cpp:1-156](), [src/projectscene/CMakeLists.txt:1-87](), [src/projectscene/projectscene.qrc:1-84]()

### effects Module (conditional)

- Location: `src/effects/`
- Manages effects subsystem, including plugin scanning/loading and UI.
- Has submodules for base effect types and built-in effects.
- Integrates many plugin formats: VST3, VST2, LV2, Audio Unit, LADSPA, Nyquist, VAMP.
- Includes QML UI components for effect parameter editors and presets.

**Sources:** [src/CMakeLists.txt:66-67]() (effects module inclusion)

### playback and record Modules (conditional)

**playback module** (`src/playback/`)
- Controls audio playback pipeline, scheduling, and playback toolbar integration.
- Depends on legacy au3audio module for audio output.

**record module** (`src/record/`)
- Manages audio recording device interfaces, levels, commands, and UI actions.
- Wraps legacy audio input via au3audio input implementations.

**Sources:** [src/CMakeLists.txt:57-64](), [src/record/CMakeLists.txt:5-56]()

### stubs Module

- Provides stubbed versions of modules, notably for unit testing builds.
- Allows compiling/testing without loading full implementations.
  
**Sources:** [src/CMakeLists.txt:75]()

## Module Initialization and Dataflow

Modules implement the `IModuleSetup` interface and are loaded and initialized in a controlled sequence at app startup by `GuiApp` and `AppFactory`.

### Initialization Sequence

1. **registerResources()**: Load QRC resources for QML assets.
2. **registerExports()**: Register interfaces and singletons into the Muse Framework IoC container.
3. **registerUiTypes()**: Register QML types, models, and components.
4. **resolveImports()**: Connect to services and register QML imports (e.g., interactive dialogs).
5. **onInit()**: Final initialization/configuration.

This lifecycle enables inversion of control, dependency injection, and modular UI/logic integration.

### Example: trackedit Module Initialization (Extract)

- Creates `TrackeditActionsController` for editing commands.
- Creates `Au3SelectionController` to manage UI selection state.
- Registers interfaces `ITrackeditInteraction`, `ISelectionController`, `IProjectHistory`, etc.
- Registers UI models such as `DeleteBehaviorPanelModel`.
- Connects QML dialog URIs for custom rate/time or delete behavior dialogs.

```mermaid
flowchart LR
  TrackeditModule["TrackeditModule::registerExports()"]
  TrackeditActionsController["TrackeditActionsController"]
  Au3SelectionController["Au3SelectionController"]
  Au3ProjectHistory["Au3ProjectHistory"]
  TrackeditIntegration["ITrackeditInteraction"]
  QMLDialogs["QML Dialog URIs"]

  TrackeditModule --> TrackeditActionsController
  TrackeditModule --> Au3SelectionController
  TrackeditModule --> Au3ProjectHistory
  TrackeditModule --> TrackeditIntegration
  TrackeditModule --> QMLDialogs
```

**Sources:** [src/trackedit/trackeditmodule.cpp:120-153](), [src/projectscene/projectscenemodule.cpp:85-130]()

## Module Dependency Overview and Data Flow

The modular architecture partitions responsibilities to maintain clear separation:

- **app** depends on all enabled modules.
- **trackedit** depends on **au3wrap** and legacy au3 libraries.
- **projectscene** relies on **trackedit** and **au3wrap** for backend data and state.
- **playback** and **record** depend on legacy **au3audio** for low-level audio operations.
- **effects** integrates external plugins and native/built-in effect implementations.
- **context** manages application-wide state and service discovery, used by most modules.
- **uicomponents** provide common UI controls used by various modules like appshell and projectscene.
- **stubs** replace or mock modules during unit tests.

### Code Entity Space: Module to Domain

```mermaid
graph LR
  subgraph Audacity_Modules
    APP[app]
    AU3WRAP[au3wrap]
    TRACKEDIT[trackedit]
    PROJECT[project]
    PROJECTSCENE[projectscene]
    PLAYBACK[playback]
    RECORD[record]
    EFFECTS[effects]
    APPSHELL[appshell]
    UI_COMPONENTS[uicomponents]
    STUBS[stubs]
  end

  APP --> AU3WRAP
  APP --> TRACKEDIT
  APP --> PROJECT
  APP --> PROJECTSCENE
  APP --> APPSHELL
  APP --> PLAYBACK
  APP --> RECORD
  APP --> EFFECTS
  APP --> UI_COMPONENTS
  APP --> STUBS

  TRACKEDIT --> AU3WRAP
  PROJECTSCENE --> TRACKEDIT
  PROJECTSCENE --> AU3WRAP
  PLAYBACK --> AU3WRAP
  RECORD --> AU3WRAP
  EFFECTS --> AU3WRAP
```

**Sources:** [src/CMakeLists.txt:1-78](), [src/trackedit/trackeditmodule.cpp:120-153](), [src/projectscene/projectscenemodule.cpp:1-156]()

## Relationship Between Natural Language Functionalities and Code

To contextualize, here are two diagrams mapping core system concepts (Natural Language Space) to code entities (Code Entity Space).

### Natural Language to Code: Track Editing Domain

```mermaid
graph TD
  EditTracks["Editing Tracks/Clips"]
  TrackeditActionsController["TrackeditActionsController<br>src/trackedit/internal/trackeditactionscontroller.cpp"]
  Au3TrackeditProject["Au3TrackeditProject<br>src/trackedit/internal/au3/au3trackeditproject.cpp"]
  InteractionInterfaces["ITrackeditInteraction & Related Interfaces<br>src/trackedit/itrackeditinteraction.h"]
  UndoManager["UndoManager<br>src/trackedit/internal/undomanager.cpp"]

  EditTracks --> TrackeditActionsController
  TrackeditActionsController --> Au3TrackeditProject
  TrackeditActionsController --> UndoManager
  TrackeditActionsController --> InteractionInterfaces
```

### Natural Language to Code: Project Timeline UI and Interaction

```mermaid
graph TD
  ProjectSceneUI["Project Timeline and Track View UI"]
  ProjectSceneModule["ProjectSceneModule<br>src/projectscene/projectscenemodule.cpp"]
  QMLComponents["QML components in qml/Audacity/ProjectScene/"]
  TracksViewStateModel["TracksViewStateModel<br>src/projectscene/view/common/tracksviewstatemodel.cpp"]
  TrackViewStateModel["TrackViewStateModel<br>src/projectscene/view/common/trackviewstatemodel.cpp"]
  TrackItem["TrackItem QML<br>src/projectscene/view/trackspanel/trackitem.cpp + QML"]
  RealtimeEffectUI["Realtime Effect List Models and Controllers<br>src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp"]

  ProjectSceneUI --> ProjectSceneModule
  ProjectSceneModule --> TracksViewStateModel
  ProjectSceneModule --> TrackViewStateModel
  ProjectSceneModule --> QMLComponents
  QMLComponents --> TrackItem
  QMLComponents --> RealtimeEffectUI
```

**Sources:** [src/projectscene/projectscenemodule.cpp:1-156](), [src/projectscene/CMakeLists.txt:5-127](), [src/trackedit/trackeditmodule.cpp:120-153]()

## Summary

The modular organization of Audacity 4 defined in `src/CMakeLists.txt` reflects a layered and flexible architecture:

- **Core modules are always built** providing essential functionality including backend integration, project management, editing, audio engine, and UI components.
- **Conditional modules** support optional features such as the main window shell, project timeline UI, audio playback/recording, effects, and cloud syncing.
- The **legacy Audacity 3 codebase** integration is mainly handled via the `au3wrap` module, which exposes required data model adapters and legacy APIs.
- Modules register resources, interfaces, and QML types through the Muse Framework’s modularity and IoC container, allowing extensibility and clean dependency management.
- The build system options allow custom builds optimized for testing or distribution needs.

This modular design provides scalable maintainability, allows gradual migration from legacy code, and supports modern Qt/QML UI development.

**Sources:** [src/CMakeLists.txt:1-78](), [CMakeLists.txt:103-122](), [src/trackedit/trackeditmodule.cpp:64-155](), [src/projectscene/projectscenemodule.cpp:1-156]()

---

# Page: Muse Framework Integration

# Muse Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- buildscripts/cmake/PrepareDepsSources.cmake
- src/app/CMakeLists.txt
- src/app/appfactory.cpp
- src/app/cmdoptions.h
- src/app/commandlineparser.cpp
- src/app/commandlineparser.h
- src/app/guiapp.cpp
- src/app/guiapp.h
- src/app/main.cpp
- src/app/pluginregistrationapp.cpp
- src/app/pluginregistrationapp.h
- src/appshell/appshelltypes.h
- src/appshell/internal/startupscenario.cpp
- src/appshell/internal/startupscenario.h
- src/appshell/istartupscenario.h
- src/context/internal/uicontextresolver.cpp
- src/context/shortcutcontext.h
- src/context/uicontext.h
- src/projectscene/qml/Audacity/ProjectScene/toolbars/ProjectToolBar.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/UndoRedoToolBar.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/Timeline.qml
- src/projectscene/view/toolbars/playbacktoolbarmodel.h
- src/projectscene/view/toolbars/projecttoolbarmodel.cpp
- src/projectscene/view/toolbars/projecttoolbarmodel.h
- src/projectscene/view/toolbars/undoredotoolbarmodel.cpp
- src/projectscene/view/toolbars/undoredotoolbarmodel.h

</details>



This document details Audacity 4's integration with the Muse Framework (originally from MuseScore Studio), explaining the key framework modules used, the application's startup sequence involving `main.cpp`, `AppFactory`, and `GuiApp`, and how core infrastructure services such as dependency injection, action dispatch, and QML UI foundations are provided.

---

## Overview

Audacity 4 leverages the Muse Framework to provide a robust, modular foundation for common application infrastructure including:

- Dependency injection via an inversion-of-control (IoC) container.
- A centralized and extensible action dispatcher routing UI commands to implementations.
- An interactive URI-based navigation system.
- QML UI infrastructure supporting modular UI development and theming.
- Support for multiwindows, shortcuts, accessibility, and extension points.

The framework integrates as compiled modules linked with Audacity modules, enabling reuse of advanced MuseScore Studio infrastructure with minimal reinvention.

---

## Muse Framework Modules Used by Audacity

Audacity depends on a curated subset of the Muse Framework modules, selected and assembled in `AppFactory::newGuiApp()` [src/app/appfactory.cpp:112-182]():

| Module Name                  | Role / Description                                                                                     | Source reference            |
|------------------------------|------------------------------------------------------------------------------------------------------|-----------------------------|
| `muse::diagnostics::DiagnosticsModule`            | Crash handling, error reporting, diagnostics                                                        | [appfactory.cpp:136-137]()   |
| `muse::audioplugins::AudioPluginsModule`           | Plugin hosting infrastructure (VST, AU, LV2 support foundations)                                    | [appfactory.cpp:138-139]()   |
| `muse::actions::ActionsModule`                      | Centralized action registration and dispatching system                                             | [appfactory.cpp:139-140]()   |
| `muse::rcommand::RCommandModule`                    | Command routing services                                                                            | [appfactory.cpp:140-141]()   |
| `muse::draw::DrawModule`                            | Vector graphics rendering utilities                                                                | [appfactory.cpp:141-142]()   |
| `muse::workspace::WorkspaceModule`                  | User workspace management: layouts, persistence                                                   | [appfactory.cpp:142-143]()   |
| `muse::accessibility::AccessibilityModule`          | Accessibility support including screen reader compatibility                                       | [appfactory.cpp:143-144]()   |
| `muse::interactive::InteractiveModule`              | URI navigation and interaction framework; core to app navigation and context awareness            | [appfactory.cpp:144-145]()   |
| `muse::mi::MultiWindowsModule`                       | Multi-window and single-instance process support                                                 | [appfactory.cpp:145-146]()   |
| `muse::learn::LearnModule`                          | In-app learning resource framework                                                                | [appfactory.cpp:146-147]()   |
| `muse::languages::LanguagesModule`                   | Internationalization, translations infrastructure                                                | [appfactory.cpp:147-148]()   |
| `muse::ui::UiModule`                                | QML UI framework, theming, navigation, and main window management                                | [appfactory.cpp:148-149]()   |
| `muse::uicomponents::UiComponentsModule`            | Custom QML UI components used across the app                                                     | [appfactory.cpp:149-150]()   |
| `muse::dock::DockModule`                            | Dock Widgets and Docking UI                                                                         | [appfactory.cpp:150-151]()   |
| `muse::toast::ToastModule`                          | Toast notification system                                                                          | [appfactory.cpp:151-152]()   |
| `muse::shortcuts::ShortcutsModule`                   | Keyboard shortcut management                                                                       | [appfactory.cpp:152-153]()   |
| `muse::cloud::CloudModule`                          | Base cloud communication infrastructure                                                           | [appfactory.cpp:154-155]()   |
| `muse::network::NetworkModule`                       | Networking services                                                                                | [appfactory.cpp:155-156]()   |
| `muse::update::UpdateModule`                         | Application update checks and installation                                                        | [appfactory.cpp:157-158]()   |
| `muse::extensions::ExtensionsModule`                 | Third-party extension/plugin support                                                             | [appfactory.cpp:158-159]()   |
| `muse::testflow::TestflowModule`                     | Automated UI test framework (enabled with build option)                                          | [appfactory.cpp:159-161]()   |

Audacity also adds its own application-specific modules after these framework modules.

---

## Application Startup Sequence

### 1. `main.cpp` — Entry Point and Environment Setup

- Initializes Qt resources (`Q_INIT_RESOURCE(app)`) and applies Qt environment variables.
- For Windows, sets attributes for OpenGL rendering compatibility.
- Handles signal handlers for crashes (excluding crashpad client builds).
- Processes command-line arguments and creates a `QApplication` or `QCoreApplication` based on run mode (plugin registration mode uses `QCoreApplication`; normal GUI uses `QApplication`).
- Implements single-instance activation: attempts to activate existing Audacity process and exits if successful, forwarding command line arguments to the running instance.
- Finally creates the GUI app via `AppFactory`.

```mermaid
flowchart TD
    A["main(argc, argv)"] --> B["Setup Qt env, resources"]
    B --> C["Parse CommandLineParser"]
    C --> D["Check run mode"]
    D -->|AudioPluginRegistration| E["Create QCoreApplication"]
    D -->|GUI App| F["SingleInstance activation"]
    F -->|activated| G["Exit 0"]
    F -->|not activated| H["Create QApplication"]
    H --> I["Call AppFactory::newGuiApp()"]
```

[Sources: src/app/main.cpp:56-204]()

---

### 2. `AppFactory` — Module Assembly and Application Creation

- Factory class is responsible for creating the application instance.
- For GUI mode, returns a `GuiApp` instance.
- Adds Muse Framework modules and Audacity-specific modules in a defined order.
- Example framework modules added include Diagnostics, Actions, UI, Interactive, MultiWindows, Shortcuts, Cloud, Network, Extensions, and Updates.
- Audacity modules include AppShell, Project, Audio, Playback, TrackEdit, Effects, Preferences, etc. [src/app/appfactory.cpp:112-182]()

```mermaid
graph LR
    AppFactory["AppFactory::newGuiApp()"]
    subgraph Framework
        Diagnostics["DiagnosticsModule"]
        Actions["ActionsModule"]
        UI["UiModule"]
        Interactive["InteractiveModule"]
        Shortcuts["ShortcutsModule"]
        Cloud["CloudModule"]
        Extensions["ExtensionsModule"]
        # ... additional modules
    end
    subgraph Audacity
        AppShell["AppShellModule"]
        Audio["AudioModule"]
        Project["ProjectModule"]
        Playback["PlaybackModule"]
        TrackEdit["TrackeditModule"]
        Effects["EffectsModule"]
        Preferences["PreferencesModule"]
    end

    AppFactory --> Framework
    AppFactory --> Audacity
```

---

### 3. `GuiApp` — Qt GUI Application Wrapper and Startup Scenario

- `GuiApp` inherits from `muse::ui::GuiApplication`, adding Audacity-specific behavior.
- Parses additional command line options and applies settings (e.g., revert factory settings).
- Manages splash screen display during startup.
- Uses IoC container to resolve and invoke the startup scenario instance (`IStartupScenario`).
- Ensures single-instance IPC message handling to forward arguments to the first instance.
- Routes second-instance URLs, files, and media imports via the actions dispatcher.

```mermaid
sequenceDiagram
    participant main.cpp
    participant GuiApp
    participant IStartupScenario
    participant IActionsDispatcher

    main.cpp->>GuiApp: creates instance with options
    GuiApp->>IStartupScenario: resolve via IoC
    GuiApp->>IStartupScenario: set startup params (urls, projects)
    GuiApp->>IStartupScenario: runOnSplashScreen()
    GuiApp->>GuiApp: show splash
    GuiApp->>IStartupScenario: runAfterSplashScreen()
    GuiApp->>IActionsDispatcher: dispatch startup commands
    Note right of GuiApp: Handles second instance args and routes
```

[Sources: src/app/guiapp.cpp:30-203, src/app/main.cpp:180-204]()

---

## Core Framework Services Provided

### Dependency Injection (IoC Container)

- Provided by `muse::modularity` namespace.
- Enables loosely coupled module design, with service resolution at runtime by named interfaces.
- Usage example: `muse::modularity::ioc(ctx)->resolve<IStartupScenario>("app")` fetches the startup scenario instance related to the application context.
- Global and context-scoped injections via `GlobalInject<>` and `ContextInject<>` allow automatic service availability [src/appshell/internal/startupscenario.cpp:40-60](), [src/app/guiapp.cpp:32-119]().

---

### Action Dispatch and Routing

- The `muse::actions` module provides an action code registry and dispatcher interface.
- UI elements emit named string action codes (e.g., `"file-new"`, `"open-url"`) which the dispatcher routes to registered handlers.
- This decouples UI implementation from action logic and supports command re-use and keyboard shortcuts.
- Actions are registered and used extensively across Audacity, e.g., playback actions, project file operations [src/projectscene/view/toolbars/projecttoolbarmodel.cpp:10-50]().

```mermaid
flowchart LR
    UI["QML or C++ UI Component"]
    ActionsDispatcher["muse::actions::IActionsDispatcher"]
    Handler["Backend Controller (C++)"]

    UI -- triggers --> ActionsDispatcher
    ActionsDispatcher -- dispatch --> Handler
```

---

### Interactive URI-based Navigation

- `muse::interactive` module manages application navigation state via URIs (e.g., `"audacity://home"`, `"audacity://project"`).
- This supports page/dialog management and decouples navigation from UI implementation.
- The `UiContextResolver` observes `interactive()->currentUri()` and resolves to UI context enums, enabling context-aware shortcut and action enabling.
- Audacity’s startup scenario opens key pages and dialogs via URIs [src/context/internal/uicontextresolver.cpp:30-124]().

---

### QML UI Infrastructure

- The `muse::ui` module provides base QML integrations, theming, and navigation UI.
- Audacity points its QML root to the framework-provided main QML files in `:/qt/qml/Audacity/AppShell/platform/.../Main.qml` [src/app/guiapp.cpp:53-61]().
- QML resources and modules are registered and bundled via Qt resource files (`*.qrc`) compiled into the app.
- The framework’s layered module system allows composing the UI with reusable components and dock windows.

---

## Framework Integration in Build System

- `src/app/CMakeLists.txt` configures linkage to Muse Framework targets listed as `muse::global`, `muse::actions`, `muse::ui`, `muse::interactive`, etc.
- Macros like `add_to_link_if_exists()` ensure framework modules are linked if built [src/app/CMakeLists.txt:81-135]().

| Link Target          | Purpose                      |
|----------------------|------------------------------|
| `muse::global`       | Core framework services       |
| `muse::actions`      | Action dispatch system        |
| `muse::interactive`  | Navigation and interaction    |
| `muse::ui`           | UI and QML infrastructure     |
| ...                  | Other framework modules       |

---

# Integration Summary Diagrams

### Natural Language to Code Entities: Application Startup Flow

```mermaid
flowchart TD
    NL_Main["Natural Language: main() Application entry"]
    Code_Main["Code Entity: src/app/main.cpp:main()"]
    NL_AppFactory["AppFactory creates app instance and modules"]
    Code_AppFactory["src/app/appfactory.cpp:AppFactory::newGuiApp()"]
    NL_GuiApp["GuiApp: Qt app wrapper, splash, startup scenario"]
    Code_GuiApp["src/app/guiapp.cpp:GuiApp class"]
    NL_StartupScenario["StartupScenario: opening initial project/pages"]
    Code_StartupScenario["src/appshell/internal/startupscenario.cpp:StartupScenario"]

    NL_Main --> Code_Main --> NL_AppFactory --> Code_AppFactory --> NL_GuiApp --> Code_GuiApp --> NL_StartupScenario --> Code_StartupScenario
```

---

### Muse Framework Modules to Audacity Code Entities

```mermaid
graph TD
    ActionsModule["muse::actions (Action Dispatch)"]
    InteractiveModule["muse::interactive (UI Navigation)"]
    UiModule["muse::ui (QML UI Infrastructure)"]
    Modularity["muse::modularity (Dependency Injection)"]

    AppShell["au::appshell::AppShellModule"]
    Project["au::project::ProjectModule"]
    Audio["au::audio::AudioModule"]
    Playback["au::playback::PlaybackModule"]
    TrackEdit["au::trackedit::TrackeditModule"]

    ActionsModule -->|Used in| AppShell
    ActionsModule -->|Used in| TrackEdit
    InteractiveModule -->|Navigation in| AppShell
    InteractiveModule -->|Context management in| Project
    UiModule -->|QML root and components| AppShell
    Modularity -->|IoC container| GuiApp

    GuiApp["au::app::GuiApp"]
    GuiApp -->|Resolves| InteractiveModule
    GuiApp -->|Uses| ActionsModule
    GuiApp -->|Manages| UiModule
```

---

# Detailed Explanation of Key Classes

### `AppFactory`

- Responsible for assembling the application by adding all necessary modules.
- Creates `GuiApp` for GUI run mode.
- Adds both Muse and Audacity modules by calling `app->addModule()` on new module instances.
- Manages order of module initialization: Diagnostics first (to install crash handler), then framework modules, then Audacity-specific modules.
- Appears in [src/app/appfactory.cpp:112-182]().

### `GuiApp`

- Subclasses `muse::ui::GuiApplication`.
- Handles global Qt environment setup, splash screen display (`appshell::SplashScreen`), and startup scenario execution.
- Processes secondary instance invocations via IPC (`muse::mi::SingleInstanceListener`).
- Parses command line options using `CommandLineParser` and delegates to framework IoC container.
- Triggers `IStartupScenario` interface for startup tasks like opening recent projects or welcome dialogs.
- Found in [src/app/guiapp.cpp:24-202]() and header [src/app/guiapp.h:25-45]().

### `StartupScenario`

- Implements `au::appshell::IStartupScenario`.
- Maintains state about what project, media files, or URLs to open on startup.
- Defines startup modes (`start-empty`, `start-with-new`, `continue-last`, `recovery`).
- Performs post-splash initialization and dispatches actions like `"file-new"`, `"continue-last-session"`, or `"open-url"`.
- Uses injector to fetch application-wide services (`dispatcher()`, `interactive()`) to open pages and execute commands.
- Detailed in [src/appshell/internal/startupscenario.cpp:20-229]() and header [src/appshell/internal/startupscenario.h:22-107]().

---

# Summary

Audacity 4 adopts MuseScore's Muse Framework providing modular infrastructure that includes IoC, centralized action dispatching, interactive URI-based UI navigation, and QML UI foundations. The startup flow begins in `main.cpp`, constructs the `GuiApp` via `AppFactory` adding necessary framework and Audacity modules. `GuiApp` orchestrates the splash screen and startup scenario which initializes the application state and triggers UI navigation via dispatched actions. This integration enables a clean modular architecture separating UI, logic, and platform concerns, and facilitates responsiveness to user commands and extensibility.

---

# References and Sources

- `src/app/main.cpp:56-204`
- `src/app/appfactory.cpp:112-182`
- `src/app/guiapp.cpp:24-203`
- `src/appshell/internal/startupscenario.cpp:20-229`
- `src/appshell/internal/startupscenario.h:22-107`
- `src/app/CMakeLists.txt:80-136`
- `src/projectscene/view/toolbars/projecttoolbarmodel.cpp:10-50`
- `src/context/internal/uicontextresolver.cpp:30-124`

---

# Page: Legacy Audacity 3 Bridge

# Legacy Audacity 3 Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/au3defs.cmake
- au3/dox2-src/Themability.dox2
- au3/libraries/CMakeLists.txt
- au3/libraries/au3-basic-ui/CMakeLists.txt
- au3/libraries/au3-cloud-audiocom/CMakeLists.txt
- au3/libraries/au3-components/CMakeLists.txt
- au3/libraries/au3-dynamic-range-processor/CMakeLists.txt
- au3/libraries/au3-file-formats/CMakeLists.txt
- au3/libraries/au3-file-formats/GetAcidizerTags.cpp
- au3/libraries/au3-file-formats/GetAcidizerTags.h
- au3/libraries/au3-import-export/CMakeLists.txt
- au3/libraries/au3-import-export/tests/GetAcidizerTagsTests.cpp
- au3/libraries/au3-math/CMakeLists.txt
- au3/libraries/au3-network-manager/CMakeLists.txt
- au3/libraries/au3-project-file-io/CMakeLists.txt
- au3/libraries/au3-sentry-reporting/CMakeLists.txt
- au3/libraries/au3-snapping/CMakeLists.txt
- au3/libraries/au3-stretching-sequence/tests/TestWaveClipMaker.h
- au3/libraries/au3-string-utils/CMakeLists.txt
- au3/libraries/au3-theme/CMakeLists.txt
- au3/libraries/au3-utility/CMakeLists.txt
- au3/libraries/au3-utility/PackedArray.h
- au3/libraries/au3-uuid/CMakeLists.txt
- au3/libraries/au3-vst3/AudacityVst3HostApplication.cpp
- au3/libraries/au3-wave-track-settings/CMakeLists.txt
- au3/libraries/au3-wave-track/CMakeLists.txt
- au3/libraries/au3-wave-track/TimeStretching.cpp
- au3/libraries/au3-wave-track/TimeStretching.h
- au3/libraries/au3-wave-track/WaveClip.cpp
- au3/libraries/au3-wave-track/WaveClip.h
- au3/libraries/au3-wave-track/WaveTrack.cpp
- au3/libraries/au3-wave-track/WaveTrack.h
- au3/libraries/au3-wave-track/WaveTrackUtilities.cpp
- au3/libraries/au3-wave-track/WaveTrackUtilities.h
- au3/modules/import-export/RegisterExportPlugins.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.h
- au3/src/AudacityApp.cpp
- au3/src/CMakeLists.txt
- au3/src/Experimental.cmake
- au3/src/ProjectWindow.cpp
- au3/src/TrackArtist.h
- au3/src/prefs/GUIPrefs.cpp
- au3/src/prefs/GUISettings.cpp
- au3/src/prefs/RecordingPrefs.cpp
- au3/src/prefs/RecordingPrefs.h
- au3/src/prefs/SpectrumPrefs.cpp
- au3/src/prefs/SpectrumPrefs.h
- au3/src/tracks/playabletrack/wavetrack/ui/SpectrumView.cpp
- au3/src/tracks/playabletrack/wavetrack/ui/WaveTrackControls.cpp
- au3/src/widgets/MeterPanel.cpp
- buildscripts/cmake/DependencyManifest.cmake
- buildscripts/cmake/SetupDependencies.cmake
- share/CMakeLists.txt
- share/nyquist-plug-ins/nyquist-plug-in-installer.ny
- src/au3wrap/CMakeLists.txt
- src/au3wrap/au3types.h
- src/au3wrap/au3wrapDefs.cmake
- src/au3wrap/au3wrapmodule.cpp
- src/au3wrap/au3wrapmodule.h
- src/au3wrap/internal/au3basicui.cpp
- src/au3wrap/internal/au3basicui.h
- src/au3wrap/internal/domaccessor.cpp
- src/au3wrap/internal/domaccessor.h
- src/au3wrap/internal/domconverter.cpp
- src/au3wrap/internal/domconverter.h
- src/au3wrap/internal/progressdialog.cpp
- src/au3wrap/internal/progressdialog.h
- src/importexport/import/internal/au3/tempodetection.cpp
- src/importexport/import/internal/au3/tempodetection.h
- src/project/internal/projectconfiguration.cpp
- src/project/internal/projectconfiguration.h
- src/project/iprojectconfiguration.h
- src/project/tests/cliptempopersistence_tests.cpp
- src/project/tests/mocks/projectconfigurationmock.h
- src/trackedit/dom/clip.h

</details>



## Purpose and Scope

This document details the `au3wrap` and `au3audio` modules that serve as a bridge between Audacity 4's modern Qt/QML frontend and the legacy Audacity 3 backend code residing in the `au3/` directory (~2900 files). These bridge modules provide an interface-based abstraction layer to the Audacity 3 codebase, enabling reuse of proven audio processing and project management code while facilitating gradual migration towards a fully native Audacity 4 implementation.

The bridge is a cornerstone of the migration strategy: it allows Audacity 4 to ship reliable audio functionality immediately by wrapping legacy components, encapsulating legacy implementation details behind clearly defined interfaces, and permitting incremental replacement of legacy subsystems.

**Sources:** [src/au3wrap/au3wrapDefs.cmake:1-14]()

---

## Bridge Module Overview

The legacy bridge consists mainly of:

| Module    | Description                                                                    | Build Status                  |
|-----------|--------------------------------------------------------------------------------|------------------------------|
| `au3wrap` | Wraps Audacity 3 libraries for project, tracks, and editing management.        | Always built                 |
| `au3audio`| Bridges audio playback and recording functionalities of the Audacity 3 engine. | Conditionally built          |
| `au3/`    | The full legacy Audacity 3 codebase including libraries like WaveTrack, PluginManager, AudioIO, and ProjectFileIO. | Present as legacy core code   |

### Build and Dependency Configuration

- The `au3wrap` module organizes legacy source compilation using a compatibility layer (`au3defs.cmake`) that defines macros like `audacity_library()` and API export macros.
- It depends on several third-party libraries critical for audio processing and I/O:
  - **wxWidgets**: legacy UI dependency wrapped to avoid GUI instantiation in the new architecture by linking against a `wxBase` target imposing no-GUI restrictions.
  - **libsndfile, lame, sqlite** and others: fundamental for audio and project file I/O.
- The bridge integrates these low-level dependencies and legacy code into the Audacity 4 build system.
  
**Sources:** [src/au3wrap/au3wrapDefs.cmake:1-67](), [au3/libraries/CMakeLists.txt:19-22](), [au3/au3defs.cmake:31-51]()

---

## Migration Strategy: Library Extraction Pattern

The legacy AU3 codebase is refactored into many small libraries (60+), each encapsulating distinct functionality such as WaveTrack editing, project file I/O, plugin management, etc. This modularization supports selective reuse in AU4 and speeds migration.

```mermaid
graph TB
    subgraph "Audacity 4 Frontend (src/)"
        A4Proj["Audacity4Project<br/>src/project/internal/audacityproject.cpp"]
        TEProj["Au3TrackeditProject<br/>src/trackedit/internal/au3/au3trackeditproject.cpp"]
    end
    
    subgraph "Bridge Layer (src/au3wrap/)"
        IAu3Proj["IAu3Project Interface<br/>src/au3wrap/iau3project.h"]
        Au3Acc["Au3ProjectAccessor<br/>src/au3wrap/internal/au3project.cpp"]
        DomAcc["DomAccessor Helper<br/>src/au3wrap/internal/domaccessor.h"]
        DomConv["DomConverter<br/>src/au3wrap/internal/domconverter.h"]
    end
    
    subgraph "Legacy Core Libraries (au3/libraries/)"
        LibProj["au3-project Project.h"]
        LibIO["au3-project-file-io ProjectFileIO.h"]
        LibWave["au3-wave-track WaveTrack.h"]
        LibHist["au3-project-history UndoManager.h"]
    end
    
    A4Proj -- "uses" --> IAu3Proj
    IAu3Proj -. "implemented by" .-> Au3Acc
    Au3Acc -- "manages" --> LibProj
    Au3Acc -- "performs IO via" --> LibIO
    Au3Acc -- "uses UndoManager" --> LibHist
    
    TEProj -- "queries via" --> DomAcc
    DomAcc -- "finds legacy tracks" --> LibWave
    TEProj -- "converts legacy types to AU4" --> DomConv
```

This layered approach encapsulates the legacy implementation, providing a clean interface and enabling AU4 modules to consume legacy data structures indirectly.

**Sources:** [src/trackedit/internal/au3/au3trackeditproject.cpp:31-48](), [au3/libraries/CMakeLists.txt:26-94](), [src/au3wrap/internal/domaccessor.h:16-58]()

---

## The au3wrap Module Detailed

The `au3wrap` module wraps legacy Audacity 3 libraries to provide AU4 with interface-based access to core project and track data, abstracting legacy pointer usage and wxWidgets dependencies.

### Key Components

| Component          | Description                                                                           | Location                           |
|--------------------|---------------------------------------------------------------------------------------|----------------------------------|
| `Au3ProjectAccessor`| Manages `Au3Project` lifetime, handles project file loading/saving and undo.          | `src/au3wrap/internal/au3project.cpp` |
| `DomAccessor`       | Static methods to locate legacy AU3 objects (tracks, clips) by IDs in an `Au3Project`| `src/au3wrap/internal/domaccessor.cpp` |
| `DomConverter`      | Converts legacy AU3 types (`Au3Track*`, `Au3WaveClip*`) into AU4 domain types (`au::trackedit::Track`, `Clip`) | `src/au3wrap/internal/domconverter.cpp` |
| `Au3TrackeditProject`| Implements `ITrackeditProject` by wrapping legacy `Au3Project` and subscribing to track events | `src/trackedit/internal/au3/au3trackeditproject.cpp` |

### DomConverter Example

For instance, `DomConverter::track(const Au3Track* track)` translates a legacy track pointer into a strongly typed AU4 `trackedit::Track` with fields like `id`, `title`, `type`, and playback properties. Similarly, `clip()` converts a legacy `Au3WaveClip*` into an AU4 `Clip` object with positional, color, and playback attributes.

**Sources:** [src/au3wrap/internal/domconverter.cpp:1-154](), [src/trackedit/internal/au3/au3trackeditproject.cpp:110-130]()

---

## Data Flow: DomConverter / DomAccessor Pattern

Audacity 4’s frontend relies heavily on dealing with lightweight domain objects that reference legacy state indirectly. The pattern is:

- **DomConverter:** Translates legacy pointers into AU4 structs used by QML UI and business logic.
- **DomAccessor:** Resolves domain keys (IDs) back to legacy pointers for operations that mutate or inspect backend state.

```mermaid
sequenceDiagram
    participant FE as "AU4 Frontend (QML/Trackedit)"
    participant Au3TP as "Au3TrackeditProject"
    participant DomAcc as "DomAccessor"
    participant Legacy as "Legacy au3 Project & Track List"
    
    FE->>Au3TP: Request track list (ITrackeditProject::tracks())
    Au3TP->>Legacy: get tracks vector
    Legacy-->>Au3TP: vector<Au3Track*>
    Au3TP->>DomConv: Convert each Au3Track* to au::trackedit::Track
    DomConv-->>Au3TP: vector<Track>
    Au3TP-->>FE: return vector<Track>
    
    FE->>Au3TP: Request clips for track id
    Au3TP->>DomAcc: findWaveTrack(project, trackId)
    DomAcc->>Legacy: Locate Au3WaveTrack*
    DomAcc-->>Au3TP: Au3WaveTrack*
    Au3TP->>Legacy: Iterate WaveClips in Au3WaveTrack*
    Legacy-->>Au3TP: WaveClip pointers
    Au3TP->>DomConv: Convert WaveClip* to au::trackedit::Clip
    Au3TP-->>FE: vector<Clip>
```

Thus, the bridge translates all domain-specific queries and commands through this dual conversion system.

**Sources:** [src/au3wrap/internal/domaccessor.cpp:10-55](), [src/trackedit/internal/au3/au3trackeditproject.cpp:200-230]()

---

## wxWidgets Type Conversion and Logging Bridge

Legacy Audacity 3 heavily relies on wxWidgets. To keep legacy code working without conflicting with AU4's Qt frontend:

- **wxBase target**: In `au3/libraries/CMakeLists.txt`, a `wxBase` INTERFACE target wraps wxWidgets headers with GUI restrictions (`wxUSE_GUI=0`) to prevent GUI elements from being instantiated in legacy code called from AU4. [au3/libraries/CMakeLists.txt:9-22]()

- **String Conversion**: The `wxtypes_convert.h` and related functions convert between wxWidgets string types (`wxString`) and Qt or standard C++ strings as needed for the bridge conversion.

- **Logging**: The `WxLogWrap` class in `src/au3wrap/internal/wxlogwrap.cpp/h` redirects legacy wxWidgets logs into AU4's logging system. It is initialized early during `au3wrap` module startup. [src/au3wrap/au3wrapmodule.cpp:48-60]()

---

## UI and Progress Reporting Bridge

Legacy AU3 modules expect to display blocking UI dialogs and report progress via synchronous callbacks. The bridge adapts this for the asynchronous Qt/QML AU4 UI experience:

### ProgressDialog

- The `ProgressDialog` class wraps AU4's `muse::Progress` framework to provide legacy `BasicUI` style progress reporting.
- It throttles progress updates to avoid UI thread overload and pumps the Qt event loop regularly with `QCoreApplication::processEvents()` to keep the Cancel button responsive.
- Progress can be polled and canceled gracefully by legacy code. This enables legacy blocking operations to integrate smoothly with the modern UI.

### Au3BasicUI

- Implements legacy `BasicUI` interface.
- Redirects legacy message box and error reporting functions to AU4's `muse::IInteractive` system.
- Prevents the legacy code from blocking or showing inconsistent UI on top of the Qt frontend.

**Sources:** [src/au3wrap/internal/progressdialog.cpp:1-94](), [src/au3wrap/internal/au3basicui.cpp:1-180]()

---

## Initialization and Lifecycle (Au3WrapModule)

`Au3WrapModule` manages the bootstrap and teardown of legacy functionality within the AU4 application context:

- **onPreInit:**
  - Installs `WxLogWrap` as active wxWidgets log target.
  - Initializes legacy preferences via `Au3CommonSettings`.
  
- **onInit:**
  - Initializes legacy SQLite DB with `ProjectFileIO::InitializeSQL()`.
  - Starts FFmpeg with `FFmpegStartup()`.
  - Installs `Au3BasicUI` for legacy UI compatibility.
  - Sets up project window placement factory hooking legacy projects to contexts.
  
- **onAllInited:**
  - Initializes legacy module manager, importer, and export plugin registry to get legacy import-export and effect plugins operational.
  
- **onDeinit:**
  - Cleans up legacy UI hooks and restores wxWidgets logging targets.

**Sources:** [src/au3wrap/au3wrapmodule.cpp:40-113]()

---

## Key au3 libraries consumed by AU4 frontend via the bridge

| Library              | Role                                                  | Usage Pattern                                                               |
|----------------------|-------------------------------------------------------|-----------------------------------------------------------------------------|
| **WaveTrack**        | Core audio track representation and processing.       | Used by `DomAccessor` and `DomConverter` to list audio clips and track info. |
| **ProjectFileIO**    | Project file serialization and SQLite-based storage.  | Initialized early to manage project load/save, accessed via `Au3ProjectAccessor`. |
| **PluginManager**    | Legacy VST/AU/LV2 plugin discovery and use.           | Loaded during initialization to enable effects via legacy chain.             |
| **AudioIO**          | Audio input/output and device management.              | Bridges hardware and audio engine calls to legacy playback and record.       |

These libraries provide core audio and project features, and appshell features wrap around them via au3wrap interfaces.

**Sources:** [au3/libraries/au3-wave-track/WaveTrack.cpp:1-100](), [src/au3wrap/au3wrapmodule.cpp:48-100](), [au3/libraries/CMakeLists.txt:26-94]()

---

## Summary

The Legacy Audacity 3 Bridge is a carefully architected crosswalk between the new Audacity 4 frontend and the legacy 3 backend. It includes:

- `au3wrap`: wrapping project, track, and editing functionality.
- `au3audio`: (conditionally) bridging playback and recording.
- A DomConverter/DomAccessor pattern for robust conversion between legacy pointers and domain-friendly objects.
- wxWidgets type conversion and a logging bridge to integrate old wx code into modern logging.
- UI integration components to adapt blocking legacy UI paradigms to event-driven interfaces.
- Initialization code to bootstrap legacy libraries and subsystems safely.

This bridge provides a robust foundation to maintain and incrementally transition Audacity’s vast legacy codebase into a modern modular architecture.

---

# Glossary of Key Classes and Interfaces

| Symbol                         | Description                                          | File Reference                              |
|--------------------------------|-----------------------------------------------------|---------------------------------------------|
| `Au3ProjectAccessor`            | Manages legacy project, IO, and undo.               | `src/au3wrap/internal/au3project.cpp`      |
| `DomAccessor`                  | Static accessors for looking up AU3 Objects by ID.  | `src/au3wrap/internal/domaccessor.*`        |
| `DomConverter`                 | Converts legacy AU3 pointers to AU4 domain objects. | `src/au3wrap/internal/domconverter.*`       |
| `Au3TrackeditProject`          | ITrackeditProject backend implemented with legacy code. | `src/trackedit/internal/au3/au3trackeditproject.cpp` |
| `WxLogWrap`                   | Redirects wxWidgets logging to unified logger.      | `src/au3wrap/internal/wxlogwrap.*`          |
| `Au3BasicUI`                   | Legacy UI message box and progress wrapper.         | `src/au3wrap/internal/au3basicui.*`         |
| `ProgressDialog`               | Legacy progress reporting compatible with muse::Progress. | `src/au3wrap/internal/progressdialog.*`     |
| `Au3WrapModule`                | Manages the lifecycle of the legacy bridge module.  | `src/au3wrap/au3wrapmodule.cpp`             |

---

# References to Important Files

- `src/au3wrap/au3wrapDefs.cmake` - Defines au3wrap build variables and linking of legacy libraries.
- `src/au3wrap/internal/domaccessor.cpp/h` - Accessor utilities for legacy data.
- `src/au3wrap/internal/domconverter.cpp/h` - Conversion utilities between legacy types and AU4 domain objects.
- `src/au3wrap/au3wrapmodule.cpp/h` - Module init and shutdown for au3wrap.
- `src/au3wrap/internal/progressdialog.cpp/h` - Progress dialog wrapper adapting legacy progress calls.
- `src/au3wrap/internal/au3basicui.cpp/h` - Bridge from legacy UI calls to AU4 interactive UI system.
- `au3/libraries/CMakeLists.txt` - List and build order of legacy AU3 libraries.
- `src/trackedit/internal/au3/au3trackeditproject.cpp` - Implementation of `ITrackeditProject` for legacy backend.

---

# Appendix: Detailed Diagram of Legacy Integration Workflow

```mermaid
graph TB
    subgraph "AU4 Frontend (src/)"
        ProjectUI["Audacity4Project (Project UI)"]
        TrackEditUI["Au3TrackeditProject (ITrackeditProject)"]
    end

    subgraph "Bridge Layer (src/au3wrap/)"
        IAu3Project["IAu3Project Interface<br/>iau3project.h"]
        Au3ProjectAcc["Au3ProjectAccessor<br/>au3project.cpp"]
        DomAccessor["DomAccessor (findWaveTrack/findClip)<br/>domaccessor.cpp"]
        DomConverter["DomConverter (track/clip conversion)<br/>domconverter.cpp"]
        ProgressDlg["ProgressDialog (Legacy -> muse::Progress)<br/>progressdialog.cpp"]
        Au3BasicUI["Au3BasicUI (BasicUI impl)<br/>au3basicui.cpp"]
    end

    subgraph "Legacy Core (au3/libraries/)"
        WaveTrack["au3-wave-track (WaveTrack, WaveClip)"]
        ProjectFileIO["au3-project-file-io (SQLite project I/O)"]
        PluginMgr["PluginManager (VST, LV2, AU)"]
        AudioIO["AudioIO (Device and playback management)"]
    end
    
    ProjectUI -- Uses --> IAu3Project
    TrackEditUI -- Calls --> DomAccessor
    TrackEditUI -- Requests domain objects --> DomConverter
    IAu3Project -- Manages --> Au3ProjectAcc
    Au3ProjectAcc -- Operates on --> ProjectFileIO
    DomAccessor -- Locates --> WaveTrack
    DomConverter -- Converts --> WaveTrack, WaveClip
    WaveTrack -- Provides data --> PluginMgr, AudioIO
    Au3BasicUI -- Provides UI hooks --> Legacy Core
    ProgressDlg -- Reports progress --> AU4 UI
    
    IAu3Project -.-> Au3BasicUI
    IAu3Project -.-> ProgressDlg
```

This diagram shows the natural language layer ("Audacity4Project", "Au3TrackeditProject") interfacing through the bridge (`IAu3Project`, `DomAccessor`, `DomConverter`) into the legacy core libraries, with UI and logging adaptors bridging legacy system expectations to modern AU4 infrastructure.

---

# Summary Table

| Aspect                         | Description                                            |
|--------------------------------|-------------------------------------------------------|
| **Bridge Purpose**             | Wrap legacy functionality for AU4 use                  |
| **Migration Strategy**         | Library modularization and interface abstraction       |
| **DomConverter**               | Converts legacy pointers → AU4 domain structs          |
| **DomAccessor**                | Finds legacy objects by ID for operations              |
| **wxWidgets Conversion**       | `wxBase` interface, string conversions, logging bridge |
| **UI Integration**             | `Au3BasicUI`, `ProgressDialog` adapt legacy UI calls   |
| **Legacy Libraries Consumed**  | WaveTrack, ProjectFileIO, PluginManager, AudioIO       |
| **Module Lifecycle**           | Initialized by `Au3WrapModule` early in AU4 startup    |

---

This concludes the technical overview of the Legacy Audacity 3 Bridge components, their design patterns, and key implementation details.

**Sources:**  
`src/au3wrap/au3wrapDefs.cmake:1-90`  
`src/au3wrap/au3wrapmodule.cpp:40-114`  
`src/au3wrap/internal/domaccessor.cpp:1-60`  
`src/au3wrap/internal/domconverter.cpp:1-155`  
`src/trackedit/internal/au3/au3trackeditproject.cpp:30-50,110-130,200-230`  
`au3/libraries/CMakeLists.txt:1-100`  
`src/au3wrap/internal/progressdialog.cpp:1-94`  
`src/au3wrap/internal/au3basicui.cpp:1-180`  
`au3/libraries/au3-wave-track/WaveTrack.cpp:1-100`

---

# Page: Audio Pipeline and Processing

# Audio Pipeline and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-audio-devices/AudioIOBase.cpp
- au3/libraries/au3-audio-devices/AudioIOBase.h
- au3/libraries/au3-audio-io/AudioIO.cpp
- au3/libraries/au3-audio-io/AudioIO.h
- au3/libraries/au3-audio-io/PlaybackSchedule.cpp
- au3/libraries/au3-audio-io/PlaybackSchedule.h
- au3/libraries/au3-mixer/AudioIOSequences.h
- au3/src/AdornedRulerPanel.cpp
- au3/src/ProjectAudioManager.cpp
- au3/src/menus/SelectMenus.cpp
- au3/src/tracks/ui/PlayIndicatorOverlay.cpp
- au3/src/tracks/ui/Scrubbing.cpp
- docs/portaudio-reported-playback-capture-latency.md
- src/au3audio/internal/au3audiodrivercontroller.cpp
- src/au3audio/internal/au3audiodrivercontroller.h
- src/au3audio/internal/au3audioengine.cpp
- src/au3audio/internal/au3audioengine.h
- src/au3audio/internal/au3audioiolistener.h
- src/au3audio/internal/defaultplaybackpolicy.cpp
- src/au3audio/internal/defaultplaybackpolicy.h
- src/au3audio/tests/au3audiodrivercontroller_tests.cpp
- src/au3audio/tests/mocks/audioenginemock.h
- src/au3wrap/internal/au3audiometer.cpp
- src/au3wrap/internal/au3audiometer.h
- src/au3wrap/internal/au3audiometerfactory.cpp
- src/au3wrap/internal/au3audiometerfactory.h
- src/audio/audioconfigurationtypes.h
- src/audio/driver/iaudiodrivercontroller.h
- src/audio/iaudioengine.h
- src/audio/tests/mocks/audiodrivercontrollermock.h
- src/playback/iaudiooutput.h
- src/playback/internal/au3/au3audiooutput.cpp
- src/playback/internal/au3/au3audiooutput.h
- src/playback/internal/playbackuiactions.h
- src/playback/view/common/metermodel.cpp
- src/playback/view/common/metermodel.h
- src/playback/view/panels/playbackmeterpanelmodel.cpp
- src/playback/view/panels/playbackmeterpanelmodel.h
- src/playback/view/toolbars/playbacktoolbarlevelitem.cpp
- src/playback/view/toolbars/playbacktoolbarlevelitem.h
- src/preferences/qml/Audacity/Preferences/AudioPreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/PreferencesDialog.qml
- src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.cpp
- src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.h
- src/preferences/qml/Audacity/Preferences/internal/AsioSection.qml
- src/preferences/qml/Audacity/Preferences/internal/AudioApiSection.qml
- src/preferences/qml/Audacity/Preferences/internal/BufferAndLatencySection.qml
- src/preferences/qml/Audacity/Preferences/internal/ComboBoxWithTitle.qml
- src/preferences/qml/Audacity/Preferences/internal/SampleRateSection.qml
- src/preferences/qml/Audacity/Preferences/preferencesmodel.h
- src/preferences/tests/commonaudioapiconfigurationmodel_tests.cpp
- src/projectscene/view/toolbars/audiosetupcontextmenumodel.cpp
- src/projectscene/view/toolbars/audiosetupcontextmenumodel.h
- src/record/iaudioinput.h
- src/record/internal/au3/au3audioinput.cpp
- src/record/internal/au3/au3audioinput.h
- src/record/internal/au3/au3record.cpp
- src/record/internal/au3/au3record.h
- src/record/internal/recordcontroller.cpp
- src/record/internal/recordcontroller.h
- src/record/internal/recorduiactions.cpp
- src/record/irecord.h
- src/record/irecordcontroller.h
- src/record/recorderrors.h
- src/record/tests/mocks/recordcontrollermock.h

</details>



## Purpose and Scope

This document describes the detailed audio signal flow in Audacity — from input acquisition, through processing stages, and ultimately to output delivery. We detail the core audio engine (`au3audio`), the legacy audio I/O system (`AudioIO`), management layers like `PlaybackSchedule` and the audio driver controller, metering interfaces, and extensibility via realtime effects and plugins.

The scope spans interfaces, class responsibilities, data transformations, and coordination between new Qt/QML frontend components and the legacy Audacity 3 backend via the `au3wrap` bridge.

---

## Audio Pipeline Architecture

### High-Level Signal Flow

Audacity’s audio pipeline is layered, coordinating components for input capture, processing, and output playback with synchronization and metering.

```mermaid
graph TB
  UI["User Interface and Controllers"]
  AudioEngine["Au3AudioEngine<br/>(au3audio/internal)"]
  AudioIO["AudioIO / ProjectAudioIO<br/>(au3 libraries)"]
  PlaybackSchedule["PlaybackSchedule<br/>(au3audio/internal)"]
  AudioDriverCtrl["IAudioDriverController<br/>(audio/driver)"]
  Metering["Meters / Audio Meters"]
  PluginEffect["RealtimeEffectState<br/>(Plugins Integration)"]
  
  UI --> AudioEngine
  AudioEngine --> AudioIO
  AudioIO --> PlaybackSchedule
  PlaybackSchedule --> AudioDriverCtrl
  AudioDriverCtrl -->|Audio Device Driver| UI
  
  AudioEngine <--> Metering
  AudioEngine <--> PluginEffect
```

- The **UI and Controllers** initiate playback and recording sequences.
- `Au3AudioEngine` acts as the main audio engine interface bridging frontend and backend.
- The core legacy engine `AudioIO` handles PortAudio callback threads, buffering, mixing, and reading data from tracks.
- `PlaybackSchedule` manages playback sequences and timing.
- `IAudioDriverController` abstracts audio device configuration and controls.
- Audio metering is integrated through a bridge allowing real-time level monitoring.
- Plugins are integrated in the realtime effects stack managed within `AudioIO`.

Sources:  
[src/au3audio/internal/au3audioengine.cpp:1-144]()  
[au3/libraries/au3-audio-io/AudioIO.cpp:1-206]()  
[src/audio/driver/iaudiodrivercontroller.h:1-51]()

---

### Bridge: Natural Language Concepts → Code Entities

```mermaid
graph LR
  subgraph UI Components
    Track[Track]
    Clip[Clip]
    Selection[Time Selection]
  end

  subgraph Backend Domain
    Au3WaveTrack[au3::Au3WaveTrack]
    StretchSeq["StretchingSequence::Create()"]
    TransportSeq["TransportSequences"]
  end

  subgraph Audio Engine Layers
    AudioEngine["IAudioEngine (Au3AudioEngine)"]
    AudioIO["AudioIO (Legacy)"]
  end

  Track --> Au3WaveTrack
  Clip --> StretchSeq
  StretchSeq --> TransportSeq
  Selection --> TransportSeq
  
  TransportSeq --> AudioEngine
  AudioEngine --> AudioIO
```

- Audio tracks and clips from the UI model correspond to `au3::Au3WaveTrack` in the backend domain.
- `StretchingSequence::Create()` forms playable sequences from clips for rate/time stretching.
- These sequences combine into `TransportSequences` to deliver a playback or recording stream.
- The audio engine runs and controls these sequences via `IAudioEngine` implemented by `Au3AudioEngine`.
- `Au3AudioEngine` routes to legacy `AudioIO` layer for actual device streaming.

Sources:  
[src/playback/internal/au3/au3player.cpp:175-181]()  
[src/record/internal/au3/au3record.cpp:170-190]()  
[au3/libraries/au3-audio-io/AudioIO.cpp:134-136]()

---

## Core Audio Engine (`Au3AudioEngine`)

`Au3AudioEngine` is the central audio manager implementing interface `IAudioEngine` [src/au3audio/internal/au3audioengine.h:14-70](). It manages PortAudio streams using legacy `AudioIO`, handling playback and recording lifecycle, volume control, monitoring, stream position, and realtime effects states.

**Key responsibilities:**
- `startStream()` initializes and starts playback or recording streams with prepared `TransportSequences`.
- `stopStream()` cleanly stops active streams and waits for buffer draining.
- `pauseStream()` and `seekStream()` control playback position and pause states.
- Monitors status of playback, recording, and monitoring modes.
- Interfaces with realtime effect states addition/removal to modify live audio data.
- Manages input/output volume levels via `AudioIO` mixer.

**Initialization and lifecycle**

- `init()` sets up the singleton `Au3AudioIOListener` and initializes `AudioIO`.
- Observes audio stream events to notify the rest of the system.

```
int startStream(const TransportSequences& sequences, double startTime, double endTime,
                double mixerEndTime, AudacityProject& project, const StartStreamOptions& options);
void stopStream();
void pauseStream(bool pause);
void seekStream(double time);
```

**Volume and Monitoring**

- Provides `setInputVolume()`, `getInputVolume()`, and analogous playback volume methods.
- Manages software monitoring start/stop for input devices (microphone monitoring).

Sources:  
[src/au3audio/internal/au3audioengine.cpp:15-144]()  
[src/au3audio/internal/au3audioengine.h:14-70]()

---

## Audio I/O and PlaybackSchedule

### AudioIO Layer

`AudioIO` is the legacy audio backend wrapping PortAudio [au3/libraries/au3-audio-io/AudioIO.cpp:1-206]().  
Responsibilities:
- Runs the real-time PortAudio callback `audacityAudioCallback()`, handling audio buffers to/from hardware.
- Mixes audio from multiple tracks/channels.
- Provides interfaces for playback, monitoring, and recording.
- Manages data ring buffers ensuring thread-safe communication from audio callback to disk I/O and UI.

Nested inside, the `TransportState` structure manages initialization of realtime effects and track groups.

### PlaybackSchedule

`PlaybackSchedule` manages the timing and sequencing of audio streams. It interprets `TransportSequences` that represent playable audio chunks derived from tracks and clips and applies timing rules, looping, and stream boundaries.

Sources:  
[au3/libraries/au3-audio-io/AudioIO.cpp:139-180]()  
[src/au3audio/internal/defaultplaybackpolicy.cpp:1-52]()

---

## Playback and Recording Controllers

### PlaybackController

General playback coordination happens through `PlaybackController` (not fully shown here), which maps UI commands to `Au3Player` and orchestrates playback streams.

- Manages playback states (playing, paused, stopped).
- Handles seek, loop, and volume commands.
- Synchronizes UI playhead with actual audio stream time.

### RecordController and `Au3Record`

`RecordController` [src/record/internal/recordcontroller.cpp:1-216]() exposes high-level record commands and state to UI/actions.

`Au3Record` [src/record/internal/au3/au3record.h:29-95]() is the core recording implementation managing:

- Track selection for recording destinations (existing/selecting tracks by sample rate and channel count).
- Commands for start, stop, pause, resume, and lead-in-recording modes.
- Coordination with `Au3AudioEngine` to begin actual audio capture.
- Commit and cancel logic for recorded audio data clips.
  
**Track selection for record input:**

- The helper function `ChooseExistingRecordingTracks()` implements complex rules to select suitable tracks matching input channels, sample rates for recording. It tries to find contiguous wave tracks or adds new tracks as needed.

**AudioInput and Input Metering**

The `Au3AudioInput` class manages hardware/software input metering and handles software monitoring:

- Maintains `m_inputMeter` instance for audio level measurement.
- Listens to configuration changes for input channels, mic metering toggle, input monitoring toggle.
- Starts or stops audio engine monitoring accordingly based on recording/playing states and user preferences.

Sources:  
[src/record/internal/au3/au3record.cpp:1-168]()  
[src/record/internal/recordcontroller.cpp:20-125]()  
[src/record/internal/au3/au3audioinput.cpp:20-162]()  
[src/record/internal/au3/au3record.h:29-95]()

---

## Metering System Integration

Audacity provides real-time metering by linking legacy PortAudio level detection with Qt UI meters.

- `IAudioMeter` is the metering interface receiving interleaved sample data [src/au3wrap/internal/au3audiometer.cpp:4-39]().
- `Au3AudioInput` owns an `m_inputMeter` that is registered with `ProjectAudioIO` capturing audio levels on input streams.
- Metering data flows asynchronously via channels to UI components for microphone and track metering visualization.

---

## Audio Effect Integration Points

`Au3AudioEngine` routes plugin-based realtime effect states through the legacy audio I/O:

- Supports adding, removing, and replacing realtime effect states (`RealtimeEffectState` shared pointers).
- Effect states are associated with channel groups (logical audio routing groups), allowing per-track or global effects.
- These effects modify live audio being played or recorded.

Function calls illustrating effect state management in `Au3AudioEngine`:

```cpp
std::shared_ptr<RealtimeEffectState> addRealtimeEffectState(AudacityProject& project, ChannelGroup* group, const std::string& effectId);
void removeRealtimeEffectState(AudacityProject& project, ChannelGroup* group, const std::shared_ptr<RealtimeEffectState>& state);
std::shared_ptr<RealtimeEffectState> replaceRealtimeEffectState(AudacityProject& project, ChannelGroup* group,
                                                                size_t effectListIndex, const std::string& newEffectId);
```

Sources:  
[src/au3audio/internal/au3audioengine.cpp:140-160]()  
[au3/libraries/au3-audio-io/AudioIO.cpp:113-176]()

---

## Audio Pipeline Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant RC as RecordController
    participant PC as PlaybackController
    participant APE as Au3Player / Au3Record
    participant AE as Au3AudioEngine
    participant AIO as AudioIO (Legacy)
    participant PA as PortAudio Device API
    
    UI->>RC: Start/Stop Record
    RC->>APE: start()/stop() recording
    APE->>AE: startStream()/stopStream()
    AE->>AIO: StartStream()/StopStream()
    AIO->>PA: Pa_StartStream()/Pa_StopStream()
    
    PA->>AIO: audacityAudioCallback()
    AIO->>AIO: Mix and process buffer
    AIO->>AE: Update time position
    AE->>UI: Notify playback position updates
    
    UI->>PC: Play/Stop
    PC->>APE: startStream()/stopStream()
    APE->>AE: startStream()/stopStream()
```

- This sequence illustrates command propagation from UI through controllers (`RecordController`, `PlaybackController`) to `Au3Record` or `Au3Player`.
- These use `Au3AudioEngine` to control low-level stream playback or recording.
- `AudioIO` manages buffer filling and mixing in PortAudio callback context.
- Audio device driver `PortAudio` executes the hardware audio I/O.

Sources:  
[src/playback/internal/au3/au3player.cpp:1-212]()  
[src/record/internal/au3/au3record.cpp:40-112]()  
[src/au3audio/internal/au3audioengine.cpp:30-140]()  
[au3/libraries/au3-audio-io/AudioIO.cpp:200-202]()

---

# Summary

Audacity’s audio pipeline leverages a robust layering strategy combining a modern Qt/QML frontend with a legacy C++ audio engine backend wrapped through `au3wrap`. The core `Au3AudioEngine` bridges high-level project and track data to the low-latency buffer-centric `AudioIO` system built on PortAudio.

The system supports comprehensive playback, recording, mixing, realtime effects, and metering features coordinated through controllers and services that maintain audio synchronization, resource management, and user interaction responsiveness.

---

# References

- [src/au3audio/internal/au3audioengine.cpp:1-191]()  
- [src/au3audio/internal/au3audioengine.h:1-71]()  
- [src/record/internal/au3/au3record.cpp:1-170]()  
- [src/record/internal/recordcontroller.cpp:1-216]()  
- [src/record/internal/au3/au3audioinput.cpp:1-192]()  
- [au3/libraries/au3-audio-io/AudioIO.cpp:1-206]()  
- [src/playback/internal/au3/au3player.cpp:1-212]()  
- [src/audio/iaudioengine.h:1-95]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/playback/internal/au3/au3player.cpp
- src/playback/internal/au3/au3player.h
- src/playback/internal/playbackcontroller.cpp
- src/playback/internal/playbackcontroller.h
- src/playback/internal/playbackuiactions.cpp
- src/playback/iplaybackcontroller.h
- src/playback/iplayer.h
- src/playback/tests/mocks/playbackcontrollermock.h
- src/playback/tests/mocks/playermock.h
- src/playback/tests/playbackcontroller_tests.cpp
- src/playback/view/common/playbackstatemodel.cpp
- src/playback/view/common/playbackstatemodel.h
- src/trackedit/internal/trackeditactionscontroller.cpp
- src/trackedit/internal/trackeditactionscontroller.h
- src/trackedit/internal/trackeditinteraction.cpp
- src/trackedit/internal/trackeditinteraction.h
- src/trackedit/internal/trackeditoperationcontroller.cpp
- src/trackedit/internal/trackeditoperationcontroller.h
- src/trackedit/itrackeditinteraction.h
- src/trackedit/tests/mocks/trackeditinteractionmock.h

</details>



Audacity 4 provides comprehensive audio editing, effects processing, recording, and playback capabilities. This page presents a high-level overview of these core user-facing functionalities, explaining how they integrate the modern Qt/QML frontend with the legacy Audacity 3 (au3) backend code via modular interfaces and controllers.

## Overview of Core Capabilities

Audacity's core user functionality is structured in major modules, coordinated by the Muse Framework's dependency injection and action dispatch systems. These modules handle the essential features vital for audio production workflows.

| Capability Area      | Primary Module        | Key Code Entities                                      |
|---------------------|----------------------|-------------------------------------------------------|
| **Track Editing**    | `trackedit/`          | `TrackeditActionsController`, `TrackeditOperationController`, `ITrackeditInteraction` |
| **Effects Processing** | `effects_base/`      | `EffectManager`, `RealtimeEffectList`, `PluginManager` |
| **Recording**       | `record/`             | `RecordController`, `Au3Record`                        |
| **Playback**        | `playback/`           | `PlaybackController`, `Au3Player`, `IPlayer`           |
| **Project Management** | `project/`           | `AudacityProject`, `ProjectActionsController`          |

Sources:  
- [src/trackedit/internal/trackeditactionscontroller.h:28-45]()  
- [src/project/internal/projectactionscontroller.h:30-52]()  
- [src/au3cloud/internal/au3audiocomservice.h:34-45]()

---

## Track Editing System

Track editing lies at the core of Audacity’s user functionality, enabling robust manipulation of audio data at both track and clip levels. The architecture employs layered abstractions to convert user actions into domain operations safely, supporting undo/redo and advanced editing behaviors.

### Core Editing Architecture

At the heart is the `ITrackeditInteraction` interface, defining editing-related functionalities such as clip trimming, silencing, moving, and track management. The typical implementation is `TrackeditOperationController`, which delegates work to specialized interfaces — `ITracksInteraction`, `IClipsInteraction`, and `ILabelsInteraction`.

The chain from user commands to track edit operations can be visualized as:

```mermaid
graph TD
    subgraph "User Intent & UI Layer"
        UserAction["User Action (e.g., Cut, Paste, Split)"]
    end

    subgraph "Action Dispatch & Handling"
        Dispatcher["muse::actions::IActionsDispatcher"]
        ActionsCtrl["au::trackedit::TrackeditActionsController"]
    end

    subgraph "Editing Domain Model & Operations"
        Interaction["au::trackedit::ITrackeditInteraction"]
        OpCtrl["au::trackedit::TrackeditOperationController"]
        TracksInt["au::trackedit::ITracksInteraction"]
        ClipsInt["au::trackedit::IClipsInteraction"]
        LabelsInt["au::trackedit::ILabelsInteraction"]
    end

    UserAction --> Dispatcher
    Dispatcher --> ActionsCtrl
    ActionsCtrl --> Interaction
    Interaction -.-> OpCtrl
    OpCtrl --> TracksInt
    OpCtrl --> ClipsInt
    OpCtrl --> LabelsInt
```

### Common Operations

| Category              | Example Methods in `ITrackeditInteraction`              |
|-----------------------|----------------------------------------------------------|
| **Track Management**  | `newMonoTrack()`, `newStereoTrack()`, `deleteTracks()`, `moveTracks()` |
| **Clip Editing**       | `changeClipStartTime()`, `splitClipsAtSilences()`, `trimClipsLeft()`, `silenceClips()` |
| **Clipboard Operations** | `cutClipIntoClipboard()`, `copyClipIntoClipboard()`, `pasteFromClipboard()` |
| **Clip Audio Processing** | `changeClipPitch()`, `changeClipSpeed()`, `renderClipPitchAndSpeed()` |

This modular design enables flexible, extendable audio editing functionality with consistent undo/redo integration through the `projectHistory` system.

Sources:  
- [src/trackedit/itrackeditinteraction.h:18-125]()  
- [src/trackedit/internal/trackeditoperationcontroller.cpp:14-147]()  
- [src/trackedit/internal/trackeditactionscontroller.cpp:16-100]()

For details, see [Track Editing System](#3.1) and [Track and Clip Operations](#3.3).

---

## Action Dispatch and UI Integration

Audacity uses the Muse Framework's action system for a clean separation between UI elements and backend logic. Actions identified by URI-style `ActionCode` strings (e.g., `"action://trackedit/copy"`) decouple command plumbing, enabling consistent handling and easy extension.

### Action Flow

1. **Registration**: Controllers such as `TrackeditActionsController` and `ProjectActionsController` register handlers for various `ActionCode`s using the dispatcher’s `reg()` method during initialization.

2. **Triggering**: User input in the UI (menus, toolbar buttons, keyboard shortcuts) triggers actions through the centralized `IActionsDispatcher`.

3. **Validation**: Before dispatch, methods like `actionEnabled()`, `actionChecked()`, and `canReceiveAction()` verify if the action is presently allowed, considering context such as recording status or current selection.

4. **Execution**: The registered callback in the corresponding controller performs actual state mutations or commands.

Audacity also maintains lists of actions disabled while recording (`prohibitedActionsWhileRecording()`) to prevent invalid operations during live capture.

Sources:  
- [src/trackedit/internal/trackeditactionscontroller.cpp:16-130]()  
- [src/trackedit/internal/trackeditactionscontroller.h:52-57]()  
- [src/project/internal/projectactionscontroller.cpp:64-115]()  
- [src/project/internal/projectactionscontroller.cpp:136-151]()

For details, see [Action Dispatch and UI Integration](#3.2).

---

## Effects and Plugin System

Audacity supports a rich effects framework that encompasses both legacy destructive effects and modern realtime plugin processing.

- **Supported Plugin Formats**: Includes VST3, VST2, LV2, Audio Units (macOS), LADSPA, Nyquist scripts, and Vamp plugins.

- **Realtime Effects**: The `effects_base` module manages realtime effect chains applied to tracks or the master bus non-destructively.

- **Plugin Management**: Plugin scanning, metadata reading, the plugin manager dialog, effect presets, and configuration are handled here.

- **Nyquist Integration**: A specialized Lisp-like scripting language enabling flexible audio synthesis and effect scripting.

For details, see [Effects and Plugin System](#3.4).

---

## Playback and Recording

The playback and recording modules bridge the modern frontend to Audacity's legacy audio engine (`AudioIO`) via the `au3wrap` layer.

### Playback and Recording Architecture

```mermaid
graph LR
    subgraph "Frontend Controllers"
        PC["au::playback::PlaybackController"]
        RC["au::record::RecordController"]
    end

    subgraph "Legacy Backend Bridge"
        AP["au::au3::Au3Player"]
        AR["au::au3::Au3Record"]
    end

    subgraph "Legacy Core Audio Engine"
        AIO["AudioIO"]
        PA["PortAudio"]
    end

    PC --> AP
    RC --> AR
    AP --> AIO
    AR --> AIO
    AIO --> PA
```

### Key Components

- **`PlaybackController`**: Manages user controls for play, pause, stop, seek, and looping. It registers many action handlers for playback control and maintains playback state notifications for the UI.

- **`Au3Player`**: Implements the playback logic tied to the legacy audio engine, managing playback status, position tracking, region play, and interaction with the low-level audio system.

- **`RecordController` and `Au3Record`**: Handle audio recording, providing input device configuration, recording state, input metering, and prevention of disruptive editing during capture.

Sources:  
- [src/playback/internal/playbackcontroller.cpp:1-130]()  
- [src/playback/internal/au3/au3player.cpp:1-207]()  
- [src/trackedit/internal/trackeditinteraction.h:16-17]()  

For details, see [Playback and Recording](#3.5).

---

## Project Management and File I/O

Project management revolves around the `AudacityProject` domain object representing the current editing session and its persistence.

- **File Persistence**: Audacity projects are saved in an efficient SQLite-based file format (`.aup3`), supporting audio data storage, metadata, and thumbnails.

- **Undo/Redo Support**: The `IProjectHistory` module provides undo/redo capabilities by tracking stack states for track and clip changes.

- **Cloud Integration**: Integration with the Audio.com cloud service is managed by the `Au3AudioComService` which uses the underlying `CloudSyncService` and related database layers for project upload, sync, and sharing.

```mermaid
graph TD
    subgraph "Project Core Modules"
        AP["au::project::AudacityProject"]
        PAC["au::project::ProjectActionsController"]
        ACS["au::au3cloud::Au3AudioComService"]
    end

    subgraph "Cloud Service Backend"
        CSS["audacity::cloud::audiocom::CloudSyncService"]
        CPD["audacity::cloud::audiocom::sync::CloudProjectsDatabase"]
    end

    PAC --> AP
    PAC --> ACS
    ACS --> CSS
    CSS --> CPD
```

Sources:  
- [src/trackedit/internal/trackeditoperationcontroller.cpp:39-53]()  
- [src/project/internal/projectactionscontroller.cpp:52-91]()  
- [src/au3cloud/internal/au3audiocomservice.cpp:66-106]()  
- [src/au3cloud/internal/au3audiocomservice.cpp:198-200]()

For details, see [Project Management and File I/O](#3.6) and [Import and Export](#3.7).

---

This page gives a broad introduction to Audacity's core functionality and its code organization, enabling developers to locate relevant subsystems and delve deeper into each topic on the linked child pages.

---

# Page: Track Editing System

# Track Editing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp
- src/projectscene/view/tracksitemsview/selectionviewcontroller.h
- src/spectrogram/ifrequencyselectioncontroller.h
- src/spectrogram/internal/frequencyselectioncontroller.cpp
- src/spectrogram/internal/frequencyselectioncontroller.h
- src/spectrogram/qml/Audacity/Spectrogram/ChannelSpectralSelectionContainer.qml
- src/spectrogram/qml/Audacity/Spectrogram/TrackSpectralSelectionContainer.qml
- src/spectrogram/view/channelspectralselectionmodel.cpp
- src/spectrogram/view/channelspectralselectionmodel.h
- src/trackedit/iclipsinteraction.h
- src/trackedit/ilabelsinteraction.h
- src/trackedit/internal/au3/au3clipsinteraction.cpp
- src/trackedit/internal/au3/au3clipsinteraction.h
- src/trackedit/internal/au3/au3interactiontypes.h
- src/trackedit/internal/au3/au3interactionutils.cpp
- src/trackedit/internal/au3/au3interactionutils.h
- src/trackedit/internal/au3/au3labelsinteraction.cpp
- src/trackedit/internal/au3/au3labelsinteraction.h
- src/trackedit/internal/au3/au3selectioncontroller.cpp
- src/trackedit/internal/au3/au3selectioncontroller.h
- src/trackedit/internal/au3/au3trackeditproject.cpp
- src/trackedit/internal/au3/au3trackeditproject.h
- src/trackedit/internal/au3/au3tracksinteraction.cpp
- src/trackedit/internal/au3/au3tracksinteraction.h
- src/trackedit/internal/changedetection.cpp
- src/trackedit/internal/changedetection.h
- src/trackedit/internal/trackeditactionscontroller.cpp
- src/trackedit/internal/trackeditactionscontroller.h
- src/trackedit/internal/trackeditinteraction.cpp
- src/trackedit/internal/trackeditinteraction.h
- src/trackedit/internal/trackeditoperationcontroller.cpp
- src/trackedit/internal/trackeditoperationcontroller.h
- src/trackedit/internal/undomanager.cpp
- src/trackedit/iselectioncontroller.h
- src/trackedit/itrackeditinteraction.h
- src/trackedit/itrackeditproject.h
- src/trackedit/itracksinteraction.h
- src/trackedit/tests/CMakeLists.txt
- src/trackedit/tests/au3clipsinteraction_tests.cpp
- src/trackedit/tests/au3interactiontestbase.h
- src/trackedit/tests/au3labelsinteractions_tests.cpp
- src/trackedit/tests/au3tracksinteraction_tests.cpp
- src/trackedit/tests/changedetection_tests.cpp
- src/trackedit/tests/mocks/clipsinteractionmock.h
- src/trackedit/tests/mocks/selectioncontrollermock.h
- src/trackedit/tests/mocks/trackeditconfigurationmock.h
- src/trackedit/tests/mocks/trackeditinteractionmock.h
- src/trackedit/tests/mocks/trackeditprojectmock.h
- src/trackedit/trackedittypes.h
- src/uicomponents/qml/Audacity/UiComponents/components/MarqueeSelection.qml

</details>



## Purpose and Scope

The Track Editing System delivers the infrastructure to perform all modifications to audio tracks, clips, and labels within Audacity 4. It employs a layered architecture that cleanly separates user action processing, application-wide guards such as playback interruptions, and backend data operations. The system supports a comprehensive suite of editing commands including cut/copy/paste, split/merge, track creation and deletion, clip adjustments, and label editing.

This system acts as a bridge between the modern Qt/QML frontend and the legacy Audacity 3 backend (au3) via a domain model enriched with interaction interfaces and backend implementation classes.

---

## Architectural Layers

### Track Editing System Layered Architecture

```mermaid
graph TB
    subgraph "Layer 1: Action Layer"
        TAC["TrackeditActionsController<br/>src/trackedit/internal/trackeditactionscontroller.cpp"]
        Dispatcher["IActionsDispatcher<br/>Muse Framework"]
        SC["ISelectionController<br/>Selection State"]
    end
    
    subgraph "Layer 2: Interaction Layer"
        TI["TrackeditInteraction<br/>src/trackedit/internal/trackeditinteraction.cpp<br/>Playback & Recording Guards"]
        ITEI["ITrackeditInteraction<br/>Interface"]
    end
    
    subgraph "Layer 3: Operation Layer"
        TOC["TrackeditOperationController<br/>src/trackedit/internal/trackeditoperationcontroller.cpp"]
        TracksInt["ITracksInteraction<br/>Track-level Operations"]
        ClipsInt["IClipsInteraction<br/>Clip-level Operations"]
        LabelsInt["ILabelsInteraction<br/>Label Operations"]
        Clipboard["ITrackeditClipboard<br/>Clipboard Management"]
    end
    
    subgraph "Data & State Management"
        PH["IProjectHistory<br/>Undo/Redo Stack"]
        UM["IUndoManager<br/>Undo Logic"]
        GC["IGlobalContext<br/>Current Project"]
    end
    
    subgraph "External Guards"
        PBC["IPlaybackController<br/>Playback State"]
        RC["IRecordController<br/>Recording State"]
    end
    
    TAC -->|"dispatches actions"| Dispatcher
    TAC -->|"queries selection"| SC
    TAC -->|"calls interaction interface"| TI
    
    TI -->|"stops playback before edits"| PBC
    TI -->|"checks recording state"| RC
    TI -->|"delegates ops"| TOC
    
    TOC -->|"delegates track operations"| TracksInt
    TOC -->|"delegates clip operations"| ClipsInt
    TOC -->|"delegates label operations"| LabelsInt
    TOC -->|"manages clipboard"| Clipboard
    TOC -->|"pushes undo states"| PH
    TOC -->|"manages undo logic"| UM
    
    PH -->|"notifies activations"| TAC
```

**Sources:** [src/trackedit/internal/trackeditactionscontroller.h:32-49](), [src/trackedit/internal/trackeditinteraction.h:14-114](), [src/trackedit/internal/trackeditoperationcontroller.h:23-127]()

### Layer Details

| Layer            | Primary Class                 | Responsibility                                   | Key Characteristics                               |
|------------------|------------------------------|------------------------------------------------|---------------------------------------------------|
| Action           | `TrackeditActionsController` | Maps UI actions to backend operations, manages action enablement states | Large set of registered action codes; selection-aware routing; recording-aware enablement |
| Interaction      | `TrackeditInteraction`        | Enforces playback stop and recording guards before delegating operations | Playback stop interceptor; recording state checks; delegates to operation controller |
| Operation        | `TrackeditOperationController`| Executes operations, coordinating undo, clipboard, and state notifications | Delegates to specialized interaction interfaces; pushes undo history states |

**Sources:** [src/trackedit/internal/trackeditactionscontroller.cpp:16-115](), [src/trackedit/internal/trackeditinteraction.cpp:9-102](), [src/trackedit/internal/trackeditoperationcontroller.cpp:10-142]()

---

## Action Layer: TrackeditActionsController

The `TrackeditActionsController` is the primary entry point for all track editing actions initiated from the UI or scripts. It registers a comprehensive set of action codes and connects them to handler methods that act according to the current selection state (clips, tracks, labels, or range selection).

### Action Registration and Dispatching

```mermaid
graph LR
    subgraph "Action Registration"
        Init["TrackeditActionsController::init()"]
        Reg["dispatcher->registerAction"]
        Codes["Action Codes e.g. Copy, Cut, Delete, Split, Paste, Duplicate"]
    end
    
    subgraph "Action Handlers"
        GlobalCut["doGlobalCut()"]
        ClipCut["clipCut()"]
        MultiClipCut["multiClipCut()"]
        TrackSplit["trackSplit()"]
    end
    
    Init --> Reg
    Reg --> Codes
    Codes --> GlobalCut
    Codes --> ClipCut
    Codes --> MultiClipCut
    Codes --> TrackSplit
```

There are over 100 action codes registered, including global editing commands and clip or track-specific actions. The controller routes actions to different internal handlers depending on whether audio clips or labels are focused/selected, and the nature of the edit operation.

**Sources:** [src/trackedit/internal/trackeditactionscontroller.cpp:26-137](), [src/trackedit/internal/trackeditactionscontroller.h:84-180]()

### Action Enablement Based on Recording

Certain track edit actions are disabled during audio recording to maintain data integrity. The `TrackeditActionsController::actionEnabled` method checks the `IRecordController` state and disables corresponding actions when recording is in progress.

**Sources:** [src/trackedit/internal/trackeditactionscontroller.cpp:129-183]()

### Selection-Based Routing

Selection context (focused clip, multiple clips selected, labels, or range selection) determines which handler is invoked. For instance, cut operations will behave differently for a single focused clip versus a range selection. This logic is encapsulated in methods like `doGlobalCut`.

**Sources:** [src/trackedit/internal/trackeditactionscontroller.cpp:356-417]()

---

## Interaction Layer: TrackeditInteraction

`TrackeditInteraction` is a proxy implementation of `ITrackeditInteraction` that enforces cross-cutting behaviors such as stopping audio playback before modifications and avoiding action during recording.

### Playback and Recording Guards

Before executing any destructive or modifying operation, `TrackeditInteraction` checks if recording is in progress via `IRecordController`. If recording is active, the operation immediately fails returning an appropriate error.

If recording is not active, `TrackeditInteraction` ensures playback is stopped using `IPlaybackController` before delegating to the lower layer operation interface.

### Playback Stop Guard Sequence

```mermaid
sequenceDiagram
    participant Client
    participant TI as TrackeditInteraction
    participant RC as RecordController
    participant PBC as PlaybackController
    participant TOC as TrackeditOperationController
    
    Client->>TI: invokeOperation(args)
    TI->>RC: isRecording()?
    alt Recording active
        RC-->>TI: true
        TI-->>Client: Error: Disallowed during recording
    else Not recording
        RC-->>TI: false
        TI->>PBC: stop playback
        PBC-->>TI: playback stopped
        TI->>TOC: invoke operation(args)
        TOC-->>TI: operation result
        TI-->>Client: operation result
    end
```

**Sources:** [src/trackedit/internal/trackeditinteraction.cpp:104-112](), [src/trackedit/internal/trackeditinteraction.cpp:150-160]()

### Guarded Operations

Most modifying actions pass through this guard:

| Operation Type           | Examples                             | Guard Used            |
|-------------------------|------------------------------------|----------------------|
| Clip modification       | `cutClipIntoClipboard`, `removeClip`, `moveClips` | `withPlaybackStop`    |
| Track modifications     | `splitTracksAt`, `duplicateTracks`, `deleteTracks` | `withPlaybackStop`    |
| Clip pitch/speed changes| `changeClipSpeed`, `renderClipPitchAndSpeed`       | `withPlaybackStop`    |
| Undo/Redo               | `undo()`, `redo()`                 | `withPlaybackStop`    |

**Sources:** [src/trackedit/internal/trackeditinteraction.cpp:19-107](), [src/trackedit/internal/trackeditinteraction.cpp:135-159]()

---

## Operation Layer: TrackeditOperationController

`TrackeditOperationController` implements `ITrackeditInteraction` and performs actual editing operations by delegating to specialized interfaces handling clips, tracks, labels, and clipboard management. It also integrates with the project history system to enable undo/redo.

### Dependencies and Collaboration Diagram

```mermaid
graph TB
    TOC["TrackeditOperationController"]
    
    subgraph "Specialized Interfaces"
        TracksInt["ITracksInteraction<br/>Track-level Operations"]
        ClipsInt["IClipsInteraction<br/>Clip-level Operations"]
        LabelsInt["ILabelsInteraction<br/>Label Operations"]
    end
    
    subgraph "Support Services"
        Clipboard["ITrackeditClipboard<br/>Clipboard Management"]
        PH["IProjectHistory<br/>History Tracking"]
        UM["IUndoManager<br/>Undo/Redo Logic"]
        GC["IGlobalContext<br/>Project Access"]
    end
    
    TOC --> TracksInt
    TOC --> ClipsInt
    TOC --> LabelsInt
    TOC --> Clipboard
    TOC --> PH
    TOC --> UM
    TOC --> GC
```

**Sources:** [src/trackedit/internal/trackeditoperationcontroller.h:25-33](), [src/trackedit/internal/trackeditoperationcontroller.cpp:10-12]()

### Operation Patterns

For each editing function (e.g., trimming, silencing tracks, changing clip titles), `TrackeditOperationController`:

1. Delegates to the appropriate interface (`ITracksInteraction`, `IClipsInteraction`, `ILabelsInteraction`).
2. If successful, pushes an undoable history state describing the change via `IProjectHistory`.

Example snippet for `trimTracksData`:

```cpp
bool TrackeditOperationController::trimTracksData(const std::vector<TrackId>& tracksIds, secs_t begin, secs_t end) {
    if (tracksInteraction()->trimTracksData(tracksIds, begin, end)) {
        projectHistory()->pushHistoryState(
            muse::qtrc("trackedit", "Trim selected audio tracks from %1 seconds to %2 seconds")
                .arg(begin.to_double()).arg(end.to_double()).toStdString(),
            muse::trc("trackedit", "Trim Audio"));
        return true;
    }
    return false;
}
```

**Sources:** [src/trackedit/internal/trackeditoperationcontroller.cpp:34-43](), [src/trackedit/internal/trackeditoperationcontroller.cpp:171-194]()

---

## AU3 Backend Integration

The track editing system integrates with the legacy Audacity 3 backend through the `au3wrap` layer which provides conversion between AU4 domain objects and AU3 backend entities.

### Domain Object Correspondences

| Audacity Domain Concept | Audacity 4 Code Entity             | Audacity 3 Backend Entity                 |
|------------------------|----------------------------------|------------------------------------------|
| Project Data           | `ITrackeditProject`               | `au::au3::Au3Project`                     |
| Track (Audio)          | `au::trackedit::TrackId`          | `au::au3::Au3WaveTrack` / `WaveTrack`   |
| Clip (Audio chunk)     | `au::trackedit::ClipKey`          | `au::au3::Au3WaveClip` / `WaveClip`      |
| Label                  | `au::trackedit::LabelKey`         | `au::au3::Au3Label` / LabelStruct        |
| Track list             | `au::trackedit::TrackIdList`      | `au::au3::Au3TrackList`                   |

This mapping enables backend implementations of the interaction interfaces using AU3 objects while exposing the AU4 domain model.

**Sources:** [src/trackedit/internal/au3/au3tracksinteraction.cpp:69-75](), [src/trackedit/internal/au3/au3clipsinteraction.cpp:68-78](), [src/trackedit/internal/au3/au3selectioncontroller.cpp:40-43](), [src/trackedit/internal/au3/au3selectioncontroller.cpp:156-163]()

### Backend Interaction Implementations

* `Au3TracksInteraction` — Implements `ITracksInteraction`, providing operations including trimming, silencing, changing track titles and colors, and paste. Finds AU3 `WaveTrack` via `DomAccessor` and converts between AU4 and AU3 domains via `DomConverter`.  
  **Source:** [src/trackedit/internal/au3/au3tracksinteraction.cpp:67-114]()

* `Au3ClipsInteraction` — Implements `IClipsInteraction` for clip-level operations such as moving clips, adjusting start times, pitch and speed changes, and renaming. Works directly with `WaveClip` and `WaveTrack`.  
  **Source:** [src/trackedit/internal/au3/au3clipsinteraction.cpp:111-143]()

* `Au3SelectionController` — Implements `ISelectionController`, synchronizing track, clip, and label selections with the AU3 project state and providing notifications for selection changes.  
  **Source:** [src/trackedit/internal/au3/au3selectioncontroller.cpp:33-81]()

---

## Selection Management

The Track Editing System maintains selection state via `ISelectionController`, implemented by `Au3SelectionController`. 

### Selection Synchronization Diagram

```mermaid
graph TD
    subgraph "AU3 State"
        ViewInfo["ViewInfo::selectedRegion"]
        Au3TrackList["Au3TrackList::Get"]
        Au3Accessor["DomAccessor::findSelectedClips & findSelectedLabels"]
    end
    
    subgraph "Selection Controller (Au3SelectionController)"
        SelectedTracks["m_selectedTracks"]
        SelectedClips["m_selectedClips"]
        SelectionTime["m_selectedStartTime / m_selectedEndTime"]
    end
    
    ViewInfo -->|"loads range selection times"| SelectionTime
    Au3TrackList -->|"loads selected tracks"| SelectedTracks
    Au3Accessor -->|"loads selected clips and labels"| SelectedClips
    Au3Accessor --> SelectedClips
    
    SelectedTracks -->|"sets selected tracks in AU3 project"| Au3TrackList
    SelectedClips -->|"sets selected clips/labels in AU3 project"| Au3Accessor
```

The controller listens for project changes and undo/redo events, restoring selection state accordingly. It also maintains channels for notification of selection changes to UI or other systems.

**Sources:** [src/trackedit/internal/au3/au3selectioncontroller.cpp:35-67](), [src/trackedit/internal/au3/au3selectioncontroller.cpp:152-166]()

---

## Summary Table of Key Classes

| Class                      | File Path                                           | Role                                                  |
|----------------------------|----------------------------------------------------|-------------------------------------------------------|
| `TrackeditActionsController`| `src/trackedit/internal/trackeditactionscontroller.cpp` | Entry-point for actions, dispatches operations based on selection and recording state |
| `TrackeditInteraction`      | `src/trackedit/internal/trackeditinteraction.cpp` | Enforces playback stop and recording guard, delegates to operation controller          |
| `TrackeditOperationController`| `src/trackedit/internal/trackeditoperationcontroller.cpp` | Coordinates actual edit operations, delegates to specialized interfaces, handles undo  |
| `Au3SelectionController`    | `src/trackedit/internal/au3/au3selectioncontroller.cpp` | Manages selection state synchronized with AU3 backend                                     |
| `Au3TracksInteraction`     | `src/trackedit/internal/au3/au3tracksinteraction.cpp` | AU3 backend implementation of track-level editing operations                            |
| `Au3ClipsInteraction`       | `src/trackedit/internal/au3/au3clipsinteraction.cpp` | AU3 backend implementation of clip-level editing operations                             |
| `ITrackeditInteraction`     | `src/trackedit/itrackeditinteraction.h`            | Core interface for project editing interactions                                         |

---

This layered, interface-oriented architecture enables clear separation between UI, domain logic, and legacy backend, facilitating maintainability and future migration efforts.

**Sources:**  
- [src/trackedit/internal/trackeditactionscontroller.h:32-49]()  
- [src/trackedit/internal/trackeditactionscontroller.cpp:1-180]()  
- [src/trackedit/internal/trackeditinteraction.h:14-114]()  
- [src/trackedit/internal/trackeditinteraction.cpp:1-185]()  
- [src/trackedit/internal/trackeditoperationcontroller.h:23-127]()  
- [src/trackedit/internal/trackeditoperationcontroller.cpp:1-180]()  
- [src/trackedit/internal/au3/au3selectioncontroller.cpp:1-198]()  
- [src/trackedit/internal/au3/au3tracksinteraction.cpp:1-198]()  
- [src/trackedit/internal/au3/au3clipsinteraction.cpp:1-218]()  
- [src/trackedit/itrackeditinteraction.h:18-118]()

---

# Page: Action Dispatch and UI Integration

# Action Dispatch and UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/configs/data/shortcuts.xml
- src/appshell/internal/applicationactioncontroller.cpp
- src/appshell/internal/applicationactioncontroller.h
- src/appshell/internal/applicationuiactions.cpp
- src/appshell/qml/Audacity/AppShell/ProjectPage/ProjectPage.qml
- src/appshell/qml/Audacity/AppShell/appmenumodel.cpp
- src/appshell/qml/Audacity/AppShell/appmenumodel.h
- src/context/internal/uicontextresolver.cpp
- src/context/shortcutcontext.h
- src/context/uicontext.h
- src/effects/effects_base/ieffectsmenuprovider.h
- src/effects/effects_base/internal/effectsmenuprovider.cpp
- src/effects/effects_base/internal/effectsmenuprovider.h
- src/effects/effects_base/internal/realtimeeffectservice.cpp
- src/effects/effects_base/internal/realtimeeffectservice.h
- src/effects/effects_base/irealtimeeffectservice.h
- src/project/internal/projectuiactions.cpp
- src/projectscene/qml/Audacity/ProjectScene/toolbars/ProjectToolBar.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/UndoRedoToolBar.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/Timeline.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml
- src/projectscene/view/toolbars/playbacktoolbarmodel.h
- src/projectscene/view/toolbars/projecttoolbarmodel.cpp
- src/projectscene/view/toolbars/projecttoolbarmodel.h
- src/projectscene/view/toolbars/undoredotoolbarmodel.cpp
- src/projectscene/view/toolbars/undoredotoolbarmodel.h
- src/projectscene/view/toolbars/workspacestoolbarmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.h
- src/shared/CMakeLists.txt
- src/shared/types/workspacetitles.h
- src/trackedit/internal/itracknavigationcontroller.h
- src/trackedit/internal/trackedituiactions.cpp
- src/trackedit/internal/tracknavigationcontroller.cpp
- src/trackedit/internal/tracknavigationcontroller.h
- src/trackedit/tests/mocks/tracknavigationcontrollermock.h
- src/trackedit/tests/tracknavigationcontroller_tests.cpp
- src/trackedit/tests/tracknavigationmodel_tests.cpp
- src/trackedit/view/tracknavigationmodel.cpp
- src/trackedit/view/tracknavigationmodel.h

</details>



## Purpose and Scope

This page explains how user actions propagate through Audacity’s UI layer in version 4, focusing on the Muse Framework action system. It details the lifecycle from action registration, shortcut mapping, dispatching, to UI integration, including track navigation and contextual state management. This flow enables modular, context-aware command handling in the user interface.

For how these actions translate into editing operations, see [Track and Clip Operations (3.3)]. For track editing system internals, see [Track Editing System (3.1)].

---

## Action Registration System

Action registration uses the Muse Framework's strongly-typed action codes (`ActionCode`), wrapped in `UiAction` metadata. These define user-triggerable commands with titles, descriptions, and optional icons, scoped by UI contexts.

### TrackEdit UI Actions

The `trackedituiactions.cpp` file enumerates core editing operations, e.g.:

- `"action://trackedit/copy"`, `"cut"`, `"undo"`, `"redo"`, `"delete"` with context requirements
- Complex ripple editing commands like `"cut-all-tracks-ripple"`
- Standard editing commands like `"select-all"`, `"clear-selection"`

Each `UiAction` is initialized with a unique code, UI context, enablement context, title, tooltip, and optional icon [src/trackedit/internal/trackedituiactions.cpp:20-142]().  

### Project UI Actions

High-level project actions come from `projectuiactions.cpp`:

- File menu operations: `"file-new"`, `"file-open"`, `"file-save"`, `"export-audio"`
- Project-specific actions: `"project-show-in-folder"`, `"project-import"`
- Cloud integration and recent projects [src/project/internal/projectuiactions.cpp:18-148]().

### Project Scene UI Actions

Defined in `projectsceneuiactions.cpp` (not shown in detail here), these mostly cover view commands like zoom, toggle rulers, clip gain automation toggles, and control visibility of UI elements.

### Conceptual Mapping Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        ZoomIn["'Zoom in'"]
        NewProject["'&New…'"]
        UndoLabel["'&Undo'"]
    end

    subgraph "Code Entity Space"
        ZoomInAction["UiAction('zoom-in')"]
        NewProjAction["UiAction('file-new')"]
        UndoTrackEditAction["UiAction('action://trackedit/undo')"]
    end

    ZoomIn --- ZoomInAction
    NewProject --- NewProjAction
    UndoLabel --- UndoTrackEditAction
    
    ZoomInAction --- IconZoom["IconCode::Code::ZOOM_IN"]
    UndoTrackEditAction --- IconUndo["IconCode::Code::UNDO"]
    NewProjAction --- CtxAny["au::context::UiCtxAny"]
```

**Sources:**  
[src/trackedit/internal/trackedituiactions.cpp:20-142](),  
[src/project/internal/projectuiactions.cpp:18-148]()

---

## Keyboard Shortcuts (shortcuts.xml)

The file `shortcuts.xml` defines mappings from key sequences to action codes controlling the UI command dispatch.

- **Global shortcuts:** `Ctrl+C` for `"action://copy"`, `Ctrl+Z` for undo, `Ctrl+Shift+Z` for redo, `Delete` and `Backspace` for delete, `Esc` for cancel, etc.  
- **Navigation shortcuts:** Keys like `Tab`, `Shift+Tab` for panel traversal, arrow keys for navigating track items, and `Ctrl+Home`/`Ctrl+End` for jumping to first/last track.  
- **Track editing specific shortcuts:** e.g., `"action://trackedit/paste-overlap"` assigned `Ctrl+Alt+V` [src/app/configs/data/shortcuts.xml:87-195]().

### Shortcut to Dispatcher Flow

```mermaid
graph TD
    subgraph "shortcuts.xml"
        CtrlC["Ctrl+C"] --> |"action://copy"| Dispatcher
        CtrlZ["Ctrl+Z"] --> |"action://undo"| Dispatcher
        TabKey["Tab"] --> |"track-view-next-panel"| Dispatcher
        UpKey["Up"] --> |"track-view-above-item"| Dispatcher
    end
    
    Dispatcher["muse::actions::IActionsDispatcher"]
    Dispatcher --> Handler["Registered Action Handler (e.g. ApplicationActionController)"]
```

**Sources:**  
[src/app/configs/data/shortcuts.xml:87-195](),  
[src/appshell/internal/applicationactioncontroller.cpp:91-103]()

---

## Action Dispatching and Controllers

The Muse Framework supports loose coupling through the `IActionsDispatcher`. Controllers implementing the `Actionable` interface register handlers for action codes.

### ApplicationActionController

- Handles global application actions like `quit`, `restart`, `fullscreen`, and opens dialogs like About, Preferences.  
- Registers global edit actions (`copy`, `cut`, `undo`, `redo`, etc.) mapped from standard action codes.  
- Controls action gating to disable some actions while recording (e.g., prevent quit during recording).  
- Handles drag-and-drop file installation and project open events [src/appshell/internal/applicationactioncontroller.cpp:66-104]().  

### TrackNavigationController

- Registers handlers for track view navigation actions such as `track-view-next-panel`, `track-view-prev-panel`, `track-view-first-track`, `track-view-last-track`.  
- Handles navigation commands for item selection toggling, range selections, multi-selection expand/collapse, and context menu requests.  
- Maintains focus state and emits signals on focused track/item changes.  
- Calls legacy `au3SetTrackFocused` on focus track change to synchronize with backend [src/trackedit/internal/tracknavigationcontroller.cpp:50-84, 130-170]().  

### ProjectSceneActionsController

- Manages UI toggles for ruler types, waveform display options, clip gain automation, and similar UI features.  
- Registers and toggles boolean state flags in `ProjectSceneConfiguration`.  
- Receives and processes specialized UI-related commands triggering UI updates [src/projectscene/internal/projectsceneactionscontroller.cpp:30-52]().  

---

## Track Navigation and Focus

The `TrackNavigationController` encapsulates keyboard-driven navigation inside the track list.

### Registered Actions

- `"track-view-next-panel"`, `"track-view-prev-panel"` navigate between logical UI panels in track view.  
- `"track-view-above-item"`, `"track-view-below-item"` move vertical focus between items above/below.  
- `"track-view-first-track"`, `"track-view-last-track"` jump to extremities of track list.  
- Selection commands toggle or extend selection within navigation context.  
- Context menu invocation actions trigger relevant menus for focused track or ruler.  

### Focus and Selection State

- Holds `TrackFocus` struct representing the current focused track and optionally an item (clip/label).  
- When focus changes track, `au3SetTrackFocused` is called to inform the legacy backend (important for undo/redo and synchronized editing) [src/trackedit/internal/tracknavigationcontroller.cpp:147-170]().  
- Tracks focus state updates notify subscribers with highlight request flags.  

### Data Flow Diagram of Navigation to Backend Sync

```mermaid
flowchart TD
    UserAction["Keyboard or UI Navigation Input"]
    Dispatcher["IActionsDispatcher"]
    NavigationController["TrackNavigationController"]
    FocusState["m_focus (TrackFocus)"]
    Au3Backend["Legacy backend au3SetTrackFocused()"]

    UserAction --> Dispatcher
    Dispatcher --> NavigationController
    NavigationController --> FocusState
    NavigationController --> Au3Backend
```

**Sources:**  
[src/trackedit/internal/tracknavigationcontroller.cpp:40-90, 130-170](),  
[src/trackedit/internal/tracknavigationcontroller.h:26-121]()

---

## UI Integration: AppMenuModel

The application menu is constructed by `AppMenuModel`, extending from `AbstractMenuModel`, building a hierarchical menu structure wired to registered `UiAction`s.

- Loads standard menus: File, Edit, Select, View, Record, Tracks, Generate, Effects, Analyze, Tools, Help [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:60-100]().
- Attaches dynamic submenus for recent projects, workspaces, and extensions.  
- Listens to changes in action states and updates menu item enable/disable states and titles accordingly (e.g., showing the name of the undo action in the Undo menu item).  
- Handles special cases like splitting the "rename-item" action into "rename clip" and "rename label" menu items based on selection context [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:130-183]().  

### Menu to UiAction Mapping Table

| Menu          | Example Actions                         | Behavior / Notes                                                   |
|---------------|--------------------------------------|-------------------------------------------------------------------|
| File          | `file-new`, `file-open`, `file-save` | Recent files submenu dynamically rebuilt on changes               |
| Edit          | `action://trackedit/undo`, `redo`    | Updates titles to show current undo/redo action names             |
| Select        | `select-all`, `select-all-tracks`    | Standard selection commands                                        |
| Tools         | Extension commands                   | Updated dynamically when extensions change                        |

**Sources:**  
[src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:60-183]()

---

## Context and Configuration Integration

### UI Context Resolver

- Actions specify contexts (e.g., `UiCtxProjectOpened`, `UiCtxAny`) that determine when they are enabled or disabled.  
- Context resolution is integrated with the global UI state to enforce enablement only when applicable.  

### ProjectSceneConfiguration

- Stores UI state flags like ruler visibility (`IS_VERTICAL_RULERS_VISIBLE`), playback display updates, and others.  
- These flags affect action enablement and UI render state [src/projectscene/internal/projectsceneconfiguration.cpp:40-60]().  

### Track Context Menu Model

- Provides context-specific commands for the track panel such as `"track-rename"`, `"track-split-stereo-to-lr"`, and dynamic menus for track formats and rates.  
- These generate hierarchical action menus related to selected track(s), integrating with the action dispatch system [src/projectscene/view/trackspanel/trackcontextmenumodel.cpp:30-115]().  

---

# Summary

The Muse Framework’s action dispatch system orchestrates the flow from user interactions (menus, keyboard shortcuts, toolbars) through a layered registration and dispatch infrastructure. Actions defined with `UiAction` metadata are tied to keyboard shortcuts declared in `shortcuts.xml`, dispatched by `IActionsDispatcher`, and ultimately handled by specific controllers such as `ApplicationActionController` and `TrackNavigationController`. This modular design allows fine control over command enablement via contexts and configuration state, establishes clear UI integration in menus and panels, and ensures synchronization with legacy backend code where necessary.

---

**Sources:**

- [src/trackedit/internal/trackedituiactions.cpp:20-142]()  
- [src/project/internal/projectuiactions.cpp:18-148]()  
- [src/app/configs/data/shortcuts.xml:87-195]()  
- [src/appshell/internal/applicationactioncontroller.cpp:66-104, 91-103]()  
- [src/trackedit/internal/tracknavigationcontroller.cpp:40-90, 130-170]()  
- [src/trackedit/internal/tracknavigationcontroller.h:26-121]()  
- [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:60-183]()  
- [src/projectscene/internal/projectsceneconfiguration.cpp:40-60]()  
- [src/projectscene/view/trackspanel/trackcontextmenumodel.cpp:30-115]()

---

# Page: Track and Clip Operations

# Track and Clip Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/projectscene/tests/trackitemsmovecontroller_tests.cpp
- src/projectscene/view/tracksitemsview/trackitemsmovecontroller.cpp
- src/projectscene/view/tracksitemsview/trackitemsmovecontroller.h
- src/trackedit/internal/au3/au3projecthistory.cpp
- src/trackedit/internal/au3/au3projecthistory.h
- src/trackedit/internal/au3/au3trackeditclipboard.cpp
- src/trackedit/internal/au3/au3trackeditclipboard.h
- src/trackedit/internal/trackeditactionscontroller.cpp
- src/trackedit/internal/trackeditactionscontroller.h
- src/trackedit/internal/trackeditinteraction.cpp
- src/trackedit/internal/trackeditinteraction.h
- src/trackedit/internal/trackeditoperationcontroller.cpp
- src/trackedit/internal/trackeditoperationcontroller.h
- src/trackedit/iprojecthistory.h
- src/trackedit/itrackeditclipboard.h
- src/trackedit/itrackeditinteraction.h
- src/trackedit/tests/au3trackeditclipboard_tests.cpp
- src/trackedit/tests/mocks/clipboardmock.h
- src/trackedit/tests/mocks/trackeditinteractionmock.h
- src/trackedit/tests/trackeditactionscontroller_tests.cpp

</details>



## Purpose and Scope

This document details the track and clip operation system in Audacity 4. It explains the mechanisms by which all user interactions that modify audio tracks, clips, and labels are executed, including operations such as cut/copy/paste, split/join, trimming/stretching, track creation/deletion, and many more. The description covers the role of the `TrackeditOperationController`, clipboard and paste behavior, clip gain automation, track navigation, and undo/redo management via `Au3ProjectHistory` and the undo manager.

For related topics, refer to Action Dispatch and UI Integration for how actions are dispatched, and Track Editing System for the overall track editing architecture.

---

## System Architecture

The track and clip operations subsystem is organized into layered components separating user action dispatch, middleware precondition enforcement, operation coordination, and backend data manipulation.

### Architecture Layers

```mermaid
graph TD
    UserAction["User Action<br/>(Menu/Shortcut/Context Menu)"]

    subgraph ActionLayer["Action Dispatch Layer"]
        TAC["TrackeditActionsController<br/>src/trackedit/internal/trackeditactionscontroller.cpp"]
        ActionRegistry["100+ ActionCodes<br/>TRACKEDIT_COPY_CODE<br/>CLIP_CUT_CODE<br/>TRACK_SPLIT, etc."]
    end

    subgraph MiddlewareLayer["Middleware Layer"]
        TEI["TrackeditInteraction<br/>src/trackedit/internal/trackeditinteraction.h"]
        Preconditions["Precondition Enforcement<br/>- Stop playback<br/>- Check recording<br/>- Progress dialog"]
    end

    subgraph ControllerLayer["Operation Controller Layer"]
        TOC["TrackeditOperationController<br/>src/trackedit/internal/trackeditoperationcontroller.cpp"]
        UndoMgr["IUndoManager<br/>Undo/Redo Stack"]
        ProjHist["IProjectHistory<br/>State Snapshots"]
    end

    subgraph InterfaceLayer["Backend Interfaces"]
        ITracksInt["ITracksInteraction<br/>Track operations"]
        IClipsInt["IClipsInteraction<br/>Clip operations"]
        ILabelsInt["ILabelsInteraction<br/>Label operations"]
    end

    subgraph BackendLayer["Backend Implementation<br/>AU3 Bridge"]
        Au3Tracks["Au3TracksInteraction"]
        Au3Clips["Au3ClipsInteraction"]
        Au3Labels["Au3LabelsInteraction<br/>src/trackedit/internal/au3/au3labelsinteraction.cpp"]
        Au3Project["Audacity 3 Project<br/>au3wrap/ bridge"]
    end

    UserAction --> TAC
    TAC --> ActionRegistry
    ActionRegistry --> TEI
    Preconditions --> TOC
    TAC --> TEI
    TEI --> Preconditions
    Preconditions --> TOC
    TOC --> UndoMgr
    TOC --> ProjHist
    TOC --> ITracksInt
    TOC --> IClipsInt
    TOC --> ILabelsInt
    ITracksInt --> Au3Tracks
    IClipsInt --> Au3Clips
    ILabelsInt --> Au3Labels
    Au3Tracks --> Au3Project
    Au3Clips --> Au3Project
    Au3Labels --> Au3Project
```

The typical flow of an editing operation proceeds as follows:

1. **User invokes an action** (via menu, shortcut, or context menu) routed to `TrackeditActionsController`.
2. The action is identified by an `ActionCode` and dispatched.
3. `TrackeditInteraction` acts as middleware enforcing playback stop, recording state, and other preconditions.
4. Operation logic is delegated to `TrackeditOperationController`, which coordinates clipboard, project history, and backend interfaces.
5. Interfaces such as `ITracksInteraction`, `IClipsInteraction`, and `ILabelsInteraction` delegate to the legacy `au3wrap` backend.
6. Changes update the project state and undo/redo stack.

**Sources:**
- [src/trackedit/internal/trackeditactionscontroller.cpp:1-131]()
- [src/trackedit/internal/trackeditoperationcontroller.h:23-98]()
- [src/trackedit/internal/trackeditinteraction.h:14-18]()
- [src/trackedit/internal/au3/au3labelsinteraction.cpp:26-30]()

---

### Operation Flow Example

For example, when cutting a clip via the UI:

```mermaid
sequenceDiagram
    participant User as User
    participant TAC as TrackeditActionsController
    participant Disp as IActionsDispatcher
    participant TEI as TrackeditInteraction
    participant TOC as TrackeditOperationController
    participant Backend as Au3ClipsInteraction
    participant PH as IProjectHistory

    User->>TAC: Trigger "Cut" action (CLIP_CUT_CODE)
    TAC->>Disp: dispatcher()->dispatch(CLIP_CUT_CODE)
    Disp->>TAC: clipCut(ActionData)
    TAC->>TOC: cutClipIntoClipboard(clipKey)
    TOC->>TEI: cutClipIntoClipboard(clipKey)
    TEI->>TEI: Stop playback, ensure recording state
    TEI->>Backend: cutClip(clipKey)
    Backend-->>TEI: ITrackDataPtr result
    TEI-->>TOC: Return ITrackDataPtr
    TOC->>TOC: clipboard()->addTrackData(data)
    TOC->>PH: pushHistoryState("Cut to the clipboard", "Cut")
    TOC-->>TAC: Return success
```

This reflects the strict layering to ensure consistency and proper undo management.

**Sources:**
- [src/trackedit/internal/trackeditactionscontroller.cpp:176-188]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:176-188]()
- [src/trackedit/internal/trackeditinteraction.cpp:104-107]()

---

## Operation Categories

### Track-Level Operations

Operations on entire tracks include creation, deletion, duplication, moving, color change, format changes, stereo channel manipulations, and trimming/silencing of track audio data.

| Category               | Action Codes                                                     | Implementation Reference                                              |
|------------------------|-----------------------------------------------------------------|---------------------------------------------------------------------|
| Track Creation         | `NEW_MONO_TRACK`, `NEW_STEREO_TRACK`, `NEW_LABEL_TRACK`         | [trackeditoperationcontroller.cpp:100-117]()                        |
| Track Deletion         | `TRACK_DELETE`                                                  | [trackeditoperationcontroller.cpp:488-495]()                        |
| Track Duplication      | `TRACK_DUPLICATE_CODE`                                          | [trackeditoperationcontroller.cpp:497-504]()                        |
| Track Movement         | `TRACK_MOVE_UP`, `TRACK_MOVE_DOWN`, `TRACK_MOVE_TOP`, `TRACK_MOVE_BOTTOM` | [trackeditoperationcontroller.cpp:506-518]()              |
| Track Properties       | `TRACK_CHANGE_COLOR_QUERY`, `TRACK_CHANGE_FORMAT_QUERY`, `TRACK_CHANGE_RATE_QUERY` | [trackeditoperationcontroller.cpp:65-72](), [trackeditoperationcontroller.cpp:134-139](), [trackeditoperationcontroller.cpp:609-617]() |
| Stereo Operations      | `TRACK_SWAP_CHANNELS`, `TRACK_SPLIT_STEREO_TO_LR`, `TRACK_SPLIT_STEREO_TO_CENTER`, `TRACK_MAKE_STEREO` | [trackeditoperationcontroller.cpp:619-653]()                        |
| Track Processing       | `TRACK_RESAMPLE`, `TRIM_AUDIO_OUTSIDE_SELECTION`, `SILENCE_AUDIO_SELECTION` | [trackeditoperationcontroller.cpp:34-54](), [trackeditoperationcontroller.cpp:655-662]() |

**Sources:**
- [src/trackedit/itrackeditinteraction.h:88-114]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:34-54]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:65-72]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:134-139]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:488-518]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:609-662]()

---

### Clip-Level Operations

Operations on individual or multiple clips include cutting, copying, deleting, splitting, joining, duplicating, trimming, stretching, pitch and speed adjustments, rendering time-stretch effects, and color changes.

| Category                 | Action Codes                                                   | Implementation Reference                                              |
|--------------------------|---------------------------------------------------------------|---------------------------------------------------------------------|
| Basic Editing            | `CLIP_CUT_CODE`, `CLIP_COPY_CODE`, `CLIP_DELETE_CODE`          | [trackeditoperationcontroller.cpp:176-242]()                        |
| Splitting               | `SPLIT_CODE`, `SPLIT_INTO_NEW_TRACK_CODE`, `SPLIT_CLIPS_AT_SILENCES`, `SPLIT_CLIPS_INTO_NEW_TRACKS` | [trackeditoperationcontroller.cpp:280-323]()                        |
| Joining/Merging         | `JOIN_CODE`, `MERGE_SELECTED_ON_TRACK`                         | [trackeditoperationcontroller.cpp:325-333]()                        |
| Duplication             | `DUPLICATE_CODE`, `DUPLICATE_CLIPS_CODE`, `DUPLICATE_RANGE_SELECTION_CODE` | [trackeditoperationcontroller.cpp:335-356]()                        |
| Split-Delete            | `CLIP_SPLIT_CUT`, `CLIP_SPLIT_DELETE`, `RANGE_SELECTION_SPLIT_CUT`, `RANGE_SELECTION_SPLIT_DELETE` | [trackeditoperationcontroller.cpp:358-398]()                        |
| Trimming/Stretching     | `trimClipsLeft`, `trimClipsRight`, `stretchClipsLeft`, `stretchClipsRight` | [trackeditoperationcontroller.cpp:400-438]()                        |
| Clip Properties         | `changeClipTitle`, `changeClipPitch`, `changeClipSpeed`, `changeClipColor` | [trackeditoperationcontroller.cpp:81-132]()                         |
| Pitch/Speed Operations  | `CLIP_RENDER_PITCH_AND_SPEED_CODE`, `OPEN_CLIP_AND_SPEED_CODE`, `STRETCH_ENABLED_CODE` | [trackeditoperationcontroller.cpp:140-147]()                        |

**Sources:**
- [src/trackedit/itrackeditinteraction.h:25-82]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:44-67]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:81-132]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:140-147]()

---

## Clip Gain Automation

Clip gain automation uses the `automation` module to interact with legacy Audacity 3's envelope system for wave clips. This allows per-clip volume automation points, synchronized with the clip's timeline position.

### Interaction Model

```mermaid
graph LR
    subgraph AutomationModule["Automation Module"]
        CGM["ClipGainModel<br/>src/automation/view/clipgainmodel.cpp"]
        CGI["Au3ClipGainInteraction<br/>src/automation/internal/au3/au3clipgaininteraction.cpp"]
    end

    subgraph AU3Envelope["AU3 Backend"]
        Env["Envelope<br/>au3-mixer/Envelope.h"]
        Clip["WaveClip<br/>au3-wave-track/WaveClip.h"]
    end

    CGM --> CGI
    CGI --> Clip
    Clip --> Env
    Env --> Pts["Envelope Points<br/>(Time, Value)"]
```

### Key Functions

- `clipGainPoints(const ClipKey& ckey)`: Returns a list of `EnvelopePoint` representing gain automation points on the clip. Implemented in `Au3ClipGainInteraction`, it accesses the wave clip's gain envelope points [src/automation/internal/au3/au3clipgaininteraction.cpp:141-165]().
- `setClipGainPoint(const ClipKey& ckey, EnvelopePoint ep, bool replace)`: Adds or replaces a clip gain point on the wave clip's envelope.
- `syncEnvelopeOffset(const ClipKey& ckey)`: Ensures the envelope's internal offset is aligned with the clip's sequence start time. This prevents desynchronization between the automation envelope and clip position [src/automation/internal/au3/au3clipgaininteraction.cpp:25-39]().

**Sources:**
- [src/automation/internal/au3/au3clipgaininteraction.cpp:1-213]()
- [src/automation/iclipgaininteraction.h:1-31]()

---

## Middleware Precondition Enforcement

`TrackeditInteraction` implements the interface `ITrackeditInteraction` and acts as a middleware layer that enforces critical preconditions before invoking core editing operations. These include stopping playback (to prevent conflicting changes during playback), checking recording status, and displaying progress dialogs for lengthy operations.

Its methods wrap calls to the backend interface with the generic template method `withPlaybackStop` which:

- Stops playback before the operation.
- Executes the operation on the backend.
- Restarts playback if necessary.

### Example: Wrapping `trimTracksData`

```cpp
bool TrackeditInteraction::trimTracksData(const std::vector<trackedit::TrackId>& tracksIds, secs_t begin, secs_t end)
{
    return withPlaybackStop(&ITrackeditInteraction::trimTracksData, tracksIds, begin, end);
}
```

Each track or clip operation in `TrackeditInteraction` follows this pattern, forwarding to an injected implementation of `ITrackeditInteraction` (usually the backend implementation, e.g., `TrackeditOperationController` or its backend).

**Sources:**
- [src/trackedit/internal/trackeditinteraction.cpp:29-32]()
- [src/trackedit/internal/trackeditinteraction.h:19-55]()

---

## Clipboard and Paste Behavior

Clipboard management is handled via the `ITrackeditClipboard` interface and implemented by `Au3TrackeditClipboard`. This component wraps deep copies of tracks/clips data and manages clipboard persistence independently of the system clipboard.

The `TrackeditOperationController` integrates clipboard operations with track/clip modifications and history.

### Paste Workflow

When the user pastes audio data:

1. The operation controller checks the system clipboard for file paths indicating audio files to import.
2. If file paths are present, it imports audio files into new tracks.
3. Otherwise, it retrieves track data from the internal clipboard and pastes (inserts or overlaps) it at the specified position.
4. The paste operation creates a new history state to allow undo/redo.

Example (simplified flow in `TrackeditOperationController`):

```cpp
void TrackeditOperationController::pasteDefault()
{
    const auto filePaths = clipboard()->systemClipboardFilePaths();
    if (!filePaths.empty()) {
        // Import audio files
        // ...
    } else {
        const auto r = clipboard()->pasteFromClipboard(begin, moveClips, false);
        if (r) {
            projectHistory()->pushHistoryState("Paste", "Paste");
        }
    }
}
```

### Group ID Management on Copy/Paste

Clips and tracks may contain group IDs representing linked clip groups. When copying and pasting, `Au3TrackeditClipboard`:

- Extracts all group IDs used in the copied data.
- Requests new unique group IDs from the target project.
- Updates pasted data with these new group IDs to maintain group relationships without collision.

This ensures clipboard integrity and group linkage preservation.

**Sources:**
- [src/trackedit/internal/trackeditoperationcontroller.cpp:171-200]()
- [src/trackedit/internal/au3/au3trackeditclipboard.cpp:45-67]()
- [src/trackedit/internal/au3/au3trackeditclipboard.cpp:151-161]()

---

## Undo/Redo and History Management

Undo and redo of track/clip operations is managed through the interface `IProjectHistory`, implemented by `Au3ProjectHistory` in the `au3` backend. This implementation bridges to the legacy Audacity 3 undo manager.

### Integration Pattern

Each operation in `TrackeditOperationController` that modifies the project calls the backend interface (e.g., `clipsInteraction()`) and upon success pushes a new history state:

```cpp
bool TrackeditOperationController::changeClipTitle(const ClipKey& clipKey, const muse::String& newTitle)
{
    if (clipsInteraction()->changeClipTitle(clipKey, newTitle)) {
        projectHistory()->pushHistoryState("Clip Title", "Changed Clip Title");
        return true;
    }
    return false;
}
```

### `Au3ProjectHistory` Features

- `pushHistoryState(std::string longDescription, std::string shortDescription)`: Pushes a new undoable operation to the project history.
- `undo()`: Reverts to the previous undo state.
- `redo()`: Redoes the next redo state.
- `undoRedoToIndex(size_t index)`: Jumps to a specified history state index.
- `startUserInteraction()` and `endUserInteraction()`: Encapsulate multi-step user interactions into a single undo step.

The class maintains an internal boolean to track ongoing user interactions and signals history changes to the UI to update undo/redo availability.

### Undo Stack Synchronization

Internally, `Au3ProjectHistory` uses the legacy `::ProjectHistory` and `::UndoManager` classes to manage state snapshots and track undo/redo states.

**Sources:**
- [src/trackedit/internal/trackeditoperationcontroller.cpp:81-88]()
- [src/trackedit/internal/au3/au3projecthistory.cpp:5-227]()
- [src/trackedit/internal/au3/au3projecthistory.h:15]()

---

## Track Navigation

Track navigation and focus movement are managed via the `ITrackNavigationController`. The `TrackeditActionsController` implements keyboard and UI commands to move the focus up or down tracks, aiding in navigation and selection changes.

### Example Navigation Actions

- `TRACK_VIEW_ITEM_MOVE_UP_CODE`: Moves the focus up one track in the track list.
- `TRACK_VIEW_ITEM_MOVE_DOWN_CODE`: Moves the focus down one track.

These actions internally invoke methods on the navigation controller to update the current focus.

**Sources:**
- [src/trackedit/internal/trackeditactionscontroller.cpp:127-131]()
- [src/trackedit/internal/trackeditactionscontroller.h:44-44]()

---

# Summary

The track and clip operations in Audacity are handled by a well-structured layered system:

- User actions are dispatched through `TrackeditActionsController`.
- Middleware `TrackeditInteraction` enforces preconditions.
- Core operations are coordinated by `TrackeditOperationController`.
- Clipboard data is managed via `Au3TrackeditClipboard`.
- Undo/redo state is managed by `Au3ProjectHistory` bridging legacy undo manager.
- Clip gain automation integrates with legacy envelopes through the `automation` module.
- Navigation is handled through dedicated controllers integrating with the UI context.

This architecture cleanly separates concerns, allowing complex edits to be safely managed, undoable, and integrated with legacy project data.

---

**Overall Sources:**

- [src/trackedit/internal/trackeditactionscontroller.cpp:1-131]()
- [src/trackedit/internal/trackeditoperationcontroller.cpp:1-180]()
- [src/trackedit/internal/trackeditinteraction.cpp:1-185]()
- [src/trackedit/internal/trackeditinteraction.h:14-20]()
- [src/trackedit/internal/au3/au3projecthistory.cpp:1-227]()
- [src/trackedit/internal/au3/au3trackeditclipboard.cpp:1-196]()
- [src/automation/internal/au3/au3clipgaininteraction.cpp:1-213]()
- [src/automation/iclipgaininteraction.h:1-31]()
- [src/trackedit/internal/trackeditactionscontroller.h:33-164]()
- [src/projectscene/view/tracksitemsview/trackitemsmovecontroller.cpp:1-208]()

---

# Page: Effects and Plugin System

# Effects and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-audio-unit/AudioUnitEffectBase.cpp
- au3/libraries/au3-audio-unit/AudioUnitEffectBase.h
- au3/libraries/au3-audio-unit/AudioUnitEffectsModule.cpp
- au3/libraries/au3-audio-unit/AudioUnitEffectsModule.h
- au3/libraries/au3-audio-unit/AudioUnitInstance.cpp
- au3/libraries/au3-audio-unit/AudioUnitInstance.h
- au3/libraries/au3-audio-unit/AudioUnitWrapper.cpp
- au3/libraries/au3-audio-unit/AudioUnitWrapper.h
- au3/libraries/au3-basic-ui/BasicUI.h
- au3/libraries/au3-effects/EffectBase.cpp
- au3/libraries/au3-files/FileNames.cpp
- au3/libraries/au3-files/FileNames.h
- au3/libraries/au3-files/TempDirectory.cpp
- au3/libraries/au3-lv2/LoadLV2.cpp
- au3/libraries/au3-lv2/LoadLV2.h
- au3/libraries/au3-module-manager/ConfigInterface.cpp
- au3/libraries/au3-module-manager/IEffectIdResolver.h
- au3/libraries/au3-module-manager/IPluginRegistry.h
- au3/libraries/au3-module-manager/ModuleManager.cpp
- au3/libraries/au3-module-manager/PluginManager.cpp
- au3/libraries/au3-module-manager/PluginManager.h
- au3/libraries/au3-vst3/VST3EffectsModule.cpp
- au3/libraries/au3-vst3/VST3EffectsModule.h
- au3/libraries/au3-wx-init/ProgressDialog.cpp
- au3/libraries/au3-wx-init/ProgressDialog.h
- au3/libraries/au3-xml/XMLFileReader.cpp
- src/appshell/qml/Audacity/AppShell/DevTools/Table/TableTests.qml
- src/appshell/qml/Audacity/AppShell/DevTools/Table/tabletestsmodel.cpp
- src/appshell/qml/Audacity/AppShell/DevTools/Table/tabletestsmodel.h
- src/au3wrap/tests/CMakeLists.txt
- src/au3wrap/tests/filenames_tests.cpp
- src/au3wrap/tests/tracktemplatefactory.cpp
- src/au3wrap/tests/tracktemplatefactory.h
- src/effects/audio_unit/CMakeLists.txt
- src/effects/audio_unit/audiouniteffectsmodule.cpp
- src/effects/audio_unit/audiouniteffectsmodule.h
- src/effects/audio_unit/internal/audiounitpluginsmetareader.cpp
- src/effects/audio_unit/internal/audiounitpluginsmetareader.h
- src/effects/audio_unit/internal/audiounitpluginsscanner.h
- src/effects/audio_unit/qml/Audacity/AudioUnit/CMakeLists.txt
- src/effects/audio_unit/qml/Audacity/AudioUnit/audiounitcontrol.h
- src/effects/audio_unit/qml/Audacity/AudioUnit/audiounitcontrol.mm
- src/effects/audio_unit/qml/Audacity/AudioUnit/audiounitview.cpp
- src/effects/audio_unit/qml/Audacity/AudioUnit/audiounitview.h
- src/effects/audio_unit/qml/Audacity/AudioUnit/audiounitviewmodel.cpp
- src/effects/audio_unit/qml/Audacity/AudioUnit/audiounitviewmodel.h
- src/effects/builtin/CMakeLists.txt
- src/effects/builtin/builtineffectsmodule.cpp
- src/effects/builtin/builtineffectsmodule.h
- src/effects/effects_base/CMakeLists.txt
- src/effects/effects_base/effecterrors.h
- src/effects/effects_base/effectsmodule.cpp
- src/effects/effects_base/effectsmodule.h
- src/effects/effects_base/effectstypes.h
- src/effects/effects_base/ieffectexecutionscenario.h
- src/effects/effects_base/ieffectinstancesregister.h
- src/effects/effects_base/ieffectpresetsprovider.h
- src/effects/effects_base/ieffectpresetsscenario.h
- src/effects/effects_base/ieffectsconfiguration.h
- src/effects/effects_base/ieffectsprovider.h
- src/effects/effects_base/internal/au3/au3audiopluginmetareader.cpp
- src/effects/effects_base/internal/au3/au3audiopluginmetareader.h
- src/effects/effects_base/internal/au3/au3audiopluginscanner.cpp
- src/effects/effects_base/internal/au3/au3audiopluginscanner.h
- src/effects/effects_base/internal/au3/au3effectsutils.cpp
- src/effects/effects_base/internal/au3/au3effectsutils.h
- src/effects/effects_base/internal/au3effectloader.cpp
- src/effects/effects_base/internal/au3effectloader.h
- src/effects/effects_base/internal/effectconfigsettings.cpp
- src/effects/effects_base/internal/effectconfigsettings.h
- src/effects/effects_base/internal/effectexecutionscenario.cpp
- src/effects/effects_base/internal/effectexecutionscenario.h
- src/effects/effects_base/internal/effectidresolver.cpp
- src/effects/effects_base/internal/effectidresolver.h
- src/effects/effects_base/internal/effectinstancesregister.cpp
- src/effects/effects_base/internal/effectinstancesregister.h
- src/effects/effects_base/internal/effectpresetsprovider.cpp
- src/effects/effects_base/internal/effectpresetsprovider.h
- src/effects/effects_base/internal/effectpresetsscenario.cpp
- src/effects/effects_base/internal/effectpresetsscenario.h
- src/effects/effects_base/internal/effectsactionscontroller.cpp
- src/effects/effects_base/internal/effectsactionscontroller.h
- src/effects/effects_base/internal/effectsconfiguration.cpp
- src/effects/effects_base/internal/effectsconfiguration.h
- src/effects/effects_base/internal/effectsprovider.cpp
- src/effects/effects_base/internal/effectsprovider.h
- src/effects/effects_base/internal/effectsuiactions.cpp
- src/effects/effects_base/internal/effectsuiactions.h
- src/effects/effects_base/internal/effectsutils.cpp
- src/effects/effects_base/internal/effectsutils.h
- src/effects/effects_base/qml/Audacity/Effects/PluginManagerDialog.qml
- src/effects/effects_base/qml/Audacity/Effects/PluginManagerTableView.qml
- src/effects/effects_base/qml/Audacity/Effects/PluginManagerTopPanel.qml
- src/effects/effects_base/tests/CMakeLists.txt
- src/effects/effects_base/tests/config_tests.cpp
- src/effects/effects_base/tests/environment.cpp
- src/effects/effects_base/tests/realtimeeffectservice_tests.cpp
- src/effects/effects_base/view/dropdownoptionsmodel.cpp
- src/effects/effects_base/view/dropdownoptionsmodel.h
- src/effects/effects_base/view/pluginmanagersortfilterproxy.cpp
- src/effects/effects_base/view/pluginmanagertableviewmodel.cpp
- src/effects/effects_base/view/pluginmanagertableviewmodel.h
- src/effects/lv2/CMakeLists.txt
- src/effects/lv2/internal/lv2effectloader.h
- src/effects/lv2/internal/lv2pluginmetareader.cpp
- src/effects/lv2/internal/lv2pluginmetareader.h
- src/effects/lv2/internal/lv2pluginsscanner.h
- src/effects/lv2/lv2effectsmodule.cpp
- src/effects/lv2/lv2effectsmodule.h
- src/effects/nyquist/internal/nyquistpluginsmetareader.cpp
- src/effects/nyquist/internal/nyquistpluginsmetareader.h
- src/effects/nyquist/nyquistprompt/nyquistpromptviewmodel.h
- src/effects/vst/CMakeLists.txt
- src/effects/vst/internal/vst3pluginsmetareader.cpp
- src/effects/vst/internal/vst3pluginsmetareader.h
- src/effects/vst/internal/vst3pluginsscanner.h
- src/effects/vst/qml/Audacity/Vst/CMakeLists.txt
- src/effects/vst/qml/Audacity/Vst/vstviewmodel.cpp
- src/effects/vst/qml/Audacity/Vst/vstviewmodel.h
- src/effects/vst/vsteffectsmodule.cpp
- src/effects/vst/vsteffectsmodule.h
- src/playback/CMakeLists.txt
- src/playback/tests/CMakeLists.txt
- src/playback/tests/au3player_tests.cpp
- src/stubs/audio_unit/CMakeLists.txt
- src/stubs/audio_unit/audiouniteffectsstubmodule.cpp
- src/stubs/audio_unit/audiouniteffectsstubmodule.h
- src/stubs/vst/CMakeLists.txt
- src/stubs/vst/qml/Audacity/Vst/CMakeLists.txt
- src/stubs/vst/qml/Audacity/Vst/VstViewer.qml
- src/stubs/vst/vsteffectsstubmodule.cpp
- src/stubs/vst/vsteffectsstubmodule.h

</details>



This document describes the effects processing system and plugin architecture in Audacity. It covers the plugin host infrastructure, supported plugin formats (VST3, VST2, LV2, Audio Units, LADSPA, Nyquist, VAMP), built-in effects, real-time effects capabilities, plugin scanning and metadata loading, the plugin manager dialog, effect execution scenarios, presets, and configuration management.

## Overview

Audacity's effects system provides both built-in audio processing effects and a plugin host architecture that supports multiple industry-standard plugin formats. The system is designed to handle both real-time and destructive (non-real-time) effect processing workflows. Since Audacity 4, the UI for effects is implemented using a modern QML-based system while the underlying audio processing is primarily handled by the legacy Audacity 3 backend and its plugin integration layers.

The core of this system is organized within the `effects_base` module, which coordinates plugin discovery, effect execution, preset management, and UI presentation. It acts as an integration hub bridging specialized effect modules (e.g., VST, LV2, Nyquist) and the application’s user interface.

**Sources:** [src/effects/effects_base/effectsmodule.cpp:81-94](), [src/effects/effects_base/internal/effectsprovider.cpp:70-158]()

## System Architecture

The effects system is composed of several key components each responsible for distinct concerns: discovering and loading effects, executing effects, managing real-time processing, and providing effect UI elements and configurations.

### Core Components

| Component                | Class / Interface                   | Responsibility                                                                                          |
|-------------------------|-----------------------------------|-------------------------------------------------------------------------------------------------------|
| **Effects Provider**     | `EffectsProvider`                  | Discovers, loads and manages metadata for built-in and third-party effects/plugins. [effectsprovider.h:26-78]() |
| **Effect Execution**     | `EffectExecutionScenario`          | Manages effect application workflows, including parameter validation, selection control, and invocation of effect processing. [effectexecutionscenario.cpp:51-180]() |
| **Realtime Effect Manager** | `RealtimeEffectService`          | Manages non-destructive effects applied in real-time during playback; handles state lifecycle. [realtimeeffectservice.h:18-25]() |
| **UI Engine**            | `EffectsUiEngine`                  | Orchestrates effect dialog launching and integration with QML UI. [effectsuiengine.h:18-25]()          |
| **Configuration**       | `IEffectsConfiguration`            | Manages persistent user preferences for effect UI mode and behavior. [ieffectsconfiguration.h:18-25]()|
| **Plugin Manager Model** | `PluginManagerTableViewModel`      | Provides data model for the Plugin Manager UI, including sorting, filtering, and plugin activation. [pluginmanagertableviewmodel.cpp:33-160]() |

### Architectural Relationships

```mermaid
graph TD
    subgraph "Effect Discovery & Management"
        EP[EffectsProvider]
        EMP[EffectsMenuProvider]
        EC[EffectsConfiguration]
        IEP[IEffectsProvider]
        IEM[IEffectsMenuProvider]
        IEC[IEffectsConfiguration]
    end

    subgraph "Execution Logic"
        EES[EffectExecutionScenario]
        RES[RealtimeEffectService]
        EPS[EffectPresetsScenario]
        IEES[IEffectExecutionScenario]
        IRES[IRealtimeEffectService]
        IEPS[IEffectPresetsScenario]
    end

    subgraph "UI Layer (QML Models)"
        DEVDM[DestructiveEffectViewerDialogModel]
        REVDM[RealtimeEffectViewerDialogModel]
        GEVM[GeneratedEffectViewerModel]
        PMTVM[PluginManagerTableViewModel]
    end

    subgraph "Legacy Backend Bridge"
        PM[PluginManager (AU3)]
        EM[EffectManager (AU3)]
        Effect[Effect (AU3)]
        EffectInstanceEx[EffectInstanceEx (AU3)]
        RealtimeEffectState[RealtimeEffectState (AU3)]
    end

    EP -- "implements" --> IEP
    EMP -- "implements" --> IEM
    EC -- "implements" --> IEC
    EES -- "implements" --> IEES
    RES -- "implements" --> IRES
    EPS -- "implements" --> IEPS

    EP -- "queries" --> PM
    EP -- "loads" --> Effect
    EES -- "uses" --> IEP
    EES -- "executes" --> EM
    EES -- "creates" --> EffectInstanceEx
    RES -- "manages" --> RealtimeEffectState
    DEVDM -- "interacts with" --> IEES
    REVDM -- "interacts with" --> IRES
    GEVM -- "uses" --> IEP
    PMTVM -- "configures" --> IEP
```

This diagram bridges natural language concepts such as "Effect Discovery & Management" and "Execution Logic" with concrete code entities and interfaces in the `effects_base` module and legacy AU3 effect backend.

**Sources:** [src/effects/effects_base/internal/effectsprovider.cpp:64-165](), [src/effects/effects_base/internal/effectexecutionscenario.cpp:51-180](), [src/effects/effects_base/effectsmodule.cpp:143-159](), [src/effects/effects_base/view/pluginmanagertableviewmodel.cpp:20-90]()

## Plugin Formats and Discovery

Audacity supports multiple plugin formats representing a comprehensive ecosystem of effect types and origins:

- **Builtin:** Native Audacity effects implemented internally.
- **VST3:** Modern VST standard widely used on multiple platforms.
- **VST2:** Legacy VST format (some availability).
- **LV2:** Linux standard with extensible plugin and UI support.
- **Audio Unit:** Native macOS plugin format (AU).
- **LADSPA:** Linux audio plugin standard (minimal UI support).
- **Nyquist:** Audacity-specific Lisp scripting language effects.
- **VAMP:** Plugins mostly for audio analysis.

### Plugin Scanning and Metadata Reading

Plugin discovery and metadata extraction is centralized in `EffectsProvider`, which works with the framework's `IRegisterAudioPluginsScenario` to scan and register new plugins.

#### Scanning Process (in `EffectsProvider::doScanPlugins`):

1. Invokes `registerAudioPluginsScenario.scanPlugins()` to gather candidate plugin paths.
2. Utilizes the registered set of `IAudioPluginMetaReader` instances to read metadata from plugin files.
3. Filters plugins into trusted "Audacity plugins" (Builtin, Nyquist, Extension) and third-party plugins needing validation.
4. Registers trusted plugins immediately.
5. Optionally performs validation and registers third-party plugins asynchronously or with explicit user confirmation.
6. Removes obsolete plugin paths from internal configuration.
7. Notifies listeners of plugin list changes to refresh UI and internal state.

This approach balances scan performance and stability by separating plug-in loading paths.

### Plugin Unique Identifier Scheme

An effect's unique ID is a composite string formed as:

```
Effect_<Family>_<Vendor>_<Symbol>_<FilePath>
```

This format ensures distinct identification across plugin types and sources.

### Supported Plugin Families Enumeration

These plugin types are grouped and identified under the `EffectFamily` enum, which `EffectsProvider` uses to filter and organize effects:

| Family     | Description                      |
|------------|---------------------------------|
| Builtin    | Audacity internal built-in effects |
| VST3       | Steinberg's VST version 3 plugins |
| LV2        | Linux LV2 plugins (UI and headless) |
| AudioUnit  | macOS Audio Units               |
| Nyquist    | Interpreted Lisp scripts         |
| Extension  | Other extensions                 |

**Sources:** [src/effects/effects_base/internal/effectsprovider.cpp:70-158](), [src/effects/effects_base/internal/effectsutils.cpp:30-136](), [src/effects/effects_base/effectstypes.h:30-50](), [src/effects/effects_base/internal/au3/au3audiopluginmetareader.cpp:1-36]()

## Effect Execution Scenarios

Effects can be executed synchronously (destructive) or managed in real-time (non-destructive).

### Destructive Execution (Apply Effect)

This mode modifies the actual audio data and is implemented by `EffectExecutionScenario::doPerformEffect`.

Execution flow:

- **Input validation:** Confirms effect presence and compatibility with current audio selection. Rejects multi-clip selection if unsupported.
- **Selection handling:** Expands selection to full audio if configured and required by effect type.
- **Time and frequency selection:** Handles frequency-domain effects by checking frequency selection.
- **UI launch:** For effects with a user interface, a modal effect dialog is presented.
- **Effect processing:** Under a transaction scope, the effect applies to the selected audio.
- **Error handling:** Errors during execution display relevant messages.

This process ensures that user actions are validated early and integrates with Audacity's undo system via transactions.

### Realtime Execution

Managed by `RealtimeEffectService`, realtime effects:

- Are applied non-destructively during playback.
- Maintain an effect chain per track.
- Have adjustable parameters through a dedicated realtime effect viewer dialog.
- Support immediate user feedback and control without modifying source data.

**Sources:** [src/effects/effects_base/internal/effectexecutionscenario.cpp:51-180](), [src/effects/effects_base/effectsmodule.cpp:138-149](), [src/effects/effects_base/qml/Audacity/Effects/RealtimeEffectViewerDialog.qml:16-31]()

## Effect Presets

Effect presets are managed by the `EffectPresetsProvider` and coordinated through the `EffectPresetsScenario`. Actions for applying, saving, importing, and exporting presets are routed through `EffectsActionsController`.

Preset states are tracked and exposed via models like `EffectPresetsBarModel` for use in the UI.

**Sources:** [src/effects/effects_base/effectsmodule.cpp:23-26](), [src/effects/effects_base/internal/effectpresetsprovider.cpp:1-70]() (partial), [src/effects/effects_base/internal/effectpresetsscenario.cpp:1-80]() (partial), [src/effects/effects_base/internal/effectsactionscontroller.cpp:120-180]()

## Plugin Manager Dialog

The Plugin Manager dialog is backed by `PluginManagerTableViewModel` which exposes a QML-friendly table model for all detected plugins.

Features:

- Columns for enabled status, name, loading status, vendor, path, and plugin type.
- Multi-criteria filtering (by enabled/disabled, plugin family, effect type, and status).
- Sorting capabilities with persistent ordering.
- Change tracking and deferred application of plugin activation state.
- Rescan triggers to update plugin discovery dynamically.

The table model interacts with the `EffectsProvider` to fetch effect metadata, and applies changes to effect activation through calls to `EffectsProvider::setEffectActivated`.

**Sources:** [src/effects/effects_base/view/pluginmanagertableviewmodel.cpp:1-187](), [src/effects/effects_base/view/pluginmanagertableviewmodel.h:40-140]()

## QML-based Effect Viewers

Audacity provides a unified QML-based architecture for effect UIs, supporting both vendor-native GUIs and auto-generated fallback UIs.

### Viewer Dialog Architecture

- `DestructiveEffectsViewerDialog.qml` handles destructive effect UIs.
- `RealtimeEffectViewerDialog.qml` supports realtime effect parameter adjustment.
- The viewer loads specific UI components based on `ViewerComponentType`:
  - `AudioUnitViewer` handles native macOS Audio Unit interfaces.
  - `VstViewer` for VST plugins.
  - `Lv2Viewer` for LV2 plugins.
  - `BuiltinEffectViewer` for built-in Audacity effects.
  - `GeneratedEffectViewer` generates UI automatically from parameter metadata.

These dialogs are registered in the QML URI scheme within `EffectsModule::resolveImports`.

### Generated UI System

For effects lacking native GUIs or fallback interfaces, Audacity generates user interfaces automatically based on parameter metadata captured in `ParameterInfo` structures.

Parameter metadata includes:

- Type (toggle, dropdown, slider, numeric, readonly, time, file, text).
- Display units and grouping.
- Value ranges (full range and normalized).
- Enum labels and indices for discrete parameters.
- Flags for read-only, logarithmic scaling, integer enforcement, and automation capability.

Value normalization ensures consistent mapping between UI controls and plugin API parameters.

**Sources:** [src/effects/effects_base/effectstypes.h:90-188](), [src/effects/effects_base/internal/effectsutils.cpp:10-130](), [src/effects/effects_base/qml/Audacity/Effects/GeneratedEffectViewer.qml:180-185]()

## Data Flow: Parameter Adjustment

The following sequence diagram illustrates parameter changes initiated by the user through the QML UI and propagated to the underlying plugin processing layer.

```mermaid
sequenceDiagram
    participant User
    participant PC as ParameterControl.qml
    participant VM as GeneratedEffectViewerModel
    participant EPM as EffectParametersListModel
    participant PI as PluginInstance (AU3/VST/AU)

    User->>PC: Interact with control (e.g. move slider)
    PC->>VM: onValueChanged(paramId, value)
    VM->>EPM: SetParameterValue(paramId, value)
    EPM->>PI: SetParameter(id, normalizedValue)
    Note over PI: Audio processing thread detects parameter change asynchronously
```

This flow ensures thread-safe, responsive UI with real-time update of plugin parameters.

**Sources:** [src/effects/effects_base/view/effectparameterslistmodel.cpp:40-70](), [src/effects/effects_base/qml/Audacity/Effects/ParameterControl.qml:140-160]()

---

This documentation summarizes the detailed implementation and data flows of Audacity's effects and plugin system, emphasizing the modular architecture, plugin discovery and scanning process, effect execution modes, preset management, plugin manager UI, and the QML-based effect user interfaces. With support for multiple plugin standards and a flexible UI framework, it allows seamless integration of internal and third-party audio effects.

---

# Page: Playback and Recording

# Playback and Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/au3audio/internal/au3audioengine.cpp
- src/au3audio/internal/au3audioengine.h
- src/au3audio/tests/mocks/audioenginemock.h
- src/au3wrap/internal/au3audiometer.cpp
- src/au3wrap/internal/au3audiometer.h
- src/au3wrap/internal/au3audiometerfactory.cpp
- src/au3wrap/internal/au3audiometerfactory.h
- src/audio/iaudioengine.h
- src/playback/iaudiooutput.h
- src/playback/internal/au3/au3audiooutput.cpp
- src/playback/internal/au3/au3audiooutput.h
- src/playback/internal/au3/au3player.cpp
- src/playback/internal/au3/au3player.h
- src/playback/internal/playbackcontroller.cpp
- src/playback/internal/playbackcontroller.h
- src/playback/internal/playbackuiactions.cpp
- src/playback/iplaybackcontroller.h
- src/playback/iplayer.h
- src/playback/qml/Audacity/Playback/toolbars/PlaybackLevel.qml
- src/playback/tests/mocks/playbackcontrollermock.h
- src/playback/tests/mocks/playermock.h
- src/playback/tests/playbackcontroller_tests.cpp
- src/playback/view/common/metermodel.cpp
- src/playback/view/common/metermodel.h
- src/playback/view/common/playbackstatemodel.cpp
- src/playback/view/common/playbackstatemodel.h
- src/playback/view/panels/playbackmeterpanelmodel.cpp
- src/playback/view/panels/playbackmeterpanelmodel.h
- src/playback/view/toolbars/playbacktoolbarlevelitem.cpp
- src/playback/view/toolbars/playbacktoolbarlevelitem.h
- src/preferences/qml/Audacity/Preferences/PlaybackPreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/recordingpreferencesmodel.cpp
- src/preferences/qml/Audacity/Preferences/recordingpreferencesmodel.h
- src/projectscene/qml/Audacity/ProjectScene/statusbar/SelectionStatus.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml
- src/record/CMakeLists.txt
- src/record/iaudioinput.h
- src/record/internal/au3/au3audioinput.cpp
- src/record/internal/au3/au3audioinput.h
- src/record/internal/au3/au3record.cpp
- src/record/internal/au3/au3record.h
- src/record/internal/recordcommandsregister.cpp
- src/record/internal/recordcommandsregister.h
- src/record/internal/recordcommandsstate.cpp
- src/record/internal/recordcommandsstate.h
- src/record/internal/recordconfiguration.cpp
- src/record/internal/recordconfiguration.h
- src/record/internal/recordcontroller.cpp
- src/record/internal/recordcontroller.h
- src/record/internal/recorduiactions.cpp
- src/record/irecord.h
- src/record/irecordconfiguration.h
- src/record/irecordcontroller.h
- src/record/qml/Audacity/Record/CMakeLists.txt
- src/record/qml/Audacity/Record/internal/RecordLevelPopup.qml
- src/record/qml/Audacity/Record/leadinrecordingindicatormodel.cpp
- src/record/qml/Audacity/Record/leadinrecordingindicatormodel.h
- src/record/qml/Audacity/Record/playbacktoolbarrecordlevelitem.cpp
- src/record/qml/Audacity/Record/playbacktoolbarrecordlevelitem.h
- src/record/qml/Audacity/Record/recordmetermodel.cpp
- src/record/qml/Audacity/Record/recordmetermodel.h
- src/record/recordcommands.h
- src/record/recorderrors.h
- src/record/recordmodule.cpp
- src/record/recordmodule.h
- src/record/tests/CMakeLists.txt
- src/record/tests/au3record_tests.cpp
- src/record/tests/mocks/recordconfigurationmock.h
- src/record/tests/mocks/recordcontrollermock.h
- src/record/tests/mocks/recordmock.h
- src/record/tests/recordcontroller_tests.cpp
- src/uicomponents/qml/Audacity/UiComponents/components/ArrowMenuButton.qml
- src/uicomponents/qml/Audacity/UiComponents/components/BPM.qml
- src/uicomponents/qml/Audacity/UiComponents/components/Timecode.qml
- src/uicomponents/qml/Audacity/UiComponents/components/TimecodeStartEnd.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/DualFocusBorder.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/NumericField.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/NumericView.qml

</details>



The playback and recording subsystems in Audacity provide the interface between the modern Muse Framework-based frontend and the legacy Audacity 3 `AudioIO` engine. This is achieved through a controller-player/recorder architecture where high-level logic resides in the `playback` and `record` modules, while audio stream management and device interaction are handled by the `au3audio` and `au3wrap` layers.

## System Architecture

The architecture follows a delegation pattern with clear separation between UI interaction, control logic, audio processing, and hardware interfacing layers.

### Component Relationship Diagram

**Playback and Recording Architecture**

```mermaid
graph TD
    subgraph "Frontend (Muse Framework)"
        PC["PlaybackController"]
        RC["RecordController"]
        Toolbar["PlaybackToolBar.qml"]
    end

    subgraph "Bridge Layer (au3audio / au3wrap)"
        AP["Au3Player"]
        AR["Au3Record"]
        AE["Au3AudioEngine"]
        AM["Au3AudioInput (Meter)"]
    end

    subgraph "Legacy Backend (au3/)"
        AIO["AudioIO (Legacy Engine)"]
        PAIO["ProjectAudioIO"]
        TrackList["Au3TrackList"]
    end

    PC -- "IPlayer interface" --> AP
    RC -- "IRecord interface" --> AR
    AP -- "Uses IAudioEngine" --> AE
    AR -- "Uses IAudioEngine" --> AE
    AE -- "AudioIO::Get()" --> AIO
    AP --> PAIO
    AR --> PAIO
    AM --> AIO
    Toolbar -- "ActionQuery" --> PC
```

Sources:  
[src/playback/internal/playbackcontroller.h:30-44](),  
[src/playback/internal/au3/au3player.cpp:20-92](),  
[src/record/internal/au3/au3record.cpp:20-35](),  
[src/au3audio/internal/au3audioengine.cpp:10-80]()

---

## Playback Module

The playback functionality is orchestrated by the `PlaybackController` and `Au3Player`, integrating user commands, audio engine control, and UI coordination.

### PlaybackController

The `PlaybackController` implements `IPlaybackController` and manages playback state, user actions, and interactions with playback region and track solo/mute control. It is the primary recipient of playback-related UI commands routed via the Muse Framework's `ActionsDispatcher`.

Key roles of `PlaybackController`:

- **Action Registration and Handling**: Registers a wide set of URI-based playback actions such as play-pause toggling, stopping playback, looping commands, seek operations, and audio device changes [src/playback/internal/playbackcontroller.cpp:76-130]().
- **Playback State Management**: Tracks current playback status (`Running`, `Paused`, `Stopped`) and notifies UI components on changes. It also manages loop region activation and playback repeat modes.
- **Playback Position Updates**: Listens to playback position changes via the `IPlayer` interface and updates relevant UI endpoints [src/playback/internal/playbackcontroller.cpp:120-127]().
- **Audio Configuration Changes**: Provides methods to change audio API (e.g., CoreAudio, WASAPI), playback and recording devices, and input channel counts.
- **Solo and Mute Controls**: Allows muting and soloing of tracks, including bulk mute/unmute commands [src/playback/internal/playbackcontroller.cpp:106-111]().
- **Stream Suspension**: Implements `IAudioStreamSuspender` to safely suspend audio streams during configuration changes.
- **Looping and Selection Synchronization**: Supports toggling loop playback and synchronizes the loop region with the selection if configured.

```mermaid
graph LR
    PC["PlaybackController"]
    DSP["IActionsDispatcher"]
    IPC["IPlayer (Au3Player)"]
    GCTX["GlobalContext"]
    ADMC["AudioDriverController"]
    AE["IAudioEngine (Au3AudioEngine)"]

    DSP --> PC
    PC --> IPC
    PC --> GCTX
    PC --> ADMC
    IPC --> AE
```

Sources:  
[src/playback/internal/playbackcontroller.cpp:76-130](),  
[src/playback/internal/playbackcontroller.h:30-172]()

### Au3Player

`Au3Player` implements the legacy playback interface layered over the Audacity 3 backend. It is responsible for translating playback requests into legacy `AudioIO` stream operations and controls.

Key implementation points:

- **Playback Start**: `play()` prepares legacy transport tracks and playback options by querying the project and `ViewInfo` play region, ensures no conflicting streams exist, and starts the audio engine stream [src/playback/internal/au3/au3player.cpp:83-207]().
- **Timer-Based Playback Position Updates**: Uses a 16ms `QTimer` with precise timing to periodically update playback position in the UI for smooth interaction [src/playback/internal/au3/au3player.cpp:77-81]().
- **Tempo and Loop Region Updates**: Listens for tempo changes and keeps the play region synchronized with the loop region in the project [src/playback/internal/au3/au3player.cpp:58-76]().
- **Busy State**: Provides concurrency state through `isBusy()`, reflecting whether the audio engine is currently processing streams.

```mermaid
graph TD
    AP["Au3Player"]
    AE["AudioEngine (Au3AudioEngine)"]
    PAIO["ProjectAudioIO (Play Region)"]
    QT["QTimer (16ms)"]

    AP -- "Start playback" --> AE
    AE -- "Stream control" --> AudioIO["AudioIO"]
    PAIO --> AE
    QT --> AP
```

Sources:  
[src/playback/internal/au3/au3player.cpp:10-81](),  
[src/playback/internal/au3/au3player.cpp:90-207](),  
[src/playback/internal/au3/au3player.h:25-40]()

### Playback Toolbar

The playback toolbar is implemented in QML located at `src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml`. It binds to playback and record modules, displaying controls such as play, stop, rewind, loop toggles, playback level meters, and time/tempo displays.

- It uses `PlaybackToolBarModel` to adapt available control items [src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml:40-210]().
- Components include playback control buttons, volume meters for playback and recording, timecode displays, and buttons for snapping and project control.
- The toolbar handles layout, spacing, and accessibility features.

Sources:  
[src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml:15-214]()

---

## Recording Module

Recording functionalities are managed primarily by `RecordController` coordinating with `Au3Record` and `Au3AudioInput` for handling recording initiation, track allocation, and audio input metering.

### RecordController

The `RecordController` is the high-level recording state manager implementing `IRecordController`. It provides:

- **Recording Lifecycle Control**: Start, pause, resume, stop recording commands, mapped to UI and actions [src/record/internal/recordcontroller.cpp:20-110]().
- **State Notifications**: Emits notifications for recording state changes and coordinates with playback controller to prevent simultaneous playback and recording [src/record/internal/recordcontroller.cpp:75-90]().
- **New Track Recording**: Supports "record on new track" features, creating tracks per input channel count before starting capture [src/record/internal/recordcontroller.cpp:140-180]().

Sources:  
[src/record/internal/recordcontroller.cpp:20-180](),  
[src/record/internal/recordcontroller.h:25-65]()

### Au3Record

`Au3Record` implements the `IRecord` interface, interfacing directly with legacy `AudioIO` and controlling how input audio data is captured and transferred.

Key functions:

- **Track Selection for Recording**: Uses `ChooseExistingRecordingTracks` to select or allocate appropriate sample tracks matching input channel count and sample rate constraints [src/record/internal/au3/au3record.cpp:70-170]().
- **Starting Recording**: Starts audio streams for recording in the legacy backend using `startStream` on the `AudioEngine` with appropriate options [src/record/internal/au3/au3record.cpp:190-220]().
- **Data Commit via RecordData**: Manages committing recorded data to the project track history, encapsulated in `RecordData` structures which hold captured audio clips and metadata [src/record/internal/au3/au3record.h:56-65]().

Sources:  
[src/record/internal/au3/au3record.cpp:70-220](),  
[src/record/internal/au3/au3record.h:29-65]()

### Au3AudioInput and Metering

`Au3AudioInput` manages audio input signals, including capturing metering data and controlling input monitoring:

- **Input Meter Initialization**: Connected to the legacy `ProjectAudioIO::SetCaptureMeter` to receive audio level updates from hardware input [src/record/internal/au3/au3audioinput.cpp:80-110]().
- **Meter Signal Channels**: Exposes reactive channels `recordSignalChanges()` and `recordTrackSignalChanges()` for UI meters to subscribe to [src/record/internal/au3/au3audioinput.cpp:110-120]().
- **Monitoring Control**: Automatically starts/stops AudioEngine monitoring based on mic metering, input monitoring flags, and playback/recording states to optimize resource usage [src/record/internal/au3/au3audioinput.cpp:140-185]().
- **Volume Management**: Provides getters/setters for input volume mapped to legacy mixer [src/record/internal/au3/au3audioinput.cpp:90-110]().

### Audio Metering Data Flow Diagram

```mermaid
graph LR
    subgraph "Legacy Backend"
        AudioIO["AudioIO"]
    end

    subgraph "Bridge Layer"
        Au3AudioInput["Au3AudioInput"]
        IAudioMeter["IAudioMeter (Legacy)"]
    end

    subgraph "UI Layer"
        MeterPanel["MeterPanel.qml"]
        MeterSignalChannel["recordSignalChanges() Channel"]
    end

    AudioIO -- "Push audio level data" --> IAudioMeter
    IAudioMeter -- "dataChanged() Signal" --> MeterSignalChannel
    MeterSignalChannel --> MeterPanel
    Au3AudioInput -- "Sets capture meter in ProjectAudioIO" --> IAudioMeter
```

Sources:  
[src/record/internal/au3/au3audioinput.cpp:20-85](),  
[src/record/internal/au3/au3audioinput.cpp:110-120](),  
[src/au3wrap/internal/au3audiometer.h:14-28]()

---

## Audio Engine (au3audio)

The `Au3AudioEngine` provides the implementation of `IAudioEngine`, acting as a wrapper over the legacy `AudioIO` singleton.

Responsibilities:

- **Stream Lifecycle**: Implements methods to start, stop, pause, and seek audio streams by forwarding requests to `AudioIO::StartStream`, `StopStream`, and related functions [src/au3audio/internal/au3audioengine.cpp:40-140]().
- **Monitoring**: Controls input monitoring streams, starting and stopping as necessary [src/au3audio/internal/au3audioengine.cpp:170-185]().
- **Volume Controls**: Interfaces with legacy mixer to adjust and query playback and input volumes [src/au3audio/internal/au3audioengine.cpp:186-200]().
- **Realtime Effects**: Supports adding, removing, and replacing realtime effect states in the audio stream for non-destructive effects processing [src/au3audio/internal/au3audioengine.cpp:140-160]().
- **Stream Status Notifications**: Emits notifications on stream stops and busy/active states for reactive UI and control logic.

Sources:  
[src/au3audio/internal/au3audioengine.cpp:40-190](),  
[src/au3audio/internal/au3audioengine.h:10-70](),  
[src/audio/iaudioengine.h:20-95]()

---

## Audio Device Management

Playback and recording device management is orchestrated via the `PlaybackController` which exposes actions for audio API, input, and output device selection.

| Action Query                                 | Controller Function        | Description                        |
|---------------------------------------------|----------------------------|----------------------------------|
| `action://playback/change-api`               | `setAudioApi`              | Change audio host API (WASAPI, CoreAudio, etc.) |
| `action://playback/change-playback-device`  | `setAudioOutputDevice`     | Select output device              |
| `action://playback/change-recording-device` | `setAudioInputDevice`      | Select input device               |
| `rescan-devices`                            | `rescanAudioDevices`       | Rescan audio hardware devices    |

These invoke corresponding functions in `audioDriverController` and `AudioIO` to apply changes asynchronously and manage device states.

Sources:  
[src/playback/internal/playbackcontroller.cpp:28-92](),  
[src/playback/internal/playbackcontroller.h:160-175]()

---

## Loop Playback Logic

Audacity implements a flexible loop playback feature to play defined regions repeatedly during playback.

- The `PlaybackController` manages loop region boundaries, toggling activation, and synchronizing with the UI selection region [src/playback/internal/playbackcontroller.cpp:67-80]().
- When loop region boundaries change, the controller optionally updates the selection if "selection follows loop region" is enabled.
- `Au3Player` updates the legacy engine's loop playback via synchronizing the `ViewInfo::playRegion` values, ensuring consistent looping during audio playback [src/playback/internal/au3/au3player.cpp:60-75]().

Sources:  
[src/playback/internal/playbackcontroller.cpp:75-90](),  
[src/playback/internal/au3/au3player.cpp:60-75]()

---

# Summary

The playback and recording subsystems serve as critical interfaces between the contemporary Audacity Qt/QML frontend and the legacy Audacity 3 audio engine layer. Utilizing controllers (`PlaybackController`, `RecordController`), bridge implementations (`Au3Player`, `Au3Record`), and a wrapped `Au3AudioEngine` driving the legacy `AudioIO`, this layered architecture provides robust audio playback, recording, device management, and metering. The system is reactive, action-driven, and tightly integrated with Muse Framework signals and slots to provide seamless user experience and precise audio control within Audacity.

---

# References to Source Files

- PlaybackController: [src/playback/internal/playbackcontroller.h:30-172](), [src/playback/internal/playbackcontroller.cpp:76-130]()
- Au3Player: [src/playback/internal/au3/au3player.cpp:10-207](), [src/playback/internal/au3/au3player.h:20-40]()
- Playback Toolbar UI: [src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml:15-214]()
- RecordController: [src/record/internal/recordcontroller.cpp:20-180](), [src/record/internal/recordcontroller.h:25-65]()
- Au3Record: [src/record/internal/au3/au3record.cpp:70-220](), [src/record/internal/au3/au3record.h:29-65]()
- Au3AudioInput (Metering): [src/record/internal/au3/au3audioinput.cpp:20-120]()
- Au3AudioEngine: [src/au3audio/internal/au3audioengine.cpp:40-190](), [src/au3audio/internal/au3audioengine.h:10-70]()
- IAudioEngine interface: [src/audio/iaudioengine.h:20-95]()

---

# Page: Project Management and File I/O

# Project Management and File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-xml/XMLTagHandler.h
- src/appshell/internal/sessionsmanager.cpp
- src/appshell/internal/sessionsmanager.h
- src/appshell/qml/Audacity/AppShell/CMakeLists.txt
- src/appshell/qml/Audacity/AppShell/DevTools/DevToolsPage.qml
- src/au3cloud/au3clouderrors.h
- src/au3cloud/iau3audiocomservice.h
- src/au3cloud/internal/au3audiocomservice.cpp
- src/au3cloud/internal/au3audiocomservice.h
- src/au3wrap/iau3project.h
- src/au3wrap/internal/au3project.cpp
- src/au3wrap/internal/au3project.h
- src/au3wrap/internal/projectthumbnail.cpp
- src/au3wrap/internal/projectthumbnail.h
- src/playback/tests/environment.cpp
- src/preferences/CMakeLists.txt
- src/preferences/preferencesmodule.cpp
- src/preferences/preferencesmodule.h
- src/preferences/qml/Audacity/Preferences/CMakeLists.txt
- src/preferences/qml/Audacity/Preferences/ExportPreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/exportpreferencespagemodel.cpp
- src/preferences/qml/Audacity/Preferences/exportpreferencespagemodel.h
- src/preferences/qml/Audacity/Preferences/foreign.h
- src/preferences/qml/Audacity/Preferences/internal/ExportBehaviorSection.qml
- src/preferences/qml/Audacity/Preferences/internal/SaveBehaviorSection.qml
- src/preferences/qml/Audacity/Preferences/preferencesmodel.cpp
- src/project/CMakeLists.txt
- src/project/iaudacityproject.h
- src/project/internal/audacityproject.cpp
- src/project/internal/audacityproject.h
- src/project/internal/iopensaveprojectscenario.h
- src/project/internal/opensaveprojectscenario.cpp
- src/project/internal/opensaveprojectscenario.h
- src/project/internal/projectactionscontroller.cpp
- src/project/internal/projectactionscontroller.h
- src/project/internal/projectautosaver.cpp
- src/project/internal/projectautosaver.h
- src/project/internal/thumbnailcreator.cpp
- src/project/internal/thumbnailcreator.h
- src/project/iprojectautosaver.h
- src/project/iprojectfilescontroller.h
- src/project/ithumbnailcreator.h
- src/project/project.qrc
- src/project/projecterrors.h
- src/project/projectmodule.cpp
- src/project/projectmodule.h
- src/project/qml/Audacity/Project/AskLocationTypeDialog.qml
- src/project/qml/Audacity/Project/ProjectsGridView.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectIndicatorButton.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectThumbnail.qml
- src/project/tests/CMakeLists.txt
- src/project/tests/audacityproject_tests.cpp
- src/project/tests/data/empty.aup4
- src/project/tests/data/legacy_schema.aup4
- src/project/tests/data/test.aup4
- src/project/tests/environment.cpp
- src/project/tests/mocks/audacityprojectmock.h
- src/project/tests/mocks/projectfilescontrollermock.h
- src/project/tests/projectrecovery_tests.cpp
- src/project/tests/realtimeeffectspersistence_tests.cpp
- src/project/tests/testtools.h
- src/project/view/abstractitemmodel.cpp
- src/project/view/abstractitemmodel.h
- src/project/view/projectpropertiesmodel.cpp
- src/project/view/projectpropertiesmodel.h
- src/project/view/recentprojectsmodel.cpp
- src/project/view/thumbnailloader.cpp
- src/project/view/thumbnailloader.h
- src/projectscene/tests/data/test.aup4
- src/projectscene/tests/environment.cpp
- src/record/tests/environment.cpp
- src/stubs/au3cloud/au3audiocomservicestub.cpp
- src/stubs/au3cloud/au3audiocomservicestub.h
- src/stubs/au3cloud/authorizationstub.cpp
- src/stubs/au3cloud/authorizationstub.h
- src/trackedit/tests/data/empty.aup4
- src/trackedit/tests/data/test.aup4
- src/trackedit/tests/environment.cpp

</details>



This page documents the project management infrastructure in Audacity, covering the lifecycle of a project from creation and local SQLite-based persistence to cloud synchronization via AudioCom. It describes the core project classes, file open/save/export workflows, metadata handling, autosave, recent files, and session management.

## Overview

Audacity's project management is realized through a layered design:

- **Audacity4Project**: The primary project class in the modern Audacity 4 frontend architecture. It manages project metadata, path, track editing integration (`trackedit::ITrackeditProject`), and view state (`IProjectViewState`) [src/project/internal/audacityproject.h:45-142]().
- **ProjectActionsController**: Acts as the central orchestrator tying UI actions (e.g. open, save, export) to project logic. It also mediates between local project files and cloud synchronization, routing commands and coordinating project state [src/project/internal/projectactionscontroller.cpp:143-173](), [src/project/internal/projectactionscontroller.h:36-135]().
- **Au3ProjectAccessor**: Bridge to the legacy Audacity 3 (au3) backend. Responsible for managing the SQLite-based persistence via the low-level `ProjectFileIO`, and providing legacy data to the frontend [src/au3wrap/internal/au3project.cpp:90-188]().
- **ProjectFileIO (Legacy Layer)**: Handles SQLite `.aup3`/`.aup4` project files, low-level database transactions, metadata, thumbnails, and autosave data [src/au3wrap/internal/au3project.cpp:58-88]().
- **Au3AudioComService**: Provides AudioCom cloud integration including project upload/download, session synchronization, permissions, and thumbnails [src/au3cloud/internal/au3audiocomservice.cpp:20-197](), [src/au3cloud/internal/au3audiocomservice.h:33-122]().

## Code Entity Space Mapping

### Project Lifecycle and Action Routing
This diagram shows how UI actions propagate through the project management layers:

```mermaid
graph TD
    subgraph "UI Space (Actions)"
        A["ActionCode ('file-save')"] --> B["ProjectActionsController"]
        C["ActionCode ('cloud-file-open')"] --> B
    end

    subgraph "Project Logic (C++)"
        B --> D["Audacity4Project"]
        D --> E["Au3ProjectAccessor (Legacy Bridge)"]
        D --> F["TrackeditProject (Editing Core)"]
    end

    subgraph "Persistence Layer"
        E --> G["ProjectFileIO (SQLite Persistence)"]
        H["Au3AudioComService"] --> I["CloudSyncService (AudioCom API)"]
    end

    B -- "Triggers Cloud Sync" --> H
```

Sources: [src/project/internal/projectactionscontroller.cpp:50-92](), [src/project/internal/audacityproject.h:45-142](), [src/au3wrap/internal/au3project.cpp:90-188](), [src/au3cloud/internal/au3audiocomservice.h:33-123]()

### Project Domain Entity Mapping
Shows relationships between key project-related C++ classes/interfaces:

```mermaid
classDiagram
    class IAudacityProject {
        <<Interface>>
        +save()
        +load()
        +close()
    }
    class Audacity4Project {
        -m_au3Project: IAu3Project
        -m_trackeditProject: ITrackeditProject
        +createNew()
        +doLoad()
    }
    class Au3ProjectAccessor {
        -m_data: Au3ProjectData
        +open()
        +save()
        +load()
    }
    class ProjectFileIO {
        <<Legacy>>
        +OpenProject()
        +LoadProject()
        +SaveProject()
        +ReadThumbnail()
    }

    IAudacityProject <|-- Audacity4Project
    Audacity4Project *-- Au3ProjectAccessor : "wraps"
    Au3ProjectAccessor ..> ProjectFileIO : "calls"
```

Sources: [src/project/iaudacityproject.h:18-30](), [src/project/internal/audacityproject.h:45-142](), [src/au3wrap/internal/au3project.cpp:58-188](), [au3/libraries/au3-project-file-io/ProjectFileIO.h]()

## Project File I/O and SQLite Persistence

Audacity projects are saved in a SQLite-based file format (e.g. `.aup3`). The main persistence logic is handled in the legacy backend (`Au3ProjectAccessor` and `ProjectFileIO`), while the modern `Audacity4Project` acts as the higher-level domain interface.

### Loading Workflow

1. **Start Open**: UI or internal code triggers `ProjectActionsController::openProject` which delegates to `Audacity4Project::load` [src/project/internal/projectactionscontroller.cpp:68-97](), [src/project/internal/audacityproject.cpp:34-181]().
2. **Create Au3Project**: `Audacity4Project` creates an `Au3ProjectAccessor` instance through the injected `IAu3ProjectCreator` [src/project/internal/audacityproject.cpp:19-32]().
3. **Load SQLite DB**: The `Au3ProjectAccessor::load` method calls `ProjectFileIO::LoadProject` which opens a SQLite connection to the project file. It uses `TentativeConnection` to manage transactional operations [src/au3wrap/internal/au3project.cpp:133-188]().
4. **Fix Track Consistency**: Legacy tracks have their consistency fixed for linking and overlapping clips using `LinkConsistencyFix` and `WaveTrackUtilities::RemoveOverlaps` [src/au3wrap/internal/au3project.cpp:170-186]().
5. **Setup Notifications**: The project class sets up notifications to track project changes for UI and autosave triggers [src/project/internal/audacityproject.cpp:183-189]().

### Saving Workflow

- **Save Modes**: Supports Save, Save As, and cloud save variants controlled by enums `SaveMode` and `SaveLocationType` [src/project/internal/projectactionscontroller.cpp:159-164]().
- **Saving Locally**: `ProjectActionsController` calls `Audacity4Project::saveProject` with local file path, which invokes `Au3ProjectAccessor::save` that delegates to `ProjectFileIO::SaveProject` writing SQLite content [src/au3wrap/internal/au3project.cpp:191-192](), [src/project/internal/audacityproject.cpp:116-120]().
- **State Snapshot**: Before saving, the project updates internal "saved state" tracking for undo/redo and revert functionalities [src/au3wrap/internal/au3project.cpp:177-180]().
- **Thumbnail Save**: Project thumbnails (small images representing waveform) are saved/loaded with the project file using `ProjectFileIO::ReadThumbnail` and `saveThumbnail()` [src/au3wrap/internal/au3project.cpp:58-68, 191-192]().

### File Format

- The project file is a SQLite database storing:
  - Tracks, clips, labels, and associated metadata
  - Project-level configuration and settings
  - Embedded thumbnails for UI display
  - Autosave data for recovery
  
Sources: [src/project/internal/projectactionscontroller.cpp](), [src/project/internal/audacityproject.cpp](), [src/au3wrap/internal/au3project.cpp]()

## Cloud Integration (AudioCom)

Cloud project management is handled via the `Au3AudioComService` and its integration with `CloudSyncService`. This facilitates upload/download of projects and synchronization with audio.com service.

### Cloud Sync Data Flow

```mermaid
sequenceDiagram
    participant PC as ProjectActionsController
    participant ACS as Au3AudioComService
    participant CSS as CloudSyncService (au3-cloud)
    participant DB as CloudProjectsDatabase

    PC->>ACS: uploadProject(project, name, saveCallback, mode)
    ACS->>CSS: GetProjects() or upload operations
    CSS->>ACS: Updates and progress callbacks
    ACS->>DB: GetProjectDataForPath()
    ACS-->>PC: ProgressPtr for UI progress updates
```

This flow involves caching, conflict detection, retry logic for interrupted uploads, and snapshot management.

Sources: [src/au3cloud/internal/au3audiocomservice.cpp:60-193](), [src/au3cloud/internal/au3audiocomservice.h:33-123](), [src/project/internal/projectactionscontroller.cpp:75]()

### Cloud Features

- **Upload/Download Projects**: Projects can be uploaded with specified mode (create new, overwrite, update), and downloaded to local paths [src/au3cloud/internal/au3audiocomservice.h:56-69]().
- **Sync Status**: Tracks whether cloud sync is ongoing or completed via `syncingInProgressChanged()` [src/au3cloud/internal/au3audiocomservice.cpp:119-121]().
- **Open from Cloud**: Supports opening projects from cloud with snapshot id to handle versioning and conflicts [src/au3cloud/internal/au3audiocomservice.h:62-66]().
- **Share Audio**: Enables quick sharing of extracted audio tracks to the cloud [src/au3cloud/internal/au3audiocomservice.cpp:73-75]().
- **Thumbnail Notifications**: Emits channels notifying UI when audio file thumbnails are updated [src/au3cloud/internal/au3audiocomservice.h:54-59]().
- **Error Handling**: Robust error messages and conflict dialogs to inform users of sync issues [src/project/internal/opensaveprojectscenario.cpp:36-154]().

Sources: [src/au3cloud/internal/au3audiocomservice.cpp](), [src/au3cloud/internal/au3audiocomservice.h](), [au3/libraries/au3-cloud-audiocom/CloudSyncService.h]()

## Autosave and Recovery

Audacity implements autosave to mitigate data loss upon crashes or unexpected exits.

- **Change Notification**: The legacy `Au3ProjectAccessor` subscribes to `UndoManager` events to detect any project modifications that require saves [src/au3wrap/internal/au3project.cpp:110-124]().
- **Recovery on Load**: When a recovered (crashed) project is loaded, the trackedit project is reloaded to refresh UI and ensure proper state [src/project/internal/audacityproject.cpp:171-178]().
- **Remove Unsaved Data**: Helper function to strip autosave data from project files exists to support cleanup without fully loading projects [src/au3wrap/internal/au3project.cpp:69-88]().
- **Autosave Settings**: Configured via `ProjectConfiguration` (enabled, interval) [src/project/internal/projectconfiguration.cpp:23-25]().

Sources: [src/project/internal/audacityproject.cpp](), [src/au3wrap/internal/au3project.cpp](), [src/project/internal/projectconfiguration.cpp]()

## Project Configuration and Paths

`ProjectConfiguration` manages application-level settings related to projects, like autosave, default directories, and recent files.

### Settings Example

| Setting Key                        | Description                         | Default Value                      |
|----------------------------------|-----------------------------------|----------------------------------|
| `project/paths/myprojects`        | Default folder to save local projects | Platform user data path + "/Projects" |
| `project/autoSaveEnabled`         | Enables/disables autosave          | `true`                           |
| `project/autoSaveIntervalMinutes` | Interval for autosave triggers    | `5` (minutes)                    |
| `project/lastUsedSaveLocationType`| Last used save location (Local/Cloud) | `Undefined`                     |

### Path Resolution

`defaultSavingFilePath` computes a suitable default path for saving new projects, based on project title, newly created status, and configured last saved path [src/project/internal/projectconfiguration.cpp:120-176]().

### Recent Files

`ProjectActionsController` interacts with `IRecentFilesController` to maintain the list of recently opened projects, with UI context menus for quick access and clearing history [src/project/internal/projectactionscontroller.cpp:118-119](), [src/project/internal/projectactionscontroller.h:41-45]().

Sources: [src/project/internal/projectconfiguration.cpp](), [src/project/internal/projectconfiguration.h](), [src/project/internal/projectactionscontroller.cpp]()

---

This completes an overview of Audacity's project management and file I/O architecture, detailing how local persistence, project state, cloud integration, autosave, and file dialogs cohere in the application.

# Summary Diagram: Project Management High-Level Components

```mermaid
graph LR
    subgraph UI Layer
        PAC[ProjectActionsController]
        PAC --> |"calls"| Audacity4P[Audacity4Project]
    end

    subgraph Core Project
        Audacity4P --> Au3Proj[Au3ProjectAccessor (Legacy)]
        Audacity4P --> TrackEdit[TrackeditProject]
    end

    subgraph Persistence
        Au3Proj --> FileIO[ProjectFileIO (SQLite)]
    end

    subgraph Cloud Sync
        PAC --> Au3AudioCom[Au3AudioComService]
        Au3AudioCom --> CloudSync[CloudSyncService]
    end

    PAC -- "manages UI actions" --> RecentFiles[IRecentFilesController]
```

Sources: [src/project/internal/projectactionscontroller.cpp](), [src/project/internal/audacityproject.h](), [src/au3wrap/internal/au3project.cpp](), [src/au3cloud/internal/au3audiocomservice.cpp](), [src/project/internal/projectconfiguration.cpp]()

---

# Additional Notes

- The `OpenSaveProjectScenario` class encapsulates interactive workflows for asking user save location and handling cloud save dialogs including conflict resolution [src/project/internal/opensaveprojectscenario.cpp:110-154]().

- The project UI (QML) includes components like `ProjectsGridView.qml` and `ProjectGridItem.qml` which display project thumbnails loaded from the `ProjectFileIO` stored thumbnails [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml](). This integrates tightly with metadata saved in the project file.

- Autosaving runs in the background with configurable intervals and triggers on project change notifications.

- The legacy project persistence layer supports eventual migration, exposing foundational project data via `Au3ProjectAccessor` but interfacing cleanly through the `IAudacityProject` interface abstraction.

---

# References

- `Audacity4Project`: [src/project/internal/audacityproject.h:45-142](), [src/project/internal/audacityproject.cpp:19-181]()
- `ProjectActionsController`: [src/project/internal/projectactionscontroller.h:36-135](), [src/project/internal/projectactionscontroller.cpp:140-173]()
- `Au3ProjectAccessor` and `ProjectFileIO`: [src/au3wrap/internal/au3project.cpp:58-188]()
- `Au3AudioComService` and Cloud Sync: [src/au3cloud/internal/au3audiocomservice.cpp:20-197](), [src/au3cloud/internal/au3audiocomservice.h:33-123]()
- `OpenSaveProjectScenario`: [src/project/internal/opensaveprojectscenario.cpp:110-154]()
- `ProjectConfiguration`: [src/project/internal/projectconfiguration.cpp:15-26, 120-176](), [src/project/internal/projectconfiguration.h]()
- `Project Grid UI`: [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml]()

This page is a LEAF documentation point focusing exclusively on project management and file I/O in Audacity 4.

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- au3/libraries/au3-basic-ui/CMakeLists.txt
- au3/libraries/au3-cloud-audiocom/CMakeLists.txt
- au3/libraries/au3-components/CMakeLists.txt
- au3/libraries/au3-dynamic-range-processor/CMakeLists.txt
- au3/libraries/au3-file-formats/CMakeLists.txt
- au3/libraries/au3-file-formats/GetAcidizerTags.cpp
- au3/libraries/au3-file-formats/GetAcidizerTags.h
- au3/libraries/au3-import-export/CMakeLists.txt
- au3/libraries/au3-import-export/tests/GetAcidizerTagsTests.cpp
- au3/libraries/au3-math/CMakeLists.txt
- au3/libraries/au3-network-manager/CMakeLists.txt
- au3/libraries/au3-project-file-io/CMakeLists.txt
- au3/libraries/au3-sentry-reporting/CMakeLists.txt
- au3/libraries/au3-snapping/CMakeLists.txt
- au3/libraries/au3-string-utils/CMakeLists.txt
- au3/libraries/au3-theme/CMakeLists.txt
- au3/libraries/au3-utility/CMakeLists.txt
- au3/libraries/au3-uuid/CMakeLists.txt
- au3/modules/import-export/RegisterImportPlugins.cpp
- au3/modules/import-export/mod-ffmpeg/ImportFFmpeg.cpp
- au3/modules/import-export/mod-flac/ImportFLAC.cpp
- au3/modules/import-export/mod-flac/ImportFLAC.h
- au3/modules/import-export/mod-mpg123/ImportMP3_MPG123.cpp
- au3/modules/import-export/mod-mpg123/ImportMP3_MPG123.h
- au3/modules/import-export/mod-ogg/ImportOGG.cpp
- au3/modules/import-export/mod-ogg/ImportOGG.h
- au3/modules/import-export/mod-opus/ImportOpus.cpp
- au3/modules/import-export/mod-opus/ImportOpus.h
- au3/modules/import-export/mod-pcm/ImportPCM.cpp
- au3/modules/import-export/mod-pcm/ImportPCM.h
- au3/modules/import-export/mod-wavpack/ImportWavPack.cpp
- au3/modules/import-export/mod-wavpack/ImportWavPack.h
- src/importexport/export/CMakeLists.txt
- src/importexport/export/exporter.qrc
- src/importexport/export/exportutils.cpp
- src/importexport/export/exportutils.h
- src/importexport/export/iexportconfiguration.h
- src/importexport/export/iexporter.h
- src/importexport/export/internal/au3/au3exporter.cpp
- src/importexport/export/internal/au3/au3exporter.h
- src/importexport/export/internal/exportconfiguration.cpp
- src/importexport/export/internal/exportconfiguration.h
- src/importexport/export/qml/Export/ExportDialog.qml
- src/importexport/export/qml/Export/MetadataDialog.qml
- src/importexport/export/qml/Export/internal/MetadataControlPanel.qml
- src/importexport/export/tests/exportutils_tests.cpp
- src/importexport/export/view/exportpreferencesmodel.cpp
- src/importexport/export/view/exportpreferencesmodel.h
- src/importexport/export/view/metadatamodel.cpp
- src/importexport/export/view/metadatamodel.h
- src/importexport/import/CMakeLists.txt
- src/importexport/import/iimporter.h
- src/importexport/import/importermodule.cpp
- src/importexport/import/importermodule.h
- src/importexport/import/internal/au3/au3importer.cpp
- src/importexport/import/internal/au3/au3importer.h
- src/project/imetadata.h
- src/project/internal/au3/au3metadata.cpp
- src/project/internal/au3/au3metadata.h
- src/project/types/projectmeta.h
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ImportDropArea.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/pitchandspeed/PitchAndSpeedChangeDialog.qml
- src/projectscene/view/tracksitemsview/dropcontroller.cpp
- src/projectscene/view/tracksitemsview/dropcontroller.h

</details>



The `importexport` module manages the ingestion and generation of audio and metadata files within Audacity 4. It acts as a bridge connecting Audacity's internal project structures and a wide variety of external audio file formats using a flexible plugin architecture. Supported audio formats include PCM, MP3, FLAC, OGG, Opus, WavPack, and FFmpeg-based formats, enabling extensive import/export capabilities.

This page covers the detailed implementation aspects of audio export (via `Au3Exporter`, export dialogs, export preferences, and metadata dialogs), audio import (using `Au3Importer`, drop controllers, and tempo detection), label import/export, and the modular import/export plugin system in the legacy `au3` codebase.

---

## Export System Architecture

The export system is primarily implemented by the `Au3Exporter` class which fulfills the `IExporter` interface contract. It integrates export preferences, format-specific plugins, metadata embedding, and provides UI feedback through progress delegates.

### Key Classes and Interfaces 

| Class / Interface                 | Role                                                                | File                                  |
|---------------------------------|--------------------------------------------------------------------|-------------------------------------|
| `IExporter`                      | Interface defining export operations and format querying           | [src/importexport/export/iexporter.h:21-69]() |
| `Au3Exporter`                   | Concrete implementation bridging to Audacity 3 backend export logic| [src/importexport/export/internal/au3/au3exporter.h:19-93]() , [src/importexport/export/internal/au3/au3exporter.cpp:1-217]() |
| `ExportConfiguration`            | Persistent export settings management via `muse::Settings`          | [src/importexport/export/internal/exportconfiguration.cpp:4-127]() |
| `ExportPreferencesModel`         | QML-exposed model managing export UI state and user preferences    | [src/importexport/export/view/exportpreferencesmodel.cpp:1-218]() , [src/importexport/export/view/exportpreferencesmodel.h:1-158]() |
| `ExportPluginRegistry`           | Registry maintaining available export format plugins               | [src/importexport/export/internal/au3/au3exporter.cpp:34-44]() |
| `ExportProcessorDelegate`        | Interface for export progress and cancellation callbacks           | [src/importexport/export/internal/au3/au3exporter.cpp:88-159]() |

### Export Process Data Flow

```mermaid
graph TD
    UI["ExportDialog.qml"] --> PREF_MODEL["ExportPreferencesModel"]
    PREF_MODEL --> CONFIG["ExportConfiguration"]
    PREF_MODEL --> EXPORTER["Au3Exporter"]

    subgraph "Export Execution"
        EXPORTER --> REGISTRY["ExportPluginRegistry"]
        EXPORTER --> PLUGIN["ExportPlugin"]
        EXPORTER --> DELEGATE["DialogExportProgressDelegate"]
        PLUGIN --> FS["File System"]
    end

    PREF_MODEL -- "Calls exportData()" --> EXPORTER
```

This flow highlights that user actions in the `ExportDialog.qml` manipulate the `ExportPreferencesModel`, which queries and updates export configuration state before directing the `Au3Exporter` to perform the export, coordinating plugins and progress reporting.

### Export Preferences and Configuration

- `ExportPreferencesModel` presents UI bindings such as current export process, format, sample rates, and channel options.
- Sample rates supported by default range from 8kHz to 384kHz, managed and updated dynamically per format selection.
- File naming conventions for separate file export are supported, including number prefixing and label-based naming.
- Preferences also handle trimming blank spaces and selective export processes (e.g., entire project, selection, loop region, track-wise export, label-wise export).
- The export configuration persists all preferences via the `muse::Settings` framework, reacting to changes and notifying the UI accordingly.

---

## Audio Import System

Audacity's import system revolves around the `Au3Importer` class that interacts with multiple registered `ImportPlugin` modules for diverse file support. The import subsystem consists of legacy file support, plugin-based extension detection, and tempo detection post-import.

### Import Workflow

```mermaid
graph TD
    Au3Importer["Au3Importer::import(filePath)"] --> Plugins["Importer::sImportPluginList()"]
    Plugins --> Plugin["ImportPlugin (e.g. FLACImportPlugin)"]
    Plugin --> Handle["ImportFileHandle"]
    Handle --> Progress["ImportProgressListener"]
    Handle --> Tracks["WaveTrack::AppendBuffer"]
```

- The `Au3Importer::import()` method iterates over import plugins to find compatibility with the file via extension matching.
- Upon a successful plugin opening, audio data is streamed into new tracks within the project.
- UI feedback is provided progressively via `ImportProgress`, allowing cancellation by the user during import.
- Tempo detection is performed after import on the newly added tracks, adjusting pitch and timing as needed.

### Drop Controller Integration

- The module integrates with the project scene's drag-and-drop system (`dropcontroller.cpp`), allowing drag-drop imports via the UI.
- This enables seamless import initiation from user file drag & drop gestures.

### Supported Import Plugins

Format-specific import plugins live in the `au3-import-export-modules` and include:

| Format  | Plugin/Module              |
|---------|---------------------------|
| PCM     | `PCMImportPlugin`         |
| MP3     | `MP3ImportPlugin` (mpg123)|
| FLAC    | `FLACImportPlugin`        |
| OGG     | `OGGImportPlugin`         |
| Opus    | `OpusImportPlugin`        |
| WavPack | `WavPackImportPlugin`     |
| FFmpeg  | `FFmpegImportPlugin`      |

The plugins provide open, read, and decoding capabilities per format. FFmpeg extends Audacity's supported import formats significantly.

---

## Label Import and Export

Audacity supports importing and exporting label tracks representing regions, markers, or annotations associated with audio data. The importexport system recognizes label files based on extensions and delegates work to dedicated label importers:

- `Au3Importer` checks label extensions in the import path and calls `ILabelsImporter::importData()` accordingly.
- Label export capabilities (such as exporting labeled regions to separate audio files or subtitle files) are planned but currently unimplemented in the export process mapping.

---

## Metadata Management

Metadata embedding and editing for audio export are handled by the `MetadataModel` along with QML dialogs.

### Metadata Data Flow

```mermaid
graph LR
    UI["MetadataDialog.qml"] <--> MODEL["MetadataModel"]
    MODEL <--> TAGS["au3-tags::Tags"]
    TAGS <--> PROJECT["Au3Project"]
    MODEL --> PROJ_META["ProjectMeta (au4)"]
```

- The metadata dialog interacts with the `MetadataModel` which abstracts Audacity project metadata.
- Underlying metadata storage uses the `au3-tags` library enabling editing of tags like Title, Artist, Album, Track Number, Year, and Comments.
- Metadata is loaded from and saved to the project, and written to exported files if the format supports it.

---

## FFmpeg Integration

FFmpeg is integrated both for import and export:

- Export: Complex options for bit rate, codec, profile, and more are exposed via `CustomFFmpegPreferencesModel` used in the export dialog.
- Import: `FFmpegImportPlugin` supports reading numerous audio/video container formats beyond native plugin capabilities.
- Export configuration maintains FFmpeg-specific settings as persistent keys managed through `ExportConfiguration`.

---

## Detailed Implementation Highlights

### Export Plugin Lookup and Execution (`Au3Exporter`)

- The `Au3Exporter` initializes the export plugin registry and selects a format plugin based on the requested format name.
- Configured export parameters are loaded from UI or saved editor values.
- Track/channel selection and mixing rules are computed, including masking channels based on solo/mute/selection.
- Export progress is reported using `DialogExportProgressDelegate`, which implements cancellation and UI updates.
- Separate file export preparation and execution is supported, generating filenames consistent with user preferences.

### Import Progress (`ImportProgress`)

- Implements `ImportProgressListener`.
- Displays modal progress dialog on import start.
- Allows cancel/stop requests by user, propagating those to the file handle causing import interruption.

### Export Preferences Model Logic

- Maps export process types (full project, selected audio, loop region, separate files by tracks or labels).
- Maintains sample rate lists and validates chosen sample rate compatibility.
- Provides signal/slot notification for QML bindings.
- Manages file naming, directory paths, and export formats.

---

## Natural Language to Code Entity Mapping Diagrams

### Export System Mapping

```mermaid
graph TD
    "QML Export Dialog" --> "ExportPreferencesModel (C++ src/importexport/export/view/exportpreferencesmodel.cpp)"
    "ExportPreferencesModel" --> "ExportConfiguration (src/importexport/export/internal/exportconfiguration.cpp)"
    "ExportPreferencesModel" --> "Au3Exporter (src/importexport/export/internal/au3/au3exporter.{h,cpp})"
    "Au3Exporter" --> "ExportPluginRegistry (src/au3/libraries/au3-import-export/ExportPluginRegistry.cpp)"
    "Au3Exporter" --> "ExportPlugin (au3-import-export)"
```

### Import System Mapping

```mermaid
graph TD
    "Au3Importer::import()" --> "ImportPlugin List (Importer::sImportPluginList())"
    "ImportPlugin" --> "ImportFileHandle (au3-import-export)"
    "ImportFileHandle" --> "Audio Tracks (au3-wave-track)"
    "ImportProgressListener (Au3Importer.cpp)" --> "ImportFileHandle Progress Updates"
```

---

## Source References

- Export components:
  - [src/importexport/export/internal/au3/au3exporter.cpp:1-217]()
  - [src/importexport/export/internal/au3/au3exporter.h:1-93]()
  - [src/importexport/export/view/exportpreferencesmodel.cpp:1-218]()
  - [src/importexport/export/view/exportpreferencesmodel.h:1-158]()
  - [src/importexport/export/internal/exportconfiguration.cpp:1-127]()
  - [src/importexport/export/iexporter.h:21-69]()
  - [src/importexport/export/qml/Export/ExportDialog.qml:1-217]()
  - [src/importexport/export/view/metadatamodel.h:22-74]()
  - [src/importexport/export/qml/Export/MetadataDialog.qml:1-38]()

- Import components:
  - [src/importexport/import/internal/au3/au3importer.cpp:1-198]()
  - [src/projectscene/view/tracksitemsview/dropcontroller.cpp:10-70]()
  - [au3/modules/import-export/RegisterImportPlugins.cpp:10-25]()
  - [au3/modules/import-export/mod-flac/ImportFLAC.cpp:120-183]()
  - [src/importexport/import/iimporter.h:1-23]()

- Utilities:
  - [src/importexport/export/exportutils.cpp:1-159]()

---

This page documents the comprehensive implementation details of Audacity’s import and export subsystem, connecting UI elements, configuration management, and legacy backend plugins through modern interfaces and wrappers.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/appshell/CMakeLists.txt
- src/appshell/appshellmodule.cpp
- src/appshell/appshellmodule.h
- src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml
- src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp
- src/appshell/qml/Audacity/AppShell/welcomedialogmodel.h
- src/appshell/resources/welcomedialog/AudioDotCom_Dark.png
- src/appshell/resources/welcomedialog/AudioDotCom_Light.png
- src/appshell/resources/welcomedialog/YT_Release_Video_Thumb_v1.png
- src/au3cloud/internal/cloudurlhandler.cpp
- src/au3cloud/internal/cloudurlhandler.h
- src/preferences/qml/Audacity/Preferences/PreferencesPage.qml
- src/project/view/projectspagemodel.cpp
- src/projectscene/CMakeLists.txt
- src/projectscene/projectscene.qrc
- src/projectscene/projectscenemodule.cpp
- src/projectscene/qml/Audacity/ProjectScene/qmldir
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml
- src/uicomponents/CMakeLists.txt
- src/uicomponents/uicomponentsmodule.cpp

</details>



Audacity's user interface is implemented using a modern **Qt/QML** framework, which provides a flexible and high-performance foundation for cross-platform UI development. The codebase leverages the **Muse Framework** for features including dependency injection, action dispatching, and QML UI infrastructure, enabling a clear separation between UI logic in C++ and presentation layers in QML.

The UI architecture cleanly separates concerns into distinct modules that encapsulate cohesive UI areas. This modular approach facilitates independent development, testing, and reuse of UI components throughout the application.

## UI Architecture Overview

The user interface follows a **Model-View-ViewModel (MVVM)** pattern:

- **QML files** define declarative visual layouts, interactive elements, and animations.
- **C++ classes**, typically suffixed with *Model* or *Controller*, encapsulate state management, application logic, and synchronize between the UI and backend.
- The **Muse Framework's IOC container** resolves dependencies and registers UI types with the QML engine via `qmlRegisterType` or `qmlRegisterUncreatableType`.

### Core UI Modules

| Module            | Purpose                                                                                             |
|-------------------|---------------------------------------------------------------------------------------------------|
| `projectscene`    | The primary editing workspace. Manages timeline, tracks, clip and label items, custom cursors, playback cursor, and interaction [src/projectscene/CMakeLists.txt:5-10]() |
| `appshell`       | Top-level application shell managing main window, menus, startup and session scenarios, dialog navigation, and global app state [src/appshell/appshellmodule.cpp:20-160]() |
| `preferences`    | Manages user settings dialogs, preference pages, audio API configuration, and persistence [Not shown in current files] |
| `spectrogram`    | Provides spectrogram rendering, spectral navigation, channel rulers, and frequency selection [Not shown in current files] |
| `uicomponents`   | Library of reusable QML components (knobs, tooltips, grid plots, volume meters) and theming support [src/uicomponents/CMakeLists.txt:1-22]() |

### Registration of UI Types

In the `projectscene` module, numerous C++ view-model and logic classes are registered for use inside QML:

| C++ Class                   | QML Name                  | Description                                                 |
|-----------------------------|---------------------------|-------------------------------------------------------------|
| `TracksViewStateModel`       | `TracksViewStateModel`    | Manages global track view state such as offsets, padding [src/projectscene/projectscenemodule.cpp:143-145]()|
| `TrackViewStateModel`        | `TrackViewStateModel`     | Per-track visual state such as height, collapse status [src/projectscene/projectscenemodule.cpp:145-147]()      |
| `CustomCursor`               | `CustomCursor`            | Provides custom mouse cursor functionality for editing [src/projectscene/projectscenemodule.cpp:146-150]()       |
| `ProjectToolBarModel`        | `ProjectToolBarModel`     | Logic behind the main project toolbar UI [src/projectscene/projectscenemodule.cpp:153-154]()                     |
| `UndoRedoToolBarModel`       | `UndoRedoToolBarModel`    | Undo/redo toolbar behavior                                  |
| `WorkspacesToolBarModel`     | `WorkspacesToolBarModel`  | Workspace management toolbar                                |
| `AudioSetupContextMenuModel` | `AudioSetupContextMenuModel`| Audio setup context menus                                   |
| `PanelTracksListModel`       | `PanelTracksListModel`    | Provides list model for track headers panel                 |
| `TrackRulerModel`            | `TrackRulerModel`         | Manages vertical rulers (amplitude, dB) displayed beside tracks |
| `TracksItemsView`            | QML component             | Main canvas for clip and label rendering [src/projectscene/qml/Audacity/ProjectScene/qmldir]()                   |

These registrations enable QML to directly instantiate and bind UI components to the underlying data and logic.

Sources: [src/projectscene/projectscenemodule.cpp:130-156](), [src/projectscene/CMakeLists.txt:5-50]()

---

## Major UI Subsystems

### Project Scene and Track View

The **Project Scene** is the primary editing environment, where audio tracks, clips, and labels are visually arranged and manipulated on a timeline. It integrates multiple layers and controllers:

- **`TracksItemsView`**: The main area displaying audio clips and labels with waveform rendering, selection, and custom cursors.
- **`TrackClipsContainer`** and **`TrackLabelsContainer`**: Manage clip and label QML components within tracks.
- **Vertical rulers** show track amplitude and spectrogram scales and synchronize with scroll and focus.
- **Playback cursor** and **play region** overlays are controlled here.
- **Label editor dialogs** and context menu models provide user interaction overlays.
- **SelectionViewController** handles item selection and multi-clip operations.
- Synchronization of track heights and collapsible track views occur via `TrackViewStateModel`.

This subsystem is defined primarily within the `projectscene` module and its QML subcomponents. It also includes the toolbar models and action controllers for editing UI.

For comprehensive details, see the child page: [Project Scene and Track View](#4.1).

Example QML snippet (VerticalRulersPanel.qml) showing use of per-track state and waveform ruler loader:

```qml
TracksListView {
    id: verticalRulersListView
    model: root.model
    delegate: Loader {
        width: root.width
        height: trackViewState.trackHeight
        sourceComponent: model.trackType !== TrackType.LABEL ? waveComp : emptyComp
    }
}
```

Sources: [src/projectscene/projectscene.qrc:1-84](), [src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml:40-215](), [src/projectscene/projectscenemodule.cpp:30-90]()

---

### App Shell and Navigation

The **App Shell** module manages the top-level application window, menu model, and core navigation flow:

- Implements the main `AppWindow` QML structure.
- Controls the startup scenario: deciding whether to open a new project, restore a saved session, or show the welcome dialog.
- Manages dialogs including the welcome dialog, about dialog, and first-launch setup wizard.
- Orchestrates session management, home page, and toolbars.
- Registers interactive URIs to QML components for navigation (e.g., about dialog, welcome dialog).

The startup logic is encapsulated in the `StartupScenario` class, while user interface actions are routed through `ApplicationActionController`.

For details, see the child page: [App Shell and Navigation](#4.2).

The **WelcomeDialog** is implemented as a QML dialog backed by a `WelcomeDialogModel` C++ class that supplies dynamic content and action bindings based on the current UI theme.

Sources: [src/appshell/appshellmodule.cpp:20-160](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml:1-235](), [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp:20-215]()

---

### Preferences System

Audacity's preferences system is a modular QML dialog structured into multiple pages (General, Audio, Playback, Recording, etc.). Preference pages have corresponding C++ models which coordinate with the underlying settings framework to:

- Persist user choices between sessions.
- Apply configuration changes live.
- Support different audio API configuration options.

For details, see the child page: [Preferences System](#4.3).  
(Specific files not provided in current set.)

---

### Spectrogram View

The **Spectrogram View** module offers a spectral visual representation of audio data:

- Provides spectral display of audio clips alongside waveforms.
- Includes rulers and channel selectors for frequency axis manipulation.
- Implements efficient painter pipeline and caching (SpectrumCache) for performant visualization.
- Integrates with the main tracks items view for seamless user interactions.

For details, see the child page: [Spectrogram View](#4.4).  
(Specific files not provided in current set.)

---

### UI Components and Theming

The **UI Components** module (`uicomponents`) is a reusable QML library providing UI elements such as:

- Timecode displays.
- Grid plots.
- Marquee selection rectangles.
- Value tooltips.
- Volume pressure meters.
- Themed sliders and knobs.

Audacity’s theme system supports Light, Dark, High Contrast, and Classic themes via configuration files (e.g., light.cfg, dark.cfg).

The MeterPanel facilitates real-time audio level visualization using these components.

For details, see the child page: [UI Components and Theming](#4.5).

Sources: [src/uicomponents/CMakeLists.txt:1-22](), [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml:1-35]().

---

## Code Entity Map: User Interface Modules

This diagram maps the major UI modules and some key classes/components to their respective logical layers and URI/QML connection points.

```mermaid
graph LR
    subgraph Project Scene Module [C++ ProjectSceneModule]
        PS_Mod["ProjectSceneModule\n[src/projectscene/projectscenemodule.cpp]"]
        TM["TracksViewStateModel\n(QML Registered)"]
        TVM["TrackViewStateModel\n(QML Registered)"]
        PTM["ProjectToolBarModel\n(QML Registered)"]
        CCM["CustomCursor\n(QML Registered)"]
    end
    subgraph Project Scene QML
        TIV["TracksItemsView.qml"]
        VRP["VerticalRulersPanel.qml"]
        PTB["ProjectToolBar.qml"]
        LEd["LabelEditorDialog.qml"]
    end
    subgraph App Shell Module [C++ AppShellModule]
        AS_Mod["AppShellModule\n[src/appshell/appshellmodule.cpp]"]
        AS_AC["ApplicationActionController"]
        SS["StartupScenario"]
        SM["SessionsManager"]
        WDM["WelcomeDialogModel"]
    end
    subgraph App Shell QML
        AW["AppWindow.qml"]
        WD["WelcomeDialog.qml"]
        AD["AboutDialog.qml"]
        FSU["FirstLaunchSetupDialog.qml"]
    end
    subgraph UI Components Module
        UIComp_Mod["uicomponentsmodule.cpp"]
        Knob["KnobControl.qml"]
        Tooltip["ValueTooltip.qml"]
        VPM["VolumePressureMeter.qml"]
    end

    %% Relationships
    PS_Mod -->|registers QML Types| TM & TVM & PTM & CCM
    PS_Mod -->|provides data| TIV & VRP & PTB & LEd
    AS_Mod -->|manages| AS_AC & SS & SM
    AS_Mod -->|registers| WDM
    AS_Mod -->|exposes dialogs| AW & WD & AD & FSU
    UIComp_Mod -->|provides| Knob & Tooltip & VPM

    WD -->|uses| WDM

    TIV -.-> TM
    TIV -.-> TVM
    VRP -.-> TM
    PTB -.-> PTM
    Knob -.-> UIComp_Mod
```

Sources:  
[src/projectscene/projectscenemodule.cpp:1-160](), [src/appshell/appshellmodule.cpp:20-160](),  
[src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml:1-235](), [src/projectscene/qml/Audacity/ProjectScene/qmldir:1-23]()  

---

## Navigational and Action Flow in UI Startup

Below sequence outlines the flow of application startup and user action dispatching in the UI framework:

```mermaid
sequenceDiagram
    participant Main as main.cpp
    participant GuiApp
    participant CmdParser as CommandLineParser
    participant Start as StartupScenario
    participant Interactive as muse::IInteractive
    participant Dispatcher as muse::actions::IActionsDispatcher

    Main->>CmdParser: parseCommandLine(argc, argv)
    Main->>GuiApp: createGuiAppFromOptions()
    GuiApp->>Start: performStartupScenario(ctxId)
    Start->>Start: determineStartupMode()
    Start->>Interactive: openInitialUri("audacity://home" or project)
    Note over Start, Dispatcher: User triggers UI action (e.g., file-new)
    Start->>Dispatcher: dispatchAction("file-new")
```

This architecture allows smooth navigation and command handling through URI routing and the Muse framework’s centralized action dispatcher.

Sources: [src/app/main.cpp:191-198](), [src/appshell/internal/startupscenario.cpp:126-161](), [src/appshell/internal/startupscenario.cpp:200-230]()  

---

## Summary of Key UI Files

| File Path                                   | Description                                                    |
|---------------------------------------------|----------------------------------------------------------------|
| `src/projectscene/projectscenemodule.cpp`  | Entry point of projectscene module: registers exports, UI types [src/projectscene/projectscenemodule.cpp:1-160]() |
| `src/projectscene/projectscene.qrc`         | Qt resource file listing all QML and images for projectscene  |
| `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml` | QML component for vertical rulers panel with track syncing    |
| `src/appshell/appshellmodule.cpp`            | Manages the App Shell including menus, dialogs, and startup   |
| `src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml`             | Welcome screen UI with a list of introductory content          |
| `src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp`        | Model providing data and actions for welcome dialog            |
| `src/uicomponents/uicomponentsmodule.cpp`    | UI components module providing reusable QML controls           |

Sources: [src/projectscene/projectscenemodule.cpp:1-160](), [src/projectscene/projectscene.qrc:1-84](), [src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml:1-215](),  
[src/appshell/appshellmodule.cpp:20-160](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml:1-235](), [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp:20-215](), [src/uicomponents/CMakeLists.txt:1-22]()

---

For detailed technical breakdowns and UI implementation specifics, see the following child pages:

- [Project Scene and Track View](#4.1)
- [App Shell and Navigation](#4.2)
- [Preferences System](#4.3)
- [Spectrogram View](#4.4)
- [UI Components and Theming](#4.5)

---

# Page: Project Scene and Track View

# Project Scene and Track View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/playback/qml/Audacity/Playback/components/VerticalVolumeSlider.qml
- src/playback/qml/Audacity/Playback/components/VolumeSlider.qml
- src/playback/qml/Audacity/Playback/panels/PlaybackMeterPanel.qml
- src/playback/qml/Audacity/Playback/toolbars/PlaybackMeterCustomisePopup.qml
- src/playback/view/common/playbackmetermodel.cpp
- src/projectscene/internal/projectsceneactionscontroller.cpp
- src/projectscene/internal/projectsceneactionscontroller.h
- src/projectscene/internal/projectsceneconfiguration.cpp
- src/projectscene/internal/projectsceneconfiguration.h
- src/projectscene/internal/projectsceneuiactions.cpp
- src/projectscene/internal/projectviewstate.cpp
- src/projectscene/internal/projectviewstate.h
- src/projectscene/iprojectsceneconfiguration.h
- src/projectscene/iprojectviewstate.h
- src/projectscene/qml/Audacity/ProjectScene/common/TracksListView.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/WorkspacesToolBar.qml
- src/projectscene/qml/Audacity/ProjectScene/trackruler/TrackRulerCustomizePopup.qml
- src/projectscene/qml/Audacity/ProjectScene/trackruler/WaveformRuler.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ClipHandles.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ClipItem.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ItemsSelection.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/LabelEar.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/LabelHeader.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/LabelItem.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/LabelStalk.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackClipsContainer.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackItemsContainer.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackLabelsContainer.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TracksItemsView.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/labeleditor/AddNewLabelTrackDialog.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/labeleditor/LabelEditorDialog.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/labeleditor/LabelEditorLabelsTableView.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/labeleditor/LabelEditorTopPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumeSlider.qml
- src/projectscene/tests/CMakeLists.txt
- src/projectscene/tests/mocks/projectsceneconfigurationmock.h
- src/projectscene/tests/playcursorcontroller_tests.cpp
- src/projectscene/tests/snaptestaccess.h
- src/projectscene/types/projectscenetypes.h
- src/projectscene/view/common/customcursor.cpp
- src/projectscene/view/common/customcursor.h
- src/projectscene/view/common/tracksviewstatemodel.cpp
- src/projectscene/view/common/tracksviewstatemodel.h
- src/projectscene/view/playcursor/playcursorcontroller.cpp
- src/projectscene/view/playcursor/playcursorcontroller.h
- src/projectscene/view/playcursor/playpositionactioncontroller.cpp
- src/projectscene/view/timeline/playregioncontroller.cpp
- src/projectscene/view/timeline/playregioncontroller.h
- src/projectscene/view/timeline/playregionmodel.cpp
- src/projectscene/view/timeline/playregionmodel.h
- src/projectscene/view/timeline/timelinecontext.cpp
- src/projectscene/view/timeline/timelinecontext.h
- src/projectscene/view/timeline/timelinecontextmenumodel.cpp
- src/projectscene/view/toolbars/playbacktoolbarcustomisemodel.cpp
- src/projectscene/view/toolbars/playbacktoolbarmodel.cpp
- src/projectscene/view/toolbars/workspacestoolbarmodel.h
- src/projectscene/view/trackruler/dblinearbaseruler.cpp
- src/projectscene/view/trackruler/dblinearbaseruler.h
- src/projectscene/view/trackruler/dblinearmonoruler.cpp
- src/projectscene/view/trackruler/dblinearmonoruler.h
- src/projectscene/view/trackruler/dblinearstereoruler.cpp
- src/projectscene/view/trackruler/dblinearstereoruler.h
- src/projectscene/view/trackruler/dblogbaseruler.cpp
- src/projectscene/view/trackruler/dblogbaseruler.h
- src/projectscene/view/trackruler/dblogmonoruler.cpp
- src/projectscene/view/trackruler/dblogmonoruler.h
- src/projectscene/view/trackruler/dblogstereoruler.cpp
- src/projectscene/view/trackruler/dblogstereoruler.h
- src/projectscene/view/trackruler/itrackruler.h
- src/projectscene/view/trackruler/linearbaseruler.cpp
- src/projectscene/view/trackruler/linearbaseruler.h
- src/projectscene/view/trackruler/linearmonoruler.cpp
- src/projectscene/view/trackruler/linearmonoruler.h
- src/projectscene/view/trackruler/linearstereoruler.cpp
- src/projectscene/view/trackruler/linearstereoruler.h
- src/projectscene/view/trackruler/trackrulermodel.cpp
- src/projectscene/view/trackruler/trackrulermodel.h
- src/projectscene/view/tracksitemsview/au3/WaveformPainter.cpp
- src/projectscene/view/tracksitemsview/au3/WaveformPainter.h
- src/projectscene/view/tracksitemsview/au3/WaveformSettings.cpp
- src/projectscene/view/tracksitemsview/au3/WaveformSettings.h
- src/projectscene/view/tracksitemsview/au3/minmaxrmspainter.cpp
- src/projectscene/view/tracksitemsview/clipcontextmenumodel.cpp
- src/projectscene/view/tracksitemsview/clipcontextmenumodel.h
- src/projectscene/view/tracksitemsview/iwavepainter.h
- src/projectscene/view/tracksitemsview/labeleditor/labelstableviewmodel.cpp
- src/projectscene/view/tracksitemsview/labeleditor/labelstableviewmodel.h
- src/projectscene/view/tracksitemsview/labeleditor/labelstableviewtrackcell.cpp
- src/projectscene/view/tracksitemsview/splittoolcontroller.cpp
- src/projectscene/view/tracksitemsview/splittoolcontroller.h
- src/projectscene/view/tracksitemsview/trackclipslistmodel.cpp
- src/projectscene/view/tracksitemsview/trackclipslistmodel.h
- src/projectscene/view/tracksitemsview/trackitemslistmodel.cpp
- src/projectscene/view/tracksitemsview/trackitemslistmodel.h
- src/projectscene/view/tracksitemsview/tracklabelslistmodel.cpp
- src/projectscene/view/tracksitemsview/tracklabelslistmodel.h
- src/projectscene/view/tracksitemsview/viewtrackslistmodel.cpp
- src/projectscene/view/tracksitemsview/viewtrackslistmodel.h
- src/projectscene/view/tracksitemsview/waveview.cpp
- src/projectscene/view/tracksitemsview/waveview.h
- src/projectscene/view/trackspanel/trackcontextmenumodel.cpp
- src/projectscene/view/trackspanel/trackcontextmenumodel.h
- src/record/qml/Audacity/Record/RecordLevel.qml
- src/spectrogram/CMakeLists.txt
- src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.h
- src/spectrogram/internal/au3/au3spectrogrampainter.cpp
- src/spectrogram/internal/au3/au3spectrogrampainter.h
- src/spectrogram/internal/au3/au3spectrogramtypes.h
- src/spectrogram/internal/spectrogramactionscontroller.cpp
- src/spectrogram/internal/spectrogramactionscontroller.h
- src/spectrogram/qml/Audacity/Spectrogram/SpectrogramRulerCustomizePopup.qml
- src/spectrogram/spectrogrammodule.cpp
- src/spectrogram/spectrogramtypes.h
- src/spectrogram/view/trackspectrogramcontextmenumodel.cpp
- src/spectrogram/view/trackspectrogramcontextmenumodel.h
- src/trackedit/dom/track.h
- src/trackedit/internal/trackedituiactions.h
- src/uicomponents/qml/Audacity/UiComponents/components/DropdownWithTitle.qml

</details>



The `projectscene` module is the primary visual and interactive layer of the Audacity project in the Audacity 4 frontend. It implements the multi-track timeline user interface, including audio clip rendering, clip and label editing, track rulers, the play cursor and play region, as well as the selection controller and interaction handlers.

This module is implemented predominantly in QML with underlying C++ model and controller classes. It connects the QML visual components to the legacy Audacity 3 `au3` backend track data and playback state through carefully designed abstractions and controllers.

---

## Core Architecture and Data Flow

The Project Scene follows an MVC pattern, where QML components act as the view layer, C++ classes expose models and control logic, and the back-end `au3` code serves the data and domain logic.

### Key Components

- **QML Components:**
  - `TracksItemsView.qml`: Main container displaying the timeline with all tracks.
  - `TrackClipsContainer.qml`: Displays audio clips for a single track.
  - `TrackLabelsContainer.qml`: Manages label items displayed on a track.
  - `ClipItem.qml`: Represents individual audio clips with waveform/spectrogram rendering.
  
- **C++ Models and Controllers:**
  - `TimelineContext`: Manages timeline horizontal time-to-pixel mapping, zooming, scrolling, and snapping.
  - `ProjectViewState`: Maintains view states like zoom, vertical track offsets, and individual track UI states.
  - `ViewTracksListModel`: Provides the list of tracks for the timeline view.
  - `TrackClipsListModel` / `TrackLabelsListModel`: Maintain and update models for clips and labels.
  - `PlayCursorController`: Tracks and controls the playback cursor position and animated seeking.
  - `SelectionViewController`: Manages timeline selections and interactions.
  - `TrackRulerModel`: Supplies vertical ruler data for tracks.
  
- **Legacy Bridge Layer:**
  - Interfaces with `IAu3Project`, `Au3WaveTrack`, and `Au3SelectionController` from Audacity 3 backend.
  
### Entity Interaction Diagram

```mermaid
graph TD
    subgraph "UI_Layer_QML"
        TIV["TracksItemsView.qml"]
        CI["ClipItem.qml"]
        TC["TrackClipsContainer.qml"]
        TL["TrackLabelsContainer.qml"]
        TP["TracksPanel.qml"]
        TR["TimelineRuler.qml"]
        VR["VerticalRulersPanel.qml"]
    end

    subgraph "Logic_Layer_CPP"
        TCX["TimelineContext"]
        PVS["ProjectViewState"]
        VTLM["ViewTracksListModel"]
        TCLM["TrackClipsListModel"]
        TLLM["TrackLabelsListModel"]
        PCC["PlayCursorController"]
        SVC["SelectionViewController"]
        TRM["TrackRulerModel"]
    end

    subgraph "Data_Layer_Legacy_Bridge"
        AU3P["IAu3Project"]
        AU3T["Au3Track / Au3WaveTrack"]
        ASC["Au3SelectionController"]
    end

    TIV --> VTLM
    TIV --> TCX
    TC --> TCLM
    TL --> TLLM
    TCLM --> AU3T
    TLLM --> AU3T
    VTLM --> AU3P
    CI --> SVC
    TCX --> PVS
    PCC --> TCX
    SVC --> ASC
    TR --> TCX
    VR --> TRM
    TRM --> AU3T
```

**Sources:**  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TracksItemsView.qml:13-181`,  
`src/projectscene/view/tracksitemsview/viewtrackslistmodel.cpp:44-70`,  
`src/projectscene/view/timeline/timelinecontext.cpp:48-150`,  
`src/trackedit/internal/au3/au3selectioncontroller.cpp:33-81`,  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackLabelsContainer.qml:9-15`,  
`src/projectscene/view/tracksitemsview/tracklabelslistmodel.cpp:18-38`,  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml:1-10`,  
`src/projectscene/view/trackruler/trackrulermodel.cpp:1-20`

---

## Timeline and View State Management

### TimelineContext

`TimelineContext` is a QObject class managing the horizontal timeline state:
- Maps time values (seconds) to screen pixel positions and vice versa.
- Handles zooming in/out and resetting zoom to default or to selection/project width.
- Supports smooth mouse wheel zoom with a logarithmic scale.
- Provides auto-scrolling during drag operations near edges, calculating scroll speed non-linearly.
- Integrates snapping logic via `SnapTimeFormatter` to align positions to snapping grid, clips, or labels.
- Dispatches actions for zoom and context menu requests.

It listens to selection changes and project changes, updating view geometry and notifying QML to repaint.

### ProjectViewState

Manages vertical state and UI variables for tracks and project view:
- Holds track heights, collapsed status, and vertical scroll offsets.
- Uses legacy `au3` domain converters and attachments to persist track rulers and view types.
- Has helper functions to save/load snap type and zoom state to/from `Au3Project`.
- Manages vertical display bounds (min/max amplitude) for wave rendering per track.
- Supports different track view modes (Waveform, Spectrogram).
- Saves ruler types and other visual preferences persistently.
- Handles event filters for keyboard shortcuts and global UI context changes.

**Sources:**  
`src/projectscene/view/timeline/timelinecontext.cpp:1-186`  
`src/projectscene/internal/projectviewstate.cpp:1-180`

---

## Track and Clip Rendering

### TracksItemsView.qml

The top-level QML component for the timeline. It manages:
- The vertical list of tracks using `ViewTracksListModel`.
- Interaction helpers such as `TrackItemsMoveController` for drag/move behavior.
- Input handlers through `MouseHelper`.
- Playback components: `PlayCursorController` and `PlayRegionController` for playhead and selection region.
- Split tool controller for clip splitting operations.
- Selection view controller to manage user selection overlays.
- Context menus for selection and canvas interactions.
- Flags and signals for hover states and keyboard modifiers.
- Integration points for clip and label item containers.

### TrackClipsContainer.qml

This component shows all clips for a specific track:
- Uses `TrackClipsListModel` as the data model.
- Supports waveform and spectrogram view toggles (e.g. `isWaveformViewVisible`, `isSpectrogramViewVisible`).
- Manages mouse interaction to map user events to underlying clip items.
- Controls custom cursors depending on state (e.g., selection edit cursors).
- Emits signals for previewing clip movements, track mouse positions.
- Handles split tool activation and "isolation mode" for individual clips.

### TrackLabelsContainer.qml

Displays label items associated with a track:
- Uses `TrackLabelsListModel` for label data.
- Includes a layout manager to arrange labels spatially avoiding visual overlap.
- Maps mouse events to label items for hover and selection.
- Supports custom cursor changes similar to clips.
- Includes a timing guideline feature to aid snapping labels to time positions.
- Handles user actions like double-click to edit label text.

### ClipItem.qml

Represents an individual audio clip visually on the timeline:
- Embeds a `WaveView` for detailed waveform/spectrogram rendering.
- Properties expose clip metadata: pitch, speed, selected state, automation status.
- Emits signals for editing operations like trimming, stretching, and pitch/speed changes.
- Supports multi-selection, keyboard navigation, and mouse hover effects.
- Includes a navigation control for keyboard focus management.
- Adjusts rendering opacity and border based on selection, moving state, and playback audibility.

**Rendering and Interaction Flow**

```mermaid
flowchart TD
    TI["TracksItemsView.qml"]
    TCC["TrackClipsContainer.qml"]
    TLC["TrackLabelsContainer.qml"]
    CI["ClipItem.qml"]
    WV["WaveView"]
    CLM["TrackClipsListModel"]
    LLM["TrackLabelsListModel"]
    TCX["TimelineContext"]
    TIM["ProjectViewState"]
    PCC["PlayCursorController"]
    SVC["SelectionViewController"]

    TI --> TCC --> CLM --> TCX
    TI --> TLC --> LLM --> TCX
    TCC --> CI --> WV
    TI --> PCC --> TCX
    CI --> SVC
    TI --> TIM
```

**Sources:**  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TracksItemsView.qml:13-213`,  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackClipsContainer.qml:9-140`,  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackLabelsContainer.qml:1-169`,  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ClipItem.qml:14-191`

---

## Track Rulers

Track rulers provide measurements and scales for amplitude and timeline divisions.

- `VerticalRulersPanel.qml` acts as container for vertical rulers alongside tracks.
- `TrackRulerModel` C++ class defines ruler data and logic.
- Different rulers support different track types (mono, stereo) and scale types (linear dB, log dB).
- Rulers visually mark amplitude ranges and provide interaction for scaling tracks vertically.
- `WaveformRuler.qml` QML component displays dB scale for waveforms.

**Sources:**  
`src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml:1-10`,  
`src/projectscene/view/trackruler/trackrulermodel.cpp:1-20`,  
`src/projectscene/qml/Audacity/ProjectScene/trackruler/WaveformRuler.qml`

---

## Playback Cursor and Selection

### PlayCursorController

`PlayCursorController` synchronizes the visual playback cursor with the audio timeline:
- Listens to playback position changes via `IPlaybackState::playbackPositionChanged`.
- Animates the cursor position, smoothly auto-scrolling the timeline if pinned playhead is enabled.
- Supports user seeking via mouse gestures, with snapping to grid or clips.
- Dispatches playback seek and play region change actions.
- Manages suppression timer to avoid excessive scrolling during playback.

### SelectionViewController

Handles user selection of audio data and labels on the timeline:
- Processes mouse events to start, update, and complete selections.
- Supports time and frequency (spectral) selections tied to `SpectrogramHit`.
- Coordinates with `TimelineContext` for updating selection boundaries.
- Implements auto-scroll behavior when dragging near timeline edges.

### Au3SelectionController (Legacy Bridge)

- Maintains the actual selection state persisted in the `au3` project.
- Bridges between UI selection and internal clip/label/time ranges.
- Supports undo/redo synchronization ensuring consistent selection state.
- Provides signals for clips, labels, and tracks selected for UI update.

**Sources:**  
`src/projectscene/view/playcursor/playcursorcontroller.cpp:46-180`,  
`src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:21-230`,  
`src/trackedit/internal/au3/au3selectioncontroller.cpp:33-210`

---

## Tracks Panel and Realtime Effects

The Tracks Panel contains controls for individual tracks and manages realtime audio effect stacks.

- `RealtimeEffectListModel` manages the ordered list of realtime effects for each track.
- `RealtimeEffectListItem.qml` displays each effect with controls for bypassing, reordering, and launching the effect UI.
- Drag-and-drop reorder of effects is supported in the UI:
  - `previewGripReorder` starts reordering interaction visually.
  - `commitGripReorder` commits the effect order to the backend model.
- Effects integration bridges UI and the `RealtimeEffectService` in C++.

**Realtime Effect Interaction Flow**

```mermaid
sequenceDiagram
    participant User
    participant RELI as RealtimeEffectListItem.qml
    participant RELM as RealtimeEffectListModel
    participant RES as RealtimeEffectService

    User->>RELI: Drag Grip Handle
    RELI->>RELI: previewGripReorder(targetIndex)
    User->>RELI: Release Mouse
    RELI->>RELM: moveRow(oldIndex, targetIndex)
    RELM->>RES: Reorder effect in backend
    RES-->>RELM: Success
    RELM-->>RELI: Update View
```

**Sources:**  
`src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml:11-210`,  
`src/effects/effects_base/internal/realtimeeffectservice.cpp:1-20`

---

## Toolbars and Action Integration

The project scene integrates tightly with the application toolbar models, especially the playback toolbar.

### PlaybackToolBarModel

- Binds UI toolbar items to playback, recording, looping, split tool, and clip gain automation actions.
- Updates icons dynamically based on playback status (Play, Pause, Record).
- Listens to `ProjectViewState` to toggle tool button states accordingly.
- Provides action registration for zoom commands and snap toggling that control the timeline.

| Action Query / Code        | Item Type          | Description                                  |
|---------------------------|--------------------|----------------------------------------------|
| `action://playback/play`   | `PLAYBACK_CONTROL`  | Starts audio playback                         |
| `action://record/start`    | `PLAYBACK_CONTROL`  | Starts audio recording                        |
| `toggle-loop-region`       | `PLAYBACK_CONTROL`  | Toggles looping of timeline selection region |
| `clip-gain`               | `PLAYBACK_CONTROL`  | Toggles clip gain automation view             |
| `snap`                    | `SNAP`             | Toggles magnetic snapping                      |

**Sources:**  
`src/projectscene/view/toolbars/playbacktoolbarmodel.cpp:24-188`,  
`src/projectscene/view/timeline/timelinecontext.cpp:121-127`

---

# Summary

The Project Scene and Track View in Audacity 4 are comprehensive UI and interaction subsystems that provide users with detailed visual timelines, editing capabilities, and playback controls. Through a layered architecture mixing QML views, C++ models/controllers, and legacy `au3` data bridging, the module fuels a robust multi-track audio editing experience with advanced capabilities like spectral views, clip gain automation, realtime effects, and smooth playhead synchronization.

---

# References

- `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TracksItemsView.qml`
- `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ClipItem.qml`
- `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackClipsContainer.qml`
- `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/TrackLabelsContainer.qml`
- `src/projectscene/view/timeline/timelinecontext.cpp`
- `src/projectscene/internal/projectviewstate.cpp`
- `src/projectscene/view/tracksitemsview/trackclipslistmodel.cpp`
- `src/projectscene/view/tracksitemsview/tracklabelslistmodel.cpp`
- `src/projectscene/view/playcursor/playcursorcontroller.cpp`
- `src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp`
- `src/trackedit/internal/au3/au3selectioncontroller.cpp`
- `src/projectscene/view/trackruler/trackrulermodel.cpp`
- `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackruler/WaveformRuler.qml`
- `src/projectscene/view/toolbars/playbacktoolbarmodel.cpp`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml`
- `src/effects/effects_base/internal/realtimeeffectservice.cpp`
- `src/projectscene/internal/projectsceneuiactions.cpp`

---

# Page: App Shell and Navigation

# App Shell and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- buildscripts/cmake/PrepareDepsSources.cmake
- src/app/CMakeLists.txt
- src/app/appfactory.cpp
- src/app/cmdoptions.h
- src/app/commandlineparser.cpp
- src/app/commandlineparser.h
- src/app/guiapp.cpp
- src/app/guiapp.h
- src/app/main.cpp
- src/app/pluginregistrationapp.cpp
- src/app/pluginregistrationapp.h
- src/appshell/CMakeLists.txt
- src/appshell/appshellmodule.cpp
- src/appshell/appshellmodule.h
- src/appshell/appshelltypes.h
- src/appshell/internal/startupscenario.cpp
- src/appshell/internal/startupscenario.h
- src/appshell/istartupscenario.h
- src/appshell/qml/Audacity/AppShell/AboutDialog.qml
- src/appshell/qml/Audacity/AppShell/AboutDialogAudacityTab.qml
- src/appshell/qml/Audacity/AppShell/AboutDialogPrivacyTab.qml
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/AppUpdatesAndUsageInfoPage.qml
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/FirstLaunchSetupDialog.qml
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/Page.qml
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/firstlaunchsetupmodel.cpp
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/firstlaunchsetupmodel.h
- src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml
- src/appshell/qml/Audacity/AppShell/aboutmodel.cpp
- src/appshell/qml/Audacity/AppShell/aboutmodel.h
- src/appshell/qml/Audacity/AppShell/appmenumodel.cpp
- src/appshell/qml/Audacity/AppShell/appmenumodel.h
- src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp
- src/appshell/qml/Audacity/AppShell/welcomedialogmodel.h
- src/appshell/resources/AboutBanner.png
- src/appshell/resources/gpl-30.html
- src/appshell/resources/welcomedialog/AudioDotCom_Dark.png
- src/appshell/resources/welcomedialog/AudioDotCom_Light.png
- src/appshell/resources/welcomedialog/YT_Release_Video_Thumb_v1.png
- src/au3cloud/internal/cloudurlhandler.cpp
- src/au3cloud/internal/cloudurlhandler.h
- src/effects/effects_base/ieffectsmenuprovider.h
- src/effects/effects_base/internal/effectsmenuprovider.cpp
- src/effects/effects_base/internal/effectsmenuprovider.h
- src/preferences/qml/Audacity/Preferences/PreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/internal/AutomaticUpdateSection.qml
- src/preferences/qml/Audacity/Preferences/internal/CrashReportsSection.qml
- src/preferences/qml/Audacity/Preferences/internal/UsageInfoSection.qml
- src/project/internal/projectuiactions.cpp
- src/project/view/projectspagemodel.cpp
- src/projectscene/view/toolbars/workspacestoolbarmodel.cpp
- src/shared/CMakeLists.txt
- src/shared/types/workspacetitles.h

</details>



The `appshell` module provides the foundational UI infrastructure for Audacity 4, orchestrating the main window, the global app menu, the startup flow, session management, the home page, various dialogs such as welcome and about, the first-launch setup wizard, and management of toolbars. It implements a hybrid C++ and QML architecture facilitated by the Muse Framework, enabling a modular, dependency-injected environment and URI-based navigation within the application shell.

---

## Main Window and Application Structure

Audacity's application window and its content are defined using Qt Quick/QML components, with supporting C++ classes managing higher-level application logic.

### Application Lifecycle

- The entry point `main.cpp` initializes the Qt application, parses command-line arguments via `CommandLineParser` and creates an instance of `GuiApp` using `AppFactory` [src/app/main.cpp:54-206](), [src/app/appfactory.cpp:110-182]().
- `GuiApp` adds the `AppShellModule` among other modules to the Muse Framework-based modular application and controls startup behavior [src/app/guiapp.cpp:30-202]().

### Window and QML Structure

- The main window class is accessed through the Muse Framework service `IMainWindow` with the identifier `"app"` [src/app/guiapp.cpp:166-168]().

- The visual window shell is composed of QML files located at `src/appshell/qml/Audacity/AppShell/platform/<PLATFORM>/Main.qml`, which instantiate components such as:
  - `AppWindow` — the root window wrapper.
  - `WindowContent` — main content area hosting navigable views.
  
- Navigation across application pages uses URI-based routing via the Muse Framework's `IInteractive` service:
  - Home Page URI: `audacity://home`
  - Project Scene URI: `audacity://project`
  - First Launch Setup Wizard URI: `audacity://firstLaunchSetup?floating=true`
  
These URIs correspond to QML views shown or hidden within the main window content dynamically [src/appshell/internal/startupscenario.cpp:38-44]().

### Global Action Routing

- `ApplicationActionController` manages global app actions such as quitting, restarting, fullscreen toggle, and OS event filtering, including handling file-open requests or window close events [src/appshell/internal/applicationactioncontroller.cpp:40-184]().

---

## Startup Scenario

`StartupScenario` controls the initial user experience at application launch, deciding whether to show a blank home page, restore a previous crashed session, open a project file, or launch the first-launch setup wizard.

### Startup Mode and URI Resolution

- The startup mode is determined by:
  - Command-line options (`--session-type`, project file URL, media files to import).
  - Configuration flags (`hasCompletedFirstLaunchSetup`).
  - Whether there are recoverable sessions.
  
- The resolved startup mode translates to a specific URI for navigation:
  
| StartupModeType      | Condition                                                       | Navigation URI                   |
|----------------------|-----------------------------------------------------------------|--------------------------------|
| `FirstLaunch`        | First launch detected (`!hasCompletedFirstLaunchSetup()`)        | `audacity://firstLaunchSetup`  |
| `Recovery`           | Recoverable sessions available                                  | `audacity://project`            |
| `StartWithProject`   | Startup project file specified                                   | `audacity://project`            |
| `StartEmpty`         | Default                                                        | `audacity://home`               |

- Following the splash screen, the scenario opens the resolved URI through the interactive navigation system and handles any startup media imports or URL opens [src/appshell/internal/startupscenario.cpp:130-162]().

### Update Checking and Session Restore

- On the first window, `StartupScenario` triggers an update check once per day [src/appshell/internal/startupscenario.cpp:122-133]().

- If there are crash recovery sessions and startup mode allows override, it switches to `Recovery` mode and restores the last session [src/appshell/internal/startupscenario.cpp:140-229]().

---

### Startup Navigation Logic Diagram

```mermaid
graph TB
    subgraph Natural Language Space
        StartApp["User starts app"] --> CheckConfig["Check configuration and first launch status"]
        CheckConfig --> CheckSessions["Check for recoverable sessions"]
    end

    subgraph Code Entity Space
        CheckConfig -- "configuration()->hasCompletedFirstLaunchSetup()" --> FirstLaunch["StartupModeType::FirstLaunch"]
        CheckSessions -- "sessionsManager()->hasProjectsForRestore()" --> Recovery["StartupModeType::Recovery"]
        
        StartupScenario["StartupScenario::runAfterSplashScreen()"] --> ResolveMode["resolveStartupModeType()"]
        ResolveMode --> OpenUri["interactive()->open(startupUri)"]

        OpenUri -- "audacity://home" --> HomePage["Home Page"]
        OpenUri -- "audacity://project" --> ProjectScene["Project Scene"]
        OpenUri -- "audacity://firstLaunchSetup" --> FirstLaunchSetup["First Launch Setup Wizard"]
    end
```

Sources: [src/appshell/internal/startupscenario.cpp](), [src/appshell/internal/startupscenario.h]()

---

### Command Line Argument Processing Flow

The command-line options parsed by `CommandLineParser` determine key startup parameters passed to `GuiApp`, which configures `StartupScenario`.

```mermaid
graph TD
    MainCpp["main.cpp"] --> ParseArgs["CommandLineParser::parse(argc, argv)"]
    ParseArgs --> DetectRunMode{"Determine runMode"}
    
    DetectRunMode -- GuiApp --> GuiAppStart["GuiApp::doStartupScenario()"]
    DetectRunMode -- AudioPluginRegistration --> PluginRegStart["PluginRegistrationApp startup"]

    subgraph GuiAppStartup
      GuiAppStart --> SetType["IStartupScenario::setStartupType"]
      GuiAppStart --> SetProjectFile["setStartupProjectFile"]
      GuiAppStart --> SetMediaFiles["setStartupMediaFiles"]
      GuiAppStart --> RunSplash["runOnSplashScreen()"]
      RunSplash --> AfterSplash["runAfterSplashScreen()"]
    end

    subgraph PluginRegistrationStartup
      PluginRegStart --> ValidatePlugin["IRegisterAudioPluginsScenario::validatePlugin()"]
    end
```

Sources: [src/app/commandlineparser.cpp](), [src/app/cmdoptions.h](), [src/app/guiapp.cpp](), [src/app/appfactory.cpp]()

---

## App Menu Model

The global application menu is defined and managed by `AppMenuModel`, a subclass of `AbstractMenuModel`, which constructs the menu structure and keeps it updated with dynamic data.

### Structure and Menu Items

- Menus created include: File, Edit, Select, View, Record, Tracks, Generate, Effect, Analyze, Tools, Help, and optionally Developer diagnostics [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:67-90]().

- The model dynamically updates:
  - **Recent files** list under File menu, reacting to changes in recent files managed by `recentFilesController()` [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:110-127]().
  - **Undo and Redo** menu items show contextual action descriptions derived from `projectHistory()` [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:146-205]().
  - **Effects Menu** reloaded on effects list or configuration changes via `effectsProvider()` [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:136-151]().

- Integration with other modules such as Workspace (if enabled) is supported, updating menu items accordingly [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp:128-135]().

---

### Global Menu Model Concept Diagram

```mermaid
graph LR
    AppMenuModel["AppMenuModel (AbstractMenuModel)"]
    RecentFilesCtrl["recentFilesController()"]
    ProjectHistory["projectHistory()"]
    EffectsProvider["effectsProvider()"]
    WorkspaceMenuModel["WorkspacesMenuModel (optional)"]

    RecentFilesCtrl --> AppMenuModel
    ProjectHistory --> AppMenuModel
    EffectsProvider --> AppMenuModel
    WorkspaceMenuModel --> AppMenuModel

    AppMenuModel --> "Menu Items (File, Edit, Select, View, Record, Tracks, Tools, Help)"
    AppMenuModel --> "Dynamic updates on data changes"
```

Sources: [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp]()

---

## Home Page and Welcome Dialog

The Home Page (`audacity://home`) serves as the default landing page offering quick access to recent projects, tutorials, and introductory content.

### Welcome Dialog

- The `WelcomeDialog` QML component presents curated informational content such as:
  - New feature videos
  - Audio.com cloud service setup prompts
  - Promoted free plugin offers (MuseHub)
  - Audacity feature survey
  - Specific product highlights (e.g., Soap Voice Cleaner)

- Managed by `WelcomeDialogModel`, which builds the list of welcome items, reacts to theme changes, and tracks dialog display preferences [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp:39-215](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml]().

- The model exposes navigation methods to cycle through items, activate links, and store user preferences about showing the dialog on startup.

---

### Welcome Dialog Content Flow

```mermaid
graph LR
    WelcomeDialog["WelcomeDialog.qml"]
    WelcomeModel["WelcomeDialogModel"]

    WelcomeDialog -->|uses| WelcomeModel
    WelcomeModel --> "Welcome Items (Video, Audio.com, Plugins, Survey, Products)"

    WelcomeModel -->|onThemeChange| UpdateItems["Rebuild items with theme-aware icons"]
    WelcomeModel -->|userInteraction| ActionActivate["Open URLs / dispatch actions"]

    WelcomeModel -->|configuration| ShowOnStartup["Show dialog on startup flag"]
```

Sources: [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml]()

---

## First-Launch Setup Wizard

If launching Audacity 4 for the first time, the `FirstLaunchSetupDialog` is shown to guide the user through initial configuration.

### Wizard Implementation

- The wizard is a QML dialog (`FirstLaunchSetupDialog.qml`), driven by `FirstLaunchSetupModel` which manages:
  - The ordered list of setup pages as URLs, each with optional properties.
  - Navigation state (current page index, back/next button enabled states).
  - Finalization (marking completion of first launch setup) [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/firstlaunchsetupmodel.cpp:30-152]().

### Setup Pages

The core pages include:

| Page                  | Purpose                               | QML File                                 |
|------------------------|--------------------------------------|-----------------------------------------|
| Themes Selection       | Choose app visual theme              | `ThemesPage.qml`                        |
| Clip Visualization     | Configure clip rendering styles     | `ClipVisualizationPage.qml`             |
| Workspace Layout       | Choose default toolbar layout       | `WorkspaceLayoutPage.qml`                |
| Audio.com Sign-in      | Setup cloud account (conditional)   | `SigninAudiocomPage.qml` (conditional)  |
| Updates & Usage Info   | Configure updates and telemetry     | `AppUpdatesAndUsageInfoPage.qml`         |

Integration with `au3cloud` conditional on the module being enabled [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/firstlaunchsetupmodel.cpp:45-60]().

---

## Toolbars

The appshell provides infrastructure to manage toolbars displayed in the main window. Toolbar models and QML views enable UI customization and persistent layout management through the workspace infrastructure (not detailed here, as the relevant code is in other modules).

---

## QML AppWindow and WindowContent Structure

- `AppWindow.qml` serves as the root QML component for the main window. It embeds:
  - Menu bar, toolbars, and status area.
  - `WindowContent.qml` which holds the main application views.
  
- Views are dynamically loaded by URI via the Muse Framework's `IInteractive` actions, enabling seamless navigation between:
  - Home
  - Project editing scenes
  - Setup wizards
  - Dialog overlays (e.g., welcome, about)

---

# Summary Mermaid Diagram Connecting Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
      StartApp["Start Application"]
      ParseCmd["Parse Command Line Arguments"]
      ShowSplash["Show Splash Screen"]
      LoadMainWindow["Load MainWindow (AppWindow/QML)"]
      StartupDecide["Decide Startup Scenario"]
      ShowHome["Show Home Page"]
      ShowProject["Show Project Scene"]
      ShowSetupWizard["Show First Launch Setup Wizard"]
      ShowWelcome["Show Welcome Dialog"]
      OpenAppMenu["Open App Menu"]
    end

    subgraph "Code Entity Space"
      main_cpp["main.cpp"]
      cmd_parser_cpp["CommandLineParser"]
      gui_app_cpp["GuiApp"]
      startup_scenario_cpp["StartupScenario"]
      interactive_iface["IInteractive (interactive()->open)"]
      appshell_module_cpp["AppShellModule"]
      appmenu_model_cpp["AppMenuModel"]
      welcome_model_cpp["WelcomeDialogModel"]
      first_launch_setup_model_cpp["FirstLaunchSetupModel"]
      qml_app_window["AppWindow.qml"]
      qml_window_content["WindowContent.qml"]

      main_cpp --> cmd_parser_cpp
      cmd_parser_cpp --> gui_app_cpp
      gui_app_cpp --> startup_scenario_cpp
      startup_scenario_cpp --> interactive_iface
      interactive_iface --> qml_window_content
      qml_window_content --> qml_app_window
      appshell_module_cpp --> appmenu_model_cpp
      appshell_module_cpp --> welcome_model_cpp
      appshell_module_cpp --> first_launch_setup_model_cpp
      appmenu_model_cpp --> qml_app_window
      welcome_model_cpp --> qml_app_window
      first_launch_setup_model_cpp --> qml_app_window

      StartupDecide --> startup_scenario_cpp
      LoadMainWindow --> qml_app_window
      ShowHome --> interactive_iface
      ShowProject --> interactive_iface
      ShowSetupWizard --> interactive_iface
      ShowWelcome --> welcome_model_cpp
      OpenAppMenu --> appmenu_model_cpp
```

---

# File Sources

- [src/app/main.cpp](), [src/app/appfactory.cpp](), [src/app/guiapp.cpp](), [src/app/commandlineparser.cpp]()
- [src/appshell/internal/startupscenario.cpp](), [src/appshell/internal/startupscenario.h]()
- [src/appshell/qml/Audacity/AppShell/appmenumodel.cpp](), [src/appshell/qml/Audacity/AppShell/appmenumodel.h]()
- [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp](), [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.h](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml]()
- [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/firstlaunchsetupmodel.cpp](), [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/firstlaunchsetupmodel.h]()
- [src/appshell/appshellmodule.cpp](), [src/appshell/appshellmodule.h]()
- [src/appshell/internal/applicationactioncontroller.cpp]()
- [src/app/cmdoptions.h](), [src/app/pluginregistrationapp.cpp]()

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/appshell/qml/Audacity/AppShell/CMakeLists.txt
- src/appshell/qml/Audacity/AppShell/DevTools/DevToolsPage.qml
- src/au3audio/internal/au3audiodrivercontroller.cpp
- src/au3audio/internal/au3audiodrivercontroller.h
- src/au3audio/tests/au3audiodrivercontroller_tests.cpp
- src/audio/audioconfigurationtypes.h
- src/audio/driver/iaudiodrivercontroller.h
- src/audio/tests/mocks/audiodrivercontrollermock.h
- src/effects/effects_base/ieffectsconfiguration.h
- src/effects/effects_base/internal/effectsconfiguration.cpp
- src/effects/effects_base/internal/effectsconfiguration.h
- src/playback/internal/playbackuiactions.h
- src/preferences/CMakeLists.txt
- src/preferences/preferencesmodule.cpp
- src/preferences/preferencesmodule.h
- src/preferences/qml/Audacity/Preferences/AudioPreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/CMakeLists.txt
- src/preferences/qml/Audacity/Preferences/ExportPreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/PreferencesDialog.qml
- src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.cpp
- src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.h
- src/preferences/qml/Audacity/Preferences/exportpreferencespagemodel.cpp
- src/preferences/qml/Audacity/Preferences/exportpreferencespagemodel.h
- src/preferences/qml/Audacity/Preferences/foreign.h
- src/preferences/qml/Audacity/Preferences/internal/AsioSection.qml
- src/preferences/qml/Audacity/Preferences/internal/AudioApiSection.qml
- src/preferences/qml/Audacity/Preferences/internal/BufferAndLatencySection.qml
- src/preferences/qml/Audacity/Preferences/internal/ComboBoxWithTitle.qml
- src/preferences/qml/Audacity/Preferences/internal/ExportBehaviorSection.qml
- src/preferences/qml/Audacity/Preferences/internal/SampleRateSection.qml
- src/preferences/qml/Audacity/Preferences/internal/SaveBehaviorSection.qml
- src/preferences/qml/Audacity/Preferences/preferencesmodel.cpp
- src/preferences/qml/Audacity/Preferences/preferencesmodel.h
- src/preferences/tests/commonaudioapiconfigurationmodel_tests.cpp
- src/project/CMakeLists.txt
- src/project/internal/iopensaveprojectscenario.h
- src/project/internal/opensaveprojectscenario.cpp
- src/project/internal/opensaveprojectscenario.h
- src/project/project.qrc
- src/project/projectmodule.cpp
- src/project/projectmodule.h
- src/project/qml/Audacity/Project/AskLocationTypeDialog.qml
- src/projectscene/view/toolbars/audiosetupcontextmenumodel.cpp
- src/projectscene/view/toolbars/audiosetupcontextmenumodel.h

</details>



The Preferences System in Audacity 4 is built using a modern architecture that decouples the UI (QML) from the underlying logic and persistence layers (C++). It utilizes the Muse Framework's modularity and settings infrastructure to manage user configurations across various domains such as audio I/O, editing behavior, and appearance.

## Architectural Overview

The system is organized into a primary `PreferencesDialog.qml` [src/preferences/qml/Audacity/Preferences/PreferencesDialog.qml:1]() which hosts multiple specialized pages. Each page typically corresponds to a C++ model that acts as a bridge between the QML properties and the global `muse::Settings` or module-specific configurations.

### Data Flow and Persistence

1. **UI Layer**: QML components (e.g., `ComboBoxWithTitle`, `IncrementalPropertyControlWithTitle`) display current values and capture user input [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:59-71]().
2. **Model Layer**: C++ classes inheriting from `QObject` and `muse::Contextable` (e.g., `PreferencesModel`, `CommonAudioApiConfigurationModel`) expose properties and slots to QML [src/preferences/qml/Audacity/Preferences/preferencesmodel.h:1](), [src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.h:1]().
3. **Configuration Layer**: Models interact with global configuration interfaces or controllers like `AudioDriverController` or module settings [src/au3audio/internal/au3audiodrivercontroller.h:1](), [src/effects/effects_base/internal/effectsconfiguration.cpp:1]().
4. **Persistence Layer**: Values are ultimately stored using `muse::Settings`, which handles platform-specific storage (e.g., INI files or registry) [src/effects/effects_base/internal/effectsconfiguration.cpp:21]().

### Preference System Entity Map
The following diagram and table illustrate how high-level preference pages relate to their C++ backing models and configuration interfaces, bridging natural language names to code entities.

| System Name | QML Component | C++ Model | Configuration Interface / Controller |
| :--- | :--- | :--- | :--- |
| **General** | `GeneralPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:46]() | `GeneralPreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:22]() | `IGeneralConfiguration` |
| **Appearance** | `AppearancePreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:42]() | `AppearancePreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:13]() | `IThemeConfiguration` |
| **Audio settings** | `AudioPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:43]() | `CommonAudioApiConfigurationModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:15]() | `AudioDriverController` [src/au3audio/internal/au3audiodrivercontroller.h:1]() |
| **Audio editing** | `EditPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:44]() | `EditPreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:17]() | `IEditConfiguration` |
| **Playback/Recording** | `PlaybackPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:109](), `RecordingPreferencesPage.qml` | `PlaybackPreferencesModel`, `RecordingPreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:26,34]() | `IPlaybackConfiguration`, `IRecordConfiguration` |
| **Spectral display** | `SpectrogramPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:114]() | `SpectrogramPreferencesModel` | `ISpectrogramConfiguration` |
| **Music** | `MusicPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:79]() | `MusicPreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:24]() | `IImporterConfiguration` |
| **Plugins** | `PluginPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:110]() | `PluginPreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:28]() | `IPluginConfiguration` |
| **Advanced** | `AdvancedPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:41]() | `AdvancedPreferencesModel` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:11]() | `IAdvancedConfiguration` |
| **Shortcuts** | `ShortcutsPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:113]() | `ShortcutsPreferencesModel` | `IShortcutsConfiguration` |

Title: Preferences Architecture Data Flow

```mermaid
graph TD
    subgraph "UI Space (QML)"
        PD["PreferencesDialog.qml"]
        APP["AudioPreferencesPage.qml"]
        MPP["MusicPreferencesPage.qml"]
    end

    subgraph "Logic Space (C++)"
        PM["PreferencesModel"]
        CAACM["CommonAudioApiConfigurationModel"]
        MPM["MusicPreferencesModel"]
    end

    subgraph "Controller & Configuration Layer"
        ADC["Au3AudioDriverController"]
        MS["muse::Settings"]
    end

    PD --> APP
    PD --> MPP
    APP --> CAACM
    MPP --> MPM
    PD --> PM
    CAACM --> ADC
    MPM --> MS
    ADC --> MS
```
Sources: [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:1-125](), [src/preferences/qml/Audacity/Preferences/preferencesmodel.cpp:70-82](), [src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.cpp:97-100]()

## Preference Pages and Models

### General Preferences
The General page covers application-wide settings such as language, default file behaviors, and auto-save options.
* **QML Page**: `GeneralPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/GeneralPreferencesPage.qml]()
* **C++ Model**: `GeneralPreferencesModel` [src/preferences/qml/Audacity/Preferences/generalpreferencesmodel.h]()
* **Sections**: Includes `LanguagesSection.qml`, `DefaultFilesSection.qml`, `AutoSaveSection.qml`, `ProgramStartSection.qml`, `UsageInfoSection.qml` [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:54-104]().

### Audio Preferences
This page configures audio input/output devices and related settings.
* **QML Page**: `AudioPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/AudioPreferencesPage.qml]()
* **C++ Model**: `CommonAudioApiConfigurationModel` [src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.h]()
* **Sections**:
  * `AudioApiSection.qml`: Selects the audio host (e.g., MME, Windows WASAPI, ASIO) [src/preferences/qml/Audacity/Preferences/internal/AudioApiSection.qml]().
  * `AsioSection.qml`: Specific settings for ASIO drivers [src/preferences/qml/Audacity/Preferences/internal/AsioSection.qml]().
  * `BufferAndLatencySection.qml`: Adjusts audio buffer size and latency settings [src/preferences/qml/Audacity/Preferences/internal/BufferAndLatencySection.qml]().
* **Logic**: Interacts with `Au3AudioDriverController` [src/au3audio/internal/au3audiodrivercontroller.h:1]() to list available devices and apply changes transactionally via `AudioConfigurationChange` [src/au3audio/internal/au3audiodrivercontroller.cpp:153-168]().

Sources: [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:43-55](), [src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.cpp:102-137]()

### Playback and Recording Preferences
* **QML Pages**: `PlaybackPreferencesPage.qml`, `RecordingPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/PlaybackPreferencesPage.qml]()
* **C++ Models**: `PlaybackPreferencesModel`, `RecordingPreferencesModel` [src/preferences/qml/Audacity/Preferences/playbackpreferencesmodel.h](), [src/preferences/qml/Audacity/Preferences/recordingpreferencesmodel.h]()
* **Sections**:
  * `PlaybackPerformanceSection.qml`, `ScrollPagesSection.qml` [src/preferences/qml/Audacity/Preferences/internal/PlaybackPerformanceSection.qml]()
  * `RecordingBehaviorSection.qml`, `LeadInRecordingSection.qml`, `MixerSection.qml` [src/preferences/qml/Audacity/Preferences/internal/LeadInRecordingSection.qml]()

Sources: [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:34-109]()

### Edit, Appearance, and Plugins Preferences
* **QML Pages**: `EditPreferencesPage.qml`, `AppearancePreferencesPage.qml`, `PluginPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/EditPreferencesPage.qml]()
* **C++ Models**: `EditPreferencesModel`, `AppearancePreferencesModel`, `PluginPreferencesModel` [src/preferences/qml/Audacity/Preferences/editpreferencesmodel.h](), [src/preferences/qml/Audacity/Preferences/appearancepreferencesmodel.h](), [src/preferences/qml/Audacity/Preferences/pluginpreferencesmodel.h]()
* **Sections**:
  * `PasteBehaviorSection.qml`, `DeleteBehaviorSection.qml` [src/preferences/qml/Audacity/Preferences/internal/PasteBehaviorSection.qml]()
  * `ThemesSection.qml`, `UiColorsSection.qml` [src/preferences/qml/Audacity/Preferences/internal/ThemesSection.qml]()
  * `PluginLocationsSection.qml` [src/preferences/qml/Audacity/Preferences/internal/PluginLocationsSection.qml]()

Sources: [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:13-30]()

### Music Preferences
The Music page manages tempo detection behavior during file import and workspace settings.
* **QML Page**: `MusicPreferencesPage.qml` [src/preferences/qml/Audacity/Preferences/MusicPreferencesPage.qml]()
* **Model**: `MusicPreferencesModel` [src/preferences/qml/Audacity/Preferences/musicpreferencesmodel.h]()
* **Logic**: Interacts with `IImporterConfiguration` and persistent settings to control import rules.

Sources: [src/preferences/qml/Audacity/Preferences/CMakeLists.txt:24-79]()

## Implementation Details

### Reactive Settings and Application Flow
Audio configuration changes use a deferred apply pattern where modifications are staged in `CommonAudioApiConfigurationModel::m_pending` and submitted via `AudioDriverController::apply()` [src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.cpp:153-155]().

Title: Audio Settings Application Sequence

```mermaid
sequenceDiagram
    participant UI as AudioPreferencesPage.qml
    participant M as CommonAudioApiConfigurationModel
    participant C as Au3AudioDriverController
    participant S as muse::Settings

    UI->>M: outputDeviceSelected(index)
    M->>M: store in m_pending
    UI->>M: apply()
    M->>C: apply(context, m_pending)
    C->>S: setSharedValue()
    C-->>M: ApplyResult (Success/Failure)
    M-->>UI: Update View State / Notify Error
```
Sources: [src/preferences/qml/Audacity/Preferences/commonaudioapiconfigurationmodel.cpp:153-168](), [src/au3audio/internal/au3audiodrivercontroller.cpp:1-100]()

---

# Page: Spectrogram View

# Spectrogram View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/projectscene/qml/Audacity/ProjectScene/trackruler/SpectrogramTrackRulers.qml
- src/projectscene/view/common/trackviewstatemodel.cpp
- src/projectscene/view/common/trackviewstatemodel.h
- src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp
- src/projectscene/view/tracksitemsview/selectionviewcontroller.h
- src/spectrogram/ifrequencyselectioncontroller.h
- src/spectrogram/iglobalspectrogramconfiguration.h
- src/spectrogram/internal/au3/SpectrumCache.cpp
- src/spectrogram/internal/au3/SpectrumCache.h
- src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp
- src/spectrogram/internal/au3/au3spectrogramsettings.cpp
- src/spectrogram/internal/au3/au3spectrogramsettings.h
- src/spectrogram/internal/au3/au3spectrogramutils.h
- src/spectrogram/internal/au3/au3trackspectrogramconfiguration.cpp
- src/spectrogram/internal/au3/au3trackspectrogramconfiguration.h
- src/spectrogram/internal/clipparameters.cpp
- src/spectrogram/internal/clipparameters.h
- src/spectrogram/internal/frequencyselectioncontroller.cpp
- src/spectrogram/internal/frequencyselectioncontroller.h
- src/spectrogram/internal/globalspectrogramconfiguration.cpp
- src/spectrogram/internal/globalspectrogramconfiguration.h
- src/spectrogram/internal/snapshotspectrogramconfiguration.h
- src/spectrogram/internal/spectrogramservice.cpp
- src/spectrogram/internal/spectrogramservice.h
- src/spectrogram/internal/spectrogramutils.cpp
- src/spectrogram/internal/spectrogramutils.h
- src/spectrogram/ispectrogramconfiguration.h
- src/spectrogram/ispectrogramservice.h
- src/spectrogram/qml/Audacity/Spectrogram/ChannelSpectralSelectionContainer.qml
- src/spectrogram/qml/Audacity/Spectrogram/ClipSpectrogramView.qml
- src/spectrogram/qml/Audacity/Spectrogram/SpectrogramChannelRuler.qml
- src/spectrogram/qml/Audacity/Spectrogram/TrackSpectralSelectionContainer.qml
- src/spectrogram/qml/Audacity/Spectrogram/TrackSpectrogramSettingsDialog.qml
- src/spectrogram/qml/Audacity/Spectrogram/qmldir
- src/spectrogram/spectrogram.qrc
- src/spectrogram/spectrogrammodule.h
- src/spectrogram/view/channelspectralselectionmodel.cpp
- src/spectrogram/view/channelspectralselectionmodel.h
- src/spectrogram/view/clipchannelspectrogramview.cpp
- src/spectrogram/view/clipchannelspectrogramview.h
- src/spectrogram/view/globalspectrogramsettingsmodel.h
- src/spectrogram/view/spectrogramchannelrulermodel.cpp
- src/spectrogram/view/spectrogramchannelrulermodel.h
- src/spectrogram/view/trackspectrogramsettingsmodel.cpp
- src/spectrogram/view/trackspectrogramsettingsmodel.h
- src/trackedit/internal/au3/au3selectioncontroller.cpp
- src/trackedit/internal/au3/au3selectioncontroller.h
- src/trackedit/internal/trackspectrogramsettingsupdater.cpp
- src/trackedit/internal/trackspectrogramsettingsupdater.h
- src/trackedit/iselectioncontroller.h
- src/trackedit/tests/mocks/selectioncontrollermock.h
- src/uicomponents/qml/Audacity/UiComponents/components/MarqueeSelection.qml

</details>



The `spectrogram` module provides the technical infrastructure for rendering and interacting with spectral audio data. It bridges the Audacity 3 backend (which handles FFT calculations and caching) with the Audacity 4 Qt/QML frontend. The system includes specialized painters for high-performance rendering, frequency-based selection controllers, and a dedicated ruler for frequency scales.

## Architectural Overview

The spectrogram system is organized into a service-oriented architecture where the UI components (QML) interact with view models that consume backend services.

### Key Components
*   **`SpectrogramModule`**: Entry point that registers exports like `ISpectrogramPainter` and `ISpectrogramService` [src/spectrogram/spectrogrammodule.cpp:97-112]().
*   **`Au3SpectrogramPainter`**: Orchestrates the painting process by bridging to the Audacity 3 project and track models via `au3::DomAccessor` [src/spectrogram/internal/au3/au3spectrogrampainter.cpp:31-70]().
*   **`Au3SpectrogramClipChannelPainter`**: The core rendering engine that fills `QImage` buffers with spectral data based on settings and selection [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:75-172]().
*   **`FrequencySelectionController`**: Manages spectral selection (frequency ranges) across tracks [src/spectrogram/spectrogrammodule.cpp:105-111]().
*   **`WaveClipSpectrumCache`**: A backend Audacity 3 component that manages the `SpectrumCache` and `SpecPxCache` for individual wave clips [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:80-82]().

### Data Flow: From Samples to Pixels
The following diagram illustrates how audio samples are transformed into the visual spectrogram display.

**Spectrogram Rendering Pipeline**
```mermaid
graph TD
    subgraph "Audacity 3 Backend"
        A["WaveClipChannel"] --> B["WaveClipSpectrumCache"]
        B --> C["FFT Processing (SpectrumCache.cpp)"]
    end

    subgraph "Spectrogram Module (C++)"
        D["Au3SpectrogramSettings"] --> E["Au3SpectrogramClipChannelPainter"]
        C --> E
        E --> F["SpecPxCache (Pixel Cache)"]
        F --> G["QImage Buffer"]
    end

    subgraph "Project Scene (QML)"
        H["ClipChannelSpectrogramView"] --> I["QPainter"]
        G --> I
        I --> J["Screen Display"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
Sources: [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:75-172](), [src/spectrogram/internal/au3/au3spectrogrampainter.cpp:31-70](), [src/spectrogram/spectrogrammodule.cpp:97-112](), [src/spectrogram/internal/au3/SpectrumCache.cpp:98-150]()

## Painter Pipeline

The rendering is performed by `Au3SpectrogramClipChannelPainter`. It uses a two-stage caching mechanism to ensure smooth zooming and scrolling.

### 1. Spectrum Cache
The `WaveClipSpectrumCache` [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:80]() stores the results of FFT calculations. It is retrieved via `WaveClipSpectrumCache::Get(clipChannel)`. The actual computation happens in `SpectrumCache.cpp` using `RealFFTf` [src/spectrogram/internal/au3/SpectrumCache.cpp:24-56]().

### 2. Pixel Cache (`SpecPxCache`)
To avoid re-calculating color values for every frame, the painter maintains a `SpecPxCache` [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:143-156](). This cache stores the normalized magnitude values (0.0 to 1.0) for each pixel in the current view. It is invalidated if:
*   The image dimensions change.
*   The scale type (Linear, Log, Mel, Bark, ERB, Period) changes [src/spectrogram/spectrogramtypes.h:12-21]().
*   Gain or Range settings are modified [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:144-150]().

### Color Mapping
The system supports multiple color schemes defined in `SpectrogramColorScheme`: `Roseus`, `Classic`, `Grayscale`, and `InverseGrayscale` [src/spectrogram/spectrogramtypes.h:23-29](). Selection state (time and frequency) influences the color gradient used via `ChooseColorSet` [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:65-72]().

Sources: [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:4-172](), [src/spectrogram/spectrogramtypes.h:12-36](), [src/spectrogram/internal/au3/SpectrumCache.cpp:79-96]()

## Frequency Selection and Interaction

Spectral selection allows users to select specific frequency ranges rather than just time ranges.

### FrequencySelectionController
This controller manages the `FrequencySelection` object, which tracks the `startFrequency`, `endFrequency`, and `centerFrequency` [src/spectrogram/spectrogramtypes.h:76-101](). It works in tandem with the `FrequencySelectionRestorer` to persist selections across sessions [src/spectrogram/spectrogrammodule.cpp:104-105]().

### SelectionViewController
The `SelectionViewController` in the `projectscene` module coordinates mouse events for spectral selection.
*   **`onPressed`**: Detects if a click occurs within a spectrogram area and initializes a `SpectrogramHit` [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:38-106]().
*   **`onPositionChanged`**: If spectral selection is active, it calls `frequencySelectionController()->beginSelection()` and updates the frequency edges [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:115-127]().
*   **`startSelectionVerticalResize`**: Initiates a vertical resize of the spectral selection [src/projectscene/view/tracksitemsview/selectionviewcontroller.h:68]().
*   **`updateSelectionVerticalResize`**: Updates the spectral selection during a vertical resize [src/projectscene/view/tracksitemsview/selectionviewcontroller.h:69]().

### ChannelSpectralSelectionModel
This QML-facing model provides the data for the spectral selection marquee.
*   **Peak Finding**: When dragging the center frequency, it uses an `IPeakFinder` (created via `Au3PeakFinderFactory`) to snap to local spectral peaks [src/spectrogram/view/channelspectralselectionmodel.cpp:154-181]().
*   **Coordinate Conversion**: Provides `positionToFrequency` and `frequencyToPosition` helpers using the `NumberScale` and current track configuration [src/spectrogram/view/channelspectralselectionmodel.cpp:32-40]().
*   **`onHoveringPositionChanged`**: Updates the ruler guide frequency when the mouse hovers over the spectrogram [src/spectrogram/view/channelspectralselectionmodel.cpp:183-190]().

Sources: [src/spectrogram/spectrogramtypes.h:52-120](), [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:38-127](), [src/spectrogram/view/channelspectralselectionmodel.cpp:154-181](), [src/projectscene/view/tracksitemsview/selectionviewcontroller.h:68-69](), [src/spectrogram/view/channelspectralselectionmodel.cpp:183-190]()

## UI and Integration

The spectrogram view is integrated into the main track view via QML components and specialized rulers.

### SpectrogramChannelRuler
The vertical ruler for spectrograms is implemented in `SpectrogramChannelRuler.qml` [src/spectrogram/qml/Audacity/Spectrogram/SpectrogramChannelRuler.qml]() and backed by `SpectrogramChannelRulerModel` [src/spectrogram/spectrogrammodule.cpp:74](). It displays frequency scales based on the selected `SpectrogramScale`.

### Settings and Configuration
Spectrogram settings can be applied globally or per-track:
*   **`GlobalSpectrogramSettingsModel`**: Manages application-wide defaults [src/spectrogram/spectrogrammodule.cpp:67]().
*   **`TrackSpectrogramSettingsModel`**: Handles track-specific overrides [src/spectrogram/spectrogrammodule.cpp:76]().
*   **`Au3SpectrogramSettings`**: The backend structure that holds FFT window size, window type (Hann, Hamming, etc.), and algorithm choice (Frequencies, Reassignment, Pitch) [src/spectrogram/internal/au3/au3spectrogramsettings.h:43-51](). It handles XML persistence and track attachment [src/spectrogram/internal/au3/au3spectrogramsettings.cpp:122-180]().

### Component Mapping
The following diagram maps the QML UI components to their C++ controller and model implementations.

**UI to Code Entity Mapping**
```mermaid
graph LR
    subgraph "QML Layer (Audacity.Spectrogram)"
        UI_VIEW["ClipChannelSpectrogramView"]
        UI_CONT["ChannelSpectralSelectionContainer.qml"]
        UI_RULER["SpectrogramChannelRuler.qml"]
        UI_MARQUEE["MarqueeSelection.qml"]
    end

    subgraph "Model / Controller Layer"
        M_SEL["ChannelSpectralSelectionModel"]
        M_RULER["SpectrogramChannelRulerModel"]
        M_SET["TrackSpectrogramSettingsModel"]
        C_ACT["SpectrogramActionsController"]
        C_FS["FrequencySelectionController"]
        C_SEL_VIEW["SelectionViewController"]
    end

    subgraph "Service Layer"
        S_PAINT["ISpectrogramPainter (Au3SpectrogramPainter)"]
        S_SERV["ISpectrogramService (SpectrogramService)"]
        S_VIEW_SERV["ISpectrogramViewService (SpectrogramViewService)"]
    end

    UI_VIEW --> S_PAINT
    UI_CONT --> M_SEL
    M_SEL --> C_FS
    M_SEL --> S_SERV
    M_SEL --> S_VIEW_SERV
    UI_RULER --> M_RULER
    C_ACT --> S_SERV
    UI_CONT -- "onPressed, onPositionChanged, onReleased" --> C_SEL_VIEW
    UI_MARQUEE -- "hitHandle" --> UI_CONT
```
Sources: [src/spectrogram/spectrogrammodule.cpp:63-81](), [src/spectrogram/qml/Audacity/Spectrogram/ChannelSpectralSelectionContainer.qml:83-98](), [src/spectrogram/view/channelspectralselectionmodel.h:44-47](), [src/spectrogram/qml/Audacity/Spectrogram/SpectrogramChannelRuler.qml](), [src/uicomponents/qml/Audacity/UiComponents/components/MarqueeSelection.qml]()

## Key Functions and Classes

| Class/Function | File Path | Description |
| :--- | :--- | :--- |
| `Au3SpectrogramClipChannelPainter::fillImage` | [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:75]() | The primary function for generating the spectrogram image from spectral data. |
| `findValue` | [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:32]() | Helper that determines the intensity value for a specific frequency bin range. |
| `Au3SpectrogramSettings::Get` | [src/spectrogram/internal/au3/au3spectrogramsettings.cpp:57]() | Retrieves the spectrogram settings associated with a specific `WaveTrack` using track attachments. |
| `FrequencySelection::setFrequencyRange` | [src/spectrogram/spectrogramtypes.h:85]() | Updates the spectral selection bounds and recalculates the center frequency. |
| `ComputeSpectrumUsingRealFFTf` | [src/spectrogram/internal/au3/SpectrumCache.cpp:24]() | Low-level FFT application and power-to-dB conversion. |
| `SelectionViewController::onPressed` | [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:38]() | Entry point for handling spectral selection initiation in the track view. |
| `SelectionViewController::onPositionChanged` | [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:131]() | Handles updates to the selection as the mouse moves, including spectral selection. |
| `ChannelSpectralSelectionModel::startCenterFrequencyDrag` | [src/spectrogram/view/channelspectralselectionmodel.cpp:154]() | Initiates the process of dragging the center frequency of a spectral selection. |
| `ChannelSpectralSelectionModel::dragCenterFrequency` | [src/spectrogram/view/channelspectralselectionmodel.cpp:160]() | Updates the center frequency of the spectral selection during a drag operation. |

Sources: [src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.cpp:4-75](), [src/spectrogram/spectrogrammodule.cpp:63-112](), [src/spectrogram/internal/au3/au3spectrogramsettings.cpp:57-65](), [src/spectrogram/internal/au3/SpectrumCache.cpp:24-56](), [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:38](), [src/projectscene/view/tracksitemsview/selectionviewcontroller.cpp:131](), [src/spectrogram/view/channelspectralselectionmodel.cpp:154](), [src/spectrogram/view/channelspectralselectionmodel.cpp:160]()

---

# Page: UI Components and Theming

# UI Components and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/configs/dark.cfg
- src/app/configs/high_contrast_black.cfg
- src/app/configs/high_contrast_white.cfg
- src/app/configs/light.cfg
- src/playback/playback.qrc
- src/playback/qml/Audacity/Playback/components/HorizontalVolumePressureMeter.qml
- src/playback/qml/Audacity/Playback/components/MeterStyle.qml
- src/playback/qml/Audacity/Playback/components/VerticalVolumeSlider.qml
- src/playback/qml/Audacity/Playback/components/VolumeSlider.qml
- src/playback/qml/Audacity/Playback/panels/PlaybackMeterPanel.qml
- src/playback/qml/Audacity/Playback/qmldir
- src/playback/qml/Audacity/Playback/toolbars/PlaybackLevel.qml
- src/playback/qml/Audacity/Playback/toolbars/PlaybackMeterCustomisePopup.qml
- src/playback/view/common/horizontalvolumepressuremeteritem.cpp
- src/playback/view/common/horizontalvolumepressuremeteritem.h
- src/playback/view/common/playbackmetermodel.cpp
- src/playback/view/common/volumepressuremeteritembase.cpp
- src/playback/view/common/volumepressuremeteritembase.h
- src/projectscene/CMakeLists.txt
- src/projectscene/projectscene.qrc
- src/projectscene/projectscenemodule.cpp
- src/projectscene/qml/Audacity/ProjectScene/qmldir
- src/projectscene/qml/Audacity/ProjectScene/statusbar/SelectionStatus.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml
- src/projectscene/qml/Audacity/ProjectScene/trackruler/TrackRulerCustomizePopup.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/ClipPreview.qml
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumePressureMeter.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumeSlider.qml
- src/projectscene/view/trackspanel/volumepressuremeteritem.cpp
- src/projectscene/view/trackspanel/volumepressuremeteritem.h
- src/record/qml/Audacity/Record/RecordLevel.qml
- src/spectrogram/qml/Audacity/Spectrogram/SpectrogramRulerCustomizePopup.qml
- src/uicomponents/CMakeLists.txt
- src/uicomponents/qml/Audacity/UiComponents/components/ArrowMenuButton.qml
- src/uicomponents/qml/Audacity/UiComponents/components/BPM.qml
- src/uicomponents/qml/Audacity/UiComponents/components/Timecode.qml
- src/uicomponents/qml/Audacity/UiComponents/components/TimecodeStartEnd.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/DualFocusBorder.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/NumericField.qml
- src/uicomponents/qml/Audacity/UiComponents/components/internal/NumericView.qml
- src/uicomponents/uicomponentsmodule.cpp

</details>



The Audacity 4 user interface is implemented with a modern Qt/QML framework supplemented by the Muse Framework’s foundational UI services. The `uicomponents` module, located under `src/uicomponents`, provides a rich set of reusable custom QML components specifically designed for audio editing contexts, a flexible theming system that enables coherent visual style switching, and specialized real-time audio level metering.

This page details the architecture and implementation of the UI components module, the theming system and configuration files, the volume pressure meters, and the MeterPanel used for visual audio level display.

---

## Theming System

Audacity 4 supports a sophisticated theming mechanism with multiple style profiles: Light, Dark, and High-Contrast (white and black). Themes are specified via JSON configuration files that define a complete palette of colors, opacity levels, and dimension parameters, enabling the entire UI to dynamically adapt its visual appearance.

### Theme Configuration Files

Themes are stored as JSON `.cfg` files in the `src/app/configs/` directory. Each file contains keys for colors and UI parameters used globally:

| Theme Name             | Config File                         | Key Characteristics                                              |
|------------------------|-----------------------------------|------------------------------------------------------------------|
| Light                  | `light.cfg`                       | Light grey backgrounds (#F8F8F9), high contrast text.           |
| Dark                   | `dark.cfg`                        | Dark tones with charcoal backgrounds (#2F353B), low eye strain. |
| High Contrast White    | `high_contrast_white.cfg`         | Pure white backgrounds with black borders and texts.            |
| High Contrast Black    | `high_contrast_black.cfg`         | Pure black backgrounds with bright yellow/white texts.          |

These JSON files define keys like `background_primary_color`, `accent_color`, `meter_gradient_green_color`, `clip_color_1`... `clip_color_9` for clip coloring, and many others related to UI accents and states. They also specify border widths and opacities for interactive and disabled states.

Example snippet from `light.cfg`:
```json
{
  "background_primary_color": "#F8F8F9",
  "accent_color": "#A09EEF",
  "meter_gradient_green_color": "#50DF46",
  "meter_gradient_yellow_color": "#FFE100",
  "meter_clipped_color": "#EF476F",
  "clip_color_1": "#66A3FF",
  ...
  "border_width": 0,
  "navigation_control_border_width": 2.0
}
```
[sources: src/app/configs/light.cfg:1-118](), [src/app/configs/dark.cfg:1-118]().

### Usage in QML Components

The theming system exposes these values as the `ui.theme` singleton in QML (implemented via `muse::ui::IUiConfiguration` in C++). UI components bind to properties like `ui.theme.background_primary_color` or `ui.theme.meter_gradient_green_color` to apply colors dynamically according to the current theme.

For example, components use colors for backgrounds, stroke outlines, selection highlights, button accent colors, and meter gradients. Complex UI semantics like clip colors use the `ui.theme.extra` dictionary. This layer abstracts all color and style value access, enabling runtime theme changes with full UI updates.

```mermaid
graph TD
    CF["Theme configuration (.cfg files)"]
    Cpp["muse::ui::IUiConfiguration (C++)"]
    Qml["QML components (Timecode, GridPlot, VolumePressureMeter, ToastItem)"]

    CF --> Cpp["Loads JSON and provides theme data"]
    Cpp --> Qml["Exposes 'ui.theme' singleton"]
    Qml -->|Bind to ui.theme.* properties| Qml
```
Sources: [src/app/configs/light.cfg:1-118](), [src/uicomponents/qml/Audacity/UiComponents/components/GridPlot.qml:1-160](), [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumePressureMeter.qml:1-29](), [src/toast/qml/Audacity/Toast/ToastItem.qml:1-190]()

---

## UI Components Module (`uicomponents`)

The `uicomponents` module (declared in `src/uicomponents/CMakeLists.txt`) provides custom QML types and models specializing in UI elements for audio editing and visualization.

### Module Registration

Defined by the class `UiComponentsModule` in `src/uicomponents/uicomponentsmodule.cpp` (not shown fully here), it registers several C++ models and QML components under the `Audacity.UiComponents` QML import.

Notable exported classes include:

- `TimecodeModel`: handles complex time formatting and user-interaction.
- `BPMModel`: for beats-per-minute handling.
- `FrequencyModel`: specialized frequency display.
- `TableSortFilterProxyModel`: base model for UI tables with sorting and filtering.

### Key Custom QML Components

#### Timecode

The Timecode component (e.g., `Timecode.qml` and `TimecodeStartEnd.qml`) handles display and editing of time information essential for audio editing. Features include:

- Several time formats and modes (time points, durations).
- Support for sample rate, tempo, and time signatures.
- Editable time fields with navigation and accessibility integration.

`TimecodeStartEnd.qml` presents a start and end pair with signals to handle user edits and format changes.

[sources: src/uicomponents/qml/Audacity/UiComponents/components/TimecodeStartEnd.qml:1-101]()

#### GridPlot

`GridPlot.qml` renders a flexible grid view for plotting data like effect curves or spectrograms.

Properties:

- `xTicks` and `yTicks`: arrays of tick objects `{ label, position }` specifying axis labels and grid line locations.
- `showGrid`: toggles visibility of grid lines.
- Tick label positioning (`Top`, `Bottom`, `Left`, `Right`).
- Edge alignment of first and last labels.

This component uses theme-defined colors for background and grid lines, allowing consistent look across themes.

[sources: src/uicomponents/qml/Audacity/UiComponents/components/GridPlot.qml:1-161]()

#### NumericView

`NumericView.qml` provides segmented numeric input fields used primarily inside the Timecode component, supporting:

- Display and editing of individual numeric segments (e.g. hours, minutes, seconds).
- Navigation and keyboard interaction.
- Format switching via a dropdown menu (`ArrowMenuButton`).
- Integration with a C++ `NumericModel` backend for value formatting and validation.

[sources: src/uicomponents/qml/Audacity/UiComponents/components/internal/NumericView.qml:1-185]()

#### TrackRulerCustomizePopup

This QML component enables user customization of track ruler appearance and zoom:

- Zoom in/out/reset buttons.
- Selection of ruler formats.
- Checkbox for half-wave display toggle.

Signals emitted inform the parent component of user interaction to apply changes.

[sources: src/projectscene/qml/Audacity/ProjectScene/trackruler/TrackRulerCustomizePopup.qml:1-146]()

---

## Volume Pressure Meters and MeterPanel

Real-time audio level visualization is crucial in an audio editor like Audacity. The `MeterPanel` and associated volume pressure meters visualize signal intensity during playback/recording.

### Base C++ Meter Implementation: `VolumePressureMeterItemBase`

Located in playback's view common source files (`volumepressuremeteritembase.cpp/h`), this abstract class manages:

- Peak and RMS level tracking.
- Clipping detection.
- Time-based recent peak decays with configurable intervals.
- Meter styles: Default, RMS, Gradient.

Key methods:

- `reset()`: Clears meter state to initial values.
- `setCurrentVolumePressure(qreal v)`: Updates current peak level and tracks maximum peaks.
- `updateRecentPeak()`: Implements history tracking of peaks over the recent interval.

The meter state is exposed to QML via derived classes.

[sources: src/playback/view/common/volumepressuremeteritembase.cpp:1-271](), [src/playback/view/common/volumepressuremeteritembase.h]()

### QML Meter Components

- `VolumePressureMeter.qml`: Vertical meter typically used in track headers; uses gradients and peak markers defined from theme colors.
- `HorizontalVolumePressureMeter.qml`: Horizontal variant, commonly found in toolbars such as the playback toolbar.

These components retrieve their colors like `meter_gradient_green_color`, `meter_clipped_color`, and `meter_rms_overlay_color` directly from `ui.theme` for consistent visual theming.

### PlaybackToolBar Integration

The `PlaybackToolBar.qml` (in `src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml`) includes the playback level meter component in the toolbar, binding it to playback state properties to reflect real-time audio levels.

[sources: src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumePressureMeter.qml:1-140](), [src/playback/qml/Audacity/Playback/components/HorizontalVolumePressureMeter.qml](), [src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml:1-214]()

---

## Diagram: Theming and Component Interactions

```mermaid
graph TD

  cfg[/"Theme Config JSON (.cfg files)"/] -->|loads| ThemeCpp["muse::ui::IUiConfiguration (C++)"]
  ThemeCpp -->|exposes as QML singleton| uiTheme["ui.theme (QML)"]

  subgraph UiComponents
    Timecode["Timecode.qml / TimecodeStartEnd.qml"]
    GridPlot["GridPlot.qml"]
    NumericView["NumericView.qml"]
    TrackRulerCustomize["TrackRulerCustomizePopup.qml"]
  end

  subgraph Playback
    VolumePressureMeter["VolumePressureMeter.qml"]
    HorizontalMeter["HorizontalVolumePressureMeter.qml"]
    PlaybackToolBar["PlaybackToolBar.qml"]
  end

  uiTheme --> Timecode
  uiTheme --> GridPlot
  uiTheme --> VolumePressureMeter
  uiTheme --> HorizontalMeter
  uiTheme --> TrackRulerCustomize

  PlaybackToolBar --> HorizontalMeter

  VolumePressureMeter -->|based on| VolumePressureMeterBase["VolumePressureMeterItemBase (C++)"]
  HorizontalMeter --> VolumePressureMeterBase
```

---

## Summary

- Audacity's theming system is driven by JSON config files that define comprehensive UI color palettes and parameters, dynamically exposed to QML as the `ui.theme` singleton for real-time theme switching.
- The `uicomponents` module provides reusable custom QML components specialized for audio editing UI: timecode displays, numeric views, grids, and control popups.
- Audio level visualization is implemented through the `MeterPanel` with `VolumePressureMeterItemBase` in C++ managing volume peaks and clipping, and QML components rendering the meters with visual elements consistent with the current theme.
- Playback and track UI integrate these components to deliver precise and visually coherent audio feedback to users.

---

# References

- Theme Configs: `src/app/configs/light.cfg` [1-118](), `src/app/configs/dark.cfg` [1-118]()
- uicomponents module: `src/uicomponents/CMakeLists.txt` [1-23](), `src/uicomponents/uicomponentsmodule.cpp` [partial]
- Key QML components:
  - `src/uicomponents/qml/Audacity/UiComponents/components/GridPlot.qml` [1-161]()
  - `src/uicomponents/qml/Audacity/UiComponents/components/internal/NumericView.qml` [1-185]()
  - `src/uicomponents/qml/Audacity/UiComponents/components/TimecodeStartEnd.qml` [1-101]()
  - `src/projectscene/qml/Audacity/ProjectScene/trackruler/TrackRulerCustomizePopup.qml` [1-146]()
- Meter components and base:
  - `src/playback/view/common/volumepressuremeteritembase.cpp` [1-271]()
  - `src/playback/view/common/volumepressuremeteritembase.h` []
  - `src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumePressureMeter.qml` []
  - `src/playback/qml/Audacity/Playback/components/HorizontalVolumePressureMeter.qml` []
- Playback toolbar with meter: `src/projectscene/qml/Audacity/ProjectScene/toolbars/PlaybackToolBar.qml` [1-214]()

---

# Page: Cloud and Sharing

# Cloud and Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/au3cloud/CMakeLists.txt
- src/au3cloud/au3clouderrors.h
- src/au3cloud/au3cloudmodule.cpp
- src/au3cloud/au3cloudmodule.h
- src/au3cloud/cloudcommands.h
- src/au3cloud/iau3audiocomservice.h
- src/au3cloud/internal/au3audiocomservice.cpp
- src/au3cloud/internal/au3audiocomservice.h
- src/au3cloud/internal/au3cloudactionscontroller.cpp
- src/au3cloud/internal/au3cloudactionscontroller.h
- src/au3cloud/internal/cloudcommandsregister.cpp
- src/au3cloud/internal/cloudcommandsregister.h
- src/au3cloud/internal/cloudcommandsstate.cpp
- src/au3cloud/internal/cloudcommandsstate.h
- src/au3cloud/internal/clouduiactions.cpp
- src/project/internal/projectactionscontroller.cpp
- src/project/internal/projectactionscontroller.h
- src/project/iprojectfilescontroller.h
- src/project/tests/mocks/projectfilescontrollermock.h
- src/stubs/au3cloud/au3audiocomservicestub.cpp
- src/stubs/au3cloud/au3audiocomservicestub.h
- src/stubs/au3cloud/authorizationstub.cpp
- src/stubs/au3cloud/authorizationstub.h

</details>



Audacity provides deep integration with the **Audio.com** service, enabling users to save projects to the cloud, sync changes across devices, and share audio publicly. This functionality is primarily encapsulated in the `au3cloud` module [src/au3cloud/CMakeLists.txt:5](), which bridges the Qt-based frontend with the legacy Audacity 3 cloud synchronization libraries located in the `au3/` directory.

### High-Level Architecture

The cloud system is built on a layered architecture where the frontend triggers actions that are processed by a dedicated cloud controller, which in turn utilizes a service layer to communicate with the Audio.com backend.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **UI Layer** | QML Views for sign-in, account management, and cloud file browsing. | `AccountModel` [src/au3cloud/view/accountmodel.h](), `SigninAudiocomPage.qml` [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/SigninAudiocomPage.qml](), `HomePage.qml` |
| **Action Layer** | Dispatches cloud-specific commands (save, open, share). | `ProjectActionsController` [src/project/internal/projectactionscontroller.h:36](), `Au3CloudActionsController` [src/au3cloud/internal/au3cloudactionscontroller.h:24]() |
| **Service Layer** | Handles OAuth2, user profiles, and project synchronization logic. | `Au3CloudService` [src/au3cloud/internal/au3cloudservice.h](), `Au3AudioComService` [src/au3cloud/internal/au3audiocomservice.h:33]() |
| **Backend (au3)** | Low-level C++ libraries for network protocols and snapshot management. | `audacity::cloud::audiocom::CloudSyncService` [src/au3cloud/internal/au3audiocomservice.cpp:23]() |

Sources: [src/au3cloud/au3cloudmodule.cpp:32-46](), [src/au3cloud/internal/au3cloudactionscontroller.cpp:25-36](), [src/project/internal/projectactionscontroller.cpp:143-172]()

---

### AudioCom Service Integration

The `Au3AudioComService` acts as the primary interface for cloud operations [src/au3cloud/iau3audiocomservice.h:38-78](). It handles the complexities of project uploads, downloading project lists, and managing local-to-cloud synchronization.

*   **Authentication**: Managed via `Au3CloudService` (exported as `IAuthorization` [src/au3cloud/au3cloudmodule.cpp:42-43]()), which supports user state tracking and clearing caches upon logout.
*   **Synchronization**: Uses snapshots to track project versions. The service manages the lifecycle of `ProjectCloudExtension` objects attached to the underlying `Au3Project` to handle cancellation and sync state [src/au3cloud/internal/au3audiocomservice.cpp:78-90]().
*   **Project I/O**: Integrates with the `ProjectActionsController` to handle `openCloudProject` and `saveProjectToCloud` workflows, mapping cloud project IDs to local file paths [src/project/internal/projectactionscontroller.h:68-75]().

For details on the synchronization logic and API interaction, see **[AudioCom Service Integration](#5.1)**.

#### Cloud Service Entity Map
This diagram maps the high-level service interfaces to their internal implementations and the backend libraries they wrap.

```mermaid
graph TD
    subgraph "Interface Space (au3cloud)"
        IAuth["IAuthorization (iau3authorization.h)"]
        IAudioCom["IAu3AudioComService (iau3audiocomservice.h)"]
    end

    subgraph "Implementation Space (au3cloud/internal)"
        ACS["Au3CloudService (au3cloudservice.h)"]
        AACS["Au3AudioComService (au3audiocomservice.h)"]
        DownloadMgr["DownloadManager (downloadmanager.h)"]
    end

    subgraph "Backend Space (au3/libraries/au3-cloud-audiocom)"
        CSS["CloudSyncService::Get()"]
        CPDB["CloudProjectsDatabase::Get()"]
        OAuthSvc["OAuthService"]
    end

    IAuth --> ACS
    IAudioCom --> AACS
    
    AACS --> DownloadMgr
    AACS --> CSS
    AACS --> CPDB
    ACS --> OAuthSvc
```
Sources: [src/au3cloud/internal/au3audiocomservice.h:33-47](), [src/au3cloud/internal/au3audiocomservice.cpp:22-31](), [src/au3cloud/au3cloudmodule.cpp:39-46]()

---

### Cloud Projects UI

The user interface for cloud features is integrated into the Audacity "Home" page and various dialogs, using the Muse Framework action system for navigation.

*   **Sign-in Flow**: Triggered via `Au3CloudActionsController`, which opens the sign-in dialog and can optionally redirect to a "tour" page on Audio.com [src/au3cloud/internal/au3cloudactionscontroller.cpp:97-107]().
*   **Project Management**: Handled by `AccountModel` [src/au3cloud/view/accountmodel.h]() for user-specific data and view models that interface with `IAu3AudioComService::downloadProjectList` [src/au3cloud/iau3audiocomservice.h:47-48]().
*   **Cloud Save**: The `ProjectActionsController` manages the `saveProjectToCloud` logic [src/project/internal/projectactionscontroller.h:74-75](), which includes handling potential version conflicts or storage limit errors.

For details on the QML components and view models, see **[Cloud Projects UI](#5.2)**.

#### Cloud Action Dispatch Flow
This diagram illustrates how a user action in the UI flows through the dispatch system to the cloud services.

```mermaid
sequenceDiagram
    participant UI as "UI (e.g., SaveToCloudDialog.qml)"
    participant PAC as "ProjectActionsController (projectactionscontroller.h)"
    participant AACS as "Au3AudioComService (au3audiocomservice.h)"
    participant Backend as "CloudSyncService (au3-cloud-audiocom)"

    UI->>PAC: Action: "file-save-to-cloud"
    PAC->>PAC: saveProject(SaveMode::Save, SaveLocationType::Cloud) [src/project/internal/projectactionscontroller.cpp:159]()
    PAC->>PAC: saveProjectToCloud(cloudInfo, uploadMode) [src/project/internal/projectactionscontroller.h:74]()
    PAC->>AACS: uploadProject(project, name, callback, uploadMode) [src/au3cloud/iau3audiocomservice.h:56]()
    AACS->>Backend: CloudSyncService::Get().UploadProject(...) [src/au3cloud/internal/au3audiocomservice.cpp:23]()
    Backend-->>AACS: Result (e.g., ProjectUploadOperation)
    AACS-->>PAC: muse::RetVal<muse::ProgressPtr>
```
Sources: [src/project/internal/projectactionscontroller.cpp:159](), [src/project/internal/projectactionscontroller.h:74-75](), [src/au3cloud/iau3audiocomservice.h:56-58](), [src/au3cloud/internal/au3audiocomservice.cpp:22-24]()

---

### Key Features and Capabilities

| Feature | Implementation Detail |
| :--- | :--- |
| **Pagination Support** | `downloadProjectList` fetches projects in batches to optimize performance [src/au3cloud/iau3audiocomservice.h:47-48](). |
| **Progress Tracking** | Cloud operations return `muse::ProgressPtr` to provide UI feedback during long-running uploads/downloads [src/au3cloud/iau3audiocomservice.h:13-16](). |
| **Error Handling** | Maps backend errors (Forbidden, LimitReached, Conflict) to `au::au3cloud::Err` codes for UI display [src/au3cloud/au3clouderrors.h:12-59](). |
| **Snapshot Sync** | Resumes interrupted uploads using `resumeProjectSync` [src/au3cloud/iau3audiocomservice.h:64]() and `ResumedSnaphotUploadOperation` [src/au3cloud/internal/au3audiocomservice.cpp:36](). |

Sources: [src/au3cloud/iau3audiocomservice.h:45-78](), [src/au3cloud/au3clouderrors.h:10-72]()

---

# Page: AudioCom Service Integration

# AudioCom Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-cloud-audiocom/CloudSyncService.cpp
- au3/libraries/au3-cloud-audiocom/CloudSyncService.h
- au3/libraries/au3-cloud-audiocom/sync/CloudProjectsDatabase.cpp
- au3/libraries/au3-cloud-audiocom/sync/CloudProjectsDatabase.h
- au3/libraries/au3-cloud-audiocom/sync/CloudSyncDTO.cpp
- au3/libraries/au3-cloud-audiocom/sync/CloudSyncDTO.h
- au3/libraries/au3-cloud-audiocom/sync/CloudSyncError.cpp
- au3/libraries/au3-cloud-audiocom/sync/CloudSyncError.h
- au3/libraries/au3-cloud-audiocom/sync/CloudSyncHousekeeper.cpp
- au3/libraries/au3-cloud-audiocom/sync/DataUploader.cpp
- au3/libraries/au3-cloud-audiocom/sync/LocalProjectSnapshot.cpp
- au3/libraries/au3-cloud-audiocom/sync/LocalProjectSnapshot.h
- au3/libraries/au3-cloud-audiocom/sync/MixdownUploader.h
- au3/libraries/au3-cloud-audiocom/sync/RemoteProjectSnapshot.cpp
- au3/libraries/au3-cloud-audiocom/sync/ResumedSnaphotUploadOperation.cpp
- au3/libraries/au3-components/ComponentInterfaceSymbol.h
- au3/libraries/au3-files/FileException.cpp
- au3/libraries/au3-import-export/Import.cpp
- au3/libraries/au3-menus/CommandManager.cpp
- au3/libraries/au3-registries/Registry.cpp
- au3/libraries/au3-strings/TranslatableString.h
- au3/modules/import-export/mod-ffmpeg/ExportFFmpegOptions.cpp
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/SigninAudiocomPage.qml
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/appupdateusageinfopagemodel.cpp
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/appupdateusageinfopagemodel.h
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/signinaudiocompagemodel.cpp
- src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/signinaudiocompagemodel.h
- src/appshell/resources/GoogleLogo.png
- src/au3cloud/CMakeLists.txt
- src/au3cloud/au3clouderrors.h
- src/au3cloud/au3cloudmodule.cpp
- src/au3cloud/au3cloudmodule.h
- src/au3cloud/cloudcommands.h
- src/au3cloud/cloudtypes.h
- src/au3cloud/iau3audiocomservice.h
- src/au3cloud/iauthorization.h
- src/au3cloud/internal/au3audiocomservice.cpp
- src/au3cloud/internal/au3audiocomservice.h
- src/au3cloud/internal/au3audiocomtypeconv.cpp
- src/au3cloud/internal/au3audiocomtypeconv.h
- src/au3cloud/internal/au3cloudactionscontroller.cpp
- src/au3cloud/internal/au3cloudactionscontroller.h
- src/au3cloud/internal/au3cloudservice.cpp
- src/au3cloud/internal/au3cloudservice.h
- src/au3cloud/internal/cloudcommandsregister.cpp
- src/au3cloud/internal/cloudcommandsregister.h
- src/au3cloud/internal/cloudcommandsstate.cpp
- src/au3cloud/internal/cloudcommandsstate.h
- src/au3cloud/internal/clouduiactions.cpp
- src/au3wrap/internal/wxtypes_convert.h
- src/project/internal/projectactionscontroller.cpp
- src/project/internal/projectactionscontroller.h
- src/project/iprojectfilescontroller.h
- src/project/tests/mocks/projectfilescontrollermock.h
- src/stubs/au3cloud/au3audiocomservicestub.cpp
- src/stubs/au3cloud/au3audiocomservicestub.h
- src/stubs/au3cloud/authorizationstub.cpp
- src/stubs/au3cloud/authorizationstub.h

</details>



The `au3cloud` module provides the integration layer between Audacity and the **audio.com** cloud platform. It manages user authentication, project synchronization, audio sharing, and cloud commands. This module acts as a bridge between the Audacity 4 Qt/QML frontend and the underlying `au3-cloud-audiocom` legacy libraries.

## 1. Module Overview

The `au3cloud` module is defined in `src/au3cloud/CMakeLists.txt` and exports core services through the Muse Framework's Dependency Injection (IoC) system (`src/au3cloud/au3cloudmodule.cpp`). It links against `au3wrap`, `au3-import-export`, `au3-network-manager`, `au3-preferences`, `au3-project-file-io`, `Qt6::Network`, `Qt6::NetworkAuth`, and `au3-cloud-audiocom`.

| Service Interface | Implementation | Responsibility |
| :--- | :--- | :--- |
| `IAuthorization` | `Au3CloudService` | Manages OAuth2 flows, sign-in/out, user session state, and account info. |
| `IAu3AudioComService` | `Au3AudioComService` | Handles project uploads, sync operations, list fetching, and audio previews. |
| `ICloudProjectsProvider` | `CloudProjectsProvider` | Provides project data and database connectivity for cloud projects. |
| `IAu3CloudConfiguration` | `Au3CloudConfiguration` | Stores cloud-specific configuration settings. |

**Sources:** [src/au3cloud/CMakeLists.txt:5-73](), [src/au3cloud/au3cloudmodule.cpp:31-48]()

## 2. Authorization and Sign-In Flow

The authorization subsystem handles user authentication via audio.com using OAuth2, supporting social sign-in (e.g., Google) as well as direct email and password registration and login (`src/au3cloud/internal/au3cloudservice.cpp`).

### 2.1. OAuth Implementation & Reply Handler

- **OAuth Server Handler:** `Au3CloudService` utilizes `OAuthHttpServerReplyHandler` (`src/au3cloud/internal/oauthhttpserverreplyhandler.h`) to spin up a local HTTP listener that captures redirect callbacks containing authorization codes from audio.com.
- **Social Sign-In:** Methods like `signInWithSocial` open the default web browser to an OAuth request URL constructed by `Au3CloudService::buildOAuthRequestURL` (`src/au3cloud/internal/au3cloudservice.cpp`).
- **Code Authorization:** Upon receiving the callback code, `Au3CloudService` invokes `audacity::cloud::audiocom::GetOAuthService().AuthorizeCode(...)` to exchange the authorization code for access tokens (`src/au3cloud/internal/au3cloudservice.cpp:121-136`).
- **State Reactive Management:** The service tracks authentication state via `AuthState` (Authorized, Authorizing, or NotAuthorized) wrapped inside `muse::ValCh` (`src/au3cloud/internal/au3cloudservice.h:41`), driving reactive UI components like `SigninAudiocomPage.qml`.

### 2.2. User Data Synchronization

Once an access token is validated, `Au3CloudService` subscribes to `audacity::cloud::audiocom::GetUserService()` (`src/au3cloud/internal/au3cloudservice.cpp:66-98`) to synchronize account metadata:
- Populates `AccountInfo` fields including user ID, user slug, display name, and avatar path (`src/au3cloud/internal/au3cloudservice.cpp:75-79`).
- Notifies observers via `accountInfoChanged()` when user data updates (`src/au3cloud/internal/au3cloudservice.h:39`).

**Sources:** [src/au3cloud/internal/au3cloudservice.cpp:31-178](), [src/au3cloud/internal/au3cloudservice.h:23-64](), [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/SigninAudiocomPage.qml:1-77]()

## 3. AudioCom API Integration, Upload, and Sync Machinery

The `Au3AudioComService` class (`src/au3cloud/internal/au3audiocomservice.h`) manages project synchronization by interfacing directly with the underlying `au3-cloud-audiocom` library components, such as `CloudSyncService`, `ProjectUploadOperation`, and `ResumedSnaphotUploadOperation`.

### 3.1. Upload Planning and Execution

When saving or sharing a project, `Au3AudioComService::uploadProject` evaluates the current project state to determine an appropriate `UploadPlan` (`src/au3cloud/internal/au3audiocomservice.cpp:108-192`):
- **`ProjectUpToDate`**: If the cloud snapshot matches local head and sync status is `Synced`, no upload is needed.
- **`SyncAlreadyInProgress`**: Returns existing progress if a sync is already active.
- **`ResumePendingSnapshot`**: Resumes an interrupted upload using `ResumedSnaphotUploadOperation` if a pending snapshot matches local head (`src/au3cloud/internal/au3audiocomservice.cpp:187`).
- **`StartNewSnapshot`**: Initiates a new snapshot upload via `CloudSyncService` (`src/au3cloud/internal/au3audiocomservice.cpp:171`).

The `uploadProject` function takes a `projectSaveCallback` to ensure local changes are flushed to disk before transmission (`src/au3cloud/internal/au3audiocomservice.cpp:61-62`).

### 3.2. Data Transformation Flow

DTOs from the legacy `au3-cloud-audiocom` library are converted into frontend-compatible structures via `au3audiocomtypeconv.cpp`.

Title: Cloud Data Transformation Flow
```mermaid
graph TD
    subgraph "Legacy Code Entity Space (au3/libraries)"
        A["audacity::cloud::audiocom::sync::PaginatedProjectsResponse"] --> B["audacity::cloud::audiocom::sync::ProjectInfo"]
        C["audacity::cloud::audiocom::sync::PaginatedAudioResponse"] --> D["audacity::cloud::audiocom::sync::AudioInfo"]
    end

    subgraph "Bridge Logic (au3cloud module)"
        B -- "convertFromAu3PaginatedProject" --> E["au::au3cloud::ProjectList::Item"]
        D -- "convertFromAu3CloudAudio" --> F["au::au3cloud::AudioList::Item"]
    end

    subgraph "Frontend Space (src/project/view)"
        E --> G["CloudProjectsModel"]
        F --> H["CloudAudioFilesModel"]
    end
```

**Sources:** [src/au3cloud/internal/au3audiocomservice.cpp:1-260](), [src/au3cloud/internal/au3audiocomservice.h:33-124](), [src/au3cloud/iau3audiocomservice.h:38-79]()

## 4. Cloud URL Handler and Cloud Commands

Cloud actions and URL routing are coordinated by `Au3CloudActionsController` (`src/au3cloud/internal/au3cloudactionscontroller.cpp`) and `CloudUrlHandler` (`src/au3cloud/internal/cloudurlhandler.cpp`).

### 4.1. Command Registration and Routing

- **Command Dispatcher Integration:** `Au3CloudActionsController` registers command requests with the command dispatcher for operations such as opening tour pages, cloud project pages, user profiles, and audio pages (`src/au3cloud/internal/au3cloudactionscontroller.cpp:49-64`).
- **Custom Scheme Registration:** `Au3CloudModule::onInit` registers the custom `audacity://` URL scheme (`src/au3cloud/au3cloudmodule.cpp:62-64`), handled on Windows via `customschemeregistrar.cpp`.
- **Pending URL Queue:** If a user requests a cloud URL while authorization is ongoing (`Authorizing` state), the URL is cached in `m_pendingUrls` and processed once authentication completes (`src/au3cloud/internal/au3cloudactionscontroller.cpp:65-74`).

**Sources:** [src/au3cloud/internal/au3cloudactionscontroller.cpp:38-160](), [src/au3cloud/au3cloudmodule.cpp:57-65]()

## 5. UI Integration and Actions

Cloud operations are triggered through project actions controllers and user interface dialogs.

### 5.1. Action Dispatching and Project Integration

`ProjectActionsController` (`src/project/internal/projectactionscontroller.cpp`) interacts directly with `IAu3AudioComService` to manage cloud saves, audio sharing, and remote project opening:
- **`file-save-to-cloud`**: Triggers project serialization and subsequent cloud upload (`src/project/internal/projectactionscontroller.cpp:159`).
- **`file-share-audio`**: Exports the current project mix and uploads it as an audio file to audio.com (`src/project/internal/projectactionscontroller.cpp:165`).

### 5.2. System Interaction Architecture

Title: AudioCom Service Interaction Architecture
```mermaid
sequenceDiagram
    participant UI as "SaveToCloudDialog.qml"
    participant PAC as "au::project::ProjectActionsController"
    participant ACS as "au::au3cloud::Au3AudioComService"
    participant CSS as "audacity::cloud::audiocom::CloudSyncService"

    UI->>PAC: "saveProject(SaveMode::Save, SaveLocationType::Cloud)"
    PAC->>ACS: "uploadProject(project, name, projectSaveCallback, uploadMode)"
    activate ACS
    ACS->>CSS: "CloudSyncService::Get().UploadProjectSnapshot(...)"
    CSS-->>ACS: "sync::ProjectUploadOperation"
    deactivate ACS
    ACS-->>PAC: "muse::RetVal<muse::ProgressPtr>"
    PAC->>UI: "Update Progress UI"
```

**Sources:** [src/project/internal/projectactionscontroller.cpp:143-173](), [src/au3cloud/internal/au3audiocomservice.cpp:61-64](), [src/au3cloud/internal/au3cloudactionscontroller.cpp:38-107]()

---

# Page: Cloud Projects UI

# Cloud Projects UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- buildscripts/packaging/MacOS/make_dmg.sh
- buildscripts/packaging/Windows/Installer/WIX.template.in
- buildscripts/packaging/Windows/Installer/audacity_file_types.wxi
- buildscripts/packaging/Windows/PortableApps/Other/Source/Readme.txt
- buildscripts/packaging/Windows/PortableApps/appinfo.ini.in
- buildscripts/packaging/Windows/PortableApps/help.html
- buildscripts/packaging/Windows/SetupWindowsPackaging.cmake
- src/appshell/qml/Audacity/AppShell/HomePage/AccountPage.qml
- src/appshell/qml/Audacity/AppShell/HomePage/CloudItem.qml
- src/appshell/qml/Audacity/AppShell/HomePage/HomeMenu.qml
- src/appshell/qml/Audacity/AppShell/HomePage/HomePage.qml
- src/appshell/qml/Audacity/AppShell/SigninAudiocomDialog.qml
- src/au3cloud/view/accountmodel.cpp
- src/au3cloud/view/accountmodel.h
- src/project/qml/Audacity/Project/ProjectsGridView.qml
- src/project/qml/Audacity/Project/ProjectsListView.qml
- src/project/qml/Audacity/Project/ProjectsPage.qml
- src/project/qml/Audacity/Project/SaveToCloudDialog.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/CloudAudioFilesView.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectIndicatorButton.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/DefaultProjectListView.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectListItem.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectThumbnail.qml
- src/project/qml/Audacity/Project/internal/ProjectsPage/RecentProjectsView.qml
- src/project/view/abstractitemmodel.cpp
- src/project/view/abstractitemmodel.h
- src/project/view/cloudaudiofilecontextmenumodel.cpp
- src/project/view/cloudaudiofilecontextmenumodel.h
- src/project/view/cloudaudiofilesmodel.cpp
- src/project/view/cloudaudiofilesmodel.h
- src/project/view/cloudprojectcontextmenumodel.cpp
- src/project/view/cloudprojectcontextmenumodel.h
- src/project/view/cloudprojectsmodel.cpp
- src/project/view/cloudprojectsmodel.h
- src/project/view/newprojectmodel.cpp
- src/project/view/newprojectmodel.h
- src/project/view/recentprojectcontextmenumodel.cpp
- src/project/view/recentprojectsmodel.cpp
- src/project/view/thumbnailloader.cpp
- src/project/view/thumbnailloader.h
- version.cmake

</details>



The **Cloud Projects UI** in Audacity 4 provides the interface for browsing, managing, and opening audio projects and files hosted on the **audio.com** service. It is implemented using a decoupled architecture where QML components in the `project` module interact with C++ View Models, which in turn consume services provided by the `au3cloud` module.

## UI Architecture and Data Flow

The Cloud Projects UI follows a Model-View-Controller (MVC) pattern adapted for Qt/QML. The UI is primarily hosted within `ProjectsPage.qml` [src/project/qml/Audacity/Project/ProjectsPage.qml:32](), which switches between different tabs (`New & recent`, `Cloud projects`, `Cloud audio files`) based on user selection.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity (C++) | Code Entity (QML) |
| :--- | :--- | :--- |
| **Cloud Projects List** | `au::project::CloudProjectsModel` [src/project/view/cloudprojectsmodel.h:19]() | `CloudProjectsView.qml` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml:14]() |
| **Cloud Audio Files** | `au::project::CloudAudioFilesModel` [src/project/view/cloudaudiofilesmodel.h:18]() | `CloudAudioFilesView.qml` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudAudioFilesView.qml:17]() |
| **Cloud Service API** | `au::au3cloud::IAu3AudioComService` [src/project/view/cloudaudiofilesmodel.h:25]() | N/A (Accessed via Model) |
| **Project Thumbnails** | `au::project::ThumbnailLoader` [src/project/view/thumbnailloader.h:22]() | `ProjectThumbnail.qml` [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectThumbnail.qml:28]() |
| **Save Dialog** | N/A | `SaveToCloudDialog.qml` [src/project/qml/Audacity/Project/SaveToCloudDialog.qml:13]() |

Sources: [src/project/view/cloudprojectsmodel.h](), [src/project/view/cloudaudiofilesmodel.h](), [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml](), [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudAudioFilesView.qml](), [src/project/qml/Audacity/Project/SaveToCloudDialog.qml]()

### High-Level Component Interaction

The following diagram illustrates how the QML UI layers interact with underlying C++ models and the AudioCom service.

**Cloud UI Interaction Diagram**
```mermaid
sequenceDiagram
    participant QML as "CloudProjectsView.qml"
    participant Model as "CloudProjectsModel"
    participant Service as "IAu3AudioComService"

    QML->>Model: "load()"
    Model->>Service: "downloadProjectList(BATCH_SIZE, batchNum)"
    Service-->>Model: "au::au3cloud::ProjectList"
    Model->>Model: "beginInsertRows()"
    Model->>Model: "Update m_items (QVariantMap)"
    Model->>Model: "endInsertRows()"
    Model-->>QML: "dataChanged / stateChanged"
    QML->>QML: "Render ProjectGridItem / ProjectListItem"
```
Sources: [src/project/view/cloudprojectsmodel.cpp:25-30](), [src/project/view/cloudprojectsmodel.cpp:116-154]()

## View Models

The view models manage pagination, authorization state handling, and data formatting for the QML layer. They inherit from `AbstractItemModel` [src/project/view/abstractitemmodel.h:12]().

### CloudProjectsModel
This model manages the list of Audacity projects (`.aup4`) stored in the cloud.
- **Initialization and Loading:** The `load()` method [src/project/view/cloudprojectsmodel.cpp:25-31]() sets the model state to `Loading` and invokes `loadItemsIfNecessary()` [src/project/view/cloudprojectsmodel.cpp:99-109](). It connects to `desiredRowCountChanged` to trigger further loading during scrolling [src/project/view/cloudprojectsmodel.cpp:30]().
- **Pagination:** Uses a `BATCH_SIZE` of 20 [src/project/view/cloudprojectsmodel.cpp:17](). It tracks `desiredRowCount` to fetch subsequent batches [src/project/view/cloudprojectsmodel.cpp:84-97]().
- **State Management:** Handles `Fine`, `Loading`, and `Error` states via `state()` [src/project/view/cloudprojectsmodel.h:35-41]().
- **Data Transformation:** Maps `au::au3cloud::ProjectList::Item` into `QVariantMap` containing display roles like `NAME_KEY`, `PATH_KEY`, `TIME_SINCE_MODIFIED_KEY`, and `FILE_SIZE_KEY` [src/project/view/cloudprojectsmodel.cpp:126-144](). It instantiates `CloudProjectContextMenuModel` for item actions [src/project/view/cloudprojectsmodel.cpp:147]().

Sources: [src/project/view/cloudprojectsmodel.cpp](), [src/project/view/cloudprojectsmodel.h]()

### CloudAudioFilesModel
This model manages standalone audio files hosted on audio.com.
- **Initialization and Loading:** The `load()` method [src/project/view/cloudaudiofilesmodel.cpp:24-40]() sets state to `Loading` and triggers `loadItemsIfNecessary()` [src/project/view/cloudaudiofilesmodel.cpp:108-181]().
- **Thumbnail Sync:** Listens to `audioThumbnailFileUpdated()` from `audioComService()` to update local waveform preview cache paths and emits `dataChanged()` [src/project/view/cloudaudiofilesmodel.cpp:31-39]().
- **Metadata Roles:** Provides metadata like `DURATION_KEY` [src/project/view/cloudaudiofilesmodel.cpp:148]() and `FILE_SIZE_KEY` [src/project/view/cloudaudiofilesmodel.cpp:147]().
- **Context Menu:** Assigns a `CloudAudioFileContextMenuModel` instance to each item map [src/project/view/cloudaudiofilesmodel.cpp:156]().

Sources: [src/project/view/cloudaudiofilesmodel.cpp](), [src/project/view/cloudaudiofilesmodel.h]()

## UI Components (QML)

The QML presentation layer provides views, lists, grids, and dialogs.

### ProjectsPage.qml
The top-level view container for recent and cloud projects.
- **Tab Bar:** Houses a `StyledTabBar` [src/project/qml/Audacity/Project/ProjectsPage.qml:124]() mapping index changes to `projectsPageModel.tabIndex` [src/project/qml/Audacity/Project/ProjectsPage.qml:133]().
- **Search & Views:** Includes a `SearchField` [src/project/qml/Audacity/Project/ProjectsPage.qml:101]() and a `RadioButtonGroup` [src/project/qml/Audacity/Project/ProjectsPage.qml:213]() for Grid versus List view switching.

Sources: [src/project/qml/Audacity/Project/ProjectsPage.qml]()

### CloudProjectsView.qml & CloudAudioFilesView.qml
These components wrap list/grid views and handle infinite scrolling:
- **Authorization Checks:** Uses `AccountModel` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml:26]() to check authentication status.
- **Infinite Scrolling:** Monitors `contentY` changes via `Connections` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml:56-62]() and calculates `remainingFullRowsBelowViewport` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml:70-87]() to dynamically update `desiredRowCount` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml:101-125]().

Sources: [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml](), [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudAudioFilesView.qml]()

### ProjectsListView.qml & ProjectsGridView.qml
Generic components providing filtered list and grid presentations.
- **Filtering:** Uses `SortFilterProxyModel` [src/project/qml/Audacity/Project/ProjectsListView.qml:62]() bonded to `searchText`.
- **Delegates:** Employs `ProjectListItem` [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectListItem.qml:12]() and `ProjectGridItem` [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml:30]() as row/card delegates.

Sources: [src/project/qml/Audacity/Project/ProjectsListView.qml]()

### ProjectListItem.qml & ProjectGridItem.qml
- **ProjectListItem:** Implements horizontal column scrolling (`scrollColumnIntoView`) and a structured layout for Name, Modified Date, and Size [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectListItem.qml:21-58]().
- **ProjectGridItem:** Implements a card layout with thumbnail loading, hover/pressed states, and a popup context menu button [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml:78-226]().

Sources: [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectListItem.qml](), [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectGridItem.qml]()

### SaveToCloudDialog.qml
A specialized dialog view for saving projects to audio.com:
- **Account Status Header:** Displays `AccountAvatar` [src/project/qml/Audacity/Project/SaveToCloudDialog.qml:94](), user display name, and a sign-out flat button [src/project/qml/Audacity/Project/SaveToCloudDialog.qml:113]().
- **Project Name Input:** Validates input using `NewProjectModel::isFilenameAllowed()` [src/project/qml/Audacity/Project/SaveToCloudDialog.qml:44]() via `TextInputField` [src/project/qml/Audacity/Project/SaveToCloudDialog.qml:162]().
- **Trigger Handling:** On save confirmation, checks authorization or prompts account creation [src/project/qml/Audacity/Project/SaveToCloudDialog.qml:46-56]().

Sources: [src/project/qml/Audacity/Project/SaveToCloudDialog.qml]()

## Thumbnail Loading and Rendering

Audacity uses `ThumbnailLoader` to generate card previews.

**Thumbnail Logic Entities**
```mermaid
classDiagram
    class ThumbnailLoader {
        +QString path
        +QPixmap thumbnail
        +loadThumbnail()
        -renderFromProject(path)
        -renderWaveformToPixmap(path)
        -renderFromImage(path)
    }
    class ProjectThumbnail {
        +path
        +placeholder
    }

    ProjectThumbnail --* ThumbnailLoader : contains
    ThumbnailLoader ..> IAu3ProjectReader : uses for .aup4
```
Sources: [src/project/view/thumbnailloader.h:22](), [src/project/qml/Audacity/Project/internal/ProjectsPage/ProjectThumbnail.qml:28-52]()

- **Project Previews:** Extracts embedded PNG thumbnails from `.aup4` files using `IAu3ProjectReader` [src/project/view/thumbnailloader.cpp:87-106]().
- **Waveform Previews:** Parses waveform JSON data for cloud audio files [src/project/view/thumbnailloader.cpp:47-85]().

Sources: [src/project/view/thumbnailloader.cpp](), [src/project/view/thumbnailloader.h]()

## Cloud Actions and Operations

User requests are routed through view signals to action controllers.

1.  **Request from UI:** `ProjectsGridView` or `ProjectsListView` emits project action signals [src/project/qml/Audacity/Project/ProjectsListView.qml:43]().
2.  **View Propagation:** `CloudProjectsView.qml` catches `openCloudProjectRequested(projectId)` [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml:166]().
3.  **Action Dispatch:** Context menu models like `CloudProjectContextMenuModel` dispatch named actions such as `cloud-file-open` or `action://cloud/open-project-page` [src/project/view/cloudprojectcontextmenumodel.cpp:12-60]().

Sources: [src/project/view/cloudprojectcontextmenumodel.cpp](), [src/project/qml/Audacity/Project/internal/ProjectsPage/CloudProjectsView.qml]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CHANGELOG.txt
- CONTRIBUTING.md
- INSTALL
- README.md
- buildscripts/ci/linux/ci_build_utests.cmake
- generate_sln.bat
- help/audacity.appdata.xml

</details>



This guide provides an overview for developers who want to build, modify, test, and contribute to Audacity. As Audacity transitions to version 4 with a Qt/QML frontend and a legacy C++ backend (`au3/`), developer workflows combine modern CMake configuration with multi-platform IDE setups. For detailed, step-by-step instructions, see the child pages:
- [Building Audacity](#6.1) — Detailed CMake flags, dependency management, and configuration options.
- [Platform-Specific Development](#6.2) — OS-specific IDE configurations, packaging, and CI workflows.
- [Testing](#6.3) — Unit testing infrastructure, gmock patterns, and testflow scripting.
- [Project Evolution and Features](#6.4) — Version history, migration paths, and contribution guidelines.

Sources: [README.md:7-9](), [BUILDING.md:1-3]()

---

## 6.1. Building Audacity

Building Audacity requires Git, CMake 3.24+, Ninja, a modern C++ compiler (MSVC 2022, GCC, or Clang), and Qt 6.10+ with required modules (`qt5compat`, `qtnetworkauth`, `qtshadertools`) [BUILDING.md:5-16](). Developers can clone the repository with submodules using `git clone --recurse-submodules https://github.com/audacity/audacity.git` [BUILDING.md:27-29]().

On Windows, developers can use the `generate_sln.bat` helper script to automatically configure a Visual Studio solution in the `build/` directory and build the `install` target [generate_sln.bat:3-26](). Alternatively, standard command-line CMake or Qt Creator can be used across platforms [BUILDING.md:45-60]().

```mermaid
graph TD
    Root["RootWorkspace"] --> CMakeLists["CMakeLists.txt"]
    CMakeLists --> SetupConfig["SetupConfigure.cmake"]
    CMakeLists --> BuildScripts["buildscripts/"]
    BuildScripts --> GenSln["generate_sln.bat"]
    GenSln --> VSBuild["audacity.sln"]
```
*Diagram 1: Build Configuration and Orchestration Flow mapping natural language build actions to CMake and batch script entities.*

Sources: [BUILDING.md:5-64](), [generate_sln.bat:1-34]()

For comprehensive details on configuration flags (`AU_BUILD_*`), preset configurations, and dependency consumption modes, see [Building Audacity](#6.1).

---

## 6.2. Platform-Specific Development

Platform development encompasses IDE setup across Windows, macOS, Linux, and BSD. Supported developer environments include Qt Creator, Visual Studio, and VSCode via workspace settings in `.vscode/` [BUILDING.md:45-86]().

The CI infrastructure leverages modular scripts inside `buildscripts/ci/` to handle continuous integration builds, static analysis, and packaging (such as AppImage, MSI, and DMG bundles) [buildscripts/ci/linux/ci_build_utests.cmake:10-68](). Code signing, notarization scripts (`buildscripts/ci/macos/notarize.sh`), and macOS bundle configurations are integrated into release workflows.

For complete documentation on IDE configuration, platform dependencies, and packaging pipelines, see [Platform-Specific Development](#6.2).

Sources: [BUILDING.md:45-86](), [buildscripts/ci/linux/ci_build_utests.cmake:1-75]()

---

## 6.3. Testing

Audacity features a robust testing infrastructure covering unit tests located in `au3/tests/` and `src/*/tests/`, using a gmock-based mocking pattern. Test execution is orchestrated via CMake options such as `MUSE_ENABLE_UNIT_TESTS` and specialized CI build scripts like `buildscripts/ci/linux/ci_build_utests.cmake` [buildscripts/ci/linux/ci_build_utests.cmake:57-65]().

Additionally, the testflow scripting framework (located in `share/testflowscripts/`) enables end-to-end automation and functional verification. CI pipelines enforce code style checks and automated unit test validation on pull requests.

```mermaid
graph TD
    TestRunner["CI Test Orchestrator"] --> UTestConfig["buildscripts/ci/linux/ci_build_utests.cmake"]
    UTestConfig --> CMakeExec["cmake -DBUILD_CONFIGURATION=UTEST"]
    CMakeExec --> UnitTests["src/*/tests/ & au3/tests/"]
    UnitTests --> TestFlow["share/testflowscripts/"]
```
*Diagram 2: Testing and Automation Architecture mapping CI test execution scripts to unit test suites and testflow scripts.*

Sources: [buildscripts/ci/linux/ci_build_utests.cmake:57-70]()

For full details on writing mocks, running unit tests, and configuring test environments, see [Testing](#6.3).

---

## 6.4. Project Evolution and Features

Audacity is undergoing a major architectural evolution, moving from Audacity 3 to Audacity 4 with a redesigned Qt/QML UI and refactored clip-editing workflows [README.md:7-9](), [CHANGELOG.txt:3-7](). 

Historical version changes and bug fixes are tracked in `CHANGELOG.txt` [CHANGELOG.txt:1-13](). Contribution guidelines, Code of Conduct, Contributor License Agreement (CLA) requirements, and issue reporting standards are outlined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-12](). Desktop application metadata and release history are maintained in `help/audacity.appdata.xml` [help/audacity.appdata.xml:1-44]().

Sources: [README.md:7-15](), [CHANGELOG.txt:1-10](), [CONTRIBUTING.md:1-33](), [help/audacity.appdata.xml:1-44]()

For detailed contribution workflows, version history, and migration guides, see [Project Evolution and Features](#6.4).

---

# Page: Building Audacity

# Building Audacity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CHANGELOG.txt
- CMakeLists.txt
- CONTRIBUTING.md
- INSTALL
- SetupConfigure.cmake
- au3/au3defs.cmake
- au3/libraries/CMakeLists.txt
- au3/libraries/au3-utility/PackedArray.h
- au3/libraries/au3-vst3/AudacityVst3HostApplication.cpp
- au3/libraries/au3-wave-track-settings/CMakeLists.txt
- au3/modules/import-export/RegisterExportPlugins.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.h
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- buildscripts/cmake/DependencyManifest.cmake
- buildscripts/cmake/SetupDependencies.cmake
- ci_build.cmake
- generate_sln.bat
- help/CMakeLists.txt
- help/audacity.appdata.xml
- images/CMakeLists.txt
- share/CMakeLists.txt
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp
- src/au3wrap/CMakeLists.txt
- src/au3wrap/au3wrapDefs.cmake

</details>



## Purpose and Scope

This page provides step-by-step instructions for building Audacity from source using CMake. It covers prerequisite installation, source code setup, build configuration options (including `AU_BUILD_*` flags, `AU4_BUILD_CONFIGURATION`, and `AU4_BUILD_MODE`), dependency management via `SetupDependencies.cmake` [buildscripts/cmake/SetupDependencies.cmake:1-33](), build workflows for Windows (`generate_sln.bat`), macOS, and Linux, and the internal architecture of the build system. Audacity 4 utilizes a modular architecture where a Qt/QML frontend interacts with the legacy Audacity 3 backend via the `au3wrap` bridge layer [src/CMakeLists.txt:28]().

Sources: `[src/CMakeLists.txt:21-78](), [BUILDING.md:1-65](), [buildscripts/cmake/SetupDependencies.cmake:1-33]()`

---

## Prerequisites and Dependencies

### Required Tools

The following tools must be installed and available in your system `PATH`:

| Tool | Minimum Version | Purpose | Code Reference |
|------|----------------|---------|----------------|
| Git | Any recent | Source code and submodule management | `[BUILDING.md:7]()` |
| CMake | 3.24+ | Build system generator | `[CMakeLists.txt:7]()` |
| Ninja | Any | Recommended build tool/generator | `[BUILDING.md:10]()` |
| C++ Compiler | C++20 support | Code compilation (MSVC, GCC, or Clang) | `[CMakeLists.txt:13-14]()` |
| Qt | 6.2.4+ (6.10 tested) | UI framework and core libraries | `[BUILDING.md:12]()` |

### Required Qt Modules

Qt must be installed with the following additional components:
- `Qt 5 Compatibility Module`
- `Qt Network Authorization`
- `Qt Shader Tools`
- `Qt State Machines`

Sources: `[BUILDING.md:12-17]()`

### External Dependencies and Consumption Modes

Audacity relies on third-party libraries managed through `SetupDependencies.cmake` and `DependencyManifest.cmake`. Dependencies are fetched or consumed via external targets (using the `muse_deps` submodule infrastructure).

- **Audio I/O & Formats:** `portaudio`, `libsndfile`, `flac`, `vorbis`, `ogg`, `opus`, `mpg123`, `wavpack`, `lame`.
- **Core Utilities:** `wxwidgets` (compatibility layer), `expat`, `sqlite`, `zlib`.
- **Processing:** `soxr`, `pffft`, `soundtouch`, `sbsms`.

Sources: `[buildscripts/cmake/SetupDependencies.cmake:1-33](), [buildscripts/cmake/DependencyManifest.cmake:1-56](), [src/au3wrap/CMakeLists.txt:65-82]()`

---

## Source Code Setup

### Clone the Repository and Submodules

To retrieve the Audacity source code along with all required submodules (including `muse` and `muse_deps`), run the recursive clone command:

```bash
git clone --recurse-submodules https://github.com/audacity/audacity.git
cd audacity
```

If submodules were omitted during cloning, initialize them manually:
```bash
git submodule update --init --recursive
```

Sources: `[BUILDING.md:27-30](), [buildscripts/cmake/SetupDependencies.cmake:7-10]()`

---

## Build Configuration Options

Configuration variables and flags are declared in the root `CMakeLists.txt` [CMakeLists.txt:51-160]() and processed via `SetupConfigure.cmake` [SetupConfigure.cmake:24-173]().

### Build Configuration Type (`AU4_BUILD_CONFIGURATION`)

Controls the target application type [CMakeLists.txt:51-55]():

| Value | Description |
|-------|-------------|
| `app` (default) | Standard desktop application. |
| `app-portable` | Portable version for Windows (PortableApps.com format). |
| `utest` | Optimized for unit tests (CI execution). |

### Build Mode (`AU4_BUILD_MODE`)

Controls optimization levels, unstable feature gates, and release channels [CMakeLists.txt:57-61]():

| Value | Description |
|-------|-------------|
| `dev` (default) | Development and nightly builds (enables debug logging & profiler hooks). |
| `testing` | Alpha, Beta, and RC test versions. |
| `release` | Stable production releases (disables TestFlow and unstable flags). |

### Module Build Flags (`AU_BUILD_*`)

Individual functional modules in `src/` can be toggled using CMake options [CMakeLists.txt:66-88]():

| Flag | Default | Target Directory / Module |
|------|---------|---------------------------|
| `AU_BUILD_APPSHELL_MODULE` | ON | `src/appshell/` [src/CMakeLists.txt:22-24]() |
| `AU_BUILD_PROJECTSCENE_MODULE` | ON | `src/projectscene/` [src/CMakeLists.txt:42-44]() |
| `AU_BUILD_PLAYBACK_MODULE` | ON | `src/playback/` & `src/au3audio/` [src/CMakeLists.txt:57-60]() |
| `AU_BUILD_RECORD_MODULE` | ON | `src/record/` [src/CMakeLists.txt:62-64]() |
| `AU_BUILD_EFFECTS_MODULE` | ON | `src/effects/` [src/CMakeLists.txt:66-68]() |
| `AU_BUILD_CLOUD_AUDIOCOM` | ON | `src/au3cloud/` [src/CMakeLists.txt:31-33]() |
| `AU_BUILD_USAGEINFO_MODULE` | ON | `src/usageinfo/` [src/CMakeLists.txt:38-40]() |

### Plugin Format Support

| Flag | Default | Description |
|------|---------|-------------|
| `AU_MODULE_EFFECTS_VST` | ON | VST3 plug-in host support [CMakeLists.txt:89]() |
| `AU_MODULE_EFFECTS_NYQUIST` | ON | Nyquist scripting effects engine [CMakeLists.txt:90]() |
| `AU_MODULE_EFFECTS_LV2` | ON (Linux) | LV2 plug-in host support [CMakeLists.txt:92-94]() |
| `AU_MODULE_EFFECTS_AUDIO_UNIT` | ON (macOS) | Audio Unit host support [CMakeLists.txt:96-98]() |

### Additional Configuration Options

| Flag | Default | Description |
|------|---------|-------------|
| `AU_USE_SBSMS` | ON | Build with SBSMS support for time-stretching [CMakeLists.txt:101]() |
| `AU_USE_SOUNDTOUCH` | ON | Build with SoundTouch support for pitch/tempo [CMakeLists.txt:102]() |
| `AU_USE_LIBCURL` | OFF | Use `libcurl` for HTTP requests [CMakeLists.txt:105]() |
| `AU_LOAD_TIMETRACK` | OFF | Load time track from Audacity 3 projects [CMakeLists.txt:108]() |
| `AU_USE_PORTMIXER` | ON | Use PortMixer for audio device management [CMakeLists.txt:111]() |
| `AU_RUN_LRELEASE` | ON | Generate `.qm` files for localization [CMakeLists.txt:150]() |
| `MUSE_COMPILE_USE_UNITY` | ON | Use Unity builds to accelerate compilation [CMakeLists.txt:158]() |
| `MUSE_COMPILE_USE_CCACHE` | ON | Attempt to use `ccache` [CMakeLists.txt:159]() |

Sources: `[CMakeLists.txt:51-160](), [SetupConfigure.cmake:20-173]()`

---

## Build Methods

### Command Line (CMake & Ninja)

Standard CMake workflow using Ninja as the generator [BUILDING.md:53-60](), as automated by CI scripts (`ci_build.cmake`):

```bash
cmake -S . -B build/ -G Ninja -DAU4_BUILD_MODE=dev -DAU4_BUILD_CONFIGURATION=app
cmake --build build/
cmake --install build/
```

Sources: `[BUILDING.md:51-60](), [ci_build.cmake:64-135]()`

### Windows Helper: `generate_sln.bat`

On Windows, the root-level script `generate_sln.bat` bootstraps the build environment, creates a Visual Studio solution in the `build/` directory, and triggers the installation target [BUILDING.md:62-64]():

1. Double-click or execute `generate_sln.bat` in the repository root.
2. Open `./build/audacity.sln` in Visual Studio.
3. Set the startup project and press `F5` to debug.

Sources: `[BUILDING.md:62-65](), [generate_sln.bat:1-10]()`

### IDE Integration (QtCreator & VSCode)

- **QtCreator:** Open the root `CMakeLists.txt` directly, select the auto-detected Qt kit, and click Build [BUILDING.md:44-49]().
- **VSCode:** Open `.vscode/audacity.code-workspace`, install recommended extensions, configure via CMake Tools, and press `F5` [BUILDING.md:66-87]().

Sources: `[BUILDING.md:44-87]()`

---

## Build System Architecture

The build orchestration integrates the top-level CMake definitions, Muse Framework configuration routines, dependency manifests, and legacy Audacity 3 library closures.

### Configuration Flow Diagram

This diagram bridges the build configuration scripts (`CMakeLists.txt`, `SetupConfigure.cmake`, `SetupDependencies.cmake`) to their functional execution paths.

```mermaid
graph TD
    Root["CMakeLists.txt"] --> SetupConfig["SetupConfigure.cmake"]
    Root --> SetupDeps["buildscripts/cmake/SetupDependencies.cmake"]
    Root --> SetupBuild["SetupBuildEnvironment.cmake"]
    
    SetupDeps --> DepManifest["buildscripts/cmake/DependencyManifest.cmake"]
    SetupDeps --> ExtDeps["muse_deps/buildtools/manifest.cmake"]
    
    SetupConfig --> AppConfig["src/app/app_config.h.in"]
    
    Root --> SrcDir["src/CMakeLists.txt"]
    SrcDir --> AppShell["src/appshell"]
    SrcDir --> Au3Wrap["src/au3wrap/CMakeLists.txt"]
    Au3Wrap --> Au3Libs["au3/libraries/CMakeLists.txt"]
```
Sources: `[CMakeLists.txt:30-183](), [SetupConfigure.cmake:20-173](), [buildscripts/cmake/SetupDependencies.cmake:1-33](), [src/au3wrap/CMakeLists.txt:21-90]()`

### Component Linking and Target Closure

The target executable links frontend modules and bridges them to legacy Audacity 3 libraries (`AU3_LIBRARIES_LIST`) via `src/au3wrap` [src/au3wrap/CMakeLists.txt:96-109]().

```mermaid
graph LR
    AppMain["src/app/main.cpp"] --> GuiApp["src/app/guiapp.cpp"]
    GuiApp --> AppShell["src/appshell"]
    AppShell --> ProjectModule["src/project"]
    ProjectModule --> Au3WrapModule["src/au3wrap/au3wrapmodule.cpp"]
    
    Au3WrapModule --> DomConv["src/au3wrap/internal/domconverter.cpp"]
    Au3WrapModule --> DomAcc["src/au3wrap/internal/domaccessor.cpp"]
    
    Au3WrapModule --> Au3LibsList["au3/libraries/CMakeLists.txt"]
    
    Au3LibsList --> Au3Project["au3-project"]
    Au3LibsList --> Au3WaveTrack["au3-wave-track"]
    Au3LibsList --> Au3AudioIO["au3-audio-io"]
    Au3LibsList --> Au3ImportExport["au3-import-export"]
```
Sources: `[src/CMakeLists.txt:77-78](), [src/au3wrap/CMakeLists.txt:21-135](), [au3/libraries/CMakeLists.txt:26-154]()`

---

## Build Optimizations

To manage compilation overhead across the large hybrid codebase, Audacity employs:
- **Unity Builds (`MUSE_COMPILE_USE_UNITY`):** Merges C++ translation units per module to reduce parsing overhead [CMakeLists.txt:158]().
- **CCache (`MUSE_COMPILE_USE_CCACHE`):** Caches compilation outputs automatically when present in `PATH` [CMakeLists.txt:159]().
- **Ninja Generator:** Speeds up parallel dependency scanning and incremental execution compared to native IDE generators [BUILDING.md:10]().

Sources: `[CMakeLists.txt:158-160](), [BUILDING.md:10]()`

---

# Page: Platform-Specific Development

# Platform-Specific Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/au4_build_linux.yml
- .github/workflows/au4_build_macos.yml
- .github/workflows/au4_build_windows.yml
- .github/workflows/au4_check_codestyle.yml
- .github/workflows/au4_check_submodules.yml
- .github/workflows/au4_check_unit_tests.yml
- .github/workflows/au4_deps_matrix.yml
- .github/workflows/au4_testflow.yml
- .github/workflows/au4_update_learn_playlists.yml
- .github/workflows/cleanup_ccache.yml
- .github/workflows/translate_lupdate.yml
- .github/workflows/translate_tx_pull_to_s3.yml
- .github/workflows/translate_tx_push.yml
- .vscode/audacity.code-workspace
- .vscode/c_cpp_properties.json
- .vscode/extensions.json
- .vscode/launch.json
- .vscode/tasks.json
- CMakePresets.json
- au3/libraries/au3-exceptions/AudacityException.h
- au3/libraries/au3-track/Track.cpp
- au3/libraries/au3-track/Track.h
- buildscripts/ci/checkcodestyle/check_qml_codestyle.cmake
- buildscripts/ci/linux/check_self_contained.sh
- buildscripts/ci/linux/make_appimage.sh
- buildscripts/ci/linux/package.cmake
- buildscripts/ci/linux/setup.sh
- buildscripts/ci/macos/package.cmake
- buildscripts/ci/macos/setup.sh
- buildscripts/ci/tools/list_testflow_scripts.sh
- buildscripts/ci/tools/run_testflow_case.sh
- buildscripts/ci/translation/s3_packandsend.py
- buildscripts/ci/translation/s3_packandsend.sh
- buildscripts/ci/windows/PfxSign.ps1
- buildscripts/ci/windows/ci_all.cmake
- buildscripts/ci/windows/package.cmake
- buildscripts/cmake/SetupDevEnvironment.cmake
- buildscripts/packaging/MacOS/make_dmg.sh
- buildscripts/packaging/Windows/Installer/WIX.template.in
- buildscripts/packaging/Windows/Installer/audacity_file_types.wxi
- buildscripts/packaging/Windows/PortableApps/Other/Source/Readme.txt
- buildscripts/packaging/Windows/PortableApps/appinfo.ini.in
- buildscripts/packaging/Windows/PortableApps/help.html
- buildscripts/packaging/Windows/SetupWindowsPackaging.cmake
- buildscripts/packaging/prune_qt_runtime.cmake
- buildscripts/tools/run_testflow.sh
- share/testflowscripts/TC1.3_Workspaces.js
- share/testflowscripts/TC1.5_Effects_Shortcut.js
- share/testflowscripts/disabled.json
- share/testflowscripts/steps/Navigation.js
- share/testflowscripts/steps/Shortcut.js
- share/testflowscripts/steps/Toolbars.js
- src/appshell/qml/Audacity/AppShell/HomePage/AccountPage.qml
- src/appshell/qml/Audacity/AppShell/HomePage/CloudItem.qml
- src/appshell/qml/Audacity/AppShell/HomePage/HomeMenu.qml
- src/appshell/qml/Audacity/AppShell/HomePage/HomePage.qml
- src/appshell/qml/Audacity/AppShell/SigninAudiocomDialog.qml
- src/au3cloud/view/accountmodel.h
- src/project/qml/Audacity/Project/SaveToCloudDialog.qml
- src/project/view/newprojectmodel.cpp
- src/project/view/newprojectmodel.h
- src/projectscene/internal/au3/trackheightattachment.cpp
- src/projectscene/internal/au3/trackheightattachment.h
- version.cmake

</details>



## Purpose and Scope

This document covers platform-specific build configurations, toolchains, packaging mechanisms, and development practices for Windows, macOS, and Linux. It explains how Audacity 4's CMake build system adapts to each platform's unique requirements, including compiler settings, binary architectures, plugin formats, and distribution packaging.

For general build instructions and dependencies, see [Building Audacity](#6.1). For the overall module organization and build system structure, see [Build System and Configuration](#2.1).

Sources: [buildscripts/cmake/SetupDevEnvironment.cmake](), [.github/workflows/au4_build_windows.yml](), [.github/workflows/au4_build_macos.yml](), [.github/workflows/au4_build_linux.yml]()

---

## Platform Architecture Overview

Audacity 4 maintains a cross-platform core built on C++17 and Qt 6.10.1+, with platform-specific adaptations for Windows, macOS, and Linux. The build system uses CMake variables (`OS_IS_WIN`, `OS_IS_MAC`, `OS_IS_LIN`) set by `GetPlatformInfo.cmake` to conditionally enable platform-specific toolchains, plugin formats, and packaging mechanisms.

### Platform Configuration & CI Pipeline Bridge

```mermaid
graph TB
    subgraph NaturalLanguage["Platform Configuration & CI Pipelines"]
        Win["Windows Build"]
        Mac["macOS Build"]
        Lin["Linux Build"]
    end
    subgraph CodeSpace["Code Entities & Workflows"]
        WinWorkflow[".github/workflows/au4_build_windows.yml"]
        MacWorkflow[".github/workflows/au4_build_macos.yml"]
        LinWorkflow[".github/workflows/au4_build_linux.yml"]
        WinWinController["WinFramelessWindowController"]
        LinAppImage["make_appimage.sh"]
    end
    Win --> WinWorkflow
    WinWorkflow --> WinWinController
    Mac --> MacWorkflow
    Lin --> LinWorkflow
    LinWorkflow --> LinAppImage
```

Sources: [.github/workflows/au4_build_windows.yml:58-65](), [.github/workflows/au4_build_macos.yml:60-68](), [.github/workflows/au4_build_linux.yml:58-65]()

---

## Windows Development

### Toolchain and CI Setup
Windows development is standardized on Microsoft Visual Studio 2022. The CI environment uses the `windows-2022` runner and automates the build via specialized CMake scripts and GitHub actions workflows [.github/workflows/au4_build_windows.yml:63]().

**Windows Build and Environment Flow**

```mermaid
graph TD
    Start["au4_build_windows.yml"]
    QtInstall["jurplel/install-qt-action<br/>arch: win64_msvc2022_64"]
    PackageCMake["buildscripts/ci/windows/package.cmake"]
    
    Start --> QtInstall
    QtInstall --> PackageCMake
```

### Native Integration
Windows-specific UI features, such as frameless windows with native shadows and snapping support, are implemented in `WinFramelessWindowController`. This class interacts directly with the Windows API (`HWND`, `DWM`) to remove the standard window frame while maintaining native behavior.

| Feature | Implementation Detail |
|---------|-----------------------|
| **Window Frame** | `WS_POPUP` \| `WS_CAPTION` \| `WS_THICKFRAME` via `SetWindowLongPtr` [src/appshell/internal/platform/win/winframelesswindowcontroller.cpp:65-67]() |
| **Shadows** | `DwmExtendFrameIntoClientArea` [src/appshell/internal/platform/win/winframelesswindowcontroller.cpp:70]() |
| **Maximized State** | Handled via `WM_NCCALCSIZE` to respect taskbar autohide [src/appshell/internal/platform/win/winframelesswindowcontroller.cpp:151-176]() |

Sources: [.github/workflows/au4_build_windows.yml:1-182](), [buildscripts/ci/windows/package.cmake:1-87]()

---

## macOS Development

### Universal Binary and Notarization
macOS builds are configured to produce universal binaries (`x86_64` and `arm64`) to support both Intel and Apple Silicon Macs natively [.github/workflows/au4_build_macos.yml:63-67]().

**macOS Packaging and Signing Pipeline**

```mermaid
graph TB
    Build["au4_build_macos.yml"]
    Package["buildscripts/ci/macos/package.cmake"]
    Notarize["notarization_step"]
    
    Build --> Package
    Package --> Notarize
```

**Platform-Specific Considerations:**
- **Notarization:** Required for distribution. The notarization script is invoked when `BUILD_MODE` is not `devel_build` and credentials are provided [.github/workflows/au4_build_macos.yml:101-111]().
- **Architectures:** The CI pipeline explicitly generates symbols for `x86_64`, `arm64`, and universal configurations [.github/workflows/au4_build_macos.yml:63-67]().

Sources: [.github/workflows/au4_build_macos.yml:1-182]()

---

## Linux Development

### AppImage and Build Acceleration
Linux development focuses on AppImage packaging for cross-distribution compatibility and utilizes `ccache` heavily to optimize build times in CI [.github/workflows/au4_build_linux.yml:170-180]().

**Linux CI Build Steps:**
1. **Environment Setup:** Executed via `setup.sh` [.github/workflows/au4_check_unit_tests.yml:71]().
2. **CCache Configuration:** Configured via `setup_ccache_config.sh` to persist compiler cache across runs [.github/workflows/au4_build_linux.yml:180]().
3. **Unit Testing:** Linux is the primary platform for automated unit tests and code coverage reporting via `lcov` [.github/workflows/au4_check_unit_tests.yml:94-106]().

**AppImage Packaging Flow:**
The packaging step invokes `make_appimage.sh` to bundle dependencies [.github/workflows/au4_build_linux.yml](). This script uses `appimagetool` and `linuxdeploy` to create the AppImage, handling Qt dependencies and ensuring self-containment [buildscripts/ci/linux/make_appimage.sh:51-119]().

Sources: [.github/workflows/au4_build_linux.yml:1-181](), [.github/workflows/au4_check_unit_tests.yml:1-132](), [buildscripts/ci/linux/make_appimage.sh:1-179]()

---

## IDE and Tooling Configuration

Audacity provides pre-configured settings for various IDEs via the `.vscode/` directory.

### Code Entity Space for IDE Workspaces and Debugging

```mermaid
graph TD
    subgraph WorkspaceSpace["Workspace & Config"]
        CodeWorkspace[".vscode/audacity.code-workspace"]
        LaunchJSON[".vscode/launch.json"]
    end
    subgraph DebugTargets["Launch Targets in code"]
        WinCDB["Launch_cdb_Windows<br/>cppvsdbg"]
        MacLLDB["run_audacity_MacOS<br/>cppdbg"]
        LinLLDB["Launch_lldb_Linux<br/>lldb"]
        TestflowDebug["Debug_testflow_test_case_headless<br/>lldb"]
    end
    CodeWorkspace --> LaunchJSON
    LaunchJSON --> WinCDB
    LaunchJSON --> MacLLDB
    LaunchJSON --> LinLLDB
    LaunchJSON --> TestflowDebug
```

**Key VSCode Features:**
- **Formatting:** Uses `zachflower.uncrustify` for C++ and a custom `qmlformat` task for QML files on save [.vscode/audacity.code-workspace:9-17](). The `qmlformat` command is `qmlformat -i --semicolon-rule=essential -l unix ${file}`.
- **Natvis:** Provides `qt6.natvis` for improved variable inspection during debugging in Windows and Linux [.vscode/launch.json:33, 121]().
- **CMake Integration:** Automates `compile_commands.json` generation and provides specific configuration arguments [.vscode/audacity.code-workspace:20-21]().

Sources: [.vscode/audacity.code-workspace:1-45](), [.vscode/launch.json:1-149]()

---

## CI/CD and Localization Workflows

### Translation Management
Translations are managed via Transifex and synchronized with S3 for dynamic updates [.github/workflows/translate_tx_pull_to_s3.yml:1-131]().

**Translation Data Flow**

```mermaid
graph LR
    Transifex["TransifexCLI"]
    LRelease["lrelease"]
    S3Pack["s3_packandsend.py"]
    S3Bucket["S3Bucket"]

    Transifex --> LRelease
    LRelease --> S3Pack
    S3Pack --> S3Bucket
```

- **Workflow:** `translate_tx_pull_to_s3.yml` handles the periodic pulling of `.ts` files and pushing compiled `.qm` files to S3 [.github/workflows/translate_tx_pull_to_s3.yml:1-131]().
- **Processing:** `s3_packandsend.py` generates `details.json` which contains hashes and sizes for the language packs [buildscripts/ci/translation/s3_packandsend.py:87-139]().

Sources: [.github/workflows/translate_tx_pull_to_s3.yml:1-131](), [buildscripts/ci/translation/s3_packandsend.py:1-139]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/au4_build_linux.yml
- .github/workflows/au4_build_macos.yml
- .github/workflows/au4_build_windows.yml
- .github/workflows/au4_check_codestyle.yml
- .github/workflows/au4_check_submodules.yml
- .github/workflows/au4_check_unit_tests.yml
- .github/workflows/au4_deps_matrix.yml
- .github/workflows/au4_testflow.yml
- .github/workflows/au4_update_learn_playlists.yml
- .github/workflows/cleanup_ccache.yml
- .github/workflows/translate_lupdate.yml
- .github/workflows/translate_tx_pull_to_s3.yml
- .github/workflows/translate_tx_push.yml
- .vscode/audacity.code-workspace
- .vscode/c_cpp_properties.json
- .vscode/extensions.json
- .vscode/launch.json
- .vscode/tasks.json
- CMakePresets.json
- buildscripts/ci/checkcodestyle/check_qml_codestyle.cmake
- buildscripts/ci/tools/list_testflow_scripts.sh
- buildscripts/ci/tools/run_testflow_case.sh
- buildscripts/ci/translation/s3_packandsend.py
- buildscripts/ci/translation/s3_packandsend.sh
- buildscripts/cmake/SetupDevEnvironment.cmake
- buildscripts/tools/run_testflow.sh
- share/testflowscripts/TC1.3_Workspaces.js
- share/testflowscripts/TC1.5_Effects_Shortcut.js
- share/testflowscripts/disabled.json
- share/testflowscripts/steps/Navigation.js
- share/testflowscripts/steps/Shortcut.js
- share/testflowscripts/steps/Toolbars.js
- src/playback/tests/environment.cpp
- src/preferences/qml/Audacity/Preferences/PlaybackPreferencesPage.qml
- src/preferences/qml/Audacity/Preferences/recordingpreferencesmodel.cpp
- src/preferences/qml/Audacity/Preferences/recordingpreferencesmodel.h
- src/project/projecterrors.h
- src/project/tests/CMakeLists.txt
- src/project/tests/audacityproject_tests.cpp
- src/project/tests/data/empty.aup4
- src/project/tests/data/legacy_schema.aup4
- src/project/tests/data/test.aup4
- src/project/tests/environment.cpp
- src/project/tests/projectrecovery_tests.cpp
- src/project/tests/realtimeeffectspersistence_tests.cpp
- src/project/tests/testtools.h
- src/projectscene/tests/data/test.aup4
- src/projectscene/tests/environment.cpp
- src/record/internal/recordconfiguration.cpp
- src/record/internal/recordconfiguration.h
- src/record/irecordconfiguration.h
- src/record/tests/CMakeLists.txt
- src/record/tests/au3record_tests.cpp
- src/record/tests/environment.cpp
- src/record/tests/mocks/recordconfigurationmock.h
- src/record/tests/mocks/recordmock.h
- src/record/tests/recordcontroller_tests.cpp
- src/trackedit/iclipsinteraction.h
- src/trackedit/internal/au3/au3clipsinteraction.cpp
- src/trackedit/internal/au3/au3clipsinteraction.h
- src/trackedit/internal/au3/au3tracksinteraction.cpp
- src/trackedit/internal/au3/au3tracksinteraction.h
- src/trackedit/itracksinteraction.h
- src/trackedit/tests/CMakeLists.txt
- src/trackedit/tests/au3clipsinteraction_tests.cpp
- src/trackedit/tests/au3interactiontestbase.h
- src/trackedit/tests/au3tracksinteraction_tests.cpp
- src/trackedit/tests/data/empty.aup4
- src/trackedit/tests/data/test.aup4
- src/trackedit/tests/environment.cpp
- src/trackedit/tests/mocks/clipsinteractionmock.h
- src/trackedit/tests/mocks/trackeditconfigurationmock.h

</details>



Audacity utilizes a multi-tiered testing strategy to ensure the stability of its cross-platform audio editing capabilities. The infrastructure spans legacy C++ unit tests for the Audacity 3 (`au3`) core, modern C++ unit tests for the Qt-based modules, and the testflow scripting framework for functional and UI automation.

## Testing Infrastructure Overview

The testing environment is integrated directly into the CMake build system. Unit tests are controlled via the `MUSE_ENABLE_UNIT_TESTS` configuration flag. When enabled, the build system incorporates test directories across the source tree and sets up Google Test infrastructure.

### Test Categories
| Test Type | Location | Technology | Purpose |
| :--- | :--- | :--- | :--- |
| **Unit Tests (Core)** | `au3/tests/` | Google Test | Validates legacy Audacity 3 audio logic and data structures. |
| **Unit Tests (Modules)** | `src/*/tests/` | Google Test | Validates individual modern modules (e.g., `trackedit`, `project`) [src/trackedit/tests/CMakeLists.txt:1-28](). |
| **Testflow Scripts** | `share/testflowscripts/` | Testflow (JS/QML) | High-level functional scripting for UI and workflow automation [.vscode/launch.json:99-99](). |
| **Mocks** | `src/*/tests/mocks/` | Google Test / gmock | Provides simulated dependencies for isolated unit testing [src/trackedit/tests/CMakeLists.txt:11-16](). |

Sources: [src/trackedit/tests/CMakeLists.txt:1-56](), [.vscode/launch.json:99-107]()

## Unit Testing and Mocks Pattern

Audacity follows an interface-based design, leveraging the **gmock-based mocks pattern**. By injecting mock implementations of interfaces (e.g., `IAudacityProject`, `IClipboardData`), developers can test controllers in isolation without requiring a running audio engine or full UI context.

### Mock Implementation Example: Trackedit
The `trackedit` module utilizes several gmock-based mocks to isolate editing logic from project management and UI state. For instance, `TrackeditProjectMock` and `ClipboardMock` allow testing of clipboard and editing operations without a real project database [src/trackedit/tests/CMakeLists.txt:11-16]().

**Data Flow: Mock Injection in Tests**
1. The test suite (e.g., `Au3ClipsInteractionTests`) instantiates mock objects like `SelectionControllerMock` and `TrackeditConfigurationMock` [src/trackedit/tests/au3clipsinteraction_tests.cpp:42-48]().
2. Mock objects are bound to the modularity context or global IoC container [src/trackedit/tests/au3clipsinteraction_tests.cpp:50-55]().
3. The class under test (e.g., `Au3ClipsInteraction`) resolves its dependencies via `muse::ContextInject` or `muse::GlobalInject` [src/trackedit/internal/au3/au3clipsinteraction.h:29-35]().

### Code Entity Mapping: Clipboard Testing
The diagram below maps the relationship between testing entities and production code in the `trackedit` module.

**Trackedit Clipboard Testing Entity Map**
```mermaid
graph TD
    subgraph "ProductionSpace"
        ATC["Au3TrackeditClipboard"]
        ICD["IClipboardData"]
        CD["ClipboardData"]
    end

    subgraph "TestSpace"
        ACTT["Au3TrackEditClipboardTests"]
        CDM["ClipboardMock"]
    end

    ACTT -->|"Tests"| ATC
    ATC -->|"DependsOn"| ICD
    CDM --|>|"Implements"| ICD
    CD --|>|"Implements"| ICD
    ACTT -->|"Injects"| CDM
```
Sources: [src/trackedit/internal/au3/au3trackeditclipboard.h](), [src/trackedit/tests/au3trackeditclipboard_tests.cpp](), [src/trackedit/tests/mocks/clipboardmock.h]()

## Test Environments and CMake Integration

Testing is orchestrated via CMake using the `MUSE_ENABLE_UNIT_TESTS` option. Test environments are initialized via dedicated `environment.cpp` files in module test directories (e.g., `src/trackedit/tests/environment.cpp`) [src/trackedit/tests/CMakeLists.txt:8-8]().

### Running Tests via CMake
Each module defines its test targets in `CMakeLists.txt`, leveraging `SetupGTest` [src/trackedit/tests/CMakeLists.txt:56-56](). Developers can build and execute unit tests locally:

```bash
# Configure with unit tests enabled
cmake -B build -DMUSE_ENABLE_UNIT_TESTS=ON

# Run trackedit unit tests via CTest
ctest --test-dir build -R trackedit_tests
```
Sources: [src/trackedit/tests/CMakeLists.txt:1-56]()

## The Testflow Scripting Framework

High-level functional and UI testing is performed using the **Testflow scripting framework**, located in `share/testflowscripts/` [.vscode/launch.json:99-99](). Testflow scripts (written in JavaScript) automate user interactions, menu selections, and editing flows.

- **Headless Execution**: Testflow scripts can be executed headlessly on CI or via debug configurations using the offscreen Qt platform plugin (`QT_QPA_PLATFORM=offscreen`) [.vscode/launch.json:94-96]().
- **Isolation**: Test runs use isolated profile directories (`XDG_CONFIG_HOME`, etc.) to prevent pollution of user settings [.vscode/launch.json:101-104]().

Sources: [.vscode/launch.json:75-107]()

## CI Unit-Test and Codestyle Workflows

Continuous Integration (CI) enforces code quality and correctness through automated GitHub Actions workflows.

- **Unit Tests (`[AU4] Check: Unit Tests`)**: The workflow defined in `.github/workflows/au4_check_unit_tests.yml` runs on every pull request and scheduled build [.github/workflows/au4_check_unit_tests.yml:1-13](). It sets up environment caches via `ccache` [.github/workflows/au4_check_unit_tests.yml:38-48](), builds test binaries, runs tests with ASAN configurations (`ASAN_OPTIONS="detect_leaks=0"`) [.github/workflows/au4_check_unit_tests.yml:98-98](), and generates code coverage metrics using `lcov` [.github/workflows/au4_check_unit_tests.yml:100-107]().
- **Codestyle Workflows**: Dedicated workflows check C++ and QML formatting standards across the codebase (e.g., using `uncrustify` and `qmlformat` configurations found in `.vscode/audacity.code-workspace:8-17]()).

Sources: [.github/workflows/au4_check_unit_tests.yml:1-132](), [.vscode/audacity.code-workspace:8-17]()

## Implementation Detail: Trackedit Interaction Testing

Testing the `trackedit` module involves verifying that complex operations—such as clipboard management of grouped clips and track manipulations—behave correctly when interfacing with the legacy `au3` backend.

The interaction interfaces (`ITracksInteraction`, `IClipsInteraction`, `ILabelsInteraction`) are implemented by classes like `Au3TracksInteraction` [src/trackedit/internal/au3/au3tracksinteraction.h]() and `Au3ClipsInteraction` [src/trackedit/internal/au3/au3clipsinteraction.h]() which bridge to legacy Audacity 3 classes (`Au3Track`, `Au3WaveClip`, etc.) [src/trackedit/internal/au3/au3tracksinteraction.cpp:9-22](), [src/trackedit/internal/au3/au3clipsinteraction.cpp:12-18](). Unit tests such as `Au3ClipsInteractionTests` [src/trackedit/tests/au3clipsinteraction_tests.cpp:35-79]() exercise these methods using gmock mocks.

**Trackedit Interaction Hierarchy**
```mermaid
graph LR
    subgraph "FrontendLayer"
        ITI["ITracksInteraction"]
        ICI["IClipsInteraction"]
    end

    subgraph "Au3Bridge"
        AUI["Au3TracksInteraction"]
        ACI["Au3ClipsInteraction"]
    end

    subgraph "LegacyBackend"
        AU3P["Au3Project"]
        WT["Au3WaveTrack"]
        WC["Au3WaveClip"]
    end

    subgraph "TestFramework"
        ACIT["Au3ClipsInteractionTests"]
    end

    ITI <|-- AUI
    ICI <|-- ACI

    AUI -->|"Modifies"| AU3P
    ACI -->|"Modifies"| AU3P
    AU3P --o WT
    WT --o WC

    ACIT -->|"Tests"| ACI
```
Sources: [src/trackedit/internal/au3/au3tracksinteraction.h](), [src/trackedit/internal/au3/au3clipsinteraction.h](), [src/trackedit/tests/au3clipsinteraction_tests.cpp:35-79]()

---

# Page: Project Evolution and Features

# Project Evolution and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/au3bug.yml
- .github/ISSUE_TEMPLATE/au4_internal.yml
- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- .github/ISSUE_TEMPLATE/plugin_bug.yml
- BUILDING.md
- CHANGELOG.txt
- CONTRIBUTING.md
- INSTALL
- README.md
- buildscripts/ci/linux/ci_build_utests.cmake
- generate_sln.bat
- help/audacity.appdata.xml

</details>



## Purpose and Scope

This document traces the architectural evolution of Audacity from version 3 to version 4, detailing the strategic modernization from a monolithic wxWidgets codebase (`au3/`) to a modular Qt/QML frontend (`src/`) built on the Muse Framework. It documents version changes, feature milestones, contribution guidelines, issue triage structures, and build configuration requirements.

---

## Version History and Evolution Timeline

Audacity's release history reflects its ongoing modernization. The 3.x series introduced SQLite-based `.aup3` persistence (`ProjectFileManager`) [au3/src/ProjectFileManager.cpp:157-158](), real-time effects, and cloud collaboration, while the 4.x series brings a ground-up Qt/QML rebuild [CHANGELOG.txt:5]().

| Version | Release Period | Major Architectural & Feature Changes |
|---------|---------------|---------------------------------------|
| **3.0.0** | 2021 | Introduced single-file SQLite backend (`.aup3`), replacing legacy block-file structures. |
| **3.2.0** | 2022 | Added native **Realtime Effects**, VST3 support, and unified mixer/meter bars. |
| **3.5.0** | 2024 | Integrated **Cloud project saving** (`audio.com`), automatic tempo detection, and plugin manager overhaul. |
| **3.6.0** | 2024 | Introduced **Master effects**, along with built-in Limiter and Compressor revisions [help/audacity.appdata.xml:36-36](). |
| **3.7.6** | 2024 | Added FFmpeg 8 support, Spectrogram Wavelet analysis, middle-mouse drag panning, and audio.com import dialog [CHANGELOG.txt:20-23](). |
| **3.7.7** | 2024 | Hotfix release fixing waveform scrolling and selection regression [CHANGELOG.txt:13-15](). |
| **4.0.0 beta 1** | 2024 | Ground-up Qt framework rebuild featuring a customizable interface and reworked clip-editing workflow [CHANGELOG.txt:3-7](). |

**Sources:** [CHANGELOG.txt:3-23](), [help/audacity.appdata.xml:33-43]()

---

## Architectural Transition: Audacity 3 to Audacity 4

The migration to Audacity 4 separates presentation from processing. The modern frontend uses Qt/QML and Muse Framework services, while audio calculations and legacy persistence remain in `au3/`, accessed through bridging modules like `au3wrap` and `au3audio`.

```mermaid
graph TB
    subgraph "Audacity 4 Frontend (src/)"
        QML["AppWindow / TracksItemsView"]
        Framework["Muse Framework (Muse::AppFactory, GuiApp)"]
        Modules["trackedit / playback / effects_base"]
    end
    
    subgraph "Legacy Bridge (src/au3audio)"
        Au3Player["Au3Player"]
    end
    
    subgraph "Legacy Backend (au3/src/)"
        AudioIO["AudioIO"]
        WaveTrack["WaveTrack"]
        ProjectFileIO["ProjectFileManager"]
    end
    
    QML --> Framework
    Framework --> Modules
    Modules --> Au3Player
    Au3Player --> AudioIO
    AudioIO --> WaveTrack
    WaveTrack --> ProjectFileIO
```
**Diagram: Frontend-to-Backend Bridge Architecture**

### Component Mapping

| Functional Domain | Audacity 3 Legacy Entity (`au3/`) | Audacity 4 Modern Entity (`src/`) |
|-------------------|-----------------------------------|-----------------------------------|
| **Application Shell** | `AudacityApp` [au3/src/AudacityApp.cpp:70-71]() | `GuiApp`, `AppFactory` |
| **Track Rendering** | `TrackPanel` [au3/src/TrackPanel.cpp:206-207]() | `projectscene` (QML views) |
| **Project Persistence** | `ProjectFileManager` [au3/src/ProjectFileManager.cpp:157-158]() | `project` module |
| **Audio Processing** | `AudioIO` [au3/src/AudioIO.h:1-25]() | `au3audio`, `au3wrap` |

**Sources:** [au3/src/AudacityApp.cpp:70-71](), [au3/src/TrackPanel.cpp:206-207](), [au3/src/ProjectFileManager.cpp:157-158]()

---

## Contribution Guidelines and Workflow

Contributions to Audacity follow strict standards defined in project documentation and GitHub templates.

### Development Prerequisites
*   **C++ & Qt 6:** Developers must be comfortable with modern C++ and Qt 6.10 Desktop or MSVC 2022 toolchains [BUILDING.md:11-12]().
*   **Contributor License Agreement (CLA):** All code contributions require a signed CLA before merge [CONTRIBUTING.md:11-11]().
*   **Branching Strategy:** The `master` branch houses Audacity 4 development. Bug fixes for Audacity 3.x target the `audacity3` branch [README.md:9-9]().

### Issue Tracking and Templates
Issues are managed via structured YAML templates in `.github/ISSUE_TEMPLATE/`:
*   `bug_report.yml`: Bug reports targeting Audacity 4.0 (`labels: ["bug"]`) [.github/ISSUE_TEMPLATE/bug_report.yml:1-3]().
*   `au3bug.yml`: Bug reports targeting Audacity 3.x (`labels: ["AU3-bug"]`) [.github/ISSUE_TEMPLATE/au3bug.yml:1-3]().
*   `plugin_bug.yml`: Plugin-specific issues across VST3, VST2, LV2, Audio Units, and Nyquist formats [.github/ISSUE_TEMPLATE/plugin_bug.yml:1-25]().
*   `feature_request.yml`: Enhancement and feature proposals [.github/ISSUE_TEMPLATE/feature_request.yml:1-3]().

```mermaid
graph LR
    User["Contributor"] -->|Clone repo| Git["git clone --recurse-submodules"]
    Git --> Build["cmake -S . -B build/"]
    Build --> Test["cmake --build build/"]
    Test --> PR["Pull Request (GitHub Actions)"]
    PR --> Merge["Master or audacity3 branch"]
```
**Diagram: Contribution and Build Pipeline Workflow**

**Sources:** [README.md:9-9](), [CONTRIBUTING.md:5-12](), [BUILDING.md:7-60](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-3](), [.github/ISSUE_TEMPLATE/plugin_bug.yml:1-25]()

---

## Build Configuration and Environment Setup

Compiling Audacity requires specific toolchain configurations and dependency management.

### Build Tooling Requirements
*   **CMake & Ninja:** CMake serves as the meta-build system, with Ninja recommended as the generator [BUILDING.md:8-10]().
*   **Qt Dependencies:** Requires Qt 6.10 with specific modules: `Qt 5 Compatibility Module`, `Qt Network Authorization`, `Qt Shader Tools`, and `Qt State Machines` [BUILDING.md:13-16]().

### Quick Compilation Commands
```bash
# Clone with submodules
git clone --recurse-submodules https://github.com/audacity/audacity.git

# Configure and build via CMake
cmake -S . -B build/ -G Ninja
cmake --build build/
cmake --install build/
```

**Sources:** [BUILDING.md:7-60]()

---

# Page: Nyquist Scripting and Plug-ins

# Nyquist Scripting and Plug-ins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-audio-devices/DeviceManager.cpp
- au3/libraries/au3-audio-devices/DeviceManager.h
- au3/libraries/au3-effects/EffectBase.h
- au3/libraries/au3-nyquist-effects/NyquistBase.cpp
- au3/libraries/au3-nyquist-effects/NyquistBase.h
- au3/libraries/au3-project-file-io/ProjectFileIO.cpp
- au3/libraries/au3-project/ProjectFormatVersion.cpp
- au3/libraries/au3-project/ProjectFormatVersion.h
- au3/libraries/au3-sentry-reporting/SentryReport.cpp
- au3/libraries/au3-wx-init/JournalRegistry.cpp
- au3/modules/import-export/mod-aup/ImportAUP.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.cpp
- au3/src/ProjectFileManager.cpp
- share/nyquist-plug-ins/SpectralEditMulti.ny
- share/nyquist-plug-ins/SpectralEditParametricEQ.ny
- share/nyquist-plug-ins/SpectralEditShelves.ny
- share/nyquist-plug-ins/spectral-delete.ny
- src/effects/builtin/ibuiltineffectsviewregister.h
- src/effects/builtin_collection/common/generatoreffect.cpp
- src/effects/builtin_collection/common/generatoreffect.h
- src/effects/builtin_collection/common/generatoreffectmodel.cpp
- src/effects/nyquist/CMakeLists.txt
- src/effects/nyquist/internal/nyquisteffectsloader.h
- src/effects/nyquist/internal/nyquisteffectsrepository.cpp
- src/effects/nyquist/internal/nyquisteffectsrepository.h
- src/effects/nyquist/internal/nyquistpluginsscanner.cpp
- src/effects/nyquist/internal/nyquistpluginsscanner.h
- src/effects/nyquist/nyquisteffectsmodule.cpp
- src/effects/nyquist/nyquisteffectsmodule.h
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.h
- src/projectscene/internal/au3/trackviewtypeattachment.cpp
- src/spectrogram/internal/spectraleffectsregister.cpp
- src/spectrogram/internal/spectraleffectsregister.h
- src/spectrogram/ispectraleffectsregister.h

</details>



Nyquist is a high-level interpreted language for sound synthesis and analysis based on Lisp. In Audacity, it is used to implement a significant portion of the built-in effects, generators, and analyzers. The `nyquist` module provides the integration between the Audacity C++ core and the Nyquist runtime, allowing `.ny` scripts to be discovered, parsed, and executed as standard Audacity effects.

## High-Level Architecture

The Nyquist integration is managed by the `NyquistEffectsModule` [src/effects/nyquist/nyquisteffectsmodule.cpp:18-35](). It coordinates the discovery of plug-ins via a specialized scanner and manages the lifecycle of Nyquist-based audio processing. The module utilizes the legacy `au3-nyquist-effects` library [src/effects/nyquist/CMakeLists.txt:39]() to interface with the actual Nyquist interpreter (libnyquist).

### System Components and Code Entities

The following diagram illustrates how Nyquist-specific classes integrate into the broader Audacity effects framework, bridging the modern Qt-based frontend with the legacy Nyquist engine.

```mermaid
graph TD
    subgraph "Nyquist Module (src/effects/nyquist)"
        NEM["NyquistEffectsModule"]
        NER["NyquistEffectsRepository"]
        NPMR["NyquistPluginsMetaReader"]
        NPS["NyquistPluginsScanner"]
        NPES["NyquistParameterExtractorService"]
        NEL["NyquistEffectsLoader"]
    end

    subgraph "Legacy Bridge (au3/libraries/au3-nyquist-effects)"
        NB["NyquistBase"]
        NX["nyx.h (C Interface)"]
    end

    subgraph "UI Layer (src/effects/nyquist/nyquistprompt)"
        NPL["NyquistPromptLoader"]
        NPVM["NyquistPromptViewModel"]
    end

    NEM --> NER
    NEM --> NPL
    NER --> NPS
    NER --> NPMR
    NER --> NEL
    NPES -- "Extracts from" --> NB
    NB -- "Calls" --> NX
    NPVM -- "Executes" --> NB
```
Sources: [src/effects/nyquist/nyquisteffectsmodule.cpp:32-72](), [src/effects/nyquist/internal/nyquisteffectsrepository.h:13-33](), [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:56-113]()

## Plug-in Discovery and Metadata

Nyquist plug-ins are discovered by scanning specific directories for files with the `.ny` extension.

*   **Scanning**: The `NyquistPluginsScanner` [src/effects/nyquist/internal/nyquistpluginsscanner.h]() identifies script files on the filesystem and registers them with the `IAudioPluginsScannerRegister` [src/effects/nyquist/nyquisteffectsmodule.cpp:55-59](). The `NYQUIST_PROMPT_ID` is explicitly removed from the scanned paths to prevent it from being treated as a regular plugin [src/effects/nyquist/internal/nyquistpluginsscanner.cpp:9-15]().
*   **Metadata Parsing**: The `NyquistPluginsMetaReader` [src/effects/nyquist/internal/nyquistpluginsmetareader.h]() parses the header comments in `.ny` files. It extracts information such as `$type`, `$name`, and `$control` directives [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:108]().
*   **Type Mapping**: Nyquist script types are mapped to Audacity categories. For example, scripts can be identified as `EffectTypeTool` if they are interactive or marked as such [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:87-90]().

Sources: [src/effects/nyquist/nyquisteffectsmodule.cpp:55-65](), [src/effects/nyquist/internal/nyquistpluginsscanner.cpp:9-15](), [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:87-113]()

## UI Generation and Parameter Extraction

Unlike VST or Audio Unit plug-ins which may provide their own graphical interfaces, Nyquist plug-ins rely on Audacity to generate a UI based on the `$control` directives in the script.

### Parameter Mapping
The `NyquistParameterExtractorService` [src/effects/nyquist/nyquisteffectsmodule.cpp:117-120]() is responsible for converting legacy `NyqControl` objects [au3/libraries/au3-nyquist-effects/NyquistBase.h:45-67]() into the modern parameter structures used by the QML frontend.

| Nyquist Control Type | C++ Enum Symbol | Description |
| :--- | :--- | :--- |
| `NYQ_CTRL_INT` | `NYQ_CTRL_INT` | Integer slider/input |
| `NYQ_CTRL_FLOAT` | `NYQ_CTRL_FLOAT` | Floating point slider/input |
| `NYQ_CTRL_CHOICE` | `NYQ_CTRL_CHOICE` | Multi-choice dropdown |
| `NYQ_CTRL_STRING` | `NYQ_CTRL_STRING` | Text input field |
| `NYQ_CTRL_TIME` | `NYQ_CTRL_TIME` | Time duration input |
| `NYQ_CTRL_FILE` | `NYQ_CTRL_FILE` | System file picker |

Sources: [au3/libraries/au3-nyquist-effects/NyquistBase.h:32-43](), [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:254-270]()

## Nyquist Engine and Module
The core logic for script execution resides in the `NyquistEffectsModule`. It registers the `NyquistEffectsRepository` and handles the initialization of the Nyquist runtime environment, including the loading of `nyx` and `xlisp` components [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:35-36]().

For details, see [Nyquist Engine and Module](#7.1).

## Built-in Nyquist Plug-ins
Audacity bundles a wide variety of Nyquist scripts in `share/nyquist-plug-ins/`. These include essential tools like **Adjustable Fade**, **Spectral Edit** tools, and **Rhythm Track**. These scripts are treated as first-class effects. The `NyquistEffectsRepository` also registers specific spectral tools (e.g., "DeleteSelection", "AmplifySelection") to the `ISpectralEffectsRegister` [src/effects/nyquist/internal/nyquisteffectsrepository.cpp:18-43]().

For details, see [Built-in Nyquist Plug-ins](#7.2).

## Nyquist Prompt
The Nyquist Prompt is a specialized effect that allows users to enter and execute Nyquist code directly. It is initialized via the `NyquistPromptLoader` [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:9-24](), which registers the `NyquistPromptEffect` as a built-in effect and exposes the `NyquistPromptViewModel` to the QML engine [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:18-21]().

Sources: [src/effects/nyquist/nyquisteffectsmodule.cpp:77-80](), [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:13-23]()

---

# Page: Nyquist Engine and Module

# Nyquist Engine and Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-audio-devices/DeviceManager.cpp
- au3/libraries/au3-audio-devices/DeviceManager.h
- au3/libraries/au3-effects/EffectBase.h
- au3/libraries/au3-nyquist-effects/NyquistBase.cpp
- au3/libraries/au3-nyquist-effects/NyquistBase.h
- au3/libraries/au3-project-file-io/ProjectFileIO.cpp
- au3/libraries/au3-project/ProjectFormatVersion.cpp
- au3/libraries/au3-project/ProjectFormatVersion.h
- au3/libraries/au3-sentry-reporting/SentryReport.cpp
- au3/libraries/au3-wx-init/JournalRegistry.cpp
- au3/modules/import-export/mod-aup/ImportAUP.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.cpp
- au3/src/ProjectFileManager.cpp
- share/nyquist-plug-ins/SpectralEditMulti.ny
- share/nyquist-plug-ins/SpectralEditParametricEQ.ny
- share/nyquist-plug-ins/SpectralEditShelves.ny
- share/nyquist-plug-ins/spectral-delete.ny
- src/effects/audio_unit/internal/audiounitpluginsmetareader.cpp
- src/effects/audio_unit/internal/audiounitpluginsmetareader.h
- src/effects/builtin/ibuiltineffectsviewregister.h
- src/effects/builtin_collection/common/generatoreffect.cpp
- src/effects/builtin_collection/common/generatoreffect.h
- src/effects/builtin_collection/common/generatoreffectmodel.cpp
- src/effects/effects_base/internal/au3/au3audiopluginmetareader.cpp
- src/effects/effects_base/internal/au3/au3audiopluginmetareader.h
- src/effects/effects_base/internal/au3effectloader.cpp
- src/effects/effects_base/internal/au3effectloader.h
- src/effects/lv2/internal/lv2effectloader.h
- src/effects/lv2/internal/lv2pluginmetareader.cpp
- src/effects/lv2/internal/lv2pluginmetareader.h
- src/effects/nyquist/CMakeLists.txt
- src/effects/nyquist/internal/nyquisteffectsloader.h
- src/effects/nyquist/internal/nyquisteffectsrepository.cpp
- src/effects/nyquist/internal/nyquisteffectsrepository.h
- src/effects/nyquist/internal/nyquistpluginsmetareader.cpp
- src/effects/nyquist/internal/nyquistpluginsmetareader.h
- src/effects/nyquist/internal/nyquistpluginsscanner.cpp
- src/effects/nyquist/internal/nyquistpluginsscanner.h
- src/effects/nyquist/nyquisteffectsmodule.cpp
- src/effects/nyquist/nyquisteffectsmodule.h
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.h
- src/effects/vst/internal/vst3pluginsmetareader.cpp
- src/effects/vst/internal/vst3pluginsmetareader.h
- src/projectscene/internal/au3/trackviewtypeattachment.cpp
- src/spectrogram/internal/spectraleffectsregister.cpp
- src/spectrogram/internal/spectraleffectsregister.h
- src/spectrogram/ispectraleffectsregister.h

</details>



The Nyquist Engine and its associated module form the integral framework within Audacity 4 for managing and running Nyquist-based audio effects. Nyquist is a Lisp-based scripting language tailored for audio signal processing. Audacity leverages a hybrid architecture that ties the legacy Nyquist runtime (implemented in `au3` libraries) with the modern Qt/QML frontend and the Muse modularity framework to provide a seamless editing experience.

This page provides an in-depth technical breakdown of the Nyquist effects module (`nyquisteffectsmodule.cpp`), the `NyquistEffectsRepository`, plugin scanning and metadata workflows (`NyquistPluginsScanner`/`NyquistPluginsMetaReader`), the parameter extraction service, as well as details on the `NyquistBase` runtime implementation and the full pipeline for parsing, validating, and executing Nyquist scripts as audio effects.

---

## Nyquist Effects Module Overview

The `NyquistEffectsModule` is the main interface class between the Muse modularity framework and the Nyquist effect ecosystem. It performs critical lifecycle management actions including resource initialization, importing and registering various subsystems, and coordinating the Nyquist prompt tool.

### Key Responsibilities:

- **Register Plugin Scanners and Metadata Readers:** It registers `NyquistPluginsScanner` and `NyquistPluginsMetaReader` which are responsible for discovering Nyquist scripts and parsing their metadata.
- **Register Effect Loader:** Registers `NyquistEffectsLoader` to enable loading Nyquist effects into Audacity’s plugin manager.
- **Initialize Resources:** Loads embedded Qt Resource Collection files (`nyquist.qrc`) containing script assets.
- **Setup Nyquist Prompt:** Initializes `NyquistPromptLoader` for the interactive script prompt tool.
- **Create Effect Context:** Provides `NyquistEffectsContext` instances to register parameter extraction and effect view launching services.

### Lifecycle and Methods

| Method                  | Purpose                                                                                                       |
|-------------------------|---------------------------------------------------------------------------------------------------------------|
| `registerResources()`   | Loads Qt resource (`Q_INIT_RESOURCE`) for Nyquist assets.                                                     |
| `resolveImports()`      | Registers plugin scanners, meta readers, and loaders with Muse’s global IoC registry.                         |
| `onPreInit()`           | Creates the Nyquist Prompt tool prior to full initialization                                                 |
| `onInit()`              | Initializes the scanner, meta reader, loader, and repository.                                                |
| `onAllInited()`         | Completes initialization of prompt loader after other modules are initialized.                              |
| `onDeinit()`            | Deinitializes the plugin scanners, meta readers and loaders.                                                 |
| `newContext()`          | Creates a new `NyquistEffectsContext` which installs parameter extractor and view launcher services.        |

```mermaid
flowchart TD
    NyquistEffectsModule["NyquistEffectsModule"]
    NyquistPluginsScanner["NyquistPluginsScanner"]
    NyquistPluginsMetaReader["NyquistPluginsMetaReader"]
    NyquistEffectsLoader["NyquistEffectsLoader"]
    NyquistEffectsRepository["NyquistEffectsRepository"]
    NyquistPromptLoader["NyquistPromptLoader"]
    NyquistEffectsContext["NyquistEffectsContext"]
    NyquistParameterExtractorService["NyquistParameterExtractorService"]
    NyquistViewLauncher["NyquistViewLauncher"]

    NyquistEffectsModule --> NyquistPluginsScanner
    NyquistEffectsModule --> NyquistPluginsMetaReader
    NyquistEffectsModule --> NyquistEffectsLoader
    NyquistEffectsModule --> NyquistEffectsRepository
    NyquistEffectsModule --> NyquistPromptLoader
    NyquistEffectsModule --> NyquistEffectsContext

    NyquistEffectsContext --> NyquistParameterExtractorService
    NyquistEffectsContext --> NyquistViewLauncher
```

**Sources:** [src/effects/nyquist/nyquisteffectsmodule.cpp:32-108](), [src/effects/nyquist/nyquisteffectsmodule.h:18-53]()

---

## Nyquist Effects Discovery and Repository

Audacity’s Nyquist ecosystem discovers and manages Nyquist effects using a layered approach combining scanning, metadata reading, and repository aggregation.

### Plugin Scanning and Meta Reading

- **NyquistPluginsScanner:** Traverses predefined paths to locate `.ny` files representing Nyquist scripts.
- **NyquistPluginsMetaReader:** Parses header information embedded as Lisp comments (e.g., `;name`, `;version`, `;type`) to obtain effect metadata.
- Both are registered through the modularity framework to allow Audacity to automatically detect, validate, and catalogue Nyquist effects.

### NyquistEffectsRepository

- Wraps around an `Au3EffectLoader` instance specialized for the Nyquist effect family.
- Listens for changes in the effect metadata list and registers spectral tools with the spectrogram module as applicable.
- Provides an `EffectMetaList` filtered for Nyquist-type effects sourced from `KnownPlugins`.
  
### Data Flow Diagram

```mermaid
graph TD
    Scanner["NyquistPluginsScanner"] --> MetaReader["NyquistPluginsMetaReader"]
    MetaReader --> KnownPlugins["KnownAudioPluginsRegister"]
    KnownPlugins --> Repo["NyquistEffectsRepository"]
    Repo --> SpectralRegistry["SpectralEffectsRegister"]
```

- **SpectralEffectsRegister:** Some Nyquist effects tagged as `SpectralTools` (e.g., spectral edit tools) are additionally registered for use within the spectrogram UI.

**Sources:** [src/effects/nyquist/internal/nyquisteffectsrepository.cpp:13-69](), [src/effects/nyquist/nyquisteffectsmodule.cpp:53-72](), [src/effects/nyquist/internal/nyquisteffectsrepository.h:13-38]()

---

## Nyquist Parameter Extraction Service

Nyquist scripts describe user controls via Lisp code comments (e.g., `;control frequency "Frequency" float "Hz" 20 20000 440`). Audacity dynamically parses these controls to generate corresponding effect parameters in its UI.

### Control Types Mapping

| Nyquist Control Type | Audacity `ParameterType` | Description / QML Control              |
|---------------------|-------------------------|---------------------------------------|
| `NYQ_CTRL_INT`       | `Numeric`                | Incremental numeric control            |
| `NYQ_CTRL_FLOAT`     | `Slider`                 | Slider control                        |
| `NYQ_CTRL_CHOICE`    | `Dropdown`               | Dropdown selection                    |
| `NYQ_CTRL_STRING`    | `Text`                   | Text input field                     |
| `NYQ_CTRL_FILE`      | `File`                   | File picker                         |
| `NYQ_CTRL_TEXT`      | `ReadOnly`               | Label or informational text          |

### Implementation Details

- The `NyquistParameterExtractorService` implements the `IParameterExtractorService` interface to provide metadata describing controls.
- It casts effect instances to `NyquistBase` to introspect their internal `mControls` vector containing the textual control definitions.
- For sliders, step sizes are derived by snapping the range to "nice" steps (1, 0.5, 2, 5, etc.) to improve UX.
- Flags embedded in control definitions guide options such as file save/load mode or allowing multiple files.
- This service mediates between the Nyquist runtime's controls and the generic effect parameter system used by the UI.

### Parameter Extraction Flow

```mermaid
sequenceDiagram
    participant NyquistBase as "NyquistBase (Effect Instance)"
    participant ParamExtractor as "NyquistParameterExtractorService"
    participant EffectParamsModel as "EffectParametersListModel"
    ParamExtractor->>NyquistBase: Access mControls vector
    NyquistBase-->>ParamExtractor: Return control descriptors
    ParamExtractor->>EffectParamsModel: Populate ParameterInfo list
    EffectParamsModel-->>UI: Provide parameters for QML binding
```

**Sources:** [src/effects/nyquist/internal/nyquistparameterextractorservice.cpp:10-196](), [src/effects/effects_base/view/effectparameterslistmodel.cpp:40-137]()

---

## NyquistBase: The Runtime Effect Bridge

`NyquistBase` is the foundational C++ class representing a loaded Nyquist effect. It manages parsing the effect’s Nyquist script file (or prompt script), storing control info, and executing the Lisp runtime.

### Key Aspects:

- Effects can be from script files (`.ny`), the interactive prompt, or spawned workers.
- Parses effect metadata (name, author, version, copyright).
- Maintains internal flags for runtime state such as debug, compiler, prompts, and iteration control.
- Provides standard plugin interface functions for integration into Audacity’s effect pipeline.

#### Lifecyle

- Constructed with a file path or special prompt identifier.
- Parses header lines with effect attributes.
- Exposes methods to get parameter descriptions, effect type, and metadata.
- Supports debug hooks and runtime execution control flags.

```mermaid
classDiagram
    class NyquistBase {
        +NyquistBase(wxString fName)
        +~NyquistBase()
        +int GetType()
        +wxString GetVersion()
        +TranslatableString GetDescription()
        +bool IsInteractive()
        +ParameterList ParseFile()
        -std::vector<ControlDescriptor> mControls
        -bool mOK
    }
```

**Sources:** [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:1-249](), [au3/libraries/au3-nyquist-effects/NyquistBase.h]()

---

## Nyquist Script Parsing, Validation, and Execution

### Parsing

- The script file loaded by `NyquistBase` has Lisp code augmented with header lines and control specifications encoded as comments or special Lisp forms.
- Parsing extracts metadata like name, author, parameters, limits, and grouping.
- Controls define UI input elements and their default/allowed values.

### Validation

- Performed via the `NyquistPluginsMetaReader` and plugin provider validator during scanning [src/effects/effects_base/internal/au3/au3audiopluginmetareader.cpp:43-144]().
- Plugin validation ensures scripts are structurally sound and metadata matches expected types.

### Execution Flow

- Upon effect launch, the UI parameters are updated via `NyquistParameterExtractorService`.
- Nyquist runtime (via `NyquistBase`) executes its embedded Lisp interpreter (libnyquist).
- Effects apply directly to audio segments via the legacy `au3` audio engine.
- Interactive prompts allow execution of arbitrary Nyquist code in the UI context.

### UI Interaction to Nyquist Execution Flow

```mermaid
sequenceDiagram
    participant QML_UI as "ParameterControl.qml"
    participant ParamsModel as "EffectParametersListModel"
    participant ParamExtractor as "NyquistParameterExtractorService"
    participant NyquistBaseRuntime as "NyquistBase"

    QML_UI->>ParamsModel: User changes parameter value
    ParamsModel->>ParamExtractor: setParameterValue()
    ParamExtractor->>NyquistBaseRuntime: update control variables
    QML_UI->>ParamsModel: startPreview()
    ParamsModel->>NyquistBaseRuntime: execute effect preview
    Note right of NyquistBaseRuntime: Lisp interpreter runs effect code with parameters
```

### Additional Spectral Tool Integration

Nyquist effects registered with the `SpectralTools` category are associated with spectrogram spectral selection actions (delete, amplify frequency bands, etc.) [src/effects/nyquist/internal/nyquisteffectsrepository.cpp:29-67](). This integration enables smooth interaction between spectral editing UI and Nyquist scripts.

---

# Summary

The Nyquist Engine and Module in Audacity 4 provide a comprehensive solution for integrating Nyquist script-based effects. From discovery and metadata extraction through parameter UI binding and Lisp runtime execution, it forms a bridge between the legacy Nyquist interpreter and the modern modular architecture. Key components include:

- **NyquistEffectsModule:** Orchestrates the entire lifecycle and module registration.
- **NyquistPluginsScanner & MetaReader:** Scan and parse effect metadata.
- **NyquistEffectsRepository:** Aggregates and manages Nyquist effects.
- **NyquistParameterExtractorService:** Extracts and maps Nyquist controls to UI parameters.
- **NyquistBase:** Legacy runtime wrapper implementing effect interface, Lisp execution, and parameter management.

This integrated design supports both traditional file-based Nyquist effects and the interactive Nyquist Prompt tool, enabling powerful audio scripting capabilities within Audacity.

---

**Sources:**

- [src/effects/nyquist/nyquisteffectsmodule.cpp:1-138]()  
- [src/effects/nyquist/nyquisteffectsmodule.h:1-53]()  
- [src/effects/nyquist/internal/nyquisteffectsrepository.cpp:1-69]()  
- [src/effects/nyquist/internal/nyquisteffectsrepository.h:1-38]()  
- [src/effects/nyquist/internal/nyquistparameterextractorservice.cpp:10-196]()  
- [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:1-249]()  
- [src/effects/effects_base/internal/au3/au3audiopluginmetareader.cpp:40-144]()  
- [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:1-30]()  
- [src/effects/effects_base/view/effectparameterslistmodel.cpp:40-137]()  
- [src/effects/effects_base/qml/Audacity/Effects/ParameterControl.qml:20-97]()  
- [src/effects/effects_base/view/generatedeffectviewermodel.cpp:130-150]()

---

# Page: Built-in Nyquist Plug-ins

# Built-in Nyquist Plug-ins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-audio-devices/DeviceManager.cpp
- au3/libraries/au3-audio-devices/DeviceManager.h
- au3/libraries/au3-effects/EffectBase.h
- au3/libraries/au3-nyquist-effects/NyquistBase.cpp
- au3/libraries/au3-nyquist-effects/NyquistBase.h
- au3/libraries/au3-project-file-io/ProjectFileIO.cpp
- au3/libraries/au3-project/ProjectFormatVersion.cpp
- au3/libraries/au3-project/ProjectFormatVersion.h
- au3/libraries/au3-sentry-reporting/SentryReport.cpp
- au3/libraries/au3-wx-init/JournalRegistry.cpp
- au3/modules/import-export/mod-aup/ImportAUP.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.cpp
- au3/src/ProjectFileManager.cpp
- share/nyquist-plug-ins/SpectralEditMulti.ny
- share/nyquist-plug-ins/SpectralEditParametricEQ.ny
- share/nyquist-plug-ins/SpectralEditShelves.ny
- share/nyquist-plug-ins/nyquist-plug-in-installer.ny
- share/nyquist-plug-ins/spectral-delete.ny
- src/au3wrap/au3wrapmodule.cpp
- src/au3wrap/au3wrapmodule.h
- src/au3wrap/internal/au3basicui.cpp
- src/au3wrap/internal/au3basicui.h
- src/au3wrap/internal/progressdialog.cpp
- src/au3wrap/internal/progressdialog.h
- src/effects/builtin/ibuiltineffectsviewregister.h
- src/effects/builtin_collection/common/generatoreffect.cpp
- src/effects/builtin_collection/common/generatoreffect.h
- src/effects/builtin_collection/common/generatoreffectmodel.cpp
- src/effects/nyquist/CMakeLists.txt
- src/effects/nyquist/internal/nyquisteffectsloader.h
- src/effects/nyquist/internal/nyquisteffectsrepository.cpp
- src/effects/nyquist/internal/nyquisteffectsrepository.h
- src/effects/nyquist/internal/nyquistpluginsscanner.cpp
- src/effects/nyquist/internal/nyquistpluginsscanner.h
- src/effects/nyquist/nyquisteffectsmodule.cpp
- src/effects/nyquist/nyquisteffectsmodule.h
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.h
- src/project/internal/projectconfiguration.cpp
- src/project/internal/projectconfiguration.h
- src/project/iprojectconfiguration.h
- src/project/tests/mocks/projectconfigurationmock.h
- src/projectscene/internal/au3/trackviewtypeattachment.cpp
- src/spectrogram/internal/spectraleffectsregister.cpp
- src/spectrogram/internal/spectraleffectsregister.h
- src/spectrogram/ispectraleffectsregister.h

</details>



Built-in Nyquist plug-ins are audio processing tools written in the Nyquist scripting language (a Lisp dialect) bundled with Audacity. These plug-ins reside as `.ny` text scripts inside the `share/nyquist-plug-ins/` directory and are loaded dynamically at runtime by Audacity's Nyquist effects module. They encompass a broad spectrum of audio functionality, including audio effects, generators, analysis tools, spectral editing, rhythm track generation, vocoder processing, and a plug-in installer.

This page documents the architecture of the Nyquist plug-in loading and execution system, details the main bundled plug-ins and their audio processing roles, and explains the supporting components such as the Nyquist runtime environment and parameter extraction.

---

## Nyquist Plug-in Discovery and Loading

The Nyquist plug-in support is encapsulated within the `effects_nyquist` module implemented primarily in `src/effects/nyquist/nyquisteffectsmodule.cpp`. This module initializes and manages the plug-in scanner, meta-reader, and loader, and bridges the legacy Nyquist runtime from the `au3` layer into the new C++/Qt effects framework.

### Key Components

- **NyquistEffectsModule**: The main module class responsible for registering plug-in scanners, meta-readers, loaders, and initializing the Nyquist effects repository and prompt loader [src/effects/nyquist/nyquisteffectsmodule.cpp:32-108]().

- **NyquistPluginsScanner**: Scans the application's Nyquist plug-in directories (including `share/nyquist-plug-ins/`) to locate `.ny` script files.

- **NyquistPluginsMetaReader**: Reads the metadata header from `.ny` files, parsing directives such as `$type`, `$name`, and `$control` to build plugin descriptors without needing full Nyquist code execution [src/effects/nyquist/nyquisteffectsmodule.cpp:61-65]().

- **NyquistEffectsLoader**: Responsible for loading and instantiating Nyquist plug-ins as effects that can be executed and controlled via the user interface [src/effects/nyquist/nyquisteffectsmodule.cpp:67-71]().

- **NyquistEffectsRepository**: Maintains a registry of loaded Nyquist effects and coordinates their registration, including integration with the spectrogram's spectral effects [src/effects/nyquist/internal/nyquisteffectsrepository.cpp:13-67]().

These components leverage Audacity's global inversion of control container (`globalIoc()`), making plug-in scanners, loaders, and meta-readers discoverable to the rest of the audio effects framework.

### Loading Workflow

```mermaid
graph TD
    NEM["NyquistEffectsModule"]
    NPS["NyquistPluginsScanner"]
    NPMR["NyquistPluginsMetaReader"]
    NPL["NyquistEffectsLoader"]
    NER["NyquistEffectsRepository"]
    Fs["Filesystem: .ny files (share/nyquist-plug-ins/)"]

    NEM --> NPS
    NEM --> NPMR
    NEM --> NPL
    NEM --> NER

    NPS --> Fs
    NPMR --> Fs
    NPL --> Fs
    NER --> NPL
```

1. At startup, the module registers a `NyquistPluginsScanner` to find `.ny` files.
2. The `NyquistPluginsMetaReader` extracts metadata (like plug-in name, parameters, category).
3. The `NyquistEffectsLoader` loads these plug-ins and creates effect instances.
4. The `NyquistEffectsRepository` registers effects and integrates spectral editing plug-ins with the spectrogram system.

Sources:  
[src/effects/nyquist/nyquisteffectsmodule.cpp:32-72]()  
[src/effects/nyquist/internal/nyquisteffectsrepository.cpp:13-67]()  
[src/effects/nyquist/internal/nyquisteffectsrepository.h:15-37]()  
[au3/libraries/au3-nyquist-effects/NyquistBase.cpp:57-114]()  

---

## Nyquist Plug-in Metadata and Categorization

The plug-ins' behaviour and identity are defined via header directives in the Nyquist script files. The `$type` directive determines how the plug-in is classified and where it appears in Audacity's menu system. The implemented mappings in the `NyquistBase` class (part of the legacy `au3` Nyquist system) map these directives to `EffectType` enums used by Audacity.

| `$type` Directive | EffectType Enum            | Menu Placement                  |
|-------------------|---------------------------|--------------------------------|
| `generate`        | `EffectTypeGenerate`       | Generate Menu                  |
| `process`         | `EffectTypeProcess`        | Effect > Nyquist               |
| `analyze`         | `EffectTypeAnalyze`        | Analyze > Nyquist              |
| `tool`            | `EffectTypeTool`           | Tools Menu                    |

Parameter controls are specified with `$control` lines, parsed to generate UI control widgets in the effect dialogs.

Sources:  
[au3/libraries/au3-nyquist-effects/NyquistBase.cpp:183-199]()  
[share/nyquist-plug-ins/nyquist-plug-in-installer.ny:3]()  
[src/effects/nyquist/nyquisteffectsmodule.cpp:55-72]()  

---

## Bundled Nyquist Plug-ins Overview

Audacity ships with a variety of Nyquist plug-ins in the `share/nyquist-plug-ins/` directory. These are standard plugins included for use without separate installation.

### Common Plug-in Types

| Name                  | Description                                            | Typical Usage                           |
|-----------------------|--------------------------------------------------------|---------------------------------------|
| **adjustable-fade.ny**  | Customizable fade-in and fade-out curves               | Smooth volume transitions              |
| **crossfade.ny**        | Crossfade between two audio selections                 | Mixing audio clips                     |
| **equalizer.ny**        | Graphic and parametric equalizer                        | Tone shaping of audio                  |
| **spectral-delete.ny**  | Delete selected spectral area in spectrogram view      | Spectral noise or artifact removal    |
| **SpectralEditMulti.ny**| Multi-band spectral editing                             | Advanced spectral processing           |
| **rhythm-track.ny**     | Generates click tracks or rhythm patterns               | Timing aids for musicians              |
| **vocoder.ny**          | Audio vocoder effect                                    | Speech synthesis or voice effects      |
| **nyquist-plug-in-installer.ny** | Custom tool to install additional Nyquist plugins | User-side plug-in management           |

---

### Spectral Editing Plugins

A subset of Nyquist plug-ins function as spectral editing tools integrated with the spectrogram view. These include `spectral-delete.ny`, `SpectralEditMulti.ny`, `SpectralEditShelves.ny`, and `SpectralEditParametricEQ.ny`.

The `NyquistEffectsRepository` registers these plug-ins as spectral effects by mapping their string IDs (returned by `NyquistBase::GetSpectralEffectId()`) to internal `spectrogram::SpectralEffectId` enums such as:

- `DeleteSelection`
- `DeleteCenterFrequency`
- `AmplifySelection`
- `AmplifyCenterFrequency`

These spectral effects allow targeted editing of frequency/time components of audio.

Sources:  
[src/effects/nyquist/internal/nyquisteffectsrepository.cpp:27-67]()  
[au3/libraries/au3-nyquist-effects/NyquistBase.cpp:108]()  
[share/nyquist-plug-ins/spectral-delete.ny]()  
[share/nyquist-plug-ins/SpectralEditMulti.ny]()  

---

## Nyquist Plugin Installer

The plug-in `nyquist-plug-in-installer.ny` is a special Nyquist tool used to facilitate installing new Nyquist plug-ins. It provides a file-browse UI to select `.ny`, `.lsp`, `.htm`, `.html`, or `.txt` files and copies them into the user's Nyquist plug-in directory, optionally overwriting existing files.

Key header excerpt from `nyquist-plug-in-installer.ny`:

```lisp
; $type tool nogroup
; $name Nyquist_Plugin_Installer
; $author Roger Dannenberg
; $version 1.06
; $control FILES "Select plug-in file" file "" 0 '(1 ny lsp htm html txt)
; $control CHECKBOX "Overwrite if exists" kOverwrite 0
```

This installer is accessible from the Tools menu and helps users extend Audacity's Nyquist effects library.

Sources:  
[share/nyquist-plug-ins/nyquist-plug-in-installer.ny:1-26]()  

---

## Nyquist Runtime and Effect Execution

Nyquist plug-ins are executed via the legacy Nyquist interpreter integrated from Audacity 3 (`au3/libraries/au3-nyquist-effects/NyquistBase.cpp`). The `NyquistBase` class wraps the Nyquist engine interface (`nyx.h`) and manages script parsing, parameter binding, execution, and result retrieval.

### Execution Steps

1. The UI or effect framework initiates a Nyquist plug-in run by creating a `NyquistBase` instance pointing to the `.ny` script.
2. Parameter values are set by the UI into the Nyquist environment.
3. The script is parsed and translated into Lisp forms.
4. The Lisp interpreter (`nyx_eval_expression`) evaluates the effect.
5. Audio output is generated or processed based on the script logic.
6. Results are transferred back to the host for rendering or playback.

### Nyquist Prompt

A special built-in tool, the *Nyquist Prompt*, allows users to enter arbitrary Nyquist code and execute it interactively. This is implemented as a Nyquist tool effect (`NYQUIST_PROMPT_ID`) with a dedicated QML interface `NyquistPromptViewModel` that communicates with `NyquistBase` for code evaluation.

```mermaid
sequenceDiagram
    participant UI as "QML NyquistPromptView"
    participant VM as "NyquistPromptViewModel"
    participant NPL as "NyquistPromptLoader"
    participant NB as "NyquistBase"
    participant XL as "XLISP/Nyquist Engine"

    UI->>VM: executeCommand(code)
    VM->>NB: setCommand(code)
    NB->>NB: parseCommand()
    NB->>XL: nyx_eval_expression()
    XL-->>NB: result
    NB-->>VM: success/failure
    VM-->>UI: update UI state
```

The `NyquistPromptLoader` manages loading this prompt effect and initializing its view model and QML components.

Sources:  
[au3/libraries/au3-nyquist-effects/NyquistBase.cpp:57-114]()  
[src/effects/nyquist/nyquisteffectsmodule.cpp:74-80]()  
[src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:9-25]()  

---

## Summary Table of Main Nyquist Plug-in Categories

| Category              | Examples                                | Description                                                  |
|-----------------------|---------------------------------------|--------------------------------------------------------------|
| Audio Effects         | adjustable-fade, crossfade, vocoder   | Standard audio processing effects                             |
| Generators            | rhythm-track                          | Create audio content such as click tracks                     |
| Spectral Editing      | spectral-delete, SpectralEditMulti    | Editing in spectrogram view                                   |
| Analysis              | spectral-edit shelved parametric EQ   | Tools to analyze or subtly adjust audio                      |
| Tools                 | nyquist-plug-in-installer, Nyquist Prompt | Utility and interactive coding environment                   |

---

## Conclusion

Audacity's built-in Nyquist plug-ins provide flexible and extensible audio processing capabilities based on an interpreted Lisp-like scripting language. These plug-ins are dynamically discovered, categorized, and loaded from `share/nyquist-plug-ins/` by the `effects_nyquist` module. They integrate tightly with Audacity's effects ecosystem, including special linkage to spectral editing features and the interactive Nyquist Prompt environment.

The legacy Nyquist runtime interface (`NyquistBase`) functions as the core interpreter and executor of Nyquist scripts, bridging the new C++/Qt frontend with traditional Lisp-based audio processing code.

---

# Appendix: Key File References

| File Path                                         | Lines                | Description                                           |
|--------------------------------------------------|----------------------|-------------------------------------------------------|
| src/effects/nyquist/nyquisteffectsmodule.cpp     | 32-108               | Nyquist effects module lifecycle and registration     |
| src/effects/nyquist/internal/nyquisteffectsrepository.cpp | 13-67          | Repository for Nyquist effects, spectral registration |
| au3/libraries/au3-nyquist-effects/NyquistBase.cpp| 57-114, 183-199      | Nyquist base class, plug-in metadata, execution       |
| src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp |  9-25             | Nyquist Prompt effect loader and view model            |
| share/nyquist-plug-ins/nyquist-plug-in-installer.ny | 1-26                | Plugin installer Nyquist script                        |

Sources: Above files throughout the page.

---

# Page: Built-in Effects Collection

# Built-in Effects Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-components/SettingsVisitor.h
- src/appshell/qml/Audacity/AppShell/AlphaWelcomePopup.qml
- src/effects/builtin/CMakeLists.txt
- src/effects/builtin/builtineffectsmodule.cpp
- src/effects/builtin/builtineffectsmodule.h
- src/effects/builtin_collection/CMakeLists.txt
- src/effects/builtin_collection/dynamics/compressor/compressorsettingmodel.cpp
- src/effects/builtin_collection/dynamics/limiter/limitersettingmodel.cpp
- src/effects/builtin_collection/internal/builtincollectionloader.cpp
- src/effects/builtin_collection/reverb/reverbviewmodel.cpp
- src/effects/builtin_collection/slidingstretch/SlidingStretchCard.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchPitchControls.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchTempoControls.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchView.qml
- src/effects/builtin_collection/slidingstretch/slidingstretchsettingmodel.cpp
- src/effects/builtin_collection/slidingstretch/slidingstretchsettingmodel.h
- src/effects/builtin_collection/slidingstretch/slidingstretchviewmodel.cpp
- src/effects/builtin_collection/slidingstretch/slidingstretchviewmodel.h
- src/effects/effects_base/CMakeLists.txt
- src/effects/effects_base/effecterrors.h
- src/effects/effects_base/effectsmodule.cpp
- src/effects/effects_base/effectsmodule.h
- src/effects/effects_base/effectstypes.h
- src/effects/effects_base/ieffectexecutionscenario.h
- src/effects/effects_base/ieffectsprovider.h
- src/effects/effects_base/internal/effectexecutionscenario.cpp
- src/effects/effects_base/internal/effectexecutionscenario.h
- src/effects/effects_base/internal/effectsprovider.cpp
- src/effects/effects_base/internal/effectsprovider.h
- src/effects/lv2/CMakeLists.txt
- src/effects/nyquist/nyquistprompt/nyquistpromptviewmodel.h
- src/playback/CMakeLists.txt

</details>



This page provides an overview of Audacity's built-in effects located in the `src/effects/builtin_collection/` directory. It highlights the architecture of these effects, including their QML-based user interfaces, C++ view models, and their integration with the `effects_base` framework. The built-in effects span a variety of audio processing tasks, from simple amplification and normalization to advanced equalization and noise reduction.

For detailed architectural patterns of effect UI rendering, see the [Effect UI Architecture](#8.1) child page. For comprehensive details on individual built-in effect implementations, including their C++ classes and QML views, see the [Built-in Effect Implementations](#8.2) child page.

Sources:
- [src/effects/builtin_collection/CMakeLists.txt]()

## Overview of the Built-in Effects Structure

The built-in effects in Audacity use a Model-View-ViewModel (MVVM) design pattern, applying Qt/QML for user interfaces and C++ for core processing and view models. Each effect generally comprises three key components:

1. **Effect Class (C++)**: Encapsulates audio processing logic and parameters. Commonly inherits from `Effect`. Example: `AmplifyEffect` [src/effects/builtin_collection/amplify/amplifyeffect.h]().

2. **ViewModel Class (C++)**: Acts as a bridge between the UI and the effect class, exposing properties and methods accessible to QML. Example: `AmplifyViewModel` [src/effects/builtin_collection/amplify/amplifyviewmodel.h]().

3. **QML View**: Defines the visual interface, binding to the ViewModel to reflect state and handle user interaction. Example: `AmplifyView.qml` [src/effects/builtin_collection/amplify/AmplifyView.qml]().

This separation enables modular UI development and robust backend operation.

The `BuiltinCollectionLoader` class orchestrates registration of effects, view models, and associated QML views, ensuring these components are available within Audacity's effect framework [src/effects/builtin_collection/internal/builtincollectionloader.cpp:112-150]().

```mermaid
graph TD
    subgraph "C++ Backend"
        AmplifyEffect["AmplifyEffect (Effect class)"]
        AmplifyVM["AmplifyViewModel (ViewModel)"]
        FilterCurveEqEffect["FilterCurveEq (Effect class)"]
        FilterCurveEqVM["FilterCurveEqViewModel (ViewModel)"]
        CompressorEffect["CompressorEffect (Effect class)"]
        CompressorVM["CompressorViewModel (ViewModel)"]
        ReverbEffect["ReverbEffect (Effect class)"]
        ReverbVM["ReverbViewModel (ViewModel)"]
        BCL["BuiltinCollectionLoader"]
    end

    subgraph "QML Frontend"
        AmplifyView["AmplifyView.qml"]
        FilterCurveEqView["FilterCurveEqView.qml"]
        CompressorView["CompressorView.qml"]
        ReverbView["ReverbView.qml"]
    end

    BCL -->|Registers Effect & ViewModel| AmplifyEffect
    BCL -->|Registers Effect & ViewModel| FilterCurveEqEffect
    BCL -->|Registers Effect & ViewModel| CompressorEffect
    BCL -->|Registers Effect & ViewModel| ReverbEffect

    BCL -->|Registers ViewModels| AmplifyVM
    BCL -->|Registers ViewModels| FilterCurveEqVM
    BCL -->|Registers ViewModels| CompressorVM
    BCL -->|Registers ViewModels| ReverbVM

    BCL -->|Registers QML Views| AmplifyView
    BCL -->|Registers QML Views| FilterCurveEqView
    BCL -->|Registers QML Views| CompressorView
    BCL -->|Registers QML Views| ReverbView

    AmplifyEffect --> AmplifyVM
    FilterCurveEqEffect --> FilterCurveEqVM
    CompressorEffect --> CompressorVM
    ReverbEffect --> ReverbVM

    AmplifyVM --> AmplifyView
    FilterCurveEqVM --> FilterCurveEqView
    CompressorVM --> CompressorView
    ReverbVM --> ReverbView
```
**Diagram: MVVM architecture of built-in effects**

Sources:
- [src/effects/builtin_collection/CMakeLists.txt]()
- [src/effects/builtin_collection/internal/builtincollectionloader.cpp:112-150]()
- [src/effects/builtin_collection/amplify/amplifyeffect.h]()
- [src/effects/builtin_collection/amplify/amplifyviewmodel.h]()
- [src/effects/builtin_collection/amplify/AmplifyView.qml]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeq.h]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h]()
- [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]()

## Available Built-in Effects

The directory `src/effects/builtin_collection/` contains numerous built-in effects, each packaged with its C++ and QML components. Some notable effects include:

| Effect Name           | Description                                  | C++ Header File                                           |
|----------------------|----------------------------------------------|-----------------------------------------------------------|
| Amplify              | Adjust volume level                           | [amplifyeffect.h]()                                       |
| Compressor           | Reduce dynamic range                          | [compressoreffect.h]()                                    |
| Limiter              | Limit maximum amplitude                       | [limitereffect.h]()                                       |
| Reverb               | Add reverberation effect                      | [reverbeffect.h]()                                        |
| Filter Curve EQ      | Graphical frequency equalizer                 | [filtercurveeq.h]()                                       |
| Graphic EQ           | Frequency band equalizer                      | [graphiceq.h]()                                           |
| Change Pitch         | Shift pitch without tempo change              | [changepitcheffect.h]()                                   |
| Noise Reduction      | Suppress noise                                | [noisereductioneffect.h]()                                |
| Normalize            | Normalize amplitude levels                    | [normalizeeffect.h]()                                     |
| Loudness Normalization| Normalize perceived loudness                  | [normalizeloudnesseffect.h]()                             |
| Truncate Silence     | Remove silence segments                       | [truncatesilenceeffect.h]()                               |
| Sliding Stretch      | Time/pitch manipulation with variable factor | [slidingstretcheffect.h]()                                |
| Bass and Treble      | Adjust bass and treble frequency bands       | [basstrebleeffect.h]()                                    |
| Paulstretch          | Extreme time stretch effect                    | [paulstretcheffect.h]()                                   |
| Tone Generator       | Generate tone signals                         | [toneeffect.h]()                                          |
| Chirp Generator      | Generate frequency-swept tones                | [chirpeffect.h]()                                         |
| DTMF Generator       | Generate DTMF (touch-tone) signals            | [dtmfgenerator.h]()                                       |
| Noise Generator      | Generate random noise                         | [noisegenerator.h]()                                      |
| Silence Generator    | Generate silence                              | [silencegenerator.h]()                                    |
| Remove DC Offset     | Remove DC offset from audio                    | [removedcoffseteffect.h]()                                |
| Invert               | Invert audio waveform                         | [inverteffect.h]()                                        |
| Reverse              | Reverse audio                                | [reverseeffect.h]()                                       |
| Fade In/Out          | Apply fade effects                            | [fadeeffect.h]()                                          |
| Repair               | Repair audio imperfections                    | [repaireffect.h]()                                        |
| Click Removal        | Remove clicks                                | [clickremovaleffect.h]()                                  |

Each effect is accompanied by QML UI and view models documented on the [Built-in Effect Implementations](#8.2) page.

Sources:
- [src/effects/builtin_collection/CMakeLists.txt]()
- [src/effects/builtin_collection/amplify/amplifyeffect.h]()
- [src/effects/builtin_collection/dynamics/compressor/compressoreffect.h]()
- [src/effects/builtin_collection/reverb/reverbeffect.h]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeq.h]()
- [src/effects/builtin_collection/graphiceq/graphiceq.h]()
- [src/effects/builtin_collection/changepitch/changepitcheffect.h]()
- [src/effects/builtin_collection/noisereduction/noisereductioneffect.h]()
- [src/effects/builtin_collection/normalize/normalizeeffect.h]()
- [src/effects/builtin_collection/dynamics/limiter/limitereffect.h]()
- [src/effects/builtin_collection/basstreble/basstrebleeffect.h]()
- [src/effects/builtin_collection/paulstretch/paulstretcheffect.h]()
- [src/effects/builtin_collection/tonegen/toneeffect.h]()
- [src/effects/builtin_collection/tonegen/chirpeffect.h]()
- [src/effects/builtin_collection/dtmfgen/dtmfgenerator.h]()
- [src/effects/builtin_collection/noisegen/noisegenerator.h]()
- [src/effects/builtin_collection/silencegen/silencegenerator.h]()
- [src/effects/builtin_collection/removedcoffset/removedcoffseteffect.h]()
- [src/effects/builtin_collection/invert/inverteffect.h]()
- [src/effects/builtin_collection/reverse/reverseeffect.h]()
- [src/effects/builtin_collection/fade/fadeeffect.h]()
- [src/effects/builtin_collection/repair/repaireffect.h]()
- [src/effects/builtin_collection/truncatesilence/truncatesilenceeffect.h]()
- [src/effects/builtin_collection/clickremoval/clickremovaleffect.h]()
- [src/effects/builtin_collection/loudness/normalizeloudnesseffect.h]()
- [src/effects/builtin_collection/slidingstretch/slidingstretcheffect.h]()

## QML Views and C++ View Models

Every built-in effect has an associated QML file that defines the user interface and a C++ view model that exposes effect parameters and behavior to QML.

- **QML files** are usually named `[EffectName]View.qml`, e.g., `AmplifyView.qml` [src/effects/builtin_collection/amplify/AmplifyView.qml](), `FilterCurveEqView.qml` [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]().

- These QML files import modules like `Audacity.BuiltinEffects` and `Audacity.BuiltinEffectsCollection` to access shared components and effect-specific view models.

- **ViewModel classes** inherit from the base `BuiltinEffectModel` [src/effects/builtin/view/builtineffectmodel.h]() and provide properties as `Q_PROPERTY` and interface methods as `Q_INVOKABLE`. For example, `AmplifyViewModel` [src/effects/builtin_collection/amplify/amplifyviewmodel.h]() reflects UI state and commands.

- ViewModels expose properties to QML, such as numeric parameters, toggles, and enums, and implement appropriate getters, setters, and signals to keep UI and backend state synchronized.

- Common UI components used by QML views include knobs (`BigParameterKnob.qml`, `ParameterKnob.qml`) and slider controls (`SliderWithTextInput.qml`), ensuring consistent look and feel.

Example: `FilterCurveEqViewModel` exposes properties like `dbMin`, `dbMax`, `loFreq`, `hiFreq`, plus zoom controls `zoomIn()` and `zoomOut()` [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h:15-31, 56-57]() which are bound in the QML view for user interaction.

Sources:
- [src/effects/builtin_collection/amplify/AmplifyView.qml]()
- [src/effects/builtin_collection/amplify/amplifyviewmodel.h]()
- [src/effects/builtin_collection/dynamics/compressor/CompressorView.qml]()
- [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h:15-31]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h:56-57]()
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml]()
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/ParameterKnob.qml]()
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/SliderWithTextInput.qml]()
- [src/effects/builtin_collection/reverb/ReverbView.qml]()
- [src/effects/builtin/view/builtineffectmodel.h]()

## Integration with the Effects Base Framework

The built-in effects integrate tightly with the `effects_base` framework, which provides essential services such as:

- Effect registration and discovery
- Parameter and preset management
- Effect execution scenarios
- UI lifecycle and view launching

The `BuiltinCollectionLoader` class (in `src/effects/builtin_collection/internal/builtincollectionloader.cpp`) registers all built-in effects, their C++ view models, and QML views with the `effects_base` framework. This registration facilitates dynamic instantiation and integration into Audacity's effect pipeline.

Preset management for built-in effects is standardized using the `EffectPresetsBarModel` [src/effects/effects_base/view/effectpresetsbarmodel.h]() and its QML component `EffectPresetsBar.qml` [src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml](). This mechanism supports loading, saving, and applying effect presets across all effects, tracking state changes relative to presets [src/effects/effects_base/view/effectpresetsbarmodel.cpp:61-67]().

The following diagram shows the position of the built-in effects within the broader effects framework:

```mermaid
graph TD
    subgraph "Audacity Application"
        App["Audacity App"]
    end

    subgraph "effects_base Framework"
        BuiltinEffectModel["BuiltinEffectModel (Base ViewModel)"]
        EffectViewModelFactory["EffectViewModelFactory"]
        EffectPresetsBarModel["EffectPresetsBarModel (Preset Manager)"]
        IPresetStatesRegister["IPresetStatesRegister"]
    end

    subgraph "Built-in Effects Collection (src/effects/builtin_collection/)"
        BCL["BuiltinCollectionLoader"]
        EffectClass["Effect Class (C++)"]
        ViewModelClass["ViewModel Class (C++)"]
        ViewQML["View.qml (QML User Interface)"]
    end

    App --> BCL
    BCL -->|Registers| EffectClass
    BCL -->|Registers| ViewModelClass
    BCL -->|Registers QML| ViewQML
    ViewModelClass -->|Inherits| BuiltinEffectModel
    ViewModelClass -->|Works with| EffectClass
    ViewQML -->|Binds to| ViewModelClass
    ViewQML -->|Uses| BuiltinEffectBase["BuiltinEffectBase.qml (Shared UI)"]

    EffectPresetsBarModel -->|Manages presets for| ViewModelClass
    EffectPresetsBarModel -->|Interacts with| IPresetStatesRegister

    EffectClass -->|Processes audio for| AudioPipeline["Audio Pipeline"]
```
**Diagram: Integration of built-in effects with effects_base framework**

Sources:
- [src/effects/builtin_collection/internal/builtincollectionloader.cpp]()
- [src/effects/effects_base/view/effectpresetsbarmodel.cpp:61-67]()
- [src/effects/effects_base/view/effectpresetsbarmodel.h]()
- [src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml]()

## Child Pages

For more specialized information, please consult the following child pages:

- **[Effect UI Architecture](#8.1)**: Describes the architecture of effect UI rendering, including the `IEffectViewLauncher` pattern, differences between destructive and realtime effect dialogs, `BuiltinEffectViewLoader`, plugin-specific viewers, generated effect views, parameter extraction, and presets UI.

- **[Built-in Effect Implementations](#8.2)**: Documents each built-in effect in `src/effects/builtin_collection/` with details on the C++ effect classes, QML views, view models, and shared axis/parameter infrastructure.

---

This high-level view introduces the design and integration of Audacity's built-in effects, which form a core part of the audio processing capabilities provided out-of-the-box.

---

# Page: Effect UI Architecture

# Effect UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-vst3/VST3ParameterExtraction.cpp
- au3/libraries/au3-vst3/VST3ParameterExtraction.h
- docs/effect-view-architecture.md
- src/automation/automationmodule.cpp
- src/effects/audio_unit/qml/Audacity/AudioUnit/AudioUnitViewer.qml
- src/effects/builtin/qml/Audacity/BuiltinEffects/BuiltinEffectBase.qml
- src/effects/builtin/qml/Audacity/BuiltinEffects/BuiltinEffectViewer.qml
- src/effects/builtin_collection/builtineffectscollectionmodule.cpp
- src/effects/builtin_collection/builtineffectscollectionmodule.h
- src/effects/builtin_collection/internal/builtincollectionloader.h
- src/effects/effects_base/effects_base.qrc
- src/effects/effects_base/ieffectinstancesregister.h
- src/effects/effects_base/ieffectparametersprovider.h
- src/effects/effects_base/ieffectpresetsprovider.h
- src/effects/effects_base/ieffectpresetsscenario.h
- src/effects/effects_base/ieffectviewlauncher.h
- src/effects/effects_base/internal/abstractviewlauncher.h
- src/effects/effects_base/internal/effectconfigsettings.cpp
- src/effects/effects_base/internal/effectconfigsettings.h
- src/effects/effects_base/internal/effectinstancesregister.cpp
- src/effects/effects_base/internal/effectinstancesregister.h
- src/effects/effects_base/internal/effectparametersprovider.cpp
- src/effects/effects_base/internal/effectparametersprovider.h
- src/effects/effects_base/internal/effectpresetsprovider.cpp
- src/effects/effects_base/internal/effectpresetsprovider.h
- src/effects/effects_base/internal/effectpresetsscenario.cpp
- src/effects/effects_base/internal/effectpresetsscenario.h
- src/effects/effects_base/internal/effectsactionscontroller.cpp
- src/effects/effects_base/internal/effectsactionscontroller.h
- src/effects/effects_base/internal/effectsuiactions.cpp
- src/effects/effects_base/internal/effectsuiactions.h
- src/effects/effects_base/iparameterextractorservice.h
- src/effects/effects_base/ipresetstatesregister.h
- src/effects/effects_base/qml/Audacity/Effects/DestructiveEffectsViewerDialog.qml
- src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml
- src/effects/effects_base/qml/Audacity/Effects/EffectStyledDialogView.qml
- src/effects/effects_base/qml/Audacity/Effects/GeneratedEffectViewer.qml
- src/effects/effects_base/qml/Audacity/Effects/ParameterControl.qml
- src/effects/effects_base/qml/Audacity/Effects/RealtimeEffectViewerDialog.qml
- src/effects/effects_base/qml/Audacity/Effects/qmldir
- src/effects/effects_base/tests/CMakeLists.txt
- src/effects/effects_base/tests/config_tests.cpp
- src/effects/effects_base/tests/environment.cpp
- src/effects/effects_base/tests/realtimeeffectservice_tests.cpp
- src/effects/effects_base/view/abstracteffectviewmodel.cpp
- src/effects/effects_base/view/abstracteffectviewmodel.h
- src/effects/effects_base/view/destructiveeffectviewerdialogmodel.cpp
- src/effects/effects_base/view/destructiveeffectviewerdialogmodel.h
- src/effects/effects_base/view/effectparameterslistmodel.cpp
- src/effects/effects_base/view/effectparameterslistmodel.h
- src/effects/effects_base/view/effectpresetsbarmodel.cpp
- src/effects/effects_base/view/effectpresetsbarmodel.h
- src/effects/effects_base/view/effectsviewtypes.h
- src/effects/effects_base/view/effectsviewutils.h
- src/effects/effects_base/view/generatedeffectviewermodel.cpp
- src/effects/effects_base/view/generatedeffectviewermodel.h
- src/effects/effects_base/view/presetstatesregister.cpp
- src/effects/effects_base/view/presetstatesregister.h
- src/effects/effects_base/view/realtimeeffectviewerdialogmodel.cpp
- src/effects/effects_base/view/realtimeeffectviewerdialogmodel.h
- src/effects/lv2/internal/lv2viewlauncher.cpp
- src/effects/lv2/internal/lv2viewlauncher.h
- src/effects/lv2/qml/Audacity/Lv2/Lv2Viewer.qml
- src/effects/lv2/view/lv2viewmodel.cpp
- src/effects/lv2/view/lv2viewmodel.h
- src/effects/nyquist/internal/nyquistparameterextractorservice.cpp
- src/effects/nyquist/internal/nyquistparameterextractorservice.h
- src/effects/nyquist/nyquist.qrc
- src/effects/vst/internal/vst3viewlauncher.cpp
- src/effects/vst/internal/vstparameterextractorservice.cpp
- src/effects/vst/internal/vstparameterextractorservice.h
- src/effects/vst/qml/Audacity/Vst/VstViewer.qml
- src/importexport/export/exportermodule.cpp
- src/importexport/labels/labelsmodule.cpp
- src/playback/internal/meters/dblogmeter.cpp
- src/project/view/projectthumbnailloader.h

</details>



This page details the architecture for rendering effect user interfaces in Audacity 4. It covers the key UI components, the `IEffectViewLauncher` pattern, the distinction between destructive and real-time effect dialogs, the loader and viewers for built-in and plugin effects, the parameter extraction mechanism for generated effect viewers, and the `EffectPresetsBar` for preset management. 

## Overview of Effect UI Rendering

Audacity employs a flexible and extensible architecture to display effect UIs. It supports built-in effects with custom designed interfaces, as well as third-party plugin formats including VST, Audio Unit, and LV2. The architecture abstracts the launching and display of an effect's UI through the `IEffectViewLauncher` interface, which allows for distinct implementations depending on effect type and usage context.

### Key UI Containers

Effect UIs are primarily displayed within two QML dialog components:

- **DestructiveEffectsViewerDialog.qml**  
  Handles destructive effects that permanently alter audio clips. These UIs allow previewing and applying changes, with rollback support on cancel.

- **RealtimeEffectViewerDialog.qml**  
  Handles real-time (non-destructive) effects applied to tracks. These UIs show effect controls like bypass and activate on-the-fly without explicit apply.

Each dialog loads a dynamically selected viewer component corresponding to the effect family and user UI preferences (vendor UI or generated UI fallback).

### Architectural Components and Data Flow

The interaction of components involved in effect UI rendering follows this flow:

```mermaid
graph TD
    A["User Action: Open Effect UI"] --> B{"IEffectViewLauncher"}
    B -- Destructive Effect --> C["DestructiveEffectsViewerDialog.qml"]
    B -- Real-time Effect --> D["RealtimeEffectViewerDialog.qml"]

    C -- Backed by --> CVM["DestructiveEffectViewerDialogModel"]
    D -- Backed by --> DVM["RealtimeEffectViewerDialogModel"]

    CVM -- Determines ViewerComponentType --> E{"ViewerComponentType"}
    DVM -- Determines ViewerComponentType --> E

    E -- Built-in Effect --> F["BuiltinEffectViewer.qml"]
    E -- VST Plugin --> G["VstViewer.qml"]
    E -- Audio Unit Plugin --> H["AudioUnitViewer.qml"]
    E -- LV2 Plugin --> I["Lv2Viewer.qml"]
    E -- Generated UI --> J["GeneratedEffectViewer.qml"]

    F -- Backed by --> FVM["BuiltinEffectViewModel"]
    G -- Backed by --> GVM["VstViewModel"]
    H -- Backed by --> HVM["AudioUnitViewModel"]
    I -- Backed by --> IVM["Lv2ViewModel"]
    J -- Backed by --> JVM["GeneratedEffectViewerModel"]

    C -- Contains --> K["EffectPresetsBar.qml"]
    D -- Contains --> K

    K -- Backed by --> KVM["EffectPresetsBarModel"]

    subgraph "C++ Backend"
        CVM; DVM; FVM; GVM; HVM; IVM; JVM; KVM;
        L["IEffectsConfiguration"]
        M["IEffectInstancesRegister"]
        N["IEffectExecutionScenario"]
        O["IRealtimeEffectService"]
        P["IEffectsProvider"]
        Q["IProjectHistory"]
    end

    subgraph "QML Frontend"
        C; D; F; G; H; I; J; K;
    end

    CVM --> L
    DVM --> L & M & N & O & P & Q
    FVM --> M & N & O & Q
    GVM --> M & N & O & Q
    HVM --> M & N & O & P & Q
    IVM --> M & N & O & Q
    JVM --> M & N & O & Q
    KVM --> M & L & O & Q
```

In summary:
- The `IEffectViewLauncher` interface directs effect UI launching to either destructive or real-time dialogs.
- Each dialog uses a C++ dialog model to manage effect state and select the appropriate viewer component.
- Plugin-specific viewers host vendor UIs or generated fallback interfaces.
- The `EffectPresetsBar` provides preset management consistently across UIs.
- Services like `IEffectsConfiguration` control UI mode preferences and state persistence.

Sources:  
[docs/effect-view-architecture.md](),  
[src/effects/effects_base/qml/Audacity/Effects/DestructiveEffectsViewerDialog.qml:16-224](),  
[src/effects/effects_base/qml/Audacity/Effects/RealtimeEffectViewerDialog.qml:16-223](),  
[src/effects/effects_base/ieffectviewlauncher.h](),  
[src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml]()

---

## `IEffectViewLauncher` Pattern

The `IEffectViewLauncher` interface is a crucial abstraction for effect UI launching. It decouples the triggering of an effect dialog from the details of dialog creation, parameter passing, and lifecycle management.

### Implementations

- **DestructiveEffectViewLauncher**  
  Manages UIs for effects that destructively modify audio clips, opening `DestructiveEffectsViewerDialog`.

- **RealtimeEffectViewLauncher**  
  Manages UIs for non-destructive real-time track effects via `RealtimeEffectViewerDialog`.

- **Plugin-specific Launchers**  
  Include `Vst3ViewLauncher`, `AudioUnitViewLauncher`, and `Lv2ViewLauncher`, each encapsulating plugin-specific logic for UI launching and integration.

### Responsibilities

- Determine the dialog type and QML component to open.
- Pass effect context identifiers (`instanceId` for destructive effects, `effectState` for realtime effects).
- Manage dialog lifetime and response (accept/reject).
- Coordinate with services to track UI mode preference and fallback mechanisms.

The pattern centralizes effect UI launching logic, simplifying frontend code and enabling consistent UI behavior across effect types.

Sources:  
[src/effects/effects_base/ieffectviewlauncher.h](),  
[src/effects/effects_base/internal/abstractviewlauncher.cpp:10-18](),  
[src/effects/vst/internal/vst3viewlauncher.cpp](),  
[src/effects/audio_unit/internal/audiounitviewlauncher.cpp](),  
[src/effects/lv2/internal/lv2viewlauncher.cpp]()

---

## `DestructiveEffectsViewerDialog` vs `RealtimeEffectViewerDialog`

These two QML dialogs are the main containers for effect UIs, designed for their respective effect usage contexts.

### `DestructiveEffectsViewerDialog.qml`

- **Purpose:** Show UI for destructive effects that permanently alter selected audio.
- **Backed by:** `DestructiveEffectViewerDialogModel` (C++).
- **Features:**
  - Preview and Apply controls, which are enabled/disabled according to the effect's capability (`prv.isPreviewAllowed`, `prv.isApplyAllowed`).
  - Rollback settings if dialog closes without acceptance to avoid unwanted changes.
  - Dynamically size its content to the loaded viewer's dimensions for good UX.
  - Contains an `EffectPresetsBar` with `destructiveMode: true`, enabling preset save/reset in the destructive context.
  - Dynamically loads specific viewer components (builtin, plugin, generated) based on the effect and user preference.
  
### `RealtimeEffectViewerDialog.qml`

- **Purpose:** Display UI for real-time (non-destructive) effects on tracks.
- **Backed by:** `RealtimeEffectViewerDialogModel` (C++).
- **Features:**
  - No explicit Apply or Preview buttons, as effects apply immediately.
  - Includes a `BypassEffectButton` to toggle effect activity.
  - Always stays above the main application window (`alwaysAboveApp: true`).
  - Title includes the track name for clarity.
  - Contains an `EffectPresetsBar` with `destructiveMode: false`.
  - Dynamically loads viewer components analogous to the destructive dialog.

Both dialogs share a common implementation pattern — they dynamically load the appropriate effect viewer component through a QML `Loader` based on `ViewerComponentType` computed in their C++ models. This enables flexibility in showing vendor UIs, custom built-in UIs, or generated generic parameter controls.

Sources:  
[src/effects/effects_base/qml/Audacity/Effects/DestructiveEffectsViewerDialog.qml](),  
[src/effects/effects_base/qml/Audacity/Effects/RealtimeEffectViewerDialog.qml](),  
[src/effects/effects_base/view/realtimeeffectviewerdialogmodel.h]()

---

## `BuiltinEffectViewLoader`

`BuiltinEffectViewLoader` is a C++ class that maps built-in effect IDs to their corresponding QML UI components, implementing the `IEffectViewLoader` interface.

- It provides efficient retrieval of QML component URLs for built-in effects, enabling them to have specialized dedicated UIs.
- For example, the Amplify effect will have a specific QML viewer (`AmplifyEffectViewer.qml`).
- The generic `BuiltinEffectViewer.qml` acts as a container wrapper that loads these dedicated UIs.

This separation permits high-performance and tailored UI for built-in effects, contrasting with plugin UIs which may use vendor-supplied interfaces or generated parameter controls.

Sources:  
[src/effects/builtin/view/builtineffectviewloader.h](),  
[src/effects/builtin/view/builtineffectviewloader.cpp](),  
[src/effects/builtin/qml/Audacity/BuiltinEffects/BuiltinEffectViewer.qml]()

---

## Plugin-Specific Viewers

To support diverse plugin formats, Audacity defines viewer components and their C++ view models for each supported plugin family, loaded dynamically in effect dialogs.

### `VstViewer`

- **QML:** `VstViewer.qml`  
- **C++ ViewModel:** `VstViewModel`
- **Key Features:**
  - Hosts VST plugin native UI.
  - Uses a periodic `QTimer` to poll UI changes when playback is idle and update effect settings accordingly.
  - Supports switching between vendor UI and generated UI modes controlled by `IEffectsConfiguration`.
  - Parameters and preset changes are synchronized with the backend via `EffectInstance` and `IEffectInstancesRegister`.

### `AudioUnitViewer`

- **QML:** `AudioUnitViewer.qml` (macOS only)  
- **C++ ViewModel:** `AudioUnitViewModel`
- **Key Features:**
  - Hosts Audio Unit plugins using Apple's AudioToolbox UI.
  - Registers `AUEventListener` callbacks for parameter change notifications.
  - Synchronizes plugin UI and backend parameters.
  - Uses a periodic timer to commit settings updates.
  - Always uses vendor UI or Apple's generic UI internally, bypassing preference toggles.

### `Lv2Viewer`

- **QML:** `Lv2Viewer.qml` (Linux-focused)  
- **C++ ViewModel:** `Lv2ViewModel`
- **Key Features:**
  - Hosts LV2 plugin UIs.
  - Supports vendor UI or Audacity-generated fallback UI based on user preference.
  - Parameter synchronization with the backend effect instance.

### `GeneratedEffectViewer`

- **QML:** `GeneratedEffectViewer.qml`  
- **C++ ViewModel:** `GeneratedEffectViewerModel`
- **Key Features:**
  - Dynamically generates UI controls for effect parameters.
  - Used as a fallback if vendor UI fails or user selects generated UI mode.
  - Parameter metadata is retrieved via `IParameterExtractorService`, with integration to the effect's parameter list model.
  - Supports various parameter types (slider, toggle, dropdown, numeric, file, text).
  - Supports UI navigation and live preview/restoration actions.

This modular pattern enables supporting new plugin types and UI paradigms flexibly.

Sources:  
[src/effects/vst/qml/Audacity/Vst/VstViewer.qml](),  
[src/effects/vst/view/vstviewmodel.h](),  
[src/effects/vst/view/vstviewmodel.cpp](),  
[src/effects/audio_unit/qml/Audacity/AudioUnit/AudioUnitViewer.qml](),  
[src/effects/audio_unit/view/audiounitviewmodel.h](),  
[src/effects/audio_unit/view/audiounitviewmodel.cpp](),  
[src/effects/lv2/qml/Audacity/Lv2/Lv2Viewer.qml](),  
[src/effects/lv2/view/lv2viewmodel.h](),  
[src/effects/lv2/view/lv2viewmodel.cpp](),  
[src/effects/effects_base/qml/Audacity/Effects/GeneratedEffectViewer.qml](),  
[src/effects/effects_base/internal/effectsconfiguration.h](),  
[src/effects/effects_base/internal/effectsconfiguration.cpp:120-144](),  
[src/effects/effects_base/view/realtimeeffectviewerdialogmodel.cpp:203-206]()

---

## Generated Effect Viewers and Parameter Extraction

For third-party plugins when vendor UI is unavailable or not preferred, Audacity provides generated effect UIs driven by parameter metadata.

### Parameter Extraction Services

- Parameter metadata for plugins is extracted by specialized `IParameterExtractorService` implementations per effect family:
  - VST3 parameters are extracted via `VST3ParameterExtraction` [au3/libraries/au3-vst3/VST3ParameterExtraction.cpp]() bridging SDK types.
  - Nyquist parameters are extracted by `NyquistParameterExtractorService` [src/effects/nyquist/internal/nyquistparameterextractorservice.cpp]().
  - Other plugin formats have analogous extractors.
  
- The parameter metadata includes:
  - Parameter ID, name, description, and type (toggle, slider, dropdown, numeric, text, file, read-only).
  - Value ranges, default/current values, step size.
  - Enumerated value lists for dropdowns with localized display strings.
  - File type filters for file parameters.

### GeneratedEffectViewer.qml

- Uses `GeneratedEffectViewerModel` C++ view model for backend logic and data binding.
- Contains a `Repeater` that creates a `ParameterControl` (a QML component handling UI for various parameter types) for each parameter.
- Manages preview start/stop, gesture tracking, and value changes with the backend.
- Supports navigation panels for keyboard accessibility.

This mechanism gives a uniform fallback UI appearance that is consistent and accessible, compatible across multiple effect plugin types.

Sources:  
[src/effects/effects_base/qml/Audacity/Effects/GeneratedEffectViewer.qml](),  
[src/effects/effects_base/view/generatedeffectviewermodel.cpp](),  
[src/effects/nyquist/internal/nyquistparameterextractorservice.cpp](),  
[au3/libraries/au3-vst3/VST3ParameterExtraction.cpp]()

---

## EffectPresetsBar

The `EffectPresetsBar` QML component consolidates preset handling UI shared across the destructive and realtime effect dialogs.

### Features

- **Preset Selection Dropdown**  
  A `StyledDropdown` lists available presets for the current effect.

- **Save Preset Button**  
  Saves the current effect settings as a new or overwrite existing preset.

- **Reset Preset Button**  
  Reverts effect parameters to the loaded preset defaults.

- **Delete Preset Button**  
  Removes user-created presets.

- **Manage Presets Menu**  
  A three-dot menu exposing preset import/export and a toggle for vendor UI usage.

### Backing Model

- `EffectPresetsBarModel` provides properties and signals to manage the presets list, currently selected preset, and preset lifecycle operations.
- It interacts closely with `IEffectsConfiguration` for persistence and `IEffectInstancesRegister` for instance-specific data.
- Emits `onUseVendorUIChanged()` signals to allow dialogs to refresh UI when the user toggles vendor UI on or off.

This component is integrated into both destructive and realtime dialogs, ensuring user experience consistency in preset management.

```mermaid
flowchart TD
    EffectPresetsBar["EffectPresetsBar.qml"]
    EffectPresetsBarModel["EffectPresetsBarModel"]
    IEffectsConfiguration
    IEffectInstancesRegister

    EffectPresetsBarModel -->|Loads/Saves Presets| IEffectsConfiguration
    EffectPresetsBarModel -->|Accesses Effect Instance Data| IEffectInstancesRegister
    EffectPresetsBar -->|UI Interaction| EffectPresetsBarModel
```

Sources:  
[src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml](),  
[src/effects/effects_base/qml/Audacity/Effects/DestructiveEffectsViewerDialog.qml:89-92](),  
[src/effects/effects_base/qml/Audacity/Effects/RealtimeEffectViewerDialog.qml:53-56](),  
[src/effects/effects_base/internal/effectsconfiguration.cpp:120-144](),  
[src/effects/effects_base/internal/effectsconfiguration.cpp:151-177]()

---

## Effect Configuration Settings

Audacity manages effect UI preferences and last-used presets via the `EffectsConfiguration` class, leveraging the `muse::Settings` framework for persistence.

### Settings Managed

- **EffectUIMode**: Preference per effect whether to use the vendor-supplied UI (`VendorUI`) or Audacity's generated UI (`GeneratedUI`).  
- **Last Used Preset**: Stores the ID of the last preset loaded for each effect.

These preferences are stored under keys like `effects/effectUIMode/<EffectId>` and `effects/lastUsedPreset/<EffectId>`, serialized in JSON via `EffectConfigSettings`.

This mechanism ensures that when users reopen effect UIs, the system restores their preferred UI mode and last selection, providing a seamless workflow.

Sources:  
[src/effects/effects_base/internal/effectsconfiguration.h](),  
[src/effects/effects_base/internal/effectsconfiguration.cpp](),  
[src/effects/effects_base/view/effectsviewtypes.h:20-23](),  
[src/effects/effects_base/internal/effectconfigsettings.h](),  
[src/effects/effects_base/internal/effectconfigsettings.cpp:29-70]()

---

# Summary

The Audacity effect UI architecture provides a modular and extensible framework to render UIs for a variety of effect types and plugin families. Central abstractions like `IEffectViewLauncher` and dynamic dialogs allow uniform handling of destructive and real-time effects. Dedicated viewers support vendor UIs and custom built-in effects, while generated viewers ensure UI availability for all plugins. The `EffectPresetsBar` offers a consistent user experience for managing effect presets with persistent configurations. This architecture balances flexibility, usability, and maintainability for effect UI presentation in Audacity 4.

# References
- [docs/effect-view-architecture.md]()
- [src/effects/effects_base/qml/Audacity/Effects/DestructiveEffectsViewerDialog.qml:16-224]()
- [src/effects/effects_base/qml/Audacity/Effects/RealtimeEffectViewerDialog.qml:16-223]()
- [src/effects/effects_base/ieffectviewlauncher.h]()
- [src/effects/effects_base/internal/abstractviewlauncher.cpp:10-18]()
- [src/effects/vst/internal/vst3viewlauncher.cpp]()
- [src/effects/audio_unit/internal/audiounitviewlauncher.cpp]()
- [src/effects/lv2/internal/lv2viewlauncher.cpp]()
- [src/effects/builtin/view/builtineffectviewloader.h]()
- [src/effects/builtin/view/builtineffectviewloader.cpp]()
- [src/effects/builtin/qml/Audacity/BuiltinEffects/BuiltinEffectViewer.qml]()
- [src/effects/vst/qml/Audacity/Vst/VstViewer.qml]()
- [src/effects/vst/view/vstviewmodel.h]()
- [src/effects/vst/view/vstviewmodel.cpp]()
- [src/effects/audio_unit/qml/Audacity/AudioUnit/AudioUnitViewer.qml]()
- [src/effects/audio_unit/view/audiounitviewmodel.h]()
- [src/effects/audio_unit/view/audiounitviewmodel.cpp]()
- [src/effects/lv2/qml/Audacity/Lv2/Lv2Viewer.qml]()
- [src/effects/lv2/view/lv2viewmodel.h]()
- [src/effects/lv2/view/lv2viewmodel.cpp]()
- [src/effects/effects_base/qml/Audacity/Effects/GeneratedEffectViewer.qml]()
- [src/effects/effects_base/view/generatedeffectviewermodel.cpp]()
- [src/effects/nyquist/internal/nyquistparameterextractorservice.cpp]()
- [au3/libraries/au3-vst3/VST3ParameterExtraction.cpp]()
- [src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml]()
- [src/effects/effects_base/internal/effectsconfiguration.cpp:120-144]()
- [src/effects/effects_base/internal/effectsconfiguration.cpp:151-177]()
- [src/effects/effects_base/internal/effectconfigsettings.cpp:29-70]()

---

# Page: Built-in Effect Implementations

# Built-in Effect Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-components/SettingsVisitor.h
- src/appshell/qml/Audacity/AppShell/AlphaWelcomePopup.qml
- src/appshell/qml/Audacity/AppShell/MainToolBar.qml
- src/appshell/qml/Audacity/AppShell/ProjectPage/ProjectStatusBar.qml
- src/effects/builtin_collection/CMakeLists.txt
- src/effects/builtin_collection/amplify/AmplifyView.qml
- src/effects/builtin_collection/builtin_effects_collection.qrc
- src/effects/builtin_collection/changepitch/ChangePitchView.qml
- src/effects/builtin_collection/clickremoval/ClickRemovalView.qml
- src/effects/builtin_collection/dynamics/compressor/CompressionCurve.qml
- src/effects/builtin_collection/dynamics/compressor/CompressorView.qml
- src/effects/builtin_collection/dynamics/compressor/compressorsettingmodel.cpp
- src/effects/builtin_collection/dynamics/limiter/LimiterView.qml
- src/effects/builtin_collection/dynamics/limiter/limitersettingmodel.cpp
- src/effects/builtin_collection/equalization_common/equalizationenvelopeutils.cpp
- src/effects/builtin_collection/equalization_common/equalizationenvelopeutils.h
- src/effects/builtin_collection/filtercurveeq/FilterCurveEqTooltip.qml
- src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml
- src/effects/builtin_collection/filtercurveeq/filtercurveeq.cpp
- src/effects/builtin_collection/filtercurveeq/filtercurveeq.h
- src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.cpp
- src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h
- src/effects/builtin_collection/filtercurveeq/filtercurvemodel.cpp
- src/effects/builtin_collection/filtercurveeq/filtercurvemodel.h
- src/effects/builtin_collection/graphiceq/GraphicEqBoard.qml
- src/effects/builtin_collection/graphiceq/GraphicEqFader.qml
- src/effects/builtin_collection/graphiceq/GraphicEqView.qml
- src/effects/builtin_collection/graphiceq/equalizationbandsliders.cpp
- src/effects/builtin_collection/internal/builtincollectionloader.cpp
- src/effects/builtin_collection/loudness/NormalizeLoudnessView.qml
- src/effects/builtin_collection/noisereduction/NoiseReductionSlider.qml
- src/effects/builtin_collection/noisereduction/NoiseReductionView.qml
- src/effects/builtin_collection/normalize/NormalizeView.qml
- src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml
- src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/ParameterKnob.qml
- src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/SliderWithTextInput.qml
- src/effects/builtin_collection/reverb/ReverbView.qml
- src/effects/builtin_collection/reverb/reverbviewmodel.cpp
- src/effects/builtin_collection/slidingstretch/SlidingStretchCard.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchPitchControls.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchTempoControls.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchView.qml
- src/effects/builtin_collection/slidingstretch/slidingstretchsettingmodel.cpp
- src/effects/builtin_collection/slidingstretch/slidingstretchsettingmodel.h
- src/effects/builtin_collection/slidingstretch/slidingstretchviewmodel.cpp
- src/effects/builtin_collection/slidingstretch/slidingstretchviewmodel.h
- src/effects/builtin_collection/truncatesilence/TruncateSilenceView.qml
- src/shared/axis/axislabel.cpp
- src/shared/axis/axislabel.h
- src/shared/axis/axisticks.cpp
- src/shared/axis/axisticks.h
- src/shared/axis/axistypes.h
- src/shared/tests/CMakeLists.txt
- src/shared/tests/axisticks_tests.cpp
- src/uicomponents/qml/Audacity/UiComponents/components/GridPlot.qml
- src/uicomponents/qml/Audacity/UiComponents/components/ValueTooltip.qml

</details>



This page details the implementation of individual built-in effects found in `src/effects/builtin_collection/` within Audacity. It covers their C++ effect classes, QML views, and associated view models, as well as the shared infrastructure for axis and parameter handling in `src/shared/`.

## Overview of Built-in Effects

Audacity's built-in effects are implemented as a collection of C++ classes that handle the audio processing logic and QML components that provide the user interface. Each effect typically has:

- **C++ Effect Class**: Inherits from `Effect` or related base classes, implementing the audio processing algorithm (e.g., `AmplifyEffect`).
- **C++ View Model Class**: Derived from `BuiltinEffectModel` and exposes effect parameters and state to the QML UI (e.g., `AmplifyViewModel`).
- **QML View File**: Defines the user interface layout and interaction (e.g., `AmplifyView.qml`).

The module `effects_builtin_collection` [src/effects/builtin_collection/CMakeLists.txt:4-132]() collects and compiles these components, while `BuiltinCollectionLoader` handles their registration and integration during runtime [src/effects/builtin_collection/internal/builtincollectionloader.cpp:80-146]().

### Effect Registration Flow

Effect registration proceeds in three primary steps:

1. **C++ Effect Registration**  
   Each effect C++ class is registered in `BuiltinCollectionLoader::preInit()` through `BuiltinEffectsModule::Registration<EffectClass>`. This makes the effects available to the backend audio engine.

2. **View Model Singleton Registration**  
   In `BuiltinCollectionLoader::init()`, factories for view model classes are registered as QML singletons using `REGISTER_AUDACITY_EFFECTS_SINGLETON_TYPE(ViewModelFactory)`. This enables QML to instantiate effect view models.

3. **QML View Registration**  
   Each effect's QML view is associated with the effect's internal symbol via `builtinEffectsViewRegister()->regUrl()`, linking UI and backend.

```mermaid
graph TD
    A[BuiltinCollectionLoader::preInit()] --> B{BuiltinEffectsModule::Registration<EffectClass>};
    B --> C[C++ Effect Class (e.g., AmplifyEffect)];
    C --> D[BuiltinCollectionLoader::init()];
    D --> E{REGISTER_AUDACITY_EFFECTS_SINGLETON_TYPE(ViewModelFactory)};
    E --> F[C++ ViewModel Class (e.g., AmplifyViewModel)];
    F --> G{builtinEffectsViewRegister()->regUrl()};
    G --> H[QML View File (e.g., AmplifyView.qml)];
```

Sources:  
[src/effects/builtin_collection/internal/builtincollectionloader.cpp:80-146]()  
[src/effects/builtin_collection/CMakeLists.txt:4-132]()

## Common UI Components and Patterns

Built-in effect UIs share reusable QML components and parameter handling patterns.

### Parameter Knobs and Sliders

Interactive parameter controls implement user input for values:

- **Knobs**: `ParameterKnob.qml` and `BigParameterKnob.qml` provide rotary controls with acceleration and step adjustments. These wrap a C++ `ValueWarper` for non-linear parameter scaling [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml]().

- **Sliders**: `SliderWithTextInput.qml` combines slider and text entry for precise value setting.

These controls send `newValueRequested` and `commitRequested` signals to the view model, which applies changes to the effect's parameters. The view model notifies changes back to the UI via Qt signals, ensuring synchronization.

```mermaid
graph TD
    A[QML UI Component (ParameterKnob)] -->|newValueRequested(key, newValue)| B[C++ ViewModel];
    B -->|setParam(key, newValue)| C[C++ Effect];
    A -->|commitRequested()| B;
    B -->|commitSettings()| C;
    C -->|ParameterChanged signal| B;
    B -->|Q_PROPERTY NOTIFY| A;
```

Sources:  
[src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml]()  
[src/effects/builtin_collection/reverb/ReverbView.qml:43-95]()

### Effect Presets

Effect presets are managed by `EffectPresetsBarModel` which handles default, factory, and user presets. The model subscribes to parameter updates and tracks unsaved states. It persists preset information via `IPresetStatesRegister` and restores settings when appropriate.

Sources:  
[src/effects/effects_base/view/effectpresetsbarmodel.cpp]()  
[src/effects/effects_base/view/presetstatesregister.h]()

## Individual Built-in Effect Implementations

This section details several prominent built-in effects with their code structure and data flow.

---

### Amplify

The Amplify effect adjusts the volume of the audio clip or selection.

- **Effect Class**: `AmplifyEffect`  
  - Stores amplification ratio (`mRatio`) and clipping flag (`mCanClip`).  
  - Computes input peak values for display and adjustments.  
  - Applies real-time amplification in `ProcessBlock()` [src/effects/builtin_collection/amplify/amplifyeffect.cpp:60-174]().

- **View Model**: `AmplifyViewModel`  
  - Exposes `ampValue`, `newPeakValue`, and `canClip` properties.  
  - Sets amplification parameters in the effect and ensures valid states for applying.  
  - Responds to UI signals for updating amplification or peak [src/effects/builtin_collection/amplify/amplifyviewmodel.cpp:30-152]().

- **QML UI**: `AmplifyView.qml`  
  - Utilizes `SliderWithTextInput` components for "Amplification" and "New peak amplitude".  
  - Includes a checkbox to enable/disable clipping allowance [src/effects/builtin_collection/amplify/AmplifyView.qml]().

---

### Compressor

The Compressor effect reduces the dynamic range applying gain compression.

- **Effect Class**: `CompressorEffect` (backend C++ core, details not fully shown).

- **View Model**: `CompressorViewModel`  
  - Provides parameters like `attackMs`, `releaseMs`, `thresholdDb`, `compressionRatio`, `kneeWidthDb`, `makeupGainDb`.  
  - Emits signals on compression curve changes for UI refresh.

- **QML UI**: `CompressorView.qml`  
  - Uses `SettingKnob` components for parameter control.  
  - Embeds a `DynamicsPanel` to visualize compression behavior.  
  - Displays the compression curve with `CompressionCurve` component.  
  - Arranges multiple navigation panels for accessibility [src/effects/builtin_collection/dynamics/compressor/CompressorView.qml]().

---

### Reverb

Simulates acoustic reverberations characteristic of various spaces.

- **Effect Class**: `ReverbEffect` (C++ class implementing effect).

- **View Model**: `ReverbViewModel`  
  - Exposes parameters such as Room Size, Stereo Width, PreDelay, Hf Damping, Reverberance, Tone Low/High, Wet / Dry gain.  
  - Implements `setParam()` to update individual parameters.

- **QML UI**: `ReverbView.qml`  
  - Utilizes `BigParameterKnob` and `ParameterKnob` controls within a `GridLayout`.  
  - Sends parameter change requests and commits them to the effect via the view model.  
  - Provides buttons for resetting and toggling parameters, with navigation panels for keyboard control [src/effects/builtin_collection/reverb/ReverbView.qml:10-95]().

---

### Filter Curve EQ

A graphical equalizer allowing detailed frequency shaping via a curve.

- **Effect Class**: `FilterCurveEq` (core EQ implementation).

- **View Model**: `FilterCurveEqViewModel`  
  - Manages a `FilterCurveModel` representing EQ curve data.  
  - Properties for dB and frequency ranges, grid visibility, and frequency scale (linear/log).  
  - Provides zoom functionality on dB range (`zoomIn()`, `zoomOut()`).  
  - Updates axis ticks and labels dynamically using shared axis utilities.  
  - Converts frequency scales via `eq_common::envLogToLin` and `eq_common::envLinToLog` [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.cpp:30-225]().  

- **QML UI**: `FilterCurveEqView.qml`  
  - Uses `GridPlot` component for drawing frequency response.  
  - Checkboxes toggle the linear frequency scale and grid lines.  
  - Buttons provide Reset, Invert, Zoom In/Out actions.  
  - Houses navigation panels for keyboard accessibility and focused control.  
  - Displays tooltips for curve points interactively [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]().

```mermaid
graph TD
    UI["FilterCurveEqView.qml"] -->|bindsTo| VM["FilterCurveEqViewModel"];
    VM -->|manages| CurveModel["FilterCurveModel"];
    VM -->|uses| SharedAxis["src/shared/axis/axisticks.h/.cpp and axislabel.h/.cpp"];
    CurveModel -->|represents| Effect["FilterCurveEq"];
    UI -->|GridPlot shows| CurveModel;
```

---

### Graphic EQ

A set of fixed band faders for traditional equalization.

- **Effect Class**: `GraphicEq`

- **View Model**: `GraphicEqViewModel`  
  - Manages `GraphicEqBandsModel` which holds gain values per frequency band.

- **QML UI**: `GraphicEqView.qml`  
  - Employs `GraphicEqBoard.qml` as the core UI component managing bands and interactions.  
  - Individual bands use `GraphicEqFader.qml` for vertical fader sliders.  
  - Background grid is rendered using `GraphicEqGridLines.qml` [src/effects/builtin_collection/graphiceq/GraphicEqView.qml]().

---

### Change Pitch

Changes the pitch of audio without affecting tempo.

- **Effect Class**: `ChangePitchEffect` (included only if `USE_SOUNDTOUCH` is defined).  
- **View Model**: `ChangePitchViewModel` (conditional on USE_SOUNDTOUCH).  
- **QML UI**: `ChangePitchView.qml`  
  - Complex UI with dropdowns, increment controls, and toggles for pitch and quality settings.  
  - Multiple navigation panels support keyboard interaction [src/effects/builtin_collection/changepitch/ChangePitchView.qml]().

---

### Noise Reduction

Reduces unwanted background noise.

- **Effect Class**: `NoiseReductionEffect`

- **View Model**: `NoiseReductionViewModel`

- **QML UI**: `NoiseReductionView.qml`  
  - Comprises sliders and sliders with tooltips for noise profile reduction.  
  - Uses custom components like `NoiseReductionSlider.qml` [src/effects/builtin_collection/noisereduction/NoiseReductionView.qml]().

---

### Normalize

Adjusts amplitude to a target loudness level.

- **Effect Class**: `NormalizeEffect`

- **View Model**: `NormalizeViewModel`

- **QML UI**: `NormalizeView.qml` [src/effects/builtin_collection/normalize/NormalizeView.qml]().

---

## Shared Axis and Parameter Infrastructure (`src/shared/`)

Several effects, particularly equalizers, rely on axis and parameter utilities implemented in `src/shared/`.

### Axis Utilities

These utilities generate axis ticks and labels appropriate for audio parameter ranges, supporting both linear and logarithmic scales.

- **`axisticks.h/.cpp`**: Generates major and minor tick positions along an axis, given minimum, maximum, and scale type (`shared::AxisScale`) [src/shared/axis/axisticks.h/cpp]().

- **`axislabel.h/.cpp`**: Converts tick positions to human-readable labels with logic to prune clashing labels based on available space, ensuring clean UI display [src/shared/axis/axislabel.h/cpp]().

The `FilterCurveEqViewModel` uses these functions to calculate frequency axis ticks:

```mermaid
graph TD
    VM["FilterCurveEqViewModel"] -->|loFreq, hiFreq, scale| Ticks["shared::axisTicks()"];
    Ticks --> MTicks["shared::AxisTicks (major/minor)"];
    MTicks -->|with labelWidth and axisWidth| Labels["shared::labelsForTicks()"];
    Labels --> UI["FilterCurveEqView.qml shows axis labels"];
```

Sources:  
[src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.cpp:193-218]()  
[src/shared/axis/axisticks.h]()  
[src/shared/axis/axislabel.h]()

### Value Warper

For parameters with non-linear perception (e.g., frequency, gain), the value warper subsystem provides mappings between linear slider positions and perceptually linear values.

- **C++ Component**: `ValueWarper` and related transformers [src/effects/builtin_collection/common/valuewarper/valuewarper.h/cpp]() and [warpingtransformer.h/cpp]().

- **QML Component**: `ValueWarper.qml` wraps the C++ logic and is used in parameter knobs like `BigParameterKnob.qml` [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml:71]().

This allows rotary knobs and other controls to offer smooth, natural feeling adjustments.

Sources:  
[src/effects/builtin_collection/common/valuewarper/valuewarper.h]()  
[src/effects/builtin_collection/common/valuewarper/warpingtransformer.h]()  
[src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml]()  

---

This comprehensive design of built-in effects provides robust audio processing functionality with modern, accessible UI components in Audacity 4. The modular architecture and shared infrastructure ensure maintainability and extensibility across the effect collection.

Sources:  
- [src/effects/builtin_collection/internal/builtincollectionloader.cpp:80-146]()  
- [src/effects/builtin_collection/CMakeLists.txt:4-132]()  
- [src/effects/builtin_collection/amplify/amplifyeffect.cpp]()  
- [src/effects/builtin_collection/amplify/amplifyviewmodel.cpp]()  
- [src/effects/builtin_collection/amplify/AmplifyView.qml]()  
- [src/effects/builtin_collection/dynamics/compressor/CompressorView.qml]()  
- [src/effects/builtin_collection/reverb/ReverbView.qml]()  
- [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]()  
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.*]()  
- [src/effects/builtin_collection/graphiceq/GraphicEqView.qml]()  
- [src/effects/builtin_collection/changepitch/ChangePitchView.qml]()  
- [src/effects/builtin_collection/noisereduction/NoiseReductionView.qml]()  
- [src/effects/builtin_collection/normalize/NormalizeView.qml]()  
- [src/shared/axis/axisticks.*]()  
- [src/shared/axis/axislabel.*]()  
- [src/effects/builtin_collection/common/valuewarper/*]()  
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml]()

---

# Page: Tracks Panel and Realtime Effects

# Tracks Panel and Realtime Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/appshell/qml/Audacity/AppShell/ProjectPage/ProjectPage.qml
- src/effects/effects_base/internal/realtimeeffectservice.cpp
- src/effects/effects_base/internal/realtimeeffectservice.h
- src/effects/effects_base/irealtimeeffectservice.h
- src/playback/internal/au3/au3trackplaybackcontrol.cpp
- src/playback/internal/au3/au3trackplaybackcontrol.h
- src/playback/itrackplaybackcontrol.h
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/LabelTrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.h
- src/projectscene/view/trackspanel/trackitem.cpp
- src/projectscene/view/trackspanel/trackitem.h
- src/projectscene/view/trackspanel/wavetrackitem.cpp
- src/projectscene/view/trackspanel/wavetrackitem.h
- src/trackedit/tests/tracknavigationmodel_tests.cpp
- src/trackedit/view/tracknavigationmodel.cpp
- src/trackedit/view/tracknavigationmodel.h

</details>



This page provides a high-level overview of the Tracks Panel UI and the Realtime Effects system in Audacity. The Tracks Panel is the interface where users manage individual audio tracks, control their properties (volume, pan, mute, solo), and apply non-destructive realtime effects. The realtime effects system enables flexible, on-the-fly processing of audio without altering the original data, supporting seamless user experimentation.

As a parent page, this document summarizes the main components and their relationships. For detailed technical information, including QML and C++ component internals or real-time effect management internals, please refer to the linked child pages.

---

## Tracks Panel UI

The Tracks Panel is the central UI element for organizing and controlling audio tracks in a project. It is implemented primarily in QML, enabling a flexible, reactive layout and rich user interaction.

- The main QML component driving the panel is `TracksPanel.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]().

- Tracks are represented as list items using delegate components:
  - `TrackItem.qml` for generic tracks [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml]().
  - `WaveTrackItem.qml` specialized for audio waveform tracks [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml]().

- The panel relies on `PanelTracksListModel` (QML model) to supply track data.

### Track Controls

Each track item UI contains controls to manage essential track properties:

- **Volume Control:** Users adjust track playback volume via a slider (`VolumeSlider.qml`) integrated in `WaveTrackItem.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml:71-85]().

- **Pan Control:** Stereo pan position is adjusted with a knob control (e.g., `KnobControl.qml` or similar) included in track items [see WaveTrackItem.qml].

- **Mute and Solo:** Buttons to mute or solo the track are part of the standard track header controls.

- **Track Title and Rename:** Tracks display editable names using the `EditableLabel.qml` component [src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml](), allowing inline renaming via `TrackItem.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml:182-198]().

- **Add Track UI:** The `TracksTitleBar.qml` component contains the "Add Track" button and the controls for toggling the realtime effects panel [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml]().

Focus and keyboard navigation within the Tracks Panel are structured around `NavigationPanel` and `NavigationControl` entities. Navigation panels are created per track and include sub-panels for the track body, header controls, clips, labels, and vertical rulers.

```mermaid
graph TD
    TracksPanel["TracksPanel.qml"]
    StyledListView["StyledListView (track list)"]
    PanelTracksListModel["PanelTracksListModel (model)"]
    Loader["Loader (Loads TrackItem components)"]
    TrackItem["TrackItem.qml"]
    WaveTrackItem["WaveTrackItem.qml"]
    EditableLabel["EditableLabel.qml (Track Title)"]
    VolumeSlider["VolumeSlider.qml (Volume Control)"]
    PanKnob["PanKnob.qml (Pan Control)"]
    TracksTitleBar["TracksTitleBar.qml"]
    AddNewTrackPopup["AddNewTrackPopup.qml (Add Track Popup)"]

    TracksPanel --> StyledListView
    StyledListView --> PanelTracksListModel
    StyledListView --> Loader
    Loader --> TrackItem
    TrackItem --> WaveTrackItem
    TrackItem --> EditableLabel
    WaveTrackItem --> VolumeSlider
    WaveTrackItem --> PanKnob
    TracksPanel --> TracksTitleBar
    TracksTitleBar --> AddNewTrackPopup
```

**Tracks Panel UI Structure**

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumeSlider.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml]()
- [src/projectscene/view/trackspanel/paneltrackslistmodel.cpp]()

---

## Realtime Effects

Audacity features a sophisticated realtime effects subsystem that permits non-destructive effect processing on audio tracks and the master track. These effects can be added, reordered, modified, or removed in real time without modifying the underlying audio.

### Core Realtime Effect Service

- The `RealtimeEffectService` (C++ class in `realtimeeffectservice.cpp`) is the central backend component managing all realtime effect chains for tracks and the master track [src/effects/effects_base/internal/realtimeeffectservice.cpp]().

- It listens for project events such as track addition/removal and undo/redo to keep the effect state synchronized.

- It manages subscriptions to each track's `RealtimeEffectList` (effect chains) and emits signals on changes (add/remove/replace/move effects) to update UI models and views accordingly.

### UI Components for Realtime Effects

- Each track with effects displays them in a dedicated section managed by `TrackEffectsSection.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml]().

- Effects are listed with `TrackEffectList.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml](), which is backed by the `RealtimeEffectListModel` C++ model [src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp]() to reflect the current effects on a track.

- Each realtime effect item is shown using `RealtimeEffectListItem.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml](), which connects to a `RealtimeEffectListItemModel` for effect state and interaction.

- The `AddEffectMenuModel` (instantiated in `TrackEffectsSection.qml` in the "Add effect" button) provides a menu of available effects, allowing users to add new realtime effects to tracks.

### Interaction Flow

- When the user adds or modifies effects, `RealtimeEffectService` updates the track's `RealtimeEffectList`.

- The UI model `RealtimeEffectListModel` receives these updates and refreshes the list view shown in the track's effect section.

- Effect list items support reorder operations with visual drag handles and keyboard navigation support.

- Master track effects are handled similarly but are flagged distinctly (`isMasterTrack` property).

```mermaid
graph TD
    TracksPanel["TracksPanel.qml"]
    EffectColumn["ColumnLayout (Effect Section)"]
    RealtimeEffectSectionModel["RealtimeEffectSectionModel (QML)"]
    TrackEffectsSection["TrackEffectsSection.qml"]
    TrackEffectList["TrackEffectList.qml"]
    RealtimeEffectListModel["RealtimeEffectListModel (C++)"]
    RealtimeEffectListItem["RealtimeEffectListItem.qml"]
    RealtimeEffectListItemModel["RealtimeEffectListItemModel (C++)"]
    AddEffectButton["FlatButton 'Add effect'"]
    AddEffectMenuModel["AddEffectMenuModel (Effect Menu Model)"]
    RealtimeEffectService["RealtimeEffectService (C++)"]
    RealtimeEffectState["RealtimeEffectState (Effect data)"]

    TracksPanel --> EffectColumn
    EffectColumn --> RealtimeEffectSectionModel
    EffectColumn --> TrackEffectsSection

    TrackEffectsSection --> TrackEffectList
    TrackEffectList --> RealtimeEffectListModel
    TrackEffectList --> RealtimeEffectListItem

    RealtimeEffectListItem --> RealtimeEffectListItemModel
    RealtimeEffectListItemModel --> RealtimeEffectService
    AddEffectButton --> AddEffectMenuModel
    AddEffectMenuModel --> RealtimeEffectService
    RealtimeEffectService --> RealtimeEffectState
    RealtimeEffectListModel --> RealtimeEffectService
```

**Realtime Effects System Overview**

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml]()
- [src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp]()
- [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp]()
- [src/effects/effects_base/internal/realtimeeffectservice.cpp]()

---

## Navigation and Focus Management

The Tracks Panel integrates with the navigation system, which organizes keyboard focus and accessibility within various UI panels. This system uses logical `NavigationPanel` and `NavigationControl` objects.

- Per track, four navigation panels are maintained: track body, header controls, clip/label items, and vertical ruler.

- The `TrackNavigationModel` C++ class manages these panels and their order, ensuring seamless keyboard navigation across tracks and their controls [src/trackedit/view/tracknavigationmodel.cpp][src/trackedit/view/tracknavigationmodel.h]().

- The navigation controller listens to track list changes, updates panels, and routes focus accordingly.

---

## Child Pages

This parent page connects to two detailed child pages:

### 9.1 Track Panel Components

Documents the detailed QML and C++ components of the tracks panel UI, including:

- `TracksPanel.qml`, `TrackItem.qml`, `WaveTrackItem.qml`, `LabelTrackItem.qml`
- `TracksTitleBar.qml`
- Track controls like `KnobControl.qml`, `VolumeSlider.qml`, and `EditableLabel.qml`
- Track playback controls and context menus
- `AddNewTrackPopup.qml` and `TrackContextMenuModel`

For full component-level details, see [Track Panel Components](#9.1).

### 9.2 Realtime Effects Management

Covers the realtime effects subsystem:

- `RealtimeEffectService`
- `RealtimeEffectListModel` and `RealtimeEffectListItemModel`
- `RealtimeEffectListItemMenuModel`
- `AddEffectMenuModel`
- au3 RealtimeEffectState/List backend integration
- Handling of missing plugins
- The "Get Effects" MuseHub dialog
- Application of realtime effects per track in a non-destructive, live manner

For architecture and implementation of realtime effect handling, see [Realtime Effects Management](#9.2).

---

# Summary

The Tracks Panel and Realtime Effects form a tightly integrated part of Audacity's editing workflow, combining rich track control UI with a powerful realtime effect processing backend. This design supports a flexible, real-time responsive audio editing environment where users manage track properties and effects intuitively.

---

# References

The information in this page is based on the following source files:

- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml`
- `src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp`
- `src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp`
- `src/effects/effects_base/internal/realtimeeffectservice.cpp`
- `src/trackedit/view/tracknavigationmodel.cpp`
- `src/trackedit/view/tracknavigationmodel.h`

For detailed component and subsystem documentation, please follow the child pages linked above.

---

# Page: Track Panel Components

# Track Panel Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/appshell/qml/Audacity/AppShell/ProjectPage/ProjectPage.qml
- src/effects/effects_base/internal/realtimeeffectservice.cpp
- src/effects/effects_base/internal/realtimeeffectservice.h
- src/effects/effects_base/irealtimeeffectservice.h
- src/playback/internal/au3/au3trackplaybackcontrol.cpp
- src/playback/internal/au3/au3trackplaybackcontrol.h
- src/playback/itrackplaybackcontrol.h
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/LabelTrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml
- src/projectscene/view/tracksitemsview/clipcontextmenumodel.cpp
- src/projectscene/view/tracksitemsview/clipcontextmenumodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.h
- src/projectscene/view/trackspanel/trackcontextmenumodel.cpp
- src/projectscene/view/trackspanel/trackcontextmenumodel.h
- src/projectscene/view/trackspanel/trackitem.cpp
- src/projectscene/view/trackspanel/trackitem.h
- src/projectscene/view/trackspanel/wavetrackitem.cpp
- src/projectscene/view/trackspanel/wavetrackitem.h
- src/spectrogram/CMakeLists.txt
- src/spectrogram/internal/au3/au3spectrogramclipchannelpainter.h
- src/spectrogram/internal/au3/au3spectrogrampainter.cpp
- src/spectrogram/internal/au3/au3spectrogrampainter.h
- src/spectrogram/internal/au3/au3spectrogramtypes.h
- src/spectrogram/internal/spectrogramactionscontroller.cpp
- src/spectrogram/internal/spectrogramactionscontroller.h
- src/spectrogram/spectrogrammodule.cpp
- src/spectrogram/spectrogramtypes.h
- src/spectrogram/view/trackspectrogramcontextmenumodel.cpp
- src/spectrogram/view/trackspectrogramcontextmenumodel.h
- src/trackedit/dom/track.h
- src/trackedit/internal/trackedituiactions.h
- src/trackedit/tests/tracknavigationmodel_tests.cpp
- src/trackedit/view/tracknavigationmodel.cpp
- src/trackedit/view/tracknavigationmodel.h

</details>



This page provides an in-depth technical documentation of the components comprising the tracks panel in Audacity 4. It details both the QML visual components and the underlying C++ infrastructure, explaining their interaction, data flow, and roles within the track UI, playback control, and realtime effects workflow.

---

## Tracks Panel Overview

The Tracks Panel is a pivotal component in Audacity's ProjectScene, responsible for displaying, organizing, and controlling all audio and label tracks in a project. It tightly integrates track visualization, user interaction (e.g., selection, context menus), track controls (volume, pan, mute, solo), and realtime effects management.

The implementation relies heavily on QML for the user interface, backed by C++ models and controllers managing the track data, navigation, and commands.

### TracksPanel.qml

The `TracksPanel.qml` file is the main QML component rendering the track list and adjacent realtime effects sections. Key properties and components:

- **`tracksModel`**: An instance of `PanelTracksListModel` provides the QML view with track data.
- **`tracksViewState`**: Manages UI state such as collapsed tracks, vertical offset, and selections.
- **`effectSectionModel`**: Controls the visibility and interaction within the realtime effects sidepanel.
- **`view`**: The core `StyledListView` displays tracks using delegates dynamically loaded as either `WaveTrackItem` (audio) or `LabelTrackItem` (labels).
- **Layout**: Uses `RowLayout` and `ColumnLayout` to separate effects panel and main track list visually.

This component orchestrates the track items and effects sections, mediating layout, focus, and event handling.

```mermaid
graph TD
    TP[TracksPanel.qml]
    TP --> PTLM[PanelTracksListModel (C++)]
    TP --> TVSM[TracksViewStateModel (QML)]
    TP --> SV[StyledListView (QML)]
    SV --> L{Loader delegate}
    L --> WTI[WaveTrackItem.qml]
    L --> LTI[LabelTrackItem.qml]
    TP --> EC[ColumnLayout (Effects Section)]
    EC --> RESM[RealtimeEffectSectionModel (QML)]
    EC --> TES_Track[TrackEffectsSection (QML - per track)]
    EC --> TES_Master[TrackEffectsSection (QML - master track)]
    TP --> TTB[TracksTitleBar.qml (header bar)]
```

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml:13-202]()

---

## Track Visual Components

### TrackItem.qml

`TrackItem.qml` is the base QML component for all track headers providing:

- Display of the track icon, editable title via `EditableLabel.qml`.
- Context menu via `TrackContextMenuModel`.
- Mouse handling for selections, multi-select modifiers, and context menu invocation.
- Focus and navigation panel integration.
- Layout properties to support collapsed/expanded states and header trailing controls.

It acts as a container for common controls and interactions present across track types.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml:13-217]()

### WaveTrackItem.qml

Extends `TrackItem.qml` and adds audio track specific controls:

- `VolumeSlider.qml` for track volume adjustment.
- `KnobControl.qml` for stereo pan control.
- Mute and solo toggle buttons.
- Embedded `TrackEffectList` which displays realtime effects applied to this track.
- Layout and navigation targets for these controls.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml]()

### LabelTrackItem.qml

Specialized for label tracks showing mainly the label item content without audio controls.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/LabelTrackItem.qml]()

### TracksTitleBar.qml

The header bar of the tracks panel includes:

- A label "Tracks".
- The "Add track" button which triggers the `AddNewTrackPopup`.
- A "Realtime effects" title with a close button for toggling the effects side panel.
- Navigation panels and accessible properties for keyboard navigation.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml]()

### KnobControl.qml

Reusable rotary knob UI control used for pan adjustment:

- Supports mouse drag rotation with accurate value and step handling.
- Displays label text under the knob.
- Smooth visual feedback.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml]()

### VolumeSlider.qml

Vertical slider UI for volume control:

- Custom slider handle with mouse area for dragging.
- Value range and orientation set appropriately.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumeSlider.qml]()

### EditableLabel.qml

Inline editable label component used for track title editing:

- Display text normally.
- On double click, switches to `TextInput` for editing.
- Emits textEdited signals.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml]()

---

## C++ Models and Controllers

### PanelTracksListModel

C++ `QAbstractListModel` subclass backing `TracksPanel.qml`'s track list view:

- Maintains a list of wrapper `TrackItem` C++ objects exposing track properties.
- Observes the current trackedit project for track additions, removals, and changes.
- Observes selection state to highlight selected tracks.
- Provides data roles such as `trackId`, `title`, `icon`, `trackType`, `isSelected`, and `isFocused`.
- Updates the view through model signals (`dataChanged`, `beginInsertRows`, etc.).

This model bridges backend track data (`ITrackeditProject`) with the QML UI.

```mermaid
graph TD
    ITP[ITrackeditProject] -- tracksChanged, trackAdded, trackRemoved --> PTLM[PanelTracksListModel (C++)]
    ISC[ISelectionController] -- tracksSelected --> PTLM
    PTLM -- QAbstractListModel roles --> TV[TracksPanel.qml StyledListView]
    TV -- delegate itemData --> TI[TrackItem.qml]
    PTLM -- owns --> TI_Cpp[TrackItem (C++) wrapper]
    TI_Cpp -- properties --> TI (QML properties)
```

Sources:
- [src/projectscene/view/trackspanel/paneltrackslistmodel.cpp:20-110]()
- [src/projectscene/view/trackspanel/paneltrackslistmodel.h]()
- [src/projectscene/view/trackspanel/trackitem.cpp]()
- [src/projectscene/view/trackspanel/trackitem.h]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml]()

### TrackContextMenuModel

Provides the track context menu model, dynamically generating menu items based on track type (Mono, Stereo, Label) and current project state:

- Constructs menus like Rename, Duplicate, Delete, Move, Visualization modes, Track Color, Format, Rate, Meters & Monitoring, and specific stereo/mono track commands.
- Responds to updates with project history and selection changes to update checked states.
- Dispatches selected menu commands via `IActionsDispatcher` to the track edit subsystem.
- Often instantiated and used in `TrackItem.qml` for the right-click menu.

This model ensures contextual menu correctness and live-updating capabilities for track actions.

```mermaid
graph TD
    TI[TrackItem.qml] -- right-click triggers --> CML[ContextMenuLoader (QML)]
    CML -- uses --> TCM[TrackContextMenuModel (C++)]
    TCM -- fetches track info via --> ITP[ITrackeditProject]
    TCM -- creates menu list --> ML[MenuItemList]
    ML -- user selects item --> TCM
    TCM -- dispatches action --> IAD[IActionsDispatcher]
    IAD -- forwards to --> TEAC[TrackEditActionsController]
```

Sources:
- [src/projectscene/view/trackspanel/trackcontextmenumodel.cpp:1-171]()
- [src/projectscene/view/trackspanel/trackcontextmenumodel.h]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml]()
- [src/trackedit/internal/trackedituiactions.cpp]()

### TrackNavigationModel

Integrates with the Muse Framework navigation system to handle keyboard navigation within the tracks panel:

- Manages a collection of `NavigationPanel`s corresponding to each track's components: track header, track items (clips/labels), and vertical ruler.
- Creates navigation panels dynamically when tracks are added or removed, ordered for keyboard focus traversal.
- Subscribes to project and navigation controller signals to synchronize track focus and selection.
- Provides the default navigation control when no tracks exist.
- Connects with the `TrackNavigationController` which maps keyboard shortcuts to navigation actions.

This model supports accessibility and efficient keyboard navigation through the track UI components.

```mermaid
graph TD
    GC[IGlobalContext] -- currentTrackeditProjectChanged --> TNM[TrackNavigationModel (C++)]
    ITP[ITrackeditProject] -- trackAdded/Removed/Inserted --> TNM
    TNM -- creates --> NP[NavigationPanels (QML)]
    TNM -- activates navigation on track focus --> NP
    UI[TrackItem.qml / WaveTrackItem.qml] -- navigation panels --> NP
    AC[INavigationController] -- navigationChanged signal --> TNM
    TNM -- requestsPanelActivation --> AC
```

Sources:
- [src/trackedit/view/tracknavigationmodel.cpp:1-220]()
- [src/trackedit/view/tracknavigationmodel.h]()
- [src/trackedit/internal/tracknavigationcontroller.cpp]()
- [src/trackedit/internal/tracknavigationcontroller.h]()

---

## Track Playback Control

The actual audio playback control per track is managed through C++ wrappers:

- `Au3TrackPlaybackControl` implements `ITrackPlaybackControl` interfacing between the UI and playback backend.
- Tracks have playback controls responding to mute/solo states and can be controlled individually.
- UI components reflect and send commands to these playback controls.

(Details are primarily in C++ files not extensively covered here, e.g. `src/playback/internal/au3/au3trackplaybackcontrol.cpp`)

---

## AddNewTrackPopup and TrackContextMenuModel - QML & C++ Integration

### AddNewTrackPopup.qml

Provides a popup menu allowing the user to select the type of track to add:

- Options for Mono Audio Track, Stereo Audio Track, Label Track, and Time Track.
- Emits `createTrack` signal with the selected track type.
- Connected to the "Add track" button in `TracksTitleBar.qml`.

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml]()

### TrackContextMenuModel

Integrates with context menus shown on track right-click, displayed by `TrackItem.qml`. The menu model:

- Dynamically builds menu items adapted to track type.
- Updates menu state when the project or track changes.
- Facilitates move operations, format changes, and visualization toggles through actions.
- Commands are dispatched to the global action system for execution.

---

# Summary Mermaid Diagram: Track Panel QML and C++ Integration

```mermaid
graph TD
    TracksPanelQML[TracksPanel.qml (QML)]
    PanelTracksModel[PanelTracksListModel (C++)]
    TracksViewStateModelQML[TracksViewStateModel (QML)]
    StyledListViewQML[StyledListView (QML)]
    LoaderDelegate[Loader Delegate (QML)]
    WaveTrackItemQML[WaveTrackItem.qml (QML)]
    LabelTrackItemQML[LabelTrackItem.qml (QML)]
    TrackItemQML[TrackItem.qml (QML)]
    TrackContextMenuModel[TrackContextMenuModel (C++)]
    AddNewTrackPopupQML[AddNewTrackPopup.qml (QML)]
    TracksTitleBarQML[TracksTitleBar.qml (QML)]
    TrackNavigationModel[TrackNavigationModel (C++)]
    NavigationPanelsQML[NavigationPanels (QML)]

    TracksPanelQML --> PanelTracksModel
    TracksPanelQML --> TracksViewStateModelQML
    TracksPanelQML --> StyledListViewQML
    StyledListViewQML --> LoaderDelegate
    LoaderDelegate -->|trackType==audio| WaveTrackItemQML
    LoaderDelegate -->|trackType==label| LabelTrackItemQML
    WaveTrackItemQML --> TrackItemQML
    LabelTrackItemQML --> TrackItemQML
    TrackItemQML --> TrackContextMenuModel
    TracksPanelQML --> TracksTitleBarQML
    TracksTitleBarQML --> AddNewTrackPopupQML
    TracksPanelQML --> TrackNavigationModel
    TrackNavigationModel --> NavigationPanelsQML
    NavigationPanelsQML --> TrackItemQML
```

---

# Summary Mermaid Diagram: Track Context Menu and Action Dispatch Flow

```mermaid
graph TD
    TrackItemQML[TrackItem.qml]
    ContextMenuLoaderQML[ContextMenuLoader (QML)]
    TrackContextMenuModelCpp[TrackContextMenuModel (C++)]
    ITrackeditProjectCpp[ITrackeditProject (C++)]
    IActionsDispatcher[IactionsDispatcher (C++)]
    TrackEditActionsControllerCpp[TrackEditActionsController (C++)]

    TrackItemQML -- Right-click --> ContextMenuLoaderQML
    ContextMenuLoaderQML -- ShowMenu(TrackContextMenuModel.items) --> TrackContextMenuModelCpp
    TrackContextMenuModelCpp -- QueriesTrack --> ITrackeditProjectCpp
    TrackContextMenuModelCpp -- HandlesUserSelection --> IActionsDispatcher
    IActionsDispatcher -- DispatchAction --> TrackEditActionsControllerCpp
```

---

# Conclusion

The tracks panel components in Audacity 4 represent a carefully layered architecture bridging C++ backend logic and QML frontend UI. The combination of `TracksPanel.qml` with its supporting child components (`TrackItem.qml`, `WaveTrackItem.qml`, `TracksTitleBar.qml`, etc.) and C++ models (`PanelTracksListModel`, `TrackContextMenuModel`, `TrackNavigationModel`) provide a rich interactive track editing experience, facilitating advanced user workflows including realtime effect management, track control, and efficient keyboard navigation.

---
Sources:

- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml:1-202]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml:1-217]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/LabelTrackItem.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumeSlider.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml]()
- [src/projectscene/view/trackspanel/paneltrackslistmodel.cpp:20-110]()
- [src/projectscene/view/trackspanel/paneltrackslistmodel.h]()
- [src/projectscene/view/trackspanel/trackitem.cpp]()
- [src/projectscene/view/trackspanel/trackitem.h]()
- [src/projectscene/view/trackspanel/trackcontextmenumodel.cpp:1-171]()
- [src/projectscene/view/trackspanel/trackcontextmenumodel.h]()
- [src/trackedit/internal/trackedituiactions.cpp]()
- [src/trackedit/view/tracknavigationmodel.cpp:1-220]()
- [src/trackedit/view/tracknavigationmodel.h]()
- [src/trackedit/internal/tracknavigationcontroller.cpp]()
- [src/trackedit/internal/tracknavigationcontroller.h]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml]()

---

# Page: Realtime Effects Management

# 9.2 Realtime Effects Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-musehub/CMakeLists.txt
- au3/libraries/au3-musehub/MuseHubService.cpp
- au3/libraries/au3-musehub/MuseHubService.h
- au3/libraries/au3-realtime-effects/RealtimeEffectList.cpp
- au3/libraries/au3-realtime-effects/RealtimeEffectList.h
- au3/libraries/au3-realtime-effects/RealtimeEffectState.cpp
- au3/libraries/au3-realtime-effects/RealtimeEffectState.h
- src/appshell/qml/Audacity/AppShell/ProjectPage/ProjectPage.qml
- src/effects/effects_base/imissingeffectchecker.h
- src/effects/effects_base/internal/abstractviewlauncher.cpp
- src/effects/effects_base/internal/missingeffectchecker.cpp
- src/effects/effects_base/internal/missingeffectchecker.h
- src/effects/effects_base/internal/realtimeeffectservice.cpp
- src/effects/effects_base/internal/realtimeeffectservice.h
- src/effects/effects_base/irealtimeeffectservice.h
- src/effects/effects_base/qml/Audacity/Effects/MissingPluginsDialog.qml
- src/effects/effects_base/tests/effectsutils_tests.cpp
- src/project/tests/mocks/dummyeffectinstancefactory.h
- src/projectscene/qml/Audacity/ProjectScene/toolbars/GetEffectsDialog.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/GetEffectsMenu.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/internal/EffectCard.qml
- src/projectscene/qml/Audacity/ProjectScene/toolbars/internal/GetEffectsContent.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml
- src/projectscene/view/toolbars/geteffectsmodel.cpp
- src/projectscene/view/toolbars/geteffectsmodel.h
- src/projectscene/view/trackspanel/addeffectmenumodel.cpp
- src/projectscene/view/trackspanel/addeffectmenumodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.h
- src/projectscene/view/trackspanel/realtimeeffectmenumodelbase.cpp
- src/projectscene/view/trackspanel/realtimeeffectmenumodelbase.h
- src/trackedit/tests/tracknavigationmodel_tests.cpp
- src/trackedit/view/tracknavigationmodel.cpp
- src/trackedit/view/tracknavigationmodel.h

</details>



This page documents the realtime effects subsystem in Audacity, focusing on how non-destructive effects are applied per-track in real time. It covers the core C++ services and QML components involved, including `RealtimeEffectService`, `RealtimeEffectListModel`, `RealtimeEffectListItemModel`, `RealtimeEffectListItemMenuModel`, and `AddEffectMenuModel`. Additionally, it explains the integration with the legacy `au3` RealtimeEffectState/List classes, missing plugin handling, the "Get Effects" (MuseHub) dialog, and the overall flow for realtime effects management in the track panel.

---

## Overview of Realtime Effects

Audacity 4 introduces non-destructive, realtime effects that can be applied individually to tracks or the master track. These effects are processed dynamically during playback and do not permanently alter the source audio unless explicitly rendered destructively. This design enables users to experiment with effects, modify parameters, or reorder them freely without committing changes.

The underlying model builds on the legacy Audacity 3 `RealtimeEffectList` and `RealtimeEffectState` framework, wrapped by modern C++ services and exposed to QML for UI interaction.

---

## Core Components and Data Flow

Realtime effects management is implemented using several key C++ and QML components working together as follows:

| Component                        | Role                                                                                              |
|---------------------------------|-------------------------------------------------------------------------------------------------|
| **`RealtimeEffectService`**      | Central C++ service managing `RealtimeEffectList` for individual tracks and the master track, providing signals for UI synchronization and methods to add, remove, replace, move, and toggle effects.               |
| **`RealtimeEffectListModel`**    | QML-exposed model derived from `QAbstractListModel`, representing the realtime effect list of a track and bridging changes from `RealtimeEffectService` to QML views.                                         |
| **`RealtimeEffectListItemModel`** | Model representing a single realtime effect item, exposing properties like effect name and active state, and methods for effect dialog interaction.                                                          |
| **`RealtimeEffectListItemMenuModel`** | Context menu model for each realtime effect list item, enabling remove/replace actions.                                                                                   |
| **`AddEffectMenuModel`**         | Menu model supplying available effects for the "Add effect" functionality.                                                                              |
| **`au3` `RealtimeEffectState/List`** | Legacy backend classes managing effect instances and states per track and master track.                                                                     |
| **QML Components:**              | Includes `TrackEffectsSection.qml`, `TrackEffectList.qml`, `RealtimeEffectListItem.qml`, which render effects UI and handle user interaction.                                                   |
| **Missing Plugin Handling**     | Integrated dialogs/UI components handle cases where plugins are no longer available, ensuring graceful degradation.                                                    |
| **"Get Effects" (MuseHub) Dialog** | Provides UI to browse and acquire new effects via MuseHub integration.                                                                         |

### Realtime Effects Data Flow

```mermaid
graph TD
    subgraph "Audacity au3 Backend"
        WA[WaveTrack] -- "Contains RealtimeEffectList" --> RE[RealtimeEffectList]
        PRJ[AudacityProject] -- "Contains RealtimeEffectList (Master Track)" --> RE
        TRKLIST[TrackList] -- "Track addition/removal events" --> RES[RealtimeEffectService]
        RE -- "Subscribe changes" --> RES
    end

    subgraph "Audacity Frontend (src/)"
        RES[RealtimeEffectService] -- "Signals effect events" --> REM[RealtimeEffectListModel]
        REM -- "Holds" --> RIM[RealtimeEffectListItemModel]
        RIM -- "Property updates" --> QMLItem[RealtimeEffectListItem.qml]
        QMLItem -- "User interaction (toggle, reorder, edit)" --> REMM[RealtimeEffectListItemMenuModel]
        REMM -- "Calls service" --> RES
        RES -- "Add effect requests" <-- AEM[AddEffectMenuModel]

        RES -- "EffectSettingsChanged signal" --> RIM

        TrackEffectsSection[TrackEffectsSection.qml] -- "Contains" --> TrackEffectList[TrackEffectList.qml]
        TrackEffectList -- "Uses delegate" --> QMLItem
        TrackEffectsSection -- "Uses menu" --> AEM
    end
```
**Figure 9.2.1: Realtime Effects Management Data Flow**

---

## Realtime Effect Service (`RealtimeEffectService`)

Defined in [src/effects/effects_base/internal/realtimeeffectservice.h:1-103]() and implemented in [src/effects/effects_base/internal/realtimeeffectservice.cpp:1-194](), the `RealtimeEffectService` is the core C++ class managing realtime effects.

- It tracks `RealtimeEffectList` objects for each `WaveTrack` and the master track.
- It subscribes to project and track lifecycle events to register/unregister these effect lists.
- It exposes methods to add, remove, replace, move, and toggle effects:
  - `addRealtimeEffect(TrackId, EffectId)` adds a new effect.
  - `removeRealtimeEffect(TrackId, RealtimeEffectStatePtr)` removes an effect.
  - `replaceRealtimeEffect(TrackId, RealtimeEffectStatePtr, EffectId)` replaces an effect.
  - `moveRealtimeEffect(RealtimeEffectStatePtr, int)` changes effect order.
  - `setIsActive(RealtimeEffectStatePtr, bool)` toggles effect bypass.
  - `setTrackEffectsActive(TrackId, bool)` toggles all effects for a track.
- The service emits several asynchronous signals (`muse::async::Channel`) for observers (like UI models):
  - `realtimeEffectAdded()`, `realtimeEffectRemoved()`, `realtimeEffectReplaced()`, `realtimeEffectMoved()`, `realtimeEffectStackChanged()`, `effectSettingsChanged()`, and `isActiveChanged()`.

The service handles buffering effect changes during undo/redo and sends consolidated updates once the operation completes, improving UI responsiveness.

```mermaid
classDiagram
    class RealtimeEffectService {
        +init()
        +addRealtimeEffect(TrackId, EffectId)
        +removeRealtimeEffect(TrackId, RealtimeEffectStatePtr)
        +replaceRealtimeEffect(TrackId, RealtimeEffectStatePtr, EffectId)
        +moveRealtimeEffect(RealtimeEffectStatePtr, int)
        +isActive(RealtimeEffectStatePtr): bool
        +setIsActive(RealtimeEffectStatePtr, bool)
        +trackEffectsActive(TrackId): bool
        +setTrackEffectsActive(TrackId, bool)

        +realtimeEffectAdded(): Channel<TrackId, RealtimeEffectStatePtr>
        +realtimeEffectRemoved(): Channel<TrackId, RealtimeEffectStatePtr>
        +realtimeEffectReplaced(): Channel<TrackId, EffectChainLinkIndex, RealtimeEffectStatePtr>
        +realtimeEffectMoved(): Channel<TrackId, EffectChainLinkIndex, EffectChainLinkIndex>
        +realtimeEffectStackChanged(): Channel<TrackId>
        +isActiveChanged(): Channel<RealtimeEffectStatePtr>
        +effectSettingsChanged(): Notification
    }
```

Sources: [src/effects/effects_base/internal/realtimeeffectservice.cpp:1-194](), [src/effects/effects_base/internal/realtimeeffectservice.h:1-103]()

---

## Realtime Effect List Model (`RealtimeEffectListModel`)

The `RealtimeEffectListModel` is a `QAbstractListModel` that exposes realtime effect lists to QML.

- It tracks effects for either the master track or regular tracks, controlled by the `isMasterTrack` property.
- It subscribes to `RealtimeEffectService` channels to update its internal data structures:
  - Adds, removes, replaces, moves effects with efficient `beginInsertRows`, `beginRemoveRows`, and `dataChanged` signals, avoiding full list resets when possible.
  - On complex changes (like undo), it resets the model.
- It provides QML properties such as `trackName`, `trackEffectsActive`, and `trackSupportsEffects` for display.
- It stores its data as a map from `TrackId` to lists of `RealtimeEffectListItemModel` instances.

```mermaid
classDiagram
    class RealtimeEffectListModel {
        +load()
        +prop_isMasterTrack(): bool
        +prop_setIsMasterTrack(bool)
        +trackName(): QString
        +trackEffectsActive(): bool
        +setTrackEffectsActive(bool)
        -onAdded(TrackId, RealtimeEffectStatePtr)
        -onRemoved(TrackId, RealtimeEffectStatePtr)
        -onReplaced(TrackId, EffectChainLinkIndex, RealtimeEffectStatePtr)
        -onMoved(TrackId, EffectChainLinkIndex, EffectChainLinkIndex)
        -onChanged(TrackId)
    }
```

Sources: [src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp:17-190](), [src/projectscene/view/trackspanel/realtimeeffectlistmodel.h:17-30]()

---

## Realtime Effect List Item Model (`RealtimeEffectListItemModel`)

Each effect in the list is represented by a `RealtimeEffectListItemModel`, which exposes effect-specific data to QML:

- Holds a weak pointer to the `RealtimeEffectState` (legacy backend object managing effect state).
- Provides QML properties:
  - `effectName()` - Returns localized effect name or a "Missing effect" placeholder.
  - `prop_isActive()` / `prop_setIsActive()` - Get/set bypass state.
  - `prop_isAvailable()` - Whether the effect is present or missing.
  - `showEffectDialog()` - Invokes the UI to edit effect parameters via the `IEffectViewController`.
- Subscribes to `realtimeEffectService()->isActiveChanged()` and `effectSettingsChanged()` to update the UI reactively.

```mermaid
classDiagram
    class RealtimeEffectListItemModel {
        +RealtimeEffectListItemModel(QObject*, RealtimeEffectStatePtr)
        +~RealtimeEffectListItemModel()
        +effectName(): QString
        +prop_isActive(): bool
        +prop_setIsActive(bool)
        +showEffectDialog()
        +prop_isAvailable(): bool
        +prop_isMasterEffect(): bool
        +isActiveChanged()
    }
```

Sources: [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp:1-100](), [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h:1-48]()

---

## Realtime Effect List Item Menu Model (`RealtimeEffectListItemMenuModel`)

This model exposes context menu actions for each effect item:

- Provides menu options to remove the effect and to replace it with other effects from available menus.
- Calls into `RealtimeEffectService` when a menu item is triggered:
  - Removes the effect via `removeRealtimeEffect()`.
  - Replaces the effect via `replaceRealtimeEffect()`.
- Maintains checkmarks reflecting the currently selected effect.

It is implemented in [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.cpp:1-125]() and declared in the corresponding header.

Sources: [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.cpp:1-125](), [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.h]()

---

## Add Effect Menu Model (`AddEffectMenuModel`)

The `AddEffectMenuModel` provides the "Add effect" menu for users to insert new realtime effects on tracks or the master track:

- It queries the available realtime effects (provided by `RealtimeEffectService` and backend `EffectManager`).
- Builds menu hierarchies categorizing effects.
- When triggered, it calls `RealtimeEffectService::addRealtimeEffect()` with the selected effect.

Implemented in [src/projectscene/view/trackspanel/addeffectmenumodel.cpp]() and header [src/projectscene/view/trackspanel/addeffectmenumodel.h]().

Sources: [src/projectscene/view/trackspanel/addeffectmenumodel.cpp](), [src/projectscene/view/trackspanel/addeffectmenumodel.h]()

---

## QML Components Overview

### TrackEffectsSection.qml

Top-level container for realtime effects on either a single track or the master track.

- Manages layout with a header containing a bypass power button to toggle all effects on/off.
- Displays the `TrackEffectList.qml` component which shows the individual effects.
- Includes an "Add effect" button linked to `AddEffectMenuModel`.
- Handles navigation accessibility and styling.

Sources: [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml:1-180]()

### TrackEffectList.qml

A `StyledListView` rendering the effects list for a track.

- Uses `RealtimeEffectListModel` as its model.
- Delegate is `RealtimeEffectListItem.qml`, rendering each effect's UI.
- Supports keyboard and mouse navigation, with scrolling and focus restoration.

Sources: [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml:1-152]()

### RealtimeEffectListItem.qml

UI representation of a single realtime effect:

- Displays effect name, active (bypass) toggle button, reorder grip button, and a contextual menu.
- Supports drag-and-drop and keyboard-based reordering with visual previews.
- Opens effect parameters dialogs.
- Updates UI based on active state and missing effect detection.

```mermaid
classDiagram
    class RealtimeEffectListItemQML {
        +item: RealtimeEffectListItemModel
        +index: int
        +navigationPanel: NavigationPanel
        +innerNavigationActive: bool
        +innerGripReorderActive: bool
        +gripReorderTargetIndex: int
        +gripReorderCommitted(int, bool)
        +effectDialogOpened()
        -previewGripReorder(int)
        -commitGripReorder(bool)
        -activateInnerNavigation()
        -deactivateInnerNavigation()
    }
```

Sources: [src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml:1-230]()

---

## Missing Plugin Handling

If a plugin tied to a realtime effect is missing (uninstalled or unavailable), the system detects this via `RealtimeEffectState::IsEffectAvailable()` checks.

- UI elements display a "missing effect" message instead of effect name.
- Certain actions (like parameter editing) are disabled.
- The system may prompt users to install missing plugins through the "Get Effects" dialog or the Plugin Manager.

Sources: Relevant checks are made in `RealtimeEffectListItemModel::effectName()` [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp:53-68]() and `RealtimeEffectListItemMenuModel` disables replacement where unavailable [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.cpp:30-39]().

---

## Get Effects (MuseHub) Dialog

The "Get Effects" dialog is a custom UI allowing users to browse, download, and install new effects via the MuseHub service integration.

- Implemented mainly in QML in `GetEffectsDialog.qml` and associated model `GetEffectsModel`.
- Integrates MuseHub services to query available effect plugins.
- Accessible from the realtime effects panel or Plugin Manager.

Sources: [src/projectscene/qml/Audacity/ProjectScene/toolbars/GetEffectsDialog.qml](), [src/projectscene/view/toolbars/geteffectsmodel.cpp]()

---

## Applying Non-destructive Effects Per-track in Real-time

The system applies realtime effects non-destructively:

- Each track (`WaveTrack`) maintains a `RealtimeEffectList` of `RealtimeEffectState` objects representing the chain of applied effects.
- Playback engine queries these lists dynamically, processing audio through the active effects chain on each track.
- The master track has its own realtime effect chain.
- Bypass states (individual or per-track) control which effects are engaged.
- Changes in effect order, parameters, or enabled states propagate events through `RealtimeEffectService` to update UI and playback instantly.
- Effects can be opened for parameter adjustment with UI dialogs without interrupting playback.
- The underlying audio data remains unchanged until effects are destructively applied by user command.

---

# Summary Diagrams

### Figure 9.2.2 — Mapping Realtime Effects Subsystem Concepts to Code Entities

```mermaid
graph TD
    A["RealtimeEffectService (C++ class)"] --> B["RealtimeEffectList (au3 backend)"]
    A --> C["TrackId (int)"]
    A --> D["EffectId (string)"]
    A --> E["EffectChainLinkIndex (int)"]

    B --> F["WaveTrack (au3)"]
    B --> G["AudacityProject (au3)"]

    A --> H["muse::async::Channel signals"]
    H --> I["RealtimeEffectListModel (QAbstractListModel)"]
    I --> J["RealtimeEffectListItemModel (QObject)"]

    J --> K["RealtimeEffectState (au3 shared_ptr)"]
    J --> L["IEffectViewController -> Effect Dialogs"]

    I --> M["TrackEffectList.qml (ListView)"]
    M --> N["RealtimeEffectListItem.qml (Delegate)"]
    N --> O["RealtimeEffectListItemMenuModel (ContextMenu)"]

    P["TrackEffectsSection.qml"] --> M
    P --> Q["AddEffectMenuModel (Add Effect Menu)"]
    Q --> A
    O --> A

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#bfb,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#bfb,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style Q fill:#bfb,stroke:#333,stroke-width:2px
```

---

### Figure 9.2.3 — Audacity Realtime Effects UI Hierarchy and Interaction

```mermaid
graph TB
    EffectsPanel["TrackEffectsSection.qml"] --> EffectsList["TrackEffectList.qml"]
    EffectsList --> EffectItem["RealtimeEffectListItem.qml (effect item)"]
    EffectItem --> MenuModel["RealtimeEffectListItemMenuModel (context menu)"]
    EffectsPanel --> AddMenu["AddEffectMenuModel"]
    EffectItem --> EffectModel["RealtimeEffectListItemModel (C++ data)"]
    EffectsList --> EffectsModel["RealtimeEffectListModel (C++ list model)"]

    AddMenu <-->|addRealtimeEffect()| RealtimeEffectService["RealtimeEffectService (C++ backend)"]
    MenuModel <-->|remove/replaceEffect()| RealtimeEffectService
    EffectModel <-->|sync isActive and settings| RealtimeEffectService
    EffectsModel <-->|list updates via signals| RealtimeEffectService

    RealtimeEffectService --> AudacityProject["au3 AudacityProject Track effect lists"]

    style EffectsPanel fill:#ccf,stroke:#333,stroke-width:2px
    style EffectsList fill:#ccf,stroke:#333,stroke-width:2px
    style EffectItem fill:#ccf,stroke:#333,stroke-width:2px
    style MenuModel fill:#bfb,stroke:#333,stroke-width:2px
    style AddMenu fill:#bfb,stroke:#333,stroke-width:2px
    style EffectModel fill:#bfb,stroke:#333,stroke-width:2px
    style EffectsModel fill:#bfb,stroke:#333,stroke-width:2px
    style RealtimeEffectService fill:#bbf,stroke:#333,stroke-width:2px
    style AudacityProject fill:#f9f,stroke:#333,stroke-width:2px
```

---

# References and Sources

- `RealtimeEffectService` and related signals and methods  
  [src/effects/effects_base/internal/realtimeeffectservice.cpp:1-194](), [src/effects/effects_base/internal/realtimeeffectservice.h:1-103]()

- `RealtimeEffectListModel` and model updates  
  [src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp:17-190](), [src/projectscene/view/trackspanel/realtimeeffectlistmodel.h:17-30]()

- `RealtimeEffectListItemModel`, effect properties and state management  
  [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp:1-100](), [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h:1-48]()

- `RealtimeEffectListItemMenuModel` context menu interactions  
  [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.cpp:1-125](), [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.h]()

- `AddEffectMenuModel` menu population and actions  
  [src/projectscene/view/trackspanel/addeffectmenumodel.cpp](), [src/projectscene/view/trackspanel/addeffectmenumodel.h]()

- QML UI components:  
  - TrackEffectsSection.qml  
    [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml:1-180]()  
  - TrackEffectList.qml  
    [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml:1-152]()  
  - RealtimeEffectListItem.qml  
    [src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml:1-230]()

- Missing plugin handling code logic in ItemModel/model menu model  
  [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp:53-68](), [src/projectscene/view/trackspanel/realtimeeffectlistitemmenumodel.cpp:30-39]()

- Get Effects (MuseHub) dialog and model:  
  [src/projectscene/qml/Audacity/ProjectScene/toolbars/GetEffectsDialog.qml](), [src/projectscene/view/toolbars/geteffectsmodel.cpp]()

---

This comprehensive overview documents the realtime effects management subsystem in Audacity 4, providing technical detail about the implementation, data flow, and UI integration needed for maintenance and extension.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- SetupConfigure.cmake
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- ci_build.cmake
- help/CMakeLists.txt
- images/CMakeLists.txt
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp
- src/au3wrap/au3types.h
- src/au3wrap/internal/domaccessor.cpp
- src/au3wrap/internal/domaccessor.h
- src/au3wrap/internal/domconverter.cpp
- src/au3wrap/internal/domconverter.h
- src/effects/builtin/CMakeLists.txt
- src/effects/builtin/builtineffectsmodule.cpp
- src/effects/builtin/builtineffectsmodule.h
- src/effects/effects_base/CMakeLists.txt
- src/effects/effects_base/effecterrors.h
- src/effects/effects_base/effectsmodule.cpp
- src/effects/effects_base/effectsmodule.h
- src/effects/effects_base/effectstypes.h
- src/effects/effects_base/ieffectexecutionscenario.h
- src/effects/effects_base/ieffectsprovider.h
- src/effects/effects_base/internal/effectexecutionscenario.cpp
- src/effects/effects_base/internal/effectexecutionscenario.h
- src/effects/effects_base/internal/effectsprovider.cpp
- src/effects/effects_base/internal/effectsprovider.h
- src/effects/lv2/CMakeLists.txt
- src/effects/nyquist/nyquistprompt/nyquistpromptviewmodel.h
- src/playback/CMakeLists.txt
- src/projectscene/internal/projectsceneuiactions.cpp
- src/projectscene/internal/projectviewstate.cpp
- src/projectscene/internal/projectviewstate.h
- src/projectscene/iprojectviewstate.h
- src/projectscene/tests/CMakeLists.txt
- src/projectscene/tests/playcursorcontroller_tests.cpp
- src/projectscene/tests/snaptestaccess.h
- src/projectscene/types/projectscenetypes.h
- src/projectscene/view/common/tracksviewstatemodel.cpp
- src/projectscene/view/common/tracksviewstatemodel.h
- src/projectscene/view/playcursor/playcursorcontroller.cpp
- src/projectscene/view/playcursor/playcursorcontroller.h
- src/projectscene/view/playcursor/playpositionactioncontroller.cpp
- src/projectscene/view/timeline/timelinecontext.cpp
- src/projectscene/view/timeline/timelinecontext.h
- src/projectscene/view/toolbars/playbacktoolbarcustomisemodel.cpp
- src/projectscene/view/toolbars/playbacktoolbarmodel.cpp
- src/trackedit/dom/clip.h
- src/trackedit/internal/trackeditactionscontroller.cpp
- src/trackedit/internal/trackeditactionscontroller.h
- src/trackedit/internal/trackeditinteraction.cpp
- src/trackedit/internal/trackeditinteraction.h
- src/trackedit/internal/trackeditoperationcontroller.cpp
- src/trackedit/internal/trackeditoperationcontroller.h
- src/trackedit/itrackeditinteraction.h
- src/trackedit/tests/mocks/trackeditinteractionmock.h

</details>



This glossary defines the key codebase-specific terms, jargon, abbreviations, and domain concepts used in Audacity 4. It serves as a technical reference for onboarding engineers to quickly understand the dual-codebase architecture, important interfaces, and critical system components bridging the new Qt/QML frontend with the legacy Au3 backend.

---

## Core Architectural Terms

### AU3 / Legacy Backend
The original Audacity 3 backend codebase written in C++ with wxWidgets for UI. It contains the core audio engine, track, project, and effect processing logic.

- **Location:** `au3/` directory [CMakeLists.txt:41-41]()
- Covers ~2900 source files representing legacy domain objects and DSP algorithms.
- Interfaces with the new frontend via the `au3wrap` bridge.

---

### AU3WRAP (Legacy Bridge Module)
A wrapper module that exposes the legacy backend (`au3`) functionality via modern interfaces compatible with the Muse Framework and Qt/QML frontend.

- **Location:** `src/au3wrap/` directory [src/au3wrap/internal/domconverter.h:20-22]()
- Responsibilities:
  - Wraps legacy objects as interfaces.
  - Converts data between legacy `wxWidgets` types and Qt.
  - Manages legacy project lifecycle (`Au3Project`).
  - Provides implementations for track editing and playback.
- Key classes:
  - `Au3Project` manages current project state.
  - `DomConverter` synchronizes DOM models between modern and legacy representations.

---

### Muse Framework
A foundational infrastructure shared with MuseScore. Provides:

- **Dependency Injection (IoC):** via `muse::Inject` and `Contextable`.
- **Action Dispatching:** with `ActionCode` and `ActionQuery` for routing UI/user commands.
- **Modularity & Services:** loosely coupled service-provider architecture.
- **UI Infrastructure:** supports QML UI bindings and event channels.

- **Integration:** found in `muse/` submodule [CMakeLists.txt:24-31]()
- Used extensively in `projectscene`, `trackedit`, `effects`, and `playback` modules.

---

## Domain Concepts & Code Entities

### Interaction Interfaces
Abstract interfaces decouple the UI and logic from the concrete implementation, allowing gradual migration and mocking.

- **Examples:**
  - `ITrackeditInteraction` defines core track and clip editing operations (move clips, change title, trim, etc.) [src/trackedit/itrackeditinteraction.h:18-115]()
  - `IClipsInteraction`, `ITracksInteraction` separate clip-level and track-level operations.
- **Backend Implementation:** provided by `au3wrap` (`TrackeditInteraction`) and consumed by `TrackeditOperationController`.
- **Typical flow:** UI → TrackeditActionsController → TrackeditOperationController → ITrackeditInteraction → Au3 backend [src/trackedit/internal/trackeditactionscontroller.cpp:20-90](), [src/trackedit/internal/trackeditoperationcontroller.cpp:10-180]()

---

### ClipKey and TrackId
Opaque identifiers that represent audio clips and tracks within the project without exposing underlying pointers from legacy or modern domain models. They isolate frontend code from backend object lifetime.

- Defined in `trackedittypes.h` and exposed via interaction interfaces. [src/trackedit/itrackeditinteraction.h:25-33]()
- Used extensively for operations like moving clips, editing clip properties, and grouping.

---

### TrackFocus
A UI/interaction concept referring to which track currently has keyboard or editing focus, enabling keyboard shortcuts and multi-selection logic in the tracks panel.

- Managed within the `projectscene` module's interaction and selection controllers.
- Drives context-sensitive actions in track editing.

---

### Ripple Editing
An editing mode where cutting or inserting audio clips shifts downstream clips automatically to maintain seamless audio without gaps.

- Implemented via track and clip interaction interfaces.
- The `TrackeditOperationController` manages ripple edits as part of paste, cut, and delete operations.
- Supported by multiple action codes like `CUT_ALL_TRACKS_RIPPLE_CODE` and corresponding internal handlers. [src/trackedit/internal/trackeditactionscontroller.cpp:40-60]()

---

### Snap (Snapping)
A timeline editing feature that constrains clip movement or timeline selection edges to grid intervals, zero crossings, or clip boundaries for precision.

- Controlled via actions like `"snap"`, toggled in UI and commands. [src/projectscene/internal/projectsceneuiactions.cpp:120-130]()
- Snapping tolerance and behavior managed in `TimelineContext` which translates time to pixels and enforces snapping rules. [src/projectscene/view/timeline/timelinecontext.cpp:20-45]()

---

### EffectFamily
An enumerated grouping of effects by provenance or type, e.g., Builtin, Nyquist, Extension, VST, LV2.

- Used internally to categorize plugins and prioritize loading.
- The `EffectsProvider` consults EffectFamily to filter trusted plugins and obsolete extensions during scans. [src/effects/effects_base/internal/effectsprovider.cpp:90-150]()

---

### RealtimeEffectState
Data structure representing a non-destructive realtime effect applied to a track in real-time during playback.

- Managed in the `au3wrap` backend under the module `au3-realtime-effects`.
- Tracks panel UI components reflect realtime effects lists per track.
- Supports interaction with the AddEffectMenuModel for adding and managing realtime effects.

---

### TestFlow
A testing framework/module (`MUSE_MODULE_TESTFLOW`) integrated with the Muse Framework to support scripted UI and integration tests.

- Enables writing repeatable interaction scenarios for UI and backend functionality validation.
- Configured to be disabled in release builds for performance. [CMakeLists.txt:130-145]()

---

## Selected Technical Diagrams

### Mapping Natural Language Concepts to Track Editing Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User requests clip move or edit"]
        Timeline["Timeline snapping & ripple editing"]
    end

    subgraph "Frontend Controllers"
        TAC["TrackeditActionsController"]
        TOC["TrackeditOperationController"]
    end

    subgraph "Interaction Layer"
        ITI["ITrackeditInteraction (interface)"]
        TI["TrackeditInteraction (Au3wrap impl)"]
    end

    subgraph "Legacy Backend"
        Au3Track["au3::WaveTrack / Clip objects"]
        DomConv["DomConverter"]
    end

    UserAction --> TAC
    Timeline --> TAC
    TAC --> TOC
    TOC --> ITI
    ITI --> TI
    TI --> DomConv
    DomConv --> Au3Track
```

This diagram illustrates how editing user intents (moving clips, snapping, ripple editing) flow from the UI action controller layer through interface abstractions into legacy backend domain objects via `DomConverter`.

**Sources:**  
[src/trackedit/internal/trackeditactionscontroller.cpp:25-140](),  
[src/trackedit/internal/trackeditoperationcontroller.cpp:10-180](),  
[src/trackedit/itrackeditinteraction.h:18-108](),  
[src/au3wrap/internal/domconverter.cpp:10-80]()

---

### Mapping Audio Effect Plugin Management from UI to Backend

```mermaid
graph TD
    subgraph "Top-Level UI / User"
        User["User loads or applies effects"]
        PluginMgr["Plugin Manager UI"]
    end
    
    subgraph "Audio Effects Module"
        EP["EffectsProvider"]
        EffectMeta["EffectMeta data"]
        PluginReg["Plugin registration scenario"]
    end
    
    subgraph "Backend & Legacy"
        LegacyEffects["au3-effects::EffectManager"]
        RealtimeState["RealtimeEffectState (au3-realtime-effects)"]
    end

    User --> PluginMgr
    PluginMgr --> EP
    EP --> PluginReg
    PluginReg --> LegacyEffects
    EP --> EffectMeta
    LegacyEffects --> RealtimeState
```

This shows how user-driven actions in the effects UI and plugin managers interact with the `EffectsProvider` service, which manages scanning, registering, and interfacing legacy effect plugins and their realtime states.

**Sources:**  
[src/effects/effects_base/internal/effectsprovider.cpp:5-158](),  
[src/effects/effects_base/effectsmodule.cpp:10-80](),  
[src/effects/effects_base/internal/RealtimeEffectState.h:10-40]()

---

## Summary of Important Terms

| Term                     | Description                                                                                                      | Key Code / Location                                 |
|--------------------------|------------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| **AU3**                  | Legacy Audacity 3 C++ backend with wxWidgets UI and core audio logic.                                           | `au3/` directory [CMakeLists.txt:41-41]()          |
| **AU3WRAP**              | Bridge module wrapping legacy AU3 for modern frontend consumption.                                              | `src/au3wrap/` [src/au3wrap/internal/domconverter.h]() |
| **Muse Framework**        | Shared application framework supporting IoC, action dispatch, and UI architecture.                              | `muse/` submodule [CMakeLists.txt:24-31]()         |
| **ITrackeditInteraction**| Interface for track editing operations (move clips, trim, silence, etc.)                                        | `src/trackedit/itrackeditinteraction.h:18-118`()   |
| **ClipKey / TrackId**    | Opaque handles to clips and tracks used in editing interfaces.                                                  | `src/trackedit/internal/trackeditoperationcontroller.cpp:14-22()` |
| **DomConverter**          | Utility to sync modern Muse DOM with legacy au3 DOM representations.                                            | `src/au3wrap/internal/domconverter.h:20-50`()       |
| **Ripple Editing**        | Editing mode that shifts downstream clips when inserting or deleting audio.                                    | `src/trackedit/internal/trackeditactionscontroller.cpp:40-60` |
| **Snap / Snapping**       | Constraint system to align clips or selections to grid, zero-crossings, or clip boundaries.                    | `src/projectscene/internal/projectsceneuiactions.cpp:120-130` |
| **EffectFamily**          | Enumeration for effect plugin type (Builtin, Nyquist, Extension, VST, etc.), used for filtering and loading.    | `src/effects/effects_base/internal/effectsprovider.cpp:90-150` |
| **RealtimeEffectState**   | Represents non-destructive realtime effects applied on tracks, managed in au3 backend.                         | `src/au3-realtime-effects/RealtimeEffectState.h` (not shown, referenced) |
| **Testflow**              | Muse Framework-based testing framework for scripted UI and integration tests.                                  | `CMakeLists.txt:130-145`                            |

---

This page provides a technical vocabulary framework to navigate Audacity's layered architecture, supporting efficient onboarding and understanding of audio editing, effect processing, and UI interaction flows.

---

**Sources:**  
[src/au3wrap/internal/domconverter.h:20-22](),  
[src/trackedit/itrackeditinteraction.h:18-118](),  
[src/trackedit/internal/trackeditoperationcontroller.cpp:10-180](),  
[src/trackedit/internal/trackeditactionscontroller.cpp:25-140](),  
[src/projectscene/internal/projectsceneuiactions.cpp:120-130](),  
[src/effects/effects_base/internal/effectsprovider.cpp:5-158](),  
[CMakeLists.txt:24-31](),  
[CMakeLists.txt:130-145]()