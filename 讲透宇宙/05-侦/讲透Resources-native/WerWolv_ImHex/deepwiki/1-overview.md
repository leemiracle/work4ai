<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 1 Overview · fetched 2026-11-16 -->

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

