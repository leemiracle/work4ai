<!-- source: DeepWiki mcp.deepwiki.com · repo shadow/shadow · page 5 Build System and Language Integration · fetched 2026-11-19 -->

# Build System and Language Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CMakeLists.txt](CMakeLists.txt)
- [setup](setup)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Cargo.lock](src/Cargo.lock)
- [src/lib/formatting-nostd/Cargo.toml](src/lib/formatting-nostd/Cargo.toml)
- [src/lib/linux-api/Cargo.toml](src/lib/linux-api/Cargo.toml)
- [src/lib/log-c2rust/Cargo.toml](src/lib/log-c2rust/Cargo.toml)
- [src/lib/logger/Cargo.toml](src/lib/logger/Cargo.toml)
- [src/lib/pod/Cargo.toml](src/lib/pod/Cargo.toml)
- [src/lib/shadow-build-common/Cargo.toml](src/lib/shadow-build-common/Cargo.toml)
- [src/lib/shadow-shim-helper-rs/Cargo.toml](src/lib/shadow-shim-helper-rs/Cargo.toml)
- [src/lib/shim/Cargo.toml](src/lib/shim/Cargo.toml)
- [src/lib/shmem/Cargo.toml](src/lib/shmem/Cargo.toml)
- [src/lib/tcp/Cargo.toml](src/lib/tcp/Cargo.toml)
- [src/lib/vasi-macro/Cargo.toml](src/lib/vasi-macro/Cargo.toml)
- [src/lib/vasi-sync/Cargo.toml](src/lib/vasi-sync/Cargo.toml)
- [src/main/Cargo.toml](src/main/Cargo.toml)
- [src/test/Cargo.toml](src/test/Cargo.toml)
- [src/test/signal/signals-extra.yaml](src/test/signal/signals-extra.yaml)

</details>



This document covers Shadow's build system architecture, including its hybrid Rust/C implementation, dependency management, and the integration mechanisms that enable seamless interoperability between languages. For information about the individual Rust libraries and their APIs, see [Rust Core Libraries and Dependencies](#5.1). For details about the C-Rust FFI bindings and interoperability mechanisms, see [C-Rust FFI and Interoperability](#5.2). For build configuration and setup procedures, see [Build Configuration and Setup](#5.3).

## Build System Architecture

Shadow uses a hybrid build system that combines CMake for overall project orchestration with Cargo workspaces for Rust component management. This architecture enables both legacy C components and modern Rust code to coexist while maintaining clean separation of concerns.

```mermaid
graph TD
    subgraph "Build Entry Points"
        SETUP["setup (Python Script)"]
        CMAKE["CMakeLists.txt"]
        CARGO_ROOT["src/Cargo.toml (Workspace)"]
    end
    
    subgraph "Build Orchestration"
        CMAKE --> CMAKE_RUST["CMake Rust Integration"]
        CMAKE --> CMAKE_C["CMake C Compilation"]
        CARGO_ROOT --> CARGO_WORKSPACE["Cargo Workspace Resolution"]
    end
    
    subgraph "Code Generation"
        CBINDGEN["cbindgen (Rust→C Headers)"]
        BINDGEN["bindgen (C→Rust Bindings)"]
        BUILD_SCRIPTS["build.rs Scripts"]
    end
    
    subgraph "Output Artifacts"
        SHADOW_BIN["shadow Binary"]
        SHIM_LIB["shadow-shim.so"]
        STATIC_LIBS["Static Libraries"]
        C_HEADERS["Generated C Headers"]
    end
    
    SETUP --> CMAKE
    CMAKE_RUST --> CARGO_WORKSPACE
    BUILD_SCRIPTS --> CBINDGEN
    BUILD_SCRIPTS --> BINDGEN
    
    CARGO_WORKSPACE --> SHIM_LIB
    CMAKE_RUST --> SHADOW_BIN
    CMAKE_C --> STATIC_LIBS
    CBINDGEN --> C_HEADERS
    
    style SETUP fill:#e1f5fe
    style CMAKE fill:#e8f5e8
    style CARGO_ROOT fill:#fff3e0
    style SHADOW_BIN fill:#f3e5f5
```

Sources: [CMakeLists.txt:1-190](), [setup:1-328](), [src/Cargo.toml:1-61]()

The build system operates through several key mechanisms:

| Component | Purpose | Technology | Configuration |
|-----------|---------|------------|---------------|
| **CMake** | Project orchestration, C compilation | CMake 3.13.4+ | [CMakeLists.txt:8]() |
| **Cargo** | Rust compilation, dependency management | Cargo workspace resolver v2 | [src/Cargo.toml:8]() |
| **Python Setup** | Developer convenience interface | Python 3 | [setup:1]() |
| **Code Generation** | C-Rust bindings | cbindgen, bindgen | Multiple build.rs |

## Rust Workspace Structure

Shadow organizes its Rust code using a Cargo workspace with 31 member crates, each serving specific simulation or infrastructure purposes. The workspace uses resolver version 2 to prevent feature contamination between build and runtime dependencies.

```mermaid
graph TB
    subgraph "Workspace Root"
        WORKSPACE["src/Cargo.toml<br/>resolver = '2'"]
    end
    
    subgraph "Core Application"
        MAIN["main/<br/>shadow-rs"]
        TEST["test/<br/>shadow-tests"]
    end
    
    subgraph "System Interface Libraries"
        LINUX_API["lib/linux-api/<br/>linux-api"]
        SHIM_HELPER["lib/shadow-shim-helper-rs/<br/>shadow-shim-helper-rs"]
        SHIM["lib/shim/<br/>shadow-shim"]
        SHMEM["lib/shmem/<br/>shadow_shmem"]
    end
    
    subgraph "Utility Libraries"
        LOGGER["lib/logger/<br/>logger"]
        POD["lib/pod/<br/>shadow-pod"]
        VASI["lib/vasi/<br/>vasi"]
        VASI_SYNC["lib/vasi-sync/<br/>vasi-sync"]
        TSC["lib/tsc/<br/>shadow_tsc"]
    end
    
    subgraph "Build Infrastructure"
        BUILD_COMMON["lib/shadow-build-common/<br/>shadow-build-common"]
        BUILD_INFO["lib/shadow-build-info/<br/>shadow-build-info"]
    end
    
    WORKSPACE --> MAIN
    WORKSPACE --> TEST
    WORKSPACE --> LINUX_API
    WORKSPACE --> SHIM_HELPER
    WORKSPACE --> SHIM
    WORKSPACE --> SHMEM
    WORKSPACE --> LOGGER
    WORKSPACE --> POD
    WORKSPACE --> VASI
    WORKSPACE --> VASI_SYNC
    WORKSPACE --> TSC
    WORKSPACE --> BUILD_COMMON
    WORKSPACE --> BUILD_INFO
    
    style WORKSPACE fill:#e1f5fe
    style MAIN fill:#e8f5e8
    style SHIM fill:#ffebee
    style BUILD_COMMON fill:#f3e5f5
```

Sources: [src/Cargo.toml:10-31](), [src/main/Cargo.toml:1-87](), [src/test/Cargo.toml:1-255]()

Key workspace characteristics:

- **Resolver Version 2**: Prevents build dependency features from enabling in runtime dependencies [src/Cargo.toml:2-8]()
- **Edition 2024**: All crates use the latest Rust edition [src/Cargo.toml:34]()
- **Optimized Dev Builds**: `opt-level = 1` to reduce stack usage in the shim [src/Cargo.toml:41-48]()
- **Debug Symbols**: Release builds retain debugging symbols [src/Cargo.toml:60]()

## Language Integration Architecture

Shadow integrates Rust and C components through a sophisticated FFI layer that uses automatic code generation to maintain type safety and API consistency across language boundaries.

```mermaid
graph LR
    subgraph "Rust Core"
        SHADOW_RS["shadow-rs<br/>(Main Library)"]
        LINUX_API_RS["linux-api<br/>(Kernel Bindings)"]
        SHIM_HELPER_RS["shadow-shim-helper-rs<br/>(Shared Utilities)"]
    end
    
    subgraph "Code Generation Layer"
        CBINDGEN_PROC["cbindgen Process<br/>rust → headers"]
        BINDGEN_PROC["bindgen Process<br/>headers → rust"]
        BUILD_RS["build.rs Scripts"]
    end
    
    subgraph "Generated Artifacts"
        C_HEADERS["Generated C Headers<br/>(.h files)"]
        RUST_BINDINGS["Generated Rust Bindings<br/>(.rs files)"]
    end
    
    subgraph "C Components"
        C_LEGACY["Legacy C Code"]
        C_WRAPPERS["C FFI Wrappers"]
        GLIB_DEPS["GLib Dependencies"]
    end
    
    subgraph "Dynamic Library"
        SHIM_SO["shadow-shim.so<br/>(Injected Library)"]
    end
    
    SHADOW_RS --> CBINDGEN_PROC
    BUILD_RS --> CBINDGEN_PROC
    BUILD_RS --> BINDGEN_PROC
    C_LEGACY --> BINDGEN_PROC
    
    CBINDGEN_PROC --> C_HEADERS
    BINDGEN_PROC --> RUST_BINDINGS
    
    C_HEADERS --> C_WRAPPERS
    RUST_BINDINGS --> SHIM_HELPER_RS
    
    SHIM_HELPER_RS --> SHIM_SO
    C_WRAPPERS --> SHIM_SO
    GLIB_DEPS --> C_WRAPPERS
    
    style CBINDGEN_PROC fill:#e1f5fe
    style BINDGEN_PROC fill:#fff3e0
    style SHIM_SO fill:#ffebee
```

Sources: [src/lib/shadow-build-common/Cargo.toml:8-11](), [src/lib/linux-api/Cargo.toml:12](), [src/lib/shim/Cargo.toml:37-40]()

The integration uses several code generation tools:

| Tool | Purpose | Configuration | Usage |
|------|---------|---------------|--------|
| **cbindgen** | Generate C headers from Rust | [src/lib/shadow-build-common/Cargo.toml:14]() | Rust → C API exposure |
| **bindgen** | Generate Rust bindings from C | [src/lib/shadow-build-common/Cargo.toml:13]() | C → Rust API consumption |
| **build.rs** | Build script automation | Multiple files | Orchestrates code generation |
| **system-deps** | System dependency discovery | [src/main/Cargo.toml:79]() | Finds GLib, pkg-config |

## Build Configuration Matrix

Shadow supports multiple build configurations controlled through CMake options and Cargo features, enabling different optimization and debugging modes.

```mermaid
graph TD
    subgraph "Build Modes"
        DEBUG["Debug Mode<br/>CMAKE_BUILD_TYPE=Debug"]
        RELEASE["Release Mode<br/>CMAKE_BUILD_TYPE=Release"]
    end
    
    subgraph "CMake Options"
        SHADOW_TEST["SHADOW_TEST<br/>(Build Tests)"]
        SHADOW_WERROR["SHADOW_WERROR<br/>(Warnings as Errors)"]
        SHADOW_PERF_TIMERS["SHADOW_USE_PERF_TIMERS<br/>(Performance Instrumentation)"]
    end
    
    subgraph "Cargo Features"
        PERF_TIMERS_FEATURE["perf_timers<br/>(Runtime Timers)"]
        STD_FEATURE["std<br/>(Standard Library)"]
        C_BINDINGS_FEATURE["c_bindings<br/>(FFI Generation)"]
    end
    
    subgraph "Compilation Flags"
        DEBUG_FLAGS["-O0 -ggdb -DDEBUG"]
        RELEASE_FLAGS["-O3 -ggdb -DNDEBUG"]
        COMMON_FLAGS["-fno-omit-frame-pointer<br/>-Wreturn-type -Wswitch"]
    end
    
    DEBUG --> DEBUG_FLAGS
    RELEASE --> RELEASE_FLAGS
    
    SHADOW_PERF_TIMERS --> PERF_TIMERS_FEATURE
    SHADOW_TEST --> STD_FEATURE
    
    style DEBUG fill:#ffebee
    style RELEASE fill:#e8f5e8
    style COMMON_FLAGS fill:#f3e5f5
```

Sources: [CMakeLists.txt:130-140](), [CMakeLists.txt:144-151](), [src/main/Cargo.toml:71-72]()

Build configuration is controlled through:

- **CMake Variables**: Set via `cmake -D` or the setup script [setup:200-205]()
- **Cargo Features**: Conditional compilation in Rust crates [src/main/Cargo.toml:71-72]()
- **Environment Variables**: `VERBOSE`, `LANGUAGE` for build customization [setup:183,201]()

## Dependency Management

Shadow manages dependencies through multiple package managers and build systems, with careful coordination to ensure compatibility across the hybrid Rust/C codebase.

```mermaid
graph TB
    subgraph "External Dependencies"
        CRATES_IO["crates.io<br/>(Rust Dependencies)"]
        PKG_CONFIG["pkg-config<br/>(System Libraries)"]
        GIT_DEPS["Git Dependencies<br/>(Custom Forks)"]
    end
    
    subgraph "System Requirements"
        GLIB["GLib 2.58+<br/>(C Library)"]
        CMAKE_MIN["CMake 3.13.4+<br/>(Build System)"]
        LINUX_KERNEL["Linux Kernel APIs<br/>(syscalls, headers)"]
    end
    
    subgraph "Rust Dependency Resolution"
        CARGO_LOCK["Cargo.lock<br/>(Version Lock)"]
        WORKSPACE_DEPS["Workspace Dependencies<br/>(Internal Crates)"]
        FEATURE_RESOLUTION["Feature Resolution<br/>(Resolver v2)"]
    end
    
    subgraph "Build-time Dependencies"
        BINDGEN_DEP["bindgen 0.72.0<br/>(C→Rust)"]
        CBINDGEN_DEP["cbindgen 0.29.0<br/>(Rust→C)"]
        CC_DEP["cc 1.2<br/>(C Compiler)"]
        SYSTEM_DEPS["system-deps 7.0<br/>(pkg-config)"]
    end
    
    CRATES_IO --> CARGO_LOCK
    PKG_CONFIG --> GLIB
    GLIB --> SYSTEM_DEPS
    
    CARGO_LOCK --> WORKSPACE_DEPS
    WORKSPACE_DEPS --> FEATURE_RESOLUTION
    
    BINDGEN_DEP --> BUILD_TIME["Build Script Execution"]
    CBINDGEN_DEP --> BUILD_TIME
    CC_DEP --> BUILD_TIME
    SYSTEM_DEPS --> BUILD_TIME
    
    style CARGO_LOCK fill:#e1f5fe
    style GLIB fill:#fff3e0
    style BUILD_TIME fill:#f3e5f5
```

Sources: [src/Cargo.lock:1-4](), [CMakeLists.txt:78](), [src/main/Cargo.toml:84-86]()

Critical dependency relationships:

- **Custom Bytes Fork**: Modified to expose `try_unsplit` method [src/main/Cargo.toml:20]()
- **GLib Version**: Consistent 2.58+ requirement across all system-deps [src/main/Cargo.toml:86]()
- **Linux Raw Sys**: Direct kernel API access [src/lib/linux-api/Cargo.toml:26]()
- **Version Pinning**: Exact versions for reproducible builds [src/Cargo.lock:3]()

The dependency management ensures that Shadow can build reproducibly across different environments while maintaining compatibility with both modern Rust ecosystems and legacy Linux systems.

---

