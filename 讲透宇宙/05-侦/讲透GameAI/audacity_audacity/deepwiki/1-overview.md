<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 1 Overview · fetched 2026-11-12 -->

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

