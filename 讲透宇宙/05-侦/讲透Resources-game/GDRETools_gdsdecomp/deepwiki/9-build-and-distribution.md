<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 9 Build and Distribution · fetched 2026-11-16 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/all_builds.yml](.github/workflows/all_builds.yml)
- [.gitignore](.gitignore)
- [.scripts/export.ps1](.scripts/export.ps1)
- [.scripts/make_macos_template.sh](.scripts/make_macos_template.sh)
- [.scripts/rebase_godot.sh](.scripts/rebase_godot.sh)
- [README.md](README.md)
- [SCsub](SCsub)
- [build/__init__.py](build/__init__.py)
- [build/common.py](build/common.py)
- [build/gdre_icon_builder.py](build/gdre_icon_builder.py)
- [build/mono_decomp.py](build/mono_decomp.py)
- [build/versioning.py](build/versioning.py)
- [build/vtracer.py](build/vtracer.py)
- [config.py](config.py)
- [standalone/export_presets.cfg](standalone/export_presets.cfg)

</details>



This document covers GDRE's automated build system, continuous integration pipeline, and distribution mechanisms. It explains how the project is compiled across multiple platforms, tested, packaged, and distributed to end users.

For details on specific subsystems, see the following child pages:
- **[Build System](#9.1)**: Details on the SCons module interface, CI/CD pipeline, Rust/Cargo integration, and C# NativeAOT compilation.
- **[Project Configuration](#9.2)**: Details on `project.godot`, `export_presets.cfg`, and the automation scripts used for standalone application packaging.
- **[Testing Infrastructure](#9.3)**: Details on the unit testing suite, test macros, and CI-integrated testing patterns.

## CI/CD Pipeline Architecture

GDRE uses GitHub Actions to orchestrate a comprehensive build and distribution pipeline that supports Windows, Linux, macOS, and Android. The pipeline handles parallel builds for both the Godot Editor (with GDRE tools integrated) and the Standalone Template used for project recovery.

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to Repository"]
        PR["Pull Request"]
    end
    
    subgraph "Build Matrix [all_builds.yml]"
        WB["windows-editor"]
        WT["windows-template"]
        LB["linux-editor"] 
        LT["linux-template"]
        MB["macos-editor"]
        MT["macos-template"]
        AT["android-template"]
    end
    
    subgraph "Build Processes"
        SCONS["SCons (C++ Core)"]
        CARGO["Cargo (vtracer Rust)"]
        DOTNET["dotnet publish (NativeAOT C#)"]
    end
    
    subgraph "Testing & Export"
        TESTS["--test-case execution"]
        EXP_PS1["export.ps1 automation"]
    end
    
    subgraph "Distribution"
        ARTIFACTS["GitHub Artifacts"]
        RELEASE["GitHub Release"]
    end
    
    PUSH --> WB & WT & LB & LT & MB & MT & AT
    PR --> WB & LB & MB
    
    WB & WT & LB & LT & MB & MT & AT --> SCONS
    SCONS --> CARGO
    SCONS --> DOTNET
    
    WB --> TESTS
    WB & WT --> EXP_PS1
    
    EXP_PS1 --> ARTIFACTS
    ARTIFACTS --> RELEASE
```

The pipeline uses a build matrix strategy defined in [.github/workflows/all_builds.yml:45-138]() to compile targets. It relies on a specific Godot engine branch maintained by the project developers, specified by `GODOT_MAIN_SYNC_REF` in [.github/workflows/all_builds.yml:31]().

**Sources:** [.github/workflows/all_builds.yml:25-138](), [.scripts/rebase_godot.sh:11-14]()

## Build System Overview

GDRE integrates into Godot's SCons-based build system as a C++ module. The build configuration is managed by the `SCsub` file, which orchestrates the compilation of core C++ code, external C/C++ libraries, and foreign function interface (FFI) calls to Rust and C# components.

```mermaid
graph LR
    subgraph "Build Entry [SCsub]"
        SCSUB["SCsub"]
        CONFIG["config.py"]
    end
    
    subgraph "Dependency Managers"
        VTRACER_PY["build/vtracer.py"]
        MONO_PY["build/mono_decomp.py"]
    end
    
    subgraph "Code Entities"
        CORE["C++ Core Modules"]
        VTRACER_RS["vtracer (Rust)"]
        MONO_AOT["GodotMonoDecomp (C# NativeAOT)"]
    end
    
    SCSUB --> CONFIG
    SCSUB --> VTRACER_PY
    SCSUB --> MONO_PY
    
    VTRACER_PY -- "cargo build" --> VTRACER_RS
    MONO_PY -- "dotnet publish" --> MONO_AOT
    SCSUB -- "add_source_files" --> CORE
```

A critical part of the build initialization is the `monkey_patch_sort_module_list()` function in [config.py:33-50](). This "terrible hack" ensures that required Godot modules like `etcpak` and `astcenc` are included even in non-editor builds, enabling texture decompression in the standalone recovery tool.

**Sources:** [SCsub:1-17](), [config.py:33-56](), [build/vtracer.py:166-193](), [build/mono_decomp.py:142-182]()

## Cross-Platform Compilation Matrix

The build system supports multiple architectures and toolchains, with platform-specific optimizations defined in the SCons flags:

| Platform | Architecture | Target | Toolchain | Features |
| :--- | :--- | :--- | :--- | :--- |
| **Windows** | x86_64 | Editor/Template | MSVC | ANGLE, LTO |
| **Linux** | x86_64 | Editor/Template | GCC/Clang | LTO, Wayland |
| **macOS** | Universal (arm64/x86_64) | Editor/Template | Clang | Vulkan, Volk |
| **Android** | arm64/x86_64 | Template | NDK (Clang) | LTO, NativeAOT (Shared) |

The build system automatically generates version headers using Git metadata via `write_version_header()` in [build/versioning.py:72-76](), ensuring the `GDRE_VERSION` macro matches the current Git tag or commit hash.

**Sources:** [.github/workflows/all_builds.yml:45-118](), [SCsub:131-131](), [build/versioning.py:17-69]()

## Standalone Application Export

The standalone GDRE application is a specialized Godot project located in the `standalone/` directory. It is packaged using the `export.ps1` PowerShell script, which automates the export process for multiple platforms using the presets defined in `export_presets.cfg`.

The export configuration includes:
- **Windows**: Embedding the PCK into the executable and setting metadata via rcedit [standalone/export_presets.cfg:20-50]().
- **macOS**: Creating a Universal binary and packaging it into a `.zip` bundle [standalone/export_presets.cfg:122-146]().
- **Linux**: Exporting a standard x86_64 binary [standalone/export_presets.cfg:74-98]().

For details, see **[Project Configuration](#9.2)**.

**Sources:** [standalone/export_presets.cfg:1-146](), [.scripts/export.ps1:1-7]()

## Distribution and Release

GDRE is distributed primarily through GitHub Releases. The `release` job in the CI pipeline collects artifacts from the parallel build stages, archives them into platform-specific ZIP files, and attaches them to the GitHub Release object.

Users can also install GDRE via the Windows package manager **Scoop** using the `games` bucket [README.md:29-34]().

**Sources:** [.github/workflows/all_builds.yml:380-418](), [README.md:25-34]()

---

