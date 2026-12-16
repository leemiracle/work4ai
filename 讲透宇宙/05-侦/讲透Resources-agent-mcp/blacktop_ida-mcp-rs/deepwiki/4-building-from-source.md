<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 4 Building from Source · fetched 2026-11-16 -->

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Cargo.toml](Cargo.toml)
- [build.rs](build.rs)

</details>



This page provides a comprehensive guide to building `ida-mcp` from source code across Linux, macOS, and Windows platforms. It covers the prerequisites, build system architecture, and platform-specific considerations required to successfully compile the project.

**Scope**: This page focuses on the overall build process and requirements. For detailed information on:
- Build system internals and `build.rs` configuration, see [Build System Overview](#4.1)
- Platform-Specific toolchain setup and instructions, see [Platform-Specific Build Instructions](#4.2)
- Dependency resolution and C++ interop, see [Dependency Management and Linking](#4.3)
- Runtime library discovery mechanisms, see [Runtime Library Resolution](#4.4)

## Overview

Building `ida-mcp` from source requires compiling Rust code that links against IDA Pro's native libraries at build time. The project targets **IDA Pro 9.2+** (specifically tested with 9.4) [Cargo.toml:15,46]().

The build process is managed by Cargo and a custom [build.rs:1-37](). Key challenges addressed by the build system include:
1.  **Native Linkage**: Linking against `libida64` using `idalib` bindings [build.rs:21]().
2.  **RPATH Configuration**: Embedding search paths so the binary finds IDA libraries at runtime without manual environment variable hacks [build.rs:34]().
3.  **C++ Interop**: Handling complex C++ headers via `autocxx` and `cxx`, which requires a functional LLVM/Clang toolchain [.github/workflows/build.yml:65-70]().
4.  **Crash Guard**: Compiling a native C component (`src/crash_guard.c`) for signal isolation on Unix systems [build.rs:25-29]().

**Sources**: [Cargo.toml:1-47](), [build.rs:1-37](), [.github/workflows/build.yml:1-63]()

## Prerequisites Summary

| Component | Requirement | Purpose |
| :--- | :--- | :--- |
| **IDA Pro** | Version 9.2+ (9.4 recommended) | Provides native libraries (`libida64`) for linkage [Cargo.toml:15]() |
| **Rust** | Version 1.89+ (2024 edition) | Project uses latest Rust features [Cargo.toml:4-5]() |
| **LLVM/Clang** | Version 20 (Windows) / System (Unix) | Required for `autocxx` and FFI bridge generation [.github/workflows/build.yml:69]() |
| **IDADIR** | Environment Variable | Points to the IDA installation directory during build [build.rs:6]() |

**Sources**: [Cargo.toml:1-47](), [.github/workflows/build.yml:21-63](), [build.rs:1-10]()

## Build Process Flow

The following diagram maps the high-level build flow from source to the final binary, highlighting the interaction between the Rust compiler and the IDA environment.

```mermaid
graph TD
    subgraph "Input_Layer"
        Src["Rust Source<br/>(src/*.rs)"]
        Env["IDADIR Env Var<br/>(.github/workflows/build.yml:91)"]
        IDAInstall["IDA Installation<br/>(libida64)"]
    end

    subgraph "Build_Logic"
        BuildRS["build.rs<br/>(build.rs:4)"]
        IdalibBuild["idalib-build<br/>(Cargo.toml:46)"]
        CrashGuard["crash_guard.c<br/>(build.rs:27)"]
    end

    subgraph "Linker_Actions"
        LinkIDA["configure_linkage<br/>(build.rs:21)"]
        SetRpath["set_rpath<br/>(build.rs:42)"]
        RpathArg["rustc-link-arg: -rpath<br/>(build.rs:131)"]
    end

    Env --> BuildRS
    BuildRS --> IdalibBuild
    IdalibBuild --> LinkIDA
    LinkIDA --> IDAInstall
    BuildRS --> CrashGuard
    BuildRS --> SetRpath
    SetRpath --> RpathArg
    
    Src --> CargoBuild["cargo build --release"]
    RpathArg --> CargoBuild
    CrashGuard --> CargoBuild
    
    CargoBuild --> Binary["ida-mcp Binary"]

    style Binary fill:#f9f9f9
    style BuildRS fill:#f9f9f9
```

**Sources**: [build.rs:4-37](), [build.rs:131](), [Cargo.toml:46](), [.github/workflows/build.yml:91]()

## Quick Start by Platform

### macOS & Linux
On Unix-like systems, the build script automatically compiles a signal-based crash guard [build.rs:25-29]().

```bash
# Set IDA path (Example for macOS IDA 9.4)
export IDADIR="/Applications/IDA Professional 9.4.app/Contents/MacOS"

# Build the project
cargo build --release --locked
```
**Sources**: [build.rs:25-29](), [.github/workflows/build.yml:89-94]()

### Windows
Windows requires LLVM to be installed and the `LIBCLANG_PATH` environment variable to be set for the C++ interop layers to function [.github/workflows/build.yml:65-75]().

```powershell
# Set IDA path
$env:IDADIR = "C:\Program Files\IDA Professional 9.4"

# Build for x64
cargo build --release --locked
```
**Sources**: [.github/workflows/build.yml:49-60](), [.github/workflows/build.yml:75]()

## Build System Components

This diagram associates natural language build concepts with specific code entities and file paths.

```mermaid
graph LR
    subgraph "Natural_Language_Concepts"
        PathDiscovery["IDA Path Discovery"]
        LinkageConfig["Linkage Configuration"]
        RuntimeSearch["Runtime Search Paths"]
        UnixSafety["Unix Signal Safety"]
    end

    subgraph "Code_Entity_Space"
        PathFn["idalib_install_paths_with<br/>(build.rs:8)"]
        LinkFn["configure_linkage<br/>(build.rs:21)"]
        RpathFn["set_rpath<br/>(build.rs:42)"]
        GuardFile["src/crash_guard.c<br/>(build.rs:27)"]
    end

    PathDiscovery --- PathFn
    LinkageConfig --- LinkFn
    RuntimeSearch --- RpathFn
    UnixSafety --- GuardFile

    PathFn -.-> BuildRS["build.rs"]
    LinkFn -.-> BuildRS
    RpathFn -.-> BuildRS
    GuardFile -.-> BuildRS
```

**Sources**: [build.rs:8](), [build.rs:21](), [build.rs:27](), [build.rs:42]()

## Platform-Specific IDA Paths

The build script `set_rpath` function contains hardcoded fallback paths for common IDA 9.2, 9.3, and 9.4 installations to ensure the binary is portable across standard installations [build.rs:65-122]().

| Platform | Default Search Locations |
| :--- | :--- |
| **macOS** | `/Applications/IDA Professional 9.4.app/Contents/MacOS` (and 9.3/9.2 variants) [build.rs:69-86]() |
| **Linux** | `/opt/idapro-9.4`, `~/idapro-9.4`, `/usr/local/idapro-9.4` [build.rs:95-116]() |
| **Windows** | Relies on `IDADIR` or `PATH` as RPATH is not used on Windows [build.rs:48-50]() |

**Sources**: [build.rs:65-122]()

## Next Steps

For more granular details, please refer to the following sub-pages:
- **[Build System Overview](#4.1)**: Deep dive into `build.rs` logic and `cargo::rerun-if-env-changed` triggers.
- **[Platform-Specific Build Instructions](#4.2)**: Step-by-step setup for Windows ARM64 cross-compilation and Linux LLVM requirements.
- **[Dependency Management and Linking](#4.3)**: Details on `autocxx`, `cxx`, and resolving symbol duplication in the linker.
- **[Runtime Library Resolution](#4.4)**: How the final binary uses the embedded RPATH to load `libida64` at runtime.

---

