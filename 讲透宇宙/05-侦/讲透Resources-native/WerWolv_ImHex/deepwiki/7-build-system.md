<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 7 Build System · fetched 2026-11-16 -->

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

