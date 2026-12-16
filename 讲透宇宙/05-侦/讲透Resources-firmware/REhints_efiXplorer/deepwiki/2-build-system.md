<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/efiXplorer · page 2 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.py](build.py)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)

</details>



This page covers the mechanics of configuring and compiling the two efiXplorer deliverables: the IDA plugin and the efiXloader. The build system has three layers — a Python CLI (`build.py`), a root `CMakeLists.txt`, and a custom CMake module (`cmake/FindIdaSdk.cmake`). For details on what each deliverable does at runtime, see the Overview ([#1](#1)) page.

---

## Architecture

**Build System Component Map**

```mermaid
graph TD
    Dev["Developer"]

    subgraph CLI["build.py (Python CLI)"]
        bp["build_plugin()"]
        bl["build_loader()"]
        ba["build_all()"]
    end

    subgraph CMakeRoot["CMakeLists.txt (root)"]
        proj["PROJECT: efiXplorer_all"]
        sub_plugin["ADD_SUBDIRECTORY: plugin/"]
        sub_loader["ADD_SUBDIRECTORY: loader/"]
    end

    subgraph FindSdk["cmake/FindIdaSdk.cmake"]
        find["find_path: IdaSdk_DIR"]
        platform["Platform detection"]
        pub_api["Public API functions"]
    end

    subgraph Artifacts["Build Artifacts"]
        P64["efiXplorer64(.dll/.so/.dylib)"]
        L64["efiXloader64(.dll/.so/.dylib)"]
    end

    Dev --> bp & bl & ba
    bp -->|"-DIdaSdk_ROOT_DIR\n-DHexRaysSdk_ROOT_DIR"| sub_plugin
    bl -->|"-DIdaSdk_ROOT_DIR"| sub_loader
    ba -->|"-DIdaSdk_ROOT_DIR\n-DHexRaysSdk_ROOT_DIR"| proj
    proj --> sub_plugin & sub_loader
    sub_plugin --> FindSdk
    sub_loader --> FindSdk
    find --> platform --> pub_api
    pub_api --> P64 & L64
```

Sources: [build.py:1-93](), [CMakeLists.txt:1-10](), [cmake/FindIdaSdk.cmake:1-272]()

---

## Python CLI (`build.py`)

`build.py` is the primary developer entry point. It is built with [Click](https://click.palletsprojects.com/) and exposes three subcommands under a `cli` group.

### Subcommands

| Subcommand | Working Directory | CMake Variables Set | Notes |
|---|---|---|---|
| `build_plugin` | `plugin/build/` | `IdaSdk_ROOT_DIR`, optionally `HexRaysSdk_ROOT_DIR` | Hex-Rays analysis enabled only when `--hexrays_sdk` is provided |
| `build_loader` | `loader/build/` | `IdaSdk_ROOT_DIR` | No Hex-Rays dependency |
| `build_all` | `build/` (repo root) | `IdaSdk_ROOT_DIR`, optionally `HexRaysSdk_ROOT_DIR` | Invokes the root `CMakeLists.txt`, builds both targets |

### Argument Summary

| Argument / Option | Type | Applies To | Maps To CMake Variable |
|---|---|---|---|
| `idasdk` (positional) | `str` | all three commands | `-DIdaSdk_ROOT_DIR=<value>` |
| `--hexrays_sdk` | `str` (optional) | `build_plugin`, `build_all` | `-DHexRaysSdk_ROOT_DIR=<value>` |

### Command Mechanics

Each command follows the same pattern [build.py:26-83]():

1. Change into the appropriate working directory.
2. Create a `build/` subdirectory if it does not already exist.
3. Run `cmake ..` with the relevant `-D` flags.
4. Run `cmake --build . --config Release --parallel`.

The `--hexrays_sdk` flag is optional. When omitted, the cmake command is issued without `-DHexRaysSdk_ROOT_DIR`, and Hex-Rays analysis features are not compiled in.

Sources: [build.py:1-93]()

---

## Root `CMakeLists.txt`

[CMakeLists.txt:1-10]() is intentionally minimal. It declares the umbrella project `efiXplorer_all` and delegates to the two subdirectory builds:

```
PROJECT(efiXplorer_all)
ADD_SUBDIRECTORY(plugin)
ADD_SUBDIRECTORY(loader)
```

This file is used only by `build_all`. The `build_plugin` and `build_loader` commands call cmake directly from within the `plugin/` or `loader/` directories, which have their own `CMakeLists.txt` files.

Sources: [CMakeLists.txt:1-10]()

---

## CMake IDA SDK Module (`cmake/FindIdaSdk.cmake`)

`FindIdaSdk.cmake` is the core of the build system. It handles SDK discovery, platform configuration, and provides the public API functions used by both `plugin/CMakeLists.txt` and `loader/CMakeLists.txt`.

For full documentation of this module, see [CMake IDA SDK Integration (#2.1)](#2.1).

### SDK Discovery

[cmake/FindIdaSdk.cmake:21-35]() uses `find_path` to locate the SDK by searching for `include/pro.h`:

| Discovery Method | Value |
|---|---|
| CMake variable | `IdaSdk_ROOT_DIR` |
| Environment variable | `IDASDK_ROOT` |
| Default path (submodule) | `third_party/idasdk/src/` |

Once found, `IdaSdk_INCLUDE_DIRS` is set to `${IdaSdk_DIR}/include`.

### Platform Detection

[cmake/FindIdaSdk.cmake:38-49]() maps the CMake-detected host OS to the IDA SDK preprocessor macro:

| OS | `IdaSdk_PLATFORM` |
|---|---|
| macOS | `__MAC__` |
| Linux | `__LINUX__` |
| Windows | `__NT__` |

Additional definitions applied to all targets: `__X64__`, `__IDP__`, `USE_DANGEROUS_FUNCTIONS`, `USE_STANDARD_FILE_FUNCTIONS`. When building for 64-bit addresses, `__EA64__` is also added.

### Public API Functions

**Function-to-Target Mapping**

```mermaid
graph LR
    subgraph "Public API (FindIdaSdk.cmake)"
        add_ida_plugin["add_ida_plugin(name)"]
        add_ida_loader["add_ida_loader(name)"]
        add_ida_library["add_ida_library(name)"]
        ida_target_link_libraries["ida_target_link_libraries(name)"]
        ida_target_include_directories["ida_target_include_directories(name)"]
        set_ida_target_properties["set_ida_target_properties(name)"]
        ida_install["ida_install()"]
    end

    subgraph "Internal functions"
        _ida_plugin["_ida_plugin(name, ea64, link_script)"]
        _ida_loader["_ida_loader(name, ea64, link_script)"]
        _ida_library["_ida_library(name, ea64)"]
        _ida_common["_ida_common_target_settings(t, ea64)"]
    end

    subgraph "CMake Targets Produced"
        t_plugin32["name.so (ea32 plugin)"]
        t_plugin64["name64.so (ea64 plugin)"]
        t_loader32["name.so (ea32 loader)"]
        t_loader64["name64.so (ea64 loader)"]
        t_lib32["name_ea32 (library)"]
        t_lib64["name_ea64 (library)"]
    end

    add_ida_plugin --> _ida_plugin
    add_ida_loader --> _ida_loader
    add_ida_library --> _ida_library

    _ida_plugin --> _ida_common
    _ida_loader --> _ida_common
    _ida_library --> _ida_common

    _ida_plugin --> t_plugin32 & t_plugin64
    _ida_loader --> t_loader32 & t_loader64
    _ida_library --> t_lib32 & t_lib64
```

Sources: [cmake/FindIdaSdk.cmake:167-271]()

| Function | Purpose | Lines |
|---|---|---|
| `add_ida_plugin(name [NOEA32] [NOEA64])` | Declares a plugin MODULE target; uses `plugins/exports.def` | [cmake/FindIdaSdk.cmake:179-189]() |
| `add_ida_loader(name [NOEA32] [NOEA64])` | Declares a loader MODULE target; uses `ldr/exports.def` | [cmake/FindIdaSdk.cmake:191-201]() |
| `add_ida_library(name [NOEA32] [NOEA64])` | Declares a static library target | [cmake/FindIdaSdk.cmake:167-177]() |
| `ida_target_link_libraries(name ...)` | Links libraries to the appropriate ea32/ea64 variants | [cmake/FindIdaSdk.cmake:203-231]() |
| `ida_target_include_directories(name ...)` | Adds include paths to all ea32/ea64 variants of a target | [cmake/FindIdaSdk.cmake:233-243]() |
| `set_ida_target_properties(name ...)` | Sets CMake target properties on all ea32/ea64 variants | [cmake/FindIdaSdk.cmake:245-255]() |
| `ida_install()` | Installs all ea32/ea64 variants of listed targets | [cmake/FindIdaSdk.cmake:257-271]() |

The `NOEA32` and `NOEA64` flags can suppress generation of a specific address-width variant. Both flags cannot be set simultaneously; `_ida_check_bitness` enforces this at configure time [cmake/FindIdaSdk.cmake:149-153]().

### Target Naming Convention

The `_so` and `_so64` variables [cmake/FindIdaSdk.cmake:38-39]() control how target names are formed:

| Variable | Value (Linux example) | Purpose |
|---|---|---|
| `_so` | `.so` | Suffix for 32-bit address targets |
| `_so64` | `64.so` | Suffix for 64-bit address targets |

A plugin named `efiXplorer` produces targets `efiXplorer.so` (ea32) and `efiXplorer64.so` (ea64) on Linux. On Windows these become `efiXplorer.dll` and `efiXplorer64.dll`.

### Windows Linker Library Resolution

[cmake/FindIdaSdk.cmake:63-76]() contains version-aware logic to locate `ida.lib`. The ea64 function checks for two possible paths to support both IDA SDK 8.4 and 9.0:

| Path | SDK Version |
|---|---|
| `lib/x64_win_vc_64_pro/ida.lib` | idasdk84 |
| `lib/x64_win_vc_64/ida.lib` | idasdk90 |

Sources: [cmake/FindIdaSdk.cmake:51-165]()

---

## Build Flow Summary

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "build.py"
    participant CMake as "cmake"
    participant FindSdk as "FindIdaSdk.cmake"
    participant Compiler as "C++ Compiler"

    Dev->>CLI: "python build.py build_all <idasdk_path>"
    CLI->>CMake: "cmake .. -DIdaSdk_ROOT_DIR=<path>"
    CMake->>FindSdk: "find_package(IdaSdk)"
    FindSdk->>FindSdk: "find_path(IdaSdk_DIR) via IDASDK_ROOT / IdaSdk_ROOT_DIR"
    FindSdk->>CMake: "IdaSdk_DIR, IdaSdk_INCLUDE_DIRS"
    CMake->>CMake: "ADD_SUBDIRECTORY(plugin) + ADD_SUBDIRECTORY(loader)"
    CMake->>FindSdk: "add_ida_plugin(efiXplorer ...)"
    CMake->>FindSdk: "add_ida_loader(efiXloader ...)"
    FindSdk->>Compiler: "MODULE target with platform defs + include dirs"
    Compiler->>Dev: "efiXplorer64.dll/.so/.dylib, efiXloader64.dll/.so/.dylib"
```

Sources: [build.py:61-83](), [CMakeLists.txt:1-10](), [cmake/FindIdaSdk.cmake:21-49]()

---

