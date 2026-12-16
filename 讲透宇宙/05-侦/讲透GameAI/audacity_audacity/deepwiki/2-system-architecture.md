<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 2 System Architecture · fetched 2026-11-12 -->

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

