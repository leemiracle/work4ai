<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/efiXplorer · page 3 External Dependencies · fetched 2026-11-16 -->

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyse.yml](.github/workflows/analyse.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [loader/.clang-format](loader/.clang-format)

</details>



This page documents all third-party dependencies used by the efiXplorer repository. All dependencies are managed as Git submodules and are checked out automatically as part of the standard build and CI workflows. This page covers what each dependency provides, which branch is tracked, its local path, and which component consumes it.

For information on how the IDA SDK is located and wired into CMake targets, see [CMake IDA SDK Integration](#2.1). For how submodules are initialized in CI builds, see [CI/CD Pipeline](#4).

---

## Overview

efiXplorer has three Git submodule dependencies, all declared in [.gitmodules:1-12]().

**Dependency Summary**

| Local Path | Upstream Repository | Branch Tracked | Consumed By |
|---|---|---|---|
| `third_party/idasdk` | `github.com/HexRaysSA/ida-sdk` | `main` | Plugin + Loader |
| `third_party/uefitool` | `github.com/LongSoft/UEFITool` | `new_engine` | Loader only |
| `guids` | `github.com/REhints/guiddb` | `main` | Plugin only |

---

## Dependency Graph

**Figure: Submodule dependencies and their consumers**

```mermaid
graph LR
    subgraph "Git Submodules"
        idasdk["third_party/idasdk\n(HexRaysSA/ida-sdk @ main)"]
        uefitool["third_party/uefitool\n(LongSoft/UEFITool @ new_engine)"]
        guiddb["guids\n(REhints/guiddb @ main)"]
    end

    subgraph "Build Targets"
        plugin["efiXplorer64\n(IDA Plugin)"]
        loader["efiXloader64\n(IDA Loader)"]
    end

    idasdk -->|"IdaSdk_DIR=third_party/idasdk/src\nHeaders + link libraries"| plugin
    idasdk -->|"IdaSdk_DIR=third_party/idasdk/src\nHeaders + link libraries"| loader
    uefitool -->|"Firmware volume / FFS parsing"| loader
    guiddb -->|"GUID lookup database"| plugin
```

Sources: [.gitmodules:1-12](), [.github/workflows/build.yml:15]()

---

## `third_party/idasdk` — IDA Pro SDK

**Upstream:** `github.com/HexRaysSA/ida-sdk`  
**Branch:** `main`  
**Local path:** `third_party/idasdk`

This submodule contains the official IDA Pro SDK distributed by Hex-Rays. It provides the C++ headers and link libraries needed to build both the plugin and the loader as valid IDA binary extensions.

The CMake build system references this submodule via the variable `IdaSdk_DIR`, which is pointed at `third_party/idasdk/src` in all build configurations — in CI [.github/workflows/build.yml:15](), in the analyse workflow [.github/workflows/analyse.yml:29](), and in the CMake integration layer (see [CMake IDA SDK Integration](#2.1)).

The same directory is also passed as `HexRaysSdk_ROOT_DIR`, which enables the Hex-Rays decompiler headers (used by the Hex-Rays-based analyser subsystem of the plugin).

**CMake variables set from this submodule:**

| CMake Variable | Value | Purpose |
|---|---|---|
| `IdaSdk_DIR` | `third_party/idasdk/src` | Locates SDK headers and libraries |
| `HexRaysSdk_ROOT_DIR` | `third_party/idasdk/src` | Enables Hex-Rays decompiler API |

Sources: [.gitmodules:9-12](), [.github/workflows/build.yml:15](), [.github/workflows/analyse.yml:29]()

---

## `third_party/uefitool` — UEFITool

**Upstream:** `github.com/LongSoft/UEFITool`  
**Branch:** `new_engine`  
**Local path:** `third_party/uefitool`

UEFITool is an open-source UEFI firmware image parsing library. The `new_engine` branch provides the parsing engine (as distinct from the Qt-based GUI application found on other branches), which exposes a C++ API for reading and iterating over UEFI firmware volumes, FFS file systems, and individual PE modules.

The efiXloader component (`efiXloader64`) links against this library to extract PE images from raw firmware blobs before handing them off to IDA Pro for disassembly. See [efiXloader](#1.2) for details on how parsed images flow into the analysis pipeline.

Sources: [.gitmodules:5-8](), [README.md:32]()

---

## `guids` — GUID Database

**Upstream:** `github.com/REhints/guiddb`  
**Branch:** `main`  
**Local path:** `guids`

This submodule is a database of UEFI GUIDs maintained by REhints. GUIDs are used extensively throughout UEFI firmware to identify protocols, services, and drivers. The plugin uses this database to resolve raw GUID values encountered during analysis to human-readable names, which is critical for meaningful service function call recovery.

Unlike the other two submodules, `guids` is not a compilable C++ library — it is a data dependency consumed at analysis time by the plugin, not at compile time.

Sources: [.gitmodules:1-4]()

---

## Submodule Initialization

**Figure: Submodule initialization flow during builds**

```mermaid
flowchart TD
    checkout["actions/checkout\n(submodules: true)"]
    manual["git submodule update\n--init --recursive"]

    subgraph "Initialized Submodules"
        s1["third_party/idasdk"]
        s2["third_party/uefitool"]
        s3["guids"]
    end

    cmake["cmake -S . -B build\n-DIdaSdk_DIR=third_party/idasdk/src\n-DHexRaysSdk_ROOT_DIR=third_party/idasdk/src"]

    checkout -->|"build.yml"| s1 & s2 & s3
    manual -->|"analyse.yml"| s1 & s2 & s3
    s1 & s2 & s3 --> cmake
```

Sources: [.github/workflows/build.yml:10-15](), [.github/workflows/analyse.yml:21-30]()

In the build workflow ([.github/workflows/build.yml:10-15]()), submodules are fetched automatically by the `actions/checkout` step via `submodules: true`. In the analyse workflow ([.github/workflows/analyse.yml:27-30]()), submodules are fetched manually with `git submodule update --init --recursive` before the CMake configure step.

---

## Dependency-to-Component Matrix

The table below maps each submodule to the specific role it plays for each efiXplorer component.

| Submodule | efiXplorer Plugin | efiXloader |
|---|---|---|
| `third_party/idasdk` | IDA SDK headers for plugin API; Hex-Rays SDK headers for decompiler API | IDA SDK headers for loader API |
| `third_party/uefitool` | Not used | Firmware volume / FFS parsing engine |
| `guids` | GUID name resolution during analysis | Not used |

Sources: [.gitmodules:1-12](), [.github/workflows/build.yml:1-62]()

---

