<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 8 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UE4SS/CMakeLists.txt](UE4SS/CMakeLists.txt)
- [UE4SS/proxy_generator/CMakeLists.txt](UE4SS/proxy_generator/CMakeLists.txt)
- [UE4SS/proxy_generator/proxy/CMakeLists.txt](UE4SS/proxy_generator/proxy/CMakeLists.txt)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [UVTD/CMakeLists.txt](UVTD/CMakeLists.txt)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [deps/third/CMakeLists.txt](deps/third/CMakeLists.txt)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



This document describes the build infrastructure for UE4SS, covering both CMake and XMake build systems, build configuration generation, proxy DLL creation, cross-compilation support, and Rust integration. For CI/CD workflows that use these build systems, see [CI/CD and Release Pipeline](#9). For compiler version requirements and detection, see [Compiler Detection and Version Requirements](#8.5).

## Overview

UE4SS supports two build systems that can be used interchangeably:

1.  **CMake** (version 3.22+) - Primary build system with Visual Studio and Ninja generator support [CMakeLists.txt:1-107]()
2.  **XMake** (version 2.9.3+) - Alternative build system with advanced Lua-based scripting [xmake.lua:1-75]()

Both systems produce identical outputs and support the same build configurations. The build infrastructure includes:

*   Multi-configuration build modes (Target, Config, Platform) [README.md:88-106]()
*   Automatic proxy DLL generation from system DLLs or export files [UE4SS/proxy_generator/CMakeLists.txt:1-13]()
*   Linux-to-Windows cross-compilation via `xwin-clang` or `wine-msvc` [xmake.lua:62-67]()
*   Integrated Rust toolchain for the `patternsleuth` pattern scanner [deps/first/patternsleuth_bind/Cargo.toml:1-10]()
*   Compiler version validation (MSVC 14.43+, Rust 1.73.0+) [CMakeLists.txt:54]() [README.md:67-72]()

Sources: [CMakeLists.txt:1-107](), [xmake.lua:1-75](), [README.md:63-106](), [UE4SS/proxy_generator/CMakeLists.txt:1-13](), [deps/first/patternsleuth_bind/Cargo.toml:1-10]()

## Build Configuration System

Build modes follow the structure: `<Target>__<Config>__<Platform>` [README.md:90]()

| Component | Options | Description |
| :--- | :--- | :--- |
| **Target** | `Game`, `LessEqual421`, `CasePreserving` | UE version and feature compatibility [README.md:94-98]() |
| **Config** | `Shipping`, `Dev`, `Debug`, `Test` | Optimization and debug settings [README.md:99-103]() |
| **Platform** | `Win64` | Target architecture (64-bit Windows) [README.md:105-106]() |

**Example configurations:**

*   `Game__Shipping__Win64` - Release build for UE 4.22+
*   `Game__Dev__Win64` - Development build with stats/profiling
*   `LessEqual421__Shipping__Win64` - Release build for UE 4.21 and earlier

### CMake Configuration Generation

Title: CMake Build Mode Flow
```mermaid
graph TD
    subgraph "Logic [cmake/modules]"
        ProjectConfig["ProjectConfig.cmake<br/>ue4ss_initialize_project()"]
        UtilitiesMod["Utilities.cmake<br/>generate_build_configurations()"]
    end

    subgraph "Output Modes"
        BuildModes["Build Modes<br/>Game__Shipping__Win64<br/>Game__Dev__Win64"]
        CMakeConfigs["CMAKE_CONFIGURATION_TYPES"]
    end
    
    ProjectConfig --> UtilitiesMod
    UtilitiesMod --> BuildModes
    BuildModes --> CMakeConfigs
    
    CMakeConfigs --> NinjaGen["Ninja Generator<br/>(Single-config)"]
    CMakeConfigs --> MSVCGen["Visual Studio 17 2022<br/>(Multi-config)"]
```

The `generate_build_configurations()` function processes the project list to create all valid mode combinations [CMakeLists.txt:81-82](). The resulting configurations are set via `CMAKE_CONFIGURATION_TYPES` for multi-config generators or `CMAKE_BUILD_TYPE` for single-config generators [CMakeLists.txt:79-86]().

Sources: [CMakeLists.txt:79-86]()

### XMake Mode Generation

Title: XMake Mode Architecture
```mermaid
graph TD
    subgraph "Configuration Space"
        XMakeRoot["xmake.lua<br/>set_config()"]
        ModeGen["generate_compilation_modes()<br/>(xmakescripts/modules)"]
    end

    subgraph "Rule Application"
        BaseRule["rule('ue4ss.base')<br/>add_deps()"]
        CoreRule["rule('ue4ss.core')<br/>Applied to targets"]
    end
    
    XMakeRoot --> ModeGen
    ModeGen --> BaseRule
    BaseRule --> CoreRule
    
    CoreRule --> UE4SS_T["target('UE4SS')"]
    CoreRule --> UVTD_T["target('UnrealVTableDumper')"]
```

XMake generates modes dynamically using the scripts in `tools/xmakescripts/rules/` and adds them as dependencies to the `ue4ss.base` rule [xmake.lua:21-31](). All targets automatically inherit these mode rules through `add_rules("ue4ss.core")` [xmake.lua:34]().

Sources: [xmake.lua:21-41]()

## CMake Build System

### Project Structure

Title: CMake Monorepo Target Hierarchy
```mermaid
graph TB
    Root["CMakeLists.txt<br/>(UE4SSMonorepo)"]
    
    subgraph "Infrastructure Modules"
        CompilerDet["CompilerDetection.cmake<br/>detect_and_print_compiler()"]
        VersionCheck["VersionChecks.cmake<br/>perform_version_checks()"]
        ProjectConf["ProjectConfig.cmake<br/>ue4ss_initialize_project()"]
    end
    
    subgraph "Primary Targets"
        Deps["deps/<br/>Third-party & First-party"]
        UE4SSProj["UE4SS/<br/>Main Library"]
        ProxyGen["UE4SS/proxy_generator/<br/>Proxy DLL Generator"]
        UVTD["UVTD/<br/>UnrealVTableDumper"]
        CppMods["cppmods/<br/>Built-in Mods"]
    end
    
    Root --> CompilerDet
    Root --> VersionCheck
    Root --> ProjectConf
    
    Root --> Deps
    Root --> UE4SSProj
    Root --> UVTD
    Root --> CppMods
    
    UE4SSProj --> ProxyGen
```

The primary build system is driven by CMake 3.22+, utilizing `CMakeLists.txt` at the root and target-specific configurations across subdirectories [CMakeLists.txt:1-107](). Dependencies are managed via subdirectories and FetchContent [deps/third/CMakeLists.txt:1-116]().

For details, see [CMake Build System](#8.1).

Sources: [CMakeLists.txt:1-107](), [deps/third/CMakeLists.txt:1-116]()

## XMake Build System

XMake provides a lightweight, scripting-driven alternative using `xmake.lua` configurations [xmake.lua:1-75](). It integrates natively with Cargo for Rust library compilation [deps/first/xmake.lua:31-38]() and handles package requirements dynamically [UE4SS/xmake.lua:5-12]().

For details, see [XMake Build System](#8.4).

Sources: [xmake.lua:1-75](), [UE4SS/xmake.lua:1-124](), [deps/first/xmake.lua:1-50]()

## Proxy Generation System

The `proxy_generator` tool automatically creates proxy DLL export wrappers allowing UE4SS to hook into host processes via DLL redirection (e.g., `dwmapi.dll`) [UE4SS/proxy_generator/CMakeLists.txt:1-13]().

For details, see [CMake Proxy Generation](#8.2).

Sources: [UE4SS/proxy_generator/CMakeLists.txt:1-13]()

## Cross-Compilation Support

Cross-compilation from Linux environments targeting Windows is supported through specialized toolchain configurations using `xwin-clang` or `wine-msvc` integration within XMake [xmake.lua:62-67](), [deps/first/xmake.lua:15-50]().

For details, see [Cross-Compilation Support](#8.3).

Sources: [xmake.lua:62-67](), [deps/first/xmake.lua:15-50]()

## Compiler Detection and Version Requirements

Both build systems enforce strict toolchain version constraints to guarantee C++23 and Rust compilation compatibility:
*   **MSVC**: Toolset version >= 14.43.0 [README.md:68-70]()
*   **Rust**: Version >= 1.73.0 [README.md:72]()

Checks are executed automatically during configuration steps [CMakeLists.txt:54](), [tools/xmakescripts/rules/version_rules.lua:26-86]().

For details, see [Compiler Detection and Version Requirements](#8.5).

Sources: [CMakeLists.txt:54](), [README.md:67-72](), [tools/xmakescripts/rules/version_rules.lua:1-86]()

---

