# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [dist/Arch/PKGBUILD](dist/Arch/PKGBUILD)
- [dist/ImHex-9999.ebuild](dist/ImHex-9999.ebuild)
- [dist/get_deps_archlinux.sh](dist/get_deps_archlinux.sh)
- [dist/get_deps_debian.sh](dist/get_deps_debian.sh)
- [dist/get_deps_fedora.sh](dist/get_deps_fedora.sh)
- [dist/get_deps_msys2.sh](dist/get_deps_msys2.sh)
- [dist/msys2/PKGBUILD](dist/msys2/PKGBUILD)

</details>



ImHex is a sophisticated, open-source hex editor designed for reverse engineers, programmers, and binary data analysis. It bridges the gap between traditional hex editors and complex forensic tools by providing a powerful, extensible environment for data interpretation [README.md:10-11]().

This document serves as a high-level technical entry point into the ImHex codebase, covering its architectural philosophy, core systems, and organizational structure.

## What is ImHex?

ImHex is a feature-rich binary analysis platform that provides advanced functionality for viewing, analyzing, editing, and interpreting binary data. It is built on a modular C++ foundation [CMakeLists.txt:48]() and utilizes a custom UI framework built atop ImGui, GLFW, and OpenGL.

### Key Capabilities
- **Sophisticated Hex View**: Features byte patching, infinite undo/redo, and colorful highlighting based on data interpretation [README.md:65-91]().
- **Pattern Language**: A custom C++-like language (`libpl`) for parsing and visualizing complex binary structures in real-time [README.md:93-104]().
- **Extensible Provider System**: Abstraction layer for accessing data from files, physical disks, GDB remote debugging sessions, and process memory [README.md:144-150]().
- **Node-Based Data Processor**: A visual programming interface for transforming and decrypting data buffers [README.md:56]().
- **Plugin Architecture**: Support for dynamic loading of `.hexplug` modules to extend UI and core functionality [cmake/modules/ImHexPlugin.cmake:28]().

For installation instructions, bootstrapping local environments, dependency scripts (such as `dist/get_deps_debian.sh` [dist/get_deps_debian.sh:1-45](), `dist/get_deps_archlinux.sh` [dist/get_deps_archlinux.sh:1-35](), and `dist/get_deps_msys2.sh` [dist/get_deps_msys2.sh:1-22]()), and first-run experiences, see [Getting Started & Installation](#1.1).

Sources: [README.md:10-11](), [README.md:62-150](), [CMakeLists.txt:48](), [cmake/modules/ImHexPlugin.cmake:21-30](), [dist/get_deps_debian.sh:1-45](), [dist/get_deps_archlinux.sh:1-35](), [dist/get_deps_msys2.sh:1-22]()

## Architectural Philosophy & Repository Structure

The ImHex codebase is organized into several distinct layers to ensure portability, testability, and extensibility:
1.  **`liblibimhex`**: The core logic library containing the API, provider interfaces, and registry systems [lib/libimhex/CMakeLists.txt:2]().
2.  **Main Executable (`main/`)**: The GUI entry point, handling windowing, the rendering loop, and platform-specific initialization [main/gui/CMakeLists.txt:3-28]().
3.  **Plugins (`plugins/`)**: Independent modules that register new views, providers, and tools into the `ContentRegistry` [cmake/modules/ImHexPlugin.cmake:1-30]().
4.  **External Libraries (`lib/external`)**: Core logic like the `pattern_language` engine (`libpl`) and utility libraries like `libwolv` are maintained as submodules or external dependencies [cmake/sdk/CMakeLists.txt:36-40]().

For a complete tour of the top-level directories (`lib/libimhex`, `main/`, `plugins/`, `dist/`, `resources/`, `tests/`, `cmake/`) and their interrelationships, see [Repository Layout](#1.2).

### Core Architecture Map

The following diagram bridges the high-level system concepts to the specific code entities that implement them.

**Diagram: Core Architecture and Code Entities**

```mermaid
graph TD
    subgraph "UI_Layer [main/gui]"
        AppMain["main.cpp"]
        Window["window.cpp"]
        Splash["splash_window.cpp"]
    end
    
    subgraph "Core_Library [lib/libimhex]"
        ImHexAPI["imhex_api.cpp"]
        ContentRegistry["content_registry.cpp"]
        EventManager["event_manager.cpp"]
        TaskManager["task_manager.cpp"]
    end
    
    subgraph "Data_Abstraction"
        ProviderBase["prv::Provider"]
        FileProvider["FileProvider"]
        MemoryProvider["MemoryProvider"]
    end
    
    subgraph "Logic_Engines"
        PLRuntime["pl::PatternLanguage"]
        DataProc["DataProcessor"]
    end

    AppMain --> Window
    Window --> ContentRegistry
    ContentRegistry --> Logic_Engines
    Logic_Engines --> ProviderBase
    ProviderBase --> FileProvider
    ProviderBase --> MemoryProvider
    ImHexAPI --> EventManager
    ImHexAPI --> TaskManager
```

Sources: [main/gui/CMakeLists.txt:3-28](), [lib/libimhex/CMakeLists.txt:7-12](), [lib/libimhex/CMakeLists.txt:49-53](), [cmake/sdk/CMakeLists.txt:36-40]()

## Key Subsystems Overview

### The Provider System
The `prv::Provider` class acts as the interface between the hex editor and the underlying data source, allowing ImHex to treat a remote debugging session, physical storage, or a local file uniformly. Undo and redo stacks are integrated directly at this layer [lib/libimhex/CMakeLists.txt:49-54]().

### The Registry & Plugin System
ImHex uses a centralized `ContentRegistry` to manage extensibility. Plugins use custom CMake macros like `add_imhex_plugin` and entry macros like `IMHEX_PLUGIN_SETUP` to register UI components, binary inspectors, and custom file handlers dynamically or statically [cmake/modules/ImHexPlugin.cmake:1-30]().

### Event & Task Management
- **`EventManager`**: A decoupled messaging system for application-wide pub/sub notifications (such as region selections or provider changes) [lib/libimhex/CMakeLists.txt:9]().
- **`TaskManager`**: Handles background execution queues, thread pools, and deferred tasks to maintain a responsive user interface during heavy file analysis [lib/libimhex/CMakeLists.txt:10]().

**Diagram: Data and Control Flow**

```mermaid
sequenceDiagram
    participant UI as "ViewHexEditor"
    participant API as "ImHexApi::Provider"
    participant PRV as "prv::FileProvider"
    participant EVT as "EventManager"

    UI->>API: getActive()
    API-->>UI: Provider*
    UI->>PRV: read(offset, size)
    PRV-->>UI: byte_buffer
    
    Note over UI: User Patches Byte
    UI->>PRV: write(offset, data)
    PRV->>EVT: post(EventProviderDataChanged)
    EVT->>UI: Trigger Redraw
```

Sources: [lib/libimhex/CMakeLists.txt:7-12](), [lib/libimhex/CMakeLists.txt:49-54](), [cmake/modules/ImHexPlugin.cmake:1-30]()

## Child Pages

For a deeper dive into specific areas of ImHex, consult the following child sections:
- **[Getting Started & Installation](#1.1)** — Local environment setup, compilation instructions, dependency scripts (`dist/get_deps_*.sh`), packaging formats (`dist/Arch/PKGBUILD` [dist/Arch/PKGBUILD:1-30](), `dist/ImHex-9999.ebuild` [dist/ImHex-9999.ebuild:1-43]()), and out-of-box tutorials.
- **[Repository Layout](#1.2)** — Comprehensive directory guide covering `lib/libimhex`, `main/`, `plugins/`, `dist/`, `resources/`, `tests/`, and `cmake/`.

Sources: [dist/Arch/PKGBUILD:1-30](), [dist/ImHex-9999.ebuild:1-43]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [dist/Arch/PKGBUILD](dist/Arch/PKGBUILD)
- [dist/ImHex-9999.ebuild](dist/ImHex-9999.ebuild)
- [dist/get_deps_archlinux.sh](dist/get_deps_archlinux.sh)
- [dist/get_deps_debian.sh](dist/get_deps_debian.sh)
- [dist/get_deps_fedora.sh](dist/get_deps_fedora.sh)
- [dist/get_deps_msys2.sh](dist/get_deps_msys2.sh)
- [dist/msys2/PKGBUILD](dist/msys2/PKGBUILD)
- [lib/libimhex/include/hex/api/localization_manager.hpp](lib/libimhex/include/hex/api/localization_manager.hpp)
- [lib/libimhex/source/api/localization_manager.cpp](lib/libimhex/source/api/localization_manager.cpp)
- [plugins/builtin/source/content/out_of_box_experience.cpp](plugins/builtin/source/content/out_of_box_experience.cpp)

</details>



## Purpose and Scope
This page covers the technical workflows required to set up, build, and initialize ImHex from source or installation packages. It details the platform-specific dependency installation scripts located in the `dist/` directory, packaging configurations across various distributions, and the Out-Of-Box Experience (OOBE) initialization routine handled by the builtin plugin.

---

## Dependency Resolution & Local Build Environment

Before building ImHex from source, required system libraries, compilers, and build tools must be installed. ImHex provides automated dependency resolution scripts for major Linux distributions and Windows (via MSYS2) within the `dist/` directory.

### Dependency Scripts Implementation
Each shell script targets a specific package manager to install the required graphics toolkits (Wayland, X11, OpenGL), compression libraries (`zlib`, `zstd`, `lz4`, `bzip2`, `xz`), crypto (`mbedtls`), parsing libraries (`yara`, `file`), and GUI dependencies (`freetype`, `fontconfig`, `gtk3`).

- **Debian / Ubuntu**: `dist/get_deps_debian.sh` installs build essentials, `gcc-16`, `cmake`, `ninja-build`, and development headers for Wayland, X11, MbedTLS, and compression utilities [dist/get_deps_debian.sh:1-45]().
- **Arch Linux**: `dist/get_deps_archlinux.sh` invokes `pacman` to fetch `cmake`, `gcc`, `lld`, `mbedtls`, `yara`, and related development packages [dist/get_deps_archlinux.sh:1-35]().
- **Fedora / RHEL**: `dist/get_deps_fedora.sh` uses `dnf` to install `cmake`, `gcc-c++`, `mbedtls-devel`, and graphics development libraries [dist/get_deps_fedora.sh:1-30]().
- **MSYS2 (Windows)**: `dist/get_deps_msys2.sh` configures MinGW packages using `pacboy` for cross-platform compilation under Windows [dist/get_deps_msys2.sh:1-22]().

```mermaid
graph TD
    A["User Environment"] --> B{"Select OS Script"}
    B -->|"Debian/Ubuntu"| C["dist/get_deps_debian.sh"]
    B -->|"Arch Linux"| D["dist/get_deps_archlinux.sh"]
    B -->|"Fedora"| E["dist/get_deps_fedora.sh"]
    B -->|"MSYS2"| F["dist/get_deps_msys2.sh"]
    
    C --> G["Apt Package Manager"]
    D --> H["Pacman Package Manager"]
    E --> I["DNF Package Manager"]
    F --> J["Pacboy Mingw Toolchain"]

    G --> K["System Build Dependencies Ready"]
    H --> K
    I --> K
    J --> K

    style A fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [dist/get_deps_debian.sh:1-45](), [dist/get_deps_archlinux.sh:1-35](), [dist/get_deps_fedora.sh:1-30](), [dist/get_deps_msys2.sh:1-22]()*

---

## Packaging Formats & Distribution Configs

ImHex supports multiple packaging formats defined across the repository. These configurations manage compilation flags, file staging, and dependency tracking for package maintainers.

- **Arch Linux (AUR/Bin)**: `dist/Arch/PKGBUILD` defines dependencies such as `mbedtls`, `fontconfig`, `yara`, and specifies staging rules for binaries, plugins, and shared resource folders (`constants`, `encodings`, `includes`, `magic`, `patterns`) [dist/Arch/PKGBUILD:1-30]().
- **Gentoo Ebuild**: `dist/ImHex-9999.ebuild` provides live-git ebuild integration, defining build-time dependencies (`dev-cpp/nlohmann_json`, Wayland/X11 libraries) and runtime dependencies [dist/ImHex-9999.ebuild:1-43]().
- **MSYS2 MinGW-w64**: `dist/msys2/PKGBUILD` builds ImHex for Windows using `MinGW Makefiles`, handling prefix installation and license staging [dist/msys2/PKGBUILD:1-48]().
- **Official Binaries & Installers**: Precompiled packages (AppImage, Flatpak, Snap, DEB, RPM, macOS DMG, and Windows Installers) are documented in `INSTALL.md` [INSTALL.md:1-108]().

```mermaid
graph TD
    subgraph "Packaging Manifests"
        A["dist/Arch/PKGBUILD"]
        B["dist/ImHex-9999.ebuild"]
        C["dist/msys2/PKGBUILD"]
        D["INSTALL.md Specifications"]
    end

    A --> E["Arch Linux Pacman Package (.pkg.tar.zst)"]
    B --> F["Gentoo Portage Package (ebuild)"]
    C --> G["MinGW-w64 Windows Binary"]
    D --> H["AppImage / Flatpak / Snap / DEB / RPM / DMG"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [dist/Arch/PKGBUILD:1-30](), [dist/ImHex-9999.ebuild:1-43](), [dist/msys2/PKGBUILD:1-48](), [INSTALL.md:1-108]()*

---

## First-Run Experience (Out-of-Box Experience & Tutorials)

Upon launching ImHex for the first time, the application triggers the Out-Of-Box Experience (OOBE) modal interface. This view welcomes users, showcases features via interactive sliders and animations, and introduces them to the interface.

### OOBE Implementation Details
The OOBE routine is implemented in `plugins/builtin/source/content/out_of_box_experience.cpp`:
- **Frame Rate Control**: `ImHexApi::System::unlockFrameRate()` ensures smooth animations during initial rendering [plugins/builtin/source/content/out_of_box_experience.cpp:70]().
- **Animation Blending**: The helper class `Blend` interpolates alpha and slide-in offsets based on `ImGui::GetIO().DeltaTime` [plugins/builtin/source/content/out_of_box_experience.cpp:38-61]().
- **Window Management**: `drawOutOfBoxExperience()` creates a full-window un-dockable overlay (`ImGuiWindowFlags_NoDocking | ImGuiWindowFlags_NoTitleBar`) positioned over the main ImHex window [plugins/builtin/source/content/out_of_box_experience.cpp:64-78]().

```mermaid
sequenceDiagram
    participant Main as Application Startup
    participant OOBE as drawOutOfBoxExperience()
    participant Blend as Blend Animation Engine
    participant UI as ImGui Renderer

    Main->>OOBE: Register/Trigger OOBE event listener
    OOBE->>UI: ImHexApi::System::unlockFrameRate()
    OOBE->>UI: Set window position & size to match main window
    loop Every Frame until OOBE completed
        OOBE->>Blend: operator float() update with DeltaTime
        Blend-->>OOBE: Return interpolated opacity/position factor
        OOBE->>UI: ImGui::ImageWithBg() & ImGuiExt::TextFormattedCentered()
        UI-->>OOBE: Render welcome banner, feature slides, and buttons
    end
    OOBE->>Main: Transition to standard workspace / Welcome Screen
```
*Sources: [plugins/builtin/source/content/out_of_box_experience.cpp:38-115]()*

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/build_helpers.cmake](cmake/build_helpers.cmake)
- [cmake/modules/ImHexPlugin.cmake](cmake/modules/ImHexPlugin.cmake)
- [cmake/sdk/CMakeLists.txt](cmake/sdk/CMakeLists.txt)
- [lib/libimhex/CMakeLists.txt](lib/libimhex/CMakeLists.txt)
- [lib/libimhex/include/hex.hpp](lib/libimhex/include/hex.hpp)
- [lib/libimhex/include/hex/helpers/types.hpp](lib/libimhex/include/hex/helpers/types.hpp)
- [resources/dist/windows/icon.ico](resources/dist/windows/icon.ico)
- [resources/dist/windows/imhex.manifest](resources/dist/windows/imhex.manifest)
- [resources/icon.svg](resources/icon.svg)
- [resources/resource.rc](resources/resource.rc)

</details>



## Purpose and Scope

This document provides a technical tour of the ImHex source tree top-level directories (`lib/libimhex`, `main`, `plugins`, `dist`, `resources`, `tests`, `cmake`) and details how they interact during configuration, compilation, and execution. The build system is anchored by the root `CMakeLists.txt` file, which orchestrates target generation, dependency management, and target linking across these directories `[CMakeLists.txt:1-112]().`

Sources: `[CMakeLists.txt:1-112]()`

---

## Top-Level Directory Overview

The following table summarizes the responsibilities of each top-level directory in the ImHex codebase:

| Directory | Technical Role & Contents |
| :--- | :--- |
| `lib/libimhex/` | Core C++23 library containing core APIs, providers, data processors, helpers, and UI base classes (`[lib/libimhex/CMakeLists.txt:6-73]()`). |
| `main/` | Main application executable target, window management, and entry point routine. |
| `plugins/` | Extensible functional modules (hex editor, pattern language, disassembler, etc.) loaded dynamically or statically (`[cmake/modules/ImHexPlugin.cmake:1-30]()`). |
| `cmake/` | Build scripts, macros, platform helpers, Find-modules, and the plugin SDK definition (`[cmake/build_helpers.cmake:1-206]()`, `[cmake/sdk/CMakeLists.txt:1-48]()`). |
| `resources/` | Native platform resources including Windows resource scripts (`[resources/resource.rc:1-34]`), manifests (`[resources/dist/windows/imhex.manifest:1-18]`), and vector icons. |
| `dist/` | Packaging configurations, dependency download scripts, and CI helper files. |
| `tests/` | Unit test infrastructure, plugin tests, and test runner targets (`[CMakeLists.txt:26-28](), [CMakeLists.txt:90-98]()`). |

Sources: `[CMakeLists.txt:1-112](), [lib/libimhex/CMakeLists.txt:6-73](), [cmake/modules/ImHexPlugin.cmake:1-30](), [resources/resource.rc:1-34]()`

---

## Directory Architecture & Build Flow

The Mermaid diagram below maps natural language architectural components to their corresponding code directories and build targets defined in root `CMakeLists.txt`:

```mermaid
graph TD
    Root[Root CMakeLists.txt] --> LibImHex[lib/libimhex/]
    Root --> Main[main/]
    Root --> Plugins[plugins/]
    Root --> CMakeDir[cmake/]
    Root --> Res[resources/]
    Root --> Dist[dist/]
    Root --> Tests[tests/]

    subgraph "Code Entity Space"
        LibImHex --> TargetLibImHex[libimhex Target]
        Main --> TargetMain[imhex Executable Target]
        Plugins --> TargetPlugins[add_imhex_plugin Macro]
        Res --> TargetRes[resource.rc & imhex.manifest]
    end

    TargetMain --> TargetLibImHex
    TargetPlugins --> TargetLibImHex
```

Sources: `[CMakeLists.txt:1-112](), [lib/libimhex/CMakeLists.txt:85-90](), [cmake/modules/ImHexPlugin.cmake:1-30](), [resources/resource.rc:1-5]()`

---

## Detailed Directory Tour

### Core Library: `lib/libimhex/`

The `lib/libimhex/` directory houses the core architectural backbone of ImHex. Compiled as either a shared or static library target named `libimhex` (`[lib/libimhex/CMakeLists.txt:85-90]()`), it provides:
- **APIs & Managers:** Singletons and registry systems like `ImHexApi`, `ContentRegistry`, `EventManager`, `TaskManager`, and `ProjectManager` (`[lib/libimhex/CMakeLists.txt:6-23]()`).
- **Data Providers:** The abstract `Provider` base class and concrete implementations such as `MemoryProvider` and `CachedProvider` (`[lib/libimhex/CMakeLists.txt:56-62]()`).
- **Data Processors:** Node-based data manipulation infrastructure (`[lib/libimhex/CMakeLists.txt:24-27]()`).
- **Helpers & Utilities:** File system wrappers, cryptographic functions, HTTP clients, logging, and binary formatting (`[lib/libimhex/CMakeLists.txt:28-53]()`).
- **MCP & Subcommands:** Model Context Protocol (MCP) server/client code and CLI subcommand handlers (`[lib/libimhex/CMakeLists.txt:69-72]()`).

Sources: `[lib/libimhex/CMakeLists.txt:6-73]()`

### Application Entry Point: `main/`

The `main/` directory contains the source files responsible for bootstrapping the application. It depends on `libimhex` and links against available plugins. In static builds, it includes a generated `plugin-bundle.cpp` to statically register all compiled plugins (`[cmake/modules/ImHexPlugin.cmake:14-20]()`).

Sources: `[cmake/modules/ImHexPlugin.cmake:14-20]()`

### Extensible Modules: `plugins/`

ImHex delegates major features (such as the Hex Editor, Pattern Editor, Disassembler, and Data Inspector) to modular plugins housed in the `plugins/` directory. Each plugin uses the `add_imhex_plugin` CMake macro defined in `[cmake/modules/ImHexPlugin.cmake:1-30]()`. Plugins can be compiled as shared libraries (`.hexpluglib`), modules (`.hexplug`), or statically linked into the main binary if `IMHEX_STATIC_LINK_PLUGINS` is enabled (`[cmake/modules/ImHexPlugin.cmake:14-30]()`).

Sources: `[cmake/modules/ImHexPlugin.cmake:1-30]()`

### Build System & Helpers: `cmake/`

The `cmake/` directory contains custom CMake scripts, toolchain files, IDE helpers, and third-party Find-modules. 
- `[cmake/build_helpers.cmake:1-206]()` defines core helper functions such as `detectOS()`, `addDefines()`, compiler flag modifiers, and static analysis integrations via `addCppCheck()`.
- `[cmake/modules/ImHexPlugin.cmake:1-148]()` provides the plugin compilation and packaging lifecycle macros.
- `[cmake/sdk/CMakeLists.txt:1-48]()` defines the standalone ImHex Plugin SDK build configuration.

Sources: `[cmake/build_helpers.cmake:1-206](), [cmake/modules/ImHexPlugin.cmake:1-148](), [cmake/sdk/CMakeLists.txt:1-48]()`

### Native Resources: `resources/`

The `resources/` directory holds platform-specific assets required during packaging and compilation.
- `[resources/resource.rc:1-34]()` specifies Windows resource bindings including application icons (`[resources/dist/windows/icon.ico:1-10]()`) and version information blocks.
- `[resources/dist/windows/imhex.manifest:1-18]()` configures DPI awareness (PerMonitorV2) and console allocation policies for Windows builds.

Sources: `[resources/resource.rc:1-34](), [resources/dist/windows/imhex.manifest:1-18]()`

### Distribution & Packaging: `dist/`

The `dist/` directory contains helper scripts for downloading dependencies, generating AppImages, Flatpaks, Homebrew formulae, and CI configuration files. It is consulted by `[cmake/build_helpers.cmake:194-206]()` when generating installer packages via CPack.

Sources: `[cmake/build_helpers.cmake:194-206]()`

### Testing Infrastructure: `tests/`

When unit testing is enabled via `IMHEX_ENABLE_UNIT_TESTS` (`[CMakeLists.txt:26-28]()`), the `tests/` directory is added to the build tree (`[CMakeLists.txt:90-98]()`). It contains test suites for data providers, pattern language evaluation, and algorithms, integrating with the ImGui Test Engine when `IMHEX_ENABLE_IMGUI_TEST_ENGINE` is active (`[CMakeLists.txt:27]()`).

Sources: `[CMakeLists.txt:26-28](), [CMakeLists.txt:90-98]()`

---

## Dependency & Compilation Flow

The following sequence diagram outlines how the root `CMakeLists.txt` resolves dependencies and configures targets across the codebase directories:

```mermaid
sequenceDiagram
    participant Root as CMakeLists.txt
    participant Helpers as cmake/build_helpers.cmake
    participant Lib as lib/libimhex/CMakeLists.txt
    participant Main as main/
    participant Plugins as cmake/modules/ImHexPlugin.cmake

    Root->>Helpers: detectOS() & addDefines()
    Root->>Lib: add_subdirectory(lib/libimhex)
    Lib-->>Root: Generates libimhex target
    Root->>Main: add_subdirectory(main)
    Root->>Plugins: addPluginDirectories()
    Plugins->>Plugins: add_imhex_plugin()
    Plugins-->>Main: Links plugins & libimhex
```

Sources: `[CMakeLists.txt:67-105](), [cmake/build_helpers.cmake:156-192](), [lib/libimhex/CMakeLists.txt:85-90](), [cmake/modules/ImHexPlugin.cmake:1-30]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/api/imhex_api.cpp](lib/libimhex/source/api/imhex_api.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [main/gui/source/init/splash_window.cpp](main/gui/source/init/splash_window.cpp)
- [main/gui/source/window/window.cpp](main/gui/source/window/window.cpp)
- [plugins/builtin/source/content/events.cpp](plugins/builtin/source/content/events.cpp)
- [plugins/builtin/source/content/init_tasks.cpp](plugins/builtin/source/content/init_tasks.cpp)
- [plugins/builtin/source/content/main_menu_items.cpp](plugins/builtin/source/content/main_menu_items.cpp)
- [plugins/builtin/source/content/recent.cpp](plugins/builtin/source/content/recent.cpp)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/ui_items.cpp](plugins/builtin/source/content/ui_items.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/builtin/source/content/welcome_screen.cpp](plugins/builtin/source/content/welcome_screen.cpp)

</details>



## Purpose and Scope

This page introduces the fundamental architectural systems that underpin ImHex's functionality. ImHex follows a layered, modular architecture where core systems provide infrastructure that higher-level components, views, and plugins build upon. 

For detailed information on specific architectural subsystems, see the following child pages:
- [Application Lifecycle & Window System](#2.1) — Details the main application loop, window initialization, frame rendering pipeline, and GLFW/ImGui integration.
- [Provider System](#2.2) — Explains the data provider abstraction layer, concrete implementations (`prv::Provider`), overlay system, and undo/redo stacks.
- [Event System](#2.3) — Documents the event-driven architecture using `EventManager`, event definitions, and publish-subscribe patterns.
- [Task Management](#2.4) — Covers the `TaskManager` system for background operations, deferred execution, and thread pool management.
- [Content Registry](#2.5) — Explains the `ContentRegistry` extension system enabling plugins to register UI elements, providers, and settings.
- [Helpers & Utility Libraries](#2.6) — Covers `libimhex` helper modules for filesystem, crypto, tar, HTTP requests, and codepages.
- [Projects, Workspaces & Layouts](#2.7) — Documents the project manager, workspace/layout managers, auto-backup, and session persistence.

Sources: [main/gui/source/window/window.cpp:61-67](), [lib/libimhex/source/api/content_registry.cpp:51-53]()

---

## Architectural Overview

ImHex's architecture decouples core infrastructure from plugins and UI views using centralized API facades (`ImHexApi`) and an event-driven messaging layer (`EventManager`).

Diagram: Core Architectural Layers and Code Entities
```mermaid
graph TB
    subgraph "Application Foundation"
        Window["hex::Window<br/>(main/gui/source/window/window.cpp)"]
        GLFWInit["glfwInit()<br/>(window.cpp)"]
        ImGuiInit["ImGui::CreateContext()<br/>(window.cpp)"]
    end
    
    subgraph "Communication Infrastructure"
        EventManager["hex::EventManager<br/>(event_manager.hpp)"]
        EventDefs["EventFrameBegin<br/>EventProviderChanged<br/>EventRegionSelected"]
    end
    
    subgraph "Central API Facade"
        ImHexApi["namespace hex::ImHexApi<br/>(lib/libimhex/source/api/imhex_api.cpp)"]
        SystemAPI["ImHexApi::System"]
        ProviderAPI["ImHexApi::Provider"]
        HexEditorAPI["ImHexApi::HexEditor"]
    end
    
    subgraph "Extensibility & Background"
        ContentRegistry["hex::ContentRegistry<br/>(content_registry.cpp)"]
        TaskManager["hex::TaskManager"]
        PluginManager["hex::PluginManager"]
    end
    
    Window --> GLFWInit
    Window --> ImGuiInit
    Window --> EventManager
    
    ImHexApi --> EventManager
    ImHexApi --> ContentRegistry
    ImHexApi --> TaskManager
    
    EventManager --> EventDefs
```
Sources: [main/gui/source/window/window.cpp:61-67](), [lib/libimhex/source/api/imhex_api.cpp:59-126](), [lib/libimhex/source/api/content_registry.cpp:51-53]()

For details, see the respective child pages linked above.

---

## Application Lifecycle

The application transitions through initialization (managed by `WindowSplash`), main rendering loop execution (`Window::fullFrame()`), and controlled teardown (`Window::~Window`).

Diagram: Initialization and Loop Flow Entities
```mermaid
graph TB
    subgraph "Init Phase"
        Splash["hex::init::WindowSplash<br/>(splash_window.cpp)"]
        InitTask["RequestAddInitTask<br/>(splash_window.cpp:43)"]
    end
    
    subgraph "Main Window"
        MainWin["hex::Window<br/>(window.cpp:61)"]
        Loop["Window::fullFrame()<br/>(window.cpp:195)"]
    end
    
    Splash --> InitTask
    InitTask --> MainWin
    MainWin --> Loop
```
Sources: [main/gui/source/init/splash_window.cpp:42-60](), [main/gui/source/window/window.cpp:61-67](), [main/gui/source/window/window.cpp:193-207]()

For details on window initialization, frame pipelines, and crash handlers, see [Application Lifecycle & Window System](#2.1).

---

## Provider System

Data sources in ImHex are abstracted behind the `prv::Provider` base class. Concrete implementations support file loading, disk access, process memory reading, and remote connections.

For details on concrete providers, overlay systems, and undo/redo handling, see [Provider System](#2.2).

---

## Event System

Decoupled communication between plugins, views, and core modules relies on `EventManager` and static event classes (`EventProviderChanged`, `EventRegionSelected`, etc.).

For details on publish-subscribe patterns and custom event creation, see [Event System](#2.3).

---

## Task Management

Background operations, thread pool execution, and deferred tasks (`TaskManager::doLater`) ensure the UI remains responsive during heavy computations.

For details on task lifecycles, progress tracking, and thread management, see [Task Management](#2.4).

---

## Content Registry

Plugins extend ImHex's capabilities by registering UI views, data inspectors, settings widgets, and custom providers via `ContentRegistry`.

For details on registration APIs and extension points, see [Content Registry](#2.5).

---

## Summary

ImHex's core architecture integrates a robust rendering foundation, an event-driven message bus, centralized API facades, and extensible registries. 

For further details on utility libraries, helper modules, projects, and workspaces, consult:
- [Helpers & Utility Libraries](#2.6)
- [Projects, Workspaces & Layouts](#2.7)

Sources: [main/gui/source/window/window.cpp:61-127](), [lib/libimhex/source/api/content_registry.cpp:51-53]()

---

# Page: Application Lifecycle & Window System

# Application Lifecycle & Window System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/macOS/osx_10_15/x64-osx.cmake](dist/macOS/osx_10_15/x64-osx.cmake)
- [lib/libimhex/include/hex/api/events/events_gui.hpp](lib/libimhex/include/hex/api/events/events_gui.hpp)
- [lib/libimhex/include/hex/api/events/events_lifecycle.hpp](lib/libimhex/include/hex/api/events/events_lifecycle.hpp)
- [lib/libimhex/include/hex/api/events/requests_lifecycle.hpp](lib/libimhex/include/hex/api/events/requests_lifecycle.hpp)
- [lib/libimhex/include/hex/api/imhex_api/system.hpp](lib/libimhex/include/hex/api/imhex_api/system.hpp)
- [lib/libimhex/include/hex/api/task_manager.hpp](lib/libimhex/include/hex/api/task_manager.hpp)
- [lib/libimhex/include/hex/helpers/logger.hpp](lib/libimhex/include/hex/helpers/logger.hpp)
- [lib/libimhex/source/api/imhex_api.cpp](lib/libimhex/source/api/imhex_api.cpp)
- [lib/libimhex/source/api/task_manager.cpp](lib/libimhex/source/api/task_manager.cpp)
- [lib/libimhex/source/helpers/logger.cpp](lib/libimhex/source/helpers/logger.cpp)
- [lib/third_party/imgui/backend/include/emscripten_browser_clipboard.h](lib/third_party/imgui/backend/include/emscripten_browser_clipboard.h)
- [lib/third_party/imgui/backend/include/imgui_impl_glfw.h](lib/third_party/imgui/backend/include/imgui_impl_glfw.h)
- [lib/third_party/imgui/backend/include/opengl_support.h](lib/third_party/imgui/backend/include/opengl_support.h)
- [lib/third_party/imgui/backend/include/stb_image.h](lib/third_party/imgui/backend/include/stb_image.h)
- [lib/third_party/imgui/backend/source/imgui_impl_glfw.cpp](lib/third_party/imgui/backend/source/imgui_impl_glfw.cpp)
- [lib/third_party/imgui/backend/source/imgui_impl_opengl3.cpp](lib/third_party/imgui/backend/source/imgui_impl_opengl3.cpp)
- [main/forwarder/CMakeLists.txt](main/forwarder/CMakeLists.txt)
- [main/gui/CMakeLists.txt](main/gui/CMakeLists.txt)
- [main/gui/include/init/run.hpp](main/gui/include/init/run.hpp)
- [main/gui/include/init/splash_window.hpp](main/gui/include/init/splash_window.hpp)
- [main/gui/include/init/tasks.hpp](main/gui/include/init/tasks.hpp)
- [main/gui/romfs/splash_colors.json](main/gui/romfs/splash_colors.json)
- [main/gui/source/crash_handlers.cpp](main/gui/source/crash_handlers.cpp)
- [main/gui/source/init/run/common.cpp](main/gui/source/init/run/common.cpp)
- [main/gui/source/init/run/desktop.cpp](main/gui/source/init/run/desktop.cpp)
- [main/gui/source/init/run/web.cpp](main/gui/source/init/run/web.cpp)
- [main/gui/source/init/splash_window.cpp](main/gui/source/init/splash_window.cpp)
- [main/gui/source/init/tasks.cpp](main/gui/source/init/tasks.cpp)
- [main/gui/source/main.cpp](main/gui/source/main.cpp)
- [main/gui/source/messaging/common.cpp](main/gui/source/messaging/common.cpp)
- [main/gui/source/messaging/linux.cpp](main/gui/source/messaging/linux.cpp)
- [main/gui/source/messaging/windows.cpp](main/gui/source/messaging/windows.cpp)
- [main/gui/source/window/window.cpp](main/gui/source/window/window.cpp)
- [main/updater/CMakeLists.txt](main/updater/CMakeLists.txt)
- [plugins/builtin/source/content/events.cpp](plugins/builtin/source/content/events.cpp)
- [plugins/builtin/source/content/init_tasks.cpp](plugins/builtin/source/content/init_tasks.cpp)
- [plugins/builtin/source/content/main_menu_items.cpp](plugins/builtin/source/content/main_menu_items.cpp)
- [plugins/builtin/source/content/recent.cpp](plugins/builtin/source/content/recent.cpp)
- [plugins/builtin/source/content/ui_items.cpp](plugins/builtin/source/content/ui_items.cpp)
- [plugins/builtin/source/content/welcome_screen.cpp](plugins/builtin/source/content/welcome_screen.cpp)

</details>



## Purpose and Scope
This page details ImHex's complete application lifecycle, spanning from startup through the splash screen and plugin loading phases, into the main window loop, three-phase rendering pipeline (`frameBegin`, `frame`, `frameEnd`), OpenGL backend integration, and the shutdown sequence. It also covers the multi-layered crash handling and recovery systems. For background thread execution and asynchronous task management, see [Task Management](2.4). For event routing, see [Event System](2.3).

---

## 1. Lifecycle Architecture & Code Mapping

To bridge natural language concepts to the codebase, the following mapping associates high-level application stages with their concrete classes and functions.

### Natural Language to Code Space Mapping

| System Concept | Code Entity | File Reference |
|:--- |:--- |:--- |
| **Main Entry Point** | `main()` | [main/gui/source/main.cpp:30]() |
| **Startup Splash Screen** | `hex::init::WindowSplash` | [main/gui/source/init/splash_window.cpp:42]() |
| **Directory & Init Tasks** | `hex::init::createDirectories()`, `hex::init::loadPlugins()` | [main/gui/source/init/tasks.cpp:61](), [main/gui/source/init/tasks.cpp:126]() |
| **Primary Window** | `hex::Window` | [main/gui/source/window/window.cpp:61]() |
| **Render Loop Driver** | `hex::Window::fullFrame()` | [main/gui/source/window/window.cpp:195]() |
| **Crash & Signal Handlers** | `hex::crash::triggerSafeShutdown()` | [main/gui/source/crash_handlers.cpp:92]() |
    
### Diagram: Lifecycle & Code Entity Architecture

Title: "Application Lifecycle Component Map"

```mermaid
graph TB
    subgraph "Startup_Phase"
        Main["main()"] --> Splash["WindowSplash"]
        Splash --> Tasks["init::loadPlugins()"]
        Tasks --> WinInit["Window::Window()"]
    end
    
    subgraph "Runtime_Phase"
        WinInit --> Loop["Window::fullFrame()"]
        Loop --> FB["Window::frameBegin()"]
        Loop --> FM["Window::frame()"]
        Loop --> FE["Window::frameEnd()"]
        FB --> Loop
        FM --> Loop
        FE --> Loop
    end
    
    subgraph "Exception_Handling"
        Loop --> Exc["Window::handleException()"]
        Exc --> Crash["crash::triggerSafeShutdown()"]
    end
    
    subgraph "Shutdown_Phase"
        Loop --> Close["RequestCloseImHex"]
        Close --> Exit["init::prepareExit()"]
        Exit --> Destruct["Window::~Window()"]
    end
```

**Sources:** [main/gui/source/window/window.cpp:61-78](), [main/gui/source/init/splash_window.cpp:42](), [main/gui/source/init/tasks.cpp:61-126](), [main/gui/source/crash_handlers.cpp:92]()

---

## 2. Application Startup & Splash Screen

### Entry Point and Environment Setup
Execution begins in `main/gui/source/main.cpp`, which sets up global crash handlers via `crash::setupCrashHandlers()` [main/gui/source/crash_handlers.cpp:184]() and initializes environment bindings through `init::setupEnvironment()` [main/gui/source/init/tasks.cpp:32]().

### Splash Window Phase (`WindowSplash`)
The `hex::init::WindowSplash` class creates a secondary GLFW window and ImGui context to display progress while core assets and plugins load [main/gui/source/init/splash_window.cpp:42]().

- **OpenGL Context Verification:** It checks vendor strings, renderer information, and major/minor versions using OpenGL API calls [main/gui/source/init/splash_window.cpp:62-95]().
- **Minimum Requirements Check:** Enforces platform-specific OpenGL versions [main/gui/source/init/splash_window.cpp:98-105]():
  - macOS: OpenGL 3.2.0 [main/gui/source/init/splash_window.cpp:99]()
  - Web (Emscripten): OpenGL 3.0.0 [main/gui/source/init/splash_window.cpp:101]()
  - Linux/Windows: OpenGL 3.1.0 [main/gui/source/init/splash_window.cpp:103]()
- **Failure Handling:** If requirements are not met, it displays an error message box and terminates with `std::exit(EXIT_FAILURE)` [main/gui/source/init/splash_window.cpp:107-112]().

### Initialization Tasks and Plugin Loading
During initialization, `init::loadPlugins()` discovers, loads, and initializes all dynamic or statically linked plugins from `paths::Plugins` [main/gui/source/init/tasks.cpp:126-137](). Library plugins are prioritized to resolve dependency order [main/gui/source/init/tasks.cpp:171](). If zero plugins are discovered, an emergency flag `no-plugins` is added to the system init arguments [main/gui/source/init/tasks.cpp:143-147]().

**Sources:** [main/gui/source/init/splash_window.cpp:42-115](), [main/gui/source/init/tasks.cpp:32-148](), [main/gui/source/crash_handlers.cpp:184-210]()

---

## 3. Main Window Initialization & Event Registration

Once initialization tasks complete, the `WindowSplash` is destroyed, and the primary `hex::Window` is instantiated [main/gui/source/window/window.cpp:61]().

1. **GLFW & ImGui Initialization:** `initGLFW()` configures OpenGL hints and creates the primary context, while `initImGui()` initializes ImGui bindings for GLFW and OpenGL3 [main/gui/source/window/window.cpp:62-63]().
2. **Native Window Setup:** `setupNativeWindow()` sets up viewport parameters, icon assets, and platform flags [main/gui/source/window/window.cpp:64]().
3. **Event Subscriptions:** `registerEventHandlers()` binds listeners for window lifecycle and system events [main/gui/source/window/window.cpp:80-127]():
   - `RequestCloseImHex`: Sets window close flags via `glfwSetWindowShouldClose()` [main/gui/source/window/window.cpp:85-86]().
   - `EventDPIChanged`: Handles scaling updates and adjusts window size accordingly [main/gui/source/window/window.cpp:92-106]().
   - `RequestSetPostProcessingShader`: Queues shader loading tasks [main/gui/source/window/window.cpp:108-112]().
4. **Emergency Popups:** `setupEmergencyPopups()` checks for initialization errors (`no-plugins`, `bad-plugin`, `duplicate-plugins`) and triggers modal popups [main/gui/source/window/window.cpp:129-152]().

**Sources:** [main/gui/source/window/window.cpp:61-152]()

---

## 4. Main Render Loop & Three-Phase Rendering

The main application loop executes `Window::fullFrame()` continuously until the window close flag is raised [main/gui/source/window/window.cpp:195]().

### Adaptive Frame Rate Management
To prevent high CPU utilization when idle, the event loop uses conditional waiting:
- `Window::unlockFrameRate()` invokes `glfwPostEmptyEvent()` to force an immediate frame wake-up when background operations require UI redraws [main/gui/source/window/window.cpp:189-192]().

### Three-Phase Rendering Pipeline
Each iteration of `fullFrame()` processes three discrete phases:

```mermaid
graph TB
    subgraph "Three-Phase Rendering Pipeline"
        FB["frameBegin()<br/>NewFrame & Deferred Calls"] --> FM["frame()<br/>View Draw & Shortcuts"]
        FM --> FE["frameEnd()<br/>Post, Garbage Collect & Swap"]
        FE --> FB
    end
```

1. **Phase 1 (`frameBegin()`):** Initializes the ImGui frame state for OpenGL3/GLFW backends, runs queued deferred calls via `TaskManager::runDeferredCalls()`, and posts `EventFrameBegin` [main/gui/source/window/window.cpp:399-412]().
2. **Phase 2 (`frame()`):** Iterates over all registered views in `ContentRegistry::Views`, executes their drawing logic (`view->draw()`), and processes global keyboard shortcuts via `ShortcutManager` [main/gui/source/window/window.cpp:723-812]().
3. **Phase 3 (`frameEnd()`):** Posts `EventFrameEnd`, performs garbage collection on finished background tasks, executes optional GPU post-processing shaders, swaps rendering buffers via `glfwSwapBuffers()`, and checks dirty region cache states to conditionally throttle rendering [main/gui/source/window/window.cpp:818-894]().

**Sources:** [main/gui/source/window/window.cpp:187-228](), [main/gui/source/window/window.cpp:372-904]()

---

## 5. Exception Handling & Crash Recovery

ImHex contains robust safeguards against unexpected exceptions and fatal signals.

### Global Crash Handlers & Signal Routing
Set up by `crash::setupCrashHandlers()`, signal handlers intercept fatal events (`SIGSEGV`, `SIGILL`, `SIGABRT`, `SIGFPE`) and structured C++ exceptions [main/gui/source/crash_handlers.cpp:39, 180]().
- **Safe Shutdown:** `triggerSafeShutdown()` catches non-main thread faults, dispatches termination requests to the main thread via `TaskManager::doLater()`, writes a `crash.json` diagnostic file, and safely invokes `init::runExitTasks()` [main/gui/source/crash_handlers.cpp:92-116]().
- **Uncaught Exceptions:** `uncaughtExceptionHandler()` demangles exception type names and triggers a safe application dump [main/gui/source/crash_handlers.cpp:163-177]().

### Render Loop Watchdog
`Window::fullFrame()` guards render calls inside try-catch blocks [main/gui/source/window/window.cpp:200-210]().
- If a view throws an exception during rendering, `handleException()` captures it, logs a fatal error, and posts `EventCrashRecovered` [main/gui/source/window/window.cpp:160-169]().
- **Crash Watchdog Counter:** If exceptions repeat consecutively for more than 10 frames, the watchdog calls `std::abort()` to prevent infinite error loops [main/gui/source/window/window.cpp:213-221]().

**Sources:** [main/gui/source/window/window.cpp:158-228](), [main/gui/source/crash_handlers.cpp:37-210]()

---

## 6. Shutdown Sequence

The shutdown sequence releases resources safely, ensuring all configurations and uncommitted metadata are synchronized.

### Diagram: Shutdown Sequence & Code Flow

Title: "Shutdown Sequence Mapping"

```mermaid
graph TB
    subgraph "Shutdown Process"
        Req["RequestCloseImHex"] --> WinClose["EventWindowClosing"]
        WinClose --> TaskExit["TaskManager::exit()"]
        TaskExit --> PrepExit["init::prepareExit()"]
        PrepExit --> Cleanup["ImHexApi::System::impl::cleanup()"]
        Cleanup --> CloseEvent["EventImHexClosing"]
        CloseEvent --> Destruct["Window::~Window()"]
    end
```

1. **Close Request:** A close action triggers `RequestCloseImHex`, setting window flags and firing `EventWindowClosing` to prompt users about unsaved data [main/gui/source/window/window.cpp:85-89]().
2. **Task Termination:** `TaskManager::exit()` terminates all running asynchronous background worker threads [main/gui/source/init/tasks.cpp:86]().
3. **Resource Cleanup (`init::prepareExit()`):** Unlocks font atlases, stops background services, calls `ImHexApi::System::impl::cleanup()`, and broadcasts `EventImHexClosing` to clear static heap elements managed by `AutoReset<T>` wrappers [main/gui/source/init/tasks.cpp:84-120]().
4. **Window Deinitialization:** The `Window` destructor unsubscribes lifecycle listeners, fires `EventWindowDeinitializing`, and tears down ImGui and GLFW contexts [main/gui/source/window/window.cpp:69-78]().

**Sources:** [main/gui/source/init/tasks.cpp:84-124](), [main/gui/source/window/window.cpp:69-90]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/project_manager.hpp](lib/libimhex/include/hex/api/project_manager.hpp)
- [lib/libimhex/include/hex/helpers/default_paths.hpp](lib/libimhex/include/hex/helpers/default_paths.hpp)
- [lib/libimhex/include/hex/helpers/udp_server.hpp](lib/libimhex/include/hex/helpers/udp_server.hpp)
- [lib/libimhex/include/hex/providers/buffered_reader.hpp](lib/libimhex/include/hex/providers/buffered_reader.hpp)
- [lib/libimhex/include/hex/providers/provider.hpp](lib/libimhex/include/hex/providers/provider.hpp)
- [lib/libimhex/include/hex/providers/undo_redo/stack.hpp](lib/libimhex/include/hex/providers/undo_redo/stack.hpp)
- [lib/libimhex/source/api/project_manager.cpp](lib/libimhex/source/api/project_manager.cpp)
- [lib/libimhex/source/helpers/udp_server.cpp](lib/libimhex/source/helpers/udp_server.cpp)
- [lib/libimhex/source/providers/provider.cpp](lib/libimhex/source/providers/provider.cpp)
- [lib/libimhex/source/providers/undo/stack.cpp](lib/libimhex/source/providers/undo/stack.cpp)
- [plugins/builtin/include/content/providers/disk_provider.hpp](plugins/builtin/include/content/providers/disk_provider.hpp)
- [plugins/builtin/include/content/providers/file_provider.hpp](plugins/builtin/include/content/providers/file_provider.hpp)
- [plugins/builtin/include/content/providers/gdb_provider.hpp](plugins/builtin/include/content/providers/gdb_provider.hpp)
- [plugins/builtin/include/content/providers/intel_hex_provider.hpp](plugins/builtin/include/content/providers/intel_hex_provider.hpp)
- [plugins/builtin/include/content/providers/memory_file_provider.hpp](plugins/builtin/include/content/providers/memory_file_provider.hpp)
- [plugins/builtin/include/content/providers/null_provider.hpp](plugins/builtin/include/content/providers/null_provider.hpp)
- [plugins/builtin/include/content/providers/process_memory_provider.hpp](plugins/builtin/include/content/providers/process_memory_provider.hpp)
- [plugins/builtin/include/content/providers/udp_provider.hpp](plugins/builtin/include/content/providers/udp_provider.hpp)
- [plugins/builtin/include/content/providers/view_provider.hpp](plugins/builtin/include/content/providers/view_provider.hpp)
- [plugins/builtin/source/content/providers.cpp](plugins/builtin/source/content/providers.cpp)
- [plugins/builtin/source/content/providers/disk_provider.cpp](plugins/builtin/source/content/providers/disk_provider.cpp)
- [plugins/builtin/source/content/providers/file_provider.cpp](plugins/builtin/source/content/providers/file_provider.cpp)
- [plugins/builtin/source/content/providers/gdb_provider.cpp](plugins/builtin/source/content/providers/gdb_provider.cpp)
- [plugins/builtin/source/content/providers/intel_hex_provider.cpp](plugins/builtin/source/content/providers/intel_hex_provider.cpp)
- [plugins/builtin/source/content/providers/memory_file_provider.cpp](plugins/builtin/source/content/providers/memory_file_provider.cpp)
- [plugins/builtin/source/content/providers/motorola_srec_provider.cpp](plugins/builtin/source/content/providers/motorola_srec_provider.cpp)
- [plugins/builtin/source/content/providers/process_memory_provider.cpp](plugins/builtin/source/content/providers/process_memory_provider.cpp)
- [plugins/builtin/source/content/providers/udp_provider.cpp](plugins/builtin/source/content/providers/udp_provider.cpp)
- [plugins/builtin/source/content/providers/view_provider.cpp](plugins/builtin/source/content/providers/view_provider.cpp)

</details>



The Provider System is the core data abstraction layer of ImHex, defining a unified interface for accessing, reading, writing, and manipulating binary data from diverse sources such as local files, physical disks, process memory, remote sockets, and virtual views. This page details its architecture, base interfaces, concrete implementations, overlay mechanisms, undo/redo integration, and lifecycle management.

Sources: [lib/libimhex/include/hex/providers/provider.hpp:130-202]()

## Overview & Architecture

The provider abstraction decouples the hex editor, pattern language runtime, and data inspectors from the physical backing store. Every data source is encapsulated by a concrete class inheriting from `hex::prv::Provider`.

```mermaid
graph TD
    subgraph "Code Entity Space: Provider Hierarchy"
        Provider["hex::prv::Provider"] --> UndoRedoStack["hex::prv::UndoRedoStack"]
        Provider --> ProviderAPI["ImHexApi::Provider"]
        
        FileProvider["hex::plugin::builtin::FileProvider"] --> Provider
        DiskProvider["hex::plugin::builtin::DiskProvider"] --> Provider
        MemoryFileProvider["hex::plugin::builtin::MemoryFileProvider"] --> Provider
        GDBProvider["hex::plugin::builtin::GDBProvider"] --> Provider
        IntelHexProvider["hex::plugin::builtin::IntelHexProvider"] --> Provider
        MotorolaSRECProvider["hex::plugin::builtin::MotorolaSRECProvider"] --> Provider
        ProcessMemoryProvider["hex::plugin::builtin::ProcessMemoryProvider"] --> Provider
        ViewProvider["hex::plugin::builtin::ViewProvider"] --> Provider
    end
    
    subgraph "Core Consumers"
        HexEditor["ui::HexEditor"]
        PatternLanguage["pl::PatternLanguage"]
        DataInspector["ViewDataInspector"]
    end
    
    Provider --> HexEditor
    Provider --> PatternLanguage
    Provider --> DataInspector
```

Sources: [lib/libimhex/include/hex/providers/provider.hpp:132-195](), [plugins/builtin/include/content/providers/file_provider.hpp:17-27](), [plugins/builtin/source/content/providers.cpp:18-39]()

## Base Provider Interface & Mixins

The base class `hex::prv::Provider` defines the fundamental contract for data operations, accompanied by several mixin interfaces that specialize provider capabilities.

### Mixin Interfaces
- `IProviderLoadInterface`: Implemented by providers requiring a custom configuration dialog during creation (`drawLoadInterface()`) [lib/libimhex/include/hex/providers/provider.hpp:24-28]().
- `IProviderSidebarInterface`: Exposes custom sidebar UI widgets (`drawSidebarInterface()`) [lib/libimhex/include/hex/providers/provider.hpp:33-37]().
- `IProviderFileBacked`: Manages locked files globally to prevent concurrent write conflicts (`lockFile`, `unlockFile`, `isFileLocked`) [lib/libimhex/include/hex/providers/provider.hpp:39-53]().
- `IProviderFilePicker`: Extends file-backed providers with file path handling and filtering (`getValidExtensions`, `relocateFile`) [lib/libimhex/include/hex/providers/provider.hpp:58-83]().
- `IProviderMenuItems`: Provides custom context menu entries for the provider tab (`getMenuEntries`) [lib/libimhex/include/hex/providers/provider.hpp:88-98]().
- `IProviderDataDescription`: Exposes metadata fields for the information view (`getDataDescription`) [lib/libimhex/include/hex/providers/provider.hpp:103-112]().
- `IProviderDataBackupable`: Automatically creates file backups prior to write operations (`createBackupIfNeeded`) [lib/libimhex/include/hex/providers/provider.hpp:114-127]().

Sources: [lib/libimhex/include/hex/providers/provider.hpp:24-128]()

## Concrete Implementations

ImHex registers multiple built-in provider classes via the `ContentRegistry::Provider` API.

### FileProvider
`FileProvider` handles standard files. It supports loading entire files into memory (`m_loadedIntoMemory`) for small files or performing direct atomic reads/writes (`m_file.readBufferAtomic`) for large files [plugins/builtin/include/content/providers/file_provider.hpp:17-76](), [plugins/builtin/source/content/providers/file_provider.cpp:55-76]().

Sources: [plugins/builtin/include/content/providers/file_provider.hpp:17-76](), [plugins/builtin/source/content/providers/file_provider.cpp:55-76]()

### DiskProvider
`DiskProvider` inherits from `CachedProvider` to allow efficient access to raw block devices and disks using platform-specific APIs (`CreateFileW` on Windows, `open` on POSIX) and querying drive geometry [plugins/builtin/include/content/providers/disk_provider.hpp:17-89](), [plugins/builtin/source/content/providers/disk_provider.cpp:160-229]().

Sources: [plugins/builtin/include/content/providers/disk_provider.hpp:17-89](), [plugins/builtin/source/content/providers/disk_provider.cpp:160-229]()

### ProcessMemoryProvider
`ProcessMemoryProvider` accesses target process memory spaces via `ReadProcessMemory`/`WriteProcessMemory` on Windows, `vm_read_overwrite`/`vm_write` on macOS, and `process_vm_readv`/`process_vm_writev` on Linux [plugins/builtin/source/content/providers/process_memory_provider.cpp:138-192]().

Sources: [plugins/builtin/source/content/providers/process_memory_provider.cpp:138-192]()

### GDBProvider
`GDBProvider` communicates with remote debugging targets over TCP sockets using the GDB Remote Serial Protocol, packing memory read (`m`) and write (`M`) requests with checksum calculation [plugins/builtin/source/content/providers/gdb_provider.cpp:23-186]().

Sources: [plugins/builtin/source/content/providers/gdb_provider.cpp:23-186]()

### Specialized Providers
- `IntelHexProvider`: Parses Intel HEX records and manages discontinuous address intervals using an interval tree (`m_data`) [plugins/builtin/source/content/providers/intel_hex_provider.cpp:34-190]().
- `ViewProvider`: Acts as a windowed sub-range reference into another base provider [plugins/builtin/include/content/providers/view_provider.hpp:11-91]().
- `MemoryFileProvider`: Manages an in-memory byte buffer (`m_data`) for scratchpads or newly created unnamed buffers [plugins/builtin/source/content/providers/memory_file_provider.cpp:19-71]().

Sources: [plugins/builtin/source/content/providers/intel_hex_provider.cpp:34-190](), [plugins/builtin/include/content/providers/view_provider.hpp:11-91](), [plugins/builtin/source/content/providers/memory_file_provider.cpp:19-71]()

## Data Access, Overlays & Backups

Data reading and writing pass through an abstraction layer that handles overlays.

```mermaid
sequenceDiagram
    participant UI as "ui::HexEditor"
    participant Provider as "hex::prv::Provider"
    participant Impl as "FileProvider / DiskProvider"
    
    UI->>Provider: read(offset, buffer, size, overlays=true)
    Provider->>Impl: readRaw(offset - getBaseAddress(), buffer, size)
    Impl-->>Provider: Raw Buffer Data
    Provider->>Provider: applyOverlays(offset, buffer, size)
    Provider-->>UI: Final Renderable Bytes
```

Sources: [lib/libimhex/source/providers/provider.cpp:141-147](), [lib/libimhex/source/providers/provider.cpp:322-332]()

### Overlay System
Overlays (`hex::prv::Overlay`) allow non-destructive modifications to be layered on top of provider data buffers without mutating the underlying data stream. They are evaluated during high-level `read()` calls [lib/libimhex/source/providers/provider.hpp:12](), [lib/libimhex/source/providers/provider.cpp:141-147]().

Sources: [lib/libimhex/include/hex/providers/provider.hpp:12](), [lib/libimhex/source/providers/provider.cpp:141-147]()

### Backup System
The `IProviderDataBackupable` implementation automatically copies files to a backup extension (`.bak`) on the first write if file size limits permit [lib/libimhex/source/providers/provider.cpp:37-57]().

Sources: [lib/libimhex/source/providers/provider.cpp:37-57]()

## Lifecycle Management & Events

Provider instances are tracked via unique 32-bit integer IDs (`allocateProviderId`) and managed via the `ImHexApi::Provider` registry.

```mermaid
stateDiagram-v2
    [*] --> Created: hex::prv::Provider()
    Created --> Opening: open()
    Opening --> Opened: OpenResult::isSuccess()
    Opening --> Error: OpenResult::isFailure()
    Opened --> Active: EventProviderOpened::post()
    Active --> Closing: ImHexApi::Provider::remove()
    Closing --> Closed: EventProviderClosed::post()
    Closed --> [*]: ~Provider()
    Error --> [*]: ~Provider()
```

Sources: [lib/libimhex/source/providers/provider.cpp:27-35](), [lib/libimhex/source/providers/provider.cpp:130-140]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/api/events/events_interaction.hpp](lib/libimhex/include/hex/api/events/events_interaction.hpp)
- [lib/libimhex/include/hex/api/events/requests_interaction.hpp](lib/libimhex/include/hex/api/events/requests_interaction.hpp)
- [lib/libimhex/include/hex/api/imhex_api/hex_editor.hpp](lib/libimhex/include/hex/api/imhex_api/hex_editor.hpp)
- [lib/libimhex/include/hex/helpers/codepage.hpp](lib/libimhex/include/hex/helpers/codepage.hpp)
- [lib/libimhex/include/hex/helpers/string_codec.hpp](lib/libimhex/include/hex/helpers/string_codec.hpp)
- [lib/libimhex/include/hex/helpers/unicode.hpp](lib/libimhex/include/hex/helpers/unicode.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/api/imhex_api.cpp](lib/libimhex/source/api/imhex_api.cpp)
- [lib/libimhex/source/helpers/codepage.cpp](lib/libimhex/source/helpers/codepage.cpp)
- [lib/libimhex/source/helpers/unicode.cpp](lib/libimhex/source/helpers/unicode.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [main/gui/source/init/splash_window.cpp](main/gui/source/init/splash_window.cpp)
- [main/gui/source/window/window.cpp](main/gui/source/window/window.cpp)
- [plugins/builtin/source/content/events.cpp](plugins/builtin/source/content/events.cpp)
- [plugins/builtin/source/content/init_tasks.cpp](plugins/builtin/source/content/init_tasks.cpp)
- [plugins/builtin/source/content/main_menu_items.cpp](plugins/builtin/source/content/main_menu_items.cpp)
- [plugins/builtin/source/content/recent.cpp](plugins/builtin/source/content/recent.cpp)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/ui_items.cpp](plugins/builtin/source/content/ui_items.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/builtin/source/content/welcome_screen.cpp](plugins/builtin/source/content/welcome_screen.cpp)
- [tests/helpers/source/encoding.cpp](tests/helpers/source/encoding.cpp)

</details>



The Event System in ImHex is a critical architectural component that enables communication between different parts of the application without direct coupling. It implements a publish-subscribe (pub/sub) pattern where components can subscribe to specific events and be notified when those events are triggered by other components. This decoupled communication approach enhances modularity and maintainability throughout the codebase.

## Event System Architecture

The Event System is built around a central `EventManager` that maintains a registry of event subscriptions and handles event dispatching. Events are strongly typed entities that encapsulate specific information about actions or state changes within the application.

### Core Components Diagram

```mermaid
classDiagram
    class EventManager {
        <<static>>
        -EventList m_events
        +subscribe(Callback) iterator
        +unsubscribe(iterator)
        +post(Args...)
    }
    
    class EventBase {
        <<interface>>
    }
    
    class "Event<Params...>" {
        <<template>>
        +Callback m_func
        +call(params)
    }
    
    class ConcreteEvent {
        <<struct>>
        +static EventId Id
        +static bool ShouldLog
        +subscribe(Callback)
        +post(Args...)
    }
    
    EventBase <|-- "Event<Params...>"
    "Event<Params...>" <|-- ConcreteEvent
    EventManager o-- EventBase : manages
```
Sources: [lib/libimhex/include/hex/api/event_manager.hpp:55-140](), [lib/libimhex/include/hex/api/event_manager.hpp:16-47]()

### Event ID Generation
Events are identified by a unique `EventId`, which is a compile-time hash of the event name string. This allows for efficient lookups in the internal storage used to store subscriptions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Name[""EventProviderChanged""]
    end

    subgraph "Code Entity Space"
        Macro[""EVENT_DEF(EventProviderChanged, ...)""]
        Id[""hex::impl::EventId""]
        Hash[""0x811C9DC5 (FNV-1 offset basis)""]
    end

    Name --> Macro
    Macro --> Id
    Id -->|constexpr hash| Hash
```
Sources: [lib/libimhex/include/hex/api/event_manager.hpp:57-77](), [lib/libimhex/include/hex/api/event_manager.hpp:49-50]()

## Event Definition and Implementation

Events are defined using the `EVENT_DEF` or `EVENT_DEF_NO_LOG` macros. These macros generate a struct that inherits from `hex::impl::Event` and provides static wrappers for `EventManager` functions.

### Key Macros
| Macro | Description |
| :--- | :--- |
| `EVENT_DEF(name, ...)` | Defines an event that will be logged to the console when posted. |
| `EVENT_DEF_NO_LOG(name, ...)` | Defines an event that bypasses logging (useful for high-frequency events like frame updates). |
| `REQUEST_DEF(name, ...)` | Defines a request-type event, conceptually similar to an event but usually implies a specific action is requested from a system. |

Sources: [lib/libimhex/include/hex/api/event_manager.hpp:16-51](), [lib/libimhex/include/hex/api/events/requests_lifecycle.hpp:10-25]()

## Common Events and Data Flow

ImHex uses events for various cross-component communications, ranging from UI interactions to provider state changes.

### Lifecycle Example: Window Closing
When a user attempts to close the application, the `Window` class handles the GLFW close request and posts `EventWindowClosing`. The `builtin` plugin subscribes to this to check for unsaved changes (dirty providers) before allowing the window to close.

```mermaid
sequenceDiagram
    participant GLFW as "GLFW / OS"
    participant W as "hex::Window"
    participant EM as "EventManager"
    participant BP as "plugin::builtin::events"

    GLFW->>W: Window Close Request
    W->>EM: EventWindowClosing::post(m_window)
    EM->>BP: Callback(window)
    Note over BP: Check ImHexApi::Provider::isDataDirty()
    BP->>GLFW: glfwSetWindowShouldClose(window, FALSE)
    Note over BP: Show PopupUnsavedChanges
```
Sources: [plugins/builtin/source/content/events.cpp:114-162](), [plugins/builtin/source/content/events.cpp:106-110]()

### Provider Interaction Example
The system uses events like `EventProviderOpened` to track recent files. When a new provider is opened, the `recent` module catches the event and persists the provider settings to a recent file entry.

```mermaid
sequenceDiagram
    participant API as "ImHexApi::Provider"
    participant EM as "EventManager"
    participant R as "plugin::builtin::recent"

    API->>EM: EventProviderOpened::post(provider)
    EM->>R: Callback(provider)
    Note over R: provider->storeSettings()
    Note over R: Write to paths::Recent
```
Sources: [plugins/builtin/source/content/recent.cpp:73-106](), [plugins/builtin/source/content/recent.cpp:114-181]()

## Using the Event System

### Subscribing to Events
Components can subscribe using a lambda or a function pointer. If subscribing within a class, it is standard practice to use `this` as a token to allow for easy unsubscription.

```cpp
// From plugins/builtin/source/content/views/view_settings.cpp:17
RequestOpenWindow::subscribe(this, [this](const std::string &name) {
    if (name == "Settings") {
        TaskManager::doLater([this] {
            this->getWindowOpenState() = true;
        });
    }
});
```
Sources: [lib/libimhex/include/hex/api/event_manager.hpp:130-150]()

### Unsubscribing
To prevent memory leaks or calling functions on destroyed objects, components must unsubscribe in their destructor.

```cpp
// From plugins/builtin/source/content/views/view_settings.cpp:49-52
ViewSettings::~ViewSettings() {
    RequestOpenWindow::unsubscribe(this);
    EventImHexStartupFinished::unsubscribe(this);
}
```
Sources: [lib/libimhex/include/hex/api/event_manager.hpp:152-162]()

## System-Wide Event Categories

| Category | File Pointer | Key Events |
| :--- | :--- | :--- |
| **Lifecycle** | `events_lifecycle.hpp` | `EventImHexStartupFinished`, `EventWindowClosing`, `EventCrashRecovered` |
| **GUI** | `events_gui.hpp` | `EventDPIChanged`, `EventThemeChanged`, `EventHighlightingChanged` |
| **Provider** | `events_provider.hpp` | `EventProviderOpened`, `EventProviderClosed`, `EventProviderChanged` |
| **Interaction** | `events_interaction.hpp` | `EventRegionSelected`, `EventObjectSelected` |

Sources: [lib/libimhex/include/hex/api/events/events_lifecycle.hpp:7-20](), [lib/libimhex/include/hex/api/events/events_gui.hpp:8-25](), [lib/libimhex/include/hex/api/events/events_provider.hpp:7-15]()

## Best Practices

1.  **High-Frequency Events**: Use `EVENT_DEF_NO_LOG` for events that fire every frame (like frame rendering loops) to avoid flooding the log files.
2.  **Thread Safety**: `EventManager` uses internal locking (`std::lock_guard`) to protect the subscription list during `post` and `subscribe` operations.
3.  **Task Integration**: Often, event handlers will trigger background tasks using `TaskManager::doLater` or `TaskManager::createBackgroundTask` to avoid blocking the main UI thread during heavy operations.
4.  **Exception Handling**: The `Event::call` template includes try-catch blocks in non-debug builds to log exceptions that occur during event handling, preventing a single faulty subscriber from crashing the entire event dispatch chain.

Sources: [lib/libimhex/include/hex/api/event_manager.hpp:95-132](), [plugins/builtin/source/content/events.cpp:87-104](), [plugins/builtin/source/content/recent.cpp:114-123]()

---

# Page: Task Management

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/Findelfutils.cmake](cmake/modules/Findelfutils.cmake)
- [dist/flake.nix](dist/flake.nix)
- [dist/get_deps_tumbleweed.sh](dist/get_deps_tumbleweed.sh)
- [lib/libimhex/include/hex/api/task_manager.hpp](lib/libimhex/include/hex/api/task_manager.hpp)
- [lib/libimhex/include/hex/helpers/debugging.hpp](lib/libimhex/include/hex/helpers/debugging.hpp)
- [lib/libimhex/include/hex/helpers/logger.hpp](lib/libimhex/include/hex/helpers/logger.hpp)
- [lib/libimhex/source/api/task_manager.cpp](lib/libimhex/source/api/task_manager.cpp)
- [lib/libimhex/source/helpers/debugging.cpp](lib/libimhex/source/helpers/debugging.cpp)
- [lib/libimhex/source/helpers/logger.cpp](lib/libimhex/source/helpers/logger.cpp)
- [lib/trace/CMakeLists.txt](lib/trace/CMakeLists.txt)
- [lib/trace/include/hex/trace/exceptions.hpp](lib/trace/include/hex/trace/exceptions.hpp)
- [lib/trace/include/hex/trace/stacktrace.hpp](lib/trace/include/hex/trace/stacktrace.hpp)
- [lib/trace/source/exceptions.cpp](lib/trace/source/exceptions.cpp)
- [lib/trace/source/stacktrace.cpp](lib/trace/source/stacktrace.cpp)
- [main/gui/source/crash_handlers.cpp](main/gui/source/crash_handlers.cpp)
- [main/gui/source/init/tasks.cpp](main/gui/source/init/tasks.cpp)
- [main/gui/source/main.cpp](main/gui/source/main.cpp)
- [plugins/builtin/source/content/background_services.cpp](plugins/builtin/source/content/background_services.cpp)

</details>



The Task Management system in ImHex provides a framework for executing asynchronous operations without blocking the user interface. It manages a worker thread pool for background processing, deferred execution on the main thread, thread-safe task completion callbacks, robust exception and crash/stacktrace handling, and the `TaskInterruptor` cancellation mechanism.

## Overview

ImHex's Task Management system provides a way to run code asynchronously with proper progress reporting and cancellation support. It is designed to keep the user interface responsive while performing potentially time-consuming operations such as searching for patterns, updating data inspectors, or loading files.

Title: Task Management Architecture
```mermaid
graph TD
    subgraph "Task Management System"
        TaskManager["hex::TaskManager"]
        Task["hex::Task"]
        TaskHolder["hex::TaskHolder"]
        ThreadPool["s_workers (std::vector<std::jthread>)"]
        TaskQueue["s_taskQueue (std::list)"]
        Deferred["s_deferredCalls (std::list)"]
        
        TaskManager --> |"creates"| Task
        TaskManager --> |"manages"| ThreadPool
        TaskQueue --> |"provides jobs to"| ThreadPool
        TaskManager --> |"returns"| TaskHolder
        TaskHolder --> |"references"| Task
        TaskManager --> |"enqueues"| Deferred
    end

    subgraph "Client Code Space"
        Init["init::tasks.cpp"]
        Crash["crash_handlers.cpp"]
        Main["main.cpp"]
        
        Main --> |"setMainThreadId()"| TaskManager
        Init --> |"TaskManager::exit()"| TaskManager
        Crash --> |"TaskManager::doLater()"| TaskManager
    end
```

Sources: [lib/libimhex/include/hex/api/task_manager.hpp:15-234](), [lib/libimhex/source/api/task_manager.cpp:53-69](), [main/gui/source/init/tasks.cpp:84-87](), [main/gui/source/main.cpp:30-37]()

## Core Components

### Task

The `hex::Task` class represents an individual unit of work. It utilizes `std::atomic` flags and values to ensure thread-safe status reporting across worker threads and the UI thread [lib/libimhex/include/hex/api/task_manager.hpp:85-95]().

Key attributes:
- **Progress Tracking**: Uses `m_currValue` and `m_maxValue` with relaxed atomic memory ordering [lib/libimhex/include/hex/api/task_manager.hpp:110](), [lib/libimhex/source/api/task_manager.cpp:112-126]().
- **State Management**: Tracks `m_finished`, `m_interrupted`, and `m_hadException` using `std::atomic_flag` [lib/libimhex/include/hex/api/task_manager.hpp:118-120]().
- **Interruption**: Uses a dedicated `TaskInterruptor` exception to unwind the stack when `m_shouldInterrupt` is set [lib/libimhex/include/hex/api/task_manager.hpp:114](), [lib/libimhex/source/api/task_manager.cpp:116-117]().

Title: Task Entity and Implementation
```mermaid
classDiagram
    class Task {
        -UnlocalizedString m_unlocalizedName
        -atomic~u64~ m_currValue
        -atomic~u64~ m_maxValue
        -atomic_flag m_finished
        -atomic_flag m_interrupted
        -atomic_flag m_hadException
        -function~void(Task&)~ m_function
        +update(u64 value)
        +increment()
        +setMaxValue(u64 value)
        +interrupt()
        +isFinished() bool
        +getValue() u64
        +getMaxValue() u64
        +exception(const char* message)
    }
```

Sources: [lib/libimhex/include/hex/api/task_manager.hpp:46-136](), [lib/libimhex/source/api/task_manager.cpp:72-227]()

### TaskHolder

The `hex::TaskHolder` acts as a weak handle to a `Task`. It allows UI elements to query task status without owning the task's lifetime, preventing memory leaks if the UI component is destroyed before the background work completes [lib/libimhex/include/hex/api/task_manager.hpp:138-157]().

Sources: [lib/libimhex/include/hex/api/task_manager.hpp:138-157](), [lib/libimhex/source/api/task_manager.cpp:229-250]()

### TaskManager

The `hex::TaskManager` is the central authority for thread management and asynchronous scheduling [lib/libimhex/include/hex/api/task_manager.hpp:160-234](). 

- **Initialization**: Upon `init()`, it spawns a pool of `std::jthread` workers [lib/libimhex/source/api/task_manager.cpp:252-274]().
- **Thread Naming**: Provides `setCurrentThreadName()` and `getCurrentThreadName()` using thread-local storage arrays (`s_currentThreadName`) to assist in debugging and external monitoring tools like `btop` [lib/libimhex/source/api/task_manager.cpp:65](), [lib/libimhex/source/helpers/logger.cpp:131](), [main/gui/source/main.cpp:39-41]().
- **Deferred Execution**: Manages `s_deferredCalls` for logic that must execute sequentially on the main UI thread [lib/libimhex/source/api/task_manager.cpp:56]().

Sources: [lib/libimhex/include/hex/api/task_manager.hpp:160-234](), [lib/libimhex/source/api/task_manager.cpp:51-69](), [lib/libimhex/source/api/task_manager.cpp:252-280]()

## Task Types and Creation

The system categorizes tasks based on their visibility and impact on the User Interface:

| Method | Visibility | UI Impact | Use Case |
| :--- | :--- | :--- | :--- |
| `createTask` | Visible | Progress in Footer | Search, Analysis [lib/libimhex/include/hex/api/task_manager.hpp:176-186]() |
| `createBackgroundTask` | Hidden | None | Auto-save, Indexing [lib/libimhex/include/hex/api/task_manager.hpp:193-201]() |
| `createBlockingTask` | Visible | Modal Dialog | File loading, Exporting [lib/libimhex/include/hex/api/task_manager.hpp:203-214]() |
| `doLater` | N/A | Main Thread Exec | UI Refresh, Popups [lib/libimhex/source/api/task_manager.cpp:397-401]() |

### Deferred Execution
`TaskManager::doLater` is frequently used for thread-safe UI interactions from background threads. For instance, `triggerSafeShutdown` uses it to ensure termination logic happens on the main thread if invoked from a worker thread [main/gui/source/crash_handlers.cpp:93-98]().

Sources: [lib/libimhex/include/hex/api/task_manager.hpp:160-234](), [main/gui/source/crash_handlers.cpp:92-109]()

## Task Interruption Mechanism

The `TaskInterruptor` is a critical mechanism for responsive cancellation. 

1. **Trigger**: `Task::interrupt()` sets `m_shouldInterrupt` to `true` and invokes any custom interrupt callback [lib/libimhex/source/api/task_manager.cpp:138-144]().
2. **Check**: Inside the task execution loop, calls to `update()`, `increment()`, or `update(value)` check this flag [lib/libimhex/source/api/task_manager.cpp:110-130]().
3. **Action**: If flagged, a `TaskInterruptor` exception is thrown. This exception disables exception capture for the current thread to prevent it from being registered as an unhandled application crash [lib/libimhex/include/hex/api/task_manager.hpp:123-132](), [lib/libimhex/source/api/task_manager.cpp:116-117]().

Title: Interruption Data Flow
```mermaid
sequenceDiagram
    participant UI as Main Thread (UI)
    participant T as Task Object
    participant W as Worker Thread
    
    W->>T: update(progress)
    Note over W,T: Work loop...
    UI->>T: interrupt()
    T->>T: m_shouldInterrupt = true
    W->>T: increment()
    T-->>W: throw TaskInterruptor
    W->>T: interruption()
    Note over T: m_interrupted.test_and_set()
```

Sources: [lib/libimhex/include/hex/api/task_manager.hpp:123-136](), [lib/libimhex/source/api/task_manager.cpp:109-144]()

## Logging and Background Services

The logging subsystem integrates closely with `TaskManager` to decorate log entries with thread identifiers [lib/libimhex/source/helpers/logger.cpp:131](). Background services (such as network interface servers or the Model Context Protocol server) are managed via `ContentRegistry::BackgroundServices` and executed in coordination with thread lifecycle hooks [plugins/builtin/source/content/background_services.cpp:20-71]().

Sources: [lib/libimhex/source/helpers/logger.cpp:131](), [plugins/builtin/source/content/background_services.cpp:20-86]()

## Crash and Stacktrace Support

When fatal errors or signals occur, `crash::triggerSafeShutdown` ensures that worker threads are terminated safely and stack traces are captured via the `tracing` library (`trace::getStackTrace()`) [main/gui/source/crash_handlers.cpp:92-144](), [lib/trace/source/stacktrace.cpp:50-91](). Exception tracing hooks can also intercept standard exceptions and assertion failures (`__wrap__ZSt21__glibcxx_assert_fail`) [lib/trace/source/exceptions.cpp:33-48]().

Sources: [main/gui/source/crash_handlers.cpp:92-144](), [lib/trace/source/stacktrace.cpp:50-91](), [lib/trace/source/exceptions.cpp:33-48]()

## Lifecycle and Cleanup

The TaskManager is tightly integrated into the application lifecycle:

1. **Initialization**: `TaskManager::setMainThreadId()` is called at the very start of `main()` [main/gui/source/main.cpp:36-37]().
2. **Exit**: `init::prepareExit()` calls `TaskManager::exit()`, which terminates all worker threads and disposes of pending execution queues [main/gui/source/init/tasks.cpp:86]().
3. **Crash Recovery**: If a crash occurs on a background thread, `triggerSafeShutdown` schedules the crash handler on the main thread via `doLater` before terminating the faulty thread [main/gui/source/crash_handlers.cpp:92-109]().

### AutoReset Mechanism
To prevent cleanup crashes (where static heap objects might be destroyed after plugin dynamic libraries are unloaded), the system uses `AutoReset<T>` wrappers. The `EventImHexClosing` event triggers clean destruction while heaps remain valid [main/gui/source/init/tasks.cpp:96-121](), [lib/libimhex/source/helpers/logger.cpp:113-116]().

Sources: [main/gui/source/init/tasks.cpp:84-124](), [lib/libimhex/source/helpers/logger.cpp:113-116](), [main/gui/source/crash_handlers.cpp:92-144]()

---

# Page: Content Registry

# Content Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/user_interface.hpp](lib/libimhex/include/hex/api/content_registry/user_interface.hpp)
- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/helpers/menu_items.hpp](lib/libimhex/include/hex/helpers/menu_items.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/helpers/macos_menu.m](lib/libimhex/source/helpers/macos_menu.m)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/views.cpp](plugins/builtin/source/content/views.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/ui/source/ui/menu_items.cpp](plugins/ui/source/ui/menu_items.cpp)

</details>



The Content Registry is the central extensibility hub in ImHex. It provides a unified API for plugins to register UI elements, data providers, settings, tools, data inspectors, and custom logic. By abstracting these components into specialized sub-registries, the system allows the core application to discover and utilize functionality provided by external modules without hard-coded dependencies.

## Architecture Overview

The Content Registry acts as a bridge between the **Plugin System** (which handles loading and initialization) and the **Core Systems** (which execute the logic). During initialization, plugins invoke registration functions that populate internal maps and vectors within the registry [lib/libimhex/source/api/content_registry.cpp:1-21]().

### Registry Data Flow & Code Entity Mapping

The following diagram illustrates how system identifiers in the code relate to the data flow between plugins and the core application, bridging natural language concepts to concrete code entities.

```mermaid
graph TD
    subgraph "Plugin Registration Space"
        P_Setup["IMHEX_PLUGIN_SETUP"]
        P_Builtin["plugin_builtin.cpp"]
    end

    subgraph "Code Entity Space (hex::ContentRegistry)"
        CR_Settings["ContentRegistry::Settings"]
        CR_Views["ContentRegistry::Views"]
        CR_Provider["ContentRegistry::Provider"]
        CR_UI["ContentRegistry::UserInterface"]
    end

    subgraph "System Logic Space"
        S_JSON["settings.json"]
        S_View["hex::View::drawContent()"]
        S_Prv["hex::PRV::Provider"]
        S_Menu["hex::menu::beginMenu()"]
    end

    P_Setup -->|"calls registerSettings()"| CR_Settings
    P_Setup -->|"calls registerViews()"| CR_Views
    P_Setup -->|"calls registerProviders()"| CR_Provider
    P_Setup -->|"calls addMenuItem()"| CR_UI

    CR_Settings <-->|"impl::load() / impl::store()"| S_JSON
    CR_Views -->|"managed by"| S_View
    CR_Provider -->|"instantiates"| S_Prv
    CR_UI -->|"renders in"| S_Menu
```

**Sources:**
- [lib/libimhex/source/api/content_registry.cpp:1-21]()
- [plugins/builtin/source/content/views.cpp:26-47]()

---

## Sub-Registry Components

The `hex::ContentRegistry` namespace is divided into specialized domains. Each domain manages a specific type of extensible object, initialized across various helper modules.

| Registry Component | Purpose | Key File |
| :--- | :--- | :--- |
| `Settings` | Configuration persistence and UI widgets. | `lib/libimhex/source/api/content_registry.cpp:59-124` |
| `Views` | Dockable window management and view rendering. | `plugins/builtin/source/content/views.cpp:26-47` |
| `Provider` | Data source abstractions (File, Disk, etc.). | `lib/libimhex/source/api/content_registry.cpp:16-16` |
| `UserInterface` | Title bar buttons, menu items, footers, and sidebars. | `lib/libimhex/include/hex/api/content_registry/user_interface.hpp:16-87` |
| `DataProcessor` | Nodes for the visual data flow editor. | `lib/libimhex/source/api/content_registry.cpp:7-7` |
| `PatternLanguage` | Custom functions and types for the Pattern Language. | `lib/libimhex/source/api/content_registry.cpp:15-15` |

**Sources:**
- [lib/libimhex/source/api/content_registry.cpp:1-21]()
- [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:16-87]()
- [plugins/builtin/source/content/views.cpp:26-47]()

---

## Settings System & Persistence

The Settings registry manages the lifecycle of application preferences. It uses `nlohmann::json` for storage, persisting configurations to disk [lib/libimhex/source/api/content_registry.cpp:59-124]().

### The Widget Interface
Plugins can define custom UI elements for settings by inheriting from `ContentRegistry::Settings::Widgets::Widget` [plugins/builtin/source/content/settings_entries.cpp:50-51]().

| Method | Description |
| :--- | :--- |
| `draw(name)` | Renders the ImGui control. Returns `true` if the value was modified [plugins/builtin/source/content/settings_entries.cpp:52-61](). |
| `load(data)` | Deserializes the setting from JSON into the widget's internal state [plugins/builtin/source/content/settings_entries.cpp:63-66](). |
| `store()` | Serializes the widget's state back to JSON [plugins/builtin/source/content/settings_entries.cpp:68-70](). |

### Change Notification Loop
When a setting is modified in `ViewSettings`, the registry writes the new value and triggers registered `OnChangeCallback` functions via `impl::runOnChangeHandlers` [lib/libimhex/source/api/content_registry.cpp:92-104]() and [plugins/builtin/source/content/views/view_settings.cpp:128-143]().

```mermaid
sequenceDiagram
    participant UI as ViewSettings
    participant CR as ContentRegistry::Settings
    participant Handler as OnChangeCallback
    participant Disk as settings.json

    UI->>CR: write<T>(category, name, value)
    CR->>Disk: impl::store()
    CR->>CR: impl::runOnChangeHandlers()
    CR->>Handler: callback(new_value)
```

**Sources:**
- [lib/libimhex/source/api/content_registry.cpp:92-124]()
- [plugins/builtin/source/content/settings_entries.cpp:50-74]()
- [plugins/builtin/source/content/views/view_settings.cpp:128-143]()

---

## UI and View Registration

Views are registered via `ContentRegistry::Views::add<T>()` [plugins/builtin/source/content/views.cpp:26-47](). A view is a class deriving from `hex::View` that implements rendering logic through `drawContent()` [plugins/builtin/source/content/views/view_settings.cpp:54-143]().

### Global UI Elements & Menus
The `ContentRegistry::UserInterface` namespace provides granular registration APIs for window decorations and menu layouts [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:16-87]().
- **Main Menu Items**: Registered with `addMenuItem()` specifying shortcuts, icons, and click callbacks [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:106-155]().
- **Title Bar Buttons**: Added via `impl::TitleBarButton` structures rendered in window decoration frames [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:56-61]().
- **Sidebar Items & Welcome Screen Toggles**: Managed dynamically through vectors accessed by layout and UI systems [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:49-68]().

**Sources:**
- [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:16-87]()
- [plugins/builtin/source/content/views.cpp:26-47]()
- [plugins/builtin/source/content/views/view_settings.cpp:25-30]()

---

## Provider Extension System

The `ContentRegistry::Provider` sub-registry maps unlocalized names and file extension lists to concrete provider factory functions [lib/libimhex/source/api/content_registry.cpp:16-16](). When opening data sources, ImHex iterates through registered provider descriptors to match MIME types or file patterns.

**Sources:**
- [lib/libimhex/source/api/content_registry.cpp:16-16]()

---

# Page: Helpers & Utility Libraries

# Helpers & Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [lib/libimhex/include/hex/api/content_registry/data_inspector.hpp](lib/libimhex/include/hex/api/content_registry/data_inspector.hpp)
- [lib/libimhex/include/hex/helpers/encoding_file.hpp](lib/libimhex/include/hex/helpers/encoding_file.hpp)
- [lib/libimhex/include/hex/helpers/fs.hpp](lib/libimhex/include/hex/helpers/fs.hpp)
- [lib/libimhex/include/hex/helpers/http_requests.hpp](lib/libimhex/include/hex/helpers/http_requests.hpp)
- [lib/libimhex/include/hex/helpers/http_requests_emscripten.hpp](lib/libimhex/include/hex/helpers/http_requests_emscripten.hpp)
- [lib/libimhex/include/hex/helpers/http_requests_native.hpp](lib/libimhex/include/hex/helpers/http_requests_native.hpp)
- [lib/libimhex/include/hex/helpers/keys.hpp](lib/libimhex/include/hex/helpers/keys.hpp)
- [lib/libimhex/include/hex/helpers/tar.hpp](lib/libimhex/include/hex/helpers/tar.hpp)
- [lib/libimhex/include/hex/helpers/utils.hpp](lib/libimhex/include/hex/helpers/utils.hpp)
- [lib/libimhex/include/hex/helpers/utils_macos.hpp](lib/libimhex/include/hex/helpers/utils_macos.hpp)
- [lib/libimhex/include/hex/test/test_provider.hpp](lib/libimhex/include/hex/test/test_provider.hpp)
- [lib/libimhex/source/helpers/encoding_file.cpp](lib/libimhex/source/helpers/encoding_file.cpp)
- [lib/libimhex/source/helpers/fs.cpp](lib/libimhex/source/helpers/fs.cpp)
- [lib/libimhex/source/helpers/http_requests.cpp](lib/libimhex/source/helpers/http_requests.cpp)
- [lib/libimhex/source/helpers/http_requests_emscripten.cpp](lib/libimhex/source/helpers/http_requests_emscripten.cpp)
- [lib/libimhex/source/helpers/http_requests_native.cpp](lib/libimhex/source/helpers/http_requests_native.cpp)
- [lib/libimhex/source/helpers/keys.cpp](lib/libimhex/source/helpers/keys.cpp)
- [lib/libimhex/source/helpers/tar.cpp](lib/libimhex/source/helpers/tar.cpp)
- [lib/libimhex/source/helpers/utils.cpp](lib/libimhex/source/helpers/utils.cpp)
- [lib/libimhex/source/helpers/utils_macos.m](lib/libimhex/source/helpers/utils_macos.m)
- [lib/third_party/yara/CMakeLists.txt](lib/third_party/yara/CMakeLists.txt)
- [main/gui/source/window/platform/linux.cpp](main/gui/source/window/platform/linux.cpp)
- [main/gui/source/window/platform/macos.cpp](main/gui/source/window/platform/macos.cpp)
- [main/gui/source/window/platform/web.cpp](main/gui/source/window/platform/web.cpp)
- [main/gui/source/window/platform/windows.cpp](main/gui/source/window/platform/windows.cpp)
- [main/updater/source/main.cpp](main/updater/source/main.cpp)
- [plugins/builtin/include/content/helpers/encoding_chooser.hpp](plugins/builtin/include/content/helpers/encoding_chooser.hpp)
- [plugins/builtin/include/content/helpers/popup_encoding_chooser.hpp](plugins/builtin/include/content/helpers/popup_encoding_chooser.hpp)
- [plugins/builtin/include/content/views/view_data_inspector.hpp](plugins/builtin/include/content/views/view_data_inspector.hpp)
- [plugins/builtin/source/content/data_inspector.cpp](plugins/builtin/source/content/data_inspector.cpp)
- [plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp](plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp)
- [plugins/builtin/source/content/helpers/encoding_chooser.cpp](plugins/builtin/source/content/helpers/encoding_chooser.cpp)
- [plugins/builtin/source/content/tools/http_requests.cpp](plugins/builtin/source/content/tools/http_requests.cpp)
- [plugins/builtin/source/content/tools/wiki_explainer.cpp](plugins/builtin/source/content/tools/wiki_explainer.cpp)
- [plugins/builtin/source/content/views/view_data_inspector.cpp](plugins/builtin/source/content/views/view_data_inspector.cpp)
- [plugins/builtin/tests/CMakeLists.txt](plugins/builtin/tests/CMakeLists.txt)
- [plugins/diffing/source/content/diffing_algorithms.cpp](plugins/diffing/source/content/diffing_algorithms.cpp)
- [plugins/ui/include/popups/popup_file_chooser.hpp](plugins/ui/include/popups/popup_file_chooser.hpp)
- [plugins/ui/source/ui/pattern_value_editor.cpp](plugins/ui/source/ui/pattern_value_editor.cpp)
- [tests/helpers/CMakeLists.txt](tests/helpers/CMakeLists.txt)
- [tests/helpers/source/utils.cpp](tests/helpers/source/utils.cpp)

</details>



## Purpose & Scope

The `libimhex` helper and utility modules provide cross-platform foundational infrastructure for ImHex. These libraries abstract operating system primitives, handle binary pattern conversions, perform file system operations, manage HTTP communication, parse text-to-byte encoding translation tables (such as Thingy tables), and implement robust binary manipulation helpers. 

This page details the implementation, data flow, and key APIs of these helper subsystems.

---

## 1. Filesystem & Default Paths Integration (`hex::fs`)

The `hex::fs` namespace wraps standard and platform-specific filesystem operations. It provides robust hooks for opening files or directories in the host operating system's native file manager (`explorer.exe` on Windows, `Finder` on macOS via `osascript` / `open`, and `xdg-open` on Linux).

### Key Functions
- `hex::fs::openFileExternal(std::fs::path filePath)`: Validates file existence and invokes the native desktop shell to open a file with its default association [lib/libimhex/source/helpers/fs.cpp:58-75]().
- `hex::fs::openFolderExternal(std::fs::path dirPath)`: Opens a target directory in the native file explorer [lib/libimhex/source/helpers/fs.cpp:77-95]().
- `hex::fs::openFolderWithSelectionExternal(std::fs::path selectedFilePath)`: Opens the parent directory and highlights the specific file [lib/libimhex/source/helpers/fs.cpp:97-121]().

```mermaid
graph TD
    A["Caller Code"] --> B{"hex::fs::openFolderWithSelectionExternal"}
    B --> C["OS_WINDOWS: ShellExecuteW /select"]
    B --> D["OS_MACOS: osascript Finder reveal"]
    B --> E["OS_LINUX: executeCmd xdg-open"]
    C --> F["Native File Manager"]
    D --> F
    E --> F

    subgraph "Sources"
        style A fill:none,stroke:none
        style B fill:none,stroke:none
        style C fill:none,stroke:none
        style D fill:none,stroke:none
        style E fill:none,stroke:none
        style F fill:none,stroke:none
    end
```
Sources: [lib/libimhex/source/helpers/fs.cpp:58-121]()

---

## 2. HTTP Requests & Networking (`hex::HttpRequest`)

The `hex::HttpRequest` class provides an asynchronous networking abstraction layer built on top of `libcurl` for native targets and `emscripten::fetch` for WebAssembly builds. It encapsulates HTTP methods, headers, body parameters, proxies, file downloading/uploading, and future-based asynchronous completion.

### Architecture & Classes
- `hex::HttpRequest::StatusCode`: A variant holding either a backend error code or an HTTP status code [lib/libimhex/include/hex/helpers/http_requests.hpp:30-46]().
- `hex::HttpRequest::ResultBase`: Tracks validity and success states (HTTP 200 or backend status 0) [lib/libimhex/include/hex/helpers/http_requests.hpp:48-85]().
- `hex::HttpRequest::Result<T>`: Inherits from `ResultBase` and holds payload data of type `T` [lib/libimhex/include/hex/helpers/http_requests.hpp:87-101]().

```mermaid
graph TD
    A["hex::HttpRequest"] --> B["execute"]
    B --> C["ResultBase"]
    C --> D["Result<std::vector<u8>>"]
    C --> E["Result<std::string>"]
    
    subgraph "Core Entities"
        A
        B
        C
        D
        E
    end

    subgraph "Sources"
        style A fill:none,stroke:none
        style B fill:none,stroke:none
        style C fill:none,stroke:none
        style D fill:none,stroke:none
        style E fill:none,stroke:none
    end
```
Sources: [lib/libimhex/include/hex/helpers/http_requests.hpp:24-101]()

### Usage in Update Subsystem
Background updaters consume `HttpRequest` via asynchronous futures to download releases and installation binaries:
```cpp
const auto response = hex::HttpRequest("GET", url).downloadFile().get();
```
Sources: [main/updater/source/main.cpp:45-48]()

---

## 3. Encodings & Codepages (`hex::EncodingFile`)

The `EncodingFile` class parses and evaluates text-to-byte mapping tables (commonly known as Thingy tables) used by ImHex for custom character decoding, custom encodings, and pattern language visualizations.

### Directives & Structure
A table file supports header directives:
- `-name text`: Declares the formal name of the encoding [lib/libimhex/include/hex/helpers/encoding_file.hpp:53-54]().
- `-include path`: Imports entries from another relative table file [lib/libimhex/include/hex/helpers/encoding_file.hpp:55-57]().
- `-description text`: Provides metadata describing the table [lib/libimhex/include/hex/helpers/encoding_file.hpp:58]().
- `-alias name`: Creates an alias mapping pointing to another table stem [lib/libimhex/include/hex/helpers/encoding_file.hpp:59-62]().

```mermaid
graph TD
    A["EncodingFile::EncodingFile"] --> B["findEncodingFile"]
    B --> C["findIncludedFile"]
    C --> D["isWithinEncodingsPaths"]
    D --> E["decodeTableValue"]
    E --> F["EncodingFile::decodeBounded"]

    subgraph "Sources"
        style A fill:none,stroke:none
        style B fill:none,stroke:none
        style C fill:none,stroke:none
        style D fill:none,stroke:none
        style E fill:none,stroke:none
        style F fill:none,stroke:none
    end
```
Sources: [lib/libimhex/source/helpers/encoding_file.cpp:29-149]()

### Key Methods
- `EncodingFile::lookup(std::span<const u8> buffer)`: Matches the longest byte sequence beginning at the buffer span [lib/libimhex/include/hex/helpers/encoding_file.hpp:97]().
- `EncodingFile::decodeBounded(std::span<const u8> buffer, std::optional<size_t> maxCodepoints)`: Decodes character sequences iteratively while reporting truncation limits or malformed input states [lib/libimhex/include/hex/helpers/encoding_file.hpp:126]().

Sources: [lib/libimhex/include/hex/helpers/encoding_file.hpp:66-154](), [lib/libimhex/source/helpers/encoding_file.cpp:29-172]()

---

## 4. Crypto & Binary Utilities (`hex`)

The utility header (`utils.hpp` and accompanying implementation files) provides helper functions for data manipulation, endianness conversion, bitfield extraction, and string formatting.

### Core Functions & Templates
- `hex::parseHexString(std::string string)`: Strips `0x` prefixes, commas, and whitespace, verifying validity before decoding hexadecimal streams [lib/libimhex/source/helpers/utils.cpp:96-122]().
- `hex::parseBinaryString(const std::string &string)`: Converts binary strings (`0` and `1` characters) into `u8` bytes [lib/libimhex/source/helpers/utils.cpp:124-141]().
- `hex::toByteString(u64 bytes)`: Formats byte counts into human-readable strings with automatic unit scaling (Bytes, kiB, MiB, GiB, etc.) [lib/libimhex/source/helpers/utils.cpp:143-189]().
- `hex::changeEndianness(const T &value, size_t size, std::endian endian)`: Conditionally swaps byte order based on target and native endianness constraints [lib/libimhex/include/hex/helpers/utils.hpp:193-210]().
- `hex::extract(u8 from, u8 to, const auto &value)`: Extracts bitfields from primitive integer types [lib/libimhex/include/hex/helpers/utils.hpp:127-134]().
- `hex::signExtend(size_t numBits, i128 value)`: Performs sign extension on arbitrary bit-width integers [lib/libimhex/include/hex/helpers/utils.hpp:151-154]().

| Function | Signature Summary | Description |
| --- | --- | --- |
| `parseHexString` | `std::vector<u8>(std::string)` | Parses hex text streams into raw bytes. |
| `toByteString` | `std::string(u64)` | Formats raw byte size into localized storage units. |
| `changeEndianness` | `constexpr T(const T&, size_t, std::endian)` | Swaps representation endianness safely. |
| `signExtend` | `constexpr i128(size_t, i128)` | Sign-extends values based on bit lengths. |

Sources: [lib/libimhex/include/hex/helpers/utils.hpp:41-216](), [lib/libimhex/source/helpers/utils.cpp:49-201]()

---

## 5. Platform Abstraction Layers & OS Interfacing

ImHex encapsulates platform-specific window decorations, font enumeration, and native alert dialogs through helper files located in source directories (`utils_macos.m`, `utils_linux.cpp`, etc.).

### macOS Specific Interfacing
- `isMacosSystemDarkModeEnabled()`: Queries `NSUserDefaults` to determine system appearance [lib/libimhex/source/helpers/utils_macos.m:42-50]().
- `setupMacosWindowStyle(GLFWwindow *window, bool borderlessWindowMode)`: Configures Cocoa window attributes, title visibility, and transparent background layers [lib/libimhex/source/helpers/utils_macos.m:73-133]().
- `enumerateFontsMacos()`: Traverses available CoreText font families to register system fonts with ImHex [lib/libimhex/source/helpers/utils_macos.m:140-167]().

Sources: [lib/libimhex/source/helpers/utils_macos.m:28-167]()

---

# Page: Projects, Workspaces & Layouts

# Projects, Workspaces & Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/FindMagic.cmake](cmake/modules/FindMagic.cmake)
- [lib/libimhex/include/hex/api/content_registry/communication_interface.hpp](lib/libimhex/include/hex/api/content_registry/communication_interface.hpp)
- [lib/libimhex/include/hex/api/layout_manager.hpp](lib/libimhex/include/hex/api/layout_manager.hpp)
- [lib/libimhex/include/hex/api/workspace_manager.hpp](lib/libimhex/include/hex/api/workspace_manager.hpp)
- [lib/libimhex/include/hex/helpers/auto_reset.hpp](lib/libimhex/include/hex/helpers/auto_reset.hpp)
- [lib/libimhex/include/hex/mcp/client.hpp](lib/libimhex/include/hex/mcp/client.hpp)
- [lib/libimhex/include/hex/providers/file_backed_provider_data.hpp](lib/libimhex/include/hex/providers/file_backed_provider_data.hpp)
- [lib/libimhex/include/hex/ui/popup.hpp](lib/libimhex/include/hex/ui/popup.hpp)
- [lib/libimhex/source/api/layout_manager.cpp](lib/libimhex/source/api/layout_manager.cpp)
- [lib/libimhex/source/api/workspace_manager.cpp](lib/libimhex/source/api/workspace_manager.cpp)
- [lib/libimhex/source/providers/file_backed_provider_data.cpp](lib/libimhex/source/providers/file_backed_provider_data.cpp)
- [lib/libimhex/source/ui/popup.cpp](lib/libimhex/source/ui/popup.cpp)
- [lib/libimhex/source/ui/toast.cpp](lib/libimhex/source/ui/toast.cpp)
- [plugins/builtin/include/content/popups/popup_blocking_task.hpp](plugins/builtin/include/content/popups/popup_blocking_task.hpp)
- [plugins/builtin/include/content/popups/popup_crash_recovered.hpp](plugins/builtin/include/content/popups/popup_crash_recovered.hpp)
- [plugins/builtin/include/content/popups/popup_tasks_waiting.hpp](plugins/builtin/include/content/popups/popup_tasks_waiting.hpp)
- [plugins/builtin/include/content/project.hpp](plugins/builtin/include/content/project.hpp)
- [plugins/builtin/source/content/file_extraction.cpp](plugins/builtin/source/content/file_extraction.cpp)
- [plugins/builtin/source/content/global_actions.cpp](plugins/builtin/source/content/global_actions.cpp)
- [plugins/builtin/source/content/legacy_project_importer.cpp](plugins/builtin/source/content/legacy_project_importer.cpp)
- [plugins/builtin/source/content/popups/popup_unsaved_changes.cpp](plugins/builtin/source/content/popups/popup_unsaved_changes.cpp)
- [plugins/builtin/source/content/project/import.cpp](plugins/builtin/source/content/project/import.cpp)
- [plugins/builtin/source/content/project/internal.hpp](plugins/builtin/source/content/project/internal.hpp)
- [plugins/builtin/source/content/project/lifecycle.cpp](plugins/builtin/source/content/project/lifecycle.cpp)
- [plugins/builtin/source/content/project/providers.cpp](plugins/builtin/source/content/project/providers.cpp)
- [plugins/builtin/source/content/project/registration.cpp](plugins/builtin/source/content/project/registration.cpp)
- [plugins/builtin/source/content/project/sidebar.cpp](plugins/builtin/source/content/project/sidebar.cpp)
- [plugins/builtin/source/content/project/storage.cpp](plugins/builtin/source/content/project/storage.cpp)
- [plugins/builtin/source/content/workspaces.cpp](plugins/builtin/source/content/workspaces.cpp)
- [plugins/builtin/tests/source/main.cpp](plugins/builtin/tests/source/main.cpp)
- [tests/common/source/main.cpp](tests/common/source/main.cpp)
- [tests/helpers/source/file.cpp](tests/helpers/source/file.cpp)

</details>



## Purpose and Scope
This page documents ImHex's state persistence layers: the project manager, workspace manager, and layout manager subsystems. It details how projects are structured on disk as folder-based archives (or imported from legacy `.hexproj` archives), how workspaces bundle UI layouts with window states, how ImGui layout ini files are managed, and how auto-backup and shutdown procedures safeguard user data.

Sources: [`lib/libimhex/source/api/workspace_manager.cpp:1-194]()`, [`lib/libimhex/source/api/layout_manager.cpp:1-173]()`, [`plugins/builtin/source/content/project/lifecycle.cpp:1-165]()`

---

## 1. Project Manager & Builtin Project Subsystem
The project subsystem organizes open data providers, associated files (such as bookmarks, patterns, custom encodings, patches, and node graphs), and metadata into a project directory structure. 

### Lifecycle & Storage
Projects are managed via `hex::ProjectManager`, whose functions are bound during plugin initialization [plugins/builtin/source/content/project/registration.cpp:16-19](). A project can operate as a standalone session or as a folder project where all auxiliary files reside under `.imhex/` [plugins/builtin/source/content/project/storage.cpp:28]().

The core lifecycle actions—`load()` and `store()`—are implemented in `hex::plugin::builtin::project::impl` [plugins/builtin/source/content/project/lifecycle.cpp:25-136](). During startup, if no project path is specified, ImHex automatically opens a temporary project [plugins/builtin/source/content/registration.cpp:20-23](). Upon window deinitialization (`EventWindowDeinitializing`), an automatic project store is triggered unless shutdown storage is skipped [plugins/builtin/source/content/project/registration.cpp:133-137]().

```mermaid
graph TD
    subgraph "Project Subsystem (Code Entity Space)"
        A["hex::ProjectManager"] --> B["project::impl::load(const std::fs::path &filePath)"]
        A --> C["project::impl::store(std::optional<std::fs::path> filePath, bool updateLocation)"]
        B --> D["project::impl::loadProviders(const std::fs::path &root)"]
        B --> E["project::impl::loadAssociations(const std::fs::path &root)"]
        C --> F["project::impl::writeProjectFile(...)"]
        C --> G["project::impl::snapshotProviderSettings(prv::Provider *provider)"]
    end
    style A fill:#none,stroke:#333,stroke-width:2px
```
Sources: [`plugins/builtin/source/content/project/lifecycle.cpp:25-136]()`, [`plugins/builtin/source/content/project/storage.cpp:91-125]()`, [`plugins/builtin/source/content/project/registration.cpp:16-137]()`

### Provider Persistence & Sidebar
Providers that are savable (`isSavableAsRecent()`) have their settings snapshotted and serialized into JSON format [plugins/builtin/source/content/project/providers.cpp:64-94](). The project sidebar (`drawProjectSidebar`) provides a file explorer interface allowing users to add, rename, move, or delete files contained within the project folder [plugins/builtin/source/content/project/sidebar.cpp:34-156]().

Sources: [`plugins/builtin/source/content/project/providers.cpp:64-94]()`, [`plugins/builtin/source/content/project/sidebar.cpp:34-156]()`

---

## 2. Legacy Project Importing & Migration
Older versions of ImHex stored projects as TAR archives (`.hexproj`) containing `IMHEX_METADATA`, a `providers/` directory, and individual provider files [plugins/builtin/tests/source/main.cpp:112-122](). 

The legacy importer (`hex::plugin::builtin::parseLegacyProject` and `importProviders`) unpacks these TAR archives, remaps provider IDs to avoid collisions, migrates paths, and converts legacy artifacts (such as `bookmarks.json`, `patches.json`, `custom_encoding.tbl`) into the modern folder-project structure [plugins/builtin/tests/source/main.cpp:99-148]`, [`plugins/builtin/source/content/legacy_project_importer.cpp:32-123]()`, [`plugins/builtin/source/content/project/import.cpp:34-92]().

```mermaid
graph TD
    subgraph "Legacy Importer (Code Entity Space)"
        LP["parseLegacyProject(const std::fs::path &path)"] --> |"Reads TAR Archive"| TR["hex::Tar"]
        TR --> JSON["Extracts providers.json & descriptors"]
        JSON --> IP["importProviders(std::vector<ImportedProvider> providers, ...)"]
        IP --> REMAP["Remaps Provider IDs & Validates Paths"]
        REMAP --> NEWPROJ["Materializes Modern Folder Project Files"]
    end
```
Sources: [`plugins/builtin/tests/source/main.cpp:99-148]()`, [`plugins/builtin/source/content/legacy_project_importer.cpp:32-123]()`, [`plugins/builtin/source/content/project/import.cpp:34-92]()`

---

## 3. Workspace Manager
Workspaces encapsulate both the UI window arrangement (layout string) and associated environment settings, stored as `.hexws` files in the user configuration path (`paths::Workspaces`) [lib/libimhex/source/api/workspace_manager.cpp:29-35]().

### Key Operations & Functions
* `WorkspaceManager::createWorkspace(const std::string &name, const std::string &layout)`: Captures the current layout via `LayoutManager::saveToString()` and exports it to a `.hexws` file [lib/libimhex/source/api/workspace_manager.cpp:22-36]().
* `WorkspaceManager::switchWorkspace(const std::string &name)`: Updates the active workspace pointer [lib/libimhex/source/api/workspace_manager.cpp:38-44]().
* `WorkspaceManager::process()`: Evaluates workspace transitions every frame, closing active views and applying ImGui ini settings from memory via `ImGui::LoadIniSettingsFromMemory()` [lib/libimhex/source/api/workspace_manager.cpp:136-156]().

Sources: [`lib/libimhex/source/api/workspace_manager.cpp:22-156]()`

---

## 4. Layout Manager
The layout manager (`hex::LayoutManager`) coordinates ImGui window docking states and view visibilities, persisting them as `.hexlyt` files in `paths::Layouts` [lib/libimhex/source/api/layout_manager.cpp:37-64]().

```mermaid
graph TD
    subgraph "Layout System (Code Entity Space)"
        LM["hex::LayoutManager"] --> ST["save(const std::string &name)"]
        LM --> LD["load(const std::fs::path &path)"]
        LM --> STR["saveToString()"]
        LM --> PROC["process()"]
        ST --> |"Calls ImGui"| IG1["ImGui::SaveIniSettingsToMemory()"]
        PROC --> |"Calls ImGui"| IG2["ImGui::LoadIniSettingsFromMemory()"]
    end
```
Sources: [`lib/libimhex/source/api/layout_manager.cpp:29-111]()`

### Functions Table
| Function Name | Description | Source File Location |
| ------------- | ----------- | -------------------- |
| `LayoutManager::load` | Queues a `.hexlyt` file to be loaded on the next frame | [`lib/libimhex/source/api/layout_manager.cpp:29-31]()` |
| `LayoutManager::save` | Dumps current ImGui ini configuration to disk | [`lib/libimhex/source/api/layout_manager.cpp:37-64]()` |
| `LayoutManager::closeAllViews` | Iterates through registered views and closes them | [`lib/libimhex/source/api/layout_manager.cpp:90-93]()` |
| `LayoutManager::lockLayout` | Toggles UI layout locking state | [`lib/libimhex/source/api/layout_manager.cpp:148-152]()` |

Sources: [`lib/libimhex/source/api/layout_manager.cpp:29-152]()`

---

## 5. Auto-Backup & Shutdown Procedures
ImHex uses deferred metadata saves and automated triggers to protect data against sudden crashes or closures:
* **Scheduled Metadata Saves**: `scheduleProviderMetadataSave()` and `scheduleAssociationSave()` flag dirty states, which are flushed on `EventFrameEnd` via `processScheduledProjectMetadataSave()` [plugins/builtin/source/content/project/registration.cpp:63]`, [`plugins/builtin/source/content/project/storage.cpp`].
* **Window Deinitialization**: Subscribes to `EventWindowDeinitializing` to execute `ProjectManager::store()` automatically before application exit, unless `skipShutdownStore` is set [plugins/builtin/source/content/project/registration.cpp:133-137]().

Sources: [`plugins/builtin/source/content/project/registration.cpp:63-137]()`, [`plugins/builtin/source/content/project/internal.hpp:95-99]()`

---

# Page: Pattern Language

# Pattern Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)

</details>



## Purpose and Scope

The Pattern Language is ImHex's most distinctive feature, providing a domain-specific language for defining binary data structures and parsing file formats. This system allows users to declaratively describe data layouts using a C-like syntax, which the runtime then evaluates against provider data to produce structured, navigable pattern objects.

As a parent page, this document provides a high-level overview of the Pattern Language system architecture and its main components. For detailed technical information, refer to the following child pages:
- **Pattern Editor View** ([Pattern Editor View](#3.1)) — Documents code editing, syntax highlighting, console output, debugging controls, and evaluation workflows (`ViewPatternEditor`) [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157]().
- **Pattern Language Runtime** ([Pattern Language Runtime](#3.2)) — Details the underlying compilation, parsing, evaluation engine (`pl::PatternLanguage`), and built-in functions/types [plugins/builtin/include/content/views/view_pattern_editor.hpp:98]().
- **Pattern Data View & Drawer** ([Pattern Data View & Drawer](#3.3)) — Explains pattern tree rendering, in-place editing, sections, and virtual files (`ViewPatternData`, `ui::PatternDrawer`) [plugins/builtin/include/content/views/view_pattern_data.hpp:16-39](), [plugins/ui/include/ui/pattern_drawer.hpp:20-150]().
- **Pattern Visualizers** ([Pattern Visualizers](#3.4)) — Covers builtin and plugin-based visualizers (3D models, images, digital signals, tables, timestamps) (`ui::VisualizerDrawer`) [plugins/builtin/include/content/views/view_pattern_editor.hpp:138]().

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157](), [plugins/builtin/include/content/views/view_pattern_data.hpp:16-39](), [plugins/ui/include/ui/pattern_drawer.hpp:20-150]()

## System Architecture

The Pattern Language ecosystem integrates UI views, core runtime parsers, visitor pattern renderers, and provider data layers. 

### Subsystem Mapping

```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        ViewPatternEditor["ViewPatternEditor"]
        ViewPatternData["ViewPatternData"]
        PatternDrawer["ui::PatternDrawer"]
    end
    
    subgraph "RuntimeAndParsingLayer"
        PatternLanguage["pl::PatternLanguage"]
        PatternVisitor["pl::PatternVisitor"]
    end
    
    subgraph "PatternObjectModel"
        Pattern["pl::ptrn::Pattern"]
    end
    
    subgraph "DataProviderLayer"
        Provider["prv::Provider"]
    end
    
    ViewPatternEditor -->|"m_editorRuntime"| PatternLanguage
    PatternLanguage -->|"reads/writes"| Provider
    ViewPatternData -->|"m_patternDrawer"| PatternDrawer
    PatternDrawer -->|"implements"| PatternVisitor
    PatternVisitor -.->|"traverses"| Pattern
```

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98](), [plugins/builtin/include/content/views/view_pattern_data.hpp:34](), [plugins/ui/include/ui/pattern_drawer.hpp:20-20]()

### Execution Pipeline

The workflow proceeds from source code management to AST generation, runtime evaluation, and UI presentation:

```mermaid
graph LR
    subgraph "SourceManagement"
        PatternSourceCode["PatternSourceCode"]
    end
    
    subgraph "CompilationAndEvaluation"
        Lexer["pl::core::Lexer"]
        Parser["pl::core::Parser"]
        Evaluator["pl::core::Evaluator"]
    end
    
    subgraph "Presentation"
        PatternTree["std::vector<std::shared_ptr<Pattern>>"]
        Visitor["ui::PatternDrawer::visit()"]
    end
    
    PatternSourceCode --> Lexer
    Lexer --> Parser
    Parser --> Evaluator
    Evaluator --> PatternTree
    PatternTree --> Visitor
```

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:22-41](), [plugins/ui/include/ui/pattern_drawer.hpp:31-74]()

## Summary of Sub-Topics

### 3.1 Pattern Editor View
Managed by `ViewPatternEditor`, this view provides the text editing environment (`ui::TextEditor`), console output (`m_console`), debug controls, breakpoints, and automatic or manual trigger mechanisms (`m_triggerEvaluation`) [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157](). For details, see the child page [Pattern Editor View](#3.1).

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157]()

### 3.2 Pattern Language Runtime
Powered by `pl::PatternLanguage` (`m_editorRuntime`), the runtime engine compiles pattern source code into Abstract Syntax Trees (AST) via `pl::core::Parser` and executes them against active `prv::Provider` instances [plugins/builtin/include/content/views/view_pattern_editor.hpp:98](). For details, see the child page [Pattern Language Runtime](#3.2).

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98]()

### 3.3 Pattern Data View & Drawer
Handled by `ViewPatternData` and `ui::PatternDrawer`, this subsystem uses the visitor pattern (`pl::PatternVisitor`) to render hierarchical pattern trees, handle sections, support in-place pattern editing, and manage virtual files (`VirtualFile`) [plugins/builtin/source/content/views/view_pattern_data.cpp:44-96](), [plugins/ui/include/ui/pattern_drawer.hpp:20-74](). For details, see the child page [Pattern Data View & Drawer](#3.3).

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:44-96](), [plugins/ui/include/ui/pattern_drawer.hpp:20-74]()

### 3.4 Pattern Visualizers
Integrated via `ui::VisualizerDrawer`, visualizers allow structured patterns or raw binary segments to be rendered in specialized custom interfaces such as 3D models, images, tables, or digital signals [plugins/builtin/include/content/views/view_pattern_editor.hpp:138](). For details, see the child page [Pattern Visualizers](#3.4).

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:138]()

---

# Page: Pattern Editor View

# Pattern Editor View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/builtin/include/content/text_highlighting/pattern_language.hpp](plugins/builtin/include/content/text_highlighting/pattern_language.hpp)
- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/text_highlighting/pattern_language.cpp](plugins/builtin/source/content/text_highlighting/pattern_language.cpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/include/ui/text_editor.hpp](plugins/ui/include/ui/text_editor.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)
- [plugins/ui/source/ui/text_editor/code_folder.cpp](plugins/ui/source/ui/text_editor/code_folder.cpp)
- [plugins/ui/source/ui/text_editor/editor.cpp](plugins/ui/source/ui/text_editor/editor.cpp)
- [plugins/ui/source/ui/text_editor/highlighter.cpp](plugins/ui/source/ui/text_editor/highlighter.cpp)
- [plugins/ui/source/ui/text_editor/navigate.cpp](plugins/ui/source/ui/text_editor/navigate.cpp)
- [plugins/ui/source/ui/text_editor/render.cpp](plugins/ui/source/ui/text_editor/render.cpp)
- [plugins/ui/source/ui/text_editor/support.cpp](plugins/ui/source/ui/text_editor/support.cpp)
- [plugins/ui/source/ui/text_editor/utf8.cpp](plugins/ui/source/ui/text_editor/utf8.cpp)

</details>



The Pattern Editor View is the primary interface for writing, editing, and executing Pattern Language code in ImHex. It provides a full-featured code editor with syntax highlighting, integrated console output, debugging capabilities, and pattern evaluation controls. This view serves as the entry point for creating data structure definitions that are visualized in the Pattern Data View.

For information about the Pattern Language runtime engine itself, see [Pattern Language Runtime](3.2). For information about visualizing the results of pattern evaluation, see [Pattern Data View & Drawer](3.3).

## Architecture Overview

The Pattern Editor View is implemented by the `ViewPatternEditor` class, which inherits from `View::Window` [plugins/builtin/include/content/views/view_pattern_editor.hpp:44](). It acts as the central controller for all pattern editing operations, coordinating between the text editor, pattern language runtime, console output, and debugger interface.

**Core Class Structure Diagram**

```mermaid
graph TB
    subgraph "ImHex UI System"
    ["View::Window"] --> ["ViewPatternEditor"]
    end
    
    subgraph "Text Editing Classes"
    ["PerProvider&lt;ui::TextEditor&gt; m_textEditor"]
    ["PerProvider&lt;ui::TextEditor&gt; m_consoleEditor"]
    ["PerProvider&lt;IdentifierHighlighter&gt; m_identifierHighlighter"]
    end
    
    subgraph "Source Management"
    ["PatternSourceCode m_sourceCode"]
    ["FileBackedProviderData&lt;std::string&gt; m_perProviderSource"]
    
    ["PatternSourceCode m_sourceCode"] --> ["FileBackedProviderData&lt;std::string&gt; m_perProviderSource"]
    end
    
    subgraph "Runtime Integration"
    ["std::unique_ptr&lt;pl::PatternLanguage&gt; m_editorRuntime"]
    ["std::atomic&lt;u32&gt; m_runningEvaluators"]
    ["std::atomic&lt;u32&gt; m_runningParsers"]
    ["std::atomic&lt;bool&gt; m_triggerEvaluation"]
    end
    
    ["ViewPatternEditor"] --> ["PerProvider&lt;ui::TextEditor&gt; m_textEditor"]
    ["ViewPatternEditor"] --> ["PerProvider&lt;ui::TextEditor&gt; m_consoleEditor"]
    ["ViewPatternEditor"] --> ["PerProvider&lt;IdentifierHighlighter&gt; m_identifierHighlighter"]
    ["ViewPatternEditor"] --> ["PatternSourceCode m_sourceCode"]
    ["ViewPatternEditor"] --> ["std::unique_ptr&lt;pl::PatternLanguage&gt; m_editorRuntime"]
    ["ViewPatternEditor"] --> ["std::atomic&lt;u32&gt; m_runningEvaluators"]
    ["ViewPatternEditor"] --> ["std::atomic&lt;u32&gt; m_runningParsers"]
```
Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157](), [plugins/builtin/include/content/views/view_pattern_editor.hpp:22-41]()

## Text Editor Integration

The Pattern Editor uses the `ui::TextEditor` component [plugins/ui/include/ui/text_editor.hpp:29]() for code editing. This component handles low-level text manipulation, coordinate mapping, and rendering.

### Language Highlighting
The view utilizes two types of highlighting:
1.  **Syntactic Highlighting**: Basic keyword and literal coloring handled via rules in `ui::TextEditor` and custom palettes [plugins/ui/source/ui/text_editor/render.cpp:14-24]().
2.  **Semantic Highlighting**: Advanced identifier coloring and scope analysis provided by the `IdentifierHighlighter` class [plugins/builtin/include/content/text_highlighting/pattern_language.hpp:43]().

The `IdentifierHighlighter` interacts with the `pl::PatternLanguage` internals to resolve types and namespaces [plugins/builtin/source/content/text_highlighting/pattern_language.cpp:89-102](). It utilizes `RequiredInputs` to gather context such as defined types, namespaces, and parsed imports from the preprocessor [plugins/builtin/source/content/text_highlighting/pattern_language.cpp:131-136]().

### Coordinates and Ranges
The editor uses a coordinate system to identify locations:
*   **Coordinates**: Pairs of `(line, column)` representing 2D points in the text buffer [plugins/ui/include/ui/text_editor.hpp:50]().
*   **Range**: A pair of start and end coordinates defining a selection or span [plugins/ui/include/ui/text_editor.hpp:34]().
*   **Interval**: A 1D range or line boundary tracker [plugins/ui/include/ui/text_editor.hpp:113]().

Sources: [plugins/ui/include/ui/text_editor.hpp:29-125](), [plugins/builtin/source/content/text_highlighting/pattern_language.cpp:89-136](), [plugins/ui/source/ui/text_editor/support.cpp:10-150]()

## Pattern Source Code Management

The `PatternSourceCode` class [plugins/builtin/include/content/views/view_pattern_editor.hpp:22]() manages source code storage, supporting per-provider bindings.

| Feature | Description |
| :--- | :--- |
| **Storage Mechanism** | `FileBackedProviderData<std::string> m_perProviderSource` [plugins/builtin/include/content/views/view_pattern_editor.hpp:39]() |
| **Tab Size Control** | Managed via `m_tabSize` [plugins/builtin/include/content/views/view_pattern_editor.hpp:40]() |
| **Operations** | `get()`, `set()`, `bind()`, `unbind()`, `flush()` [plugins/builtin/include/content/views/view_pattern_editor.hpp:26-31]() |

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:22-41]()

## Pattern Evaluation Workflow

Pattern evaluation transforms source code into executable pattern objects. The process is managed by several atomic state variables to ensure thread safety during background tasks [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-118]().

**Evaluation Sequence**
1.  **Triggering**: Evaluation is requested by setting `m_triggerEvaluation` or `m_triggerAutoEvaluate` [plugins/builtin/include/content/views/view_pattern_editor.hpp:104-105]().
2.  **Parsing/Compilation**: The `pl::PatternLanguage` runtime parses the source into an AST and performs type checking. Errors are captured in `m_lastCompileError` [plugins/builtin/include/content/views/view_pattern_editor.hpp:150]().
3.  **Execution**: The compiled code is evaluated against the current `prv::Provider` data. Runtime errors are stored in `m_lastEvaluationError` [plugins/builtin/include/content/views/view_pattern_editor.hpp:149]().
4.  **Completion**: On success, evaluation finishes and results are passed to the data view layer [plugins/builtin/source/content/views/view_pattern_data.cpp:64-96]().

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-154](), [plugins/builtin/source/content/views/view_pattern_data.cpp:64-96]()

## Debugging Features and Console Output

The Pattern Editor View features a built-in console window and execution controls to assist with troubleshooting pattern logic.

*   **Console Output**: Logs print via `m_console` per-provider buffers [plugins/builtin/include/content/views/view_pattern_editor.hpp:142]() and are rendered inside the `ConsoleView` panel.
*   **Interruption**: Users can cancel long-running or infinite loops in patterns using `interrupt()` which sets `m_interrupt` [plugins/builtin/include/content/views/view_pattern_editor.hpp:58-60]().
*   **Dangerous Functions**: Permissions for potentially harmful functions are governed by `DangerousFunctionPerms` (Ask, Allow, Deny) [plugins/builtin/include/content/views/view_pattern_editor.hpp:55]().

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:55-60](), [plugins/builtin/include/content/views/view_pattern_editor.hpp:125-126](), [plugins/builtin/include/content/views/view_pattern_editor.hpp:142-143]()

## Pattern Data Visualization

While the editor handles the source code, results are structured and rendered via the `PatternDrawer` class [plugins/ui/include/ui/pattern_drawer.hpp:20]().

**PatternDrawer Workflow**
1.  **Visitor Pattern**: `PatternDrawer` inherits from `pl::PatternVisitor` [plugins/ui/include/ui/pattern_drawer.hpp:20]().
2.  **Type Dispatch**: It implements `visit()` overloads for arrays, structs, bitfields, integers, floats, and strings [plugins/ui/include/ui/pattern_drawer.hpp:54-73]().
3.  **Table Rendering**: Patterns are displayed in an ImGui table showing names, types, values, offsets, and sizes [plugins/ui/source/ui/pattern_drawer.cpp:100-182]().

```mermaid
graph TB
    subgraph "Visitor Pattern Execution"
    ["pl::PatternVisitor"] --> ["ui::PatternDrawer"]
    ["ui::PatternDrawer"] -->|"visit()"| ["pl::ptrn::PatternStruct"]
    ["ui::PatternDrawer"] -->|"visit()"| ["pl::ptrn::PatternArrayStatic"]
    ["ui::PatternDrawer"] -->|"visit()"| ["pl::ptrn::PatternUnsigned"]
    end
    
    subgraph "UI Interaction"
    ["ui::PatternDrawer"] -->|"setSelectionCallback()"| ["ImHexApi::HexEditor::setSelection"]
    ["ui::PatternDrawer"] -->|"jumpToPattern()"| ["RequestPatternEditorSelectionChange"]
    end
```
Sources: [plugins/ui/include/ui/pattern_drawer.hpp:20-73](), [plugins/builtin/source/content/views/view_pattern_data.cpp:72-75]()

## Suggested Patterns Feature

When a provider is loaded, the view can suggest patterns based on file signatures detected via libmagic.

```mermaid
graph LR
    ["prv::Provider"] --> ["magic::FoundPattern"]
    ["magic::FoundPattern"] --> ["ViewPatternEditor::PopupAcceptPattern"]
    ["ViewPatternEditor::PopupAcceptPattern"] -->|"User Accepts"| ["ViewPatternEditor"]
    ["ViewPatternEditor"] -->|"loadPatternFile()"| ["PatternSourceCode"]
```
Sources: [plugins/builtin/source/content/views/view_pattern_editor.cpp:80-116](), [plugins/builtin/include/content/views/view_pattern_editor.hpp:101]()

The `PopupAcceptPattern` inner class displays a dialog containing pattern suggestions matched via libmagic [plugins/builtin/source/content/views/view_pattern_editor.cpp:80-120](). If accepted, the pattern file is loaded automatically into the active provider context [plugins/builtin/source/content/views/view_pattern_editor.cpp:106]().

Sources: [plugins/builtin/source/content/views/view_pattern_editor.cpp:80-162]()

---

# Page: Pattern Language Runtime

# Pattern Language Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_base_address.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_base_address.hpp)
- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/pl_builtin_functions.cpp](plugins/builtin/source/content/pl_builtin_functions.cpp)
- [plugins/builtin/source/content/pl_builtin_types.cpp](plugins/builtin/source/content/pl_builtin_types.cpp)
- [plugins/builtin/source/content/pl_pragmas.cpp](plugins/builtin/source/content/pl_pragmas.cpp)
- [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_base_address.cpp](plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_base_address.cpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/decompress/source/content/pl_functions.cpp](plugins/decompress/source/content/pl_functions.cpp)
- [plugins/diffing/CMakeLists.txt](plugins/diffing/CMakeLists.txt)
- [plugins/disassembler/CMakeLists.txt](plugins/disassembler/CMakeLists.txt)
- [plugins/disassembler/source/content/pl_builtin_types.cpp](plugins/disassembler/source/content/pl_builtin_types.cpp)
- [plugins/disassembler/source/content/pl_visualizers/disassembler.cpp](plugins/disassembler/source/content/pl_visualizers/disassembler.cpp)
- [plugins/disassembler/source/plugin_disassembler.cpp](plugins/disassembler/source/plugin_disassembler.cpp)
- [plugins/hashes/CMakeLists.txt](plugins/hashes/CMakeLists.txt)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/include/ui/widgets.hpp](plugins/ui/include/ui/widgets.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)
- [plugins/ui/source/ui/widgets.cpp](plugins/ui/source/ui/widgets.cpp)

</details>



## Overview

The Pattern Language Runtime is the execution engine that powers ImHex's pattern language system. It is responsible for parsing, compiling, and evaluating pattern language source code against binary data provided by data providers, ultimately producing a tree of pattern objects that describe the structure of the data.

This page documents the runtime engine (`pl::PatternLanguage`) and its internal components. For information about the UI for editing pattern code, see [Pattern Editor View](3.1). For information about displaying the resulting patterns, see [Pattern Data View & Drawer](3.3).

Sources: `[plugins/builtin/source/content/views/view_pattern_editor.cpp:1-100]()`, `[plugins/builtin/include/content/views/view_pattern_editor.hpp:1-50]()`

---

## Architecture Overview

The Pattern Language Runtime follows a compiler architecture with distinct phases: lexical analysis, parsing, evaluation, and pattern object creation. The mapping between conceptual runtime stages and concrete codebase entities is shown below.

Title: "Runtime Compilation Architecture to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        RuntimeEngine["Runtime Engine"]
        LexicalAnalysis["Lexical Analysis"]
        Parsing["Syntax Parsing"]
        Evaluation["AST Evaluation"]
        DataBinding["Provider Data Access"]
    end

    subgraph "Code Entity Space"
        PLRuntime["pl::PatternLanguage"]
        Lexer["pl::core::Lexer"]
        Parser["pl::core::Parser"]
        Evaluator["pl::core::Evaluator"]
        Provider["hex::prv::Provider"]
        Registry["ContentRegistry::PatternLanguage"]
    end

    RuntimeEngine --> PLRuntime
    LexicalAnalysis --> Lexer
    Parsing --> Parser
    Evaluation --> Evaluator
    DataBinding --> Provider
    PLRuntime -.-> Registry

    style PLRuntime fill:none,stroke:#000,stroke-width:1px
    style Lexer fill:none,stroke:#000,stroke-width:1px
    style Parser fill:none,stroke:#000,stroke-width:1px
    style Evaluator fill:none,stroke:#000,stroke-width:1px
    style Provider fill:none,stroke:#000,stroke-width:1px
    style Registry fill:none,stroke:#000,stroke-width:1px
```

**Key Classes:**
- **`pl::PatternLanguage`**: The main runtime class that orchestrates compilation and evaluation `[plugins/builtin/include/content/views/view_pattern_editor.hpp:9]()`, `[plugins/builtin/include/content/views/view_pattern_editor.hpp:98]`.
- **`pl::core::Lexer`**: Tokenizes source code into lexical tokens `[plugins/builtin/source/content/views/view_pattern_editor.cpp:20]()`.
- **`pl::core::Evaluator`**: Executes the AST and creates patterns `[plugins/builtin/source/content/pl_builtin_functions.cpp:11]()`.
- **`ContentRegistry::PatternLanguage`**: Provides global access to the runtime and registration of custom extensions `[plugins/builtin/source/content/pl_builtin_functions.cpp:3]`, `[plugins/builtin/source/content/pl_pragmas.cpp:2]()`.

Sources: `[plugins/builtin/source/content/views/view_pattern_editor.cpp:19-22]()`, `[plugins/builtin/include/content/views/view_pattern_editor.hpp:9-11]()`, `[plugins/builtin/include/content/views/view_pattern_editor.hpp:98-100]()`

---

## Compilation and Highlighting

### Semantic Highlighting Pipeline

ImHex uses an `IdentifierHighlighter` to provide semantic awareness to the text editor. It interacts directly with the `pl::PatternLanguage` internals to extract types, namespaces, and imports.

Title: "Semantic Highlighting Pipeline and Code Entities"
```mermaid
graph LR
    subgraph "UI Space"
        Editor["hex::ui::TextEditor"]
        Highlighter["hex::plugin::builtin::IdentifierHighlighter"]
    end

    subgraph "Engine Space"
        Runtime["pl::PatternLanguage"]
    end

    subgraph "Data Storage"
        Types["RequiredInputs::setTypes()"]
        Namespaces["RequiredInputs::setNamespaces()"]
        Imports["RequiredInputs::setImports()"]
        Errors["RequiredInputs::setCompileErrors()"]
    end

    Highlighter -->|"getPatternLanguage()"| Runtime
    Highlighter -->|"updateRequiredInputs()"| Editor
    Highlighter --> Types
    Highlighter --> Namespaces
    Highlighter --> Imports
    Highlighter --> Errors
```

**Implementation Details:**
- **`RequiredInputs::setTypes`**: Fetches defined types from the parser via `getInternals().parser->getTypes()` `[plugins/builtin/source/content/text_highlighting/pattern_language.cpp:93-96]()`.
- **`RequiredInputs::setNamespaces`**: Fetches namespaces from the preprocessor `[plugins/builtin/source/content/text_highlighting/pattern_language.cpp:98-102]()`.
- **`RequiredInputs::setImports`**: Processes `#include` files and their associated tokens to resolve external identifiers `[plugins/builtin/source/content/text_highlighting/pattern_language.cpp:104-117]()`.
- **`RequiredInputs::setCompileErrors`**: Collects errors from the runtime for editor display `[plugins/builtin/source/content/text_highlighting/pattern_language.cpp:131-135]()`.

Sources: `[plugins/builtin/source/content/text_highlighting/pattern_language.cpp:89-143]()`, `[plugins/builtin/include/content/text_highlighting/pattern_language.hpp:92-114]()`

---

## Built-in Functions, Types, and Pragmas

The runtime is extensible via the `ContentRegistry`. Plugins can register custom functions, pragmas, and types that the Pattern Language can invoke.

### Built-in Functions
Functions are registered into specific namespaces (e.g., `builtin.hex.core`).

| Namespace | Function | Description |
|-----------|----------|-------------|
| `builtin.hex.core` | `get_selection` | Returns current Hex Editor selection as a `u128` `[plugins/builtin/source/content/pl_builtin_functions.cpp:43-50]()`. |
| `builtin.hex.core` | `add_virtual_file` | Creates a virtual file from a pattern's data `[plugins/builtin/source/content/pl_builtin_functions.cpp:53-64]()`. |
| `builtin.hex.prv` | `get_information` | Queries provider-specific metadata via `Provider::queryInformation` `[plugins/builtin/source/content/pl_builtin_functions.cpp:71-88]()`. |
| `builtin.hex.dec` | `zlib_decompress` | Decompresses data into a target `section_id` `[plugins/decompress/source/content/pl_functions.cpp:57-105]()`. |
| `builtin.hex.dec` | `bzip_decompress` | Decompresses bzip2 data into a target section `[plugins/decompress/source/content/pl_functions.cpp:108-156]()`. |
| `builtin.hex.dec` | `demangle` | Demangles C++ symbols using `trace::demangle` `[plugins/builtin/source/content/pl_builtin_functions.cpp:95-99]()`. |
| `builtin.hex.dec` | `decode` / `encode` | Performs string/byte conversions against encoding files `[plugins/builtin/source/content/pl_builtin_functions.cpp:102-132]()`. |
| `builtin.hex.http` | `get` | Executes a synchronous GET request (requires user permission) `[plugins/builtin/source/content/pl_builtin_functions.cpp:139-145]()`. |

### Pragmas
Pragmas allow modifying runtime state during evaluation:
- **`#pragma base_address`**: Updates the data base address in both the runtime and the active provider `[plugins/builtin/source/content/pl_pragmas.cpp:13-24]()`.
- **`#pragma MIME`**: Validates MIME types against known signatures `[plugins/builtin/source/content/pl_pragmas.cpp:26-28]()`.
- **`#pragma magic`**: Marker pragma for file type validation `[plugins/builtin/source/content/pl_pragmas.cpp:30-32]()`.

### Custom Pattern Types
Plugins can define complex pattern behaviors by inheriting from `pl::ptrn::Pattern`.

- **`PatternInstruction`**: A custom pattern that disassembles binary data using the Capstone engine `[plugins/disassembler/source/content/pl_builtin_types.cpp:16-59]()`.
- **`PatternEncodedString`**: Represents a custom string decoded via character encoding maps `[plugins/builtin/source/content/pl_builtin_types.cpp:24-85]()`.
- **`jsonToPattern`**: Utility function parsing JSON trees into pattern objects (`PatternStruct`, `PatternArrayDynamic`, etc.) inside pattern local memory `[plugins/builtin/source/content/pl_builtin_types.cpp:104-164]()`.

Sources: `[plugins/builtin/source/content/pl_builtin_functions.cpp:35-146]()`, `[plugins/decompress/source/content/pl_functions.cpp:50-156]()`, `[plugins/disassembler/source/content/pl_builtin_types.cpp:16-138]()`, `[plugins/builtin/source/content/pl_builtin_types.cpp:24-164]()`, `[plugins/builtin/source/content/pl_pragmas.cpp:11-33]()`

---

## Evaluation and Data Visualization

### The Pattern Visitor Pattern

The runtime produces a tree of `pl::ptrn::Pattern` objects. To render these in the UI, the `ui::PatternDrawer` implements the `pl::PatternVisitor` interface.

Title: "Visitor Pattern Implementation for UI Rendering"
```mermaid
graph TD
    subgraph "Pattern Visitor Space"
        Visitor["pl::PatternVisitor"]
        Drawer["hex::ui::PatternDrawer"]
        Pattern["pl::ptrn::Pattern"]
    end

    Pattern -->|"accept(v)"| Visitor
    Drawer --|> Visitor

    subgraph "Concrete Visits"
        VisitStruct["visit(PatternStruct)"]
        VisitArray["visit(PatternArrayStatic)"]
        VisitEnum["visit(PatternEnum)"]
        VisitBitfield["visit(PatternBitfield)"]
    end

    Drawer --> VisitStruct
    Drawer --> VisitArray
    Drawer --> VisitEnum
    Drawer --> VisitBitfield
```

**Key Rendering Logic:**
- **`drawOffsetColumns`**: Renders the start and end addresses of a pattern, including bit-level offsets for bitfields `[plugins/ui/source/ui/pattern_drawer.cpp:127-149]()`.
- **`highlightWhenSelected`**: Colors the background if the pattern corresponds to the current Hex Editor selection region `[plugins/ui/source/ui/pattern_drawer.cpp:71-97]()`.
- **`drawValueColumn`**: Uses `pl::gen::fmt::createFormatters` to generate human-readable strings for pattern values `[plugins/ui/include/ui/pattern_drawer.hpp:23]`, `[plugins/ui/include/ui/pattern_drawer.hpp:83]()`.
- **`drawSizeColumn`**: Handles complex size strings (e.g., "1 byte, 4 bits") for bitfield members `[plugins/ui/source/ui/pattern_drawer.cpp:151-181]()`.

Sources: `[plugins/ui/source/ui/pattern_drawer.cpp:45-181]()`, `[plugins/ui/include/ui/pattern_drawer.hpp:20-74]()`

---

## Runtime State and Lifecycle

### Execution Events
The runtime lifecycle is managed via the global event system.

1. **`EventPatternEvaluating`**: Fired before evaluation. Triggers clearing of virtual files and resetting drawers `[plugins/builtin/source/content/views/view_pattern_data.cpp:44-50]()`.
2. **`EventPatternExecuted`**: Fired after successful evaluation. Rebuilds the pattern drawer tree for each section found in `ContentRegistry::PatternLanguage::getRuntime().getSections()` `[plugins/builtin/source/content/views/view_pattern_data.cpp:64-96]()`.
3. **`EventFileEncodingChanged`**: Clears format caches and resets pattern drawers on character encoding updates `[plugins/builtin/source/content/views/view_pattern_data.cpp:52-62]()`.

### Sections and Virtual Files
The runtime supports multiple output sections beyond the "Main" section. Evaluation can populate these sections, and each is rendered by a dedicated `PatternDrawer` `[plugins/builtin/source/content/views/view_pattern_data.cpp:90-96]()`.

Virtual files created by patterns (via `add_virtual_file`) are stored in `m_virtualFiles` and can be opened as new `MemoryProvider` instances via the context menu `[plugins/builtin/source/content/views/view_pattern_data.cpp:102-105]`, `[plugins/builtin/source/content/views/view_pattern_data.cpp:118-120]()`.

Sources: `[plugins/builtin/source/content/views/view_pattern_data.cpp:44-121]()`, `[plugins/builtin/include/content/views/view_pattern_data.hpp:10-39]()`

---

## Thread Safety and Synchronization

The runtime is designed to handle concurrent access from the UI thread (for rendering) and background tasks (for evaluation and parsing).

- **`m_possiblePatternFilesMutex`**: Protects the list of patterns suggested based on file magic matching `[plugins/builtin/include/content/views/view_pattern_editor.hpp:100]()`.
- **`m_logMutex`**: Synchronizes console logging from the evaluator `[plugins/builtin/include/content/views/view_pattern_editor.hpp:145]()`.
- **Atomic Counters**: `m_runningEvaluators`, `m_runningParsers`, and `m_runningHighlighters` allow the UI to track background activity and wait for completion `[plugins/builtin/include/content/views/view_pattern_editor.hpp:110-112]()`.
- **Interrupt Mechanism**: `m_interrupt` allows the UI to cancel long-running evaluations safely `[plugins/builtin/include/content/views/view_pattern_editor.hpp:58-60]()`.

Sources: `[plugins/builtin/include/content/views/view_pattern_editor.hpp:58-60]`, `[plugins/builtin/include/content/views/view_pattern_editor.hpp:100-146]()`

---

# Page: Pattern Data View & Drawer

# Pattern Data View & Drawer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/data_inspector.hpp](lib/libimhex/include/hex/api/content_registry/data_inspector.hpp)
- [lib/libimhex/include/hex/helpers/utils.hpp](lib/libimhex/include/hex/helpers/utils.hpp)
- [lib/libimhex/source/helpers/utils.cpp](lib/libimhex/source/helpers/utils.cpp)
- [main/updater/source/main.cpp](main/updater/source/main.cpp)
- [plugins/builtin/include/content/views/view_data_inspector.hpp](plugins/builtin/include/content/views/view_data_inspector.hpp)
- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/data_inspector.cpp](plugins/builtin/source/content/data_inspector.cpp)
- [plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp](plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp)
- [plugins/builtin/source/content/views/view_data_inspector.cpp](plugins/builtin/source/content/views/view_data_inspector.cpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)
- [plugins/ui/source/ui/pattern_value_editor.cpp](plugins/ui/source/ui/pattern_value_editor.cpp)
- [tests/helpers/source/utils.cpp](tests/helpers/source/utils.cpp)

</details>



This document describes the Pattern Data View and Pattern Drawer system, which is responsible for rendering the hierarchical pattern tree produced by the Pattern Language Runtime and enabling user interaction with pattern data. This view displays evaluated patterns, allows in-place editing of values, supports custom visualizations, and manages virtual files created during pattern execution.

**Related Pages:**
- For information about writing pattern code, see [Pattern Editor View](3.1)
- For information about pattern compilation and evaluation, see [Pattern Language Runtime](3.2)
- For the hex editor integration, see [Hex Editor View](4.2)

## Purpose and Scope

The Pattern Data View (`hex::plugin::builtin::ViewPatternData`) is the display component for pattern evaluation results. After the Pattern Language Runtime evaluates pattern code, this view receives the resulting pattern tree and renders it using the `hex::ui::PatternDrawer` visitor pattern implementation. The system provides:

- Hierarchical tree display of nested patterns (structs, unions, arrays)
- Multiple rendering columns (offset, size, type, value, comments)
- In-place value editing for writable providers
- Custom visualizers for specialized pattern display
- Pattern filtering and sorting capabilities
- Virtual file system display
- Simplified editor interface for patterns marked with special attributes

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:20-20](), [plugins/ui/source/ui/pattern_drawer.cpp:41-50](), [plugins/builtin/include/content/views/view_pattern_data.hpp:16-16]()

---

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Pattern Language System"
        PLRuntime["pl::PatternLanguage"]
        Patterns["pl::ptrn::Pattern"]
    end
    
    subgraph "View Layer"
        ViewPatternData["hex::plugin::builtin::ViewPatternData"]
        TabBar["ImGui Tab Bar"]
    end
    
    subgraph "Rendering Layer"
        PatternDrawer["hex::ui::PatternDrawer"]
        PatternTable["ImGui Table"]
        TreeNodes["TreeNode Rendering"]
    end
    
    subgraph "Editing Layer"
        PatternValueEditor["hex::ui::PatternValueEditor"]
        VisualizerDrawer["hex::ui::VisualizerDrawer"]
    end
    
    subgraph "Event System"
        EventPatternExecuted["hex::EventPatternExecuted"]
        EventPatternEvaluating["hex::EventPatternEvaluating"]
    end
    
    PLRuntime -->|produces| Patterns
    EventPatternExecuted -->|notifies| ViewPatternData
    EventPatternEvaluating -->|notifies| ViewPatternData
    
    ViewPatternData -->|creates| PatternDrawer
    ViewPatternData -->|manages| TabBar
    
    PatternDrawer -->|visits| Patterns
    PatternDrawer -->|draws in| PatternTable
    PatternDrawer -->|creates| TreeNodes
    PatternDrawer -->|uses| PatternValueEditor
    PatternDrawer -->|uses| VisualizerDrawer
    
    PatternTable -->|selection callback| HexEditor["hex::ImHexApi::HexEditor"]
    PatternValueEditor -->|writes to| Provider["hex::prv::Provider"]
```

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:20-96](), [plugins/ui/source/ui/pattern_drawer.cpp:19-26]()

### Class Relationships (Code Entity Bridge)

```mermaid
graph TB
    ViewWindow["View::Window"]
    ViewPatternData["hex::plugin::builtin::ViewPatternData"]
    PatternDrawer["hex::ui::PatternDrawer"]
    PatternVisitor["pl::PatternVisitor"]
    
    ViewWindow -->|inherits| ViewPatternData
    PatternVisitor -->|inherits| PatternDrawer
    
    ViewPatternData -->|"owns<br/>PerProvider&lt;map&lt;u64, unique_ptr&gt;&gt;<br/>m_patternDrawer"| PatternDrawer
    ViewPatternData -->|owns| PatternValueEditor["hex::ui::PatternValueEditor"]
    ViewPatternData -->|"owns<br/>PerProvider&lt;vector&gt;<br/>m_virtualFiles"| VirtualFiles["hex::plugin::builtin::VirtualFile"]
    
    PatternDrawer -->|uses| VisualizerDrawer["hex::ui::VisualizerDrawer"]
    PatternDrawer -->|uses| PatternValueEditor
    PatternDrawer -->|"visits<br/>(via accept)"| PatternObjects["pl::ptrn::Pattern*"]
    
    PatternDrawer -->|"stores<br/>map&lt;Pattern*, u64&gt;"| DisplayEnd["m_displayEnd"]
    PatternDrawer -->|"stores<br/>vector&lt;shared_ptr&gt;"| SortedPatterns["m_sortedPatterns"]
    PatternDrawer -->|"stores<br/>optional&lt;Filter&gt;"| FilterState["m_filter"]
```

Sources: [plugins/builtin/include/content/views/view_pattern_data.hpp:16-40](), [plugins/ui/include/ui/pattern_drawer.hpp:19-154]()

---

## ViewPatternData Component

### Initialization and Event Handling

The `ViewPatternData` class manages the overall pattern display view and coordinates between the Pattern Language Runtime and the rendering layer.

**Key initialization steps:**

```mermaid
sequenceDiagram
    participant Constructor as ViewPatternData::ViewPatternData
    participant Settings as hex::ContentRegistry::Settings
    participant Events as hex::Event System
    participant Drawers as hex::ui::PatternDrawer
    
    Constructor->>Settings: onChange("pattern_tree_style")
    Constructor->>Settings: onChange("pattern_data_row_bg")
    Constructor->>Settings: onChange("pattern_data_max_filter_items")
    
    Constructor->>Events: EventPatternEvaluating::subscribe
    Constructor->>Events: EventPatternExecuted::subscribe
    Constructor->>Events: RequestJumpToPattern::subscribe
    Constructor->>Events: RequestAddVirtualFile::subscribe
    
    Note over Constructor,Drawers: Settings changes propagate to all drawers
    Settings-->>Drawers: Update tree style
    Settings-->>Drawers: Update row coloring
    Settings-->>Drawers: Update max filter items
```

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:20-96]()

### Pattern Drawer Management

`ViewPatternData` maintains a per-provider map of pattern drawers, indexed by section ID [plugins/builtin/include/content/views/view_pattern_data.hpp:34-34]():

| Section ID | Description |
|-----------|-------------|
| `0` | Main section (default patterns) |
| `id > 0` | Custom sections created via `std::core::set_pattern_section()` |

When `EventPatternExecuted` fires, the view resets all drawers and recreates them based on the runtime sections [plugins/builtin/source/content/views/view_pattern_data.cpp:51-83]().

```mermaid
flowchart TD
    EventFired["EventPatternExecuted Fired"]
    ResetDrawers["Reset All Drawers<br/>drawer->reset()"]
    CreateMain["Create Main Drawer<br/>(*m_patternDrawer)[0]"]
    GetSections["Get Custom Sections<br/>runtime.getSections()"]
    CreateCustom["For Each Section<br/>Create Drawer<br/>(*m_patternDrawer)[id]"]
    SetCallbacks["Set Selection Callback<br/>setSelectionCallback()"]
    SetHover["Set Hover Callback<br/>setHoverCallback()"]
    ApplySettings["Apply Current Settings<br/>tree style, row coloring"]
    
    EventFired --> ResetDrawers
    ResetDrawers --> CreateMain
    CreateMain --> SetCallbacks
    SetCallbacks --> SetHover
    SetHover --> ApplySettings
    ApplySettings --> GetSections
    GetSections --> CreateCustom
```

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:44-83]()

### Tab Bar Structure

The view renders multiple tabs using ImGui's tab bar system. This includes the main pattern sections, a simplified editor for patterns with the `hex::editor_export` attribute, and a virtual files tab if files were created during execution [plugins/builtin/source/content/views/view_pattern_data.cpp:209-377]().

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:209-377]()

---

## PatternDrawer Implementation

### Visitor Pattern Architecture

`PatternDrawer` extends `pl::PatternVisitor` [plugins/ui/include/ui/pattern_drawer.hpp:19-19]() and implements the visitor pattern to render different pattern types. Each pattern type has a corresponding `visit()` method defined in [plugins/ui/include/ui/pattern_drawer.hpp:53-72]().

```mermaid
graph TB
    PatternVisitor["pl::PatternVisitor"]
    PatternDrawer["hex::ui::PatternDrawer"]
    
    subgraph "Pattern Types - Visit Methods"
        VisitUnsigned["visit(PatternUnsigned&)"]
        VisitSigned["visit(PatternSigned&)"]
        VisitFloat["visit(PatternFloat&)"]
        VisitBoolean["visit(PatternBoolean&)"]
        VisitCharacter["visit(PatternCharacter&)"]
        VisitString["visit(PatternString&)"]
        VisitEnum["visit(PatternEnum&)"]
        VisitStruct["visit(PatternStruct&)"]
        VisitUnion["visit(PatternUnion&)"]
        VisitBitfield["visit(PatternBitfield&)"]
        VisitArrayStatic["visit(PatternArrayStatic&)"]
        VisitArrayDynamic["visit(PatternArrayDynamic&)"]
        VisitPointer["visit(PatternPointer&)"]
    end
    
    PatternVisitor -->|inherits| PatternDrawer
    PatternDrawer --> VisitUnsigned
    PatternDrawer --> VisitSigned
    PatternDrawer --> VisitFloat
    PatternDrawer --> VisitBoolean
    PatternDrawer --> VisitCharacter
    PatternDrawer --> VisitString
    PatternDrawer --> VisitEnum
    PatternDrawer --> VisitStruct
    PatternDrawer --> VisitUnion
    PatternDrawer --> VisitBitfield
    PatternDrawer --> VisitArrayStatic
    PatternDrawer --> VisitArrayDynamic
    PatternDrawer --> VisitPointer
```

Sources: [plugins/ui/include/ui/pattern_drawer.hpp:19-73](), [plugins/ui/source/ui/pattern_drawer.cpp:626-1095]()

### Table Column Structure

Patterns are rendered in an ImGui table with columns for favorites, name, color, offsets, size, type, value, and comments [plugins/ui/source/ui/pattern_drawer.cpp:374-419]().

| Column Index | Name | Content |
|-------------|------|---------|
| 0 | Favorite | Star icon for favoriting patterns |
| 1 | Name | Tree node with pattern name/hierarchy |
| 2 | Color | Pattern highlight color |
| 3 | Start Offset | Beginning address (hex format: `0x{08X}`) |
| 4 | End Offset | Ending address (hex format: `0x{08X}`) |
| 5 | Size | Byte/bit count |
| 6 | Type | Pattern type name |
| 7 | Value | Pattern value or visualizer button |
| 8 | Comment | Pattern comment text |

Sources: [plugins/ui/source/ui/pattern_drawer.cpp:100-200](), [plugins/ui/source/ui/pattern_drawer.cpp:374-419]()

### Drawing Flow

The drawer iterates through the pattern tree, calling `accept(*this)` on each pattern to trigger the visitor logic [plugins/ui/source/ui/pattern_drawer.cpp:241-241]().

```mermaid
sequenceDiagram
    participant Caller as PatternDrawer::draw
    participant PatternDrawer as hex::ui::PatternDrawer
    participant Table as ImGui Table
    participant TreeNode as Tree Nodes
    participant ValueEditor as hex::ui::PatternValueEditor
    
    Caller->>PatternDrawer: draw(patterns, runtime, height)
    
    PatternDrawer->>PatternDrawer: beginPatternTable()
    PatternDrawer->>Table: ImGui::BeginTable("##Patterns", 9)
    
    loop For each pattern
        PatternDrawer->>PatternDrawer: draw(pattern)
        PatternDrawer->>pattern: pattern.accept(*this)
        
        alt Composite Pattern (struct/union/array)
            PatternDrawer->>TreeNode: createTreeNode()
            TreeNode-->>PatternDrawer: isOpen
            
            alt Tree is open
                loop For each child
                    PatternDrawer->>PatternDrawer: draw(child)
                end
                PatternDrawer->>TreeNode: closeTreeNode()
            end
        else Leaf Pattern (primitive)
            PatternDrawer->>PatternDrawer: createDefaultEntry()
            PatternDrawer->>PatternDrawer: drawValueColumn()
            
            alt Pattern is being edited
                PatternDrawer->>ValueEditor: m_valueEditor.visit(pattern)
            else Normal display
                PatternDrawer->>Table: ImGui::TextFormatted(value)
            end
        end
    end
    
    PatternDrawer->>Table: ImGui::EndTable()
```

Sources: [plugins/ui/source/ui/pattern_drawer.cpp:165-253]()

---

## Interactive Features

### Selection and Highlighting

When a pattern is clicked, the drawer triggers selection callbacks which typically update the hex editor selection and jump the pattern editor to the corresponding line [plugins/builtin/source/content/views/view_pattern_data.cpp:59-62](). The drawer uses `highlightWhenSelected` to provide visual feedback in the UI when a pattern region matches the hex editor selection [plugins/ui/source/ui/pattern_drawer.cpp:51-98]().

Sources: [plugins/ui/source/ui/pattern_drawer.cpp:51-98](), [plugins/ui/source/ui/pattern_drawer.cpp:553-600](), [plugins/builtin/source/content/views/view_pattern_data.cpp:59-69]()

### Value Editing

Double-clicking a pattern enables in-place editing using the `hex::ui::PatternValueEditor` [plugins/ui/include/ui/pattern_drawer.hpp:23-26](). This component handles various primitive types and enums, allowing users to modify data directly within the pattern tree [plugins/ui/source/ui/pattern_drawer.cpp:420-466]().

Sources: [plugins/ui/source/ui/pattern_drawer.cpp:336-343](), [plugins/ui/source/ui/pattern_drawer.cpp:420-466]()

### Custom Visualizers

Patterns can register custom visualizers via the `ContentRegistry` [plugins/builtin/source/content/pl_visualizers.cpp:10-17](). These are rendered using the `hex::ui::VisualizerDrawer` when the user interacts with the visualizer button in the value column.

Sources: [plugins/builtin/source/content/pl_visualizers.cpp:1-17](), [plugins/ui/source/ui/pattern_drawer.cpp:420-466]()

---

## Filtering and Sorting

### Pattern Filtering

`PatternDrawer` supports path-based filtering and value comparisons. The filter logic is implemented in `updateFilter()`, which parses filter strings to allow searching by pattern name, type, or specific values [plugins/ui/include/ui/pattern_drawer.hpp:101-113]().

Sources: [plugins/ui/source/ui/pattern_drawer.cpp:203-334](), [plugins/ui/include/ui/pattern_drawer.hpp:101-113]()

### Virtual Files

Evaluation can produce virtual files, which are managed by `ViewPatternData` as a `PerProvider` list of `VirtualFile` objects [plugins/builtin/include/content/views/view_pattern_data.hpp:37-37](). These files represent data extracted or transformed during pattern execution and can be loaded into new memory providers for further analysis [plugins/builtin/source/content/views/view_pattern_data.cpp:104-106]().

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:89-91](), [plugins/builtin/source/content/views/view_pattern_data.cpp:104-179]()

---

# Page: Pattern Visualizers

# Pattern Visualizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/FindCapstone.cmake](cmake/modules/FindCapstone.cmake)
- [cmake/modules/FindGLFW.cmake](cmake/modules/FindGLFW.cmake)
- [cmake/modules/FindYara.cmake](cmake/modules/FindYara.cmake)
- [lib/libimhex/include/hex/api/content_registry/settings.hpp](lib/libimhex/include/hex/api/content_registry/settings.hpp)
- [lib/libimhex/include/hex/helpers/opengl.hpp](lib/libimhex/include/hex/helpers/opengl.hpp)
- [lib/libimhex/source/helpers/opengl.cpp](lib/libimhex/source/helpers/opengl.cpp)
- [main/gui/include/window.hpp](main/gui/include/window.hpp)
- [plugins/builtin/include/content/views/view_achievements.hpp](plugins/builtin/include/content/views/view_achievements.hpp)
- [plugins/builtin/romfs/assets/common/color_names.json](plugins/builtin/romfs/assets/common/color_names.json)
- [plugins/builtin/source/content/data_visualizers.cpp](plugins/builtin/source/content/data_visualizers.cpp)
- [plugins/builtin/source/content/pl_visualizers.cpp](plugins/builtin/source/content/pl_visualizers.cpp)
- [plugins/builtin/source/content/pl_visualizers/chunk_entropy.cpp](plugins/builtin/source/content/pl_visualizers/chunk_entropy.cpp)
- [plugins/builtin/source/content/pl_visualizers/hex_viewer.cpp](plugins/builtin/source/content/pl_visualizers/hex_viewer.cpp)
- [plugins/builtin/source/content/tools/color_picker.cpp](plugins/builtin/source/content/tools/color_picker.cpp)
- [plugins/builtin/source/content/tools/ieee_decoder.cpp](plugins/builtin/source/content/tools/ieee_decoder.cpp)
- [plugins/builtin/source/content/views/view_achievements.cpp](plugins/builtin/source/content/views/view_achievements.cpp)
- [plugins/ui/include/ui/visualizer_drawer.hpp](plugins/ui/include/ui/visualizer_drawer.hpp)
- [plugins/ui/source/ui/visualizer_drawer.cpp](plugins/ui/source/ui/visualizer_drawer.cpp)
- [plugins/visualizers/CMakeLists.txt](plugins/visualizers/CMakeLists.txt)
- [plugins/visualizers/romfs/lang/en_US.json](plugins/visualizers/romfs/lang/en_US.json)
- [plugins/visualizers/source/content/pl_visualizers.cpp](plugins/visualizers/source/content/pl_visualizers.cpp)
- [plugins/visualizers/source/content/pl_visualizers/3d_model.cpp](plugins/visualizers/source/content/pl_visualizers/3d_model.cpp)
- [plugins/visualizers/source/content/pl_visualizers/digital_signal.cpp](plugins/visualizers/source/content/pl_visualizers/digital_signal.cpp)
- [plugins/visualizers/source/content/pl_visualizers/image.cpp](plugins/visualizers/source/content/pl_visualizers/image.cpp)
- [plugins/visualizers/source/content/pl_visualizers/table.cpp](plugins/visualizers/source/content/pl_visualizers/table.cpp)
- [plugins/visualizers/source/content/pl_visualizers/timestamp.cpp](plugins/visualizers/source/content/pl_visualizers/timestamp.cpp)

</details>



The pattern visualizer subsystem extends ImHex's Pattern Language by allowing patterns and data blocks to be rendered using custom graphical, textual, or interactive representations [plugins/builtin/source/content/pl_visualizers.cpp:1-15](). This system connects structured binary data evaluated at runtime with immediate-mode graphical components, textures, and 3D viewports [plugins/visualizers/source/content/pl_visualizers/3d_model.cpp:1-100]().

---

## 1. Builtin Pattern Visualizers

ImHex registers core pattern visualizers via the `ContentRegistry::PatternLanguage` API during plugin initialization [plugins/builtin/source/content/pl_visualizers.cpp:10-15](). These include standard views such as the hexadecimal data viewer and chunk-based entropy calculators [plugins/builtin/source/content/pl_visualizers.cpp:13-14]().

The registration maps visualizer string identifiers (such as `"hex_viewer"` and `"chunk_entropy"`) to C++ drawing functions that accept pattern references, reset flags, and evaluated token arguments [plugins/builtin/source/content/pl_visualizers.cpp:7-15](). Parameter validation is enforced using `pl::api::FunctionParameterCount` rules [plugins/builtin/source/content/pl_visualizers.cpp:11-15]().

```mermaid
graph TD
    A["registerPatternLanguageVisualizers"] --> B["ContentRegistry::PatternLanguage::addVisualizer"]
    B --> C["hex_viewer -> drawHexVisualizer"]
    B --> D["chunk_entropy -> drawChunkBasedEntropyVisualizer"]
    C --> E["pl::ptrn::Pattern"]
    D --> E
```
Sources: `plugins/builtin/source/content/pl_visualizers.cpp:1-17`

---

## 2. Visualizers Plugin & Specialized Renderers

The dedicated visualizers plugin (`plugins/visualizers`) provides complex format visualizers, including 3D models, images, digital signals, data tables, and timestamps.

### 3D Model Visualizer
The 3D model visualizer (`3d_model.cpp`) parses structured vertex, normal, color, and index arrays from a pattern tree and renders them using OpenGL [plugins/visualizers/source/content/pl_visualizers/3d_model.cpp:35-65](). It manages vertex buffer objects via `gl::Buffer` and applies transformations using custom linear algebra helpers [plugins/visualizers/source/content/pl_visualizers/3d_model.cpp:52-65](). Bounding box calculations normalize mesh scaling inside the viewport [plugins/visualizers/source/content/pl_visualizers/3d_model.cpp:134-161]().

### Image & Bitmap Visualizers
Image visualizers (`image.cpp`) interpret pattern data streams as 2D textures or indexed color bitmaps [plugins/visualizers/source/content/pl_visualizers/image.cpp:14-75](). `drawImageVisualizer` builds an `ImGuiExt::Texture` directly from raw image bytes with nearest-neighbor filtering [plugins/visualizers/source/content/pl_visualizers/image.cpp:14-25](). `drawBitmapVisualizer` processes explicit width, height, and optional color tables (`getTexture` and `getIndices`) to map raw indices to RGB pixel arrays [plugins/visualizers/source/content/pl_visualizers/image.cpp:38-95]().

```mermaid
graph TD
    A["drawImageVisualizer"] --> B["arguments[0].toPattern"]
    B --> C["ImGuiExt::Texture::fromImage"]
    D["drawBitmapVisualizer"] --> E["getIndices"]
    E --> F["getTexture"]
    F --> G["ImGuiExt::Texture::fromBitmap"]
```
Sources: `plugins/visualizers/source/content/pl_visualizers/image.cpp:1-129`, `plugins/visualizers/source/content/pl_visualizers/3d_model.cpp:35-100`

---

## 3. Visualizer Drawer Component

Visualizers are typically presented to the user within specialized interface panels known as visualizer drawers [plugins/ui/include/ui/visualizer_drawer.hpp:1-15](). The visualizer drawer coordinates the lifecycle of active visualizers, handles layout scaling, manages UI focus, and dispatches frame-update calls to the respective visualizer rendering handlers [plugins/ui/source/ui/visualizer_drawer.cpp:1-47]().

Sources: `plugins/ui/include/ui/visualizer_drawer.hpp:1-30`, `plugins/ui/source/ui/visualizer_drawer.cpp:1-100`

---

## 4. OpenGL Helper Subsystem & Rendering Math

To support complex graphical visualizers (such as the 3D model viewer), ImHex provides a lightweight OpenGL abstraction layer within `hex::gl` [lib/libimhex/include/hex/helpers/opengl.hpp:18-38]().

### Key Classes and Functions
- `gl::Vector<T, Size>`: A fixed-size math vector implementation supporting dot products, cross products, normalization, and arithmetic operators [lib/libimhex/include/hex/helpers/opengl.hpp:40-161]().
- `gl::Matrix<T, Rows, Columns>`: A matrix type used for transformation pipelines [lib/libimhex/include/hex/helpers/opengl.hpp:163-231]().
- `gl::Shader`: Compiles vertex and fragment shaders, manages program binding, and uploads uniform variables [lib/libimhex/source/helpers/opengl.cpp:68-156]().
- `gl::Buffer<T>`: Encapsulates OpenGL buffer object creation, binding, and data uploading (`glBufferData`) for vertices and indices [lib/libimhex/source/helpers/opengl.cpp:174-214]().
- `GetOrthographicMatrix` / `GetPerspectiveMatrix`: Functions generating projection matrices for rendering viewports [lib/libimhex/source/helpers/opengl.cpp:18-66]().

Sources: `lib/libimhex/include/hex/helpers/opengl.hpp:1-231`, `lib/libimhex/source/helpers/opengl.cpp:1-214`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/shortcut_manager.hpp](lib/libimhex/include/hex/api/shortcut_manager.hpp)
- [lib/libimhex/include/hex/ui/view.hpp](lib/libimhex/include/hex/ui/view.hpp)
- [lib/libimhex/source/api/shortcut_manager.cpp](lib/libimhex/source/api/shortcut_manager.cpp)
- [lib/libimhex/source/ui/view.cpp](lib/libimhex/source/ui/view.cpp)
- [plugins/builtin/source/content/views.cpp](plugins/builtin/source/content/views.cpp)
- [plugins/builtin/source/content/window_decoration.cpp](plugins/builtin/source/content/window_decoration.cpp)

</details>



This page serves as a parent overview for the ImHex user interface architecture, detailing how the UI system is structured, initialized, and rendered using Dear ImGui and GLFW [plugins/builtin/source/content/window_decoration.cpp:17-27](). ImHex organizes its interface into dockable panels via the `hex::View` class [lib/libimhex/include/hex/ui/view.hpp:20](), window decorations, and a content registry system [plugins/builtin/source/content/views.cpp:26-47](). 

For detailed deep-dives into specific components, refer to the child pages listed below:
- **Main Window & Decoration**: [Main Window & Decoration](#4.1)
- **Hex Editor View**: [Hex Editor View](#4.2)
- **Data Inspector View**: [Data Inspector View](#4.3)
- **Welcome Screen**: [Welcome Screen](#4.4)
- **Settings View**: [Settings View](#4.5)
- **About Dialog & Content Store**: [About Dialog & Content Store](#4.6)
- **Data Processor View**: [Data Processor View](#4.7)
- **Analysis & Information Views**: [Analysis & Information Views](#4.8)
- **Find, Bookmarks & Tools**: [Find, Bookmarks & Tools](#4.9)
- **Text Editor Widget**: [Text Editor Widget](#4.10)
- **Tutorials & Achievements**: [Tutorials & Achievements](#4.11)

## UI Architecture Overview

The ImHex user interface is built on top of Dear ImGui with GLFW as the windowing backend [plugins/builtin/source/content/window_decoration.cpp:17-27](). The UI consists of a main window containing an `ImHexMainDock` dockspace that hosts dockable views (`hex::View`), while window decorations like menu bars, toolbars, sidebars, and footers are handled via rendering callbacks [plugins/builtin/source/content/window_decoration.cpp:150-157](). The `ContentRegistry::Views` class serves as the central hub for registering UI views [plugins/builtin/source/content/views.cpp:26-47]().

```mermaid
graph TD
    subgraph "Window System"
        Window["hex::View"]
        GLFW["GLFW Backend"]
        ImGui["ImGui Context"]
    end

    subgraph "Window Decoration - plugin::builtin"
        TitleBar["drawTitleBarBackDrop"]
        MenuBar["createNestedMenu"]
        Sidebar["SidebarState"]
        Footer["drawFooter"]
        DockSpace["ImHexMainDock"]
    end

    subgraph "View System"
        ViewRegistry["ContentRegistry::Views"]
        ViewInstances["View classes"]
    end

    subgraph "Supporting Systems"
        ShortcutManager["hex::ShortcutManager"]
        SettingsRegistry["ContentRegistry::Settings"]
    end

    Window --> GLFW
    Window --> ImGui
    
    DockSpace --> ViewRegistry
    ViewRegistry --> ViewInstances
    
    MenuBar --> ShortcutManager
    
    ViewInstances --> SettingsRegistry
```

Sources:
- [lib/libimhex/include/hex/ui/view.hpp:20-29]()
- [lib/libimhex/source/ui/view.cpp:107-119]()
- [plugins/builtin/source/content/window_decoration.cpp:54-157]()
- [plugins/builtin/source/content/views.cpp:26-47]()

## View System Hierarchy

ImHex organizes functionality in dockable views derived from the `hex::View` base class [lib/libimhex/include/hex/ui/view.hpp:20](). Views are registered via `ContentRegistry::Views::add<T>()` [plugins/builtin/source/content/views.cpp:26-47]() and their open/closed states are tracked and persisted through the `LayoutManager` [plugins/builtin/source/content/views.cpp:49-66]().

```mermaid
classDiagram
    class View {
        <<Abstract>>
        #UnlocalizedString m_unlocalizedViewName
        #bool m_windowOpen
        #bool m_focused
        +getName() std::string
        +shouldProcess() bool
        +shouldDraw() bool
        +draw(ImGuiWindowFlags extraFlags)*
        +drawContent()*
        +onOpen()
        +onClose()
    }
    class Window {
        #ImGuiWindow* m_focusedSubWindow
        +drawHelpText()*
        +allowScroll() bool
    }
    class Special {
        +draw(ImGuiWindowFlags extraFlags)
    }
    class Floating {
        +shouldStoreWindowState() bool
    }
    class Scrolling {
        +allowScroll() bool
    }
    class Modal {
        +draw(ImGuiWindowFlags extraFlags)
    }

    View <|-- Window
    View <|-- Special
    View <|-- Modal
    Window <|-- Floating
    Window <|-- Scrolling
```

### View Types and Subclasses
- **`View::Window`**: The standard dockable window container implementing focus restoration (`handleFocusRestoration`) [lib/libimhex/include/hex/ui/view.hpp:148-169]().
- **`View::Scrolling`**: A specialized window subclass providing automated scrolling bounds [lib/libimhex/include/hex/ui/view.hpp:197-205]().
- **`View::Floating`**: Non-dockable floating windows that do not persist their state (`shouldStoreWindowState` returns `false`) [lib/libimhex/include/hex/ui/view.hpp:184-192]().
- **`View::Modal`**: Blocking modal dialogs rendered on top of the main dockspace [lib/libimhex/include/hex/ui/view.hpp:130]().
- **`View::Special`**: Views that bypass default window wrappers to render custom UI containers [lib/libimhex/include/hex/ui/view.hpp:175-180]().

Sources:
- [lib/libimhex/include/hex/ui/view.hpp:20-205]()
- [lib/libimhex/source/ui/view.cpp:19-190]()
- [plugins/builtin/source/content/views.cpp:26-66]()

## Shortcut Management

Keyboard interactions across views and global scopes are managed by `hex::ShortcutManager` [lib/libimhex/include/hex/api/shortcut_manager.hpp:86](). Shortcuts support combination modifiers such as `CTRL`, `ALT`, `SHIFT`, `SUPER`, and `CurrentView` [lib/libimhex/include/hex/api/shortcut_manager.hpp:40-48](). View-specific shortcuts are evaluated against the active view using `ShortcutManager::addShortcut` [lib/libimhex/include/hex/api/shortcut_manager.hpp:115-116](), while global shortcuts are processed via `ShortcutManager::addGlobalShortcut` [lib/libimhex/include/hex/api/shortcut_manager.hpp:104-105]().

Sources:
- [lib/libimhex/include/hex/api/shortcut_manager.hpp:40-116]()
- [lib/libimhex/source/api/shortcut_manager.cpp:25-82]()

## Summary of UI Views & Child Pages

| Section | Child Page Title | Key Components & Classes |
| ------- | ---------------- | ------------------------ |
| **4.1** | [Main Window & Decoration](#4.1) | `window_decoration.cpp`, `createNestedMenu`, `drawFooter`, title bar backdrop, native menu integration. |
| **4.2** | [Hex Editor View](#4.2) | `ViewHexEditor`, `ui::HexEditor`, data rendering, highlighting, minimap, popup find/goto/fill. |
| **4.3** | [Data Inspector View](#4.3) | `ViewDataInspector`, binary interpretation, type handlers, custom encodings, Pattern Language integration. |
| **4.4** | [Welcome Screen](#4.4) | Startup splash screen, recent files manager, crash recovery, auto-backup initialization tasks. |
| **4.5** | [Settings View](#4.5) | `ViewSettings`, settings widgets (`ScalingWidget`), persistence via `settings.json`, theme manager. |
| **4.6** | [About Dialog & Content Store](#4.6) | `ViewAbout` modal, `ViewStore` content store backed by GitHub and tips APIs. |
| **4.7** | [Data Processor View](#4.7) | `ViewDataProcessor`, node-based visual data flow, pull-based execution model, custom node types. |
| **4.8** | [Analysis & Information Views](#4.8) | `ViewInformation`, entropy, byte distribution, digram diagrams, libmagic file ID, YARA rule scanner. |
| **4.9** | [Find, Bookmarks & Tools](#4.9) | `ViewFind` search engine, `ViewBookmarks` annotation system, patches view, tools panel (demangler, color picker). |
| **4.10** | [Text Editor Widget](#4.10) | Plugins/ui text editor component, syntax highlighting, UTF-8 support, code folding, line comments. |
| **4.11** | [Tutorials & Achievements](#4.11) | `TutorialManager` guided tours, achievement manager, `ViewAchievements`, logs view. |

Sources:
- [plugins/builtin/source/content/views.cpp:26-47]()
- [plugins/builtin/source/content/window_decoration.cpp:45-54]()

---

# Page: Main Window & Decoration

# Main Window & Decoration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/user_interface.hpp](lib/libimhex/include/hex/api/content_registry/user_interface.hpp)
- [lib/libimhex/include/hex/api/shortcut_manager.hpp](lib/libimhex/include/hex/api/shortcut_manager.hpp)
- [lib/libimhex/include/hex/helpers/menu_items.hpp](lib/libimhex/include/hex/helpers/menu_items.hpp)
- [lib/libimhex/include/hex/ui/banner.hpp](lib/libimhex/include/hex/ui/banner.hpp)
- [lib/libimhex/include/hex/ui/view.hpp](lib/libimhex/include/hex/ui/view.hpp)
- [lib/libimhex/source/api/shortcut_manager.cpp](lib/libimhex/source/api/shortcut_manager.cpp)
- [lib/libimhex/source/helpers/macos_menu.m](lib/libimhex/source/helpers/macos_menu.m)
- [lib/libimhex/source/ui/banner.cpp](lib/libimhex/source/ui/banner.cpp)
- [lib/libimhex/source/ui/view.cpp](lib/libimhex/source/ui/view.cpp)
- [plugins/builtin/include/content/popups/popup_docs_question.hpp](plugins/builtin/include/content/popups/popup_docs_question.hpp)
- [plugins/builtin/include/content/popups/popup_unsaved_changes.hpp](plugins/builtin/include/content/popups/popup_unsaved_changes.hpp)
- [plugins/builtin/source/content/window_decoration.cpp](plugins/builtin/source/content/window_decoration.cpp)
- [plugins/ui/include/banners/banner_button.hpp](plugins/ui/include/banners/banner_button.hpp)
- [plugins/ui/include/banners/banner_icon.hpp](plugins/ui/include/banners/banner_icon.hpp)
- [plugins/ui/source/ui/menu_items.cpp](plugins/ui/source/ui/menu_items.cpp)

</details>



## Purpose and Scope

This page documents ImHex's main window decoration system, which provides the custom-styled UI chrome including the title bar, menu bar, toolbar, sidebar, footer, notification banners, and popups. The decoration system integrates with the `ContentRegistry` to allow plugins to dynamically extend UI elements and handles platform-specific behavior (such as native macOS menu integration).

For information about the core application rendering loop, see [Application Lifecycle & Window System](#2.1). For details on how plugins register UI components, see [Content Registry](#2.5).

---

## Architecture Overview

The window decoration system consists of UI layout routines and widget managers that render custom window chrome using ImGui, backed by platform-specific window handles managed through GLFW. The rendering and layout logic resides in `plugins/builtin/source/content/window_decoration.cpp` [plugins/builtin/source/content/window_decoration.cpp:38-38](), while menu translation and platform abstractions are handled via `menu::` helpers and native Objective-C bridging on macOS [plugins/ui/source/ui/menu_items.cpp:27-172]().

### Code Entity Association
The following diagram maps high-level UI components to their primary implementation functions and registration APIs.

```mermaid
graph TB
    subgraph "UI_Component_Space"
        TitleBar["TitleBar"]
        MenuBar["MenuBar"]
        Toolbar["Toolbar"]
        Sidebar["Sidebar"]
        Footer["Footer"]
    end

    subgraph "Code_Entity_Space_(window_decoration.cpp)"
        drawTitleBar["drawTitleBar()"]
        drawMainMenu["drawMainMenu()"]
        drawToolbar["drawToolbar()"]
        drawSidebar["drawSidebar()"]
        drawFooter["drawFooter()"]
    end

    subgraph "API_Space_(ContentRegistry)"
        addTitleBarButton["UserInterface::addTitleBarButton()"]
        addMenuItem["UserInterface::addMenuItem()"]
        addToolbarItem["UserInterface::addToolbarItem()"]
        addSidebarItem["UserInterface::addSidebarItem()"]
        addFooterItem["UserInterface::addFooterItem()"]
    end

    TitleBar --- drawTitleBar
    MenuBar --- drawMainMenu
    Toolbar --- drawToolbar
    Sidebar --- drawSidebar
    Footer --- drawFooter

    drawTitleBar -.-> addTitleBarButton
    drawMainMenu -.-> addMenuItem
    drawToolbar -.-> addToolbarItem
    drawSidebar -.-> addSidebarItem
    drawFooter -.-> addFooterItem
```

**Sources:** [plugins/builtin/source/content/window_decoration.cpp:97-165](), [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:74-86]()

---

## Window Decoration Components

### Title Bar

The title bar provides custom window controls, a command palette/search trigger, and application branding.

**Key Features:**
- **Search Bar / Title Display**: Centered area that either presents a command palette search button (controlled by `s_showSearchBar`) or the application title string [plugins/builtin/source/content/window_decoration.cpp:46-49]().
- **Custom Buttons**: Right-aligned auxiliary buttons registered via `ContentRegistry::UserInterface::getTitlebarButtons()` [lib/libimhex/include/hex/api/content_registry/user_interface.hpp:56-61]().
- **Title Bar Backdrop**: A shadow circle backdrop rendered behind the title bar when `s_showTitlebarBackDrop` is enabled [plugins/builtin/source/content/window_decoration.cpp:52-52](), implemented in `drawTitleBarBackDrop()` [plugins/builtin/source/content/window_decoration.cpp:97-104]().

### Menu Bar

The menu bar parses registered items from `ContentRegistry::UserInterface::getMenuItems()` and builds nested menus recursively using `createNestedMenu()` [plugins/builtin/source/content/window_decoration.cpp:107-148]().

```mermaid
graph TD
    subgraph "Menu_Rendering_Flow"
        Begin["menu::beginMainMenuBar()"]
        CheckNative{"menu::isNativeMenuBarUsed()"}
        MacNative["macosBeginMainMenuBar()"]
        ImGuiMenu["ImGui::BeginMainMenuBar()"]
        NestedLoop["createNestedMenu()"]
        End["menu::endMainMenuBar()"]
    end

    Begin --> CheckNative
    CheckNative -- "Yes (macOS)" --> MacNative
    CheckNative -- "No" --> ImGuiMenu
    MacNative --> NestedLoop
    ImGuiMenu --> NestedLoop
    NestedLoop --> End
```

The menu system handles shortcut execution via `ShortcutManager::runShortcut()` and validates whether typing is active (`ImGui::GetIO().WantTextInput`) [plugins/builtin/source/content/window_decoration.cpp:123-135]().

**Sources:** [plugins/builtin/source/content/window_decoration.cpp:51-51](), [plugins/builtin/source/content/window_decoration.cpp:107-148](), [plugins/ui/source/ui/menu_items.cpp:27-72]()

### Sidebar

The sidebar manages vertical icon navigation panels that open inspector drawers or auxiliary tools.

- **State Management**: `SidebarState` tracks `openWindow`, `pinned`, and `panelWidth` [plugins/builtin/source/content/window_decoration.cpp:54-60]().
- **Pinned Width Calculation**: `getPinnedSidebarWidth()` enforces scaling bounds (minimum `180_scaled` up to available window width minus offset) [plugins/builtin/source/content/window_decoration.cpp:83-95]().

### Footer and Dockspace

The footer renders status information and status bar items along the bottom edge of the main application window [plugins/builtin/source/content/window_decoration.cpp:150-165](). It initializes the primary docking layout via `ImGui::DockSpace()` and registers the dockspace ID with `ImHexApi::System::impl::setMainDockSpaceId()` [plugins/builtin/source/content/window_decoration.cpp:155-157]().

### Banners and Popups

ImHex features modal and non-modal popup overlays as well as persistent notification banners.
- **Banners**: Managed via `BannerBase` and template classes like `BannerButton` and `BannerButtonProviderSpecific` which automatically attach actions and provider-specific visibility rules [plugins/ui/banners/banner_button.hpp:13-89]().
- **Popups**: Specialized dialogs such as `PopupDocsQuestion` (which runs asynchronous GitBook API queries using `TaskManager::createBackgroundTask`) and `PopupUnsavedChanges` handle complex user interactions [plugins/builtin/include/content/popups/popup_docs_question.hpp:15-84](), [plugins/builtin/include/content/popups/popup_unsaved_changes.hpp:18-32]().

**Sources:** [plugins/builtin/source/content/window_decoration.cpp:54-95](), [plugins/builtin/source/content/window_decoration.cpp:150-165](), [plugins/ui/banners/banner_button.hpp:13-89](), [plugins/builtin/include/content/popups/popup_docs_question.hpp:15-84]()

---

## Shortcut Management

The `ShortcutManager` maps key combinations to executable callbacks, supporting both global shortcuts and view-specific scoped shortcuts [lib/libimhex/include/hex/api/shortcut_manager.hpp:83-117]().

### Key and Shortcut Entities
```mermaid
classDiagram
    class Key {
        +u32 m_key
        +getKeyCode()
    }
    class Shortcut {
        +std::set~Key~ m_keys
        +toString()
        +matches()
        +isLocal()
        +toKeyEquivalent()
    }
    class ShortcutManager {
        +addGlobalShortcut()
        +addShortcut()
        +process()
        +runShortcut(Shortcut, View*)
    }
    Shortcut "1" *-- "many" Key : contains
    ShortcutManager ..> Shortcut : manages
```

**Key Execution Details:**
- **Modifiers**: Modifiers like `CTRL`, `ALT`, `SHIFT`, `SUPER`, and `CTRLCMD` can be combined with `Key` objects using the overloaded `+` operator [lib/libimhex/source/api/shortcut_manager.cpp:25-30]().
- **macOS String Formatting**: When `s_macOSMode` is enabled, `Shortcut::toString()` formats shortcuts using native symbols (`⌃`, `⌥`, `⇧`, `⌘`) [lib/libimhex/source/api/shortcut_manager.cpp:88-92]().
- **Local Scoping**: Shortcuts marked with `CurrentView` require the target view to be focused before dispatching [lib/libimhex/source/api/shortcut_manager.cpp:60-62]().

**Sources:** [lib/libimhex/include/hex/api/shortcut_manager.hpp:26-78](), [lib/libimhex/source/api/shortcut_manager.cpp:25-110]()

---

## Platform-Specific Behavior

### macOS Native Integration
On macOS, ImHex can bypass ImGui's internal menu rendering to use the native macOS system menu bar via Objective-C bindings [lib/libimhex/source/helpers/macos_menu.m:35-63]().
- **Menu Initialization & Clearing**: `macosMenuBarInit()` initializes the application main menu stack, while `macosClearMenu()` purges non-application menus during redraw cycles [lib/libimhex/source/helpers/macos_menu.m:35-50]().
- **Font & Glyph Mapping**: `macosRegisterFont()` loads custom icon font buffers into CoreText, allowing menu items to render icon glyphs via `imageFromIconFont()` [lib/libimhex/source/helpers/macos_menu.m:67-176]().

**Sources:** [lib/libimhex/source/helpers/macos_menu.m:35-210](), [plugins/ui/source/ui/menu_items.cpp:27-172]()

---

## View Lifecycle and Interaction

Views (`View` and `View::Window` classes) integrate with the window decoration and focus systems [lib/libimhex/include/hex/ui/view.hpp:20-170]().

- **Focus Restoration**: `View::Window::handleFocusRestoration()` iterates through focused ImGui window stacks to restore child window focus when switching back to a primary view [lib/libimhex/source/ui/view.cpp:121-186]().
- **State Tracking**: `trackViewState()` observes `m_windowOpen` changes, dispatching `onOpen()` and `onClose()` lifecycle virtual functions when visibility changes [lib/libimhex/source/ui/view.cpp:79-89]().

**Sources:** [lib/libimhex/include/hex/ui/view.hpp:20-170](), [lib/libimhex/source/ui/view.cpp:79-186]()

---

# Page: Hex Editor View

# Hex Editor View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/helpers/search.hpp](lib/libimhex/include/hex/helpers/search.hpp)
- [main/gui/source/init/run/cli.cpp](main/gui/source/init/run/cli.cpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_fill.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_fill.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_find.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_find.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_goto.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_goto.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_insert.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_insert.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_page_size.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_page_size.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_paste_behaviour.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_paste_behaviour.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_paste_from_source.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_paste_from_source.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_remove.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_remove.hpp)
- [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_select.hpp](plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_select.hpp)
- [plugins/builtin/include/content/views/view_hex_editor.hpp](plugins/builtin/include/content/views/view_hex_editor.hpp)
- [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_fill.cpp](plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_fill.cpp)
- [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp](plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp)
- [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_paste_from_source.cpp](plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_paste_from_source.cpp)
- [plugins/builtin/source/content/views/view_hex_editor.cpp](plugins/builtin/source/content/views/view_hex_editor.cpp)
- [plugins/ui/include/ui/hex_editor.hpp](plugins/ui/include/ui/hex_editor.hpp)
- [plugins/ui/romfs/lang/en_US.json](plugins/ui/romfs/lang/en_US.json)
- [plugins/ui/source/ui/hex_editor.cpp](plugins/ui/source/ui/hex_editor.cpp)

</details>



The Hex Editor View is the central component of ImHex that provides a hexadecimal representation of binary data, enabling users to view, analyze, and modify data at the byte level. This document covers the architecture, data rendering, highlighting, selection mechanisms, editing operations, minimap visualizers, data visualizers, and the integrated popup system.

## Architecture Overview

The Hex Editor subsystem is divided into two primary abstraction layers:
1. `ViewHexEditor`: A window-based view container (`View::Window`) that manages lifecycle events, user-interface shortcuts, context menus, and the popup modal stack [plugins/builtin/include/content/views/view_hex_editor.hpp:13-130]().
2. `ui::HexEditor`: The core rendering and layout widget that handles hex grid calculations, input event processing, scrolling offsets per provider, and cell drawing [plugins/ui/include/ui/hex_editor.hpp:78-189]().

### Component Relationship

```mermaid
classDiagram
    direction TB
    
    class View {
        <<Abstract>>
    }
    
    class Window {
        <<Abstract>>
        +drawContent()
        +getWindowFlags()
    }
    
    class ViewHexEditor {
        -ui::HexEditor m_hexEditor
        -std::unique_ptr<Popup> m_currPopup
        +drawContent()
        +openPopup<T>()
        +closePopup()
        +setSelection()
        +getSelection()
        +jumpToSelection()
    }
    
    class Popup {
        <<Abstract>>
        +draw(ViewHexEditor*)
        +getTitle()
        +canBePinned()
        +isPinned()
    }
    
    class HexEditor {
        -prv::Provider* m_provider
        -ScrollPosition m_scrollPosition
        -std::optional<u64> m_selectionStart
        -std::optional<u64> m_selectionEnd
        -std::optional<u64> m_cursorPosition
        +draw()
        +setProvider()
        +setSelection()
        +getSelection()
        +getCursorPosition()
    }
    
    class DataVisualizer {
        <<Abstract>>
        +draw(u64 address, const u8* data, size_t size, bool upperCase)
        +drawEditing(u64 address, u8* data, size_t size, bool upperCase, bool startedEditing)
        +getMaxCharsPerCell()
        +getBytesPerCell()
    }
    
    View <|-- Window
    Window <|-- ViewHexEditor
    ViewHexEditor *-- HexEditor
    ViewHexEditor *-- Popup
    HexEditor o-- DataVisualizer
```
Sources: [plugins/builtin/include/content/views/view_hex_editor.hpp:13-130](), [plugins/ui/include/ui/hex_editor.hpp:78-189]()

## Data Rendering and Visualizers

The hex editor layout renders data cells through extensible visualizer modules (`ContentRegistry::HexEditor::DataVisualizer`) [plugins/ui/source/ui/hex_editor.cpp:28-121](). 

*   **Ascii Visualizer (`DataVisualizerAscii`)**: Formats single-byte cells into ASCII characters, checking active codepages (`Codepage`) and rendering control code pictures (`\u2400` through `\u241F`) when enabled via `enableShowControlPictures()` [plugins/ui/source/ui/hex_editor.cpp:28-121]().
*   **Custom Encodings**: `ViewHexEditor` manages custom encodings (such as Thingy tables) via `FileBackedProviderData<std::optional<EncodingFile>>` (`m_customEncodings`), translating raw byte sequences into custom display glyphs [plugins/builtin/source/content/views/view_hex_editor.cpp:58-87]().
*   **Minimap & Scrollbars**: `ui::HexEditor` maintains scroll coordinates via `ScrollPosition`, supporting per-provider independent or synced views across multiple widgets using `PerProvider<ImS64>` [plugins/ui/include/ui/hex_editor.hpp:16-76](). Minimap visualizers shade cells according to data distribution or value brightness [plugins/ui/include/ui/hex_editor.hpp:114-115](), [plugins/ui/romfs/lang/en_US.json:94]().

```mermaid
flowchart TD
    RawBytes["Raw Bytes from prv::Provider"] --> HexEditorWidget["ui::HexEditor::draw()"]
    HexEditorWidget --> CellTypeCheck{"Cell Type"}
    CellTypeCheck -->|"CellType::Hex"| HexFormat["Format Hex (Upper/Lower Case)"]
    CellTypeCheck -->|"CellType::ASCII"| AsciiVis["DataVisualizerAscii::draw()"]
    AsciiVis --> CodepageLookup{"Codepage / Encoding File"}
    CodepageLookup -->|"Has Mapping"| DrawGlyph["Render UTF-8 Character / Control Picture"]
    CodepageLookup -->|"Unmapped"| DrawDot["Render Fallback '.'"]
```
Sources: [plugins/ui/source/ui/hex_editor.cpp:28-121](), [plugins/ui/include/ui/hex_editor.hpp:101-115]()

## Selection, Highlighting, and Editing Operations

### Selection Mechanism
Selections are managed via range boundaries (`m_selectionStart`, `m_selectionEnd`) validated against the active provider size [plugins/ui/include/ui/hex_editor.hpp:157-181](). When a selection changes, `ui::HexEditor` posts an `EventRegionSelected` event to notify linked views (such as the Data Inspector and Find tool) [plugins/ui/include/ui/hex_editor.hpp:157-181](), [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp:27-33]().

### Highlighting Architecture
Foreground and background highlights are accumulated through a callback registration model in `ViewHexEditor`:
*   `setForegroundHighlightCallback`: Evaluates registered functions in `ImHexApi::HexEditor::impl::getForegroundHighlightingFunctions()` and checks region overlaps against `m_foregroundHighlights` [plugins/builtin/source/content/views/view_hex_editor.cpp:86-109]().
*   Settings integration propagates toggles for zero byte graying (`enableGrayOutZeros`), uppercase formatting (`enableUpperCaseHex`), and ASCII column visibility (`enableShowAscii`) via `ContentRegistry::Settings::onChange` [plugins/builtin/source/content/views/view_hex_editor.cpp:113-124]().

### Editing Operations
Data modification is handled via overwrite mode (`Mode::Overwrite`) or insert mode (`Mode::Insert`). `DataVisualizer::drawEditing` provides inline text input via `ImGui::InputText` for immediate cell editing [plugins/ui/source/ui/hex_editor.cpp:70-108]().

Sources: [plugins/builtin/source/content/views/view_hex_editor.cpp:86-139](), [plugins/ui/source/ui/hex_editor.cpp:70-155](), [plugins/ui/include/ui/hex_editor.hpp:157-181]()

## The Popup System

`ViewHexEditor` features a dedicated popup management system using polymorphic `ViewHexEditor::Popup` subclasses [plugins/builtin/include/content/views/view_hex_editor.hpp:58-92](). Popups can be pinned, auto-resized, and rendered via `drawPopup()` [plugins/builtin/include/content/views/view_hex_editor.hpp:65-97]().

```mermaid
classDiagram
    direction TB
    class Popup {
        <<Abstract>>
        +draw(ViewHexEditor* editor)
        +getTitle() UnlocalizedString
        +canBePinned() bool
    }
    
    class PopupFind {
        -TaskHolder m_searchTask
        +draw(ViewHexEditor* editor)
        -drawTabContents()
        -drawSearchDirectionButtons()
    }
    
    class PopupFill {
        -u64 m_address
        -u64 m_size
        -std::string m_input
        -bool m_randomBytes
        +draw(ViewHexEditor* editor)
        -fill(u64 address, size_t size, std::string input)
    }
    
    class PopupPasteFromSource {
        -ProviderInfo m_providers
        +draw(ViewHexEditor* editor)
        +executePasteOperation() bool
    }
    
    Popup <|-- PopupFind
    Popup <|-- PopupFill
    Popup <|-- PopupPasteFromSource
```
Sources: [plugins/builtin/include/content/views/view_hex_editor.hpp:58-73](), [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_find.hpp:12-59](), [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_fill.hpp:9-21](), [plugins/builtin/include/content/popups/hex_editor/popup_hex_editor_paste_from_source.hpp:10-93]()

### Key Popup Implementations
*   **Find (`PopupFind`)**: Implements tabbed byte sequence and string searches with multi-encoding support (UTF-8, UTF-16, UTF-32), endianness controls, and asynchronous background execution via `TaskManager` [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp:39-105]().
*   **Fill (`PopupFill`)**: Allows filling a specified address range (`m_address`, `m_size`) with custom byte sequences or cryptographically random bytes generated via `std::random_device` and `std::uniform_int_distribution`, batch-writing chunks of `1_MiB` to the active `prv::Provider` [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_fill.cpp:25-124]().
*   **Paste From Source (`PopupPasteFromSource`)**: Provides a dual-provider selection interface (`ProviderInfo`) to copy/paste data regions across different opened data providers with various insertion behaviors and paste modes [plugins/builtin/source/content/popups/hex_editor/popup_paste_from_source.cpp:14-115]().

Sources: [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp:39-105](), [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_fill.cpp:25-124](), [plugins/builtin/source/content/popups/hex_editor/popup_paste_from_source.cpp:14-115]()

## Key Functions and Classes

| Class/Function | Role | Source |
| :--- | :--- | :--- |
| `ViewHexEditor::ViewHexEditor()` | Initializes custom encodings, highlight callbacks, and settings watchers. | [plugins/builtin/source/content/views/view_hex_editor.cpp:59-138]() |
| `ui::HexEditor::draw()` | Main rendering loop for grid layout, scrollbars, and cell dispatch. | [plugins/ui/include/ui/hex_editor.hpp:81]() |
| `ui::HexEditor::applySelectionColor()` | Blends the selection highlight color with cell background colors. | [plugins/ui/source/ui/hex_editor.cpp:137-155]() |
| `DataVisualizerAscii::draw()` | Renders standard and extended ASCII glyphs or control pictures. | [plugins/ui/source/ui/hex_editor.cpp:30-68]() |
| `PopupFind::draw()` | Renders search tabs, query inputs, and delegates async tasks. | [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp:39-105]() |
| `PopupFill::fill()` | Performs batch writing of constant patterns or random bytes to provider. | [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_fill.cpp:70-124]() |

Sources: [plugins/builtin/source/content/views/view_hex_editor.cpp:59-138](), [plugins/ui/source/ui/hex_editor.cpp:30-155](), [plugins/ui/include/ui/hex_editor.hpp:81](), [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_find.cpp:39-105](), [plugins/builtin/source/content/popups/hex_editor/popup_hex_editor_fill.cpp:70-124]()

---

# Page: Data Inspector View

# Data Inspector View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/data_inspector.hpp](lib/libimhex/include/hex/api/content_registry/data_inspector.hpp)
- [lib/libimhex/include/hex/helpers/encoding_file.hpp](lib/libimhex/include/hex/helpers/encoding_file.hpp)
- [lib/libimhex/include/hex/helpers/utils.hpp](lib/libimhex/include/hex/helpers/utils.hpp)
- [lib/libimhex/source/helpers/encoding_file.cpp](lib/libimhex/source/helpers/encoding_file.cpp)
- [lib/libimhex/source/helpers/utils.cpp](lib/libimhex/source/helpers/utils.cpp)
- [main/updater/source/main.cpp](main/updater/source/main.cpp)
- [plugins/builtin/include/content/helpers/encoding_chooser.hpp](plugins/builtin/include/content/helpers/encoding_chooser.hpp)
- [plugins/builtin/include/content/helpers/popup_encoding_chooser.hpp](plugins/builtin/include/content/helpers/popup_encoding_chooser.hpp)
- [plugins/builtin/include/content/views/view_data_inspector.hpp](plugins/builtin/include/content/views/view_data_inspector.hpp)
- [plugins/builtin/source/content/data_formatters.cpp](plugins/builtin/source/content/data_formatters.cpp)
- [plugins/builtin/source/content/data_inspector.cpp](plugins/builtin/source/content/data_inspector.cpp)
- [plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp](plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp)
- [plugins/builtin/source/content/helpers/encoding_chooser.cpp](plugins/builtin/source/content/helpers/encoding_chooser.cpp)
- [plugins/builtin/source/content/views/view_data_inspector.cpp](plugins/builtin/source/content/views/view_data_inspector.cpp)
- [plugins/builtin/tests/CMakeLists.txt](plugins/builtin/tests/CMakeLists.txt)
- [plugins/ui/include/popups/popup_file_chooser.hpp](plugins/ui/include/popups/popup_file_chooser.hpp)
- [plugins/ui/source/ui/pattern_value_editor.cpp](plugins/ui/source/ui/pattern_value_editor.cpp)
- [tests/helpers/CMakeLists.txt](tests/helpers/CMakeLists.txt)
- [tests/helpers/source/utils.cpp](tests/helpers/source/utils.cpp)

</details>



The Data Inspector View (`ViewDataInspector`) interprets and displays binary data at the currently selected address in the Hex Editor as various primitive and composite types. This view automatically updates when region selections change, providing built-in type interpretations (integers, floating-point numbers, LEB128, GUIDs, etc.) as well as custom Pattern Language-based inspectors.

Sources: [plugins/builtin/include/content/views/view_data_inspector.hpp:16-27](), [plugins/builtin/source/content/views/view_data_inspector.cpp:37-77]()

## Core Classes

The `ViewDataInspector` class manages cache structures and UI rendering for decoded values, coordinating with the static `ContentRegistry::DataInspector` system [plugins/builtin/include/content/views/view_data_inspector.hpp:30-62]().

```mermaid
classDiagram
    class ViewDataInspector {
        +ViewDataInspector()
        +~ViewDataInspector()
        +drawContent() void
        -updateInspectorRows() void
        -updateInspectorRowsTask() void
        -executeInspectors() void
        -preprocessBytes(span~u8~ data) void
        -m_shouldInvalidate: bool
        -m_endian: std::endian
        -m_cachedData: vector~InspectorCacheEntry~
        -m_workData: vector~InspectorCacheEntry~
        -m_updateTask: TaskHolder
    }

    class InspectorCacheEntry {
        +unlocalizedName: UnlocalizedString
        +displayFunction: DisplayFunction
        +editingFunction: optional~EditingFunction~
        +editing: bool
        +requiredSize: u64
        +maxSize: u64
        +clickSelectSize: optional~u64~
        +displayName: optional~string~
    }

    class ContentRegistry_DataInspector {
        <<static>>
    }

    ViewDataInspector "1" --> "*" InspectorCacheEntry : "m_workData / m_cachedData"
    ViewDataInspector ..> ContentRegistry_DataInspector : "ContentRegistry::DataInspector::impl::getEntries()"
```
*Diagram 1: Core classes bridging natural language concepts to code entities like `ViewDataInspector` and `InspectorCacheEntry`.*

Sources: [plugins/builtin/include/content/views/view_data_inspector.hpp:16-62](), [plugins/builtin/source/content/views/view_data_inspector.cpp:119-161]()

## System Integration & Event Flow

The `ViewDataInspector` hooks into core application events via the event dispatcher system to keep the inspector synchronized with the active data provider and user selection.

```mermaid
graph TB
    subgraph "Event Bus Space"
        EventRegionSelected["hex::EventRegionSelected"]
        EventDataChanged["hex::EventDataChanged"]
        EventProviderClosed["hex::EventProviderClosed"]
        EventFileEncodingChanged["hex::EventFileEncodingChanged"]
    end

    subgraph "ViewDataInspector Entity"
        SubscriptionLambda["lambda(const auto &region)"]
        UpdateTask["hex::TaskManager::createBackgroundTask"]
        TaskWorker["ViewDataInspector::updateInspectorRowsTask"]
    end

    subgraph "Registry Space"
        DataInspectorRegistry["hex::ContentRegistry::DataInspector::impl::getEntries"]
    end

    EventRegionSelected -->|"triggers selection update"| SubscriptionLambda
    EventDataChanged -->|"invalidates rows"| SubscriptionLambda
    EventProviderClosed -->|"resets region"| SubscriptionLambda
    EventFileEncodingChanged -->|"refreshes encodings"| SubscriptionLambda

    SubscriptionLambda -->|"sets m_shouldInvalidate=true"| UpdateTask
    UpdateTask -->|"spawns background thread"| TaskWorker
    TaskWorker -->|"queries registered inspectors"| DataInspectorRegistry
```
*Diagram 2: Event architecture routing event notifications to background task creation.*

### Event Handler Architecture
The constructor establishes subscriptions for UI and provider lifecycle events [plugins/builtin/source/content/views/view_data_inspector.cpp:39-66]():
1. **`EventRegionSelected`**: Updates `m_selectedRegion`, recalculates `m_validBytes`, and flags `m_shouldInvalidate` [plugins/builtin/source/content/views/view_data_inspector.cpp:39-51]().
2. **`EventDataChanged`**: Checks if the modified provider matches `m_selectedRegion.getProvider()`, marking data dirty if relevant [plugins/builtin/source/content/views/view_data_inspector.cpp:53-56]().
3. **`EventProviderClosed`**: Clears the active selection when a provider is closed [plugins/builtin/source/content/views/view_data_inspector.cpp:58-60]().
4. **`EventFileEncodingChanged`**: Triggers row invalidation when the document text encoding changes [plugins/builtin/source/content/views/view_data_inspector.cpp:63-65]().

Sources: [plugins/builtin/source/content/views/view_data_inspector.cpp:37-77]()

## Update Workflow & Background Processing

Data inspection calculations run asynchronously via `TaskManager` to prevent UI stalls [plugins/builtin/source/content/views/view_data_inspector.cpp:85-89]().

### Preprocessing Logic
Before feeding bytes to display generators, `preprocessBytes()` applies byte-level modifications [plugins/builtin/source/content/views/view_data_inspector.cpp:98-110]():
* **Inversion**: Bitwise NOT (`byte ^= 0xFF`) when inversion is active [plugins/builtin/source/content/views/view_data_inspector.cpp:100-103]().
* **Bit Reversal**: Reverses individual bit ordering via `reverseBits()` when reversal is toggled [plugins/builtin/source/content/views/view_data_inspector.cpp:105-109]().

### Task Execution Pipeline
`updateInspectorRowsTask()` executes the following steps [plugins/builtin/source/content/views/view_data_inspector.cpp:112-170]():
1. Clears temporary buffer storage `m_workData` [plugins/builtin/source/content/views/view_data_inspector.cpp:113]().
2. Iterates over entries provided by `ContentRegistry::DataInspector::impl::getEntries()` [plugins/builtin/source/content/views/view_data_inspector.cpp:119]().
3. Enforces size constraints, respecting the `onlyShowExactSizeMatchEntries` setting [plugins/builtin/source/content/views/view_data_inspector.cpp:120-134]().
4. Reads raw bytes from the provider, applies `preprocessBytes()`, and evaluates formatting generator functions [plugins/builtin/source/content/views/view_data_inspector.cpp:137-160]().
5. Appends document encoding rows and executes custom Pattern Language inspectors [plugins/builtin/source/content/views/view_data_inspector.cpp:163-167]().

Sources: [plugins/builtin/source/content/views/view_data_inspector.cpp:85-170]()

## Built-in Inspectors & Data Formatters

Built-in type handlers are registered via `registerDataInspectorEntries()` [plugins/builtin/source/content/data_inspector.cpp:162]().

### Type Handlers and Conversion Helpers
* **Numeric Integers & Floats**: Utilizes template functions like `stringToInteger()`, `bufferToInteger()`, and `integerToString()` supporting varying bit widths, signedness, and display radices (Decimal, Hexadecimal, Octal) [plugins/builtin/source/content/data_inspector.cpp:47-138]().
* **Endianness Adaptation**: Leverages `hex::changeEndianness()` to swap byte sequences based on the active `std::endian` mode [lib/libimhex/include/hex/helpers/utils.hpp:193-210]().
* **Sign Extension**: Employs `hex::signExtend()` for sub-word integer widths [lib/libimhex/include/hex/helpers/utils.hpp:151-154]().

Sources: [plugins/builtin/source/content/data_inspector.cpp:40-169](), [lib/libimhex/include/hex/helpers/utils.hpp:151-154], [lib/libimhex/include/hex/helpers/utils.hpp:193-210]()

## Custom Pattern Language Integration

The inspector can execute custom Pattern Language scripts to evaluate complex structures dynamically [plugins/builtin/include/content/views/view_data_inspector.hpp:100]().

### Runtime Configuration
The `executeInspectors()` function configures a local `pl::PatternLanguage` instance:
* Registers global context variables such as `numberDisplayStyle` [plugins/builtin/source/content/views/view_data_inspector.cpp:156-158]().
* Redirects pattern reads through `inspectorReadFunction()`, ensuring pre-processing filters (invert, reverse) apply transparently [plugins/builtin/source/content/views/view_data_inspector.cpp:166-168]().
* Sets evaluation limits and error-handling display handlers [plugins/builtin/include/content/views/view_data_inspector.hpp:85]().

Sources: [plugins/builtin/include/content/views/view_data_inspector.hpp:85-100](), [plugins/builtin/source/content/views/view_data_inspector.cpp:154-188]()

## User Interface Components & Settings

### Settings & Controls
`ViewDataInspector` exposes several toolbar and context configurations:
* **Endianness**: Toggled via UI buttons or shortcut `CTRL/CMD + E` (`ShortcutManager`) [plugins/builtin/source/content/views/view_data_inspector.cpp:72-76]().
* **Radix & Number Display Style**: Controls formatting via `ContentRegistry::DataInspector::NumberDisplayStyle` [plugins/builtin/source/content/views/view_data_inspector.hpp:91]().
* **Bitwise Preprocessing**: Toggles for inversion (`m_invert`) and bit reversal (`m_reverse`) [plugins/builtin/source/content/views/view_data_inspector.hpp:92-93]().

### Row Rendering & Editing
* **Row Interaction**: Each item in `m_cachedData` is rendered via `drawInspectorRow()`, supporting click selection, clipboard copy, and address jumping [plugins/builtin/include/content/views/view_data_inspector.hpp:83]().
* **Editing Support**: Rows equipped with an `editingFunction` permit inline modification, validating text inputs and converting values back into byte vectors [plugins/builtin/source/content/data_inspector.cpp:48-60]().
* **Visualizer Drawer**: Integrates `ui::VisualizerDrawer` to render inline graphical widgets generated by evaluated patterns [plugins/builtin/include/content/views/view_data_inspector.hpp:95]().

Sources: [plugins/builtin/include/content/views/view_data_inspector.hpp:78-110](), [plugins/builtin/source/content/views/view_data_inspector.cpp:72-76](), [plugins/builtin/source/content/data_inspector.cpp:48-92]()

---

# Page: Welcome Screen

# Welcome Screen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex.cppm](lib/libimhex/include/hex.cppm)
- [lib/libimhex/include/hex/api/http/api_urls.hpp](lib/libimhex/include/hex/api/http/api_urls.hpp)
- [lib/libimhex/include/hex/api/http/github_api.hpp](lib/libimhex/include/hex/api/http/github_api.hpp)
- [lib/libimhex/include/hex/api/http/store_api.hpp](lib/libimhex/include/hex/api/http/store_api.hpp)
- [lib/libimhex/include/hex/api/http/tips_api.hpp](lib/libimhex/include/hex/api/http/tips_api.hpp)
- [lib/libimhex/source/api/http/github_api.cpp](lib/libimhex/source/api/http/github_api.cpp)
- [lib/libimhex/source/api/http/store_api.cpp](lib/libimhex/source/api/http/store_api.cpp)
- [lib/libimhex/source/api/http/tips_api.cpp](lib/libimhex/source/api/http/tips_api.cpp)
- [lib/libimhex/source/api/imhex_api.cpp](lib/libimhex/source/api/imhex_api.cpp)
- [main/gui/source/init/splash_window.cpp](main/gui/source/init/splash_window.cpp)
- [main/gui/source/window/window.cpp](main/gui/source/window/window.cpp)
- [plugins/builtin/include/content/views/view_about.hpp](plugins/builtin/include/content/views/view_about.hpp)
- [plugins/builtin/include/content/views/view_store.hpp](plugins/builtin/include/content/views/view_store.hpp)
- [plugins/builtin/source/content/events.cpp](plugins/builtin/source/content/events.cpp)
- [plugins/builtin/source/content/init_tasks.cpp](plugins/builtin/source/content/init_tasks.cpp)
- [plugins/builtin/source/content/main_menu_items.cpp](plugins/builtin/source/content/main_menu_items.cpp)
- [plugins/builtin/source/content/recent.cpp](plugins/builtin/source/content/recent.cpp)
- [plugins/builtin/source/content/ui_items.cpp](plugins/builtin/source/content/ui_items.cpp)
- [plugins/builtin/source/content/views/view_about.cpp](plugins/builtin/source/content/views/view_about.cpp)
- [plugins/builtin/source/content/views/view_store.cpp](plugins/builtin/source/content/views/view_store.cpp)
- [plugins/builtin/source/content/welcome_screen.cpp](plugins/builtin/source/content/welcome_screen.cpp)
- [tests/helpers/source/net.cpp](tests/helpers/source/net.cpp)

</details>



The Welcome Screen serves as ImHex's entry point interface, displayed when no data provider is active. It provides quick access to file operations, recent projects, help resources, settings, and crash recovery functionality. The welcome screen adapts between simplified and full modes based on user preference and serves as the primary navigation hub.

For information about the main window system and frame rendering, see [2.1. Application Lifecycle & Window System](). For provider management, see [2.2. Provider System]().

## Purpose and Scope

The Welcome Screen system encompasses:
- Initial UI presentation when launching ImHex or closing all active providers [plugins/builtin/source/content/welcome_screen.cpp:501-577]().
- Quick action buttons for creating/opening files and projects [plugins/builtin/source/content/welcome_screen.cpp:342-382]().
- Recent entries management displaying previously accessed files and projects via `recent::updateRecentEntries()` [plugins/builtin/source/content/recent.cpp:114-177]().
- Help and learning resources, tips, and achievements [plugins/builtin/source/content/welcome_screen.cpp:127-147]().
- Crash recovery interface (`PopupCrashReport`) for restoring from unexpected exits [plugins/builtin/source/content/welcome_screen.cpp:59-125]().
- Simplified/full mode switching via `s_simplifiedWelcomeScreen` [plugins/builtin/source/content/welcome_screen.cpp:57-57]().
- Startup Splash Screen (`WindowSplash`) handling initialization tasks, update checks, and OpenGL context verification [main/gui/source/init/splash_window.cpp:42-115]().

Sources: [plugins/builtin/source/content/welcome_screen.cpp:57-147](), [plugins/builtin/source/content/recent.cpp:114-177](), [main/gui/source/init/splash_window.cpp:42-115]()

## System Architecture

The Welcome Screen integrates with multiple ImHex subsystems to manage background tasks, rendering, and persistence. This diagram bridges natural language subsystems to code entities (`plugins/builtin/source/content/welcome_screen.cpp`, `plugins/builtin/source/content/recent.cpp`, `main/gui/source/init/splash_window.cpp`).

Title: Welcome Screen Code-Entity Architecture
```mermaid
graph TB
    subgraph "CodeEntitySpace_Welcome"
        WS["welcome_screen.cpp<br/>hex::plugin::builtin"]
        RE["recent.cpp<br/>hex::plugin::builtin::recent"]
        SP["splash_window.cpp<br/>hex::init::WindowSplash"]
        IT["init_tasks.cpp<br/>hex::plugin::builtin"]
    end

    subgraph "Subsystems"
        WelcomeDraw["drawWelcomeScreen()<br/>Main UI Render"]
        RecentUpdate["updateRecentEntries()<br/>Background Scan"]
        CrashPopup["PopupCrashReport<br/>Crash Handler"]
        SplashWin["WindowSplash<br/>Startup Window"]
        InitTasks["addInitTasks()<br/>Startup Tasks"]
    end

    WS --> WelcomeDraw
    WS --> CrashPopup
    RE --> RecentUpdate
    SP --> SplashWin
    IT --> InitTasks

    WelcomeDraw --> RE
    CrashPopup --> WS
    SplashWin --> SP
```

Sources: [plugins/builtin/source/content/welcome_screen.cpp:57-125](), [plugins/builtin/source/content/recent.cpp:114-177](), [main/gui/source/init/splash_window.cpp:42-115](), [plugins/builtin/source/content/init_tasks.cpp:138-140]()

## Rendering Lifecycle

The Welcome Screen follows a conditional rendering pattern integrated into ImHex's frame loop via event handlers.

Title: Rendering Sequence and Code Flow
```mermaid
sequenceDiagram
    participant Window as "Window<br/>main/gui/source/window/window.cpp"
    participant EventBegin as "EventFrameBegin"
    participant WelcomeScreen as "drawWelcomeScreen()<br/>welcome_screen.cpp"
    participant ProviderAPI as "ImHexApi::Provider"

    Window->>EventBegin: post() frame events
    EventBegin->>WelcomeScreen: invoke frame callback
    WelcomeScreen->>ProviderAPI: isValid()?
    alt No active provider
        ProviderAPI-->>WelcomeScreen: false
        WelcomeScreen->>WelcomeScreen: drawWelcomeScreenBackground()
        alt Simplified Mode
            WelcomeScreen->>WelcomeScreen: drawWelcomeScreenContentSimplified()
        else Full Mode
            WelcomeScreen->>WelcomeScreen: drawWelcomeScreenContentFull()
        end
    else Provider active
        ProviderAPI-->>WelcomeScreen: true
        WelcomeScreen->>WelcomeScreen: skip rendering
    end
```

Sources: [main/gui/source/window/window.cpp:195-215](), [plugins/builtin/source/content/welcome_screen.cpp:501-577]()

## UI Modes

### Full Mode Layout
The full mode presents a structured multi-column layout containing banner graphics, quick actions, recent files, help links, customization options, and learn tabs [plugins/builtin/source/content/welcome_screen.cpp:301-499]().

| Component | Function / Role | Code Reference |
|-----------|-----------------|----------------|
| Banner | Renders ImHex logo and nightly indicators (`s_bannerTexture`) | [plugins/builtin/source/content/welcome_screen.cpp:316-335]() |
| Start Section | Quick actions for creating files, opening files/projects | [plugins/builtin/source/content/welcome_screen.cpp:342-382]() |
| Recent Entries | Displays recent files/projects via `recent::draw()` | [plugins/builtin/source/content/welcome_screen.cpp:387-389]() |
| Help Section | Links to GitHub, Discord, documentation | [plugins/builtin/source/content/welcome_screen.cpp:395-400]() |
| Customize | Settings shortcut access | [plugins/builtin/source/content/welcome_screen.cpp:417-421]() |

Sources: [plugins/builtin/source/content/welcome_screen.cpp:301-499]()

### Simplified Mode Layout
Simplified mode displays only a minimal background backdrop (`s_backdropTexture`) and file drop target instructions when `s_simplifiedWelcomeScreen` is enabled [plugins/builtin/source/content/welcome_screen.cpp:57-57](), [plugins/builtin/source/content/welcome_screen.cpp:293-299]().

Sources: [plugins/builtin/source/content/welcome_screen.cpp:57-57](), [plugins/builtin/source/content/welcome_screen.cpp:293-299]()

## Recent Entries System

The recent entries subsystem tracks previously opened files and projects asynchronously, scanning `paths::Recent` directories and parsing JSON metadata records [plugins/builtin/source/content/recent.cpp:114-177]().

Title: Recent Entries Architecture
```mermaid
graph TB
    subgraph "RecentManager"
        UpdateRecents["updateRecentEntries()<br/>Background Task"]
        DiskScan["std::fs::directory_iterator<br/>paths::Recent.read()"]
        JSONParse["nlohmann::json::parse<br/>RecentEntry struct"]
    end

    subgraph "Event Triggers"
        ProvOpened["EventProviderOpened"]
        ProjOpened["EventProjectOpened"]
        ProjSaved["EventProjectSaved"]
    end

    ProvOpened --> UpdateRecents
    ProjOpened --> UpdateRecents
    ProjSaved --> UpdateRecents
    UpdateRecents --> DiskScan
    DiskScan --> JSONParse
```

Sources: [plugins/builtin/source/content/recent.cpp:73-177]()

## Crash Recovery System

When ImHex crashes or terminates unexpectedly, crash flags and log files are inspected at startup by `PopupCrashReport` to offer log uploads and session cleanup [plugins/builtin/source/content/welcome_screen.cpp:59-125]().

Sources: [plugins/builtin/source/content/welcome_screen.cpp:59-125]()

## Splash Screen & Initialization Tasks

Startup initialization is driven by `WindowSplash` [main/gui/source/init/splash_window.cpp:42-115]() and startup tasks registered via `addInitTasks()` [plugins/builtin/source/content/init_tasks.cpp:138-140]().

Title: Splash Screen & Initialization Flow
```mermaid
graph TB
    Splash["WindowSplash::<br/>Constructor"] --> GlfwInit["initGLFW() & initImGui()"]
    GlfwInit --> GLCheck["OpenGL Version Check<br/>glGetString / glGetIntegerv"]
    GLCheck --> InitTasksReg["addInitTasks()<br/>init_tasks.cpp"]
    InitTasksReg --> WindowSettings["loadWindowSettings()"]
    InitTasksReg --> UIScale["configureUIScale()"]
    InitTasksReg --> Updates["checkForUpdates()"]
```

Sources: [main/gui/source/init/splash_window.cpp:42-115](), [plugins/builtin/source/content/init_tasks.cpp:28-140]()

---

# Page: Settings View

# Settings View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/api/theme_manager.hpp](lib/libimhex/include/hex/api/theme_manager.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/api/theme_manager.cpp](lib/libimhex/source/api/theme_manager.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/include/content/views/view_theme_manager.hpp](plugins/builtin/include/content/views/view_theme_manager.hpp)
- [plugins/builtin/romfs/themes/classic.json](plugins/builtin/romfs/themes/classic.json)
- [plugins/builtin/romfs/themes/dark.json](plugins/builtin/romfs/themes/dark.json)
- [plugins/builtin/romfs/themes/light.json](plugins/builtin/romfs/themes/light.json)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/themes.cpp](plugins/builtin/source/content/themes.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/builtin/source/content/views/view_theme_manager.cpp](plugins/builtin/source/content/views/view_theme_manager.cpp)

</details>



The Settings View (`ViewSettings`) provides a centralized graphical interface for managing all configurable options in ImHex. This modal window organizes settings into hierarchical categories and subcategories, renders setting-specific widgets, handles value persistence, and manages restart requirements when settings changes necessitate application restart.

For information about the underlying settings registration and storage system, see [Settings System](#5.1). For language selection settings, see [Localization](#5.2).

---

## Architecture Overview

The Settings View is a modal window that serves as the frontend for the `ContentRegistry::Settings` system. It displays all registered settings in a two-column layout and coordinates between user interactions, widget rendering, and the persistent settings storage.

### System Interaction Diagram

This diagram bridges the natural language concept of "Changing a Setting" to the specific code entities involved in the process.

```mermaid
graph TB
    subgraph "UI Layer [plugins/builtin/source/content/views/view_settings.cpp]"
        ViewSettings["ViewSettings<br/>View::Modal"]
        LeftPanel["Category List<br/>(Selectable Items)"]
        RightPanel["Settings Panel<br/>(Scrollable Child Window)"]
    end
    
    subgraph "ContentRegistry::Settings [lib/libimhex/source/api/content_registry.cpp]"
        ImplSettings["impl::getSettings()<br/>Returns Category List"]
        ImplGetSetting["impl::getSetting()<br/>Get/Set JSON Value"]
        ImplStore["impl::store()<br/>Write to Disk"]
        OnChangeCallbacks["onChange Callbacks<br/>Per Setting Observers"]
    end
    
    subgraph "Setting Organization [hex/api/content_registry/settings.hpp]"
        Category["Category Struct"]
        SubCategory["SubCategory Struct"]
        Entry["Entry Struct"]
    end
    
    subgraph "Widget System [plugins/builtin/source/content/settings_entries.cpp]"
        BaseWidget["ContentRegistry::Settings::Widgets::Widget<br/>Abstract Base"]
        DrawMethod["draw() -> bool"]
        StoreMethod["store() -> json"]
        LoadMethod["load(json)"]
    end
    
    ViewSettings --> LeftPanel
    ViewSettings --> RightPanel
    
    LeftPanel --> ImplSettings
    RightPanel --> ImplSettings
    
    ImplSettings --> Category
    Category --> SubCategory
    SubCategory --> Entry
    
    Entry --> BaseWidget
    
    RightPanel --> DrawMethod
    DrawMethod --> StoreMethod
    StoreMethod --> ImplGetSetting
    ImplGetSetting --> ImplStore
    ImplStore --> OnChangeCallbacks
    
    style ViewSettings stroke-width:2px
    style ImplSettings stroke-width:2px
    style BaseWidget stroke-width:2px
```

**Sources:** [plugins/builtin/source/content/views/view_settings.cpp:1-47](), [lib/libimhex/source/api/content_registry.cpp:53-100](), [plugins/builtin/source/content/settings_entries.cpp:50-74]()

---

## ViewSettings Class Implementation

The `ViewSettings` class extends `View::Modal` [plugins/builtin/source/content/views/view_settings.cpp:15]() and is registered with the icon `ICON_VS_SETTINGS_GEAR`. It manages the settings UI lifecycle and coordinates with the ContentRegistry.

### Initialization Workflow

```mermaid
graph TB
    Constructor["ViewSettings() [plugins/builtin/source/content/views/view_settings.cpp:15]"]
    
    SubscribeWindow["Subscribe:<br/>RequestOpenWindow"]
    SubscribeStartup["Subscribe:<br/>EventImHexStartupFinished"]
    AddMenu["ContentRegistry::UserInterface<br/>addMenuItem"]
    
    WindowCallback["Lambda: Open when<br/>name == 'Settings'"]
    StartupCallback["Lambda: Load all<br/>settings from storage"]
    
    LoadLoop["For each Category/<br/>SubCategory/Entry"]
    WidgetLoad["widget->load(json)"]
    ImplGet["impl::getSetting()"]
    
    Constructor --> SubscribeWindow
    Constructor --> SubscribeStartup
    Constructor --> AddMenu
    
    SubscribeWindow --> WindowCallback
    SubscribeStartup --> StartupCallback
    
    StartupCallback --> LoadLoop
    LoadLoop --> ImplGet
    ImplGet --> WidgetLoad
    
    style Constructor stroke-width:2px
```

The constructor performs three key operations:

1. **Window Open Request Handler** [plugins/builtin/source/content/views/view_settings.cpp:17-23](): Subscribes to `RequestOpenWindow` events to open the settings window programmatically when "Settings" is requested.
2. **Startup Initialization** [plugins/builtin/source/content/views/view_settings.cpp:31-46](): On `EventImHexStartupFinished`, it iterates through all registered categories and widgets, loading values from the persistence layer via `widget->load()`.
3. **Menu Integration** [plugins/builtin/source/content/views/view_settings.cpp:26-29](): Adds a menu item to `hex.builtin.menu.extras` with the shortcut `CTRLCMD + Keys::Comma`.

**Sources:** [plugins/builtin/source/content/views/view_settings.cpp:15-52]()

---

## Widget System and Specialized Widgets

Settings are rendered using specialized widget classes that inherit from `ContentRegistry::Settings::Widgets::Widget`.

### Core Widget Interface
Every widget must implement:
- `draw(name)`: Renders the ImGui interface and returns `true` if the value changed [plugins/builtin/source/content/settings_entries.cpp:52-61]().
- `load(data)`: Updates internal state from a JSON object [plugins/builtin/source/content/settings_entries.cpp:63-66]().
- `store()`: Serializes the current state to a JSON object [plugins/builtin/source/content/settings_entries.cpp:68-70]().

### Specialized Implementation Examples

| Widget Class | Purpose | Implementation Detail |
|--------------|---------|-----------------------|
| `ScalingWidget` | Interface scaling | Uses `ImGui::SliderFloat` and `ImHexApi::System::getNativeScale()` [plugins/builtin/source/content/settings_entries.cpp:186-202](). |
| `FPSWidget` | Frame rate limiting | Formats output as "Unlocked", "Native", or numeric FPS [plugins/builtin/source/content/settings_entries.cpp:76-102](). |
| `UserFolderWidget` | Custom path management | Uses `ImGui::BeginListBox` and `fs::openFileBrowser` to manage `std::vector<std::fs::path>` [plugins/builtin/source/content/settings_entries.cpp:104-184](). |
| `ServerContactWidget` | Update check toggle | Simple `ImGui::Checkbox` mapping to integer states (0, 1, 2) [plugins/builtin/source/content/settings_entries.cpp:50-74](). |

**Sources:** [plugins/builtin/source/content/settings_entries.cpp:38-202]()

---

## Theme Management Integration

The settings system works closely with the `ThemeManager` to handle visual customization. Themes are defined in JSON files (e.g., `dark.json`, `light.json`, `classic.json`) and loaded into the application.

### Theme Data flow

```mermaid
graph LR
    subgraph "Theme Storage [plugins/builtin/romfs/themes/]"
        DarkJSON["dark.json"]
        LightJSON["light.json"]
        ClassicJSON["classic.json"]
    end

    subgraph "ThemeManager [lib/libimhex/source/api/theme_manager.cpp]"
        AddTheme["ThemeManager::addTheme()"]
        ChangeTheme["ThemeManager::changeTheme()"]
        ThemeHandlers["Theme Handlers<br/>(imgui, implot, imnodes)"]
    end

    DarkJSON --> AddTheme
    AddTheme --> ChangeTheme
    ChangeTheme --> ThemeHandlers
```

### Key Theme Functions
- **`ThemeManager::addTheme(content)`**: Parses a JSON string and adds it to the internal theme registry [lib/libimhex/source/api/theme_manager.cpp:96-110]().
- **`ThemeManager::changeTheme(name)`**: Applies a specific theme by name, iterating through registered theme handlers to update colors for ImGui, ImNodes, and ImPlot [lib/libimhex/source/api/theme_manager.cpp:79-81]().

**Sources:** [lib/libimhex/source/api/theme_manager.cpp:1-174](), [plugins/builtin/romfs/themes/dark.json:1-100](), [plugins/builtin/romfs/themes/light.json:1-100]()

---

## Persistence and Callbacks

When a setting is modified in the UI, the system ensures the change is saved and propagated to other components.

### Change Propagation Sequence

```mermaid
sequenceDiagram
    participant Widget as "Widget::draw()"
    participant ViewSettings as "ViewSettings::drawContent()"
    participant Reg as "ContentRegistry::Settings"
    participant Impl as "impl::s_settings (JSON)"
    participant Disk as "settings.json"
    participant CB as "onChange Callbacks"

    Widget->>ViewSettings: returns true (value changed)
    ViewSettings->>Reg: write(category, name, newValue)
    Reg->>Impl: Update JSON object
    Reg->>Disk: impl::store() to file system
    Reg->>CB: runOnChangeHandlers()
    CB->>CB: Execute registered lambdas
```

### Callback Mechanisms
- **`runOnChangeHandlers`**: Invoked when a specific setting is written. It looks up callbacks in `s_onChangeCallbacks` mapped by category and name [lib/libimhex/source/api/content_registry.cpp:92-104]().
- **`runAllOnChangeCallbacks`**: Invoked during initial load to synchronize application state with the loaded configuration [lib/libimhex/source/api/content_registry.cpp:78-90]().

**Sources:** [lib/libimhex/source/api/content_registry.cpp:59-177](), [plugins/builtin/source/content/views/view_settings.cpp:128-143]()

---

## Store and Recent Files Integration

The Settings View is supported by secondary views that manage specific types of data persistence.

### ViewStore
`ViewStore` manages the acquisition of external assets like themes and patterns.
- **Theme Installation**: When a theme is downloaded, it is read and passed to `ThemeManager::addTheme()` [lib/libimhex/source/api/theme_manager.cpp:96-110]().
- **Path Mapping**: Store categories are mapped to specific system paths.

### Recent Entries
The `recent` namespace handles the persistence of recently opened files and projects.
- **Event Subscription**: Subscribes to lifecycle events to trigger automatic updates to the recent files list [lib/libimhex/include/hex/api/event_manager.hpp:22-32]().

**Sources:** [lib/libimhex/source/api/content_registry.cpp:59-124](), [lib/libimhex/include/hex/api/event_manager.hpp:16-47]()

---

# Page: About Dialog & Content Store

# About Dialog & Content Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex.cppm](lib/libimhex/include/hex.cppm)
- [lib/libimhex/include/hex/api/http/api_urls.hpp](lib/libimhex/include/hex/api/http/api_urls.hpp)
- [lib/libimhex/include/hex/api/http/github_api.hpp](lib/libimhex/include/hex/api/http/github_api.hpp)
- [lib/libimhex/include/hex/api/http/store_api.hpp](lib/libimhex/include/hex/api/http/store_api.hpp)
- [lib/libimhex/include/hex/api/http/tips_api.hpp](lib/libimhex/include/hex/api/http/tips_api.hpp)
- [lib/libimhex/include/hex/helpers/http_requests.hpp](lib/libimhex/include/hex/helpers/http_requests.hpp)
- [lib/libimhex/include/hex/helpers/http_requests_emscripten.hpp](lib/libimhex/include/hex/helpers/http_requests_emscripten.hpp)
- [lib/libimhex/include/hex/helpers/http_requests_native.hpp](lib/libimhex/include/hex/helpers/http_requests_native.hpp)
- [lib/libimhex/source/api/http/github_api.cpp](lib/libimhex/source/api/http/github_api.cpp)
- [lib/libimhex/source/api/http/store_api.cpp](lib/libimhex/source/api/http/store_api.cpp)
- [lib/libimhex/source/api/http/tips_api.cpp](lib/libimhex/source/api/http/tips_api.cpp)
- [lib/libimhex/source/helpers/http_requests.cpp](lib/libimhex/source/helpers/http_requests.cpp)
- [lib/libimhex/source/helpers/http_requests_emscripten.cpp](lib/libimhex/source/helpers/http_requests_emscripten.cpp)
- [lib/libimhex/source/helpers/http_requests_native.cpp](lib/libimhex/source/helpers/http_requests_native.cpp)
- [plugins/builtin/include/content/views/view_about.hpp](plugins/builtin/include/content/views/view_about.hpp)
- [plugins/builtin/include/content/views/view_store.hpp](plugins/builtin/include/content/views/view_store.hpp)
- [plugins/builtin/source/content/tools/http_requests.cpp](plugins/builtin/source/content/tools/http_requests.cpp)
- [plugins/builtin/source/content/tools/wiki_explainer.cpp](plugins/builtin/source/content/tools/wiki_explainer.cpp)
- [plugins/builtin/source/content/views/view_about.cpp](plugins/builtin/source/content/views/view_about.cpp)
- [plugins/builtin/source/content/views/view_store.cpp](plugins/builtin/source/content/views/view_store.cpp)
- [tests/helpers/source/net.cpp](tests/helpers/source/net.cpp)

</details>



## Purpose and Scope

This page documents two major components of ImHex's user interface and extension ecosystem: the **About Dialog** (`ViewAbout`), which presents build metadata, contributor lists, third-party libraries, loaded plugins, system paths, and release history [plugins/builtin/include/content/views/view_about.hpp:12-55](), and the **Content Store** (`ViewStore`), which provides a centralized marketplace for downloading patterns, includes, magic files, nodes, encodings, disassemblers, constants, themes, and YARA rules backed by HTTP, store, GitHub, and tips APIs [plugins/builtin/source/content/views/view_store.cpp:30-53]().

For information about window systems and modals, see [Application Lifecycle & Window System](2.1). For details about the plugin system displayed in the about dialog, see [Plugin System](6). For details on the default directory structures used by the content store, see [Helpers & Utility Libraries](2.6).

Sources: [plugins/builtin/include/content/views/view_about.hpp:12-55](), [plugins/builtin/source/content/views/view_store.cpp:30-53]()

---

## 1. About Dialog Architecture & Implementation (`ViewAbout`)

The About Dialog is implemented as `ViewAbout`, a modal view registered in the builtin plugin that inherits from `hex::View::Modal` [plugins/builtin/include/content/views/view_about.hpp:12-12](). It hooks into the user interface content registry to register items under the Help menu [plugins/builtin/source/content/views/view_about.cpp:80-94]().

### System & Code Entity Integration

```mermaid
graph TB
    subgraph "User Interface Layer"
        ViewAbout["plugins/builtin/source/content/views/view_about.cpp:ViewAbout"]
        PopupEE["plugins/builtin/source/content/views/view_about.cpp:PopupEE"]
    end

    subgraph "Registry & Menus"
        ContentRegistry["hex::api/content_registry/user_interface.hpp:ContentRegistry::UserInterface"]
        HelpMenu["Help Menu Entry"]
    end

    subgraph "Network & GitHub APIs"
        HttpRequest["lib/libimhex/source/helpers/http_requests.cpp:HttpRequest"]
        GithubApi["lib/libimhex/source/api/http/github_api.cpp:GitHubApi"]
    end

    subgraph "System Paths"
        DefaultPaths["lib/libimhex/include/hex/helpers/default_paths.hpp:paths"]
    end

    ViewAbout -->|"addMenuItem"| ContentRegistry
    ContentRegistry --> HelpMenu
    ViewAbout -->|"m_releaseNoteRequest"| GithubApi
    ViewAbout -->|"m_commitHistoryRequest"| GithubApi
    GithubApi -->|"execute"| HttpRequest
    ViewAbout -->|"drawPathsPage"| DefaultPaths
    ViewAbout -->|"clickCount >= 10"| PopupEE
```

Sources: [plugins/builtin/include/content/views/view_about.hpp:12-55](), [plugins/builtin/source/content/views/view_about.cpp:24-94](), [lib/libimhex/source/helpers/http_requests.cpp:1-64]()

### Class Structure & Methods

`ViewAbout` manages fixed dimensions (700x450 scaled) using `ImGuiWindowFlags_AlwaysAutoResize` [plugins/builtin/include/content/views/view_about.hpp:21-31]() and provides several tabbed sub-pages or sections:

```mermaid
classDiagram
    class View_Modal {
        <<abstract>>
    }
    class ViewAbout {
        -ImGuiExt::Texture m_logoTexture
        -GitHubApi::ReleaseRequest m_releaseNoteRequest
        -GitHubApi::CommitsRequest m_commitHistoryRequest
        -u32 m_clickCount
        +ViewAbout()
        +drawContent() void
        +shouldDraw() bool
        +hasViewMenuItemEntry() bool
        +getWindowFlags() ImGuiWindowFlags
        +getMinSize() ImVec2
        +getMaxSize() ImVec2
        -drawAboutMainPage() void
        -drawBuildInformation() void
        -drawContributorPage() void
        -drawLibraryCreditsPage() void
        -drawLoadedPlugins() void
        -drawPathsPage() void
        -drawReleaseNotesPage() void
        -drawCommitHistoryPage() void
        -drawCommitsTable(commits) void
        -drawCommitRow(commit) void
        -drawLicensePage() void
    }
    ViewAbout --|> View_Modal
```

Sources: [plugins/builtin/include/content/views/view_about.hpp:12-55](), [plugins/builtin/source/content/views/view_about.cpp:80-94]()

### Logo, Easter Egg, and Donation Links
- **Logo & Easter Egg**: The ImHex logo is loaded via `romfs::get("assets/common/logo.svg")` [plugins/builtin/source/content/views/view_about.cpp:104-105](). Clicking it 10 times triggers the hidden `PopupEE` easter egg, which renders a custom sine-wave point grid using `ImDrawList` and unlocks animation frames [plugins/builtin/source/content/views/view_about.cpp:24-78, 108-116]().
- **Donation Links**: Renders clickable badges for GitHub Sponsors, Ko-Fi, and PayPal using textures loaded from `romfs` [plugins/builtin/source/content/views/view_about.cpp:142-157]().

Sources: [plugins/builtin/source/content/views/view_about.cpp:24-157]()

---

## 2. Content Store Architecture & Implementation (`ViewStore`)

The Content Store is implemented as `ViewStore` (inheriting from `View::Floating`) and allows users to browse and install community-created extensions, patterns, magic files, nodes, encodings, disassemblers, constants, themes, and YARA rules [plugins/builtin/source/content/views/view_store.cpp:30-53](), [plugins/builtin/include/content/views/view_store.hpp:40-40]().

### Store Data Flow & Code Execution Path

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User Clicks Extras -> Content Store"]
    end

    subgraph "Code Entity Space"
        UserAction -->|"ViewStore::ViewStore()"| MenuReg["plugins/builtin/source/content/views/view_store.cpp"]
        MenuReg -->|"StoreApi::get()"| StoreApiImpl["lib/libimhex/source/api/http/store_api.cpp"]
        StoreApiImpl -->|"HttpRequest('GET', ImHexApiURL + '/store')"| HttpCore["lib/libimhex/source/helpers/http_requests.cpp"]
        HttpCore -->|"parseStore()"| JsonParse["nlohmann::json parse"]
        JsonParse -->|"StoreApi::Store categories"| DrawStore["ViewStore::drawTab()"]
        DrawStore -->|"download()"| FileWrite["wolv::io::File & DefaultPath write"]
    end
```

Sources: [plugins/builtin/source/content/views/view_store.cpp:30-63](), [lib/libimhex/source/api/http/store_api.cpp:23-80](), [lib/libimhex/source/helpers/http_requests.cpp:1-64]()

### Store Categories & Default Paths

During initialization, `ViewStore` registers multiple categories mapping UI tabs to default file storage paths managed by `hex::paths` [plugins/builtin/source/content/views/view_store.cpp:38-53]():

| Tab Unlocalized Name | Request Name | Target Default Path (`paths::impl::DefaultPath`) | Post-Download Action |
|----------------------|--------------|--------------------------------------------------|----------------------|
| `hex.builtin.view.store.tab.patterns` | `patterns` | `&paths::Patterns` | None |
| `hex.builtin.view.store.tab.includes` | `includes` | `&paths::PatternsInclude` | None |
| `hex.builtin.view.store.tab.magic` | `magic` | `&paths::Magic` | `magic::compile()` [plugins/builtin/source/content/views/view_store.cpp:40-42]() |
| `hex.builtin.view.store.tab.nodes` | `nodes` | `&paths::Nodes` | None |
| `hex.builtin.view.store.tab.encodings` | `encodings` | `&paths::Encodings` | None |
| `hex.builtin.view.store.tab.disassemblers` | `disassemblers` | `&paths::Disassemblers` | None |
| `hex.builtin.view.store.tab.constants` | `constants` | `&paths::Constants` | None |
| `hex.builtin.view.store.tab.themes` | `themes` | `&paths::Themes` | Register via `ThemeManager::addTheme()` [plugins/builtin/source/content/views/view_store.cpp:47-51]() |
| `hex.builtin.view.store.tab.yara` | `yara` | `&paths::Yara` | None |

Sources: [plugins/builtin/source/content/views/view_store.cpp:38-53]()

### Metadata Verification and Update Detection

When displaying store entries, `updateEntryMetadata()` scans the local writable directories for each category [plugins/builtin/source/content/views/view_store.cpp:66-71]():
1. Checks if the target filename exists locally (`wolv::io::fs::exists`) [plugins/builtin/source/content/views/view_store.cpp:71-71]().
2. Reads the local file bytes and calculates its SHA-256 hash (`crypt::sha256`) [plugins/builtin/source/content/views/view_store.cpp:74-77]().
3. Compares the local file hash against the remote hash from the store index (`storeEntry.hash`) to determine if an update is available (`storeEntry.hasUpdate`) [plugins/builtin/source/content/views/view_store.cpp:79-82]().
4. Determines if the path is system-managed (read-only) vs user-editable (`fs::isPathWritable`) [plugins/builtin/source/content/views/view_store.cpp:83-83]().

Sources: [plugins/builtin/source/content/views/view_store.cpp:66-91]()

---

## 3. Network APIs (`StoreApi`, `TipsApi`, and `HttpRequest`)

The content store and related network features rely on dedicated API helper classes located in `lib/libimhex/source/api/http/`:

- **`StoreApi` (`store_api.hpp` / `store_api.cpp`)**: Manages fetching and caching the JSON store manifest from `ImHexApiURL + "/store"` [lib/libimhex/source/api/http/store_api.cpp:101-102](). It handles thread synchronization using `std::mutex`, `std::condition_variable`, and shared futures (`StoreApi::Request`) to prevent duplicate simultaneous network requests [lib/libimhex/source/api/http/store_api.cpp:23-139]().
- **`TipsApi` (`tips_api.hpp` / `tips_api.cpp`)**: Fetches startup tips and notifications from backend APIs for display on the welcome screen.
- **`HttpRequest` (`http_requests.hpp` / `http_requests_native.cpp`)**: Provides a unified HTTP wrapper leveraging `libcurl` on native platforms (or Emscripten fetch API on Web) supporting asynchronous execution (`std::async`), progress reporting callbacks, headers, and file uploads/downloads [lib/libimhex/include/hex/helpers/http_requests.hpp:24-195](), [lib/libimhex/source/helpers/http_requests_native.cpp:29-115]().

Sources: [lib/libimhex/include/hex/helpers/http_requests.hpp:24-195](), [lib/libimhex/source/api/http/store_api.cpp:23-139](), [tests/helpers/source/net.cpp:11-52]()

---

# Page: Data Processor View

# Data Processor View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/achievement_manager.hpp](lib/libimhex/include/hex/api/achievement_manager.hpp)
- [lib/libimhex/include/hex/api/content_registry/data_inspector.hpp](lib/libimhex/include/hex/api/content_registry/data_inspector.hpp)
- [lib/libimhex/include/hex/data_processor/node.hpp](lib/libimhex/include/hex/data_processor/node.hpp)
- [lib/libimhex/include/hex/helpers/patches.hpp](lib/libimhex/include/hex/helpers/patches.hpp)
- [lib/libimhex/include/hex/helpers/utils.hpp](lib/libimhex/include/hex/helpers/utils.hpp)
- [lib/libimhex/source/api/achievement_manager.cpp](lib/libimhex/source/api/achievement_manager.cpp)
- [lib/libimhex/source/data_processor/node.cpp](lib/libimhex/source/data_processor/node.cpp)
- [lib/libimhex/source/helpers/patches.cpp](lib/libimhex/source/helpers/patches.cpp)
- [lib/libimhex/source/helpers/utils.cpp](lib/libimhex/source/helpers/utils.cpp)
- [main/updater/source/main.cpp](main/updater/source/main.cpp)
- [plugins/builtin/include/content/views/view_data_inspector.hpp](plugins/builtin/include/content/views/view_data_inspector.hpp)
- [plugins/builtin/include/content/views/view_data_processor.hpp](plugins/builtin/include/content/views/view_data_processor.hpp)
- [plugins/builtin/include/content/views/view_tools.hpp](plugins/builtin/include/content/views/view_tools.hpp)
- [plugins/builtin/source/content/achievements.cpp](plugins/builtin/source/content/achievements.cpp)
- [plugins/builtin/source/content/data_inspector.cpp](plugins/builtin/source/content/data_inspector.cpp)
- [plugins/builtin/source/content/data_processor_nodes.cpp](plugins/builtin/source/content/data_processor_nodes.cpp)
- [plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp](plugins/builtin/source/content/data_processor_nodes/basic_nodes.cpp)
- [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp](plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp)
- [plugins/builtin/source/content/tools_entries.cpp](plugins/builtin/source/content/tools_entries.cpp)
- [plugins/builtin/source/content/views/view_data_inspector.cpp](plugins/builtin/source/content/views/view_data_inspector.cpp)
- [plugins/builtin/source/content/views/view_data_processor.cpp](plugins/builtin/source/content/views/view_data_processor.cpp)
- [plugins/builtin/source/content/views/view_tools.cpp](plugins/builtin/source/content/views/view_tools.cpp)
- [plugins/ui/source/ui/pattern_value_editor.cpp](plugins/ui/source/ui/pattern_value_editor.cpp)
- [tests/helpers/source/utils.cpp](tests/helpers/source/utils.cpp)

</details>



The Data Processor is a node-based visual programming system within ImHex designed for complex data manipulation and transformation. It allows users to create chains of operations—such as decryption, decompression, arithmetic, and logical filtering—and apply the results directly back to the Hex Editor via the provider overlay system.

## Overview and Execution Model

The Data Processor operates on a **pull-based execution model**. Unlike push systems where data flows from source to destination, the Data Processor begins execution at "End Nodes" (nodes that produce an output side-effect, like a data overlay) and requests data from their inputs. This triggers a recursive chain of `process()` calls up the graph.

### Key Characteristics
*   **Lazy Evaluation**: Only nodes required to produce the final output are processed.
*   **Recursion Detection**: The system tracks processed inputs during a single execution pass to prevent infinite loops via `m_processedInputs` [lib/libimhex/source/data_processor/node.cpp:188-192]().
*   **Threaded Execution**: Evaluations are typically offloaded to background tasks using `TaskHolder m_evaluationTask` to keep the UI responsive [plugins/builtin/include/content/views/view_data_processor.hpp:85]().
*   **Interruption Support**: Long-running evaluations can be halted using `Node::interrupt()`, which sets a global atomic flag checked during input processing [lib/libimhex/source/data_processor/node.cpp:193-197]().

### Data Flow Architecture

The following diagram illustrates the relationship between the UI View, the underlying Node logic, and the Hex Editor.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "UI Layer (ViewDataProcessor)"
        VDP["ViewDataProcessor"]
        WS["Workspace"]
    end

    subgraph "Execution Engine (hex::dp)"
        Node["dp::Node"]
        Attr["dp::Attribute"]
        Link["dp::Link"]
    end

    subgraph "Data Integration"
        Overlay["prv::Overlay"]
        Provider["prv::Provider"]
    end

    VDP -->|manages| WS
    WS -->|contains| Node
    WS -->|contains| Link
    Node -->|owns| Attr
    Link -->|connects| Attr
    Node -.->|writes to| Overlay
    Overlay -.->|shadows| Provider
```
Sources: [plugins/builtin/include/content/views/view_data_processor.hpp:18-86](), [lib/libimhex/include/hex/data_processor/node.hpp:24-119]()

## Implementation Details

### The Node Class (`dp::Node`)
The base class for all processing units is `dp::Node`. Every node has a unique ID, a set of input/output attributes, and a `process()` method that must be implemented by concrete types.

*   **Input/Output Handling**: Nodes retrieve data using helper methods like `getBufferOnInput(index)` which automatically triggers the processing of the connected upstream node [lib/libimhex/source/data_processor/node.cpp:25-41]().
*   **Error Handling**: If an operation fails (e.g., division by zero, invalid buffer size), nodes call `throwNodeError()`, which throws a `NodeError` exception containing the node pointer and an error message [lib/libimhex/source/data_processor/node.cpp:156-158]().
*   **Provider Access**: Nodes can interact with the current data provider. For example, `NodeReadData` uses `ImHexApi::Provider::get()->readRaw()` to fetch bytes for processing [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:30-47]().

### Attribute System (`dp::Attribute`)
Attributes represent the connection points (pins) on a node.
*   **Types**: Supported types include `Integer` (i128), `Float` (double), and `Buffer` (std::vector<u8>) [lib/libimhex/include/hex/data_processor/attribute.hpp:17-21]().
*   **IOType**: Defines whether the pin is an `In` (sink) or `Out` (source) [lib/libimhex/include/hex/data_processor/attribute.hpp:23-26]().

### Workspace Management
The `ViewDataProcessor::Workspace` struct encapsulates the state of a node graph, including the `ImNodesContext`, the list of nodes, links, and any active data overlays [plugins/builtin/include/content/views/view_data_processor.hpp:20-40]().

Sources: [lib/libimhex/include/hex/data_processor/node.hpp:24-119](), [lib/libimhex/include/hex/data_processor/attribute.hpp:15-72](), [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:22-47]()

## Integration with Hex Editor

The Data Processor integrates with the Hex Editor through the **Overlay System**. When a node graph is executed, specific nodes take the processed buffers and register them as `hex::prv::Overlay` objects.

1.  **Overlay Creation**: The `Workspace` maintains a list of `dataOverlays` [plugins/builtin/include/content/views/view_data_processor.hpp:38]().
2.  **Data Application**: Nodes like `NodeWriteData` call `setOverlayData(address, data)` to map processed results to specific memory regions in the current provider [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:49-69]().
3.  **Visual Feedback**: The Hex Editor detects these overlays and renders the transformed data. Modifying data via the processor can also trigger achievements, such as `hex.builtin.achievement.data_processor.modify_data` [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:64]().

**Entity Interaction: Processing to Overlay**
```mermaid
sequenceDiagram
    participant V as ViewDataProcessor
    participant N as NodeWriteData
    participant O as prv::Overlay
    participant P as prv::Provider

    V->>N: process()
    Note over N: Pulls data from inputs...
    N->>N: Transform Data
    N->>N: setOverlayData(address, result)
    Note right of N: calls m_overlay->setAddress()
    N->>O: Update data buffer
    O->>P: Register Overlay
    Note over P: Hex Editor now displays<br/>Overlay data instead of original
```
Sources: [lib/libimhex/source/data_processor/node.cpp:148-154](), [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:49-69](), [plugins/builtin/include/content/views/view_data_processor.hpp:35-40]()

## Custom Nodes and Extensibility

ImHex allows users to define **Custom Nodes**, which are nested workspaces. A custom node behaves like a single node in a parent graph but contains its own internal node graph.

*   **`NodeCustomInput`**: Defines an input pin for the custom node. It supports Integer, Float, and Buffer types, passing data from the parent graph into the internal workspace [plugins/builtin/source/content/views/view_data_processor.cpp:31-104]().
*   **`NodeCustomOutput`**: Defines an output pin. It captures data from the internal workspace to be used by the parent graph [plugins/builtin/source/content/views/view_data_processor.cpp:109-182]().
*   **`NodeCustom`**: The wrapper node that manages the sub-workspace and synchronizes attributes based on the internal `NodeCustomInput` and `NodeCustomOutput` instances found in its workspace [plugins/builtin/source/content/views/view_data_processor.cpp:185-188]().

### Node Categories
Nodes are registered via `registerDataProcessorNodes()` and grouped into functional categories [plugins/builtin/source/content/data_processor_nodes.cpp:5-13]():

| Category | Purpose |
| :--- | :--- |
| **Basic** | Constants, Buffer literals, and Provider access (Read/Write/Size) [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:22-84](). |
| **Logic** | Comparisons and boolean algebra. |
| **Math** | Arithmetic operations (Add, Sub, Mul, Div). |
| **Control** | If/Else, multiplexers. |
| **Decode** | Base64, Hex, and other encoding/decoding schemes. |
| **Casting** | Converting between types, e.g., `NodeCastIntegerToBuffer` and `NodeCastBufferToInteger` [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:115-172](). |

Sources: [plugins/builtin/source/content/data_processor_nodes.cpp:5-13](), [plugins/builtin/source/content/views/view_data_processor.cpp:31-188](), [plugins/builtin/source/content/data_processor_nodes/other_nodes.cpp:1-172]()

## Workspace Persistence

Workspaces are serialized to and from JSON for storage in project files or standalone `.hexws` files. While `WorkspaceManager` handles high-level application workspaces [lib/libimhex/source/api/workspace_manager.cpp:22-36](), the Data Processor has specific serialization logic.
*   **Serialization**: `ViewDataProcessor::saveNodes()` iterates through the workspace, calling `store()` on each node to save its internal state (e.g., constant values, selected types) [plugins/builtin/include/content/views/view_data_processor.hpp:50]().
*   **Deserialization**: `ViewDataProcessor::loadNodes()` reconstructs the graph, restores links, and re-initializes node attributes via `load()` [plugins/builtin/include/content/views/view_data_processor.hpp:53]().

Sources: [plugins/builtin/include/content/views/view_data_processor.hpp:49-53](), [plugins/builtin/source/content/views/view_data_processor.cpp:82-97](), [lib/libimhex/source/api/workspace_manager.cpp:77-109]()

---

# Page: Analysis & Information Views

# Analysis & Information Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/data_formatter.hpp](lib/libimhex/include/hex/api/content_registry/data_formatter.hpp)
- [lib/libimhex/include/hex/api/content_registry/hashes.hpp](lib/libimhex/include/hex/api/content_registry/hashes.hpp)
- [lib/libimhex/include/hex/helpers/magic.hpp](lib/libimhex/include/hex/helpers/magic.hpp)
- [lib/libimhex/include/hex/providers/concatenated_provider.hpp](lib/libimhex/include/hex/providers/concatenated_provider.hpp)
- [lib/libimhex/source/helpers/magic.cpp](lib/libimhex/source/helpers/magic.cpp)
- [lib/libimhex/source/providers/concatenated_provider.cpp](lib/libimhex/source/providers/concatenated_provider.cpp)
- [plugins/builtin/include/content/helpers/diagrams.hpp](plugins/builtin/include/content/helpers/diagrams.hpp)
- [plugins/builtin/include/content/providers/command_provider.hpp](plugins/builtin/include/content/providers/command_provider.hpp)
- [plugins/builtin/include/content/views/view_information.hpp](plugins/builtin/include/content/views/view_information.hpp)
- [plugins/builtin/source/content/data_information_sections.cpp](plugins/builtin/source/content/data_information_sections.cpp)
- [plugins/builtin/source/content/views/fullscreen/view_fullscreen_file_info.cpp](plugins/builtin/source/content/views/fullscreen/view_fullscreen_file_info.cpp)
- [plugins/builtin/source/content/views/view_information.cpp](plugins/builtin/source/content/views/view_information.cpp)
- [plugins/diffing/include/content/views/view_diff.hpp](plugins/diffing/include/content/views/view_diff.hpp)
- [plugins/diffing/romfs/lang/en_US.json](plugins/diffing/romfs/lang/en_US.json)
- [plugins/diffing/source/content/views/view_diff.cpp](plugins/diffing/source/content/views/view_diff.cpp)
- [plugins/hashes/include/content/views/view_hashes.hpp](plugins/hashes/include/content/views/view_hashes.hpp)
- [plugins/hashes/romfs/lang/en_US.json](plugins/hashes/romfs/lang/en_US.json)
- [plugins/hashes/source/content/hashes.cpp](plugins/hashes/source/content/hashes.cpp)
- [plugins/hashes/source/content/views/view_hashes.cpp](plugins/hashes/source/content/views/view_hashes.cpp)
- [plugins/yara_rules/CMakeLists.txt](plugins/yara_rules/CMakeLists.txt)
- [plugins/yara_rules/include/content/views/view_yara.hpp](plugins/yara_rules/include/content/views/view_yara.hpp)
- [plugins/yara_rules/include/content/yara_rule.hpp](plugins/yara_rules/include/content/yara_rule.hpp)
- [plugins/yara_rules/romfs/lang/de_DE.json](plugins/yara_rules/romfs/lang/de_DE.json)
- [plugins/yara_rules/romfs/lang/en_US.json](plugins/yara_rules/romfs/lang/en_US.json)
- [plugins/yara_rules/source/content/data_information_sections.cpp](plugins/yara_rules/source/content/data_information_sections.cpp)
- [plugins/yara_rules/source/content/views/view_yara.cpp](plugins/yara_rules/source/content/views/view_yara.cpp)
- [plugins/yara_rules/source/content/yara_rule.cpp](plugins/yara_rules/source/content/yara_rule.cpp)
- [plugins/yara_rules/source/plugin_yara.cpp](plugins/yara_rules/source/plugin_yara.cpp)

</details>



The Analysis and Information systems in ImHex provide high-level insights into binary data, ranging from statistical properties (such as byte distribution and digram diagrams) to semantic identification (`libmagic`), cryptographic hashes, diffing, and YARA rule scanning. These features are exposed via dedicated views and modular sections within the `ViewInformation` framework.

## Information View Framework

The `ViewInformation` class acts as a container for modular `InformationSection` implementations [plugins/builtin/include/content/views/view_information.hpp:14-45](). It manages asynchronous analysis execution through background tasks and provides a unified UI for setting analysis regions and configuring individual analyzer sections.

### Implementation Details
- **View Class**: `ViewInformation` inherits from `View::Scrolling` [plugins/builtin/source/content/views/view_information.cpp:18]().
- **Data Storage**: Uses `PerProvider<AnalysisData>` to maintain separate analysis results and configuration states for each open provider [plugins/builtin/include/content/views/view_information.hpp:48]().
- **Configuration Persistence**: Implements `FileBackedProviderData<InformationConfig>` to serialize and deserialize section parameters to `.hexinfo` files [plugins/builtin/source/content/views/view_information.cpp:19-62]().
- **Lifecycle & Synchronization**: Sections are instantiated via constructor callbacks registered in `ContentRegistry::DataInformation::impl::getInformationSectionConstructors()` [plugins/builtin/source/content/views/view_information.cpp:31-33]().

### Analysis Pipeline Flow

The analysis pipeline is coordinated asynchronously using `TaskManager`:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTrigger["User clicks analyze or opens information view"]
    end

    subgraph "Code Entity Space"
        ViewInfo["hex::plugin::builtin::ViewInformation"]
        TMan["hex::TaskManager"]
        Sec["hex::ContentRegistry::DataInformation::InformationSection"]
        
        UserTrigger --> ViewInfo [plugins/builtin/source/content/views/view_information.cpp:80]
        ViewInfo -- "1. createTask()" --> TMan [plugins/builtin/source/content/views/view_information.cpp:93]
        TMan -- "2. process()" --> Sec [plugins/builtin/source/content/views/view_information.cpp:104]
        Sec -- "3. markValid()" --> ViewInfo [plugins/builtin/source/content/views/view_information.cpp:107]
    end
```

Sources: [plugins/builtin/source/content/views/view_information.cpp:17-121](), [plugins/builtin/include/content/views/view_information.hpp:14-51]()

## Data Analysis Sections & File Identification

ImHex includes several built-in analysis sections that register themselves with the `DataInformation` registry.

### File Identification (libmagic)
The `InformationMagic` section relies on the `libmagic` wrapper to perform signature-based file recognition [plugins/builtin/source/content/data_information_sections.cpp:73-90]().
- **Database Compilation**: Invokes `magic::compile()` to compile signature files from `paths::Magic` [plugins/libimhex/source/helpers/magic.cpp:41-109]().
- **Semantic Metadata**: Retrieves description strings, MIME types, Apple Creator types, and file extensions using `magic::getDescription()` and related functions [plugins/builtin/source/content/data_information_sections.cpp:87-90]().
- **Pattern Integration**: Scans for compatible Pattern Language files using `magic::findViablePatterns()` and executes custom helper functions like `get_data_description` if present [plugins/builtin/source/content/data_information_sections.cpp:93-113]().

Sources: [plugins/builtin/source/content/data_information_sections.cpp:73-123](), [lib/libimhex/source/helpers/magic.cpp:41-109](), [lib/libimhex/include/hex/helpers/magic.hpp:18-48]()

## Statistical Diagrams

ImHex utilizes specialized visualization helpers alongside `implot` to render statistical diagrams of binary content.

### Digrams and Markov Chains
The `DiagramDigram` class calculates sequential byte relationships ($byte_n$ vs $byte_{n+1}$) [plugins/builtin/include/content/helpers/diagrams.hpp:123-144]().
- **Texture Generation**: Builds a $256 \times 256$ texture where each pixel coordinate $(x, y)$ represents the transition frequency from byte $x$ to byte $y$ [plugins/builtin/include/content/helpers/diagrams.hpp:130-146]().
- **Sampling**: For large data blocks, `impl::getSampleSelection()` samples randomized regions to ensure responsiveness without processing every single byte linearly [plugins/builtin/include/content/helpers/diagrams.hpp:46-82]().

Sources: [plugins/builtin/include/content/helpers/diagrams.hpp:24-189]()

## Hashes View

The `ViewHashes` component computes and displays cryptographic checksums (such as CRC, MD5, SHA families) over selected regions of a provider [plugins/hashes/include/content/views/view_hashes.hpp]().
- **Event Handling**: Subscribes to `EventRegionSelected` to instantly recalculate hashes when the user modifies selection boundaries [plugins/hashes/source/content/views/view_hashes.cpp:81-88]().
- **Tooltips**: Integrates with `ImHexApi::HexEditor::addTooltipProvider()` to show live hash summaries in a tooltip when holding `Shift` over data selections [plugins/hashes/source/content/views/view_hashes.cpp:90-135]().

### Hashing System Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSelect["User selects region in hex editor"]
    end

    subgraph "Code Entity Space"
        EvtSel["hex::EventRegionSelected"]
        VHash["hex::plugin::hashes::ViewHashes"]
        CRHash["hex::ContentRegistry::Hashes"]
        HashLib["HashFactory / hex::crypt"]

        UserSelect --> EvtSel
        EvtSel -- "Trigger" --> VHash [plugins/hashes/source/content/views/view_hashes.cpp:81]
        VHash -- "1. getHashes()" --> CRHash [plugins/hashes/source/content/views/view_hashes.cpp:159]
        VHash -- "2. update()" --> HashLib [plugins/hashes/source/content/hashes.cpp:92]
        HashLib -- "3. Return Hash Bytes" --> VHash [plugins/hashes/source/content/hashes.cpp:100]
    end
```

Sources: [plugins/hashes/source/content/views/view_hashes.cpp:71-156](), [plugins/hashes/source/content/hashes.cpp:45-159]()

## Diffing View

The `ViewDiff` component provides side-by-side data comparison between two active providers [plugins/diffing/include/content/views/view_diff.hpp]().
- **Algorithms**: Supports algorithms such as the simple byte-by-byte comparison and Myers's bit-vector algorithm to compute difference trees [plugins/diffing/source/content/views/view_diff.cpp:121-152]().
- **Highlighting**: Uses `setBackgroundHighlightCallback` on embedded hex editor instances to colorize mismatched regions, insertions, and deletions based on `DifferenceType` [plugins/diffing/source/content/views/view_diff.cpp:44-45, 165-180]().

Sources: [plugins/diffing/source/content/views/view_diff.cpp:23-180]()

## YARA Rule Scanning Integration

The YARA plugin provides advanced pattern and rule scanning through `InformationAdvancedFileInformation` [plugins/yara_rules/source/content/data_information_sections.cpp:17]().
- **Rule Matching**: Iterates over signature paths in `paths::YaraAdvancedAnalysis`, parsing YARA rule files via `YaraRule` and matching them against provider regions [plugins/yara_rules/source/content/data_information_sections.cpp:32-44]().
- **Categorization**: Groups matched rules by metadata categories for structured presentation in the information view UI [plugins/yara_rules/source/content/data_information_sections.cpp:47-53]().

Sources: [plugins/yara_rules/source/content/data_information_sections.cpp:17-58](), [plugins/yara_rules/source/content/views/view_yara.cpp:20-86]()

---

# Page: Find, Bookmarks & Tools

# Find, Bookmarks & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/builtin/include/content/views/view_bookmarks.hpp](plugins/builtin/include/content/views/view_bookmarks.hpp)
- [plugins/builtin/include/content/views/view_command_palette.hpp](plugins/builtin/include/content/views/view_command_palette.hpp)
- [plugins/builtin/include/content/views/view_find.hpp](plugins/builtin/include/content/views/view_find.hpp)
- [plugins/builtin/include/content/views/view_patches.hpp](plugins/builtin/include/content/views/view_patches.hpp)
- [plugins/builtin/include/content/views/view_settings.hpp](plugins/builtin/include/content/views/view_settings.hpp)
- [plugins/builtin/source/content/command_palette_commands.cpp](plugins/builtin/source/content/command_palette_commands.cpp)
- [plugins/builtin/source/content/tools/ascii_table.cpp](plugins/builtin/source/content/tools/ascii_table.cpp)
- [plugins/builtin/source/content/tools/base_converter.cpp](plugins/builtin/source/content/tools/base_converter.cpp)
- [plugins/builtin/source/content/tools/byte_swapper.cpp](plugins/builtin/source/content/tools/byte_swapper.cpp)
- [plugins/builtin/source/content/tools/euclidean_alg.cpp](plugins/builtin/source/content/tools/euclidean_alg.cpp)
- [plugins/builtin/source/content/tools/file_tool_combiner.cpp](plugins/builtin/source/content/tools/file_tool_combiner.cpp)
- [plugins/builtin/source/content/tools/file_tool_shredder.cpp](plugins/builtin/source/content/tools/file_tool_shredder.cpp)
- [plugins/builtin/source/content/tools/file_tool_splitter.cpp](plugins/builtin/source/content/tools/file_tool_splitter.cpp)
- [plugins/builtin/source/content/tools/graphing_calc.cpp](plugins/builtin/source/content/tools/graphing_calc.cpp)
- [plugins/builtin/source/content/tools/math_eval.cpp](plugins/builtin/source/content/tools/math_eval.cpp)
- [plugins/builtin/source/content/tools/multiplication_decoder.cpp](plugins/builtin/source/content/tools/multiplication_decoder.cpp)
- [plugins/builtin/source/content/tools/perms_calc.cpp](plugins/builtin/source/content/tools/perms_calc.cpp)
- [plugins/builtin/source/content/tools/regex_replacer.cpp](plugins/builtin/source/content/tools/regex_replacer.cpp)
- [plugins/builtin/source/content/views/view_bookmarks.cpp](plugins/builtin/source/content/views/view_bookmarks.cpp)
- [plugins/builtin/source/content/views/view_command_palette.cpp](plugins/builtin/source/content/views/view_command_palette.cpp)
- [plugins/builtin/source/content/views/view_find.cpp](plugins/builtin/source/content/views/view_find.cpp)
- [plugins/builtin/source/content/views/view_patches.cpp](plugins/builtin/source/content/views/view_patches.cpp)

</details>



This page documents the search capabilities (`ViewFind`), the persistent annotation system (`ViewBookmarks`), the change tracking and patches view (`ViewPatches`), and the built-in utility tools panel integrated into ImHex. These features allow users to locate specific data patterns, document findings, inspect modifications, and perform common reverse engineering tasks without leaving the application.

---

## 1. Find View (`ViewFind`)

The `ViewFind` component is a multi-modal search engine capable of scanning active data providers for various patterns. It is implemented as a `View::Window` [plugins/builtin/source/content/views/view_find.cpp:29]() and integrates directly with the Hex Editor for background highlighting and tooltips.

### Search Modes & Settings
The search engine supports several distinct search modes defined within the `SearchSettings::Mode` enum [plugins/builtin/include/content/views/view_find.hpp:49-56]():

| Mode | Description | Implementation Function |
| :--- | :--- | :--- |
| **Strings** | Scans for sequences of printable characters (ASCII, UTF-8, UTF-16) with configurable constraints (lengths, character sets, null termination) [plugins/builtin/include/content/views/view_find.hpp:60-72]() | `searchStrings()` [plugins/builtin/include/content/views/view_find.hpp:128]() |
| **Sequence** | Searches for a specific literal byte or character sequence [plugins/builtin/include/content/views/view_find.hpp:74-79]() | `searchSequence()` [plugins/builtin/include/content/views/view_find.hpp:129]() |
| **Regex** | Uses `boost::regex` to perform complex regular expression matching over the binary stream [plugins/builtin/include/content/views/view_find.hpp:81-88]() | `searchRegex()` [plugins/builtin/include/content/views/view_find.hpp:130]() |
| **Binary Pattern** | Matches byte patterns containing wildcards and bitmasking (e.g., `AA ?? BB`) [plugins/builtin/include/content/views/view_find.hpp:90-94]() | `searchBinaryPattern()` [plugins/builtin/include/content/views/view_find.hpp:131]() |
| **Value** | Searches for numeric types (signed/unsigned integers, floating-point numbers) with support for endianness, alignment, and numerical ranges [plugins/builtin/include/content/views/view_find.hpp:96-107]() | `searchValue()` [plugins/builtin/include/content/views/view_find.hpp:132]() |
| **Constants** | Searches for known magic numbers and constants [plugins/builtin/include/content/views/view_find.hpp:109-111]() | `searchConstants()` [plugins/builtin/include/content/views/view_find.hpp:133]() |

Sources: [plugins/builtin/source/content/views/view_find.cpp:29-146](), [plugins/builtin/include/content/views/view_find.hpp:27-142]()

### Search Architecture & Data Flow
Searches are executed asynchronously via a `TaskHolder m_searchTask` to prevent freezing the UI thread [plugins/builtin/include/content/views/view_find.hpp:118](). Search results (`FindOccurrence`) are indexed into a `wolv::container::IntervalTree` (`OccurrenceTree`) per provider to enable fast spatial and overlap queries [plugins/builtin/include/content/views/view_find.hpp:115-120]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        VF["ViewFind Class"]
        ST["m_searchTask (TaskHolder)"]
        OT["m_occurrenceTree (OccurrenceTree)"]
        HS["HexEditor::addBackgroundHighlightingProvider"]
        TP["HexEditor::addTooltipProvider"]
    end

    subgraph "Natural Language Space"
        Search["Async Search Execution"]
        Results["Occurrence Interval Tree"]
        UI["Hex Editor Visual Rendering"]
    end

    VF -->|Spawns| ST
    ST -->|Populates| OT
    OT -->|Queried by| HS
    OT -->|Queried by| TP
    Search -.-> ST
    Results -.-> OT
    UI -.-> HS
```
Sources: [plugins/builtin/source/content/views/view_find.cpp:33-109](), [plugins/builtin/include/content/views/view_find.hpp:19-25](), [plugins/builtin/include/content/views/view_find.hpp:115-123]()

### Integration with Hex Editor
- **Highlighting**: `ViewFind` registers a background highlighting provider with `ImHexApi::HexEditor::addBackgroundHighlightingProvider` that queries `m_occurrenceTree` for address ranges and applies custom highlight colors [plugins/builtin/source/content/views/view_find.cpp:33-44]().
- **Tooltips**: Hovering over a matched region in the hex editor invokes `addTooltipProvider`, which decodes the value and formats it, showing demangled symbol names if applicable via `trace::demangle()` when holding `Shift` [plugins/builtin/source/content/views/view_find.cpp:46-109]().
- **Find Selection**: A command menu item (`CTRLCMD + SHIFT + F`) encodes the current hex editor selection into a binary pattern and executes an immediate search [plugins/builtin/source/content/views/view_find.cpp:121-146]().

Sources: [plugins/builtin/source/content/views/view_find.cpp:33-146](), [plugins/builtin/include/content/views/view_find.hpp:19-25]()

---

## 2. Bookmarks View (`ViewBookmarks`)

The Bookmarks system allows users to annotate specific memory or file regions. Bookmarks are persistent and stored within ImHex project files using the `FileBackedProviderData` template [plugins/builtin/include/content/views/view_bookmarks.hpp:47]().

### Core Components & Serialization
- **`ImHexApi::Bookmarks::Entry`**: The primary structure containing the region boundaries, display name, comment string, color code, lock state, and unique identifier [plugins/builtin/source/content/views/view_bookmarks.cpp:55-62]().
- **Storage Format**: Bookmarks are serialized and deserialized using custom functions (`encodeBookmarks` / `decodeBookmarks`) and saved with the `.hexbm` extension [plugins/builtin/source/content/views/view_bookmarks.cpp:28-35]().
- **Comments Rendering**: Comments support Markdown formatting rendered via `ui::Markdown` [plugins/builtin/source/content/views/view_bookmarks.cpp:64]().

### Event-Driven Communication
`ViewBookmarks` integrates tightly with ImHex's event system to handle external bookmark requests:
- **`RequestAddBookmark`**: Subscribed to listen for programmatic requests to create a bookmark at a given `Region` with metadata [plugins/builtin/source/content/views/view_bookmarks.cpp:42-70]().
- **`RequestRemoveBookmark`**: Handles bookmark deletion requests by entry ID [plugins/builtin/source/content/views/view_bookmarks.cpp:72-77]().
- **`EventBookmarkCreated` & `EventHighlightingChanged`**: Posted upon bookmark creation to notify other systems and trigger editor view refreshes [plugins/builtin/source/content/views/view_bookmarks.cpp:68-69]().

Sources: [plugins/builtin/source/content/views/view_bookmarks.cpp:26-95](), [plugins/builtin/include/content/views/view_bookmarks.hpp:13-49]()

---

## 3. Patches View (`ViewPatches`)

The Patches view (`ViewPatches`) tracks all modifications, insertions, and deletions made to a data provider via the undo/redo stack [plugins/builtin/source/content/views/view_patches.cpp:19-104]().

### Implementation & Data Flow
- **Event Listeners**: Subscribes to `EventProviderDataModified`, `EventProviderDataInserted`, and `EventProviderDataRemoved` to push corresponding operations (`undo::OperationWrite`, `undo::OperationInsert`, `undo::OperationRemove`) into the provider's undo stack [plugins/builtin/source/content/views/view_patches.cpp:52-71]().
- **Foreground Highlighting**: Registers a foreground highlighting provider (`ImHexApi::HexEditor::addForegroundHighlightingProvider`) that checks modified addresses against `m_modifiedAddresses` and paints them using `ImGuiCustomCol_Patches` [plugins/builtin/source/content/views/view_patches.cpp:26-44]().
- **State Synchronization**: Listens to `EventProviderSaved` to reset the baseline of saved operations and clear tracked modified address sets [plugins/builtin/source/content/views/view_patches.cpp:46-50]().

Sources: [plugins/builtin/source/content/views/view_patches.cpp:17-105](), [plugins/builtin/include/content/views/view_patches.hpp:9-23]()

---

## 4. Built-in Tools Panel & Utilities

ImHex includes a comprehensive suite of reverse-engineering and data-manipulation tools registered via `ContentRegistry::Tools`.

### Tool Window Management & Detachment
Tools can be viewed inside a unified tool panel or detached into standalone floating ImGui windows managed by the layout system [plugins/builtin/source/content/views/view_tools.cpp:58-61]().

### Registered Built-in Tools
Shipped tools within the `builtin` plugin include:
- **Demangler**: Decodes mangled C++ symbol names into readable signatures using `trace::demangle()` [plugins/builtin/source/content/views/view_find.cpp:83]().
- **ASCII Table**: Quick lookup reference table for character encodings and ASCII values.
- **Math Evaluator & Graphing Calculator**: Parses and evaluates mathematical expressions and plots functions [plugins/builtin/source/content/tools/math_eval.cpp](), [plugins/builtin/source/content/tools/graphing_calc.cpp]().
- **Color Picker**: Converts color formats between RGB, Hex, and decimal values.
- **IEEE 754 Decoder**: Visualizes and decodes bit fields of single- and double-precision floating point numbers.
- **File Tools**: Includes utilities for file splitting (`drawFileToolSplitter`), combining, and shredding [plugins/builtin/source/content/tools/file_tool_splitter.cpp:22-146]().
- **Permissions Calculator**: Computes absolute and symbolic UNIX file permission bits (e.g., `setuid`, `setgid`, `sticky`, `rwx`) [plugins/builtin/source/content/tools/perms_calc.cpp:9-62]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        TC["ContentRegistry::Tools"]
        FT["drawFileToolSplitter"]
        PC["drawPermissionsCalculator"]
        TM["TaskManager::createTask"]
    end

    subgraph "Natural Language Space"
        FileSplit["File Splitting Tool"]
        PermCalc["UNIX Permissions Calculator"]
        Async["Background Task Execution"]
    end

    TC -->|Registers| FT
    TC -->|Registers| PC
    FT -->|Spawns| TM
    FileSplit -.-> FT
    PermCalc -.-> PC
    Async -.-> TM
```
Sources: [plugins/builtin/source/content/tools/perms_calc.cpp:9-62](), [plugins/builtin/source/content/tools/file_tool_splitter.cpp:22-146]()

---

# Page: Text Editor Widget

# Text Editor Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/builtin/include/content/text_highlighting/pattern_language.hpp](plugins/builtin/include/content/text_highlighting/pattern_language.hpp)
- [plugins/builtin/source/content/text_highlighting/pattern_language.cpp](plugins/builtin/source/content/text_highlighting/pattern_language.cpp)
- [plugins/ui/CMakeLists.txt](plugins/ui/CMakeLists.txt)
- [plugins/ui/include/ui/line_comment.hpp](plugins/ui/include/ui/line_comment.hpp)
- [plugins/ui/include/ui/text_editor.hpp](plugins/ui/include/ui/text_editor.hpp)
- [plugins/ui/source/ui/text_editor/code_folder.cpp](plugins/ui/source/ui/text_editor/code_folder.cpp)
- [plugins/ui/source/ui/text_editor/editor.cpp](plugins/ui/source/ui/text_editor/editor.cpp)
- [plugins/ui/source/ui/text_editor/highlighter.cpp](plugins/ui/source/ui/text_editor/highlighter.cpp)
- [plugins/ui/source/ui/text_editor/line_comment.cpp](plugins/ui/source/ui/text_editor/line_comment.cpp)
- [plugins/ui/source/ui/text_editor/navigate.cpp](plugins/ui/source/ui/text_editor/navigate.cpp)
- [plugins/ui/source/ui/text_editor/render.cpp](plugins/ui/source/ui/text_editor/render.cpp)
- [plugins/ui/source/ui/text_editor/support.cpp](plugins/ui/source/ui/text_editor/support.cpp)
- [plugins/ui/source/ui/text_editor/utf8.cpp](plugins/ui/source/ui/text_editor/utf8.cpp)
- [tests/helpers/source/line_comment.cpp](tests/helpers/source/line_comment.cpp)

</details>



## Purpose and Scope

The `hex::ui::TextEditor` component is a custom, high-performance text and code editor widget built on top of Dear ImGui. Located in `plugins/ui/` [plugins/ui/CMakeLists.txt:18-25](), it provides robust syntax highlighting, UTF-8 character awareness, multi-cursor support, code folding, line comment toggling, and rich navigation capabilities. It serves as the core editing surface for the Pattern Editor view (`ViewPatternEditor`) and other script or code-oriented views across ImHex.

---

## 1. Core Data Structures & UTF-8 Support

The text editor architecture separates raw data storage, coordinate representation, and layout rendering into distinct classes defined within `TextEditor`.

### Coordinates and Ranges

Locations within the text editor are managed via two-dimensional structures:
- `TextEditor::Coordinates`: Represents a zero-indexed `(m_line, m_column)` coordinate pair [plugins/ui/include/ui/text_editor.hpp:50-75](). Columns correspond to UTF-8 character indices rather than raw byte offsets.
- `TextEditor::Range`: Defines a selection or text span using a start and end `Coordinates` pair [plugins/ui/include/ui/text_editor.hpp:34-109]().
- `TextEditor::Interval`: Represents a contiguous range of line indices [plugins/ui/include/ui/text_editor.hpp:113-132]().

```mermaid
graph TD
    TextEditor["TextEditor"] --> Lines["Lines"]
    Lines --> Line["Line"]
    TextEditor --> Range["Range"]
    Range --> Coordinates["Coordinates"]
    Range --> Interval["Interval"]
    
    subclass TextEditor,Lines,Line,Range,Coordinates,Interval node;
```
*Sources: [plugins/ui/include/ui/text_editor.hpp:29-132]()*, [plugins/ui/source/ui/text_editor/support.cpp:1-201]()

### UTF-8 Character Mapping

Because ImHex handles arbitrary binary data and multi-byte UTF-8 sequences in patterns and headers, `Line` and `TextEditor` implement explicit UTF-8 sequence length calculation and byte-to-column translation functions. `TextEditor::utf8CharLength` inspects the leading byte of a character sequence to determine its byte width [plugins/ui/source/ui/text_editor/utf8.cpp:111-123](). `Line::columnIndex` converts a character column index to a byte string offset [plugins/ui/source/ui/text_editor/utf8.cpp:34-41]().

```
Sources: [plugins/ui/include/ui/text_editor.hpp](), [plugins/ui/source/ui/text_editor/utf8.cpp:34-123]()
```

---

## 2. Rendering Pipeline & ImGui Integration

The rendering engine integrates directly with ImGui's draw lists to render line numbers, text spans with syntax color mappings, and error underlines (`underWavesAt`).

### Line Rendering

The `Line::print` function iterates over the characters of a line, segmenting them by their corresponding syntax color palette index (`PaletteIndex`), and issues unformatted colored text draws using ImGui [plugins/ui/source/ui/text_editor/render.cpp:44-80]().

```cpp
// Conceptual rendering flow in Line::print
drawList->AddRectFilled(...);
if (position.has_value()) {
    TextUnformattedColoredAt(*position, TextEditor::m_palette[(i32) PaletteIndex::LineNumber], ...);
} else {
    TextUnformattedColored(TextEditor::m_palette[(i32) PaletteIndex::LineNumber], ...);
}
```

### Error Markers and Underlines

Diagnostics (such as compiler errors from the Pattern Language runtime) are rendered using wavy underlines via `TextEditor::underWavesAt` [plugins/ui/source/ui/text_editor/render.cpp:143-160]().

```mermaid
graph TD
    TextEditorRender["TextEditor::render"] --> LinePrint["Line::print"]
    LinePrint --> DrawRect["DrawList->AddRectFilled"]
    LinePrint --> TextColor["TextUnformattedColored"]
    TextEditorRender --> Underwaves["TextEditor::underWavesAt"]
    Underwaves --> DrawWaves["DrawList Line Segments"]

    subclass TextEditorRender,LinePrint,DrawRect,TextColor,Underwaves,DrawWaves node;
```
*Sources: [plugins/ui/source/ui/text_editor/render.cpp:44-160]()*

---

## 3. Navigation, Selection & Matching

Navigation methods allow users to jump across lines, search for substrings, and locate matching delimiters.

### Key Navigation Functions

- `TextEditor::jumpToLine(i32 line)` / `jumpToCoords`: Moves the cursor position, updates selections, and ensures the target coordinates are visible in the viewport [plugins/ui/source/ui/text_editor/navigate.cpp:20-34]().
- `Lines::find` / `Lines::rfind`: Performs forward and reverse substring searches across unfolded lines, returning `Coordinates` [plugins/ui/source/ui/text_editor/navigate.cpp:40-70]().
- `TextEditor::moveToMatchedDelimiter(bool select)`: Locates matching bracket or brace pairs (`()`, `[]`, `{}`) and repositions the cursor [plugins/ui/source/ui/text_editor/navigate.cpp:105-130]().

```
Sources: [plugins/ui/source/ui/text_editor/navigate.cpp:20-130]()
```

---

## 4. Syntax Highlighting & Pattern Language Integration

Syntax highlighting is managed via `TextEditor::setEnableHighlighting` [plugins/ui/source/ui/text_editor/highlighter.cpp:14-24]() and `Lines::colorizeRange` [plugins/ui/source/ui/text_editor/highlighter.cpp:104-163]() which tokenizes lines using a provided `LanguageDefinition`.

### Pattern Language Semantic Highlighting

For Pattern Language files, semantic analysis is handled by `IdentifierHighlighter` in the builtin plugin (`[plugins/builtin/include/content/text_highlighting/pattern_language.hpp]()`). It inspects preprocessor tokens, types, variables, and imported headers to apply precise scope-aware coloring [plugins/builtin/source/content/text_highlighting/pattern_language.cpp:93-149]().

```mermaid
graph TD
    PatternEditor["ViewPatternEditor"] --> IdentifierHighlighter["hex::plugin::builtin::IdentifierHighlighter"]
    IdentifierHighlighter --> RequiredInputs["RequiredInputs::setRequiredInputs"]
    RequiredInputs --> ParseAST["pl::PatternLanguage AST & Preprocessor"]
    ParseAST --> ApplyColors["RequiredInputs::applyLinesOfColors"]
    ApplyColors --> TextEditorColor["ui::TextEditor::setColorizedLine"]

    subclass PatternEditor,IdentifierHighlighter,RequiredInputs,ParseAST,ApplyColors,TextEditorColor node;
```
*Sources: [plugins/builtin/include/content/text_highlighting/pattern_language.hpp:11-152]()*, [plugins/builtin/source/content/text_highlighting/pattern_language.cpp:93-149](), [plugins/ui/source/ui/text_editor/highlighter.cpp:40-61]()*

---

## 5. Code Folding & Line Comments

### Code Folding

Code folding parses structural tokens using `Lines::nonDelimitedFolds` and `Lines::findBlockInRange` to build fold blocks, permitting sections of the editor to be collapsed dynamically [plugins/ui/source/ui/text_editor/code_folder.cpp:30-103, 142-151]().

### Line Comments

Line comment toggling is implemented via `toggleLineComments`, which evaluates block indentation levels and inserts or removes comment tokens (such as `//`) across selected ranges [tests/helpers/source/line_comment.cpp:8-82]().

```
Sources: [plugins/ui/source/ui/text_editor/code_folder.cpp:30-151](), [tests/helpers/source/line_comment.cpp:8-82]()
```

---

# Page: Tutorials & Achievements

# Tutorials & Achievements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/settings.hpp](lib/libimhex/include/hex/api/content_registry/settings.hpp)
- [lib/libimhex/include/hex/api/tutorial_manager.hpp](lib/libimhex/include/hex/api/tutorial_manager.hpp)
- [lib/libimhex/include/hex/providers/provider_data.hpp](lib/libimhex/include/hex/providers/provider_data.hpp)
- [lib/libimhex/include/hex/test/tests.hpp](lib/libimhex/include/hex/test/tests.hpp)
- [lib/libimhex/source/api/tutorial_manager.cpp](lib/libimhex/source/api/tutorial_manager.cpp)
- [lib/libimhex/source/helpers/imgui_hooks.cpp](lib/libimhex/source/helpers/imgui_hooks.cpp)
- [lib/libimhex/source/test/tests.cpp](lib/libimhex/source/test/tests.cpp)
- [lib/third_party/imgui/imgui_test_engine/CMakeLists.txt](lib/third_party/imgui/imgui_test_engine/CMakeLists.txt)
- [plugins/builtin/include/content/views/view_achievements.hpp](plugins/builtin/include/content/views/view_achievements.hpp)
- [plugins/builtin/include/content/views/view_logs.hpp](plugins/builtin/include/content/views/view_logs.hpp)
- [plugins/builtin/source/content/tutorials/introduction.cpp](plugins/builtin/source/content/tutorials/introduction.cpp)
- [plugins/builtin/source/content/tutorials/tutorials.cpp](plugins/builtin/source/content/tutorials/tutorials.cpp)
- [plugins/builtin/source/content/views/view_achievements.cpp](plugins/builtin/source/content/views/view_achievements.cpp)
- [plugins/builtin/source/content/views/view_highlight_rules.cpp](plugins/builtin/source/content/views/view_highlight_rules.cpp)
- [plugins/builtin/source/content/views/view_logs.cpp](plugins/builtin/source/content/views/view_logs.cpp)
- [plugins/builtin/source/content/views/view_tutorials.cpp](plugins/builtin/source/content/views/view_tutorials.cpp)
- [plugins/ui/include/ui/markdown.hpp](plugins/ui/include/ui/markdown.hpp)
- [plugins/ui/include/ui/visualizer_drawer.hpp](plugins/ui/include/ui/visualizer_drawer.hpp)
- [plugins/ui/source/ui/visualizer_drawer.cpp](plugins/ui/source/ui/visualizer_drawer.cpp)
- [plugins/visualizers/romfs/lang/en_US.json](plugins/visualizers/romfs/lang/en_US.json)
- [plugins/visualizers/source/content/pl_visualizers/3d_model.cpp](plugins/visualizers/source/content/pl_visualizers/3d_model.cpp)
- [plugins/visualizers/source/content/pl_visualizers/image.cpp](plugins/visualizers/source/content/pl_visualizers/image.cpp)
- [tests/plugins/CMakeLists.txt](tests/plugins/CMakeLists.txt)
- [tests/plugins/source/plugins.cpp](tests/plugins/source/plugins.cpp)

</details>



## Purpose & Scope
This section covers ImHex's onboarding and diagnostic subsystems, specifically the guided-tour `TutorialManager` system, built-in tutorials (such as the introduction tutorial), the `AchievementManager` alongside the `ViewAchievements` user interface, and the diagnostic `ViewLogs` system. These components work together to guide new users, gamify feature exploration, and provide runtime diagnostics.

Sources: `lib/libimhex/include/hex/api/tutorial_manager.hpp:1-186`, `plugins/builtin/include/content/views/view_achievements.hpp:1-43`, `plugins/builtin/source/content/views/view_logs.cpp:1-77`

## TutorialManager & Guided-Tour System
The `TutorialManager` class (`[lib/libimhex/include/hex/api/tutorial_manager.hpp:17-184]()`) orchestrates interactive guided tours across ImHex views and widgets. It tracks tutorial states, handles element highlighting, and manages step transitions.

### Core Structures & Concepts
- `Tutorial`: Represents an individual tutorial containing an unlocalized name, description, and an ordered list of `Step` entries (`[lib/libimhex/include/hex/api/tutorial_manager.hpp:29-125]()`).
- `Step`: Defines a single phase within a tutorial. Each step can configure:
  - Element highlights via `addHighlight()` (`[lib/libimhex/include/hex/api/tutorial_manager.hpp:44-51]()`).
  - Overlay message boxes with positions (`TutorialManager::Position`) via `setMessage()` (`[lib/libimhex/include/hex/api/tutorial_manager.hpp:60]()`).
  - Lifecycle event callbacks via `onAppear()` and `onComplete()` (`[lib/libimhex/include/hex/api/tutorial_manager.hpp:68-69]()`).
  - Skip options via `allowSkip()` (`[lib/libimhex/include/hex/api/tutorial_manager.hpp:66]()`).
- `IDStack`: Computes hierarchical ImGui IDs (`ImGuiID`) for UI widgets using string hashes (`[lib/libimhex/source/api/tutorial_manager.cpp:38-77]()`).
- `postElementRendered()`: Called after UI widgets render to record their bounding boxes (`ImRect`) and trigger highlights or interactive help popups (`[lib/libimhex/source/api/tutorial_manager.cpp:111-140]()`).

### Diagram: TutorialManager Architecture
```mermaid
graph TD
    TutorialManager["TutorialManager"] -->|Manages| Tutorial["Tutorial"]
    Tutorial -->|Contains| Step["Tutorial::Step"]
    Step -->|Highlights| WidgetID["ImGui Widget ID"]
    Step -->|Displays| Message["Tutorial::Step::Message"]
    PostRender["TutorialManager::postElementRendered"] -->|Tracks Bounding Box| Rect["ImRect"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `lib/libimhex/include/hex/api/tutorial_manager.hpp:1-186`, `lib/libimhex/source/api/tutorial_manager.cpp:1-200`

## Built-in Tutorials
ImHex includes a comprehensive introduction tutorial (`[plugins/builtin/source/content/tutorials/introduction.cpp:10-106]()`) registered at startup. It guides the user through creating a memory file provider, using the hex editor and data inspector, interacting with the pattern language, and accessing the tutorials view.

### Introduction Tutorial Steps
1. **Welcome Message**: Displays an initial introduction modal with skip enabled (`[plugins/builtin/source/content/tutorials/introduction.cpp:15-22]()`).
2. **File Creation**: Highlights the "Create File" button on the Welcome Screen and listens for `EventProviderOpened` to automatically complete when a `MemoryFileProvider` is opened (`[plugins/builtin/source/content/tutorials/introduction.cpp:24-47]()`).
3. **Hex Editor**: Highlights the main Hex Editor view (`[plugins/builtin/source/content/tutorials/introduction.cpp:49-55]()`).
4. **Data Inspector**: Highlights the Data Inspector view and selects a single byte at offset 0 (`[plugins/builtin/source/content/tutorials/introduction.cpp:57-66]()`).
5. **Pattern Language**: Highlights the Pattern Editor and Pattern Data views, injecting test pattern code via `RequestSetPatternLanguageCode` and triggering evaluation (`[plugins/builtin/source/content/tutorials/introduction.cpp:68-81]()`).
6. **Tutorials Menu**: Highlights the help menu item and completes when `EventViewOpened` detects the tutorials view (`[plugins/builtin/source/content/tutorials/introduction.cpp:83-105]()`).

### Diagram: Tutorial Execution Flow
```mermaid
sequenceDiagram
    participant User as "User"
    participant TM as "TutorialManager"
    participant Intro as "registerIntroductionTutorial"
    participant EM as "EventManager"

    User->>TM: "Start Introduction Tutorial"
    TM->>Intro: "Initialize Step 1 (Welcome Message)"
    User->>Intro: "Advance Step"
    Intro->>TM: "Enter Step 2 (Create File)"
    TM->>EM: "Subscribe to EventProviderOpened"
    User->>EM: "Open MemoryFileProvider"
    EM->>Intro: "Trigger step.complete()"
    Intro->>TM: "Advance to Step 3 (Hex Editor)"
```
Sources: `plugins/builtin/source/content/tutorials/introduction.cpp:1-108`, `plugins/builtin/source/content/views/view_tutorials.cpp:1-84`

## Achievement Manager & ViewAchievements
The achievement subsystem gamifies exploration by tracking user milestones and exposing an achievement graph via `ViewAchievements` (`[plugins/builtin/include/content/views/view_achievements.hpp:1-43]()`).

### `ViewAchievements` Implementation
- Subclasses `View::Floating` and registers itself under the "Extras" menu (`[plugins/builtin/source/content/views/view_achievements.cpp:18-22]()`).
- Subscribes to `EventAchievementUnlocked` to push newly unlocked achievements into an internal display queue (`[plugins/builtin/source/content/views/view_achievements.cpp:25-28]()`).
- Renders a visual achievement tree using ImGui draw lists (`ImDrawList`), rendering icons, border colors based on unlock state (`ImGuiCustomCol_AchievementUnlocked`), animated highlights for unlockable nodes, and rich tooltips (`[plugins/builtin/source/content/views/view_achievements.cpp:53-155]()`).

Sources: `plugins/builtin/include/content/views/view_achievements.hpp:1-43`, `plugins/builtin/source/content/views/view_achievements.cpp:1-155`

## Logs View
The `ViewLogs` component (`[plugins/builtin/source/content/views/view_logs.cpp:1-77]()`) provides an in-app diagnostic console mirroring command-line logging output.

### Features & Implementation
- Registered under the "Extras" menu (`[plugins/builtin/source/content/views/view_logs.cpp:10-14]()`).
- Retrieves log entries from `log::impl::getLogEntries()` (`[plugins/builtin/source/content/views/view_logs.cpp:55]()`).
- Provides a level filter combo box (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `FATAL`) via `shouldDisplay()` (`[plugins/builtin/source/content/views/view_logs.cpp:30-43, 46]()`).
- Color-codes log lines dynamically based on severity using custom colors like `ImGuiCustomCol_LoggerError` and `ImGuiCustomCol_LoggerDebug` (`[plugins/builtin/source/content/views/view_logs.cpp:16-28, 65-67]()`).

Sources: `plugins/builtin/source/content/views/view_logs.cpp:1-77`, `plugins/builtin/include/content/views/view_logs.hpp`

---

# Page: Settings & Localization

# Settings & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/romfs/lang/de_DE.json](plugins/builtin/romfs/lang/de_DE.json)
- [plugins/builtin/romfs/lang/en_US.json](plugins/builtin/romfs/lang/en_US.json)
- [plugins/builtin/romfs/lang/es_ES.json](plugins/builtin/romfs/lang/es_ES.json)
- [plugins/builtin/romfs/lang/hu_HU.json](plugins/builtin/romfs/lang/hu_HU.json)
- [plugins/builtin/romfs/lang/it_IT.json](plugins/builtin/romfs/lang/it_IT.json)
- [plugins/builtin/romfs/lang/ja_JP.json](plugins/builtin/romfs/lang/ja_JP.json)
- [plugins/builtin/romfs/lang/ko_KR.json](plugins/builtin/romfs/lang/ko_KR.json)
- [plugins/builtin/romfs/lang/pt_BR.json](plugins/builtin/romfs/lang/pt_BR.json)
- [plugins/builtin/romfs/lang/ru_RU.json](plugins/builtin/romfs/lang/ru_RU.json)
- [plugins/builtin/romfs/lang/zh_CN.json](plugins/builtin/romfs/lang/zh_CN.json)
- [plugins/builtin/romfs/lang/zh_TW.json](plugins/builtin/romfs/lang/zh_TW.json)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)

</details>



## Purpose and Scope

This document provides a high-level parent overview of ImHex's configuration management, theming, font handling, and internationalization systems. The **Settings System** provides persistent storage and widget registration for user preferences. The **Localization System** manages multi-language support via JSON translation files, while the **Themes & Fonts** subsystem governs visual styling, typography, and icon assets.

- For details on settings registration, storage, and persistence, see [Settings System](#5.1).
- For details on multi-language support and translation keys, see [Localization](#5.2).
- For information about themes, color management, and font loaders, see [Themes & Fonts](#5.3).

---

## Settings System Overview

The settings architecture allows plugins and core modules to register configuration values organized into categories, subcategories, and individual entries [plugins/builtin/source/content/views/view_settings.cpp:32-46]. Settings are persisted in a centralized JSON file and support change propagation through callback APIs [lib/libimhex/source/api/content_registry.cpp:59-104].

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPref[""User Preferences & Configuration""]
        UIWidgets[""Settings UI & Widgets""]
    end

    subgraph "Code Entity Space"
        ContentRegistrySettings[""ContentRegistry::Settings""]
        SettingsJson[""settings.json Storage""]
        ViewSettings[""ViewSettings::drawContent()""]
        Widgets[""ContentRegistry::Settings::Widgets::Widget""]
    end

    UserPref --> ContentRegistrySettings
    ContentRegistrySettings --> SettingsJson
    UIWidgets --> ViewSettings
    ViewSettings --> Widgets
```
Sources: [lib/libimhex/source/api/content_registry.cpp:59-125](), [plugins/builtin/source/content/views/view_settings.cpp:54-143]()

For deeper technical details on settings storage, change propagation, and UI widgets like `ScalingWidget` or `KeybindingWidget`, see [Settings System](#5.1).

---

## Localization System Overview

ImHex provides robust multi-language support using hierarchical JSON translation files stored per plugin [plugins/builtin/romfs/lang/en_US.json:1-81]. Strings are retrieved in code using custom user-defined literals and helper functions [plugins/builtin/source/content/settings_entries.cpp:81-83].

```mermaid
graph TD
    subgraph "Natural Language Space"
        MultiLang[""Multi-Language Support""]
        TranslationStrings[""Localized UI Strings""]
    end

    subgraph "Code Entity Space"
        RomfsLang[""romfs/lang/*.json Files""]
        LangLiteral["""_lang" Literal""]
        LangHelper[""Lang() Function""]
    end

    MultiLang --> RomfsLang
    RomfsLang --> LangLiteral
    TranslationStrings --> LangHelper
```
Sources: [plugins/builtin/romfs/lang/en_US.json:1-81](), [plugins/builtin/source/content/views/view_settings.cpp:72-92]()

For information on language file formats, maintenance scripts (`langtool.py`), and translation application flows, see [Localization](#5.2).

---

## Themes & Fonts Overview

Visual presentation is managed by the `ThemeManager`, which loads theme definitions and color palettes from JSON assets. Typography and icon rendering are handled via the fonts plugin, loading custom font assets and icon sets from `romfs` storage [lib/libimhex/source/ui/imgui_imhex_extensions.cpp:154-199].

For details on theme customization, color rules, and font loaders, see [Themes & Fonts](#5.3).

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/include/content/views/view_provider_settings.hpp](plugins/builtin/include/content/views/view_provider_settings.hpp)
- [plugins/builtin/romfs/auto_extract/workspaces/default.hexws](plugins/builtin/romfs/auto_extract/workspaces/default.hexws)
- [plugins/builtin/romfs/auto_extract/workspaces/minimal.hexws](plugins/builtin/romfs/auto_extract/workspaces/minimal.hexws)
- [plugins/builtin/romfs/layouts/default.hexlyt](plugins/builtin/romfs/layouts/default.hexlyt)
- [plugins/builtin/romfs/layouts/minimal.hexlyt](plugins/builtin/romfs/layouts/minimal.hexlyt)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/views/view_provider_settings.cpp](plugins/builtin/source/content/views/view_provider_settings.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)

</details>



This document describes ImHex's settings system, which provides a centralized mechanism for managing application configuration, user preferences, and plugin-specific options. The system handles settings registration, persistence, UI rendering, and change propagation through callbacks.

For information about localization of settings UI strings, see [Localization](5.2).

---

## Purpose and Scope

The Settings System provides:
- **Registration API**: Plugins register settings with categories, subcategories, widgets, and default values via `ContentRegistry::Settings::add`.
- **Type-Safe Access**: Template-based read/write API with the `SettingsVariable` wrapper.
- **Persistence**: Automatic JSON storage in `settings.json` and loading across sessions.
- **Change Callbacks**: Event-driven notification via `onChange` handlers.
- **UI Generation**: Automatic rendering of settings interface from registered widgets in `ViewSettings`.
- **Restart Management**: Detection and prompting when settings require application restart via the `Widget` interface.

---

## Architecture Overview

The settings system bridges the gap between raw JSON data and interactive UI widgets, managed through the `ContentRegistry`.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Plugin Layer"
        [Plugin_Initialization] --> SettingsVar["SettingsVariable<T>"]
    end
    
    subgraph "ContentRegistry::Settings API"
        Register["add()"]
        ReadAPI["read<T>()"]
        WriteAPI["write<T>()"]
        OnChange["onChange()"]
    end
    
    subgraph "Internal Storage"
        SettingsMap["s_settings (nlohmann::json)"]
        CallbackMap["s_onChangeCallbacks"]
    end
    
    subgraph "UI Layer"
        ViewSettings["ViewSettings"]
        SettingsWidget["Widget Base Class"]
        ScalingWidget["ScalingWidget"]
        FPSWidget["FPSWidget"]
    end
    
    subgraph "Persistence Layer"
        JSONFile["settings.json"]
        Store["impl::store()"]
        Load["impl::load()"]
    end
    
    [Plugin_Initialization] -->|"add()"| Register
    Register --> SettingsMap
    
    SettingsVar -->|"operator T()"| ReadAPI
    SettingsVar -->|"operator="| WriteAPI
    
    ReadAPI --> SettingsMap
    WriteAPI --> SettingsMap
    WriteAPI --> CallbackMap
    WriteAPI --> Store
    
    OnChange --> CallbackMap
    
    ViewSettings -->|"draw() widgets"| SettingsWidget
    SettingsWidget --> ScalingWidget
    SettingsWidget --> FPSWidget
    
    Store --> JSONFile
    Load --> JSONFile
    Load --> SettingsMap
```

**Sources**: [lib/libimhex/source/api/content_registry.cpp:53-118](), [plugins/builtin/source/content/views/view_settings.cpp:13-47](), [lib/libimhex/source/api/content_registry.cpp:166-189]()

---

## ContentRegistry::Settings API

The `ContentRegistry::Settings` namespace provides the primary API for settings management.

### Registration

Settings are registered during plugin initialization. Each setting requires a category, subcategory, name, and a UI widget implementation.

```cpp
ContentRegistry::Settings::add<Category, SubCategory>(
    "hex.builtin.setting.name",
    defaultValue,
    std::make_unique<Widgets::SomeWidget>(params)
);
```

**Sources**: [plugins/builtin/source/content/views/view_settings.cpp:32-45](), [lib/libimhex/source/api/content_registry.cpp:105-118]()

### Reading and Writing

The system uses `nlohmann::json` internally for storage, but provides type-safe template wrappers.

*   **Read**: `ContentRegistry::Settings::read<T>(category, name, defaultValue)` [plugins/builtin/source/content/welcome_screen.cpp:73-73]()
*   **Write**: `ContentRegistry::Settings::write<T>(category, name, newValue)` [plugins/builtin/source/content/welcome_screen.cpp:119-119]()

Writing a value automatically triggers `impl::runOnChangeHandlers` to notify subscribers and calls `impl::store()` to sync to `settings.json`.

**Sources**: [lib/libimhex/source/api/content_registry.cpp:86-98](), [lib/libimhex/source/api/content_registry.cpp:184-189]()

---

## SettingsVariable Template

The `SettingsVariable` template is a convenience wrapper that handles reading and writing through operator overloading.

### Code Entity Association

```mermaid
classDiagram
    class SettingsVariable {
        +T m_value
        +operator T()
        +operator=(T value)
    }
    class ContentRegistry_Settings {
        +read()
        +write()
        +add()
    }
    class JSON_Storage {
        +settings.json
        +s_settings
    }

    SettingsVariable --> ContentRegistry_Settings : "calls read/write"
    ContentRegistry_Settings --> JSON_Storage : "persists data via impl::store()"
```

**Sources**: [lib/libimhex/source/api/content_registry.cpp:53-124]()

**Example Declaration**:
[plugins/builtin/source/content/welcome_screen.cpp:56-56]()
```cpp
ContentRegistry::Settings::SettingsVariable<bool, "hex.builtin.setting.interface", "hex.builtin.setting.interface.simplified_welcome_screen"> s_simplifiedWelcomeScreen = false;
```

---

## Settings Widgets

Widgets are responsible for rendering the UI in the settings window and translating between UI state and JSON data.

### Specialized Widgets

ImHex includes several complex widgets for specific configuration types:

| Widget Class | File | Purpose |
| :--- | :--- | :--- |
| `ScalingWidget` | [plugins/builtin/source/content/settings_entries.cpp:186-202]() | Handles UI scaling factors, including native scale detection. |
| `FPSWidget` | [plugins/builtin/source/content/settings_entries.cpp:76-102]() | Configures target frame rates with "Unlocked" and "Native" modes. |
| `UserFolderWidget` | [plugins/builtin/source/content/settings_entries.cpp:104-184]() | Manages additional search paths for patterns, constants, and magic files. |
| `ServerContactWidget` | [plugins/builtin/source/content/settings_entries.cpp:50-74]() | Controls update checks and telemetry consent. |

### Widget Interface
The `Widget` base class defines the lifecycle for settings UI:
- `draw(name)`: Renders ImGui elements; returns `true` if the value was modified. [plugins/builtin/source/content/settings_entries.cpp:52-61]()
- `load(data)`: Populates the widget state from a JSON object. [plugins/builtin/source/content/settings_entries.cpp:63-66]()
- `store()`: Serializes the widget state back to JSON. [plugins/builtin/source/content/settings_entries.cpp:68-70]()

**Sources**: [plugins/builtin/source/content/settings_entries.cpp:50-202]()

---

## ViewSettings: The Settings Window

`ViewSettings` is the modal window that aggregates all registered settings. It is accessible via the "Extras" menu or the `CTRL+COMMA` shortcut.

### UI Rendering Process
1.  **Category Selection**: The left pane iterates through `ContentRegistry::Settings::impl::getSettings()` to list top-level categories. [plugins/builtin/source/content/views/view_settings.cpp:63-81]()
2.  **Subcategory Grouping**: The right pane uses `ImGuiExt::BeginSubWindow` for each subcategory. [plugins/builtin/source/content/views/view_settings.cpp:105-105]()
3.  **Widget Drawing**: Iterates through entries and calls `widget->draw()`. [plugins/builtin/source/content/views/view_settings.cpp:110-110]()
4.  **Change Propagation**: If `draw()` returns true, it calls `ContentRegistry::Settings::write` and checks `widget->doesRequireRestart()`. [plugins/builtin/source/content/views/view_settings.cpp:128-144]()

**Sources**: [plugins/builtin/source/content/views/view_settings.cpp:54-155]()

---

## Persistence via settings.json

Persistence is handled by `ContentRegistry::Settings::impl`.

### Load/Store Logic
- **Non-Web Platforms**: The system searches `paths::Config` for `settings.json`. It uses `wolv::io::File` to read/write the serialized JSON string. [lib/libimhex/source/api/content_registry.cpp:167-189]()
- **Web (Emscripten)**: Uses `localStorage` via `MAIN_THREAD_EM_ASM` to persist the "config" key. [lib/libimhex/source/api/content_registry.cpp:122-162]()

### Change Propagation
When a setting is written, the system triggers `OnChangeCallback` functions registered for that specific category and name. This allows systems like the `ThemeManager` to react instantly to user changes without polling.

**Sources**: [lib/libimhex/source/api/content_registry.cpp:86-98](), [lib/libimhex/source/api/content_registry.cpp:105-118](), [lib/libimhex/source/api/theme_manager.cpp:79-81]()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/langtool.py](dist/langtool.py)
- [lib/libimhex/include/hex/api/localization_manager.hpp](lib/libimhex/include/hex/api/localization_manager.hpp)
- [lib/libimhex/source/api/localization_manager.cpp](lib/libimhex/source/api/localization_manager.cpp)
- [plugins/builtin/romfs/lang/de_DE.json](plugins/builtin/romfs/lang/de_DE.json)
- [plugins/builtin/romfs/lang/en_US.json](plugins/builtin/romfs/lang/en_US.json)
- [plugins/builtin/romfs/lang/es_ES.json](plugins/builtin/romfs/lang/es_ES.json)
- [plugins/builtin/romfs/lang/hu_HU.json](plugins/builtin/romfs/lang/hu_HU.json)
- [plugins/builtin/romfs/lang/it_IT.json](plugins/builtin/romfs/lang/it_IT.json)
- [plugins/builtin/romfs/lang/ja_JP.json](plugins/builtin/romfs/lang/ja_JP.json)
- [plugins/builtin/romfs/lang/ko_KR.json](plugins/builtin/romfs/lang/ko_KR.json)
- [plugins/builtin/romfs/lang/languages.json](plugins/builtin/romfs/lang/languages.json)
- [plugins/builtin/romfs/lang/pt_BR.json](plugins/builtin/romfs/lang/pt_BR.json)
- [plugins/builtin/romfs/lang/ru_RU.json](plugins/builtin/romfs/lang/ru_RU.json)
- [plugins/builtin/romfs/lang/zh_CN.json](plugins/builtin/romfs/lang/zh_CN.json)
- [plugins/builtin/romfs/lang/zh_TW.json](plugins/builtin/romfs/lang/zh_TW.json)
- [plugins/builtin/source/content/out_of_box_experience.cpp](plugins/builtin/source/content/out_of_box_experience.cpp)
- [plugins/diffing/romfs/lang/languages.json](plugins/diffing/romfs/lang/languages.json)
- [plugins/diffing/romfs/lang/zh_CN.json](plugins/diffing/romfs/lang/zh_CN.json)
- [plugins/disassembler/romfs/lang/languages.json](plugins/disassembler/romfs/lang/languages.json)
- [plugins/disassembler/romfs/lang/zh_CN.json](plugins/disassembler/romfs/lang/zh_CN.json)
- [plugins/fonts/romfs/lang/languages.json](plugins/fonts/romfs/lang/languages.json)
- [plugins/fonts/romfs/lang/zh_CN.json](plugins/fonts/romfs/lang/zh_CN.json)
- [plugins/hashes/romfs/lang/languages.json](plugins/hashes/romfs/lang/languages.json)
- [plugins/hashes/romfs/lang/zh_CN.json](plugins/hashes/romfs/lang/zh_CN.json)
- [plugins/remote/romfs/lang/languages.json](plugins/remote/romfs/lang/languages.json)
- [plugins/remote/romfs/lang/zh_CN.json](plugins/remote/romfs/lang/zh_CN.json)
- [plugins/script_loader/romfs/lang/languages.json](plugins/script_loader/romfs/lang/languages.json)
- [plugins/script_loader/romfs/lang/zh_CN.json](plugins/script_loader/romfs/lang/zh_CN.json)
- [plugins/ui/romfs/lang/languages.json](plugins/ui/romfs/lang/languages.json)
- [plugins/ui/romfs/lang/zh_CN.json](plugins/ui/romfs/lang/zh_CN.json)
- [plugins/visualizers/romfs/lang/languages.json](plugins/visualizers/romfs/lang/languages.json)
- [plugins/visualizers/romfs/lang/zh_CN.json](plugins/visualizers/romfs/lang/zh_CN.json)
- [plugins/windows/romfs/lang/languages.json](plugins/windows/romfs/lang/languages.json)
- [plugins/yara_rules/romfs/lang/languages.json](plugins/yara_rules/romfs/lang/languages.json)
- [plugins/yara_rules/romfs/lang/zh_CN.json](plugins/yara_rules/romfs/lang/zh_CN.json)
- [tests/check_langs.py](tests/check_langs.py)

</details>



## Purpose and Scope

This document describes ImHex's multi-language support system, including the structure of language files, string key hierarchy, the `LocalizationManager` implementation, and maintenance utilities. ImHex uses a centralized localization system where all user-facing strings are looked up via unique keys and translated based on the user's selected locale.

**Sources:** [lib/libimhex/include/hex/api/localization_manager.hpp:19-42](), [lib/libimhex/source/api/localization_manager.cpp:14-24]()

## Language File Structure

ImHex stores translations as JSON files. These are typically located in the `romfs/lang/` directory of the application and its plugins (`plugins/builtin/romfs/lang/languages.json`, `plugins/builtin/romfs/lang/en_US.json`, etc.). Each plugin can provide its own set of translation files which are merged into the global localization database at runtime.

### Supported Languages and Locales

The primary language files use the naming convention `<locale>.json` where the locale uses ISO format (e.g., `en_US`, `zh_CN`).

| Locale | Language | Primary File Path |
|--------|----------|-------------------|
| `en_US` | English (US) | `plugins/builtin/romfs/lang/en_US.json` |
| `de_DE` | German | `plugins/builtin/romfs/lang/de_DE.json` |
| `zh_CN` | Chinese (Simplified) | `plugins/builtin/romfs/lang/zh_CN.json` |
| `zh_TW` | Chinese (Traditional) | `plugins/builtin/romfs/lang/zh_TW.json` |
| `ja_JP` | Japanese | `plugins/builtin/romfs/lang/ja_JP.json` |
| `ko_KR` | Korean | `plugins/builtin/romfs/lang/ko_KR.json` |
| `hu_HU` | Hungarian | `plugins/builtin/romfs/lang/hu_HU.json` |
| `ru_RU` | Russian | `plugins/builtin/romfs/lang/ru_RU.json` |
| `es_ES` | Spanish | `plugins/builtin/romfs/lang/es_ES.json` |
| `it_IT` | Italian | `plugins/builtin/romfs/lang/it_IT.json` |
| `pt_BR` | Portuguese (Brazil) | `plugins/builtin/romfs/lang/pt_BR.json` |

**Sources:** [plugins/builtin/romfs/lang/de_DE.json:1-10](), [plugins/builtin/romfs/lang/zh_CN.json:1-10](), [plugins/builtin/romfs/lang/hu_HU.json:1-10](), [plugins/builtin/romfs/lang/es_ES.json:1-10](), [plugins/builtin/romfs/lang/it_IT.json:1-10](), [plugins/builtin/romfs/lang/pt_BR.json:1-10](), [plugins/builtin/romfs/romfs/lang/languages.json]()

### JSON Schema

Language files are flat JSON objects where keys are unlocalized string identifiers and values are the translated text.
* **References**: If a value starts with `#@`, it is treated as a reference to an external file (e.g., a large documentation or license file) [lib/libimhex/source/api/localization_manager.cpp:113-120]().
* **Placeholders**: Dynamic content is inserted using `{n}` syntax for positional arguments (e.g., `Befehl '{0}' ausführen`) [plugins/builtin/romfs/lang/de_DE.json:58]().

**Sources:** [lib/libimhex/source/api/localization_manager.cpp:113-120](), [plugins/builtin/romfs/lang/de_DE.json:58]()

## Localization Manager

The `hex::LocalizationManager` is the core component responsible for loading, caching, and retrieving translations.

### Data Flow and Lookup

The system uses a hashed lookup mechanism for performance. When a translation is requested, the key is hashed using `LangConst::hash()` and looked up in an `unordered_map`.

Title: Localization Data Flow
```mermaid
graph TD
    subgraph "Language Definition Space"
        JSON["languages.json"]
        AddLang["LocalizationManager::addLanguages"]
    end

    subgraph "Translation Storage"
        Map["s_languageDefinitions"]
        Cache["s_localizations"]
    end

    subgraph "Code Entity Space"
        Macro["operator_lang"]
        LangClass["hex::Lang"]
        Get["LocalizationManager::get"]
    end

    JSON --> AddLang
    AddLang --> Map
    Map -- "setLanguage" --> Cache
    Macro -- "Compile-time Hash" --> LangClass
    LangClass --> Get
    Get -- "Lookup Hash" --> Cache
```

**Sources:** [lib/libimhex/source/api/localization_manager.cpp:20-22](), [lib/libimhex/include/hex/api/localization_manager.hpp:72-84]()

### Fallback Mechanism

If a translation is missing in the selected language, the system follows a fallback chain:
1. Check the selected language (e.g., `de_DE`).
2. Check the `fallbackLanguageId` defined in the language's `LanguageDefinition` [lib/libimhex/include/hex/api/localization_manager.hpp:29]().
3. Finally, fall back to `en_US` [lib/libimhex/source/api/localization_manager.cpp:16]().

**Sources:** [lib/libimhex/source/api/localization_manager.cpp:91-131](), [lib/libimhex/include/hex/api/localization_manager.hpp:29]()

## String Key Hierarchy

Translation keys follow a hierarchical dot-notation: `hex.<plugin>.<category>.<subcategory>.<item>`.

Title: Natural Language Space to Code Entity Association
```mermaid
graph LR
    subgraph "Natural Language Space"
        Key["hex.builtin.menu.file.open"]
        UI["Open File"]
    end

    subgraph "Code Entity Space"
        HPP["localization_manager.hpp"]
        CPP["localization_manager.cpp"]
        LC["hex::LangConst"]
        L["hex::Lang"]
    end

    Key --> LC
    LC -- "hash" --> L
    L -- "get" --> UI
    L -.-> HPP
    CPP -.-> L
```

**Sources:** [lib/libimhex/include/hex/api/localization_manager.hpp:46-96](), [plugins/builtin/romfs/lang/de_DE.json:106-115]()

### Common Categories

| Category | Purpose | Example Key |
|----------|---------|--------------|
| `achievement` | Achievement names/descriptions | `hex.builtin.achievement.starting_out.crash.name` |
| `menu` | Menu bar and context menus | `hex.builtin.menu.file.close` |
| `inspector` | Data inspector type labels | `hex.builtin.inspector.u32` |
| `command` | Command palette descriptions | `hex.builtin.command.calc.desc` |
| `drag_drop` | UI overlay text | `hex.builtin.drag_drop.text` |

**Sources:** [plugins/builtin/romfs/lang/zh_CN.json:2-123](), [plugins/builtin/romfs/lang/de_DE.json:72-104]()

## UI Integration

### The `_lang` Literal

Developers use the `_lang` user-defined literal to create localized strings in code. This literal computes the hash of the string key at compile time, minimizing runtime overhead.

```cpp
// Example Usage
ImGui::Text("%s", "hex.builtin.menu.file"_lang.get());
```

**Sources:** [lib/libimhex/include/hex/api/localization_manager.hpp:144-146]()

### Formatted Strings

The `hex::Lang` class integrates with `{fmt}` for dynamic string formatting. This allows translators to reorder arguments if necessary for their language's grammar.

```cpp
// Example: hex.builtin.command.cmd.result = "Run command '{0}'"
auto result = fmt::format("hex.builtin.command.cmd.result"_lang, commandName);
```

**Sources:** [lib/libimhex/include/hex/api/localization_manager.hpp:149-172](), [plugins/builtin/romfs/lang/ko_KR.json:58]()

### Out-of-Box Experience (OOBE)
The localization system is also used during the initial setup/welcome screen to greet users in their native language and explain features.

**Sources:** [plugins/builtin/source/content/out_of_box_experience.cpp:107-112]()

## Maintenance: `langtool.py` and `check_langs.py`

The codebase includes Python utilities to ensure translation health across all supported locales.

*   **`dist/langtool.py`**: Used to synchronize translation files. It can add missing keys from the base English file to all other languages as empty strings or remove obsolete keys [dist/langtool.py]().
*   **`tests/check_langs.py`**: A validation script that checks for syntax errors, missing keys, and inconsistent placeholder usage (e.g., ensuring `{0}` exists in the translation if it exists in the source) [tests/check_langs.py]().

**Sources:** [dist/langtool.py](), [tests/check_langs.py]()

## Summary of Key Classes

| Class/Function | Role |
|----------------|------|
| `hex::LocalizationManager` | Singleton-like namespace managing global localization state, loading JSON files, and handling language switching. |
| `hex::Lang` | A wrapper class that handles looking up a translation by its hash. |
| `hex::LangConst` | Represents a compile-time hashed translation key to avoid string hashing at runtime. |
| `hex::UnlocalizedString` | A wrapper for strings that have not yet been localized, often used for user-provided names. |

**Sources:** [lib/libimhex/include/hex/api/localization_manager.hpp:44-141]()

---

# Page: Themes & Fonts

# Themes & Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/theme_manager.hpp](lib/libimhex/include/hex/api/theme_manager.hpp)
- [lib/libimhex/source/api/theme_manager.cpp](lib/libimhex/source/api/theme_manager.cpp)
- [plugins/builtin/include/content/views/view_theme_manager.hpp](plugins/builtin/include/content/views/view_theme_manager.hpp)
- [plugins/builtin/romfs/themes/classic.json](plugins/builtin/romfs/themes/classic.json)
- [plugins/builtin/romfs/themes/dark.json](plugins/builtin/romfs/themes/dark.json)
- [plugins/builtin/romfs/themes/light.json](plugins/builtin/romfs/themes/light.json)
- [plugins/builtin/source/content/themes.cpp](plugins/builtin/source/content/themes.cpp)
- [plugins/builtin/source/content/views/view_theme_manager.cpp](plugins/builtin/source/content/views/view_theme_manager.cpp)
- [plugins/diffing/romfs/lang/fr_FR.json](plugins/diffing/romfs/lang/fr_FR.json)
- [plugins/disassembler/romfs/lang/fr_FR.json](plugins/disassembler/romfs/lang/fr_FR.json)
- [plugins/fonts/CMakeLists.txt](plugins/fonts/CMakeLists.txt)
- [plugins/fonts/include/font_settings.hpp](plugins/fonts/include/font_settings.hpp)
- [plugins/fonts/include/fonts/tabler_icons.hpp](plugins/fonts/include/fonts/tabler_icons.hpp)
- [plugins/fonts/romfs/TABLERICONS_LICENSE.txt](plugins/fonts/romfs/TABLERICONS_LICENSE.txt)
- [plugins/fonts/romfs/fonts/tablericons.ttf](plugins/fonts/romfs/fonts/tablericons.ttf)
- [plugins/fonts/romfs/lang/de_DE.json](plugins/fonts/romfs/lang/de_DE.json)
- [plugins/fonts/romfs/lang/en_US.json](plugins/fonts/romfs/lang/en_US.json)
- [plugins/fonts/romfs/lang/fr_FR.json](plugins/fonts/romfs/lang/fr_FR.json)
- [plugins/fonts/source/font_loader.cpp](plugins/fonts/source/font_loader.cpp)
- [plugins/fonts/source/font_settings.cpp](plugins/fonts/source/font_settings.cpp)
- [plugins/fonts/source/fonts.cpp](plugins/fonts/source/fonts.cpp)
- [plugins/fonts/source/library_fonts.cpp](plugins/fonts/source/library_fonts.cpp)
- [plugins/hashes/romfs/lang/fr_FR.json](plugins/hashes/romfs/lang/fr_FR.json)
- [plugins/script_loader/romfs/lang/fr_FR.json](plugins/script_loader/romfs/lang/fr_FR.json)
- [plugins/ui/romfs/lang/fr_FR.json](plugins/ui/romfs/lang/fr_FR.json)
- [plugins/visualizers/romfs/lang/fr_FR.json](plugins/visualizers/romfs/lang/fr_FR.json)
- [plugins/windows/romfs/lang/fr_FR.json](plugins/windows/romfs/lang/fr_FR.json)
- [plugins/yara_rules/romfs/lang/fr_FR.json](plugins/yara_rules/romfs/lang/fr_FR.json)

</details>



## Purpose and Scope

This document details the theme and font management subsystems in ImHex. It covers the core `ThemeManager` API, theme JSON file definitions, the interactive `ViewThemeManager` interface, and the `fonts` plugin responsible for FreeType-based font loading, icon font merging, and font configuration widgets.

Sources: `lib/libimhex/include/hex/api/theme_manager.hpp:17-89()`, `plugins/fonts/source/library_fonts.cpp:23-37()`

---

## Theme Management Architecture

ImHex relies on `ThemeManager` to load, parse, and apply themes to the user interface, supporting multiple UI backends including ImGui, ImPlot, ImNodes, and the built-in text editor. Themes are stored as JSON assets in the ROMFS filesystem (`plugins/builtin/romfs/themes/`) and registered via color and style handlers.

The `ThemeManager` maintains maps of `ThemeHandler` and `StyleHandler` structures. A `ThemeHandler` maps semantic color names (e.g., `text`, `window-background`, `border`) to backend-specific color indices (`ColorMap`). A `StyleHandler` maps configuration floats and 2D vectors (`StyleMap`) to ImGui style variables.

```mermaid
graph TD
    ThemeJSON["Theme JSON File<br/>plugins/builtin/romfs/themes/dark.json"] -->|parse| TM["ThemeManager<br/>lib/libimhex/source/api/theme_manager.cpp"]
    TM -->|register/apply| TH["ThemeHandler<br/>lib/libimhex/include/hex/api/theme_manager.hpp"]
    TM -->|register/apply| SH["StyleHandler<br/>lib/libimhex/include/hex/api/theme_manager.hpp"]
    TH -->|maps colors| IG["ImGui / ImPlot / ImNodes Colors"]
    SH -->|maps styles| IS["ImGui Style Variables"]

    subsource1["Sources: plugins/builtin/romfs/themes/dark.json:1-67(), lib/libimhex/source/api/theme_manager.cpp:84-110(), lib/libimhex/include/hex/api/theme_manager.hpp:17-89()"]
```

Sources: `lib/libimhex/include/hex/api/theme_manager.hpp:17-89()`, `lib/libimhex/source/api/theme_manager.cpp:84-174()`, `plugins/builtin/romfs/themes/dark.json:1-67()`

### Theme JSON Structure

Theme files specify a base theme, an accent color, and categorized color mappings for different UI libraries. Below is an excerpt from `dark.json` showing the `imgui` and `imhex` color categories:

```json
{
    "base": "Dark",
    "accent": "#4296F9FF",
    "colors": {
        "imgui": {
            "border": "#6D6D7F7F",
            "text": "#EAEAEAFF",
            "window-background": "#0F0F0FFF"
        },
        "imhex": {
            "highlight": "#4DC69BFF",
            "diff-added": "#388B42FF",
            "diff-removed": "#E74C3CFF"
        }
    }
}
```

Colors can be explicit hex strings (`#RRGGBBAA`), `"auto"`, or reference accent transformations using the `*` prefix (`*#4296F9FF`).

Sources: `plugins/builtin/romfs/themes/dark.json:1-100()`, `plugins/builtin/romfs/themes/light.json:1-100()`

---

## Interactive Theme Manager View

The `ViewThemeManager` class provides a floating tool window for modifying theme colors and styles at runtime, previewing changes live, and exporting modified themes to disk.

```mermaid
graph TD
    VTM["ViewThemeManager<br/>plugins/builtin/source/content/views/view_theme_manager.cpp"] -->|reads/writes| TM["ThemeManager<br/>lib/libimhex/source/api/theme_manager.hpp"]
    VTM -->|draws color pickers| CP["ImGui::ColorEdit4"]
    VTM -->|draws style sliders| SL["ImGui::SliderFloat / SliderFloat2"]
    VTM -->|exports JSON| EX["ThemeManager::exportCurrentTheme<br/>lib/libimhex/source/api/theme_manager.cpp"]

    subsource2["Sources: plugins/builtin/source/content/views/view_theme_manager.cpp:18-128(), lib/libimhex/include/hex/api/theme_manager.hpp:17-89()"]
```

### Key Behaviors in `ViewThemeManager`
- **Collapsible Categories**: Iterates over all registered theme handlers (`ThemeManager::getThemeHandlers()`) and style handlers (`ThemeManager::getStyleHandlers()`) to build collapsible property groups [plugins/builtin/source/content/views/view_theme_manager.cpp:27-90()].
- **Live Flashing/Preview**: When hovering over color properties, the editor flashes the selected element to identify its location in the UI [plugins/builtin/source/content/views/view_theme_manager.cpp:61-77()].
- **Theme Export**: Allows users to input a custom theme name and serialize the current color and style states into a downloadable JSON file [plugins/builtin/source/content/views/view_theme_manager.cpp:114-128()].

Sources: `plugins/builtin/source/content/views/view_theme_manager.cpp:12-132()`, `lib/libimhex/include/hex/api/theme_manager.hpp:17-89()`

---

## Fonts Plugin & Asset Management

The `fonts` plugin manages ImGui font atlases, custom font configuration, antialiasing options, and icon set integration using FreeType.

### Font Loader Pipeline

During startup (`EventImHexStartupFinished`), fonts are loaded and configured through `hex::fonts::loader::loadFonts()` [plugins/fonts/source/library_fonts.cpp:32-35(), plugins/fonts/source/font_loader.cpp:114-127()].

```mermaid
graph TD
    Startup["EventImHexStartupFinished<br/>plugins/fonts/source/library_fonts.cpp"] -->|invokes| LoadFonts["hex::fonts::loader::loadFonts<br/>plugins/fonts/source/font_loader.cpp"]
    LoadFonts -->|for each font definition| LoadVar["loadFontVariations<br/>plugins/fonts/source/font_loader.cpp"]
    LoadVar -->|loads regular/bold/italic| LoadFont["loadFont<br/>plugins/fonts/source/font_loader.cpp"]
    LoadFont -->|configures FreeType & Atlas| Atlas["ImGui::GetIO().Fonts"]
    LoadFont -->|merges icon fonts| Merge["ImHexApi::Fonts::impl::getMergeFonts<br/>plugins/fonts/source/font_loader.cpp"]

    subsource3["Sources: plugins/fonts/source/library_fonts.cpp:32-35(), plugins/fonts/source/font_loader.cpp:13-127(), plugins/fonts/source/fonts.cpp:27-32()"]
```

Sources: `plugins/fonts/source/font_loader.cpp:13-128()`, `plugins/fonts/source/library_fonts.cpp:23-37()`

### Font Definitions and Icon Sets

The fonts plugin registers primary UI fonts and merges auxiliary icon fonts into the ImGui font atlas during initialization (`registerUIFonts` and `registerMergeFonts`) [plugins/fonts/source/fonts.cpp:21-32()]:

- **Default Font**: `hex.fonts.font.default`
- **Hex Editor Font**: `hex.fonts.font.hex_editor`
- **Code Editor Font**: `hex.fonts.font.code_editor`
- **Merge Fonts**:
  - *Blender Icons* (`blendericons.ttf`) [plugins/fonts/source/fonts.cpp:28()]
  - *VS Codicons* (`codicons.ttf`) [plugins/fonts/source/fonts.cpp:29()]
  - *Tabler Icons* (`tablericons.ttf`) [plugins/fonts/source/fonts.cpp:30()]
  - *Unifont* (`unifont.otf`) [plugins/fonts/source/fonts.cpp:31()]

Sources: `plugins/fonts/source/fonts.cpp:8-32()`, `plugins/fonts/include/font_settings.hpp:81-103()`

### Font Settings Widgets

The settings subsystem exposes custom widgets for selecting and configuring fonts (`FontSelector`, `FontFilePicker`, `AntialiasPicker`, and `SliderPoints`) [plugins/fonts/include/font_settings.hpp:15-103()]. Users can toggle between pixel-perfect bitmap fonts (Proggy Clean), smooth fonts (JetBrains Mono), or external TTF/OTF files, as well as configure hinting and antialiasing types (`None`, `Grayscale`, `Lcd`) [plugins/fonts/source/font_settings.cpp:82-161(), plugins/fonts/include/font_settings.hpp:9-49()].

Sources: `plugins/fonts/include/font_settings.hpp:1-107()`, `plugins/fonts/source/font_settings.cpp:82-184()`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/imhex.desktop](dist/imhex.desktop)
- [dist/imhex.mime.xml](dist/imhex.mime.xml)
- [lib/libimhex/include/hex/api/plugin_manager.hpp](lib/libimhex/include/hex/api/plugin_manager.hpp)
- [lib/libimhex/include/hex/plugin.hpp](lib/libimhex/include/hex/plugin.hpp)
- [lib/libimhex/source/api/plugin_manager.cpp](lib/libimhex/source/api/plugin_manager.cpp)
- [lib/libimhex/source/subcommands/subcommands.cpp](lib/libimhex/source/subcommands/subcommands.cpp)
- [plugins/builtin/CMakeLists.txt](plugins/builtin/CMakeLists.txt)
- [plugins/builtin/include/content/command_line_interface.hpp](plugins/builtin/include/content/command_line_interface.hpp)
- [plugins/builtin/source/content/command_line_interface.cpp](plugins/builtin/source/content/command_line_interface.cpp)
- [plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp](plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp)
- [plugins/builtin/source/plugin_builtin.cpp](plugins/builtin/source/plugin_builtin.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of ImHex's plugin architecture, which enables modular extensibility of the application through dynamically loaded or statically linked modules. The architecture allows developers to extend almost every aspect of the application, from data providers and UI views to custom Pattern Language functions, visualizers, and CLI subcommands.

For detailed guides and reference material, please refer to the child pages:
- **[Plugin Development](#6.1)** — Guide to creating ImHex plugins using `add_imhex_plugin` and `IMHEX_PLUGIN_SETUP`.
- **[Built-in Plugins](#6.2)** — Overview of shipped plugins like `builtin`, `ui`, `fonts`, `visualizers`, `hashes`, and `diffing`.
- **[Script Loader & MCP Integration](#6.3)** — C# scripting via CoreCLR and Model Context Protocol (MCP) support.
- **[Disassembler & Remote Plugins](#6.4)** — Capstone-based disassembler and remote SSH/SFTP providers.

---

## Plugin Architecture Overview

ImHex supports two main linking modes, configured via the `IMHEX_STATIC_LINK_PLUGINS` CMake option [lib/libimhex/include/hex/plugin.hpp:52-60]().

### Dynamic Loading (Default)
Plugins are compiled as separate modules (`.hexplug` for module plugins or `.hexpluglib` for shared library plugins) and loaded dynamically at runtime using platform-specific loaders [lib/libimhex/source/api/plugin_manager.cpp:22-46]().

### Static Linking
All plugins are compiled as static libraries and linked directly into the main binary. This is primarily used for WebAssembly (Emscripten) builds or restricted enterprise environments.

| Linking Mode | Library Type | File Extension | Description |
|--------------|--------------|----------------|-------------|
| Dynamic (Module) | `MODULE` | `.hexplug` | Standard runtime-loaded plugin [lib/libimhex/source/api/plugin_manager.cpp:64-85]() |
| Dynamic (Shared) | `SHARED` | `.hexpluglib` | Library plugin exposing shareable headers |
| Static | `STATIC` | `.hexpluglib` | Embedded directly into the executable |

Sources: [lib/libimhex/include/hex/plugin.hpp:52-60](), [lib/libimhex/source/api/plugin_manager.cpp:22-46]()

---

## Plugin Discovery and Loading Pipeline

The `hex::PluginManager` class manages the lifecycle of plugins, scanning designated directories for loadable binaries and resolving exported C-style symbols [lib/libimhex/source/api/plugin_manager.cpp:71-110]().

Title: Plugin Loading Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserDir["Plugin Directory"]
        LoadPath["Plugin Load Paths"]
    end

    subgraph "Code Entity Space"
        PM["hex::PluginManager::load()"]
        Plugin["hex::Plugin"]
        Loader["loadLibrary()"]
        Init["initializePlugin()"]
    end

    LoadPath -->|Scanned by| PM
    UserDir -->|Contains files| Loader
    PM -->|Instantiates| Plugin
    Plugin -->|Invokes| Init
```

Sources: [lib/libimhex/source/api/plugin_manager.cpp:22-85](), [lib/libimhex/include/hex/api/plugin_manager.hpp:164-196]()

---

## Plugin Structure and Setup Macros

Plugins use standardized preprocessor macros defined in `hex/plugin.hpp` to expose their metadata and entry points to `PluginManager` [lib/libimhex/include/hex/plugin.hpp:80-120]().

- `IMHEX_PLUGIN_SETUP(name, author, description)`: Defines standard metadata and `initializePlugin()` for external plugins [lib/libimhex/include/hex/plugin.hpp:80-81]().
- `IMHEX_PLUGIN_SETUP_BUILTIN(name, author, description)`: Marks a plugin as an internal built-in component [lib/libimhex/include/hex/plugin.hpp:85-87]().

For details on authoring custom plugins, see [Plugin Development](#6.1). For details on the default built-in components, see [Built-in Plugins](#6.2).

Sources: [lib/libimhex/include/hex/plugin.hpp:80-120](), [plugins/builtin/source/plugin_builtin.cpp:48-113]()

---

## Command Line Interface (CLI) Integration

Plugins can register custom command-line subcommands using the `IMHEX_PLUGIN_SUBCOMMANDS()` macro [plugins/builtin/source/plugin_builtin.cpp:18-46](). The `hex::subcommands::processArguments()` function parses incoming arguments and routes them to the appropriate subcommand callback [lib/libimhex/source/subcommands/subcommands.cpp:35-126]().

| Subcommand Macro Field | Code Entity / Function | Description |
|------------------------|------------------------|-------------|
| `"help"` | `handleHelpCommand` [plugins/builtin/source/plugin_builtin.cpp:19]() | Prints CLI usage info |
| `"open"` | `handleOpenCommand` [plugins/builtin/source/plugin_builtin.cpp:26]() | Opens files in ImHex |
| `"mcp"` | `handleMCPCommand` [plugins/builtin/source/plugin_builtin.cpp:44]() | Starts the Model Context Protocol server |

Sources: [plugins/builtin/source/plugin_builtin.cpp:18-46](), [lib/libimhex/source/subcommands/subcommands.cpp:35-126]()

---

## Child Pages

For detailed information on specific aspects of the plugin system, refer to the following sub-pages:

- **[Plugin Development](#6.1)**
- **[Built-in Plugins](#6.2)**
- **[Script Loader & MCP Integration](#6.3)**
- **[Disassembler & Remote Plugins](#6.4)**

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/build_helpers.cmake](cmake/build_helpers.cmake)
- [cmake/modules/ImHexPlugin.cmake](cmake/modules/ImHexPlugin.cmake)
- [cmake/sdk/CMakeLists.txt](cmake/sdk/CMakeLists.txt)
- [dist/imhex.desktop](dist/imhex.desktop)
- [dist/imhex.mime.xml](dist/imhex.mime.xml)
- [lib/libimhex/CMakeLists.txt](lib/libimhex/CMakeLists.txt)
- [lib/libimhex/include/hex/api/plugin_manager.hpp](lib/libimhex/include/hex/api/plugin_manager.hpp)
- [lib/libimhex/include/hex/plugin.hpp](lib/libimhex/include/hex/plugin.hpp)
- [lib/libimhex/source/api/plugin_manager.cpp](lib/libimhex/source/api/plugin_manager.cpp)
- [lib/libimhex/source/subcommands/subcommands.cpp](lib/libimhex/source/subcommands/subcommands.cpp)
- [plugins/builtin/CMakeLists.txt](plugins/builtin/CMakeLists.txt)
- [plugins/builtin/include/content/command_line_interface.hpp](plugins/builtin/include/content/command_line_interface.hpp)
- [plugins/builtin/source/content/command_line_interface.cpp](plugins/builtin/source/content/command_line_interface.cpp)
- [plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp](plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp)
- [plugins/builtin/source/plugin_builtin.cpp](plugins/builtin/source/plugin_builtin.cpp)

</details>



## Purpose and Scope

This document provides a technical guide for developing ImHex plugins. It covers the core plugin architecture, the `add_imhex_plugin` CMake macro, resource management via ROMFS, the use of `IMHEX_PLUGIN_SETUP` and `IMHEX_PLUGIN_SUBCOMMANDS` macros for registration, ContentRegistry integration, and the external SDK workflow.

For information about the specific responsibilities of core plugins, see [Built-in Plugins](6.2). For the extension system used to register UI elements and providers, see [Content Registry](2.5).

Sources: [plugins/builtin/source/plugin_builtin.cpp:1-113](), [cmake/modules/ImHexPlugin.cmake:1-150]()

---

## Plugin Architecture Overview

ImHex plugins are shared libraries (or static libraries, depending on build configuration) that extend the application's functionality. The `PluginManager` class is responsible for discovery, loading, and lifecycle management.

### Plugin Types and Linking

Plugins can be compiled under different modes based on the build setup:
* **Dynamic Modules (`.hexplug`)**: Standard plugins loaded at runtime via operating-bytecode dynamic loading (`dlopen` / `LoadLibraryW`) [lib/libimhex/source/api/plugin_manager.cpp:22-46]().
* **Static Link (`.hexplug`)**: Statically linked into the main binary via `plugin-bundle.cpp` when `IMHEX_STATIC_LINK_PLUGINS` is enabled [cmake/modules/ImHexPlugin.cmake:14-21]().
* **Library Plugins (`.hexpluglib`)**: Shared libraries placed in the SDK path for other plugins to link against [cmake/modules/ImHexPlugin.cmake:23-34]().

Sources: [cmake/modules/ImHexPlugin.cmake:14-34](), [lib/libimhex/source/api/plugin_manager.cpp:22-62]()

### Diagram: Plugin Loading Architecture
This diagram bridges the conceptual plugin loading lifecycle with the concrete classes and methods in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space: Discovery & Loading"
        A["Scan Plugin Folder"] --> B["Load Dynamic Library"]
        B --> C["Resolve Plugin Symbols"]
        C --> D["Initialize Plugin Entrypoint"]
    end

    subgraph "Code Entity Space: C++ Classes & Functions"
        PM_Load["PluginManager::load()<br/>plugin_manager.cpp:168"] --> LoadLib["loadLibrary(path)<br/>plugin_manager.cpp:22"]
        LoadLib --> PluginCtor["Plugin::Plugin(path)<br/>plugin_manager.cpp:64"]
        PluginCtor --> GetSym["Plugin::getPluginFunction(symbol)<br/>plugin_manager.cpp:157"]
        GetSym --> FuncStruct["struct PluginFunctions<br/>plugin_manager.hpp:84"]
        
        InitPlug["Plugin::initializePlugin()<br/>plugin_manager.cpp:125"] --> CallEntry["initializePluginFunction()<br/>(IMHEX_PLUGIN_SETUP)"]
    end

    A -.-> PM_Load
    B -.-> LoadLib
    C -.-> GetSym
    D -.-> InitPlug
```

Sources: [lib/libimhex/source/api/plugin_manager.cpp:22-168](), [lib/libimhex/include/hex/api/plugin_manager.hpp:84-123]()

---

## The `add_imhex_plugin` Macro

The primary mechanism for defining a plugin in the build system is the `add_imhex_plugin` CMake macro. This macro manages target creation, source compiling, dependency linking against `libimhex`, RPATH settings, and ROMFS embedding.

### Macro Parameters and Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `NAME` | String | Unique identifier for the plugin target [cmake/modules/ImHexPlugin.cmake:5](). |
| `SOURCES` | List | C++ source files compiled into the plugin [cmake/modules/ImHexPlugin.cmake:6](). |
| `INCLUDES` | List | Header include directories [cmake/modules/ImHexPlugin.cmake:6](). |
| `LIBRARIES` | List | Additional targets/libraries to link against [cmake/modules/ImHexPlugin.cmake:6](). |
| `FEATURES` | List | Optional feature flag definitions [cmake/modules/ImHexPlugin.cmake:6](). |
| `LIBRARY_PLUGIN` | Flag | Builds a shared library (`.hexpluglib`) for other plugins [cmake/modules/ImHexPlugin.cmake:4](). |

Sources: [cmake/modules/ImHexPlugin.cmake:1-7]()

### Implementation Details
The macro automatically injects preprocessor definitions into the target:
* `IMHEX_PROJECT_NAME`: Set to the plugin name [cmake/modules/ImHexPlugin.cmake:70]().
* `IMHEX_PLUGIN_NAME`: Set to the plugin name [cmake/modules/ImHexPlugin.cmake:72]().
* `IMHEX_VERSION`: Set to the compatibility version string [cmake/modules/ImHexPlugin.cmake:71]().

Sources: [cmake/modules/ImHexPlugin.cmake:70-72]()

---

## Plugin Entry Point and Setup

Plugins use preprocessor macros defined in `hex/plugin.hpp` to expose required C-style exported functions so that `PluginManager` can discover their metadata, subcommands, and initialization routines.

### Setup Macros
* `IMHEX_PLUGIN_SETUP(name, author, description)`: Standard plugin setup macro [lib/libimhex/include/hex/plugin.hpp:80]().
* `IMHEX_PLUGIN_SETUP_BUILTIN(name, author, description)`: Setup macro for statically or directly embedded built-in plugins [lib/libimhex/include/hex/plugin.hpp:85]().
* `IMHEX_LIBRARY_SETUP(name)`: Setup macro for library plugins [lib/libimhex/include/hex/plugin.hpp:83]().

```cpp
// Example from plugins/builtin/source/plugin_builtin.cpp:48-50
IMHEX_PLUGIN_SETUP_BUILTIN("Built-in", "WerWolv", "Default ImHex functionality") {
    using namespace hex::plugin::builtin;
    // Registration logic...
}
```

Sources: [lib/libimhex/include/hex/plugin.hpp:80-119](), [plugins/builtin/source/plugin_builtin.cpp:48-50]()

---

## CLI Subcommand API

Plugins can contribute command-line interface subcommands using the `IMHEX_PLUGIN_SUBCOMMANDS()` macro and returning a collection of `SubCommand` structures [lib/libimhex/include/hex/api/plugin_manager.hpp:55-68]().

### Diagram: Subcommand Processing Flow
This diagram maps command-line argument parsing to the subcommand invocation structures.

```mermaid
graph TB
    subgraph "Natural Language Space: CLI Invocation"
        CLI_Run["imhex --open file.bin --pattern pat.hex"] --> CLI_Parse["Process Arguments"]
        CLI_Parse --> CLI_Dispatch["Dispatch Subcommand Callback"]
    end

    subgraph "Code Entity Space: Subcommand API"
        ProcArgs["subcommands::processArguments()<br/>subcommands.cpp:35"] --> FindCmd["subcommands::findSubCommand()<br/>subcommands.cpp:20"]
        FindCmd --> GetPluginSubs["Plugin::getSubCommands()<br/>plugin_manager.hpp:137"]
        GetPluginSubs --> ExecCB["subcommand.callback(args)<br/>plugin_manager.hpp:66"]
    end

    CLI_Run -.-> ProcArgs
    CLI_Parse -.-> FindCmd
    CLI_Dispatch -.-> ExecCB
```

Sources: [lib/libimhex/source/subcommands/subcommands.cpp:35-133](), [lib/libimhex/include/hex/api/plugin_manager.hpp:55-68]()

---

## ContentRegistry Usage

The `ContentRegistry` API acts as the extension point where plugins register UI views, data providers, settings, background services, tools, and pattern language extensions during their `initializePlugin` routine [plugins/builtin/source/plugin_builtin.cpp:69-113]().

Key registration sub-modules include:
* `ContentRegistry::Views`: Register window views [plugins/builtin/source/plugin_builtin.cpp:93]()
* `ContentRegistry::Settings`: Register configuration items [plugins/builtin/source/plugin_builtin.cpp:88]()
* `ContentRegistry::Providers`: Register data providers [plugins/builtin/source/plugin_builtin.cpp:91]()

Sources: [plugins/builtin/source/plugin_builtin.cpp:69-113]()

---

## Resource Management (ROMFS)

Plugins leverage the ROMFS library to embed assets (icons, localization JSON files, script templates) directly into their binary. The `add_imhex_plugin` macro automatically links a directory named `romfs` relative to the plugin source tree [cmake/modules/ImHexPlugin.cmake:97-102]().

Localization files are loaded from ROMFS during initialization:
```cpp
LocalizationManager::addLanguages(romfs::get("lang/languages.json").string(), [](const std::filesystem::path &path) {
    return romfs::get(path).string();
});
```

Sources: [cmake/modules/ImHexPlugin.cmake:97-102](), [plugins/builtin/source/plugin_builtin.cpp:65-67]()

---

## External Plugin SDK

ImHex provides a packaging mechanism (`IMHEX_BUNDLE_PLUGIN_SDK`) that bundles headers, CMake files, and an imported `libimhex` target into the installation package [CMakeLists.txt:22](). When building external plugins, `IMHEX_EXTERNAL_PLUGIN_BUILD` configures `libimhex` as an `IMPORTED` shared library [lib/libimhex/CMakeLists.txt:82-84](), allowing external projects to compile against the installed ImHex SDK without needing the full repository source tree.

Sources: [CMakeLists.txt:22](), [lib/libimhex/CMakeLists.txt:82-84](), [cmake/modules/ImHexPlugin.cmake:39-55]()

---

# Page: Built-in Plugins

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/imhex.desktop](dist/imhex.desktop)
- [dist/imhex.mime.xml](dist/imhex.mime.xml)
- [lib/libimhex/include/hex/api/plugin_manager.hpp](lib/libimhex/include/hex/api/plugin_manager.hpp)
- [lib/libimhex/include/hex/plugin.hpp](lib/libimhex/include/hex/plugin.hpp)
- [lib/libimhex/source/api/plugin_manager.cpp](lib/libimhex/source/api/plugin_manager.cpp)
- [lib/libimhex/source/subcommands/subcommands.cpp](lib/libimhex/source/subcommands/subcommands.cpp)
- [main/CMakeLists.txt](main/CMakeLists.txt)
- [plugins/builtin/CMakeLists.txt](plugins/builtin/CMakeLists.txt)
- [plugins/builtin/include/content/command_line_interface.hpp](plugins/builtin/include/content/command_line_interface.hpp)
- [plugins/builtin/source/content/command_line_interface.cpp](plugins/builtin/source/content/command_line_interface.cpp)
- [plugins/builtin/source/content/pl_builtin_types.cpp](plugins/builtin/source/content/pl_builtin_types.cpp)
- [plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp](plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp)
- [plugins/builtin/source/plugin_builtin.cpp](plugins/builtin/source/plugin_builtin.cpp)
- [plugins/decompress/source/content/pl_functions.cpp](plugins/decompress/source/content/pl_functions.cpp)
- [plugins/diffing/CMakeLists.txt](plugins/diffing/CMakeLists.txt)
- [plugins/disassembler/CMakeLists.txt](plugins/disassembler/CMakeLists.txt)
- [plugins/disassembler/source/content/pl_builtin_types.cpp](plugins/disassembler/source/content/pl_builtin_types.cpp)
- [plugins/disassembler/source/content/pl_visualizers/disassembler.cpp](plugins/disassembler/source/content/pl_visualizers/disassembler.cpp)
- [plugins/disassembler/source/plugin_disassembler.cpp](plugins/disassembler/source/plugin_disassembler.cpp)
- [plugins/hashes/CMakeLists.txt](plugins/hashes/CMakeLists.txt)
- [plugins/ui/include/ui/widgets.hpp](plugins/ui/include/ui/widgets.hpp)
- [plugins/ui/source/ui/widgets.cpp](plugins/ui/source/ui/widgets.cpp)
- [plugins/windows/CMakeLists.txt](plugins/windows/CMakeLists.txt)
- [plugins/windows/include/views/view_tty_console.hpp](plugins/windows/include/views/view_tty_console.hpp)
- [plugins/windows/source/content/settings_entries.cpp](plugins/windows/source/content/settings_entries.cpp)
- [plugins/windows/source/content/ui_items.cpp](plugins/windows/source/content/ui_items.cpp)
- [plugins/windows/source/plugin_windows.cpp](plugins/windows/source/plugin_windows.cpp)
- [plugins/windows/source/views/view_tty_console.cpp](plugins/windows/source/views/view_tty_console.cpp)

</details>



This document describes the core plugins that are shipped and compiled with ImHex: `builtin`, `ui`, `fonts`, `visualizers`, `hashes`, `diffing`, `decompress`, `yara_rules`, `windows`, and `disassembler`. These plugins supply fundamental application logic, command-line handling, UI components, font management, and extended Pattern Language capabilities.

---

## Overview

ImHex's architecture relies on a modular plugin system managed by `PluginManager` [lib/libimhex/include/hex/api/plugin_manager.hpp:164-195](). While core APIs reside in `libimhex`, concrete views, tools, and background features are implemented inside built-in plugins loaded via `IMHEX_PLUGIN_SETUP_BUILTIN` [lib/libimhex/include/hex/plugin.hpp:85-87]().

### Architectural Layout

Title: "Core Plugin Responsibilities and Code Mappings"
```mermaid
graph TB
    subgraph "Core Application Space"
        mainExec["main"]
        libImHexCore["hex::PluginManager"]
    end
    
    subgraph "Built-in Plugin Space"
        builtinPlug["hex::plugin::builtin"]
        uiPlug["hex::ui::TextEditor"]
        fontsPlug["fonts::loader::loadFont"]
        decompressPlug["hex::plugin::decompress"]
        disasmPlug["disassembler"]
        windowsPlug["hex::plugin::windows::ViewTTYConsole"]
    end
    
    mainExec --> libImHexCore
    libImHexCore --> builtinPlug
    libImHexCore --> uiPlug
    libImHexCore --> fontsPlug
    libImHexCore --> decompressPlug
    libImHexCore --> disasmPlug
    libImHexCore --> windowsPlug
```
**Sources:** [plugins/builtin/source/plugin_builtin.cpp:48-113](), [plugins/windows/source/plugin_windows.cpp:53-67](), [lib/libimhex/include/hex/api/plugin_manager.hpp:164-195]()

---

## The builtin Plugin

The `builtin` plugin serves as the primary driver for ImHex, establishing default providers, views, command-line interfaces, tools, and project managers. It is initialized via `IMHEX_PLUGIN_SETUP_BUILTIN` [plugins/builtin/source/plugin_builtin.cpp:48-113]().

### Command-Line Interface & Subcommands
The `builtin` plugin registers a comprehensive suite of subcommands and options, handled via callbacks returning `CommandResult` [plugins/builtin/source/plugin_builtin.cpp:18-46](). Subcommands include `--help`, `--version`, `--open`, `--pattern`, `--calc`, and `--mcp` [plugins/builtin/source/plugin_builtin.cpp:18-46]().

Title: "Subcommand Processing Flow"
```mermaid
graph LR
    subgraph "CLI Space"
        Args["cmdArgs"]
        SubCmd["hex::subcommands::findSubCommand"]
    end
    
    subgraph "Execution Space"
        Handler["SubCommand::callback"]
        Result["hex::CommandResult"]
    end
    
    Args --> SubCmd
    SubCmd --> Handler
    Handler --> Result
```
**Sources:** [plugins/builtin/source/plugin_builtin.cpp:18-46](), [lib/libimhex/source/subcommands/subcommands.cpp:20-33]()

---

## The fonts Plugin

The `fonts` plugin manages the font rendering stack, integrating **ImGui FreeType** and loading bundled or system font assets. It is initialized via `IMHEX_LIBRARY_SETUP("Fonts")` [plugins/fonts/source/library_fonts.cpp:23]().

### Font Loading Pipeline
The `loadFont` function configures the `ImFontAtlas` and handles scaling and style adjustments [plugins/fonts/source/font_loader.cpp:13-106]().

Title: "Font Loading Data Flow"
```mermaid
graph LR
    subgraph "Configuration Space"
        Widget["fonts::FontSelector"]
        ScaleVal["ImHexApi::System::getGlobalScale"]
    end
    
    subgraph "Execution Space"
        Loader["fonts::loader::loadFont"]
        VarLoader["fonts::loader::loadFontVariations"]
    end
    
    subgraph "ImGui Space"
        Atlas["ImGui::GetIO().Fonts"]
        FreeType["ImGuiFreeTypeLoaderFlags"]
    end
    
    Widget --> Loader
    ScaleVal --> Loader
    Loader --> VarLoader
    Loader --> FreeType
    FreeType --> Atlas
```
**Sources:** [plugins/fonts/source/font_loader.cpp:13-112](), [plugins/fonts/source/font_settings.cpp:82-161]()

---

## The ui Plugin

The `ui` plugin provides complex interactive widgets, most notably `hex::ui::TextEditor`, which handles syntax highlighting, line numbers, code folding, and error navigation [plugins/ui/include/ui/text_editor.hpp:34-112]().

*   **Coordinates**: Uses `TextEditor::Coordinates` for line and column tracking [plugins/ui/include/ui/text_editor.hpp:50-72]().
*   **Rendering**: `Line::print` draws text to the ImGui draw list using token palettes [plugins/ui/source/ui/text_editor/render.cpp:42-78]().

Title: "TextEditor Data Association"
```mermaid
graph TD
    subgraph "Data Structures"
        Lines["hex::ui::TextEditor::Lines"]
        Line["hex::ui::TextEditor::Line"]
        Palette["hex::ui::TextEditor::Palette"]
    end

    subgraph "Rendering Methods"
        Print["hex::ui::TextEditor::Line::print"]
    end

    subgraph "State Tracking"
        Coords["hex::ui::TextEditor::Coordinates"]
        Selection["hex::ui::TextEditor::Range"]
    end

    Lines --> Line
    Line --> Print
    Palette --> Print
    Coords --> Selection
    Selection --> Lines
```
**Sources:** [plugins/ui/include/ui/text_editor.hpp:34-112](), [plugins/ui/source/ui/text_editor/render.cpp:42-78]()

---

## Specialized Built-in Plugins

ImHex bundles several domain-specific plugins that extend pattern evaluation, cryptography, diffing, scanning, and OS integration:

| Plugin Name | Primary Responsibility | Key Files / Entry Points |
| :--- | :--- | :--- |
| `decompress` | Compression and decompression helper functions for the Pattern Language (`zlib`, `bzip2`, `lzma`, `zstd`, `lz4`). | `plugins/decompress/source/content/pl_functions.cpp` [plugins/decompress/source/content/pl_functions.cpp:50-105]() |
| `disassembler` | Capstone-based disassembler integration and instruction pattern types. | `plugins/disassembler/source/plugin_disassembler.cpp` |
| `hashes` | Hash algorithms and checksum computation tools. | `plugins/hashes/CMakeLists.txt` [plugins/hashes/CMakeLists.txt:1-10]() |
| `diffing` | Binary file comparison and differing byte search engines. | `plugins/diffing/CMakeLists.txt` [plugins/diffing/CMakeLists.txt:1-10]() |
| `visualizers` | Advanced data visualizers (3D models, images, digital signals, tables). | `plugins/builtin/source/content/data_visualizers.cpp` |
| `yara_rules` | YARA rule compilation and pattern scanning integration. | `plugins/builtin/CMakeLists.txt` |
| `windows` | Windows-specific features, including system theme detection and the TTY serial console view (`ViewTTYConsole`). | `plugins/windows/source/plugin_windows.cpp` [plugins/windows/source/plugin_windows.cpp:53-67](), `plugins/windows/source/views/view_tty_console.cpp:15-24` [plugins/windows/source/views/view_tty_console.cpp:15-24]() |

### Windows TTY Console
The `windows` plugin implements `ViewTTYConsole`, providing a serial port configuration terminal with integrated baud rate controls and plotting capabilities via ImPlot [plugins/windows/source/views/view_tty_console.cpp:15-24]().

**Sources:** [plugins/decompress/source/content/pl_functions.cpp:50-105](), [plugins/windows/source/plugin_windows.cpp:53-67](), [plugins/windows/source/views/view_tty_console.cpp:15-24]()

---

# Page: Script Loader & MCP Integration

# Script Loader & MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/FindCoreClrEmbed.cmake](cmake/modules/FindCoreClrEmbed.cmake)
- [lib/libimhex/include/hex/mcp/server.hpp](lib/libimhex/include/hex/mcp/server.hpp)
- [lib/libimhex/source/mcp/client.cpp](lib/libimhex/source/mcp/client.cpp)
- [lib/libimhex/source/mcp/server.cpp](lib/libimhex/source/mcp/server.cpp)
- [main/forwarder/source/main.cpp](main/forwarder/source/main.cpp)
- [plugins/builtin/romfs/mcp/tools/list_open_data_sources.json](plugins/builtin/romfs/mcp/tools/list_open_data_sources.json)
- [plugins/builtin/romfs/mcp/tools/read_data.json](plugins/builtin/romfs/mcp/tools/read_data.json)
- [plugins/builtin/romfs/mcp/tools/select_data_source.json](plugins/builtin/romfs/mcp/tools/select_data_source.json)
- [plugins/decompress/CMakeLists.txt](plugins/decompress/CMakeLists.txt)
- [plugins/decompress/source/plugin_decompress.cpp](plugins/decompress/source/plugin_decompress.cpp)
- [plugins/script_loader/CMakeLists.txt](plugins/script_loader/CMakeLists.txt)
- [plugins/script_loader/include/loaders/dotnet/dotnet_loader.hpp](plugins/script_loader/include/loaders/dotnet/dotnet_loader.hpp)
- [plugins/script_loader/include/loaders/loader.hpp](plugins/script_loader/include/loaders/loader.hpp)
- [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp](plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp)
- [plugins/script_loader/source/plugin_script_loader.cpp](plugins/script_loader/source/plugin_script_loader.cpp)
- [plugins/script_loader/support/c/CMakeLists.txt](plugins/script_loader/support/c/CMakeLists.txt)
- [plugins/script_loader/support/c/include/script_api.hpp](plugins/script_loader/support/c/include/script_api.hpp)
- [plugins/script_loader/support/c/source/script_api/v1/bookmarks.cpp](plugins/script_loader/support/c/source/script_api/v1/bookmarks.cpp)
- [plugins/script_loader/support/dotnet/AssemblyLoader/AssemblyLoader.csproj](plugins/script_loader/support/dotnet/AssemblyLoader/AssemblyLoader.csproj)
- [plugins/script_loader/support/dotnet/AssemblyLoader/Program.cs](plugins/script_loader/support/dotnet/AssemblyLoader/Program.cs)
- [plugins/script_loader/templates/CSharp/ImHexLibrary/Bookmarks.cs](plugins/script_loader/templates/CSharp/ImHexLibrary/Bookmarks.cs)
- [plugins/script_loader/templates/CSharp/ImHexLibrary/Library.cs](plugins/script_loader/templates/CSharp/ImHexLibrary/Library.cs)
- [plugins/script_loader/templates/CSharp/ImHexLibrary/Logger.cs](plugins/script_loader/templates/CSharp/ImHexLibrary/Logger.cs)
- [plugins/script_loader/templates/CSharp/ImHexLibrary/Memory.cs](plugins/script_loader/templates/CSharp/ImHexLibrary/Memory.cs)
- [plugins/script_loader/templates/CSharp/ImHexLibrary/UI.cs](plugins/script_loader/templates/CSharp/ImHexLibrary/UI.cs)
- [plugins/script_loader/templates/CSharp/ImHexScript/Program.cs](plugins/script_loader/templates/CSharp/ImHexScript/Program.cs)

</details>



The `script_loader` plugin and the Model Context Protocol (MCP) implementation provide ImHex with advanced extensibility and AI integration capabilities. This system allows for the execution of managed code (.NET) within the ImHex process via CoreCLR embedding and provides a standardized JSON-RPC interface for external AI agents to interact with the hex editor's internal state.

Sources:
- [plugins/script_loader/source/plugin_script_loader.cpp:1-144]()
- [lib/libimhex/source/mcp/server.cpp:1-175]()

---

## 1. Script Loader Plugin

The `script_loader` plugin serves as the host for external scripts. It currently supports C# (.NET) via CoreCLR embedding and provides a C-based API for script authors to interact with ImHex's core features.

Sources:
- [plugins/script_loader/CMakeLists.txt:1-59]()
- [plugins/script_loader/source/plugin_script_loader.cpp:1-60]()

### 1.1 .NET CoreCLR Embedding
ImHex embeds the .NET runtime using the `nethost` and `hostfxr` libraries [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp:13-19](). This allows ImHex to load and execute compiled .NET assemblies (`.dll`) directly.

The build system leverages `FindCoreClrEmbed.cmake` to locate the installed .NET Core runtime (targeting version `10.0` or as configured) and its native hosting libraries (`nethost`) [cmake/modules/FindCoreClrEmbed.cmake:27-93]().

The `DotNetLoader` class handles the initialization of the CoreCLR [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp:128-175](). Key steps include:
1.  **Locating Hostfxr**: The loader searches for the .NET runtime's `hostfxr` library across platform-specific paths. On macOS, it specifically checks within the app bundle's `Frameworks` and library directories [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp:65-80]().
2.  **Runtime Initialization**: It initializes the runtime using a configuration file (`.runtimeconfig.json`) and retrieves the `load_assembly_and_get_function_pointer` delegate [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp:133-165]().
3.  **P/Invoke Overriding**: To allow scripts to call back into ImHex, a `PINVOKE_OVERRIDE` is registered. This uses the `pInvokeOverride` function to redirect calls to libraries like `cimgui` or `ImHex` to the internal module handles via `ImHexApi::System::getLibImHexModuleHandle()` [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp:49-58]().

Sources:
- [plugins/script_loader/source/loaders/dotnet/dotnet_loader.cpp:1-175]()
- [cmake/modules/FindCoreClrEmbed.cmake:1-93]()

### 1.2 Script Management
Scripts are discovered and presented in the ImHex UI under the **Extras > Run Script** menu [plugins/script_loader/source/plugin_script_loader.cpp:89-92]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `ScriptLoaders` | Tuple type holding enabled script loaders (e.g., `DotNetLoader`). | [plugins/script_loader/source/plugin_script_loader.cpp:19-23]() |
| `DotNetLoader` | Concrete implementation managing CoreCLR and assembly loading. | [plugins/script_loader/include/loaders/dotnet/dotnet_loader.hpp:11-24]() |
| `loadAllScripts()` | Iterates through registered loaders to populate the script list and registers background scripts as features. | [plugins/script_loader/source/plugin_script_loader.cpp:36-60]() |
| `addScriptsMenu()` | Manages the UI menu and handles script execution via `TaskManager::createTask`. | [plugins/script_loader/source/plugin_script_loader.cpp:86-131]() |

Sources:
- [plugins/script_loader/source/plugin_script_loader.cpp:1-144]()

### 1.3 C# Script API
Managed scripts interact with ImHex through a set of wrapper classes in the `ImHex` namespace, which use `[LibraryImport("ImHex")]` to call the internal C API [plugins/script_loader/templates/CSharp/ImHexLibrary/UI.cs:13-32]().

*   **UI Operations**: `ImHex.UI` provides methods for message boxes, toasts, and registering new views or menu items [plugins/script_loader/templates/CSharp/ImHexLibrary/UI.cs:34-100]().
*   **Memory Access**: `ImHex.Memory` allows reading and writing to the current provider and registering custom providers via the `IProvider` interface [plugins/script_loader/templates/CSharp/ImHexLibrary/Memory.cs:6-113]().

Sources:
- [plugins/script_loader/templates/CSharp/ImHexLibrary/UI.cs:1-103]()
- [plugins/script_loader/templates/CSharp/ImHexLibrary/Memory.cs:1-116]()

---

## 2. Model Context Protocol (MCP)

ImHex implements the **Model Context Protocol**, a JSON-RPC 2.0 based standard that allows AI models (like Claude or GPT) to use ImHex as a "tool" to read data, execute pattern code, and analyze binary files.

Sources:
- [lib/libimhex/source/mcp/server.cpp:1-175]()
- [lib/libimhex/include/hex/mcp/server.hpp:1-122]()

### 2.1 MCP Architecture
The system operates as a local socket server within ImHex, listening on port `19743` [lib/libimhex/include/hex/mcp/server.hpp:85]().

#### Data Flow: AI to ImHex
The following diagram illustrates how a request from an external AI agent is processed by the `hex::mcp::Server`.

Title: MCP Request Processing Flow
```mermaid
graph TD
    subgraph "ExternalSpace"
        AI["AIAgent"]
        CLI["hex::mcp::Client"]
    end

    subgraph "ImHexProcess"
        Socket["wolv::net::SocketServer"]
        JsonRpc["hex::mcp::JsonRpc::execute"]
        Dispatch["MethodDispatcher"]
        Tools["MCPToolCallbacks"]
    end

    AI -->|"JSON-RPC via Stdin"| CLI
    CLI -->|"TCP Socket (Port 19743)"| Socket
    Socket -->|"Raw Data"| JsonRpc
    JsonRpc -->|"method, params"| Dispatch
    Dispatch -->|"tools/call"| Tools
    Tools -->|"Result"| JsonRpc
    JsonRpc -->|"JSON Response"| CLI
    CLI -->|"Stdout"| AI
```

Sources:
- [lib/libimhex/source/mcp/server.cpp:111-173]()
- [lib/libimhex/source/mcp/client.cpp:20-47]()
- [lib/libimhex/include/hex/mcp/server.hpp:85-85]()

### 2.2 MCP Server Implementation
The `hex::mcp::Server` manages the lifecycle of the connection and the registration of "Primitives" (Tools, Resources, and Prompts).

*   **Server Lifecycle**: The server uses a `wolv::net::SocketServer` to accept connections. Upon connection, it sets the thread name to "MCP Server" for debugging [lib/libimhex/source/mcp/server.cpp:111-123]().
*   **JSON-RPC Handling**: The `JsonRpc` class validates requests against the 2.0 specification, handling batched messages and generating standard error codes like `MethodNotFound` (-32601) or `InvalidParams` (-32602) [lib/libimhex/source/mcp/server.cpp:16-65]().
*   **Primitive Registration**: Tools are registered via `addPrimitive`. The server stores these in a nested map `m_primitives` categorized by type (e.g., "tools") [lib/libimhex/include/hex/mcp/server.hpp:95-116]().

Sources:
- [lib/libimhex/source/mcp/server.cpp:111-173]()
- [lib/libimhex/include/hex/mcp/server.hpp:83-122]()

### 2.3 Available AI Tools
The `builtin` plugin registers several tools that allow the AI to interact with the current data providers and patterns:

| Tool Name | Source | Functionality |
| :--- | :--- | :--- |
| `read_data` | `plugins/builtin/romfs/mcp/tools/read_data.json` | Reads a range of bytes and returns them as structured text/base64 data. |
| `open_file` | `plugins/builtin/source/content/mcp_tools.cpp` | Creates a `hex.builtin.provider.file` and opens a file path provided by the AI. |
| `list_open_data_sources` | `plugins/builtin/romfs/mcp/tools/list_open_data_sources.json` | Iterates through active data sources to list all open providers. |
| `select_data_source` | `plugins/builtin/romfs/mcp/tools/select_data_source.json` | Switches the current focus to a specific provider ID. |

Sources:
- [lib/libimhex/source/mcp/server.cpp:126-158]()

---

## 3. Forwarder (Windows Specific)
On Windows, ImHex uses a `forwarder` executable (`imhex.exe` which launches `imhex-gui.exe`) to bridge the gap between GUI and Console subsystems [main/forwarder/source/main.cpp:1-24]().

This is critical for MCP and CLI usage because:
1.  **Console Management**: It detects if ImHex was launched from the explorer or a command prompt. If from explorer, it calls `FreeConsole()` to hide the background window [main/forwarder/source/main.cpp:42-45]().
2.  **I/O Redirection**: It creates pipes (`CreatePipe`) and redirects the child process's `hStdInput`, `hStdOutput`, and `hStdError` [main/forwarder/source/main.cpp:81-110]().
3.  **Process Sync**: It uses a Windows Job Object (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`) to ensure the GUI process dies if the forwarder/console is closed [main/forwarder/source/main.cpp:97-101]().

Title: Forwarder Execution Logic
```mermaid
graph LR
    subgraph "ForwarderProcess"
        Setup["setupConsoleWindow"]
        Pipe["CreatePipe"]
        Spawn["CreateProcessW"]
        Loop["ForwardingLoop"]
    end

    subgraph "MainApp"
        Init["PluginInitialization"]
        MCPServer["hex::mcp::Server::listen"]
    end

    Setup --> Pipe
    Pipe --> Spawn
    Spawn --> Loop
    Loop <-->|"PipeHandles"| Init
    Init --> MCPServer
```

Sources:
- [main/forwarder/source/main.cpp:1-168]()

---

# Page: Disassembler & Remote Plugins

# Disassembler & Remote Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/content_registry/disassemblers.hpp](lib/libimhex/include/hex/api/content_registry/disassemblers.hpp)
- [lib/libimhex/include/hex/helpers/binary_pattern.hpp](lib/libimhex/include/hex/helpers/binary_pattern.hpp)
- [lib/libimhex/source/helpers/binary_pattern.cpp](lib/libimhex/source/helpers/binary_pattern.cpp)
- [plugins/builtin/source/content/providers/command_provider.cpp](plugins/builtin/source/content/providers/command_provider.cpp)
- [plugins/disassembler/include/content/helpers/capstone.hpp](plugins/disassembler/include/content/helpers/capstone.hpp)
- [plugins/disassembler/include/content/views/view_disassembler.hpp](plugins/disassembler/include/content/views/view_disassembler.hpp)
- [plugins/disassembler/romfs/lang/en_US.json](plugins/disassembler/romfs/lang/en_US.json)
- [plugins/disassembler/source/content/disassemblers/capstone_architectures.cpp](plugins/disassembler/source/content/disassemblers/capstone_architectures.cpp)
- [plugins/disassembler/source/content/disassemblers/custom_architectures.cpp](plugins/disassembler/source/content/disassemblers/custom_architectures.cpp)
- [plugins/disassembler/source/content/views/view_disassembler.cpp](plugins/disassembler/source/content/views/view_disassembler.cpp)
- [plugins/remote/include/content/helpers/sftp_client.hpp](plugins/remote/include/content/helpers/sftp_client.hpp)
- [plugins/remote/include/content/providers/ssh_provider.hpp](plugins/remote/include/content/providers/ssh_provider.hpp)
- [plugins/remote/romfs/lang/en_US.json](plugins/remote/romfs/lang/en_US.json)
- [plugins/remote/source/content/helpers/sftp_client.cpp](plugins/remote/source/content/helpers/sftp_client.cpp)
- [plugins/remote/source/content/providers/ssh_provider.cpp](plugins/remote/source/content/providers/ssh_provider.cpp)
- [plugins/remote/source/plugin_remote.cpp](plugins/remote/source/plugin_remote.cpp)

</details>



This page covers the technical architecture and implementation details of ImHex's **Disassembler Plugin** and **Remote Plugin** (along with related remote/command data providers). These subsystems enable binary analysis through instruction decoding across various CPU architectures and remote file system access via SSH/SFTP or custom command execution.

---

## 1. Disassembler Plugin Architecture

The disassembler subsystem is implemented within the disassembler plugin and relies on the core disassembler registry to register, configure, and evaluate instruction streams.

### 1.1 Disassembler Registry & Base Interface

The core abstraction for disassembly engines is defined under `ContentRegistry::Disassemblers`. The base class `Architecture` defines virtual hooks for initialization (`start()`, `end()`), instruction decoding (`disassemble()`), settings UI (`drawSettings()`), and pattern language type formatting [lib/libimhex/include/hex/api/content_registry/disassemblers.hpp:40-57]().

The `Instruction` structure holds decoded instruction metadata such as memory address, file offset, size, hexadecimal opcode bytes, mnemonic, operators, instruction classification (`InstructionType`), branch targets, and relative branch flags [lib/libimhex/include/hex/api/content_registry/disassemblers.hpp:27-38]().

```mermaid
graph TD
    A["ContentRegistry::Disassemblers"] --> B["Architecture"]
    B --> C["CapstoneArchitecture"]
    B --> D["CustomArchitecture"]
    B --> E["Instruction"]
    B --> F["InstructionType"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Disassembler Content Registry Class Hierarchy*

Sources: [lib/libimhex/include/hex/api/content_registry/disassemblers.hpp:17-76]()

### 1.2 ViewDisassembler (`ViewDisassembler`)

`ViewDisassembler` is the primary ImHex user interface window for the disassembler plugin [plugins/disassembler/include/content/views/view_disassembler.hpp:13]() [plugins/disassembler/source/content/views/view_disassembler.cpp:29](). It subscribes to lifecycle events such as `EventProviderDeleted` and `EventRegionSelected` to synchronize disassembly buffers and current cursor positions [plugins/disassembler/source/content/views/view_disassembler.cpp:30-41]().

It manages per-provider states via `PerProvider` wrappers including:
- `m_currArchitecture`: Active disassembler architecture instance [plugins/disassembler/include/content/views/view_disassembler.hpp:39]()
- `m_disassembly`: Cached vector of decoded instructions [plugins/disassembler/include/content/views/view_disassembler.hpp:41]()
- `m_flowEdges`: Control flow graph edges calculated from jump/call instructions [plugins/disassembler/include/content/views/view_disassembler.hpp:42]() [plugins/disassembler/source/content/views/view_disassembler.cpp:96-121]()
- `m_selectedInstruction`: Currently focused instruction index [plugins/disassembler/include/content/views/view_disassembler.hpp:44]()

Sources: [plugins/disassembler/include/content/views/view_disassembler.hpp:1-53](), [plugins/disassembler/source/content/views/view_disassembler.cpp:29-61]()

### 1.3 Capstone Architecture Implementation (`CapstoneArchitecture`)

The built-in architectures are backed by the Capstone disassembly engine. `CapstoneArchitecture` implements `ContentRegistry::Disassemblers::Architecture` by initializing `cs_open` with target architectures, modes, and endianness settings [plugins/disassembler/source/content/disassemblers/capstone_architectures.cpp:101-139]().

It parses architecture configurations, handles detail modes (`CS_OPT_DETAIL`), and extracts direct target branch addresses via operand inspection helpers [plugins/disassembler/source/content/disassemblers/capstone_architectures.cpp:13-98]() [plugins/disassembler/source/content/disassemblers/capstone_architectures.cpp:124-126]().

Sources: [plugins/disassembler/source/content/disassemblers/capstone_architectures.cpp:101-140]()

### 1.4 Custom Architecture Implementation (`CustomArchitecture`)

In addition to Capstone, ImHex supports custom or scripting-defined disassembler specifications loaded from configuration files on disk. `CustomArchitecture` uses `::disasm::spec::Loader` to load specifications from paths defined in `hex::paths::Disassemblers` [plugins/disassembler/source/content/disassemblers/custom_architectures.cpp:75-79, 146-160]().

It inspects configuration settings via a visitor pattern (`SettingVisitorGui`) to render ImGui controls for custom disassembler parameters [plugins/disassembler/source/content/disassemblers/custom_architectures.cpp:16-71, 92-97]().

Sources: [plugins/disassembler/source/content/disassemblers/custom_architectures.cpp:1-163]()

---

## 2. Remote Plugin & Providers

The remote plugin provides data providers capable of opening and interacting with files over network protocols or arbitrary shell command pipelines.

### 2.1 SSH & SFTP Client Helper (`SSHClient`)

Network-based remote providers rely on `SSHClient`, a C++ wrapper around `libssh2` [plugins/remote/source/content/helpers/sftp_client.cpp:13-30](). It supports:
- TCP socket connection resolution using `getaddrinfo` and `socket` [plugins/remote/source/content/helpers/sftp_client.cpp:100-138]()
- Password authentication (`libssh2_userauth_password`) [plugins/remote/source/content/helpers/sftp_client.cpp:140-143]()
- Public key authentication (`libssh2_userauth_publickey_fromfile`) [plugins/remote/source/content/helpers/sftp_client.cpp:145-149]()
- SFTP directory listing (`libssh2_sftp_opendir`, `readdir`) and remote file handle operations [plugins/remote/source/content/helpers/sftp_client.cpp:152-202]()

Sources: [plugins/remote/source/content/helpers/sftp_client.cpp:1-202]()

### 2.2 SSH Provider (`SSHProvider`)

`SSHProvider` inherits from `prv::CachedProvider` and implements `prv::IProviderLoadInterface` [plugins/remote/include/content/providers/ssh_provider.hpp:12-13](). It exposes a UI load interface for inputting host, port, username, authentication type (password or key file), and navigating remote SFTP directories [plugins/remote/source/content/providers/ssh_provider.cpp:85-159]().

```mermaid
graph TD
    A["prv::CachedProvider"] --> B["SSHProvider"]
    B --> C["SSHClient"]
    C --> D["libssh2_session"]
    C --> E["LIBSSH2_SFTP"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: SSH Provider and Client Architecture*

Read and write operations delegate directly to the underlying remote file handle opened via SFTP or SSH subsystems [plugins/remote/source/content/providers/ssh_provider.cpp:32-35, 62-70]().

Sources: [plugins/remote/include/content/providers/ssh_provider.hpp:1-66](), [plugins/remote/source/content/providers/ssh_provider.cpp:14-82]()

### 2.3 Command Provider (`CommandProvider`)

The builtin module includes `CommandProvider`, which enables treating the input/output of an external shell command pipeline as a data provider [plugins/builtin/source/content/providers/command_provider.cpp:26]().

It supports execution configuration commands for reading (`m_readCommand`), writing (`m_writeCommand`), resizing (`m_resizeCommand`), and saving (`m_saveCommand`) [plugins/builtin/source/content/providers/command_provider.cpp:36-50]().

The internal helper `executeCommand` manages platform-specific process creation:
- **Windows**: Uses `CreatePipe`, `SetHandleInformation`, and `CreateProcessW` with standard handle redirection [plugins/builtin/source/content/providers/command_provider.cpp:55-139]().
- **POSIX**: Uses `pipe`, `fork`, `dup2` to bind standard streams, and `execl` to invoke `/bin/sh -c` [plugins/builtin/source/content/providers/command_provider.cpp:142-191]().

Sources: [plugins/builtin/source/content/providers/command_provider.cpp:1-219]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/build_helpers.cmake](cmake/build_helpers.cmake)
- [cmake/modules/ImHexPlugin.cmake](cmake/modules/ImHexPlugin.cmake)
- [cmake/sdk/CMakeLists.txt](cmake/sdk/CMakeLists.txt)
- [lib/libimhex/CMakeLists.txt](lib/libimhex/CMakeLists.txt)

</details>



The **Build System** parent page covers the CMake build configuration, compilation workflows, platform-specific packaging, continuous integration pipelines, and testing infrastructure for ImHex. ImHex utilizes CMake 3.25+ alongside custom helper modules to manage targets, third-party dependencies, compiler flags, and plugin compilation.

For deep technical details, refer to the child pages:
- [CMake Configuration](#7.1) — Root configuration, `build_helpers.cmake` utilities, dependency management, and build options.
- [Platform-Specific Building & Packaging](#7.2) — OS-specific build configs, bundling, and package generators for Windows, macOS, Linux, and WebAssembly.
- [CI/CD Pipeline](#7.3) — GitHub Actions workflows for automated building, testing, packaging, and distribution.
- [Testing Infrastructure](#7.4) — Unit tests, plugin tests, and ImGui test engine integration under `tests/`.

Sources: [CMakeLists.txt:1-112](), [cmake/build_helpers.cmake:1-192]()

## Build System Architecture

The build system orchestration connects root CMake configurations, helper scripts, core targets (`libimhex`, `main`), and plugin modules managed via `add_imhex_plugin`.

### Code Entity Build Orchestration Diagram
```mermaid
graph TB
    subgraph "Root Configuration Space"
        RootCMake["CMakeLists.txt"]
        BuildHelpers["cmake/build_helpers.cmake"]
    end
    
    subgraph "Core Target Space"
        LibImHex["libimhex"]
        MainExe["main"]
    end
    
    subgraph "Plugin Extension Space"
        ImHexPlugin["add_imhex_plugin()"]
        BuiltinPlugin["builtin"]
    end
    
    RootCMake --> BuildHelpers
    BuildHelpers --> LibImHex
    LibImHex --> MainExe
    BuildHelpers --> ImHexPlugin
    ImHexPlugin --> BuiltinPlugin
```
Sources: [CMakeLists.txt:52-109](), [cmake/build_helpers.cmake:1-192](), [cmake/modules/ImHexPlugin.cmake:1-154]()

## 7.1 CMake Configuration

For detailed documentation, see [CMake Configuration](#7.1).

The root `CMakeLists.txt` defines global build options, compiler standards (C++23), and dependency resolutions [CMakeLists.txt:1-48](). Helper macros located in `cmake/build_helpers.cmake` handle operating system detection via `detectOS()`, preprocessor definitions via `addDefines()`, and warning/hardening flags [cmake/build_helpers.cmake:109-192]().

Plugin compilation is standardized through the `add_imhex_plugin` macro defined in `cmake/modules/ImHexPlugin.cmake`, which supports both dynamic loading (`.hexplug`) and static linking (`IMHEX_STATIC_LINK_PLUGINS`) [cmake/modules/ImHexPlugin.cmake:1-30](). External plugin development is facilitated by the SDK configuration in `cmake/sdk/CMakeLists.txt` [cmake/sdk/CMakeLists.txt:1-73]().

Sources: [CMakeLists.txt:1-112](), [cmake/build_helpers.cmake:1-192](), [cmake/modules/ImHexPlugin.cmake:1-154](), [cmake/sdk/CMakeLists.txt:1-73]()

## 7.2 Platform-Specific Building & Packaging

For detailed documentation, see [Platform-Specific Building & Packaging](#7.2).

ImHex supports multi-platform compilation across Windows, macOS, Linux, and WebAssembly (Emscripten). Packaging is integrated via CPack and platform-specific scripts, generating installers on Windows, `.app` bundles on macOS, and AppImages, Flatpaks, or Snap packages on Linux. The `configurePackingResources()` macro sets up platform-specific packaging parameters [cmake/build_helpers.cmake:194-213]().

Sources: [cmake/build_helpers.cmake:156-213]()

## 7.3 CI/CD Pipeline

For detailed documentation, see [CI/CD Pipeline](#7.3).

Automated building, testing, static analysis, code signing, and binary releases are managed via GitHub Actions workflows. These workflows coordinate cross-platform builds, run test suites, and publish release artifacts to GitHub Releases and package repositories.

Sources: [CMakeLists.txt:1-112]()

## 7.4 Testing Infrastructure

For detailed documentation, see [Testing Infrastructure](#7.4).

The testing subsystem, housed under the `tests/` directory and enabled via `IMHEX_ENABLE_UNIT_TESTS`, covers algorithms, helper utilities, core components, and builtin plugins [CMakeLists.txt:25-28](), [CMakeLists.txt:90-98](). It integrates unit testing frameworks along with the ImGui Test Engine for UI component verification and uses specialized test providers like `TestProvider` [lib/libimhex/CMakeLists.txt:54]().

Sources: [CMakeLists.txt:25-28](), [CMakeLists.txt:90-98](), [lib/libimhex/CMakeLists.txt:54]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [cmake/build_helpers.cmake](cmake/build_helpers.cmake)
- [cmake/modules/ImHexPlugin.cmake](cmake/modules/ImHexPlugin.cmake)
- [cmake/modules/PostprocessBundle.cmake](cmake/modules/PostprocessBundle.cmake)
- [cmake/sdk/CMakeLists.txt](cmake/sdk/CMakeLists.txt)
- [dist/ImHex.run.xml](dist/ImHex.run.xml)
- [dist/fonts/move_private_use_area.py](dist/fonts/move_private_use_area.py)
- [dist/fonts/ttf_to_header_file.py](dist/fonts/ttf_to_header_file.py)
- [lib/libimhex/CMakeLists.txt](lib/libimhex/CMakeLists.txt)
- [lib/libimhex/include/hex/helpers/fs.hpp](lib/libimhex/include/hex/helpers/fs.hpp)
- [lib/libimhex/source/helpers/fs.cpp](lib/libimhex/source/helpers/fs.cpp)
- [lib/third_party/imgui/CMakeLists.txt](lib/third_party/imgui/CMakeLists.txt)
- [lib/third_party/imgui/backend/include/imgui_impl_opengl3_loader.h](lib/third_party/imgui/backend/include/imgui_impl_opengl3_loader.h)
- [lib/third_party/imgui/cimgui/CMakeLists.txt](lib/third_party/imgui/cimgui/CMakeLists.txt)
- [lib/third_party/imgui/imgui/CMakeLists.txt](lib/third_party/imgui/imgui/CMakeLists.txt)
- [lib/third_party/imgui/imgui/include/imconfig.h](lib/third_party/imgui/imgui/include/imconfig.h)
- [lib/third_party/yara/CMakeLists.txt](lib/third_party/yara/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes ImHex's CMake build system configuration, including build options, compiler requirements, dependency management, and the build flow. It covers root-level configuration [CMakeLists.txt:1-112](), build helper utilities [cmake/build_helpers.cmake:1-105](), flag management, dependency submodules, and how various build components interact.

For plugin-specific build configuration, see [Plugin Development](6.1). For platform-specific build instructions and CI/CD workflows, see [Platform-Specific Building](7.2) and [CI/CD Pipeline](7.3).

---

## Build Options

ImHex provides extensive CMake options to customize the build configuration. All options are defined in [CMakeLists.txt:3-39]() and can be set via `-D` flags when invoking CMake.

### Core Options Table

| Option | Default | Description |
|--------|---------|-------------|
| `IMHEX_STRIP_RELEASE` | ON | Strip symbols from release builds [CMakeLists.txt:5]() |
| `IMHEX_OFFLINE_BUILD` | OFF | Enable offline build [CMakeLists.txt:6]() |
| `IMHEX_ENABLE_LTO` | OFF | Enables Link Time Optimizations if possible [CMakeLists.txt:12]() |
| `IMHEX_USE_DEFAULT_BUILD_SETTINGS` | OFF | Use default build settings [CMakeLists.txt:13]() |
| `IMHEX_BUILD_HARDENING` | ON | Enable hardening flags for build [CMakeLists.txt:14]() |
| `IMHEX_STATIC_Link_PLUGINS` | OFF | Statically link all plugins into the main executable [CMakeLists.txt:36]() |
| `IMHEX_BUNDLE_PLUGIN_SDK` | ON | Enable bundling of Plugin SDK into install package [CMakeLists.txt:22]() |
| `IMHEX_MACOS_CREATE_BUNDLE` | ON | Creates a macOS .app bundle when building [CMakeLists.txt:17]() |
| `IMHEX_ENABLE_UNITY_BUILD` | OFF | Enables building ImHex as a unity build [CMakeLists.txt:18]() |
| `IMHEX_ENABLE_PRECOMPILED_HEADERS` | OFF | Enable precompiled headers [CMakeLists.txt:19]() |
| `IMHEX_ENABLE_CXX_MODULES` | OFF | Enable C++20 Module compilation [CMakeLists.txt:20]() |
| `IMHEX_ENABLE_CPPCHECK` | OFF | Enable cppcheck static analysis [CMakeLists.txt:21]() |

### Testing and Debug Options

| Option | Default | Description |
|--------|---------|-------------|
| `IMHEX_ENABLE_UNIT_TESTS` | OFF | Enable building unit tests [CMakeLists.txt:26]() |
| `IMHEX_ENABLE_PLUGIN_TESTS` | OFF | Enable building plugin tests [CMakeLists.txt:37]() |
| `IMHEX_ENABLE_IMGUI_TEST_ENGINE` | OFF | Enable the ImGui Test Engine [CMakeLists.txt:27]() |
| `IMHEX_ENABLE_STD_ASSERTS` | OFF | Enable debug asserts in the C++ std library [CMakeLists.txt:28]() |
| `IMHEX_COMPRESS_DEBUG_INFO` | ON | Compress debug information [CMakeLists.txt:30]() |
| `IMHEX_GENERATE_PDBS` | OFF | Enable generating PDB files in non-debug builds [CMakeLists.txt:31]() |
| `IMHEX_STRICT_WARNINGS` | ON | Enable most available warnings and treat them as errors [CMakeLists.txt:33]() |
| `IMHEX_DISABLE_STACKTRACE` | OFF | Disables support for printing stack traces [CMakeLists.txt:34]() |

Sources: [CMakeLists.txt:3-39]()

---

## CMake Configuration Flow

The build configuration follows a structured initialization sequence orchestrated by [CMakeLists.txt]() that sets up environment variables, detects platforms, validates submodules, and configures project targets.

### Configuration Sequence Diagram

This diagram bridges natural language configuration concepts with actual CMake functions and targets defined across the repository.

```mermaid
graph TB
    Start[""CMake Invocation""] --> LoadVersion[""loadVersion() in CMakeLists.txt:55""]
    LoadVersion --> ConfigureCMake[""configureCMake() in CMakeLists.txt:58""]
    ConfigureCMake --> Project[""project(ImHex) in CMakeLists.txt:59""]
    Project --> ConfigureProject[""configureProject() in CMakeLists.txt:65""]
    ConfigureProject --> SetDefault[""setDefaultBuiltTypeIfUnset() in CMakeLists.txt:71""]
    SetDefault --> DetectBadClone[""detectBadClone() in CMakeLists.txt:72""]
    DetectBadClone --> VerifyCompiler[""verifyCompiler() in CMakeLists.txt:73""]
    VerifyCompiler --> DetectPlugins[""detectBundledPlugins() in CMakeLists.txt:75""]
    DetectPlugins --> DetectOS[""detectOS() in cmake/build_helpers.cmake:156""]
    DetectOS --> AddDefines[""addDefines() in cmake/build_helpers.cmake:109""]
    AddDefines --> ConfigureResources[""configurePackingResources() in cmake/build_helpers.cmake:194""]
    ConfigureResources --> AddLibraries[""addBundledLibraries() in CMakeLists.txt:84""]
    AddLibraries --> BuildTargets[""add_subdirectory(lib/libimhex) / main""]
    BuildTargets --> AddTests[""add_subdirectory(tests) if IMHEX_ENABLE_UNIT_TESTS""]
    AddTests --> GenerateSDK[""generateSDKDirectory() if IMHEX_BUNDLE_PLUGIN_SDK""]
    GenerateSDK --> CreatePackage[""createPackage() in CMakeLists.txt:109""]
```

Sources: [CMakeLists.txt:55-112](), [cmake/build_helpers.cmake:4-21]()

### Version Loading and Git Metadata

Version information is loaded via `loadVersion()` and stored in version variables [CMakeLists.txt:55-56](). Additionally, Git commit hashes and branch names are resolved and injected into `source/api/imhex_api.cpp` using `addDefineToSource` [lib/libimhex/CMakeLists.txt:108-137]().

Sources: [CMakeLists.txt:55-56](), [lib/libimhex/CMakeLists.txt:108-137]()

---

## Build Helper Utilities

The [cmake/build_helpers.cmake]() script provides utility functions and macros for target-property queries, compiler flags, static analysis integration, and platform detection.

### Compiler Flag Management

ImHex provides language-specific flag wrappers that handle target type resolution (`INTERFACE` vs `PRIVATE`) [cmake/build_helpers.cmake:14-68]():

```mermaid
graph TB
    subgraph "Flag Functions"
        addCFlag[""addCFlag(flag [target])""]
        addCXXFlag[""addCXXFlag(flag [target])""]
        addObjCFlag[""addObjCFlag(flag [target])""]
        addLinkerFlag[""addLinkerFlag(flag [target])""]
    end
    
    subgraph "Target Inspection"
        getTarget[""getTarget(target, type_out)""]
    end
    
    addCFlag -.-> getTarget
    addCXXFlag -.-> getTarget
    addObjCFlag -.-> getTarget
```

Each function checks whether a target is `IMPORTED` using `getTarget()` to decide whether to apply options via `INTERFACE` or `PRIVATE` scope [cmake/build_helpers.cmake:14-21]().

Sources: [cmake/build_helpers.cmake:14-68]()

### Platform Detection: `detectOS()`

The `detectOS()` macro sets operating-system-specific compile definitions, install destinations, and build parameters [cmake/build_helpers.cmake:156-192]():

```mermaid
graph TD
    Start[""detectOS()""] --> CheckWin{"WIN32?"}
    CheckWin -- Yes --> SetWindows[""add_compile_definitions(OS_WINDOWS) & WIN32_LEAN_AND_MEAN""]
    CheckWin -- No --> CheckApple{"APPLE?"}
    CheckApple -- Yes --> SetMacOS[""add_compile_definitions(OS_MACOS) & enable_language(OBJC)""]
    CheckApple -- No --> CheckWeb{"EMSCRIPTEN?"}
    CheckWeb -- Yes --> SetWeb[""add_compile_definitions(OS_WEB)""]
    CheckWeb -- No --> CheckLinux[""add_compile_definitions(OS_LINUX) & SYSTEM_PLUGINS_LOCATION""]
```

Sources: [cmake/build_helpers.cmake:156-192]()

---

## Dependency Management

ImHex manages its dependencies using Git submodules located under `lib/third_party/` and `lib/external/` [.gitmodules:1-51](), alongside `vcpkg` manifest support configured in `CMakePresets.json` [CMakePresets.json:50-71]().

### Submodules & External Libraries

Key third-party submodules include:
* **nativefiledialog-extended**: `lib/third_party/nativefiledialog` [.gitmodules:1-4]()
* **yara**: `lib/third_party/yara/yara` [.gitmodules:5-8]()
* **xdgpp**: `lib/third_party/xdgpp` [.gitmodules:9-12]()
* **fmt**: `lib/third_party/fmt` [.gitmodules:13-16]()
* **capstone**: `lib/third_party/capstone` [.gitmodules:17-20]()
* **pattern_language**: `lib/external/pattern_language` [.gitmodules:33-35]()
* **libwolv**: `lib/external/libwolv` [.gitmodules:36-38]()
* **libromfs**: `lib/external/libromfs` [.gitmodules:30-32]()

Sources: [.gitmodules:1-51](), [CMakePresets.json:50-71]()

---

## libimhex Core Library

The core shared library `libimhex` is defined in [lib/libimhex/CMakeLists.txt](). It aggregates all primary APIs, UI abstractions, providers, data processor nodes, and helper utilities.

### Library Type & Export Rules

Depending on `IMHEX_STATIC_LINK_PLUGINS` and `IMHEX_EXTERNAL_PLUGIN_BUILD`, `libimhex` is compiled as a `SHARED` or `STATIC` library, or treated as an `IMPORTED` library for external plugin projects [lib/libimhex/CMakeLists.txt:75-90](). Under Windows, `WINDOWS_EXPORT_ALL_SYMBOLS` is enabled to automatically export symbols [lib/libimhex/CMakeLists.txt:154]().

Sources: [lib/libimhex/CMakeLists.txt:1-192]()

---

## SDK Generation for External Plugins

When `IMHEX_BUNDLE_PLUGIN_SDK` is enabled [CMakeLists.txt:22](), the build system bundles headers, libraries, and helper CMake scripts into an SDK package. External plugins consume this SDK via [cmake/sdk/CMakeLists.txt](), which sets up `libimhex` and tracing targets as `IMPORTED` libraries [cmake/sdk/CMakeLists.txt:50-73]().

Sources: [CMakeLists.txt:22](), [cmake/sdk/CMakeLists.txt:1-73]()

---

## Packaging and Installation

Packaging is configured through `configurePackingResources()` in [cmake/build_helpers.cmake:194-213]() and platform-specific install rules.

* **Windows**: Generates an MSI installer via CPack WIX generator [cmake/build_helpers.cmake:205-212]().
* **macOS**: Creates a `.app` application bundle when `IMHEX_MACOS_CREATE_BUNDLE` is active [CMakeLists.txt:17]().
* **Linux**: Utilizes `GNUInstallDirs` to place binaries and plugins into standard locations (`${CMAKE_INSTALL_LIBDIR}/imhex/plugins`) [cmake/build_helpers.cmake:180-186]().

Sources: [cmake/build_helpers.cmake:194-213](), [CMakeLists.txt:17]()

---

# Page: Platform-Specific Building & Packaging

# Platform-Specific Building & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [cmake/modules/FindmbedTLS.cmake](cmake/modules/FindmbedTLS.cmake)
- [dist/AppImage/AppRun.env.in](dist/AppImage/AppRun.env.in)
- [dist/AppImage/AppRun.sh](dist/AppImage/AppRun.sh)
- [dist/AppImage/Dockerfile](dist/AppImage/Dockerfile)
- [dist/AppImage/vcpkg-triplets/arm64-linux-release.cmake](dist/AppImage/vcpkg-triplets/arm64-linux-release.cmake)
- [dist/AppImage/vcpkg-triplets/gcc-16.cmake](dist/AppImage/vcpkg-triplets/gcc-16.cmake)
- [dist/AppImage/vcpkg-triplets/x64-linux-release.cmake](dist/AppImage/vcpkg-triplets/x64-linux-release.cmake)
- [dist/Arch/Dockerfile](dist/Arch/Dockerfile)
- [dist/compiling/docker.md](dist/compiling/docker.md)
- [dist/compiling/linux.md](dist/compiling/linux.md)
- [dist/compiling/macos.md](dist/compiling/macos.md)
- [dist/compiling/windows.md](dist/compiling/windows.md)
- [dist/flatpak/net.werwolv.ImHex.yaml](dist/flatpak/net.werwolv.ImHex.yaml)
- [dist/macOS/Brewfile](dist/macOS/Brewfile)
- [dist/macOS/arm64.Dockerfile](dist/macOS/arm64.Dockerfile)
- [dist/macOS/arm64.crosscompile.Dockerfile](dist/macOS/arm64.crosscompile.Dockerfile)
- [dist/msvc/Dockerfile](dist/msvc/Dockerfile)
- [dist/msvc/vcpkg-triplets/arm64-windows-msvc.cmake](dist/msvc/vcpkg-triplets/arm64-windows-msvc.cmake)
- [dist/msvc/vcpkg-triplets/x64-windows-msvc.cmake](dist/msvc/vcpkg-triplets/x64-windows-msvc.cmake)
- [dist/snap/snapcraft.yaml](dist/snap/snapcraft.yaml)
- [dist/vcpkg.json](dist/vcpkg.json)
- [dist/web/Dockerfile](dist/web/Dockerfile)
- [dist/web/Host.Dockerfile](dist/web/Host.Dockerfile)
- [dist/web/source/index.html](dist/web/source/index.html)
- [dist/web/source/robots.txt](dist/web/source/robots.txt)
- [dist/web/source/sitemap.xml](dist/web/source/sitemap.xml)
- [dist/web/source/splash_wasm.png](dist/web/source/splash_wasm.png)
- [dist/web/source/style.css](dist/web/source/style.css)
- [dist/web/source/wasm-config.js](dist/web/source/wasm-config.js)
- [lib/libimhex/source/helpers/default_paths.cpp](lib/libimhex/source/helpers/default_paths.cpp)
- [lib/third_party/imgui/backend/CMakeLists.txt](lib/third_party/imgui/backend/CMakeLists.txt)
- [lib/third_party/yara/crypto.h](lib/third_party/yara/crypto.h)
- [resources/dist/macos/AppIcon.icns](resources/dist/macos/AppIcon.icns)
- [resources/dist/macos/Info.plist.in](resources/dist/macos/Info.plist.in)
- [resources/dist/windows/LICENSE.rtf](resources/dist/windows/LICENSE.rtf)
- [resources/dist/windows/icon.ico](resources/dist/windows/icon.ico)
- [resources/dist/windows/imhex.manifest](resources/dist/windows/imhex.manifest)
- [resources/dist/windows/wix_banner.png](resources/dist/windows/wix_banner.png)
- [resources/dist/windows/wix_dialog.png](resources/dist/windows/wix_dialog.png)
- [resources/icon.svg](resources/icon.svg)
- [resources/projects/wix_banner.xcf](resources/projects/wix_banner.xcf)
- [resources/projects/wix_dialog.xcf](resources/projects/wix_dialog.xcf)
- [resources/resource.rc](resources/resource.rc)

</details>



This page details platform-specific build configurations, compiler settings, toolchain setups, and packaging mechanisms used to build ImHex across Windows, macOS, Linux, and WebAssembly. It covers CMake configurations, Dockerized cross-compilation environments, resource bundling, and runtime environment integrations.

For general CMake configuration and build options, see [7.1 CMake Configuration](). For CI/CD automation of these builds, see [7.3 CI/CD Pipeline]().

---

## Overview and Platform Detection

ImHex supports building on Windows, macOS, Linux, and WebAssembly via platform-specific blocks in CMake. The build system detects the target platform and configures compile definitions, system dependencies, and installation prefixes accordingly.

### Platform Path Resolution Flow

```mermaid
flowchart TD
    Start["hex::paths::getDataPaths()"]
    CheckWin{"defined(OS_WINDOWS)"}
    CheckMac{"defined(OS_MACOS)"}
    CheckWebLinux{"defined(OS_LINUX) || defined(OS_WEB)"}
    
    PortableCheck{"ImHexApi::System::isPortableVersion()"}
    LocalAppData["SHGetKnownFolderPath(FOLDERID_LocalAppData)"]
    AppSupport["wolv::io::fs::getApplicationSupportDirectoryPath()"]
    XdgData["xdg::DataHomeDir() & xdg::DataDirs()"]
    
    Start --> CheckWin
    CheckWin -->|Yes| PortableCheck
    PortableCheck -->|No| LocalAppData
    PortableCheck -->|Yes| ExePath["executable parent_path()"]
    LocalAppData --> ExePath
    
    CheckWin -->|No| CheckMac
    CheckMac -->|Yes| AppSupport
    CheckMac -->|No| CheckWebLinux
    CheckWebLinux -->|Yes| XdgData
```
Sources: [lib/libimhex/source/helpers/default_paths.cpp:21-78]()

### Platform-Specific Definitions

| Platform | Compile Definition | Data Path Strategy | Source Reference |
|----------|-------------------|--------------------|------------------|
| Windows | `OS_WINDOWS` | `FOLDERID_LocalAppData` or Exe Dir | [lib/libimhex/source/helpers/default_paths.cpp:31-41]() |
| macOS | `OS_MACOS` | Application Support directory (`imhex`) | [lib/libimhex/source/helpers/default_paths.cpp:45]() |
| Linux | `OS_LINUX` | XDG Data Home and Data Dirs (`imhex`) | [lib/libimhex/source/helpers/default_paths.cpp:49-54]() |
| WebAssembly | `OS_WEB` | Emscripten virtual filesystem via XDG | [lib/libimhex/source/helpers/default_paths.cpp:49]() |

Sources: [lib/libimhex/source/helpers/default_paths.cpp:21-55]()

---

## Windows Build Configuration

Windows builds target MSYS2 (UCRT64) and MSVC toolchains. Dependency acquisition and resource bundling are handled via specific scripts and resource scripts.

### MSYS2 and MSVC Toolchains
- **MSYS2**: Uses `pacboy` via `dist/get_deps_msys2.sh` to fetch native UCRT64 packages like `capstone`, `mbedtls`, and `curl-winssl`. Build commands use Ninja within the UCRT64 shell [dist/compiling/windows.md:3-21]().
- **MSVC (Dockerized/Wine)**: The `dist/msvc/Dockerfile` downloads Visual Studio Build Tools via `mstorsjo/msvc-wine` and installs dependencies using `vcpkg` with custom triplets (`x64-windows-msvc`, `arm64-windows-msvc`) [dist/msvc/Dockerfile:7-137]().

### Resources, Manifests, and Version Information
Windows builds embed application resources, icons, and manifests defined in `resources/resource.rc` [resources/resource.rc:1-34]().
- **Icons**: References `dist/windows/icon.ico` for `GLFW_ICON` and `IDI_ICON1` [resources/resource.rc:3-4]().
- **Manifest**: Binds `dist/windows/imhex.manifest` as resource type `24` (compatibility and DPI awareness) [resources/resource.rc:5]().
- **Version Info**: Fills `VERSIONINFO` blocks using project version macros (`PROJECT_VERSION_MAJOR`, `PROJECT_VERSION_MINOR`, `PROJECT_VERSION_PATCH`) and company metadata (`WerWolv`) [resources/resource.rc:7-33]().

Sources: [dist/compiling/windows.md:1-21](), [dist/msvc/Dockerfile:7-137](), [resources/resource.rc:1-34]()

---

## macOS Build Configuration

macOS builds target both Intel (x86_64) and Apple Silicon (ARM64). CI and release packages are produced using Dockerized cross-compilation environments.

### Cross-Compilation (ARM64)
ARM64 builds run inside a container based on `ghcr.io/werwolv/macos-crosscompile` [dist/macOS/arm64.Dockerfile:2]().
- **Toolchain**: Uses `osxcross` with `o64-clang`, `o64-clang++`, and Objective-C wrappers [dist/macOS/arm64.Dockerfile:102]().
- **SDK & Deployment Target**: Targets `MacOSX15.0.sdk` with deployment target `11.0` or `13.3` [dist/macOS/arm64.Dockerfile:4, 31, 107, 116]().
- **Dependency Management**: Dependencies are installed via `vcpkg` using the `arm-osx-mytriplet` triplet [dist/macOS/arm64.Dockerfile:54-64](). `libmagic` requires a two-stage build: a native system installation followed by cross-compilation using `HOST=$OSXCROSS_HOST` [dist/macOS/arm64.Dockerfile:78-86]().
- **Bundle Post-processing**: Uses `install_name_tool` and `otool` to correct library paths inside the generated `ImHex.app` bundle [dist/macOS/arm64.Dockerfile:24-26, 131]().

Sources: [dist/macOS/arm64.Dockerfile:1-131](), [dist/compiling/macos.md:1-22]()

---

## Linux Distributions & Packaging

Linux packaging covers universal containerized formats like AppImage and Snap, alongside distribution helper scripts.

### AppImage Build Pipeline
AppImages are built using `dist/AppImage/Dockerfile` based on an AlmaLinux / manylinux environment with a precompiled GCC 16 and glibc 2.28 sysroot [dist/AppImage/Dockerfile:2-50]().
- **Dependency Resolution**: Uses `vcpkg` with manifest mode (`dist/vcpkg.json`) and `x64-linux-release` or `arm64-linux-release` triplets [dist/AppImage/Dockerfile:79-92]().
- **Bundling**: Leverages `linuxdeploy` to gather shared libraries into an `AppDir`, appending standard C++ runtimes (`libstdc++.so.6`, `libgcc_s.so.1`) [dist/AppImage/Dockerfile:148-165]().

### Snap Package (`snapcraft.yaml`)
Snap packages are configured via `dist/snap/snapcraft.yaml` with `classic` confinement [dist/snap/snapcraft.yaml:3-8]().
- **Parts**: Builds ImHex using CMake/Ninja with GCC 16 and stages required X11, Wayland, and graphic dependencies (`libwayland-client0`, `libxkbcommon0`, `libmagic1t64`, `libmbedtls21`) [dist/snap/snapcraft.yaml:38-111]().
- **GPU Integration**: Integrates the `gpu-2604` snap via a wrapper script (`gpu-2604-wrapper`) to handle graphics driver bridging in classic confinement [dist/snap/snapcraft.yaml:130-153]().

Sources: [dist/AppImage/Dockerfile:1-176](), [dist/snap/snapcraft.yaml:1-169]()

---

## WebAssembly (WASM) Build & Runtime

The WebAssembly target compiles ImHex into browser-executable WASM binaries using Emscripten.

### WebAssembly Loading Flow

```mermaid
flowchart TD
    FetchSize["fetch('imhex.wasm.size')"] --> GotSize["wasmSize parsed"]
    InstStream["WebAssembly.instantiateStreaming()"] --> PatchStream["monkeyPatch() wraps ReadableStream"]
    PatchStream --> ProgressCallback["progressFun() updates --progress CSS"]
    Instantiate["instantiateWasm()"] --> SetCursors["glfwSetCursorCustom() maps cursor IDs"]
    SetCursors --> CanvasInit["WebGL2 Context & Canvas Ready"]
```
Sources: [dist/web/source/wasm-config.js:1-186]()

### Dockerized WASM Build (`dist/web/Dockerfile`)
- **Emscripten SDK**: Uses `emscripten/emsdk:6.0.6` as the build base [dist/web/Dockerfile:1]().
- **Dependencies**: `vcpkg` installs `libmagic`, `freetype`, `mbedtls`, `zlib`, `bzip2`, `liblzma`, and `zstd` with the `wasm32-emscripten` triplet [dist/web/Dockerfile:38-44]().
- **Compilation Flags**: Configures CMake with `-DIMHEX_OFFLINE_BUILD=ON`, `-DIMHEX_STATIC_LINK_PLUGINS=ON`, and patches Emscripten toolchain flags to include `-pthread` [dist/web/Dockerfile:25-28, 60-74]().
- **Output Artifacts**: Produces `imhex.wasm`, `imhex.js`, and static web assets packaged into an Nginx container [dist/web/Dockerfile:86-110]().

### Web Runtime Integration (`wasm-config.js` & `index.html`)
- **Progress Bar & Size Tracking**: Reads `imhex.wasm.size` to calculate exact download percentages during `instantiateStreaming` [dist/web/source/wasm-config.js:1-70]() [dist/web/source/index.html:75-80]().
- **Cursor Management**: `glfwSetCursorCustom` intercepts GLFW cursor creation requests and assigns CSS cursor styles (e.g. `text`, `crosshair`, `pointer`, `ew-resize`) to the HTML body [dist/web/source/wasm-config.js:72-102]().
- **Touch Input Handling**: Translates long touch events (400ms) on the canvas into simulated right-click `MouseEvent` actions for mobile browser support [dist/web/source/wasm-config.js:133-154]().

Sources: [dist/web/Dockerfile:1-110](), [dist/web/source/wasm-config.js:1-188](), [dist/web/source/index.html:1-106]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/codecov.yml](.github/codecov.yml)
- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/dl-cache.yml](.github/workflows/dl-cache.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale_issues.yml](.github/workflows/stale_issues.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [VERSION](VERSION)

</details>



## Purpose and Scope

This document details ImHex's automated Continuous Integration and Continuous Deployment (CI/CD) pipeline, implemented via GitHub Actions workflows. It covers the build matrix for multiple architectures, automated unit testing with sanitizers, static security analysis, artifact generation, code signing, distribution channels, and GitHub issue templates.

For details on the underlying CMake build configuration, see [CMake Configuration](). For platform-specific compilation parameters, see [Platform-Specific Building]().

## Workflow Overview

The pipeline consists of several specialized GitHub Actions workflows located in `.github/workflows/`:

Title: GitHub Actions Workflow Architecture
```mermaid
graph TB
    subgraph "Triggers"
        PushMaster["Git Push / Pull Request [.github/workflows/build.yml]()"]
        Schedule["Cron Schedule [.github/workflows/analysis.yml]()"]
        ReleasePub["Release Published [.github/workflows/release.yml]()"]
        NightlyCron["Daily Schedule [.github/workflows/nightly_release.yml]()"]
    end
    
    subgraph "Workflows"
        BuildYML["build.yml<br/>Multi-platform Build Matrix"]
        TestsYML["tests.yml<br/>Unit Tests & Coverage"]
        AnalysisYML["analysis.yml<br/>CodeQL Static Analysis"]
        ReleaseYML["release.yml<br/>Release Distribution & SignPath"]
        NightlyYML["nightly_release.yml<br/>Nightly & Snapcraft Update"]
    end
    
    subgraph "Outputs"
        Artifacts["Build Artifacts (MSI, Portable ZIP, Web)"]
        Coverage["Test Coverage & Sanitizer Reports"]
        SecurityAlerts["CodeQL Security Findings"]
        GitHubRelease["GitHub Releases & AUR"]
    end
    
    PushMaster --> BuildYML
    PushMaster --> TestsYML
    Schedule --> AnalysisYML
    NightlyCron --> NightlyYML
    ReleasePub --> ReleaseYML
    
    BuildYML --> Artifacts
    TestsYML --> Coverage
    AnalysisYML --> SecurityAlerts
    ReleaseYML --> GitHubRelease
    NightlyYML --> GitHubRelease
```
Sources: [.github/workflows/build.yml:7-15](), [.github/workflows/tests.yml:3-14](), [.github/workflows/analysis.yml:3-6](), [.github/workflows/release.yml:6-15](), [.github/workflows/nightly_release.yml:6-9]()

### Workflow Trigger Matrix

| Workflow File | Push / PR | Schedule / Cron | Release Event | Manual Dispatch |
|---------------|-----------|-----------------|---------------|-----------------|
| `.github/workflows/build.yml` | ✓ (`master`, `releases/*`, `tests/*`, `feature/*`) | - | - | ✓ |
| `.github/workflows/tests.yml` | ✓ (`master`, `releases/*`, `tests/*`, `feature/*`) | - | - | ✓ |
| `.github/workflows/analysis.yml` | - | ✓ (Daily) | - | ✓ |
| `.github/workflows/release.yml` | - | - | ✓ (`published`) | ✓ |
| `.github/workflows/nightly_release.yml` | - | ✓ (Daily) | - | ✓ |
| `.github/workflows/dl-cache.yml` | - | - | - | ✓ |

Sources: [.github/workflows/build.yml:7-15](), [.github/workflows/tests.yml:3-14](), [.github/workflows/analysis.yml:3-6](), [.github/workflows/release.yml:6-15](), [.github/workflows/nightly_release.yml:6-9](), [.github/workflows/dl-cache.yml:6-12]()

## Build Workflow (`build.yml`)

The main compilation pipeline is defined in [.github/workflows/build.yml](), executing matrix builds across Windows, Linux, macOS, and WebAssembly targets with `ccache` caching and concurrency cancellation.

Title: Windows MSYS2 Compilation Pipeline
```mermaid
graph LR
    Checkout["actions/checkout@v7<br/>[.github/workflows/build.yml]()"] --> Ccache["hendrikmuhs/ccache-action<br/>[.github/workflows/build.yml]()"]
    Ccache --> MSYS2["msys2/setup-msys2@v2<br/>[.github/workflows/build.yml]()"]
    MSYS2 --> Deps["dist/get_deps_msys2.sh<br/>[.github/workflows/build.yml]()"]
    Deps --> DotNet["actions/setup-dotnet@v6<br/>[.github/workflows/build.yml]()"]
    DotNet --> CMake["cmake -G Ninja<br/>[.github/workflows/build.yml]()"]
    CMake --> Ninja["ninja install<br/>[.github/workflows/build.yml]()"]
    Ninja --> WiX["WiX Toolkit / CPack<br/>[.github/workflows/build.yml]()"]
    WiX --> PDB["cv2pdb.exe PDB Generation<br/>[.github/workflows/build.yml]()"]
```
Sources: [.github/workflows/build.yml:60-151]()

### Windows MSYS2 Build Configuration

Windows builds target both `x86_64` (ucrt64) and `arm64` (clangarm64) using MSYS2 runners (`windows-2025` and `windows-11-arm`) [.github/workflows/build.yml:37-45](). 

Key CMake flags passed during configuration:
* `-DCMAKE_BUILD_TYPE=RelWithDebInfo` [.github/workflows/build.yml:101]()
* `-DIMHEX_GENERATE_PACKAGE=ON` [.github/workflows/build.yml:103]()
* `-DIMHEX_PATTERNS_PULL_MASTER=ON` [.github/workflows/build.yml:105]()
* `-DUSE_SYSTEM_CAPSTONE=ON -DUSE_SYSTEM_MD4C=ON` [.github/workflows/build.yml:108-109]()
* `-DIMHEX_GENERATE_PDBS=ON -DIMHEX_REPLACE_DWARF_WITH_PDB=ON` [.github/workflows/build.yml:110-111]()

### Debug Symbol Processing & Portable Mode
Executables (`imhex.exe`, `imhex-gui.exe`, `libimhex.dll`) and plugins (`plugins/*.hexplug`) undergo DWARF-to-PDB conversion via `cv2pdb` [.github/workflows/build.yml:136-142](). Furthermore, portable ZIP distributions include a `PORTABLE` marker file generated as:
```bash
echo "ImHex checks for the existence of this file to determine if it is running in portable mode." > $PWD/install/PORTABLE
```
Sources: [.github/workflows/build.yml:152]()

Additionally, an optional NoGPU package downloads Mesa3D software rendering components (`opengl32.dll`) for systems without dedicated hardware acceleration [.github/workflows/build.yml:198-213]().

Sources: [.github/workflows/build.yml:1-215]()

## Testing and Analysis Workflows

### Unit Tests & Integration Tests (`tests.yml`)
The unit testing workflow[.github/workflows/tests.yml]() builds ImHex using `gcc-16` / `g++-16` with strict sanitizer instrumentation and coverage flags:
```bash
-DCMAKE_C_FLAGS="-fuse-ld=lld -fsanitize=address,leak,undefined -fno-sanitize-recover=all --coverage"
-DCMAKE_CXX_FLAGS="-fuse-ld=lld -fsanitize=address,leak,undefined -fno-sanitize-recover=all --coverage"
```
Sources: [.github/workflows/tests.yml:65-66]()

It runs `ctest`[.github/workflows/tests.yml:81](), Pattern Language CLI integration scripts via `python tests/integration/integration.py` [.github/workflows/tests.yml:76](), and localization maintenance checks via `dist/langtool.py` [.github/workflows/tests.yml:115-117]().

Title: Test and Analysis Pipeline
```mermaid
graph LR
    Checkout["actions/checkout@v7<br/>[.github/workflows/tests.yml]()"] --> DepDebian["dist/get_deps_debian.sh<br/>[.github/workflows/tests.yml]()"]
    DepDebian --> CMakeTest["cmake -DIMHEX_ENABLE_UNIT_TESTS=ON<br/>[.github/workflows/tests.yml]()"]
    CMakeTest --> CTest["ctest --output-on-failure<br/>[.github/workflows/tests.yml]()"]
    CTest --> LangTool["python3 dist/langtool.py<br/>[.github/workflows/tests.yml]()"]
```
Sources: [.github/workflows/tests.yml:37-118]()

### Static Analysis (`analysis.yml`)
CodeQL static analysis runs daily via [.github/workflows/analysis.yml](), initializing the C++ CodeQL database, compiling with `ccache`, and running security queries while excluding the `script_loader` plugin [.github/workflows/analysis.yml:24-60]().

Sources: [.github/workflows/tests.yml:1-118](), [.github/workflows/analysis.yml:1-66]()

## Release & Nightly Distribution Workflows

### Release Pipeline (`release.yml`)
Triggered upon publishing a GitHub Release [.github/workflows/release.yml:7-8](), `release.yml` verifies the version against `VERSION` [.github/workflows/release.yml:31](), tags dependent repositories (`PatternLanguage`, `ImHex-Patterns`, `imhex-download-sdk`) [.github/workflows/release.yml:41-73](), creates source tarballs [.github/workflows/release.yml:102](), downloads binary build artifacts [.github/workflows/release.yml:105](), and submits Windows installers for automated code signing via SignPath [.github/workflows/release.yml:161-170]().

### Nightly Releases (`nightly_release.yml`)
The nightly workflow [.github/workflows/nightly_release.yml]() executes daily at midnight (`0 0 * * *`) [.github/workflows/nightly_release.yml:8](). It verifies whether new commits exist since the `nightly` tag [.github/workflows/nightly_release.yml:28](), builds changelogs [.github/workflows/nightly_release.yml:86](), updates the git tag [`nightly`] [.github/workflows/nightly_release.yml:98](), edits release assets via the GitHub CLI [`gh`] [.github/workflows/nightly_release.yml:105-113](), publishes Linux Snap packages via Snapcraft [`snapcraft`] [.github/workflows/nightly_release.yml:124-131](), and dispatches web updates to `WerWolv/ImHexWebsite` [.github/workflows/nightly_release.yml:140-146]().

Sources: [.github/workflows/release.yml:1-279](), [.github/workflows/nightly_release.yml:1-146]()

## Issue Templates & Maintenance

To standardize feedback, structured YAML issue templates are provided under `.github/ISSUE_TEMPLATE/`:
* **Bug Report (`bug_report.yaml`)**: Captures OS dropdowns, reproduction steps, version inputs, and build types [.github/ISSUE_TEMPLATE/bug_report.yaml:1-57]().
* **Feature Request (`feature_request.yaml`)**: Gathers feature descriptions, utility rationales, and Proof-of-Concept (PoC) intentions [.github/ISSUE_TEMPLATE/feature_request.yaml:1-26]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-57](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-26]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/events/events_interaction.hpp](lib/libimhex/include/hex/api/events/events_interaction.hpp)
- [lib/libimhex/include/hex/api/events/requests_interaction.hpp](lib/libimhex/include/hex/api/events/requests_interaction.hpp)
- [lib/libimhex/include/hex/api/imhex_api/hex_editor.hpp](lib/libimhex/include/hex/api/imhex_api/hex_editor.hpp)
- [lib/libimhex/include/hex/helpers/codepage.hpp](lib/libimhex/include/hex/helpers/codepage.hpp)
- [lib/libimhex/include/hex/helpers/crypto.hpp](lib/libimhex/include/hex/helpers/crypto.hpp)
- [lib/libimhex/include/hex/helpers/string_codec.hpp](lib/libimhex/include/hex/helpers/string_codec.hpp)
- [lib/libimhex/include/hex/helpers/unicode.hpp](lib/libimhex/include/hex/helpers/unicode.hpp)
- [lib/libimhex/include/hex/test/tests.hpp](lib/libimhex/include/hex/test/tests.hpp)
- [lib/libimhex/source/helpers/codepage.cpp](lib/libimhex/source/helpers/codepage.cpp)
- [lib/libimhex/source/helpers/crypto.cpp](lib/libimhex/source/helpers/crypto.cpp)
- [lib/libimhex/source/helpers/unicode.cpp](lib/libimhex/source/helpers/unicode.cpp)
- [lib/libimhex/source/test/tests.cpp](lib/libimhex/source/test/tests.cpp)
- [lib/third_party/imgui/imgui_test_engine/CMakeLists.txt](lib/third_party/imgui/imgui_test_engine/CMakeLists.txt)
- [plugins/builtin/include/content/views/view_logs.hpp](plugins/builtin/include/content/views/view_logs.hpp)
- [plugins/builtin/source/content/data_processor_nodes/decode_nodes.cpp](plugins/builtin/source/content/data_processor_nodes/decode_nodes.cpp)
- [plugins/builtin/source/content/project/import.cpp](plugins/builtin/source/content/project/import.cpp)
- [plugins/builtin/source/content/project/internal.hpp](plugins/builtin/source/content/project/internal.hpp)
- [plugins/builtin/source/content/project/lifecycle.cpp](plugins/builtin/source/content/project/lifecycle.cpp)
- [plugins/builtin/source/content/project/providers.cpp](plugins/builtin/source/content/project/providers.cpp)
- [plugins/builtin/source/content/project/registration.cpp](plugins/builtin/source/content/project/registration.cpp)
- [plugins/builtin/source/content/project/sidebar.cpp](plugins/builtin/source/content/project/sidebar.cpp)
- [plugins/builtin/source/content/project/storage.cpp](plugins/builtin/source/content/project/storage.cpp)
- [plugins/builtin/source/content/views/view_logs.cpp](plugins/builtin/source/content/views/view_logs.cpp)
- [plugins/builtin/tests/source/main.cpp](plugins/builtin/tests/source/main.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/algorithms/CMakeLists.txt](tests/algorithms/CMakeLists.txt)
- [tests/algorithms/source/aes.cpp](tests/algorithms/source/aes.cpp)
- [tests/algorithms/source/crypto.cpp](tests/algorithms/source/crypto.cpp)
- [tests/algorithms/source/endian.cpp](tests/algorithms/source/endian.cpp)
- [tests/common/CMakeLists.txt](tests/common/CMakeLists.txt)
- [tests/helpers/source/common.cpp](tests/helpers/source/common.cpp)
- [tests/helpers/source/encoding.cpp](tests/helpers/source/encoding.cpp)
- [tests/plugins/CMakeLists.txt](tests/plugins/CMakeLists.txt)
- [tests/plugins/source/plugins.cpp](tests/plugins/source/plugins.cpp)

</details>



## Purpose and Scope

The testing infrastructure of ImHex provides automated verification for core algorithms, cryptographic functions, data provider subsystems, helper utilities, and builtin plugins. Located primarily under the `tests/` directory and integrated into the CMake build configuration [tests/CMakeLists.txt:1-11](), the testing architecture combines lightweight custom C++ test sequences with ImGui Test Engine integration for graphical user interface verification. 

Sources: `[tests/CMakeLists.txt:1-11]()`, `[plugins/builtin/tests/source/main.cpp:1-25]()`

---

## 1. Test Directory Structure & Organization

The `tests/` directory is modularly divided into separate CMake subprojects that target different layers of the ImHex codebase:

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Directory Organization"]
    A["RootTests"] --> B["tests_common"]
    A --> C["helpers"]
    A --> D["algorithms"]
    A --> E["plugins"]
    end

    subgraph CodeEntitySpace["Code Targets"]
    B --> F["tests_common (tests/common)"]
    C --> G["helpers_test (tests/helpers)"]
    D --> H["algorithms_test (tests/algorithms/CMakeLists.txt)"]
    E --> I["builtin_tests (plugins/builtin/tests)"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Bridge from test directory categories to CMake targets.*

- `tests/common`: Shared utilities and fixtures used across multiple test binaries.
- `tests/helpers`: Unit tests for string codecs, codepages, filesystems, and unicode helpers.
- `tests/algorithms`: Verification for numerical operations, endianness swapping, AES, and cryptographic hashing/checksum algorithms (CRC, MD5, SHA families) [tests/algorithms/CMakeLists.txt:7-29]().
- `tests/plugins`: Integration tests for builtin plugins, such as encoding table choosers, legacy project importers, and memory providers [plugins/builtin/tests/source/main.cpp:24-148]().

Sources: `[tests/CMakeLists.txt:1-12]`, `[tests/algorithms/CMakeLists.txt:1-49]()`

---

## 2. Core Test Harness & Assertions

ImHex utilizes a custom macro-based test harness defined in `libimhex` headers. Tests are defined using the `TEST_SEQUENCE` macro block and evaluated with `TEST_ASSERT`, `TEST_SUCCESS`, and `TEST_FAIL` statements.

```cpp
TEST_SEQUENCE("EncodeDecode16") {
    // ...
    TEST_ASSERT((string = hex::crypt::encode16(i.vec)) == i.string, "mismatch");
    // ...
    TEST_SUCCESS();
};
```
*[tests/algorithms/source/crypto.cpp:19-58]()*, *[lib/libimhex/include/hex/test/tests.hpp:1-50]()*.

Key assertions and control macros include:
- `TEST_SEQUENCE(name)`: Defines a standalone test suite block.
- `TEST_ASSERT(condition, format, ...)`: Evaluates a boolean condition and reports failure with formatting args if false.
- `TEST_SUCCESS()`: Marks the current test sequence as successfully passed.
- `TEST_FAIL()`: Forces an immediate failure state for the sequence.

Sources: `[lib/libimhex/include/hex/test/tests.hpp:1-50]()`, `[tests/algorithms/source/crypto.cpp:19-58]()`

---

## 3. TestProvider & Data Provider Testing

To test data manipulation, reading/writing, and resizing logic without depending on external host files or live storage, ImHex uses memory-backed providers [plugins/builtin/tests/source/main.cpp:63-87]() and specialized test providers (`TestProvider`) [tests/algorithms/source/crypto.cpp:4]() via the `ImHexApi::Provider` registry [plugins/builtin/tests/source/main.cpp:66]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Provider Test Workflow"]
    A["InitializePlugin"] --> B["CreateMemFileProvider"]
    B --> C["PerformResizeAndVerifyDirtyState"]
    C --> D["ExecuteReadWriteBuffers"]
    D --> E["AssertBufferIntegrity"]
    end

    subgraph CodeEntitySpace["Code Entities"]
    A --> F["INIT_PLUGIN(Built-in) [plugins/builtin/tests/source/main.cpp:64]"]
    B --> G["ImHexApi::Provider::createProvider [plugins/builtin/tests/source/main.cpp:66]"]
    C --> H["prv::Provider::resize [plugins/builtin/tests/source/main.cpp:72]"]
    D --> I["prv::Provider::read / write [plugins/builtin/tests/source/main.cpp:78-81]"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Data provider test lifecycle execution flow.*

As shown in `plugins/builtin/tests/source/main.cpp`, provider test blocks validate state transitions such as dirty flags, sizing constraints, and error handling [plugins/builtin/tests/source/main.cpp:63-97]():

```cpp
TEST_SEQUENCE("Providers/ReadWrite") {
    INIT_PLUGIN("Built-in");

    auto &provider = *ImHexApi::Provider::createProvider("hex.builtin.provider.mem_file"_unlocalized, true);

    TEST_ASSERT(provider.getSize() == 0);
    TEST_ASSERT(!provider.isDataDirty());

    provider.resize(50);
    TEST_ASSERT(provider.getSize() == 50);
    TEST_ASSERT(provider.isDataDirty());

    provider.write(0, "\xFF\xFF", 2);
    char buf2[] = "\x99\x99";
    provider.read(0, buf2, 2);
    TEST_ASSERT(std::equal(buf2, buf2+2, "\xFF\xFF"));

    TEST_SUCCESS();
};
```
*[plugins/builtin/tests/source/main.cpp:63-87]()*

Sources: `[plugins/builtin/tests/source/main.cpp:63-97]()`, `[tests/algorithms/source/crypto.cpp:1-10]()`

---

## 4. Builtin Plugin Tests

Builtin plugins contain dedicated test suites that run when `IMHEX_ENABLE_PLUGIN_TESTS` is enabled in CMake [tests/CMakeLists.txt:9-11](). These tests cover:
- **Encoding Choosers**: Validates fallback labels, table names, subtitle generation, and extension stripping [plugins/builtin/tests/source/main.cpp:24-61]().
- **Legacy Project Parsing**: Generates mock `.hexproj` Tar archives containing `IMHEX_METADATA`, manifests, bookmarks, and custom encodings to ensure backward compatibility [plugins/builtin/tests/source/main.cpp:99-148]().

| Test Suite Name | Focus Area | Key Validations |
| :--- | :--- | :--- |
| `Encoding/ChooserLabels` | UI Helper Logic | Subtitle parsing, link resolution, file stem extraction [plugins/builtin/tests/source/main.cpp:24-61]() |
| `Providers/ReadWrite` | Provider API | Memory allocation, read/write parity, dirty tracking [plugins/builtin/tests/source/main.cpp:63-87]() |
| `Providers/InvalidResize` | Error Handling | Negative bounds checking [plugins/builtin/tests/source/main.cpp:89-97]() |
| `Project/ParseLegacy` | Project Migration | Tar archive reading, manifest extraction, patch mapping [plugins/builtin/tests/source/main.cpp:99-148]() |

Sources: `[plugins/builtin/tests/source/main.cpp:1-148]()`, `[tests/CMakeLists.txt:9-11]()`

---

## 5. ImGui Test Engine Integration

For graphical components and user interactions, ImHex integrates the `imgui_test_engine` third-party module as a git submodule and subdirectory [lib/third_party/imgui/imgui_test_engine/CMakeLists.txt:1-10](). 

This integration allows automated GUI testing scripts to:
- Simulate mouse clicks, text input, and window navigation across ImGui views.
- Inspect widget states, open popups programmatically, and assert render outcomes.
- Test dialog flows such as settings changes, view toggles, and hex editor selections.

Sources: `[lib/third_party/imgui/imgui_test_engine/CMakeLists.txt:1-15]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex.hpp](lib/libimhex/include/hex.hpp)
- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/helpers/types.hpp](lib/libimhex/include/hex/helpers/types.hpp)
- [lib/libimhex/include/hex/providers/provider.hpp](lib/libimhex/include/hex/providers/provider.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/providers/provider.cpp](lib/libimhex/source/providers/provider.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/include/content/providers/disk_provider.hpp](plugins/builtin/include/content/providers/disk_provider.hpp)
- [plugins/builtin/include/content/providers/file_provider.hpp](plugins/builtin/include/content/providers/file_provider.hpp)
- [plugins/builtin/include/content/providers/gdb_provider.hpp](plugins/builtin/include/content/providers/gdb_provider.hpp)
- [plugins/builtin/include/content/providers/intel_hex_provider.hpp](plugins/builtin/include/content/providers/intel_hex_provider.hpp)
- [plugins/builtin/include/content/providers/memory_file_provider.hpp](plugins/builtin/include/content/providers/memory_file_provider.hpp)
- [plugins/builtin/include/content/providers/view_provider.hpp](plugins/builtin/include/content/providers/view_provider.hpp)
- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/providers.cpp](plugins/builtin/source/content/providers.cpp)
- [plugins/builtin/source/content/providers/disk_provider.cpp](plugins/builtin/source/content/providers/disk_provider.cpp)
- [plugins/builtin/source/content/providers/file_provider.cpp](plugins/builtin/source/content/providers/file_provider.cpp)
- [plugins/builtin/source/content/providers/gdb_provider.cpp](plugins/builtin/source/content/providers/gdb_provider.cpp)
- [plugins/builtin/source/content/providers/intel_hex_provider.cpp](plugins/builtin/source/content/providers/intel_hex_provider.cpp)
- [plugins/builtin/source/content/providers/memory_file_provider.cpp](plugins/builtin/source/content/providers/memory_file_provider.cpp)
- [plugins/builtin/source/content/providers/motorola_srec_provider.cpp](plugins/builtin/source/content/providers/motorola_srec_provider.cpp)
- [plugins/builtin/source/content/providers/view_provider.cpp](plugins/builtin/source/content/providers/view_provider.cpp)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used throughout the ImHex project. It serves as a reference for onboarding engineers to understand the implementation details and data flow of core systems.

## Core Concepts

### Provider
A **Provider** is the fundamental abstraction for any data source that can be viewed or edited in the hex editor. It abstracts away whether the data comes from a physical file, a disk device, process memory, or a remote GDB server.

*   **Implementation**: Defined by the `hex::prv::Provider` base class [lib/libimhex/include/hex/providers/provider.hpp:13-15]().
*   **Key Functions**:
    *   `readRaw()`: Reads bytes from the source [lib/libimhex/source/providers/provider.cpp:59-67]().
    *   `writeRaw()`: Writes bytes to the source [lib/libimhex/source/providers/provider.cpp:69-79]().
    *   `save()`: Persists changes back to the underlying storage [plugins/builtin/source/content/providers/file_provider.cpp:77-105]().
*   **Concrete Examples**: `FileProvider` [plugins/builtin/source/content/providers/file_provider.cpp:35-53](), `DiskProvider` [plugins/builtin/include/content/providers/disk_provider.hpp:10-12](), and `GDBProvider` [plugins/builtin/source/content/providers/gdb_provider.hpp:1-15]().

Sources: [lib/libimhex/include/hex/providers/provider.hpp:13-15](), [lib/libimhex/source/providers/provider.cpp:59-79](), [plugins/builtin/source/content/providers/file_provider.cpp:35-53](), [plugins/builtin/include/content/providers/disk_provider.hpp:10-12](), [plugins/builtin/source/content/providers/gdb_provider.hpp:1-15]()

### Pattern Language (PL)
A C++-like domain-specific language used to parse and visualize binary structures. It allows users to define structs, unions, and logic that ImHex uses to automatically highlight and label data.

*   **Runtime**: Managed by `pl::PatternLanguage` [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-98]().
*   **Evaluation**: The process of executing a pattern script against a `Provider` to generate a tree of `Pattern` objects.
*   **Pattern Object**: The in-memory representation of a parsed structure, such as `PatternStruct` or `PatternBitfield` [plugins/ui/source/ui/pattern_drawer.cpp:10-20]().

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-98](), [plugins/ui/source/ui/pattern_drawer.cpp:10-20]()

### Data Processor
A node-based visual programming environment for transforming data. It uses a pull-based model where nodes request data from their inputs.

*   **Node**: The building block of a processor workspace, defined by `hex::dp::Node` [lib/libimhex/CMakeLists.txt:23-23]().
*   **Registration**: Nodes are registered in categories via the `ContentRegistry` extension system [lib/libimhex/source/api/content_registry.cpp:7-7]().

Sources: [lib/libimhex/CMakeLists.txt:21-25](), [lib/libimhex/source/api/content_registry.cpp:7-7]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Overlay** | A mechanism to "layer" modifications or highlights over a Provider without modifying the original source. | [lib/libimhex/include/hex/providers/provider.hpp:20-25]() |
| **Data Inspector** | A view that interprets the bytes at the current cursor position as various primitive types (int, float, GUID, etc.). | [lib/libimhex/source/api/content_registry.cpp:6-6]() |
| **Virtual File** | Data generated by the Pattern Language (e.g., an extracted sub-file) that can be opened as if it were a real file. | [plugins/builtin/source/content/views/view_pattern_data.cpp:102-104]() |
| **Magic** | Refers to file signatures used to identify file types and automatically load appropriate patterns. | [plugins/builtin/source/content/views/view_pattern_editor.cpp:28-29]() |
| **Highlighting** | Visual markers in the hex view, either foreground (text color) or background. | [plugins/ui/source/ui/pattern_drawer.cpp:72-83]() |

Sources: [lib/libimhex/include/hex/providers/provider.hpp:20-25](), [lib/libimhex/source/api/content_registry.cpp:6-6](), [plugins/builtin/source/content/views/view_pattern_data.cpp:102-104](), [plugins/builtin/source/content/views/view_pattern_editor.cpp:28-29](), [plugins/ui/source/ui/pattern_drawer.cpp:72-83]()

---

## System Diagrams

### Pattern Language Execution Flow
The following diagram bridges the "Natural Language" concept of "Running a Pattern" to the specific code entities involved in the pipeline.

**Pattern Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User writes code"] --> B["Clicks Execute"]
        B --> C["Data is highlighted"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        B1["ViewPatternEditor::drawContent"] -- "triggers" --> B2["pl::PatternLanguage::execute"]
        B2 -- "parses into" --> B3["pl::ptrn::Pattern tree"]
        B3 -- "consumed by" --> B4["ui::PatternDrawer::draw"]
        B4 -- "calls" --> B5["ImHexApi::HexEditor::setSelection"]
    end

    B --> B1
    C --- B5
```
Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-98](), [plugins/ui/source/ui/pattern_drawer.cpp:10-20](), [plugins/builtin/source/content/views/view_pattern_data.cpp:72-75]()

### Provider Abstraction Layer
This diagram shows how different data sources are unified under the `Provider` interface to be used by the UI components.

**Provider Data Flow**
```mermaid
graph LR
    subgraph "DataSources"
        DS1["Physical File"]
        DS2["Disk Device"]
        DS3["Remote Process"]
    end

    subgraph "CodeEntitySpace"
        DS1 --> P1["FileProvider"]
        DS2 --> P2["DiskProvider"]
        DS3 --> P3["GDBProvider"]
        
        P1 & P2 & P3 -- "inherits" --> BASE["hex::prv::Provider"]
        BASE -- "readRaw / writeRaw" --> UI["ViewHexEditor"]
    end
```
Sources: [plugins/builtin/source/content/providers/file_provider.cpp:35-53](), [lib/libimhex/include/hex/providers/provider.hpp:13-15](), [plugins/builtin/source/content/providers/disk_provider.cpp:57-63]()

---

## Domain Abbreviations

*   **AST**: Abstract Syntax Tree. Used by the Pattern Language compiler to represent code structure before execution [plugins/builtin/source/content/views/view_pattern_editor.cpp:21-23]().
*   **ROMFS**: Read-Only File System. A system used to embed assets (icons, localization files, splash colors) directly into the ImHex binary [plugins/builtin/source/content/views/view_pattern_editor.cpp:47-47]().
*   **DPI**: Dots Per Inch. Handled via scaling and style settings to resize elements across displays [lib/libimhex/source/ui/imgui_imhex_extensions.cpp:60-60]().
*   **GLFW**: Graphics Library Framework. The library used by ImHex to manage windows and input context.
*   **MCP**: Model Context Protocol. Used for AI tool and external context integration.

Sources: [plugins/builtin/source/content/views/view_pattern_editor.cpp:21-23](), [plugins/builtin/source/content/views/view_pattern_editor.cpp:47-47](), [lib/libimhex/source/ui/imgui_imhex_extensions.cpp:60-60]()