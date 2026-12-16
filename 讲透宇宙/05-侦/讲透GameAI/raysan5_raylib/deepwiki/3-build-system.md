<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 3 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CMakeLists.txt
- CMakeOptions.txt
- build.zig
- build.zig.zon
- cmake/CompileDefinitions.cmake
- cmake/GlfwImport.cmake
- cmake/InstallConfigurations.cmake
- cmake/LibraryConfigurations.cmake
- cmake/LibraryPathToLinkerFlags.cmake
- cmake/ParseConfigHeader.cmake
- cmake/PopulateConfigVariablesLocally.cmake
- cmake/raylib-config-version.cmake
- cmake/raylib-config.cmake
- examples/CMakeLists.txt
- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/example_resources.zon
- examples/examples_list.txt
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- projects/CMake/CMakeLists.txt
- projects/CMake/README.md
- projects/CMake/core_basic_window.c
- projects/README.md
- projects/VS2022/raylib.sln
- projects/Zig/README.md
- projects/Zig/build.zig
- projects/Zig/build.zig.zon
- projects/Zig/src/core_basic_window.c
- projects/Zig/src/core_basic_window.zig
- src/CMakeLists.txt
- src/Makefile
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_validation.md

</details>



This page provides an overview of the four build systems supported by raylib: GNU Make, CMake, Zig, and Visual Studio. The build system compiles the core source modules (`rcore.c`, `rshapes.c`, `rtextures.c`, `rtext.c`, `rmodels.c`, `raudio.c`) into static or shared libraries, and builds the accompanying example programs [src/Makefile:1-38](), [src/CMakeLists.txt:32-47](), [build.zig:1-3](), [projects/VS2022/raylib.sln:6-24](). 

Depending on your target platform and toolchain preference, you can choose the build system that best fits your workflow. Detailed instructions and deep technical specifics are documented in the respective child pages:
- For GNU Make configuration, variables, and platform detection, see [Makefile Build System](#3.1).
- For CMake integration, options, and downstream usage via `find_package()`, see [CMake Build System](#3.2).
- For Zig build options and Emscripten integration, see [Zig Build System](#3.3).
- For cross-compilation guides across desktop, DRM, Web, Android, and headless targets, see [Building for Different Platforms](#3.4).

---

## The Four Build Systems at a Glance

| Build System | Entry Point | Primary Use Case |
|---|---|---|
| GNU Make | `src/Makefile`, `examples/Makefile` | Linux, macOS, MinGW CLI, and CI pipelines [src/Makefile:3-38](), [examples/Makefile:5-34]() |
| CMake | `CMakeLists.txt`, `src/CMakeLists.txt` | Cross-platform IDE integration and downstream `FetchContent` / `find_package` [CMakeLists.txt:1-55](), [src/CMakeLists.txt:2-76]() |
| Zig | `build.zig`, `build.zig.zon` | Zig toolchain consumers, powerful cross-compilation, and Emscripten builds [build.zig:4-178]() |
| Visual Studio | `projects/VS2022/raylib.sln` | Windows GUI development and native MSVC debugging [projects/VS2022/raylib.sln:2-24]() |

Sources: [src/Makefile:3-38](), [CMakeLists.txt:1-55](), [build.zig:4-178](), [projects/VS2022/raylib.sln:2-24]()

---

## Supported Platforms and Graphics APIs

All build systems map user-facing options to common target platforms and graphics backend definitions [src/Makefile:7-38](), [cmake/LibraryConfigurations.cmake:36-163](), [build.zig:145-200]().

**Platform Identifiers**
- `PLATFORM_DESKTOP`: Default desktop platform using GLFW (`PLATFORM_DESKTOP_GLFW`) [src/Makefile:7-13]()
- `PLATFORM_DESKTOP_SDL`: Desktop platform utilizing an external SDL backend [src/Makefile:14-17]()
- `PLATFORM_DESKTOP_RGFW`: Desktop platform utilizing the RGFW windowing backend [src/Makefile:18-22]()
- `PLATFORM_WEB`: HTML5 / WebAssembly target using Emscripten [src/Makefile:25-28]()
- `PLATFORM_DRM`: Linux DRM/KMS for embedded devices and Raspberry Pi [src/Makefile:31-34]()
- `PLATFORM_ANDROID`: Native Android NDK target [src/Makefile:35-36]()
- `PLATFORM_MEMORY`: Software-rendered headless framebuffer with no OS requirement [src/Makefile:37-38]()

Sources: [src/Makefile:7-38](), [cmake/LibraryConfigurations.cmake:36-163]()

---

## How Each Build System Maps to Source Files

The following diagram illustrates how each build system orchestrates compilation of core source modules into library artifacts.

**Diagram: Build System Compilation Flow**

```mermaid
graph TD
    subgraph "Build Systems"
        SM["src/Makefile"]
        SC["src/CMakeLists.txt"]
        BZ["build.zig"]
        VCX["raylib.vcxproj"]
    end

    subgraph "Core Source Modules"
        RC["rcore.c"]
        RS["rshapes.c"]
        RT["rtextures.c"]
        RTX["rtext.c"]
        RM["rmodels.c"]
        RA["raudio.c"]
    end

    subgraph "Compiled Outputs"
        LA["libraylib.a"]
        LD["libraylib.so / raylib.dll"]
    end

    SM --> RC & RS & RT & RTX & RM & RA
    SC --> RC & RS & RT & RTX & RM & RA
    BZ --> RC & RS & RT & RTX & RM & RA
    VCX --> RC & RS & RT & RTX & RM & RA

    SM --> LA & LD
    SC --> LA & LD
    BZ --> LA
    VCX --> LA & LD
```

Sources: [src/Makefile:89-92](), [src/CMakeLists.txt:32-47](), [build.zig:145-200](), [projects/VS2022/raylib.sln:6-24]()

---

## GNU Make

The GNU Make system provides lightweight, shell-scriptable builds without external toolchain dependencies beyond standard compilers (`gcc`, `clang`, or `mingw`). For comprehensive coverage of variables like `PLATFORM`, `RAYLIB_LIBTYPE`, and `BUILD_MODE`, see [Makefile Build System](#3.1).

Sources: [src/Makefile:70-112](), [examples/Makefile:59-92]()

---

## CMake

CMake is the standard choice for modern C/C++ projects embedding raylib via `add_subdirectory()` or consuming it externally via `find_package(raylib)`. For full details on top-level structures and `cmake/` helper modules, see [CMake Build System](#3.2).

Sources: [CMakeLists.txt:1-55](), [src/CMakeLists.txt:2-76](), [cmake/raylib-config.cmake:1-1]()

---

## Zig

The Zig build system integrates raylib seamlessly using Zig's build package configuration and bundled Clang compiler toolchain, offering robust cross-compilation and Emscripten integration (`emsdk`) [build.zig:4-178](). For complete documentation on `build.zig`, see [Zig Build System](#3.3).

Sources: [build.zig:4-178](), [build.zig.zon:1-10]()

---

## Visual Studio

For Windows developers preferring a graphical IDE environment, the pre-configured solution file `projects/VS2022/raylib.sln` provides a turnkey workspace containing both the library project and all 200+ examples organized into category folders [projects/VS2022/raylib.sln:2-24]().

Sources: [projects/VS2022/raylib.sln:2-24]()

---

## Decision Guide

```mermaid
flowchart TD
    Q["Select a Build System"] --> L["Linux / macOS CLI or CI\n-> GNU Make"]
    Q --> W["Windows CLI or MinGW\n-> GNU Make"]
    Q --> C["Downstream CMake project\n-> CMake"]
    Q --> Z["Zig project / Cross-compilation\n-> Zig Build"]
    Q --> V["Windows MSVC Development\n-> Visual Studio"]
```

Sources: [src/Makefile:7-38](), [CMakeLists.txt:1-55](), [build.zig:4-178](), [projects/VS2022/raylib.sln:2-24]()

---

## Common Configuration Shared Across All Build Systems

Regardless of the selected build system, raylib honors several global configuration patterns:
- **Feature Flags (`src/config.h`)**: Controls optional subsystems and features, which can be overridden via command-line definitions or build options [src/Makefile:103-103](), [src/CMakeLists.txt:143-145]().
- **Shared vs. Static Linking**: Shared library targets define `BUILD_LIBTYPE_SHARED` to correctly manage symbol visibility (`RLAPI`) across translation units [src/CMakeLists.txt:72-75]().
- **Module Selection**: Individual modules like `raudio` and `rmodels` can be excluded to reduce binary size [src/Makefile:109-110](), [src/CMakeLists.txt:39-47]().

For platform-specific guidance, target deployment steps, and resource embedding (`raylib.rc`), refer to [Building for Different Platforms](#3.4).

Sources: [src/Makefile:89-112](), [src/CMakeLists.txt:39-76](), [build.zig:145-200]()

---

