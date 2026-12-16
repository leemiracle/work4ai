# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)
- [tests/wasi-wast/wasi/tests/poll_oneoff.rs](tests/wasi-wast/wasi/tests/poll_oneoff.rs)

</details>



Wasmer is a WebAssembly runtime that enables the execution of WebAssembly modules with near-native performance in a sandboxed environment. The Wasmer repository contains the complete implementation of the runtime, command-line interface, compiler backends, WASI/WASIX system interface implementation, language bindings, and package management tools.

This document provides a high-level overview of the Wasmer codebase structure, its main components, and how they interact. For details on specific subsystems, see:
- [Features and Capabilities](#1.1) for runtime capabilities
- [Workspace and Package Structure](#1.3) for crate organization details
- [Core Architecture](#2) for runtime component internals
- [Compiler Backends](#3) for compilation strategies
- [WASI and WASIX](#4) for system interface implementation

Sources: [README.md:30-36](), [Cargo.toml:1-13]()

## What is Wasmer?

Wasmer is a WebAssembly runtime designed to run lightweight, portable containers anywhere. It provides:

- **Universal execution**: Runs WebAssembly modules on any platform (Linux, macOS, Windows) and architecture (x86_64, ARM64, RISC-V)
- **Multiple interfaces**: Command-line tool (`wasmer-cli`), Rust API (`wasmer` crate), C API (`wasmer-c-api`), and language bindings for Python, JavaScript, Go, and more
- **Pluggable compilation**: Supports multiple compiler backends (Cranelift, LLVM, Singlepass) and interpreters (V8, WAMR, Wasmi)
- **System integration**: Full WASI and WASIX implementation with virtual filesystem, networking, and process management
- **Package ecosystem**: Integration with WAPM registry and WebC container format

Sources: [README.md:30-36](), [README.md:125-154]()

## Repository Structure

The Wasmer repository is organized as a Cargo workspace containing 70+ crates located in the following directories:

| Directory | Purpose | Key Crates |
|-----------|---------|------------|
| `lib/api` | Core runtime API | `wasmer` |
| `lib/cli` | Command-line interface | `wasmer-cli` |
| `lib/compiler*` | Compiler backends | `wasmer-compiler-cranelift`, `wasmer-compiler-llvm`, `wasmer-compiler-singlepass` |
| `lib/vm` | Virtual machine runtime | `wasmer-vm` |
| `lib/types` | Common type definitions | `wasmer-types` |
| `lib/wasix` | WASI/WASIX implementation | `wasmer-wasix` |
| `lib/virtual-*` | Virtual subsystems | `virtual-fs`, `virtual-net`, `virtual-io` |
| `lib/c-api` | C API bindings | `wasmer-c-api` |
| `lib/package` | Package management | `wasmer-package` |
| `tests/` | Test infrastructure | `wasmer-wast`, integration tests |

Sources: [Cargo.toml:37-75](), [README.md:236-239]()

## High-Level Architecture

The following diagram shows how the major components of Wasmer interact, using concrete crate and type names from the codebase:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["wasmer-cli<br/>(bin/wasmer.rs)"]
        CAPI["wasmer-c-api<br/>(lib.name=wasmer)"]
        RustAPI["wasmer crate<br/>(lib/api)"]
    end
    
    subgraph "Core Runtime (lib/api)"
        Engine["Engine"]
        Store["Store"]
        Module["Module"]
        Instance["Instance"]
    end
    
    subgraph "Compilation (lib/compiler*)"
        CompilerTrait["Compiler trait"]
        Cranelift["wasmer-compiler-cranelift"]
        LLVM["wasmer-compiler-llvm"]
        Singlepass["wasmer-compiler-singlepass"]
    end
    
    subgraph "VM Runtime (lib/vm)"
        VMContext["VMContext"]
        Artifact["Artifact"]
        WasmerVM["wasmer-vm"]
    end
    
    subgraph "System Interface (lib/wasix)"
        WasiEnv["WasiEnv"]
        WasiRuntime["WasiRuntime"]
        VirtualFS["virtual-fs"]
        VirtualNet["virtual-net"]
    end
    
    subgraph "Package System"
        WasmerPackage["wasmer-package"]
        WebC["webc crate"]
        Backend["wasmer-backend-api"]
    end
    
    CLI --> RustAPI
    CAPI --> RustAPI
    
    RustAPI --> Engine
    RustAPI --> Store
    RustAPI --> Module
    RustAPI --> Instance
    
    Engine --> CompilerTrait
    CompilerTrait --> Cranelift
    CompilerTrait --> LLVM
    CompilerTrait --> Singlepass
    
    Module --> Artifact
    Store --> VMContext
    Instance --> WasmerVM
    
    Instance --> WasiEnv
    WasiEnv --> WasiRuntime
    WasiRuntime --> VirtualFS
    WasiRuntime --> VirtualNet
    
    CLI --> WasmerPackage
    WasmerPackage --> WebC
    CLI --> Backend
```

Sources: [Cargo.toml:37-75](), [lib/cli/Cargo.toml:115-149](), [lib/c-api/Cargo.toml:24-33]()

## Core Execution Flow

The following diagram illustrates the complete path from WebAssembly source to execution, showing the key types and transformations involved:

```mermaid
graph LR
    subgraph "Input"
        WasmBytes["bytes: &[u8]"]
        WatText["WAT text"]
        WebCFile[".webc package"]
    end
    
    subgraph "Parsing (wasmparser)"
        Parser["wasmparser::Parser"]
        Validator["wasmparser::validate()"]
    end
    
    subgraph "Compilation"
        ModuleEnvironment["ModuleEnvironment"]
        CompilerImpl["Compiler::compile_module()"]
        Artifact_Compiled["Artifact::new()"]
    end
    
    subgraph "Runtime Instantiation"
        Module_Type["Module::new()"]
        ImportObject["Imports"]
        Instance_Type["Instance::new()"]
        Exports["Exports"]
    end
    
    subgraph "Execution"
        Function["Function"]
        Call["call()"]
        Trap["RuntimeError"]
    end
    
    WasmBytes --> Parser
    WatText --> Parser
    WebCFile --> Parser
    
    Parser --> Validator
    Validator --> ModuleEnvironment
    ModuleEnvironment --> CompilerImpl
    CompilerImpl --> Artifact_Compiled
    
    Artifact_Compiled --> Module_Type
    Module_Type --> Instance_Type
    ImportObject --> Instance_Type
    
    Instance_Type --> Exports
    Exports --> Function
    Function --> Call
    Call --> Trap
```

Sources: [Cargo.toml:302-315](), [lib/api](), [lib/compiler]()

## Key Subsystems

### Runtime Core

The `wasmer` crate ([lib/api]()) provides the core runtime abstractions:

- **`Engine`**: Manages compilation and artifact serialization. Configured with a `Compiler` backend and `Tunables`
- **`Store`**: Provides runtime state management and garbage collection context
- **`Module`**: Represents a compiled WebAssembly module with validated imports/exports
- **`Instance`**: An instantiated module with allocated memories, tables, and globals
- **`Exports`**: Typed access to exported functions, memories, tables, and globals

Sources: [lib/api/Cargo.toml](), [Cargo.toml:15]()

### Compiler Infrastructure

The compilation system ([lib/compiler]()) defines common interfaces implemented by multiple backends:

- **`wasmer-compiler-cranelift`**: Default JIT compiler supporting x86_64, ARM64, RISC-V via Cranelift
- **`wasmer-compiler-llvm`**: Optimizing compiler using LLVM 21 for maximum performance
- **`wasmer-compiler-singlepass`**: Fast single-pass compiler for x86_64 and ARM64

Each compiler implements the `Compiler` trait and produces `Artifact` objects containing native code and metadata.

Sources: [lib/compiler-cranelift/Cargo.toml](), [lib/compiler-llvm/Cargo.toml](), [lib/compiler-singlepass/Cargo.toml](), [Cargo.toml:20-22]()

### WASI/WASIX System Interface

The `wasmer-wasix` crate ([lib/wasix]()) implements the WebAssembly System Interface:

- **`WasiEnv`**: Environment context containing file descriptors, arguments, environment variables
- **`WasiRuntime`**: Async runtime managing tasks and I/O
- **Virtual subsystems**: `virtual-fs` for filesystem abstraction, `virtual-net` for networking, `virtual-io` for async I/O
- **Process management**: Support for `fork()`, `exec()`, threading, and signals
- **Journaling**: State snapshot and restore via `wasmer-journal`

For details on WASI implementation, see [WASI and WASIX](#4).

Sources: [lib/wasix/Cargo.toml:1-13](), [lib/wasix/Cargo.toml:15-33]()

### Command-Line Interface

The `wasmer-cli` crate ([lib/cli]()) provides the `wasmer` binary with subcommands:

- **`wasmer run`**: Execute WebAssembly modules or packages
- **`wasmer compile`**: AOT compile modules to serialized artifacts
- **`wasmer create-exe`**: Generate native executables from WebAssembly
- **`wasmer publish`**: Publish packages to WAPM registry
- **`wasmer app deploy`**: Deploy applications to Wasmer Edge

See [Wasmer CLI](#5) for detailed command documentation.

Sources: [lib/cli/Cargo.toml:1-15](), [lib/cli/Cargo.toml:16-27]()

### Language Bindings

The C API ([lib/c-api]()) generates a `libwasmer` library exposing:

- **Standard WASM-C-API**: Compliant with `wasm.h` specification
- **Wasmer extensions**: Additional APIs in `wasmer.h`
- **WASI C API**: `wasi_config_t`, `wasi_env_t` for WASI configuration

Language SDKs for Python, JavaScript, Go, C#, PHP, Ruby, Java, and others build on the C API or use direct Rust bindings.

For language-specific integration details, see [APIs and Language Bindings](#6).

Sources: [lib/c-api/Cargo.toml:1-23](), [README.md:125-154]()

## Workspace Configuration

The workspace is configured in [Cargo.toml:37-75]() with shared dependencies in [Cargo.toml:86-325]():

```mermaid
graph TB
    subgraph "Workspace Root"
        RootToml["Cargo.toml<br/>workspace config"]
    end
    
    subgraph "Core Libraries (lib/)"
        API["lib/api<br/>wasmer"]
        Compiler["lib/compiler<br/>wasmer-compiler"]
        VM["lib/vm<br/>wasmer-vm"]
        Types["lib/types<br/>wasmer-types"]
    end
    
    subgraph "Compilers (lib/compiler-*)"
        Crane["wasmer-compiler-cranelift"]
        LLVMC["wasmer-compiler-llvm"]
        Single["wasmer-compiler-singlepass"]
    end
    
    subgraph "System (lib/)"
        WASIX["wasmer-wasix"]
        VFS["virtual-fs"]
        VNET["virtual-net"]
        VIO["virtual-io"]
    end
    
    subgraph "Interfaces (lib/)"
        CLI["wasmer-cli"]
        CAPI["wasmer-c-api"]
        SDK["wasmer-sdk"]
    end
    
    subgraph "Infrastructure (lib/)"
        Package["wasmer-package"]
        Journal["wasmer-journal"]
        Config["wasmer-config"]
    end
    
    RootToml --> API
    RootToml --> Compiler
    RootToml --> VM
    RootToml --> Types
    
    RootToml --> Crane
    RootToml --> LLVMC
    RootToml --> Single
    
    RootToml --> WASIX
    RootToml --> VFS
    RootToml --> VNET
    RootToml --> VIO
    
    RootToml --> CLI
    RootToml --> CAPI
    RootToml --> SDK
    
    RootToml --> Package
    RootToml --> Journal
    RootToml --> Config
```

The workspace uses version `7.1.0-alpha.1` across all crates with a minimum supported Rust version (MSRV) of 1.91.

Sources: [Cargo.toml:77-84](), [Cargo.toml:37-75]()

## Build and Distribution

Wasmer uses a multi-stage build and test process orchestrated by a Makefile and GitHub Actions:

**Build Stages:**
- Stage 0: WAST compiler validation tests
- Stage 1-4: Package and CLI tests  
- Stage 5-7: Integration tests including C API examples

**Cross-Compilation:**
- Docker containers for RISC-V and AArch64
- Zig as cross-linker for various targets
- xwin for Windows SDK extraction

**Distribution Targets:**
- Linux: x86_64, ARM64, RISC-V (via musl and glibc)
- macOS: x86_64, ARM64
- Windows: x86_64 (GNU)

Binaries are published to GitHub Releases and distributed via Homebrew, Chocolatey, Scoop, and cargo-binstall.

For build instructions, see [Build System and Distribution](#7).

Sources: [CHANGELOG.md:1-10](), [Cargo.toml:327-356]()

## Version and Release Information

The current version is `7.1.0-alpha.1` as defined in [Cargo.toml:84](). Recent major changes include:

- WASIX context switching API (green threads)
- Experimental async API (via `experimental-async` feature)
- Full dynamic linking support in WASIX  
- Singlepass RISC-V 64-bit support
- Cranelift exception handling support
- LLVM upgrade to version 21
- LLVM RISC-V 32-bit target support

Sources: [Cargo.toml:84](), [CHANGELOG.md:7-106]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [tests/wasi-wast/wasi/tests/poll_oneoff.rs](tests/wasi-wast/wasi/tests/poll_oneoff.rs)

</details>



This page provides an overview of the core features and capabilities of the Wasmer WebAssembly runtime. It explains the key architectural components, supported compilation backends, and runtime environments that make Wasmer a versatile WebAssembly execution platform.

## Overview

Wasmer is a WebAssembly runtime that enables lightweight containers to run anywhere - from desktop to cloud environments, edge computing, and IoT devices. It provides a secure, fast, and portable execution environment for WebAssembly modules.

```mermaid
flowchart TD
    subgraph "Core Capabilities"
        Security["Security\n(Sandboxed by default)"]
        Performance["Performance\n(Near-native speed)"]
        Portability["Portability\n(Cross-platform)"]
        Pluggability["Pluggability\n(WASI, WASIX support)"]
    end

    subgraph "Runtime Components"
        Engines["Execution Engines"]
        Compilers["Compiler Backends"]
        APIs["Language APIs"]
        Packaging["Package System"]
    end

    subgraph "Deployment Options"
        CLI["Wasmer CLI"]
        Embedded["Embedded Runtime"]
        EdgeDeploy["Edge Deployment"]
    end

    Core[("Wasmer\nRuntime")] --> Core Capabilities
    Core --> Runtime Components
    Core --> Deployment Options
```

Sources: [README.md:27-33](). [lib/api/src/lib.rs:27-35]()

## Security and Sandboxing

Wasmer is designed with a secure-by-default approach:

- All WebAssembly code runs in a completely sandboxed environment
- No file system, network, or environment access unless explicitly enabled
- Fine-grained permission system for controlling resource access
- Memory isolation between the host and WebAssembly modules

This security model allows for safe execution of untrusted code while still providing mechanisms to grant controlled access to system resources when needed.

Sources: [README.md:30](), [lib/api/src/lib.rs:33]()

## Performance Features

Wasmer offers multiple compilation strategies to balance between startup time, compilation speed, and execution performance:

```mermaid
graph LR
    subgraph "Compilation Backends"
        SP["Singlepass"] --> SPF["⚡ Fast compilation\n🐢 Moderate execution speed"]
        CR["Cranelift"] --> CRF["⚖️ Balanced approach\n🔄 Good for development"]
        LL["LLVM"] --> LLF["🐢 Slower compilation\n⚡ Fastest execution\n🔧 Highest optimization"]
    end
    
    subgraph "Interpreter Options"
        WAMR["WAMR Interpreter"] --> WAMRF["💻 Works where JIT isn't allowed\n🔍 Debugging capabilities"]
        WASMI["Wasmi Interpreter"] --> WASMIF["🔄 Alternative interpreter\n📝 Reference implementation"]
    end
    
    subgraph "Other Engines"
        V8["V8 Engine"] --> V8F["🌐 JavaScript engine based\n🔄 Browser compatibility"]
    end
    
    WasmFile["WebAssembly Module"] --> Compilation["Compilation/Interpretation Strategy"]
    Compilation --> "Compilation Backends"
    Compilation --> "Interpreter Options"
    Compilation --> "Other Engines"
```

Performance characteristics:
- **LLVM backend**: Provides the highest runtime performance with extensive optimizations at the cost of longer compilation time
- **Cranelift backend**: Offers a balance between compilation speed and runtime performance
- **Singlepass backend**: Prioritizes compilation speed over runtime performance, ideal for quick starts
- **Interpreters (WAMR/Wasmi)**: Provide execution without JIT compilation, useful for platforms where JIT is restricted
- **V8 Engine**: Uses the V8 JavaScript engine for execution

Sources: [lib/api/src/lib.rs:70-80](), [lib/api/src/lib.rs:105-108](), [lib/api/Cargo.toml:60-65](), [lib/api/Cargo.toml:139-145]()

## Cross-Platform Support

Wasmer is designed to run on multiple platforms and architectures:

| Platform | Architectures | Supported Features |
|----------|---------------|-------------------|
| Linux    | x86_64, aarch64, riscv64, loongarch64 | All backends, full WASI support |
| macOS    | x86_64, aarch64 | All backends, full WASI support |
| Windows  | x86_64, aarch64 | All backends, full WASI support |
| WebAssembly | wasm32 | Browser and Node.js execution through `js` feature |
| iOS/Android | aarch64 | Interpreter backends (no JIT) |

Wasmer can be embedded in applications running on any of these platforms, making it a versatile solution for cross-platform WebAssembly execution.

Sources: [lib/compiler-cranelift/Cargo.toml:25-29](), [lib/compiler-llvm/Cargo.toml:36-42](), [lib/api/Cargo.toml:56-65](), [lib/api/Cargo.toml:84-98]()

## Execution Models

Wasmer provides multiple ways to execute WebAssembly modules:

```mermaid
flowchart TD
    WasmModule["WebAssembly Module"]
    WasmModule --> Parse["Parse & Validate"]
    
    Parse --> JITComp["JIT Compilation"]
    Parse --> Interp["Interpretation"]
    Parse --> AOTComp["Ahead-of-Time Compilation"]
    
    JITComp --> Backends["Compiler Backends"]
    Backends --> Cranelift["Cranelift"]
    Backends --> LLVM["LLVM"]
    Backends --> Singlepass["Singlepass"]
    
    Interp --> WAMR["WAMR Interpreter"]
    Interp --> Wasmi["Wasmi Interpreter"]
    
    AOTComp --> NativeExe["Native Executable"]
    AOTComp --> CacheArtifact["Cached Artifact"]
    
    Cranelift & LLVM & Singlepass --> Instance["Module Instance"]
    WAMR & Wasmi --> Instance
    CacheArtifact --> Instance
    
    Instance --> WasiExec["WASI Execution"]
    Instance --> RawExec["Raw Execution"]
    
    subgraph "Execution APIs"
        WasmerAPI["Wasmer API"]
        CAPI["C API"]
        SDKAPI["Language SDK APIs"]
    end
    
    WasiExec & RawExec --> "Execution APIs"
```

Key execution capabilities:
- **JIT compilation**: Dynamically compiles WebAssembly to native code at runtime
- **AOT compilation**: Compiles WebAssembly to native code ahead of time, enabling faster startup
- **Interpretation**: Executes WebAssembly without compilation for environments where JIT is restricted
- **Headless mode**: Executes pre-compiled WebAssembly modules without requiring a compiler at runtime
- **Cross-compilation**: Compiles WebAssembly targeting a different architecture or platform

Sources: [lib/api/src/lib.rs:86-103](), [README.md:27-33]()

## Module and Memory Management

Wasmer provides comprehensive facilities for managing WebAssembly modules, instances, and memory:

- **Module loading**: Load WebAssembly modules from `.wasm` binary files or `.wat` text format
- **Module validation**: Validate modules against the WebAssembly specification
- **Memory management**: Create, access, and manipulate WebAssembly linear memory
- **Instance lifecycle**: Create instances from modules and manage their lifecycle
- **Exports/Imports**: Interface with module exports and provide host-defined imports
- **Tables and Globals**: Support for WebAssembly tables and global variables

These capabilities provide fine-grained control over how WebAssembly modules are loaded, instantiated, and executed.

Sources: [lib/api/src/lib.rs:129-223](), [lib/types/src/value.rs:1-142]()

## WebAssembly Extensions

Wasmer extends basic WebAssembly functionality through several systems:

### WASI and WASIX Support

Wasmer provides comprehensive support for the WebAssembly System Interface (WASI) and its extended version, WASIX:

| Feature | Description |
|---------|-------------|
| File System | Virtual file system with controlled access to host files |
| Network | TCP/IP networking capabilities with permission controls |
| Environment Variables | Access to controlled environment variables |
| Clock/Time | Time-related system calls and functions |
| Random | Secure random number generation |
| Process Management | Process creation and management (WASIX) |
| Multi-threading | Thread creation and synchronization (WASIX) |

### Caching System

- Compiled modules can be cached to disk for faster loading
- Serialized module state can be stored and restored
- Cross-compilation artifacts can be saved for later execution

Sources: [README.md:31](), [lib/api/src/lib.rs:199-201](), [lib/api/src/lib.rs:236-238]()

## Language Integrations

One of Wasmer's key strengths is its ability to be embedded in applications written in different programming languages:

```mermaid
graph TD
    WasmerCore["Wasmer Core Runtime"]
    
    subgraph "Native APIs"
        Rust["Rust API"]
        C["C API"]
    end
    
    subgraph "Language SDKs"
        Python["Python SDK"]
        JavaScript["JavaScript SDK"]
        Go["Go SDK"]
        PHP["PHP SDK"]
        Ruby["Ruby SDK"]
        CSharp["C# SDK"]
        Java["Java SDK"]
        Others["Other Languages\n(D, OCaml, etc.)"]
    end
    
    WasmerCore --> Rust
    WasmerCore --> C
    C --> Python
    C --> JavaScript
    C --> Go
    C --> PHP
    C --> Ruby
    C --> CSharp
    C --> Java
    C --> Others
```

Each language integration allows developers to:
- Load and instantiate WebAssembly modules
- Pass values between the host language and WebAssembly
- Define host functions for WebAssembly to import
- Access WebAssembly memory from the host language
- Handle WebAssembly errors safely

This extensive language support makes Wasmer a versatile solution for adding WebAssembly capabilities to applications regardless of the implementation language.

Sources: [README.md:119-147](), [README.md:33]()

## Package System and Distribution

Wasmer includes a package system for distributing WebAssembly modules:

- **WEBC Containers**: Compact WebAssembly module containers with metadata
- **Dependency Management**: Handle dependencies between WebAssembly modules
- **Wasmer Registry**: Centralized repository for distributing packages
- **Local and Remote Packages**: Run packages from local files or remote URLs

The package system simplifies the distribution and execution of WebAssembly modules, making it easier to share and reuse WebAssembly code.

Sources: [README.md:94-110]()

## JavaScript Environment Support

Wasmer can be compiled to WebAssembly itself to run in a JavaScript environment:

- **Browser Integration**: Run Wasmer in a web browser using the `js` feature
- **Node.js Support**: Execute WebAssembly modules in Node.js environments
- **API Compatibility**: Same API as native Wasmer for consistent experience
- **Performance Optimization**: Uses the host JavaScript engine for WebAssembly execution

This capability allows Wasmer to be used in web applications, providing a consistent WebAssembly runtime across both server and client-side environments.

Sources: [lib/api/src/lib.rs:357-392](), [lib/api/Cargo.toml:159-161]()

## Cargo Features and Configuration

Wasmer can be customized through Cargo features to include or exclude specific capabilities:

| Feature Group | Features | Description |
|---------------|----------|-------------|
| Runtime Systems | `sys` | Native compilation and execution |
| | `js` | Browser/Node.js environment support |
| | `wamr` | WAMR interpreter support |
| | `wasmi` | Wasmi interpreter support |
| | `v8` | V8 engine support |
| Compilers | `cranelift` | Cranelift compiler backend |
| | `llvm` | LLVM compiler backend |
| | `singlepass` | Singlepass compiler backend |
| Format Support | `wat` | WebAssembly text format support |
| | `wasm-types-polyfill` | Type reflection for inner Wasm types |
| Optimizations | `compiler` | Enable compilation support |
| API Extensions | `wasmer-artifact-load` | Load serialized artifacts |
| | `wasmer-artifact-create` | Create serialized artifacts |

These features allow for fine-tuning Wasmer for specific use cases, from full-featured development environments to minimal runtime deployments.

Sources: [lib/api/Cargo.toml:117-180](), [lib/api/src/lib.rs:258-356]()

## Summary

Wasmer provides a comprehensive set of features and capabilities for working with WebAssembly:

1. **Security**: Sandboxed execution by default
2. **Performance**: Multiple compilation backends optimized for different scenarios
3. **Cross-platform**: Runs on all major platforms and architectures
4. **Flexibility**: Multiple execution models including JIT, AOT, and interpretation
5. **Extensibility**: WASI/WASIX support for system interface access
6. **Integration**: Embeddable in numerous programming languages
7. **Distribution**: Package system for sharing and running WebAssembly modules

These capabilities make Wasmer a versatile solution for running WebAssembly in a wide range of environments and use cases, from server-side applications to edge computing and IoT devices.

---

# Page: Supported Platforms and Systems

# Supported Platforms and Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cross-linux-aarch64/Dockerfile](.github/cross-linux-aarch64/Dockerfile)
- [.github/cross-linux-riscv64/Dockerfile](.github/cross-linux-riscv64/Dockerfile)
- [.github/cross-linux-riscv64/config.toml](.github/cross-linux-riscv64/config.toml)
- [.github/s3-cache-cleanup.py](.github/s3-cache-cleanup.py)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cache-bucket-cleanup.yaml](.github/workflows/cache-bucket-cleanup.yaml)
- [.github/workflows/check-public-api.yaml](.github/workflows/check-public-api.yaml)
- [.github/workflows/cloudcompiler.yaml](.github/workflows/cloudcompiler.yaml)
- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/wasmer-config.yaml](.github/workflows/wasmer-config.yaml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [tests/wasi-wast/wasi/tests/poll_oneoff.rs](tests/wasi-wast/wasi/tests/poll_oneoff.rs)

</details>



This page documents the platforms and system configurations where Wasmer can run, including supported operating systems, processor architectures, compiler backends, and platform-specific limitations. For information about runtime features and capabilities, see [Features and Capabilities](#1.1).

## Overview

Wasmer is designed to run WebAssembly modules across a wide range of environments, from desktop computers to servers, cloud environments, and edge devices. Platform support is determined by a compatibility matrix defined in [Makefile:9-34]() that combines three dimensions:

1. **Operating System** - Detected via `uname -s` and set as `IS_DARWIN`, `IS_LINUX`, `IS_FREEBSD`, or `IS_WINDOWS` variables
2. **Architecture** - Detected via `uname -m` and set as `IS_AMD64`, `IS_AARCH64`, `IS_RISCV64`, or `IS_LOONGARCH64` variables
3. **Compiler Backend** - Enabled via `ENABLE_CRANELIFT`, `ENABLE_LLVM`, `ENABLE_SINGLEPASS`, `ENABLE_V8`, `ENABLE_WAMR`, or `ENABLE_WASMI` variables

The build system automatically detects platform capabilities and enables appropriate backends through cargo feature flags assembled in the `compiler_features` variable [Makefile:342]().

Sources: [Makefile:9-34](), [Makefile:43-95](), [Makefile:104-272]()

## Supported Operating Systems

Wasmer detects the operating system at build time using shell commands and sets platform flags:

| Operating System | Makefile Variable | Detection Method | CI Job Name |
|------------------|-------------------|------------------|-------------|
| Linux (glibc) | `IS_LINUX=1` | `uname -s` == `Linux` | `build` (linux-x64, linux-arm64) |
| Linux (musl) | `IS_LINUX=1` | `uname -s` == `Linux` | `build` (linux-musl) |
| macOS (Darwin) | `IS_DARWIN=1` | `uname -s` == `Darwin` | `build` (macos-x64, macos-arm64) |
| Windows (MSVC) | `IS_WINDOWS=1` | `%OS%` == `Windows_NT` | `build` (windows-x64) |
| Windows (GNU) | Cross-compile | Target: `x86_64-pc-windows-gnu` | `windows_gnu` |
| FreeBSD | `IS_FREEBSD=1` | `uname -s` == `FreeBSD` | Not in CI |
| RISC-V Linux | `IS_LINUX=1` | Docker: `wasmer/riscv64` | `linux_riscv64` |

The libc variant is detected using `ldd 2>&1 | grep -o musl` [Makefile:94]().

Sources: [Makefile:43-95](), [.github/workflows/build.yml:42-112](), [.github/workflows/test.yaml:546-603]()

## Supported Architectures

Architecture detection uses `uname -m` and sets corresponding variables [Makefile:76-91]():

| Architecture | Makefile Variable | `uname -m` Values | Cargo Target |
|--------------|-------------------|-------------------|--------------|
| x86_64 (AMD64) | `IS_AMD64=1` | `x86_64`, `amd64` | `x86_64-unknown-linux-gnu`, `x86_64-apple-darwin`, `x86_64-pc-windows-msvc` |
| AArch64 (ARM64) | `IS_AARCH64=1` | `aarch64`, `arm64` | `aarch64-unknown-linux-gnu`, `aarch64-apple-darwin` |
| RISCV64 | `IS_RISCV64=1` | `riscv64` | `riscv64gc-unknown-linux-gnu` |
| LOONGARCH64 | `IS_LOONGARCH64=1` | `loongarch64` | `loongarch64-unknown-linux-gnu` |

**RISC-V Requirements**: The RISC-V target requires the RV64GC extension set (RV64 base with G=IMAFD + C compressed) [Makefile:33](), built using a custom Docker image [.github/cross-linux-riscv64/Dockerfile]().

**Architecture-Specific Flags**:
- RISC-V: `CFLAGS_riscv64gc_unknown_linux_gnu="-march=rv64gc -mabi=lp64d"` [.github/cross-linux-riscv64/Dockerfile:58]()
- AArch64: Uses `qemu-riscv64` runner when cross-compiling [.github/cross-linux-riscv64/config.toml:3]()

Sources: [Makefile:76-91](), [.github/cross-linux-riscv64/Dockerfile:1-77](), [.github/cross-linux-riscv64/config.toml:1-4]()

## Compiler Backends

Wasmer's build system conditionally enables compiler backends based on platform capabilities. Each backend is controlled by `ENABLE_<BACKEND>` variables [Makefile:112-120]() and compiled into the `compilers` list [Makefile:122]().

### Cranelift Compiler

**Cargo Feature**: `cranelift`  
**Makefile Variable**: `ENABLE_CRANELIFT`  
**Default**: Enabled on all platforms except LOONGARCH64

Cranelift Detection and Platform Support [Makefile:128-144]():

```mermaid
flowchart TD
    CraneliftCheck["ENABLE_CRANELIFT check"]
    CraneliftCheck -->|"!= 0"| Disabled["Cranelift disabled"]
    CraneliftCheck -->|"== 1"| ForceEnable["Force enable\nUser override"]
    CraneliftCheck -->|"unset"| AutoDetect["Auto-detect\nAll platforms"]
    
    AutoDetect --> AddToCompilers["compilers += cranelift"]
    ForceEnable --> AddToCompilers
    AddToCompilers --> UniversalEngine["compilers_engines +=\ncranelift-universal"]
```

**Supported Platforms**: Works on all platform/architecture combinations except `*/loongarch64` [Makefile:21]().

Sources: [Makefile:21-22](), [Makefile:128-144](), [Makefile:287-292]()

### LLVM Compiler

**Cargo Feature**: `llvm`  
**Makefile Variable**: `ENABLE_LLVM`  
**LLVM Version**: Requires LLVM 21 via `llvm-config-21` or `llvm-config` [Makefile:158-172]()

LLVM Detection Logic [Makefile:150-187]():

```mermaid
flowchart TD
    LLVMCheck["ENABLE_LLVM check"]
    LLVMCheck -->|"== 0"| Disabled["LLVM disabled\nLLVM_VERSION unset"]
    LLVMCheck -->|"== 1 or true"| ForceEnable["Force enable\nllvm-config --version"]
    LLVMCheck -->|"unset"| AutoDetect["Auto-detect"]
    
    AutoDetect --> FindLLVM21["which llvm-config-21"]
    FindLLVM21 -->|"found"| SetPrefix21["LLVM_SYS_211_PREFIX =\nllvm-config-21 --prefix"]
    FindLLVM21 -->|"not found"| FindLLVM["which llvm-config"]
    FindLLVM -->|"found"| CheckVersion["Check version\ncontains '21'"]
    CheckVersion -->|"matches"| SetPrefix["LLVM_SYS_211_PREFIX =\nllvm-config --prefix"]
    SetPrefix21 --> AddCompiler["compilers += llvm"]
    SetPrefix --> AddCompiler
    ForceEnable --> AddCompiler
```

**Supported Platforms** [Makefile:23-25]():
- Linux/Darwin/Windows: `x86_64/amd64`
- Linux: `aarch64`, `riscv64`, `loongarch64`
- Not supported: Darwin/`aarch64`, Windows/`aarch64`

The LLVM engine is added to `compilers_engines` as `llvm-universal` only on supported platforms [Makefile:298-310]().

Sources: [Makefile:150-187](), [Makefile:298-310](), [.github/workflows/test.yaml:71-77]()

### Singlepass Compiler

**Cargo Feature**: `singlepass`  
**Makefile Variable**: `ENABLE_SINGLEPASS`  
**Default**: Auto-detected based on platform

Singlepass Detection Logic [Makefile:193-213]():

```mermaid
flowchart TD
    SinglepassCheck["ENABLE_SINGLEPASS check"]
    SinglepassCheck -->|"== 0"| Disabled["Singlepass disabled"]
    SinglepassCheck -->|"== 1"| ForceEnable["compilers += singlepass"]
    SinglepassCheck -->|"unset"| AutoDetect["Auto-detect"]
    
    AutoDetect --> CheckOS["Check OS:\nIS_DARWIN | IS_LINUX |\nIS_FREEBSD | IS_WINDOWS"]
    CheckOS -->|"true"| CheckArch["Check Architecture"]
    CheckOS -->|"false"| Disabled
    
    CheckArch --> AMD64["IS_AMD64 == 1"]
    CheckArch --> ARM64["IS_AARCH64 == 1"]
    
    AMD64 --> AddCompiler["compilers += singlepass"]
    ARM64 --> CheckNotWindows["IS_WINDOWS != 1"]
    CheckNotWindows -->|"true"| AddCompiler
    CheckNotWindows -->|"false"| Disabled
    
    ForceEnable --> AddEngine["compilers_engines +=\nsinglepass-universal"]
    AddCompiler --> AddEngine
```

**Platform Support** [Makefile:27-29]():
- Supported: Linux/Darwin/Windows `x86_64/amd64`
- Supported: Linux/Darwin `aarch64`
- Not supported: Windows `aarch64` (untested), `*/riscv64`, `*/loongarch64`

Sources: [Makefile:193-213](), [Makefile:316-325]()

### Interpreters and Other Backends

Wasmer supports interpreter-based backends controlled by `ENABLE_<BACKEND>` variables that don't require JIT compilation:

| Backend | Cargo Feature | Makefile Variable | Build Target | Platforms |
|---------|---------------|-------------------|--------------|-----------|
| V8 | `v8` | `ENABLE_V8` | `build-wasmer-v8` | Linux, macOS (x86_64, ARM64) |
| WAMR | `wamr` | `ENABLE_WAMR` | `build-wasmer-wamr` | Linux, macOS, Windows (x86_64); Linux (ARM64) |
| Wasmi | `wasmi` | `ENABLE_WASMI` | `build-wasmer-wasmi` | All platforms |
| JSC | `jsc` | N/A | `build-wasmer-jsc` | macOS only (x86_64, ARM64) |

**V8 Backend** [Makefile:216-230]():
- Enabled via `ENABLE_V8=1` or `ENABLE_V8=true`
- Added to `build_compilers` (not `compilers` for testing)
- Requires external V8 library linkage
- CI job: `test_interpreter_api` with `build-what.key: v8` [.github/workflows/test.yaml:330-332]()

**WAMR Backend** [Makefile:233-247]():
- WebAssembly Micro Runtime interpreter
- Enabled via `ENABLE_WAMR=1` or `ENABLE_WAMR=true`
- CI job: `test_interpreter_api` with `build-what.key: wamr` [.github/workflows/test.yaml:322-325]()
- Build command: `make build-wasmer-wamr` [Makefile:458-459]()

**Wasmi Backend** [Makefile:250-264]():
- Pure Rust WebAssembly interpreter
- Most portable backend - works on all platforms
- CI job: `test_interpreter_api` with `build-what.key: wasmi` [.github/workflows/test.yaml:326-329]()

**JSC Backend** [Makefile:464-465](), [.github/workflows/build.yml:368-436]():
- JavaScriptCore engine integration (Apple platforms)
- Build jobs: `darwin_aarch64_jsc`, `darwin_x86_64_jsc`
- Build target: `aarch64-apple-darwin` and `x86_64-apple-darwin`

Sources: [Makefile:216-264](), [Makefile:455-465](), [.github/workflows/test.yaml:313-407](), [.github/workflows/build.yml:368-436]()

## Platform Support Matrix

The build system assembles `compilers_engines` based on detected platform capabilities [Makefile:284-328]():

**Compiler-Engine Combinations**:

```mermaid
flowchart TD
    subgraph EnabledBackends["Enabled Backends\n(from compiler detection)"]
        ENABLE_CRANELIFT["ENABLE_CRANELIFT=1"]
        ENABLE_LLVM["ENABLE_LLVM=1"]
        ENABLE_SINGLEPASS["ENABLE_SINGLEPASS=1"]
    end
    
    subgraph PlatformChecks["Platform Checks\n(Makefile variables)"]
        IS_WINDOWS["IS_WINDOWS"]
        IS_DARWIN["IS_DARWIN"]
        IS_LINUX["IS_LINUX"]
        IS_FREEBSD["IS_FREEBSD"]
        IS_AMD64["IS_AMD64"]
        IS_AARCH64["IS_AARCH64"]
        IS_RISCV64["IS_RISCV64"]
        IS_LOONGARCH64["IS_LOONGARCH64"]
    end
    
    subgraph CompilersEngines["compilers_engines variable"]
        CraneliftUniversal["cranelift-universal"]
        LLVMUniversal["llvm-universal"]
        SinglepassUniversal["singlepass-universal"]
    end
    
    ENABLE_CRANELIFT --> CraneliftUniversal
    
    ENABLE_LLVM --> LLVMPlatformCheck["Platform check:\nWindows | Darwin |\nLinux | FreeBSD"]
    LLVMPlatformCheck --> LLVMArchCheck["Arch check:\nAMD64 | AARCH64 |\nRISCV64 | LOONGARCH64"]
    LLVMArchCheck --> LLVMUniversal
    
    ENABLE_SINGLEPASS --> SinglepassPlatformCheck["Platform check:\nWindows | Darwin |\nLinux | FreeBSD"]
    SinglepassPlatformCheck --> SinglepassArchCheck["Arch check:\nAMD64 or\nAARCH64 (non-Windows)"]
    SinglepassArchCheck --> SinglepassUniversal
```

**C-API Backend Filtering** [Makefile:344-355]():
- `capi_compilers_engines` excludes `llvm-universal` (LLVM not statically linked)
- `capi_compilers_engines` excludes `singlepass-universal` (no multivalue support)
- Variable: `capi_compiler_features` built from filtered `compilers` list

**Feature Flag Assembly**:
- API/CLI: `--features $(subst $(space),$(comma),$(compilers)),wasmer-artifact-create,static-artifact-create,wasmer-artifact-load,static-artifact-load` [Makefile:342]()
- C-API: `--features $(subst $(space),$(comma),$(filter-out llvm,$(compilers))),wasmer-artifact-create,...` [Makefile:349]()

Sources: [Makefile:284-355](), [Makefile:337-355]()

## Detailed Compatibility Table

This table provides a detailed view of compatibility across different dimensions:

| Compiler | OS | Architecture | Status |
|----------|---|--------------|--------|
| Cranelift | Linux | x86_64 | ✅ Fully supported |
| Cranelift | Linux | AArch64 | ✅ Fully supported |
| Cranelift | Linux | RISCV64 | ✅ Supported |
| Cranelift | Linux | LOONGARCH64 | ❌ Not supported |
| Cranelift | macOS | x86_64 | ✅ Fully supported |
| Cranelift | macOS | AArch64 | ✅ Fully supported |
| Cranelift | Windows | x86_64 | ✅ Fully supported |
| Cranelift | FreeBSD | x86_64 | ✅ Supported |
| LLVM | Linux | x86_64 | ✅ Fully supported |
| LLVM | Linux | AArch64 | ✅ Fully supported |
| LLVM | Linux | RISCV64 | ✅ Supported |
| LLVM | Linux | LOONGARCH64 | ✅ Supported |
| LLVM | macOS | x86_64 | ✅ Fully supported |
| LLVM | macOS | AArch64 | ❌ Not supported |
| LLVM | Windows | x86_64 | ✅ Supported |
| Singlepass | Linux | x86_64 | ✅ Fully supported |
| Singlepass | Linux | AArch64 | ✅ Supported |
| Singlepass | Linux | RISCV64 | ❌ Not supported |
| Singlepass | Linux | LOONGARCH64 | ❌ Not supported |
| Singlepass | macOS | x86_64 | ✅ Fully supported |
| Singlepass | macOS | AArch64 | ✅ Supported |
| Singlepass | Windows | x86_64 | ✅ Supported |
| Singlepass | Windows | AArch64 | ❌ Not tested |
| V8 | Linux | x86_64 | ✅ Supported |
| V8 | Linux | AArch64 | ✅ Supported |
| V8 | macOS | x86_64 | ✅ Supported |
| V8 | macOS | AArch64 | ✅ Supported |
| V8 | Windows | x86_64 | ❌ Not supported |
| WAMR | Linux | x86_64 | ✅ Supported |
| WAMR | Linux | AArch64 | ✅ Supported |
| WAMR | macOS | x86_64 | ✅ Supported |
| WAMR | macOS | AArch64 | ✅ Supported |
| WAMR | Windows | x86_64 | ❌ Not supported |
| Wasmi | All OS | All supported architectures | ✅ Supported |

Sources: [Makefile:19-33](), [.github/workflows/build.yml:66-102]()

## CI Testing Coverage

Wasmer uses GitHub Actions workflows for continuous integration with platform-specific runners and Docker containers.

### Test Workflow Jobs [.github/workflows/test.yaml]()

| Job Name | Runner | Matrix `metadata.build` | Architectures | Backends Tested |
|----------|--------|-------------------------|---------------|-----------------|
| `build` | `ubuntu-22.04` | `linux-x64` | `x86_64-unknown-linux-gnu` | Cranelift, LLVM, Singlepass |
| `build` | `ubuntu-22.04-arm` | `linux-arm64` | `aarch64-unknown-linux-gnu` | Cranelift, LLVM, Singlepass |
| `build` | `macos-15-intel` | `macos-x64` | `x86_64-apple-darwin` | Cranelift, LLVM, Singlepass |
| `build` | `depot-macos-14` | `macos-arm` | `aarch64-apple-darwin` | Cranelift, LLVM, Singlepass |
| `build` | `windows-2022` | `windows-x64` | `x86_64-pc-windows-msvc` | Cranelift, Singlepass |
| `build` | `ubuntu-22.04` | `windows-gnu` | `x86_64-pc-windows-gnu` | Cranelift, Singlepass (no LLVM) |
| `build` | `ubuntu-22.04` (container: `alpine:edge`) | `linux-musl` | `x86_64-unknown-linux-musl` | Cranelift |
| `build_linux_riscv64` | `ubuntu-22.04` (Docker: `wasmer/riscv64`) | N/A | `riscv64gc-unknown-linux-gnu` | Cranelift (LLVM disabled) |
| `test_interpreter_api` | Various | `linux-x64`, `macos-arm` | Per matrix | V8, WAMR, Wasmi |

**Test Stages** [Makefile:629-653]():
- Stage 0: `test-stage-0-wast` - Compiler validation with WAST tests
- Stage 1: `test-stage-1-test-all` - Package tests with nextest
- Stage 2-3: Compiler-specific no-std tests
- Stage 4: `test-stage-4-wasmer-cli` - CLI and virtual-fs tests
- Stage 5-6: Example tests
- Stage 7: `test-stage-7-capi-integration-tests` - C-API integration

**Build Workflow Jobs** [.github/workflows/build.yml:41-112]():
- Matrix includes same platforms as test workflow
- Additional jobs: `windows_gnu`, `darwin_aarch64_jsc`, `darwin_x86_64_jsc`, `linux_riscv64`
- Conditional: `if: github.event_name != 'pull_request' || startsWith(github.head_ref, 'release-')`

**RISC-V Specific Setup** [.github/cross-linux-riscv64/Dockerfile:1-77]():
- Custom Docker image: `wasmer/riscv64`
- Cross-compilation toolchain: `gcc-riscv64-linux-gnu`
- QEMU runner: `qemu-riscv64 -L /usr/riscv64-linux-gnu/`
- OpenSSL cross-compiled for RISC-V

Sources: [.github/workflows/test.yaml:509-780](), [.github/workflows/build.yml:41-112](), [Makefile:629-653](), [.github/cross-linux-riscv64/Dockerfile:1-77]()

## Feature Compatibility Across Platforms

Some WebAssembly features have different levels of support depending on the backend:

| Feature | Cranelift | LLVM | Singlepass | V8 | WAMR | Wasmi |
|---------|-----------|------|------------|----|----|-------|
| Reference Types | ✅ | ✅ | ✅ | ✅ | ⚠️ Limited | ❌ |
| Function References | ✅ | ✅ | ✅ | ✅ | ⚠️ Limited | ❌ |
| Multi-value | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Bulk Memory | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| SIMD | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Threads/Atomics | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ |
| Memory64 | ⚠️ | ⚠️ | ❌ | ❌ | ❌ | ❌ |
| Multiple Memories | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Direct Mem Grow | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |

Sources: [lib/api/tests/externals.rs:31-37](), [lib/api/tests/memory.rs:10-13](), [lib/api/tests/externals.rs:86-88]()

## System Requirements

Wasmer has the following system requirements:

1. **Minimum Rust version**: 1.81 (specified in rust-toolchain)
2. **Disk space**: Varies by platform and enabled backends (70MB-250MB)
3. **Memory**: Minimal for the runtime itself, depends on wasm modules
4. **Processor features**:
   - x86_64: No special requirements
   - AArch64: No special requirements 
   - RISCV64: Requires RV64GC extensions

Sources: [rust-toolchain:1](), [.github/workflows/test.yaml:27](), [.github/workflows/build.yml:6]()

## Cross-Compilation Support

Wasmer supports cross-compilation using Docker containers, custom toolchains, and cargo target specifications.

### Cross-Compilation Targets and Methods

**RISC-V Cross-Compilation** [.github/workflows/build.yml:438-506]():

Job: `linux_riscv64`
```bash
CARGO_BINARY: docker run -v /var/run/docker.sock:/var/run/docker.sock \
  -v ${GITHUB_WORKSPACE}:/project -w /project wasmer/riscv64:latest cargo
CARGO_TARGET: riscv64gc-unknown-linux-gnu
ENABLE_LLVM: 0
```

Docker Image Setup [.github/cross-linux-riscv64/Dockerfile:1-77]():
- Base: `debian:stable`
- Rust toolchain: `1.91`
- Cross compiler: `gcc-riscv64-linux-gnu`, `g++-riscv64-linux-gnu`
- Linker: `CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER="riscv64-linux-gnu-gcc"`
- OpenSSL: Custom build in `/openssl_riscv64/` with environment variables:
  - `RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_INCLUDE_DIR=/openssl_riscv64/include`
  - `RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_LIB_DIR=/openssl_riscv64/lib`
- Cargo config: [.github/cross-linux-riscv64/config.toml:1-4]()

**Windows GNU Cross-Compilation** [.github/workflows/build.yml:295-366]():

Job: `windows_gnu`
- Host: `ubuntu-latest`
- Target: `x86_64-pc-windows-gnu`
- Linker: `mingw-w64`
- Windows SDK: Extracted using `xwin` tool to `/tmp/winsdk/`
- Required libraries: `WS2_32.lib`, `KERNEL32.lib`, `BCRYPT.lib`, `ADVAPI32.lib`, `USERENV.lib`

**JSC (JavaScriptCore) Cross-Compilation** [.github/workflows/build.yml:368-436]():

Jobs: `darwin_aarch64_jsc`, `darwin_x86_64_jsc`
- Targets: `aarch64-apple-darwin`, `x86_64-apple-darwin`
- Build command: `make build-capi-jsc`
- Features: `--no-default-features --features wat,jsc-default,wasi`

**iOS Cross-Compilation** [Makefile:618-620]():

Target: `build-capi-headless-ios`
```bash
CARGO_TARGET_DIR=target/$(CARGO_TARGET)/headless RUSTFLAGS="${RUSTFLAGS} -C panic=abort" \
  cargo lipo --manifest-path lib/c-api/Cargo.toml --release \
  --no-default-features --features compiler-headless,wasi,webc_runner
```

### Cargo Target Configuration

When cross-compiling, the build system creates `.cargo/config.toml` [.github/workflows/test.yaml:718-723]():

```toml
[build]
target = "${{ matrix.metadata.target }}"
```

This automatically applies to all cargo commands via the `CARGO_TARGET` environment variable or explicit `--target` flags.

Sources: [.github/cross-linux-riscv64/Dockerfile:1-77](), [.github/cross-linux-riscv64/config.toml:1-4](), [.github/workflows/build.yml:295-506](), [Makefile:618-620]()

## WASI and WASIX Support

WASI and WASIX support is tested via dedicated CI workflow jobs that compile and run WASI test suites.

### WASI Test Jobs

**`test_wasi_fyi` Job** [.github/workflows/test.yaml:154-198]():
- Runner: `ubuntu-22.04`
- Rust target: `wasm32-wasip1`
- Test command: `make test-wasi-fyi`
- Test location: `tests/wasi-fyi/test.sh`
- LLVM version: 21 (via custom builds)

**`test_wasix` Job** [.github/workflows/test.yaml:205-270]():
- Runner: `ubuntu-22.04`
- Dependencies:
  - `wasixcc` v0.4.2 (WebAssembly C compiler)
  - WASIX sysroot: `v2026-02-16.1`
  - Packages: `wasix-libc`, `libcxx`, `compiler-rt`, `libffi`
- Build environment:
  ```bash
  WASI_SDK=~/wasi-sdk \
  WASIX_SYSROOT=$(pwd)/sysroot/wasix-sysroot/sysroot \
  make test-wasix
  ```
- Test location: `tests/wasix/test.sh`

**WASI Integration Tests** [.github/workflows/test.yaml:756-767]():
- Job: `test-integration-cli-ci`
- Target: `wasm32-wasip1` (via `rustup target add wasm32-wasip1`)
- Command: `cargo nextest run --features webc_runner -p wasmer-integration-tests-cli`

### Platform-Specific WASI Support

| Platform | WASI Support | WASIX Support | Test Coverage |
|----------|--------------|---------------|---------------|
| Linux x86_64 | Full | Full | `test_wasi_fyi`, `test_wasix`, integration tests |
| Linux ARM64 | Full | Full | Integration tests in build matrix |
| macOS x86_64 | Full | Full | Integration tests in build matrix |
| macOS ARM64 | Full | Full | Integration tests in build matrix |
| Windows x86_64 | Full | Partial | Integration tests (filesystem limitations) |
| Linux RISC-V64 | Full | Limited | Build-only testing |
| Linux MUSL | Full | Full | Basic testing |

**WASI Polyfill for JavaScript** [Makefile:467-468]():
- Target: `wasm32-unknown-unknown`
- Features: `--no-default-features --features "js, js-default, wasm-types-polyfill, enable-serde"`
- Build command: `make build-wasmer-api-js`

Sources: [.github/workflows/test.yaml:154-270](), [.github/workflows/test.yaml:756-767](), [Makefile:467-468](), [tests/wasi-wast/wasi/tests/poll_oneoff.rs:1-219]()

## Full-System Diagram

This diagram shows how the platform and backend components fit into the overall Wasmer system architecture:

```mermaid
graph TD
    subgraph "Host Systems"
        Linux["Linux\n- x86_64\n- AArch64\n- RISCV64\n- LOONGARCH64"]
        macOS["macOS/Darwin\n- x86_64\n- AArch64"]
        Windows["Windows\n- x86_64 MSVC\n- x86_64 GNU"]
        FreeBSD["FreeBSD\n- x86_64"]
    end

    subgraph "Wasmer Runtime"
        Compilers["Compiler Backends"]
        Engines["Execution Engines"]
        WASI["WASI/WASIX Runtime"]
        VM["VM Core"]
    end

    subgraph "Compiler Backends"
        Cranelift["Cranelift"]
        LLVM["LLVM"]
        Singlepass["Singlepass"]
    end

    subgraph "Interpreters"
        V8["V8 Engine"]
        WAMR["WAMR"]
        Wasmi["Wasmi"]
        JSC["JavaScriptCore"]
    end

    subgraph "Target Environments"
        Native["Native Apps"]
        CloudEdge["Cloud/Edge"]
        Embedded["Embedded Devices"]
    end

    Host Systems --> Wasmer Runtime
    Compilers --> Cranelift & LLVM & Singlepass
    Engines --> Compilers
    Engines --> Interpreters
    Interpreters --> V8 & WAMR & Wasmi & JSC
    Wasmer Runtime --> Target Environments
    VM --> Engines
    WASI --> VM
```

Sources: [Makefile:1-40](), [README.md:24-33]()

---

# Page: Workspace and Package Structure

# Workspace and Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



This document describes the organization of the Wasmer repository's Cargo workspace, including the 70+ crates that comprise the codebase, their interdependencies, versioning strategy, and the modular architecture that enables flexible compilation and deployment scenarios. For information about the build system and compilation process, see [Build System and Distribution](#7). For details on specific subsystems like compilers or WASI, see their respective sections ([Compiler Backends](#3), [WASI and WASIX](#4)).

## Workspace Overview

The Wasmer repository is organized as a single Cargo workspace defined in [Cargo.toml:37-75](), which declares 31 workspace members spanning core libraries, testing infrastructure, and examples.

### Workspace Configuration

The workspace uses a unified version scheme and shared metadata:

| Metadata Field | Value | Location |
|---|---|---|
| Version | `7.1.0-alpha.1` | [Cargo.toml:84]() |
| Rust Edition | `2024` | [Cargo.toml:79]() |
| Minimum Rust Version | `1.91` | [Cargo.toml:83]() |
| License | `MIT` | [Cargo.toml:81]() |

The workspace root package `wasmer-workspace` [Cargo.toml:1-13]() serves as an aggregation point for testing and benchmarking, allowing the entire workspace to be built and tested as a unit.

**Sources:** [Cargo.toml:1-84]()

## Crate Organization by Layer

The workspace crates are organized into logical layers that mirror the architectural diagram from the system overview. The following diagram shows the directory structure and key crates:

```mermaid
graph TB
    subgraph root["Root Directory"]
        subgraph lib["lib/"]
            api["api/<br/>wasmer<br/>Core API"]
            vm["vm/<br/>wasmer-vm<br/>VM Runtime"]
            types["types/<br/>wasmer-types<br/>Common Types"]
            compiler["compiler/<br/>wasmer-compiler<br/>Compiler Abstraction"]
            
            subgraph compilers["Compiler Backends"]
                cranelift["compiler-cranelift/<br/>wasmer-compiler-cranelift"]
                llvm["compiler-llvm/<br/>wasmer-compiler-llvm"]
                singlepass["compiler-singlepass/<br/>wasmer-compiler-singlepass"]
            end
            
            subgraph wasi_layer["WASI Layer"]
                wasix["wasix/<br/>wasmer-wasix<br/>WASI/WASIX Runtime"]
                wasi_types["wasi-types/<br/>wasmer-wasix-types"]
                journal["journal/<br/>wasmer-journal"]
            end
            
            subgraph virtual["Virtual Subsystems"]
                vfs["virtual-fs/<br/>virtual-fs"]
                vnet["virtual-net/<br/>virtual-net"]
                vio["virtual-io/<br/>virtual-mio"]
            end
            
            subgraph user_facing["User-Facing"]
                cli["cli/<br/>wasmer-cli"]
                capi["c-api/<br/>wasmer-c-api"]
                sdk["sdk/<br/>wasmer-sdk"]
            end
            
            subgraph support["Supporting"]
                config["config/<br/>wasmer-config"]
                cache["cache/<br/>wasmer-cache"]
                package["package/<br/>wasmer-package"]
                middlewares["middlewares/<br/>wasmer-middlewares"]
            end
        end
        
        subgraph tests["tests/"]
            wast["lib/wast/<br/>wasmer-wast"]
            int_cli["integration/cli/"]
            argus["wasmer-argus/"]
        end
        
        fuzz["fuzz/"]
    end
    
    api --> types
    api --> vm
    compiler --> types
    cranelift --> compiler
    llvm --> compiler
    singlepass --> compiler
    
    cli --> api
    cli --> wasix
    capi --> api
    capi --> wasix
    
    wasix --> api
    wasix --> wasi_types
    wasix --> journal
    wasix --> vfs
    wasix --> vnet
    wasix --> vio
    
    vfs --> vio
    vnet --> vio
```

**Sources:** [Cargo.toml:38-73]()

### Core API Layer

The foundational crates that define the WebAssembly runtime interface:

| Crate | Path | Description | Key Dependencies |
|---|---|---|---|
| `wasmer` | `lib/api` | Primary Rust API for module loading, instantiation | `wasmer-vm`, `wasmer-types`, `wasmer-compiler` |
| `wasmer-vm` | `lib/vm` | Low-level VM runtime, memory management, traps | `wasmer-types` |
| `wasmer-types` | `lib/types` | Core type definitions shared across all crates | None |
| `wasmer-compiler` | `lib/compiler` | Compiler abstraction layer | `wasmer-types` |
| `wasmer-derive` | `lib/derive` | Procedural macros for derive implementations | - |

**Sources:** [Cargo.toml:38-73](), [lib/api path reference], [lib/vm path reference], [lib/types path reference]

### Compiler Backend Layer

Each compiler backend is implemented as a separate crate that implements the `wasmer-compiler` interface:

| Crate | Path | Features | Architectures |
|---|---|---|---|
| `wasmer-compiler-cranelift` | `lib/compiler-cranelift` | Default JIT, balanced performance | x86_64, ARM64, RISC-V |
| `wasmer-compiler-llvm` | `lib/compiler-llvm` | Optimized JIT/AOT | All LLVM targets |
| `wasmer-compiler-singlepass` | `lib/compiler-singlepass` | Fast compilation | x86_64, ARM64 |

All three compilers depend on `wasmer-compiler` [lib/compiler-cranelift/Cargo.toml](), [lib/compiler-llvm/Cargo.toml](), [lib/compiler-singlepass/Cargo.toml]() and implement its traits to provide pluggable compilation.

**Sources:** [Cargo.toml:48-50](), compiler crate Cargo.toml files

### WASI and Virtual Subsystem Layer

The WASI implementation is split across multiple crates for modularity:

```mermaid
graph LR
    subgraph wasi_crates["WASI Crates"]
        wasmer_wasix["wasmer-wasix<br/>0.701.0-alpha.1"]
        wasmer_wasix_types["wasmer-wasix-types<br/>0.701.0-alpha.1"]
        wasmer_journal["wasmer-journal<br/>0.701.0-alpha.1"]
    end
    
    subgraph virtual_crates["Virtual Subsystem Crates"]
        virtual_fs["virtual-fs<br/>0.701.0-alpha.1"]
        virtual_net["virtual-net<br/>0.701.0-alpha.1"]
        virtual_mio["virtual-mio<br/>0.701.0-alpha.1"]
    end
    
    wasmer_wasix --> wasmer_wasix_types
    wasmer_wasix --> wasmer_journal
    wasmer_wasix --> virtual_fs
    wasmer_wasix --> virtual_net
    wasmer_wasix --> virtual_mio
    
    virtual_fs --> virtual_mio
    virtual_net --> virtual_mio
```

**Key version note:** WASI-related crates use version `0.701.0-alpha.1` while core Wasmer crates use `7.1.0-alpha.1` [Cargo.toml:84](), [lib/wasix/Cargo.toml:3]().

**Sources:** [lib/wasix/Cargo.toml:1-13](), [lib/wasi-types/Cargo.toml:1-13](), [lib/virtual-fs/Cargo.toml:1-11](), [lib/virtual-net/Cargo.toml:1-11]()

### User-Facing Interface Layer

These crates provide the primary interfaces for Wasmer users:

| Crate | Binary | Description | Version |
|---|---|---|---|
| `wasmer-cli` | `wasmer` | Command-line interface | 7.1.0-alpha.1 |
| `wasmer-cli` | `wasmer-headless` | Headless execution binary | 7.1.0-alpha.1 |
| `wasmer-c-api` | `libwasmer.{so,dylib,dll}` | C API library | 7.1.0-alpha.1 |
| `wasmer-sdk` | - | High-level SDK wrapper | 7.1.0-alpha.1 |

The CLI crate defines two binary targets [lib/cli/Cargo.toml:16-27]():
- `wasmer` - Full-featured binary requiring backend features
- `wasmer-headless` - Minimal binary for pre-compiled artifacts

The C API crate uses a special configuration where the library name is `wasmer` [lib/c-api/Cargo.toml:20]() (not `wasmer-c-api`) to generate platform-specific library names correctly, while the Rust package name remains `wasmer-c-api` to avoid conflicts.

**Sources:** [lib/cli/Cargo.toml:1-27](), [lib/c-api/Cargo.toml:1-22](), [lib/sdk path reference]

### Supporting Infrastructure Layer

Additional crates provide shared functionality:

| Crate | Purpose | Used By |
|---|---|---|
| `wasmer-config` | Configuration management | CLI, WASIX |
| `wasmer-cache` | Module caching | CLI |
| `wasmer-package` | Package format handling | CLI, WASIX, virtual-fs |
| `wasmer-middlewares` | Compiler middlewares (metering, etc.) | CLI, C API |
| `wasmer-backend-api` | Backend abstraction for Edge | CLI, SDK |
| `wasmer-sys-utils` | System utilities | - |
| `wai-bindgen-wasmer` | WAI bindings generator | - |

**Sources:** [Cargo.toml:38-73]()

### Testing Infrastructure

The workspace includes specialized crates for testing:

| Crate | Path | Purpose |
|---|---|---|
| `wasmer-wast` | `tests/lib/wast` | WebAssembly spec test runner |
| `compiler-test-derive` | `tests/lib/compiler-test-derive` | Procedural macros for compiler tests |
| `test-generator` | `tests/lib/test-generator` | Build-time test generation |
| `wasmer-argus` | `tests/wasmer-argus` | Test result reporting |
| `wasmer-c-api-test-runner` | `lib/c-api/tests/wasmer-c-api-test-runner` | C API test harness |

**Sources:** [Cargo.toml:67-72](), [tests/lib/wast/Cargo.toml:1-11]()

## Workspace Dependency Management

The workspace uses centralized dependency management through `[workspace.dependencies]` [Cargo.toml:86-326](). This allows all crates to reference the same versions:

```toml
# Example workspace dependency definition
[workspace.dependencies]
wasmer-package = { version = "0.701.0-alpha.1", path = "lib/package" }
wasmer-config = { path = "./lib/config" }
tokio = { version = "1.39.0", default-features = false }
```

Crates then reference these with `dependency.workspace = true`:

```toml
# Example from lib/cli/Cargo.toml
[dependencies]
tokio = { workspace = true, features = ["macros", "rt-multi-thread"] }
```

### Internal Crate Dependencies

The following table shows major internal dependencies:

| Consuming Crate | Depends On (Internal) | Version Constraint |
|---|---|---|
| `wasmer` | `wasmer-vm`, `wasmer-types`, `wasmer-compiler` | `=7.1.0-alpha.1` |
| `wasmer-cli` | `wasmer`, `wasmer-wasix`, `wasmer-compiler-*` | `=7.1.0-alpha.1` |
| `wasmer-c-api` | `wasmer`, `wasmer-compiler`, `wasmer-wasix` | `=7.1.0-alpha.1` |
| `wasmer-wasix` | `wasmer`, `wasmer-types`, `virtual-*`, `wasmer-journal` | Mixed versions |

Note the use of exact version constraints (`=7.1.0-alpha.1`) for core crates to ensure tight coupling during pre-release development [Cargo.toml:15](), [lib/cli/Cargo.toml:115]().

**Sources:** [Cargo.toml:86-326](), [lib/cli/Cargo.toml:112-148](), [lib/c-api/Cargo.toml:24-33]()

### External Dependency Categories

The workspace manages 200+ external dependencies. Key categories include:

| Category | Examples | Workspace Version |
|---|---|---|
| Cranelift ecosystem | `cranelift-codegen`, `cranelift-frontend` | `0.129.1` |
| Async runtime | `tokio`, `futures` | `1.39.0+` |
| Serialization | `serde`, `rkyv`, `bincode` | Various |
| Networking | `hyper`, `reqwest`, `socket2` | Various |
| WebAssembly | `wasmparser`, `wasm-encoder`, `wast` | `0.245.0` |
| Package format | `webc` | `=11.0.0` |

**Sources:** [Cargo.toml:86-326]()

## Feature Flag Architecture

The workspace implements a sophisticated feature flag system to control compilation variants. Features are defined at three levels:

### Root Workspace Features

The root `Cargo.toml` defines meta-features [Cargo.toml:360-404]():

```
default = ["wat", "wast", "cache", "wasi", "middlewares"]
backend = []
compiler = ["wasmer/compiler", "backend", "wasmer-compiler/translator"]
singlepass = ["compiler", "wasmer-compiler-singlepass", "wasmer/singlepass"]
cranelift = ["compiler", "wasmer-compiler-cranelift", "wasmer/cranelift"]
llvm = ["compiler", "wasmer-compiler-llvm", "wasmer/llvm"]
```

### CLI Feature System

The CLI has its own feature hierarchy [lib/cli/Cargo.toml:28-100]():

```mermaid
graph TD
    default["default"]
    sys["sys"]
    compiler["compiler"]
    backend["backend"]
    
    default --> sys
    default --> wat
    default --> wast
    default --> journal
    default --> wasmer_artifact_create["wasmer-artifact-create"]
    default --> static_artifact_create["static-artifact-create"]
    
    sys --> compiler
    compiler --> backend
    
    wasmer_artifact_create --> compiler
    static_artifact_create --> compiler
    
    cranelift["cranelift"] --> compiler
    singlepass["singlepass"] --> compiler
    llvm["llvm"] --> compiler
    
    v8["v8"] --> backend
    wasmi["wasmi"] --> backend
    jsc["jsc"] --> backend
```

**Key feature groups:**

1. **Backend selection**: `sys`, `jsc`, `v8`, `wasmi`, `wamr` - mutually exclusive runtime backends
2. **Compiler selection**: `cranelift`, `singlepass`, `llvm` - can be combined for multi-compiler support
3. **Artifact modes**: `wasmer-artifact-create`, `static-artifact-create` - control AOT compilation capabilities
4. **Runtime features**: `journal`, `wasi`, `host-net` - enable subsystems

**Sources:** [Cargo.toml:360-404](), [lib/cli/Cargo.toml:28-100]()

### C API Feature System

The C API provides a similar structure with backend defaulting [lib/c-api/Cargo.toml:68-147]():

```
default = ["wat", "sys-default", "cranelift", "compiler", "wasi", "middlewares"]
sys-default = ["sys", "wasmer-api/sys-default"]
jsc-default = ["jsc", "wasmer-api/jsc-default"]
v8-default = ["v8", "wasmer-api/v8-default"]
```

The `-default` suffix variants both enable the backend and set it as the default runtime.

**Sources:** [lib/c-api/Cargo.toml:68-147]()

### WASIX Feature System

The WASIX crate has extensive feature flags for platform targeting [lib/wasix/Cargo.toml:194-275]():

```
sys-default = ["sys", "wasmer/sys"]
js-default = ["js"]
sys = ["webc/mmap", "time", "virtual-mio/sys", "logging", "host-fs", "journal", ...]
js = ["virtual-fs/js", "getrandom/wasm_js", "chrono", "wasmer/js-default", ...]
```

**Sources:** [lib/wasix/Cargo.toml:194-275]()

## Version Management Strategy

The workspace uses two distinct version tracks:

### Core Runtime Versions

Core WebAssembly runtime crates share version `7.1.0-alpha.1`:
- `wasmer`
- `wasmer-vm`
- `wasmer-types`
- `wasmer-compiler` and compiler backends
- `wasmer-cli`
- `wasmer-c-api`

### WASI/Virtual Layer Versions

WASI and virtual subsystem crates use version `0.701.0-alpha.1`:
- `wasmer-wasix`
- `wasmer-wasix-types`
- `wasmer-journal`
- `virtual-fs`
- `virtual-net`
- `virtual-mio`
- `wasmer-package`
- `wasmer-config`

This separation allows the WASI layer to evolve independently from the core runtime, as the WASI specification and WASIX extensions develop separately from WebAssembly core.

**Sources:** [Cargo.toml:84](), [lib/wasix/Cargo.toml:3](), [lib/virtual-fs/Cargo.toml:3]()

## Platform-Specific Dependencies

The workspace uses Cargo's target-specific dependency features to handle platform differences:

### CLI Platform Dependencies

```toml
# Unix-only dependencies
[target.'cfg(target_os = "linux")'.dependencies]
unix_mode.workspace = true

# Architecture-specific dependencies
[target.'cfg(not(any(target_arch = "riscv64", target_arch = "loongarch64")))'.dependencies]
reqwest = { workspace = true, features = ["rustls", ...] }

[target.'cfg(any(target_arch = "riscv64", target_arch = "loongarch64"))'.dependencies]
reqwest = { workspace = true, features = ["native-tls", ...] }
```

RISC-V and LoongArch64 platforms use `native-tls` instead of `rustls` due to cryptographic implementation constraints [lib/cli/Cargo.toml:250-265]().

### WASIX Platform Dependencies

```toml
[target.'cfg(unix)'.dependencies]
libc.workspace = true

[target.'cfg(all(unix, not(target_os="ios")))'.dependencies]
termios.workspace = true

[target.'cfg(windows)'.dependencies]
windows-sys = { workspace = true, features = ["Win32_System_SystemInformation"] }
```

**Sources:** [lib/cli/Cargo.toml:237-265](), [lib/wasix/Cargo.toml:143-156]()

## Build-time Code Generation

Several crates use build scripts for code generation:

### C API Header Generation

The C API uses `cbindgen` to generate C headers from Rust source [lib/c-api/Cargo.toml:148-149]():

```toml
[build-dependencies]
cbindgen = { workspace = true, default-features = false }
```

This generates `wasmer.h` and related headers from annotated Rust types.

### Test Generation

The workspace root uses a custom test generator [Cargo.toml:327-332]():

```toml
[build-dependencies]
test-generator = { path = "tests/lib/test-generator" }
build-deps.workspace = true
anyhow.workspace = true
glob.workspace = true
rustc_version.workspace = true
```

This generates integration tests at build time based on available test files.

**Sources:** [Cargo.toml:327-332](), [lib/c-api/Cargo.toml:148-149]()

## Optimization Profiles

The workspace configures optimizations for performance-critical dependencies even in debug builds [Cargo.toml:412-429]():

```toml
[profile.dev.package.cranelift-codegen]
opt-level = 3
[profile.dev.package.regalloc2]
opt-level = 3
[profile.dev.package.wasmparser]
opt-level = 3
[profile.dev.package.rkyv]
opt-level = 3
# ... more packages
```

This significantly improves development iteration time by speeding up compilation and execution of slow dependencies without requiring full release builds.

**Sources:** [Cargo.toml:409-429]()

## Package Metadata

The workspace includes metadata for documentation and binary installation:

### Documentation Configuration

```toml
[package.metadata.docs.rs]
features = ["wasmer/sys", "wasmer/cranelift"]
rustc-args = ["--cfg", "docsrs"]
```

This ensures docs.rs builds with appropriate features enabled [lib/c-api/Cargo.toml:317-319](), [lib/wasix/Cargo.toml:276-286]().

### Binary Installation Metadata

The CLI crate includes `cargo-binstall` metadata [lib/cli/Cargo.toml:286-315]() for streamlined binary installation:

```toml
[package.metadata.binstall.overrides.x86_64-unknown-linux-gnu]
pkg-url = "{ repo }/releases/download/v{ version }/wasmer-linux-amd64.{ archive-format }"
bin-dir = "bin/{ bin }"
```

This allows users to install pre-built binaries with `cargo binstall wasmer-cli`.

**Sources:** [lib/cli/Cargo.toml:286-319](), [lib/c-api/Cargo.toml:317-319]()

## Summary

The Wasmer workspace architecture demonstrates several key organizational principles:

1. **Layered modularity**: Clear separation between core runtime, compilers, WASI, and user interfaces
2. **Version tracking**: Two independent version tracks for runtime vs. WASI layers
3. **Feature-based configuration**: Extensive use of feature flags for flexible compilation
4. **Centralized dependency management**: Workspace-level dependency definitions ensure consistency
5. **Platform awareness**: Target-specific dependencies handle cross-platform differences
6. **Build-time optimization**: Strategic optimization of slow dependencies in debug builds

This structure enables Wasmer to support multiple compilation backends, execution environments, and deployment targets from a single unified codebase while maintaining clear boundaries between subsystems.

**Sources:** [Cargo.toml:1-605](), all lib/*/Cargo.toml files

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/api/src/lib.rs](lib/api/src/lib.rs)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/compiler/src/engine/mod.rs](lib/compiler/src/engine/mod.rs)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/types/src/value.rs](lib/types/src/value.rs)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)
- [lib/vm/src/store.rs](lib/vm/src/store.rs)

</details>



This page describes the fundamental architectural components of Wasmer, focusing on the Engine, Store, Module, and Instance abstractions that form the core runtime. These components work together to compile, manage, and execute WebAssembly modules.

The core architecture is organized into distinct subsystems:
- **Engine and Artifact System** (see [page 2.1](#2.1)) - Compilation and code generation
- **Module, Store, and Instance** (see [page 2.2](#2.2)) - WebAssembly module lifecycle management
- **VM and Runtime Internals** (see [page 2.3](#2.3)) - Low-level execution and memory management
- **Type System and Externals** (see [page 2.4](#2.4)) - WebAssembly types and import/export handling

## High-Level Architecture

**Architecture diagram showing core component relationships**

```mermaid
graph TB
    subgraph "API Layer"
        wasmer_crate["wasmer crate<br/>(lib/api)"]
    end
    
    subgraph "Core Abstractions"
        Engine["Engine<br/>(EngineInner)"]
        Module["Module<br/>(wraps Artifact)"]
        Store["Store<br/>(StoreObjects)"]
        Instance["Instance<br/>(VMInstance)"]
    end
    
    subgraph "Compiler Abstraction"
        wasmer_compiler["wasmer-compiler"]
        Compiler["Compiler trait"]
        CompilerConfig["CompilerConfig"]
    end
    
    subgraph "VM Runtime"
        wasmer_vm["wasmer-vm"]
        VMContext["VMContext"]
        VMMemory["VMMemory"]
        VMTable["VMTable"]
        VMFunction["VMFunction"]
    end
    
    subgraph "Backend Implementations"
        Cranelift["wasmer-compiler-cranelift"]
        LLVM["wasmer-compiler-llvm"]
        Singlepass["wasmer-compiler-singlepass"]
    end
    
    wasmer_crate --> Engine
    wasmer_crate --> Module
    wasmer_crate --> Store
    wasmer_crate --> Instance
    
    Engine --> wasmer_compiler
    Engine --> Compiler
    
    Compiler --> Cranelift
    Compiler --> LLVM
    Compiler --> Singlepass
    
    Module --> Engine
    Instance --> Store
    Instance --> wasmer_vm
    
    wasmer_vm --> VMContext
    wasmer_vm --> VMMemory
    wasmer_vm --> VMTable
    wasmer_vm --> VMFunction
    
    Store --> wasmer_vm
```

Sources:
- [lib/api/src/lib.rs:1-567]()
- [lib/compiler/src/engine/inner.rs:1-400]()
- [lib/vm/src/store.rs:1-343]()

## Core Components

### Engine

The `Engine` is the central compilation and execution coordinator. It holds the compiler configuration, manages code memory, and provides the compilation pipeline for WebAssembly modules.

**Engine structure and relationships**

```mermaid
classDiagram
    class Engine {
        +inner: Arc~Mutex~EngineInner~~
        +target: Arc~Target~
        +engine_id: EngineId
        +tunables: Arc~dyn Tunables~
        +name: String
        +compile()
        +deserialize()
    }
    
    class EngineInner {
        +compiler: Option~Box~dyn Compiler~~
        +features: Features
        +code_memory: Vec~CodeMemory~
        +signatures: SignatureRegistry
    }
    
    class EngineBuilder {
        +compiler_config: Option~Box~dyn CompilerConfig~~
        +target: Option~Target~
        +features: Option~Features~
        +new()
        +headless()
        +engine()
    }
    
    class Compiler {
        <<trait>>
        +compile_module()
    }
    
    Engine *-- EngineInner
    EngineBuilder ..> Engine : creates
    EngineInner o-- Compiler
```

The `Engine` operates in two modes:
- **Compiler Mode**: Uses a `Compiler` implementation (Cranelift, LLVM, or Singlepass) to compile WebAssembly to native code
- **Headless Mode**: No compiler; only deserializes pre-compiled artifacts

Sources:
- [lib/compiler/src/engine/inner.rs:38-400]()
- [lib/compiler/src/engine/builder.rs:1-96]()
- [lib/compiler/src/engine/mod.rs:1-38]()

### Module

The `Module` represents a compiled WebAssembly module. It wraps an `Artifact` (compiled code and metadata) and provides methods for validation, serialization, and instantiation.

A `Module` is created by compiling WebAssembly binary with an `Engine`:

```rust
let module = Module::new(&store, &wasm_bytes)?;
```

Once created, a `Module` can be:
- **Instantiated** multiple times with different imports
- **Serialized** to disk for later use
- **Queried** for its imports and exports

Sources:
- [lib/api/src/lib.rs:40-65]()
- [lib/compiler/src/engine/artifact.rs:50-400]()

### Store

The `Store` manages all runtime state and resources. It contains a `StoreObjects` collection that holds all WebAssembly objects (memories, tables, functions, globals, instances) created during execution.

**Store and StoreObjects relationship**

```mermaid
classDiagram
    class Store {
        +objects: StoreObjects
        +engine: Engine
    }
    
    class StoreObjects {
        +id: StoreId
        +memories: Vec~VMMemory~
        +tables: Vec~VMTable~
        +globals: Vec~VMGlobal~
        +functions: Vec~VMFunction~
        +instances: Vec~VMInstance~
        +extern_objs: Vec~VMExternObj~
        +function_environments: Vec~VMFunctionEnvironment~
        +id()
        +get_2_mut()
    }
    
    class StoreHandle~T~ {
        +id: StoreId
        +internal: InternalStoreHandle~T~
        +new()
        +get()
        +get_mut()
    }
    
    class InternalStoreHandle~T~ {
        +idx: NonZeroUsize
        +new()
        +get()
        +get_mut()
    }
    
    Store *-- StoreObjects
    StoreHandle --> StoreObjects : references
    StoreHandle *-- InternalStoreHandle
```

All WebAssembly objects are owned by the `Store` and accessed through `StoreHandle<T>` wrappers. This design ensures:
- Objects from different stores cannot be mixed
- Memory safety through compile-time checks
- Automatic cleanup when the store is dropped

Sources:
- [lib/vm/src/store.rs:1-343]()
- [lib/api/src/lib.rs:149-174]()

### Instance

An `Instance` represents an instantiated WebAssembly module with its own memory, tables, and execution state. It provides access to exported functions, memories, tables, and globals.

The instantiation process:
1. Resolves imports from the provided import object
2. Allocates memory and tables per module requirements
3. Initializes data and element segments
4. Calls the module's start function (if present)

An instance is created from a `Module`:

```rust
let instance = Instance::new(&mut store, &module, &imports)?;
let function = instance.exports.get_function("exported_fn")?;
```

Sources:
- [lib/api/src/lib.rs:40-65]()
- [lib/vm/src/instance/mod.rs:1-200]()

## Compilation and Execution Flow

The following diagram shows how WebAssembly modules flow through the system from source to execution:

**WebAssembly compilation and execution pipeline**

```mermaid
flowchart TD
    WasmBytes["WebAssembly bytes"] --> ModuleNew["Module::new()"]
    ModuleNew --> EngineCompile["Engine::compile()"]
    
    EngineCompile --> Parse["wasmparser validates<br/>WebAssembly"]
    Parse --> Translate["ModuleEnvironment<br/>translates to IR"]
    Translate --> Backend["Compiler backend<br/>(Cranelift/LLVM/Singlepass)"]
    Backend --> ArtifactBuild["ArtifactBuild"]
    
    ArtifactBuild --> Artifact["Artifact"]
    Artifact --> Module["Module"]
    
    Module --> Instantiate["Instance::new()"]
    Instantiate --> ResolveImports["resolve_imports()"]
    ResolveImports --> AllocatedArtifact["AllocatedArtifact"]
    AllocatedArtifact --> VMInstance["VMInstance"]
    VMInstance --> Instance["Instance"]
    
    Instance --> Execute["Execute exports"]
```

Key types in the pipeline:

| Type | Crate | Purpose |
|------|-------|---------|
| `Module` | wasmer | User-facing compiled module |
| `Engine` | wasmer-compiler | Compilation coordinator |
| `Artifact` | wasmer-compiler | Compiled code + metadata |
| `ArtifactBuild` | wasmer-compiler | Compilation output |
| `AllocatedArtifact` | wasmer-compiler | Memory-allocated artifact |
| `VMInstance` | wasmer-vm | Low-level instance structure |
| `Instance` | wasmer | User-facing instance handle |

Sources:
- [lib/api/src/lib.rs:40-65]()
- [lib/compiler/src/engine/inner.rs:150-400]()
- [lib/compiler/src/engine/artifact.rs:50-400]()

## Runtime Execution Modes

Wasmer supports multiple execution backends through feature flags. Each backend is implemented as a separate module that integrates with the core architecture:

| Backend | Crate Feature | Execution Strategy | Primary Use Case |
|---------|---------------|-------------------|------------------|
| Cranelift | `cranelift` | JIT compilation | Default, balanced performance |
| LLVM | `llvm` | Optimizing JIT/AOT | Production, maximum performance |
| Singlepass | `singlepass` | Fast JIT compilation | Quick startup, debugging |
| WAMR | `wamr` | Interpreter (C-based) | Embedded systems |
| Wasmi | `wasmi` | Interpreter (Rust) | No-JIT platforms (iOS) |
| V8 | `v8` | Delegates to V8 engine | Node.js integration |

**Backend selection and compilation**

```mermaid
graph TB
    EngineBuilder["EngineBuilder"]
    
    EngineBuilder --> CompilerConfig["CompilerConfig"]
    CompilerConfig --> CraneliftConfig["CraneliftConfig"]
    CompilerConfig --> LLVMConfig["LLVMConfig"]
    CompilerConfig --> SinglepassConfig["SinglepassConfig"]
    
    CraneliftConfig --> CraneliftCompiler["CraneliftCompiler"]
    LLVMConfig --> LLVMCompiler["LLVMCompiler"]
    SinglepassConfig --> SinglepassCompiler["SinglepassCompiler"]
    
    CraneliftCompiler --> Engine["Engine"]
    LLVMCompiler --> Engine
    SinglepassCompiler --> Engine
    
    Engine --> Module["Module::new()"]
```

The compilation backend is selected at engine creation time via the `EngineBuilder::new(compiler_config)` constructor. Each compiler implements the `Compiler` trait defined in `wasmer-compiler`.

Sources:
- [lib/api/Cargo.toml:122-177]()
- [lib/compiler/src/engine/builder.rs:1-96]()
- [lib/api/src/lib.rs:260-326]()

## Cargo Feature Organization

The wasmer crate uses Cargo features to provide build-time configuration. This allows users to include only the components they need.

**Feature dependency structure**

```mermaid
graph TD
    default["default"] --> sys-default["sys-default"]
    
    sys-default --> sys["sys"]
    sys-default --> wat["wat"]
    sys-default --> cranelift["cranelift"]
    
    sys --> wasmer-vm["dep:wasmer-vm"]
    sys --> wasmer-compiler["dep:wasmer-compiler"]
    
    cranelift --> compiler["compiler"]
    llvm["llvm"] --> compiler
    singlepass["singlepass"] --> compiler
    
    compiler --> wasmer-compiler-dep["dep:wasmer-compiler"]
    compiler --> translator["wasmer-compiler/translator"]
    
    cranelift --> wasmer-compiler-cranelift["dep:wasmer-compiler-cranelift"]
    llvm --> wasmer-compiler-llvm["dep:wasmer-compiler-llvm"]
    singlepass --> wasmer-compiler-singlepass["dep:wasmer-compiler-singlepass"]
    
    headless["headless"] -.no compiler.-> sys
```

Key feature groups:

| Feature | Dependencies | Purpose |
|---------|--------------|---------|
| `sys` | `wasmer-vm`, `wasmer-compiler` | Native execution with VM |
| `compiler` | `wasmer-compiler/translator` | Enable compilation |
| `cranelift` | `compiler`, `wasmer-compiler-cranelift` | Cranelift backend |
| `llvm` | `compiler`, `wasmer-compiler-llvm` | LLVM backend |
| `singlepass` | `compiler`, `wasmer-compiler-singlepass` | Singlepass backend |
| `headless` | - | Pre-compiled artifacts only |
| `wat` | `wasmparser` | WebAssembly text format |
| `js` | `wasm-bindgen`, `js-sys` | Browser/Node.js execution |

The feature system enforces that at least one backend is enabled through compile-time checks in [lib/api/src/lib.rs:434-460]().

Sources:
- [lib/api/Cargo.toml:121-193]()
- [lib/api/src/lib.rs:258-326]()
- [lib/api/src/lib.rs:434-460]()

## Summary

Wasmer's core architecture is built on a modular, layered design that separates concerns and enables maximum flexibility. The Engine, Module, Store, and Instance components work together to provide a comprehensive WebAssembly runtime environment that can be tailored to different use cases and platforms.

This design enables Wasmer to support multiple compilation backends, target different architectures, and provide consistent behavior across platforms while maintaining high performance and safety guarantees.

---

# Page: Engine and Artifact System

# Engine and Artifact System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/compiler-cranelift/src/dwarf.rs](lib/compiler-cranelift/src/dwarf.rs)
- [lib/compiler/src/artifact_builders/artifact_builder.rs](lib/compiler/src/artifact_builders/artifact_builder.rs)
- [lib/compiler/src/engine/artifact.rs](lib/compiler/src/engine/artifact.rs)
- [lib/compiler/src/engine/builder.rs](lib/compiler/src/engine/builder.rs)
- [lib/compiler/src/engine/inner.rs](lib/compiler/src/engine/inner.rs)
- [lib/compiler/src/engine/resolver.rs](lib/compiler/src/engine/resolver.rs)
- [lib/compiler/src/engine/unwind/systemv.rs](lib/compiler/src/engine/unwind/systemv.rs)
- [lib/compiler/src/engine/unwind/systemv/compact_unwind/cu_entry.rs](lib/compiler/src/engine/unwind/systemv/compact_unwind/cu_entry.rs)
- [lib/compiler/src/engine/unwind/systemv/compact_unwind/mod.rs](lib/compiler/src/engine/unwind/systemv/compact_unwind/mod.rs)
- [lib/compiler/src/traits.rs](lib/compiler/src/traits.rs)
- [lib/compiler/src/types/function.rs](lib/compiler/src/types/function.rs)
- [lib/compiler/src/types/section.rs](lib/compiler/src/types/section.rs)
- [lib/types/src/serialize.rs](lib/types/src/serialize.rs)
- [tests/compilers/artifact.rs](tests/compilers/artifact.rs)
- [tests/compilers/wasmu/linux/bash.wasmu](tests/compilers/wasmu/linux/bash.wasmu)
- [tests/compilers/wasmu/linux/cowsay.wasmu](tests/compilers/wasmu/linux/cowsay.wasmu)
- [tests/compilers/wasmu/linux/python-3.11.3.wasmu](tests/compilers/wasmu/linux/python-3.11.3.wasmu)
- [tests/compilers/wasmu/windows/bash.wasmu](tests/compilers/wasmu/windows/bash.wasmu)
- [tests/compilers/wasmu/windows/cowsay.wasmu](tests/compilers/wasmu/windows/cowsay.wasmu)
- [tests/compilers/wasmu/windows/python-3.11.3.wasmu](tests/compilers/wasmu/windows/python-3.11.3.wasmu)

</details>



This document describes the compilation and artifact management system in Wasmer. It covers the `Engine` component responsible for orchestrating WebAssembly compilation, and the `Artifact` system that represents compiled modules ready for instantiation. This includes the compilation pipeline from Wasm bytes to native code, artifact serialization/deserialization, memory allocation, and the instantiation process.

For information about specific compiler backends (Cranelift, LLVM, Singlepass), see [Compiler Backends](#3). For information about the VM runtime and instantiation details, see [VM and Runtime Internals](#2.3).

## Core Components

### Engine

The `Engine` is the central orchestrator for WebAssembly compilation and execution. It manages the compiler, code memory, and signature registry.

```mermaid
graph TB
    Engine["Engine<br/>(lib/compiler/src/engine/inner.rs)"]
    EngineInner["EngineInner<br/>• compiler: Option&lt;Box&lt;dyn Compiler&gt;&gt;<br/>• features: Features<br/>• code_memory: Vec&lt;CodeMemory&gt;<br/>• signatures: SignatureRegistry"]
    EngineId["EngineId<br/>(unique identifier)"]
    Target["Target<br/>(compilation target)"]
    Tunables["Tunables<br/>(memory/table styles)"]
    
    Engine --> EngineInner
    Engine --> EngineId
    Engine --> Target
    Engine --> Tunables
    
    EngineInner --> Compiler["Compiler Backend<br/>(Cranelift/LLVM/Singlepass)"]
    EngineInner --> CodeMemory["CodeMemory<br/>(executable memory regions)"]
    EngineInner --> SignatureRegistry["SignatureRegistry<br/>(function signatures)"]
```

**Engine Creation Modes:**

| Mode | Constructor | Description |
|------|-------------|-------------|
| Compiler Mode | `Engine::new(config, target, features)` | With attached compiler backend |
| Headless Mode | `Engine::headless()` | No compiler, deserialize-only |

The `Engine::new` method [lib/compiler/src/engine/inner.rs:57-82]() creates an engine with a compiler, while `Engine::headless` [lib/compiler/src/engine/inner.rs:120-141]() creates an engine that can only load pre-compiled artifacts.

**Sources:** [lib/compiler/src/engine/inner.rs:44-141]()

### Artifact Types

Wasmer uses multiple artifact representations depending on the compilation stage and source:

```mermaid
graph TB
    Artifact["Artifact<br/>(lib/compiler/src/engine/artifact.rs:102-108)<br/>• id: ArtifactId<br/>• artifact: ArtifactBuildVariant<br/>• allocated: Option&lt;AllocatedArtifact&gt;"]
    
    ArtifactBuildVariant["ArtifactBuildVariant<br/>(enum)"]
    Plain["Plain(ArtifactBuild)<br/>Freshly compiled"]
    Archived["Archived(ArtifactBuildFromArchive)<br/>Loaded from serialized bytes"]
    
    AllocatedArtifact["AllocatedArtifact<br/>(lib/compiler/src/engine/artifact.rs:51-68)<br/>• finished_functions<br/>• finished_function_call_trampolines<br/>• finished_dynamic_function_trampolines<br/>• signatures<br/>• frame_info_registration"]
    
    ArtifactBuild["ArtifactBuild<br/>(lib/compiler/src/artifact_builders/artifact_builder.rs:45-47)<br/>• serializable: SerializableModule"]
    
    ArtifactBuildFromArchive["ArtifactBuildFromArchive<br/>(lib/compiler/src/artifact_builders/artifact_builder.rs:306-311)<br/>• cell: Arc&lt;ArtifactBuildFromArchiveCell&gt;<br/>• compile_info: CompileModuleInfo"]
    
    Artifact --> ArtifactBuildVariant
    ArtifactBuildVariant --> Plain
    ArtifactBuildVariant --> Archived
    Artifact --> AllocatedArtifact
    Plain --> ArtifactBuild
    Archived --> ArtifactBuildFromArchive
```

The `ArtifactBuildVariant` enum [lib/compiler/src/engine/artifact.rs:115-118]() allows the `Artifact` to handle both freshly compiled modules and modules loaded from disk with a unified interface.

**Sources:** [lib/compiler/src/engine/artifact.rs:100-118](), [lib/compiler/src/artifact_builders/artifact_builder.rs:44-149, 303-338]()

### Artifact Identifiers

Each `Artifact` has a unique `ArtifactId` generated using an atomic counter:

```rust
// From lib/compiler/src/engine/artifact.rs:91-98
impl Default for ArtifactId {
    fn default() -> Self {
        static NEXT_ID: AtomicUsize = AtomicUsize::new(0);
        Self {
            id: NEXT_ID.fetch_add(1, SeqCst),
        }
    }
}
```

This allows comparing artifacts for equality and tracking them uniquely across the system [lib/compiler/src/engine/artifact.rs:180-187]().

**Sources:** [lib/compiler/src/engine/artifact.rs:70-98, 180-187]()

## Compilation Pipeline

The compilation pipeline transforms WebAssembly bytes into native machine code through several stages:

```mermaid
graph LR
    WasmBytes["Wasm Bytes<br/>(input)"]
    Validate["Module Environment<br/>translate()<br/>(parse & validate)"]
    Translation["ModuleTranslation<br/>• module: ModuleInfo<br/>• function_body_inputs<br/>• data_initializers"]
    
    Middleware["Middleware Chain<br/>apply_on_module_info()"]
    CompileInfo["CompileModuleInfo<br/>• module: Arc&lt;ModuleInfo&gt;<br/>• features: Features<br/>• memory_styles<br/>• table_styles"]
    
    CompilerBackend["Compiler Backend<br/>compile_module()"]
    Compilation["Compilation<br/>• functions: CompiledFunctions<br/>• custom_sections<br/>• function_call_trampolines<br/>• dynamic_function_trampolines"]
    
    SerializableModule["SerializableModule<br/>• compilation<br/>• compile_info<br/>• data_initializers<br/>• cpu_features"]
    
    ArtifactBuild["ArtifactBuild"]
    
    WasmBytes --> Validate
    Validate --> Translation
    Translation --> Middleware
    Middleware --> CompileInfo
    CompileInfo --> CompilerBackend
    CompilerBackend --> Compilation
    Compilation --> SerializableModule
    SerializableModule --> ArtifactBuild
```

**Compilation Steps:**

1. **Parse & Translate** [lib/compiler/src/engine/artifact.rs:130-132](): `ModuleEnvironment::translate()` parses the Wasm bytes and validates the module structure.

2. **Apply Middleware** [lib/compiler/src/artifact_builders/artifact_builder.rs:75-80](): Middleware chain transforms the `ModuleInfo` (e.g., for instrumentation).

3. **Compile** [lib/compiler/src/artifact_builders/artifact_builder.rs:89-99](): The compiler backend compiles each function to native code.

4. **Generate Trampolines** [lib/compiler/src/artifact_builders/artifact_builder.rs:123-126](): Creates libcall trampolines for runtime functions.

5. **Package** [lib/compiler/src/artifact_builders/artifact_builder.rs:129-148](): Combines compiled code, metadata, and data initializers into `SerializableModule`.

**Sources:** [lib/compiler/src/engine/artifact.rs:123-171](), [lib/compiler/src/artifact_builders/artifact_builder.rs:59-149]()

## Artifact Structure

The compiled artifact contains all necessary information to instantiate a WebAssembly module:

```mermaid
graph TB
    SerializableModule["SerializableModule<br/>(in-memory representation)"]
    
    SerializableCompilation["SerializableCompilation<br/>• function_bodies: PrimaryMap&lt;LocalFunctionIndex, FunctionBody&gt;<br/>• function_relocations<br/>• function_frame_info<br/>• function_call_trampolines<br/>• dynamic_function_trampolines<br/>• custom_sections<br/>• libcall_trampolines<br/>• unwind_info<br/>• got (Global Offset Table)"]
    
    CompileModuleInfo["CompileModuleInfo<br/>• module: Arc&lt;ModuleInfo&gt;<br/>• features: Features<br/>• memory_styles<br/>• table_styles"]
    
    DataInitializers["data_initializers<br/>Box&lt;[OwnedDataInitializer]&gt;"]
    
    CPUFeatures["cpu_features: u64<br/>(EnumSet encoded)"]
    
    SerializableModule --> SerializableCompilation
    SerializableModule --> CompileModuleInfo
    SerializableModule --> DataInitializers
    SerializableModule --> CPUFeatures
```

**Key Components:**

- **`function_bodies`**: Compiled native code for each WebAssembly function [lib/compiler/src/artifact_builders/artifact_builder.rs:110-116]()
- **`function_relocations`**: Relocation information for linking [lib/compiler/src/artifact_builders/artifact_builder.rs:111-115]()
- **`function_call_trampolines`**: Trampolines for calling functions with different signatures [lib/compiler/src/artifact_builders/artifact_builder.rs:133]()
- **`dynamic_function_trampolines`**: Trampolines for dynamic dispatch [lib/compiler/src/artifact_builders/artifact_builder.rs:134]()
- **`custom_sections`**: Platform-specific sections (e.g., unwind info) [lib/compiler/src/artifact_builders/artifact_builder.rs:117-122]()
- **`libcall_trampolines`**: Trampolines for runtime library calls [lib/compiler/src/artifact_builders/artifact_builder.rs:125, 138]()
- **`unwind_info`**: Exception handling information (eh_frame or compact_unwind) [lib/compiler/src/artifact_builders/artifact_builder.rs:137]()

**Sources:** [lib/compiler/src/artifact_builders/artifact_builder.rs:109-148](), [lib/compiler/src/serialize.rs]()

## Serialization and Deserialization

Artifacts can be serialized to disk for caching and loaded without recompilation:

```mermaid
graph TB
    Serialize["Serialization Flow"]
    SerializableModule["SerializableModule"]
    RkyvSerialize["rkyv::serialize()"]
    
    MetadataBytes["Metadata Bytes<br/>(rkyv archived format)"]
    Header["MetadataHeader<br/>• magic: 'WASMER\\0\\0'<br/>• version: u32<br/>• len: u32"]
    MagicHeader["Magic Header<br/>'wasmer-universal'"]
    
    FinalBytes["Final Serialized Bytes<br/>[magic][header][metadata]"]
    
    Deserialize["Deserialization Flow"]
    ValidateHeader["Validate Headers<br/>• Check magic bytes<br/>• Check version"]
    RkyvDeserialize["rkyv archive access<br/>(zero-copy)"]
    ArtifactBuildFromArchive["ArtifactBuildFromArchive<br/>(archived view)"]
    
    SerializableModule --> RkyvSerialize
    RkyvSerialize --> MetadataBytes
    MetadataBytes --> Header
    Header --> MagicHeader
    MagicHeader --> FinalBytes
    
    FinalBytes --> ValidateHeader
    ValidateHeader --> RkyvDeserialize
    RkyvDeserialize --> ArtifactBuildFromArchive
```

**Serialization Process** [lib/compiler/src/artifact_builders/artifact_builder.rs:503-512]():

1. Serialize `SerializableModule` using rkyv (zero-copy serialization)
2. Prepend `MAGIC_HEADER` ("wasmer-universal")
3. Add `MetadataHeader` with version and length
4. Append serialized data

**Deserialization Process** [lib/compiler/src/engine/artifact.rs:205-242]():

1. **Validate Magic**: Check for "wasmer-universal" header [lib/compiler/src/engine/artifact.rs:210]()
2. **Parse MetadataHeader**: Extract version and metadata length [lib/types/src/serialize.rs:42-68]()
3. **Version Check**: Ensure compatibility with `CURRENT_VERSION` (16) [lib/types/src/serialize.rs:16, 61-66]()
4. **Create Archive View**: Use rkyv to create zero-copy view of serialized data [lib/compiler/src/engine/artifact.rs:224-233]()
5. **Construct Artifact**: Build `ArtifactBuildFromArchive` wrapping the archive [lib/compiler/src/artifact_builders/artifact_builder.rs:315-338]()

The `deserialize_unchecked` variant [lib/compiler/src/engine/artifact.rs:252-289]() skips layout validation for faster loading when the artifact is known to be valid.

**Sources:** [lib/compiler/src/engine/artifact.rs:205-289](), [lib/compiler/src/artifact_builders/artifact_builder.rs:503-512](), [lib/types/src/serialize.rs:1-70]()

## Memory Allocation and Linking

After compilation or deserialization, the artifact must be allocated into executable memory and linked:

```mermaid
graph TB
    FromParts["Artifact::from_parts()"]
    CPUCheck["CPU Feature Check<br/>validate target features"]
    
    Allocate["EngineInner::allocate()<br/>(lib/compiler/src/engine/inner.rs:400-494)"]
    CodeMemory["CodeMemory::allocate()<br/>• Allocate executable pages<br/>• Copy function bodies<br/>• Copy custom sections"]
    
    FunctionExtents["Function Extents<br/>(ptr + length)"]
    Trampolines["Trampolines<br/>(function_call, dynamic)"]
    CustomSections["Custom Sections<br/>(unwind info, etc)"]
    
    LinkModule["link_module()<br/>(apply relocations)"]
    FunctionRelocations["Function Relocations<br/>• LibCall targets<br/>• GOT references<br/>• Function references"]
    
    SignatureRegistry["Register Signatures<br/>SignatureRegistry::register()"]
    
    PublishCode["Publish Code<br/>• Make memory executable<br/>• Register unwind info<br/>• Register frame info"]
    
    AllocatedArtifact["AllocatedArtifact<br/>• finished_functions<br/>• finished_function_call_trampolines<br/>• finished_dynamic_function_trampolines<br/>• signatures"]
    
    FromParts --> CPUCheck
    CPUCheck --> Allocate
    Allocate --> CodeMemory
    CodeMemory --> FunctionExtents
    CodeMemory --> Trampolines
    CodeMemory --> CustomSections
    
    FunctionExtents --> LinkModule
    CustomSections --> LinkModule
    LinkModule --> FunctionRelocations
    
    FunctionRelocations --> SignatureRegistry
    SignatureRegistry --> PublishCode
    PublishCode --> AllocatedArtifact
```

**Allocation Steps** [lib/compiler/src/engine/artifact.rs:292-511]():

1. **CPU Feature Validation** [lib/compiler/src/engine/artifact.rs:305-311](): Verify that the host CPU supports required features (e.g., SSE2, AVX).

2. **Memory Allocation** [lib/compiler/src/engine/inner.rs:400-494](): `EngineInner::allocate()` allocates executable memory regions and copies function bodies.

3. **Linking** [lib/compiler/src/engine/artifact.rs:374-405](): `link_module()` applies relocations to connect function calls, libcall references, and GOT entries.

4. **Signature Registration** [lib/compiler/src/engine/artifact.rs:408-415](): Register all function signatures in the shared signature registry.

5. **Publish** [lib/compiler/src/engine/artifact.rs:455-469]():
   - Make allocated memory executable [lib/compiler/src/engine/inner.rs:498-500]()
   - Register unwind info (eh_frame or compact_unwind) [lib/compiler/src/engine/inner.rs:505-532]()
   - Register frame info for stack traces [lib/compiler/src/engine/inner.rs:542-547]()

The Global Offset Table (GOT) mechanism [lib/compiler/src/engine/artifact.rs:336-372]() provides a layer of indirection for relocations, allowing position-independent code.

**Sources:** [lib/compiler/src/engine/artifact.rs:292-511](), [lib/compiler/src/engine/inner.rs:400-547]()

## Instantiation Process

The final step is instantiating an allocated artifact into a runnable `VMInstance`:

```mermaid
graph TB
    Artifact["Artifact"]
    Preinstantiate["preinstantiate()<br/>(validation hooks)"]
    
    ResolveImports["resolve_imports()<br/>(lib/compiler/src/engine/resolver.rs)"]
    ValidateImports["Validate Import Types<br/>• Check function signatures<br/>• Check memory/table limits<br/>• Check global mutability"]
    
    VMExterns["VMExtern[]<br/>(imported functions, memories, etc)"]
    
    AllocateInstance["InstanceAllocator::new()<br/>Allocate VM structures"]
    
    CreateMemories["Tunables::create_memories()<br/>Initialize linear memories"]
    CreateTables["Tunables::create_tables()<br/>Initialize tables"]
    CreateGlobals["Tunables::create_globals()<br/>Initialize globals"]
    
    VMInstance["VMInstance::new()<br/>(wasmer-vm)"]
    
    FinishInstantiation["finish_instantiation()<br/>• Initialize data segments<br/>• Initialize table elements<br/>• Call start function"]
    
    RunningInstance["Running VMInstance"]
    
    Artifact --> Preinstantiate
    Preinstantiate --> ResolveImports
    ResolveImports --> ValidateImports
    ValidateImports --> VMExterns
    
    VMExterns --> AllocateInstance
    AllocateInstance --> CreateMemories
    AllocateInstance --> CreateTables
    AllocateInstance --> CreateGlobals
    
    CreateMemories --> VMInstance
    CreateTables --> VMInstance
    CreateGlobals --> VMInstance
    
    VMInstance --> FinishInstantiation
    FinishInstantiation --> RunningInstance
```

**Instantiation Steps** [lib/compiler/src/engine/artifact.rs:831-908]():

1. **CPU Feature Check** [lib/compiler/src/engine/artifact.rs:840-846](): Verify host CPU supports required features.

2. **Resolve Imports** [lib/compiler/src/engine/artifact.rs:852-862](): Call `resolve_imports()` to match provided imports with module requirements [lib/compiler/src/engine/resolver.rs]().

3. **Allocate Instance** [lib/compiler/src/engine/artifact.rs:867-868](): Create `InstanceAllocator` to manage VM memory layout.

4. **Create Memories** [lib/compiler/src/engine/artifact.rs:869-877](): Use `Tunables` to create linear memories with appropriate styles.

5. **Create Tables** [lib/compiler/src/engine/artifact.rs:878-886](): Initialize WebAssembly tables.

6. **Create Globals** [lib/compiler/src/engine/artifact.rs:887-890](): Initialize global variables.

7. **Create VMInstance** [lib/compiler/src/engine/artifact.rs:892-905](): Construct the VM instance with all components.

8. **Finish Instantiation** [lib/compiler/src/engine/artifact.rs:916-934](): Initialize data and element segments, then call the start function if present.

**Import Resolution** validates that provided imports match expected types [lib/compiler/src/engine/resolver.rs:21-65]():

| Import Type | Validation |
|-------------|------------|
| Function | Signature must match exactly |
| Memory | Minimum size must be satisfied |
| Table | Minimum size and element type must match |
| Global | Type and mutability must match |

**Sources:** [lib/compiler/src/engine/artifact.rs:820-934](), [lib/compiler/src/engine/resolver.rs:1-250]()

## Cross-Compilation and Headless Mode

Wasmer supports cross-compilation and headless execution:

```mermaid
graph TB
    CompileTarget["Compilation Target<br/>(can differ from host)"]
    
    HostNative{"Is Target<br/>Native?"}
    
    Allocated["AllocatedArtifact<br/>(Some)"]
    NotAllocated["AllocatedArtifact<br/>(None)"]
    
    CanInstantiate["Can Instantiate<br/>& Execute"]
    CannotInstantiate["Cannot Instantiate<br/>(serialize only)"]
    
    HeadlessEngine["Headless Engine<br/>No compiler attached"]
    DeserializeOnly["Can only deserialize<br/>pre-compiled artifacts"]
    
    CompileTarget --> HostNative
    HostNative -->|Yes| Allocated
    HostNative -->|No| NotAllocated
    
    Allocated --> CanInstantiate
    NotAllocated --> CannotInstantiate
    
    HeadlessEngine --> DeserializeOnly
```

When the compilation target doesn't match the host [lib/compiler/src/engine/artifact.rs:297-302](), the artifact is created without allocation (`allocated: None`). This allows serializing artifacts for different platforms but prevents execution.

The `Artifact::allocated()` method [lib/compiler/src/engine/artifact.rs:176-178]() checks whether the artifact can be executed on the current host.

**Headless Mode** [lib/compiler/src/engine/inner.rs:120-141]() creates an `Engine` with no compiler, suitable for deployment environments where only pre-compiled artifacts are loaded. This reduces binary size and startup time.

**Sources:** [lib/compiler/src/engine/artifact.rs:176-178, 297-302](), [lib/compiler/src/engine/inner.rs:120-141]()

---

# Page: Module, Store, and Instance

# Module, Store, and Instance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/api/src/lib.rs](lib/api/src/lib.rs)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/compiler/src/engine/mod.rs](lib/compiler/src/engine/mod.rs)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/types/src/value.rs](lib/types/src/value.rs)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)
- [lib/vm/src/store.rs](lib/vm/src/store.rs)

</details>



This document explains the three core runtime components in Wasmer: `Module`, `Store`, and `Instance`. These types form the foundation of the Wasmer API and manage the lifecycle of WebAssembly execution.

For information about the Engine and compilation process, see page 2.1. For VM implementation details, see page 2.3.

## Overview

The Wasmer API revolves around three primary types that work together to execute WebAssembly:

- **Module**: A compiled WebAssembly module, ready to be instantiated
- **Store**: Runtime state manager that owns all WebAssembly objects (memories, tables, globals, functions, instances)
- **Instance**: A running instantiation of a Module with resolved imports and initialized state

**Relationship Diagram**

```mermaid
flowchart TD
    WasmBytes["WebAssembly Bytes"] --> |"Module::new()"| Module["Module\n(Compiled Code)"]
    Store["Store\n(Runtime State Manager)"] --> |"tracks ownership"| StoreObjects["StoreObjects\n(memories, tables, globals, etc.)"]
    Module --> |"Instance::new(&mut store, &module, &imports)"| Instance["Instance\n(Running Module)"]
    Store --> |"provides context"| Instance
    Imports["Import Object"] --> |"resolve dependencies"| Instance
    Instance --> |"exports"| Exports["Exports\n(functions, memories, tables, globals)"]
```

**Basic Usage Pattern**

```rust
// From lib/api/src/lib.rs:40-65
let mut store = Store::default();
let module = Module::new(&store, &module_wat)?;
let import_object = imports! {};
let instance = Instance::new(&mut store, &module, &import_object)?;
let add_one = instance.exports.get_function("add_one")?;
let result = add_one.call(&mut store, &[Value::I32(42)])?;
```

Sources: [lib/api/src/lib.rs:40-65]()
</thinking>

## Store - Runtime State Management

The `Store` is the central state manager for all WebAssembly runtime objects. It owns and tracks all memories, tables, globals, functions, and instances, ensuring proper lifetime management and preventing use-after-free errors.

**Store Architecture**

```mermaid
classDiagram
    class Store {
        -inner: Box~StoreInner~
        +default() Store
        +objects() StoreObjects
        +objects_mut() &mut StoreObjects
    }
    
    class StoreObjects {
        -id: StoreId
        -memories: Vec~VMMemory~
        -tables: Vec~VMTable~
        -globals: Vec~VMGlobal~
        -functions: Vec~VMFunction~
        -instances: Vec~VMInstance~
        -extern_objs: Vec~VMExternObj~
        -function_environments: Vec~VMFunctionEnvironment~
        +new() StoreObjects
        +id() StoreId
    }
    
    class StoreHandle~T~ {
        -id: StoreId
        -internal: InternalStoreHandle~T~
        +new(&mut StoreObjects, T) StoreHandle~T~
        +get(&StoreObjects) &T
        +get_mut(&mut StoreObjects) &mut T
    }
    
    Store "1" --> "1" StoreObjects : contains
    StoreObjects "1" --> "*" VMMemory : owns
    StoreObjects "1" --> "*" VMTable : owns
    StoreObjects "1" --> "*" VMGlobal : owns
    StoreObjects "1" --> "*" VMFunction : owns
    StoreObjects "1" --> "*" VMInstance : owns
    StoreHandle --> StoreObjects : references
```

Sources: [lib/vm/src/store.rs:46-140]()

### StoreObjects and Object Management

The `StoreObjects` struct manages collections of VM objects. Each object type is stored in a `Vec` and accessed via `StoreHandle`, which combines a `StoreId` with an index:

| Object Type | Description |
|-------------|-------------|
| `VMMemory` | Linear memories (both owned and shared) |
| `VMTable` | Tables for indirect function calls and references |
| `VMGlobal` | Global variables |
| `VMFunction` | Function definitions |
| `VMInstance` | Instantiated modules |
| `VMExternObj` | External objects passed to WebAssembly |
| `VMFunctionEnvironment` | Function environment data |

Sources: [lib/vm/src/store.rs:46-59]()

### StoreHandle - Safe Object References

`StoreHandle<T>` provides type-safe, lifetime-managed references to objects in a `Store`. It prevents common errors like using objects from one Store with another Store:

```mermaid
classDiagram
    class StoreHandle~T~ {
        -id: StoreId
        -internal: InternalStoreHandle~T~
    }
    
    class InternalStoreHandle~T~ {
        -idx: NonZeroUsize
        -marker: PhantomData~fn() -> T~
    }
    
    StoreHandle "1" --> "1" InternalStoreHandle : contains
```

**Key characteristics:**
- `StoreHandle` includes a `StoreId` to verify it's used with the correct Store
- `InternalStoreHandle` is an index-based reference without StoreId tracking (used internally)
- Objects are accessed via `handle.get(&store_objects)` or `handle.get_mut(&mut store_objects)`
- Attempting to use a handle with the wrong Store causes a panic

Sources: [lib/vm/src/store.rs:142-228]()

### Store ID and Object Isolation

Each `Store` has a unique `StoreId` that prevents accidental mixing of objects from different Stores:

```rust
// From lib/vm/src/store.rs:185-198
pub fn get<'a>(&self, ctx: &'a StoreObjects) -> &'a T {
    assert_eq!(self.id, ctx.id, "object used with the wrong context");
    self.internal.get(ctx)
}
```

This design ensures that WebAssembly instances running in separate Stores cannot interfere with each other.

Sources: [lib/vm/src/store.rs:185-228]()

## Module - Compiled WebAssembly

A `Module` represents compiled WebAssembly code that is ready to be instantiated. It is created from WebAssembly bytes and contains all the information needed to create instances.

**Module Structure**

```mermaid
classDiagram
    class Module {
        -artifact: Arc~Artifact~
        -module_info: Arc~ModuleInfo~
        +new(&Store, bytes) Result~Module~
        +new_unsafe(&Engine, bytes) Result~Module~
        +validate(&Store, bytes) Result~()~
        +serialize() Result~Bytes~
        +deserialize(&Engine, bytes) Result~Module~
        +info() &ModuleInfo
        +name() Option~&str~
        +imports() ImportsIterator
        +exports() ExportsIterator
    }
    
    class Artifact {
        -id: ArtifactId
        -artifact: ArtifactBuildVariant
        -allocated: Option~AllocatedArtifact~
        +instantiate() Result~Instance~
    }
    
    class ModuleInfo {
        -id: ModuleHash
        -name: Option~String~
        -imports: Vec~ImportType~
        -exports: Vec~ExportType~
        -functions: Vec~FunctionType~
        -tables: Vec~TableType~
        -memories: Vec~MemoryType~
        -globals: Vec~GlobalType~
        -data_initializers: Vec~DataInitializer~
        -custom_sections: Vec~CustomSection~
    }
    
    Module "1" --> "1" Artifact : contains
    Module "1" --> "1" ModuleInfo : contains
```

Sources: [lib/compiler/src/engine/artifact.rs:100-110]()

### Module Creation

Modules can be created in several ways:

**From WebAssembly Bytes**
```rust
// From lib/api/src/lib.rs:54
let module = Module::new(&store, &module_wat)?;
```

**From Serialized Artifact**
```rust
let module = Module::deserialize(&engine, serialized_bytes)?;
```

**Validation Only**
```rust
Module::validate(&store, wasm_bytes)?;
```

Sources: [lib/api/src/lib.rs:40-65]()

### Module Metadata

The `ModuleInfo` struct contains all metadata about a WebAssembly module:

| Field | Description |
|-------|-------------|
| `name` | Optional module name from name section |
| `imports` | List of required imports with their types |
| `exports` | List of exported items and their types |
| `functions` | Function signatures for all functions |
| `tables` | Table types and limits |
| `memories` | Memory types and limits |
| `globals` | Global types and mutability |
| `data_initializers` | Initial data for linear memories |
| `custom_sections` | Custom sections from the module |

The metadata allows inspection of a module without instantiating it:

```rust
for import in module.imports() {
    println!("Import: {}::{}", import.module(), import.name());
}

for export in module.exports() {
    println!("Export: {} ({:?})", export.name(), export.ty());
}
```

Sources: [lib/compiler/src/engine/artifact.rs:100-110]()

## Instance - Instantiated Module

An `Instance` represents a running instantiation of a `Module`. It resolves imports, allocates memories and tables, initializes state, and provides access to exports.

**Instance Creation Flow**

```mermaid
flowchart TD
    Module["Module"] --> |"Instance::new(&mut store, &module, &imports)"| Resolve["Resolve Imports"]
    Imports["Import Object"] --> Resolve
    Resolve --> Allocate["Allocate Resources"]
    Allocate --> CreateMem["Create Memories"]
    Allocate --> CreateTbl["Create Tables"]
    Allocate --> CreateGlob["Create Globals"]
    CreateMem --> Init["Initialize Data"]
    CreateTbl --> Init
    CreateGlob --> Init
    Init --> Start["Execute Start Function"]
    Start --> Instance["Instance\n(Ready to Use)"]
```

Sources: [lib/compiler/src/engine/artifact.rs:816-898]()

### Instance Structure

The `Instance` contains references to all runtime objects:

```mermaid
classDiagram
    class Instance {
        -module: Arc~ModuleInfo~
        -context: StoreObjects
        -handle: StoreHandle~VMInstance~
        +exports: Exports
        +new(&mut Store, &Module, &Imports) Result~Instance~
    }
    
    class VMInstance {
        -module: Arc~ModuleInfo~
        -offsets: VMOffsets
        -memories: BoxedSlice~InternalStoreHandle~VMMemory~~
        -tables: BoxedSlice~InternalStoreHandle~VMTable~~
        -globals: BoxedSlice~InternalStoreHandle~VMGlobal~~
        -functions: BoxedSlice~InternalStoreHandle~VMFunction~~
    }
    
    class Exports {
        -map: HashMap~String, Extern~
        +get_function(name) Result~Function~
        +get_memory(name) Result~Memory~
        +get_table(name) Result~Table~
        +get_global(name) Result~Global~
    }
    
    Instance "1" --> "1" VMInstance : owns via StoreHandle
    Instance "1" --> "1" Exports : contains
    VMInstance --> StoreHandle : contains handles to objects
```

Sources: [lib/vm/src/instance/mod.rs:54-103]()

### Imports and Exports

**Imports** are dependencies that must be satisfied during instantiation. They are provided via an `Imports` object:

```rust
// From lib/api/src/lib.rs:148-158
let memory = Memory::new(&mut store, MemoryType::new(1, None, false)).unwrap();
imports! {
    "env" => {
        "my_function" => Function::new_typed(&mut store, || println!("Hello")),
        "memory" => memory,
    }
}
```

**Exports** are items that the module makes available to the host:

```rust
// From lib/api/src/lib.rs:164-173
let memory = instance.exports.get_memory("memory")?;
let add: TypedFunction<(i32, i32), i32> = instance.exports.get_typed_function(&mut store, "add")?;
let result = add.call(&mut store, 5, 37)?;
```

Sources: [lib/api/src/lib.rs:148-173]()

### Instantiation Process

The instantiation process follows these steps:

1. **Import Resolution**: Match required imports with provided imports
2. **Resource Allocation**: Create memories, tables, and globals in the Store
3. **Data Initialization**: Copy initial data into memories
4. **Table Initialization**: Initialize function tables with references
5. **Global Initialization**: Set initial values for globals
6. **Start Function Execution**: Execute the module's start function if present

If any step fails, instantiation fails and returns an error without creating the Instance.

Sources: [lib/compiler/src/engine/artifact.rs:816-898](), [lib/vm/src/instance/mod.rs:343-382]()

## Lifecycle and Relationships

### Object Lifecycle in Store

All WebAssembly objects follow a consistent lifecycle managed by the Store:

```mermaid
stateDiagram-v2
    [*] --> Created: Object created via API
    Created --> Stored: Added to StoreObjects
    Stored --> Referenced: StoreHandle created
    Referenced --> Accessed: get() or get_mut()
    Accessed --> Referenced
    Referenced --> Dropped: StoreHandle dropped
    Stored --> [*]: Store dropped
```

Objects remain alive as long as:
- The Store exists
- At least one StoreHandle references them (for user-facing objects)

Sources: [lib/vm/src/store.rs:142-301]()

### Module to Instance Flow

```mermaid
flowchart LR
    WasmBytes["WebAssembly\nBytes"] --> |"Module::new()"| Module["Module\n(Compiled)"]
    Module --> |"can be reused"| Module
    Module --> |"Instance::new()"| Instance1["Instance 1"]
    Module --> |"Instance::new()"| Instance2["Instance 2"]
    Module --> |"Instance::new()"| Instance3["Instance 3"]
    
    Store["Store"] --> |"manages"| Instance1
    Store --> |"manages"| Instance2
    Store --> |"manages"| Instance3
```

Key points:
- A `Module` can be instantiated multiple times
- Each `Instance` is independent with its own state
- All `Instance` objects for a Module must use the same `Store` (or different Stores)
- The `Module` is cheaply clonable (uses `Arc` internally)

Sources: [lib/api/src/lib.rs:40-65](), [lib/compiler/src/engine/artifact.rs:816-898]()

### Store and Multi-Instance Isolation

Different Stores provide complete isolation:

```mermaid
graph TB
    subgraph Store1["Store 1"]
        M1["Module A"] --> I1A["Instance A1"]
        M1 --> I1B["Instance A2"]
    end
    
    subgraph Store2["Store 2"]
        M2["Module B"] --> I2A["Instance B1"]
        M2 --> I2B["Instance B2"]
    end
    
    I1A -.X.- I2A
    I1B -.X.- I2B
    
    style I1A fill:#e1f5ff
    style I1B fill:#e1f5ff
    style I2A fill:#ffe1e1
    style I2B fill:#ffe1e1
```

Objects from different Stores cannot interact:
- Attempting to use a `StoreHandle` with the wrong Store causes a panic
- Each Store has a unique `StoreId` for verification
- This prevents accidental data corruption and ensures proper isolation

Sources: [lib/vm/src/store.rs:90-98](), [lib/vm/src/store.rs:185-198]()

## Advanced Topics

### MaybeInstanceOwned

The `MaybeInstanceOwned<T>` enum handles objects that may be owned by either the host or an instance:

```mermaid
classDiagram
    class MaybeInstanceOwned~T~ {
        <<enumeration>>
        Host(Box~UnsafeCell~T~~)
        Instance(NonNull~T~)
        +as_ptr() NonNull~T~
    }
```

- **Host**: Object allocated by the host and stored in the Store
- **Instance**: Object stored inline in the `VMContext` of an instance

This allows efficient access to instance-defined objects while supporting host-defined imports.

Sources: [lib/vm/src/store.rs:306-322]()

### Thread Safety and Shared Objects

While most objects are single-threaded, Wasmer supports shared memories for multi-threaded WebAssembly:

- `VMOwnedMemory`: Single-threaded memory
- `VMSharedMemory`: Thread-safe memory with `Arc<RwLock>` and thread conditions

The Store itself is not thread-safe and should not be shared between threads. For concurrent execution, use separate Stores per thread.

Sources: [lib/vm/src/memory.rs:435-444]()

## Compilation Process

### Engine and Compiler Backends

The compilation process begins with the Wasmer `Engine`, which manages compilation of WebAssembly modules. The Engine uses one of several compiler backends, each with different tradeoffs:

- **Singlepass**: Offers the fastest compilation time but generates less optimized code
- **Cranelift**: Provides a balance between compilation speed and runtime performance
- **LLVM**: Generates highly optimized code at the cost of longer compilation times

```mermaid
classDiagram
    class Engine {
        +compiler: Option~Compiler~
        +features: Features
        +target: Target
        +new() Engine
        +headless() Engine
        +compile() Result~Artifact~
        +deserialize() Result~Artifact~
    }
    
    class Compiler {
        <<interface>>
        +compile_module()
        +validate_module()
    }
    
    class Artifact {
        -id: ArtifactId
        -artifact: ArtifactBuildVariant
        -allocated: Option~AllocatedArtifact~
        +instantiate()
        +serialize()
    }
    
    Engine --> Compiler : uses
    Engine --> Artifact : produces
```

Sources: [lib/compiler/src/engine/inner.rs:38-193](), [lib/compiler/src/engine/artifact.rs:100-110]()

### Parsing and Validation

Before compilation, the WebAssembly binary is parsed and validated to ensure it conforms to the WebAssembly specification. This involves:

1. Verifying the binary format
2. Checking function signatures
3. Validating instruction sequences
4. Ensuring correct memory and table accesses

```mermaid
flowchart LR
    Binary["WebAssembly Binary"] --> Parser["Parser"]
    Parser --> Validator["Validator"]
    Validator --> Valid["Valid Module"] 
    Valid --> Compiler["Compiler"]
    Validator --> |"Invalid"| Error["Compilation Error"]
```

Sources: [lib/compiler/src/engine/inner.rs:172-175](), [lib/compiler/src/artifact_builders/artifact_builder.rs:71]()

### Artifact Creation

The compilation process produces an `Artifact`, which contains the compiled code and associated metadata:

```mermaid
classDiagram
    class Artifact {
        -id: ArtifactId
        -artifact: ArtifactBuildVariant
        -allocated: Option~AllocatedArtifact~
    }
    
    class AllocatedArtifact {
        -finished_functions: BoxedSlice~FunctionBodyPtr~
        -finished_function_call_trampolines: BoxedSlice~VMTrampoline~
        -finished_dynamic_function_trampolines: BoxedSlice~FunctionBodyPtr~
        -signatures: BoxedSlice~VMSharedSignatureIndex~
    }
    
    class ArtifactBuildVariant {
        <<enumeration>>
        Plain(ArtifactBuild)
        Archived(ArtifactBuildFromArchive)
    }
    
    Artifact "1" --> "0..1" AllocatedArtifact : contains
    Artifact "1" --> "1" ArtifactBuildVariant : contains
```

An `Artifact` contains:

- Compiled function bodies
- Trampolines for function calls
- Signature information
- Memory and table styles
- Data initializers for memories
- Function metadata for debugging

Note that an `Artifact` may not be allocated (`allocated` field is `None`) when it's cross-compiled for a different architecture than the host.

Sources: [lib/compiler/src/engine/artifact.rs:100-110](), [lib/compiler/src/engine/artifact.rs:51-68]()

## Module Instantiation

### Instantiation Process

Once an `Artifact` is created, it can be instantiated to create a running `Instance` of the WebAssembly module:

```mermaid
flowchart TD
    Artifact["Artifact"] --> |"instantiate()"| Instance["Instance"]
    ImportsObj["Import Object"] --> |"resolve imports"| Instance
    Instance --> |"create"| VMMemory["Memories"]
    Instance --> |"create"| VMTable["Tables"]
    Instance --> |"create"| VMGlobal["Globals"]
    Instance --> |"initialize"| Memory["Initialize Memory"]
    Instance --> |"execute"| StartFn["Start Function"]
```

The instantiation process involves:

1. Resolving imports from the provided import object
2. Creating memories, tables, and globals
3. Initializing memory with data from the module
4. Executing the start function if present

Sources: [lib/compiler/src/engine/artifact.rs:816-898](), [lib/vm/src/instance/mod.rs:343-382]()

### Instance Structure

The `Instance` contains all the runtime state for a WebAssembly module:

```mermaid
classDiagram
    class Instance {
        -module: Arc~ModuleInfo~
        -context: *StoreObjects
        -memories: BoxedSlice~VMMemory~
        -tables: BoxedSlice~VMTable~
        -globals: BoxedSlice~VMGlobal~
        -functions: BoxedSlice~FunctionBodyPtr~
        -vmctx: VMContext
    }
    
    class VMContext {
        <<dynamically-sized>>
        // Runtime context accessed by compiled code
    }
    
    Instance --> VMContext : contains
```

The `VMContext` is a special structure that compiled code accesses directly. It contains pointers to memories, tables, globals, and other resources needed by the running code.

Sources: [lib/vm/src/instance/mod.rs:54-103](), [lib/vm/src/vmcontext.rs:19-52]()

## Memory and Table Management

### WebAssembly Memory

WebAssembly modules use linear memory, represented in Wasmer by the `VMMemory` type:

```mermaid
classDiagram
    class VMMemory {
        +ty() MemoryType
        +size() Pages
        +grow(delta: Pages) Result~Pages~
        +vmmemory() VMMemoryDefinition
    }
    
    class LinearMemory {
        <<interface>>
        +ty() MemoryType
        +size() Pages
        +grow(delta: Pages) Result~Pages~
        +vmmemory() VMMemoryDefinition
    }
    
    class VMOwnedMemory {
        -mmap: WasmMmap
        -config: VMMemoryConfig
    }
    
    class VMSharedMemory {
        -mmap: Rc~RwLock~WasmMmap~~
        -config: VMMemoryConfig
        -conditions: ThreadConditions
    }
    
    VMMemory --> LinearMemory : contains
    LinearMemory <|-- VMOwnedMemory : implements
    LinearMemory <|-- VMSharedMemory : implements
```

Wasmer supports two memory styles:

1. **Dynamic**: Memory that can be resized and moved
2. **Static**: Memory where the maximum size is allocated upfront

And two memory implementations:

1. **VMOwnedMemory**: Non-shared memory owned by a single instance
2. **VMSharedMemory**: Memory that can be shared between instances

Sources: [lib/vm/src/memory.rs:194-202](), [lib/vm/src/memory.rs:435-444](), [lib/types/src/memory.rs:16-35]()

### WebAssembly Tables

Tables are used for indirect function calls and reference types:

```mermaid
classDiagram
    class VMTable {
        -vec: Vec~RawTableElement~
        -maximum: Option~u32~
        -table: TableType
        -style: TableStyle
        +ty() TableType
        +size() u32
        +grow(delta: u32, init_value: TableElement) Option~u32~
        +get(index: u32) Option~TableElement~
        +set(index: u32, reference: TableElement) Result~~
    }
    
    class TableElement {
        <<enumeration>>
        ExternRef(Option~VMExternRef~)
        FuncRef(Option~VMFuncRef~)
    }
    
    VMTable --> TableElement : contains
```

Tables store either function references (`FuncRef`) or external references (`ExternRef`) and can be accessed and modified by WebAssembly code.

Sources: [lib/vm/src/table.rs:71-84](), [lib/vm/src/table.rs:21-27]()

## Function Execution

When a WebAssembly function is called, the native code generated by the compiler is executed:

```mermaid
flowchart LR
    Call["Function Call"] --> |"Find Function"| FunctionBody["Function Body"]
    FunctionBody --> |"Execute"| VMContext["VMContext"]
    VMContext --> |"Access"| Memory["Memory"]
    VMContext --> |"Access"| Table["Table"]
    VMContext --> |"Access"| Global["Global"]
    VMContext --> |"Call"| HostFunction["Host Function"]
    HostFunction --> |"Return"| VMContext
    VMContext --> |"Return"| Result["Result"]
```

Key aspects of function execution:

1. The function code accesses the `VMContext` to interact with module resources
2. Memory operations use direct pointer access for efficiency
3. Table operations check bounds and handle references
4. Host function calls go through trampolines to convert between calling conventions
5. Library functions provide common operations like memory management and floating-point math

Sources: [lib/vm/src/instance/mod.rs:343-382](), [lib/vm/src/libcalls.rs:153-167](), [lib/vm/src/vmcontext.rs:361-389]()

## Serialization and Caching

Wasmer supports serializing compiled modules to improve startup time:

```mermaid
flowchart TD
    Artifact["Artifact"] --> |"serialize()"| Bytes["Serialized Bytes"]
    Bytes --> |"Save"| File["File"]
    File --> |"Load"| Bytes
    Bytes --> |"deserialize()"| Artifact
    Artifact --> |"instantiate()"| Instance["Instance"]
```

This enables:

1. **Headless mode**: Running without a compiler by using pre-compiled modules
2. **Caching**: Avoiding recompilation of frequently used modules
3. **Cross-compilation**: Compiling on one machine and running on another

Sources: [lib/compiler/src/engine/artifact.rs:205-228](), [lib/compiler/src/engine/inner.rs:208-228]()

## Advanced Features

### Cross-Compilation

Wasmer supports compiling modules for different target architectures:

```mermaid
flowchart LR
    Source["WebAssembly Binary"] --> |"Compile for Target"| Artifact["Cross-Compiled Artifact"]
    Artifact --> |"Serialize"| File["Serialized File"]
    File --> |"Transfer"| TargetSystem["Target System"]
    TargetSystem --> |"Deserialize"| DeserializedArtifact["Deserialized Artifact"]
    DeserializedArtifact --> |"Instantiate"| Instance["Instance"]
```

When an `Artifact` is cross-compiled, its `allocated` field is `None`, indicating it can't be executed on the current host but can be serialized and transferred to the target system.

Sources: [lib/compiler/src/engine/artifact.rs:293-299]()

### Headless Mode

Wasmer supports a "headless" mode where the Engine has no compiler:

```mermaid
flowchart LR
    HeadlessEngine["Headless Engine"] --> |"deserialize()"| Artifact["Artifact"]
    Artifact --> |"instantiate()"| Instance["Instance"]
```

This reduces binary size and startup time since no compiler code is needed, making it ideal for production environments where modules are pre-compiled.

Sources: [lib/compiler/src/engine/inner.rs:118-140]()

## Conclusion

This document has covered the key aspects of WebAssembly module compilation and execution in Wasmer. The process involves:

1. Parsing and validating a WebAssembly binary
2. Compiling the module to native code using one of the available backends
3. Creating an `Artifact` containing the compiled code and metadata
4. Instantiating the `Artifact` to create a running `Instance`
5. Executing functions within the `Instance`

Wasmer's modular design allows for different compilation backends, memory implementations, and execution modes, making it adaptable to various use cases from development to production.

Sources: [lib/api/src/lib.rs:28-65](), [lib/compiler/src/engine/artifact.rs:100-494](), [lib/vm/src/instance/mod.rs:54-103]()

---

# Page: VM and Runtime Internals

# VM and Runtime Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/lib.rs](lib/api/src/lib.rs)
- [lib/compiler/src/engine/mod.rs](lib/compiler/src/engine/mod.rs)
- [lib/types/src/value.rs](lib/types/src/value.rs)
- [lib/vm/src/export.rs](lib/vm/src/export.rs)
- [lib/vm/src/imports.rs](lib/vm/src/imports.rs)
- [lib/vm/src/store.rs](lib/vm/src/store.rs)

</details>



This document describes the low-level VM runtime layer (`wasmer-vm`) that provides the foundational abstractions for executing WebAssembly code. The `wasmer-vm` crate sits below the high-level API and provides direct access to VM data structures, memory management, trap handling, and execution contexts.

For information about the higher-level Engine and Artifact compilation pipeline, see [Engine and Artifact System](#2.1). For details on the Module, Store, and Instance abstractions at the API level, see [Module, Store, and Instance](#2.2). For WebAssembly type system abstractions, see [Type System and Externals](#2.4).

## VM Layer Architecture

The `wasmer-vm` crate provides the runtime infrastructure that bridges compiled WebAssembly code with the host environment. It manages execution contexts, runtime state, memory, and handles to VM objects.

**VM Runtime Components Overview**

```mermaid
graph TB
    subgraph "High-Level API Layer"
        Module["Module"]
        Instance["Instance"]
        Store["Store"]
    end
    
    subgraph "wasmer-vm Layer"
        StoreObjects["StoreObjects<br/>Runtime state container"]
        VMInstance["VMInstance<br/>Instance data"]
        VMContext["VMContext<br/>Execution context"]
        
        subgraph "VM Object Types"
            VMFunction["VMFunction"]
            VMMemory["VMMemory"]
            VMTable["VMTable"]
            VMGlobal["VMGlobal"]
            VMTag["VMTag"]
            VMExternObj["VMExternObj"]
        end
        
        subgraph "Handle System"
            StoreHandle["StoreHandle<T><br/>Context-tracked handle"]
            InternalStoreHandle["InternalStoreHandle<T><br/>Internal-only handle"]
        end
    end
    
    subgraph "Compiled Code"
        NativeCode["Native Machine Code<br/>JIT/AOT compiled functions"]
    end
    
    Store --> StoreObjects
    Instance --> VMInstance
    
    StoreObjects --> VMFunction
    StoreObjects --> VMMemory
    StoreObjects --> VMTable
    StoreObjects --> VMGlobal
    StoreObjects --> VMTag
    StoreObjects --> VMExternObj
    
    StoreHandle --> StoreObjects
    InternalStoreHandle --> StoreObjects
    
    VMInstance --> VMContext
    VMContext --> VMFunction
    VMContext --> VMMemory
    VMContext --> VMTable
    VMContext --> VMGlobal
    
    NativeCode --> VMContext
```

Sources: [lib/vm/src/store.rs:1-343](), [lib/vm/src/export.rs:1-66]()

## StoreObjects and Runtime State Management

The `StoreObjects` struct is the central container for all VM runtime objects. It maintains separate vectors for each type of VM object and provides type-safe access through the handle system.

**StoreObjects Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `StoreId` | Unique identifier for this store |
| `memories` | `Vec<VMMemory>` | Linear memory instances |
| `tables` | `Vec<VMTable>` | Table instances |
| `globals` | `Vec<VMGlobal>` | Global variable instances |
| `functions` | `Vec<VMFunction>` | Function instances |
| `instances` | `Vec<VMInstance>` | Module instances |
| `extern_objs` | `Vec<VMExternObj>` | External object references |
| `exceptions` | `Vec<VMExceptionObj>` | Exception objects |
| `tags` | `Vec<VMTag>` | Tag definitions |
| `function_environments` | `Vec<VMFunctionEnvironment>` | Function environment data |

The `StoreObject` trait [lib/vm/src/store.rs:9-17]() provides a uniform interface for accessing objects within a `StoreObjects` container. Each VM type implements this trait, defining how to retrieve its corresponding vector.

**StoreObject Trait Implementation Pattern**

```mermaid
graph LR
    StoreObject["StoreObject trait"]
    
    VMFunction["VMFunction<br/>impl StoreObject"]
    VMTable["VMTable<br/>impl StoreObject"]
    VMMemory["VMMemory<br/>impl StoreObject"]
    VMGlobal["VMGlobal<br/>impl StoreObject"]
    VMInstance["VMInstance<br/>impl StoreObject"]
    
    StoreObject -.implements.-> VMFunction
    StoreObject -.implements.-> VMTable
    StoreObject -.implements.-> VMMemory
    StoreObject -.implements.-> VMGlobal
    StoreObject -.implements.-> VMInstance
    
    VMFunction --> StoreObjectsList["T::list(ctx) -> &Vec<T><br/>T::list_mut(ctx) -> &mut Vec<T>"]
    VMTable --> StoreObjectsList
    VMMemory --> StoreObjectsList
    VMGlobal --> StoreObjectsList
    VMInstance --> StoreObjectsList
```

Sources: [lib/vm/src/store.rs:9-44]()

## Handle System

The handle system provides safe, typed access to VM objects stored in `StoreObjects`. There are two types of handles with different safety guarantees:

### StoreHandle

`StoreHandle<T>` [lib/vm/src/store.rs:142-228]() tracks both the `StoreId` and the internal index. It performs context validation on every access, ensuring objects are never used with the wrong store.

**Key StoreHandle Operations**

| Method | Purpose |
|--------|---------|
| `new(ctx: &mut StoreObjects, val: T)` | Create new object and return handle |
| `get(&self, ctx: &StoreObjects) -> &T` | Get immutable reference (validates store ID) |
| `get_mut(&self, ctx: &mut StoreObjects) -> &mut T` | Get mutable reference (validates store ID) |
| `internal_handle(&self) -> InternalStoreHandle<T>` | Extract internal handle |
| `store_id(&self) -> StoreId` | Get associated store ID |

### InternalStoreHandle

`InternalStoreHandle<T>` [lib/vm/src/store.rs:230-301]() contains only the object index without tracking the store ID. This is more efficient but requires the caller to ensure correct store usage. It uses `NonZeroUsize` internally to optimize `Option<InternalStoreHandle<T>>` representation.

**Handle System Architecture**

```mermaid
graph TB
    subgraph "Public API"
        PublicAPI["User Code"]
    end
    
    subgraph "Handle Types"
        StoreHandle["StoreHandle&lt;T&gt;<br/>{id: StoreId, internal: InternalStoreHandle}"]
        InternalStoreHandle["InternalStoreHandle&lt;T&gt;<br/>{idx: NonZeroUsize}"]
    end
    
    subgraph "StoreObjects"
        StoreObjects["StoreObjects<br/>{id: StoreId, memories: Vec, tables: Vec, ...}"]
        Vector["Vec&lt;T&gt;<br/>Actual object storage"]
    end
    
    PublicAPI -->|"new/get/get_mut<br/>(validates StoreId)"| StoreHandle
    StoreHandle -->|"contains"| InternalStoreHandle
    InternalStoreHandle -->|"indexes into<br/>(idx - 1)"| Vector
    StoreObjects -->|"owns"| Vector
    
    StoreHandle -.->|"validates against"| StoreObjects
```

Sources: [lib/vm/src/store.rs:142-301]()

## VM Object Representations

### VMExtern

`VMExtern` [lib/vm/src/export.rs:15-30]() is an enum representing any value that can be imported or exported from a WebAssembly module. Each variant holds an `InternalStoreHandle` to the actual object.

```
VMExtern variants:
├── Function(InternalStoreHandle<VMFunction>)
├── Table(InternalStoreHandle<VMTable>)
├── Memory(InternalStoreHandle<VMMemory>)
├── Global(InternalStoreHandle<VMGlobal>)
└── Tag(InternalStoreHandle<VMTag>)
```

### VMFunction

`VMFunction` [lib/vm/src/export.rs:32-48]() represents a callable function, whether defined in WebAssembly or provided by the host.

**VMFunction Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `anyfunc` | `MaybeInstanceOwned<VMCallerCheckedAnyfunc>` | Function pointer and metadata for invocation |
| `signature` | `FunctionType` | Function signature for type checking |
| `kind` | `VMFunctionKind` | Calling convention identifier |
| `host_data` | `Box<dyn Any>` | Associated data for host functions |

The `anyfunc` field contains the `VMCallerCheckedAnyfunc` structure, which holds the actual function pointer and the `VMContext` pointer needed for invocation.

### VMTag

`VMTag` [lib/vm/src/export.rs:50-65]() represents an exception tag, currently the only supported tag kind in WebAssembly exceptions proposal.

Sources: [lib/vm/src/export.rs:1-66]()

## MaybeInstanceOwned Pattern

`MaybeInstanceOwned<T>` [lib/vm/src/store.rs:306-342]() is a critical abstraction that handles two scenarios for VM object storage:

1. **Host-defined objects**: Stored in a `Box<UnsafeCell<T>>`, owned by the host
2. **Instance-inline objects**: Stored inline within the `VMContext` of a module instance, referenced via `NonNull<T>`

**MaybeInstanceOwned Usage Pattern**

```mermaid
graph LR
    subgraph "Host Function"
        HostFunc["Host VMFunction"]
        HostData["MaybeInstanceOwned::Host<br/>Box&lt;UnsafeCell&lt;VMCallerCheckedAnyfunc&gt;&gt;"]
    end
    
    subgraph "Wasm Instance"
        WasmInst["VMInstance"]
        VMContext["VMContext<br/>(inline storage)"]
        InlineFunc["VMCallerCheckedAnyfunc<br/>(stored inline)"]
    end
    
    subgraph "Wasm Function"
        WasmFunc["Wasm VMFunction"]
        InstData["MaybeInstanceOwned::Instance<br/>NonNull&lt;VMCallerCheckedAnyfunc&gt;"]
    end
    
    HostFunc -->|"owns"| HostData
    WasmFunc -->|"references"| InstData
    InstData -.->|"points to"| InlineFunc
    VMContext -->|"contains"| InlineFunc
    WasmInst -->|"owns"| VMContext
```

This pattern allows uniform handling of host and Wasm objects while maintaining appropriate ownership semantics. The `as_ptr()` method [lib/vm/src/store.rs:315-321]() provides a unified way to access the underlying pointer regardless of ownership mode.

Sources: [lib/vm/src/store.rs:306-342]()

## Raw Value Representation

`RawValue` [lib/types/src/value.rs:3-88]() is a union type providing the low-level representation for all WebAssembly values. It uses a 16-byte union to accommodate all possible value types.

**RawValue Union Fields**

| Field | Type | Usage |
|-------|------|-------|
| `i32` | `i32` | 32-bit signed integer |
| `i64` | `i64` | 64-bit signed integer |
| `u32` | `u32` | 32-bit unsigned integer |
| `u64` | `u64` | 64-bit unsigned integer |
| `f32` | `f32` | 32-bit floating point |
| `f64` | `f64` | 64-bit floating point |
| `i128` | `i128` | 128-bit signed integer (V128) |
| `u128` | `u128` | 128-bit unsigned integer (V128) |
| `funcref` | `usize` | Function reference (table index) |
| `externref` | `usize` | External reference (object handle) |
| `exnref` | `u32` | Exception reference |
| `bytes` | `[u8; 16]` | Raw byte access |

The union is `#[repr(C)]` to ensure stable layout across the FFI boundary. All fields overlay the same 16 bytes, allowing reinterpretation between types.

### ValueType Trait

The `ValueType` trait [lib/types/src/value.rs:106-111]() marks types that are safe to copy directly into WebAssembly memory. Types implementing `ValueType` must be valid for all possible bit patterns.

**ValueType Safety Contract**

```
unsafe trait ValueType: Copy
├── Must be valid for ALL bit patterns
├── No references, enums with discriminants, or bool
├── Implements zero_padding_bytes() to prevent info leaks
└── Examples: i32, u64, f32, [u8; N], PhantomData<T>
```

The `zero_padding_bytes()` method [lib/types/src/value.rs:110]() zeros any uninitialized padding bytes before writing to Wasm memory, preventing information leakage from the host.

Sources: [lib/types/src/value.rs:1-143]()

## Import Resolution

The `Imports` structure [lib/vm/src/imports.rs:8-49]() holds resolved pointers to all imported items. During instantiation, host-provided imports are resolved and stored in this structure.

**Imports Structure**

```mermaid
graph LR
    subgraph "Imports"
        Imports["Imports"]
        Functions["functions: BoxedSlice&lt;FunctionIndex, VMFunctionImport&gt;"]
        Tables["tables: BoxedSlice&lt;TableIndex, VMTableImport&gt;"]
        Memories["memories: BoxedSlice&lt;MemoryIndex, VMMemoryImport&gt;"]
        Globals["globals: BoxedSlice&lt;GlobalIndex, VMGlobalImport&gt;"]
    end
    
    Imports --> Functions
    Imports --> Tables
    Imports --> Memories
    Imports --> Globals
    
    Functions --> VMFunctionImport["VMFunctionImport<br/>{body: FunctionBodyPtr, vmctx: *mut VMContext}"]
    Tables --> VMTableImport["VMTableImport<br/>{definition: *mut VMTableDefinition}"]
    Memories --> VMMemoryImport["VMMemoryImport<br/>{definition: *mut VMMemoryDefinition}"]
    Globals --> VMGlobalImport["VMGlobalImport<br/>{definition: *mut VMGlobalDefinition}"]
```

Each import variant contains raw pointers to the corresponding VM definition structures. These pointers are used by generated code to access imported items efficiently without indirection.

**Import Resolution Flow**

```mermaid
sequenceDiagram
    participant Host as Host Code
    participant API as High-Level API
    participant Resolver as Import Resolver
    participant Imports as Imports Structure
    participant VMContext as VMContext
    
    Host->>API: Provide host functions/memory/etc
    API->>Resolver: Resolve imports against module requirements
    Resolver->>Imports: Create VMFunctionImport/VMMemoryImport/etc
    Imports->>VMContext: Store import pointers in VMContext
    Note over VMContext: Generated code accesses imports<br/>via VMContext offsets
```

The `Imports::none()` constructor [lib/vm/src/imports.rs:41-48]() creates an empty import set for modules with no imports.

Sources: [lib/vm/src/imports.rs:1-50]()

## Global Variable Access

`StoreObjects` provides specialized methods for accessing and manipulating global variables [lib/vm/src/store.rs:119-139]():

**Global Variable Operations**

| Method | Purpose |
|--------|---------|
| `iter_globals(&self) -> Iter<VMGlobal>` | Iterate over all globals |
| `as_u128_globals(&self) -> Vec<u128>` | Export all global values as u128 |
| `set_global_unchecked(&self, idx: usize, val: u128)` | Set global value by index |

These methods enable efficient snapshotting and restoration of global state, which is used by journaling systems and state serialization mechanisms. The `as_u128_globals()` method reads all global values as 128-bit integers (the maximum size), and `set_global_unchecked()` writes them back. The "unchecked" suffix indicates the caller must ensure type compatibility.

Sources: [lib/vm/src/store.rs:119-139]()

## Memory Safety and Trap Handling

The VM layer provides trap handling infrastructure referenced in [lib/compiler/src/engine/mod.rs:7-26](). When WebAssembly code triggers a trap (e.g., division by zero, out-of-bounds access, unreachable instruction), the trap handler catches the signal and converts it into a structured error.

**Trap Handling Architecture**

```mermaid
graph TB
    WasmCode["WebAssembly Code<br/>(JIT/AOT compiled)"]
    TrapSite["Trap Site<br/>(div by zero, OOB, etc)"]
    SignalHandler["Signal Handler<br/>(OS-level)"]
    TrapHandler["TrapHandler<br/>(lib/compiler/src/engine/trap.rs)"]
    Error["Structured Error<br/>(RuntimeError)"]
    
    WasmCode --> TrapSite
    TrapSite -->|"triggers signal<br/>(SIGSEGV, SIGFPE, etc)"| SignalHandler
    SignalHandler --> TrapHandler
    TrapHandler -->|"converts to"| Error
    Error -->|"propagates to"| UserCode["User Code"]
```

The trap handler maintains metadata about trap sites in the generated code, allowing it to provide detailed error messages including the function name, instruction offset, and trap reason.

Sources: [lib/compiler/src/engine/mod.rs:1-37]()

## Thread Safety and Synchronization

The `StoreObjects` structure is not thread-safe by default. Multi-threaded access requires external synchronization. The `get_2_mut()` method [lib/vm/src/store.rs:100-117]() provides a safe way to get two mutable references to different objects simultaneously, with runtime panic if the handles point to the same object:

```rust
// From lib/vm/src/store.rs:100-117
pub fn get_2_mut<T: StoreObject>(
    &mut self,
    a: InternalStoreHandle<T>,
    b: InternalStoreHandle<T>,
) -> (&mut T, &mut T)
```

This pattern is used when VM operations need to modify multiple objects atomically, such as during function calls that access both a function and its associated memory.

Sources: [lib/vm/src/store.rs:100-117]()

## Summary

The `wasmer-vm` crate provides the low-level runtime infrastructure for WebAssembly execution:

- **StoreObjects**: Central container for all runtime objects with type-safe vector storage
- **Handle System**: Two-tier handle system with `StoreHandle` (context-tracked) and `InternalStoreHandle` (index-only)
- **VM Object Types**: `VMFunction`, `VMMemory`, `VMTable`, `VMGlobal`, `VMTag` represent executable resources
- **MaybeInstanceOwned**: Pattern for unified handling of host-owned vs instance-inline objects
- **RawValue**: Low-level union type for WebAssembly value representation
- **Imports**: Structure holding resolved import pointers for efficient access
- **Trap Handling**: Signal-based trap conversion to structured errors

These components form the foundation upon which the higher-level Store, Module, and Instance abstractions are built.

---

# Page: Type System and Externals

# Type System and Externals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/lib.rs](lib/api/src/lib.rs)
- [lib/compiler/src/engine/mod.rs](lib/compiler/src/engine/mod.rs)
- [lib/types/src/value.rs](lib/types/src/value.rs)
- [lib/vm/src/export.rs](lib/vm/src/export.rs)
- [lib/vm/src/imports.rs](lib/vm/src/imports.rs)
- [lib/vm/src/store.rs](lib/vm/src/store.rs)

</details>



This document describes Wasmer's WebAssembly type system and the external value types (Externs) that can be imported into or exported from WebAssembly modules. It covers the core primitive types, the `Extern` abstraction, and how functions, memories, tables, globals, and tags are represented at both the API level and VM level.

For information about how these types are used during module instantiation and runtime state management, see [Module, Store, and Instance](#2.2). For details on how functions are compiled and executed, see [Compiler Backends](#3).

## WebAssembly Type System Overview

WebAssembly has a minimal type system consisting of four numeric types (`i32`, `i64`, `f32`, `f64`) and reference types (`funcref`, `externref`, `exnref`). Wasmer represents these types at multiple abstraction levels:

1. **`wasmer_types::Type`** - High-level type enumeration used in the API
2. **`RawValue`** - Raw union representation for storing values
3. **`ValueType` trait** - Marker trait for types that can safely cross the Wasm boundary

**Type System Layers**

```mermaid
graph TB
    subgraph "API Layer"
        Value["Value enum<br/>(wasmer::Value)"]
        Type["Type enum<br/>(wasmer_types::Type)"]
    end
    
    subgraph "Type Definitions"
        FunctionType["FunctionType<br/>params + results"]
        MemoryType["MemoryType<br/>min/max pages"]
        TableType["TableType<br/>element type + limits"]
        GlobalType["GlobalType<br/>value type + mutability"]
    end
    
    subgraph "Low-Level Representation"
        RawValue["RawValue union<br/>i32/i64/f32/f64/funcref/etc"]
        ValueTypeTrait["ValueType trait<br/>safe memory representation"]
    end
    
    Value --> Type
    Value --> RawValue
    
    FunctionType --> Type
    MemoryType -.-> Type
    TableType --> Type
    GlobalType --> Type
    
    RawValue --> ValueTypeTrait
```

Sources: [lib/api/src/lib.rs:134-143](), [lib/types/src/value.rs:1-143]()

### RawValue and ValueType

The `RawValue` union provides a 16-byte raw representation of WebAssembly values that can hold any Wasm type:

[lib/types/src/value.rs:7-22]()

The `ValueType` trait ensures type safety when transferring data between the host and guest:

```mermaid
graph LR
    ValueTypeTrait["ValueType trait"]
    
    Primitives["Primitive types<br/>i32, i64, f32, f64<br/>u32, u64, i128, u128"]
    Arrays["Arrays<br/>[T; N]"]
    PhantomData["PhantomData&lt;T&gt;"]
    
    ValueTypeTrait --> Primitives
    ValueTypeTrait --> Arrays
    ValueTypeTrait --> PhantomData
    
    Note["Safety: Must be valid<br/>for all bit patterns"]
    
    ValueTypeTrait -.-> Note
```

Sources: [lib/types/src/value.rs:89-142]()

The `ValueType` trait has a critical safety requirement: implementing types must be valid for all bit patterns, which excludes types like `bool`, enums, and references. It also provides `zero_padding_bytes()` to prevent information leaks into the sandbox.

## Extern Types

An `Extern` is a value that can be imported into or exported from a WebAssembly module. Wasmer defines two parallel `Extern` representations:

1. **`wasmer::Extern`** - High-level API type (in `lib/api`)
2. **`wasmer_vm::VMExtern`** - Low-level VM representation (in `lib/vm`)

**VMExtern Enumeration**

```mermaid
graph TB
    VMExtern["VMExtern enum"]
    
    Function["Function<br/>InternalStoreHandle&lt;VMFunction&gt;"]
    Table["Table<br/>InternalStoreHandle&lt;VMTable&gt;"]
    Memory["Memory<br/>InternalStoreHandle&lt;VMMemory&gt;"]
    Global["Global<br/>InternalStoreHandle&lt;VMGlobal&gt;"]
    Tag["Tag<br/>InternalStoreHandle&lt;VMTag&gt;"]
    
    VMExtern --> Function
    VMExtern --> Table
    VMExtern --> Memory
    VMExtern --> Global
    VMExtern --> Tag
    
    StoreObjects["StoreObjects<br/>Manages all VM objects"]
    
    Function -.-> StoreObjects
    Table -.-> StoreObjects
    Memory -.-> StoreObjects
    Global -.-> StoreObjects
    Tag -.-> StoreObjects
```

Sources: [lib/vm/src/export.rs:13-30](), [lib/vm/src/store.rs:46-59]()

Each `VMExtern` variant wraps an `InternalStoreHandle` pointing to the actual VM object stored in `StoreObjects`.

## Functions

Functions are the most complex extern type, supporting both WebAssembly-defined functions and host-defined functions.

### VMFunction Structure

[lib/vm/src/export.rs:32-48]()

**Function Representation**

```mermaid
graph TB
    VMFunction["VMFunction"]
    
    Anyfunc["anyfunc<br/>MaybeInstanceOwned&lt;VMCallerCheckedAnyfunc&gt;<br/>Function pointer + signature check"]
    Signature["signature<br/>FunctionType<br/>Type signature for validation"]
    Kind["kind<br/>VMFunctionKind<br/>Calling convention"]
    HostData["host_data<br/>Box&lt;dyn Any&gt;<br/>Host function state"]
    
    VMFunction --> Anyfunc
    VMFunction --> Signature
    VMFunction --> Kind
    VMFunction --> HostData
    
    MaybeOwned["MaybeInstanceOwned&lt;T&gt;"]
    HostBox["Host(Box&lt;UnsafeCell&lt;T&gt;&gt;)<br/>Host-owned data"]
    InstancePtr["Instance(NonNull&lt;T&gt;)<br/>VMContext inline data"]
    
    Anyfunc --> MaybeOwned
    MaybeOwned --> HostBox
    MaybeOwned --> InstancePtr
```

Sources: [lib/vm/src/export.rs:32-48](), [lib/vm/src/store.rs:306-322]()

The `MaybeInstanceOwned<T>` enum distinguishes between:
- **Host functions**: Data owned by the host in a `Box`
- **Instance functions**: Data stored inline within the module's `VMContext`

### Function Types

Function signatures are represented by `FunctionType` from `wasmer_types`, which contains:
- Parameter types (Vec of `Type`)
- Result types (Vec of `Type`)

This is used for signature validation during imports/exports and for type-checking function calls.

Sources: [lib/vm/src/export.rs:39-40](), [lib/api/src/lib.rs:178-204]()

## Memories

WebAssembly linear memories are represented by `VMMemory` at the VM level. The API provides access to memory through the `Memory` type, which allows reading and writing bytes within the sandbox boundary.

**Memory Type Specification**

| Field | Type | Description |
|-------|------|-------------|
| `minimum` | `Pages` | Minimum memory size in 64KB pages |
| `maximum` | `Option<Pages>` | Optional maximum memory size |
| `shared` | `bool` | Whether memory is shared between threads |

Memories are stored in `StoreObjects.memories` and accessed via `InternalStoreHandle<VMMemory>`.

Sources: [lib/vm/src/store.rs:50](), [lib/api/src/lib.rs:206-213]()

## Globals

Globals are WebAssembly variables that can be either mutable or immutable and hold a single `Value`.

**Global Type Specification**

| Field | Type | Description |
|-------|------|-------------|
| `ty` | `Type` | The value type (i32, i64, f32, f64, v128, etc.) |
| `mutability` | `Mutability` | `Const` or `Var` |

```mermaid
graph LR
    VMGlobal["VMGlobal"]
    GlobalType["GlobalType"]
    Mutability["Mutability"]
    
    ValueType["Type<br/>I32/I64/F32/F64/V128/etc"]
    Const["Const<br/>Immutable"]
    Var["Var<br/>Mutable"]
    
    VMGlobal --> GlobalType
    GlobalType --> ValueType
    GlobalType --> Mutability
    
    Mutability --> Const
    Mutability --> Var
```

Sources: [lib/vm/src/store.rs:52](), [lib/api/src/lib.rs:215-218]()

Globals are stored in `StoreObjects.globals` and can be iterated or accessed individually. The `StoreObjects` type provides helper methods for bulk operations on globals ([lib/vm/src/store.rs:119-139]()).

## Tables

Tables are indexed arrays of reference types (typically `funcref` or `externref`). They enable indirect function calls and storing references to external objects.

**Table Type Specification**

| Field | Type | Description |
|-------|------|-------------|
| `ty` | `Type` | Element type (funcref, externref, etc.) |
| `minimum` | `u32` | Minimum number of elements |
| `maximum` | `Option<u32>` | Optional maximum number of elements |

Tables are stored in `StoreObjects.tables` and accessed via `InternalStoreHandle<VMTable>`.

Sources: [lib/vm/src/store.rs:51](), [lib/api/src/lib.rs:220-222]()

## Tags and Exceptions

Tags (formerly called "exception types") are a recent WebAssembly proposal for exception handling. In Wasmer, they are represented by `VMTag`.

[lib/vm/src/export.rs:50-65]()

**VMTag Structure**

```mermaid
graph LR
    VMTag["VMTag"]
    Kind["kind<br/>TagKind"]
    Signature["signature<br/>FunctionType"]
    
    VMTag --> Kind
    VMTag --> Signature
    
    Exception["Exception<br/>(Currently only variant)"]
    
    Kind --> Exception
```

Sources: [lib/vm/src/export.rs:50-65]()

The `TagKind` enum currently only supports `Exception`, but is designed to be extensible for future tag types. The signature field defines the types of values carried by the exception.

## Store Handles and Type Management

All VM objects (functions, memories, tables, globals, tags) are managed by the `Store` through handle-based indirection. This provides:

1. **Memory safety**: Objects cannot outlive their store
2. **Store isolation**: Objects from different stores cannot be mixed
3. **Efficient access**: Handles are lightweight indices

**Handle Type Hierarchy**

```mermaid
graph TB
    subgraph "Handle Types"
        StoreHandle["StoreHandle&lt;T&gt;<br/>Tracks store ID + index"]
        InternalStoreHandle["InternalStoreHandle&lt;T&gt;<br/>Index only (within store)"]
    end
    
    subgraph "Store Management"
        StoreObjects["StoreObjects"]
        Functions["functions: Vec&lt;VMFunction&gt;"]
        Tables["tables: Vec&lt;VMTable&gt;"]
        Memories["memories: Vec&lt;VMMemory&gt;"]
        Globals["globals: Vec&lt;VMGlobal&gt;"]
        Tags["tags: Vec&lt;VMTag&gt;"]
        Instances["instances: Vec&lt;VMInstance&gt;"]
        ExternObjs["extern_objs: Vec&lt;VMExternObj&gt;"]
    end
    
    subgraph "Trait"
        StoreObject["StoreObject trait<br/>list() / list_mut()"]
    end
    
    StoreHandle --> InternalStoreHandle
    StoreHandle --> StoreObjects
    
    InternalStoreHandle --> StoreObjects
    
    StoreObjects --> Functions
    StoreObjects --> Tables
    StoreObjects --> Memories
    StoreObjects --> Globals
    StoreObjects --> Tags
    StoreObjects --> Instances
    StoreObjects --> ExternObjs
    
    VMFunction -.implements.-> StoreObject
    VMTable -.implements.-> StoreObject
    VMMemory -.implements.-> StoreObject
    VMGlobal -.implements.-> StoreObject
    VMTag -.implements.-> StoreObject
```

Sources: [lib/vm/src/store.rs:142-228](), [lib/vm/src/store.rs:230-301]()

### StoreHandle vs InternalStoreHandle

**`StoreHandle<T>`** ([lib/vm/src/store.rs:142-228]()):
- Contains a `StoreId` to verify correct store usage
- Contains an `InternalStoreHandle<T>` for the actual index
- Used at API boundaries to enforce store safety
- Cloneable and hashable

**`InternalStoreHandle<T>`** ([lib/vm/src/store.rs:230-301]()):
- Contains only a `NonZeroUsize` index (1-based)
- Used within objects already owned by a store
- Smaller size (uses `NonZero` for `Option` optimization)
- Copy type for efficiency

### StoreObject Trait

The `StoreObject` trait ([lib/vm/src/store.rs:9-44]()) provides a uniform interface for accessing object vectors in `StoreObjects`:

```rust
pub trait StoreObject: Sized {
    fn list(ctx: &StoreObjects) -> &Vec<Self>;
    fn list_mut(ctx: &mut StoreObjects) -> &mut Vec<Self>;
}
```

This trait is implemented for all VM object types: `VMFunction`, `VMTable`, `VMMemory`, `VMGlobal`, `VMInstance`, `VMExternObj`, `VMExceptionObj`, `VMTag`, and `VMFunctionEnvironment`.

Sources: [lib/vm/src/store.rs:9-44]()

## Import and Export Type Resolution

When instantiating a WebAssembly module, imports must be resolved to concrete VM objects, and exports must be extracted from the instance.

**Import Resolution Process**

```mermaid
graph TB
    ImportAPI["imports! macro<br/>High-level API"]
    Imports["Imports struct"]
    
    FunctionImports["functions<br/>BoxedSlice&lt;FunctionIndex, VMFunctionImport&gt;"]
    TableImports["tables<br/>BoxedSlice&lt;TableIndex, VMTableImport&gt;"]
    MemoryImports["memories<br/>BoxedSlice&lt;MemoryIndex, VMMemoryImport&gt;"]
    GlobalImports["globals<br/>BoxedSlice&lt;GlobalIndex, VMGlobalImport&gt;"]
    
    ImportAPI --> Imports
    Imports --> FunctionImports
    Imports --> TableImports
    Imports --> MemoryImports
    Imports --> GlobalImports
    
    VMFunctionImport["VMFunctionImport<br/>body + vmctx pointers"]
    VMTableImport["VMTableImport<br/>definition pointer"]
    VMMemoryImport["VMMemoryImport<br/>definition pointer"]
    VMGlobalImport["VMGlobalImport<br/>definition pointer"]
    
    FunctionImports -.resolves to.-> VMFunctionImport
    TableImports -.resolves to.-> VMTableImport
    MemoryImports -.resolves to.-> VMMemoryImport
    GlobalImports -.resolves to.-> VMGlobalImport
```

Sources: [lib/vm/src/imports.rs:1-49](), [lib/api/src/lib.rs:145-159]()

The `Imports` struct ([lib/vm/src/imports.rs:8-49]()) contains resolved pointers to VM import structures:
- `VMFunctionImport`: Function body pointer and `vmctx` pointer
- `VMTableImport`: Pointer to table definition
- `VMMemoryImport`: Pointer to memory definition  
- `VMGlobalImport`: Pointer to global definition

These pointers are used by the compiled WebAssembly code to access imported functionality.

**Export Extraction Process**

```mermaid
graph LR
    Instance["Instance"]
    Exports["instance.exports<br/>Exports API"]
    
    GetFunction["get_function()<br/>get_typed_function()"]
    GetMemory["get_memory()"]
    GetTable["get_table()"]
    GetGlobal["get_global()"]
    
    Function["Function / TypedFunction"]
    Memory["Memory"]
    Table["Table"]
    Global["Global"]
    
    Instance --> Exports
    Exports --> GetFunction
    Exports --> GetMemory
    Exports --> GetTable
    Exports --> GetGlobal
    
    GetFunction --> Function
    GetMemory --> Memory
    GetTable --> Table
    GetGlobal --> Global
```

Sources: [lib/api/src/lib.rs:161-174]()

The `Exports` API provides typed accessors that return high-level API types (`Function`, `Memory`, `Table`, `Global`) wrapping the underlying VM handles. Type checking is performed to ensure the requested type matches the actual export type.

---

# Page: Compiler Backends

# Compiler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)

</details>



This page provides an overview of Wasmer's pluggable compiler architecture and the different compilation strategies available. It covers the abstraction layer that enables multiple compiler backends, the distinction between JIT compilation and interpretation, and how WebAssembly modules are translated into executable code.

For detailed information about specific compiler implementations, see [Cranelift Compiler](#3.1), [LLVM Compiler](#3.2), and [Singlepass Compiler](#3.3). For information about the engine that orchestrates compilation, see [Engine and Artifact System](#2.1).

## Architecture Overview

Wasmer's compiler system is built around a pluggable architecture that allows different compilation strategies to be used interchangeably. The core abstraction is defined in the `wasmer-compiler` crate, which provides traits and types that all compiler backends must implement.

```mermaid
graph TB
    subgraph "User API"
        Engine["Engine"]
        CompilerConfig["CompilerConfig"]
    end
    
    subgraph "Compiler Abstraction Layer"
        Compiler["Compiler trait<br/>(wasmer-compiler)"]
        CompilerType["CompilerType enum"]
        Artifact["Artifact"]
        ModuleEnvironment["ModuleEnvironment"]
    end
    
    subgraph "JIT Compiler Backends"
        Cranelift["Cranelift<br/>wasmer-compiler-cranelift"]
        LLVM["LLVM<br/>wasmer-compiler-llvm"]
        Singlepass["Singlepass<br/>wasmer-compiler-singlepass"]
    end
    
    subgraph "Interpreter Backends"
        WAMR["WAMR"]
        Wasmi["wasmi"]
        V8["V8"]
    end
    
    Engine --> Compiler
    CompilerConfig --> Compiler
    
    Compiler --> Cranelift
    Compiler --> LLVM
    Compiler --> Singlepass
    
    Engine --> WAMR
    Engine --> Wasmi
    Engine --> V8
    
    Compiler --> ModuleEnvironment
    ModuleEnvironment --> Artifact
    
    Cranelift --> Artifact
    LLVM --> Artifact
    Singlepass --> Artifact
```

**Sources:** [lib/compiler/Cargo.toml:1-90](), [lib/api/Cargo.toml:1-226](), [lib/compiler-cranelift/Cargo.toml:1-65](), [lib/compiler-llvm/Cargo.toml:1-53](), [lib/compiler-singlepass/Cargo.toml:1-52]()

## Compilation Strategies

Wasmer supports two primary compilation strategies: **Just-In-Time (JIT) compilation** and **interpretation**.

| Strategy | Backends | Compilation Speed | Execution Speed | Use Case |
|----------|----------|-------------------|-----------------|----------|
| **JIT Compilation** | Cranelift, LLVM, Singlepass | Varies by backend | Native performance | Production workloads requiring optimal performance |
| **Interpretation** | WAMR, wasmi, V8 | Instant (no compilation) | Slower than JIT | Testing, debugging, constrained environments |

### JIT Compilers

JIT compilers translate WebAssembly bytecode to native machine code at runtime before execution:

- **Cranelift**: Default JIT compiler, balances compilation speed and runtime performance. Supports x86_64, ARM64, and RISC-V. Enabled with the `cranelift` feature.
- **LLVM**: Optimizing JIT compiler leveraging LLVM infrastructure. Provides best runtime performance at the cost of slower compilation. Supports all LLVM targets. Enabled with the `llvm` feature.
- **Singlepass**: Fast single-pass compiler optimized for compilation speed. Suitable for scenarios where startup time is critical. Supports x86_64 and ARM64. Enabled with the `singlepass` feature.

### Interpreters

Interpreters execute WebAssembly bytecode directly without compilation:

- **WAMR** (WebAssembly Micro Runtime): Lightweight interpreter optimized for embedded systems.
- **wasmi**: Pure Rust WebAssembly interpreter, useful for deterministic execution.
- **V8**: Google's JavaScript and WebAssembly engine, used primarily for browser compatibility.

**Sources:** [lib/api/Cargo.toml:140-164](), [CHANGELOG.md:90-106]()

## The Compiler Trait

The `Compiler` trait in `wasmer-compiler` defines the interface that all compiler backends must implement. This abstraction allows the `Engine` to work with any compiler implementation.

```mermaid
graph LR
    subgraph "Core Compiler Trait"
        Compiler["Compiler trait"]
        CompileModuleInfo["compile_module_info()"]
        GetTunables["get_tunables()"]
        GetMiddlewares["get_middlewares()"]
    end
    
    subgraph "Compilation Process"
        WasmBytes["WebAssembly bytes"]
        ModuleInfo["ModuleInfo"]
        CompileOutput["Compilation output"]
        Artifact["Artifact"]
    end
    
    subgraph "Configuration"
        CompilerConfig["CompilerConfig"]
        Target["Target"]
        Features["Features"]
    end
    
    Compiler --> CompileModuleInfo
    Compiler --> GetTunables
    Compiler --> GetMiddlewares
    
    WasmBytes --> ModuleInfo
    ModuleInfo --> CompileModuleInfo
    CompileModuleInfo --> CompileOutput
    CompileOutput --> Artifact
    
    CompilerConfig --> Compiler
    Target --> Compiler
    Features --> Compiler
```

Key traits and types:

- **`Compiler`**: Main trait defining the compilation interface
- **`CompilerConfig`**: Configuration for compiler-specific options
- **`ModuleEnvironment`**: Translation environment that parses WebAssembly and builds the intermediate representation
- **`FunctionBodyData`**: Intermediate representation of a function body
- **`Compilation`**: Result of compiling all functions in a module

**Sources:** [lib/compiler/Cargo.toml:15-46]()

## Available Backends and Feature Flags

Compiler backends are enabled through Cargo features in the `wasmer` crate. The following table summarizes the available backends:

| Backend | Feature Flag | Crate | Default | Description |
|---------|--------------|-------|---------|-------------|
| Cranelift | `cranelift` | `wasmer-compiler-cranelift` | Yes (in `sys-default`) | Default JIT compiler with good performance/speed balance |
| LLVM | `llvm` | `wasmer-compiler-llvm` | No | Optimizing JIT compiler with best runtime performance |
| Singlepass | `singlepass` | `wasmer-compiler-singlepass` | No | Fast single-pass compiler for quick startup |
| WAMR | `wamr` | C API integration | No | Lightweight interpreter for embedded systems |
| wasmi | `wasmi` | `wasmi_c_api_impl` | No | Pure Rust interpreter |
| V8 | `v8` | C API integration | No | Google's WebAssembly engine |

The `compiler` feature flag enables compiler infrastructure (`wasmer-compiler` with `translator` and `compiler` features). Individual compiler backends require both the `compiler` feature and their specific feature flag.

```rust
// Example feature configuration in lib/api/Cargo.toml
// [features]
// compiler = ["sys", "dep:wasmer-compiler", "wasmer-compiler/translator", "wasmer-compiler/compiler"]
// singlepass = ["compiler", "wasmer-compiler-singlepass"]
// cranelift = ["compiler", "wasmer-compiler-cranelift"]
// llvm = ["compiler", "wasmer-compiler-llvm"]
```

**Sources:** [lib/api/Cargo.toml:121-177]()

## Backend Selection

The `Engine` selects a compiler backend through the `EngineBuilder` API or through default feature configuration. The selection process follows this hierarchy:

```mermaid
graph TD
    Start["Engine::new() or EngineBuilder"]
    
    CheckExplicit{"Explicit compiler<br/>configured?"}
    UseExplicit["Use configured<br/>compiler"]
    
    CheckDefault{"Default feature<br/>enabled?"}
    UseCranelift["Use Cranelift<br/>(sys-default)"]
    UseWAMR["Use WAMR<br/>(wamr-default)"]
    UseWasmi["Use wasmi<br/>(wasmi-default)"]
    UseV8["Use V8<br/>(v8-default)"]
    
    NoCompiler["Error: No compiler<br/>available"]
    
    Start --> CheckExplicit
    CheckExplicit -->|Yes| UseExplicit
    CheckExplicit -->|No| CheckDefault
    
    CheckDefault -->|cranelift| UseCranelift
    CheckDefault -->|wamr| UseWAMR
    CheckDefault -->|wasmi| UseWasmi
    CheckDefault -->|v8| UseV8
    CheckDefault -->|None| NoCompiler
```

The `CompilerType` enum identifies which compiler is being used:

```rust
// CompilerType values (conceptual)
// - CompilerType::Cranelift
// - CompilerType::LLVM
// - CompilerType::Singlepass
```

**Sources:** [lib/api/Cargo.toml:122-177]()

## Compilation Pipeline

The compilation pipeline transforms WebAssembly bytecode into executable native code through several stages:

```mermaid
graph TB
    subgraph "Input"
        WasmBytes["WebAssembly bytes"]
    end
    
    subgraph "Parsing & Validation"
        Wasmparser["wasmparser<br/>validation"]
        ModuleInfo["ModuleInfo<br/>metadata extraction"]
    end
    
    subgraph "Translation"
        ModuleEnv["ModuleEnvironment<br/>translation environment"]
        FuncTranslator["Function translator<br/>IR generation"]
        FunctionBodyData["FunctionBodyData<br/>intermediate representation"]
    end
    
    subgraph "Backend Compilation"
        BackendCompiler["Backend-specific<br/>code generator"]
        MachineCode["Native machine code"]
        Relocations["Relocations"]
        UnwindInfo["Unwind information"]
    end
    
    subgraph "Artifact Assembly"
        CompilationArtifact["CompilationArtifact"]
        SerializableModule["SerializableModule"]
        Artifact["Artifact"]
    end
    
    WasmBytes --> Wasmparser
    Wasmparser --> ModuleInfo
    ModuleInfo --> ModuleEnv
    
    ModuleEnv --> FuncTranslator
    FuncTranslator --> FunctionBodyData
    
    FunctionBodyData --> BackendCompiler
    BackendCompiler --> MachineCode
    BackendCompiler --> Relocations
    BackendCompiler --> UnwindInfo
    
    MachineCode --> CompilationArtifact
    Relocations --> CompilationArtifact
    UnwindInfo --> CompilationArtifact
    ModuleInfo --> CompilationArtifact
    
    CompilationArtifact --> SerializableModule
    SerializableModule --> Artifact
```

### Pipeline Stages

1. **Parsing & Validation**: The `wasmparser` crate validates the WebAssembly bytecode and extracts module metadata into a `ModuleInfo` structure.

2. **Translation**: The `ModuleEnvironment` translates WebAssembly operators into an intermediate representation (IR). This IR is backend-agnostic and stored in `FunctionBodyData`.

3. **Backend Compilation**: Each backend's code generator transforms the IR into native machine code. This stage produces:
   - Native code bytes
   - Relocation information for linking
   - Unwind information for exception handling
   - Custom sections (debug info, name section, etc.)

4. **Artifact Assembly**: The compiled output is packaged into an `Artifact` that can be serialized, deserialized, and instantiated.

**Sources:** [lib/compiler/Cargo.toml:17-18](), [CHANGELOG.md:189-201]()

## Artifacts and Serialization

Compiled WebAssembly modules are represented as `Artifact` objects that encapsulate all information needed for execution. Artifacts support multiple serialization formats:

| Artifact Type | Feature Flag | Description |
|---------------|--------------|-------------|
| Wasmer Artifact | `wasmer-artifact-create`, `wasmer-artifact-load` | Portable binary format for pre-compiled modules |
| Static Artifact | `static-artifact-create`, `static-artifact-load` | Object files (`.o`) and native executables |
| Headless Mode | `headless` | Pre-compiled artifacts without embedded compiler |

```mermaid
graph LR
    subgraph "Artifact Creation"
        Compiler["Compiler"]
        Artifact["Artifact"]
        Serialize["Serialization"]
    end
    
    subgraph "Serialization Formats"
        WasmerFormat["Wasmer binary format<br/>.wasmu"]
        ObjectFile["Object file<br/>.o"]
        Executable["Native executable"]
    end
    
    subgraph "Artifact Loading"
        Deserialize["Deserialization"]
        Engine2["Engine (headless)"]
        Instance["Module instantiation"]
    end
    
    Compiler --> Artifact
    Artifact --> Serialize
    
    Serialize --> WasmerFormat
    Serialize --> ObjectFile
    Serialize --> Executable
    
    WasmerFormat --> Deserialize
    ObjectFile --> Deserialize
    
    Deserialize --> Engine2
    Engine2 --> Instance
```

The serialization format includes:

- Compiled machine code for all functions
- Module metadata (imports, exports, tables, memories)
- Relocation information
- Trap and unwind metadata
- Custom sections (debug info, names)
- Compiler and target information

**Sources:** [lib/api/Cargo.toml:189-193](), [lib/compiler/Cargo.toml:70-74]()

## Compiler-Specific Features

Each compiler backend provides unique capabilities and optimizations:

### Architecture Support

| Backend | x86_64 | ARM64 | RISC-V 64 | RISC-V 32 | LoongArch |
|---------|--------|-------|-----------|-----------|-----------|
| Cranelift | ✓ | ✓ | ✓ | - | - |
| LLVM | ✓ | ✓ | ✓ | ✓ | ✓ |
| Singlepass | ✓ | ✓ | ✓ | - | - |

### Compiler Capabilities

| Feature | Cranelift | LLVM | Singlepass |
|---------|-----------|------|------------|
| Multi-value returns | ✓ | ✓ | ✓ |
| SIMD (128-bit) | ✓ | ✓ | ✓ |
| Relaxed SIMD | ✓ | ✓ | Limited |
| Exception Handling | ✓ | ✓ | Limited |
| Tail calls | ✓ | ✓ | Limited |
| Reference types | ✓ | ✓ | ✓ |
| Bulk memory ops | ✓ | ✓ | ✓ |
| Threads | ✓ | ✓ | ✓ |
| Parallel compilation | ✓ | ✓ | Limited |
| Debug symbols | ✓ | ✓ | ✓ |

**Sources:** [lib/compiler-cranelift/Cargo.toml:26-30](), [lib/compiler-llvm/Cargo.toml:33-39](), [lib/compiler-singlepass/Cargo.toml:1-52](), [CHANGELOG.md:98-106]()

## Parallel Compilation

Modern compiler backends support parallel compilation of WebAssembly functions to improve compilation throughput on multi-core systems:

```mermaid
graph TB
    subgraph "Compilation Orchestration"
        Engine["Engine"]
        CompilerConfig["CompilerConfig<br/>--compiler-threads N"]
    end
    
    subgraph "Function Distribution"
        FunctionQueue["Function queue<br/>FunctionBodyData[]"]
        Rayon["Rayon thread pool"]
    end
    
    subgraph "Parallel Compilation"
        Thread1["Thread 1<br/>Compile fn_0"]
        Thread2["Thread 2<br/>Compile fn_1"]
        Thread3["Thread 3<br/>Compile fn_2"]
        ThreadN["Thread N<br/>Compile fn_N"]
    end
    
    subgraph "Result Collection"
        CompiledFunctions["Compiled functions"]
        Artifact["Final Artifact"]
    end
    
    Engine --> CompilerConfig
    CompilerConfig --> FunctionQueue
    FunctionQueue --> Rayon
    
    Rayon --> Thread1
    Rayon --> Thread2
    Rayon --> Thread3
    Rayon --> ThreadN
    
    Thread1 --> CompiledFunctions
    Thread2 --> CompiledFunctions
    Thread3 --> CompiledFunctions
    ThreadN --> CompiledFunctions
    
    CompiledFunctions --> Artifact
```

All JIT compilers support the `--compiler-threads` option (or equivalent API configuration) to control the degree of parallelism. The default behavior uses all available CPU cores.

**Sources:** [CHANGELOG.md:153](), [CHANGELOG.md:196](), [lib/compiler/Cargo.toml:52](), [lib/compiler-cranelift/Cargo.toml:36](), [lib/compiler-llvm/Cargo.toml:29]()

## Debugging Support

Compiler backends provide debugging capabilities through the `--compiler-debug-dir` option, which outputs compilation artifacts for inspection:

| Backend | Debug Output |
|---------|--------------|
| Cranelift | Cranelift IR (`.clif` files) |
| LLVM | LLVM IR (`.ll` files), Assembly (`.s` files) |
| Singlepass | Assembly (`.s` files) |

The debug output includes:
- Function-level intermediate representations
- Generated machine code disassembly
- Metadata about optimizations applied
- Relocation and symbol information

Module hashes are included in the debug directory path to avoid collisions when debugging multiple modules.

**Sources:** [CHANGELOG.md:97](), [CHANGELOG.md:172](), [CHANGELOG.md:262]()

## Compiler Configuration

Each compiler backend exposes configuration options through the `CompilerConfig` trait:

```mermaid
graph TB
    subgraph "Base Configuration"
        CompilerConfig["CompilerConfig trait"]
        Enable["enable(feature)"]
        Canonicalize["canonicalize_nans()"]
        MiddlewareChain["push_middleware()"]
    end
    
    subgraph "Backend-Specific Config"
        CraneliftConfig["Cranelift::new()<br/>num_threads"]
        LLVMConfig["LLVM::new()<br/>opt_level, target"]
        SinglepassConfig["Singlepass::new()<br/>sse, avx"]
    end
    
    subgraph "Compilation Options"
        OptLevel["Optimization level"]
        TargetCPU["Target CPU"]
        TargetFeatures["Target features"]
        Middlewares["Compiler middlewares"]
    end
    
    CompilerConfig --> CraneliftConfig
    CompilerConfig --> LLVMConfig
    CompilerConfig --> SinglepassConfig
    
    CraneliftConfig --> OptLevel
    CraneliftConfig --> Middlewares
    
    LLVMConfig --> OptLevel
    LLVMConfig --> TargetCPU
    LLVMConfig --> TargetFeatures
    
    SinglepassConfig --> TargetFeatures
```

Common configuration options:
- **Optimization level**: Control code generation optimization (O0, O1, O2, O3)
- **Target features**: Enable/disable CPU features (SIMD, atomic operations)
- **NaN canonicalization**: Control floating-point NaN behavior
- **Stack probes**: Enable/disable stack overflow protection
- **Compiler middlewares**: Insert custom compilation passes

**Sources:** [lib/compiler/Cargo.toml:1-90](), [CHANGELOG.md:578-582]()

---

# Page: Cranelift Compiler

# Cranelift Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



## Purpose and Scope

The Cranelift Compiler is Wasmer's default JIT (Just-In-Time) compilation backend for WebAssembly modules. It provides fast, optimized code generation with support for multiple CPU architectures. Cranelift is implemented as a pluggable compiler backend that integrates with Wasmer's compilation infrastructure through the `wasmer-compiler` abstraction layer.

This page covers the Cranelift compiler backend implementation, its integration with Wasmer's compilation pipeline, and its key features. For information about the compiler abstraction layer that Cranelift implements, see page [3](#3). For alternative compiler backends, see [Singlepass Compiler](#3.3) and [LLVM Compiler](#3.2). For the overall compilation and execution pipeline, see [Engine and Artifact System](#2.1).

---

## Architecture and Platform Support

Cranelift supports the following CPU architectures:

| Architecture | Support Level | Notes |
|--------------|---------------|-------|
| x86_64 | Full | Primary target, most mature |
| ARM64 (AArch64) | Full | Includes Apple Silicon support |
| RISC-V 64-bit | Full | Added in recent versions |

Cranelift is designed as an architecture-neutral intermediate representation (IR) based compiler. The compilation process translates WebAssembly to Cranelift IR, which is then lowered to machine code for the target architecture.

**Sources:** [CHANGELOG.md:98-104](), [Cargo.toml:20](), Diagram 1 from high-level overview

---

## Integration with the Wasmer Compiler Infrastructure

```mermaid
graph TB
    subgraph "Wasmer API Layer"
        Engine["Engine"]
        Store["Store"]
        Module["Module"]
    end
    
    subgraph "Compiler Abstraction (wasmer-compiler)"
        CompilerTrait["Compiler trait"]
        ModuleEnvironment["ModuleEnvironment"]
        Artifact["Artifact"]
    end
    
    subgraph "Cranelift Implementation (wasmer-compiler-cranelift)"
        CraneliftCompiler["CraneliftCompiler"]
        CraneliftConfig["Cranelift::builder()"]
        
        subgraph "Cranelift Crates"
            CodeGen["cranelift-codegen"]
            Frontend["cranelift-frontend"]
            Entity["cranelift-entity"]
        end
    end
    
    Engine -->|"compile()"| CompilerTrait
    CompilerTrait -->|"implemented by"| CraneliftCompiler
    CraneliftConfig -->|"creates"| CraneliftCompiler
    
    ModuleEnvironment -->|"translates Wasm"| Frontend
    CraneliftCompiler -->|"uses"| CodeGen
    CraneliftCompiler -->|"uses"| Frontend
    CodeGen -->|"produces"| Artifact
    
    Artifact -->|"loaded into"| Module
    Module -->|"instantiated in"| Store
```

The Cranelift compiler integrates with Wasmer through the `Compiler` trait defined in `wasmer-compiler`. The `CraneliftCompiler` struct implements this trait and coordinates the translation from WebAssembly to native machine code.

**Sources:** [Cargo.toml:20](), [lib/compiler-cranelift/Cargo.toml:1-50](), [lib/c-api/Cargo.toml:29]()

---

## Compilation Pipeline

The Cranelift compilation process follows these stages:

```mermaid
graph LR
    subgraph "Input"
        Wasm["WebAssembly Module<br/>(binary format)"]
    end
    
    subgraph "Parsing & Validation"
        Parser["wasmparser<br/>validate & parse"]
        ModuleEnv["ModuleEnvironment<br/>translation state"]
    end
    
    subgraph "Cranelift IR Generation"
        FuncTranslator["FunctionBodyTranslator"]
        FuncBuilder["FunctionBuilder<br/>(cranelift-frontend)"]
        CLIR["Cranelift IR<br/>(SSA form)"]
    end
    
    subgraph "Optimization & Codegen"
        Optimize["Optimization Passes"]
        Regalloc["Register Allocation<br/>(regalloc2)"]
        Emit["Machine Code Emission<br/>(cranelift-codegen)"]
    end
    
    subgraph "Output"
        NativeCode["Native Machine Code"]
        Metadata["Function Metadata<br/>(relocations, traps)"]
        ArtifactOut["Artifact"]
    end
    
    Wasm --> Parser
    Parser --> ModuleEnv
    ModuleEnv --> FuncTranslator
    FuncTranslator --> FuncBuilder
    FuncBuilder --> CLIR
    CLIR --> Optimize
    Optimize --> Regalloc
    Regalloc --> Emit
    Emit --> NativeCode
    Emit --> Metadata
    NativeCode --> ArtifactOut
    Metadata --> ArtifactOut
```

### Translation Process

1. **Parsing**: The WebAssembly module is parsed and validated using `wasmparser`
2. **IR Construction**: Each WebAssembly function is translated to Cranelift IR using `cranelift-frontend`'s `FunctionBuilder`
3. **Optimization**: Cranelift applies various optimization passes to the IR
4. **Register Allocation**: The `regalloc2` crate performs register allocation
5. **Code Emission**: `cranelift-codegen` emits the final machine code
6. **Artifact Creation**: Machine code and metadata are packaged into a `wasmer` `Artifact`

**Sources:** [Cargo.lock:1118-1195](), Diagram 2 from high-level overview

---

## Parallel Compilation

Cranelift supports parallel compilation of WebAssembly functions, significantly reducing compilation time for large modules:

```mermaid
graph TB
    subgraph "Main Thread"
        ParseModule["Parse Module"]
        CreateThreadPool["Initialize Rayon Thread Pool"]
        WaitCompletion["Wait for Completion"]
    end
    
    subgraph "Rayon Thread Pool"
        Func1["Compile Function 0"]
        Func2["Compile Function 1"]
        Func3["Compile Function N"]
        
        Func1 -.parallel.-> Func2
        Func2 -.parallel.-> Func3
    end
    
    subgraph "Output Assembly"
        CollectResults["Collect Compiled Functions"]
        BuildArtifact["Build Final Artifact"]
    end
    
    ParseModule --> CreateThreadPool
    CreateThreadPool --> Func1
    CreateThreadPool --> Func2
    CreateThreadPool --> Func3
    
    Func1 --> CollectResults
    Func2 --> CollectResults
    Func3 --> CollectResults
    
    CollectResults --> WaitCompletion
    WaitCompletion --> BuildArtifact
```

The parallel compilation feature can be controlled via the `--compiler-threads` CLI option or programmatically through the compiler configuration. The implementation uses Rayon for work-stealing parallelism.

**Sources:** [CHANGELOG.md:196](), [Cargo.toml:231]()

---

## Exception Handling Support

Cranelift includes support for WebAssembly exception handling (EH) proposals, allowing WebAssembly modules to throw and catch exceptions:

| Feature | Status | Description |
|---------|--------|-------------|
| `try` blocks | Supported | Defines exception handling regions |
| `catch` handlers | Supported | Catches specific exception types |
| `catch_all` | Supported | Catch-all exception handler |
| `throw` | Supported | Throws exceptions |
| `rethrow` | Supported | Re-throws caught exceptions |

The exception handling implementation uses DWARF-based unwinding on most platforms and integrates with the system's native exception handling mechanism.

**Sources:** [CHANGELOG.md:100](), [CHANGELOG.md:227](), [CHANGELOG.md:280]()

---

## Key Configuration Options

Cranelift can be configured through the `Cranelift::builder()` API:

| Configuration | Purpose | Default |
|--------------|---------|---------|
| `opt_level` | Optimization level (None, Speed, SpeedAndSize) | `Speed` |
| `enable_nan_canonicalization` | Canonicalize NaN values | `true` |
| `enable_verifier` | Enable IR verification | `false` (release) |
| `enable_simd` | Enable SIMD instructions | `true` |
| `probestack_strategy` | Stack probe strategy | Architecture-dependent |

### Usage Example Structure

```
// Configuration is done through the Engine builder
Engine::new()
    .compiler(Cranelift::builder())
    .build()
```

**Sources:** [lib/c-api/Cargo.toml:84-88](), [lib/cli/Cargo.toml:92]()

---

## Debug Output and Compiler Introspection

Cranelift supports outputting debug information when the `--compiler-debug-dir` flag is used with the Wasmer CLI:

**Debug Artifacts Generated:**
- Cranelift IR (intermediate representation)
- Machine code assembly
- DWARF debugging information
- Function metadata and relocations

The debug output helps developers understand how WebAssembly is translated to native code and can be useful for debugging compilation issues or performance analysis.

**Sources:** [CHANGELOG.md:159](), [CHANGELOG.md:261]()

---

## Enabling Cranelift

### Via Cargo Features

In `Cargo.toml`:

```toml
[dependencies]
wasmer = { version = "7.1.0-alpha.1", features = ["cranelift"] }
```

This enables:
- `wasmer-compiler-cranelift` crate
- `wasmer/cranelift` feature
- Compiler trait implementation

### Via CLI

```bash
# Use Cranelift compiler explicitly
wasmer run --cranelift module.wasm

# Use Cranelift with short option
wasmer run -c module.wasm

# Compile with Cranelift and save artifact
wasmer compile --cranelift module.wasm -o module.wasmu
```

**Sources:** [Cargo.toml:386](), [lib/cli/Cargo.toml:92](), [CHANGELOG.md:157]()

---

## Integration with Features

### WASI/WASIX Integration

Cranelift is the recommended compiler for WASI/WASIX workloads, providing good balance between compilation speed and runtime performance.

### Cross-Compilation

Cranelift supports cross-compilation by specifying the target triple:

```
wasmer compile --cranelift --target x86_64-unknown-linux-gnu module.wasm
wasmer compile --cranelift --target aarch64-apple-darwin module.wasm
```

### Headless Mode

Cranelift-compiled artifacts can be used in headless mode, where pre-compiled modules are loaded without requiring the compiler at runtime:

```
# Compile with Cranelift
wasmer compile --cranelift module.wasm -o module.wasmu

# Run in headless mode (no compiler needed)
wasmer run module.wasmu
```

**Sources:** [lib/c-api/Cargo.toml:69-88](), [Cargo.toml:389-392]()

---

## Relationship to Other Compilers

```mermaid
graph TB
    subgraph "Compilation Strategies"
        direction LR
        Singlepass["Singlepass<br/>Fastest compilation<br/>Lower optimization"]
        Cranelift["Cranelift<br/>Balanced<br/>Default choice"]
        LLVM["LLVM<br/>Slowest compilation<br/>Highest optimization"]
    end
    
    subgraph "Use Cases"
        DevIterations["Development<br/>Quick iterations"]
        Production["Production<br/>Balanced workloads"]
        MaxPerf["Performance-critical<br/>Long-running services"]
    end
    
    Singlepass -.recommended.-> DevIterations
    Cranelift -.recommended.-> Production
    LLVM -.recommended.-> MaxPerf
    
    style Cranelift fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Cranelift is positioned as the default compiler because it:
- Compiles faster than LLVM while producing reasonably optimized code
- Produces more optimized code than Singlepass with acceptable compilation time
- Has broad architecture support (x86_64, ARM64, RISC-V)
- Supports modern WebAssembly features including exception handling

**Sources:** [CHANGELOG.md:98-104](), [lib/cli/Cargo.toml:92](), Diagram 1 from high-level overview

---

# Page: LLVM Compiler

# LLVM Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/compiler-cranelift/src/compiler.rs](lib/compiler-cranelift/src/compiler.rs)
- [lib/compiler-cranelift/src/config.rs](lib/compiler-cranelift/src/config.rs)
- [lib/compiler-llvm/src/abi/aarch64_systemv.rs](lib/compiler-llvm/src/abi/aarch64_systemv.rs)
- [lib/compiler-llvm/src/abi/mod.rs](lib/compiler-llvm/src/abi/mod.rs)
- [lib/compiler-llvm/src/abi/riscv_systemv.rs](lib/compiler-llvm/src/abi/riscv_systemv.rs)
- [lib/compiler-llvm/src/abi/x86_64_systemv.rs](lib/compiler-llvm/src/abi/x86_64_systemv.rs)
- [lib/compiler-llvm/src/compiler.rs](lib/compiler-llvm/src/compiler.rs)
- [lib/compiler-llvm/src/config.rs](lib/compiler-llvm/src/config.rs)
- [lib/compiler-llvm/src/object_file.rs](lib/compiler-llvm/src/object_file.rs)
- [lib/compiler-llvm/src/translator/code.rs](lib/compiler-llvm/src/translator/code.rs)
- [lib/compiler-llvm/src/translator/intrinsics.rs](lib/compiler-llvm/src/translator/intrinsics.rs)
- [lib/compiler-singlepass/src/compiler.rs](lib/compiler-singlepass/src/compiler.rs)
- [lib/compiler-singlepass/src/config.rs](lib/compiler-singlepass/src/config.rs)
- [lib/compiler/src/compiler.rs](lib/compiler/src/compiler.rs)
- [tests/wast/wasmer/exception-handling.wast](tests/wast/wasmer/exception-handling.wast)
- [tests/wast/wasmer/simd.wast](tests/wast/wasmer/simd.wast)

</details>



The LLVM compiler backend translates WebAssembly modules to native code using LLVM's optimization infrastructure. It provides highly optimized JIT and AOT compilation by leveraging LLVM's intermediate representation (IR), optimization passes, and code generation capabilities for multiple target architectures.

For information about other compiler backends, see Cranelift Compiler ([3.1](#3.1)) and Singlepass Compiler ([3.3](#3.3)). For general compiler architecture concepts, see Compiler Backends ([3](#3)).

## Architecture Overview

The LLVM compiler backend consists of several key components that work together to transform WebAssembly bytecode into optimized native machine code:

```mermaid
graph TB
    subgraph "Entry Points"
        Compiler["LLVMCompiler"]
        Config["LLVM Config"]
    end
    
    subgraph "Translation Layer"
        FuncTranslator["FuncTranslator"]
        Intrinsics["Intrinsics"]
        CtxType["CtxType"]
    end
    
    subgraph "ABI Layer"
        AbiTrait["Abi trait"]
        X86ABI["X86_64SystemV"]
        AArch64ABI["Aarch64SystemV"]
        RiscvABI["RiscvSystemV"]
    end
    
    subgraph "LLVM Infrastructure"
        Context["inkwell::Context"]
        Module["inkwell::Module"]
        Builder["inkwell::Builder"]
        TargetMachine["inkwell::TargetMachine"]
    end
    
    subgraph "Output Processing"
        ObjectFile["load_object_file"]
        CompiledFunction["CompiledFunction"]
        Relocations["Relocations"]
    end
    
    Compiler --> Config
    Compiler --> FuncTranslator
    FuncTranslator --> Intrinsics
    FuncTranslator --> CtxType
    FuncTranslator --> AbiTrait
    
    AbiTrait --> X86ABI
    AbiTrait --> AArch64ABI
    AbiTrait --> RiscvABI
    
    FuncTranslator --> Context
    FuncTranslator --> Module
    FuncTranslator --> Builder
    Config --> TargetMachine
    
    Module --> ObjectFile
    ObjectFile --> CompiledFunction
    ObjectFile --> Relocations
```

**Sources:** [lib/compiler-llvm/src/compiler.rs:1-693](), [lib/compiler-llvm/src/translator/code.rs:1-493](), [lib/compiler-llvm/src/abi/mod.rs:1-221]()

## LLVMCompiler and Configuration

The `LLVMCompiler` struct is the main entry point implementing the `Compiler` trait. It is configured via the `LLVM` configuration object which controls optimization levels, threading, and compilation behavior.

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `LLVMCompiler` | [lib/compiler-llvm/src/compiler.rs:42-47]() | Main compiler implementation |
| `LLVM` | [lib/compiler-llvm/src/config.rs:104-117]() | Configuration structure |
| `LLVMOptLevel` | [lib/compiler-llvm/src/config.rs:2]() | Optimization levels (None, Less, Default, Aggressive) |
| `LLVMCallbacks` | [lib/compiler-llvm/src/config.rs:28-31]() | Debug/inspection callbacks |

### Configuration Options

```mermaid
graph LR
    LLVM["LLVM Config"]
    
    LLVM --> OptLevel["opt_level: LLVMOptLevel"]
    LLVM --> NanCanon["enable_nan_canonicalization: bool"]
    LLVM --> NonVolatile["enable_non_volatile_memops: bool"]
    LLVM --> Verifier["enable_verifier: bool"]
    LLVM --> Perfmap["enable_perfmap: bool"]
    LLVM --> PIC["is_pic: bool"]
    LLVM --> Threads["num_threads: NonZero<usize>"]
    LLVM --> Callbacks["callbacks: Option<LLVMCallbacks>"]
    LLVM --> Middlewares["middlewares: Vec<Arc<dyn ModuleMiddleware>>"]
```

The `LLVM` configuration controls critical aspects of compilation:

- **opt_level**: Determines LLVM's optimization aggressiveness (None, Less, Default, Aggressive)
- **enable_nan_canonicalization**: Ensures deterministic NaN behavior across architectures
- **enable_non_volatile_memops**: Uses non-volatile memory operations for better performance (not 100% WASM spec compliant)
- **is_pic**: Enables Position Independent Code generation for shared libraries
- **num_threads**: Number of worker threads for parallel compilation

**Sources:** [lib/compiler-llvm/src/config.rs:104-135](), [lib/compiler-llvm/src/compiler.rs:42-59]()

## Compilation Pipeline

The compilation process transforms WebAssembly bytecode through several stages to produce native code:

```mermaid
graph TB
    Input["WebAssembly Function Body<br/>FunctionBodyData"]
    
    subgraph "Translation to LLVM IR"
        Translate["FuncTranslator::translate_to_module"]
        Reader["MiddlewareBinaryReader"]
        Operator["WebAssembly Operators"]
        IRGen["LLVMFunctionCodeGenerator"]
    end
    
    subgraph "LLVM Module"
        Module["inkwell::Module<br/>LLVM IR"]
        PreOptIR["Pre-optimization IR"]
    end
    
    subgraph "Optimization"
        Passes["LLVM Optimization Passes<br/>sccp, early-cse, adce, sroa,<br/>jump-threading, simplifycfg,<br/>loop-rotate, gvn, memcpyopt, dse"]
        PostOptIR["Post-optimization IR"]
    end
    
    subgraph "Code Generation"
        TargetMachine["TargetMachine::write_to_memory_buffer"]
        ObjectCode["Object File<br/>MemoryBuffer"]
    end
    
    subgraph "Relocation Processing"
        Parse["load_object_file"]
        Extract["Extract sections<br/>Parse relocations"]
        CompiledFunc["CompiledFunction<br/>+ CustomSections<br/>+ Relocations"]
    end
    
    Input --> Translate
    Translate --> Reader
    Reader --> Operator
    Operator --> IRGen
    IRGen --> Module
    Module --> PreOptIR
    PreOptIR --> Passes
    Passes --> PostOptIR
    PostOptIR --> TargetMachine
    TargetMachine --> ObjectCode
    ObjectCode --> Parse
    Parse --> Extract
    Extract --> CompiledFunc
```

### Translation Phase

The `FuncTranslator::translate_to_module` method performs the core translation from WebAssembly to LLVM IR:

1. **Module Setup**: Creates an LLVM `Module` and declares intrinsics [lib/compiler-llvm/src/translator/code.rs:149-168]()
2. **Function Declaration**: Builds the LLVM function signature using the appropriate ABI [lib/compiler-llvm/src/translator/code.rs:169-207]()
3. **Local Variables**: Allocates space for parameters and locals [lib/compiler-llvm/src/translator/code.rs:279-301]()
4. **Operator Translation**: Reads WebAssembly operators and translates them to LLVM IR [lib/compiler-llvm/src/translator/code.rs:355-359]()
5. **Finalization**: Completes the function body and returns to the entry block [lib/compiler-llvm/src/translator/code.rs:361]()

**Sources:** [lib/compiler-llvm/src/translator/code.rs:120-413]()

### Optimization Passes

The LLVM backend applies a comprehensive set of optimization passes to the generated IR:

```mermaid
graph LR
    IR["LLVM IR"]
    
    IR --> verify["verify"]
    verify --> sccp["sccp<br/>Sparse Conditional<br/>Constant Propagation"]
    sccp --> earlyCSE["early-cse<br/>Common Subexpression<br/>Elimination"]
    earlyCSE --> adce["adce<br/>Aggressive Dead<br/>Code Elimination"]
    adce --> sroa["sroa<br/>Scalar Replacement<br/>of Aggregates"]
    sroa --> instcombine["aggressive-instcombine"]
    instcombine --> jumpThread["jump-threading"]
    jumpThread --> simplifycfg["simplifycfg<br/>Control Flow<br/>Simplification"]
    simplifycfg --> loopOpt["loop-rotate<br/>indvars"]
    loopOpt --> gvn["gvn<br/>Global Value<br/>Numbering"]
    gvn --> mem["memcpyopt<br/>dse<br/>Memory<br/>Optimizations"]
    mem --> final["mem2reg<br/>Final passes"]
```

These passes are executed in sequence via `Module::run_passes` [lib/compiler-llvm/src/translator/code.rs:367-406](). The verifier pass can be enabled via configuration for additional IR validation [lib/compiler-llvm/src/translator/code.rs:369-371]().

**Sources:** [lib/compiler-llvm/src/translator/code.rs:367-406]()

## FuncTranslator

The `FuncTranslator` is responsible for translating individual WebAssembly functions to LLVM IR modules. It maintains the LLVM context, target configuration, and ABI information.

### Structure

```mermaid
graph TB
    FuncTranslator["FuncTranslator"]
    
    FuncTranslator --> ctx["ctx: Context<br/>LLVM context"]
    FuncTranslator --> target_triple["target_triple: Triple<br/>Target architecture"]
    FuncTranslator --> target_machine["target_machine: TargetMachine<br/>Code generation"]
    FuncTranslator --> target_machine_no_opt["target_machine_no_opt:<br/>Option<TargetMachine><br/>For large functions"]
    FuncTranslator --> abi["abi: Box<dyn Abi><br/>Platform ABI"]
    FuncTranslator --> binary_fmt["binary_fmt: BinaryFormat<br/>Elf/Macho"]
    FuncTranslator --> func_section["func_section: String<br/>Section name"]
    FuncTranslator --> pointer_width["pointer_width: u8<br/>32 or 64"]
    FuncTranslator --> cpu_features["cpu_features: EnumSet<CpuFeature>"]
    FuncTranslator --> non_volatile["non_volatile_memory_ops: bool"]
```

### Key Methods

| Method | Purpose |
|--------|---------|
| `new` | Constructs a `FuncTranslator` with target configuration [lib/compiler-llvm/src/translator/code.rs:87-117]() |
| `translate_to_module` | Translates a function to an LLVM `Module` [lib/compiler-llvm/src/translator/code.rs:120-413]() |
| `translate` | Full translation including object file generation [lib/compiler-llvm/src/translator/code.rs:416-492]() |

The translator automatically selects between optimized and non-optimized target machines based on function size, using the threshold `WASM_LARGE_FUNCTION_THRESHOLD` [lib/compiler-llvm/src/translator/code.rs:444-450]().

**Sources:** [lib/compiler-llvm/src/translator/code.rs:71-493]()

## ABI Layer

The ABI (Application Binary Interface) layer abstracts platform-specific calling conventions and parameter passing mechanisms. Different target architectures require different lowering strategies for function calls and return values.

```mermaid
graph TB
    AbiTrait["Abi trait<br/>lib/compiler-llvm/src/abi/mod.rs"]
    
    AbiTrait --> X86["X86_64SystemV<br/>lib/compiler-llvm/src/abi/x86_64_systemv.rs"]
    AbiTrait --> AArch64["Aarch64SystemV<br/>lib/compiler-llvm/src/abi/aarch64_systemv.rs"]
    AbiTrait --> Riscv["RiscvSystemV<br/>lib/compiler-llvm/src/abi/riscv_systemv.rs"]
    
    subgraph "Core Methods"
        funcType["func_type_to_llvm<br/>Wasm signature → LLVM FunctionType"]
        argsToCall["args_to_call<br/>Marshal arguments for calls"]
        retsFromCall["rets_from_call<br/>Extract return values"]
        getVmctx["get_vmctx_ptr_param<br/>Get VMContext pointer"]
        getM0["get_m0_ptr_param<br/>Get memory 0 pointer"]
    end
    
    AbiTrait --> funcType
    AbiTrait --> argsToCall
    AbiTrait --> retsFromCall
    AbiTrait --> getVmctx
    AbiTrait --> getM0
```

### ABI Implementation Details

Each ABI implementation handles platform-specific details:

#### X86_64SystemV [lib/compiler-llvm/src/abi/x86_64_systemv.rs:19]()
- Handles register vs memory returns based on return type combinations
- Special handling for f32/f32 returns using vector types [lib/compiler-llvm/src/abi/x86_64_systemv.rs:124-133]()
- Packs i32/i32 returns into i64 [lib/compiler-llvm/src/abi/x86_64_systemv.rs:134-143]()
- Uses struct returns for complex multi-value cases

#### Aarch64SystemV [lib/compiler-llvm/src/abi/aarch64_systemv.rs:20]()
- Different struct packing rules for floating-point returns
- Special handling for up to 4 f32 returns [lib/compiler-llvm/src/abi/aarch64_systemv.rs:136-150]()
- Indirect returns via stack for complex cases

#### RiscvSystemV [lib/compiler-llvm/src/abi/riscv_systemv.rs:18-20]()
- Supports both RV32 and RV64
- Adjusts pointer sizes based on architecture [lib/compiler-llvm/src/abi/riscv_systemv.rs:80-87]()
- Similar struct return handling to x86_64

### Parameter and Return Value Marshalling

The ABI layer handles conversion between WebAssembly's stack-based calling convention and LLVM's register-based convention:

```mermaid
graph LR
    subgraph "Wasm Values"
        WasmParams["WebAssembly<br/>Parameters"]
        WasmReturns["WebAssembly<br/>Return Values"]
    end
    
    subgraph "ABI Marshalling"
        ArgsToCall["args_to_call"]
        RetsFromCall["rets_from_call"]
    end
    
    subgraph "LLVM Values"
        LLVMParams["LLVM Function<br/>Arguments<br/>(vmctx, [m0], params)"]
        LLVMReturns["LLVM Return<br/>Value or Struct"]
    end
    
    WasmParams --> ArgsToCall
    ArgsToCall --> LLVMParams
    LLVMReturns --> RetsFromCall
    RetsFromCall --> WasmReturns
```

The `args_to_call` method prepends the VMContext pointer (and optionally the m0 memory pointer) to user arguments [lib/compiler-llvm/src/abi/mod.rs:124-166](), while `rets_from_call` unpacks complex return values from structs or vectors back into individual values [lib/compiler-llvm/src/abi/x86_64_systemv.rs:211-319]().

**Sources:** [lib/compiler-llvm/src/abi/mod.rs:1-221](), [lib/compiler-llvm/src/abi/x86_64_systemv.rs:1-495](), [lib/compiler-llvm/src/abi/aarch64_systemv.rs:1-456](), [lib/compiler-llvm/src/abi/riscv_systemv.rs:1-441]()

## Intrinsics and Type System

The `Intrinsics` struct provides a comprehensive wrapper around LLVM's intrinsic functions and type system, making it easier to generate correct LLVM IR.

### Intrinsics Structure

```mermaid
graph TB
    Intrinsics["Intrinsics<'ctx>"]
    
    subgraph "Basic Types"
        i1["i1_ty, i8_ty, i16_ty<br/>i32_ty, i64_ty, i128_ty"]
        float["f32_ty, f64_ty"]
        vector["i8x16_ty, i16x8_ty, i32x4_ty<br/>i64x2_ty, f32x4_ty, f64x2_ty"]
        ptr["ptr_ty: PointerType"]
        void["void_ty: VoidType"]
    end
    
    subgraph "Math Intrinsics"
        bitops["ctlz_i32/i64<br/>cttz_i32/i64<br/>ctpop_i32/i64"]
        fpmath["sqrt_f32/f64<br/>ceil_f32/f64<br/>floor_f32/f64<br/>trunc_f32/f64<br/>nearbyint_f32/f64"]
        constrained["add_f32/f64<br/>sub_f32/f64<br/>mul_f32/f64<br/>div_f32/f64<br/>(constrained ops)"]
        simd["sadd_sat_i8x16/i16x8<br/>ssub_sat_i8x16/i16x8<br/>Vector operations"]
    end
    
    subgraph "VM Intrinsics"
        memory["memory_size_ty<br/>memory_grow_ty<br/>memory_copy<br/>memory_fill<br/>memory_init"]
        table["table_copy<br/>table_init<br/>table_fill<br/>table_size<br/>table_get/set<br/>table_grow"]
        misc["func_ref<br/>elem_drop<br/>data_drop<br/>throw_trap"]
    end
    
    subgraph "Exception Handling"
        eh["personality<br/>throw<br/>alloc_exception<br/>read_exnref"]
    end
    
    Intrinsics --> i1
    Intrinsics --> float
    Intrinsics --> vector
    Intrinsics --> ptr
    Intrinsics --> void
    Intrinsics --> bitops
    Intrinsics --> fpmath
    Intrinsics --> constrained
    Intrinsics --> simd
    Intrinsics --> memory
    Intrinsics --> table
    Intrinsics --> misc
    Intrinsics --> eh
```

### Type Mapping

The `type_to_llvm` function maps WebAssembly types to LLVM types [lib/compiler-llvm/src/translator/intrinsics.rs:35-48]():

| WebAssembly Type | LLVM Type |
|-----------------|-----------|
| `Type::I32` | `i32_ty` |
| `Type::I64` | `i64_ty` |
| `Type::F32` | `f32_ty` |
| `Type::F64` | `f64_ty` |
| `Type::V128` | `i128_ty` |
| `Type::FuncRef` | `ptr_ty` |
| `Type::ExternRef` | `ptr_ty` |
| `Type::ExceptionRef` | `i32_ty` |

### Platform-Specific Intrinsics

The `X86_64Intrinsics` struct provides x86-specific SIMD intrinsics [lib/compiler-llvm/src/translator/intrinsics.rs:50-66]():
- `pshufb128`, `pmaddubsw128`, `pmaddwd128` - SIMD operations
- `pblendvb` - Conditional blending
- `min_ps/pd`, `max_ps/pd` - Min/max operations
- `cvttps2dq`, `cvtps2udq128` - Type conversions

### VM LibCalls

VM intrinsics provide access to runtime functionality like memory operations, table operations, and exception handling. These are declared as external functions that will be linked at runtime [lib/compiler-llvm/src/translator/intrinsics.rs:238-268]().

**Sources:** [lib/compiler-llvm/src/translator/intrinsics.rs:1-1164]()

## Object File Processing

After LLVM generates an object file, the `load_object_file` function parses it to extract compiled code and relocations. This process is critical for JIT compilation where the code must be relocated and linked at runtime.

```mermaid
graph TB
    ObjFile["Object File<br/>MemoryBuffer"]
    
    subgraph "Parsing Phase"
        Parse["object::File::parse"]
        Sections["Identify Sections<br/>.text, .eh_frame<br/>__compact_unwind<br/>.gcc_except_table"]
        Symbols["Extract Symbols"]
    end
    
    subgraph "Relocation Processing"
        Worklist["Worklist: Track<br/>referenced sections"]
        RelocTarget["Map symbols to<br/>RelocationTarget"]
        LibCalls["Identify LibCalls"]
    end
    
    subgraph "Output Generation"
        CodeSection["Extract Code Section"]
        CustomSections["Build CustomSections<br/>for EH frames, unwind info"]
        Relocations["Build Relocation<br/>entries"]
        Result["CompiledFunction"]
    end
    
    ObjFile --> Parse
    Parse --> Sections
    Parse --> Symbols
    Sections --> Worklist
    Symbols --> RelocTarget
    Symbols --> LibCalls
    Worklist --> CodeSection
    Worklist --> CustomSections
    RelocTarget --> Relocations
    CodeSection --> Result
    CustomSections --> Result
    Relocations --> Result
```

### Key Processing Steps

1. **Section Discovery**: Identifies the root function section and related sections (EH frames, compact unwind, LSDA) [lib/compiler-llvm/src/object_file.rs:180-268]()

2. **Relocation Mapping**: Processes relocations and maps symbols to `RelocationTarget` enum values [lib/compiler-llvm/src/object_file.rs:275-351]()

3. **LibCall Recognition**: Identifies calls to runtime library functions using platform-specific name mappings [lib/compiler-llvm/src/object_file.rs:39-153]()

4. **Symbol Resolution**: Attempts to resolve function symbols to local function indices [lib/compiler-llvm/src/object_file.rs:280-351]()

### Platform-Specific Details

The object file format differs between platforms:

| Platform | Binary Format | Function Section | LibCall Prefix |
|----------|---------------|------------------|----------------|
| Linux | ELF | `.text,wasmer_function` | (none) |
| macOS | Mach-O | `__TEXT,wasmer_function` | `_` prefix |
| Windows | PE/COFF | (varies) | (varies) |

The `LIBCALLS_ELF` and `LIBCALLS_MACHO` static maps provide platform-specific mappings from symbol names to `LibCall` enum values [lib/compiler-llvm/src/object_file.rs:39-153]().

**Sources:** [lib/compiler-llvm/src/object_file.rs:1-447]()

## Parallel Compilation

The LLVM compiler leverages parallel compilation to improve throughput when compiling multiple functions. The compilation process uses Rayon for parallel iteration over function bodies.

```mermaid
graph TB
    Input["PrimaryMap<LocalFunctionIndex,<br/>FunctionBodyData>"]
    
    subgraph "Parallel Translation"
        Buckets["build_function_buckets<br/>Group by size"]
        Pool["Rayon ThreadPool"]
        Workers["Worker Threads"]
        Translator["FuncTranslator<br/>per thread"]
    end
    
    subgraph "Translation Phase"
        IRGeneration["Parallel:<br/>translate_to_module"]
        BitcodeGen["Write bitcode<br/>to memory"]
    end
    
    subgraph "Linking Phase"
        Merge["Parallel reduce:<br/>Link bitcode modules"]
        SingleModule["Merged Module"]
    end
    
    subgraph "Metadata & Finalization"
        AddMetadata["Add wasmer_metadata<br/>global"]
        Verify["Optional: Verify module"]
        Compile["write_to_memory_buffer"]
        Output["Native Object File"]
    end
    
    Input --> Buckets
    Buckets --> Pool
    Pool --> Workers
    Workers --> Translator
    Translator --> IRGeneration
    IRGeneration --> BitcodeGen
    BitcodeGen --> Merge
    Merge --> SingleModule
    SingleModule --> AddMetadata
    AddMetadata --> Verify
    Verify --> Compile
    Compile --> Output
```

### Function Bucketing

The compiler uses `build_function_buckets` to group functions by size for balanced parallel workloads [lib/compiler/src/compiler.rs:211-243](). Functions are sorted by size and distributed into buckets, ensuring each worker thread receives a similar amount of work.

### Thread Pool Management

The number of threads is configurable via `LLVM::num_threads` [lib/compiler-llvm/src/config.rs:143-146](), defaulting to the system's available parallelism [lib/compiler-llvm/src/config.rs:133]().

### Bitcode Merging

Each function is compiled to a separate LLVM module and written as bitcode. The bitcode modules are then linked together in parallel using `Module::link_in_module` [lib/compiler-llvm/src/compiler.rs:266-279]():

1. Functions are compiled in parallel to individual bitcode buffers
2. Bitcode buffers are reduced pairwise using parallel reduction
3. The final merged module contains all functions

### Trampoline Generation

In addition to function bodies, the compiler generates:
- **Function call trampolines**: One per signature, for calling WebAssembly functions [lib/compiler-llvm/src/compiler.rs:225-240]()
- **Dynamic function trampolines**: One per imported function, for calling through function tables [lib/compiler-llvm/src/compiler.rs:243-264]()

These are also compiled in parallel and merged into the final module.

**Sources:** [lib/compiler-llvm/src/compiler.rs:175-323](), [lib/compiler/src/compiler.rs:211-330]()

## Target Machine Configuration

The `LLVM` configuration creates platform-specific `TargetMachine` instances that control code generation. The target machine is configured based on the target triple, CPU features, and optimization settings.

### Target Selection

```mermaid
graph LR
    Target["Target Triple"]
    
    Target --> x86["x86_64/i686<br/>InkwellTarget::initialize_x86"]
    Target --> aarch64["aarch64<br/>InkwellTarget::initialize_aarch64"]
    Target --> riscv["riscv64/riscv32<br/>InkwellTarget::initialize_riscv"]
    Target --> loongarch["loongarch64<br/>InkwellTarget::initialize_loongarch"]
    
    x86 --> Machine["TargetMachine"]
    aarch64 --> Machine
    riscv --> Machine
    loongarch --> Machine
    
    Machine --> cpu["CPU: generic/generic-rv64"]
    Machine --> features["Features: +sse3,+avx,+lzcnt..."]
    Machine --> opt["Optimization Level"]
    Machine --> reloc["Relocation Mode:<br/>Static/PIC"]
    Machine --> code["Code Model:<br/>Large/Small/Medium"]
```

### CPU Features

The LLVM backend translates Wasmer's `CpuFeature` enum to LLVM feature strings [lib/compiler-llvm/src/config.rs:309-327]():

| Wasmer Feature | LLVM Feature String |
|----------------|---------------------|
| `CpuFeature::SSE3` | `+sse3` |
| `CpuFeature::AVX` | `+avx` |
| `CpuFeature::AVX2` | `+avx2` |
| `CpuFeature::LZCNT` | `+lzcnt` |
| `CpuFeature::BMI1` | `+bmi1` |
| `CpuFeature::BMI2` | `+bmi2` |

For RISC-V, a fixed feature set is used: `+m,+a,+c,+d,+f` (multiply, atomic, compressed, double-float, float) [lib/compiler-llvm/src/config.rs:324]().

### Relocation and Code Model

The configuration adapts the relocation mode and code model based on compilation mode:

- **Static mode** (default): Uses `RelocMode::Static` and `CodeModel::Large` for maximum address space
- **PIC mode**: Uses `RelocMode::PIC` and `CodeModel::Small` for shared library compatibility
- **Mach-O special case**: Always uses `RelocMode::Static` and `CodeModel::Default` due to platform limitations [lib/compiler-llvm/src/config.rs:167-194]()

### Darwin/Linux ABI Workaround

On Darwin platforms with static relocation, the compiler switches the operating system to Linux in the target triple to work around LLVM's forced PIC mode [lib/compiler-llvm/src/config.rs:196-214](). This is safe because both platforms use the System V ABI, except for AArch64 which uses a different ABI.

**Sources:** [lib/compiler-llvm/src/config.rs:1-409]()

## Debug and Inspection Hooks

The `LLVMCallbacks` mechanism provides hooks for inspecting the compilation process, useful for debugging and optimization analysis.

```mermaid
graph LR
    subgraph "Compilation Stages"
        PreOpt["Pre-optimization IR"]
        PostOpt["Post-optimization IR"]
        Object["Object Code"]
        Assembly["Assembly Code"]
    end
    
    subgraph "Callbacks"
        PreOptCallback["preopt_ir<br/>Writes .preopt.ll"]
        PostOptCallback["postopt_ir<br/>Writes .postopt.ll"]
        ObjCallback["obj_memory_buffer<br/>Writes .o"]
        AsmCallback["asm_memory_buffer<br/>Writes .s"]
    end
    
    PreOpt --> PreOptCallback
    PostOpt --> PostOptCallback
    Object --> ObjCallback
    Assembly --> AsmCallback
    
    PreOptCallback --> DebugDir["Debug Directory"]
    PostOptCallback --> DebugDir
    ObjCallback --> DebugDir
    AsmCallback --> DebugDir
```

The callbacks write compilation artifacts to a debug directory organized by module hash [lib/compiler-llvm/src/config.rs:40-48]():

- **preopt_ir**: LLVM IR before optimization passes [lib/compiler-llvm/src/config.rs:50-61]()
- **postopt_ir**: LLVM IR after optimization passes [lib/compiler-llvm/src/config.rs:62-73]()
- **obj_memory_buffer**: Compiled object file [lib/compiler-llvm/src/config.rs:74-86]()
- **asm_memory_buffer**: Assembly listing [lib/compiler-llvm/src/config.rs:88-100]()

These are invoked at key points during compilation [lib/compiler-llvm/src/translator/code.rs:363-365](), [lib/compiler-llvm/src/translator/code.rs:408-410](), [lib/compiler-llvm/src/translator/code.rs:455-462]().

**Sources:** [lib/compiler-llvm/src/config.rs:28-101](), [lib/compiler-llvm/src/translator/code.rs:363-462]()

---

# Page: Singlepass Compiler

# Singlepass Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/compiler-singlepass/src/arm64_decl.rs](lib/compiler-singlepass/src/arm64_decl.rs)
- [lib/compiler-singlepass/src/codegen.rs](lib/compiler-singlepass/src/codegen.rs)
- [lib/compiler-singlepass/src/common_decl.rs](lib/compiler-singlepass/src/common_decl.rs)
- [lib/compiler-singlepass/src/emitter_arm64.rs](lib/compiler-singlepass/src/emitter_arm64.rs)
- [lib/compiler-singlepass/src/emitter_x64.rs](lib/compiler-singlepass/src/emitter_x64.rs)
- [lib/compiler-singlepass/src/lib.rs](lib/compiler-singlepass/src/lib.rs)
- [lib/compiler-singlepass/src/location.rs](lib/compiler-singlepass/src/location.rs)
- [lib/compiler-singlepass/src/machine.rs](lib/compiler-singlepass/src/machine.rs)
- [lib/compiler-singlepass/src/machine_arm64.rs](lib/compiler-singlepass/src/machine_arm64.rs)
- [lib/compiler-singlepass/src/machine_x64.rs](lib/compiler-singlepass/src/machine_x64.rs)
- [lib/compiler-singlepass/src/unwind.rs](lib/compiler-singlepass/src/unwind.rs)
- [lib/compiler-singlepass/src/unwind_winx64.rs](lib/compiler-singlepass/src/unwind_winx64.rs)
- [lib/compiler-singlepass/src/x64_decl.rs](lib/compiler-singlepass/src/x64_decl.rs)

</details>



The Singlepass Compiler is a WebAssembly compiler backend for Wasmer that prioritizes compilation speed and predictability over runtime performance. Unlike other compiler backends that may perform multiple passes or complex optimizations, Singlepass generates native code in a single linear pass through the WebAssembly bytecode, making it particularly suitable for environments where fast startup times are critical.

For information about alternative compiler backends, see [Cranelift Compiler](#3.1) or [LLVM Compiler](#3.2).

## Overview and Purpose

The Singlepass Compiler serves as one of three compiler backends in the Wasmer WebAssembly runtime. Its primary design goals are:

1. **Fast compilation speed**: Generate native code quickly with minimal overhead
2. **Predictable compilation time**: Linear relationship between WebAssembly size and compilation time
3. **Low memory usage**: Operates without extensive intermediate representations
4. **Deterministic execution**: Consistent behavior across compilations

While other backends like LLVM focus on runtime performance through sophisticated optimizations, Singlepass prioritizes near-instant compilation with acceptable runtime performance.

```mermaid
flowchart TD
    subgraph "Wasmer Compilation Pipeline"
        WasmModule["WebAssembly Module"]
        Parse["Parse & Validate"]
        Compile["Compile to Native Code"]
        
        subgraph "Compiler Backends"
            Singlepass["Singlepass Compiler\n(Fast compilation)"]
            Cranelift["Cranelift Compiler\n(Balanced)"]
            LLVM["LLVM Compiler\n(Optimized performance)"]
        end
        
        Artifact["Compiled Artifact"]
        Instance["Module Instance"]
        
        WasmModule --> Parse
        Parse --> Compile
        Compile --> Singlepass & Cranelift & LLVM
        Singlepass & Cranelift & LLVM --> Artifact
        Artifact --> Instance
    end
```

Sources: [lib/api/Cargo.toml:138-140](), [lib/compiler-singlepass/Cargo.toml:1-14]()

## Architecture and Integration

The Singlepass Compiler is implemented in the `wasmer-compiler-singlepass` crate and integrates with Wasmer's modular compilation framework through the `wasmer-compiler` trait system. The compiler uses a pluggable `Machine` trait abstraction that allows different CPU architectures to implement the same high-level compilation interface.

```mermaid
flowchart TD
    subgraph "Singlepass Architecture"
        SinglepassCompiler["SinglepassCompiler"]
        FuncGen["FuncGen&lt;M: Machine&gt;"]
        
        subgraph "Machine Trait Implementations"
            MachineX86_64["MachineX86_64\n(x86-64 backend)"]
            MachineARM64["MachineARM64\n(AArch64 backend)"]
            MachineRiscv["MachineRiscv\n(RISC-V backend)"]
        end
        
        subgraph "Code Emitters"
            EmitterX64["EmitterX64\n(AssemblerX64)"]
            EmitterARM64["EmitterARM64\n(VecAssembler)"]
            EmitterRiscv["EmitterRiscv"]
        end
        
        SinglepassCompiler --> FuncGen
        FuncGen --> MachineX86_64 & MachineARM64 & MachineRiscv
        MachineX86_64 --> EmitterX64
        MachineARM64 --> EmitterARM64
        MachineRiscv --> EmitterRiscv
    end
```

Sources: [lib/compiler-singlepass/src/lib.rs:1-38](), [lib/compiler-singlepass/src/machine.rs:1-28](), [lib/compiler-singlepass/src/codegen.rs:50-111]()

### Key Components

The Singlepass compiler is structured around several key abstractions:

1. **Machine Trait**: Abstract interface defining compilation operations ([lib/compiler-singlepass/src/machine.rs:102-416]()), implemented by:
   - `MachineX86_64` for x86-64 architecture ([lib/compiler-singlepass/src/machine_x64.rs:91-122]())
   - `MachineARM64` for ARM64/AArch64 architecture ([lib/compiler-singlepass/src/machine_arm64.rs:34-107]())

2. **FuncGen**: Per-function code generator that processes WebAssembly operations ([lib/compiler-singlepass/src/codegen.rs:50-111]())

3. **Dynamic Assembly**: Platform-specific assemblers using `dynasmrt`:
   - `AssemblerX64` wrapping `VecAssembler<X64Relocation>` ([lib/compiler-singlepass/src/machine_x64.rs:34-88]())
   - ARM64 assembler using `VecAssembler<Aarch64Relocation>` ([lib/compiler-singlepass/src/machine_arm64.rs:31-33]())

4. **Emitter Traits**: Platform-specific instruction emission:
   - `EmitterX64` trait for x86-64 instructions ([lib/compiler-singlepass/src/emitter_x64.rs:66-360]())
   - `EmitterARM64` trait for ARM64 instructions ([lib/compiler-singlepass/src/emitter_arm64.rs:93-501]())

Sources: [lib/compiler-singlepass/src/machine.rs:102-416](), [lib/compiler-singlepass/src/machine_x64.rs:91-122](), [lib/compiler-singlepass/src/machine_arm64.rs:34-107](), [lib/compiler-singlepass/src/codegen.rs:50-111]()

## Compilation Process

The Singlepass compiler processes WebAssembly modules through the `FuncGen` struct, which maintains compilation state for each function. The compilation follows a strict single-pass, linear approach:

```mermaid
flowchart TD
    WasmFunc["WebAssembly Function"] --> InitFuncGen["FuncGen::new()"]
    InitFuncGen --> InitLocals["init_locals()\nAllocate stack frame"]
    InitLocals --> SetupControlStack["Initialize control_stack\nand value_stack"]
    SetupControlStack --> ProcessOps["Process Operators"]
    
    ProcessOps --> OpLoop{"For each\nOperator"}
    OpLoop -->|"I32Add"| EmitBinop["emit_binop_add32()"]
    OpLoop -->|"Call"| EmitCall["Emit function call"]
    OpLoop -->|"LocalGet"| PushValue["Push to value_stack"]
    OpLoop -->|"Block/Loop/If"| ControlFlow["Manage control_stack"]
    
    EmitBinop --> MachineMov["machine.move_location()"]
    EmitCall --> MachineCall["machine.emit_call_location()"]
    
    MachineMov & MachineCall --> EmitAsm["Assembler emits\nnative instructions"]
    
    PushValue & ControlFlow --> OpLoop
    EmitAsm --> OpLoop
    
    OpLoop -->|Done| Finalize["finalize_locals()\nRestore stack"]
    Finalize --> CollectMeta["Collect TrapInformation,\nInstructionAddressMap"]
    CollectMeta --> CompiledFunc["CompiledFunction"]
```

### Compilation Pipeline Details

The compilation process is driven by `FuncGen<M: Machine>` ([lib/compiler-singlepass/src/codegen.rs:50-111]()):

1. **Function Initialization** ([lib/compiler-singlepass/src/codegen.rs:425-568]()):
   - Allocate local variables via `init_locals()`
   - Set up stack frame and callee-saved registers
   - Initialize `value_stack` and `control_stack` for tracking WebAssembly state

2. **Operator Processing** (single-pass loop):
   - WebAssembly operators are processed sequentially
   - Each operator directly emits native code via the `Machine` trait
   - Value stack (`Vec<LocationWithCanonicalization<M>>`) tracks intermediate values ([lib/compiler-singlepass/src/codegen.rs:78]())
   - Control stack (`Vec<ControlFrame<M>>`) manages blocks, loops, and conditionals ([lib/compiler-singlepass/src/codegen.rs:81]())

3. **Location Management**:
   - `acquire_location()` allocates registers or stack slots ([lib/compiler-singlepass/src/codegen.rs:244-264]())
   - `release_locations()` frees resources as values are consumed ([lib/compiler-singlepass/src/codegen.rs:277-301]())
   - Abstract `Location<GPR, SIMD>` enum represents value storage ([lib/compiler-singlepass/src/location.rs:18-27]())

4. **Code Emission**:
   - Machine trait methods emit instructions directly to assembler
   - Examples: `emit_binop_add32()`, `i32_load()`, `emit_call_location()` ([lib/compiler-singlepass/src/machine.rs:420-828]())
   - Assembler uses `dynasm!` macros for efficient code generation

5. **Metadata Collection**:
   - Trap information via `TrapTable` and `mark_instruction_with_trap_code()` ([lib/compiler-singlepass/src/machine.rs:56-60](), [lib/compiler-singlepass/src/machine.rs:160]())
   - Address mapping in `instructions_address_map` ([lib/compiler-singlepass/src/machine_x64.rs:99]())
   - Unwind information via `unwind_ops` ([lib/compiler-singlepass/src/machine_x64.rs:103]())

Sources: [lib/compiler-singlepass/src/codegen.rs:50-111](), [lib/compiler-singlepass/src/codegen.rs:244-264](), [lib/compiler-singlepass/src/codegen.rs:425-568](), [lib/compiler-singlepass/src/machine.rs:102-416](), [lib/compiler-singlepass/src/location.rs:18-27]()

## Performance Characteristics

The Singlepass compiler has distinctive performance characteristics compared to other Wasmer backends:

| Aspect | Singlepass | Cranelift | LLVM |
|--------|------------|-----------|------|
| Compilation Speed | Very Fast | Fast | Slow |
| Runtime Performance | Moderate | Good | Excellent |
| Memory Usage | Low | Medium | High |
| Startup Time | Minimal | Low | High |
| Optimization Level | Minimal | Medium | Extensive |

This makes Singlepass particularly well-suited for:

- Serverless environments where cold-start latency is critical
- Applications with small to medium-sized WebAssembly modules
- Development and testing workflows requiring quick iteration
- Environments with memory constraints

Sources: [tests/compilers/wast.rs:40-42]()

## Current Limitations

The Singlepass compiler has several known limitations:

1. **No SIMD Support**: Vector operations are not currently supported
2. **No Exception Handling**: WebAssembly exception handling proposal is not implemented
3. **No Multi-Value Returns**: Functions returning multiple values are not supported
4. **Limited Trap Handling**: Some trap handling and stack unwinding capabilities are restricted
5. **Platform Support**: Best support for x86-64, with more limited support on other architectures

```mermaid
flowchart LR
    subgraph "Feature Support"
        direction TB
        Standard["Standard WebAssembly\n(Core Spec)"] --- Supported
        SIMD["SIMD Instructions"] --- NotSupported
        MultiValue["Multi-Value Returns"] --- NotSupported
        BulkMemory["Bulk Memory Operations"] --- Supported
        Exceptions["Exception Handling"] --- NotSupported
    end
    
    Supported(["Supported"])
    NotSupported(["Not Supported"])
```

Sources: [tests/ignores.txt:2-3](), [tests/compilers/wast.rs:70-75]()

## Machine Trait Abstraction

The Singlepass compiler achieves portability through the `Machine` trait, which defines a consistent interface for all supported architectures. This abstraction allows the same high-level `FuncGen` code generator to work across different CPU platforms.

```mermaid
classDiagram
    class Machine {
        <<trait>>
        +type GPR
        +type SIMD
        +acquire_temp_gpr() Option~GPR~
        +release_gpr(gpr: GPR)
        +emit_binop_add32(loc_a, loc_b, ret)
        +i32_load(addr, memarg, ret, ...)
        +emit_call_location(location)
        +move_location(size, src, dst)
        +emit_function_prolog()
        +emit_function_epilog()
    }
    
    class MachineX86_64 {
        +assembler: AssemblerX64
        +used_gprs: u32
        +used_simd: u32
        +trap_table: TrapTable
        +instructions_address_map
        +GPR = x64_decl::GPR
        +SIMD = x64_decl::XMM
    }
    
    class MachineARM64 {
        +assembler: VecAssembler
        +used_gprs: u32
        +used_simd: u32
        +trap_table: TrapTable
        +has_neon: bool
        +GPR = arm64_decl::GPR
        +SIMD = arm64_decl::NEON
    }
    
    class Location~GPR,SIMD~ {
        <<enum>>
        GPR(GPR)
        SIMD(SIMD)
        Memory(GPR, i32)
        Imm32(u32)
        Imm64(u64)
    }
    
    Machine <|.. MachineX86_64
    Machine <|.. MachineARM64
    Machine --> Location
```

### Machine Trait Methods

The `Machine` trait ([lib/compiler-singlepass/src/machine.rs:102-416]()) defines several categories of operations:

**Register Management:**
- `pick_gpr()`, `acquire_temp_gpr()`, `release_gpr()` - GPR allocation ([lib/compiler-singlepass/src/machine.rs:112-124]())
- `pick_simd()`, `acquire_temp_simd()`, `release_simd()` - SIMD register allocation ([lib/compiler-singlepass/src/machine.rs:133-146]())

**Code Emission:**
- `emit_binop_add32()`, `emit_binop_sub32()`, etc. - Arithmetic operations ([lib/compiler-singlepass/src/machine.rs:420-439]())
- `i32_load()`, `i32_save()` - Memory operations ([lib/compiler-singlepass/src/machine.rs:618-733]())
- `emit_call_location()`, `emit_call_label()` - Function calls ([lib/compiler-singlepass/src/machine.rs:316-328]())

**Location Operations:**
- `move_location()` - Move values between registers/memory ([lib/compiler-singlepass/src/machine.rs:250-256]())
- `get_local_location()` - Determine local variable storage ([lib/compiler-singlepass/src/machine.rs:195-199]())

**Control Flow:**
- `emit_label()`, `get_label()` - Label management ([lib/compiler-singlepass/src/machine.rs:309-311]())
- `jmp_on_condition()`, `jmp_unconditional()` - Conditional/unconditional jumps ([lib/compiler-singlepass/src/machine.rs:351-361]())

Sources: [lib/compiler-singlepass/src/machine.rs:102-416](), [lib/compiler-singlepass/src/location.rs:18-27]()

## Platform-Specific Implementations

### x86-64 Backend

The x86-64 backend uses `MachineX86_64` ([lib/compiler-singlepass/src/machine_x64.rs:91-122]()) with:

- **GPR Set**: RAX, RCX, RDX, RBX, RSP, RBP, RSI, RDI, R8-R15 ([lib/compiler-singlepass/src/x64_decl.rs:10-29]())
- **XMM Registers**: XMM0-XMM15 for floating-point/SIMD ([lib/compiler-singlepass/src/x64_decl.rs:38-58]())
- **Return Registers**: RAX, RDX for multi-value returns ([lib/compiler-singlepass/src/machine_x64.rs:108]())
- **Assembler**: `AssemblerX64` wrapping `VecAssembler<X64Relocation>` ([lib/compiler-singlepass/src/machine_x64.rs:36-88]())
- **SIMD Support**: SSE4.2 and AVX feature detection ([lib/compiler-singlepass/src/machine_x64.rs:48-61]())

Key implementation details:
- Relaxed operand modes via `emit_relaxed_binop()` ([lib/compiler-singlepass/src/machine_x64.rs:123-207]())
- Memory operations with bounds checking via `memory_op()` ([lib/compiler-singlepass/src/machine_x64.rs:454-589]())
- Float-to-int conversion with trap checking ([lib/compiler-singlepass/src/machine_x64.rs:656-947]())

### ARM64 Backend

The ARM64 backend uses `MachineARM64` ([lib/compiler-singlepass/src/machine_arm64.rs:34-107]()) with:

- **GPR Set**: X0-X30, XzrSp (zero/stack pointer) ([lib/compiler-singlepass/src/arm64_decl.rs:50-87]())
- **NEON Registers**: V0-V31 for floating-point/SIMD ([lib/compiler-singlepass/src/arm64_decl.rs:96-133]())
- **Return Registers**: X0-X7 for multi-value returns ([lib/compiler-singlepass/src/machine_arm64.rs:54-63]())
- **Feature Detection**: Runtime NEON support checking ([lib/compiler-singlepass/src/machine_arm64.rs:91-94]())

Key implementation details:
- Immediate value encoding via `compatible_imm()` ([lib/compiler-singlepass/src/machine_arm64.rs:108-126]())
- Location-to-register conversion with `location_to_reg()` ([lib/compiler-singlepass/src/machine_arm64.rs:128-279]())
- Relaxed binary operations with automatic temp allocation ([lib/compiler-singlepass/src/machine_arm64.rs:397-463]())

Sources: [lib/compiler-singlepass/src/machine_x64.rs:91-122](), [lib/compiler-singlepass/src/machine_arm64.rs:34-107](), [lib/compiler-singlepass/src/x64_decl.rs:10-58](), [lib/compiler-singlepass/src/arm64_decl.rs:50-133]()

## Code Emission and Assemblers

The Singlepass compiler uses `dynasm`/`dynasmrt` for runtime code generation. Each architecture has platform-specific emitter traits:

### x86-64 Emitter

The `EmitterX64` trait ([lib/compiler-singlepass/src/emitter_x64.rs:66-360]()) defines x86-64 instruction emission:

```mermaid
graph TD
    EmitterX64["EmitterX64 trait"] --> AssemblerX64["AssemblerX64"]
    AssemblerX64 --> DynasmInner["VecAssembler&lt;X64Relocation&gt;"]
    
    EmitterX64 --> MovOps["emit_mov()\nemit_lea()"]
    EmitterX64 --> ArithOps["emit_add()\nemit_sub()\nemit_imul()"]
    EmitterX64 --> JumpOps["emit_jmp()\nemit_set()"]
    EmitterX64 --> SIMDOps["emit_vaddss()\nemit_vmulsd()"]
    
    MovOps & ArithOps & JumpOps & SIMDOps --> DynasmInner
```

Key emission methods:
- **Data Movement**: `emit_mov()`, `emit_lea()`, `emit_push()`, `emit_pop()` ([lib/compiler-singlepass/src/emitter_x64.rs:87-97]())
- **Arithmetic**: `emit_add()`, `emit_sub()`, `emit_imul()`, `emit_div()` ([lib/compiler-singlepass/src/emitter_x64.rs:99-105]())
- **Bitwise**: `emit_and()`, `emit_or()`, `emit_xor()`, `emit_shl()` ([lib/compiler-singlepass/src/emitter_x64.rs:106-110]())
- **SIMD/AVX**: `emit_vaddss()`, `emit_vmulsd()`, `emit_vcmpss()` ([lib/compiler-singlepass/src/emitter_x64.rs:157-207]())
- **Control Flow**: `emit_jmp()`, `emit_call_label()`, `emit_ret()` ([lib/compiler-singlepass/src/emitter_x64.rs:93-95](), [lib/compiler-singlepass/src/emitter_x64.rs:351-353]())

### ARM64 Emitter

The `EmitterARM64` trait ([lib/compiler-singlepass/src/emitter_arm64.rs:93-501]()) defines ARM64 instruction emission:

Key emission methods:
- **Load/Store**: `emit_ldr()`, `emit_str()`, `emit_ldur()`, `emit_stur()` ([lib/compiler-singlepass/src/emitter_arm64.rs:100-115]())
- **Arithmetic**: `emit_add()`, `emit_sub()`, `emit_mul()`, `emit_udiv()` ([lib/compiler-singlepass/src/emitter_arm64.rs:195-323]())
- **Floating-Point**: `emit_fadd()`, `emit_fmul()`, `emit_fsqrt()` ([lib/compiler-singlepass/src/emitter_arm64.rs:398-429]())
- **Atomic Operations**: `emit_ldaxr()`, `emit_stlxr()` ([lib/compiler-singlepass/src/emitter_arm64.rs:162-185]())
- **Branches**: `emit_b_label()`, `emit_bcond_label()`, `emit_cbz_label()` ([lib/compiler-singlepass/src/emitter_arm64.rs:352-383]())

Sources: [lib/compiler-singlepass/src/emitter_x64.rs:66-360](), [lib/compiler-singlepass/src/emitter_arm64.rs:93-501](), [lib/compiler-singlepass/src/machine_x64.rs:36-88]()

## Platform Support

| Architecture | Implementation | Register Sets | Special Features |
|--------------|----------------|---------------|------------------|
| x86-64 | `MachineX86_64` | GPR (16), XMM (16) | AVX/SSE4.2 support, relaxed operands |
| ARM64 | `MachineARM64` | GPR (32), NEON (32) | NEON detection, wide immediate encoding |
| RISC-V | `MachineRiscv` | Limited | Experimental support |

Sources: [lib/compiler-singlepass/src/machine_x64.rs:91-122](), [lib/compiler-singlepass/src/machine_arm64.rs:34-107](), [lib/compiler-singlepass/src/x64_decl.rs:10-58](), [lib/compiler-singlepass/src/arm64_decl.rs:50-133]()

## Using the Singlepass Compiler

To use the Singlepass compiler in Wasmer, you can configure it through the `Singlepass` config struct or select it via CLI.

### Configuration Structure

The `Singlepass` configuration ([lib/compiler-singlepass/src/config.rs]()) provides:

```mermaid
classDiagram
    class Singlepass {
        +new() Singlepass
        +canonicalize_nans(bool) Self
        +callbacks(SinglepassCallbacks) Self
    }
    
    class SinglepassCompiler {
        -config: Singlepass
        +compile_module()
    }
    
    class SinglepassCallbacks {
        <<trait>>
        +call_before_instruction(FunctionBodyData, u32)
        +call_after_instruction(FunctionBodyData, u32)
    }
    
    Singlepass --> SinglepassCompiler : creates
    Singlepass --> SinglepassCallbacks : optional
```

### Rust API Usage

```rust
use wasmer::{Store, Engine};
use wasmer_compiler_singlepass::Singlepass;

// Basic usage
let compiler = Singlepass::new();
let mut engine = Engine::new(compiler, Default::default(), Default::default());
let store = Store::new(engine);

// With NaN canonicalization enabled
let compiler = Singlepass::new().canonicalize_nans(true);

// With custom callbacks for instrumentation
struct MyCallbacks;
impl SinglepassCallbacks for MyCallbacks {
    fn call_before_instruction(&mut self, body: &FunctionBodyData, offset: u32) {
        // Instrumentation logic
    }
}

let compiler = Singlepass::new().callbacks(MyCallbacks);
```

### CLI Usage

```bash
# Use Singlepass compiler
wasmer compile module.wasm --singlepass

# Run with Singlepass
wasmer run --singlepass module.wasm

# Create executable with Singlepass
wasmer create-exe --singlepass -o output module.wasm
```

### Target-Specific Features

When creating the compiler, you can specify CPU features for the target architecture:

```rust
use wasmer_types::Target;
use wasmer_types::target::CpuFeature;

let mut features = CpuFeature::set();
features.insert(CpuFeature::AVX);  // Enable AVX on x86-64

let target = Target::new(triple, features);
// Pass target during compilation
```

The `AssemblerX64::new()` automatically detects and validates CPU features ([lib/compiler-singlepass/src/machine_x64.rs:47-68]()):
- Requires SSE4.2 or AVX for x86-64
- Falls back to SSE4.2 if AVX not available
- Returns error if neither is supported

Sources: [lib/compiler-singlepass/src/config.rs](), [lib/compiler-singlepass/src/compiler.rs](), [lib/compiler-singlepass/src/machine_x64.rs:47-68]()

## Internal Implementation Details

### Value Stack and Control Flow

The `FuncGen` maintains two critical stacks during compilation:

```mermaid
graph LR
    subgraph "FuncGen State"
        ValueStack["value_stack:\nVec&lt;LocationWithCanonicalization&gt;"]
        ControlStack["control_stack:\nVec&lt;ControlFrame&gt;"]
        Locals["locals:\nVec&lt;Location&gt;"]
    end
    
    subgraph "Location Types"
        GPRLoc["Location::GPR(R)"]
        SIMDLoc["Location::SIMD(S)"]
        MemLoc["Location::Memory(R, offset)"]
        ImmLoc["Location::Imm32/64(val)"]
    end
    
    ValueStack --> GPRLoc & SIMDLoc & MemLoc & ImmLoc
    
    subgraph "Control Frames"
        BlockFrame["Block"]
        LoopFrame["Loop"]
        IfFrame["If { label_else, inputs }"]
        ElseFrame["Else"]
    end
    
    ControlStack --> BlockFrame & LoopFrame & IfFrame & ElseFrame
```

**Value Stack** ([lib/compiler-singlepass/src/codegen.rs:78]()):
- Tracks intermediate computation results
- Each entry is `(Location<GPR, SIMD>, CanonicalizeType)`
- Locations can be registers, memory, or immediates
- Automatically manages register allocation/deallocation

**Control Stack** ([lib/compiler-singlepass/src/codegen.rs:81](), [lib/compiler-singlepass/src/codegen.rs:168-210]()):
- Represents WebAssembly control structures (block, loop, if/else)
- Each `ControlFrame` tracks:
  - `state`: Block, Loop, If, or Else
  - `label`: Jump target for branches
  - `param_types` and `return_types`
  - `value_stack_depth`: Stack height at frame entry

### Memory Operations

Memory access in Singlepass involves bounds checking and address translation ([lib/compiler-singlepass/src/machine_x64.rs:454-589]()):

1. **Address Calculation**:
   - Load base address from VMContext
   - Add WebAssembly offset to memory address
   - Check for overflow in offset calculation

2. **Bounds Checking**:
   - Compare against memory bound (when `need_check=true`)
   - Trap with `HeapAccessOutOfBounds` if out of range
   - Mark trap sites in `TrapTable`

3. **Imported Memories**:
   - Require additional indirection through VMContext
   - Load actual base/bound from memory descriptor

Example x86-64 memory operation flow:
```
tmp_addr = acquire_temp_gpr()
base = load from [vmctx + offset]
tmp_addr = addr (32-bit)
if memarg.offset != 0:
    tmp_addr += memarg.offset
    if carry: jmp heap_access_oob
if need_check:
    bound = load from [vmctx + offset + 8]
    if tmp_addr > bound - value_size: jmp heap_access_oob
real_addr = base + tmp_addr
perform load/store at real_addr
```

### Register Allocation

Singlepass uses a simple greedy register allocator:

**GPR Allocation** ([lib/compiler-singlepass/src/machine_x64.rs:91-122]()):
- `used_gprs`: Bitmask tracking allocated registers
- `pick_gpr()`: Find first available register for locals
- `pick_temp_gpr()`: Find temporary register for operations
- `acquire_temp_gpr()`: Allocate and mark as used
- `release_gpr()`: Free register for reuse

**Stack Spilling**:
- When no registers available, allocate stack slot via `acquire_location_on_stack()` ([lib/compiler-singlepass/src/codegen.rs:267-274]())
- Stack grows downward with 8-byte alignment
- Location tracking via `Location::Memory(local_pointer, -offset)`

### Trap Handling

Trap information is collected during compilation for runtime error handling:

**TrapTable** ([lib/compiler-singlepass/src/machine.rs:56-60]()):
- Maps code offsets to `TrapCode` (integer overflow, out of bounds, etc.)
- Populated via `mark_instruction_with_trap_code()` ([lib/compiler-singlepass/src/machine.rs:160]())
- Used to generate `TrapInformation` for the runtime

**Trap Points**:
- Division by zero/overflow: Before div/idiv instructions
- Heap access: During memory bounds check
- Integer conversion: Float-to-int overflow/NaN checks
- Indirect calls: Null function pointer, signature mismatch

### Calling Conventions

Function calls follow platform ABIs via `Machine` trait methods:

**Parameter Passing** ([lib/compiler-singlepass/src/machine.rs:213-236]()):
- `get_param_location()`: Determine register or stack location for arguments
- First N parameters in registers (RDI, RSI, RDX, RCX, R8, R9 on SystemV x64)
- Remaining parameters on stack
- Handles Windows Fastcall vs. SystemV ABI differences

**Return Values** ([lib/compiler-singlepass/src/machine.rs:237-249]()):
- `get_return_value_location()`: Determine return value placement
- RAX, RDX on x86-64 for multi-value returns
- X0-X7 on ARM64 for up to 8 return values

Sources: [lib/compiler-singlepass/src/codegen.rs:78](), [lib/compiler-singlepass/src/codegen.rs:81](), [lib/compiler-singlepass/src/codegen.rs:168-210](), [lib/compiler-singlepass/src/codegen.rs:267-274](), [lib/compiler-singlepass/src/machine_x64.rs:454-589](), [lib/compiler-singlepass/src/machine.rs:56-60](), [lib/compiler-singlepass/src/machine.rs:160](), [lib/compiler-singlepass/src/machine.rs:213-249]()

## Conclusion

The Singlepass compiler represents an important part of Wasmer's compiler ecosystem, providing a fast compilation option that prioritizes startup time over runtime performance. While it has some limitations in terms of WebAssembly feature support, its speed and predictability make it an excellent choice for many use cases, particularly where quick startup is more important than maximum execution speed.

Its single-pass compilation approach differs fundamentally from the multi-pass optimization strategies of Cranelift and LLVM backends, offering users an important alternative when deploying WebAssembly applications.

---

# Page: WASI and WASIX

# WASI and WASIX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



## Purpose and Scope

This document describes Wasmer's implementation of the WebAssembly System Interface (WASI) and its extended specification (WASIX). WASI provides a standard system interface for WebAssembly modules to interact with the host environment, including filesystem operations, networking, process management, and I/O. WASIX extends WASI with additional capabilities such as process forking, threading, and socket operations.

For information about running WASI modules via the CLI, see [5.1 Running WebAssembly Modules](#5.1). For details on the core runtime architecture that executes WASI modules, see [2 Core Architecture](#2).

---

## What is WASI vs WASIX

**WASI** (WebAssembly System Interface) is a standardized system interface for WebAssembly that provides portable access to operating system functionality. The implementation supports multiple WASI versions through version detection in [lib/wasix/src/utils.rs:1-100]().

**WASIX** extends WASI with additional system capabilities:
- Process forking (`proc_fork`, `proc_exec`)
- Threading and synchronization primitives
- Advanced socket operations
- Deep sleep and asyncify support
- Journaling and checkpoint/restore

The codebase detects whether a module uses WASI or WASIX features through module import analysis:

```
is_wasi_module()  -> checks for standard WASI imports
is_wasix_module() -> checks for WASIX-specific imports
```

**Sources:** [lib/wasix/src/lib.rs:95-116](), [lib/wasix/src/utils.rs:1-200]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        WasmModule["WebAssembly Module<br/>with WASI imports"]
    end
    
    subgraph "Environment & Builder"
        WasiEnv["WasiEnv<br/>Runtime environment"]
        WasiEnvBuilder["WasiEnvBuilder<br/>Configuration builder"]
        WasiFunctionEnv["WasiFunctionEnv<br/>Function environment wrapper"]
    end
    
    subgraph "Syscall Layer"
        WasiSyscalls["WASI Syscalls<br/>fd_read, path_open, etc"]
        WasixSyscalls["WASIX Syscalls<br/>proc_fork, thread_spawn, etc"]
        SyscallDispatch["Syscall Dispatch<br/>wasmer:FunctionEnvMut"]
    end
    
    subgraph "State Management"
        WasiState["WasiState<br/>inodes, fs, signals"]
        WasiProcess["WasiProcess<br/>Process state"]
        WasiThread["WasiThread<br/>Thread state"]
    end
    
    subgraph "Virtual Subsystems"
        VirtualFS["virtual-fs<br/>FileSystem trait"]
        VirtualNet["virtual-net<br/>VirtualNetworking"]
        VirtualIO["virtual-mio<br/>Async I/O"]
    end
    
    WasmModule --> WasiFunctionEnv
    WasiFunctionEnv --> WasiEnv
    WasiEnvBuilder --> WasiEnv
    
    WasiEnv --> SyscallDispatch
    SyscallDispatch --> WasiSyscalls
    SyscallDispatch --> WasixSyscalls
    
    WasiEnv --> WasiState
    WasiEnv --> WasiProcess
    WasiEnv --> WasiThread
    
    WasiSyscalls --> VirtualFS
    WasiSyscalls --> VirtualNet
    WasiSyscalls --> VirtualIO
    
    WasixSyscalls --> VirtualFS
    WasixSyscalls --> VirtualNet
```

**Sources:** [lib/wasix/src/state/env.rs:127-220](), [lib/wasix/src/syscalls/mod.rs:1-150]()

---

## Core Environment: WasiEnv and WasiEnvBuilder

### WasiEnv Structure

`WasiEnv` is the central runtime environment for WASI execution. It encapsulates all state needed to execute WASI syscalls:

| Field | Type | Purpose |
|-------|------|---------|
| `state` | `Arc<WasiState>` | Shared state (filesystem, inodes, signals) |
| `process` | `WasiProcess` | Process-level state and metadata |
| `thread` | `WasiThread` | Thread-level state and execution context |
| `runtime` | `Arc<dyn Runtime>` | Runtime implementation (task manager, networking, etc) |
| `bin_factory` | `BinFactory` | Binary package resolution and loading |
| `capabilities` | `Capabilities` | Security capabilities and permissions |
| `control_plane` | `WasiControlPlane` | Process/thread lifecycle management |

**Sources:** [lib/wasix/src/state/env.rs:128-188]()

### WasiEnvBuilder

`WasiEnvBuilder` provides a fluent API for configuring a WASI environment before instantiation:

```mermaid
graph LR
    Builder["WasiEnvBuilder::new()"]
    
    Builder --> Args["args()"]
    Builder --> Envs["envs()"]
    Builder --> Preopen["preopen_dir()"]
    Builder --> MapDir["map_dir()"]
    Builder --> Stdin["stdin()"]
    Builder --> Stdout["stdout()"]
    Builder --> Runtime["runtime()"]
    Builder --> Caps["capabilities()"]
    
    Args --> BuildInit["build_init()"]
    Envs --> BuildInit
    Preopen --> BuildInit
    MapDir --> BuildInit
    Stdin --> BuildInit
    Stdout --> BuildInit
    Runtime --> BuildInit
    Caps --> BuildInit
    
    BuildInit --> WasiEnvInit["WasiEnvInit"]
    WasiEnvInit --> Instantiate["instantiate()"]
    Instantiate --> WasiEnv["WasiEnv"]
```

Key builder methods:

- **`args()`** - Set command-line arguments
- **`env()`/`envs()`** - Set environment variables
- **`preopen_dir()`** - Pre-open host directories
- **`map_dir()`** - Map host paths to guest paths
- **`sandbox_fs()`** - Set custom filesystem root
- **`stdin()`/`stdout()`/`stderr()`** - Override standard I/O
- **`runtime()`** - Set runtime implementation
- **`capabilities_mut()`** - Configure security capabilities
- **`uses()`** - Add WEBC package dependencies

**Sources:** [lib/wasix/src/state/builder.rs:47-103](), [lib/wasix/src/state/builder.rs:119-450]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Builder as WasiEnvBuilder
    participant Init as WasiEnvInit
    participant Env as WasiEnv
    participant CP as WasiControlPlane
    
    User->>Builder: new(program_name)
    User->>Builder: args(), env(), map_dir()
    User->>Builder: build_init()
    Builder->>Init: Create WasiEnvInit
    
    User->>Init: instantiate(module, store)
    Init->>CP: new_process(module_hash)
    CP-->>Init: WasiProcess
    Init->>CP: new_thread()
    CP-->>Init: WasiThreadHandle
    Init->>Env: WasiEnv::from_init()
    
    Env->>Env: Initialize filesystem
    Env->>Env: Create stdin/stdout/stderr
    Env->>Env: Mount preopened directories
    
    Env-->>User: WasiFunctionEnv
```

**Sources:** [lib/wasix/src/state/builder.rs:451-650](), [lib/wasix/src/state/env.rs:371-445]()

---

## Syscall Implementation

### Syscall Organization

Wasmer organizes syscalls into two main categories:

```mermaid
graph TB
    subgraph "lib/wasix/src/syscalls"
        ModSyscalls["mod.rs<br/>Common utilities"]
        
        subgraph "wasi/"
            WasiMod["mod.rs"]
            FdRead["fd_read.rs"]
            FdWrite["fd_write.rs"]
            PathOpen["path_open.rs"]
            PollOneoff["poll_oneoff.rs"]
        end
        
        subgraph "wasix/"
            WasixMod["mod.rs"]
            ProcFork["proc_fork.rs"]
            ProcExec["proc_exec3.rs"]
            ThreadSpawn["thread_spawn.rs"]
            EpollCreate["epoll_create.rs"]
            SocketConnect["sock_connect.rs"]
        end
    end
    
    ModSyscalls --> WasiMod
    ModSyscalls --> WasixMod
    
    WasiMod --> FdRead
    WasiMod --> FdWrite
    WasiMod --> PathOpen
    WasiMod --> PollOneoff
    
    WasixMod --> ProcFork
    WasixMod --> ProcExec
    WasixMod --> ThreadSpawn
    WasixMod --> EpollCreate
    WasixMod --> SocketConnect
```

**Sources:** [lib/wasix/src/syscalls/mod.rs:1-50](), [lib/wasix/src/syscalls/wasi/mod.rs:1-100](), [lib/wasix/src/syscalls/wasix/mod.rs:1-100]()

### Syscall Dispatch Mechanism

All WASI/WASIX syscalls follow a common pattern using `FunctionEnvMut`:

```
pub fn syscall_name<M: MemorySize>(
    mut ctx: FunctionEnvMut<'_, WasiEnv>,
    arg1: WasmPtr<Type, M>,
    arg2: u32,
    ...
) -> Result<Errno, WasiError>
```

The `FunctionEnvMut<WasiEnv>` provides:
- Access to `WasiEnv` state via `ctx.data()`
- Memory access via `ctx.data().memory_view(&ctx)`
- Store manipulation via `ctx.as_store_mut()`

**Sources:** [lib/wasix/src/syscalls/mod.rs:80-150]()

### Key WASI Syscalls

| Syscall | File | Purpose |
|---------|------|---------|
| `fd_read` | [wasi/fd_read.rs]() | Read from file descriptor |
| `fd_write` | [wasi/fd_write.rs]() | Write to file descriptor |
| `path_open` | [wasi/path_open.rs]() | Open file or directory |
| `poll_oneoff` | [wasi/poll_oneoff.rs]() | Poll multiple events |
| `fd_prestat_get` | [wasi/fd_prestat_get.rs]() | Get preopened directory info |
| `clock_time_get` | [wasi/clock_time_get.rs]() | Get current time |

**Sources:** [lib/wasix/src/syscalls/wasi/mod.rs:1-150]()

### Key WASIX Extensions

| Syscall | File | Purpose |
|---------|------|---------|
| `proc_fork` | [wasix/proc_fork.rs]() | Fork current process |
| `proc_exec3` | [wasix/proc_exec3.rs]() | Execute new program |
| `thread_spawn` | [wasix/thread_spawn.rs]() | Spawn new thread |
| `epoll_create` | [wasix/epoll_create.rs]() | Create epoll instance |
| `sock_connect` | [wasix/sock_connect.rs]() | Connect socket |
| `sock_listen` | [wasix/sock_listen.rs]() | Listen on socket |

**Sources:** [lib/wasix/src/syscalls/wasix/mod.rs:1-100]()

### Memory Access Patterns

WASI syscalls use typed pointers for memory safety:

```
WasmPtr<T, M>::new(offset)                 // Create pointer
  .read(&memory_view)                       // Read from memory
  .map_err(mem_error_to_wasi)?              // Convert errors

WasmSlice<T, M>::new(ptr, len)             // Create slice
  .access(&memory_view)                     // Access slice
  .map_err(mem_error_to_wasi)?
```

Common helper functions:
- `read_bytes()` - Read from guest memory to buffer
- `write_bytes()` - Write from buffer to guest memory
- `copy_from_slice()` - Copy slice data

**Sources:** [lib/wasix/src/syscalls/mod.rs:156-241]()

---

## Virtual Subsystems

### Virtual Filesystem (virtual-fs)

The virtual filesystem provides a platform-independent filesystem abstraction:

```mermaid
graph TB
    subgraph "FileSystem Trait"
        FS["FileSystem trait<br/>read_dir, create_dir, open_file"]
    end
    
    subgraph "Implementations"
        HostFS["PassthruFileSystem<br/>Host filesystem access"]
        MemFS["MemoryFileSystem<br/>In-memory filesystem"]
        TmpFS["TmpFileSystem<br/>Temporary storage"]
        WebCFS["WebCFileSystem<br/>WEBC archive access"]
        UnionFS["UnionFileSystem<br/>Layered filesystems"]
        OverlayFS["OverlayFileSystem<br/>Copy-on-write"]
        RootFS["RootFileSystemBuilder<br/>Virtual root"]
    end
    
    subgraph "File Operations"
        VirtualFile["VirtualFile trait<br/>read, write, seek, flush"]
    end
    
    subgraph "WASI Integration"
        WasiFs["WasiFs<br/>WASI filesystem state"]
        WasiInodes["WasiInodes<br/>Inode management"]
        Fd["Fd<br/>File descriptor"]
    end
    
    FS --> HostFS
    FS --> MemFS
    FS --> TmpFS
    FS --> WebCFS
    FS --> UnionFS
    FS --> OverlayFS
    FS --> RootFS
    
    VirtualFile --> Fd
    
    WasiFs --> WasiInodes
    WasiFs --> FS
    WasiInodes --> Fd
```

**Key types:**

- **`FileSystem` trait** - Core filesystem operations [lib/virtual-fs/src/lib.rs:1-200]()
- **`VirtualFile` trait** - File I/O operations [lib/virtual-fs/src/lib.rs:200-400]()
- **`WasiFs`** - WASI-specific filesystem state [lib/wasix/src/fs/mod.rs:1-100]()
- **`WasiInodes`** - Inode tracking and management [lib/wasix/src/fs/inode_guard.rs:1-100]()
- **`Fd`** - File descriptor wrapper [lib/wasix/src/fs/fd.rs:1-100]()

**Sources:** [lib/virtual-fs/Cargo.toml:1-60](), [lib/wasix/src/fs/mod.rs:1-200]()

### Virtual Networking (virtual-net)

Virtual networking provides platform-independent network operations:

```mermaid
graph TB
    subgraph "Core Abstractions"
        VNet["VirtualNetworking trait<br/>bridge, connect, listen"]
    end
    
    subgraph "Socket Types"
        VSocket["VirtualSocket<br/>Abstract socket"]
        VTcpSocket["VirtualTcpSocket<br/>TCP operations"]
        VUdpSocket["VirtualUdpSocket<br/>UDP operations"]
        VIcmpSocket["VirtualIcmpSocket<br/>ICMP operations"]
        VRawSocket["VirtualRawSocket<br/>Raw socket access"]
    end
    
    subgraph "Implementations"
        HostNet["LocalNetworking<br/>Native OS sockets"]
        SmolTCP["SmolTcpNetwork<br/>Userspace TCP/IP stack"]
        RemoteNet["RemoteNetworking<br/>Tunneled over WebSocket"]
    end
    
    subgraph "WASI Integration"
        InodeSocket["InodeSocket<br/>Socket inode"]
        InodeSocketKind["InodeSocketKind<br/>TCP, UDP, ICMP, Raw"]
    end
    
    VNet --> HostNet
    VNet --> SmolTCP
    VNet --> RemoteNet
    
    VSocket --> VTcpSocket
    VSocket --> VUdpSocket
    VSocket --> VIcmpSocket
    VSocket --> VRawSocket
    
    VNet --> VSocket
    
    InodeSocket --> InodeSocketKind
    InodeSocketKind --> VSocket
```

**Key components:**

- **`VirtualNetworking` trait** - Network operations interface [lib/virtual-net/src/lib.rs:1-200]()
- **Socket types** - `VirtualTcpSocket`, `VirtualUdpSocket`, etc [lib/virtual-net/src/socket.rs:1-300]()
- **`LocalNetworking`** - Host network implementation [lib/virtual-net/src/host.rs:1-500]()
- **`SmolTcpNetwork`** - Userspace TCP/IP stack using smoltcp [lib/virtual-net/src/smoltcp.rs:1-1000]()

**Sources:** [lib/virtual-net/Cargo.toml:1-85](), [lib/wasix/src/net/socket.rs:1-200]()

### Virtual I/O (virtual-mio)

Asynchronous I/O abstraction layer for file and network operations. Provides tokio-compatible async traits.

**Sources:** [lib/virtual-io/Cargo.toml:1-50]()

---

## Process and Thread Management

### Process Model

```mermaid
graph TB
    subgraph "Control Plane"
        CP["WasiControlPlane<br/>Process registry"]
        CPInner["ControlPlaneInner<br/>processes: HashMap"]
    end
    
    subgraph "Process"
        Process["WasiProcess<br/>Process state"]
        PID["WasiProcessId<br/>Unique process ID"]
        ProcessInner["WasiProcessInner<br/>threads, signals, children"]
    end
    
    subgraph "Thread"
        Thread["WasiThread<br/>Thread state"]
        TID["WasiThreadId<br/>Unique thread ID"]
        ThreadHandle["WasiThreadHandle<br/>Join handle"]
    end
    
    subgraph "Memory Layout"
        MemLayout["WasiMemoryLayout<br/>stack_upper, stack_lower"]
        StackSnapshot["StackSnapshot<br/>Rewind state"]
    end
    
    CP --> CPInner
    CPInner --> Process
    
    Process --> PID
    Process --> ProcessInner
    ProcessInner --> Thread
    
    Thread --> TID
    Thread --> ThreadHandle
    Thread --> MemLayout
    
    MemLayout --> StackSnapshot
```

### WasiProcess

`WasiProcess` represents a running WASI process:

| Field | Type | Purpose |
|-------|------|---------|
| `pid` | `WasiProcessId` | Unique process identifier |
| `module_hash` | `ModuleHash` | Hash of the loaded module |
| `compute` | `WasiProcessCheckpoint` | Process checkpoint/restore state |
| `inner` | `Arc<Mutex<WasiProcessInner>>` | Shared process state |

**Inner state includes:**
- Thread registry
- Signal handlers
- Child processes
- Exit code
- Snapshot triggers (for journaling)

**Sources:** [lib/wasix/src/os/task/process.rs:1-100](), [lib/wasix/src/os/task/process.rs:200-400]()

### WasiThread

`WasiThread` represents a thread within a WASI process:

| Field | Type | Purpose |
|-------|------|---------|
| `tid` | `WasiThreadId` | Unique thread identifier |
| `pid` | `WasiProcessId` | Parent process ID |
| `layout` | `WasiMemoryLayout` | Thread stack layout |
| `status` | `Arc<Mutex<TaskStatus>>` | Thread execution status |

**Sources:** [lib/wasix/src/os/task/thread.rs:1-200]()

### Fork Implementation

`proc_fork` creates a new process by duplicating the current one:

```mermaid
sequenceDiagram
    participant Parent as Parent Process
    participant Fork as proc_fork()
    participant CP as WasiControlPlane
    participant Child as Child Process
    participant Store as StoreSnapshot
    
    Parent->>Fork: Call proc_fork()
    Fork->>Store: capture_store_snapshot()
    Store-->>Fork: Store state
    
    Fork->>CP: new_process()
    CP-->>Fork: New WasiProcess
    
    Fork->>Parent: Fork WasiEnv state
    Fork->>Child: Create child WasiEnv
    
    Fork->>Store: restore_store_snapshot()
    Store-->>Child: Restored state
    
    Fork-->>Parent: Return child PID
    Fork-->>Child: Return 0
```

Key steps in [lib/wasix/src/syscalls/wasix/proc_fork.rs:1-300]():
1. Capture current store state (memory, globals)
2. Create new process via control plane
3. Fork `WasiEnv` and `WasiState`
4. Restore store state in child
5. Return appropriate values to parent/child

**Sources:** [lib/wasix/src/syscalls/wasix/proc_fork.rs:1-300]()

### Thread Spawning

`thread_spawn` creates a new thread sharing the same memory:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Spawn as thread_spawn()
    participant TM as TaskManager
    participant New as New Thread
    
    Main->>Spawn: thread_spawn(start_ptr)
    Spawn->>Spawn: Read ThreadStart struct
    
    Spawn->>Main: Create WasiThreadHandle
    Spawn->>New: Clone WasiEnv
    
    Spawn->>TM: task_wasm()
    TM->>New: Spawn thread task
    
    New->>New: Call start function
    
    Spawn-->>Main: Return thread ID
```

**Sources:** [lib/wasix/src/syscalls/wasix/thread_spawn.rs:1-300]()

---

## Journaling and State Snapshots

### Journal System Architecture

```mermaid
graph TB
    subgraph "Journal Traits"
        DynJournal["DynJournal<br/>Read + Write journal"]
        DynReadableJournal["DynReadableJournal<br/>Read-only journal"]
        JournalEffector["JournalEffector<br/>Apply journal events"]
    end
    
    subgraph "Journal Implementations"
        LogFile["LogFileJournal<br/>Append-only log"]
        Compacting["CompactingLogFileJournal<br/>Auto-compacting log"]
    end
    
    subgraph "Journal Events"
        Events["JournalEntry<br/>Syscall events"]
        InitModule["InitModuleV1"]
        ProcessExit["ProcessExitV1"]
        MemoryGrow["MemoryGrowV1"]
        FdWrite["FileDescriptorWriteV1"]
        Snapshot["SnapshotV1"]
    end
    
    subgraph "Snapshot Triggers"
        Triggers["SnapshotTrigger enum"]
        FirstListen["FirstListen"]
        FirstStdin["FirstStdin"]
        Periodic["PeriodicInterval"]
        Idle["Idle"]
        Explicit["Explicit"]
    end
    
    DynJournal --> LogFile
    DynJournal --> Compacting
    DynReadableJournal --> LogFile
    
    LogFile --> Events
    Events --> InitModule
    Events --> ProcessExit
    Events --> MemoryGrow
    Events --> FdWrite
    Events --> Snapshot
    
    Triggers --> FirstListen
    Triggers --> FirstStdin
    Triggers --> Periodic
    Triggers --> Idle
    Triggers --> Explicit
```

### Journal Integration

Journals are integrated into `WasiEnv` through builder configuration:

```rust
WasiEnv::builder("app")
    .add_read_only_journal(journal)     // Replay events
    .add_writable_journal(journal)      // Record events
    .add_snapshot_trigger(SnapshotTrigger::FirstListen)
    .with_snapshot_interval(Duration::from_secs(60))
```

**Sources:** [lib/wasix/src/state/builder.rs:84-98](), [lib/journal/src/lib.rs:1-200]()

### Snapshot Process

When a snapshot is triggered:

```mermaid
sequenceDiagram
    participant Syscall
    participant Trigger as Snapshot Trigger
    participant Journal as DynJournal
    participant State as WasiEnv
    participant Store as StoreSnapshot
    
    Syscall->>Trigger: Check trigger condition
    Trigger->>Journal: should_snapshot()?
    Journal-->>Trigger: true
    
    Trigger->>Store: capture_store_snapshot()
    Store->>Store: Capture memory
    Store->>Store: Capture globals
    Store-->>Trigger: Snapshot data
    
    Trigger->>State: Capture process state
    State-->>Trigger: Thread state, FDs, etc
    
    Trigger->>Journal: write_snapshot()
    Journal-->>Trigger: Complete
```

**Sources:** [lib/wasix/src/syscalls/journal/snapshot.rs:1-300](), [lib/journal/src/concrete/log_file.rs:1-500]()

### Checkpoint and Restore

Checkpointing saves the entire process state for later restoration:

| Component | What's Saved |
|-----------|-------------|
| Memory | All linear memory contents |
| Globals | All global variable values |
| File Descriptors | Open FDs and their states |
| Threads | Thread stacks and local state |
| Sockets | Socket states and buffers |
| Signals | Signal handlers and pending signals |

**Restore process:**
1. Load journal entries
2. Replay events in order
3. Restore memory and globals
4. Reconstruct file descriptors
5. Resume from checkpoint

**Sources:** [lib/wasix/src/syscalls/journal/mod.rs:1-200](), [lib/wasix/src/os/task/process.rs:400-800]()

---

## WASI Runners

Runners execute WASI modules in different contexts:

```mermaid
graph TB
    subgraph "Runner Types"
        WasiRunner["WasiRunner<br/>Standard WASI execution"]
        WcgiRunner["WcgiRunner<br/>CGI-style HTTP handler"]
        DcgiRunner["DcgiRunner<br/>Distributed CGI with checkpoints"]
        DProxyRunner["DProxyRunner<br/>HTTP proxy mode"]
    end
    
    subgraph "Common Options"
        CommonOpts["CommonWasiOptions<br/>args, env, mounts, capabilities"]
    end
    
    subgraph "Runtime Integration"
        Runtime["Arc dyn Runtime"]
        TaskManager["TaskManager"]
        PackageLoader["PackageLoader"]
    end
    
    WasiRunner --> CommonOpts
    WcgiRunner --> CommonOpts
    DcgiRunner --> CommonOpts
    DProxyRunner --> CommonOpts
    
    WasiRunner --> Runtime
    WcgiRunner --> Runtime
    DcgiRunner --> Runtime
    DProxyRunner --> Runtime
    
    Runtime --> TaskManager
    Runtime --> PackageLoader
```

### WasiRunner

Standard WASI execution for command-line programs:

```rust
let runner = WasiRunner::new()
    .with_args(["arg1", "arg2"])
    .with_env("KEY", "VALUE")
    .with_mapped_directories([("/host/path", "/guest/path")])
    .with_capabilities(capabilities);

runner.run_command("command", pkg, runtime)?;
```

**Sources:** [lib/wasix/src/runners/wasi.rs:23-100]()

### WCGI Runner

Web CGI runner for HTTP request handling:

```mermaid
sequenceDiagram
    participant HTTP as HTTP Server
    participant WCGI as WcgiRunner
    participant Instance as WASM Instance
    participant Stdio as stdin/stdout
    
    HTTP->>WCGI: Incoming request
    WCGI->>Instance: Prepare environment
    WCGI->>Stdio: Write CGI env + request
    
    WCGI->>Instance: Execute _start()
    Instance->>Stdio: Read request from stdin
    Instance->>Stdio: Write response to stdout
    
    Stdio-->>WCGI: Capture output
    WCGI-->>HTTP: Return HTTP response
```

**Key features:**
- HTTP request → stdin
- HTTP response ← stdout
- CGI environment variables
- Request/response streaming

**Sources:** [lib/wasix/src/runners/wcgi/mod.rs:1-300]()

### DCGI and DProxy Runners

Advanced runners with checkpoint/restore capabilities:

- **DCGI** - Distributed CGI with state snapshots between requests
- **DProxy** - HTTP proxy with persistent connections and state

**Sources:** [lib/wasix/src/runners/dcgi.rs:1-200](), [lib/wasix/src/runners/dproxy.rs:1-200]()

---

## CLI Integration

The `wasmer run` command integrates WASI through `Wasi` options:

```mermaid
graph LR
    CLI["wasmer run"]
    WasiOpts["Wasi struct<br/>CLI options"]
    PrepareRuntime["prepare_runtime()"]
    PrepareEnv["prepare()"]
    Builder["WasiEnvBuilder"]
    Execute["execute_wasi_module()"]
    
    CLI --> WasiOpts
    WasiOpts --> PrepareRuntime
    WasiOpts --> PrepareEnv
    PrepareEnv --> Builder
    Builder --> Execute
```

**Key options:**
- `--volume HOST:GUEST` - Mount directories
- `--env KEY=VALUE` - Set environment variables
- `--net` - Enable networking
- `--enable-threads` - Enable threading
- `--journal FILE` - Enable journaling
- `--snapshot-on TRIGGER` - Configure snapshots

**Sources:** [lib/cli/src/commands/run/wasi.rs:61-250](), [lib/cli/src/commands/run/mod.rs:1-200]()

---

## Error Handling

### WasiError

```rust
pub enum WasiError {
    Exit(ExitCode),              // Normal exit
    ThreadExit,                  // Thread exit
    DeepSleep(DeepSleepWork),   // Asyncify unwind
    UnknownWasiVersion,          // Version detection failed
    DlSymbolResolutionFailed(String),  // Dynamic linking error
}
```

**Sources:** [lib/wasix/src/lib.rs:122-133]()

### SpawnError

Errors during process/thread spawning:

```rust
pub enum SpawnError {
    CompileError { module_hash, error },
    InvalidABI,
    BinaryNotFound { binary },
    MissingEntrypoint { package_id },
    FileSystemError(ExtendedFsError),
    // ... more variants
}
```

**Sources:** [lib/wasix/src/lib.rs:139-207]()

---

## Type System

The WASI type system is defined in `wasmer-wasix-types`:

| Crate | Purpose |
|-------|---------|
| `wasmer-wasix-types` | WASI and WASIX type definitions |
| `wai-bindgen-wasmer` | WAI bindings for Wasmer |

**Key types:**
- `Errno` - Error codes
- `Fd` - File descriptor type
- `Filestat` - File metadata
- `Subscription` - Event subscription
- `Signal` - POSIX signals

**Sources:** [lib/wasi-types/Cargo.toml:1-46](), [lib/wai-bindgen-wasmer/Cargo.toml:1-47]()

---

## Deep Sleep and Asyncify

WASIX supports "deep sleep" for efficient async I/O using asyncify:

```mermaid
graph TB
    Syscall["Blocking syscall<br/>e.g., fd_read"]
    Check{"Can deep sleep?"}
    Asyncify["asyncify_start_unwind()"]
    Yield["Yield to host"]
    Complete["I/O completes"]
    Rewind["asyncify_start_rewind()"]
    Resume["Resume execution"]
    
    Syscall --> Check
    Check -->|Yes| Asyncify
    Check -->|No| Block["Block thread"]
    
    Asyncify --> Yield
    Yield --> Complete
    Complete --> Rewind
    Rewind --> Resume
```

**Requirements:**
- Module compiled with asyncify support
- `enable_deep_sleep` capability enabled
- Asyncify functions exported: `asyncify_start_unwind`, `asyncify_start_rewind`, `asyncify_get_state`

**Sources:** [lib/wasix/src/state/env.rs:327-363](), [lib/wasix/src/syscalls/mod.rs:300-500]()

---

# Page: WASIX Runtime Architecture

# WASIX Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)

</details>



This page explains the core WASIX runtime architecture, focusing on the `WasiEnv` environment structure, `WasiEnvBuilder` for configuration, and how WASI syscalls are implemented and dispatched to the runtime.

For details about virtual file system and networking subsystems, see [Virtual Subsystems](#4.2). For process and thread management, see [Process and Thread Management](#4.3). For journaling and state snapshots, see [Journaling and State Snapshots](#4.4).

## Overview

The WASIX runtime architecture centers around the `WasiEnv` structure, which provides the execution context for WebAssembly modules. The `WasiEnv` encapsulates all necessary state and resources, including:

- Process and thread state
- File system access and inodes
- Environment variables and arguments
- Runtime integration for task management
- Capabilities for security control
- Binary factory for package execution

**High-Level Architecture**

```mermaid
graph TD
    subgraph "Configuration Layer"
        Builder["WasiEnvBuilder"]
        RuntimeOptions["Runtime Options"]
        Capabilities["Capabilities"]
    end

    subgraph "Environment Layer"
        WasiEnv["WasiEnv"]
        WasiState["WasiState"]
        WasiFunctionEnv["WasiFunctionEnv"]
    end

    subgraph "Runtime Layer"
        Runtime["dyn Runtime"]
        TaskManager["VirtualTaskManager"]
        Engine["Engine"]
    end

    subgraph "Execution Layer"
        Syscalls["Syscall Implementations"]
        ModuleHandles["WasiModuleInstanceHandles"]
        Memory["WebAssembly Memory"]
    end

    Builder --> WasiEnv
    RuntimeOptions --> Builder
    Capabilities --> Builder
    
    WasiEnv --> WasiState
    WasiFunctionEnv --> WasiEnv
    
    WasiEnv --> Runtime
    Runtime --> TaskManager
    Runtime --> Engine
    
    Syscalls --> WasiFunctionEnv
    ModuleHandles --> Memory
    WasiFunctionEnv --> ModuleHandles
```

Sources:
- [lib/wasix/src/state/env.rs:127-187]()
- [lib/wasix/src/state/builder.rs:46-103]()
- [lib/wasix/src/state/func_env.rs:28-40]()

## WasiEnv Structure

The `WasiEnv` is the central runtime context for executing WASI/WASIX modules. It combines process state, thread state, filesystem access, and runtime integration into a single cohesive environment.

**WasiEnv Key Components**

```mermaid
classDiagram
    class WasiEnv {
        +control_plane: WasiControlPlane
        +process: WasiProcess
        +thread: WasiThread
        +layout: WasiMemoryLayout
        +state: Arc~WasiState~
        +bin_factory: BinFactory
        +runtime: Arc~dyn Runtime~
        +capabilities: Capabilities
        +enable_deep_sleep: bool
        +enable_journal: bool
        +pid() WasiProcessId
        +tid() WasiThreadId
        +runtime() dyn Runtime
        +tasks() Arc~dyn VirtualTaskManager~
    }

    class WasiState {
        +inodes: WasiInodes
        +fs: WasiFs
        +args: Mutex~Vec~String~~
        +envs: Mutex~Vec~(String, Vec~u8~)~~
        +signals: Mutex~Vec~SignalDisposition~~
        +preopen: Vec~PreopenedDir~
        +secret: [u8; 32]
        +futexs: HashMap
        +clock_offset: Mutex~Vec~i64~~
    }

    class WasiProcess {
        +pid: WasiProcessId
        +module_hash: ModuleHash
        +inner: LockableWasiProcessInner
        +finished: Arc~OwnedTaskStatus~
    }

    class WasiThread {
        +tid: WasiThreadId
        +memory_layout: WasiMemoryLayout
        +status: Arc~OwnedTaskStatus~
    }

    class Capabilities {
        +http_client: HttpClientCapabilityV1
        +threading: ThreadingCapabilities
    }

    WasiEnv --> WasiState
    WasiEnv --> WasiProcess
    WasiEnv --> WasiThread
    WasiEnv --> Capabilities
```

**Core Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `control_plane` | `WasiControlPlane` | Process management and coordination |
| `process` | `WasiProcess` | Current process state and metadata |
| `thread` | `WasiThread` | Current thread state and signals |
| `state` | `Arc<WasiState>` | Shared state (filesystem, args, env vars) |
| `runtime` | `Arc<dyn Runtime>` | Runtime implementation for task/network/etc |
| `capabilities` | `Capabilities` | Security permissions and restrictions |
| `bin_factory` | `BinFactory` | Binary package loading and execution |
| `enable_deep_sleep` | `bool` | Whether asyncify-based deep sleep is enabled |
| `enable_journal` | `bool` | Whether journaling is enabled |

Sources:
- [lib/wasix/src/state/env.rs:127-187]()
- [lib/wasix/src/state/mod.rs:1-44]()

## WasiEnvBuilder and Configuration

The `WasiEnvBuilder` provides a builder pattern for constructing and configuring a `WasiEnv` before execution.

**WasiEnvBuilder Configuration Flow**

```mermaid
graph LR
    New["WasiEnv::builder()"] --> Config["Configure Builder"]
    Config --> Args["args()"]
    Config --> Envs["env() / envs()"]
    Config --> Preopens["preopen_dir()"]
    Config --> Runtime["set_runtime()"]
    Config --> Caps["capabilities_mut()"]
    Config --> Build["build()"]
    Build --> Init["WasiEnvInit"]
    Init --> FromInit["WasiEnv::from_init()"]
    FromInit --> WasiEnv["WasiEnv"]
```

**Key Builder Methods:**

| Method | Purpose |
|--------|---------|
| `new(program_name)` | Create builder with program name as args\[0\] |
| `arg()` / `args()` | Add command-line arguments |
| `env()` / `envs()` | Add environment variables |
| `preopen_dir()` | Add pre-opened directories for filesystem access |
| `map_dir()` | Map host directory to guest path |
| `set_runtime()` | Set the Runtime implementation |
| `set_engine()` | Set the WebAssembly Engine |
| `capabilities_mut()` | Configure security capabilities |
| `add_webc()` | Add a WEBC package dependency |
| `add_snapshot_trigger()` | Configure journaling snapshot triggers |
| `build()` | Construct the WasiEnv |

**Configuration Example (from CLI):**

```rust
// From lib/cli/src/commands/run/wasi.rs
fn prepare(module, program_name, args, rt) -> Result<WasiEnvBuilder> {
    let mut builder = WasiEnv::builder(program_name)
        .runtime(rt)
        .args(args)
        .envs(self.env_vars.clone());
    
    // Mount directories
    for MappedDirectory { host, guest } in self.all_volumes() {
        root_fs.mount(guest, &fs_backing, host)?;
    }
    
    builder = builder
        .sandbox_fs(root_fs)
        .preopen_dir(Path::new("/"))?;
    
    // Set capabilities
    *builder.capabilities_mut() = self.capabilities();
    
    // Add journals (if enabled)
    for journal in read_only_journals {
        builder.add_read_only_journal(journal);
    }
    
    Ok(builder)
}
```

Sources:
- [lib/wasix/src/state/builder.rs:46-103]()
- [lib/wasix/src/state/builder.rs:166-335]()
- [lib/cli/src/commands/run/wasi.rs:307-410]()

## Runtime Configuration

The `Runtime` trait defines the interface for the underlying runtime that provides task management, networking, module caching, and other services to the WASI environment.

**Runtime Trait and PluggableRuntime**

```mermaid
classDiagram
    class Runtime {
        <<interface>>
        +networking() DynVirtualNetworking
        +task_manager() Arc~dyn VirtualTaskManager~
        +package_loader() Arc~dyn PackageLoader~
        +module_cache() Arc~dyn ModuleCache~
        +source() Arc~dyn Source~
        +engine() Engine
        +new_store() Store
        +http_client() Arc~dyn HttpClient~
        +tty() Option~Arc~dyn TtyBridge~~
    }

    class PluggableRuntime {
        +task_manager_impl: Arc~TokioTaskManager~
        +networking_impl: Arc~dyn VirtualNetworking~
        +module_cache_impl: Arc~dyn ModuleCache~
        +package_loader_impl: Arc~dyn PackageLoader~
        +source_impl: Arc~dyn Source~
        +engine: Engine
        +set_networking_implementation()
        +set_module_cache()
        +set_package_loader()
        +set_source()
    }

    class TokioTaskManager {
        +rt: RuntimeOrHandle
        +pool: Arc~ThreadPool~
        +spawn() Result
        +spawn_and_block_on() Result
        +sleep_now() Future
        +task_wasm() Result
    }

    Runtime <|.. PluggableRuntime : implements
    PluggableRuntime --> TokioTaskManager : uses
```

**Key Runtime Responsibilities:**

| Component | Interface | Purpose |
|-----------|-----------|---------|
| Task Manager | `VirtualTaskManager` | Async task scheduling and execution |
| Networking | `VirtualNetworking` | Network stack implementation |
| Module Cache | `ModuleCache` | Compiled module caching |
| Package Loader | `PackageLoader` | Loading WEBC packages |
| Source | `Source` | Resolving package sources (registry, filesystem) |
| Engine | `Engine` | WebAssembly compilation engine |
| HTTP Client | `HttpClient` | HTTP request capabilities |
| TTY Bridge | `TtyBridge` | Terminal I/O handling |

**Runtime Initialization (from CLI):**

The CLI constructs a `PluggableRuntime` with configured implementations:

```rust
// From lib/cli/src/commands/run/wasi.rs:554-637
fn prepare_runtime(engine, env, rt_or_handle) -> Result<impl Runtime> {
    let tokio_task_manager = Arc::new(TokioTaskManager::new(rt_or_handle));
    let mut rt = PluggableRuntime::new(tokio_task_manager.clone());
    
    // Configure networking
    let network = virtual_net::host::LocalNetworking::default();
    rt.set_networking_implementation(network);
    
    // Configure package loader
    let loader = BuiltinPackageLoader::new()
        .with_cache_dir(checkout_dir)
        .with_shared_http_client(client);
    
    // Configure module cache
    let module_cache = wasmer_wasix::runtime::module_cache::in_memory()
        .with_fallback(FileSystemCache::new(cache_dir, tokio_task_manager));
    rt.set_module_cache(module_cache);
    
    rt.set_package_loader(loader)
        .set_source(registry)
        .set_engine(engine);
    
    Ok(rt)
}
```

Sources:
- [lib/wasix/src/runtime/mod.rs:24-138]()
- [lib/wasix/src/runtime/pluggable.rs:1-200]()
- [lib/cli/src/commands/run/wasi.rs:554-637]()

## Syscall Implementation and Dispatch

WASIX syscalls are the interface between WebAssembly modules and the runtime environment. Syscalls are implemented as Rust functions that receive a `FunctionEnvMut<WasiEnv>` context.

**Syscall Dispatch Architecture**

```mermaid
graph TB
    WasmModule["WebAssembly Module"]
    ImportFunc["Imported Function<br/>(e.g., fd_write)"]
    SyscallImpl["Syscall Implementation<br/>(Rust function)"]
    FunctionEnvMut["FunctionEnvMut&lt;WasiEnv&gt;"]
    WasiEnv["WasiEnv"]
    Resources["Resources<br/>(filesystem, network, etc.)"]
    
    WasmModule --> ImportFunc
    ImportFunc --> SyscallImpl
    SyscallImpl --> FunctionEnvMut
    FunctionEnvMut --> WasiEnv
    WasiEnv --> Resources
```

**Syscall Implementation Pattern:**

All WASIX syscalls follow a consistent pattern:

```rust
// Example from lib/wasix/src/syscalls/wasi/fd_write.rs
pub fn fd_write<M: MemorySize>(
    mut ctx: FunctionEnvMut<WasiEnv>,  // Context with WasiEnv
    fd: WasiFd,                         // File descriptor
    iovs: WasmPtr<__wasi_ciovec_t<M>>,  // I/O vectors (in WASM memory)
    iovs_len: M::Offset,                // Number of vectors
    nwritten: WasmPtr<M::Offset>        // Output: bytes written
) -> Result<Errno, WasiError> {
    // 1. Handle pending operations (signals, DL, etc)
    WasiEnv::do_pending_operations(&mut ctx)?;
    
    // 2. Access memory view
    let memory = unsafe { ctx.data().memory_view(&ctx) };
    
    // 3. Read from WASM memory
    let iovs_arr = iovs.slice(&memory, iovs_len)?;
    
    // 4. Get file descriptor from WasiState
    let fd_entry = ctx.data().state.fs.get_fd(fd)?;
    
    // 5. Perform operation (may be async)
    let bytes_written = __asyncify(&mut ctx, None, async {
        fd_entry.write_vectored(&buf).await
    })??;
    
    // 6. Write result to WASM memory
    nwritten.write(&memory, bytes_written)?;
    
    Ok(Errno::Success)
}
```

**Key Syscall Components:**

| Component | Purpose |
|-----------|---------|
| `FunctionEnvMut<WasiEnv>` | Mutable context providing access to WasiEnv and Store |
| `WasmPtr<T>` | Type-safe pointer into WASM linear memory |
| `memory_view()` | Access to WebAssembly linear memory |
| `__asyncify()` | Execute async operations with deep sleep support |
| `do_pending_operations()` | Process signals, DL operations, and exits |

**Import Object Generation:**

Syscalls are exposed to WebAssembly modules through an import object:

```rust
// From lib/wasix/src/lib.rs:356-442
pub fn generate_import_object_from_env(
    store: &mut impl AsStoreMut,
    ctx: &FunctionEnv<WasiEnv>,
    version: WasiVersion,
) -> Imports {
    let mut imports = match version {
        WasiVersion::Snapshot1 => generate_import_object_snapshot1(store, ctx),
        WasiVersion::Wasix64v1 => generate_import_object_wasix64_v1(store, ctx),
        // ... other versions
    };
    
    // Add WASI generic exports
    let exports_wasi_generic = wasi_exports_generic(store, ctx);
    imports.extend(&imports! {
        "wasi" => exports_wasi_generic,
    });
    
    imports
}

fn generate_import_object_snapshot1(store, env) -> Imports {
    namespace! {
        "fd_write" => Function::new_typed_with_env(store, env, fd_write::<Memory32>),
        "fd_read" => Function::new_typed_with_env(store, env, fd_read::<Memory32>),
        "path_open" => Function::new_typed_with_env(store, env, path_open::<Memory32>),
        // ... all other syscalls
    }
}
```

Sources:
- [lib/wasix/src/syscalls/mod.rs:305-358]()
- [lib/wasix/src/lib.rs:356-442]()
- [lib/wasix/src/syscalls/wasi/fd_write.rs:1-50]()

## WasiFunctionEnv and Module Initialization

The `WasiFunctionEnv` wraps a `WasiEnv` for use with Wasmer's function environment system and manages the initialization of WebAssembly modules.

**Initialization Flow**

```mermaid
sequenceDiagram
    participant Builder as WasiEnvBuilder
    participant Init as WasiEnvInit
    participant Env as WasiEnv
    participant FuncEnv as WasiFunctionEnv
    participant Store as Store
    participant Module as Module
    participant Instance as Instance
    
    Builder->>Init: build()
    Init->>Env: from_init()
    Env->>FuncEnv: new(store, env)
    FuncEnv->>Store: FunctionEnv::new()
    
    FuncEnv->>Module: instantiate(module, store)
    Module->>Instance: Instance::new(import_object)
    FuncEnv->>FuncEnv: initialize_handles_and_layout()
    
    opt If _initialize export exists
        FuncEnv->>Instance: call(_initialize)
    end
    
    FuncEnv->>FuncEnv: bootstrap()
    
    opt If journal exists
        FuncEnv->>FuncEnv: restore_snapshot()
    end
    
    Instance->>Instance: call(_start)
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `new(store, env)` | Create WasiFunctionEnv wrapping WasiEnv |
| `instantiate(module, store, memory)` | Instantiate module with WASI imports |
| `initialize_handles_and_layout()` | Extract memory, stack pointer, and function handles |
| `bootstrap()` | Initialize filesystem, restore journals, setup state |
| `import_object(store, module)` | Generate import object for module |

**Module Instantiation:**

The instantiation process involves:

1. **Import Object Creation**: Generate WASI/WASIX function imports based on module version
2. **Memory Handling**: Either import shared memory or export new memory
3. **Instance Creation**: Instantiate WebAssembly module
4. **Handle Extraction**: Extract memory, stack pointer, and special function handles
5. **Initialization Call**: Call `_initialize` if present (for reactors)
6. **Bootstrap**: Restore journals and setup environment

**WasiModuleInstanceHandles:**

The handles structure stores references to key module components:

```rust
// From lib/wasix/src/state/handles.rs
pub struct WasiModuleInstanceHandles {
    pub memory: Memory,
    pub instance: Instance,
    pub stack_pointer: Option<Global>,
    pub start: Option<TypedFunction<(), ()>>,
    pub thread_spawn: Option<TypedFunction<(i32, i32), i32>>,
    pub signal: Option<TypedFunction<i32, ()>>,
    pub asyncify_start_unwind: Option<TypedFunction<u32, ()>>,
    pub asyncify_stop_unwind: Option<TypedFunction<(), ()>>,
    pub asyncify_start_rewind: Option<TypedFunction<u32, ()>>,
    pub asyncify_stop_rewind: Option<TypedFunction<(), ()>>,
    pub asyncify_get_state: Option<TypedFunction<(), i32>>,
}
```

Sources:
- [lib/wasix/src/state/func_env.rs:28-96]()
- [lib/wasix/src/state/func_env.rs:114-265]()
- [lib/wasix/src/state/env.rs:437-628]()

## Deep Sleep and Asyncify

WASIX supports "deep sleep" - the ability to pause WASM execution during async operations without blocking the thread. This is implemented using the asyncify mechanism.

**Deep Sleep Architecture**

```mermaid
graph TB
    Syscall["Syscall (e.g., fd_read)"]
    Asyncify["__asyncify_with_deep_sleep()"]
    Check{"Deep sleep<br/>timeout?"}
    Continue["Continue polling"]
    Unwind["deep_sleep()<br/>Asyncify unwind"]
    SaveState["Capture rewind state"]
    TaskManager["TaskManager::resume_wasm_after_poller()"]
    Poller["Wait for I/O"]
    Rewind["Asyncify rewind"]
    Resume["Resume execution"]
    
    Syscall --> Asyncify
    Asyncify --> Check
    Check -->|No timeout| Continue
    Check -->|Timeout reached| Unwind
    Unwind --> SaveState
    SaveState --> TaskManager
    TaskManager --> Poller
    Poller --> Rewind
    Rewind --> Resume
```

**Deep Sleep Implementation:**

Deep sleep allows a WASM thread to be unloaded from memory while waiting for an async operation:

```rust
// From lib/wasix/src/syscalls/mod.rs:485-561
pub(crate) fn __asyncify_with_deep_sleep<M: MemorySize, T, Fut>(
    mut ctx: FunctionEnvMut<WasiEnv>,
    work: Fut,
) -> Result<AsyncifyAction<T>, WasiError>
where
    T: serde::Serialize + serde::de::DeserializeOwned,
    Fut: Future<Output = T> + Send + Sync + 'static,
{
    let deep_sleep_time = match ctx.data().enable_journal {
        true => Duration::from_micros(100),
        false => Duration::from_millis(50),
    };
    
    let mut trigger = Box::pin(work);
    let tasks = ctx.data().tasks().clone();
    
    let work = async move {
        tokio::select! {
            // Poll the work
            res = AsyncifyPoller { ctx: &mut ctx, work: &mut trigger } => {
                AsyncifyAction::Finish(ctx, res?)
            },
            // Or deep sleep after timeout
            _ = tasks.sleep_now(deep_sleep_time) => {
                // Capture state and unwind
                deep_sleep::<M>(ctx, Box::pin(async move {
                    let result = trigger.await;
                    bincode::serde::encode_to_vec(&result, config::legacy())
                        .unwrap()
                        .into()
                }))?;
                AsyncifyAction::Unwind
            },
        }
    };
    
    block_on(work)
}
```

**Asyncify Functions:**

When deep sleep is enabled, the WASM module must export asyncify functions:

| Export | Purpose |
|--------|---------|
| `asyncify_start_unwind` | Begin stack unwinding |
| `asyncify_stop_unwind` | Complete unwinding |
| `asyncify_start_rewind` | Begin stack rewinding |
| `asyncify_stop_rewind` | Complete rewinding |
| `asyncify_get_state` | Get asyncify state |

**Capabilities for Deep Sleep:**

```rust
// From lib/wasix/src/state/env.rs:327-363
unsafe fn capable_of_deep_sleep(&self) -> bool {
    self.deep_sleep_capability_requested() 
        && self.deep_sleep_supported_by_module()
}

fn deep_sleep_supported_by_module(&self) -> bool {
    self.try_inner()
        .map(|handles| {
            handles.static_module_instance_handles()
                .map(|h| {
                    h.asyncify_get_state.is_some()
                        && h.asyncify_start_rewind.is_some()
                        && h.asyncify_start_unwind.is_some()
                })
                .unwrap_or(false)
        })
        .unwrap_or(false)
}
```

Sources:
- [lib/wasix/src/syscalls/mod.rs:485-561]()
- [lib/wasix/src/state/env.rs:327-363]()
- [lib/wasix/src/rewind.rs:1-200]()

## Execution Lifecycle

The complete lifecycle of executing a WASIX module involves several coordinated steps from configuration through execution to cleanup.

**Complete Execution Flow**

```mermaid
sequenceDiagram
    participant CLI as wasmer run
    participant Builder as WasiEnvBuilder
    participant Runtime as PluggableRuntime
    participant Env as WasiEnv
    participant FuncEnv as WasiFunctionEnv
    participant Module as Module
    participant TaskMgr as TokioTaskManager
    participant Exec as spawn_exec_module
    
    CLI->>Builder: Configure environment
    CLI->>Runtime: prepare_runtime(engine, ...)
    Runtime->>Runtime: Set task_manager, networking, etc.
    
    Builder->>Env: build()
    Env->>Env: from_init(...)
    
    CLI->>FuncEnv: new(store, env)
    FuncEnv->>Module: instantiate(module, store)
    Module->>Module: Create import object
    Module->>Module: Instance::new(...)
    FuncEnv->>FuncEnv: initialize_handles_and_layout()
    
    opt Bootstrap
        FuncEnv->>FuncEnv: bootstrap()
        FuncEnv->>FuncEnv: Restore journals if present
    end
    
    CLI->>Exec: spawn_exec_module(module, env, runtime)
    Exec->>TaskMgr: task_wasm(TaskWasm::new(...))
    
    loop Module Execution
        TaskMgr->>Module: Call _start()
        Module->>Module: Execute WASM
        Module->>FuncEnv: Invoke syscall
        FuncEnv->>Env: Access state/resources
        Env->>Module: Return result
    end
    
    Module->>Env: Set exit code
    Env->>Env: blocking_on_exit()
    Env->>CLI: Return status
```

**Key Execution Steps:**

1. **Configuration**: `WasiEnvBuilder` configures arguments, environment, filesystem, capabilities
2. **Runtime Setup**: `PluggableRuntime` initialized with task manager, networking, module cache
3. **Environment Creation**: `WasiEnv::from_init()` creates process and thread
4. **Module Instantiation**: Import object generated, module instantiated with WASI imports
5. **Handle Initialization**: Memory, stack pointer, and function handles extracted
6. **Bootstrap**: Journals restored, filesystem initialized
7. **Task Spawning**: `spawn_exec_module()` creates async task
8. **Execution**: `_start` or entry function called, syscalls dispatched
9. **Exit**: Exit code set, resources cleaned up

Sources:
- [lib/wasix/src/runners/wasi.rs:331-411]()
- [lib/wasix/src/bin_factory/exec.rs:123-156]()
- [lib/cli/src/commands/run/mod.rs:119-337]()

## Capabilities and Security

The `Capabilities` structure provides fine-grained security control over what resources and operations a WASI module can access.

**Capabilities Structure**

```mermaid
classDiagram
    class Capabilities {
        +http_client: HttpClientCapabilityV1
        +threading: ThreadingCapabilities
        +insecure_allow_all: bool
    }

    class HttpClientCapabilityV1 {
        +allowed_hosts: Option~HashSet~String~~
        +denied_hosts: Option~HashSet~String~~
        +max_concurrent_requests: Option~u32~
        +new_allow_all() Self
        +can_access_domain(host) bool
    }

    class ThreadingCapabilities {
        +max_threads: Option~u32~
        +enable_asynchronous_threading: bool
        +enable_exponential_cpu_backoff: Option~Duration~
        +enable_deep_sleep: bool
    }

    Capabilities --> HttpClientCapabilityV1
    Capabilities --> ThreadingCapabilities
```

**Capability Configuration (from CLI):**

```rust
// From lib/cli/src/commands/run/wasi.rs:538-552
pub fn capabilities(&self) -> Capabilities {
    let mut caps = Capabilities::default();
    
    if self.http_client {
        caps.http_client = HttpClientCapabilityV1::new_allow_all();
    }
    
    if let Some(enable_async_threads) = self.enable_async_threads {
        caps.threading.enable_asynchronous_threading = enable_async_threads;
    }
    
    caps.threading.enable_exponential_cpu_backoff =
        self.enable_cpu_backoff.map(Duration::from_millis);
    
    caps
}
```

**Security Enforcement:**

Capabilities are checked at various points:

1. **HTTP Requests**: `HttpClientCapabilityV1::can_access_domain()` validates host access
2. **Thread Spawning**: `ThreadingCapabilities::max_threads` limits concurrent threads
3. **Deep Sleep**: `enable_deep_sleep` controls asyncify-based suspension
4. **CPU Backoff**: `enable_exponential_cpu_backoff` throttles runaway processes

**Default Capabilities:**

By default, capabilities are restrictive:
- HTTP client disabled
- Threading enabled but without async threading
- No CPU backoff
- Deep sleep disabled

This ensures WebAssembly modules run in a secure sandbox unless explicitly granted additional permissions.

Sources:
- [lib/wasix/src/capabilities.rs:1-150]()
- [lib/cli/src/commands/run/wasi.rs:538-552]()
- [lib/wasix/src/state/builder.rs:82-83]()

## CLI Integration

The `Wasi` struct in the CLI provides command-line options for configuring the WASIX runtime environment.

**CLI WASI Options**

```rust
// From lib/cli/src/commands/run/wasi.rs:61-250
#[derive(Debug, Parser, Clone, Default)]
pub struct Wasi {
    // Filesystem
    #[clap(long = "volume")]
    pub(crate) volumes: Vec<MappedDirectory>,
    
    #[clap(long = "cwd")]
    pub(crate) cwd: Option<PathBuf>,
    
    // Environment
    #[clap(long = "env")]
    pub(crate) env_vars: Vec<(String, String)>,
    
    #[clap(long)]
    pub(crate) forward_host_env: bool,
    
    // Packages
    #[clap(long = "use")]
    pub(crate) uses: Vec<String>,
    
    #[clap(long = "include-webc")]
    pub(super) include_webcs: Vec<PathBuf>,
    
    #[clap(long = "map-command")]
    pub(super) map_commands: Vec<String>,
    
    // Networking
    #[clap(long = "net")]
    pub networking: Option<Option<String>>,
    
    // Threading
    #[clap(long = "enable-async-threads")]
    pub enable_async_threads: Option<bool>,
    
    #[clap(long = "enable-cpu-backoff")]
    pub enable_cpu_backoff: Option<u64>,
    
    // Journaling
    #[cfg(feature = "journal")]
    #[clap(long = "journal")]
    pub read_only_journals: Vec<PathBuf>,
    
    #[cfg(feature = "journal")]
    #[clap(long = "journal-writable")]
    pub writable_journals: Vec<PathBuf>,
    
    #[cfg(feature = "journal")]
    #[clap(long = "snapshot-on")]
    pub snapshot_on: Vec<SnapshotTrigger>,
    
    // Capabilities
    #[clap(long)]
    pub http_client: bool,
}
```

**prepare_runtime Method:**

The CLI uses `prepare_runtime()` to construct a configured `PluggableRuntime`:

```rust
// From lib/cli/src/commands/run/wasi.rs:554-637
pub fn prepare_runtime(
    &self,
    engine: Engine,
    env: &WasmerEnv,
    pkg_cache_path: &Path,
    rt_or_handle: impl Into<RuntimeOrHandle>,
    preferred_webc_version: webc::Version,
    compiler_debug_dir_used: bool,
) -> Result<impl Runtime> {
    let tokio_task_manager = Arc::new(TokioTaskManager::new(rt_or_handle));
    let mut rt = PluggableRuntime::new(tokio_task_manager.clone());
    
    // Configure networking
    let has_networking = self.networking.is_some();
    let network = virtual_net::host::LocalNetworking::default();
    rt.set_networking_implementation(network);
    
    // Configure package loader
    let client = wasmer_wasix::http::default_http_client()?;
    let package_loader = self.prepare_package_loader(env, client.clone())?;
    
    // Configure source resolver
    let registry = self.prepare_source(env, client, preferred_webc_version)?;
    
    // Configure module cache
    if !self.disable_cache && !compiler_debug_dir_used {
        let cache_dir = env.cache_dir().join("compiled");
        let module_cache = in_memory()
            .with_fallback(FileSystemCache::new(cache_dir, tokio_task_manager));
        rt.set_module_cache(module_cache);
    }
    
    rt.set_package_loader(package_loader)
        .set_source(registry)
        .set_engine(engine);
    
    Ok(rt)
}
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:61-250]()
- [lib/cli/src/commands/run/wasi.rs:554-637]()
- [lib/cli/src/commands/run/mod.rs:83-111]()

## Integration with External Systems

WASIX can integrate with external systems, providing a bridge between WebAssembly and the outside world.

```mermaid
flowchart LR
    subgraph "WASIX Runtime"
        Module["WebAssembly Module"]
        VFS["Virtual Filesystem"]
        VNet["Virtual Network"]
        HTTP["HTTP Client"]
    end

    subgraph "External Systems"
        HostFS["Host Filesystem"]
        Network["Network Stack"]
        RemoteServices["Remote Services"]
        Registry["Package Registry"]
    end

    VFS <--> HostFS
    VNet <--> Network
    HTTP <--> RemoteServices
    Module <--> Registry
```

Key integration points include:

1. **Host Filesystem**: Mapping host directories into the virtual filesystem.
2. **Network Access**: Providing access to the host network stack with optional restrictions.
3. **HTTP Clients**: Allowing modules to make HTTP requests to remote services.
4. **Package Registry**: Fetching modules and packages from remote registries.
5. **Command Mapping**: Mapping commands in the module to host executables.
6. **TTY Access**: Providing access to terminal input/output.

Sources:
- [lib/wasix/src/runners/wasi_common.rs:201-228](lib/wasix/src/runners/wasi_common.rs:201-228)
- [lib/cli/src/commands/run/wasi.rs:95-122](lib/cli/src/commands/run/wasi.rs:95-122)
- [lib/wasix/src/runtime/package_loader/builtin_loader.rs:1-39](lib/wasix/src/runtime/package_loader/builtin_loader.rs:1-39)

## Summary

The WASIX Runtime Architecture provides a comprehensive system for executing WebAssembly modules with extended capabilities beyond standard WASI. It implements a process/thread model, virtual filesystem and networking, package management, task scheduling, and many other features that enable WebAssembly modules to run in a secure, sandboxed environment while still having access to the capabilities they need.

The architecture is designed to be modular and extensible, with well-defined interfaces between components that allow for different implementations of key subsystems. This modularity enables WASIX to run on different platforms, from desktop to cloud, while providing a consistent interface to WebAssembly modules.

---

# Page: Virtual Subsystems (File System and Networking)

# Virtual Subsystems (File System and Networking)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



This page documents the virtual file system and networking subsystems in Wasmer's WASI/WASIX implementation. These subsystems provide sandboxed access to file system and network resources through pluggable backend implementations. The `virtual-fs` and `virtual-net` crates define abstract interfaces, while WASIX provides the integration layer that exposes these capabilities to WebAssembly modules. For the broader WASI runtime architecture, see page 4.1.

## Virtual File System Architecture

The virtual file system provides an abstraction layer between WASI syscalls and underlying storage backends. The `virtual-fs` crate ([lib/virtual-fs/]()) defines the `FileSystem` trait and implementations, while WASIX integrates these into the runtime through `WasiFs` and `WasiInodes`.

### File System Component Architecture

```mermaid
flowchart TD
    subgraph "WASI Syscalls"
        path_open["path_open()"]
        fd_read["fd_read()"]
        fd_write["fd_write()"]
    end
    
    subgraph "WASIX Integration - lib/wasix/src/fs"
        WasiFs["WasiFs"]
        WasiInodes["WasiInodes"]
        fd_map["fd_map: RwLock&lt;FdMap&gt;"]
        preopen_fds["preopen_fds"]
        root_fs["root_fs: WasiFsRoot"]
    end
    
    subgraph "virtual-fs crate"
        FileSystem["trait FileSystem"]
        PassthruFileSystem["PassthruFileSystem"]
        MemoryFileSystem["MemoryFileSystem"]
        TmpFileSystem["TmpFileSystem"]
        UnionFileSystem["UnionFileSystem"]
        OverlayFileSystem["OverlayFileSystem"]
        RootFileSystemBuilder["RootFileSystemBuilder"]
    end
    
    subgraph "Backend Implementations"
        host_fs["Host FS\n(via PassthruFileSystem)"]
        tmp_fs["Tmp FS\n(in-memory tmpfs)"]
        mem_fs["Memory FS\n(HashMap-based)"]
        webc_fs["WebC FS\n(webc::WebC)"]
    end
    
    path_open --> WasiFs
    fd_read --> WasiFs
    fd_write --> WasiFs
    
    WasiFs --> fd_map
    WasiFs --> WasiInodes
    WasiFs --> root_fs
    
    root_fs --> RootFileSystemBuilder
    RootFileSystemBuilder --> UnionFileSystem
    UnionFileSystem --> PassthruFileSystem
    UnionFileSystem --> TmpFileSystem
    UnionFileSystem --> MemoryFileSystem
    
    PassthruFileSystem --> host_fs
    TmpFileSystem --> tmp_fs
    MemoryFileSystem --> mem_fs
```

**File System Component Architecture**: Shows how WASI syscalls flow through the WASIX filesystem layer to virtual-fs backends. The `WasiFs` struct manages file descriptors and inodes, while `RootFileSystemBuilder` constructs layered filesystem hierarchies.

Sources:
- [lib/wasix/src/fs/mod.rs]()
- [lib/virtual-fs/Cargo.toml:1-50]()
- [lib/cli/src/commands/run/wasi.rs:345-384]()

### Key Components

**WasiFs** ([lib/wasix/src/fs/mod.rs]()): Manages the virtual file system state including:
- `fd_map: RwLock<FdMap>` - Maps WASI file descriptors to `Fd` structures
- `preopen_fds: RwLock<Vec<u32>>` - Tracks preopened directory descriptors
- `root_fs: WasiFsRoot` - Root of the virtual filesystem hierarchy
- `current_dir: Mutex<String>` - Current working directory path

**WasiInodes** ([lib/wasix/src/fs/mod.rs]()): Manages inodes and provides reference-counted access to filesystem entries.

**FileSystem trait** ([lib/virtual-fs/]()): Core abstraction with implementations:
- `PassthruFileSystem` - Proxies calls to host filesystem
- `MemoryFileSystem` - In-memory HashMap-based storage
- `TmpFileSystem` - Temporary filesystem using `tempfile` crate
- `UnionFileSystem` - Overlays multiple filesystems
- `OverlayFileSystem` - Provides copy-on-write layering
- `WebcVolumeFileSystem` - Exposes WebC container volumes

**MappedDirectory** ([lib/cli/src/commands/run/wasi.rs:64-82]()): Represents a host directory mapped to a guest path via `--mapdir` or `--volume` flags.

Sources:
- [lib/wasix/src/state/env.rs:86-106]()
- [lib/virtual-fs/Cargo.toml:1-50]()
- [lib/cli/src/commands/run/wasi.rs:295-305]()

## Virtual Networking Architecture

The `virtual-net` crate ([lib/virtual-net/]()) provides network abstraction with pluggable backends. WASIX syscalls access network resources through the `VirtualNetworking` trait, enabling sandboxed socket operations with optional host network access.

### Network Component Architecture

```mermaid
flowchart TD
    subgraph "WASIX Syscalls"
        sock_open["sock_open()"]
        sock_connect["sock_connect()"]
        sock_send["sock_send()"]
        sock_recv["sock_recv()"]
    end
    
    subgraph "WASIX Integration - lib/wasix/src/net"
        InodeSocket["InodeSocket"]
        InodeSocketKind["InodeSocketKind\nTcp/Udp/Raw/Icmp"]
        net_error_into_wasi_err["net_error_into_wasi_err()"]
    end
    
    subgraph "Runtime Interface"
        Runtime_networking["Runtime::networking()"]
        DynVirtualNetworking["Arc&lt;DynVirtualNetworking&gt;"]
    end
    
    subgraph "virtual-net crate"
        VirtualNetworking["trait VirtualNetworking"]
        VirtualTcpSocket["VirtualTcpSocket"]
        VirtualUdpSocket["VirtualUdpSocket"]
        VirtualRawSocket["VirtualRawSocket"]
        Ruleset["Ruleset"]
    end
    
    subgraph "Backend Implementations"
        LocalNetworking["LocalNetworking\n(host-net feature)"]
        UnsupportedVirtualNetworking["UnsupportedVirtualNetworking"]
        smoltcp["smoltcp TCP/IP stack"]
    end
    
    sock_open --> InodeSocket
    sock_connect --> InodeSocket
    sock_send --> InodeSocket
    sock_recv --> InodeSocket
    
    InodeSocket --> InodeSocketKind
    InodeSocket --> Runtime_networking
    
    Runtime_networking --> DynVirtualNetworking
    DynVirtualNetworking --> VirtualNetworking
    
    VirtualNetworking --> Ruleset
    VirtualNetworking --> VirtualTcpSocket
    VirtualNetworking --> VirtualUdpSocket
    VirtualNetworking --> VirtualRawSocket
    
    VirtualNetworking -.->|"host-net"| LocalNetworking
    VirtualNetworking -.->|"default"| UnsupportedVirtualNetworking
    VirtualNetworking -.->|"userspace stack"| smoltcp
    
    LocalNetworking --> host_sockets["socket2/mio\nHost Sockets"]
```

**Network Component Architecture**: Illustrates how WASIX network syscalls flow through the runtime's networking interface to virtual-net backends. The `Ruleset` provides filtering, while backend selection depends on feature flags.

Sources:
- [lib/virtual-net/Cargo.toml:1-85]()
- [lib/wasix/src/syscalls/mod.rs:82-92]()
- [lib/cli/src/commands/run/wasi.rs:569-609]()

### Key Components

**VirtualNetworking trait** ([lib/virtual-net/]()): Core networking abstraction with methods:
- `bridge()` - Creates network bridges for inter-WASM communication
- `listen_tcp()` - Creates TCP listeners
- `connect_tcp()` - Establishes TCP connections
- `bind_udp()` - Creates UDP sockets
- `resolve()` - DNS resolution

**Backend Implementations**:
- `LocalNetworking` (requires `host-net` feature) - Uses `socket2` and `mio` for host network access
- `UnsupportedVirtualNetworking` - Stub that returns "not supported" errors
- `smoltcp` integration - Userspace TCP/IP stack for isolated networking

**Ruleset** ([lib/virtual-net/]()): Network filtering with rule syntax:
```
<rule-type>:<allow|deny>=<rule-expression>
```
Rule types: `dns`, `ipv4`, `ipv6` with patterns for domains/IPs and ports.

**InodeSocket** ([lib/wasix/src/net/]()): Wraps network sockets in the inode system, mapping them to file descriptors. Contains `InodeSocketKind` enum for different socket types (Tcp, Udp, Raw, Icmp).

**DynVirtualNetworking** ([lib/virtual-net/]()): Type alias `Arc<dyn VirtualNetworking + Send + Sync>` used throughout WASIX.

Sources:
- [lib/virtual-net/Cargo.toml:54-81]()
- [lib/cli/src/commands/run/wasi.rs:574-578]()
- [lib/wasix/src/syscalls/mod.rs:84-92]()

## Configuration and Usage

### File System Configuration

File system mounting is configured via CLI flags or the `WasiEnvBuilder` API.

#### CLI Volume Mounting

```mermaid
flowchart TD
    subgraph "CLI Parsing - lib/cli/src/commands/run/wasi.rs"
        volume_flag["--volume [HOST_DIR:]GUEST_DIR"]
        dir_flag["--dir DIR (legacy)"]
        mapdir_flag["--mapdir GUEST:HOST (legacy)"]
        parse_volume["parse_volume()"]
        parse_mapdir["parse_mapdir()"]
    end
    
    subgraph "Wasi Struct"
        volumes["volumes: Vec&lt;MappedDirectory&gt;"]
        pre_opened_directories["pre_opened_directories"]
        mapped_dirs["mapped_dirs"]
        all_volumes["all_volumes() -> Vec&lt;MappedDirectory&gt;"]
    end
    
    subgraph "WasiEnvBuilder"
        preopens["preopens: Vec&lt;PreopenedDir&gt;"]
        preopen_dir["preopen_dir(path)"]
        map_dir["map_dir(alias, path)"]
    end
    
    subgraph "Filesystem Construction"
        RootFileSystemBuilder_build["RootFileSystemBuilder::build()"]
        root_fs_mount["root_fs.mount(guest, fs, host)"]
        PassthruFileSystem_new["PassthruFileSystem::new(host_fs)"]
    end
    
    volume_flag --> parse_volume
    dir_flag --> pre_opened_directories
    mapdir_flag --> parse_mapdir
    
    parse_volume --> volumes
    parse_mapdir --> mapped_dirs
    
    volumes --> all_volumes
    pre_opened_directories --> all_volumes
    mapped_dirs --> all_volumes
    
    all_volumes --> preopens
    preopens --> preopen_dir
    preopens --> map_dir
    
    preopen_dir --> RootFileSystemBuilder_build
    map_dir --> root_fs_mount
    root_fs_mount --> PassthruFileSystem_new
```

**CLI Volume Mounting**: Traces how `--volume` flags flow from CLI parsing through `Wasi` struct to `WasiEnvBuilder`, ultimately creating filesystem mounts via `RootFileSystemBuilder`.

CLI examples:
```bash
wasmer run app.wasm --volume /host/data:/data
wasmer run app.wasm --dir ./local
wasmer run app.wasm --mapdir /app/config:/etc/myapp
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:64-82]()
- [lib/cli/src/commands/run/wasi.rs:295-305]()
- [lib/cli/src/commands/run/wasi.rs:451-507]()

### Network Configuration

The `--net` flag enables networking with optional ruleset filtering. Backend selection depends on features and runtime configuration.

#### Network Setup Flow

```mermaid
flowchart TD
    subgraph "CLI - lib/cli/src/commands/run/wasi.rs"
        net_flag["--net[=ruleset]"]
        http_client_flag["--http-client"]
        networking_field["networking: Option&lt;Option&lt;String&gt;&gt;"]
    end
    
    subgraph "Wasi::prepare_runtime()"
        has_networking["has_networking = networking.is_some()"]
        parse_ruleset["Ruleset::from_str(ruleset)"]
        create_net["create_networking(ruleset)"]
    end
    
    subgraph "create_networking()"
        check_host_net["#[cfg(feature = host-net)]"]
        LocalNetworking_new["LocalNetworking::new()"]
        UnsupportedVirtualNetworking_default["UnsupportedVirtualNetworking::default()"]
    end
    
    subgraph "PluggableRuntime"
        set_networking["rt.set_networking(net)"]
        DynVirtualNetworking_arc["Arc&lt;DynVirtualNetworking&gt;"]
    end
    
    subgraph "Capabilities"
        http_client_cap["capabilities.http_client"]
        HttpClientCapabilityV1["HttpClientCapabilityV1::new_allow_all()"]
    end
    
    net_flag --> networking_field
    http_client_flag --> http_client_cap
    
    networking_field --> has_networking
    has_networking --> parse_ruleset
    parse_ruleset --> create_net
    
    create_net --> check_host_net
    check_host_net -->|"enabled"| LocalNetworking_new
    check_host_net -->|"disabled"| UnsupportedVirtualNetworking_default
    
    LocalNetworking_new --> set_networking
    UnsupportedVirtualNetworking_default --> set_networking
    set_networking --> DynVirtualNetworking_arc
    
    http_client_cap --> HttpClientCapabilityV1
```

**Network Setup Flow**: Shows how `--net` flag parsing leads to `LocalNetworking` or `UnsupportedVirtualNetworking` based on feature flags, and how it's injected into the runtime.

Ruleset syntax examples:
```bash
# Allow specific domain and port
--net='dns:allow=example.com:80'

# Deny domain and subdomains
--net='dns:deny=*danger.xyz:*'

# Allow IPv4 socket on specific IP/port
--net='ipv4:allow=127.0.0.1:80/in'
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:115-135]()
- [lib/cli/src/commands/run/wasi.rs:569-609]()
- [lib/cli/src/commands/run/wasi.rs:538-552]()

## Implementation Details

### File System Initialization

The `WasiFs` struct is initialized through `WasiEnvBuilder` with support for multiple mount points and filesystem types.

#### Filesystem Construction and Mounting

```mermaid
flowchart TD
    subgraph "WasiEnvBuilder::build_init()"
        create_inodes["WasiInodes::new()"]
        create_fs_root["RootFileSystemBuilder::new()"]
        add_tty["with_tty(DeviceFile)"]
        add_mounts["Process mounts"]
        build_root["build()"]
    end
    
    subgraph "Mount Processing"
        MountedDirectory_struct["MountedDirectory { guest, fs }"]
        root_fs_mount["root_fs.mount(guest, &fs, host)"]
        PassthruFileSystem_check["PassthruFileSystem::new(host_backing)"]
    end
    
    subgraph "WasiFs Creation"
        WasiFs_new["WasiFs::new_with_preopen()"]
        create_stdin["create_stdin(&inodes)"]
        create_stdout["create_stdout(&inodes)"]
        create_stderr["create_stderr(&inodes)"]
        create_rootfd["create_rootfd()"]
        create_preopens["create_preopens(&inodes)"]
    end
    
    subgraph "FD Map"
        fd_map_init["fd_map: RwLock&lt;HashMap&lt;u32, Fd&gt;&gt;"]
        insert_stdio["Insert FD 0, 1, 2"]
        insert_root["Insert root FD"]
        insert_preopens_fds["Insert preopen FDs"]
    end
    
    create_inodes --> create_fs_root
    create_fs_root --> add_tty
    add_tty --> add_mounts
    add_mounts --> MountedDirectory_struct
    MountedDirectory_struct --> root_fs_mount
    root_fs_mount --> PassthruFileSystem_check
    add_mounts --> build_root
    
    build_root --> WasiFs_new
    WasiFs_new --> create_stdin
    create_stdin --> create_stdout
    create_stdout --> create_stderr
    create_stderr --> create_rootfd
    create_rootfd --> create_preopens
    
    create_stdin --> insert_stdio
    create_stdout --> insert_stdio
    create_stderr --> insert_stdio
    create_rootfd --> insert_root
    create_preopens --> insert_preopens_fds
    
    insert_stdio --> fd_map_init
    insert_root --> fd_map_init
    insert_preopens_fds --> fd_map_init
```

**Filesystem Construction and Mounting**: Details the initialization sequence from `WasiEnvBuilder::build_init()` through filesystem construction and FD map population. Standard descriptors (stdin/stdout/stderr) are created first, followed by root and preopen FDs.

The `relative_path_hack` module ([lib/wasix/src/fs/relative_path_hack.rs]()) handles path resolution:
- Relative paths like `./file` are converted to absolute paths `/file` 
- The special case `.` maps to the current directory setting
- This ensures WASI modules work with Unix-style absolute paths

Sources:
- [lib/wasix/src/state/builder.rs:263-384]()
- [lib/wasix/src/state/env.rs:281-306]()
- [lib/wasix/src/runners/wasi_common.rs:154-259]()

### Network Socket Implementation

Network operations are implemented in [lib/wasix/src/syscalls/wasix/]() with socket state tracked through `InodeSocket`.

#### Socket Syscall Implementation

```mermaid
flowchart TD
    subgraph "WASIX Syscalls - lib/wasix/src/syscalls/wasix/"
        sock_open_fn["sock_open(af, ty, proto)"]
        sock_connect_fn["sock_connect(sock, addr)"]
        sock_send_fn["sock_send(sock, buf, flags)"]
        sock_recv_fn["sock_recv(sock, buf, flags)"]
    end
    
    subgraph "Socket Creation"
        get_networking["env.runtime.networking()"]
        check_capability["capabilities.networking.check()"]
        create_inode["InodeSocket::new(kind)"]
        insert_fd["state.fs.create_fd()"]
    end
    
    subgraph "InodeSocket Operations"
        InodeSocket_struct["InodeSocket { kind, .. }"]
        InodeSocketKind_match["match kind"]
        Tcp_ops["Tcp(InodeSocketTcp)"]
        Udp_ops["Udp(InodeSocketUdp)"]
        Raw_ops["Raw(InodeSocketRaw)"]
    end
    
    subgraph "Virtual Network Calls"
        VirtualNetworking_connect_tcp["net.connect_tcp(addr)"]
        VirtualNetworking_bind_udp["net.bind_udp(addr)"]
        VirtualTcpSocket_send["socket.send(buf).await"]
        VirtualTcpSocket_recv["socket.recv(buf).await"]
    end
    
    subgraph "Backend - LocalNetworking"
        socket2_TcpStream["socket2::TcpStream"]
        mio_TcpStream["mio::net::TcpStream"]
        tokio_TcpStream["wrap with tokio"]
    end
    
    sock_open_fn --> get_networking
    get_networking --> check_capability
    check_capability --> create_inode
    create_inode --> InodeSocket_struct
    create_inode --> insert_fd
    
    sock_connect_fn --> InodeSocket_struct
    InodeSocket_struct --> InodeSocketKind_match
    InodeSocketKind_match --> Tcp_ops
    InodeSocketKind_match --> Udp_ops
    InodeSocketKind_match --> Raw_ops
    
    Tcp_ops --> VirtualNetworking_connect_tcp
    Udp_ops --> VirtualNetworking_bind_udp
    
    sock_send_fn --> VirtualTcpSocket_send
    sock_recv_fn --> VirtualTcpSocket_recv
    
    VirtualNetworking_connect_tcp --> socket2_TcpStream
    socket2_TcpStream --> mio_TcpStream
    mio_TcpStream --> tokio_TcpStream
```

**Socket Syscall Implementation**: Shows the call flow from WASIX syscalls through `InodeSocket` and `VirtualNetworking` to backend implementations. The `LocalNetworking` backend uses `socket2` for socket creation and `mio`/`tokio` for async I/O.

The `Ruleset` filtering ([lib/virtual-net/]()) is applied in `LocalNetworking` methods before actual socket operations:
- `connect_tcp()` checks rules before establishing connections
- `bind_udp()` validates bind addresses against rules
- `resolve()` filters DNS queries based on domain rules

Sources:
- [lib/wasix/src/syscalls/wasix/sock_open.rs]()
- [lib/wasix/src/syscalls/wasix/sock_connect.rs]()
- [lib/cli/src/commands/run/wasi.rs:574-609]()

## Syscall Interface

### File System Syscalls

WASI file operations are implemented in [lib/wasix/src/syscalls/wasi/]():

| Syscall | Implementation | Description |
|---------|----------------|-------------|
| `path_open` | `path_open.rs` | Open file at path, returns FD |
| `fd_read` | `fd_read.rs` | Read from FD into iovecs |
| `fd_write` | `fd_write.rs` | Write from iovecs to FD |
| `fd_close` | `fd_close.rs` | Close FD, deallocate resources |
| `fd_seek` | `fd_seek.rs` | Change FD position |
| `fd_fdstat_get` | `fd_fdstat_get.rs` | Get FD metadata and flags |
| `path_create_directory` | `path_create_directory.rs` | Create directory |
| `path_unlink_file` | `path_unlink_file.rs` | Remove file |
| `path_readlink` | `path_readlink.rs` | Read symbolic link |

### Network Syscalls

WASIX network operations are implemented in [lib/wasix/src/syscalls/wasix/]():

| Syscall | Implementation | Description |
|---------|----------------|-------------|
| `sock_open` | `sock_open.rs` | Create socket (TCP/UDP/Raw) |
| `sock_bind` | `sock_bind.rs` | Bind to local address |
| `sock_listen` | `sock_listen.rs` | Listen for connections |
| `sock_accept` | `sock_accept.rs` | Accept connection, return new FD |
| `sock_connect` | `sock_connect.rs` | Connect to remote address |
| `sock_recv` | `sock_recv.rs` | Receive data from socket |
| `sock_send` | `sock_send.rs` | Send data to socket |
| `sock_shutdown` | `sock_shutdown.rs` | Shutdown read/write |
| `resolve` | `resolve.rs` | DNS resolution |

Sources:
- [lib/wasix/src/syscalls/wasi/fd_read.rs]()
- [lib/wasix/src/syscalls/wasi/fd_write.rs]()
- [lib/wasix/src/syscalls/wasix/sock_open.rs]()
- [lib/wasix/src/syscalls/wasix/sock_connect.rs]()

## Runtime Integration

### WasiEnv and Runtime Interface

The `WasiEnv` struct integrates filesystem and networking through the `Runtime` trait:

```mermaid
flowchart TD
    subgraph "WasiEnv - lib/wasix/src/state/env.rs"
        runtime["runtime: Arc&lt;dyn Runtime&gt;"]
        state["state: Arc&lt;WasiState&gt;"]
        process["process: WasiProcess"]
        thread["thread: WasiThread"]
    end
    
    subgraph "WasiState"
        fs["fs: WasiFs"]
        inodes["inodes: WasiInodes"]
        preopen["preopen: Vec&lt;String&gt;"]
    end
    
    subgraph "Runtime trait - lib/wasix/src/runtime/mod.rs"
        networking_method["networking() -> Arc&lt;DynVirtualNetworking&gt;"]
        http_client_method["http_client() -> DynHttpClient"]
        tty_method["tty() -> TtyBridge"]
        task_manager_method["task_manager() -> VirtualTaskManager"]
    end
    
    subgraph "PluggableRuntime"
        net_field["net: Option&lt;DynVirtualNetworking&gt;"]
        http_field["http: Option&lt;DynHttpClient&gt;"]
        task_mgr_field["task_manager: TokioTaskManager"]
    end
    
    runtime --> networking_method
    runtime --> http_client_method
    runtime --> tty_method
    runtime --> task_manager_method
    
    state --> fs
    state --> inodes
    state --> preopen
    
    networking_method --> net_field
    http_client_method --> http_field
    task_manager_method --> task_mgr_field
```

**WasiEnv and Runtime Interface**: Shows how `WasiEnv` accesses virtual subsystems through the `Runtime` trait. The `PluggableRuntime` implements this trait with configurable backends.

### Thread Safety

All virtual subsystems use thread-safe synchronization primitives:

**WasiFs** uses:
- `fd_map: RwLock<HashMap<u32, Fd>>` - Read-write lock for FD table
- `preopen_fds: RwLock<Vec<u32>>` - Locked preopen list
- `current_dir: Mutex<String>` - Mutex for current directory

**InodeSocket** uses:
- Internal `Arc<Mutex<T>>` for socket state
- Thread-safe reference counting for shared access across threads

File descriptors and sockets can be safely shared between threads spawned via `thread_spawn()` ([lib/wasix/src/syscalls/wasix/thread_spawn.rs]()).

### Async I/O with virtual-mio

Both filesystems and networking use `virtual-mio` ([lib/virtual-io/]()) for async I/O:
- `VirtualFile` trait provides async `read()`/`write()` methods
- `VirtualTcpSocket` provides async `send()`/`recv()` methods
- Integration with tokio runtime via `TokioTaskManager`

Deep sleep support enables efficient async I/O without busy-waiting, suspending thread execution during I/O waits.

Sources:
- [lib/wasix/src/state/env.rs:128-187]()
- [lib/wasix/src/runtime/mod.rs:46-109]()
- [lib/wasix/src/runtime/task_manager/tokio.rs:1-30]()

## Security Model

Virtual subsystems enforce sandboxing through capability-based access control.

### Filesystem Sandboxing

**Preopen-only access**: WASI modules cannot open arbitrary host paths. Access is limited to:
- Preopened directories specified via `--mapdir`/`--volume`
- Paths under preopened directories
- Standard descriptors (stdin/stdout/stderr)

**Rights enforcement**: Each `Fd` has associated `Rights` bitmask ([lib/wasix/src/fs/mod.rs]()):
- Controls permitted operations (read, write, seek, etc.)
- Checked on every syscall
- Child directories inherit reduced rights

**Path validation**: The `relative_path_hack` module normalizes paths to prevent traversal outside preopened directories.

### Network Sandboxing

**Opt-in networking**: Disabled by default, enabled via `--net` flag.

**Ruleset filtering** ([lib/virtual-net/]()): 
- Applied before socket operations in `LocalNetworking`
- Supports deny-by-default or allow-by-default modes
- Filters by domain, IP, port, and direction (inbound/outbound)

**Capability system** ([lib/wasix/src/capabilities.rs]()):
```rust
struct Capabilities {
    http_client: HttpClientCapabilityV1,
    threading: ThreadingCapability,
    // ...
}
```
Controls whether HTTP client access and other features are available.

**Backend isolation**: `UnsupportedVirtualNetworking` backend provides safe no-op implementation when networking is disabled.

Sources:
- [lib/wasix/src/state/builder.rs:451-507]()
- [lib/cli/src/commands/run/wasi.rs:538-552]()
- [lib/wasix/src/capabilities.rs]()

## Conclusion

The file system and networking capabilities in Wasmer's WASI/WASIX implementation provide a secure and flexible way for WebAssembly modules to interact with the host system. By virtualizing these resources and providing fine-grained access controls, the system ensures that modules can only access what they need while preventing unauthorized access to host resources.

The integration of these capabilities into the broader WASIX runtime environment allows for complex applications to be built using WebAssembly, with support for features like threading and asynchronous I/O that are essential for modern applications.

---

# Page: Process and Thread Management

# Process and Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)

</details>



This document describes the process and thread management subsystem in Wasmer's WASIX implementation. It covers the creation, lifecycle, and coordination of WebAssembly processes and threads, including forking, spawning, execution, and termination mechanisms.

For information about the WASIX runtime architecture and environment setup, see [WASIX Runtime Architecture](#4.1). For details on journaling and state snapshots that enable process checkpointing, see [Journaling and State Snapshots](#4.4).

## Overview

WASIX provides a POSIX-like process and threading model for WebAssembly modules. Processes are independent execution contexts with their own memory space (though memory can be shared in certain cases), while threads share memory and resources within a process. The system supports:

- **Process operations**: fork, vfork, exec, spawn, and termination
- **Thread operations**: spawn, join, signals, and synchronization
- **Task management**: Integration with async runtimes (primarily Tokio)
- **Advanced features**: Deep sleep, CPU backoff, and checkpointing

Sources: [lib/wasix/src/os/task/process.rs:1-400](), [lib/wasix/src/os/task/thread.rs:1-200](), [lib/wasix/src/state/env.rs:1-200]()

## Core Data Structures

### Process Representation

```mermaid
graph TB
    subgraph "Process Structure"
        WasiProcess["WasiProcess<br/>Main process handle"]
        WasiProcessInner["WasiProcessInner<br/>Protected inner state"]
        WasiProcessId["WasiProcessId<br/>Unique process ID"]
    end
    
    subgraph "Process State"
        Threads["threads: HashMap&lt;WasiThreadId, WasiThread&gt;<br/>Active threads"]
        Children["children: Vec&lt;WasiProcess&gt;<br/>Child processes"]
        Checkpoint["checkpoint: WasiProcessCheckpoint<br/>Snapshot coordination"]
        SignalIntervals["signal_intervals: HashMap<br/>Timed signals"]
    end
    
    subgraph "Synchronization"
        InnerLock["LockableWasiProcessInner<br/>Arc&lt;(Mutex, Condvar)&gt;"]
        FinishedStatus["finished: OwnedTaskStatus<br/>Exit code"]
        Waiting["waiting: AtomicU32<br/>Wait counter"]
    end
    
    WasiProcess --> WasiProcessId
    WasiProcess --> InnerLock
    WasiProcess --> FinishedStatus
    InnerLock --> WasiProcessInner
    WasiProcessInner --> Threads
    WasiProcessInner --> Children
    WasiProcessInner --> Checkpoint
    WasiProcessInner --> SignalIntervals
```

**Process Components:**

- **`WasiProcess`** [lib/wasix/src/os/task/process.rs:92-114](): The main process handle containing the process ID, module hash, parent reference, and inner state
- **`WasiProcessInner`** [lib/wasix/src/os/task/process.rs:155-214](): Protected state including thread map, child processes, checkpoint state, and signal intervals
- **`WasiProcessId`** [lib/wasix/src/os/task/process.rs:42-85](): A wrapper around a `u32` representing a unique process identifier

The `LockableWasiProcessInner` type alias [lib/wasix/src/os/task/process.rs:87]() provides synchronized access to the inner state using a mutex and condition variable for coordination during operations like checkpointing.

Sources: [lib/wasix/src/os/task/process.rs:42-214]()

### Thread Representation

```mermaid
graph TB
    subgraph "Thread Structure"
        WasiThread["WasiThread<br/>Thread handle"]
        WasiThreadId["WasiThreadId<br/>Thread identifier"]
        WasiThreadHandle["WasiThreadHandle<br/>External handle"]
    end
    
    subgraph "Thread State"
        Layout["layout: WasiMemoryLayout<br/>Stack and memory config"]
        StartType["start_type: ThreadStartType<br/>MainThread or ThreadSpawn"]
        Status["status: OwnedTaskStatus<br/>Running/finished state"]
        Signals["signals: Arc&lt;Mutex&lt;SignalState&gt;&gt;<br/>Pending signals"]
    end
    
    subgraph "Memory Layout"
        StackUpper["stack_upper: u64"]
        StackLower["stack_lower: u64"]
        StackSize["stack_size: u64"]
        GuardSize["guard_size: u64"]
        TlsBase["tls_base: Option&lt;u64&gt;"]
    end
    
    WasiThread --> WasiThreadId
    WasiThread --> Layout
    WasiThread --> StartType
    WasiThread --> Status
    WasiThread --> Signals
    
    WasiThreadHandle --> WasiThread
    
    Layout --> StackUpper
    Layout --> StackLower
    Layout --> StackSize
    Layout --> GuardSize
    Layout --> TlsBase
```

**Thread Components:**

- **`WasiThread`** [lib/wasix/src/os/task/thread.rs:95-161](): Represents an individual thread with its ID, memory layout, status, and signal handling
- **`WasiThreadHandle`** [lib/wasix/src/os/task/thread.rs:437-487](): An external handle for managing thread lifecycle, returned to callers
- **`WasiMemoryLayout`** [lib/wasix/src/os/task/thread.rs:55-82](): Describes the thread's stack boundaries, size, guard pages, and thread-local storage base
- **`ThreadStartType`** [wasmer_wasix_types::wasix::ThreadStartType](): Enum indicating whether this is a main thread or spawned via `thread_spawn`

Sources: [lib/wasix/src/os/task/thread.rs:27-487]()

## Process Management

### Process Creation Flow

```mermaid
graph TD
    Entry["Entry Point"]
    
    Entry --> Fork["proc_fork<br/>lib/wasix/src/syscalls/wasix/proc_fork.rs"]
    Entry --> Spawn["proc_spawn<br/>lib/wasix/src/syscalls/wasix/proc_spawn.rs"]
    Entry --> Exec["proc_exec3<br/>lib/wasix/src/syscalls/wasix/proc_exec3.rs"]
    Entry --> ForkEnv["proc_fork_env (vfork)<br/>lib/wasix/src/syscalls/wasix/proc_fork_env.rs"]
    
    Fork --> CreateProcess["WasiEnv::fork()<br/>Creates new WasiProcess"]
    Spawn --> LoadBinary["BinaryPackage::from_registry<br/>Load package"]
    Exec --> ReplaceProcess["Replace current process"]
    ForkEnv --> VFork["Create WasiVFork state"]
    
    CreateProcess --> NewProcess["WasiControlPlane::new_process<br/>Register in control plane"]
    LoadBinary --> SpawnExec["spawn_exec<br/>bin_factory/exec.rs"]
    ReplaceProcess --> DeepSleep["Deep sleep current thread"]
    VFork --> ForkWithRestore["Fork env + capture state"]
    
    NewProcess --> Thread["Create main thread"]
    SpawnExec --> Thread
    DeepSleep --> SpawnExec
    ForkWithRestore --> ChildProcess["Child process context"]
    
    Thread --> TaskManager["TaskManager::task_wasm<br/>Schedule execution"]
```

**Process Creation Methods:**

1. **`proc_fork`** [lib/wasix/src/syscalls/wasix/proc_fork.rs:23-148](): Traditional fork that duplicates the process, creating a child with copied state
   - Calls `WasiEnv::fork()` [lib/wasix/src/state/env.rs:228-261]() to create new process and thread
   - Uses asyncify to capture and restore execution state
   - Returns 0 in child, child PID in parent

2. **`proc_spawn`** [lib/wasix/src/syscalls/wasix/proc_spawn.rs](): Spawns a new process from a binary package
   - Loads binary via `BinaryPackage::from_registry` [lib/wasix/src/bin_factory/binary_package.rs]()
   - Creates new `WasiEnv` with `WasiEnvBuilder`
   - Calls `spawn_exec` [lib/wasix/src/bin_factory/exec.rs:27-44]() to launch

3. **`proc_exec3`** [lib/wasix/src/syscalls/wasix/proc_exec3.rs:23-148](): Replaces current process with a new program
   - Terminates current process threads
   - Loads new binary and creates fresh environment
   - Uses deep sleep to suspend current execution while spawning new one

4. **`proc_fork_env`** (vfork) [lib/wasix/src/syscalls/wasix/proc_fork_env.rs:5-96](): Lightweight fork that shares memory
   - Creates `WasiVFork` structure [lib/wasix/src/lib.rs:323-354]() with asyncify state
   - Child can only call `proc_exit2` or `proc_exec3`
   - Restores parent context when child exits or execs

Sources: [lib/wasix/src/syscalls/wasix/proc_fork.rs:1-148](), [lib/wasix/src/syscalls/wasix/proc_spawn.rs:1-200](), [lib/wasix/src/syscalls/wasix/proc_exec3.rs:1-148](), [lib/wasix/src/bin_factory/exec.rs:27-156]()

### Control Plane and Process Hierarchy

The `WasiControlPlane` manages the process tree and ensures proper cleanup:

```mermaid
graph TB
    ControlPlane["WasiControlPlane<br/>lib/wasix/src/os/task/control_plane/"]
    
    ControlPlane --> NewProcess["new_process(module_hash)<br/>Creates WasiProcess"]
    ControlPlane --> Terminate["terminate(pid)<br/>Kills process tree"]
    ControlPlane --> TaskCount["TaskCountGuard<br/>Tracks active threads"]
    
    NewProcess --> ProcessRegistry["Assigns unique WasiProcessId"]
    NewProcess --> ThreadLimit["Enforces max_task_count"]
    
    Terminate --> TermChildren["Terminate all children recursively"]
    Terminate --> SignalThreads["Send termination signals"]
    
    TaskCount --> MaxTasks["max_task_count: Option&lt;u32&gt;"]
    TaskCount --> CurrentTasks["task_count_current: AtomicU32"]
```

Key responsibilities:

- **Process Registration**: `new_process()` [lib/wasix/src/os/task/control_plane.rs]() assigns unique process IDs and tracks processes
- **Thread Limiting**: `TaskCountGuard` [lib/wasix/src/os/task/control_plane.rs]() enforces maximum concurrent threads via `max_task_count`
- **Hierarchy Management**: Parent-child relationships tracked via `parent: Option<Weak<RwLock<WasiProcessInner>>>` [lib/wasix/src/os/task/process.rs:98]()
- **Cleanup**: `terminate()` recursively terminates child processes and their threads

Sources: [lib/wasix/src/os/task/control_plane.rs:1-300](), [lib/wasix/src/os/task/process.rs:92-114]()

### Process Execution

The `spawn_exec_module` function orchestrates process execution:

**Execution Pipeline:**

```mermaid
sequenceDiagram
    participant Caller
    participant spawn_exec_module
    participant TaskManager
    participant run_exec
    participant Module
    
    Caller->>spawn_exec_module: (module, env, runtime)
    spawn_exec_module->>TaskManager: task_wasm(TaskWasm)
    Note over TaskManager: Schedules on thread pool
    
    TaskManager->>run_exec: Execute in task context
    run_exec->>Module: Call _initialize (if exists)
    run_exec->>run_exec: Bootstrap environment
    run_exec->>Module: Call _start function
    Note over Module: Execute main program
    Module-->>run_exec: Exit or error
    run_exec->>run_exec: Process result
    run_exec-->>TaskManager: Set exit status
```

Implementation details:

1. **`spawn_exec_module`** [lib/wasix/src/bin_factory/exec.rs:123-156](): 
   - Creates task manager handle
   - Wraps execution in `TaskWasm` with `run_exec` callback
   - Sets up pre-run hook to close CLOEXEC file descriptors
   - Returns `TaskJoinHandle` for awaiting completion

2. **`run_exec`** [lib/wasix/src/bin_factory/exec.rs:179-232]():
   - Guards thread with `WasiThreadRunGuard` to track running state
   - Calls `_initialize` export if present
   - Calls `WasiFunctionEnv::bootstrap()` to replay journals and restore state
   - Invokes `_start` function via `call_module`

3. **`call_module`** [lib/wasix/src/bin_factory/exec.rs:246-395]():
   - Handles rewind state for resuming from snapshots
   - Executes in `ContextSwitchingEnvironment` for proper signal handling
   - Manages vfork resume logic
   - Processes exit codes and errors

Sources: [lib/wasix/src/bin_factory/exec.rs:123-395]()

### Process Termination

```mermaid
graph TD
    ProcExit["proc_exit<br/>WASI syscall"]
    ProcExit2["proc_exit2<br/>WASIX syscall"]
    ThreadExit["thread_exit<br/>Thread termination"]
    
    ProcExit --> SetExitCode["Set process exit code"]
    ProcExit2 --> CheckVFork["Check for vfork context"]
    ThreadExit --> SetThreadStatus["Set thread status"]
    
    CheckVFork -->|VFork active| RestoreParent["Restore parent environment"]
    CheckVFork -->|No VFork| SetExitCode
    
    SetExitCode --> TermProcess["WasiProcess::terminate()"]
    RestoreParent --> SwapEnv["Swap WasiEnv with parent"]
    SetThreadStatus --> CheckMainThread["Is main thread?"]
    
    TermProcess --> SignalChildren["Signal child processes"]
    TermProcess --> MarkFinished["Mark process finished"]
    SwapEnv --> ReturnControl["Return to parent call site"]
    
    CheckMainThread -->|Yes| TermProcess
    CheckMainThread -->|No| ThreadCleanup["Clean up thread resources"]
```

**Exit Mechanisms:**

- **`proc_exit`** [lib/wasix/src/syscalls/wasi/proc_exit.rs:12-22](): Standard WASI exit, terminates entire process
- **`proc_exit2`** [lib/wasix/src/syscalls/wasix/proc_exit2.rs:13-82](): WASIX version that handles vfork contexts
  - If in vfork child, restores parent environment from `WasiVFork` [lib/wasix/src/syscalls/wasix/proc_exit2.rs:30-60]()
  - Swaps `WasiEnv` to resume parent execution
- **`thread_exit`** [lib/wasix/src/syscalls/wasix/thread_exit.rs](): Exits current thread only
  - Main thread exit terminates process
  - Worker thread exit just cleans up thread resources

Sources: [lib/wasix/src/syscalls/wasi/proc_exit.rs:1-22](), [lib/wasix/src/syscalls/wasix/proc_exit2.rs:1-82](), [lib/wasix/src/syscalls/wasix/thread_exit.rs:1-50]()

## Thread Management

### Thread Spawning

```mermaid
graph TD
    ThreadSpawnV2["thread_spawn_v2<br/>lib/wasix/src/syscalls/wasix/thread_spawn.rs:34"]
    
    ThreadSpawnV2 --> ReadStart["Read ThreadStart from memory"]
    ReadStart --> ParseLayout["Extract WasiMemoryLayout"]
    ParseLayout --> CreateHandle["WasiProcess::new_thread()"]
    
    CreateHandle --> ThreadStartType["ThreadStartType::ThreadSpawn"]
    CreateHandle --> RegisterThread["Add to process.threads map"]
    
    RegisterThread --> SpawnInternal["thread_spawn_internal_using_layout"]
    SpawnInternal --> ExtractMemory["Extract shared Memory handle"]
    SpawnInternal --> CloneEnv["Clone WasiEnv for thread"]
    
    CloneEnv --> SetLayout["Set thread.layout"]
    CloneEnv --> ConfigDeepSleep["Configure enable_deep_sleep"]
    
    SetLayout --> TaskWasm["Create TaskWasm with callback"]
    TaskWasm --> TaskManager["tasks.task_wasm()"]
    TaskManager --> ThreadPool["Schedule on thread pool"]
    
    ThreadPool --> ThreadEntry["Thread entry point"]
    ThreadEntry --> ReadArgs["Read function pointer from ThreadStart"]
    ThreadEntry --> CallFunction["Invoke user function"]
```

**Thread Spawning Flow:**

1. **`thread_spawn_v2`** [lib/wasix/src/syscalls/wasix/thread_spawn.rs:34-55]():
   - Reads `ThreadStart<M>` structure from guest memory containing stack configuration
   - Extracts `WasiMemoryLayout` with stack bounds, guard size, and TLS base [lib/wasix/src/syscalls/wasix/thread_spawn.rs:69-84]()
   - Creates thread handle via `WasiProcess::new_thread()` [lib/wasix/src/os/task/process.rs:347-383]()

2. **`thread_spawn_internal_using_layout`** [lib/wasix/src/syscalls/wasix/thread_spawn.rs:116-217]():
   - Clones parent `WasiEnv` for thread context
   - Configures deep sleep capability based on asyncify support
   - Captures shared memory handle from module
   - Creates `TaskWasm` with thread entry callback

3. **Thread Entry Callback** [lib/wasix/src/syscalls/wasix/thread_spawn.rs:152-217]():
   - Creates new `Store` if needed or reuses existing
   - Instantiates module with imports via `env.instantiate()`
   - Initializes handles and memory layout
   - Reads function pointer and argument from `ThreadStart`
   - Invokes the user's thread function

Sources: [lib/wasix/src/syscalls/wasix/thread_spawn.rs:34-217](), [lib/wasix/src/os/task/process.rs:347-383]()

### Thread Synchronization

```mermaid
graph TB
    subgraph "Thread Coordination"
        ThreadJoin["thread_join<br/>Wait for thread exit"]
        ThreadSignal["thread_signal<br/>Send signal to thread"]
        ProcJoin["proc_join<br/>Wait for child process"]
    end
    
    subgraph "Signal Handling"
        SignalState["SignalState<br/>(Vec&lt;Signal&gt;, Vec&lt;Waker&gt;)"]
        PopSignals["pop_signals()<br/>Consume pending signals"]
        PushSignal["push_signal()<br/>Queue new signal"]
        SignalSubscribe["signals_subscribe()<br/>Register waker"]
    end
    
    subgraph "Status Tracking"
        OwnedTaskStatus["OwnedTaskStatus<br/>Arc&lt;Mutex&lt;TaskStatus&gt;&gt;"]
        TaskStatus["TaskStatus<br/>Pending/Running/Finished"]
        TryJoin["try_join()<br/>Poll status"]
        SetFinished["set_status_finished()"]
    end
    
    ThreadJoin --> TryJoin
    ThreadSignal --> PushSignal
    ProcJoin --> TryJoin
    
    PushSignal --> SignalState
    PopSignals --> SignalState
    SignalSubscribe --> SignalState
    
    TryJoin --> OwnedTaskStatus
    SetFinished --> OwnedTaskStatus
    OwnedTaskStatus --> TaskStatus
```

**Synchronization Primitives:**

- **`thread_join`** [lib/wasix/src/syscalls/wasix/thread_join.rs](): Blocks until target thread exits
  - Calls `WasiThread::join()` [lib/wasix/src/os/task/thread.rs:264-278]() which uses `OwnedTaskStatus`
  - Supports timeout via `__asyncify` with duration parameter

- **`OwnedTaskStatus`** [lib/wasix/src/os/task/task_join_handle.rs](): Tracks thread lifecycle state
  - `TaskStatus::Pending` - Thread created but not started
  - `TaskStatus::Running` - Thread executing
  - `TaskStatus::Finished` - Thread exited with `Result<ExitCode, WasiRuntimeError>`
  - Uses mutex for state protection and waker list for async notification

- **Signal Delivery** [lib/wasix/src/os/task/thread.rs:163-248]():
  - `push_signal()` queues signals on thread
  - `pop_signals()` retrieves pending signals for processing
  - `signals_subscribe()` registers waker for async signal handling
  - Signals processed in `WasiEnv::process_signals_internal()` [lib/wasix/src/state/env.rs:740-822]()

Sources: [lib/wasix/src/syscalls/wasix/thread_join.rs:1-100](), [lib/wasix/src/os/task/thread.rs:163-278](), [lib/wasix/src/os/task/task_join_handle.rs:1-150]()

### Thread-Local Storage and Stack Layout

The `WasiMemoryLayout` structure defines thread memory configuration:

| Field | Type | Description |
|-------|------|-------------|
| `stack_upper` | `u64` | Top of stack (highest address) |
| `stack_lower` | `u64` | Bottom of stack (lowest address) |
| `stack_size` | `u64` | Total stack size in bytes |
| `guard_size` | `u64` | Size of guard pages for overflow detection |
| `tls_base` | `Option<u64>` | Base address for thread-local storage |

**Layout Usage:**

```mermaid
graph LR
    Memory["WebAssembly Linear Memory"]
    
    Memory --> GuardPages["Guard Pages<br/>(guard_size)"]
    GuardPages --> Stack["Thread Stack<br/>(stack_size)"]
    Stack --> TLS["Thread-Local Storage<br/>(at tls_base)"]
    TLS --> Heap["Heap and globals"]
    
    Stack -->|stack_lower| Bottom["Bottom address"]
    Stack -->|stack_upper| Top["Top address"]
```

**Implementation:**

- Main thread layout initialized in `WasiEnv::from_init()` [lib/wasix/src/state/env.rs:388]() with `WasiMemoryLayout::default()`
- Spawned thread layouts read from `ThreadStart` structure in guest memory [lib/wasix/src/syscalls/wasix/thread_spawn.rs:69-84]()
- Stack pointer validation performed during execution to detect overflow
- TLS base used by thread-local storage implementation in guest modules

Sources: [lib/wasix/src/os/task/thread.rs:55-82](), [lib/wasix/src/syscalls/wasix/thread_spawn.rs:69-84]()

## Task Manager Integration

### Virtual Task Manager Interface

```mermaid
graph TB
    VirtualTaskManager["VirtualTaskManager trait<br/>lib/wasix/src/runtime/task_manager/mod.rs"]
    
    VirtualTaskManager --> TaskWasm["task_wasm()<br/>Schedule WASM execution"]
    VirtualTaskManager --> SpawnAsync["spawn_async()<br/>Spawn async task"]
    VirtualTaskManager --> BlockOn["spawn_and_block_on()<br/>Synchronous execution"]
    VirtualTaskManager --> SleepNow["sleep_now()<br/>Async sleep"]
    VirtualTaskManager --> ResumeWasm["resume_wasm_after_poller()<br/>Deep sleep resume"]
    
    TaskWasm --> TaskWasmStruct["TaskWasm struct<br/>Contains module, env, callback"]
    SpawnAsync --> BoxFuture["BoxFuture&lt;Output&gt;"]
    BlockOn --> RuntimeBlock["Block current thread"]
    SleepNow --> AsyncDelay["Return sleep future"]
    ResumeWasm --> PollTrigger["Wait for I/O then resume"]
    
    TokioTaskManager["TokioTaskManager<br/>Tokio-based implementation"]
    TokioTaskManager -.implements.-> VirtualTaskManager
    
    TokioTaskManager --> TokioRuntime["RuntimeOrHandle<br/>Tokio runtime handle"]
    TokioTaskManager --> ThreadPool["ThreadPool<br/>rusty_pool for blocking work"]
```

**Key Methods:**

- **`task_wasm()`** [lib/wasix/src/runtime/task_manager/mod.rs:92-101](): Schedules WASM task execution
  - Takes `TaskWasm` containing module, environment, and callback
  - Returns immediately after scheduling
  - Used by `spawn_exec_module` for process execution

- **`spawn_async()`**: Spawns general async tasks
  - Used for I/O operations, timers, network requests
  - Integrates with underlying async runtime

- **`resume_wasm_after_poller()`**: Implements deep sleep mechanism
  - Suspends WASM execution while waiting for I/O
  - Callback invoked when trigger completes
  - See Deep Sleep section below

Sources: [lib/wasix/src/runtime/task_manager/mod.rs:70-300]()

### Tokio Task Manager Implementation

```mermaid
graph TB
    subgraph "TokioTaskManager Structure"
        Runtime["rt: RuntimeOrHandle<br/>Tokio runtime or handle"]
        Pool["pool: Arc&lt;ThreadPool&gt;<br/>rusty_pool thread pool"]
    end
    
    subgraph "Task Execution Paths"
        TaskWasmImpl["task_wasm() implementation"]
        SpawnAsyncImpl["spawn_async() implementation"]
        BlockOnImpl["spawn_and_block_on() implementation"]
    end
    
    TaskWasmImpl --> CheckStore["Check spawn_type"]
    CheckStore -->|CreateMemory| NewStore["Create new Store"]
    CheckStore -->|Existing| ReuseStore["Use provided Store"]
    
    NewStore --> Instantiate["WasiFunctionEnv::new_with_store"]
    ReuseStore --> Instantiate
    
    Instantiate --> PoolExecute["pool.execute(callback)"]
    PoolExecute --> BlockingThread["Blocking thread execution"]
    
    SpawnAsyncImpl --> TokioSpawn["tokio::spawn(future)"]
    BlockOnImpl --> TokioBlockOn["Handle::block_on(future)"]
```

**Implementation Details:**

1. **`TokioTaskManager::new()`** [lib/wasix/src/runtime/task_manager/tokio.rs:80-108]():
   - Accepts `RuntimeOrHandle` (either full `Runtime` or just `Handle`)
   - Creates thread pool with size based on CPU parallelism (up to 200 threads)
   - Thread pool handles blocking operations without blocking async runtime

2. **`task_wasm()` Implementation** [lib/wasix/src/runtime/task_manager/tokio.rs:154-302]():
   - Determines if new `Store` needed or reusing existing one
   - Calls `WasiFunctionEnv::new_with_store()` to instantiate module
   - Schedules callback on thread pool via `pool.execute()`
   - Executes `TaskWasmRunProperties` containing store and context

3. **Blocking vs Async**:
   - WASM execution runs on thread pool (blocking)
   - I/O and timers use Tokio async runtime
   - `spawn_and_block_on()` bridges async code to sync context

Sources: [lib/wasix/src/runtime/task_manager/tokio.rs:73-302]()

## Advanced Features

### Deep Sleep and Asyncify

Deep sleep allows WASM threads to suspend execution during long I/O operations, freeing resources:

```mermaid
sequenceDiagram
    participant WASM as WASM Thread
    participant Asyncify as Asyncify Runtime
    participant TaskMgr as Task Manager
    participant IO as I/O Operation
    
    WASM->>Asyncify: Initiate blocking I/O
    Asyncify->>Asyncify: Check enable_deep_sleep
    
    alt Deep sleep enabled
        Asyncify->>Asyncify: Capture stack via asyncify_start_unwind
        Asyncify->>TaskMgr: resume_wasm_after_poller(trigger)
        Note over Asyncify: Thread suspended, resources freed
        
        TaskMgr->>IO: Await I/O completion
        IO-->>TaskMgr: I/O ready
        
        TaskMgr->>Asyncify: Invoke resume callback
        Asyncify->>Asyncify: Restore stack via asyncify_start_rewind
        Asyncify->>WASM: Resume execution
    else Deep sleep disabled
        WASM->>IO: Block on I/O
        IO-->>WASM: Return result
    end
```

**Deep Sleep Implementation:**

- **Capability Check** [lib/wasix/src/state/env.rs:334-363]():
  - Requires asyncify functions: `asyncify_get_state`, `asyncify_start_unwind`, `asyncify_start_rewind`
  - Checked via `capable_of_deep_sleep()` which verifies module exports
  - Must be explicitly enabled in capabilities

- **Triggering Deep Sleep** [lib/wasix/src/syscalls/mod.rs:485-561]():
  - `__asyncify_with_deep_sleep` wraps async operations
  - After configurable timeout (50-100ms), captures execution state
  - Sets thread to deep sleeping: `thread.set_deep_sleeping(true)` [lib/wasix/src/syscalls/mod.rs:541]()
  - Calls `deep_sleep()` with continuation future

- **Resumption**:
  - Task manager monitors trigger condition
  - When ready, invokes resume callback with serialized result
  - Callback deserializes result and continues execution
  - Thread marked not deep sleeping: `thread.set_deep_sleeping(false)` [lib/wasix/src/syscalls/mod.rs:550]()

Sources: [lib/wasix/src/syscalls/mod.rs:485-561](), [lib/wasix/src/state/env.rs:334-363](), [lib/wasix/src/runtime/task_manager/mod.rs:185-220]()

### CPU Backoff

Exponential backoff throttles CPU usage for threads with no active work:

```mermaid
graph TD
    Syscall["Syscall entry via maybe_backoff"]
    Syscall --> CheckEnabled["enable_exponential_cpu_backoff<br/>configured?"]
    
    CheckEnabled -->|No| FastPath["Return immediately"]
    CheckEnabled -->|Yes| AcquireToken["process.acquire_cpu_backoff_token()"]
    
    AcquireToken -->|Token acquired| FastPath
    AcquireToken -->|No token| Backoff["WasiProcessCpuBackoff::backoff()"]
    
    Backoff --> CalcDelay["Calculate exponential delay"]
    CalcDelay --> DeepSleep["__asyncify_with_deep_sleep<br/>with backoff future"]
    
    DeepSleep --> Suspend["Suspend thread"]
    Suspend --> WaitPeriod["Wait backoff_time"]
    WaitPeriod --> Resume["Resume execution"]
```

**Backoff Mechanism:**

- **Configuration** [lib/cli/src/commands/run/wasi.rs:157-158](): 
  - Enabled via `--enable-cpu-backoff` CLI flag
  - Sets `enable_exponential_cpu_backoff: Option<Duration>` with max backoff time

- **Token System** [lib/wasix/src/os/task/process.rs:440-482]():
  - Process has `cpu_run_tokens: AtomicU32` counter
  - Incremented when work available, decremented when idle
  - Zero tokens triggers backoff

- **`WasiProcessCpuBackoff`** [lib/wasix/src/os/task/backoff.rs]():
  - Tracks backoff multiplier that doubles each iteration
  - Caps at maximum configured duration
  - Resets when tokens become available again

- **Integration** [lib/wasix/src/syscalls/mod.rs:450-474]():
  - `maybe_backoff()` called at syscall entry points
  - Uses deep sleep to suspend without holding resources
  - Prevents rogue processes from consuming CPU

Sources: [lib/wasix/src/syscalls/mod.rs:450-474](), [lib/wasix/src/os/task/backoff.rs:1-150](), [lib/wasix/src/os/task/process.rs:440-482]()

### Process Checkpointing

Checkpointing freezes all threads to capture consistent process state:

```mermaid
graph TD
    Trigger["Checkpoint trigger<br/>(snapshot, journal event)"]
    
    Trigger --> SetCheckpoint["Set process.checkpoint<br/>= WasiProcessCheckpoint::Snapshot"]
    SetCheckpoint --> NotifyThreads["Condvar notification"]
    
    NotifyThreads --> Thread1["Thread 1"]
    NotifyThreads --> Thread2["Thread 2"]
    NotifyThreads --> ThreadN["Thread N"]
    
    Thread1 --> PollCheckpoint1["Poll checkpoint in syscalls"]
    Thread2 --> PollCheckpoint2["Poll checkpoint in syscalls"]
    ThreadN --> PollCheckpointN["Poll checkpoint in syscalls"]
    
    PollCheckpoint1 --> WaitBarrier1["Wait on condvar"]
    PollCheckpoint2 --> WaitBarrier2["Wait on condvar"]
    PollCheckpointN --> WaitBarrierN["Wait on condvar"]
    
    WaitBarrierN --> AllStopped["All threads stopped"]
    AllStopped --> TakeSnapshot["Capture memory + state"]
    TakeSnapshot --> WriteJournal["Write to journal"]
    WriteJournal --> ClearCheckpoint["Clear checkpoint flag"]
    ClearCheckpoint --> NotifyResume["Condvar notification"]
    
    NotifyResume --> ResumeThreads["All threads resume"]
```

**Checkpoint Flow:**

1. **Trigger Setup** [lib/wasix/src/os/task/process.rs:220-280]():
   - Sets `checkpoint` field to `WasiProcessCheckpoint::Snapshot { trigger }`
   - Configured via `snapshot_on: HashSet<SnapshotTrigger>` from builder
   - Notifies all threads via condition variable

2. **Thread Coordination**:
   - Each thread checks checkpoint status in syscalls
   - Blocks on `condvar.wait()` when checkpoint active
   - Count of waiting threads tracked

3. **Snapshot Execution**:
   - When all threads stopped, checkpoint thread proceeds
   - Captures memory snapshot with `capture_snapshot_memory()` [lib/wasix/src/journal/effector/syscalls/snapshot.rs]()
   - Writes journal entries
   - Optionally stops execution if `stop_running_after_checkpoint` set

4. **Resumption**:
   - Checkpoint cleared to `WasiProcessCheckpoint::Execute`
   - Condition variable broadcast wakes all threads
   - Normal execution resumes

Sources: [lib/wasix/src/os/task/process.rs:220-350](), [lib/wasix/src/journal/effector/syscalls/snapshot.rs:1-200]()

## Environment and Context

### WasiEnv Structure

The `WasiEnv` ties together process, thread, and runtime state:

| Field | Type | Description |
|-------|------|-------------|
| `control_plane` | `WasiControlPlane` | Process lifecycle management |
| `process` | `WasiProcess` | Current process handle |
| `thread` | `WasiThread` | Current thread handle |
| `layout` | `WasiMemoryLayout` | Thread memory layout |
| `state` | `Arc<WasiState>` | Shared WASI state (FS, inodes, etc.) |
| `bin_factory` | `BinFactory` | Binary package loader |
| `runtime` | `Arc<dyn Runtime>` | Runtime implementation |
| `capabilities` | `Capabilities` | Permission configuration |
| `enable_deep_sleep` | `bool` | Deep sleep capability flag |
| `enable_journal` | `bool` | Journaling enabled flag |

**Environment Lifecycle:**

- **Creation**: Built via `WasiEnvBuilder` [lib/wasix/src/state/builder.rs:47-103]()
  - Configures args, environment variables, preopens
  - Sets up runtime, engine, capabilities
  - Creates control plane and initial process
  
- **Cloning**: `WasiEnv::clone()` [lib/wasix/src/state/env.rs:195-219]()
  - Shares state, runtime, and process references
  - Creates independent thread-specific fields
  - Used when spawning threads

- **Forking**: `WasiEnv::fork()` [lib/wasix/src/state/env.rs:228-261]()
  - Creates new process in control plane
  - Duplicates state with `WasiState::fork()`
  - Returns new environment and thread handle

Sources: [lib/wasix/src/state/env.rs:128-219](), [lib/wasix/src/state/builder.rs:47-103]()

### Builder Pattern

```mermaid
graph LR
    Builder["WasiEnvBuilder"]
    
    Builder --> Args["args()<br/>Command arguments"]
    Builder --> Envs["envs()<br/>Environment variables"]
    Builder --> Preopens["preopen_dir()<br/>Filesystem access"]
    Builder --> Runtime["runtime()<br/>Task manager"]
    Builder --> Capabilities["capabilities<br/>Permissions"]
    Builder --> Journals["Journaling config"]
    
    Args --> BuildInit["build_init()"]
    Envs --> BuildInit
    Preopens --> BuildInit
    Runtime --> BuildInit
    Capabilities --> BuildInit
    Journals --> BuildInit
    
    BuildInit --> WasiEnvInit["WasiEnvInit"]
    WasiEnvInit --> Instantiate["instantiate() with module"]
    Instantiate --> WasiEnv["WasiEnv + Instance"]
```

**Builder Configuration:**

The `WasiEnvBuilder` provides a fluent API for configuring the WASI environment:

- **Arguments**: `arg()`, `args()` [lib/wasix/src/state/builder.rs:315-333]() - Set command-line arguments
- **Environment**: `env()`, `envs()` [lib/wasix/src/state/builder.rs:188-243]() - Configure environment variables
- **Filesystem**: `preopen_dir()`, `map_dir()` [lib/wasix/src/state/builder.rs:392-517]() - Grant filesystem access
- **Dependencies**: `add_webc()`, `uses()` [lib/wasix/src/state/builder.rs:657-705]() - Add package dependencies
- **Runtime**: `set_runtime()`, `set_engine()` [lib/wasix/src/state/builder.rs:729-764]() - Configure execution runtime
- **Journaling**: `add_snapshot_trigger()`, `add_writable_journal()` [lib/wasix/src/state/builder.rs:842-907]() - Enable state persistence
- **Capabilities**: `capabilities_mut()` [lib/wasix/src/state/builder.rs:821]() - Set permission model

Sources: [lib/wasix/src/state/builder.rs:166-900]()

## Integration with CLI and Runners

The process and thread management integrates with the `wasmer run` command and various runners:

**CLI Integration:**

- **Thread Configuration** [lib/cli/src/commands/run/wasi.rs:141-158]():
  - `--enable-async-threads` flag to enable/disable async threading
  - `--enable-cpu-backoff` with max backoff duration
  - Thread capabilities set in `Wasi::capabilities()` [lib/cli/src/commands/run/wasi.rs:538-552]()

- **Runtime Setup** [lib/cli/src/commands/run/wasi.rs:554-637]():
  - `prepare_runtime()` configures `PluggableRuntime` with `TokioTaskManager`
  - Sets task manager from Tokio runtime handle
  - Configures networking, TTY, journaling

**Runner Execution:**

- **WasiRunner** [lib/wasix/src/runners/wasi.rs:41-630]():
  - Builds `WasiEnvBuilder` with package dependencies
  - Calls `spawn_exec_module()` for process execution
  - Blocks on task completion via `tasks.spawn_and_block_on()`

- **WcgiRunner** [lib/wasix/src/runners/wcgi/runner.rs:1-400]():
  - Creates pool of WASM instances for HTTP requests
  - Each request spawns new process/thread
  - Manages process lifecycle per request

Sources: [lib/cli/src/commands/run/wasi.rs:538-637](), [lib/wasix/src/runners/wasi.rs:269-630](), [lib/wasix/src/runners/wcgi/runner.rs:1-200]()

---

# Page: Journaling and State Snapshots

# Journaling and State Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



This page documents Wasmer's journaling system, which provides state persistence and checkpoint/restore capabilities for WASI instances. Journaling enables applications to capture runtime state, recover from crashes, implement time-travel debugging, and support advanced features like fork/exec and deep sleep. For information about the overall WASI runtime architecture, see [WASIX Runtime Architecture](#4.1).

## Overview

The journaling system in Wasmer captures and restores the complete state of a WASI instance, including:

1. Memory contents and layout
2. File system state (open file descriptors, positions, buffers)
3. Network connections and socket state
4. Process and thread state
5. Environment variables and command-line arguments
6. Signal handlers and pending signals

Journaling is primarily used for:
- **State persistence**: Save application state to disk for later restoration
- **Crash recovery**: Restore from the last known good state
- **Process migration**: Move running processes between hosts
- **Fork/exec implementation**: Efficiently spawn new processes
- **Deep sleep**: Suspend execution when blocking on I/O, resume when data arrives

## Architecture

Journal System Components

```mermaid
flowchart TD
    subgraph "Application Layer"
        WASM["WebAssembly Module"]
        SYSCALLS["WASI Syscalls"]
    end

    subgraph "Journaling Layer"
        EFFECTOR["JournalEffector"]
        TRIGGERS["Snapshot Triggers"]
        CHECKPOINT["do_checkpoint()"]
    end

    subgraph "Journal Implementations"
        LOGFILE["LogFileJournal"]
        COMPACTING["CompactingLogFileJournal"]
        DYN_READ["DynReadableJournal"]
        DYN_WRITE["DynJournal"]
    end

    subgraph "Storage Layer"
        READ_FILES["Read-Only Journal Files"]
        WRITE_FILES["Writable Journal Files"]
    end

    WASM --> SYSCALLS
    SYSCALLS --> EFFECTOR
    EFFECTOR --> TRIGGERS
    TRIGGERS --> CHECKPOINT
    
    CHECKPOINT --> LOGFILE & COMPACTING
    LOGFILE --> DYN_WRITE
    COMPACTING --> DYN_WRITE
    LOGFILE --> DYN_READ
    
    DYN_READ --> READ_FILES
    DYN_WRITE --> WRITE_FILES
```

Sources:
- [lib/wasix/src/syscalls/mod.rs:24]()
- [lib/cli/src/commands/run/wasi.rs:20-21]()
- [lib/wasix/src/state/env.rs:1-2]()
- [lib/journal/Cargo.toml:1-13]()

## Journal Types

Wasmer supports two primary journal implementations:

### LogFileJournal

`LogFileJournal` is a simple append-only journal that writes events sequentially to a file. It supports both read-only and read-write modes.

**Characteristics:**
- Append-only writes for performance
- No automatic compaction
- Suitable for short-lived processes or when disk space is not a concern
- Can be opened in read-only mode for replaying state

### CompactingLogFileJournal

`CompactingLogFileJournal` extends `LogFileJournal` with automatic compaction to reduce journal file size. It periodically consolidates redundant events into a smaller representation.

**Characteristics:**
- Automatic compaction based on configurable triggers
- Compaction on growth (when file grows by a certain percentage)
- Optional compaction on drop (when the journal is closed)
- Suitable for long-running processes

Compaction Behavior

```mermaid
flowchart LR
    subgraph "Original Journal"
        E1["Event 1:\nMemory Write\nAddr=0x1000"]
        E2["Event 2:\nMemory Write\nAddr=0x1000"]
        E3["Event 3:\nMemory Write\nAddr=0x2000"]
        E4["Event 4:\nMemory Write\nAddr=0x1000"]
    end
    
    subgraph "Compacted Journal"
        EC1["Event:\nMemory Write\nAddr=0x1000\n(final value)"]
        EC2["Event:\nMemory Write\nAddr=0x2000"]
    end
    
    E1 --> E2
    E2 --> E3
    E3 --> E4
    
    E4 -.->|"Compact"| EC1
    E3 -.->|"Compact"| EC2
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:20-21]()
- [lib/cli/src/commands/run/wasi.rs:185-193]()
- [lib/cli/src/commands/run/wasi.rs:413-443]()

## Snapshot Triggers

Snapshot triggers determine when the runtime captures the current state. Wasmer supports multiple trigger types:

| Trigger | Description | Use Case |
|---------|-------------|----------|
| `FirstListen` | Snapshot on first socket listen | Accelerate server startup |
| `FirstStdin` | Snapshot on first stdin read | Optimize interactive programs |
| `FirstEnviron` | Snapshot on first environment access | Speed up initialization |
| `Interval` | Snapshot at periodic intervals | Regular checkpointing |
| `Idle` | Snapshot when process becomes idle | Capture stable state |
| `Explicit` | Snapshot when explicitly requested | Application-controlled checkpointing |
| `Exit` | Snapshot when process exits | Capture final state |

Snapshot Trigger Timeline

```mermaid
sequenceDiagram
    participant App as "WASM Application"
    participant Runtime as "WASI Runtime"
    participant Journal as "Journal File"

    Note over App,Journal: Process Startup
    App->>Runtime: environ_get()
    Runtime->>Runtime: Check: FirstEnviron trigger?
    Runtime->>Journal: Write Snapshot
    
    Note over App,Journal: Normal Execution
    App->>Runtime: Regular syscalls...
    
    Note over App,Journal: Periodic Interval
    Runtime->>Runtime: Timer fires
    Runtime->>Journal: Write Snapshot
    
    Note over App,Journal: Process Idle
    App->>Runtime: poll_oneoff() - no events
    Runtime->>Runtime: Check: Idle trigger?
    Runtime->>Journal: Write Snapshot
    
    Note over App,Journal: Process Exit
    App->>Runtime: proc_exit()
    Runtime->>Runtime: Check: Exit trigger?
    Runtime->>Journal: Write Snapshot
    Runtime->>Runtime: Terminate
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:202-214]()
- [lib/wasix/src/state/env.rs:71-77]()
- [lib/wasix/src/state/builder.rs:84-92]()
- [lib/wasix/src/runners/wasi.rs:173-186]()

## Command-Line Configuration

Configure journaling through CLI options:

### Basic Journal Options

**Read-Only Journals:**
```bash
wasmer run app.wasm --journal=/path/to/journal1.log --journal=/path/to/journal2.log
```

The `--journal` flag specifies read-only journal files. The runtime replays these journals in order during startup to restore state. Multiple journals can be specified and are applied sequentially.

**Writable Journals:**
```bash
wasmer run app.wasm --journal-writable=/path/to/journal.log
```

The `--journal-writable` flag specifies a journal file for both reading and writing. If the file exists, its events are replayed first. New events are then appended to this file. The last journal specified as writable becomes the active write target.

**Combined Usage:**
```bash
wasmer run app.wasm \
  --journal=/path/to/base-state.log \
  --journal-writable=/path/to/session.log
```

This replays the base state, then applies and extends the session journal.

### Compaction Options

**Enable Compaction:**
```bash
wasmer run app.wasm \
  --journal-writable=/path/to/journal.log \
  --enable-compaction
```

**Compaction on Growth:**
```bash
wasmer run app.wasm \
  --journal-writable=/path/to/journal.log \
  --enable-compaction \
  --with-compact-on-growth=0.15
```

The `--with-compact-on-growth` flag sets the growth threshold. A value of `0.15` means the journal compacts when it grows by 15% or more from its original size.

**Disable Compaction on Drop:**
```bash
wasmer run app.wasm \
  --journal-writable=/path/to/journal.log \
  --enable-compaction \
  --without-compact-on-drop
```

By default, compacting journals compact when closed. Use `--without-compact-on-drop` to skip this final compaction.

Sources:
- [lib/cli/src/commands/run/wasi.rs:142-180]()
- [lib/cli/src/commands/run/wasi.rs:185-201]()
- [lib/cli/src/commands/run/wasi.rs:413-443]()

### Snapshot Trigger Configuration

**Configure Triggers:**
```bash
wasmer run app.wasm \
  --journal-writable=/path/to/journal.log \
  --snapshot-on=first_listen \
  --snapshot-on=idle \
  --snapshot-on=exit
```

Available trigger values:
- `first_listen`: Snapshot on first `sock_listen` call
- `first_stdin`: Snapshot on first stdin read
- `first_environ`: Snapshot on first environment variable access
- `interval`: Snapshot at periodic intervals (requires `--snapshot-period`)
- `idle`: Snapshot when the process becomes idle
- `explicit`: Snapshot when explicitly requested by the application
- `exit`: Snapshot when the process exits

**Periodic Snapshots:**
```bash
wasmer run app.wasm \
  --journal-writable=/path/to/journal.log \
  --snapshot-on=interval \
  --snapshot-period=5000
```

The `--snapshot-period` flag sets the interval in milliseconds. This example takes a snapshot every 5 seconds.

**Stop After First Snapshot:**
```bash
wasmer run app.wasm \
  --journal-writable=/path/to/journal.log \
  --snapshot-on=first_listen \
  --stop-after-snapshot
```

The `--stop-after-snapshot` flag terminates execution after the first snapshot is taken. This is useful for creating checkpoint images for fast startup.

Sources:
- [lib/cli/src/commands/run/wasi.rs:202-227]()
- [lib/wasix/src/state/env.rs:71-77]()

### Bootstrap Options

**Skip Stdio During Bootstrap:**
```bash
wasmer run app.wasm \
  --journal=/path/to/journal.log \
  --skip-journal-stdio
```

The `--skip-journal-stdio` flag prevents stdout and stderr writes during journal replay. This is useful when bootstrapping from a journal to avoid duplicate output.

### Complete Example

```bash
wasmer run myserver.wasm \
  --journal=/path/to/base-snapshot.log \
  --journal-writable=/path/to/session.log \
  --enable-compaction \
  --with-compact-on-growth=0.20 \
  --snapshot-on=first_listen \
  --snapshot-on=idle \
  --snapshot-on=exit \
  --snapshot-period=10000 \
  --skip-journal-stdio
```

This configuration:
1. Replays a base snapshot from disk
2. Extends a session journal with new events
3. Enables compaction when journal grows by 20%
4. Takes snapshots on first listen, when idle, and on exit
5. Takes periodic snapshots every 10 seconds
6. Skips stdio during bootstrap to avoid duplicate output

Sources:
- [lib/cli/src/commands/run/wasi.rs:229-232]()
- [lib/cli/src/commands/run/wasi.rs:388-407]()

## Programmatic Configuration

Configure journaling through the Rust API using `WasiEnvBuilder`:

### Basic Journal Setup

```rust
use wasmer_wasix::WasiEnvBuilder;
use wasmer_wasix::journal::{LogFileJournal, CompactingLogFileJournal};
use std::sync::Arc;

let mut builder = WasiEnv::builder("myapp");

// Add read-only journals
let journal1 = Arc::new(LogFileJournal::new_readonly("/path/to/base.log")?);
builder.add_read_only_journal(journal1);

// Add writable journal
let journal2 = Arc::new(LogFileJournal::new("/path/to/session.log")?);
builder.add_writable_journal(journal2);
```

### Compacting Journals

```rust
// Create a compacting journal
let mut journal = CompactingLogFileJournal::new("/path/to/journal.log")?;

// Configure compaction behavior
journal = journal
    .with_compact_on_drop()
    .with_compact_on_factor_size(0.15);

builder.add_writable_journal(Arc::new(journal));
```

### Snapshot Triggers

```rust
use wasmer_wasix::journal::SnapshotTrigger;

// Add snapshot triggers
builder.add_snapshot_trigger(SnapshotTrigger::FirstListen);
builder.add_snapshot_trigger(SnapshotTrigger::Idle);
builder.add_snapshot_trigger(SnapshotTrigger::Exit);

// Configure periodic snapshots
builder.with_snapshot_interval(std::time::Duration::from_secs(10));

// Stop after first snapshot
builder.with_stop_running_after_snapshot(true);

// Skip stdio during bootstrap
builder.with_skip_stdio_during_bootstrap(true);
```

Sources:
- [lib/wasix/src/state/builder.rs:84-99]()
- [lib/cli/src/commands/run/wasi.rs:413-443]()
- [lib/wasix/src/state/env.rs:71-81]()

### Using WasiRunner

The `WasiRunner` provides a higher-level API:

```rust
use wasmer_wasix::runners::wasi::WasiRunner;
use wasmer_wasix::journal::SnapshotTrigger;

let mut runner = WasiRunner::new();

runner
    .with_snapshot_trigger(SnapshotTrigger::FirstListen)
    .with_snapshot_trigger(SnapshotTrigger::Idle)
    .with_journal_path("/path/to/journal.log", true); // writable=true
```

Sources:
- [lib/wasix/src/runners/wasi.rs:173-219]()
- [lib/wasix/src/state/builder.rs:84-99]()

## Checkpoint and Restore Mechanism

The checkpoint/restore mechanism is the core of the journaling system. It captures the complete state of a WASI instance and allows it to be restored later.

Checkpoint Process Flow

```mermaid
flowchart TD
    TRIGGER["Snapshot Trigger Fires"]
    CHECK_ENABLED["Check: Journaling Enabled?"]
    DO_CHECKPOINT["do_checkpoint()"]
    CAPTURE_MEMORY["Capture Memory State"]
    CAPTURE_FD["Capture File Descriptors"]
    CAPTURE_THREAD["Capture Thread State"]
    SERIALIZE["Serialize State"]
    WRITE_JOURNAL["Write to Journal"]
    COMPACT["Compact Journal\n(if enabled)"]
    
    TRIGGER --> CHECK_ENABLED
    CHECK_ENABLED -->|"Yes"| DO_CHECKPOINT
    CHECK_ENABLED -->|"No"| DONE["Continue Execution"]
    
    DO_CHECKPOINT --> CAPTURE_MEMORY
    CAPTURE_MEMORY --> CAPTURE_FD
    CAPTURE_FD --> CAPTURE_THREAD
    CAPTURE_THREAD --> SERIALIZE
    SERIALIZE --> WRITE_JOURNAL
    WRITE_JOURNAL --> COMPACT
    COMPACT --> DONE
```

### Checkpoint Implementation

The checkpoint process is implemented in several key functions:

**`do_checkpoint()`** - Main checkpoint function
- Located in syscall handlers
- Captures complete WASI instance state
- Serializes state to journal

**`JournalEffector`** - Interface for recording events
- Trait implemented by `WasiEnv`
- Methods for recording specific events (memory writes, fd operations, etc.)
- Delegates to active journal instance

**State Components Captured:**

| Component | Data Captured | Implementation |
|-----------|---------------|----------------|
| Memory | All memory regions, stack, heap | `Memory::data()` + layout info |
| File Descriptors | FD table, file positions, open flags | `WasiState::fs` |
| Threads | Thread IDs, status, call stack | `WasiThread` state |
| Environment | Args, env vars, cwd | `WasiState::args`, `WasiState::envs` |
| Signals | Signal handlers, pending signals | `WasiState::signals` |
| Network | Socket state, connections | `virtual_net` serialization |

Sources:
- [lib/wasix/src/syscalls/mod.rs:119-126]()
- [lib/wasix/src/os/task/process.rs:1-3]()
- [lib/wasix/src/bin_factory/exec.rs:1-44]()

### Restore Process

Restoration replays journal events in order to reconstruct state:

Restore Process Flow

```mermaid
sequenceDiagram
    participant Runtime as "WASI Runtime"
    participant Journal as "Journal File(s)"
    participant Memory as "Memory"
    participant FD as "FD Table"
    participant Threads as "Thread State"

    Runtime->>Journal: Open journals
    
    loop For each journal event
        Journal->>Runtime: Read event
        
        alt Memory Event
            Runtime->>Memory: Restore memory region
        else FD Event
            Runtime->>FD: Restore file descriptor
        else Thread Event
            Runtime->>Threads: Restore thread state
        else Environment Event
            Runtime->>Runtime: Restore env/args
        end
    end
    
    Note over Runtime: All state restored
    Runtime->>Runtime: Continue execution
```

**Bootstrap Sequence:**

1. **Open journals** - Read-only journals first, then writable
2. **Replay events** - Apply events in order
3. **Restore memory** - Set memory contents and layout
4. **Restore file descriptors** - Recreate FD table and file positions
5. **Restore threads** - Initialize thread state
6. **Resume execution** - Continue from checkpoint point

**Bootstrap Flag:**

The `skip_stdio_during_bootstrap` flag prevents duplicate output during replay:
- When enabled, stdout/stderr writes are skipped during journal replay
- Normal I/O resumes after bootstrap completes
- Useful for server applications that log startup messages

Sources:
- [lib/wasix/src/state/func_env.rs:1-20]()
- [lib/wasix/src/state/env.rs:79-81]()
- [lib/cli/src/commands/run/wasi.rs:229-232]()

## Advanced Features

### Deep Sleep

Deep sleep is a mechanism that uses journaling to suspend execution when blocking on I/O:

1. **Block detected** - Process calls blocking operation (e.g., `poll_oneoff`)
2. **Checkpoint created** - Current state is saved to journal
3. **Process suspended** - Execution stops, resources released
4. **Event arrives** - I/O event completes (e.g., network data arrives)
5. **Restore from checkpoint** - State is restored from journal
6. **Resume execution** - Process continues from blocking point

This enables efficient resource usage for I/O-bound applications.

Deep Sleep Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Runtime as "WASI Runtime"
    participant Journal as "Journal"
    participant IO as "I/O System"

    App->>Runtime: poll_oneoff() - no events ready
    Runtime->>Runtime: Detect: Would block
    Runtime->>Journal: Checkpoint current state
    Runtime->>Runtime: Suspend execution
    Note over App,IO: Process is suspended
    
    IO->>Runtime: I/O event ready
    Runtime->>Journal: Restore from checkpoint
    Journal->>Runtime: State restored
    Runtime->>App: poll_oneoff() returns
    App->>App: Continue execution
```

Sources:
- [lib/wasix/src/state/env.rs:64-66]()
- [lib/wasix/src/bin_factory/exec.rs:1-44]()

### Fork/Exec with Journaling

The fork/exec implementation uses journaling to efficiently create new processes:

**Fork Process:**
1. Parent process checkpointed
2. Child process created with copy of checkpoint
3. Both processes continue from same point
4. Separate journal streams diverge

**Exec Process:**
1. Current process checkpointed (optional)
2. New program loaded
3. State initialized from checkpoint or fresh
4. New journal stream begins

This enables POSIX-like process spawning in WebAssembly.

Sources:
- [lib/wasix/src/syscalls/wasix/proc_fork.rs:1-7]()
- [lib/wasix/src/bin_factory/exec.rs:26-44]()

### Thread Snapshots

Thread state is captured including:
- Thread ID and status
- Stack contents and stack pointer
- Register state (in asyncify builds)
- Call stack and return addresses

Thread Checkpoint

```mermaid
flowchart LR
    subgraph "Main Thread"
        MT_ID["Thread ID: 1"]
        MT_STACK["Stack Memory"]
        MT_STATUS["Status: Running"]
    end
    
    subgraph "Worker Thread"
        WT_ID["Thread ID: 2"]
        WT_STACK["Stack Memory"]
        WT_STATUS["Status: Blocked"]
    end
    
    subgraph "Journal"
        J_MT["Main Thread State"]
        J_WT["Worker Thread State"]
    end
    
    MT_ID --> J_MT
    MT_STACK --> J_MT
    MT_STATUS --> J_MT
    
    WT_ID --> J_WT
    WT_STACK --> J_WT
    WT_STATUS --> J_WT
```

Sources:
- [lib/wasix/src/os/task/thread.rs:1-4]()
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs:1-27]()

### Process Checkpoints

Process-level checkpoints capture:
- Process ID and parent process ID
- Process exit code and status
- Child processes and their relationships
- Signal handlers and pending signals

Process Hierarchy Checkpoint

```mermaid
flowchart TD
    PARENT["Parent Process\nPID: 100\nStatus: Running"]
    CHILD1["Child Process\nPID: 101\nStatus: Running"]
    CHILD2["Child Process\nPID: 102\nStatus: Exited(0)"]
    
    J_PARENT["Journal Entry:\nProcess 100"]
    J_CHILD1["Journal Entry:\nProcess 101"]
    J_CHILD2["Journal Entry:\nProcess 102"]
    
    PARENT --> CHILD1
    PARENT --> CHILD2
    
    PARENT -.-> J_PARENT
    CHILD1 -.-> J_CHILD1
    CHILD2 -.-> J_CHILD2
```

Sources:
- [lib/wasix/src/os/task/process.rs:1-46]()

## Implementation Details

### Journal Event Types

The journal system records different types of events:

| Event Type | Description | Data Captured |
|------------|-------------|---------------|
| `MemoryGrow` | Memory allocation | Number of pages grown |
| `MemoryWrite` | Memory modification | Address, data, length |
| `FileDescriptorWrite` | File I/O | FD number, data, offset |
| `FileDescriptorSeek` | File positioning | FD number, new position |
| `ProcessSpawn` | New process created | PID, parent PID, args |
| `ThreadSpawn` | New thread created | TID, start address |
| `SocketConnect` | Network connection | Socket FD, address, port |
| `EnvironmentVariable` | Env var access | Key, value |

### Internal Architecture

Journal System Architecture

```mermaid
flowchart TD
    subgraph "WasiEnv Layer"
        ENV["WasiEnv"]
        EFFECTOR["JournalEffector\n(trait impl)"]
    end
    
    subgraph "Journal Abstraction"
        DYN_J["DynJournal\n(Arc<dyn Journal>)"]
        DYN_R["DynReadableJournal\n(Arc<dyn ReadableJournal>)"]
    end
    
    subgraph "Concrete Implementations"
        LOG_J["LogFileJournal"]
        COMPACT_J["CompactingLogFileJournal"]
    end
    
    subgraph "Storage"
        FILES["Journal Files\n(.log)"]
    end
    
    ENV --> EFFECTOR
    EFFECTOR --> DYN_J
    DYN_J --> LOG_J
    DYN_J --> COMPACT_J
    DYN_R --> LOG_J
    
    LOG_J --> FILES
    COMPACT_J --> FILES
```

**Key Traits:**
- `Journal`: Trait for writable journals
- `ReadableJournal`: Trait for readable journals
- `JournalEffector`: Trait implemented by `WasiEnv` to record events

**Key Types:**
- `DynJournal`: Type alias for `Arc<dyn Journal>`
- `DynReadableJournal`: Type alias for `Arc<dyn ReadableJournal>`

Sources:
- [lib/journal/Cargo.toml:1-42]()
- [lib/wasix/src/state/env.rs:1-2]()
- [lib/cli/src/commands/run/wasi.rs:20-21]()

## Performance Considerations

### Journal File Size

Journal files can grow large over time. Consider these factors:

**Growth Factors:**
- Frequency of memory writes
- Number of file operations
- Snapshot trigger frequency
- Process lifetime

**Mitigation Strategies:**
- Use `CompactingLogFileJournal` for long-running processes
- Set appropriate `with_compact_on_growth` thresholds
- Use periodic compaction on drop
- Consider separate journals for different execution sessions

### Checkpoint Overhead

Checkpointing has performance costs:

| Operation | Cost | Mitigation |
|-----------|------|------------|
| Memory snapshot | Linear in memory size | Use sparse snapshots, delta encoding |
| File descriptor state | Linear in open FDs | Limit open files |
| Network state | Per-connection overhead | Minimize active connections |
| Serialization | CPU-bound | Use efficient encodings |

**Best Practices:**
- Choose appropriate snapshot triggers (avoid frequent snapshots)
- Use `Idle` trigger to checkpoint during natural pauses
- Limit snapshot frequency with appropriate intervals
- Consider checkpoint cost vs. recovery time trade-off

### Restoration Speed

Restoration speed depends on:
- Journal file size
- Number of events to replay
- Complexity of state (memory size, FD count, etc.)

**Optimization Tips:**
- Use compacted journals to reduce event count
- Take periodic full snapshots to avoid long replay chains
- Store base snapshots separately from incremental journals

Sources:
- [lib/cli/src/commands/run/wasi.rs:185-201]()
- [lib/cli/src/commands/run/wasi.rs:413-443]()

## Use Cases

### Time-Travel Debugging

Take periodic snapshots to enable stepping backward through execution:

```bash
wasmer run app.wasm \
  --journal-writable=debug.log \
  --snapshot-on=interval \
  --snapshot-period=100
```

This creates a snapshot every 100ms, allowing you to replay and analyze past states.

### Fast Server Startup

Create a snapshot after initialization to accelerate future starts:

```bash
# Create initial snapshot
wasmer run server.wasm \
  --journal-writable=init-snapshot.log \
  --snapshot-on=first_listen \
  --stop-after-snapshot

# Later runs restore from snapshot
wasmer run server.wasm \
  --journal=init-snapshot.log \
  --journal-writable=session.log
```

This bypasses initialization on subsequent runs.

### Crash Recovery

Periodic checkpoints enable recovery from crashes:

```bash
wasmer run app.wasm \
  --journal-writable=recovery.log \
  --snapshot-on=interval \
  --snapshot-period=60000 \
  --enable-compaction
```

If the process crashes, restart with the same journal to resume from the last checkpoint.

### Process Migration

Move running processes between hosts:

1. Checkpoint on source host
2. Copy journal file to destination host
3. Restore from journal on destination host

This enables live migration of WebAssembly workloads.

Sources:
- [lib/cli/src/commands/run/wasi.rs:202-227]()
- [lib/wasix/src/state/env.rs:71-77]()

## Conclusion

WASI configuration in Wasmer provides fine-grained control over the environment in which WebAssembly modules run. By carefully configuring file system access, environment variables, networking, and other capabilities, you can create a secure and functional environment for your WebAssembly applications.

Whether you're using the command-line interface or the programmatic API, understanding these configuration options is essential for effectively deploying WebAssembly applications with Wasmer.

Sources:
- [lib/cli/src/commands/run/wasi.rs]()
- [lib/wasix/src/state/builder.rs]()
- [lib/wasix/src/runners/wasi.rs]()
- [lib/wasix/src/runners/wasi_common.rs]()

---

# Page: Wasmer CLI

# Wasmer CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/c_gen/mod.rs](lib/cli/src/c_gen/mod.rs)
- [lib/cli/src/c_gen/staticlib_header.rs](lib/cli/src/c_gen/staticlib_header.rs)
- [lib/cli/src/commands/create_exe.rs](lib/cli/src/commands/create_exe.rs)
- [lib/cli/src/commands/create_obj.rs](lib/cli/src/commands/create_obj.rs)
- [lib/cli/src/commands/gen_c_header.rs](lib/cli/src/commands/gen_c_header.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/cli/src/commands/wasmer_create_exe_main.c](lib/cli/src/commands/wasmer_create_exe_main.c)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)
- [tests/integration/cli/src/lib.rs](tests/integration/cli/src/lib.rs)
- [tests/integration/cli/src/link_code.rs](tests/integration/cli/src/link_code.rs)
- [tests/integration/cli/src/util.rs](tests/integration/cli/src/util.rs)
- [tests/integration/cli/tests/create_exe.rs](tests/integration/cli/tests/create_exe.rs)
- [tests/integration/cli/tests/gen_c_header.rs](tests/integration/cli/tests/gen_c_header.rs)
- [tests/integration/cli/tests/run.rs](tests/integration/cli/tests/run.rs)

</details>



The Wasmer CLI is the command-line interface for the Wasmer WebAssembly runtime. It allows users to execute, compile, and manage WebAssembly modules through a variety of commands and options. This document describes the functionality, architecture, and usage patterns of the Wasmer CLI tool.

For information about the Wasmer Core Architecture, see [Core Architecture](#2).

## Overview

The Wasmer CLI is implemented in [lib/cli/src/]() and provides commands for working with WebAssembly modules. The main command implementations are located in [lib/cli/src/commands/]():

- **Run WebAssembly modules** - The `Run` struct ([lib/cli/src/commands/run/mod.rs:84-110]()) executes Wasm modules with WASI/WASIX support
- **Compile Wasm to native code** - `CreateExe` ([lib/cli/src/commands/create_exe.rs:36-101]()) and `CreateObj` ([lib/cli/src/commands/create_obj.rs:15-59]()) generate native executables or object files
- **Package management** - Commands for publishing and managing packages in the Wasmer Registry
- **App deployment** - Commands for deploying to Wasmer Edge cloud platform

Each command is implemented as a struct with a `Parser` derive for CLI argument parsing and an `execute` method that implements the command logic.
</old_str>

<old_str>
### Execution Flow

The execution flow is implemented in the `Run::execute_inner()` method:

**Input Parsing and Resolution**

The CLI uses `CliPackageSource::infer()` ([lib/cli/src/commands/run/package_source.rs]()) to parse the input, which can be:
- `CliPackageSource::File(PathBuf)` - Local files (.wasm, .wat, .webc, or directories)
- `CliPackageSource::Package(PackageSource)` - Registry packages (e.g., `python/python@3.13.5`)

The `resolve_target()` method ([lib/cli/src/commands/run/mod.rs:242]()) returns an `ExecutableTarget`:
- `ExecutableTarget::WebAssembly { module, module_hash, path }` - Compiled WASM module
- `ExecutableTarget::Package(BinaryPackage)` - WEBC package with metadata

**Runner Selection**

The `execute_webc()` method ([lib/cli/src/commands/run/mod.rs:355-384]()) selects a runner by checking `can_run_command()`:

1. `DcgiRunner::can_run_command()` - For distributed CGI applications
2. `DProxyRunner::can_run_command()` - For proxy applications  
3. `WcgiRunner::can_run_command()` - For WCGI web servers
4. `WasiRunner::can_run_command()` - For standard WASI modules

**Environment Configuration**

The `Wasi::prepare_runtime()` method ([lib/cli/src/commands/run/wasi.rs:554-637]()) creates a `PluggableRuntime` with:
- `TokioTaskManager` for async task management
- `LocalNetworking` or `AskingNetworking` for network access
- `BuiltinPackageLoader` for loading dependencies
- `MultiSource` for package resolution
- `FileSystemCache` for compiled module caching

**Execution**

For WASI modules, `WasiRunner::run()` ([lib/wasix/src/runners/wasi.rs:457-516]()) calls `spawn_exec()` ([lib/wasix/src/bin_factory/exec.rs:27-44]()):
1. `spawn_union_fs()` mounts package filesystems
2. `runtime.resolve_module()` compiles the module
3. `spawn_exec_module()` creates a `TaskWasm` and executes via `run_exec()` ([lib/wasix/src/bin_factory/exec.rs:179-232]())

Sources:
- [lib/cli/src/commands/run/mod.rs:119-337]()
- [lib/cli/src/commands/run/mod.rs:355-384]()
- [lib/cli/src/commands/run/wasi.rs:554-637]()
- [lib/wasix/src/runners/wasi.rs:457-516]()
- [lib/wasix/src/bin_factory/exec.rs:27-156]()
</old_str>
<new_str>
## CLI Architecture

Command Structure and Code Organization

```mermaid
graph TD
    subgraph "lib/cli/src/commands/"
        RunStruct["Run struct<br/>(run/mod.rs)"]
        CreateExeStruct["CreateExe struct<br/>(create_exe.rs)"]
        CreateObjStruct["CreateObj struct<br/>(create_obj.rs)"]
        WasiOptions["Wasi struct<br/>(run/wasi.rs)"]
    end
    
    subgraph "lib/wasix/src/runners/"
        WasiRunnerImpl["WasiRunner<br/>(wasi.rs)"]
        WcgiRunnerImpl["WcgiRunner<br/>(wcgi/runner.rs)"]
        DcgiRunnerImpl["DcgiRunner<br/>(dcgi.rs)"]
        DProxyRunnerImpl["DProxyRunner<br/>(dproxy.rs)"]
    end
    
    subgraph "Execution Flow"
        ExecuteWasm["execute_wasm()"]
        ExecuteWebc["execute_webc()"]
        RunWasi["run_wasi()"]
        RunWcgi["run_wcgi()"]
        RunDcgi["run_dcgi()"]
    end
    
    subgraph "Backend Selection"
        RuntimeOptions["RuntimeOptions<br/>(backend.rs)"]
        GetEngine["get_engine()"]
        CompilerBackends["Cranelift/LLVM/<br/>Singlepass"]
    end
    
    RunStruct --> WasiOptions
    RunStruct --> ExecuteWasm
    RunStruct --> ExecuteWebc
    
    ExecuteWebc --> RunWasi
    ExecuteWebc --> RunWcgi
    ExecuteWebc --> RunDcgi
    
    RunWasi --> WasiRunnerImpl
    RunWcgi --> WcgiRunnerImpl
    RunDcgi --> DcgiRunnerImpl
    
    CreateExeStruct --> RuntimeOptions
    CreateObjStruct --> RuntimeOptions
    RuntimeOptions --> GetEngine
    GetEngine --> CompilerBackends
    
    WasiOptions --> PrepareRuntime["prepare_runtime()"]
    PrepareRuntime --> PluggableRuntime["PluggableRuntime"]
```

Sources:
- [lib/cli/src/commands/run/mod.rs:84-110]()
- [lib/cli/src/commands/create_exe.rs:36-101]()
- [lib/cli/src/commands/run/wasi.rs:62-250]()
- [lib/wasix/src/runners/wasi.rs:23-29]()
- [lib/cli/src/backend.rs:91-102]()

## CLI Architecture

```mermaid
graph TD
    subgraph "CLI Commands"
        Run["run - Execute WebAssembly modules"]
        CreateExe["create-exe - Create native executables"]
        CreateObj["create-obj - Create object files"]
        Compile["compile - Compile Wasm modules"]
        Package["package - Manage packages"]
        App["app - Manage applications"]
        Validate["validate - Validate Wasm modules"]
        Inspect["inspect - Inspect Wasm modules"]
    end
    
    subgraph "Runtime Layer"
        WasiRunner["WASI Runner"]
        WcgiRunner["WCGI Runner"]
        DcgiRunner["DCGI Runner"]
        CompilerBackends["Compiler Backends"]
    end
    
    subgraph "System Integration"
        VirtualFS["Virtual File System"]
        VirtualNetwork["Virtual Network"]
        PackageResolver["Package Resolver"]
        Registry["Wasmer Registry"]
        Edge["Wasmer Edge"]
    end
    
    Run --> WasiRunner & WcgiRunner & DcgiRunner
    CreateExe --> CompilerBackends
    CreateObj --> CompilerBackends
    Compile --> CompilerBackends
    
    WasiRunner & WcgiRunner & DcgiRunner --> VirtualFS
    WasiRunner & WcgiRunner & DcgiRunner --> VirtualNetwork
    
    Run & Package --> PackageResolver
    PackageResolver --> Registry
    App --> Edge
    
    classDef command fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef runtime fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef integration fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Run,CreateExe,CreateObj,Compile,Package,App,Validate,Inspect command;
    class WasiRunner,WcgiRunner,DcgiRunner,CompilerBackends runtime;
    class VirtualFS,VirtualNetwork,PackageResolver,Registry,Edge integration;
```

Sources:
- [lib/cli/src/commands/run/mod.rs:68-98]()
- [lib/cli/src/commands/create_exe.rs:36-107]()
- [lib/cli/src/commands/create_obj.rs:13-58]()
- [lib/cli/src/commands/run/wasi.rs:60-221]()

## Running WebAssembly Modules

The `wasmer run` command is the primary way to execute WebAssembly modules. It supports multiple input sources, including local files, URLs, and packages from the Wasmer Registry.

```mermaid
flowchart TD
    Input["Input Source"] --> InputParser["Input Parser"]
    
    InputParser --> Local["Local Wasm File"]
    InputParser --> URL["URL to Wasm File"]
    InputParser --> Registry["Registry Package"]
    InputParser --> WebCPackage["WEBC Container"]
    
    Local & URL & Registry & WebCPackage --> Runner["Runner Selection"]
    
    Runner --> WasiRunner["WASI Runner"]
    Runner --> WcgiRunner["WCGI Runner\n(Web Server)"]
    Runner --> DcgiRunner["DCGI Runner"]
    Runner --> BasicRunner["Basic Runner\n(No imports)"]
    
    WasiRunner & WcgiRunner & DcgiRunner & BasicRunner --> ModuleExecution["Module Execution"]
    
    ModuleExecution --> StdoutOutput["Output Stream"]
```

Sources:
- [lib/cli/src/commands/run/mod.rs:201-314]()
- [lib/cli/src/commands/run/wasi.rs:222-436]()
- [lib/wasix/src/runners/wasi.rs:31-81]()
- [tests/integration/cli/tests/run.rs:50-180]()

### Run Command Options

The Wasmer CLI run command offers extensive options for configuring the execution environment:

| Option Group | Example Options | Description |
|--------------|-----------------|-------------|
| **File System** | `--dir`, `--mapdir` | Pre-open directories, map host directories to guest paths |
| **Environment** | `--env`, `--forward-host-env` | Set environment variables, forward host env vars |
| **Networking** | `--net`, `--http-client` | Enable networking with rules, allow HTTP requests |
| **Dependencies** | `--use`, `--include-webc` | Include other packages/containers as dependencies |
| **Entry Points** | `--entrypoint`, `--invoke` | Select entrypoint module and function to invoke |
| **Journaling** | `--journal`, `--snapshot-on` | Specify journal files for state capturing/restoring |

Sources:
- [lib/cli/src/commands/run/wasi.rs:60-221]()
- [lib/cli/src/commands/run/mod.rs:69-98]()
- [tests/integration/cli/tests/run.rs:50-180]()

## Creating Native Executables

The `wasmer create-exe` command compiles WebAssembly modules into standalone native executables. The compilation pipeline is implemented in `CreateExe::run()` ([lib/cli/src/commands/create_exe.rs:199-311]()).

Compilation Pipeline and Code Flow

```mermaid
flowchart TD
    Input["Input Path"] --> CheckInput["Check if pirita<br/>or WASM"]
    
    CheckInput -->|"WEBC"| CompilePirita["compile_pirita_into_directory()<br/>(create_exe.rs:362)"]
    CheckInput -->|"WASM"| CompileWasm["prepare_directory_from_single_wasm_file()<br/>(create_exe.rs:951)"]
    
    CompilePirita --> CompileAtoms["compile_atoms()<br/>(create_exe.rs:807)"]
    CompileWasm --> CompileAtoms
    
    CompileAtoms --> ArtifactGenerate["Artifact::generate_object()<br/>(wasmer_compiler)"]
    
    ArtifactGenerate --> ObjectFiles["Object files (.o)"]
    
    ObjectFiles --> CreateHeaders["create_header_files_in_dir()<br/>(create_exe.rs:1055)"]
    CreateHeaders --> HeaderFiles["static_defs_*.h headers"]
    
    HeaderFiles --> CompileC["run_c_compile()<br/>(create_exe.rs:860)"]
    CompileC --> MainObj["wasmer_main.o"]
    
    MainObj --> LinkExe["link_exe_from_dir()<br/>(create_exe.rs:286)"]
    
    LinkExe -->|"Cross-compile"| ZigLinker["Zig CC linker"]
    LinkExe -->|"Native"| SystemLinker["System linker (cc)"]
    
    ZigLinker --> NativeExe["Native Executable"]
    SystemLinker --> NativeExe
    
    subgraph "Runtime Linking"
        LibWasmer["libwasmer.a or wasmer.lib"]
        LinkExe --> LibWasmer
    end
```

**Compilation Steps**

1. **Input Processing**: `CreateExe::run()` determines if input is a WEBC container or single WASM file
2. **Directory Setup**: Creates temporary directory with `atoms/`, `include/`, and `volumes/` subdirectories
3. **Atom Compilation**: `compile_atoms()` calls `Artifact::generate_object()` for each WASM module
4. **Header Generation**: `create_header_files_in_dir()` creates C headers with symbol definitions using `ModuleMetadataSymbolRegistry`
5. **C Compilation**: `run_c_compile()` compiles `wasmer_create_exe_main.c` ([lib/cli/src/commands/wasmer_create_exe_main.c]()) with the generated headers
6. **Linking**: `link_exe_from_dir()` links object files with `libwasmer` using either Zig CC (cross-compile) or system linker

**Cross-Compilation Support**

The `CrossCompileSetup` struct ([lib/cli/src/commands/create_exe.rs:155-159]()) manages cross-compilation:
- `zig_binary_path`: Path to Zig compiler (used as linker)
- `library`: Path to target platform's `libwasmer.a`
- `target`: Target triple (e.g., `x86_64-linux-gnu`)

The `get_cross_compile_setup()` function downloads the appropriate Wasmer release tarball for the target platform if not provided via `--tarball` or `--library-path`.

Sources:
- [lib/cli/src/commands/create_exe.rs:199-311]()
- [lib/cli/src/commands/create_exe.rs:362-485]()
- [lib/cli/src/commands/create_exe.rs:807-857]()
- [lib/cli/src/commands/create_exe.rs:860-918]()
- [lib/cli/src/commands/create_exe.rs:1055-1117]()

### Create-Exe Options

The `CreateExe` struct ([lib/cli/src/commands/create_exe.rs:36-101]()) defines these options:

| Field | CLI Option | Description |
|-------|------------|-------------|
| `output` | `-o, --output` | Path where the native executable will be saved |
| `target_triple` | `--target` | `Triple` for cross-compilation (e.g., `x86_64-linux-gnu`) |
| `precompiled_atom` | `--precompiled-atom` | Vector of `ATOM:PREFIX:PATH` strings for function name prefixes |
| `use_wasmer_release` | `--use-wasmer-release` | `UrlOrVersion` for linking (defaults to latest GitHub release) |
| `debug_dir` | `--debug-dir` | Optional `PathBuf` for debugging the compilation process |
| `libraries` | `-l, --libraries` | Additional libraries to link against (e.g., `pthread`, `dl`) |
| `cross_compile` | `CrossCompile` | Cross-compilation options (library path, tarball, Zig path) |
| `compiler` | `RuntimeOptions` | Compiler backend selection (Cranelift, LLVM, Singlepass) |

**Prefix Map System**

The `PrefixMapCompilation` struct ([lib/cli/src/commands/create_exe.rs:587-747]()) manages symbol prefixes:
- `input_hashes`: SHA256 hashes of input files (default prefix)
- `manual_prefixes`: User-specified prefixes via `--precompiled-atom`
- `compilation_objects`: Cached pre-compiled object files

The prefix is used by `ModuleMetadataSymbolRegistry` to namespace symbols and avoid conflicts when linking multiple modules.

Sources:
- [lib/cli/src/commands/create_exe.rs:36-101]()
- [lib/cli/src/commands/create_exe.rs:134-152]()
- [lib/cli/src/commands/create_exe.rs:587-747]()

### Object File Generation

The `compile_atoms()` function ([lib/cli/src/commands/create_exe.rs:807-857]()) generates object files:

```rust
// For each atom (WASM module):
let engine = compiler.get_sys_compiler_engine_for_target(target)?;
let (module_info, obj, _, _) = Artifact::generate_object(
    compiler,
    data,
    Some(prefix.as_str()), // Symbol prefix
    target,
    tunables,
    features,
)?;
```

The `Artifact::generate_object()` method from `wasmer_compiler` produces:
- `module_info`: Module metadata (imports, exports, signatures)
- `obj`: Object file with compiled machine code
- Metadata symbols for runtime linking

**Symbol Registry**

The `ModuleMetadataSymbolRegistry` ([lib/cli/src/commands/create_exe.rs:1076-1078]()) generates symbols:
- `symbol_to_name(Symbol::Metadata)` - Module metadata symbol
- These symbols are referenced in generated C headers for linking

**Volume Handling**

For WEBC containers, `volume_file_block()` ([lib/cli/src/commands/create_exe.rs:494-518]()) serializes volumes to WEBC v1 format and `write_volume_obj()` ([lib/cli/src/commands/create_exe.rs:920-947]()) embeds them in object files using `emit_serialized()`.

Sources:
- [lib/cli/src/commands/create_exe.rs:807-857]()
- [lib/cli/src/commands/create_exe.rs:494-518]()
- [lib/cli/src/commands/create_exe.rs:920-947]()
- [lib/cli/src/commands/create_exe.rs:1055-1117]()

### Running Registry Packages

Package resolution uses the `MultiSource` pattern implemented in `Wasi::prepare_source()` ([lib/cli/src/commands/run/wasi.rs:689-712]()):

**Source Resolution Chain**

```rust
let mut source = MultiSource::default();

// 1. In-memory sources for --include-webc files
for path in &self.include_webcs {
    source.add_source(InMemorySource::from_webc(...));
}

// 2. File system source for local packages
source.add_source(FileSystemSource::new(...));

// 3. Web source for URLs
source.add_source(WebSource::new(...));

// 4. Registry backend (WAPM GraphQL API)
source.add_source(BackendSource::new(...));
```

**Package Loading**

The `load_injected_packages()` method ([lib/cli/src/commands/run/mod.rs:387-411]()) processes `--use` dependencies:

```rust
let pkg = runtime
    .task_manager()
    .spawn_and_block_on(async move {
        BinaryPackage::from_registry(&specifier, inner_runtime.as_ref()).await
    })?;
```

`BinaryPackage::from_registry()` queries the registry and returns a package with:
- `package_id: PackageId` - Package identifier
- `commands: Vec<BinaryPackageCommand>` - Available commands
- `webc: Container` - WEBC container with atoms and volumes
- `version: Version` - Package version

**Entrypoint Selection**

The `execute_webc()` method ([lib/cli/src/commands/run/mod.rs:360-363]()) selects the entrypoint:
- If `--entrypoint` is specified, use that command
- Otherwise, call `pkg.infer_entrypoint()` which selects the command marked as entrypoint in the manifest

**Filesystem Union**

The `spawn_union_fs()` function ([lib/wasix/src/bin_factory/exec.rs:106-121]()) merges package filesystems:
```rust
env.state.fs.conditional_union(binary).await
```

This makes package volumes available at their mount points (e.g., `/lib`, `/usr`, `/bin`).

Sources:
- [lib/cli/src/commands/run/wasi.rs:689-712]()
- [lib/cli/src/commands/run/mod.rs:387-411]()
- [lib/cli/src/commands/run/mod.rs:355-384]()
- [lib/wasix/src/bin_factory/exec.rs:106-121]()

## Package Management and Registry Integration

Wasmer CLI includes comprehensive package management capabilities, allowing users to run, publish, and deploy packages from the Wasmer Registry.

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        Run["wasmer run package_name"]
        Publish["wasmer package publish"]
        Deploy["wasmer app deploy"]
    end
    
    Run --> PackageResolver["Package Resolver"]
    
    PackageResolver --> WapmSource["WAPM Registry Source"]
    PackageResolver --> FileSource["File System Source"]
    PackageResolver --> WebSource["Web URL Source"]
    
    WapmSource & FileSource & WebSource --> Cache["Module Cache"]
    
    Publish --> PublishFlow["Package Publisher"]
    PublishFlow --> Registry["Wasmer Registry"]
    
    Deploy --> DeployFlow["App Deployer"]
    DeployFlow --> WasmerEdge["Wasmer Edge Platform"]
    
    Registry --> PackageResolver
```

Sources:
- [lib/cli/src/commands/run/mod.rs:232-261]()
- [lib/cli/src/commands/app/deploy.rs:52-152]()
- [lib/wasix/src/runners/wasi.rs:524-562]()

### Package Caching

The caching system is configured in `Wasi::prepare_runtime()` ([lib/cli/src/commands/run/wasi.rs:625-630]()):

**Module Cache**

```rust
let cache_dir = env.cache_dir().join("compiled");
let module_cache = wasmer_wasix::runtime::module_cache::in_memory()
    .with_fallback(FileSystemCache::new(cache_dir, tokio_task_manager));
rt.set_module_cache(module_cache);
```

The `FileSystemCache` ([lib/wasix/src/runtime/module_cache/filesystem.rs]()) stores compiled modules keyed by:
- Module hash (`ModuleHash`)
- Compiler ID (`deterministic_id()`)
- Target triple

**Package Loader Cache**

The `BuiltinPackageLoader` ([lib/cli/src/commands/run/wasi.rs:673-686]()) caches downloaded packages:

```rust
let loader = BuiltinPackageLoader::new()
    .with_cache_dir(checkout_dir)  // ~/.wasmer/checkouts/
    .with_shared_http_client(client)
    .with_tokens(tokens);
```

Package files are cached at `~/.wasmer/checkouts/<package-hash>/`.

**Source-Level Caching**

The `WebSource` uses a timeout-based cache ([lib/cli/src/commands/run/wasi.rs:59]()) for registry metadata:

```rust
const WAPM_SOURCE_CACHE_TIMEOUT: Duration = Duration::from_secs(10 * 60);
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:625-637]()
- [lib/cli/src/commands/run/wasi.rs:673-686]()
- [tests/integration/cli/tests/run.rs:345-381]()
- [tests/integration/cli/tests/run.rs:425-462]()

### WASI Configuration

The `Wasi` struct ([lib/cli/src/commands/run/wasi.rs:62-250]()) provides configuration options parsed via Clap:

**Environment Setup**

The `prepare()` method ([lib/cli/src/commands/run/wasi.rs:307-410]()) creates a `WasiEnvBuilder`:

```rust
let mut builder = WasiEnv::builder(program_name)
    .runtime(Arc::clone(&rt))
    .args(args)
    .envs(self.env_vars.clone())
    .uses(uses)  // --use packages
    .map_commands(map_commands);  // --map-command
```

**Filesystem Configuration**

The `build_mapped_directories()` method ([lib/cli/src/commands/run/wasi.rs:451-507]()) processes volume mappings:

```rust
for MappedDirectory { host, guest } in &self.all_volumes() {
    let resolved_host = host.canonicalize()?;
    
    if guest == "." {
        // Special handling for current directory
        builder = builder.map_dir(".", MAPPED_CURRENT_DIR_DEFAULT_PATH)?;
    } else {
        root_fs.mount(guest.into(), &fs_backing, host)?;
    }
}
```

Volume syntax:
- `--volume=/host/path:/guest/path` - Mount host directory to guest path
- `--volume=.` - Mount current directory to `/home` (WASIX) or `/` (WASI)
- `--dir=/path` - Legacy option, pre-opens directory

**Capabilities**

The `capabilities()` method ([lib/cli/src/commands/run/wasi.rs:538-552]()) configures security:

```rust
let mut caps = Capabilities::default();

if self.http_client {
    caps.http_client = HttpClientCapabilityV1::new_allow_all();
}

if let Some(enable_async_threads) = self.enable_async_threads {
    caps.threading.enable_asynchronous_threading = enable_async_threads;
}

caps.threading.enable_exponential_cpu_backoff = 
    self.enable_cpu_backoff.map(Duration::from_millis);
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:62-250]()
- [lib/cli/src/commands/run/wasi.rs:307-410]()
- [lib/cli/src/commands/run/wasi.rs:451-507]()
- [lib/cli/src/commands/run/wasi.rs:538-552]()

## App Deployment and Edge Integration

The Wasmer CLI provides commands for deploying applications to Wasmer Edge, a cloud platform for WebAssembly applications.

```mermaid
flowchart TD
    AppConfig["App Configuration\n(app.yaml)"] --> DeployCmd["wasmer app deploy"]
    
    DeployCmd --> Registry["Wasmer Registry"]
    DeployCmd --> EdgePlatform["Wasmer Edge Platform"]
    
    PackageConfig["Package Manifest\n(wasmer.toml)"] --> PublishCmd["wasmer package publish"]
    PublishCmd --> Registry
    
    Registry --> EdgePlatform
    
    EdgePlatform --> Deployment["Deployed Application"]
    Deployment --> EdgeUrl["Public URL"]
```

Sources:
- [lib/cli/src/commands/app/deploy.rs:52-152]()
- [lib/cli/src/commands/app/create.rs:53-154]()
- [lib/backend-api/src/query.rs:32-167]()

### Deployment Process

The app deployment process involves:

1. **Configuration**: Define app settings in an `app.yaml` file
2. **Authentication**: Log in to the Wasmer Registry
3. **Publication**: Optionally publish the package used by the app
4. **Deployment**: Upload the app configuration to Wasmer Edge
5. **Verification**: Verify deployment and obtain the public URL

Sources:
- [lib/cli/src/commands/app/deploy.rs:228-633]()
- [lib/backend-api/src/query.rs:46-58]()

## Advanced CLI Usage

### Cross-Compilation

The Wasmer CLI supports cross-compilation to different architectures:

```
wasmer create-exe input.wasm -o output --target aarch64-linux-gnu
```

This uses the Zig toolchain internally to handle cross-compilation capabilities.

Sources:
- [lib/cli/src/commands/create_exe.rs:75-82]()
- [lib/cli/src/commands/create_exe.rs:140-158]()

### Networking Security

Network access is configured in `prepare_runtime()` ([lib/cli/src/commands/run/wasi.rs:569-596]()):

**Network Rule Processing**

```rust
let ruleset = self.networking
    .clone()
    .flatten()
    .map(|ruleset| Ruleset::from_str(&ruleset))
    .transpose()?;

let network = if let Some(ruleset) = ruleset {
    virtual_net::host::LocalNetworking::with_ruleset(ruleset)
} else {
    virtual_net::host::LocalNetworking::default()
};
```

The `Ruleset` ([lib/cli/src/commands/run/wasi.rs:120-132]()) supports:
- `dns:allow=domain:port` - Allow DNS resolution for specific domain/port
- `dns:deny=*danger.xyz:*` - Deny domain and subdomains
- `ipv4:allow=127.0.0.1:80/in` - Allow IPv4 socket on specific IP/port

**Network Capability Prompting**

If networking is not explicitly enabled, `AskingNetworking` wrapper ([lib/cli/src/commands/run/wasi.rs:590-595]()) prompts the user:

```rust
let net = super::capabilities::net::AskingNetworking::new(
    pkg_cache_path.to_path_buf(),
    Arc::new(network),
);
rt.set_networking_implementation(net);
```

This reads/writes the capability grant to a cache file at the package path.

Sources:
- [lib/cli/src/commands/run/wasi.rs:101-135]()
- [lib/cli/src/commands/run/wasi.rs:569-596]()

### Networking Security

The CLI provides network security controls through rules:

```
wasmer run server.wasm --net=dns:allow=example.com:80 --net=ipv4:deny=*:*
```

This allows precise control over what network resources the module can access.

Sources:
- [lib/cli/src/commands/run/wasi.rs:101-120]()
- [lib/cli/src/commands/run/wasi.rs:625-646]()

## Command Summary

| Command | Purpose | Example |
|---------|---------|---------|
| `run` | Execute WebAssembly modules | `wasmer run module.wasm` |
| `create-exe` | Create native executables | `wasmer create-exe module.wasm -o app` |
| `create-obj` | Create object files | `wasmer create-obj module.wasm -o module.o` |
| `compile` | Compile to cached format | `wasmer compile module.wasm -o module.wasmu` |
| `package publish` | Publish to registry | `wasmer package publish` |
| `app deploy` | Deploy to Wasmer Edge | `wasmer app deploy` |
| `validate` | Validate WebAssembly modules | `wasmer validate module.wasm` |
| `inspect` | Inspect module contents | `wasmer inspect module.wasm` |

Sources:
- [lib/cli/src/commands/run/mod.rs:69-98]()
- [lib/cli/src/commands/create_exe.rs:36-107]()
- [lib/cli/src/commands/create_obj.rs:13-58]()
- [lib/cli/src/commands/compile.rs:1-25]()

### Common Use Cases

Here are some common use cases for the Wasmer CLI:

1. **Run a local WebAssembly file**:
   ```bash
   wasmer run module.wasm --dir=. -- arg1 arg2
   ```

2. **Run a package from the registry**:
   ```bash
   wasmer run python/python --mapdir=/app:. app/script.py
   ```

3. **Create a native executable**:
   ```bash
   wasmer create-exe module.wasm -o my-app
   ```

4. **Deploy an application**:
   ```bash
   wasmer app deploy --dir ./my-app
   ```

Sources:
- [tests/integration/cli/tests/run.rs:50-180]()
- [tests/integration/cli/tests/create_exe.rs:273-313]()
- [lib/cli/src/commands/app/deploy.rs:228-633]()

## Conclusion

The Wasmer CLI provides a powerful and flexible interface for working with WebAssembly modules and the Wasmer ecosystem. It supports everything from local development and testing to production deployments, with a comprehensive set of options for configuring the runtime environment, managing packages, and deploying applications to the cloud.

For more detailed information on specific subsystems, refer to the related pages on [Module Compilation and Execution](#2.1), [Package System](#2.3), and [Deployment and Integration](#7).

---

# Page: Running WebAssembly Modules

# Running WebAssembly Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)

</details>



This page provides a comprehensive guide to running WebAssembly modules using the Wasmer CLI. It covers the various ways to execute WebAssembly code, including direct `.wasm` files, WebAssembly text format files, and WebAssembly Component (WEBC) packages. For information about compiling WebAssembly modules into native executables, see [Native Executable Compilation](#5.2), and for managing and publishing packages, see [Package Management](#5.3).

## Overview of Module Execution

The Wasmer CLI provides a flexible and powerful interface for running WebAssembly modules from various sources. The basic command syntax is:

```
wasmer run [OPTIONS] <MODULE_SOURCE> [ARGS]...
```

Where `<MODULE_SOURCE>` can be a local WebAssembly file, a WebAssembly package, or a reference to a package in a registry.

### Module Execution Pipeline

```mermaid
flowchart TD
    Input["Input: CliPackageSource"] --> ResolveTarget["CliPackageSource::resolve_target()"]
    ResolveTarget --> Target["ExecutableTarget enum"]
    
    Target --> |"WebAssembly{module, module_hash, path}"| ExecuteWasm["Run::execute_wasm()"]
    Target --> |"Package(BinaryPackage)"| ExecuteWebc["Run::execute_webc()"]
    
    ExecuteWasm --> CheckWasi["is_wasi_module() /\nis_wasix_module()"]
    CheckWasi --> |"true"| ExecuteWasiMod["Run::execute_wasi_module()"]
    CheckWasi --> |"false"| ExecutePure["Run::execute_pure_wasm_module()"]
    
    ExecuteWebc --> InferEntry["BinaryPackage::infer_entrypoint()"]
    InferEntry --> CheckRunner["Check command.metadata().runner"]
    CheckRunner --> |"wasi"| UseWasi["Run::run_wasi()"]
    CheckRunner --> |"wcgi"| UseWcgi["Run::run_wcgi()"]
    CheckRunner --> |"dcgi"| UseDcgi["Run::run_dcgi()"]
    CheckRunner --> |"dproxy"| UseDproxy["Run::run_dproxy()"]
    
    ExecuteWasiMod --> BuildRunner["Run::build_wasi_runner()"]
    UseWasi --> BuildRunner
    BuildRunner --> RunnerExec["WasiRunner::run_wasm()"]
    
    UseWcgi --> WcgiExec["WcgiRunner::run_command()"]
    UseDcgi --> DcgiExec["DcgiRunner::run_command()"]
    UseDproxy --> DproxyExec["DProxyRunner::run_command()"]
    
    RunnerExec --> SpawnExec["spawn_exec_module()"]
    WcgiExec --> SpawnExec
    DcgiExec --> SpawnExec
    DproxyExec --> SpawnExec
    
    ExecutePure --> DirectCall["Function::call() on entry point"]
    SpawnExec --> TaskWasm["tasks.task_wasm(TaskWasm)"]
    TaskWasm --> RunExec["run_exec()"]
```

Sources: [lib/cli/src/commands/run/mod.rs:242-336](), [lib/cli/src/commands/run/mod.rs:340-352](), [lib/cli/src/commands/run/mod.rs:355-383](), [lib/cli/src/commands/run/mod.rs:413-423](), [lib/cli/src/commands/run/mod.rs:510-547](), [lib/wasix/src/bin_factory/exec.rs:123-156](), [lib/wasix/src/runners/wasi.rs:331-400]()

## Basic Usage

### Running a Local WebAssembly File

To run a local `.wasm` file:

```bash
wasmer run myprogram.wasm
```

You can also pass arguments to the WebAssembly program:

```bash
wasmer run myprogram.wasm arg1 arg2
```

### Running a Package from the Registry

To run a package from the Wasmer Registry:

```bash
wasmer run cowsay "Hello WebAssembly!"
```

This will automatically download the `cowsay` package from the registry and execute it with the given argument.

Sources: [README.md:98-107](README.md:98-107), [lib/cli/src/commands/run/mod.rs:691-737](lib/cli/src/commands/run/mod.rs:691-737)

## Input Sources

Wasmer CLI supports various input sources for WebAssembly modules:

```mermaid
flowchart TD
    Input["String argument"] --> Infer["CliPackageSource::infer()"]
    
    Infer --> CheckFile["Path::exists()"]
    CheckFile --> |"File"| File["CliPackageSource::File(PathBuf)"]
    CheckFile --> |"Dir"| Dir["CliPackageSource::Dir(PathBuf)"]
    CheckFile --> |"Not found"| ParsePkg["PackageSource::from_str()"]
    
    ParsePkg --> Package["CliPackageSource::Package(PackageSource)"]
    
    File --> FromFile["TargetOnDisk::from_file()"]
    FromFile --> CheckExt["Match file extension"]
    CheckExt --> |".wasm"| Binary["TargetOnDisk::WebAssemblyBinary"]
    CheckExt --> |".wat"| Wat["TargetOnDisk::Wat"]
    CheckExt --> |".webc"| Webc["TargetOnDisk::LocalWebc"]
    CheckExt --> |"Deserialize"| Artifact["TargetOnDisk::Artifact"]
    
    Binary --> LoadWasm["std::fs::read() +\nModule::new()"]
    Wat --> ConvertWat["wat2wasm()"]
    ConvertWat --> LoadWasm
    
    LoadWasm --> ExecTarget1["ExecutableTarget::WebAssembly{\nmodule, module_hash, path\n}"]
    
    Webc --> LoadWebc["Container::from_disk()"]
    Dir --> LoadDir["from_disk()"]
    Package --> FetchPkg["BinaryPackage::from_registry()"]
    
    LoadWebc --> ExecTarget2["ExecutableTarget::Package(BinaryPackage)"]
    LoadDir --> ExecTarget2
    FetchPkg --> ExecTarget2
    
    Artifact --> DeserializeArtifact["Engine::deserialize()"]
    DeserializeArtifact --> ExecTarget1
```

Sources: [lib/cli/src/commands/run/package_source.rs:1-200](), [lib/cli/src/commands/run/target.rs:1-150]()

### File Types

Wasmer supports several types of WebAssembly files:

| File Extension | Description |
|----------------|-------------|
| `.wasm` | WebAssembly binary format |
| `.wat` | WebAssembly text format |
| `.webc` | WebAssembly Component package |
| `.wasmu` | WebAssembly binary (alternative extension) |

Sources: [lib/cli/src/commands/run/mod.rs:786-793](lib/cli/src/commands/run/mod.rs:786-793)

## WASI Configuration Options

WebAssembly System Interface (WASI) provides a standardized way for WebAssembly modules to interact with the host system. Wasmer provides extensive options for configuring the WASI environment.

### Filesystem Access

```bash
# Pre-open a directory
wasmer run myprogram.wasm --dir=/path/to/directory

# Map a host directory to a different location in the guest
wasmer run myprogram.wasm --mapdir=GUEST_DIR:HOST_DIR
```

For example, to map the current directory to `/app` inside the WebAssembly module:

```bash
wasmer run myprogram.wasm --mapdir=/app:.
```

Sources: [lib/cli/src/commands/run/wasi.rs:62-96](lib/cli/src/commands/run/wasi.rs:62-96), [lib/cli/src/commands/run/wasi.rs:474-560](lib/cli/src/commands/run/wasi.rs:474-560)

### Environment Variables

```bash
# Set custom environment variables
wasmer run myprogram.wasm --env=KEY=VALUE

# Forward all host environment variables to the guest
wasmer run myprogram.wasm --forward-host-env
```

Sources: [lib/cli/src/commands/run/wasi.rs:75-85](lib/cli/src/commands/run/wasi.rs:75-85), [lib/wasix/src/state/builder.rs:191-256](lib/wasix/src/state/builder.rs:191-256)

### Networking

Enable network access for WASI modules:

```bash
# Enable networking with default permissions
wasmer run myprogram.wasm --net

# Enable networking with specific rules
wasmer run myprogram.wasm --net=dns:allow=example.com:80
```

Network rules allow fine-grained control over the network sandbox:

- `dns:allow=example.com:80` - Allow a specific domain and port
- `dns:deny=*danger.xyz:*` - Deny a domain and all its subdomains on all ports
- `ipv4:allow=127.0.0.1:80/in` - Allow opening ipv4 sockets only on a specific IP and port

Sources: [lib/cli/src/commands/run/wasi.rs:100-121](lib/cli/src/commands/run/wasi.rs:100-121), [lib/cli/src/commands/run/wasi.rs:619-637](lib/cli/src/commands/run/wasi.rs:619-637)

### Dependencies and Command Mapping

```bash
# Use other containers as dependencies
wasmer run myprogram.wasm --use=wasmer/sqlite

# Map commands to host binaries
wasmer run myprogram.wasm --map-command=python=/usr/bin/python3
```

Sources: [lib/cli/src/commands/run/wasi.rs:88-98](lib/cli/src/commands/run/wasi.rs:88-98), [lib/cli/src/commands/run/wasi.rs:563-590](lib/cli/src/commands/run/wasi.rs:563-590)

## Runtime Options

### Module Execution Options

```bash
# Set custom stack size
wasmer run myprogram.wasm --stack-size=2097152

# Specify a function to invoke (instead of _start)
wasmer run myprogram.wasm --invoke=my_function

# Specify the entrypoint module for webc packages
wasmer run mypackage.webc --entrypoint=command-name
```

Sources: [lib/cli/src/commands/run/mod.rs:69-98](lib/cli/src/commands/run/mod.rs:69-98)

### HTTP Client Access

Allow modules to make HTTP requests:

```bash
wasmer run myprogram.wasm --http-client
```

Sources: [lib/cli/src/commands/run/wasi.rs:212-216](lib/cli/src/commands/run/wasi.rs:212-216)

### Thread Support

Enable asynchronous threading:

```bash
wasmer run myprogram.wasm --enable-async-threads
```

Sources: [lib/cli/src/commands/run/wasi.rs:127-129](lib/cli/src/commands/run/wasi.rs:127-129)

## WASI Environment Setup

When running a WebAssembly module with WASI, Wasmer sets up a sandboxed environment through multiple stages:

### WasiEnvBuilder Configuration

```mermaid
flowchart TD
    WasiOpts["Wasi struct (CLI options)"] --> Prepare["Wasi::prepare()"]
    Prepare --> Builder["WasiEnvBuilder::new(program_name)"]
    
    Builder --> SetRuntime["builder.runtime(rt: Arc<dyn Runtime>)"]
    Builder --> SetArgs["builder.args(args: Vec<String>)"]
    Builder --> SetEnvs["builder.envs(env_vars)"]
    Builder --> SetUses["builder.uses(BinaryPackage[])"]
    Builder --> SetMapCmds["builder.map_commands(HashMap)"]
    
    WasiOpts --> BuildFS["build_mapped_directories()"]
    BuildFS --> MappedDirs["Vec<MappedDirectory>"]
    MappedDirs --> SetupFS["Setup filesystem:\nRootFileSystemBuilder +\nPassthruFileSystem"]
    SetupFS --> SandboxFS["builder.sandbox_fs(root_fs)"]
    SandboxFS --> PreopenDir["builder.preopen_dir('/')"]
    
    WasiOpts --> BuildCaps["Wasi::capabilities()"]
    BuildCaps --> Caps["Capabilities {\nhttp_client,\nthreading,\nnetworking\n}"]
    Caps --> SetCaps["*builder.capabilities_mut() = caps"]
    
    WasiOpts --> BuildJournals["build_journals()"]
    BuildJournals --> Journals["(Vec<DynReadableJournal>,\nVec<DynJournal>)"]
    Journals --> AddJournals["builder.add_read_only_journal()\nbuilder.add_writable_journal()"]
    
    SetRuntime & SetArgs & SetEnvs & SetUses & SetMapCmds & PreopenDir & SetCaps & AddJournals --> BuildInit["builder.build_init()"]
    BuildInit --> WasiEnvInit["WasiEnvInit struct"]
```

Sources: [lib/cli/src/commands/run/wasi.rs:307-410](), [lib/wasix/src/state/builder.rs:166-453]()

### Runtime Preparation

```mermaid
flowchart TD
    WasiOpts["Wasi struct"] --> PrepareRT["Wasi::prepare_runtime()"]
    PrepareRT --> CreateRT["PluggableRuntime::new(\nTokioTaskManager)"]
    
    CreateRT --> SetNet["rt.set_networking_implementation()"]
    SetNet --> CheckNet{"--net flag?"}
    CheckNet --> |"Yes"| HostNet["LocalNetworking::with_ruleset()"]
    CheckNet --> |"No"| AskNet["AskingNetworking::new()"]
    
    HostNet --> SetNetImpl["rt.set_networking_implementation(network)"]
    AskNet --> SetNetImpl
    
    PrepareRT --> SetTTY{"--no-tty?"}
    SetTTY --> |"false"| UseTTY["rt.set_tty(Arc<SysTty>)"]
    
    PrepareRT --> PrepareLoader["prepare_package_loader()"]
    PrepareLoader --> BPL["BuiltinPackageLoader::new()\n.with_cache_dir()\n.with_shared_http_client()\n.with_tokens()"]
    BPL --> SetLoader["rt.set_package_loader()"]
    
    PrepareRT --> PrepareSource["prepare_source()"]
    PrepareSource --> MultiSrc["MultiSource::default()"]
    MultiSrc --> AddInMem["add InMemorySource\n(for --include-webc)"]
    MultiSrc --> AddBackend["add BackendSource\n(GraphQL registry)"]
    MultiSrc --> AddWeb["add WebSource\n(HTTP downloads)"]
    MultiSrc --> AddFS["add FileSystemSource"]
    AddFS --> SetSource["rt.set_source()"]
    
    PrepareRT --> SetCache{"disable_cache?"}
    SetCache --> |"false"| UseCache["FileSystemCache::new() +\nin_memory()"]
    UseCache --> SetModCache["rt.set_module_cache()"]
    
    SetNetImpl & UseTTY & SetLoader & SetSource & SetModCache --> SetEngine["rt.set_engine(engine)"]
    SetEngine --> ReturnRT["Return Arc<dyn Runtime>"]
```

Sources: [lib/cli/src/commands/run/wasi.rs:554-637](), [lib/cli/src/commands/run/wasi.rs:673-730](), [lib/wasix/src/runtime/pluggable.rs:1-300]()

### Instantiation and Execution

```mermaid
flowchart TD
    Instantiate["Wasi::instantiate()"] --> PrepareCall["Wasi::prepare(module, program_name, args, runtime)"]
    PrepareCall --> BuilderReady["WasiEnvBuilder (configured)"]
    
    BuilderReady --> BuildInit["builder.build_init()"]
    BuildInit --> EnvInit["WasiEnvInit struct"]
    
    EnvInit --> FromInit["WasiEnv::from_init(init, module_hash)"]
    FromInit --> CreateProcess["control_plane.new_process(module_hash)"]
    CreateProcess --> CreateThread["process.new_thread(layout, MainThread)"]
    CreateThread --> EnvReady["WasiEnv"]
    
    EnvReady --> UsePackages["env.use_package() for each dependency"]
    UsePackages --> MapCommands["env.map_commands() for mapped commands"]
    
    Instantiate --> InstantiateExt["builder.instantiate_ext(module, module_hash, store)"]
    InstantiateExt --> CheckDL{"is_dynamically_linked()?"}
    CheckDL --> |"Yes"| Linker["Linker::new() +\ncreate_instance_group()"]
    CheckDL --> |"No"| ImportObj["import_object_for_all_wasi_versions()"]
    
    ImportObj --> AddImports["Add runtime.additional_imports()"]
    AddImports --> InstCall["Instance::new(store, module, import_object)"]
    
    Linker --> InstCall
    InstCall --> Configure["runtime.configure_new_instance()"]
    
    Configure --> GetHandles["WasiModuleInstanceHandles::new(\nmemory, store, instance\n)"]
    GetHandles --> InitHandles["func_env.initialize_handles_and_layout()"]
    
    InitHandles --> CheckInit{"has _initialize export?"}
    CheckInit --> |"Yes"| CallInit["initialize.call(store)"]
    CallInit --> Return["Return (Instance, WasiFunctionEnv)"]
    CheckInit --> |"No"| Return
```

Sources: [lib/cli/src/commands/run/wasi.rs:640-653](), [lib/wasix/src/state/env.rs:371-433](), [lib/wasix/src/state/env.rs:437-628]()

## Module Execution Process

When you execute a WebAssembly module with Wasmer, the process involves several distinct phases:

### 1. Input Resolution and Feature Detection

```mermaid
flowchart TD
    Start["wasmer run <input> <args>"] --> ParseCLI["clap::Parser::parse()"]
    ParseCLI --> RunStruct["Run struct\n{input: CliPackageSource,\nargs: Vec<String>,\nwasi: Wasi, ...}"]
    
    RunStruct --> CheckFile{"input is File?"}
    CheckFile --> |"Yes"| ReadFile["std::fs::read(path)"]
    ReadFile --> DetectFeats["RuntimeOptions::detect_features_from_wasm()"]
    DetectFeats --> Features["Features struct\n{threads, simd,\nmemory64, ...}"]
    
    CheckFile --> |"No"| NoFeats["No feature detection"]
    Features --> SelectEngine["RuntimeOptions::get_engine_for_features()"]
    NoFeats --> DefaultEngine["RuntimeOptions::get_engine()"]
    
    SelectEngine --> FilterBackends["filter_backends_by_features()\nCheck: backend.supports_features()"]
    FilterBackends --> ChooseBackend["Select first compatible backend"]
    DefaultEngine --> ChooseBackend
    
    ChooseBackend --> CreateEngine["Backend::get_engine(target, options)\nCranelift/LLVM/Singlepass/etc."]
    CreateEngine --> EngineReady["Engine"]
```

Sources: [lib/cli/src/commands/run/mod.rs:119-230](), [lib/backend.rs:238-306](), [lib/backend.rs:308-327]()

### 2. Runtime and WASI Setup

The runtime is prepared with all necessary components before module execution:

1. **Create Tokio runtime** - `tokio::runtime::Builder::new_multi_thread().build()`
2. **Prepare WASI runtime** - `Wasi::prepare_runtime()` creates `PluggableRuntime`
3. **Configure networking** - Set up `LocalNetworking` or `AskingNetworking` based on `--net` flag
4. **Configure package loader** - `BuiltinPackageLoader` for loading dependencies
5. **Set up sources** - `MultiSource` with registry, web, and filesystem sources
6. **Configure module cache** - `FileSystemCache` with optional in-memory layer

See the "Runtime Preparation" diagram in the WASI Environment Setup section above for details.

Sources: [lib/cli/src/commands/run/mod.rs:128-230](), [lib/cli/src/commands/run/wasi.rs:554-637]()

### 3. Module Loading and Compilation

For WebAssembly files:

```mermaid
flowchart TD
    WasmBytes["WebAssembly bytes"] --> CreateModule["Module::new(store, bytes)"]
    CreateModule --> Parse["wasmparser validation"]
    Parse --> Features["Detect features from module"]
    
    Features --> SelectCompiler{"Engine type?"}
    SelectCompiler --> |"Cranelift"| CraneliftComp["wasmer_compiler_cranelift"]
    SelectCompiler --> |"LLVM"| LLVMComp["wasmer_compiler_llvm"]
    SelectCompiler --> |"Singlepass"| SinglepassComp["wasmer_compiler_singlepass"]
    
    CraneliftComp --> Compile["Compiler::compile_module()"]
    LLVMComp --> Compile
    SinglepassComp --> Compile
    
    Compile --> Artifact["Artifact\n{functions, memory,\ntables, globals}"]
    Artifact --> ModuleReady["Module"]
```

For WEBC packages:

```mermaid
flowchart TD
    Package["BinaryPackage"] --> GetCmd["package.get_command(entrypoint)"]
    GetCmd --> Metadata["Command metadata"]
    
    Metadata --> GetAtom["command.atom()"]
    GetAtom --> AtomName["Atom name (e.g., 'python')"]
    
    AtomName --> LoadAtom["runtime.load_module_sync(atom_name)"]
    LoadAtom --> CheckCache["ModuleCache::load(hash)"]
    CheckCache --> |"Hit"| CachedMod["Cached Module"]
    CheckCache --> |"Miss"| FetchBytes["Source::query(package_id)"]
    
    FetchBytes --> Compile["Compile WebAssembly"]
    Compile --> CacheStore["ModuleCache::save(hash, module)"]
    CacheStore --> ModuleReady["Module"]
    CachedMod --> ModuleReady
```

Sources: [lib/cli/src/commands/run/mod.rs:340-352](), [lib/wasix/src/bin_factory/exec.rs:88-104](), [lib/wasix/src/runtime/module_cache/mod.rs:1-200]()

### 4. Instantiation

The instantiation process creates a runnable instance from the compiled module:

```mermaid
flowchart TD
    Module["Module + WasiEnv"] --> InstCall["WasiEnv::instantiate()"]
    
    InstCall --> Imports["import_object_for_all_wasi_versions()"]
    Imports --> WasiV["Detect WASI version:\nget_wasi_versions(module)"]
    WasiV --> GenImports["Generate imports:\nwasi_snapshot_preview1 or\nwasix_32v1 or wasix_64v1"]
    
    GenImports --> SyscallFuncs["Create Function exports:\nfd_read, fd_write, poll_oneoff,\nproc_exit, thread_spawn, etc."]
    
    InstCall --> CreateInst["Instance::new(store, module, imports)"]
    CreateInst --> GetMemory["Get Memory export"]
    GetMemory --> GetExports["Get function exports:\n_start, _initialize"]
    
    GetExports --> Handles["WasiModuleInstanceHandles::new()"]
    Handles --> InitLayout["initialize_handles_and_layout()"]
    InitLayout --> CheckInit{"Has _initialize?"}
    CheckInit --> |"Yes"| CallInit["_initialize.call(store)"]
    CheckInit --> |"No"| Ready
    CallInit --> Ready["Instance ready"]
```

Sources: [lib/wasix/src/state/env.rs:437-628](), [lib/wasix/src/lib.rs:358-381](), [lib/wasix/src/lib.rs:391-548]()

### 5. Execution

The final execution phase depends on the module type:

**For WASI/WASIX modules:**

```mermaid
flowchart TD
    Ready["Instance + WasiFunctionEnv"] --> SpawnExec["spawn_exec_module()"]
    SpawnExec --> CreateTask["TaskWasm::new(Box<run_exec>)"]
    CreateTask --> TaskWasmCall["tasks.task_wasm(task)"]
    
    TaskWasmCall --> ThreadPool["rusty_pool::ThreadPool::execute()"]
    ThreadPool --> RunExec["run_exec(TaskWasmRunProperties)"]
    
    RunExec --> Bootstrap["ctx.bootstrap()"]
    Bootstrap --> RestoreJournal{"Has read-only journals?"}
    RestoreJournal --> |"Yes"| Restore["restore_snapshot()"]
    RestoreJournal --> |"No"| GetStart
    Restore --> GetStart["Get _start export"]
    
    GetStart --> CallStart["_start.call(store)"]
    CallStart --> ContextSwitch["ContextSwitchingEnvironment::run_main_context()"]
    ContextSwitch --> Execute["Execute WebAssembly"]
    
    Execute --> CheckVFork{"vfork active?"}
    CheckVFork --> |"Yes"| ResumeVFork["resume_vfork()"]
    ResumeVFork --> Execute
    CheckVFork --> |"No"| HandleResult
    
    HandleResult --> CheckErr{"Error?"}
    CheckErr --> |"WasiError::Exit"| ExitCode["Return ExitCode"]
    CheckErr --> |"WasiError::DeepSleep"| Resume["resume_wasm_after_poller()"]
    CheckErr --> |"Other"| RuntimeErr["WasiRuntimeError"]
    Resume --> Execute
```

**For pure WebAssembly modules (non-WASI):**

```mermaid
flowchart TD
    Instance["Instance"] --> GetEntry{"--invoke specified?"}
    GetEntry --> |"Yes"| GetFunc["instance.exports.get_function(invoke)"]
    GetEntry --> |"No"| GetStart["instance.exports.get_function('_start')"]
    
    GetFunc --> Invoke["invoke_function()"]
    GetStart --> Invoke
    
    Invoke --> ParseArgs["Parse CLI args to Value[]\nbased on function signature"]
    ParseArgs --> CallFunc["func.call(store, args)"]
    CallFunc --> Result["Box<[Value]>"]
    
    Result --> Print["Print return values"]
```

Sources: [lib/wasix/src/bin_factory/exec.rs:123-156](), [lib/wasix/src/bin_factory/exec.rs:179-395](), [lib/cli/src/commands/run/mod.rs:510-547](), [lib/cli/src/commands/run/mod.rs:667-692]()

### Pure WebAssembly Module Execution

For non-WASI WebAssembly modules, you can specify which function to invoke using the `--invoke` flag. If not specified, Wasmer will look for a `_start` function:

```bash
wasmer run module.wasm --invoke=main
```

The execution process for pure WebAssembly modules (without WASI imports):

```mermaid
flowchart TD
    Start["Run::execute_pure_wasm_module()"] --> GetStore["RuntimeOptions::get_store()"]
    GetStore --> CreateImports["Imports::default() (empty)"]
    CreateImports --> Instantiate["Instance::new(store, module, imports)"]
    
    Instantiate --> CheckInvoke{"--invoke specified?"}
    CheckInvoke --> |"Yes"| GetCustom["instance.exports.get_function(invoke)"]
    CheckInvoke --> |"No"| GetStart["instance.exports.get_function('_start')"]
    
    GetCustom --> InvokeFunc["invoke_function(instance, store, func, args)"]
    GetStart --> InvokeFunc
    
    InvokeFunc --> GetType["func.ty(store)"]
    GetType --> CheckArgs["Validate args.len() == params.len()"]
    CheckArgs --> ParseArgs["For each (arg, param_type):"]
    ParseArgs --> ConvertArg["parse_value(arg, param_type)"]
    ConvertArg --> ArgValues["Vec<Value>"]
    
    ArgValues --> CallFunc["func.call(store, invoke_args)"]
    CallFunc --> Result["Result<Box<[Value]>>"]
    
    Result --> CheckError{"Error?"}
    CheckError --> |"Yes"| DisplayErr["err.display(store)"]
    CheckError --> |"No"| PrintResult["Print values.join(' ')"]
```

The `parse_value()` function converts string arguments to the appropriate WebAssembly types:

| Type | Conversion |
|------|------------|
| `Type::I32` | `s.parse::<i32>()` → `Value::I32` |
| `Type::I64` | `s.parse::<i64>()` → `Value::I64` |
| `Type::F32` | `s.parse::<f32>()` → `Value::F32` |
| `Type::F64` | `s.parse::<f64>()` → `Value::F64` |
| `Type::V128` | `s.parse::<u128>()` → `Value::V128` |

Sources: [lib/cli/src/commands/run/mod.rs:509-547](), [lib/cli/src/commands/run/mod.rs:667-704]()

## WEBC Package Execution

WebAssembly Component (WEBC) packages contain metadata that specifies how to run the package. Wasmer uses different runners depending on the package's metadata:

| Runner | Purpose | Key Methods |
|--------|---------|-------------|
| `WasiRunner` | Standard WASI modules | `run_command()`, `run_wasm()` |
| `WcgiRunner` | Web CGI modules for handling HTTP requests | `run_command()`, handles HTTP via `wcgi_host::CgiDialect` |
| `DcgiRunner` | Distributed CGI modules | `run_command()`, uses `DcgiInstanceFactory` |
| `DProxyRunner` | Proxy modules | `run_command()`, wraps WasiRunner |

### Runner Selection and Execution

```mermaid
flowchart TD
    Package["BinaryPackage"] --> GetEntry["package.infer_entrypoint()"]
    GetEntry --> GetCmd["package.get_command(entrypoint)"]
    GetCmd --> Cmd["BinaryPackageCommand"]
    
    Cmd --> CheckRunner["Check command.metadata().runner"]
    
    CheckRunner --> |"runner == 'wasi'"| CheckWasi["WasiRunner::can_run_command(metadata)"]
    CheckRunner --> |"runner == 'wcgi'"| CheckWcgi["WcgiRunner::can_run_command(metadata)"]
    CheckRunner --> |"runner == 'dcgi'"| CheckDcgi["DcgiRunner::can_run_command(metadata)"]
    CheckRunner --> |"runner == 'dproxy'"| CheckDproxy["DProxyRunner::can_run_command(metadata)"]
    
    CheckWasi --> |"true"| UseWasi["Run::run_wasi(entrypoint, pkg, runtime)"]
    CheckWcgi --> |"true"| UseWcgi["Run::run_wcgi(entrypoint, pkg, runtime)"]
    CheckDcgi --> |"true"| UseDcgi["Run::run_dcgi(entrypoint, pkg, runtime)"]
    CheckDproxy --> |"true"| UseDproxy["Run::run_dproxy(entrypoint, pkg, runtime)"]
    
    UseWasi --> BuildWasiRunner["build_wasi_runner(runtime, is_wasix)"]
    BuildWasiRunner --> WasiExec["WasiRunner::run_command(entrypoint, pkg, runtime)"]
    
    UseWcgi --> ConfigWcgi["config_wcgi(runner.config())"]
    ConfigWcgi --> WcgiExec["WcgiRunner::run_command(entrypoint, pkg, runtime)"]
    
    UseDcgi --> ConfigDcgi["config_wcgi(runner.config().inner())"]
    ConfigDcgi --> DcgiExec["DcgiRunner::run_command(entrypoint, pkg, runtime)"]
    
    UseDproxy --> BuildInner["build_wasi_runner() for inner"]
    BuildInner --> DproxyExec["DProxyRunner::run_command(entrypoint, pkg, runtime)"]
    
    WasiExec --> PrepareEnv["prepare_webc_env(program_name, wasi, pkg)"]
    WcgiExec --> PrepareEnv
    DcgiExec --> PrepareEnv
    DproxyExec --> PrepareEnv
    
    PrepareEnv --> Builder["WasiEnvBuilder configured"]
    Builder --> SpawnModule["spawn_exec_module(module, env, runtime)"]
```

Sources: [lib/cli/src/commands/run/mod.rs:355-383](), [lib/cli/src/commands/run/mod.rs:413-507](), [lib/wasix/src/runners/wasi.rs:269-329](), [lib/wasix/src/runners/wasi.rs:331-411]()

### WasiRunner Execution Details

The `WasiRunner` is the primary runner for standard WASI modules:

```mermaid
flowchart TD
    RunWasm["WasiRunner::run_wasm()"] --> EnsureRT["Ensure tokio runtime"]
    EnsureRT --> PrepareEnv["prepare_webc_env(program_name, wasi_annotation, module_hash)"]
    
    PrepareEnv --> BuilderConfig["WasiEnvBuilder configuration:"]
    BuilderConfig --> SetArgs["builder.args(self.wasi.args)"]
    BuilderConfig --> SetEnvs["builder.envs(self.wasi.env)"]
    BuilderConfig --> SetMounts["builder mounts:\nfor dir in self.wasi.mounts"]
    BuilderConfig --> SetPackages["builder.add_webc(injected_packages)"]
    BuilderConfig --> SetCaps["builder.capabilities = self.wasi.capabilities"]
    
    SetArgs & SetEnvs & SetMounts & SetPackages & SetCaps --> BuildEnv["builder.build()"]
    BuildEnv --> WasiEnv["WasiEnv"]
    
    WasiEnv --> SpawnExec["spawn_exec_module(module, env, runtime)"]
    SpawnExec --> CreateTask["TaskWasm::new(run_exec)"]
    CreateTask --> BlockOn["tasks.spawn_and_block_on(task_handle)"]
    BlockOn --> Result["Result<ExitCode>"]
```

Sources: [lib/wasix/src/runners/wasi.rs:331-411](), [lib/wasix/src/runners/wasi_common.rs:52-149](), [lib/wasix/src/bin_factory/exec.rs:123-156]()

## Examples and Use Cases

### Running a Simple WASI Module

```bash
# Run a WebAssembly module with filesystem access
wasmer run fibonacci.wasm --dir=.
```

### Running with Arguments

```bash
# Pass arguments to the module
wasmer run greeter.wasm "Hello" "WebAssembly"
```

### Running a Web Server

```bash
# Run a web server with network access
wasmer run server.wasm --net --port=8080
```

### Using Registry Packages

```bash
# Run Python from the registry
wasmer run wasmer/python --dir=. myscript.py
```

Sources: [README.md:98-108](README.md:98-108)

## Troubleshooting

### Common Issues

| Issue | Possible Solutions |
|-------|-------------------|
| Module not found | Verify the file path or package name |
| Missing imports | Ensure all required dependencies are specified with `--use` |
| Permission denied | Check if the appropriate directories are pre-opened with `--dir` or `--mapdir` |
| Network access denied | Enable networking with `--net` or appropriate rules |
| Execution error | Check for runtime errors in the module |

Sources: [lib/cli/src/commands/run/mod.rs:704-710](lib/cli/src/commands/run/mod.rs:704-710)

### Exit Codes

When a module exits, Wasmer returns the module's exit code. An exit code of 0 indicates success, while any other value indicates an error.

Sources: [lib/cli/src/commands/run/mod.rs:103-105](lib/cli/src/commands/run/mod.rs:103-105), [lib/wasix/src/lib.rs:112-126](lib/wasix/src/lib.rs:112-126)

## Conclusion

The Wasmer CLI provides a powerful and flexible way to run WebAssembly modules across different environments. With its extensive configuration options, you can customize how modules interact with the host system while maintaining security through the WASI sandboxing model.

Sources: [README.md:27-33](README.md:27-33)

---

# Page: AOT Compilation (create-exe, create-obj)

# AOT Compilation (create-exe, create-obj)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/src/c_gen/mod.rs](lib/cli/src/c_gen/mod.rs)
- [lib/cli/src/c_gen/staticlib_header.rs](lib/cli/src/c_gen/staticlib_header.rs)
- [lib/cli/src/commands/create_exe.rs](lib/cli/src/commands/create_exe.rs)
- [lib/cli/src/commands/create_obj.rs](lib/cli/src/commands/create_obj.rs)
- [lib/cli/src/commands/gen_c_header.rs](lib/cli/src/commands/gen_c_header.rs)
- [lib/cli/src/commands/wasmer_create_exe_main.c](lib/cli/src/commands/wasmer_create_exe_main.c)
- [tests/integration/cli/src/lib.rs](tests/integration/cli/src/lib.rs)
- [tests/integration/cli/src/link_code.rs](tests/integration/cli/src/link_code.rs)
- [tests/integration/cli/src/util.rs](tests/integration/cli/src/util.rs)
- [tests/integration/cli/tests/create_exe.rs](tests/integration/cli/tests/create_exe.rs)
- [tests/integration/cli/tests/gen_c_header.rs](tests/integration/cli/tests/gen_c_header.rs)
- [tests/integration/cli/tests/run.rs](tests/integration/cli/tests/run.rs)

</details>



## Purpose and Scope

This page documents Wasmer's Ahead-of-Time (AOT) compilation system, which transforms WebAssembly modules into native executables or object files that can be executed without the Wasmer runtime. The system provides two primary commands: `wasmer create-exe` for generating standalone native executables, and `wasmer create-obj` for producing intermediate object files that can be linked separately.

For information about JIT compilation and running WebAssembly modules dynamically, see [Running WebAssembly Modules](#5.1). For the serialization of compiled artifacts for reuse, see [Engine and Artifact System](#2.1).

## Overview

Wasmer's AOT compilation system compiles WebAssembly bytecode to native machine code and packages it into standalone executables that can run independently of the Wasmer CLI. This enables:

- **Standalone deployment**: Native executables that don't require Wasmer to be installed
- **Ahead-of-time optimization**: Compilation happens once, not at runtime
- **Cross-compilation**: Generate executables for different platforms from a single host
- **Static linking**: Bundle WebAssembly modules with the minimal required runtime (headless libwasmer)

The system supports both individual `.wasm` files and `.webc` package containers, with full WASI support through a generated C runtime wrapper.

**Sources**: [lib/cli/src/commands/create_exe.rs:1-312]()

## Core Commands

### create-exe Command

The `wasmer create-exe` command compiles WebAssembly modules into native executables. The command is defined by the `CreateExe` struct in the CLI.

**Command Structure**:

```mermaid
graph TB
    subgraph "CreateExe Struct"
        Input["Input<br/>path: PathBuf"]
        Output["Output<br/>output: PathBuf"]
        Target["Target<br/>target_triple: Triple"]
        Compiler["Compiler Options<br/>RuntimeOptions"]
        CrossComp["Cross-Compilation<br/>CrossCompile"]
        Prefix["Prefixes<br/>precompiled_atom: Vec&lt;String&gt;"]
        Release["Release Source<br/>use_wasmer_release: Option&lt;String&gt;"]
    end
    
    Input --> Processing
    Output --> Processing
    Target --> Processing
    Compiler --> Processing
    CrossComp --> Processing
    Prefix --> Processing
    Release --> Processing
    
    Processing["CreateExe::run()"] --> ValidateInput
    ValidateInput --> CompilePirita{{"Is .webc<br/>package?"}}
    CompilePirita -->|Yes| PiritaPath["compile_pirita_into_directory()"]
    CompilePirita -->|No| WasmPath["prepare_directory_from_single_wasm_file()"]
    PiritaPath --> CreateHeaders["create_header_files_in_dir()"]
    WasmPath --> CreateHeaders
    CreateHeaders --> LinkExe["link_exe_from_dir()"]
    LinkExe --> Executable["Native Executable"]
```

**Key Fields**:
- `path`: Input WebAssembly file or package
- `output`: Path to the output native executable
- `target_triple`: Optional cross-compilation target (e.g., `x86_64-linux-gnu`, `aarch64-apple-darwin`)
- `precompiled_atom`: Pre-compiled object files to reuse (format: `ATOM:PREFIX:PATH`)
- `use_wasmer_release`: Version or URL of libwasmer release to link against
- `cross_compile`: Cross-compilation configuration (zig binary path, tarball location)

**Sources**: [lib/cli/src/commands/create_exe.rs:34-101](), [lib/cli/src/commands/create_exe.rs:195-312]()

### create-obj Command

The `wasmer create-obj` command generates intermediate object files (`.o` on Unix, `.obj` on Windows) that can be linked separately.

**Command Structure**:

The `CreateObj` struct defines the command interface:

| Field | Type | Purpose |
|-------|------|---------|
| `path` | `PathBuf` | Input WebAssembly file or package |
| `output` | `PathBuf` | Output object file path |
| `debug_dir` | `Option<PathBuf>` | Optional debug directory for intermediate files |
| `prefix` | `Option<String>` | Symbol prefix (defaults to SHA256 hash) |
| `atom` | `Option<String>` | Specific atom name for multi-atom packages |
| `target_triple` | `Option<Triple>` | Compilation target |
| `cpu_features` | `Vec<CpuFeature>` | CPU-specific features to enable |

**Usage Pattern**:
1. Compile WebAssembly to object file with `create-obj`
2. Link object file with application code using system linker
3. Distribute statically-linked executable

**Sources**: [lib/cli/src/commands/create_obj.rs:13-181]()

## Compilation Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        WasmInput["WebAssembly Input<br/>.wasm or .webc"]
        DetectFormat{{"Detect Format"}}
        WasmInput --> DetectFormat
    end
    
    subgraph "Single Wasm Path"
        SingleWasm["prepare_directory_from_single_wasm_file()"]
        ReadWasm["Read .wasm bytes"]
        SingleWasm --> ReadWasm
    end
    
    subgraph "Pirita Path"
        PiritaCompile["compile_pirita_into_directory()"]
        ExtractAtoms["Extract atoms from .webc"]
        SerializeVolumes["Serialize volumes to fileblock"]
        WriteVolumeObj["write_volume_obj()"]
        PiritaCompile --> ExtractAtoms
        ExtractAtoms --> SerializeVolumes
        SerializeVolumes --> WriteVolumeObj
    end
    
    DetectFormat -->|".wasm"| SingleWasm
    DetectFormat -->|".webc"| PiritaCompile
    
    subgraph "Object Compilation"
        PrefixMap["PrefixMapCompilation::from_input()"]
        CompileAtoms["compile_atoms()"]
        GenerateObj["Artifact::generate_object()"]
        WriteObj["Write .o/.obj files"]
        
        PrefixMap --> CompileAtoms
        CompileAtoms --> GenerateObj
        GenerateObj --> WriteObj
    end
    
    ReadWasm --> PrefixMap
    WriteVolumeObj --> PrefixMap
    
    subgraph "Header Generation"
        CreateHeaders["create_header_files_in_dir()"]
        GenStaticDefs["generate_header_file()"]
        CreateHeaders --> GenStaticDefs
    end
    
    WriteObj --> CreateHeaders
    
    subgraph "Linking"
        CompileC["run_c_compile()<br/>Compile wasmer_create_exe_main.c"]
        LinkExe["link_exe_from_dir()"]
        ZigLinker["Zig linker for cross-compilation"]
        SystemLinker["System linker (cc/clang)"]
        
        GenStaticDefs --> CompileC
        WriteObj --> LinkExe
        CompileC --> LinkExe
        LinkExe --> ZigLinker
        LinkExe --> SystemLinker
    end
    
    ZigLinker --> Output["Native Executable"]
    SystemLinker --> Output
```

The pipeline progresses through distinct phases:

1. **Input Detection**: Determines if input is a single `.wasm` file or a `.webc` package
2. **Atom Compilation**: Converts WebAssembly bytecode to native object files using the configured compiler backend
3. **Volume Serialization**: For `.webc` packages, embeds filesystem volumes as object files
4. **Header Generation**: Creates C header files declaring symbols in the object files
5. **C Runtime Compilation**: Compiles the `wasmer_create_exe_main.c` wrapper
6. **Linking**: Links object files with libwasmer-headless and system libraries

**Sources**: [lib/cli/src/commands/create_exe.rs:362-485](), [lib/cli/src/commands/create_exe.rs:807-857](), [lib/cli/src/commands/create_exe.rs:950-1022]()

## Symbol Prefixing and Management

### PrefixMapCompilation

Symbol prefixing prevents naming conflicts when multiple WebAssembly modules are linked together. The `PrefixMapCompilation` struct manages this system:

```mermaid
graph LR
    subgraph "Prefix Resolution"
        Input["Input Atoms"]
        PrefixArg["--precompiled-atom Arguments"]
        
        Input --> Strategy{{"Prefix Strategy"}}
        PrefixArg --> Strategy
        
        Strategy -->|"No prefixes"| AutoHash["Auto SHA256<br/>hash_for_bytes()"]
        Strategy -->|"Single prefix"| SinglePrefix["Apply to all atoms"]
        Strategy -->|"ATOM:PREFIX"| ManualPrefix["Manual mapping"]
        Strategy -->|"ATOM:PREFIX:PATH"| CachedObj["Use cached<br/>object file"]
        
        AutoHash --> SymbolName["Symbol Name<br/>wasmer_function_&lt;PREFIX&gt;_&lt;INDEX&gt;"]
        SinglePrefix --> SymbolName
        ManualPrefix --> SymbolName
        CachedObj --> SymbolName
    end
```

**Prefix Formats**:

| Format | Example | Behavior |
|--------|---------|----------|
| No prefix | (empty) | SHA256 hash of each atom's bytes |
| Single value | `abc123` | Use `abc123` for all atoms (only valid for single atom) |
| ATOM:PREFIX | `qjs:abc123` | Use `abc123` as prefix for `qjs` atom |
| ATOM:PREFIX:PATH | `qjs:abc123:/path/to/qjs.o` | Use cached object file at path with prefix `abc123` |
| ATOM:PATH | `qjs:/path/to/qjs.o` | Use cached object file, prefix is SHA256 of original atom |

**Symbol Registry**:

The `ModuleMetadataSymbolRegistry` converts symbol types to names:

```rust
Symbol::LocalFunction(index) → "wasmer_function_{prefix}_{index}"
Symbol::FunctionCallTrampoline(sig_index) → "wasmer_trampoline_{prefix}_{sig_index}"
Symbol::DynamicFunctionTrampoline(func_index) → "wasmer_dyn_trampoline_{prefix}_{func_index}"
Symbol::Metadata → "wasmer_metadata_{prefix}"
```

**Sources**: [lib/cli/src/commands/create_exe.rs:586-747](), [lib/cli/src/commands/create_exe.rs:698-723]()

## Object File Structure

### Generated Object File Contents

Each compiled object file contains:

```mermaid
graph TB
    subgraph "Object File Structure"
        Metadata["Module Metadata<br/>wasmer_metadata_&lt;PREFIX&gt;<br/>Serialized artifact data"]
        
        Functions["Compiled Functions<br/>wasmer_function_&lt;PREFIX&gt;_0<br/>wasmer_function_&lt;PREFIX&gt;_1<br/>..."]
        
        CallTrampoline["Function Call Trampolines<br/>wasmer_trampoline_&lt;PREFIX&gt;_0<br/>wasmer_trampoline_&lt;PREFIX&gt;_1<br/>One per unique signature"]
        
        DynTrampoline["Dynamic Function Trampolines<br/>wasmer_dyn_trampoline_&lt;PREFIX&gt;_0<br/>For imported functions"]
        
        Metadata --> Functions
        Functions --> CallTrampoline
        CallTrampoline --> DynTrampoline
    end
    
    subgraph "Volume Object File"
        VolumeData["VOLUMES_DATA<br/>Serialized filesystem"]
        VolumeLen["VOLUMES_LENGTH<br/>Size of data"]
    end
```

**Metadata Section**: Contains serialized `ModuleInfo`, including:
- Function signatures
- Import/export definitions
- Memory and table layouts
- Custom sections

**Function Sections**: Native machine code for each WebAssembly function

**Trampoline Sections**: Entry points for calling WebAssembly functions from native code

**Sources**: [lib/cli/src/commands/create_exe.rs:807-857](), [lib/cli/src/c_gen/staticlib_header.rs:24-163]()

### Header File Generation

The `generate_header_file()` function creates C declarations for all symbols:

```c
// Module metadata
const unsigned int module_bytes_len_<ATOM> = <SIZE>;
extern const unsigned char wasmer_metadata_<PREFIX>[];

// Compiled functions
extern void wasmer_function_<PREFIX>_0();
extern void wasmer_function_<PREFIX>_1();

// Trampolines
extern void wasmer_trampoline_<PREFIX>_0(void*, void*, void*);

// Dynamic trampolines
extern void wasmer_dyn_trampoline_<PREFIX>_0(void*, void*, void*);

// Helper function
wasm_module_t* wasmer_object_module_new_<ATOM>(wasm_store_t* store, const char* wasm_name);
```

**Sources**: [lib/cli/src/c_gen/staticlib_header.rs:8-163](), [lib/cli/src/commands/create_exe.rs:1055-1099]()

## C Runtime Wrapper

### wasmer_create_exe_main.c

The generated executable links against a C runtime wrapper defined in `wasmer_create_exe_main.c`. This file provides:

```mermaid
graph TB
    MainEntry["main(argc, argv)"]
    
    MainEntry --> ParseArgs["Parse Arguments<br/>--command, --dir, --mapdir"]
    ParseArgs --> SelectAtom["Select Atom<br/>Based on --command flag"]
    
    SelectAtom --> InitEngine["Initialize Engine<br/>wasm_engine_new_with_config()"]
    InitEngine --> CreateStore["Create Store<br/>wasm_store_new()"]
    
    CreateStore --> LoadModule{{"Module Type"}}
    
    LoadModule -->|"Pirita"| PiritaInit["WASI_PIRITA Path<br/>wasi_filesystem_init_static_memory()"]
    LoadModule -->|"Single Wasm"| StdInit["Standard WASI Path<br/>wasi_env_new()"]
    
    PiritaInit --> GetImports["wasi_env_with_filesystem()"]
    StdInit --> GetImports2["wasi_get_imports()"]
    
    GetImports --> Instantiate["wasm_instance_new()"]
    GetImports2 --> Instantiate
    
    Instantiate --> Initialize["wasi_env_initialize_instance()"]
    Initialize --> GetStart["wasi_get_start_function()"]
    GetStart --> Execute["wasm_func_call(start_function)"]
    
    Execute --> Cleanup["Cleanup<br/>Delete wasi_env, instance, module, store, engine"]
```

**Key Functions**:

- **`handle_arguments()`**: Processes command-line arguments, separating Wasmer-specific flags (`--dir`, `--mapdir`) from guest program arguments
- **Module instantiation**: Different code paths for pirita packages (with embedded volumes) vs. single WASM files
- **WASI initialization**: Sets up the WASI environment with filesystem access
- **Execution**: Calls the `_start` function of the instantiated module

**Compile-Time Definitions** (replaced during code generation):

| Placeholder | Replacement | Purpose |
|-------------|-------------|---------|
| `// EXTRA_HEADERS` | `#include "static_defs_<ATOM>.h"` | Include atom-specific headers |
| `// DECLARE_MODULES` | Module declarations | Declare compiled module symbols |
| `// DECLARE_VOLUMES` | Volume declarations | Declare embedded filesystem data |
| `// SET_NUMBER_OF_COMMANDS` | `number_of_commands = N;` | Set count of available commands |
| `// INSTANTIATE_MODULES` | Module loading code | Load appropriate module based on selected command |

**Sources**: [lib/cli/src/commands/wasmer_create_exe_main.c:1-260]()

## Cross-Compilation Support

### CrossCompile Configuration

The `CrossCompile` struct configures cross-compilation:

```mermaid
graph TB
    subgraph "Cross-Compilation Setup"
        UserTarget["User-specified Target<br/>--target flag"]
        ZigBinary["Zig Binary<br/>--zig-binary-path"]
        LibPath["Library Path<br/>--library-path"]
        Tarball["Tarball Path<br/>--tarball"]
        
        UserTarget --> Resolve["get_cross_compile_setup()"]
        ZigBinary --> Resolve
        LibPath --> Resolve
        Tarball --> Resolve
    end
    
    Resolve --> CheckLib{{"Library Source"}}
    
    CheckLib -->|"--library-path"| UseProvided["Use provided libwasmer.a"]
    CheckLib -->|"--tarball"| ExtractTarball["Extract from tarball"]
    CheckLib -->|"Neither"| Download["Download Release<br/>use_wasmer_release"]
    
    UseProvided --> Result["CrossCompileSetup"]
    ExtractTarball --> Result
    Download --> Result
    
    Result --> Link["Linking Phase"]
    
    Link --> UseLinker{{"Linker Choice"}}
    
    UseLinker -->|"--use-system-linker"| SystemLinker["System Linker<br/>cc/clang"]
    UseLinker -->|"Default"| ZigLinker["Zig CC<br/>Cross-compilation"]
    
    ZigLinker --> BuildZigCmd["Build zig cc command<br/>Target triple<br/>Library paths<br/>System libraries"]
    SystemLinker --> BuildSysCmd["Build system linker command"]
    
    BuildZigCmd --> Execute["Execute link"]
    BuildSysCmd --> Execute
```

**CrossCompileSetup Fields**:
- `target`: Target triple for compilation
- `zig_binary_path`: Optional path to zig executable
- `library`: Path to `libwasmer.a` or `wasmer.lib` for target platform

**Zig Linker Advantages**:
- Single toolchain for all targets
- No need for platform-specific cross-compilation toolchains
- Handles libc linking automatically

**System Libraries** (linked by default):

| Platform | Libraries |
|----------|-----------|
| Windows | `userenv`, `Ws2_32`, `advapi32`, `bcrypt` |
| Unix | `dl`, `m`, `pthread` |

**Sources**: [lib/cli/src/commands/create_exe.rs:134-159](), [lib/cli/src/commands/create_exe.rs:30-32]()

## WebC Package Compilation

### Multi-Atom Compilation

When compiling `.webc` packages, the system handles multiple atoms (WebAssembly modules) and embedded volumes:

```mermaid
graph TB
    subgraph "WebC Package Structure"
        Package[".webc Package"]
        Package --> Atoms["Atoms<br/>(WebAssembly modules)"]
        Package --> Volumes["Volumes<br/>(Filesystem data)"]
        Package --> Metadata["Metadata<br/>(Manifest)"]
    end
    
    subgraph "Compilation Process"
        ExtractAtoms["Extract All Atoms<br/>pirita.atoms()"]
        AllowMulti{{"AllowMultiWasm"}}
        
        ExtractAtoms --> AllowMulti
        
        AllowMulti -->|"Allow"| CompileAll["Compile all atoms"]
        AllowMulti -->|"Reject(None)"| Error1["Error: specify --atom"]
        AllowMulti -->|"Reject(Some(atom))"| CompileOne["Compile specific atom"]
        
        CompileAll --> ProcessVolumes
        CompileOne --> ProcessVolumes
        
        ProcessVolumes["Process Volumes<br/>volume_file_block()"]
        ProcessVolumes --> SerializeV1["Serialize to webc v1 format"]
        SerializeV1 --> CreateVolumeObj["Create volume.o object file"]
        
        CreateVolumeObj --> CompileAtoms2["compile_atoms()<br/>For each atom"]
        CompileAtoms2 --> GenerateEntrypoint["Generate entrypoint.json"]
        
        GenerateEntrypoint --> EntrypointData["Entrypoint {<br/>  atoms: [CommandEntrypoint]<br/>  volumes: [Volume]<br/>}"]
    end
    
    subgraph "Entrypoint Structure"
        CommandEntry["CommandEntrypoint {<br/>  command: String,<br/>  atom: String,<br/>  path: PathBuf,<br/>  header: Option&lt;PathBuf&gt;,<br/>  module_info: Option&lt;ModuleInfo&gt;<br/>}"]
        
        VolumeEntry["Volume {<br/>  name: String,<br/>  obj_file: PathBuf<br/>}"]
    end
    
    EntrypointData --> CommandEntry
    EntrypointData --> VolumeEntry
```

**AllowMultiWasm Modes**:
- `Allow`: Compile all atoms in package (used by `create-exe`)
- `Reject(None)`: Require `--atom` flag if multiple atoms exist (used by `create-obj`)
- `Reject(Some(atom_name))`: Compile only specified atom

**Volume Serialization**:

The `volume_file_block()` function serializes volumes to webc v1 format:
1. Read all files from each volume
2. Serialize to webc v1 binary format
3. Parse back into `webc::v1::Volume`
4. Extract fileblock bytes
5. Emit fileblock as object file symbol

This backward-compatible approach ensures the C runtime can read volumes using the v1 format.

**Sources**: [lib/cli/src/commands/create_exe.rs:362-485](), [lib/cli/src/commands/create_exe.rs:487-557](), [lib/cli/src/commands/create_exe.rs:163-193]()

## Command Selection in Executables

### Multi-Command Executables

When a `.webc` package contains multiple commands, the runtime uses command-line flags to select the appropriate atom:

```mermaid
graph LR
    Argv["Command-line arguments"]
    
    Argv --> ParseFlags{{"Parse flags"}}
    
    ParseFlags --> CheckDashDash["Find position of '--'"]
    CheckDashDash --> CheckCommand["Look for --command or -c<br/>before '--'"]
    
    CheckCommand --> FoundCommand{{"Command found?"}}
    
    FoundCommand -->|"Yes"| SetAtom["selected_atom = <command_name>"]
    FoundCommand -->|"No"| DefaultAtom["selected_atom = 'main'"]
    
    SetAtom --> Instantiate["Instantiate selected module<br/>INSTANTIATE_MODULES section"]
    DefaultAtom --> Instantiate
    
    Instantiate --> LoadModule["Load module for selected_atom<br/>wasmer_object_module_new_&lt;ATOM&gt;()"]
    
    LoadModule --> Initialize["Initialize WASI environment<br/>Pass remaining args to guest"]
```

**Argument Handling**:
- Arguments before `--command`/`-c`: Processed by wrapper
- Arguments after `--`: Passed to guest program
- `--dir`, `--mapdir`: Processed by wrapper for filesystem mapping

**Example Usage**:
```bash
# Execute specific command
./multicommand.exe --command wasm-validate input.wasm

# Short form
./multicommand.exe -c wasm2wat input.wasm

# With separator
./multicommand.exe --command wasm-strip -- -o output.wasm input.wasm
```

**Sources**: [lib/cli/src/commands/wasmer_create_exe_main.c:108-143](), [tests/integration/cli/tests/create_exe.rs:315-384](), [tests/integration/cli/tests/create_exe.rs:459-510]()

## Linking Process

### link_exe_from_dir Function

The final linking phase combines all object files into a native executable:

**Linking Strategy**:

| Platform | Linker | Compilation Flags |
|----------|--------|-------------------|
| Unix | `cc` or `zig cc` | `-Wall`, `-O2`, `-c` for compilation; `-ldl`, `-lm`, `-pthread` for linking |
| Windows | `clang++` (for `static_assert` support) or `zig cc` | `-Wall`, `-O2`, `-c` for compilation; `-luserenv`, `-lWs2_32`, `-ladvapi32`, `-lbcrypt` for linking |

**Link Inputs**:
1. Compiled C wrapper object file (`wasmer_create_exe_main.o`)
2. WebAssembly atom object files (one per atom)
3. Volume object file (if package contains volumes)
4. Static `libwasmer-headless.a` library
5. Additional user-specified libraries (`--libraries` flag)

**Debug Mode**: When `--debug-dir` is specified, all intermediate files and commands are preserved for inspection.

**Sources**: [lib/cli/src/commands/create_exe.rs:859-918](), [lib/cli/src/commands/create_exe.rs:30-32]()

## Usage Examples

### Creating a Native Executable

Basic compilation:
```bash
wasmer create-exe input.wasm -o output.exe
```

Cross-compile for different target:
```bash
wasmer create-exe input.wasm -o output --target x86_64-linux-gnu
```

### Creating Object Files

Generate object file:
```bash
wasmer create-obj module.wasm -o module.o
```

With custom prefix:
```bash
wasmer create-obj module.wasm -o module.o --prefix mymodule
```

### Using Precompiled Objects

Compile object file separately:
```bash
wasmer create-obj qjs.wasm -o qjs.o --prefix abc123
```

Use precompiled object in create-exe:
```bash
wasmer create-exe qjs.wasm -o qjs.exe --precompiled-atom qjs:abc123:./qjs.o
```

This caching approach speeds up repeated builds by reusing compilation results.

**Sources**: [tests/integration/cli/tests/create_exe.rs:282-313](), [tests/integration/cli/tests/create_exe.rs:611-690]()

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/backend-api/schema.graphql](lib/backend-api/schema.graphql)
- [lib/backend-api/src/query.rs](lib/backend-api/src/query.rs)
- [lib/backend-api/src/types.rs](lib/backend-api/src/types.rs)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/commands/app/create.rs](lib/cli/src/commands/app/create.rs)
- [lib/cli/src/commands/app/deploy.rs](lib/cli/src/commands/app/deploy.rs)
- [lib/cli/src/commands/app/info.rs](lib/cli/src/commands/app/info.rs)
- [lib/cli/src/commands/app/logs.rs](lib/cli/src/commands/app/logs.rs)
- [lib/cli/src/commands/app/purge_cache.rs](lib/cli/src/commands/app/purge_cache.rs)
- [lib/cli/src/commands/app/version/activate.rs](lib/cli/src/commands/app/version/activate.rs)
- [lib/cli/src/commands/container/unpack.rs](lib/cli/src/commands/container/unpack.rs)
- [lib/cli/src/commands/package/build.rs](lib/cli/src/commands/package/build.rs)
- [lib/cli/src/commands/package/common/macros.rs](lib/cli/src/commands/package/common/macros.rs)
- [lib/cli/src/commands/package/common/mod.rs](lib/cli/src/commands/package/common/mod.rs)
- [lib/cli/src/commands/package/common/wait.rs](lib/cli/src/commands/package/common/wait.rs)
- [lib/cli/src/commands/package/mod.rs](lib/cli/src/commands/package/mod.rs)
- [lib/cli/src/commands/package/publish.rs](lib/cli/src/commands/package/publish.rs)
- [lib/cli/src/commands/package/push.rs](lib/cli/src/commands/package/push.rs)
- [lib/cli/src/commands/package/tag.rs](lib/cli/src/commands/package/tag.rs)
- [lib/cli/src/commands/package/unpack.rs](lib/cli/src/commands/package/unpack.rs)
- [lib/cli/src/commands/ssh.rs](lib/cli/src/commands/ssh.rs)
- [lib/cli/src/edge_config.rs](lib/cli/src/edge_config.rs)
- [lib/cli/src/utils/mod.rs](lib/cli/src/utils/mod.rs)
- [lib/cli/src/utils/package_wizard/mod.rs](lib/cli/src/utils/package_wizard/mod.rs)
- [lib/cli/src/utils/prompts.rs](lib/cli/src/utils/prompts.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



Package management in Wasmer enables publishing, distributing, and consuming WebAssembly packages through the Wasmer Package Registry (WAPM). The system handles WEBC container uploads, version tagging, dependency resolution, and package downloads. The CLI provides `wasmer package` subcommands for these operations, backed by a GraphQL API that manages package metadata and storage.

For information about running packages, see page 5.1. For application deployment workflows that use packages, see page 5.4.

## Package System Overview

The package management system consists of CLI commands (`PackagePublish`, `PackagePush`, `PackageTag`, `PackageDownload`), a GraphQL API client (`WasmerClient`), and registry storage for WEBC containers and metadata. Packages are identified by namespace/name@version or by SHA-256 hash.

**System Architecture**

```mermaid
flowchart TB
    subgraph CLI["CLI Commands (lib/cli/src/commands/package)"]
        PublishCmd["PackagePublish"]
        PushCmd["PackagePush"]
        TagCmd["PackageTag"]
        DownloadCmd["PackageDownload"]
    end

    subgraph API["Backend API (lib/backend-api)"]
        WasmerClient["WasmerClient"]
        PushRelease["push_package_release()"]
        TagRelease["tag_package_release()"]
        GetSignedUrl["get_signed_url_for_package_upload()"]
        GetPackage["get_package()"]
    end
    
    subgraph Registry["Wasmer Registry"]
        GraphQL["GraphQL Endpoint"]
        S3Storage["S3/R2 Storage"]
        PackageMetadata["Package Metadata DB"]
    end

    subgraph Runtime["Package Loading (lib/wasix)"]
        PackageLoader["BuiltinPackageLoader"]
        Source["Source trait implementations"]
        BinaryPackage["BinaryPackage"]
    end

    PublishCmd --> PushCmd
    PublishCmd --> TagCmd
    PushCmd --> GetSignedUrl --> S3Storage
    PushCmd --> PushRelease --> PackageMetadata
    TagCmd --> TagRelease --> PackageMetadata
    DownloadCmd --> GetPackage --> S3Storage
    
    WasmerClient --> GraphQL
    PackageLoader --> Source --> GraphQL
    Source --> BinaryPackage
```

Sources:
- [lib/cli/src/commands/package/publish.rs:19-79]()
- [lib/cli/src/commands/package/push.rs:19-56]()
- [lib/cli/src/commands/package/tag.rs:24-88]()
- [lib/backend-api/src/query.rs:816-892]()

## Package Identification

Packages are identified using types from the `wasmer-config` crate and resolved through the registry API. Identification supports named packages (with optional versions) and content-addressed hashes.

**Package Identification Types**

```mermaid
classDiagram
    class PackageIdent {
        <<enum>>
        Named(NamedPackageIdent)
        Hash(PackageHash)
    }
    
    class NamedPackageIdent {
        +String full_name
        +Option~String~ registry
        +VersionReq version_req
        +as_named_tag() NamedPackageId
    }
    
    class PackageHash {
        +String hash_str
        +from_bytes([u8])
        +to_string() String
    }
    
    class PackageSource {
        <<enum>>
        Ident(PackageIdent)
        Url(Url)
        Path(String)
    }
    
    class Manifest {
        +Option~Package~ package
        +Vec~Module~ modules
        +HashMap~String,Command~ commands
    }
    
    PackageIdent *-- NamedPackageIdent
    PackageIdent *-- PackageHash
    PackageSource o-- PackageIdent
    Manifest --> PackageSource
```

The CLI uses these types when parsing user input and communicating with the registry. For example, `PackagePublish` parses the manifest to determine the package name and version [lib/cli/src/commands/package/publish.rs:82-127]().

Sources:
- [lib/cli/src/commands/package/publish.rs:82-127]()
- [lib/cli/src/commands/package/push.rs:59-105]()
- [Cargo.toml:88]() (wasmer-config dependency)

## Package Publishing Workflow

Publishing a package involves building a WEBC container, uploading it to registry storage, and tagging it with metadata. The `PackagePublish` command coordinates this flow by calling `PackagePush` and `PackageTag`.

**Publish Command Flow**

```mermaid
sequenceDiagram
    participant User
    participant PublishCmd as PackagePublish
    participant PushCmd as PackagePush
    participant TagCmd as PackageTag
    participant WasmerClient
    participant Registry as "Registry GraphQL"
    participant Storage as "S3/R2 Storage"
    
    User->>PublishCmd: wasmer package publish
    PublishCmd->>PublishCmd: load_package_manifest()
    PublishCmd->>PushCmd: push()
    
    PushCmd->>PushCmd: PackageBuild::execute()
    PushCmd->>WasmerClient: get_signed_url_for_package_upload()
    WasmerClient->>Registry: GetSignedUrlForPackageUpload query
    Registry-->>WasmerClient: signed_url
    WasmerClient-->>PushCmd: signed_url
    
    PushCmd->>Storage: HTTP PUT (upload WEBC)
    Storage-->>PushCmd: 200 OK
    
    PushCmd->>WasmerClient: push_package_release()
    WasmerClient->>Registry: PushPackageRelease mutation
    Registry-->>WasmerClient: package_webc {id, hash}
    WasmerClient-->>PushCmd: package_hash, package_release_id
    PushCmd-->>PublishCmd: (namespace, package_hash)
    
    PublishCmd->>TagCmd: tag()
    TagCmd->>WasmerClient: tag_package_release()
    WasmerClient->>Registry: TagPackageRelease mutation
    Registry-->>WasmerClient: package_version {id, version}
    WasmerClient-->>TagCmd: package_ident
    TagCmd-->>PublishCmd: package_ident
    
    PublishCmd-->>User: Success message with package ID
```

Sources:
- [lib/cli/src/commands/package/publish.rs:82-127]()
- [lib/cli/src/commands/package/push.rs:107-244]()
- [lib/cli/src/commands/package/tag.rs:151-249]()
- [lib/backend-api/src/query.rs:816-892]()

## Package Upload Mechanism

Package upload uses a two-phase approach: first obtaining a signed URL from the registry, then performing a direct HTTP PUT to cloud storage (S3 or Cloudflare R2).

**Upload Process Details**

```mermaid
flowchart TD
    Start["PackagePush::push()"] --> BuildPkg["PackageBuild::execute()"]
    BuildPkg --> GetNS["get_namespace()"]
    GetNS --> GetName["get_name()"]
    GetName --> SignedUrl["get_signed_url_for_package_upload()"]
    
    SignedUrl --> HTTPClient["reqwest::Client::put()"]
    HTTPClient --> StreamUpload["Stream WEBC bytes with progress bar"]
    StreamUpload --> Verify["Verify HTTP 200 response"]
    
    Verify --> PushRelease["push_package_release()"]
    PushRelease --> Return["Return (namespace, package_hash)"]
    
    subgraph "GraphQL Mutations"
        SignedUrl
        PushRelease
    end
    
    subgraph "HTTP Upload"
        HTTPClient
        StreamUpload
        Verify
    end
```

The `upload()` function in [lib/cli/src/commands/package/common/mod.rs:38-136]() handles the HTTP upload with progress tracking using `indicatif::ProgressBar`. The signed URL approach avoids sending package data through the GraphQL API, improving performance for large packages.

Sources:
- [lib/cli/src/commands/package/common/mod.rs:38-136]()
- [lib/cli/src/commands/package/push.rs:107-244]()
- [lib/backend-api/src/query.rs:816-855]()

## Package Downloading and Caching

The `PackageDownload` command retrieves packages from the registry and stores them locally. This is used for offline access or inspection.

**Download Command Structure**

```mermaid
flowchart TB
    Start["PackageDownload::execute()"] --> ParsePkg["Parse package identifier"]
    ParsePkg --> GetVer["get_package_version(client, name, version)"]
    
    GetVer --> QueryRegistry["GraphQL: GetPackageVersion"]
    QueryRegistry --> CheckDist["Check distribution.pirita_download_url"]
    
    CheckDist -->|URL exists| Download["HTTP GET download"]
    CheckDist -->|No URL| Error["Error: Package not found"]
    
    Download --> ValidateHash["Validate SHA-256 hash"]
    ValidateHash --> WriteFile["Write to output path"]
    WriteFile --> Success["Display success message"]
```

The download operation uses the `PackageVersionWithPackage` GraphQL fragment which includes both v2 and v3 distribution URLs [lib/backend-api/src/types.rs:198-213](). The command validates the downloaded content against the expected hash before saving.

Sources:
- [lib/cli/src/commands/package/download.rs]() (implied from mod.rs)
- [lib/backend-api/src/query.rs:450-500]()
- [lib/backend-api/src/types.rs:198-213]()

## Package Tagging

Tagging associates version metadata with an uploaded package. The `PackageTag` command can tag packages by their hash, allowing version semantics to be applied after upload.

**Tagging Operation**

```mermaid
flowchart LR
    TagCmd["PackageTag"] --> GetRelease["get_package_release(hash)"]
    GetRelease --> ParseID["Parse package_id"]
    ParseID --> ExtractMeta["Extract manifest metadata"]
    ExtractMeta --> CallAPI["tag_package_release()"]
    
    CallAPI --> Mutation["GraphQL: TagPackageRelease"]
    Mutation --> UpdateManifest["update_manifest_name() / update_manifest_version()"]
    UpdateManifest --> Wait["wait_package()?"]
    Wait --> Success["Return PackageIdent"]
```

The tagging process uses `TagPackageReleaseVariables` [lib/backend-api/src/types.rs:478-491]() which includes fields for name, version, description, homepage, license, readme, and repository. After tagging, the command can optionally wait for the package to be processed and become available [lib/cli/src/commands/package/common/wait.rs:1-106]().

Sources:
- [lib/cli/src/commands/package/tag.rs:151-249]()
- [lib/backend-api/src/query.rs:857-892]()
- [lib/backend-api/src/types.rs:478-505]()
- [lib/cli/src/commands/package/common/wait.rs:1-106]()

## Registry GraphQL API

The `wasmer-backend-api` crate provides typed GraphQL queries and mutations for registry interaction. The `WasmerClient` struct manages authentication and executes operations.

**Key GraphQL Operations**

| Operation | Type | Purpose | Variables |
|-----------|------|---------|-----------|
| `GetSignedUrlForPackageUpload` | Query | Obtain S3/R2 signed URL for upload | `timeout_secs`, `hash`, `method` |
| `PushPackageRelease` | Mutation | Register uploaded package | `name`, `namespace`, `private`, `signed_url` |
| `TagPackageRelease` | Mutation | Tag package with version/metadata | `package_release_id`, `name`, `version`, `manifest`, etc. |
| `GetPackageVersion` | Query | Retrieve package version info | `name`, `version` |
| `GetPackageRelease` | Query | Get package by hash | `hash` |

The API uses the `cynic` library for type-safe GraphQL code generation. All types are defined in [lib/backend-api/src/types.rs:1-8000+]() with the schema in [lib/backend-api/schema.graphql:1-8000+]().

**WasmerClient Structure**

```mermaid
classDiagram
    class WasmerClient {
        +graphql_endpoint: Url
        +registry_endpoint: Url
        +auth_token: Option~String~
        +run_graphql() Result
        +run_graphql_strict() Result
    }
    
    class GetSignedUrlForPackageUpload {
        +variables: GetSignedUrlForPackageUploadVars
        +build() Operation
    }
    
    class PushPackageRelease {
        +variables: PushPackageReleaseVariables
        +build() Operation
    }
    
    class TagPackageRelease {
        +variables: TagPackageReleaseVariables
        +build() Operation
    }
    
    WasmerClient --> GetSignedUrlForPackageUpload
    WasmerClient --> PushPackageRelease
    WasmerClient --> TagPackageRelease
```

Sources:
- [lib/backend-api/src/query.rs:816-892]()
- [lib/backend-api/src/types.rs:456-505]()
- [lib/backend-api/schema.graphql:1-500]()

## Wait Conditions

After publishing a package, the CLI can wait for various post-processing operations to complete. The `PublishWait` enum defines different conditions.

**Wait Conditions**

| Wait Mode | Description | Checks |
|-----------|-------------|--------|
| `None` | Return immediately | No waiting |
| `Container` | Wait for WEBC container | `PackageVersionState::container_ready` |
| `NativeExecutables` | Wait for native builds | `PackageVersionState::native_exes_ready` |
| `Bindings` | Wait for language bindings | `PackageVersionState::bindings_ready` |
| `All` | Wait for all processing | All of the above |

The waiting implementation polls the registry periodically to check package state [lib/cli/src/commands/package/common/wait.rs:22-106](). This is useful when deploying applications immediately after publishing, ensuring the package is fully processed.

**Wait State Machine**

```mermaid
stateDiagram-v2
    [*] --> Published: push_package_release()
    Published --> ContainerReady: Registry processes WEBC
    ContainerReady --> NativeExesReady: Native compilation
    NativeExesReady --> BindingsReady: Generate bindings
    BindingsReady --> [*]: All processing complete
    
    note right of Published
        PublishWait::None returns here
    end note
    
    note right of ContainerReady
        PublishWait::Container returns here
    end note
```

Sources:
- [lib/cli/src/commands/package/common/wait.rs:5-106]()
- [lib/cli/src/commands/package/publish.rs:55-86]()

## CLI Command Reference

### wasmer package publish

Builds, uploads, and tags a package in one operation. Equivalent to running `push` then `tag`.

**Command Structure:**
```bash
wasmer package publish [OPTIONS] [PATH]
```

**Key Options:**

| Flag | Type | Description |
|------|------|-------------|
| `--namespace` | String | Override package namespace |
| `--name` | String | Override package name |
| `--version` | Version | Override package version |
| `--bump` | Flag | Auto-increment patch version |
| `--wait` | Enum | Wait condition: none/container/native-executables/bindings/all |
| `--timeout` | Duration | Timeout for registry operations (default: 5m) |
| `--dry-run` | Flag | Simulate without uploading |
| `--non-interactive` | Flag | Disable user prompts |
| `--quiet` | Flag | Suppress output |

Implementation: `PackagePublish::run_async()` [lib/cli/src/commands/package/publish.rs:130-161]()

### wasmer package push

Uploads a package WEBC container without tagging it with version information. Returns a package hash that can be used for later tagging.

**Command Structure:**
```bash
wasmer package push [OPTIONS] [PATH]
```

Implementation: `PackagePush::push()` [lib/cli/src/commands/package/push.rs:107-244]()

### wasmer package tag

Tags an existing uploaded package (identified by hash) with version and metadata. This creates a `PackageVersion` record in the registry.

**Command Structure:**
```bash
wasmer package tag [OPTIONS] <hash> [package_ident]
```

Implementation: `PackageTag::do_tag()` [lib/cli/src/commands/package/tag.rs:151-249]()

### wasmer package download

Downloads a package from the registry to a local file.

**Command Structure:**
```bash
wasmer package download [OPTIONS] <package>
```

Sources:
- [lib/cli/src/commands/package/publish.rs:19-79]()
- [lib/cli/src/commands/package/push.rs:19-56]()
- [lib/cli/src/commands/package/tag.rs:24-88]()
- [lib/cli/src/commands/package/mod.rs:1-23]()

## Package Manifest (wasmer.toml)

The `wasmer.toml` manifest defines package metadata, commands, modules, and dependencies. The `load_package_manifest()` utility function reads this file [lib/cli/src/utils/mod.rs:73-109]().

**Manifest Structure:**

```toml
[package]
name = "namespace/package-name"
version = "1.0.0"
description = "Package description"
license = "MIT"
readme = "README.md"

[[module]]
name = "main"
source = "target/wasm32-wasmer-wasi/release/main.wasm"
abi = "wasi"

[[command]]
name = "main"
module = "main"
runner = "wasi@latest"

[dependencies]
"wasmer/python" = "^3.12.0"
```

The manifest is parsed into a `Manifest` struct which contains `package`, `modules`, `commands`, `dependencies`, and other fields. During publishing, these fields are extracted and sent to the registry as part of the `TagPackageRelease` mutation [lib/cli/src/commands/package/tag.rs:161-188]().

Sources:
- [lib/cli/src/utils/mod.rs:73-109]()
- [lib/cli/src/commands/package/publish.rs:82-127]()
- [Cargo.toml:88]() (wasmer-config dependency)

## Integration with the Runtime

When a package is loaded, it's transformed into a `BinaryPackage` object that contains:

- WebAssembly module commands
- A virtual filesystem with package contents
- Associated metadata

The runtime uses this to execute the WebAssembly modules with proper access to their dependencies and resources.

```mermaid
flowchart TB
    subgraph "Package Loading"
        Source["Source (Registry/FS/Web)"]
        Resolver["Dependency Resolver"]
        PackageLoader["Package Loader"]
    end
    
    subgraph "Runtime Objects"
        BinaryPackage["BinaryPackage"]
        Commands["BinaryPackageCommand"]
        WEBC_FS["WEBC Filesystem"]
        Runtime["WASIX Runtime"]
    end
    
    Source --> Resolver
    Resolver --> PackageLoader
    PackageLoader --> BinaryPackage
    BinaryPackage --> Commands & WEBC_FS
    Commands & WEBC_FS --> Runtime
```

Sources:
- [lib/wasix/src/bin_factory/binary_package.rs:77-257](lib/wasix/src/bin_factory/binary_package.rs:77-257)
- [lib/wasix/src/runtime/package_loader/load_package_tree.rs:56-106](lib/wasix/src/runtime/package_loader/load_package_tree.rs:56-106)

## Conclusion

The Wasmer package management system provides a complete solution for distributing WebAssembly modules. It includes CLI commands for publishing and consuming packages, a registry for storing and distributing packages, and runtime components for resolving dependencies and loading packages. This system makes it easy to share and reuse WebAssembly modules across different applications and environments.

---

# Page: App Deployment (Wasmer Edge)

# App Deployment (Wasmer Edge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/backend-api/schema.graphql](lib/backend-api/schema.graphql)
- [lib/backend-api/src/query.rs](lib/backend-api/src/query.rs)
- [lib/backend-api/src/types.rs](lib/backend-api/src/types.rs)
- [lib/cli/src/commands/app/create.rs](lib/cli/src/commands/app/create.rs)
- [lib/cli/src/commands/app/deploy.rs](lib/cli/src/commands/app/deploy.rs)
- [lib/cli/src/commands/app/info.rs](lib/cli/src/commands/app/info.rs)
- [lib/cli/src/commands/app/logs.rs](lib/cli/src/commands/app/logs.rs)
- [lib/cli/src/commands/app/purge_cache.rs](lib/cli/src/commands/app/purge_cache.rs)
- [lib/cli/src/commands/app/version/activate.rs](lib/cli/src/commands/app/version/activate.rs)
- [lib/cli/src/commands/container/unpack.rs](lib/cli/src/commands/container/unpack.rs)
- [lib/cli/src/commands/package/build.rs](lib/cli/src/commands/package/build.rs)
- [lib/cli/src/commands/package/common/macros.rs](lib/cli/src/commands/package/common/macros.rs)
- [lib/cli/src/commands/package/common/mod.rs](lib/cli/src/commands/package/common/mod.rs)
- [lib/cli/src/commands/package/common/wait.rs](lib/cli/src/commands/package/common/wait.rs)
- [lib/cli/src/commands/package/mod.rs](lib/cli/src/commands/package/mod.rs)
- [lib/cli/src/commands/package/publish.rs](lib/cli/src/commands/package/publish.rs)
- [lib/cli/src/commands/package/push.rs](lib/cli/src/commands/package/push.rs)
- [lib/cli/src/commands/package/tag.rs](lib/cli/src/commands/package/tag.rs)
- [lib/cli/src/commands/package/unpack.rs](lib/cli/src/commands/package/unpack.rs)
- [lib/cli/src/commands/ssh.rs](lib/cli/src/commands/ssh.rs)
- [lib/cli/src/edge_config.rs](lib/cli/src/edge_config.rs)
- [lib/cli/src/utils/mod.rs](lib/cli/src/utils/mod.rs)
- [lib/cli/src/utils/package_wizard/mod.rs](lib/cli/src/utils/package_wizard/mod.rs)
- [lib/cli/src/utils/prompts.rs](lib/cli/src/utils/prompts.rs)

</details>



This document covers the deployment of applications to Wasmer Edge, the cloud hosting platform for WebAssembly applications. It explains the deployment workflows, app configuration format, command-line interface, and the integration between local package building, the WAPM registry, and the Edge backend.

For information about creating new apps from templates or packages, see [App Creation](#5.4.1). For package publishing without app deployment, see [Package Management](#5.3).

## Overview

Wasmer Edge app deployment enables running WebAssembly applications in a globally distributed cloud environment. The deployment process involves:

1. **App Configuration**: Defining app metadata, package references, domains, environment variables, and runtime settings in `app.yaml`
2. **Package Resolution**: Either building a package locally and publishing it, or using an existing registry package
3. **Deployment**: Creating a new app version on Wasmer Edge by uploading configuration and package references
4. **Activation**: Optionally making the new version the active (production) version

The system supports two primary deployment modes: **local builds** where packages are compiled and published from the local machine, and **remote builds** where source code is uploaded and built on Edge infrastructure.

Sources: [lib/cli/src/commands/app/deploy.rs:1-1002]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "User Environment"
        CLI["wasmer app deploy"]
        AppYAML["app.yaml<br/>AppConfigV1"]
        WasmerToml["wasmer.toml<br/>Package Manifest"]
        SourceCode["Source Code<br/>(for remote builds)"]
    end
    
    subgraph "Local Build Path"
        PackageBuild["PackageBuild::execute()"]
        PackagePublish["PackagePublish::publish()"]
        PackagePush["PackagePush::push()"]
        PackageTag["PackageTag::tag()"]
    end
    
    subgraph "Remote Build Path"
        RemoteBuild["deploy_app_remote()"]
        RemoteEvent["DeployRemoteEvent stream"]
    end
    
    subgraph "WAPM Registry"
        S3Upload["S3 Package Storage"]
        PushRelease["push_package_release()"]
        TagRelease["tag_package_release()"]
        PackageWebc["PackageWebc"]
    end
    
    subgraph "Wasmer Edge Backend"
        DeployAppMutation["deploy_app GraphQL mutation"]
        DeployAppVersion["DeployAppVersion"]
        AppVersionReady["app version ready polling"]
        DeployApp["DeployApp entity"]
    end
    
    CLI --> AppYAML
    
    CLI -->|"--build-remote"| RemoteBuild
    CLI -->|"local build"| PackageBuild
    
    RemoteBuild --> SourceCode
    RemoteBuild --> RemoteEvent
    RemoteEvent --> DeployAppVersion
    
    PackageBuild --> PackagePublish
    PackagePublish --> PackagePush
    PackagePublish --> PackageTag
    
    PackagePush --> S3Upload
    PackagePush --> PushRelease
    PackageTag --> TagRelease
    
    PushRelease --> PackageWebc
    TagRelease --> PackageWebc
    
    AppYAML --> DeployAppMutation
    PackageWebc --> DeployAppMutation
    
    DeployAppMutation --> DeployAppVersion
    DeployAppVersion --> AppVersionReady
    AppVersionReady --> DeployApp
    
    WasmerToml -.->|"local build"| PackageBuild
    SourceCode -.->|"remote build"| RemoteBuild
```

**Diagram: App Deployment Architecture**

This diagram shows the two deployment paths and their interactions with the registry and Edge backend. The local build path compiles packages locally before deployment, while the remote build path uploads source code for server-side compilation.

Sources: [lib/cli/src/commands/app/deploy.rs:39-142](), [lib/cli/src/commands/app/deploy.rs:278-348](), [lib/sdk/src/app/deploy_remote_build.rs]()

## Deployment Workflows

### Local Build Deployment

The local build workflow is the default deployment mode. It builds the package locally, publishes it to the registry, then deploys the app referencing the published package.

```mermaid
sequenceDiagram
    participant User
    participant CmdAppDeploy
    participant PackagePublish
    participant WasmerClient
    participant Registry
    participant EdgeBackend
    
    User->>CmdAppDeploy: wasmer app deploy
    CmdAppDeploy->>CmdAppDeploy: resolve_app_paths()
    CmdAppDeploy->>CmdAppDeploy: load app.yaml
    
    alt package.source is Path
        CmdAppDeploy->>PackagePublish: publish(manifest_path)
        PackagePublish->>PackagePublish: PackageBuild::execute()
        PackagePublish->>Registry: upload package (S3)
        PackagePublish->>Registry: push_package_release()
        PackagePublish->>Registry: tag_package_release()
        Registry-->>PackagePublish: PackageIdent
        PackagePublish-->>CmdAppDeploy: published_package_id
    end
    
    CmdAppDeploy->>EdgeBackend: deploy_app(app_config)
    EdgeBackend-->>CmdAppDeploy: DeployAppVersion
    
    CmdAppDeploy->>CmdAppDeploy: update app.yaml (app_id)
    
    opt --no-wait not set
        CmdAppDeploy->>EdgeBackend: wait_app(poll status)
        EdgeBackend-->>CmdAppDeploy: app reachable
    end
    
    CmdAppDeploy-->>User: deployment complete
```

**Diagram: Local Build Deployment Sequence**

The sequence shows how local builds first publish packages to the registry before deploying to Edge. The app configuration is updated with the app_id after successful deployment.

Sources: [lib/cli/src/commands/app/deploy.rs:562-1002](), [lib/cli/src/commands/package/publish.rs:82-127]()

### Remote Build Deployment

Remote builds upload source code to Wasmer Edge, where the package is built and deployed server-side. This is enabled with the `--build-remote` flag.

```mermaid
sequenceDiagram
    participant User
    participant CmdAppDeploy
    participant DeployRemote
    participant WasmerClient
    participant EdgeBackend
    
    User->>CmdAppDeploy: wasmer app deploy --build-remote
    CmdAppDeploy->>CmdAppDeploy: handle_remote_build()
    CmdAppDeploy->>CmdAppDeploy: prepare_remote_build_from_file()
    
    CmdAppDeploy->>CmdAppDeploy: validate package.source is Path
    
    CmdAppDeploy->>DeployRemote: deploy_app_remote(app_config, base_dir)
    
    DeployRemote->>EdgeBackend: upload source files
    EdgeBackend->>EdgeBackend: build package
    EdgeBackend->>EdgeBackend: create app version
    EdgeBackend-->>DeployRemote: DeployRemoteEvent stream
    
    loop Event Stream
        DeployRemote->>User: progress updates
    end
    
    DeployRemote-->>CmdAppDeploy: DeployAppVersion
    
    CmdAppDeploy->>CmdAppDeploy: update app.yaml
    
    opt waiting enabled
        CmdAppDeploy->>EdgeBackend: wait_app()
    end
    
    CmdAppDeploy-->>User: deployment complete
```

**Diagram: Remote Build Deployment Sequence**

Remote builds stream progress events during the build and deployment process. The package source must be a local path (`.`) for remote builds.

Sources: [lib/cli/src/commands/app/deploy.rs:278-348](), [lib/cli/src/commands/app/deploy.rs:350-447](), [lib/sdk/src/app/deploy_remote_build.rs]()

## App Configuration

Apps are configured using an `app.yaml` file that follows the `AppConfigV1` schema. This file defines the app's package reference, runtime environment, scaling parameters, and other deployment settings.

### AppConfigV1 Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `String` | Yes* | App name (must not contain dots or spaces) |
| `app_id` | `String` | No | Unique app identifier (set by backend) |
| `owner` | `String` | Yes* | Owner namespace or username |
| `package` | `PackageSource` | Yes | Package reference (path, ident, or hash) |
| `domains` | `Vec<String>` | No | Custom domains for the app |
| `env` | `IndexMap` | No | Environment variables |
| `cli_args` | `Vec<String>` | No | Command-line arguments |
| `capabilities` | `Capabilities` | No | WASI capabilities configuration |
| `scheduled_tasks` | `Vec<Task>` | No | Cron-like scheduled jobs |
| `volumes` | `Vec<Volume>` | No | Persistent volume mounts |
| `health_checks` | `HealthCheck` | No | Health check configuration |
| `scaling` | `Scaling` | No | Auto-scaling parameters |
| `locality` | `Locality` | No | Geographic deployment constraints |
| `debug` | `bool` | No | Enable debug mode |

\* Can be omitted if running interactively and will be prompted

### Package Source Types

The `package` field supports three formats:

```yaml
# Local path (relative to app.yaml)
package: .

# Named package from registry
package: namespace/package@version

# Package hash
package: sha256:abcdef...
```

For remote builds, the package **must** be a local path reference.

Sources: [lib/config/src/app/mod.rs](), [lib/cli/src/commands/app/deploy.rs:488-506](), [lib/cli/src/commands/app/create.rs:56-76]()

### Minimal App Configuration

```yaml
name: my-app
owner: my-namespace
package: .
```

This minimal configuration is sufficient for deployment. The `CmdAppDeploy` command will prompt for missing required fields in interactive mode or fail in non-interactive mode.

Sources: [lib/cli/src/commands/app/create.rs:56-76](), [lib/cli/src/commands/app/deploy.rs:597-598]()

## Command-Line Interface

### CmdAppDeploy Structure

The `CmdAppDeploy` struct defines all command-line flags for the deploy command:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--dir` | `PathBuf` | Current dir | Directory containing `app.yaml` |
| `--path` | `PathBuf` | - | Direct path to app config file |
| `--no-validate` | `bool` | `false` | Skip local schema validation |
| `--non-interactive` | `bool` | Auto-detect | Disable user prompts |
| `--publish-package` | `bool` | `false` | Auto-publish local package |
| `--no-wait` | `bool` | `false` | Don't wait for deployment |
| `--no-default` | `bool` | `false` | Don't make version active |
| `--no-persist-id` | `bool` | `false` | Don't save app_id to config |
| `--owner` | `String` | - | Override owner namespace |
| `--name` | `String` | - | Override app name |
| `--bump` | `bool` | `false` | Auto-bump package version |
| `--quiet` | `bool` | `false` | Suppress output messages |
| `--build-remote` | `bool` | `false` | Use remote build pipeline |
| `--template` | `String` | - | Template for new app creation |
| `--package` | `String` | - | Package for new app creation |
| `--use-local-manifest` | `bool` | `false` | Use local wasmer.toml |

Sources: [lib/cli/src/commands/app/deploy.rs:39-142]()

### Usage Examples

```bash
# Deploy with defaults (interactive prompts if needed)
wasmer app deploy

# Deploy from specific directory
wasmer app deploy --dir ./my-app

# Deploy with remote build
wasmer app deploy --build-remote

# Deploy without making it the active version (for testing)
wasmer app deploy --no-default

# Deploy non-interactively with explicit owner
wasmer app deploy --owner my-namespace --name my-app --non-interactive

# Deploy and wait for package processing
wasmer app deploy --publish-package --bump
```

## Deployment Process Details

### Path Resolution

The deployment command resolves the app configuration path using `resolve_app_paths()`:

```mermaid
graph TD
    Start["resolve_app_paths()"]
    
    CheckDir{"--dir specified?"}
    CheckPath{"--path specified?"}
    UseCurrent["use current_dir()"]
    
    IsFile{"path is file?"}
    IsDir{"path is directory?"}
    
    UseAsConfig["config_path = path"]
    GetParent["config_path = path<br/>dir = path.parent()"]
    JoinCanonical["config_path = dir/app.yaml"]
    
    Error["bail: no such file/directory"]
    Return["return (config_path, dir)"]
    
    Start --> CheckDir
    CheckDir -->|Yes| IsFile
    CheckDir -->|No| CheckPath
    CheckPath -->|Yes| IsFile
    CheckPath -->|No| UseCurrent
    UseCurrent --> IsDir
    
    IsFile -->|Yes| GetParent
    IsFile -->|No| IsDir
    
    IsDir -->|Yes| JoinCanonical
    IsDir -->|No| Error
    
    GetParent --> Return
    JoinCanonical --> Return
    UseAsConfig --> Return
```

**Diagram: App Configuration Path Resolution**

Sources: [lib/cli/src/commands/app/deploy.rs:254-276]()

### Owner and Name Resolution

The deployment process resolves the owner and app name through multiple fallback mechanisms:

1. **Command-line flags**: `--owner` and `--name` take highest precedence
2. **Existing app.yaml**: Values from `owner` and `name` fields
3. **Existing app_id**: Fetch from backend if `app_id` is present
4. **Interactive prompts**: Ask user if in interactive mode
5. **Error**: Fail if non-interactive and no value available

```mermaid
graph TD
    GetOwner["get_owner()"]
    
    FlagSet{"--owner flag?"}
    YamlSet{"app.yaml owner?"}
    AppIdSet{"app_id exists?"}
    Interactive{"interactive mode?"}
    
    ReturnFlag["return flag value"]
    ReturnYaml["return yaml value"]
    FetchApp["get_app_by_id()"]
    ReturnAppOwner["return app.owner"]
    PromptUser["prompt_for_namespace()"]
    ReturnPrompt["return user input"]
    Bail["bail: No owner specified"]
    
    GetOwner --> FlagSet
    FlagSet -->|Yes| ReturnFlag
    FlagSet -->|No| YamlSet
    YamlSet -->|Yes| ReturnYaml
    YamlSet -->|No| AppIdSet
    AppIdSet -->|Yes| FetchApp
    AppIdSet -->|No| Interactive
    FetchApp --> ReturnAppOwner
    Interactive -->|Yes| PromptUser
    Interactive -->|No| Bail
    PromptUser --> ReturnPrompt
```

**Diagram: Owner Resolution Flow**

Name resolution follows a similar pattern but includes validation to ensure the name contains no dots or spaces.

Sources: [lib/cli/src/commands/app/deploy.rs:189-227](), [lib/cli/src/commands/app/deploy.rs:632-714]()

### Package Publishing Integration

When deploying an app with a local package source (`package: .`), the deployment command automatically publishes the package:

```mermaid
graph TB
    CheckPackage{"package source?"}
    
    PathSource["PackageSource::Path"]
    IdentSource["PackageSource::Ident"]
    HashSource["PackageSource::Hash"]
    
    ResolvePath["resolve absolute path"]
    CheckManifest{"wasmer.toml exists?"}
    
    PublishPkg["self.publish(path)"]
    PackageBuild["PackageBuild::execute()"]
    PackagePush["PackagePush::push()"]
    PackageTag["PackageTag::tag()"]
    
    UpdateConfig["app_cfg.package = published_id"]
    DeployWithIdent["deploy with package ident"]
    DeployDirect["deploy with existing reference"]
    
    CheckPackage -->|Path| PathSource
    CheckPackage -->|Ident| IdentSource
    CheckPackage -->|Hash| HashSource
    
    PathSource --> ResolvePath
    ResolvePath --> CheckManifest
    CheckManifest -->|Yes| PublishPkg
    CheckManifest -->|No| RemoteBuildPrompt["prompt for remote build"]
    
    PublishPkg --> PackageBuild
    PackageBuild --> PackagePush
    PackagePush --> PackageTag
    PackageTag --> UpdateConfig
    UpdateConfig --> DeployWithIdent
    
    IdentSource --> DeployDirect
    HashSource --> DeployDirect
```

**Diagram: Package Publishing During Deployment**

If the package is a local path but no `wasmer.toml` exists, the CLI prompts the user to use remote builds instead (when in interactive mode).

Sources: [lib/cli/src/commands/app/deploy.rs:771-796](), [lib/cli/src/commands/app/deploy.rs:737-768](), [lib/cli/src/commands/package/publish.rs:82-127]()

### Deployment API Call

The actual deployment to Edge uses the `deploy_app()` function with `DeployAppOpts`:

```rust
pub struct DeployAppOpts {
    pub app: &AppConfigV1,
    pub original_config: Option<serde_yaml::Value>,
    pub allow_create: bool,
    pub make_default: bool,
    pub owner: Option<String>,
    pub wait: WaitMode,
}
```

| Field | Description |
|-------|-------------|
| `app` | App configuration to deploy |
| `original_config` | Original YAML for field preservation |
| `allow_create` | Create app if it doesn't exist |
| `make_default` | Make this version the active one |
| `owner` | Owner namespace override |
| `wait` | Wait mode (Deployed, Reachable, or None) |

The `deploy_app()` function makes a GraphQL mutation to create or update an app version on the Edge backend.

Sources: [lib/cli/src/commands/app/deploy.rs:789-796](), [lib/cli/src/commands/app/deploy.rs:964](), [lib/sdk/src/app/deploy.rs]()

### Wait Modes

After deployment, the CLI can wait for the app to reach different states:

| WaitMode | Description |
|----------|-------------|
| `WaitMode::None` | Return immediately after deployment |
| `WaitMode::Deployed` | Wait until deployment is recorded |
| `WaitMode::Reachable` | Wait until app responds to health checks |

The wait functionality polls the Edge backend and streams app logs during the waiting period.

Sources: [lib/cli/src/commands/app/deploy.rs:727-731](), [lib/sdk/src/app/deploy.rs]()

## Post-Deployment Updates

After successful deployment, the CLI updates the local `app.yaml` with information from the backend:

1. **App ID Persistence**: The `app_id` field is added/updated (unless `--no-persist-id`)
2. **YAML Merging**: Uses `merge_yaml_values()` to preserve unknown fields
3. **File Writing**: Writes updated configuration back to disk

```mermaid
graph LR
    Deploy["deploy_app()"]
    Response["DeployAppVersion"]
    
    CreateConfig["app_config_from_api()"]
    NewConfig["new AppConfigV1"]
    
    CheckPersist{"--no-persist-id?"}
    ClearId["new_config.app_id = None"]
    KeepId["keep app_id"]
    
    CheckChanged{"config changed?"}
    Merge["merge_yaml_values()"]
    Serialize["serde_yaml::to_string()"]
    Write["fs::write(path)"]
    Skip["skip write"]
    
    Deploy --> Response
    Response --> CreateConfig
    CreateConfig --> NewConfig
    NewConfig --> CheckPersist
    CheckPersist -->|Yes| ClearId
    CheckPersist -->|No| KeepId
    ClearId --> CheckChanged
    KeepId --> CheckChanged
    CheckChanged -->|Yes| Merge
    CheckChanged -->|No| Skip
    Merge --> Serialize
    Serialize --> Write
```

**Diagram: Post-Deployment Configuration Update**

The merge preserves fields from the original YAML that aren't part of the `AppConfigV1` schema, allowing for forward compatibility.

Sources: [lib/cli/src/commands/app/deploy.rs:966-986](), [lib/cli/src/utils/mod.rs:111-131]()

## Integration with Package Registry

### Package Hash and Signing

When publishing packages during deployment, the system:

1. Builds the package using `PackageBuild::execute()`
2. Computes SHA256 hash of the serialized package
3. Uploads package bytes to S3 storage
4. Creates a `PackageWebc` record in the registry
5. Tags the release with version and metadata

The package hash ensures immutable package references and enables content-addressed storage.

Sources: [lib/cli/src/commands/package/build.rs:49-95](), [lib/cli/src/commands/package/push.rs:112-166](), [lib/cli/src/commands/package/common/mod.rs:37-139]()

### Registry GraphQL Mutations

The package publishing flow uses these GraphQL mutations:

| Mutation | Purpose |
|----------|---------|
| `get_signed_url_for_package_upload` | Get S3 upload URL |
| `push_package_release` | Register package in registry |
| `tag_package_release` | Assign version tag to package |

Sources: [lib/backend-api/src/types.rs:457-505](), [lib/backend-api/src/query.rs:859-874]()

### Wait for Package Processing

After tagging, the CLI can wait for the package to be fully processed by subscribing to the `package_version_ready` subscription:

```rust
pub enum PublishWait {
    None,
    Container,           // Wait for webc
    NativeExecutables,   // Wait for native binaries
    Bindings,           // Wait for language bindings
    All,                // Wait for everything
}
```

This ensures the package is available before deployment proceeds.

Sources: [lib/cli/src/commands/package/common/wait.rs:1-124](), [lib/backend-api/src/subscription.rs]()

## Error Handling and Edge Cases

### Missing Configuration

If no `app.yaml` exists and the command runs non-interactively, it fails with an error. In interactive mode, it offers to create a new app using templates or packages.

Sources: [lib/cli/src/commands/app/deploy.rs:601-615]()

### Package Compatibility Checks

When deploying with a named package that matches a local manifest, the CLI detects this deprecated pattern and prompts to change `package` to `.`:

```yaml
# Deprecated: local manifest but referencing by name
package: my-namespace/my-package

# Recommended: reference local path
package: .
```

Sources: [lib/cli/src/commands/app/deploy.rs:798-882]()

### Namespace Access Validation

Before deployment, the CLI validates that the user has permission to deploy to the target namespace using the `viewer_can_deploy_to_namespace` query. If access is denied, it prompts for a different namespace.

Sources: [lib/cli/src/commands/app/deploy.rs:636-665](), [lib/backend-api/src/query.rs:33-44]()

### Remote Build Validation

Remote builds require the package source to be a local path. Attempting remote builds with registry package references fails with an error:

```rust
match &app_config.package {
    PackageSource::Path(_) => {}
    other => {
        bail!("remote deployments require the app's package to reference a local path (found `{other}`)")
    }
}
```

Sources: [lib/cli/src/commands/app/deploy.rs:430-437]()

## Related Commands

The app deployment workflow integrates with several other CLI commands:

- **wasmer app create**: Creates new app configurations from templates [lib/cli/src/commands/app/create.rs:78-155]()
- **wasmer package publish**: Standalone package publishing [lib/cli/src/commands/package/publish.rs:18-162]()
- **wasmer app logs**: View deployment and runtime logs [lib/cli/src/commands/app/logs.rs:1-242]()
- **wasmer app info**: View deployed app information [lib/cli/src/commands/app/info.rs:1-42]()

Sources: [lib/cli/src/commands/app/deploy.rs:228-252](), [lib/cli/src/commands/app/deploy.rs:152-187]()

---

# Page: APIs and Language Bindings

# APIs and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)
- [tests/wasi-wast/wasi/tests/poll_oneoff.rs](tests/wasi-wast/wasi/tests/poll_oneoff.rs)

</details>



This page provides an overview of Wasmer's API architecture and language bindings, which enable developers to embed WebAssembly runtime capabilities in various programming languages. For information about using the Wasmer CLI directly, see [Wasmer CLI](#5).

## Overview

Wasmer provides robust APIs that allow WebAssembly modules to be loaded, compiled, instantiated, and executed from within host applications written in different programming languages. This capability is provided through a layered API architecture:

1. **Core Rust API** - The native implementation of Wasmer
2. **C API** - A C interface that wraps the Rust implementation
3. **Language Bindings** - SDKs for multiple programming languages built on top of the C API

```mermaid
graph TD
    subgraph "Wasmer API Architecture"
        RustAPI["Rust API\n(Core Implementation)"]
        CAPI["C API\n(FFI Wrapper)"]
        
        RustAPI --> CAPI
        
        subgraph "Language Bindings"
            PyBinding["Python SDK"]
            JSBinding["JavaScript SDK"]
            GoBinding["Go SDK"]
            PHPBinding["PHP SDK"]
            RubyBinding["Ruby SDK"]
            CSharpBinding["C# SDK"]
            JavaBinding["Java SDK"]
            OtherBindings["Other SDKs\n(D, Zig, OCaml, etc.)"]
        end
        
        CAPI --> PyBinding
        CAPI --> JSBinding
        CAPI --> GoBinding
        CAPI --> PHPBinding
        CAPI --> RubyBinding
        CAPI --> CSharpBinding
        CAPI --> JavaBinding
        CAPI --> OtherBindings
    end
    
    subgraph "Host Applications"
        RustApp["Rust Applications"]
        CApp["C/C++ Applications"]
        PyApp["Python Applications"]
        JSApp["JavaScript Applications"]
        OtherApps["Other Applications"]
    end
    
    RustAPI --> RustApp
    CAPI --> CApp
    PyBinding --> PyApp
    JSBinding --> JSApp
    OtherBindings --> OtherApps
```

Sources: [README.md:119-147](), [lib/api/src/lib.rs:28-100]()

## Core API Components

The Wasmer API is built around several key components that represent WebAssembly concepts:

```mermaid
graph TD
    subgraph "Core API Components"
        Module["Module\n(Compiled WebAssembly code)"]
        Store["Store\n(Runtime state container)"]
        Instance["Instance\n(Runtime module instance)"]
        Imports["Imports\n(External dependencies)"]
        
        subgraph "Externs"
            Func["Functions\n(Executable code)"]
            Mem["Memories\n(Linear memory)"]
            Global["Globals\n(Global variables)"]
            Table["Tables\n(Function references)"]
        end
        
        Module --> |"instantiate()"| Instance
        Store --> Instance
        Imports --> Instance
        Instance --> |"exports.get_*()"| Func
        Instance --> |"exports.get_*()"| Mem
        Instance --> |"exports.get_*()"| Global
        Instance --> |"exports.get_*()"| Table
    end
```

Sources: [lib/api/src/lib.rs:129-223]()

### Key Components

- **Store**: Contains all WebAssembly objects and manages the runtime state
- **Module**: Represents a compiled WebAssembly module ready for instantiation
- **Instance**: An instantiated module with its own state and exported items
- **Externs**: Items that can be imported or exported between the host and WebAssembly:
  - Functions: Executable code that can be called
  - Memories: Linear memory regions that can be read and written
  - Globals: Global variables that can be get or set
  - Tables: Arrays of function references

### Values and Types

Wasmer defines a set of primitive types that correspond to WebAssembly value types:

| WebAssembly Type | Rust API Type | Description |
|------------------|---------------|-------------|
| i32              | i32           | 32-bit integer |
| i64              | i64           | 64-bit integer |
| f32              | f32           | 32-bit float |
| f64              | f64           | 64-bit float |
| funcref          | -             | Function reference |
| externref        | -             | External reference |
| v128             | -             | 128-bit vector (SIMD) |

Sources: [lib/types/src/value.rs:1-101]()

## Rust API

The Rust API is the native implementation of Wasmer and provides the most direct access to Wasmer's capabilities.

### Basic Usage

Here's the basic flow for using the Rust API:

```mermaid
sequenceDiagram
    participant App as Rust Application
    participant Wasmer as Wasmer API
    participant WASM as WebAssembly Module

    App->>Wasmer: Create Store
    App->>Wasmer: Compile Module from bytes/WAT
    App->>Wasmer: Create ImportObject
    App->>Wasmer: Instantiate Module with ImportObject
    App->>Wasmer: Get exported function
    App->>Wasmer: Call function with parameters
    Wasmer->>WASM: Execute function
    WASM->>Wasmer: Return result
    Wasmer->>App: Return Value to application
```

### Example

The Rust API allows for a straightforward way to compile and run WebAssembly modules:

```rust
use wasmer::{Store, Module, Instance, Value, imports};

// Create a store
let mut store = Store::default();

// Compile the module
let module = Module::new(&store, wasm_bytes)?;

// Create import object 
let import_object = imports! {};

// Instantiate the module
let instance = Instance::new(&mut store, &module, &import_object)?;

// Get an exported function and call it
let add_one = instance.exports.get_function("add_one")?;
let result = add_one.call(&mut store, &[Value::I32(42)])?;
assert_eq!(result[0], Value::I32(43));
```

Sources: [lib/api/src/lib.rs:40-64]()

## C API

The C API provides a standardized interface to Wasmer that can be used from C and C++ applications and serves as the foundation for other language bindings.

### Design

The C API follows the WebAssembly C API standard, making it compatible with other WebAssembly runtimes that implement the same standard.

```mermaid
graph TD
    subgraph "C API Structure"
        WasmEngine["wasm_engine_t\n(Compilation engine)"]
        WasmStore["wasm_store_t\n(Runtime store)"]
        WasmModule["wasm_module_t\n(Compiled module)"]
        WasmInstance["wasm_instance_t\n(Module instance)"]
        
        subgraph "Extern Types"
            WasmFunc["wasm_func_t\n(Function)"]
            WasmMemory["wasm_memory_t\n(Memory)"]
            WasmGlobal["wasm_global_t\n(Global)"]
            WasmTable["wasm_table_t\n(Table)"]
        end
        
        WasmEngine --> WasmStore
        WasmStore --> WasmModule
        WasmModule --> WasmInstance
        WasmInstance --> WasmFunc
        WasmInstance --> WasmMemory
        WasmInstance --> WasmGlobal
        WasmInstance --> WasmTable
    end
```

Sources: [README.md:154-157]()

## Language Bindings

Wasmer provides official bindings for numerous programming languages, allowing developers to embed WebAssembly execution capabilities in a wide variety of applications.

### Available Language Bindings

| Language | Package | Documentation |
|----------|---------|---------------|
| Rust | `wasmer` crate | [Rust docs](https://docs.rs/wasmer/) |
| C/C++ | `wasmer.h` header | [C API docs](https://docs.rs/wasmer-c-api/) |
| Python | `wasmer` PyPI package | [Python docs](https://wasmerio.github.io/wasmer-python/) |
| JavaScript | `@wasmerio` NPM packages | [JS docs](https://docs.wasmer.io/integrations/js/reference-api) |
| Go | `wasmer` Go package | [Go docs](https://pkg.go.dev/github.com/wasmerio/wasmer-go/wasmer) |
| PHP | `wasm` PECL package | [PHP docs](https://wasmerio.github.io/wasmer-php/) |
| Ruby | `wasmer` Ruby Gem | [Ruby docs](https://www.rubydoc.info/gems/wasmer/) |
| C# | `WasmerSharp` NuGet package | [C# docs](https://migueldeicaza.github.io/WasmerSharp/) |
| Java | `wasmer-jni` package | [Java docs](https://github.com/wasmerio/wasmer-java/) |
| D | `wasmer` Dub package | [D docs](https://chances.github.io/wasmer-d) |
| Zig | `wasmer` Zig package | [Zig docs](https://wasmer-zig-api.crappy.systems/) |

Sources: [README.md:126-147](), [README.md:154-222]()

### Common Binding Pattern

Despite implementation differences, language bindings follow a common pattern:

```mermaid
sequenceDiagram
    participant Host as Host Language
    participant Binding as Language Binding
    participant CAPI as C API
    participant Wasmer as Wasmer Runtime
    participant WASM as WebAssembly Module

    Host->>Binding: Call binding API function
    Binding->>CAPI: Transform parameters & call C API
    CAPI->>Wasmer: Invoke Wasmer runtime
    Wasmer->>WASM: Execute WebAssembly code
    WASM->>Wasmer: Return result
    Wasmer->>CAPI: Pass result back
    CAPI->>Binding: Transform result to host types
    Binding->>Host: Return result to host language
```

Sources: [README.md:119-147]()

## Example Usage in Different Languages

### Python

```python
from wasmer import Store, Module, Instance

# Create a store
store = Store()

# Compile the module
module = Module(store, wasm_bytes)

# Instantiate the module
instance = Instance(module)

# Call an exported function
result = instance.exports.add_one(42)
assert result == 43
```

### JavaScript

```javascript
import { WASI } from "@wasmer/wasi";
import { WasmFs } from "@wasmer/wasmfs";

// Create a virtual filesystem
const wasmFs = new WasmFs();

// Create a WASI instance
const wasi = new WASI({
  args: ["command", "arg1", "arg2"],
  env: { "KEY": "value" },
  fs: wasmFs
});

// Fetch and instantiate the WebAssembly module
const module = await WebAssembly.compileStreaming(fetch("module.wasm"));
const instance = await wasi.instantiate(module);

// Run the WebAssembly module
await wasi.start(instance);
```

### Go

```go
package main

import (
    "github.com/wasmerio/wasmer-go/wasmer"
)

func main() {
    // Create a store
    engine := wasmer.NewEngine()
    store := wasmer.NewStore(engine)

    // Compile the module
    module, _ := wasmer.NewModule(store, wasmBytes)

    // Instantiate the module
    instance, _ := wasmer.NewInstance(module, wasmer.NewImportObject())

    // Get the exported function
    addOne, _ := instance.Exports.GetFunction("add_one")

    // Call the function
    result, _ := addOne(42)
    // result == 43
}
```

Sources: [README.md:126-147]()

## Feature Support Across Bindings

While all bindings provide access to core Wasmer functionality, feature support may vary:

| Feature | Rust | C/C++ | Python | JavaScript | Go | PHP | Others |
|---------|------|-------|--------|------------|-----|-----|--------|
| Module compilation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Module instantiation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Function calls | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Memory access | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Table operations | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Multiple compilers | ✓ | ✓ | ✓ | Limited | ✓ | Limited | Varies |
| WASI support | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Varies |
| Headless mode | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | Varies |

Sources: [lib/api/src/lib.rs:69-113]()

## Integration Implementation Details

### Binding Architecture

```mermaid
graph TD
    subgraph "Language Binding Architecture"
        Native["Native Language API\n(Python, JS, Go, etc.)"]
        Wrapper["Language Wrapper Layer"]
        FFI["FFI Layer"]
        
        Native <--> Wrapper
        Wrapper <--> FFI
        FFI <--> CHeader["wasmer.h C API"]
        CHeader <--> WasmerCore["Wasmer Core (Rust)"]
    end
    
    subgraph "Host Program"
        App["Application Code"]
        BindingLib["Binding Library"]
        
        App <--> BindingLib
        BindingLib <--> Native
    end
```

Sources: [README.md:119-147](), [lib/api/src/lib.rs:28-64]()

### Common Binding Implementation Pattern

Most language bindings follow a similar implementation pattern:

1. **Low-level FFI layer** that directly interfaces with the Wasmer C API
2. **Wrapper layer** that converts between host language types and C API types
3. **High-level API** that provides an idiomatic interface for the host language

This layered approach allows the bindings to provide a natural experience for users of each language while sharing the same core implementation.

## Cargo Features and API Configuration

The Wasmer Rust API can be configured with various Cargo features to enable different capabilities:

| Feature | Description |
|---------|-------------|
| `sys` | Compiles Wasmer as a native executable with compilers and engines |
| `js` | Compiles Wasmer to WebAssembly for use in JavaScript environments |
| `cranelift` | Enables the Cranelift compiler backend |
| `llvm` | Enables the LLVM compiler backend for optimized performance |
| `singlepass` | Enables the Singlepass compiler for fast compilation |
| `wasi` | Enables WASI support |
| `wat` | Enables parsing of WebAssembly text format |

Sources: [lib/api/src/lib.rs:258-356](), [lib/cli-compiler/README.md:8-14]()

## Using Wasmer in JavaScript Environments

When the `js` feature is enabled, the Wasmer API can be compiled to WebAssembly itself, allowing it to run in JavaScript environments:

```mermaid
graph TD
    subgraph "JavaScript Environment"
        JSApp["JavaScript Application"]
        WasmerJS["Wasmer-JS\n(WebAssembly Module)"]
        WasmModule["User WebAssembly Module"]
        
        JSApp --> WasmerJS
        WasmerJS --> WasmModule
        WasmModule --> WasmerJS
        WasmerJS --> JSApp
    end
```

This allows developers to create Rust applications that use Wasmer to execute WebAssembly, and then compile those Rust applications to WebAssembly using tools like wasm-pack and wasm-bindgen.

Sources: [lib/api/src/lib.rs:357-392]()

## Conclusion

Wasmer's APIs and language bindings provide a powerful and flexible way to embed WebAssembly execution capabilities in a wide range of applications and programming languages. The layered architecture, with the Rust API as the foundation, the C API as the bridge, and language-specific bindings as the user interface, ensures that developers can work with WebAssembly in a way that feels natural in their preferred programming language.

For more details on specific languages, refer to the language-specific documentation linked in the [Language Bindings](#language-bindings) section.

---

# Page: Rust API

# Rust API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/api/src/lib.rs](lib/api/src/lib.rs)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/compiler/src/engine/mod.rs](lib/compiler/src/engine/mod.rs)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/types/src/value.rs](lib/types/src/value.rs)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)
- [lib/vm/src/store.rs](lib/vm/src/store.rs)

</details>



The Wasmer Rust API provides a high-level interface for embedding the Wasmer WebAssembly runtime into Rust applications. This page documents how to use the Rust API to compile, instantiate, and interact with WebAssembly modules using Wasmer's powerful features.

For information about the C API for embedding Wasmer in C/C++ applications, see [C API](#6.2). For language bindings in Python, PHP, Go, and other languages, see [Other Language Bindings](#6.3).

## Key Components

The Wasmer Rust API consists of several primary components that work together:

### Store

The `Store` serves as the central repository for all WebAssembly objects in Wasmer. It manages functions, memories, tables, globals, and instances. All Wasmer operations require a reference to a store.

### Engine

The `Engine` is responsible for compiling WebAssembly modules. Wasmer supports multiple compiler backends:

- **Cranelift**: Balanced compilation/execution speed, good for development
- **LLVM**: Slower compilation but highly optimized execution, ideal for production
- **Singlepass**: Fast compilation time, suitable for environments where compilation speed is critical

### Module

A `Module` represents a compiled WebAssembly module. It contains information about the module's imports and exports and can be instantiated to create a runnable instance.

### Instance

An `Instance` is a running instance of a WebAssembly module. It provides access to the module's exports and allows calling exported functions.

### Imports and Exports

Imports are external values that a WebAssembly module requires from its host environment. Exports are values that a WebAssembly module makes available to its host environment.

## API Architecture

```mermaid
graph TD
    subgraph "Host Application"
        Store["Store"]
        Engine["Engine"]
    end
    
    subgraph "WebAssembly"
        Module["Module"]
        Instance["Instance"]
        Externs["Externs (Functions, Memories, Tables, Globals)"]
    end
    
    Store --> |"manages"| Externs
    Engine --> |"compiles"| Module
    Module --> |"Instance::new()"| Instance
    Instance --> |"exports"| Externs
    
    ImportObject["Import Object"] --> |"provides to"| Instance
    CompilerBackend["Compiler Backend\n(Cranelift/LLVM/Singlepass)"] --> Engine
```

Sources: [lib/api/src/lib.rs:27-126](), [lib/compiler/src/engine/inner.rs:38-140]()

## WebAssembly Primitives

The Wasmer API exposes the following WebAssembly primitives:

```mermaid
graph TD
    subgraph "External Values (Externs)"
        Function["Function"]
        Memory["Memory"]
        Table["Table"]
        Global["Global"]
        Tag["Tag"]
    end
    
    Function --> FunctionType["FunctionType"]
    Function --> HostFunction["Host Function (Rust)"]
    Function --> WasmFunction["Wasm Function"]
    
    Memory --> MemoryType["MemoryType\n(min, max, shared)"]
    Memory --> MemoryView["MemoryView"]
    
    Table --> TableType["TableType\n(min, max, element)"]
    
    Global --> GlobalType["GlobalType\n(type, mutability)"]
    
    Value["Value\n(I32, I64, F32, F64, etc)"] --> |"passed to/from"| Function
    Value --> |"stored in"| Global
```

Sources: [lib/vm/src/export.rs:1-65](), [lib/types/src/value.rs:1-141]()

## Module Lifecycle

```mermaid
flowchart LR
    WasmBinary["WebAssembly Binary"] --> |"Module::new()"| Engine["Engine"]
    Engine --> |"compiles"| Module["Module"]
    
    Module --> |"serialize()"| SerializedModule["Serialized Module"]
    SerializedModule --> |"deserialize()"| Module
    
    Module --> |"Instance::new()"| Instance["Instance"]
    ImportObject["Import Object"] --> |"provides imports"| Instance
    
    Instance --> |"exports.get_function()"| Function["Function"]
    Instance --> |"exports.get_memory()"| Memory["Memory"]
    Instance --> |"exports.get_table()"| Table["Table"]
    Instance --> |"exports.get_global()"| Global["Global"]
    
    Function --> |"call()"| Result["Result"]
```

Sources: [lib/api/src/backend/sys/entities/module.rs:100-213](), [lib/compiler/src/engine/artifact.rs:100-210]()

## Basic Usage

### Compiling and Instantiating a Module

Here's a basic example of how to use the Wasmer Rust API:

```rust
use wasmer::{Store, Module, Instance, Value, imports};

fn main() -> anyhow::Result<()> {
    let mut store = Store::default();
    let module_wat = r#"
    (module
      (type $t0 (func (param i32) (result i32)))
      (func $add_one (export "add_one") (type $t0) (param $p0 i32) (result i32)
        local.get $p0
        i32.const 1
        i32.add))
    "#;

    let module = Module::new(&store, &module_wat)?;
    // The module doesn't import anything, so we create an empty import object.
    let import_object = imports! {};
    let instance = Instance::new(&mut store, &module, &import_object)?;

    let add_one = instance.exports.get_function("add_one")?;
    let result = add_one.call(&mut store, &[Value::I32(42)])?;
    assert_eq!(result[0], Value::I32(43));

    Ok(())
}
```

Sources: [lib/api/src/lib.rs:40-64]()

### Providing Host Functions to WebAssembly

You can define functions in Rust and make them available to WebAssembly modules:

```rust
use wasmer::{imports, Function, FunctionEnv, Store};

fn main() -> anyhow::Result<()> {
    let mut store = Store::default();
    
    // Define a host function
    let print = Function::new_typed(&mut store, || {
        println!("Hello from host!");
    });
    
    // Create an import object with the host function
    let import_object = imports! {
        "env" => {
            "print" => print,
        }
    };
    
    // Now this import object can be used when instantiating a module
    // that imports the "print" function from the "env" namespace
    
    Ok(())
}
```

Sources: [lib/api/src/lib.rs:148-158]()

## Advanced Features

### Typed Functions

For better type safety, you can use typed functions when working with WebAssembly:

```rust
// Getting a typed function
let add: TypedFunction<(i32, i32), i32> = 
    instance.exports.get_typed_function(&mut store, "add")?;

// Call with native Rust types
let result = add.call(&mut store, 5, 37)?;
assert_eq!(result, 42);
```

Sources: [lib/api/src/lib.rs:165-173]()

### Serialization and Deserialization

Wasmer allows serializing compiled modules and loading them later without recompiling:

```rust
// Serialize a module
let serialized_data = module.serialize()?;

// Later, deserialize the module
let deserialized_module = unsafe { 
    Module::deserialize(&store, &serialized_data)?
};
```

Sources: [lib/api/src/backend/sys/entities/module.rs:81-111]()

### Headless Mode

Wasmer supports a headless mode without compilation capabilities, which is ideal for constrained environments:

```rust
use wasmer::{EngineBuilder, Store};

// Create a headless engine
let engine = EngineBuilder::headless().engine();
let store = Store::new(engine);

// This engine can only load pre-compiled modules
```

Sources: [lib/compiler/src/engine/inner.rs:118-139](), [lib/compiler/src/engine/builder.rs:34-43]()

### Multiple Compiler Backends

You can choose different compiler backends based on your needs:

```rust
// Using Cranelift (balanced performance)
let engine = Engine::new(CraneliftCompiler::default(), Target::default(), Features::default())?;

// Using LLVM (best performance)
let engine = Engine::new(LLVMCompiler::default(), Target::default(), Features::default())?;

// Using Singlepass (fastest compilation)
let engine = Engine::new(SinglepassCompiler::default(), Target::default(), Features::default())?;
```

Sources: [lib/compiler/src/engine/inner.rs:54-79]()

## Memory Management

In Wasmer, the `Store` owns all WebAssembly objects. The memory management model follows these principles:

1. All WebAssembly entities (functions, memories, tables, globals) are owned by a `Store`
2. Objects are referenced via handles to ensure memory safety
3. When a `Store` is dropped, all objects associated with it are also dropped

This is implemented using `StoreHandle<T>` and `InternalStoreHandle<T>` types:

```rust
pub struct StoreHandle<T> {
    id: StoreId,
    internal: InternalStoreHandle<T>,
}
```

Sources: [lib/vm/src/store.rs:140-226]()

## Best Practices

### Performance Optimization

- Use the LLVM backend for best runtime performance in production
- Use serialization to avoid recompiling modules
- Reuse stores and modules when possible to minimize overhead
- For development, Cranelift offers a good balance between compilation speed and execution performance

### Error Handling

Most Wasmer API functions return `Result` types. Common error types include:

- `CompileError`: Errors during WebAssembly compilation
- `InstantiationError`: Errors when instantiating a module
- `RuntimeError`: Errors during WebAssembly execution

Handle these appropriately in your application.

### Type Safety

Use typed interfaces when possible:

- `TypedFunction<Params, Results>` instead of `Function`
- Strong Rust types when accessing memory instead of raw pointers

## Cargo Features

The Wasmer crate provides several Cargo features to customize functionality:

- **Compiler backends**: `cranelift`, `llvm`, `singlepass`
- **Runtime options**: `wamr`, `v8`, `wasmi`
- **WebAssembly proposals**: `wat` for text format support

Select the features appropriate for your application's needs:

```toml
[dependencies]
wasmer = { version = "3.0", features = ["cranelift", "wat"] }
```

Sources: [lib/api/src/lib.rs:260-321]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/c-api/build.rs](lib/c-api/build.rs)
- [lib/c-api/src/error.rs](lib/c-api/src/error.rs)
- [lib/c-api/src/lib.rs](lib/c-api/src/lib.rs)
- [lib/c-api/src/wasm_c_api/externals/function.rs](lib/c-api/src/wasm_c_api/externals/function.rs)
- [lib/c-api/src/wasm_c_api/externals/global.rs](lib/c-api/src/wasm_c_api/externals/global.rs)
- [lib/c-api/src/wasm_c_api/externals/memory.rs](lib/c-api/src/wasm_c_api/externals/memory.rs)
- [lib/c-api/src/wasm_c_api/externals/mod.rs](lib/c-api/src/wasm_c_api/externals/mod.rs)
- [lib/c-api/src/wasm_c_api/externals/table.rs](lib/c-api/src/wasm_c_api/externals/table.rs)
- [lib/c-api/src/wasm_c_api/instance.rs](lib/c-api/src/wasm_c_api/instance.rs)
- [lib/c-api/src/wasm_c_api/macros.rs](lib/c-api/src/wasm_c_api/macros.rs)
- [lib/c-api/src/wasm_c_api/mod.rs](lib/c-api/src/wasm_c_api/mod.rs)
- [lib/c-api/src/wasm_c_api/module.rs](lib/c-api/src/wasm_c_api/module.rs)
- [lib/c-api/src/wasm_c_api/store.rs](lib/c-api/src/wasm_c_api/store.rs)
- [lib/c-api/src/wasm_c_api/trap.rs](lib/c-api/src/wasm_c_api/trap.rs)
- [lib/c-api/src/wasm_c_api/types/export.rs](lib/c-api/src/wasm_c_api/types/export.rs)
- [lib/c-api/src/wasm_c_api/types/function.rs](lib/c-api/src/wasm_c_api/types/function.rs)
- [lib/c-api/src/wasm_c_api/types/global.rs](lib/c-api/src/wasm_c_api/types/global.rs)
- [lib/c-api/src/wasm_c_api/types/import.rs](lib/c-api/src/wasm_c_api/types/import.rs)
- [lib/c-api/src/wasm_c_api/types/memory.rs](lib/c-api/src/wasm_c_api/types/memory.rs)
- [lib/c-api/src/wasm_c_api/types/mod.rs](lib/c-api/src/wasm_c_api/types/mod.rs)
- [lib/c-api/src/wasm_c_api/types/table.rs](lib/c-api/src/wasm_c_api/types/table.rs)
- [lib/c-api/src/wasm_c_api/unstable/engine.rs](lib/c-api/src/wasm_c_api/unstable/engine.rs)
- [lib/c-api/src/wasm_c_api/unstable/middlewares/metering.rs](lib/c-api/src/wasm_c_api/unstable/middlewares/metering.rs)
- [lib/c-api/src/wasm_c_api/unstable/middlewares/mod.rs](lib/c-api/src/wasm_c_api/unstable/middlewares/mod.rs)
- [lib/c-api/src/wasm_c_api/unstable/mod.rs](lib/c-api/src/wasm_c_api/unstable/mod.rs)
- [lib/c-api/src/wasm_c_api/unstable/module.rs](lib/c-api/src/wasm_c_api/unstable/module.rs)
- [lib/c-api/src/wasm_c_api/unstable/parser/operator.rs](lib/c-api/src/wasm_c_api/unstable/parser/operator.rs)
- [lib/c-api/src/wasm_c_api/unstable/target_lexicon.rs](lib/c-api/src/wasm_c_api/unstable/target_lexicon.rs)
- [lib/c-api/src/wasm_c_api/unstable/wasi.rs](lib/c-api/src/wasm_c_api/unstable/wasi.rs)
- [lib/c-api/src/wasm_c_api/value.rs](lib/c-api/src/wasm_c_api/value.rs)
- [lib/c-api/src/wasm_c_api/wasi/mod.rs](lib/c-api/src/wasm_c_api/wasi/mod.rs)
- [lib/c-api/src/wasm_c_api/wat.rs](lib/c-api/src/wasm_c_api/wat.rs)
- [lib/c-api/tests/.gitignore](lib/c-api/tests/.gitignore)
- [lib/c-api/wasmer_wasm.h](lib/c-api/wasmer_wasm.h)
- [tests/lib/wast/src/wasi_wast.rs](tests/lib/wast/src/wasi_wast.rs)

</details>



## Purpose and Scope

The C API provides C and C++ language bindings for Wasmer's WebAssembly runtime. It implements the [official WebAssembly C API standard](https://github.com/WebAssembly/wasm-c-api) (`wasm.h`) along with Wasmer-specific extensions (`wasmer.h`), enabling C/C++ applications to compile, instantiate, and execute WebAssembly modules. The C API also serves as the foundation for other language bindings (Python, Go, JavaScript) that build on top of it.

For information about the Rust API, see [6.1](#6.1). For WASI runtime implementation details, see [4.1](#4.1). For language bindings built on this C API, see [6.3](#6.3).

## Architecture Overview

The C API is implemented as a thin wrapper layer over Wasmer's Rust API, located in `lib/c-api/`. The architecture follows a three-layer model:

```mermaid
graph TB
    subgraph "C/C++ Application Layer"
        CApp["C/C++ Application Code"]
    end
    
    subgraph "C API Layer (lib/c-api)"
        WasmerH["wasmer.h<br/>(Generated Header)"]
        WasmH["wasm.h<br/>(Standard API)"]
        
        subgraph "C API Implementation"
            Engine["engine.rs<br/>wasm_engine_t"]
            Store["store.rs<br/>wasm_store_t"]
            Module["module.rs<br/>wasm_module_t"]
            Instance["instance.rs<br/>wasm_instance_t"]
            Externals["externals/<br/>wasm_func_t, wasm_memory_t"]
            WasiAPI["wasi/mod.rs<br/>wasi_config_t, wasi_env_t"]
        end
        
        BuildScript["build.rs<br/>(cbindgen)"]
    end
    
    subgraph "Rust API Layer (wasmer crate)"
        RustEngine["wasmer_api::Engine"]
        RustStore["wasmer_api::Store"]
        RustModule["wasmer_api::Module"]
        RustInstance["wasmer_api::Instance"]
        RustExtern["wasmer_api::Extern"]
        WasmerWasix["wasmer_wasix::WasiEnv"]
    end
    
    CApp --> WasmerH
    WasmerH --> WasmH
    
    Engine --> RustEngine
    Store --> RustStore
    Module --> RustModule
    Instance --> RustInstance
    Externals --> RustExtern
    WasiAPI --> WasmerWasix
    
    BuildScript -.generates.-> WasmerH
    BuildScript -.generates.-> WasmH
```

**Architecture Description**: The C API wraps Rust types in opaque C structs (e.g., `wasm_engine_t` wraps `Engine`). All C functions are marked `extern "C"` and handle the translation between C calling conventions and Rust semantics, including manual memory management, null pointer checks, and error handling.

Sources: [lib/c-api/src/wasm_c_api/mod.rs:1-369](), [lib/c-api/src/lib.rs:1-37]()

## Header Generation with cbindgen

The C API headers are automatically generated from Rust code using `cbindgen`, ensuring consistency between the implementation and the published API:

```mermaid
graph LR
    subgraph "Build Process"
        RustSource["Rust Source Files<br/>wasm_c_api/*.rs"]
        BuildRS["build.rs"]
        Cbindgen["cbindgen Tool"]
        
        subgraph "Generated Headers"
            WasmerHOut["wasmer.h<br/>(OUT_DIR)"]
            WasmerHCrate["wasmer.h<br/>(CARGO_MANIFEST_DIR)"]
        end
        
        Config["cbindgen::Config"]
    end
    
    RustSource --> BuildRS
    BuildRS --> Cbindgen
    Config --> Cbindgen
    Cbindgen --> WasmerHOut
    WasmerHOut -.copy.-> WasmerHCrate
```

**Header Generation Flow**: The `build.rs` script runs `cbindgen` during compilation, scanning Rust source files for `#[no_mangle]` extern "C" functions and type definitions. It generates headers in `OUT_DIR`, then copies them to the crate directory for distribution.

Key configuration elements in `build.rs`:

| Configuration | Purpose |
|--------------|---------|
| `PRE_HEADER` | Platform-specific macros (ARCH_X86_64, DEPRECATED) |
| Feature flags | Conditional compilation (#define WASMER_WASI_ENABLED, etc.) |
| Version macros | WASMER_VERSION, WASMER_VERSION_MAJOR, etc. |
| C++ compatibility | `cpp_compat: true` for C++ header usage |

Sources: [lib/c-api/build.rs:1-361](), [lib/c-api/build.rs:14-38](), [lib/c-api/build.rs:190-208]()

## Core API Types and Lifecycle

The C API exposes core WebAssembly constructs through opaque pointer types:

```mermaid
graph TB
    subgraph "Core Type Hierarchy"
        Config["wasm_config_t<br/>Engine configuration"]
        Engine["wasm_engine_t<br/>Compilation engine"]
        Store["wasm_store_t<br/>Runtime state"]
        Module["wasm_module_t<br/>Compiled module"]
        Instance["wasm_instance_t<br/>Instantiated module"]
        
        subgraph "Externals"
            Func["wasm_func_t<br/>Function"]
            Memory["wasm_memory_t<br/>Linear memory"]
            Global["wasm_global_t<br/>Global variable"]
            Table["wasm_table_t<br/>Table"]
        end
        
        Extern["wasm_extern_t<br/>Generic external"]
    end
    
    Config --> Engine
    Engine --> Store
    Store --> Module
    Module --> Instance
    Instance --> Extern
    Extern --> Func
    Extern --> Memory
    Extern --> Global
    Extern --> Table
```

**Type Wrapping Pattern**: Each C type wraps corresponding Rust types using the `StoreRef` pattern for shared ownership:

| C Type | Rust Type | Location |
|--------|-----------|----------|
| `wasm_engine_t` | `Engine` | [engine.rs:7-11]() |
| `wasm_store_t` | `StoreRef` (wraps `Store`) | [store.rs:23-25]() |
| `wasm_module_t` | `Module` | [module.rs:9-11]() |
| `wasm_instance_t` | `Instance` | [instance.rs:9-12]() |
| `wasm_func_t` | `wasm_extern_t` (contains `Function`) | [externals/function.rs:16-18]() |
| `wasm_memory_t` | `wasm_extern_t` (contains `Memory`) | [externals/memory.rs:8-10]() |
| `wasm_global_t` | `wasm_extern_t` (contains `Global`) | [externals/global.rs:11-13]() |

Sources: [lib/c-api/src/wasm_c_api/mod.rs:24-228](), [lib/c-api/src/wasm_c_api/store.rs:6-25](), [lib/c-api/src/wasm_c_api/module.rs:6-11]()

## Standard API Implementation

The C API implements the WebAssembly C API standard through a consistent pattern of lifecycle functions:

```mermaid
graph LR
    subgraph "Lifecycle Pattern for wasm_T_t"
        New["wasm_T_new()<br/>Constructor"]
        Delete["wasm_T_delete()<br/>Destructor"]
        Copy["wasm_T_copy()<br/>Clone"]
        
        subgraph "Operations"
            Op1["wasm_T_operation1()"]
            Op2["wasm_T_operation2()"]
        end
    end
    
    New --> Op1
    New --> Op2
    Op1 --> Delete
    Op2 --> Delete
    New --> Copy
    Copy --> Delete
```

**Common API Patterns**:

1. **Creation**: `wasm_module_new(store, bytes)` - Takes ownership of inputs, returns owned pointer
2. **Deletion**: `wasm_module_delete(module)` - Takes `Option<Box<T>>`, consumes and drops
3. **Copying**: `wasm_module_copy(module)` - Performs shallow clone via Rust's `Clone`
4. **Queries**: `wasm_module_exports(module, out)` - Populates output vector

Example module lifecycle implementation:

```c
// Creation: [module.rs:28-39]()
wasm_module_t* wasm_module_new(wasm_store_t* store, wasm_byte_vec_t* bytes);

// Deletion: [module.rs:47]()
void wasm_module_delete(wasm_module_t* module);

// Query: [module.rs:218-230]()
void wasm_module_exports(wasm_module_t* module, wasm_exporttype_vec_t* out);

// Serialization: [module.rs:478-481]()
void wasm_module_serialize(wasm_module_t* module, wasm_byte_vec_t* out);
```

Sources: [lib/c-api/src/wasm_c_api/module.rs:28-481](), [lib/c-api/src/wasm_c_api/instance.rs:38-108]()

## Vector Types and Memory Management

The C API uses a macro-based system to generate vector types for collections:

```mermaid
graph TB
    subgraph "Vector Type Generation"
        Macro["wasm_declare_vec! macro"]
        
        subgraph "Generated Functions"
            New["wasm_T_vec_new(&vec, size, ptr)"]
            Empty["wasm_T_vec_new_empty(&vec)"]
            Uninit["wasm_T_vec_new_uninitialized(&vec, size)"]
            Delete["wasm_T_vec_delete(&vec)"]
            Copy["wasm_T_vec_copy(&out, &src)"]
        end
        
        Struct["typedef struct {<br/>  size_t size;<br/>  T* data;<br/>} wasm_T_vec_t;"]
    end
    
    Macro --> New
    Macro --> Empty
    Macro --> Uninit
    Macro --> Delete
    Macro --> Copy
    Macro --> Struct
```

**Vector Structure**: All vector types (`wasm_byte_vec_t`, `wasm_val_vec_t`, etc.) share a common structure with `size` and `data` fields. The macros generate type-safe functions for each vector type.

Key vector implementation details:

| Macro | Purpose | Example Usage |
|-------|---------|---------------|
| `wasm_declare_vec!` | Value types (Copy) | `wasm_declare_vec!(byte)` → `wasm_byte_vec_t` |
| `wasm_declare_boxed_vec!` | Owned pointers | `wasm_declare_boxed_vec!(extern)` → `wasm_extern_vec_t` |

The vector implementation provides safe buffer management:

```rust
// [macros.rs:52-57]() - Safe buffer setting
pub fn set_buffer(&mut self, buffer: Vec<T>) {
    let mut vec = buffer.into_boxed_slice();
    self.size = vec.len();
    self.data = vec.as_mut_ptr();
    std::mem::forget(vec);
}
```

Sources: [lib/c-api/src/wasm_c_api/macros.rs:1-328](), [lib/c-api/src/wasm_c_api/types/mod.rs:26-44]()

## WASI Integration

The C API provides WASI support through configuration and environment types:

```mermaid
graph TB
    subgraph "WASI C API Components"
        Config["wasi_config_t<br/>WasiEnvBuilder wrapper"]
        Env["wasi_env_t<br/>WasiFunctionEnv + StoreRef"]
        
        subgraph "Configuration Functions"
            NewConfig["wasi_config_new(program_name)"]
            SetEnv["wasi_config_env(config, key, value)"]
            AddArg["wasi_config_arg(config, arg)"]
            PreopenDir["wasi_config_preopen_dir(config, dir)"]
            MapDir["wasi_config_mapdir(config, alias, dir)"]
            CaptureStdout["wasi_config_capture_stdout(config)"]
        end
        
        subgraph "Environment Functions"
            NewEnv["wasi_env_new(store, config)"]
            GetImports["wasi_get_imports(store, env, module, imports)"]
            Initialize["wasi_env_initialize_instance(env, store, instance)"]
            GetStart["wasi_get_start_function(instance)"]
            ReadStdout["wasi_env_read_stdout(env, buffer, len)"]
        end
        
        Runtime["Tokio Runtime<br/>Multi-threaded executor"]
        WasiEnvBuilder["wasmer_wasix::WasiEnvBuilder"]
        WasiFunctionEnv["wasmer_wasix::WasiFunctionEnv"]
    end
    
    NewConfig --> Config
    Config --> WasiEnvBuilder
    Config --> Runtime
    
    NewEnv --> Env
    Env --> WasiFunctionEnv
    Env --> Runtime
    
    GetImports --> Env
    Initialize --> Env
```

**WASI Configuration Structure**:

The `wasi_config_t` struct wraps a Rust `WasiEnvBuilder` along with runtime configuration:

```rust
// [wasi/mod.rs:31-37]()
pub struct wasi_config_t {
    inherit_stdout: bool,
    inherit_stderr: bool,
    inherit_stdin: bool,
    builder: WasiEnvBuilder,
    runtime: Option<tokio::runtime::Runtime>,
}
```

**WASI Environment Lifecycle**:

1. **Configuration**: Create config with `wasi_config_new()`, set environment variables, arguments, and preopened directories
2. **Environment Creation**: Convert config to `wasi_env_t` with `wasi_env_new()`
3. **Import Resolution**: Generate WASI imports with `wasi_get_imports()`
4. **Instantiation**: Link imports and initialize with `wasi_env_initialize_instance()`
5. **Execution**: Get and call the `_start` function with `wasi_get_start_function()`

WASI version detection:

```c
// [wasi/mod.rs:530-534]()
wasi_version_t wasi_get_wasi_version(wasm_module_t* module);

// Supported versions: [wasi/mod.rs:473-500]()
// - SNAPSHOT0 (wasi_unstable)
// - SNAPSHOT1 (wasi_snapshot_preview1)
// - WASIX32V1, WASIX64V1 (WASIX extensions)
```

Sources: [lib/c-api/src/wasm_c_api/wasi/mod.rs:1-766](), [lib/c-api/src/wasm_c_api/wasi/mod.rs:29-61](), [lib/c-api/src/wasm_c_api/wasi/mod.rs:338-380]()

## Error Handling

The C API uses a global error thread-local storage pattern for error reporting:

```mermaid
graph TB
    subgraph "Error Handling Flow"
        RustOp["Rust Operation<br/>Returns Result<T, E>"]
        
        CTry["c_try! macro<br/>Unwraps Result"]
        
        Success["Success Path<br/>Return value to C"]
        Failure["Failure Path<br/>update_last_error(err)"]
        
        ErrorStorage["Thread-Local Storage<br/>LAST_ERROR"]
        
        CCode["C Code"]
        ErrorLen["wasmer_last_error_length()"]
        ErrorMsg["wasmer_last_error_message(buf, len)"]
    end
    
    RustOp --> CTry
    CTry --> Success
    CTry --> Failure
    Failure --> ErrorStorage
    
    CCode --> ErrorLen
    CCode --> ErrorMsg
    ErrorLen --> ErrorStorage
    ErrorMsg --> ErrorStorage
```

**Error Handling Pattern**:

The `c_try!` macro provides automatic error conversion:

```rust
// [macros.rs:299-327]() - c_try! macro variants
c_try!(expr)                    // Returns None on error
c_try!(expr; otherwise value)   // Returns custom value on error
c_try!(expr; otherwise ())      // Returns void on error
```

Example usage in module creation:

```rust
// [module.rs:36]()
let module = c_try!(Module::from_binary(&store_mut, bytes.as_slice()));
```

**Error Retrieval from C**:

```c
// [error.rs:100-105]() - Get error message length
int wasmer_last_error_length();

// [error.rs:138-169]() - Get error message
int wasmer_last_error_message(char* buffer, int length);
```

The error is stored as a `CString` in thread-local storage and automatically cleared when retrieved, preventing use-after-free issues.

Sources: [lib/c-api/src/error.rs:1-138](), [lib/c-api/src/wasm_c_api/macros.rs:299-327]()

## Function Callbacks and Environments

The C API supports host function callbacks with optional environment data:

```mermaid
graph TB
    subgraph "Host Function Integration"
        subgraph "C Callback Types"
            Simple["wasm_func_callback_t<br/>fn(args, results) -> trap"]
            WithEnv["wasm_func_callback_with_env_t<br/>fn(env, args, results) -> trap"]
            Finalizer["wasm_env_finalizer_t<br/>fn(env)"]
        end
        
        subgraph "Creation Functions"
            NewSimple["wasm_func_new(store, type, callback)"]
            NewEnv["wasm_func_new_with_env(store, type, callback, env, finalizer)"]
        end
        
        subgraph "Rust Wrapper"
            InnerCallback["Inner Closure<br/>Converts args/results"]
            FunctionEnv["FunctionEnv<WrapperEnv>"]
            WrapperEnv["WrapperEnv<br/>{ env, finalizer }"]
        end
        
        RustFunc["wasmer_api::Function"]
    end
    
    Simple --> NewSimple
    WithEnv --> NewEnv
    Finalizer --> NewEnv
    
    NewSimple --> InnerCallback
    NewEnv --> InnerCallback
    NewEnv --> WrapperEnv
    
    InnerCallback --> FunctionEnv
    WrapperEnv --> FunctionEnv
    FunctionEnv --> RustFunc
```

**Callback Type Signatures**:

```c
// [externals/function.rs:30-33]() - Simple callback
typedef wasm_trap_t* (*wasm_func_callback_t)(
    const wasm_val_vec_t* args,
    wasm_val_vec_t* results
);

// [externals/function.rs:36-40]() - Callback with environment
typedef wasm_trap_t* (*wasm_func_callback_with_env_t)(
    void* env,
    const wasm_val_vec_t* args,
    wasm_val_vec_t* results
);

// [externals/function.rs:43]() - Environment finalizer
typedef void (*wasm_env_finalizer_t)(void* env);
```

**Environment Lifetime Management**:

The `WrapperEnv` struct ensures proper cleanup when the last reference is dropped:

```rust
// [externals/function.rs:115-136]()
impl Drop for WrapperEnv {
    fn drop(&mut self) {
        if let Ok(mut guard) = self.env_finalizer.lock()
            && Arc::strong_count(&self.env_finalizer) == 1
            && let Some(env_finalizer) = guard.take()
        {
            unsafe { (env_finalizer)(self.env.as_ptr()) };
        }
    }
}
```

Sources: [lib/c-api/src/wasm_c_api/externals/function.rs:1-251](), [lib/c-api/src/wasm_c_api/externals/function.rs:46-97](), [lib/c-api/src/wasm_c_api/externals/function.rs:100-185]()

## Value Type Conversion

The C API handles WebAssembly value type conversion between C and Rust representations:

```mermaid
graph LR
    subgraph "Value Type Mapping"
        subgraph "C Representation"
            CVal["wasm_val_t {<br/>  kind: wasm_valkind_t,<br/>  of: wasm_val_inner<br/>}"]
            
            CInner["wasm_val_inner (union) {<br/>  int32_t,<br/>  int64_t,<br/>  float32_t,<br/>  float64_t,<br/>  wasm_ref_t*<br/>}"]
        end
        
        subgraph "Rust Representation"
            RustVal["wasmer_api::Value enum {<br/>  I32(i32),<br/>  I64(i64),<br/>  F32(f32),<br/>  F64(f64)<br/>}"]
        end
        
        TryInto["TryInto trait<br/>implementation"]
    end
    
    CVal --> CInner
    CVal --> TryInto
    TryInto --> RustVal
    RustVal --> TryInto
    TryInto --> CVal
```

**Value Kind Enumeration**:

| C Constant | Value | Rust Type | C Union Field |
|------------|-------|-----------|---------------|
| `WASM_I32` | 0 | `Value::I32(i32)` | `int32_t` |
| `WASM_I64` | 1 | `Value::I64(i64)` | `int64_t` |
| `WASM_F32` | 2 | `Value::F32(f32)` | `float32_t` |
| `WASM_F64` | 3 | `Value::F64(f64)` | `float64_t` |
| `WASM_EXTERNREF` | 128 | Not supported | `wref` |
| `WASM_FUNCREF` | 129 | Not supported | `wref` |

**Conversion Implementation**:

```rust
// [value.rs:210-226]() - C to Rust conversion
impl TryFrom<&wasm_val_t> for Value {
    fn try_from(item: &wasm_val_t) -> Result<Self, Self::Error> {
        Ok(match item.kind.try_into()? {
            wasm_valkind_enum::WASM_I32 => Value::I32(unsafe { item.of.int32_t }),
            wasm_valkind_enum::WASM_I64 => Value::I64(unsafe { item.of.int64_t }),
            wasm_valkind_enum::WASM_F32 => Value::F32(unsafe { item.of.float32_t }),
            wasm_valkind_enum::WASM_F64 => Value::F64(unsafe { item.of.float64_t }),
            // ...
        })
    }
}
```

Sources: [lib/c-api/src/wasm_c_api/value.rs:1-267](), [lib/c-api/src/wasm_c_api/value.rs:69-112](), [lib/c-api/src/wasm_c_api/value.rs:202-226]()

## Unstable and Wasmer-Specific Extensions

The C API includes non-standard extensions under the `unstable` module for Wasmer-specific features:

```mermaid
graph TB
    subgraph "Unstable Extensions"
        subgraph "Engine Extensions"
            Features["wasmer_features_t<br/>Feature flags (SIMD, etc.)"]
            Target["wasmer_target_t<br/>Triple + CPU features"]
            Backend["wasmer_is_backend_available()<br/>Backend detection"]
        end
        
        subgraph "Middleware"
            Metering["wasmer_metering_t<br/>Execution metering"]
            CostFunc["wasmer_metering_cost_function_t<br/>Custom cost function"]
        end
        
        subgraph "Module Extensions"
            ModuleName["wasmer_module_name()<br/>Get module name"]
            SetName["wasmer_module_set_name()<br/>Set module name"]
        end
        
        subgraph "WASI Extensions"
            UnorderedImports["wasi_get_unordered_imports()<br/>Named imports"]
            NamedExtern["wasmer_named_extern_t<br/>Import with module/name"]
        end
    end
```

**Key Unstable Features**:

1. **Metering Middleware** ([unstable/middlewares/metering.rs:1-330]()):
   - `wasmer_metering_new(initial_limit, cost_function)` - Create metering middleware
   - `wasmer_metering_get_remaining_points(instance)` - Query remaining execution points
   - `wasmer_metering_set_remaining_points(instance, limit)` - Reset execution limit

2. **Target Configuration** ([unstable/target_lexicon.rs:1-242]()):
   - `wasmer_triple_new(name)` - Create target triple from string
   - `wasmer_triple_new_from_host()` - Get host triple
   - `wasmer_cpu_features_new()` - Create CPU feature set
   - `wasmer_target_new(triple, cpu_features)` - Combine into target

3. **Named Imports** ([unstable/wasi.rs:1-130]()):
   - `wasmer_named_extern_t` - Wrapper with module and name
   - `wasi_get_unordered_imports()` - Get imports with metadata

**Backend Detection**:

```c
// [unstable/engine.rs:58-76]()
bool wasmer_is_headless();
bool wasmer_is_backend_available(wasmer_backend_t backend);

// Backend enum values:
// - CRANELIFT, LLVM, SINGLEPASS (compilers)
// - V8, WASMI, WAMR (interpreters)
// - JSC (JavaScriptCore)
```

Sources: [lib/c-api/src/wasm_c_api/unstable/mod.rs:1-11](), [lib/c-api/src/wasm_c_api/unstable/middlewares/metering.rs:1-330](), [lib/c-api/src/wasm_c_api/unstable/target_lexicon.rs:1-242]()

## Memory Safety Considerations

The C API employs several patterns to maintain memory safety across the FFI boundary:

**Ownership Transfer Patterns**:

1. **Taking Ownership**: Functions accepting `Box<T>` consume the value
   ```rust
   // [module.rs:47]()
   pub unsafe extern "C" fn wasm_module_delete(_module: Option<Box<wasm_module_t>>)
   ```

2. **Borrowing**: Functions accepting `&T` or `&mut T` do not transfer ownership
   ```rust
   // [module.rs:218]()
   pub unsafe extern "C" fn wasm_module_exports(module: &wasm_module_t, out: &mut wasm_exporttype_vec_t)
   ```

3. **Returning Ownership**: Functions returning `Box<T>` transfer ownership to caller
   ```rust
   // [module.rs:28-39]()
   pub unsafe extern "C" fn wasm_module_new(...) -> Option<Box<wasm_module_t>>
   ```

**Null Pointer Safety**:

All C API functions use `Option<T>` to safely handle null pointers:

```rust
// Pattern used throughout C API
pub unsafe extern "C" fn wasm_func_call(
    func: Option<&mut wasm_func_t>,  // Null-safe
    args: Option<&wasm_val_vec_t>,   // Null-safe
    results: &mut wasm_val_vec_t,
) -> Option<Box<wasm_trap_t>>
```

**Store Reference Safety**:

The `StoreRef` wrapper uses `Rc<UnsafeCell<Store>>` to allow multiple C pointers to reference the same store while maintaining single-threaded access:

```rust
// [store.rs:7-19]()
pub struct StoreRef {
    inner: Rc<UnsafeCell<Store>>,
}

impl StoreRef {
    pub unsafe fn store(&self) -> BaseStoreRef<'_> { ... }
    pub unsafe fn store_mut(&mut self) -> StoreMut<'_> { ... }
}
```

This design prevents data races while allowing the flexible ownership patterns required by the C API.

Sources: [lib/c-api/src/wasm_c_api/store.rs:1-60](), [lib/c-api/src/wasm_c_api/macros.rs:299-327]()

---

# Page: Other Language Bindings

# Other Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [lib/c-api/build.rs](lib/c-api/build.rs)
- [lib/c-api/src/error.rs](lib/c-api/src/error.rs)
- [lib/c-api/src/lib.rs](lib/c-api/src/lib.rs)
- [lib/c-api/src/wasm_c_api/store.rs](lib/c-api/src/wasm_c_api/store.rs)
- [lib/c-api/src/wasm_c_api/unstable/engine.rs](lib/c-api/src/wasm_c_api/unstable/engine.rs)
- [lib/c-api/src/wasm_c_api/unstable/middlewares/metering.rs](lib/c-api/src/wasm_c_api/unstable/middlewares/metering.rs)
- [lib/c-api/src/wasm_c_api/unstable/middlewares/mod.rs](lib/c-api/src/wasm_c_api/unstable/middlewares/mod.rs)
- [lib/c-api/src/wasm_c_api/unstable/mod.rs](lib/c-api/src/wasm_c_api/unstable/mod.rs)
- [lib/c-api/src/wasm_c_api/unstable/module.rs](lib/c-api/src/wasm_c_api/unstable/module.rs)
- [lib/c-api/src/wasm_c_api/unstable/parser/operator.rs](lib/c-api/src/wasm_c_api/unstable/parser/operator.rs)
- [lib/c-api/src/wasm_c_api/unstable/target_lexicon.rs](lib/c-api/src/wasm_c_api/unstable/target_lexicon.rs)
- [lib/c-api/tests/.gitignore](lib/c-api/tests/.gitignore)
- [lib/c-api/wasmer_wasm.h](lib/c-api/wasmer_wasm.h)
- [tests/wasi-wast/wasi/tests/poll_oneoff.rs](tests/wasi-wast/wasi/tests/poll_oneoff.rs)

</details>



This page documents the various programming language integrations available for Wasmer beyond the core Rust and C APIs. These language bindings allow developers to use WebAssembly modules within applications written in different programming languages. For information about the Rust API, see [Rust API](#6.1). For information about the C API, see [C API](#6.2).

## Overview

Wasmer provides bindings for numerous programming languages, enabling developers to integrate WebAssembly functionality into their applications regardless of the language they're working in. These bindings typically use the Wasmer C API as a foundation, creating idiomatic interfaces for their respective languages.

### Binding Architecture Overview

```mermaid
flowchart TD
    subgraph "Language Applications"
        PythonApp["Python Application"]
        JSApp["JavaScript Application"]
        GoApp["Go Application"]
        PHPApp["PHP Application"]
        OtherApps["Other Language Applications"]
    end

    subgraph "Language Bindings"
        PythonBinding["Python Binding"]
        JSBinding["JavaScript Binding"]
        GoBinding["Go Binding"]
        PHPBinding["PHP Binding"]
        OtherBindings["Other Language Bindings"]
    end

    subgraph "Wasmer Core"
        CAPI["Wasmer C API"]
        RustAPI["Wasmer Rust API"]
        Runtime["Wasmer Runtime"]
    end

    PythonApp --> PythonBinding
    JSApp --> JSBinding
    GoApp --> GoBinding
    PHPApp --> PHPBinding
    OtherApps --> OtherBindings

    PythonBinding --> CAPI
    JSBinding --> CAPI
    GoBinding --> CAPI
    PHPBinding --> CAPI
    OtherBindings --> CAPI

    CAPI --> RustAPI
    RustAPI --> Runtime
```

Sources: [README.md:119-147](). [README.md:28-33]().

## Available Language Bindings

Wasmer supports a wide range of programming languages, with varying levels of maturity and feature completeness.

| Language | Package | Status | Documentation |
|----------|---------|--------|---------------|
| Python | `wasmer` PyPI package | Stable | Python docs |
| JavaScript | `@wasmerio` NPM packages | Stable | JS docs |
| Go | `wasmer` Go package | Stable | Go docs |
| PHP | `wasm` PECL package | Stable | PHP docs |
| Ruby | `wasmer` Ruby Gem | Stable | Ruby docs |
| Java | `wasmer/wasmer-jni` package | Stable | Java docs |
| C# | `WasmerSharp` NuGet package | Stable | C# docs |
| D | `wasmer` Dub package | Stable | D docs |
| Zig | `wasmer` Zig package | Stable | Zig docs |
| OCaml | `wasmer` OCaml package | Experimental | - |
| Dart | `wasm` pub package | Experimental | - |
| R | No published package | Experimental | R docs |
| PostgreSQL | No published package | Experimental | PostgreSQL docs |
| Swift | No published package | Experimental | - |
| Crystal | No published package | Experimental | Crystal docs |
| Lisp | No published package | Experimental | - |
| Julia | No published package | Experimental | - |
| V | No published package | Experimental | - |

Sources: [README.md:124-147]().

## Typical Language Binding Architecture

Most language bindings follow a common architectural pattern, although implementation details may vary based on each language's characteristics.

```mermaid
flowchart LR
    subgraph "Host Language"
        AppCode["Application Code"]
        LangAPI["Language-Specific API"]
    end

    subgraph "Binding Implementation"
        FFILayer["FFI/Foreign Interface Layer"]
        TypeMapping["Type Mapping System"]
        ErrorHandling["Error Handling"]
        MemoryManagement["Memory Management"]
    end

    subgraph "Wasmer Core"
        CAPI["Wasmer C API"]
        Module["WebAssembly Module"]
        Instance["WebAssembly Instance"]
        Memory["WebAssembly Memory"]
        Functions["Exported Functions"]
    end

    AppCode --> LangAPI
    LangAPI --> FFILayer
    FFILayer --> TypeMapping
    FFILayer --> ErrorHandling
    FFILayer --> MemoryManagement

    TypeMapping --> CAPI
    ErrorHandling --> CAPI
    MemoryManagement --> CAPI

    CAPI --> Module
    CAPI --> Instance
    CAPI --> Memory
    CAPI --> Functions
```

Sources: [README.md:119-147]().

## Major Language Bindings

### Python

The Python binding provides a Pythonic interface to Wasmer. It's available through the `wasmer` PyPI package and supports all major features of Wasmer.

Key features:
- WebAssembly module compilation and instantiation
- Function calling with automatic type conversion
- Memory access
- WASI support
- Error handling

Example usage patterns include:
- Using WebAssembly for compute-intensive tasks within Python applications
- Accessing WASI-enabled modules from Python
- Embedding Python as a scripting language in WebAssembly-based applications

Sources: [README.md:136-138]().

### JavaScript/TypeScript

The JavaScript binding allows using Wasmer in both Node.js and browser environments. It's provided through several `@wasmerio` NPM packages.

Key features:
- WebAssembly module instantiation
- Function execution
- Memory access
- Compatibility with browser and Node.js environments

This binding is particularly useful for web applications that need to leverage WebAssembly modules or for server-side JavaScript applications.

Sources: [README.md:180-183]().

### Go

The Go binding offers a Go-idiomatic interface to Wasmer. It's available through the `wasmer` Go package.

Key features:
- Strong typing for WebAssembly interactions
- Go-style error handling
- Garbage collection integration
- WASI support

This binding is well-suited for server applications written in Go that need to execute WebAssembly modules securely.

Sources: [README.md:164-167]().

### PHP

The PHP binding allows using WebAssembly modules in PHP applications. It's available as the `wasm` PECL package.

Key features:
- PHP extension that integrates natively with the runtime
- Object-oriented API for WebAssembly modules
- Support for PHP's error handling mechanisms
- Type conversion between PHP and WebAssembly

This binding is useful for PHP web applications that need to enhance performance through WebAssembly modules.

Sources: [README.md:169-173]().

### Ruby

The Ruby binding provides a Ruby-native interface to Wasmer. It's available as the `wasmer` Ruby Gem.

Key features:
- Ruby-idiomatic API
- Type conversion between Ruby and WebAssembly
- Exception handling
- Memory access

This binding allows Ruby applications to leverage WebAssembly for performance-critical operations.

Sources: [README.md:179-182]().

### Java

The Java binding uses JNI (Java Native Interface) to connect Java applications with Wasmer. It's provided through the `wasmer/wasmer-jni` package.

Key features:
- Java-native API
- JNI for efficient native code execution
- Exception handling
- Memory management

This binding is particularly useful for enterprise applications that need to integrate WebAssembly modules.

Sources: [README.md:184-187]().

## Implementation Strategy for Language Bindings

Most Wasmer language bindings follow a similar implementation pattern:

1. They provide a thin wrapper around the Wasmer C API
2. Implement type conversion between the host language and WebAssembly types
3. Handle memory management appropriately for the host language
4. Provide error handling that aligns with the host language's patterns
5. Create an idiomatic API that feels natural to developers of the host language

This approach allows for consistency across bindings while still providing language-specific experiences.

## Common Use Cases

Language bindings are particularly useful in the following scenarios:

1. **Plugin Systems**: WebAssembly modules can be used as plugins in applications of various languages
2. **Performance-Critical Operations**: Offloading compute-intensive operations to optimized WebAssembly code
3. **Cross-Language Interoperability**: Sharing code between different language ecosystems
4. **Sandboxed Execution**: Running untrusted code safely within applications
5. **Edge Computing**: Deploying the same WebAssembly modules across diverse environments

## Implementing a New Language Binding

For developers interested in creating a binding for a language not currently supported, the recommended approach is:

1. Start with the Wasmer C API as the foundation
2. Create appropriate type mappings between the target language and WebAssembly
3. Implement memory management appropriate for the language
4. Design an idiomatic API that feels natural in the target language
5. Add support for WASI if needed for your use cases

## Conclusion

Wasmer's extensive language binding support enables WebAssembly to be a truly cross-language technology. By providing idiomatic interfaces in many programming languages, Wasmer allows developers to leverage WebAssembly regardless of their preferred language.

When selecting a language binding, consider factors such as maturity, feature completeness, performance requirements, and ecosystem integration needs.

Sources: [README.md:119-222]().

---

# Page: Build System and Distribution

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cross-linux-aarch64/Dockerfile](.github/cross-linux-aarch64/Dockerfile)
- [.github/cross-linux-riscv64/Dockerfile](.github/cross-linux-riscv64/Dockerfile)
- [.github/cross-linux-riscv64/config.toml](.github/cross-linux-riscv64/config.toml)
- [.github/s3-cache-cleanup.py](.github/s3-cache-cleanup.py)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cache-bucket-cleanup.yaml](.github/workflows/cache-bucket-cleanup.yaml)
- [.github/workflows/check-public-api.yaml](.github/workflows/check-public-api.yaml)
- [.github/workflows/cloudcompiler.yaml](.github/workflows/cloudcompiler.yaml)
- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/wasmer-config.yaml](.github/workflows/wasmer-config.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



This document describes Wasmer's build infrastructure, testing framework, cross-compilation tooling, and distribution processes. It covers how the project is compiled across platforms and architectures, how different compiler backends are selected, and how release artifacts are created and distributed.

For information about the CLI commands used to compile WebAssembly modules, see [AOT Compilation (create-exe, create-obj)](#5.2). For information about the overall workspace structure, see [Workspace and Package Structure](#1.3).

## Purpose and Scope

Wasmer's build system coordinates compilation of 70+ crates across multiple platforms (Linux, macOS, Windows, FreeBSD), architectures (x86_64, ARM64, RISC-V, LoongArch64), and compiler backends (Cranelift, LLVM, Singlepass, V8, WAMR, wasmi). This page documents:

- **Makefile-based build orchestration** for local and CI builds
- **Cargo workspace configuration** and feature flag management
- **Multi-stage testing pipeline** (stages 0-7)
- **Cross-compilation infrastructure** using Docker and Zig
- **GitHub Actions workflows** for testing and releases
- **Distribution packaging** of binaries and C API artifacts

## Build Orchestration via Makefile

The primary build orchestration is handled by [Makefile:1-1400]() which implements platform detection, compiler selection, and manages the build matrix.

### Platform and Architecture Detection

```mermaid
graph TB
    Start["Makefile Entry"]
    DetectOS{"Detect OS<br/>(lines 54-73)"}
    DetectArch{"Detect Architecture<br/>(lines 75-91)"}
    
    Start --> DetectOS
    DetectOS -->|Windows| Windows["IS_WINDOWS=1<br/>IS_AMD64=1"]
    DetectOS -->|"uname -s"| UnixCheck
    
    UnixCheck -->|Darwin| Darwin["IS_DARWIN=1"]
    UnixCheck -->|Linux| Linux["IS_LINUX=1"]
    UnixCheck -->|FreeBSD| FreeBSD["IS_FREEBSD=1"]
    
    Darwin --> DetectArch
    Linux --> DetectArch
    FreeBSD --> DetectArch
    
    DetectArch -->|"x86_64/amd64"| AMD64["IS_AMD64=1"]
    DetectArch -->|"aarch64/arm64"| ARM64["IS_AARCH64=1"]
    DetectArch -->|riscv64| RISCV["IS_RISCV64=1"]
    DetectArch -->|loongarch64| LOONG["IS_LOONGARCH64=1"]
    
    Windows --> CompilerMatrix
    AMD64 --> CompilerMatrix
    ARM64 --> CompilerMatrix
    RISCV --> CompilerMatrix
    LOONG --> CompilerMatrix
    
    CompilerMatrix["Select Available Compilers<br/>(lines 114-264)"]
```

**Sources:** [Makefile:42-95]()

The Makefile starts by detecting the host platform and architecture to determine which compilers and engines are available:

| Variable | Set When | Purpose |
|----------|----------|---------|
| `IS_DARWIN` | macOS detected | Enable macOS-specific build options |
| `IS_LINUX` | Linux detected | Enable Linux-specific features |
| `IS_WINDOWS` | Windows detected | Use Windows build tools |
| `IS_FREEBSD` | FreeBSD detected | Enable BSD-specific features |
| `IS_AMD64` | x86_64/amd64 arch | All compilers available |
| `IS_AARCH64` | ARM64 arch | Cranelift, LLVM, Singlepass (no Windows) |
| `IS_RISCV64` | RISC-V 64 arch | Cranelift, LLVM only |
| `IS_LOONGARCH64` | LoongArch64 arch | LLVM only |

**Sources:** [Makefile:42-95]()

### Compiler Selection Matrix

```mermaid
graph LR
    subgraph "Compiler Availability Detection"
        CraneliftCheck["Cranelift Check<br/>(lines 132-144)"]
        LLVMCheck["LLVM Check<br/>(lines 151-172)"]
        SinglepassCheck["Singlepass Check<br/>(lines 194-213)"]
        V8Check["V8 Check<br/>(lines 220-230)"]
        WAMRCheck["WAMR Check<br/>(lines 236-247)"]
        WasmiCheck["wasmi Check<br/>(lines 253-264)"]
    end
    
    CraneliftCheck -->|Available| CompilersVar["compilers variable"]
    LLVMCheck -->|"llvm-config found"| CompilersVar
    SinglepassCheck -->|"AMD64 or ARM64"| CompilersVar
    V8Check -->|"ENABLE_V8=1"| BuildCompilersVar["build_compilers variable"]
    WAMRCheck -->|"ENABLE_WAMR=1"| BuildCompilersVar
    WasmiCheck -->|"ENABLE_WASMI=1"| BuildCompilersVar
    
    CompilersVar --> EnginesPairs["compilers_engines<br/>(lines 284-328)"]
    BuildCompilersVar --> EnginesPairs
    
    EnginesPairs --> Features["compiler_features<br/>(line 342)"]
    EnginesPairs --> CAPIFeatures["capi_compiler_features<br/>(line 349)"]
```

**Sources:** [Makefile:104-355]()

The build system automatically detects available compilers:

- **Cranelift** [Makefile:132-144](): Available on all platforms except LoongArch64
- **LLVM** [Makefile:151-172](): Requires `llvm-config` or `llvm-config-21`; sets `LLVM_SYS_211_PREFIX`
- **Singlepass** [Makefile:194-213](): AMD64 and ARM64 only (not Windows ARM64)
- **V8, WAMR, wasmi** [Makefile:220-264](): Optional interpreters, enabled via environment variables

Compiler features are combined into comma-separated lists for Cargo:

```makefile
compiler_features := --features cranelift,singlepass,llvm,wasmer-artifact-create,...
```

**Sources:** [Makefile:337-349]()

### Build Targets

```mermaid
graph TB
    subgraph "Primary Build Targets"
        BuildWasmer["build-wasmer<br/>(line 452)"]
        BuildCAPI["build-capi<br/>(line 563)"]
        BuildCAPIHeadless["build-capi-headless<br/>(line 609)"]
        BuildWasmerHeadless["build-wasmer-headless-minimal<br/>(line 489)"]
    end
    
    subgraph "Compiler-Specific C API Targets"
        BuildSinglepass["build-capi-singlepass<br/>(line 567)"]
        BuildCranelift["build-capi-cranelift<br/>(line 575)"]
        BuildLLVM["build-capi-llvm<br/>(line 583)"]
        BuildV8["build-capi-v8<br/>(line 591)"]
    end
    
    BuildWasmer -->|"cargo build<br/>lib/cli"| WasmerBinary["wasmer CLI binary<br/>target/release/wasmer"]
    BuildCAPI -->|"cargo build<br/>lib/c-api"| CAPILib["libwasmer.so/dylib/dll"]
    BuildCAPIHeadless -->|"CARGO_TARGET_DIR=target/headless"| HeadlessLib["Headless C API<br/>Pre-compiled only"]
    BuildWasmerHeadless -->|"Optimized for size"| MinimalBinary["wasmer-headless<br/>Stripped binary"]
    
    BuildSinglepass --> CAPILib
    BuildCranelift --> CAPILib
    BuildLLVM --> CAPILib
    BuildV8 --> CAPILib
```

**Sources:** [Makefile:436-616]()

Key build targets:

| Target | Command | Output | Features |
|--------|---------|--------|----------|
| `build-wasmer` | `cargo build --manifest-path lib/cli/Cargo.toml` | `wasmer` CLI | All enabled compilers |
| `build-capi` | `cargo build --manifest-path lib/c-api/Cargo.toml` | `libwasmer.{so,dylib,dll}` | C API with compilers |
| `build-capi-headless` | Uses `CARGO_TARGET_DIR=target/headless` | Headless C API | Pre-compiled artifacts only |
| `build-wasmer-headless-minimal` | Optimized profile | Minimal `wasmer-headless` | Size-optimized, stripped |

**Sources:** [Makefile:452-616]()

### Multi-Stage Testing Pipeline

```mermaid
graph TB
    Stage0["Stage 0: WAST Tests<br/>test-stage-0-wast<br/>(line 629)"]
    Stage1["Stage 1: Package Tests<br/>test-stage-1-test-all<br/>(line 633)"]
    Stage2["Stage 2: Cranelift no-std<br/>test-stage-2-test-compiler-cranelift-nostd<br/>(line 636)"]
    Stage3["Stage 3: Singlepass no-std<br/>test-stage-3-test-compiler-singlepass-nostd<br/>(line 638)"]
    Stage4["Stage 4: CLI Tests<br/>test-stage-4-wasmer-cli<br/>(line 640)"]
    Stage5["Stage 5: Examples<br/>test-stage-5-test-examples<br/>(line 645)"]
    Stage6["Stage 6: Examples Release<br/>test-stage-6-test-examples-release<br/>(line 647)"]
    Stage7["Stage 7: C API Integration<br/>test-stage-7-capi-integration-tests<br/>(line 650)"]
    
    Stage0 -->|"cargo test<br/>(compiler_features)"| Stage1
    Stage1 -->|"cargo nextest run<br/>--workspace"| Stage2
    Stage2 -->|"lib/compiler-cranelift<br/>--no-default-features"| Stage3
    Stage3 -->|"lib/compiler-singlepass<br/>--no-default-features"| Stage4
    Stage4 -->|"lib/cli tests<br/>lib/virtual-fs tests"| Stage5
    Stage5 -->|"--examples"| Stage6
    Stage6 -->|"--examples --release"| Stage7
    Stage7 -->|"C API tests<br/>C API examples"| Complete["Testing Complete"]
```

**Sources:** [Makefile:629-652]()

The testing is organized into 8 stages (0-7):

- **Stage 0** [Makefile:629-630](): WAST spec tests validating compiler correctness
- **Stage 1** [Makefile:633-635](): Full workspace tests using `cargo nextest` and doctests
- **Stages 2-3** [Makefile:636-639](): Compiler-specific tests with `no-default-features` to verify minimal builds
- **Stage 4** [Makefile:640-642](): CLI and virtual filesystem tests
- **Stages 5-6** [Makefile:645-648](): Example tests in debug and release modes
- **Stage 7** [Makefile:650-652](): C API integration tests and examples

Tests exclude certain packages via `exclude_tests` variable [Makefile:176-180]().

**Sources:** [Makefile:624-660]()

## Cargo Workspace Configuration

```mermaid
graph TB
    RootCargo["Cargo.toml<br/>(Workspace Root)"]
    
    subgraph "Workspace Members (70+ crates)"
        API["lib/api<br/>wasmer"]
        CLI["lib/cli<br/>wasmer-cli"]
        CAPI["lib/c-api<br/>wasmer-c-api"]
        CompilerCranelift["lib/compiler-cranelift"]
        CompilerLLVM["lib/compiler-llvm"]
        CompilerSinglepass["lib/compiler-singlepass"]
        Compiler["lib/compiler"]
        WASIX["lib/wasix"]
        VM["lib/vm"]
        Types["lib/types"]
        VirtualFS["lib/virtual-fs"]
        VirtualNet["lib/virtual-net"]
        VirtualIO["lib/virtual-io"]
    end
    
    RootCargo --> API
    RootCargo --> CLI
    RootCargo --> CAPI
    RootCargo --> CompilerCranelift
    RootCargo --> CompilerLLVM
    RootCargo --> CompilerSinglepass
    RootCargo --> Compiler
    RootCargo --> WASIX
    RootCargo --> VM
    RootCargo --> Types
    RootCargo --> VirtualFS
    RootCargo --> VirtualNet
    RootCargo --> VirtualIO
    
    subgraph "Workspace Configuration"
        WorkspacePackage["[workspace.package]<br/>(lines 77-84)"]
        WorkspaceDeps["[workspace.dependencies]<br/>(lines 86-326)"]
    end
    
    RootCargo --> WorkspacePackage
    RootCargo --> WorkspaceDeps
    
    WorkspacePackage --> Version["version = 7.1.0-alpha.1"]
    WorkspacePackage --> Edition["edition = 2024"]
    WorkspacePackage --> RustVersion["rust-version = 1.91"]
```

**Sources:** [Cargo.toml:1-605]()

The workspace is defined in [Cargo.toml:37-73]() with shared metadata in [Cargo.toml:77-84]():

```toml
[workspace.package]
version = "7.1.0-alpha.1"
edition = "2024"
rust-version = "1.91"
```

**Sources:** [Cargo.toml:77-84]()

### Feature Flags

```mermaid
graph LR
    DefaultFeatures["default features<br/>(line 363)"]
    
    DefaultFeatures --> Wat["wat"]
    DefaultFeatures --> Wast["wast"]
    DefaultFeatures --> Cache["cache"]
    DefaultFeatures --> WASI["wasi"]
    DefaultFeatures --> Middlewares["middlewares"]
    
    CompilerFeatures["Compiler Features"]
    CompilerFeatures --> Cranelift["cranelift<br/>(line 386)"]
    CompilerFeatures --> LLVM["llvm<br/>(line 387)"]
    CompilerFeatures --> Singlepass["singlepass<br/>(line 385)"]
    
    BackendFeatures["Backend Features"]
    BackendFeatures --> JSC["jsc<br/>(line 367)"]
    BackendFeatures --> V8Feat["v8<br/>(line 373)"]
    BackendFeatures --> WAMR["wamr<br/>(line 370)"]
    BackendFeatures --> Wasmi["wasmi<br/>(line 376)"]
    
    ArtifactFeatures["Artifact Features"]
    ArtifactFeatures --> WasmerArtifactLoad["wasmer-artifact-load<br/>(line 389)"]
    ArtifactFeatures --> WasmerArtifactCreate["wasmer-artifact-create<br/>(line 390)"]
    ArtifactFeatures --> StaticArtifactLoad["static-artifact-load<br/>(line 391)"]
    ArtifactFeatures --> StaticArtifactCreate["static-artifact-create<br/>(line 392)"]
```

**Sources:** [Cargo.toml:360-404]()

Key features defined in [Cargo.toml:360-404]():

| Feature | Dependencies | Purpose |
|---------|-------------|---------|
| `cranelift` | `wasmer-compiler-cranelift` | Enable Cranelift compiler |
| `llvm` | `wasmer-compiler-llvm` | Enable LLVM compiler |
| `singlepass` | `wasmer-compiler-singlepass` | Enable Singlepass compiler |
| `v8` | `wasmer/v8` | Enable V8 backend |
| `wamr` | `wasmer/wamr` | Enable WAMR backend |
| `wasmi` | `wasmer/wasmi` | Enable wasmi backend |
| `wasmer-artifact-create` | Enables AOT compilation | Create serialized artifacts |
| `static-artifact-create` | Enables static object generation | Create `.o` files |

**Sources:** [Cargo.toml:360-404]()

### Development Profile Optimizations

Even debug builds optimize critical crates for performance [Cargo.toml:412-429]():

```toml
[profile.dev.package.cranelift-codegen]
opt-level = 3
[profile.dev.package.wasmparser]
opt-level = 3
[profile.dev.package.rkyv]
opt-level = 3
```

**Sources:** [Cargo.toml:409-429]()

## Cross-Compilation Infrastructure

Wasmer supports cross-compilation to multiple architectures using specialized Docker containers and build tools.

```mermaid
graph TB
    subgraph "Cross-Compilation Targets"
        RISCV["RISC-V 64<br/>riscv64gc-unknown-linux-gnu"]
        ARM64Linux["ARM64 Linux<br/>aarch64-unknown-linux-gnu"]
        WindowsGNU["Windows GNU<br/>x86_64-pc-windows-gnu"]
    end
    
    subgraph "RISC-V Build Environment"
        RISCVDocker[".github/cross-linux-riscv64/Dockerfile<br/>(lines 1-77)"]
        RISCVDocker --> RISCVToolchain["riscv64-linux-gnu-gcc<br/>QEMU user static"]
        RISCVDocker --> OpenSSLBuild["Custom OpenSSL build<br/>build_openssl.sh"]
        RISCVDocker --> RustTarget["rustup target add<br/>riscv64gc-unknown-linux-gnu"]
    end
    
    subgraph "Windows GNU Environment"
        XWin["xwin tool<br/>Windows SDK extraction"]
        MinGW["mingw-w64<br/>Cross-compiler"]
        XWin --> WinSDK["WinSDK libs<br/>WS2_32, KERNEL32, etc."]
    end
    
    subgraph "Build Process"
        MakefileTarget["make build-capi<br/>CARGO_TARGET=riscv64gc-unknown-linux-gnu"]
        DockerRun["docker run wasmer/riscv64 cargo"]
    end
    
    RISCV --> RISCVDocker
    WindowsGNU --> XWin
    WindowsGNU --> MinGW
    
    MakefileTarget --> DockerRun
    DockerRun --> RISCVToolchain
```

**Sources:** [.github/cross-linux-riscv64/Dockerfile:1-77](), [.github/workflows/build.yml:295-366]()

### RISC-V Cross-Compilation

The RISC-V build uses a custom Docker image [.github/cross-linux-riscv64/Dockerfile:1-77]():

1. **Base Setup** [.github/cross-linux-riscv64/Dockerfile:1-24](): Debian stable with cross-compilation tools
2. **Rust Toolchain** [.github/cross-linux-riscv64/Dockerfile:29-31](): Installs Rust 1.91
3. **Docker-in-Docker** [.github/cross-linux-riscv64/Dockerfile:33-42](): Enables nested container builds
4. **RISC-V Toolchain** [.github/cross-linux-riscv64/Dockerfile:44-62]():
   - `gcc-riscv64-linux-gnu` and `g++-riscv64-linux-gnu`
   - QEMU user emulation
   - Environment variables for cross-compilation:
     ```dockerfile
     ENV CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER="riscv64-linux-gnu-gcc"
     ```
5. **Custom OpenSSL** [.github/cross-linux-riscv64/Dockerfile:70-73](): Compiled for RISC-V target

**Sources:** [.github/cross-linux-riscv64/Dockerfile:1-77]()

Build invocation in CI [.github/workflows/test.yaml:481-487]():

```yaml
env:
  CARGO_BINARY: docker run -v ${GITHUB_WORKSPACE}:/project -w /project wasmer/riscv64 cargo
  CARGO_TARGET: riscv64gc-unknown-linux-gnu
```

**Sources:** [.github/workflows/test.yaml:466-507]()

### Windows GNU Cross-Compilation

Windows GNU builds use `xwin` to extract Windows SDK [.github/workflows/build.yml:314-336]():

```yaml
- name: Install Windows 10 SDK with xwin
  run: |
    git clone https://github.com/wasmerio/xwin --depth=1 /tmp/xwin
    /tmp/xwin/target/release/xwin --accept-license splat --output /tmp/xwindownload
    cp /tmp/xwindownload/sdk/lib/$SDK_VERSION/um/x86_64/WS2_32.lib /tmp/winsdk/
```

Build configuration [.github/workflows/build.yml:342-353]():

```yaml
env:
  RUSTFLAGS: -Cpanic=abort
  CARGO_TARGET: x86_64-pc-windows-gnu
  ENABLE_LLVM: 0
```

**Sources:** [.github/workflows/build.yml:295-366]()

## CI/CD Pipeline

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        TestWorkflow[".github/workflows/test.yaml<br/>Main testing pipeline"]
        BuildWorkflow[".github/workflows/build.yml<br/>Release builds"]
        DocsWorkflow[".github/workflows/documentation.yaml<br/>API docs"]
        BenchWorkflow[".github/workflows/benchmark.yaml<br/>Performance tracking"]
    end
    
    subgraph "Test Workflow Jobs"
        Lint["lint<br/>(lines 52-103)"]
        TestNodeJS["test_nodejs<br/>(lines 115-152)"]
        TestWASIFYI["test_wasi_fyi<br/>(lines 154-198)"]
        TestWASIX["test_wasix<br/>(lines 205-270)"]
        BuildRISCV["build_linux_riscv64<br/>(lines 441-507)"]
        BuildMatrix["build matrix<br/>(lines 509-1400+)"]
    end
    
    subgraph "Build Workflow Jobs"
        BuildLinuxX64["linux-x64"]
        BuildLinuxARM64["linux-arm64"]
        BuildMacOSX64["macos-x64"]
        BuildMacOSARM["macos-arm"]
        BuildWindowsX64["windows-x64"]
        BuildWindowsGNU["windows-gnu"]
    end
    
    TestWorkflow --> Lint
    TestWorkflow --> TestNodeJS
    TestWorkflow --> TestWASIFYI
    TestWorkflow --> TestWASIX
    TestWorkflow --> BuildRISCV
    TestWorkflow --> BuildMatrix
    
    BuildWorkflow --> BuildLinuxX64
    BuildWorkflow --> BuildLinuxARM64
    BuildWorkflow --> BuildMacOSX64
    BuildWorkflow --> BuildMacOSARM
    BuildWorkflow --> BuildWindowsX64
    BuildWorkflow --> BuildWindowsGNU
    
    BuildMatrix --> Artifacts["Upload Artifacts<br/>capi, wasmer binary"]
    BuildLinuxX64 --> ReleaseArtifacts["GitHub Release<br/>wasmer-linux-amd64.tar.gz"]
```

**Sources:** [.github/workflows/test.yaml:1-1400](), [.github/workflows/build.yml:1-500]()

### Test Workflow (test.yaml)

The main testing workflow [.github/workflows/test.yaml:1-1400]() runs on:
- Push to `main`, `with-ci-*`, `v3.0.x`, `v3.1.x` branches
- Pull requests
- Manual workflow dispatch

Key jobs:

| Job | Purpose | Key Steps |
|-----|---------|-----------|
| `lint` [test.yaml:52-103]() | Code quality | `make lint`, `make lint-js` |
| `test_nodejs` [test.yaml:115-152]() | JS/WASM tests | `make test-js` with wasm-pack |
| `test_wasi_fyi` [test.yaml:154-198]() | WASI test suite | `make test-wasi-fyi` |
| `test_wasix` [test.yaml:205-270]() | WASIX tests | `make test-wasix` with wasixcc |
| `build_linux_riscv64` [test.yaml:441-507]() | RISC-V builds | Docker-based cross-compilation |
| `build` matrix [test.yaml:509-1400+]() | Multi-platform | Matrix of OS × build types |

**Sources:** [.github/workflows/test.yaml:1-1400]()

### Build Workflow (build.yml)

Release builds [.github/workflows/build.yml:1-500]() triggered by:
- Pushes to `main`
- Version tags matching `[0-9]+.[0-9]+.[0-9]+*`
- Manual dispatch

Build matrix [.github/workflows/build.yml:46-103]():

| Platform | OS | LLVM URL | Compilers |
|----------|-----|----------|-----------|
| `linux-arm64` | ubuntu-22.04-arm | llvm-linux-aarch64.tar.xz | LLVM, wasmi, WAMR |
| `linux-x64` | ubuntu-22.04 | llvm-linux-amd64.tar.xz | LLVM, wasmi, WAMR |
| `macos-x64` | macos-15-intel | llvm-darwin-amd64.tar.xz | LLVM, wasmi, WAMR |
| `macos-arm` | depot-macos-14 | llvm-darwin-aarch64.tar.xz | LLVM, wasmi, WAMR |
| `windows-x64` | windows-2022 | llvm-windows-amd64.tar.xz | LLVM, wasmi |
| `windows-gnu` | ubuntu-22.04 | (none) | No LLVM |

Build steps [.github/workflows/build.yml:211-293]():
1. **C API headless**: `make build-capi-headless && make package-capi-headless`
2. **C API**: `make build-capi && make package-capi`
3. **Wasmer binary**: `make build-wasmer`
4. **Minimal headless**: `make build-wasmer-headless-minimal` (size-optimized)
5. **Distribution**: `make distribution`

**Sources:** [.github/workflows/build.yml:1-500]()

### Caching Strategy

The workflows use Cloudflare R2 for caching [.github/workflows/test.yaml:78-92]():

```yaml
uses: whywaita/actions-cache-s3@v2
with:
  path: |
    ~/.cargo/*
    ./target/*
  key: cache-v${{ env.S3_CACHE_VERSION }}-${{ hashFiles('Cargo.lock') }}-wasmer-make-lint-linux-x64
  aws-s3-bucket: wasmer-rust-artifacts-cache
```

Cache cleanup runs daily [.github/workflows/cache-bucket-cleanup.yaml:1-32]() to remove objects older than 7 days.

**Sources:** [.github/workflows/test.yaml:78-92](), [.github/workflows/cache-bucket-cleanup.yaml:1-32](), [.github/s3-cache-cleanup.py:1-45]()

## Distribution and Packaging

```mermaid
graph TB
    subgraph "Build Outputs"
        WasmerBinary["wasmer CLI<br/>target/release/wasmer"]
        WasmerHeadless["wasmer-headless<br/>target/HOST_TARGET/release/wasmer-headless"]
        CAPILibrary["libwasmer.{so,dylib,dll}<br/>target/release/"]
        CAPIHeadless["libwasmer headless<br/>target/headless/"]
    end
    
    subgraph "Package Structure"
        PackageDir["package/<br/>Distribution root"]
        BinDir["package/bin/<br/>Executables"]
        LibDir["package/lib/<br/>Libraries"]
        IncludeDir["package/include/<br/>C headers"]
        WinSDKDir["package/winsdk/<br/>Windows SDK libs"]
    end
    
    subgraph "Distribution Targets"
        MakeDist["make distribution<br/>(Makefile)"]
        MakeDistGNU["make distribution-gnu<br/>(Makefile)"]
    end
    
    WasmerBinary --> BinDir
    WasmerHeadless --> BinDir
    CAPILibrary --> LibDir
    CAPIHeadless --> LibDir
    
    BinDir --> PackageDir
    LibDir --> PackageDir
    IncludeDir --> PackageDir
    WinSDKDir --> PackageDir
    
    PackageDir --> DistTarball["dist/<br/>wasmer-{platform}-{arch}.tar.gz"]
    
    MakeDist --> DistTarball
    MakeDistGNU --> DistTarball
```

**Sources:** [Makefile:772-1400](), [.github/workflows/build.yml:284-293]()

### Distribution Process

The `make distribution` target packages all artifacts:

1. **Create package directory structure** [Makefile:772-850]()
2. **Copy binaries**: `wasmer` CLI, potentially `wasmer-headless`
3. **Copy libraries**: `libwasmer.{so,dylib,dll}`, both regular and headless versions
4. **Copy headers**: C API headers generated by `cbindgen` [lib/c-api/Cargo.toml:149]()
5. **Create tarball**: `dist/wasmer-{platform}-{arch}.tar.gz`

For Windows GNU builds, `make distribution-gnu` [.github/workflows/build.yml:354-366]() includes Windows SDK libraries.

**Sources:** [Makefile:772-1400](), [.github/workflows/build.yml:284-366]()

### Artifact Upload

CI uploads artifacts for each platform [.github/workflows/build.yml:287-293]():

```yaml
- name: Upload Artifacts
  uses: actions/upload-artifact@v4
  with:
    name: ${{ matrix.artifact_name }}
    path: dist
    retention-days: 2
```

Artifact names [.github/workflows/build.yml:50-102]():
- `wasmer-linux-aarch64`
- `wasmer-linux-amd64`
- `wasmer-darwin-amd64`
- `wasmer-darwin-arm64`
- `wasmer-windows-amd64`
- `wasmer-windows-gnu64`

**Sources:** [.github/workflows/build.yml:287-293](), [.github/workflows/test.yaml:500-507]()

## CLI Binary Distribution

The `wasmer-cli` crate [lib/cli/Cargo.toml:1-320]() includes metadata for `cargo-binstall` [lib/cli/Cargo.toml:286-316]():

```toml
[package.metadata.binstall]
pkg-fmt = "tgz"

[package.metadata.binstall.overrides.x86_64-unknown-linux-gnu]
pkg-url = "{ repo }/releases/download/v{ version }/wasmer-linux-amd64.{ archive-format }"
bin-dir = "bin/{ bin }"
```

This allows users to install pre-built binaries:
```bash
cargo binstall wasmer-cli
```

**Sources:** [lib/cli/Cargo.toml:286-316]()

## C API Header Generation

C API headers are auto-generated using `cbindgen` [lib/c-api/Cargo.toml:148-150]():

```toml
[build-dependencies]
cbindgen = { workspace = true, default-features = false }
```

The build script generates `wasmer.h` from Rust source with doc comments. The Makefile target `build-docs-capi` [Makefile:555-561]() temporarily renames the library to avoid conflicts:

```makefile
sed "$(SEDI)" -e 's/name = "wasmer"/name = "wasmer_c_api"/' lib/c-api/Cargo.toml
cargo doc --manifest-path lib/c-api/Cargo.toml --no-deps --features wat,compiler,cranelift,wasi
sed "$(SEDI)" -e 's/name = "wasmer_c_api"/name = "wasmer"/' lib/c-api/Cargo.toml
```

**Sources:** [Makefile:555-561](), [lib/c-api/Cargo.toml:148-150]()

## Documentation Building

API documentation is built and published automatically [.github/workflows/documentation.yaml:1-42]():

```yaml
- name: Build & package documentation
  run: make package-docs
- name: Publish documentation
  uses: peaceiris/actions-gh-pages@v3
  with:
    publish_dir: ./package/docs
```

The `make build-docs` target [Makefile:500-501]() builds all workspace documentation:

```makefile
cargo doc --release $(compiler_features) --features wasmer/experimental-async \
  --document-private-items --no-deps --workspace --exclude wasmer-c-api
```

**Sources:** [.github/workflows/documentation.yaml:1-42](), [Makefile:500-512]()

### docs.rs Configuration

Each crate includes metadata for docs.rs builds. For example, `wasmer-wasix` [lib/wasix/Cargo.toml:276-285]():

```toml
[package.metadata.docs.rs]
features = ["wasmer/sys", "wasmer/cranelift", "webc_runner_rt_wcgi", ...]
rustc-args = ["--cfg", "docsrs"]
```

The `make test-build-docs-rs-ci` target [Makefile:532-553]() verifies docs.rs builds locally using the same configuration.

**Sources:** [lib/wasix/Cargo.toml:276-285](), [Makefile:513-553]()

## Summary

The build system coordinates:

1. **Platform detection** and compiler selection via Makefile
2. **Cargo workspace** with 70+ crates and shared dependencies
3. **Multi-stage testing** (0-7) from WAST specs to integration tests
4. **Cross-compilation** using Docker (RISC-V, ARM64) and specialized tools (Zig, xwin)
5. **CI/CD pipelines** for testing, building, and releasing on multiple platforms
6. **Distribution** of binaries, C API libraries, and headers
7. **Documentation** generation and publishing

The modular design allows users to select specific compilers and backends via feature flags while maintaining compatibility across platforms and architectures.

**Sources:** [Makefile:1-1400](), [Cargo.toml:1-605](), [.github/workflows/test.yaml:1-1400](), [.github/workflows/build.yml:1-500]()

---

# Page: Build Orchestration (Makefile)

# Build Orchestration (Makefile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cross-linux-aarch64/Dockerfile](.github/cross-linux-aarch64/Dockerfile)
- [.github/cross-linux-riscv64/Dockerfile](.github/cross-linux-riscv64/Dockerfile)
- [.github/cross-linux-riscv64/config.toml](.github/cross-linux-riscv64/config.toml)
- [.github/s3-cache-cleanup.py](.github/s3-cache-cleanup.py)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cache-bucket-cleanup.yaml](.github/workflows/cache-bucket-cleanup.yaml)
- [.github/workflows/check-public-api.yaml](.github/workflows/check-public-api.yaml)
- [.github/workflows/cloudcompiler.yaml](.github/workflows/cloudcompiler.yaml)
- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/wasmer-config.yaml](.github/workflows/wasmer-config.yaml)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This document describes the Makefile-based build orchestration system in Wasmer, which serves as the primary build interface for developers and CI/CD pipelines. The Makefile provides a unified interface for:

- Detecting host platform and architecture
- Selecting and configuring compiler backends (Cranelift, LLVM, Singlepass, V8, WAMR, wasmi)
- Building Wasmer CLI, C API, and specialized variants
- Running multi-stage tests across different configurations
- Packaging artifacts for distribution

For information about the CI/CD workflows that use these Makefile targets, see [CI/CD and Testing](#7.2). For cross-compilation specifics, see [Cross-Compilation](#7.3).

**Sources:** [Makefile:1-1580]()

---

## Platform and Architecture Detection

The Makefile begins by detecting the host platform and architecture to determine which compilers and features are available. This detection logic sets up binary flags that control subsequent build decisions.

### Detection Flow

```mermaid
graph TD
    Start["Build Invoked"] --> CheckOS{"OS Detection"}
    
    CheckOS -->|"OS=Windows_NT"| SetWindows["IS_WINDOWS := 1<br/>IS_AMD64 := 1"]
    CheckOS -->|"uname -s"| UnameS["Execute uname -s"]
    
    UnameS --> CheckPlatform{"Platform?"}
    CheckPlatform -->|Darwin| SetDarwin["IS_DARWIN := 1"]
    CheckPlatform -->|Linux| SetLinux["IS_LINUX := 1"]
    CheckPlatform -->|FreeBSD| SetFreeBSD["IS_FREEBSD := 1"]
    CheckPlatform -->|Other| Error["Error: Unrecognized platform"]
    
    SetDarwin --> CheckArch
    SetLinux --> CheckArch
    SetFreeBSD --> CheckArch
    
    CheckArch["Execute uname -m"] --> ArchSwitch{"Architecture?"}
    
    ArchSwitch -->|"x86_64 or amd64"| SetAMD64["IS_AMD64 := 1"]
    ArchSwitch -->|"aarch64 or arm64"| SetAARCH64["IS_AARCH64 := 1"]
    ArchSwitch -->|riscv64| SetRISCV["IS_RISCV64 := 1"]
    ArchSwitch -->|loongarch64| SetLOONG["IS_LOONGARCH64 := 1"]
    ArchSwitch -->|Other| ArchError["Error: Unrecognized arch"]
    
    SetWindows --> DetectLibc
    SetAMD64 --> DetectLibc
    SetAARCH64 --> DetectLibc
    SetRISCV --> DetectLibc
    SetLOONG --> DetectLibc
    
    DetectLibc["LIBC detection<br/>ldd grep musl"] --> Complete["Platform flags set"]
```

**Platform Detection Variables:**
- `IS_DARWIN`, `IS_LINUX`, `IS_FREEBSD`, `IS_WINDOWS`: Binary flags for OS
- `IS_AMD64`, `IS_AARCH64`, `IS_RISCV64`, `IS_LOONGARCH64`: Binary flags for CPU architecture
- `LIBC`: Detected as `musl` or empty (glibc assumed)

**Sources:** [Makefile:43-95]()

---

## Compiler Backend Selection Matrix

The Makefile implements a compatibility matrix that determines which compiler backends can be enabled based on the detected platform and architecture. This matrix is documented at the top of the Makefile and enforced through conditional logic.

### The Compatibility Matrix

| Compiler   | Linux<br/>x64 | Linux<br/>ARM64 | Linux<br/>RISC-V | Darwin<br/>x64 | Darwin<br/>ARM64 | Windows<br/>x64 | Windows<br/>ARM64 |
|------------|---------------|-----------------|------------------|----------------|------------------|-----------------|-------------------|
| Cranelift  | ✓             | ✓               | ✓                | ✓              | ✓                | ✓               | ✓                 |
| LLVM       | ✓             | ✓               | ✓                | ✓              | ✗                | ✓               | ✗                 |
| Singlepass | ✓             | ✓               | ✗                | ✓              | ✓                | ✓               | ✗                 |
| V8         | ✓             | ✓               | ✗                | ✓              | ✓                | ✗               | ✗                 |
| WAMR       | ✓             | ✓               | ✗                | ✓              | ✓                | ✓               | ✗                 |
| wasmi      | ✓             | ✓               | ✗                | ✓              | ✓                | ✓               | ✗                 |

### Compiler Selection Flow

```mermaid
graph TB
    subgraph "User Override Variables"
        ENABLE_CRANELIFT["ENABLE_CRANELIFT<br/>0, 1, or unset"]
        ENABLE_LLVM["ENABLE_LLVM<br/>0, 1, or unset"]
        ENABLE_SINGLEPASS["ENABLE_SINGLEPASS<br/>0, 1, or unset"]
        ENABLE_V8["ENABLE_V8"]
        ENABLE_WAMR["ENABLE_WAMR"]
        ENABLE_WASMI["ENABLE_WASMI"]
    end
    
    subgraph "Cranelift Logic"
        CraneliftCheck{"ENABLE_CRANELIFT?"}
        CraneliftCheck -->|"= 0"| CraneliftSkip["Skip Cranelift"]
        CraneliftCheck -->|"= 1"| CraneliftForce["compilers += cranelift"]
        CraneliftCheck -->|unset| CraneliftAuto["Always enable<br/>Works everywhere"]
        CraneliftAuto --> CraneliftForce
    end
    
    subgraph "LLVM Logic"
        LLVMCheck{"ENABLE_LLVM?"}
        LLVMCheck -->|"= 0"| LLVMSkip["Skip LLVM"]
        LLVMCheck -->|"= 1"| LLVMForce["Get LLVM_VERSION<br/>compilers += llvm"]
        LLVMCheck -->|unset| LLVMAuto{"llvm-config<br/>available?"}
        LLVMAuto -->|Yes| LLVMVersion["Check version<br/>Require v21"]
        LLVMVersion -->|"v21.x"| LLVMForce
        LLVMVersion -->|Other| LLVMSkip
        LLVMAuto -->|No| LLVMSkip
    end
    
    subgraph "Singlepass Logic"
        SinglepassCheck{"ENABLE_SINGLEPASS?"}
        SinglepassCheck -->|"= 0"| SinglepassSkip["Skip Singlepass"]
        SinglepassCheck -->|"= 1"| SinglepassForce["compilers += singlepass"]
        SinglepassCheck -->|unset| SinglepassPlatform{"Platform<br/>compatible?"}
        SinglepassPlatform -->|"AMD64 or<br/>ARM64 non-Windows"| SinglepassForce
        SinglepassPlatform -->|Other| SinglepassSkip
    end
    
    subgraph "Result"
        CompilersList["compilers variable<br/>Space-separated list"]
        BuildCompilersList["build_compilers variable<br/>compilers + interpreters"]
        CompilerFeatures["compiler_features<br/>Cargo feature flags"]
    end
    
    ENABLE_CRANELIFT --> CraneliftCheck
    ENABLE_LLVM --> LLVMCheck
    ENABLE_SINGLEPASS --> SinglepassCheck
    
    CraneliftForce --> CompilersList
    LLVMForce --> CompilersList
    SinglepassForce --> CompilersList
    
    ENABLE_V8 --> BuildCompilersList
    ENABLE_WAMR --> BuildCompilersList
    ENABLE_WASMI --> BuildCompilersList
    
    CompilersList --> BuildCompilersList
    BuildCompilersList --> CompilerFeatures
```

### Key Variables

- **`compilers`**: Space-separated list of enabled JIT compilers (`cranelift`, `llvm`, `singlepass`)
- **`build_compilers`**: Includes both JIT compilers and interpreters (`v8`, `wamr`, `wasmi`)
- **`compiler_features`**: Cargo feature flags derived from enabled compilers
- **`compilers_engines`**: Compiler-engine pairs (e.g., `cranelift-universal`, `llvm-universal`)

**Example Auto-Detection Output:**
```
Enabled Compilers: cranelift, llvm, singlepass
Testing the following compilers & engines:
  * API: cranelift-universal llvm-universal singlepass-universal
  * C-API: cranelift-universal
```

**Sources:** [Makefile:100-273](), [Makefile:275-328](), [Makefile:331-356](), [Makefile:378-412]()

---

## Build Target Organization

The Makefile provides numerous build targets organized by component and variant. Targets follow a naming convention that indicates the component being built.

### Primary Build Targets

```mermaid
graph LR
    subgraph "Top-Level Targets"
        all["all<br/>Default target"]
        check["check<br/>Type checking only"]
    end
    
    subgraph "CLI Binary Targets"
        build_wasmer["build-wasmer<br/>Release CLI binary"]
        build_wasmer_debug["build-wasmer-debug<br/>Debug CLI with tokio-subscriber"]
        build_wasmer_headless["build-wasmer-headless-minimal<br/>Minimal stripped binary"]
        build_wasmer_v8["build-wasmer-v8<br/>V8 backend"]
        build_wasmer_wamr["build-wasmer-wamr<br/>WAMR backend"]
        build_wasmer_wasmi["build-wasmer-wasmi<br/>wasmi backend"]
        build_wasmer_jsc["build-wasmer-jsc<br/>JavaScriptCore backend"]
    end
    
    subgraph "C API Targets"
        build_capi["build-capi<br/>Standard C API"]
        build_capi_headless["build-capi-headless<br/>Headless variant"]
        build_capi_singlepass["build-capi-singlepass<br/>Singlepass only"]
        build_capi_cranelift["build-capi-cranelift<br/>Cranelift only"]
        build_capi_llvm["build-capi-llvm<br/>LLVM only"]
        build_capi_v8["build-capi-v8<br/>V8 backend"]
    end
    
    subgraph "Documentation Targets"
        build_docs["build-docs<br/>Rust API docs"]
        build_docs_capi["build-docs-capi<br/>C API docs"]
    end
    
    all --> build_wasmer
    all --> build_capi
    all --> build_capi_headless
```

### Build Configuration Variables

The build targets respect several environment variables and Makefile variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CARGO_BINARY` | Cargo executable to use | `cargo`, `docker run ... cargo` |
| `CARGO_TARGET` | Cross-compilation target | `x86_64-pc-windows-gnu` |
| `CARGO_TARGET_FLAG` | Generated from CARGO_TARGET | `--target x86_64-pc-windows-gnu` |
| `TARGET_DIR` | Output directory | `target/release` or `target/riscv64gc-unknown-linux-gnu/release` |
| `RUSTFLAGS` | Additional Rust compiler flags | `-C panic=abort` |
| `compiler_features` | Cargo features for compilers | `--features cranelift,llvm,singlepass,...` |

**Sources:** [Makefile:104-110](), [Makefile:370-376](), [Makefile:434-606]()

---

## Multi-Stage Testing Framework

The Makefile implements a 7-stage testing pipeline that progressively validates different aspects of the system. Each stage has specific dependencies and can be run independently or as part of the full test suite.

### Testing Stage Pipeline

```mermaid
graph TB
    subgraph "Stage 0: Compiler Validation"
        stage0["test-stage-0-wast<br/>WAST spec tests<br/>Validates compiler correctness"]
    end
    
    subgraph "Stage 1-4: Package Tests"
        stage1["test-stage-1-test-all<br/>Workspace unit/integration tests<br/>nextest + doctest"]
        stage2["test-stage-2-test-compiler-cranelift-nostd<br/>Cranelift no_std tests"]
        stage3["test-stage-3-test-compiler-singlepass-nostd<br/>Singlepass no_std tests"]
        stage4["test-stage-4-wasmer-cli<br/>CLI and virtual-fs tests"]
    end
    
    subgraph "Stage 5-6: Examples"
        stage5["test-stage-5-test-examples<br/>Example tests debug mode"]
        stage6["test-stage-6-test-examples-release<br/>Example tests release mode"]
    end
    
    subgraph "Stage 7: Integration"
        stage7["test-stage-7-capi-integration-tests<br/>C API integration tests"]
    end
    
    subgraph "Aggregate Targets"
        test_compilers["test-compilers<br/>= stage0"]
        test_packages["test-packages<br/>= stage1-4"]
        test_examples["test-examples<br/>= stage5-6"]
        test["test<br/>= all stages"]
    end
    
    stage0 --> test_compilers
    stage1 --> test_packages
    stage2 --> test_packages
    stage3 --> test_packages
    stage4 --> test_packages
    stage5 --> test_examples
    stage6 --> test_examples
    
    test_compilers --> test
    test_packages --> test
    test_examples --> test
    stage7 --> test
```

### Stage Details

**Stage 0: WAST Tests (`test-stage-0-wast`)**
- Runs WebAssembly spec tests from `tests/wast/spec`
- Uses standard `cargo test` (not nextest) to avoid process isolation
- Tests compiler correctness against official spec

**Stage 1: Workspace Tests (`test-stage-1-test-all`)**
- Runs all unit and integration tests across workspace crates
- Uses `cargo nextest run` for parallelized testing
- Also runs `cargo test --doc` for documentation tests
- Excludes: `wasmer-cli`, `wasmer-c-api`, integration test crates

**Stages 2-3: No-Std Compiler Tests**
- Test Cranelift and Singlepass with `--no-default-features --features=std`
- Validates that compilers work without full standard library

**Stage 4: CLI Tests (`test-stage-4-wasmer-cli`)**
- Tests `wasmer-cli` crate functionality
- Tests `wasmer-virtual-fs` crate

**Stages 5-6: Example Tests**
- Stage 5: Debug mode examples
- Stage 6: Release mode examples
- Ensures example code in repository works correctly

**Stage 7: C API Integration (`test-stage-7-capi-integration-tests`)**
- Runs `wasmer-c-api-test-runner` tests
- Runs `wasmer-capi-examples-runner` tests
- Requires prior execution of `build-capi` and `package-capi`

**Sources:** [Makefile:622-677](), [Makefile:629-652]()

### Specialized Test Targets

The Makefile also provides test targets for specific backends and configurations:

```mermaid
graph LR
    subgraph "Backend-Specific Tests"
        test_v8["test-v8<br/>test-v8-api"]
        test_wamr["test-wamr<br/>test-wamr-api"]
        test_wasmi["test-wasmi<br/>test-wasmi-api"]
        test_js["test-js<br/>test-js-api + test-js-wasi"]
    end
    
    subgraph "Compiler-Specific Tests"
        test_cranelift["test-cranelift<br/>Per-engine tests"]
        test_llvm["test-llvm<br/>Per-engine tests"]
        test_singlepass["test-singlepass<br/>Per-engine tests"]
    end
    
    subgraph "C API CI Tests"
        test_capi_ci["test-capi-ci<br/>Run per compiler-engine"]
        lint_capi_ci["lint-capi-ci<br/>Lint per compiler-engine"]
        test_capi_crate["test-capi-crate-%<br/>Pattern rule"]
        test_capi_integration["test-capi-integration-%<br/>Pattern rule"]
    end
```

**C API Testing Matrix:**
The C API tests run across multiple compiler-engine combinations using pattern rules:
- `test-capi-crate-%`: Tests the C API crate with specific backend (e.g., `test-capi-crate-cranelift-universal`)
- `test-capi-integration-%`: Tests C API examples with specific backend
- Environment variable `WASMER_CAPI_CONFIG` specifies the backend configuration

**Sources:** [Makefile:663-776](), [Makefile:718-740]()

---

## Packaging and Distribution

The Makefile provides targets for packaging built artifacts into distributable formats. The packaging process collects binaries, headers, libraries, and documentation into a `package/` directory structure, which is then archived.

### Packaging Workflow

```mermaid
graph TB
    subgraph "Package Preparation"
        package_wasmer["package-wasmer<br/>Copy wasmer binary to package/bin"]
        package_capi["package-capi<br/>Copy headers to package/include<br/>Copy libraries to package/lib"]
        package_capi_headless["package-capi-headless<br/>Copy headless libraries"]
        package_docs["package-docs<br/>Copy generated docs"]
    end
    
    subgraph "Package Directory Structure"
        pkg_structure["package/<br/>├── bin/ (wasmer, wasmer-headless)<br/>├── include/ (wasmer.h, wasm.h)<br/>├── lib/ (libwasmer.{a,so,dylib,dll})<br/>├── winsdk/ (Windows SDK libs)<br/>├── docs/<br/>├── LICENSE<br/>└── ATTRIBUTIONS"]
    end
    
    subgraph "Distribution Targets"
        distribution["distribution<br/>Create wasmer.tar.gz<br/>+ Windows installer"]
        distribution_gnu["distribution-gnu<br/>Create wasmer.tar.gz<br/>(GNU-specific)"]
    end
    
    package_wasmer --> pkg_structure
    package_capi --> pkg_structure
    package_capi_headless --> pkg_structure
    package_docs --> pkg_structure
    
    pkg_structure --> distribution
    pkg_structure --> distribution_gnu
    
    distribution --> dist_dir["dist/<br/>wasmer.tar.gz<br/>WasmerInstaller.exe"]
```

### Package Contents by Target

**`package-wasmer` (Lines 794-814):**
- Locates `wasmer` or `wasmer.exe` binary in `TARGET_DIR` or `target/$(HOST_TARGET)/release`
- Copies to `package/bin/`
- On macOS, runs `codesign -s - package/bin/wasmer`

**`package-capi` (Lines 816-861):**
- Headers: Copies `wasmer.h`, `wasmer_wasm.h`, `wasm.h`, `README.md` to `package/include/`
- Libraries (platform-specific):
  - **Windows**: `wasmer.dll`, `wasmer.dll.lib`, `wasmer.lib`
  - **macOS**: `libwasmer.dylib`, `libwasmer.a`
  - **Linux**: `libwasmer.so`, `libwasmer.a`

**`package-capi-headless` (Lines 863-904):**
- Same structure as `package-capi` but with `-headless` suffix
- Libraries come from `target/headless/$(CARGO_TARGET)/release` or `target/headless/$(HOST_TARGET)/release`

**`package-docs` (Lines 906-910):**
- Builds documentation with `build-docs` and `build-docs-capi`
- Copies `target/doc/` to `package/docs/crates`
- Creates redirect index pages

### Distribution Archive Creation

**`distribution` (Lines 920-929):**
1. Runs `package-wasmer` and `package-minimal-headless-wasmer`
2. Copies `LICENSE` and `docs/ATTRIBUTIONS.md` to `package/`
3. Creates tarball: `tar -C package -zcvf wasmer.tar.gz bin lib include LICENSE ATTRIBUTIONS`
4. On Windows: Runs InnoSetup to create `WasmerInstaller.exe`
5. Moves artifacts to `dist/`

**`distribution-gnu` (Lines 912-917):**
- Similar to `distribution` but includes `winsdk` directory
- Used for Windows GNU builds with cross-compiled SDK libraries

**Sources:** [Makefile:779-930]()

---

## Installation Targets

The Makefile provides system installation targets for packaging Wasmer into Linux distributions (e.g., Arch, Debian packages).

### Installation Paths

```mermaid
graph LR
    subgraph "Installation Components"
        install["install<br/>Full installation"]
        install_wasmer["install-wasmer<br/>CLI binary only"]
        install_capi["install-capi<br/>C API files"]
    end
    
    subgraph "DESTDIR Structure"
        destdir["DESTDIR<br/>(default: /usr/local)"]
        bin["bin/wasmer"]
        include["include/<br/>wasmer.h, wasm.h"]
        lib["lib/<br/>libwasmer.so.X.Y.Z"]
        share["share/licenses/wasmer/LICENSE"]
        pkgconfig["lib/pkgconfig/wasmer.pc"]
    end
    
    install --> install_wasmer
    install --> install_capi
    install_capi --> include
    install_capi --> lib
    install_capi --> pkgconfig
    install_wasmer --> bin
    install --> share
    
    include --> destdir
    lib --> destdir
    bin --> destdir
    share --> destdir
    pkgconfig --> destdir
```

**Key Installation Targets:**

- **`install-wasmer`** (Line 943-944): Installs `target/release/wasmer` to `$(DESTDIR)/bin/wasmer`
- **`install-capi-headers`** (Lines 946-948): Installs C API headers to `$(DESTDIR)/include/`
- **`install-capi-lib`** (Lines 951-958): Installs shared library with proper versioning symlinks
- **`install-pkgconfig`** (Lines 967-974): Installs `wasmer.pc` pkg-config file (dynamically generated)

**Library Versioning:**
The `install-capi-lib` target creates a versioned shared library installation:
```bash
libwasmer.so.X.Y.Z         # Full version
libwasmer.so.X.Y → X.Y.Z   # Minor version symlink
libwasmer.so.X → X.Y.Z     # Major version symlink
libwasmer.so → X.Y.Z       # Unversioned symlink
```

**Sources:** [Makefile:932-978]()

---

## CI/CD Integration

The Makefile targets are extensively used by GitHub Actions workflows to orchestrate testing and building across multiple platforms and configurations.

### CI Workflow Architecture

```mermaid
graph TB
    subgraph "test.yaml Workflow"
        test_lint["lint job<br/>make lint<br/>make lint-js"]
        test_nodejs["test_nodejs job<br/>make test-js"]
        test_wasi_fyi["test_wasi_fyi job<br/>make test-wasi-fyi"]
        test_wasix["test_wasix job<br/>make test-wasix"]
        test_build_jsc["test_build_jsc job<br/>make build-wasmer-jsc"]
        test_interpreter["test_interpreter_api job<br/>make test-v8-api<br/>make test-wamr-api<br/>make test-wasmi-api"]
        build_riscv["build_linux_riscv64 job<br/>make test-stage-0-wast<br/>make build-capi<br/>make build-wasmer"]
        build_matrix["build job (matrix)<br/>make build-capi<br/>make build-capi-headless<br/>make build-wasmer<br/>make test-capi-ci<br/>make lint-capi-ci"]
    end
    
    subgraph "build.yml Workflow"
        build_release["build job (release)<br/>make build-capi-headless<br/>make build-capi<br/>make build-wasmer<br/>make build-wasmer-headless-minimal<br/>make distribution"]
        windows_gnu["windows_gnu job<br/>make build-capi<br/>make build-capi-headless<br/>make distribution-gnu"]
        darwin_jsc["darwin_*_jsc jobs<br/>make build-capi-jsc<br/>make distribution"]
        linux_riscv["linux_riscv64 job<br/>make build-wasmer<br/>make build-capi<br/>make distribution"]
    end
    
    subgraph "Environment Variables"
        env_compiler["ENABLE_CRANELIFT=1<br/>ENABLE_LLVM=1<br/>ENABLE_SINGLEPASS=1"]
        env_target["CARGO_TARGET=x86_64-pc-windows-gnu<br/>TARGET_DIR=target/.../release"]
        env_cargo["CARGO_BINARY=docker run ... cargo"]
    end
    
    env_compiler --> test_lint
    env_compiler --> build_matrix
    env_target --> build_matrix
    env_target --> windows_gnu
    env_cargo --> build_riscv
    env_cargo --> linux_riscv
```

### CI Job to Makefile Target Mapping

**test.yaml Jobs:**

| Job | Primary Makefile Targets | Platform Matrix |
|-----|-------------------------|-----------------|
| `lint` | `make lint`, `make lint-js` | ubuntu-22.04 |
| `test_nodejs` | `make test-js` | ubuntu-22.04 |
| `test_wasi_fyi` | `make test-wasi-fyi` | ubuntu-22.04 |
| `test_wasix` | `make test-wasix` | ubuntu-22.04 |
| `test_build_jsc` | `make build-wasmer-jsc` | ubuntu-22.04 |
| `test_interpreter_api` | `make test-{v8,wamr,wasmi}-api` | ubuntu-22.04, depot-macos-14 |
| `build_linux_riscv64` | `make test-stage-0-wast`, `make build-capi`, `make build-wasmer` | ubuntu-22.04 (Docker) |
| `build` | `make build-capi`, `make build-wasmer`, `make test-capi-ci` | 7 platforms × 5 build-what types |

**build.yml Jobs:**

| Job | Primary Makefile Targets | Platforms |
|-----|-------------------------|-----------|
| `build` | `make build-capi-headless`, `make build-capi`, `make build-wasmer`, `make distribution` | linux-{x64,arm64}, macos-{x64,arm64}, windows-x64 |
| `windows_gnu` | `make build-capi`, `make distribution-gnu` | ubuntu-22.04 (cross-compile) |
| `darwin_*_jsc` | `make build-capi-jsc`, `make distribution` | macos-{15-intel,depot-14} |
| `linux_riscv64` | `make build-wasmer`, `make build-capi`, `make distribution` | ubuntu-22.04 (Docker) |

**Sources:** [.github/workflows/test.yaml:1-1461](), [.github/workflows/build.yml:1-609]()

### Docker-Based Cross-Compilation

For architectures not natively available on GitHub Actions runners (e.g., RISC-V), the Makefile supports Docker-based cross-compilation by overriding the `CARGO_BINARY` variable:

```makefile
CARGO_BINARY=docker run -v /var/run/docker.sock:/var/run/docker.sock \
  -v ${GITHUB_WORKSPACE}:/project -w /project wasmer/riscv64 cargo

make build-wasmer
```

This pattern is used in:
- **RISC-V builds**: Custom Docker image with RISC-V toolchain ([.github/cross-linux-riscv64/Dockerfile]())
- **Windows GNU cross-compilation**: Uses `mingw-w64` on Linux

**Sources:** [.github/workflows/test.yaml:475-499](), [.github/workflows/build.yml:438-506]()

---

## Cross-Compilation Support

The Makefile provides comprehensive cross-compilation support through Docker containers and target-specific toolchains.

### Cross-Compilation Mechanisms

```mermaid
graph TB
    subgraph "Configuration Variables"
        CARGO_TARGET["CARGO_TARGET<br/>e.g., riscv64gc-unknown-linux-gnu"]
        CARGO_BINARY["CARGO_BINARY<br/>cargo or docker wrapper"]
        TARGET_DIR["TARGET_DIR<br/>target/$(CARGO_TARGET)/release"]
    end
    
    subgraph "RISC-V Cross-Compilation"
        riscv_dockerfile["cross-linux-riscv64/Dockerfile<br/>Debian base + RISC-V toolchain"]
        riscv_deps["Install dependencies:<br/>- gcc-riscv64-linux-gnu<br/>- qemu-user-static<br/>- Custom OpenSSL build"]
        riscv_cargo["CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER<br/>CFLAGS_riscv64gc_unknown_linux_gnu"]
        riscv_openssl["RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_*<br/>Custom OpenSSL for RISC-V"]
    end
    
    subgraph "Windows GNU Cross-Compilation"
        windows_gnu_toolchain["mingw-w64 on Ubuntu"]
        windows_gnu_xwin["xwin tool<br/>Download Windows 10 SDK"]
        windows_gnu_libs["WinSDK libs:<br/>WS2_32.lib, KERNEL32.lib<br/>BCRYPT.lib, etc."]
        windows_gnu_package["package/winsdk/<br/>SDK libraries"]
    end
    
    subgraph "Makefile Integration"
        make_build["Build targets check<br/>CARGO_TARGET variable"]
        make_flags["Append --target flag:<br/>CARGO_TARGET_FLAG"]
        make_env["Set TARGET and TARGET_DIR<br/>environment variables"]
    end
    
    CARGO_TARGET --> make_flags
    CARGO_BINARY --> make_build
    
    riscv_dockerfile --> riscv_deps
    riscv_deps --> riscv_cargo
    riscv_cargo --> riscv_openssl
    
    windows_gnu_toolchain --> windows_gnu_xwin
    windows_gnu_xwin --> windows_gnu_libs
    windows_gnu_libs --> windows_gnu_package
    
    make_flags --> make_env
    make_env --> make_build
```

### RISC-V Cross-Compilation

The RISC-V cross-compilation setup uses a custom Docker image built from [.github/cross-linux-riscv64/Dockerfile]():

**Dockerfile Configuration:**
- Base: Debian stable
- Rust toolchain: 1.91 with `riscv64gc-unknown-linux-gnu` target
- Cross-compiler: `gcc-riscv64-linux-gnu`, `g++-riscv64-linux-gnu`
- QEMU: `qemu-user-static` for running RISC-V binaries during build
- OpenSSL: Custom-compiled for RISC-V target ([.github/cross-linux-riscv64/build_openssl.sh]())

**Environment Variables:**
```bash
CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER=riscv64-linux-gnu-gcc
CFLAGS_riscv64gc_unknown_linux_gnu="-march=rv64gc -mabi=lp64d"
RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_INCLUDE_DIR=/openssl_riscv64/include
RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_LIB_DIR=/openssl_riscv64/lib
PKG_CONFIG_PATH=/usr/lib/riscv64-linux-gnu/pkgconfig/
```

**Usage in CI:**
```bash
docker build -t wasmer/riscv64 .github/cross-linux-riscv64/
CARGO_BINARY="docker run -v /var/run/docker.sock:/var/run/docker.sock \
  -v ${GITHUB_WORKSPACE}:/project -w /project wasmer/riscv64 cargo" \
  make build-wasmer
```

**Sources:** [.github/cross-linux-riscv64/Dockerfile:1-77](), [.github/workflows/build.yml:438-506]()

### Windows GNU Cross-Compilation

The Windows GNU target (`x86_64-pc-windows-gnu`) is cross-compiled from Linux using MinGW-w64 and the `xwin` tool to obtain Windows SDK libraries.

**Toolchain Setup:**
```bash
# Install MinGW-w64
sudo apt install -y mingw-w64
rustup target add x86_64-pc-windows-gnu

# Use xwin to download Windows 10 SDK
git clone https://github.com/wasmerio/xwin --depth=1 /tmp/xwin
cargo build --release --manifest-path=/tmp/xwin/Cargo.toml
/tmp/xwin/target/release/xwin --accept-license --cache-dir /tmp/xwincache \
  splat --output /tmp/xwindownload

# Extract required SDK libraries
cp /tmp/xwindownload/sdk/lib/$SDK_VERSION/um/x86_64/*.lib /tmp/winsdk/
```

**Required Windows SDK Libraries:**
- `WS2_32.lib` - Windows Sockets 2
- `KERNEL32.lib` - Windows Kernel
- `BCRYPT.lib` - Cryptography
- `ADVAPI32.lib` - Advanced Windows Services
- `USERENV.lib` - User Environment

**Build Commands:**
```bash
CARGO_TARGET=x86_64-pc-windows-gnu \
  RUSTFLAGS="-Cpanic=abort" \
  make build-capi
make distribution-gnu
```

**Sources:** [.github/workflows/test.yaml:668-690](), [.github/workflows/build.yml:295-366]()

---

## Advanced Makefile Features

### Conditional Cross-Platform Behavior

The Makefile uses platform detection to adjust commands for cross-platform compatibility:

**`sed -i` Variations:**
```makefile
SEDI ?=
ifeq ($(IS_DARWIN), 1)
    SEDI := "-i ''"
else ifeq ($(IS_FREEBSD), 1)
    SEDI := "-i ''"
else ifeq ($(IS_LINUX), 1)
    SEDI := "-i"
endif
```

Used in `build-docs-capi` target to temporarily rename the C API library for documentation generation.

**Terminal Colors:**
```makefile
ifneq (, $(filter 1, $(IS_DARWIN) $(IS_LINUX) $(IS_FREEBSD)))
    bold := $(shell tput bold 2>/dev/null || echo -n '')
    green := $(shell tput setaf 2 2>/dev/null || echo -n '')
    yellow := $(shell tput setaf 3 2>/dev/null || echo -n '')
    reset := $(shell tput sgr0 2>/dev/null || echo -n '')
endif
```

Used in informational output to display colorized compiler and platform information.

**Sources:** [Makefile:414-428](), [Makefile:363-368]()

### Pattern Rules for C API Testing

The Makefile uses pattern rules to generate test targets for each compiler-engine combination:

```makefile
test-capi-crate-%:
    WASMER_CAPI_CONFIG=$(shell echo $@ | sed -e s/test-capi-crate-//) \
      $(CARGO_BINARY) test $(CARGO_TARGET_FLAG) \
      --manifest-path lib/c-api/Cargo.toml --release \
      --no-default-features --features wat,compiler,wasi,middlewares,webc_runner \
      $(capi_compiler_features) --locked -- --nocapture

test-capi-integration-%:
    cd lib/c-api/tests; \
      WASMER_CAPI_CONFIG=$(shell echo $@ | sed -e s/test-capi-integration-//) \
      WASMER_DIR=`pwd`/../../../package make test
```

**Example Usage:**
```bash
make test-capi-crate-cranelift-universal
make test-capi-integration-cranelift-universal
```

The `%` pattern is replaced with the compiler-engine name, which is extracted and passed as `WASMER_CAPI_CONFIG` environment variable.

**Sources:** [Makefile:728-740]()

### Dependency Management

While the Makefile doesn't explicitly declare target dependencies (as in `target: dependency`), it defines logical execution order through aggregate targets:

```makefile
test: test-compilers test-packages test-examples
test-compilers: test-stage-0-wast
test-packages: test-stage-1-test-all test-stage-2-test-compiler-cranelift-nostd \
               test-stage-3-test-compiler-singlepass-nostd test-stage-4-wasmer-cli
test-examples: test-stage-5-test-examples test-stage-6-test-examples-release
```

The C API integration tests require prior packaging:
```bash
make build-capi        # Build C API
make package-capi      # Package headers and libraries
make test-capi-ci      # Run integration tests
```

**Sources:** [Makefile:654-661](), [Makefile:718-726]()

---

## Common Makefile Invocations

### Development Workflow

**Check compilation without building:**
```bash
make check
```

**Build Wasmer CLI with all available compilers:**
```bash
make build-wasmer
```

**Build with specific compilers:**
```bash
ENABLE_LLVM=1 ENABLE_SINGLEPASS=0 make build-wasmer
```

**Run full test suite:**
```bash
make test
```

**Run specific test stage:**
```bash
make test-stage-0-wast              # Compiler tests
make test-stage-1-test-all          # Package tests
make test-stage-7-capi-integration-tests  # C API integration
```

**Build and package C API:**
```bash
make build-capi
make package-capi
```

**Build headless minimal binary:**
```bash
make build-wasmer-headless-minimal
```

### Cross-Compilation Examples

**Cross-compile for Windows GNU:**
```bash
CARGO_TARGET=x86_64-pc-windows-gnu make build-capi
```

**Cross-compile for RISC-V (using Docker):**
```bash
docker build -t wasmer/riscv64 .github/cross-linux-riscv64/
CARGO_BINARY="docker run -v $(pwd):/project -w /project wasmer/riscv64 cargo" \
  CARGO_TARGET=riscv64gc-unknown-linux-gnu \
  make build-wasmer
```

**Build with specific LLVM version:**
```bash
export LLVM_SYS_211_PREFIX=/opt/llvm-21
ENABLE_LLVM=1 make build-wasmer
```

### CI/CD Examples

**Linux CI test job:**
```bash
ENABLE_CRANELIFT=1 ENABLE_LLVM=1 ENABLE_SINGLEPASS=1 make test
```

**Release build job:**
```bash
make build-capi-headless
make build-capi
make build-wasmer
make build-wasmer-headless-minimal
make distribution
```

**C API testing across backends:**
```bash
make test-capi-crate-cranelift-universal
make test-capi-crate-llvm-universal
make test-capi-integration-cranelift-universal
```

**Sources:** [Makefile:438-606](), [.github/workflows/test.yaml:739-772](), [.github/workflows/build.yml:211-256]()

---

## Summary

The Makefile serves as the central orchestration point for Wasmer's build system, providing:

1. **Platform Awareness**: Automatic detection of OS, architecture, and libc to configure appropriate build settings
2. **Compiler Backend Selection**: Intelligent auto-detection and manual override of available compiler backends
3. **Organized Build Targets**: Clear separation between CLI binaries, C API variants, and specialized builds
4. **Multi-Stage Testing**: Progressive validation from compiler correctness through integration testing
5. **Distribution Packaging**: Standardized artifact packaging for release distributions
6. **CI/CD Integration**: Extensive use in GitHub Actions workflows for automated testing and building
7. **Cross-Compilation**: Docker-based toolchains for RISC-V, Windows GNU, and other architectures

The Makefile's design allows developers to build locally with minimal configuration while providing CI/CD pipelines with fine-grained control over compilation targets and testing stages.

**Sources:** [Makefile:1-1580](), [.github/workflows/test.yaml:1-1461](), [.github/workflows/build.yml:1-609]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cross-linux-aarch64/Dockerfile](.github/cross-linux-aarch64/Dockerfile)
- [.github/cross-linux-riscv64/Dockerfile](.github/cross-linux-riscv64/Dockerfile)
- [.github/cross-linux-riscv64/config.toml](.github/cross-linux-riscv64/config.toml)
- [.github/s3-cache-cleanup.py](.github/s3-cache-cleanup.py)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cache-bucket-cleanup.yaml](.github/workflows/cache-bucket-cleanup.yaml)
- [.github/workflows/check-public-api.yaml](.github/workflows/check-public-api.yaml)
- [.github/workflows/cloudcompiler.yaml](.github/workflows/cloudcompiler.yaml)
- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/wasmer-config.yaml](.github/workflows/wasmer-config.yaml)
- [Makefile](Makefile)

</details>



This page documents Wasmer's continuous integration, deployment infrastructure, and testing framework. The CI/CD system orchestrates building, testing, and releasing Wasmer across multiple platforms, architectures, and compiler backends. The testing framework validates WebAssembly runtime correctness through a multi-stage pipeline executed by GitHub Actions.

## CI/CD Infrastructure Overview

Wasmer's CI/CD infrastructure is built on GitHub Actions with custom S3-based caching via Cloudflare R2. The Makefile orchestrates all build and test operations, supporting both local development and CI environments. The system handles multi-platform builds, cross-compilation, and a 7-stage testing pipeline.

**CI/CD Pipeline Architecture**

```mermaid
flowchart TB
    subgraph "GitHub Actions Workflows"
        A["test.yaml<br/>Main Testing"]
        B["build.yml<br/>Release Builds"]
        C["benchmark.yaml<br/>Performance Tracking"]
        D["documentation.yaml<br/>API Docs"]
    end
    
    subgraph "Build Orchestration"
        E["Makefile<br/>70+ Crates"]
        F["Cargo Features<br/>Compiler Selection"]
    end
    
    subgraph "Testing Pipeline"
        G["Stage 0: test-stage-0-wast<br/>WAST Spec Tests"]
        H["Stage 1: test-stage-1-test-all<br/>Workspace Tests"]
        I["Stage 2-3: Compiler No-std"]
        J["Stage 4: test-stage-4-wasmer-cli<br/>CLI Tests"]
        K["Stage 5-6: Examples"]
        L["Stage 7: test-stage-7-capi-integration-tests<br/>C-API Tests"]
    end
    
    subgraph "Cross-Compilation"
        M["Docker: RISC-V"]
        N["Docker: AArch64"]
        O["Zig CC: Windows"]
    end
    
    subgraph "Caching"
        P["Cloudflare R2<br/>S3 Compatible"]
        Q["whywaita/actions-cache-s3@v2"]
    end
    
    A --> E
    B --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    
    E --> M
    E --> N
    E --> O
    
    A --> Q
    Q --> P
```

Sources: [.github/workflows/test.yaml:1-60](), [.github/workflows/build.yml:1-50](), [Makefile:1-100](), [Makefile:628-660]()

## GitHub Actions Workflows

Wasmer uses multiple GitHub Actions workflows to automate different aspects of the CI/CD pipeline:

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `test.yaml` | Main testing across all platforms and compilers | Push to main, PRs, manual |
| `build.yml` | Release builds for all platforms | Tags, release branches |
| `benchmark.yaml` | Performance benchmarking | Push to benchmark branch |
| `documentation.yaml` | Generate and publish API docs | Push to main (lib/ changes) |
| `cloudcompiler.yaml` | Build and publish cloudcompiler.wasm | Release tags |
| `wasmer-config.yaml` | Dedicated tests for wasmer-config crate | Push, PRs |
| `check-public-api.yaml` | API compatibility checking | Manual trigger |
| `cache-bucket-cleanup.yaml` | Clean old cache artifacts | Daily cron |

### Main Test Workflow (test.yaml)

The `test.yaml` workflow is the primary quality gate, running a comprehensive test matrix across platforms, architectures, and compiler backends.

**Test Matrix Configuration**

```mermaid
graph TB
    subgraph "Platform Matrix"
        P1["linux-x64<br/>ubuntu-22.04"]
        P2["linux-arm64<br/>ubuntu-22.04-arm"]
        P3["linux-riscv64<br/>Docker"]
        P4["macos-x64<br/>macos-15-intel"]
        P5["macos-arm<br/>depot-macos-14"]
        P6["windows-x64<br/>windows-2022"]
        P7["linux-musl<br/>alpine:edge"]
    end
    
    subgraph "Compiler Backends"
        C1["cranelift-universal"]
        C2["llvm-universal"]
        C3["singlepass-universal"]
        C4["v8-default"]
        C5["wamr-default"]
        C6["wasmi-default"]
    end
    
    subgraph "Test Jobs"
        T1["lint"]
        T2["test_nodejs"]
        T3["test_wasi_fyi"]
        T4["test_wasix"]
        T5["test_build_jsc"]
        T6["test_interpreter_api"]
        T7["build"]
    end
    
    P1 & P2 & P3 & P4 & P5 & P6 & P7 --> T7
    C1 & C2 & C3 --> T7
    C4 & C5 & C6 --> T6
```

The workflow runs approximately 50+ concurrent jobs testing different combinations of platforms and compilers. Jobs use custom S3-compatible caching via Cloudflare R2 to speed up builds.

Sources: [.github/workflows/test.yaml:33-650](), [.github/workflows/test.yaml:509-800]()

### Build Workflow (build.yml)

The `build.yml` workflow creates release artifacts for distribution. It runs on release tags and produces native binaries for all supported platforms.

**Build Job Matrix**

| Build Target | OS | LLVM URL | Special Features |
|--------------|----|-----------|--------------------|
| `linux-arm64` | ubuntu-22.04-arm | llvm-linux-aarch64.tar.xz | V8, WASMI, WAMR |
| `linux-x64` | ubuntu-22.04 | llvm-linux-amd64.tar.xz | V8, WASMI, WAMR |
| `macos-x64` | macos-15-intel | llvm-darwin-amd64.tar.xz | V8, WASMI, WAMR |
| `macos-arm64` | depot-macos-14 | llvm-darwin-aarch64.tar.xz | V8, WASMI, WAMR |
| `windows-x64` | windows-2022 | llvm-windows-amd64.tar.xz | WASMI |
| `windows-gnu` | ubuntu-22.04 | None | xwin for SDK |
| `linux-riscv64` | ubuntu-22.04 | None | Docker cross-compile |

Each build job produces:
1. `wasmer` CLI binary
2. C-API shared libraries (`libwasmer.so`, `libwasmer.dylib`, `wasmer.dll`)
3. C-API static libraries
4. Header files (`wasmer.h`, `wasm.h`)
5. Minimal headless binary (`wasmer-headless`)

Sources: [.github/workflows/build.yml:41-293](), [.github/workflows/build.yml:295-366]()

## Testing Approach and Philosophy

Wasmer employs a multi-layered testing approach validating:

1. **WebAssembly Spec Compliance**: Official test suite conformance
2. **Compiler Backend Correctness**: Per-backend validation
3. **Platform Compatibility**: Cross-platform verification
4. **WASI/WASIX Implementation**: System interface testing
5. **API Stability**: Rust, C, and language binding APIs

```mermaid
graph TD
    A["Test Layers"] --> B["Spec Tests<br/>WAST Files"]
    A --> C["Compiler Tests<br/>Per Backend"]
    A --> D["Integration Tests<br/>CLI & Examples"]
    A --> E["API Tests<br/>Rust & C APIs"]
    A --> F["WASI Tests<br/>System Interface"]
    
    B --> B1["WebAssembly Core"]
    B --> B2["SIMD Proposal"]
    B --> B3["Multi-value"]
    B --> B4["Reference Types"]
    
    C --> C1["cranelift-universal"]
    C --> C2["llvm-universal"]
    C --> C3["singlepass-universal"]
    
    E --> E1["wasmer crate"]
    E --> E2["wasmer-c-api"]
    
    F --> F1["wasi-fyi"]
    F --> F2["wasix"]
```

Sources: [Makefile:628-660](), [tests/compilers/main.rs:1-21]()

## Seven-Stage Testing Pipeline

The Makefile defines a seven-stage testing pipeline that progressively validates different aspects of the system. Each stage builds on the previous stages to ensure comprehensive coverage.

**Testing Pipeline Stages**

```mermaid
flowchart LR
    S0["Stage 0<br/>test-stage-0-wast<br/>Compiler Validation"]
    S1["Stage 1<br/>test-stage-1-test-all<br/>Package Tests"]
    S2["Stage 2<br/>test-stage-2-test-compiler-cranelift-nostd"]
    S3["Stage 3<br/>test-stage-3-test-compiler-singlepass-nostd"]
    S4["Stage 4<br/>test-stage-4-wasmer-cli<br/>CLI Tests"]
    S5["Stage 5<br/>test-stage-5-test-examples"]
    S6["Stage 6<br/>test-stage-6-test-examples-release"]
    S7["Stage 7<br/>test-stage-7-capi-integration-tests"]
    
    S0 --> S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7
```

### Stage 0: WAST Spec Tests

Validates all enabled compiler backends against the WebAssembly specification using `.wast` test files. This stage does not use `nextest` to ensure tests run in the same process.

**Command**: `make test-stage-0-wast`
**Implementation**: `cargo test --release $(compiler_features) --locked`

Sources: [Makefile:629-630]()

### Stage 1: Workspace Package Tests

Runs all workspace crate tests excluding C-API, CLI, and integration test packages. Uses `cargo nextest` for parallel execution and also runs doc tests separately.

**Command**: `make test-stage-1-test-all`
**Excludes**: `wasmer-c-api`, `wasmer-cli`, `wasmer-integration-tests-cli`, `wasmer-integration-tests-ios`, `wasmer-swift`, `wasmer-c-api-test-runner`, `wasmer-capi-examples-runner`
**Implementation**: 
```
cargo nextest run --workspace --release $(exclude_tests) $(compiler_features) --features experimental-async
cargo test --doc --workspace --release $(exclude_tests) $(compiler_features) --features experimental-async
```

Sources: [Makefile:633-635](), [Makefile:176-180]()

### Stage 2-3: Compiler No-std Tests

Tests compiler backends with `no_default_features` and only the `std` feature to verify they work without standard library dependencies.

**Stage 2**: `cargo test --manifest-path lib/compiler-cranelift/Cargo.toml --release --no-default-features --features=std`
**Stage 3**: `cargo test --manifest-path lib/compiler-singlepass/Cargo.toml --release --no-default-features --features=std`

Sources: [Makefile:636-639]()

### Stage 4: CLI and Virtual-FS Tests

Tests the CLI crate and virtual filesystem implementation.

**Command**: `make test-stage-4-wasmer-cli`
**Implementation**:
```
cargo test --manifest-path lib/virtual-fs/Cargo.toml --release
cargo test --manifest-path lib/cli/Cargo.toml $(compiler_features) --release
```

Sources: [Makefile:640-642]()

### Stage 5-6: Example Tests

Runs example code in both debug and release mode to ensure examples work correctly.

**Stage 5**: `cargo test $(compiler_features) --features wasi --examples`
**Stage 6**: `cargo test --release $(compiler_features) --features wasi --examples`

Sources: [Makefile:645-648]()

### Stage 7: C-API Integration Tests

Runs C-API tests including both unit tests and example programs.

**Command**: `make test-stage-7-capi-integration-tests`
**Implementation**:
```
cargo test --release --package wasmer-c-api-test-runner
cargo test --release --package wasmer-capi-examples-runner
```

These test runners compile and execute C programs that link against the Wasmer C-API.

Sources: [Makefile:650-652]()

## Test Generation System

Wasmer employs a sophisticated build-time test generation system that creates test cases from WebAssembly specifications and custom test files.

### Build-Time Test Generation

During the build process, the `build.rs` script automatically generates test code by processing WebAssembly spec test files (`.wast` files) and WASI test cases.

```mermaid
flowchart LR
    A["build.rs"] --> B["Testsuite Generator"]
    B --> C{{"Test Types"}}
    C --> D["Spec Tests"]
    C --> E["WASI Tests"]
    
    D --> F["WebAssembly Core Tests"]
    D --> G["SIMD Proposal Tests"]
    D --> H["Multi-value Proposal Tests"]
    D --> I["Threads Proposal Tests"]
    D --> J["Exception Handling Tests"]
    
    E --> K["WASI Snapshot1 Tests"]
    E --> L["WASI Unstable Tests"]
    E --> M["WASI Nightly Tests"]
    
    B --> N["generated_spectests.rs"]
    B --> O["generated_wasitests.rs"]
```

The generated code utilizes Rust's test framework to create organized test modules by compiler, test type, and filesystem backend (for WASI tests).

Sources: [build.rs:16-90](), [tests/compilers/wast.rs:1-80]()

## Core Test Types

### 1. WebAssembly Spec Tests (WAST)

The WAST tests validate Wasmer's conformance to the WebAssembly specification using the official test suite. These tests ensure that Wasmer behaves according to the standard for all WebAssembly instructions and features.

```rust
// Example of a generated spec test:
#[test]
fn spec_test_name() -> anyhow::Result<()> {
    crate::run_wast("tests/spectests/test_name.wast", "compiler_name", WasiFileSystemKind::Kind)
}
```

The WAST runner (`Wast` struct) provides a sophisticated framework for executing tests from `.wast` files, which include:

- Module instantiation tests
- Function invocation tests
- Assertions about function return values
- Trap testing
- Stack overflow testing

Sources: [tests/lib/wast/src/wast.rs:16-79](), [tests/compilers/wast.rs:19-80]()

### 2. Compiler Tests

These tests verify that each compiler backend (Cranelift, LLVM, Singlepass) correctly compiles and executes WebAssembly modules.

```mermaid
flowchart TD
    A["Compiler Tests"] --> B["Cranelift Tests"]
    A --> C["LLVM Tests"]
    A --> D["Singlepass Tests"]
    
    B & C & D --> E["Function Compilation"]
    B & C & D --> F["Memory Operations"]
    B & C & D --> G["Import/Export"]
    B & C & D --> H["Trap Handling"]
    B & C & D --> I["Multi-value Returns"]
    B & C & D --> J["SIMD Instructions"]
```

The `compiler_test` macro in the codebase automatically runs tests against all available compiler backends.

Sources: [tests/compilers/main.rs:1-26](), [tests/compilers/traps.rs:1-80](), [tests/ignores.txt:1-37]()

### 3. API Tests

These tests verify the correctness of Wasmer's public APIs, including function calls, memory manipulation, table operations, and more.

The `universal_test` macro enables cross-platform testing that works in both native and WebAssembly environments:

```rust
#[universal_test]
fn test_name() -> Result<(), String> {
    // Test code that works in both native and browser environments
}
```

Sources: [lib/api/tests/externals.rs:1-60](), [lib/api/tests/module.rs:1-30](), [lib/api/tests/reference_types.rs:1-64](), [lib/api/macro-wasmer-universal-test/src/lib.rs:1-10]()

### 4. WASI Tests

WASI tests verify Wasmer's implementation of the WebAssembly System Interface, covering file I/O, environment variables, randomness, clocks, and other system capabilities.

```mermaid
flowchart TD
    A["WASI Tests"] --> B["File System Tests"]
    A --> C["Environment Tests"]
    A --> D["Clock Tests"]
    A --> E["Random Tests"]
    
    B --> B1["Host FS"]
    B --> B2["Memory FS"]
    B --> B3["Temp FS"]
    
    F["WASI Versions"] --> G["Snapshot1"]
    F["WASI Versions"] --> H["Unstable"]
    F["WASI Versions"] --> I["Nightly"]
    
    B1 & B2 & B3 -.- G & H & I
```

WASI tests are run with different filesystem backends to ensure compatibility with various usage patterns.

Sources: [tests/ignores.txt:91-253](), [build.rs:76-114]()

## Cross-Compilation Infrastructure

Wasmer supports extensive cross-compilation for architectures and platforms not easily testable in CI. The cross-compilation setup uses Docker containers with custom toolchains.

### RISC-V Cross-Compilation

The RISC-V build uses a custom Docker container with the `riscv64-linux-gnu` toolchain.

**Dockerfile Architecture**

```mermaid
graph TD
    A["Dockerfile<br/>.github/cross-linux-riscv64/Dockerfile"]
    B["Base: debian:stable"]
    C["Install Tools<br/>curl, ca-certificates, gnupg"]
    D["Install Rust 1.91<br/>rustup"]
    E["Install Docker<br/>install_docker.sh"]
    F["Install Cross Toolchain<br/>gcc-riscv64-linux-gnu<br/>g++-riscv64-linux-gnu<br/>qemu-user-static"]
    G["Build OpenSSL<br/>build_openssl.sh<br/>for RISC-V target"]
    H["Install cargo-nextest"]
    I["Configure Environment<br/>CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER<br/>QEMU_LD_PREFIX<br/>PKG_CONFIG_PATH"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Environment Variables**:
- `CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER=riscv64-linux-gnu-gcc`
- `CROSS_SYSROOT=/usr/riscv64-linux-gnu`
- `QEMU_LD_PREFIX=/usr/riscv64-linux-gnu`
- `RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_INCLUDE_DIR=/openssl_riscv64/include`
- `RISCV64GC_UNKNOWN_LINUX_GNU_OPENSSL_LIB_DIR=/openssl_riscv64/lib`

**Build Command**:
```bash
docker run -v ${GITHUB_WORKSPACE}:/project -w /project wasmer/riscv64 cargo build --target riscv64gc-unknown-linux-gnu
```

Sources: [.github/cross-linux-riscv64/Dockerfile:1-77](), [.github/workflows/test.yaml:441-507](), [.github/workflows/build.yml:438-506]()

### Windows-GNU Cross-Compilation with xwin

For Windows targets without MSVC, Wasmer uses the `xwin` tool to extract Windows SDK libraries and cross-compile from Linux.

**xwin Workflow**

```mermaid
flowchart TD
    A["Clone xwin repo<br/>github.com/wasmerio/xwin"]
    B["Build xwin<br/>cargo build --release"]
    C["Download Windows SDK<br/>xwin splat --output /tmp/xwindownload"]
    D["Extract Required Libraries<br/>WS2_32.lib<br/>KERNEL32.lib<br/>BCRYPT.lib<br/>ADVAPI32.lib<br/>USERENV.lib"]
    E["Copy to package/winsdk/"]
    F["Build with mingw-w64<br/>x86_64-pc-windows-gnu target"]
    
    A --> B --> C --> D --> E --> F
```

The extracted Windows SDK libraries are then used by the MinGW linker for Windows cross-compilation.

Sources: [.github/workflows/test.yaml:668-690](), [.github/workflows/build.yml:314-335]()

## Build Matrix and Compiler Detection

The Makefile implements intelligent compiler detection based on platform and architecture capabilities.

### Compiler Matrix

The Makefile defines which compilers work on which platforms:

| Compiler | Platforms | Architectures | Notes |
|----------|-----------|---------------|-------|
| **Cranelift** | Linux, Darwin, Windows, FreeBSD | amd64, aarch64, riscv64 | Works everywhere except loongarch64 |
| **LLVM** | Linux, Darwin, Windows, FreeBSD | amd64, aarch64, riscv64, loongarch64 | Requires LLVM 21 |
| **Singlepass** | Linux, Darwin, Windows, FreeBSD | amd64, aarch64 | Fast compilation, limited arch support |
| **V8** | All | amd64, aarch64 | Optional, via ENABLE_V8=1 |
| **WAMR** | All | amd64, aarch64 | Optional, via ENABLE_WAMR=1 |
| **wasmi** | All | All | Pure Rust interpreter |

**Compiler Auto-Detection Logic**:

The Makefile automatically enables compilers based on the host platform:

1. **Cranelift**: Always enabled unless `ENABLE_CRANELIFT=0`
2. **LLVM**: Enabled if `llvm-config-21` or `llvm-config` is found with version 21
3. **Singlepass**: Enabled on Linux/Darwin/FreeBSD/Windows for amd64, and Linux/Darwin for aarch64
4. **V8/WAMR/wasmi**: Only enabled with explicit environment variable

Sources: [Makefile:9-34](), [Makefile:114-272]()

### Cargo Feature Configuration

The Makefile constructs Cargo feature flags from enabled compilers:

```makefile
compiler_features := --features $(subst $(space),$(comma),$(compilers)),wasmer-artifact-create,static-artifact-create,wasmer-artifact-load,static-artifact-load
```

For C-API builds, LLVM and Singlepass are excluded:
```makefile
capi_compiler_features := --features $(subst $(space),$(comma),$(filter-out llvm, $(compilers))),wasmer-artifact-create,...
capi_compilers_engines_exclude += llvm-universal singlepass-universal
```

Sources: [Makefile:337-356]()

## Caching Strategy

Wasmer uses a custom S3-compatible caching system via Cloudflare R2 to significantly speed up CI builds.

### S3 Cache Implementation

**Cache Action**: `whywaita/actions-cache-s3@v2`

**Configuration**:
```yaml
- uses: whywaita/actions-cache-s3@v2
  with:
    path: |
      ~/.cargo/*
      ./target/*
    key: cache-v${{ env.S3_CACHE_VERSION }}-${{ github.repository }}-${{ runner.os }}-${{ hashFiles('Cargo.lock') }}-wasmer-make-build-wasmer
    aws-s3-bucket: wasmer-rust-artifacts-cache
    aws-access-key-id: ${{ secrets.CLOUDFLARE_ARTIFACTS_CACHE_ACCESS_TOKEN }}
    aws-secret-access-key: ${{ secrets.CLOUDFLARE_ARTIFACTS_CACHE_ACCESS_KEY }}
    aws-region: auto
    aws-endpoint: https://1541b1e8a3fc6ad155ce67ef38899700.r2.cloudflarestorage.com
    aws-s3-bucket-endpoint: false
    aws-s3-force-path-style: true
```

The cache key includes:
- Cache version (for cache invalidation)
- Repository name
- Operating system
- Hash of `Cargo.lock`
- Specific build target

Sources: [.github/workflows/test.yaml:78-92](), [.github/workflows/test.yaml:724-738]()

### Cache Cleanup

A scheduled workflow runs daily to clean up old cache artifacts:

**Cleanup Process**:
1. Runs daily via cron (`0 3 * * *`)
2. Uses boto3 Python library
3. Deletes objects older than 7 days
4. Connects to Cloudflare R2 endpoint

**Script**: `.github/s3-cache-cleanup.py`

```python
days_to_retain = 7
cutoff_date = (datetime.datetime.now() - datetime.timedelta(days=days_to_retain))
# Iterate through bucket and delete old objects
```

Sources: [.github/workflows/cache-bucket-cleanup.yaml:1-32](), [.github/s3-cache-cleanup.py:1-45]()

## Platform-Specific Considerations

### Linux

- Uses `apt-get` for dependencies
- LLVM installed via custom builds from `wasmerio/llvm-custom-builds`
- Supports glibc and musl variants
- Alpine edge container for musl builds

Sources: [.github/workflows/test.yaml:67-77](), [.github/workflows/build.yml:115-132]()

### macOS

- Uses Homebrew for dependencies (`ninja`, `automake`, `gnu-tar`)
- Intel builds use `macos-15-intel` runners
- ARM builds use `depot-macos-14` runners
- Requires `RUSTFLAGS=-L/opt/homebrew/lib` for ARM builds

Sources: [.github/workflows/test.yaml:634-640](), [.github/workflows/build.yml:132-151]()

### Windows

- Uses `ilammy/msvc-dev-cmd@v1` for MSVC setup
- Deletes `/usr/bin/link.exe` to avoid conflicts
- Choco installs `ninja`
- Windows-GNU builds use MinGW on Linux with xwin

Sources: [.github/workflows/test.yaml:651-657](), [.github/workflows/build.yml:152-154]()

## Test Matrix

The complete test matrix spans multiple dimensions:

| Dimension | Options |
|-----------|---------|
| **Compiler Backend** | Cranelift, LLVM, Singlepass, V8, WAMR, wasmi |
| **Platform** | Linux (glibc, musl), macOS (Intel, ARM), Windows (MSVC, GNU), FreeBSD |
| **Architecture** | x86_64, aarch64, riscv64, loongarch64 |
| **Features** | SIMD, Multi-value, Reference types, Bulk memory, Threads, Exception handling |
| **WASI** | wasi-fyi tests, wasix tests, different FS backends |
| **API** | Rust API, C API, JavaScript (via wasm-pack), Other language bindings |

**Test Job Distribution**:

```mermaid
graph TB
    subgraph "CI Matrix Jobs"
        J1["lint<br/>ubuntu-22.04"]
        J2["test_nodejs<br/>ubuntu-22.04"]
        J3["test_wasi_fyi<br/>ubuntu-22.04"]
        J4["test_wasix<br/>ubuntu-22.04"]
        J5["test_build_jsc<br/>ubuntu-22.04"]
        J6["test_interpreter_api<br/>linux-x64, macos-arm"]
        J7["test_build_docs_rs<br/>ubuntu-22.04"]
        J8["build_linux_riscv64<br/>Docker"]
        J9["build<br/>7 platforms x 5 build types"]
    end
    
    J9 --> P1["linux-x64: capi, wasmer, check, api-feats"]
    J9 --> P2["linux-arm64: capi, wasmer, check, api-feats"]
    J9 --> P3["macos-x64: capi, wasmer"]
    J9 --> P4["macos-arm: capi, wasmer"]
    J9 --> P5["windows-x64: capi, wasmer"]
    J9 --> P6["windows-gnu: check"]
    J9 --> P7["linux-musl: check"]
```

Sources: [.github/workflows/test.yaml:313-612](), [.github/workflows/test.yaml:509-800]()

## Running Tests Locally

### Command-Line Test Execution

The Makefile provides various targets for running tests:

```bash
# Run all tests (includes compilers, packages, examples)
make test

# Run specific test stages
make test-stage-0-wast                    # WAST spec tests
make test-stage-1-test-all                # Workspace tests
make test-stage-2-test-compiler-cranelift-nostd
make test-stage-3-test-compiler-singlepass-nostd
make test-stage-4-wasmer-cli              # CLI tests
make test-stage-5-test-examples           # Examples (debug)
make test-stage-6-test-examples-release   # Examples (release)
make test-stage-7-capi-integration-tests  # C-API tests

# Run tests by compiler
make test-compilers       # All compiler tests
make test-cranelift       # Cranelift-specific
make test-llvm            # LLVM-specific
make test-singlepass      # Singlepass-specific

# Run specialized tests
make test-wasi            # WASI implementation tests
make test-wasi-fyi        # WASI-FYI test suite
make test-wasix           # WASIX tests
make test-js              # JavaScript API tests
make test-v8              # V8 backend tests
make test-wamr            # WAMR backend tests
make test-wasmi           # wasmi backend tests

# Run C-API tests
make test-capi            # Build C-API first, then test
make test-capi-ci         # C-API tests without build step
```

### Controlling Compiler Selection

Override which compilers are enabled:

```bash
# Force enable/disable specific compilers
ENABLE_CRANELIFT=1 make test
ENABLE_LLVM=0 make test
ENABLE_SINGLEPASS=1 make test

# Enable interpreter backends
ENABLE_V8=1 make build-wasmer
ENABLE_WAMR=1 make build-wasmer
ENABLE_WASMI=1 make build-wasmer
```

Sources: [Makefile:654-726]()

### Test Ignores

Some tests are excluded for certain configurations due to known limitations or platform-specific issues. These exclusions are managed in the `tests/ignores.txt` file:

```
# Example ignores from tests/ignores.txt:
# Singlepass doesn't support SIMD
singlepass spec::simd

# Cranelift doesn't support exception handling
cranelift spec::exception_handling

# Windows doesn't support exception handling
windows spec::exception_handling

# LLVM on Linux arm64 has specific issues
llvm::universal spec::proposals::threads::atomic on linux-aarch64
```

The ignore system supports:
- Compiler-specific ignores: `singlepass`, `cranelift`, `llvm`
- Platform-specific ignores: `windows`, `linux`, `darwin`
- Combined ignores: `llvm::universal on linux-aarch64`
- Test path patterns: `spec::proposals::threads::*`

Sources: [tests/ignores.txt:1-253]()

## Additional Workflows

### Documentation Publishing

The `documentation.yaml` workflow builds and publishes API documentation to GitHub Pages whenever changes are pushed to `lib/` on the main branch.

**Process**:
1. Install LLVM 21
2. Run `make package-docs` to build documentation
3. Publish to `gh-pages` branch using `peaceiris/actions-gh-pages@v3`

Sources: [.github/workflows/documentation.yaml:1-42]()

### Benchmark Tracking

The `benchmark.yaml` workflow runs performance benchmarks and uploads results to a tracking service.

**Process**:
1. Install LLVM 10
2. Run `make bench`
3. Clone `wasmer-bench` repository
4. Upload metrics using `codespeed-client`

Sources: [.github/workflows/benchmark.yaml:1-75]()

### CloudCompiler Release

The `cloudcompiler.yaml` workflow builds and publishes the `cloudcompiler.wasm` artifact to the WAPM registry on release tags.

**Process**:
1. Build `wasmer-compiler` for `wasm32-wasip1` target
2. Generate `wasmer.toml` manifest
3. Publish to `registry.wapm.dev` using `wasmerio/wapm-publish@v1`

Sources: [.github/workflows/cloudcompiler.yaml:1-80]()

### Public API Checking

The `check-public-api.yaml` workflow compares the public API between versions to detect breaking changes.

**Process**:
1. Install `cargo-public-api`
2. Generate diff between versions
3. Upload diff report as artifact

Sources: [.github/workflows/check-public-api.yaml:1-48]()

## Quality Assurance Process

Wasmer's QA process ensures code quality through multiple gates:

### Pre-Merge Checks

All pull requests must pass:
1. **Linting**: `make lint` runs rustfmt and clippy on all code
2. **Type checking**: `make check` verifies compilation
3. **Full test suite**: All 7 test stages on primary platforms
4. **C-API tests**: Both unit tests and integration examples
5. **Format verification**: `cargo fmt --check` ensures consistent style

### Platform-Specific Testing

Each platform has tailored test requirements:

| Platform | Required Tests | Optional Tests |
|----------|----------------|----------------|
| **linux-x64** | Stages 0-7, all compilers | V8, WAMR, wasmi |
| **linux-arm64** | Stages 0-7, Cranelift, LLVM | V8, WAMR, wasmi |
| **linux-riscv64** | Stage 0 (WAST), Cranelift only | - |
| **macos-x64** | Stages 0-7, all compilers | V8 |
| **macos-arm** | Stages 0-7, all compilers | V8 |
| **windows-x64** | Stages 0-7, Cranelift, Singlepass | - |
| **windows-gnu** | Build verification only | - |

### Release Process

The release workflow (`build.yml`) triggers on version tags matching `[0-9]+.[0-9]+.[0-9]+*`:

1. **Build Phase**: All platforms build artifacts in parallel
2. **Packaging**: Create distribution tarballs with binaries, libraries, and headers
3. **Release Creation**: Draft GitHub release with all artifacts
4. **Asset Upload**: Attach platform-specific archives to release

The release job only runs when:
- `DOING_RELEASE == '1'` (version tag detected)
- Not a pull request
- Or manual workflow dispatch with `release` input

Sources: [.github/workflows/build.yml:508-609]()

## Custom Testing Tools

### Universal Test Macro

The `universal_test` macro simplifies writing tests that work across all platforms, including JavaScript environments when compiling to WebAssembly:

```rust
#[universal_test]
fn test_functionality() -> Result<(), String> {
    let mut store = Store::default();
    // Test code that works in both native and browser contexts
    Ok(())
}
```

This macro conditionally compiles tests to be compatible with both the standard Rust test framework and `wasm-bindgen-test` for browser testing.

Sources: [lib/api/macro-wasmer-universal-test/src/lib.rs:1-10](), [lib/api/tests/externals.rs:1-20]()

### Compiler Test Macro

The `compiler_test` macro expands a single test to run against all enabled compiler backends:

```rust
#[compiler_test(imports)]
fn dynamic_function(config: crate::Config) -> Result<()> {
    let mut store = config.store();
    // Test implementation that will run with all backends
}
```

This approach reduces test duplication while ensuring features work consistently across backends.

Sources: [tests/compilers/imports.rs:54-91]()

## Conclusion

Wasmer's testing framework is critical to maintaining compatibility with the WebAssembly specification while supporting multiple platforms, architectures, and compiler backends. The combination of automated test generation, comprehensive test coverage, and continuous integration ensures that Wasmer remains a reliable and high-performance WebAssembly runtime.

---

# Page: Cross-Compilation

# Cross-Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cross-linux-aarch64/Dockerfile](.github/cross-linux-aarch64/Dockerfile)
- [.github/cross-linux-riscv64/Dockerfile](.github/cross-linux-riscv64/Dockerfile)
- [.github/cross-linux-riscv64/config.toml](.github/cross-linux-riscv64/config.toml)
- [.github/s3-cache-cleanup.py](.github/s3-cache-cleanup.py)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cache-bucket-cleanup.yaml](.github/workflows/cache-bucket-cleanup.yaml)
- [.github/workflows/check-public-api.yaml](.github/workflows/check-public-api.yaml)
- [.github/workflows/cloudcompiler.yaml](.github/workflows/cloudcompiler.yaml)
- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/wasmer-config.yaml](.github/workflows/wasmer-config.yaml)
- [Makefile](Makefile)

</details>



This document describes how to cross-compile WebAssembly modules into native executables for different target platforms using the Wasmer CLI. For information about compiling WebAssembly to native objects without producing executables, see [Native Object Compilation](#5.2).

## Overview

Wasmer's cross-compilation capabilities allow you to take WebAssembly modules and compile them into standalone native executables for various target platforms, regardless of your host system. This enables creating portable applications that run natively across different architectures and operating systems.

```mermaid
graph TD
    subgraph "Cross-Compilation Flow"
        WASM["WebAssembly Module (.wasm)"] --> |"wasmer create-exe"| CompileProcess
        WEBC["WebAssembly Container (.webc)"] --> |"wasmer create-exe"| CompileProcess
        
        subgraph CompileProcess["Compilation Process"]
            Obj["Object File Generation"]
            Header["Header File Generation"] 
            Link["Platform-Specific Linking"]
        end
        
        CompileProcess --> NativeExe["Native Executable"]
    end
    
    subgraph "Target Definition"
        Triple["Target Triple"] --> Arch["Architecture"]
        Triple --> OS["Operating System"]
        Triple --> ABI["ABI (e.g., gnu, musl)"]
        CPU["CPU Features"] --> CompileProcess
        Triple --> CompileProcess
    end
```

Sources: [lib/cli/src/commands/create_exe.rs:36-107](), [Makefile:9-40]()

## Key Components

The cross-compilation system consists of several interconnected components:

```mermaid
flowchart LR
    CLI["wasmer create-exe Command"] --> CreateExe["CreateExe Component"]
    
    subgraph "Core Components"
        CreateExe --> CrossCompile["CrossCompile Setup"]
        CreateExe --> ObjGen["Object Generation"]
        CreateExe --> HeaderGen["Header Generation"]
        CrossCompile --> ZigToolchain["Zig Toolchain"]
    end
    
    subgraph "Supporting Systems"
        PrefixMap["Prefix Management"] <--> ObjGen
        CompilerBackend["Compiler Backend"] --> ObjGen
        RuntimeOptions["Runtime Options"] --> CreateExe
    end
    
    ZigToolchain --> NativeExe["Native Executable"]
    ObjGen --> NativeExe
    HeaderGen --> NativeExe
```

Sources: [lib/cli/src/commands/create_exe.rs:141-165](), [lib/cli/src/commands/create_exe.rs:201-314]()

### Target Specification

Wasmer uses the concept of a "target triple" to specify the compilation target, following the format `architecture-vendor-system-abi`. Common targets include:

- `x86_64-linux-gnu`: 64-bit x86 Linux with GNU libc
- `aarch64-linux-gnu`: 64-bit ARM Linux with GNU libc
- `x86_64-apple-darwin`: 64-bit x86 macOS
- `arm64-apple-darwin`: 64-bit ARM macOS (Apple Silicon)
- `x86_64-windows-gnu`: 64-bit x86 Windows with GNU libraries

The target can be further customized with specific CPU features using the `-m` flag.

Sources: [lib/cli/src/commands/create_exe.rs:70-82](), [Makefile:14-17]()

## Using Cross-Compilation

### Command Line Usage

The `create-exe` command takes a WebAssembly file and produces a native executable:

```
wasmer create-exe [OPTIONS] <FILE> -o <OUTPUT PATH>
```

#### Options

| Option | Description |
|--------|-------------|
| `--target <TRIPLE>` | Target triple for cross-compilation (default: host) |
| `-m <FEATURES>` | CPU features to enable (can be specified multiple times) |
| `-o <OUTPUT>` | Output file path |
| `-l, --libraries <LIBS>` | Additional libraries to link against |
| `--debug-dir <PATH>` | Directory for debugging output (optional) |
| `--precompiled-atom <PREFIX>` | Prefix for function names |
| `--zig-binary-path <PATH>` | Path to Zig compiler (default: uses Zig in PATH) |
| `--library-path <PATH>` | Path to libwasmer.a/wasmer.lib |
| `--tarball <PATH>` | Path to tarball containing necessary libraries |
| `--use-system-linker` | Use system linker instead of Zig |
| `--use-wasmer-release <VER>` | Specify Wasmer release version or URL for linking |

Sources: [lib/cli/src/commands/create_exe.rs:36-107](), [tests/integration/cli/tests/create_exe.rs:153-175]()

### Examples

Basic usage:

```bash
wasmer create-exe input.wasm -o output
```

Cross-compile for ARM Linux:

```bash
wasmer create-exe input.wasm --target aarch64-linux-gnu -o output
```

Cross-compile with specific CPU features:

```bash
wasmer create-exe input.wasm --target x86_64-linux-gnu -m SSE2 -m AVX -o output
```

Sources: [tests/integration/cli/tests/create_exe.rs:274-302]()

## Cross-Compilation Process

The cross-compilation process involves several stages:

```mermaid
flowchart TB
    Input["Input (.wasm/.webc)"] --> |"1. Parse"| Prepare["Prepare Directory"]
    Prepare --> |"2. Compile"| CompileAtoms["Compile Atoms to Objects"]
    CompileAtoms --> |"3. Extract"| ModuleInfo["Get Module Information"]
    ModuleInfo --> |"4. Generate"| Headers["Create Header Files"]
    Headers --> |"5. Link"| Output["Link Executable"]
    
    subgraph "Cross-Compilation Setup"
        XCompSetup["CrossCompileSetup"]
        XCompSetup -->|"Target"| Triple["Target Triple"]
        XCompSetup -->|"Compiler"| ZigPath["Zig Binary Path"]
        XCompSetup -->|"Libraries"| LibPath["Library Path"]
    end
    
    XCompSetup --> Output
```

Sources: [lib/cli/src/commands/create_exe.rs:201-314]()

### 1. Input Processing

Wasmer supports both regular WebAssembly files (`.wasm`) and packaged WebAssembly containers (`.webc` or `.wasmer`). For container formats with multiple atoms (compiled WebAssembly modules), you may need to specify which atom to compile.

Sources: [lib/cli/src/commands/create_exe.rs:261-284](), [lib/cli/src/commands/create_obj.rs:94-119]()

### 2. Object File Generation

The system generates object files for the target architecture using the appropriate compiler backend (Cranelift, LLVM, or Singlepass). 

Sources: [lib/cli/src/commands/create_exe.rs:417-456](), [lib/cli/src/commands/create_obj.rs:109-119]()

### 3. Header File Generation

C header files containing metadata about the WebAssembly module's imports, exports, and memory configuration are generated.

Sources: [lib/cli/src/commands/gen_c_header.rs:54-153](), [lib/cli/src/commands/create_exe.rs:288]()

### 4. Linking

The final stage links the generated object files with the appropriate libraries for the target platform using the Zig toolchain.

Sources: [lib/cli/src/commands/create_exe.rs:289-298]()

## Cross-Compilation Architecture

The architecture of the cross-compilation system integrates with Wasmer's compiler backends and runtime:

```mermaid
graph TD
    subgraph "Cross-Compilation CLI Interface"
        CreateExe["create-exe Command"]
        CreateObj["create-obj Command"]
        GenCHeader["gen-c-header Command"]
    end
    
    subgraph "Core Processing Modules"
        PrefixMap["PrefixMapCompilation"] 
        CrossCompile["CrossCompileSetup"]
        CompileAtoms["compile_atoms()"]
        LinkExe["link_exe_from_dir()"]
    end
    
    subgraph "Engine & Compiler"
        Engine["Engine"]
        Cranelift["Cranelift Backend"]
        LLVM["LLVM Backend"]
        Singlepass["Singlepass Backend"]
        
        Engine --> Cranelift
        Engine --> LLVM
        Engine --> Singlepass
    end
    
    CreateExe --> CrossCompile
    CreateExe --> CompileAtoms
    CreateExe --> LinkExe
    CreateObj --> CompileAtoms
    GenCHeader --> Engine
    CompileAtoms --> Engine
    PrefixMap --> CompileAtoms
```

Sources: [lib/cli/src/commands/create_exe.rs:201-314](), [Makefile:85-145]()

## Platform Support Matrix

Wasmer's cross-compilation capabilities are determined by a matrix of supported compiler backends, platforms, architectures, and libc implementations:

| Compiler | Supported Platforms | Supported Architectures |
|----------|---------------------|-------------------------|
| Cranelift | Linux, macOS, Windows | x86_64, aarch64 |
| LLVM | Linux, macOS, Windows | x86_64, aarch64, riscv64, loongarch64 |
| Singlepass | Linux, macOS, Windows | x86_64, aarch64 (except Windows) |

Sources: [Makefile:9-40](), [.github/workflows/build.yml:39-113]()

## Cross-Compilation Implementation

The cross-compilation system heavily relies on the Zig compiler as its cross-compilation toolchain. Zig provides built-in support for compiling to different targets and handles platform-specific linking details.

### Zig Toolchain Integration

Wasmer uses Zig to:
1. Link object files for different architectures
2. Include the correct standard libraries and system dependencies
3. Produce platform-specific executable formats

The `--zig-binary-path` option allows you to specify a custom Zig installation, or Wasmer will use the one in your PATH.

Sources: [lib/cli/src/commands/create_exe.rs:142-158](), [lib/cli/src/commands/create_exe.rs:225-231]()

### Platform-Specific Linking

Different platforms require different linking approaches:

- Windows executables link against `userenv`, `Ws2_32`, `advapi32`, and `bcrypt`
- Unix-based systems link against `dl`, `m`, and `pthread`

These are handled automatically during the linking process.

Sources: [lib/cli/src/commands/create_exe.rs:32-34]()

## CI/CD Integration

Wasmer's CI/CD pipelines test cross-compilation across multiple platforms and architectures to ensure compatibility:

```mermaid
flowchart LR
    GithubCI["GitHub Actions CI"] --> LinuxX64["Linux x86_64"]
    GithubCI --> LinuxARM64["Linux aarch64"]
    GithubCI --> MacOSX64["macOS x86_64"]
    GithubCI --> MacOSARM64["macOS arm64"]
    GithubCI --> WindowsX64["Windows x86_64"]
    GithubCI --> LinuxRISCV64["Linux riscv64"]

    subgraph "Cross-Compilation Tests"
        TestFlow["Test Flow"]
        TestFlow --> BuildWasmer["Build wasmer"]
        TestFlow --> BuildCAPI["Build C-API"]
        TestFlow --> TestPackages["Run Tests"]
        TestFlow --> CrossCompile["Test Cross-Compilation"]
    end
```

Sources: [.github/workflows/test.yaml:362-480](), [.github/workflows/build.yml:39-113]()

## Troubleshooting

Common issues with cross-compilation include:

1. **Missing libraries**: Use the `-l/--libraries` flag to include additional libraries if you encounter linker errors
2. **Incorrect target triple**: Ensure you're using a supported target triple format
3. **Zig installation issues**: Make sure Zig is properly installed or specify the path with `--zig-binary-path`
4. **Incompatible CPU features**: Some targets require specific CPU features (e.g., x86_64 requires SSE2)

Sources: [lib/cli/src/commands/create_exe.rs:190-198](), [lib/cli/src/commands/create_exe.rs:243-252]()

## Advanced Usage

### Prefix Mapping

The `--precompiled-atom` flag allows you to specify prefixes for function names in the generated object files. This is useful for avoiding symbol conflicts when linking multiple WebAssembly modules.

Sources: [lib/cli/src/commands/create_exe.rs:60-67](), [tests/integration/cli/tests/create_exe.rs:213-237]()

### Custom Library Paths

For advanced use cases, you can specify custom paths to the Wasmer libraries:

- `--library-path`: Direct path to `libwasmer.a` or `wasmer.lib`
- `--tarball`: Path to a tarball containing the necessary libraries
- `--use-wasmer-release`: Use a specific Wasmer release version or URL

Sources: [lib/cli/src/commands/create_exe.rs:86-88](), [lib/cli/src/commands/create_exe.rs:147-153]()

## Conclusion

Wasmer's cross-compilation features provide a powerful way to distribute WebAssembly applications as native executables across different platforms. By leveraging the Zig toolchain and Wasmer's compiler backends, developers can create truly portable applications without sacrificing performance or platform integration.

---

# Page: Package Ecosystem

# Package Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/backend-api/schema.graphql](lib/backend-api/schema.graphql)
- [lib/backend-api/src/query.rs](lib/backend-api/src/query.rs)
- [lib/backend-api/src/types.rs](lib/backend-api/src/types.rs)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/commands/app/create.rs](lib/cli/src/commands/app/create.rs)
- [lib/cli/src/commands/app/deploy.rs](lib/cli/src/commands/app/deploy.rs)
- [lib/cli/src/commands/app/info.rs](lib/cli/src/commands/app/info.rs)
- [lib/cli/src/commands/app/logs.rs](lib/cli/src/commands/app/logs.rs)
- [lib/cli/src/commands/app/purge_cache.rs](lib/cli/src/commands/app/purge_cache.rs)
- [lib/cli/src/commands/app/version/activate.rs](lib/cli/src/commands/app/version/activate.rs)
- [lib/cli/src/commands/container/unpack.rs](lib/cli/src/commands/container/unpack.rs)
- [lib/cli/src/commands/package/build.rs](lib/cli/src/commands/package/build.rs)
- [lib/cli/src/commands/package/common/macros.rs](lib/cli/src/commands/package/common/macros.rs)
- [lib/cli/src/commands/package/common/mod.rs](lib/cli/src/commands/package/common/mod.rs)
- [lib/cli/src/commands/package/common/wait.rs](lib/cli/src/commands/package/common/wait.rs)
- [lib/cli/src/commands/package/mod.rs](lib/cli/src/commands/package/mod.rs)
- [lib/cli/src/commands/package/publish.rs](lib/cli/src/commands/package/publish.rs)
- [lib/cli/src/commands/package/push.rs](lib/cli/src/commands/package/push.rs)
- [lib/cli/src/commands/package/tag.rs](lib/cli/src/commands/package/tag.rs)
- [lib/cli/src/commands/package/unpack.rs](lib/cli/src/commands/package/unpack.rs)
- [lib/cli/src/commands/ssh.rs](lib/cli/src/commands/ssh.rs)
- [lib/cli/src/edge_config.rs](lib/cli/src/edge_config.rs)
- [lib/cli/src/utils/mod.rs](lib/cli/src/utils/mod.rs)
- [lib/cli/src/utils/package_wizard/mod.rs](lib/cli/src/utils/package_wizard/mod.rs)
- [lib/cli/src/utils/prompts.rs](lib/cli/src/utils/prompts.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



The package ecosystem provides the infrastructure for building, publishing, and distributing WebAssembly packages in the Wasmer platform. It encompasses the WebC container format for packaging applications, the WAPM (WebAssembly Package Manager) registry for hosting packages, and CLI tooling for package management operations. This system enables developers to share and reuse WebAssembly modules as versioned, distributable artifacts.

For detailed information about the WebC container format structure, see [WebC Container Format](#8.1). For registry API integration and GraphQL operations, see [WAPM Registry Integration](#8.2).

## Package Structure and Identification

Wasmer packages use two primary identification mechanisms: content-addressable hashing and human-readable naming.

### Package Manifest

Every package is defined by a `wasmer.toml` manifest file that contains metadata, dependencies, and execution configuration.

```toml
[package]
name = "namespace/package-name"
version = "1.0.0"
description = "Package description"
license = "MIT"
```

The manifest is represented by the `Manifest` type in [lib/config/src/package/manifest.rs]() and loaded using `load_package_manifest()` in [lib/cli/src/utils/mod.rs:78-109]().

### Package Identification Schemes

| Identifier Type | Format | Example | Usage |
|----------------|--------|---------|-------|
| **Hash-based** | `sha256:[hash]` | `sha256:abc123...` | Content-addressable, immutable |
| **Named** | `namespace/name@version` | `wasmer/python@3.12.6` | Human-readable, versioned |
| **Named (latest)** | `namespace/name` | `wasmer/python` | Resolves to latest version |

The `PackageIdent` enum in `wasmer-config` represents these identification schemes [lib/config/src/package/ident.rs]().

**Sources:** [lib/cli/src/commands/package/publish.rs:1-122](), [lib/cli/src/utils/mod.rs:73-109](), [Cargo.toml:88-94]()

## Package Publishing Workflow

The package publishing process consists of three distinct phases: build, push, and tag.

### Publishing Flow Diagram

```mermaid
graph TB
    Start["Developer Workspace"]
    
    subgraph "Build Phase"
        Manifest["wasmer.toml<br/>Manifest"]
        Build["PackageBuild::execute()"]
        Validate["Validate Manifest"]
        Compile["Compile to WebC"]
        Hash["Calculate SHA256"]
        Webc["package.webc<br/>Container File"]
    end
    
    subgraph "Push Phase"
        PushCmd["PackagePush::push()"]
        GetSignedUrl["get_signed_url_for_package_upload()"]
        S3Upload["HTTP PUT to S3"]
        S3Storage["S3 Bucket<br/>Package Binary Storage"]
        ReleaseId["PackageWebc<br/>release_id"]
    end
    
    subgraph "Tag Phase"
        TagCmd["PackageTag::do_tag()"]
        TagMutation["tag_package_release<br/>GraphQL Mutation"]
        Registry["WAPM Registry<br/>GraphQL API"]
        PackageVersion["PackageVersion<br/>namespace/name@version"]
    end
    
    subgraph "Wait Phase"
        WaitCheck["wait_package()"]
        PollState["Poll PackageVersionState"]
        States["container: ready<br/>bindings: ready<br/>native_executables: ready"]
    end
    
    Start --> Manifest
    Manifest --> Build
    Build --> Validate
    Validate --> Compile
    Compile --> Hash
    Hash --> Webc
    
    Webc --> PushCmd
    PushCmd --> GetSignedUrl
    GetSignedUrl --> S3Upload
    S3Upload --> S3Storage
    S3Storage --> ReleaseId
    
    ReleaseId --> TagCmd
    TagCmd --> TagMutation
    TagMutation --> Registry
    Registry --> PackageVersion
    
    PackageVersion --> WaitCheck
    WaitCheck --> PollState
    PollState --> States
```

**Sources:** [lib/cli/src/commands/package/publish.rs:82-122](), [lib/cli/src/commands/package/push.rs:58-184](), [lib/cli/src/commands/package/tag.rs:151-254]()

### Build Phase

The build phase creates a WebC container from the package manifest and source files.

```mermaid
graph LR
    BuildCmd["PackageBuild"]
    LoadManifest["load_package_manifest()"]
    CreatePackage["Package::from_manifest()"]
    WriteWebc["write_webc()"]
    CalcHash["SHA256 Digest"]
    
    BuildCmd --> LoadManifest
    LoadManifest --> CreatePackage
    CreatePackage --> WriteWebc
    WriteWebc --> CalcHash
```

The build operation is implemented in `PackageBuild::execute()` [lib/cli/src/commands/package/build.rs:49-118](), which:

1. Loads the manifest from `wasmer.toml`
2. Constructs a `Package` object containing all files and metadata
3. Serializes to WebC format
4. Computes SHA256 hash for content addressing

**Sources:** [lib/cli/src/commands/package/build.rs:1-118](), [Cargo.toml:94]()

### Push Phase

The push phase uploads the package binary to S3 storage and registers it with the backend.

```mermaid
sequenceDiagram
    participant CLI as PackagePush
    participant API as WasmerClient
    participant Backend as Registry Backend
    participant S3 as S3 Storage
    
    CLI->>API: get_signed_url_for_package_upload(hash)
    API->>Backend: GraphQL Query
    Backend->>API: SignedUrl { url, method: "PUT" }
    
    CLI->>S3: HTTP PUT package.webc
    S3-->>CLI: 200 OK
    
    CLI->>API: push_package_release(namespace, signed_url)
    API->>Backend: GraphQL Mutation
    Backend->>Backend: Verify S3 upload
    Backend-->>API: PackageWebc { id, webc_url }
    API-->>CLI: (namespace, PackageHash)
```

Key implementation in [lib/cli/src/commands/package/push.rs:100-184]():

- **Namespace Resolution**: Determines package owner via `get_namespace()` [lib/cli/src/commands/package/push.rs:59-88]()
- **Signed URL**: Requests time-limited S3 upload URL via GraphQL [lib/backend-api/src/query.rs:880-909]()
- **Upload**: Transfers binary using `upload()` helper [lib/cli/src/commands/package/common/mod.rs:38-130]()
- **Registration**: Calls `push_package_release` mutation [lib/backend-api/src/types.rs:463-469]()

**Sources:** [lib/cli/src/commands/package/push.rs:58-184](), [lib/cli/src/commands/package/common/mod.rs:38-130](), [lib/backend-api/src/query.rs:880-909]()

### Tag Phase

The tag phase associates a human-readable version identifier with the uploaded package hash.

The `PackageTag::do_tag()` method [lib/cli/src/commands/package/tag.rs:151-254]() invokes the `tag_package_release` GraphQL mutation with:

| Field | Source | Description |
|-------|--------|-------------|
| `package_release_id` | Push phase | Registry ID of uploaded binary |
| `namespace` | CLI flag / manifest | Package owner |
| `name` | CLI flag / manifest | Package name |
| `version` | CLI flag / manifest | Semantic version |
| `manifest` | wasmer.toml | Full manifest as JSON |
| `description` | Manifest | Package description |
| `license` | Manifest | License identifier |
| `readme` | README.md | README contents |

The mutation definition is in [lib/backend-api/src/types.rs:493-498]().

**Sources:** [lib/cli/src/commands/package/tag.rs:151-254](), [lib/backend-api/src/types.rs:493-504]()

### Wait Phase

After publishing, packages undergo asynchronous processing to generate bindings and native executables.

```mermaid
stateDiagram-v2
    [*] --> Uploaded
    Uploaded --> ContainerProcessing: Backend ingests WebC
    ContainerProcessing --> ContainerReady: WebC validated
    ContainerReady --> BindingsGeneration: Generate language bindings
    BindingsGeneration --> BindingsReady: Python, JS, etc.
    BindingsReady --> NativeCompilation: Cross-compile to native
    NativeCompilation --> NativeReady: x64, ARM64, etc.
    NativeReady --> [*]
```

The `PublishWait` enum defines wait conditions [lib/cli/src/commands/package/common/wait.rs:5-12]():

- `None`: Return immediately after tagging
- `Container`: Wait for WebC validation
- `NativeExecutables`: Wait for cross-compilation
- `Bindings`: Wait for language binding generation
- `All`: Wait for all processing to complete

Implementation uses `wait_package()` [lib/cli/src/commands/package/common/wait.rs:52-177]() which polls `get_package_version()` [lib/backend-api/src/query.rs:921-935]() to check `PackageVersionState` [lib/backend-api/src/types.rs:1780-1792]().

**Sources:** [lib/cli/src/commands/package/common/wait.rs:1-177](), [lib/backend-api/src/query.rs:921-935]()

## Registry Architecture

The WAPM registry is a GraphQL-based service that manages package metadata, versions, and access control.

### Registry Components

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["wasmer CLI"]
        SDKs["Language SDKs"]
    end
    
    subgraph "API Layer"
        WasmerClient["WasmerClient<br/>lib/backend-api"]
        GraphQLQueries["GraphQL Operations"]
        AuthToken["Authentication Token"]
    end
    
    subgraph "Registry Backend"
        GraphQLAPI["GraphQL API<br/>schema.graphql"]
        
        subgraph "Mutations"
            PushRelease["push_package_release"]
            TagRelease["tag_package_release"]
            CreateSignedUrl["get_signed_url"]
        end
        
        subgraph "Queries"
            GetPackage["get_package"]
            GetPackageVersion["get_package_version"]
            GetPackageRelease["get_package_release"]
        end
    end
    
    subgraph "Storage Layer"
        S3["S3 Compatible Storage<br/>.webc binaries"]
        Database["PostgreSQL<br/>Metadata"]
    end
    
    CLI --> WasmerClient
    SDKs --> WasmerClient
    WasmerClient --> AuthToken
    WasmerClient --> GraphQLQueries
    
    GraphQLQueries --> GraphQLAPI
    
    GraphQLAPI --> PushRelease
    GraphQLAPI --> TagRelease
    GraphQLAPI --> CreateSignedUrl
    GraphQLAPI --> GetPackage
    GraphQLAPI --> GetPackageVersion
    GraphQLAPI --> GetPackageRelease
    
    PushRelease --> Database
    TagRelease --> Database
    GetPackage --> Database
    GetPackageVersion --> Database
    GetPackageRelease --> Database
    
    CreateSignedUrl --> S3
    PushRelease --> S3
```

**Sources:** [lib/backend-api/src/query.rs:1-1350](), [lib/backend-api/schema.graphql:1-100]()

### GraphQL Type System

The registry uses a rich GraphQL schema for package metadata:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Package` | Package entity | `id`, `package_name`, `namespace`, `last_version` |
| `PackageVersion` | Specific version | `id`, `version`, `created_at`, `distribution` |
| `PackageWebc` | Binary release | `id`, `webc_url`, `webc_sha256`, `tag` |
| `PackageDistribution` | Download info | `download_url`, `pirita_download_url`, `webc_version` |
| `WebcImage` | WebC metadata | `webc_url`, `webc_sha256`, `file_size`, `manifest` |

Type definitions are in [lib/backend-api/src/types.rs:140-213]().

### Authentication and Authorization

Package operations require authentication via API token:

1. Token stored in `$WASMER_DIR/wasmer.toml` via `wasmer login`
2. Sent in `Authorization: Bearer <token>` header
3. Backend validates and checks permissions via `viewer_can()` [lib/backend-api/src/types.rs:56-61]()

Permission checking for package publishing uses `OwnerAction::PublishPackage` [lib/backend-api/src/types.rs:64-67]().

**Sources:** [lib/backend-api/src/types.rs:56-213](), [lib/backend-api/schema.graphql:100-120]()

## Package Download and Resolution

Packages can be downloaded by hash or by name/version specifier.

### Download Resolution Flow

```mermaid
graph TD
    Input["Package Identifier"]
    
    CheckType{"Identifier Type?"}
    
    Hash["PackageHash<br/>sha256:..."]
    Named["NamedPackageIdent<br/>namespace/name@version"]
    
    GetRelease["get_package_release(hash)<br/>GraphQL Query"]
    GetVersion["get_package_version(name, version)<br/>GraphQL Query"]
    
    Distribution["PackageDistribution"]
    
    DownloadUrl["webc_url or<br/>pirita_download_url"]
    HttpGet["HTTP GET"]
    WebcFile["package.webc"]
    
    Input --> CheckType
    CheckType -->|Hash| Hash
    CheckType -->|Named| Named
    
    Hash --> GetRelease
    Named --> GetVersion
    
    GetRelease --> Distribution
    GetVersion --> Distribution
    
    Distribution --> DownloadUrl
    DownloadUrl --> HttpGet
    HttpGet --> WebcFile
```

The `fetch_webc_package()` function [lib/backend-api/src/query.rs:439-521]() implements download resolution:

- Hash-based: Queries `get_package_release` [lib/backend-api/src/query.rs:448-452]()
- Named: Queries `get_package_version` [lib/backend-api/src/query.rs:465-472]()
- Downloads from `webc_url` or constructs public URL

**Sources:** [lib/backend-api/src/query.rs:439-521](), [lib/backend-api/src/types.rs:413-435]()

## CLI Package Commands

The CLI provides a comprehensive set of package management commands.

### Command Summary

| Command | Module | Purpose |
|---------|--------|---------|
| `wasmer package build` | [lib/cli/src/commands/package/build.rs]() | Build WebC from manifest |
| `wasmer package publish` | [lib/cli/src/commands/package/publish.rs]() | Push and tag in one operation |
| `wasmer package push` | [lib/cli/src/commands/package/push.rs]() | Upload binary to registry |
| `wasmer package tag` | [lib/cli/src/commands/package/tag.rs]() | Tag existing hash with version |
| `wasmer package download` | [lib/cli/src/commands/package/download.rs]() | Download package locally |

### Publish Command Options

The `PackagePublish` struct [lib/cli/src/commands/package/publish.rs:20-79]() supports:

```bash
wasmer package publish [OPTIONS] [path]

Options:
  --namespace <namespace>     Override package namespace
  --name <name>              Override package name
  --version <version>        Override package version
  --bump                     Auto-increment patch version
  --no-validate              Skip validation
  --wait [<when>]            Wait for processing (none|container|bindings|all)
  --timeout <duration>       Query timeout (default: 5m)
  --non-interactive          No user prompts
  --dry-run                  Simulate without uploading
```

**Sources:** [lib/cli/src/commands/package/publish.rs:1-122](), [lib/cli/src/commands/package/build.rs:13-32]()

### Interactive Namespace Selection

When namespace is not specified, the CLI prompts the user to select from available namespaces:

```mermaid
sequenceDiagram
    participant CLI
    participant User
    participant API as WasmerClient
    
    CLI->>API: current_user_with_namespaces()
    API-->>CLI: UserWithNamespaces { namespaces: [...] }
    
    CLI->>User: prompt_for_namespace("Choose namespace...")
    User-->>CLI: Selected namespace
    
    CLI->>API: viewer_can(PublishPackage, namespace)
    API-->>CLI: true/false
    
    alt Has Permission
        CLI->>CLI: Proceed with publish
    else No Permission
        CLI->>User: Error: No permission
    end
```

Implementation in `prompt_for_namespace()` [lib/cli/src/utils/prompts.rs:75-122]() displays user namespaces from `GetCurrentUserWithNamespaces` query [lib/backend-api/src/types.rs:123-132]().

**Sources:** [lib/cli/src/utils/prompts.rs:75-122](), [lib/backend-api/src/types.rs:123-132](), [lib/cli/src/commands/package/push.rs:59-88]()

## Package Versioning and Bumping

Package versions follow semantic versioning (major.minor.patch).

The `--bump` flag auto-increments the patch version:

```rust
// From PackagePublish::run_async()
if self.bump && user_version.patch < u64::MAX {
    user_version.patch += 1;
    // Update manifest on disk
    update_manifest_version(manifest_path, &user_version).await?;
}
```

Implementation spans [lib/cli/src/commands/package/publish.rs]() and [lib/cli/src/commands/package/tag.rs:120-149]().

**Sources:** [lib/cli/src/commands/package/publish.rs:74](), [lib/cli/src/commands/package/tag.rs:120-149]()

## Integration with App Deployment

Package publishing integrates with app deployment workflows.

```mermaid
graph LR
    AppYaml["app.yaml<br/>package: .<br/>"]
    
    CheckManifest{"wasmer.toml<br/>exists?"}
    
    Publish["PackagePublish<br/>--namespace owner"]
    
    PackageIdent["namespace/name@version"]
    
    Deploy["CmdAppDeploy<br/>--build-remote"]
    
    AppYaml --> CheckManifest
    CheckManifest -->|Yes| Publish
    Publish --> PackageIdent
    PackageIdent --> Deploy
    
    CheckManifest -->|No| Deploy
```

The `CmdAppDeploy` command can trigger package publishing via `--publish-package` flag [lib/cli/src/commands/app/deploy.rs:56-60]():

```rust
if self.publish_package {
    let package_ident = self.publish(
        client, 
        owner, 
        manifest_dir_path
    ).await?;
}
```

**Sources:** [lib/cli/src/commands/app/deploy.rs:152-187](), [lib/cli/src/commands/package/publish.rs:82-122]()

---

# Page: WebC Container Format

# WebC Container Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/c_gen/mod.rs](lib/cli/src/c_gen/mod.rs)
- [lib/cli/src/c_gen/staticlib_header.rs](lib/cli/src/c_gen/staticlib_header.rs)
- [lib/cli/src/commands/create_exe.rs](lib/cli/src/commands/create_exe.rs)
- [lib/cli/src/commands/create_obj.rs](lib/cli/src/commands/create_obj.rs)
- [lib/cli/src/commands/gen_c_header.rs](lib/cli/src/commands/gen_c_header.rs)
- [lib/cli/src/commands/wasmer_create_exe_main.c](lib/cli/src/commands/wasmer_create_exe_main.c)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/integration/cli/src/lib.rs](tests/integration/cli/src/lib.rs)
- [tests/integration/cli/src/link_code.rs](tests/integration/cli/src/link_code.rs)
- [tests/integration/cli/src/util.rs](tests/integration/cli/src/util.rs)
- [tests/integration/cli/tests/create_exe.rs](tests/integration/cli/tests/create_exe.rs)
- [tests/integration/cli/tests/gen_c_header.rs](tests/integration/cli/tests/gen_c_header.rs)
- [tests/integration/cli/tests/run.rs](tests/integration/cli/tests/run.rs)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



The WebC (`.webc`) container format is Wasmer's standard packaging format for distributing WebAssembly applications along with their dependencies, metadata, and filesystem resources. WebC containers bundle compiled WebAssembly modules (atoms), virtual filesystem volumes, and application metadata into a single portable file that can be executed, published to registries, or compiled into native executables.

For information about publishing and managing WebC packages in the registry, see [WAPM Registry Integration](#8.2). For details on how WebC containers are executed at runtime, see [Running WebAssembly Modules](#5.1).

## WebC Container Structure

A WebC container consists of three primary components: atoms (WebAssembly modules), volumes (virtual filesystem data), and metadata describing the package and its entrypoints.

### Core Components

```mermaid
graph TB
    subgraph WebC["WebC Container (.webc file)"]
        Metadata["Metadata<br/>(Manifest, Version, Checksum)"]
        
        subgraph Atoms["Atoms<br/>(WebAssembly Modules)"]
            Atom1["atom: 'python'<br/>(wasm bytes)"]
            Atom2["atom: 'wasm-validate'<br/>(wasm bytes)"]
            Atom3["atom: 'wat2wasm'<br/>(wasm bytes)"]
        end
        
        subgraph Volumes["Volumes<br/>(Virtual Filesystem)"]
            Vol1["volume: 'lib'<br/>(directory tree)"]
            Vol2["volume: 'data'<br/>(files)"]
        end
    end
    
    Metadata --> Atoms
    Metadata --> Volumes
    
    style WebC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/cli/src/commands/create_exe.rs:28-28](), [lib/cli/src/commands/create_exe.rs:162-193](), [lib/cli/src/commands/create_exe.rs:361-484]()

### Atoms: Compiled WebAssembly Modules

Atoms are the WebAssembly modules contained within a WebC package. Each atom represents a separately compiled command or library component. Multi-atom packages support multiple entrypoints, allowing a single WebC file to provide multiple executable commands.

| Atom Property | Type | Description |
|---------------|------|-------------|
| `atom` | `String` | Unique identifier for the atom within the container |
| `command` | `String` | Command name that invokes this atom |
| `path` | `PathBuf` | Relative path to the compiled object file |
| `header` | `Option<PathBuf>` | Optional C header file for static compilation |
| `module_info` | `Option<ModuleInfo>` | Module metadata after compilation |

**Sources:** [lib/cli/src/commands/create_exe.rs:171-184]()

### Volumes: Virtual Filesystem Data

Volumes provide virtual filesystem content that is mounted into the WebAssembly runtime environment. Volume data is serialized into a binary format compatible with WebC v1's fileblock structure.

```mermaid
graph LR
    subgraph Volume["Volume Structure"]
        Root["Root Directory /"]
        Dir1["app/"]
        Dir2["lib/"]
        File1["app/main.py"]
        File2["lib/module.wasm"]
        
        Root --> Dir1
        Root --> Dir2
        Dir1 --> File1
        Dir2 --> File2
    end
    
    Volume --> Serialization["Volume Serialization"]
    Serialization --> WebCV1["WebC v1 Format<br/>(DirOrFile entries)"]
    WebCV1 --> FileBlock["File Block<br/>(binary representation)"]
```

**Sources:** [lib/cli/src/commands/create_exe.rs:186-193](), [lib/cli/src/commands/create_exe.rs:488-557]()

## WebC Format Versions

Wasmer supports multiple versions of the WebC format, with an internal compatibility layer that allows interoperability between versions.

### Version Compatibility

```mermaid
graph TD
    Input["webc::Container<br/>(v2/compat)"]
    
    Input --> ReadAtoms["atoms() -> BTreeMap"]
    Input --> ReadVolumes["volumes() -> BTreeMap"]
    
    ReadVolumes --> SerializeV1["serialize_volume_to_webc_v1()"]
    SerializeV1 --> ParseV1["webc::v1::Volume::parse()"]
    ParseV1 --> FileBlock["get_volumes_as_fileblock()"]
    
    FileBlock --> VolumeObj["Volume Object File"]
    ReadAtoms --> AtomObj["Atom Object Files"]
```

The volume serialization process involves a backwards-compatible conversion:
1. Read volume contents from `webc::compat::Volume`
2. Serialize to WebC v1 binary format
3. Parse back as `webc::v1::Volume`
4. Extract file block for linking

**Sources:** [lib/cli/src/commands/create_exe.rs:494-557]()

## Creating WebC Containers

### Compilation Pipeline for WebC Files

When compiling a WebC container into a native executable, Wasmer processes atoms and volumes separately before linking them together.

```mermaid
graph TB
    Input["Input: .webc file"]
    
    Input --> LoadContainer["from_disk()<br/>Load WebC Container"]
    LoadContainer --> ExtractAtoms["Extract Atoms<br/>pirita.atoms()"]
    LoadContainer --> ExtractVolumes["Extract Volumes<br/>pirita.volumes()"]
    
    ExtractAtoms --> CompileAtoms["compile_pirita_into_directory()"]
    CompileAtoms --> AtomObjects["Atom Object Files<br/>(atoms/*.o)"]
    
    ExtractVolumes --> VolumeBytes["volume_file_block()"]
    VolumeBytes --> VolumeObject["Volume Object File<br/>(volumes/volume.o)"]
    
    AtomObjects --> Entrypoint["entrypoint.json"]
    VolumeObject --> Entrypoint
    
    Entrypoint --> Link["link_exe_from_dir()"]
    Link --> Executable["Native Executable"]
```

**Sources:** [lib/cli/src/commands/create_exe.rs:252-275](), [lib/cli/src/commands/create_exe.rs:361-484]()

### Entrypoint Descriptor

The `entrypoint.json` file describes the structure of a compiled WebC container, listing all atoms and volumes with their paths.

```json
{
  "atoms": [
    {
      "command": "python",
      "atom": "python",
      "path": "atoms/python.o",
      "header": "include/static_defs_python.h",
      "module_info": { /* ModuleInfo */ }
    }
  ],
  "volumes": [
    {
      "name": "VOLUMES",
      "obj_file": "volumes/volume.o"
    }
  ]
}
```

**Sources:** [lib/cli/src/commands/create_exe.rs:162-193](), [lib/cli/src/commands/create_exe.rs:314-347]()

## Runtime Integration

### Loading and Executing WebC Containers

WebC containers can be executed directly using the `wasmer run` command or loaded programmatically through the Wasmer API.

```mermaid
graph LR
    WebCFile[".webc File"]
    
    WebCFile --> RunCLI["wasmer run package.webc"]
    WebCFile --> FromDisk["from_disk(path)"]
    
    FromDisk --> Container["webc::Container"]
    Container --> GetAtom["get_atom(name)"]
    Container --> GetVolumes["volumes()"]
    
    GetAtom --> CompileWasm["Compile to Module"]
    GetVolumes --> MountFS["Mount to Virtual FS"]
    
    CompileWasm --> Execute["Execute Module"]
    MountFS --> Execute
```

**Sources:** [lib/cli/src/commands/create_exe.rs:252-275](), [tests/integration/cli/tests/run.rs:76-126]()

### Multi-Atom Selection

For WebC containers with multiple atoms, users must specify which atom to execute using the `--atom` or `--command` flag. The system validates atom selection and provides helpful error messages.

| Validation Case | Behavior |
|----------------|----------|
| Single atom | Automatically selected |
| Multiple atoms without `--atom` | Error with available atom list |
| Invalid `--atom` name | Error with suggested valid atoms |
| Valid `--atom` name | Compiles/executes specified atom |

**Sources:** [lib/cli/src/commands/create_exe.rs:559-584](), [lib/cli/src/commands/create_obj.rs:97-118]()

## File Format Details

### Volume Serialization Process

The volume serialization converts in-memory volume structures into WebC v1's binary fileblock format, which can be linked into native executables.

```mermaid
graph TB
    VolumeMap["BTreeMap&lt;String, WebcVolume&gt;"]
    
    VolumeMap --> ReadDir["read_dir(volume, path)"]
    ReadDir --> BuildFileMap["BTreeMap&lt;DirOrFile, Vec&lt;u8&gt;&gt;"]
    
    BuildFileMap --> CheckType{"Entry Type?"}
    CheckType -->|Directory| AddDir["DirOrFile::Dir"]
    CheckType -->|File| ReadFile["volume.read_file()"]
    ReadFile --> AddFile["DirOrFile::File"]
    
    AddDir --> Recurse["Recursive read_dir()"]
    Recurse --> BuildFileMap
    
    AddDir --> Serialize["Volume::serialize_files()"]
    AddFile --> Serialize
    
    Serialize --> V1Volume["webc::v1::Volume"]
    V1Volume --> CreateWebC["webc::v1::WebC"]
    CreateWebC --> FileBlock["get_volumes_as_fileblock()"]
    FileBlock --> Bytes["Vec&lt;u8&gt; (binary)"]
```

**Sources:** [lib/cli/src/commands/create_exe.rs:520-557]()

### Writing Volume Object Files

Volume bytes are embedded into object files with specific symbols for linking with the C API runtime.

```rust
// Simplified representation from create_exe.rs
fn write_volume_obj(
    volume_bytes: &[u8],
    volume_name: &str,
    volume_path: &Path,
    target: &Target
) -> Result<()>
```

The volume object contains:
- `VOLUMES_DATA`: Raw byte array of serialized volume
- `VOLUMES_LENGTH`: Size of the volume data
- Symbol visibility for linker access

**Sources:** [lib/cli/src/commands/create_exe.rs:400-404]()

## WebC in the Create-Exe Pipeline

The `create-exe` command compiles WebC containers into standalone native executables by processing atoms and volumes into linkable object files.

```mermaid
graph TB
    WebC["Input: .webc File"]
    
    WebC --> Detect{"Container Type"}
    Detect -->|WebC| CompilePirita["compile_pirita_into_directory()"]
    Detect -->|Raw Wasm| CompileSingle["prepare_directory_from_single_wasm_file()"]
    
    CompilePirita --> TempDir["Temporary Directory"]
    
    subgraph TempDir["Build Directory Structure"]
        AtomsDir["atoms/<br/>(compiled .o files)"]
        VolumesDir["volumes/<br/>(volume.o)"]
        IncludeDir["include/<br/>(static_defs_*.h)"]
        EntryJSON["entrypoint.json"]
    end
    
    TempDir --> GetModuleInfo["get_module_infos()"]
    GetModuleInfo --> CreateHeaders["create_header_files_in_dir()"]
    CreateHeaders --> LinkExe["link_exe_from_dir()"]
    
    LinkExe --> Output["Native Executable"]
```

**Sources:** [lib/cli/src/commands/create_exe.rs:195-312](), [lib/cli/src/commands/create_exe.rs:361-484]()

### Prefix Mapping for Symbol Naming

To avoid symbol conflicts when linking multiple atoms, Wasmer uses a prefix mapping system that generates unique function names based on SHA256 hashes or user-specified prefixes.

| Prefix Source | Format | Example |
|---------------|--------|---------|
| Default | `sha256(wasm_bytes)` | `wasmer_function_6f62a6bc..._1` |
| User-specified | `--prefix PREFIX` | `wasmer_function_sha123123_1` |
| Per-atom | `--prefix atom:prefix` | Custom per atom |

**Sources:** [lib/cli/src/commands/create_exe.rs:587-656](), [tests/integration/cli/tests/create_exe.rs:217-271]()

## C Runtime Integration

WebC containers compiled to native executables use a C runtime that loads volumes and initializes the WASI environment.

### Runtime Components

```mermaid
graph LR
    Main["main.c Runtime"]
    
    Main --> VolumeSym["VOLUMES_DATA Symbol<br/>(extern char[])"]
    Main --> InitFS["wasi_filesystem_init_static_memory()"]
    
    VolumeSym --> ParseVol["Parse Volume Bytes"]
    ParseVol --> InitFS
    
    InitFS --> CreateEnv["wasi_env_with_filesystem()"]
    CreateEnv --> Imports["wasm_extern_vec_t"]
    
    Imports --> Instantiate["wasm_instance_new()"]
    Instantiate --> Start["Execute _start()"]
```

**Sources:** [lib/cli/src/commands/wasmer_create_exe_main.c:150-178]()

### Volume Initialization in C Runtime

The C runtime extracts and initializes the embedded volume data:

```c
// From wasmer_create_exe_main.c
wasm_byte_vec_t volume_bytes = {
    .size = VOLUMES_LENGTH,
    .data = &VOLUMES_DATA,
};

wasi_filesystem_t* filesystem = wasi_filesystem_init_static_memory(&volume_bytes);
wasi_env_t* wasi_env = wasi_env_with_filesystem(
    wasi_config, store, module, filesystem, &imports, selected_atom
);
```

**Sources:** [lib/cli/src/commands/wasmer_create_exe_main.c:154-176]()

## Testing and Validation

### WebC Container Tests

The test suite validates WebC container creation, compilation, and execution across different scenarios.

| Test Scenario | Test File | Validation |
|--------------|-----------|------------|
| Multi-atom compilation | `create_exe.rs:159-215` | Reject without `--atom` flag |
| Prefix handling | `create_exe.rs:217-271` | Symbol name generation |
| Volume mounting | `run.rs:74-126` | Nested path mounting |
| WebC execution | `run.rs:193-208` | Direct `.webc` execution |

**Sources:** [tests/integration/cli/tests/create_exe.rs:159-271](), [tests/integration/cli/tests/run.rs:74-208]()

### Gen-C-Header for WebC

The `gen-c-header` command generates C header files for WebC atoms, enabling static linking and ABI inspection.

```mermaid
graph LR
    WebCInput[".webc File + --atom"]
    
    WebCInput --> ExtractAtom["get_atom(name)"]
    ExtractAtom --> Compile["Compile to Metadata"]
    Compile --> BuildMeta["ObjectMetadataBuilder"]
    
    BuildMeta --> GenHeader["generate_header_file()"]
    GenHeader --> Symbols["Function Declarations<br/>Trampolines<br/>Module Metadata"]
    
    Symbols --> HeaderFile["static_defs_*.h"]
```

**Sources:** [lib/cli/src/commands/gen_c_header.rs:16-145](), [tests/integration/cli/tests/gen_c_header.rs:5-42]()

---

# Page: WAPM Registry Integration

# WAPM Registry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/backend-api/schema.graphql](lib/backend-api/schema.graphql)
- [lib/backend-api/src/query.rs](lib/backend-api/src/query.rs)
- [lib/backend-api/src/types.rs](lib/backend-api/src/types.rs)
- [lib/cli/src/commands/app/create.rs](lib/cli/src/commands/app/create.rs)
- [lib/cli/src/commands/app/deploy.rs](lib/cli/src/commands/app/deploy.rs)
- [lib/cli/src/commands/app/info.rs](lib/cli/src/commands/app/info.rs)
- [lib/cli/src/commands/app/logs.rs](lib/cli/src/commands/app/logs.rs)
- [lib/cli/src/commands/app/purge_cache.rs](lib/cli/src/commands/app/purge_cache.rs)
- [lib/cli/src/commands/app/version/activate.rs](lib/cli/src/commands/app/version/activate.rs)
- [lib/cli/src/commands/container/unpack.rs](lib/cli/src/commands/container/unpack.rs)
- [lib/cli/src/commands/package/build.rs](lib/cli/src/commands/package/build.rs)
- [lib/cli/src/commands/package/common/macros.rs](lib/cli/src/commands/package/common/macros.rs)
- [lib/cli/src/commands/package/common/mod.rs](lib/cli/src/commands/package/common/mod.rs)
- [lib/cli/src/commands/package/common/wait.rs](lib/cli/src/commands/package/common/wait.rs)
- [lib/cli/src/commands/package/mod.rs](lib/cli/src/commands/package/mod.rs)
- [lib/cli/src/commands/package/publish.rs](lib/cli/src/commands/package/publish.rs)
- [lib/cli/src/commands/package/push.rs](lib/cli/src/commands/package/push.rs)
- [lib/cli/src/commands/package/tag.rs](lib/cli/src/commands/package/tag.rs)
- [lib/cli/src/commands/package/unpack.rs](lib/cli/src/commands/package/unpack.rs)
- [lib/cli/src/commands/ssh.rs](lib/cli/src/commands/ssh.rs)
- [lib/cli/src/edge_config.rs](lib/cli/src/edge_config.rs)
- [lib/cli/src/utils/mod.rs](lib/cli/src/utils/mod.rs)
- [lib/cli/src/utils/package_wizard/mod.rs](lib/cli/src/utils/package_wizard/mod.rs)
- [lib/cli/src/utils/prompts.rs](lib/cli/src/utils/prompts.rs)

</details>



## Purpose and Scope

This document describes Wasmer's integration with the WAPM (WebAssembly Package Manager) registry, which serves as the centralized package repository for WebAssembly packages. The registry provides package storage, versioning, metadata management, and distribution capabilities through a GraphQL API.

This page covers the registry communication layer, package publishing/retrieval workflows, and authentication mechanisms. For information about the WebC container format itself, see [8.1](#8.1). For package CLI commands, see [5.3](#5.3).

**Sources:** [lib/backend-api/src/query.rs:1-100](), [lib/backend-api/src/types.rs:1-50]()

---

## Registry Client Architecture

The registry integration is built around the `WasmerClient` type, which provides a GraphQL-based interface to the WAPM registry backend. The client handles authentication, request construction, and response parsing.

### WasmerClient Initialization

```mermaid
graph TB
    WasmerEnv["WasmerEnv<br/>(config/env)"]
    WasmerClient["WasmerClient<br/>(backend-api)"]
    GraphQLEndpoint["GraphQL Endpoint<br/>(registry URL)"]
    AuthToken["Auth Token<br/>(API token)"]
    
    WasmerEnv -->|"creates"| WasmerClient
    WasmerEnv -->|"provides"| GraphQLEndpoint
    WasmerEnv -->|"provides"| AuthToken
    
    WasmerClient -->|"sends queries to"| GraphQLEndpoint
    WasmerClient -->|"authenticates with"| AuthToken
    
    Commands["CLI Commands<br/>(publish, push, tag)"]
    Commands -->|"use"| WasmerClient
```

**Client Creation Flow**

The client is created through `WasmerEnv::client()`, which:
1. Retrieves the registry URL from environment or config
2. Loads the authentication token
3. Constructs a `WasmerClient` instance with proper headers

**Sources:** [lib/cli/src/commands/package/common/mod.rs:151-195](), [lib/cli/src/commands/package/publish.rs:131-144]()

---

## Authentication and Authorization

### Token Management

Authentication uses API tokens that are either:
- Stored in the Wasmer configuration directory (`~/.wasmer/wasmer.toml`)
- Provided via `--token` flag
- Set through the `WASMER_TOKEN` environment variable

### Login Flow

```mermaid
sequenceDiagram
    participant CLI
    participant login_user
    participant WasmerEnv
    participant Login
    participant Registry
    
    CLI->>login_user: check authentication
    login_user->>WasmerEnv: client()
    
    alt Token exists
        WasmerEnv-->>login_user: WasmerClient
    else No token
        login_user->>Login: run_async()
        Login->>Registry: create nonce
        Registry-->>Login: auth URL
        Note over Login: Open browser
        Login->>Registry: poll for validation
        Registry-->>Login: token
        Login->>WasmerEnv: save token
        WasmerEnv-->>login_user: WasmerClient
    end
```

**Sources:** [lib/cli/src/commands/package/common/mod.rs:151-195](), [lib/backend-api/src/types.rs:86-122]()

### Permission Checking

The registry supports namespace-level permissions checked via the `viewer_can` GraphQL query:

| Action | GraphQL Enum | Purpose |
|--------|--------------|---------|
| `DEPLOY_APP` | `OwnerAction::DeployApp` | Deploy applications to Edge |
| `PUBLISH_PACKAGE` | `OwnerAction::PublishPackage` | Publish packages to namespace |

**Sources:** [lib/backend-api/src/types.rs:63-67](), [lib/backend-api/src/query.rs:33-44]()

---

## Package Publishing Workflow

Package publishing is a two-phase operation: **push** (upload package bytes) and **tag** (create a versioned release).

### Overall Publishing Flow

```mermaid
graph LR
    subgraph "Local System"
        BuildPkg["PackageBuild<br/>build package"]
        SerializePkg["Package::serialize()<br/>create .webc bytes"]
        HashPkg["SHA256 hash<br/>compute PackageHash"]
    end
    
    subgraph "Push Phase"
        GetSignedURL["get_signed_url_for_package_upload<br/>request upload URL"]
        UploadS3["HTTP PUT<br/>upload to R2/S3"]
        PushRelease["push_package_release<br/>register in backend"]
    end
    
    subgraph "Tag Phase"
        TagRelease["tag_package_release<br/>create version"]
        WaitReady["wait_package<br/>poll for availability"]
    end
    
    BuildPkg --> SerializePkg
    SerializePkg --> HashPkg
    HashPkg --> GetSignedURL
    GetSignedURL --> UploadS3
    UploadS3 --> PushRelease
    PushRelease --> TagRelease
    TagRelease --> WaitReady
```

**Sources:** [lib/cli/src/commands/package/publish.rs:82-127](), [lib/cli/src/commands/package/push.rs:168-224](), [lib/cli/src/commands/package/tag.rs:151-249]()

### Push Operation

The push operation uploads package bytes to the registry's storage backend (R2/S3).

**Key Functions:**
- `PackagePush::push()` - Main entry point [lib/cli/src/commands/package/push.rs:168-224]()
- `upload()` - Handles signed URL upload [lib/cli/src/commands/package/common/mod.rs:38-139]()
- `get_signed_url_for_package_upload()` - Requests upload URL [lib/backend-api/src/query.rs:859-879]()

**Upload Process:**

```mermaid
sequenceDiagram
    participant CLI
    participant Registry
    participant R2Storage["R2/S3 Storage"]
    
    CLI->>CLI: build package locally
    CLI->>CLI: compute SHA256 hash
    CLI->>Registry: get_signed_url_for_package_upload(hash)
    Registry-->>CLI: signed URL (30min expiry)
    
    CLI->>R2Storage: PUT package bytes
    Note over CLI,R2Storage: Chunked streaming upload
    R2Storage-->>CLI: 200 OK
    
    CLI->>Registry: push_package_release(signed_url, namespace)
    Registry->>R2Storage: verify package exists
    Registry-->>CLI: PackageWebc with ID
```

**Upload Implementation Details:**

The upload uses streaming to avoid loading the entire package into memory:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Chunk size | 8 KB | Stream buffer size |
| Content-Type | `application/octet-stream` | Binary data |
| Timeout | Configurable (default 5m) | Per-request timeout |
| Method | `R2` | Upload backend (R2 or S3) |

**Sources:** [lib/cli/src/commands/package/common/mod.rs:84-138](), [lib/backend-api/src/query.rs:859-879]()

### Tag Operation

Tagging creates a versioned release entry in the registry, making the package discoverable by name.

**Key Functions:**
- `PackageTag::do_tag()` - Creates version [lib/cli/src/commands/package/tag.rs:151-249]()
- `tag_package_release()` - GraphQL mutation [lib/backend-api/src/query.rs:891-928]()

**Tagging Process:**

```mermaid
sequenceDiagram
    participant CLI
    participant Registry
    
    CLI->>Registry: get_package_release(hash)
    Registry-->>CLI: PackageWebc with release_id
    
    CLI->>CLI: extract manifest metadata
    Note over CLI: description, license, readme, etc.
    
    CLI->>Registry: tag_package_release(release_id, namespace/name, version, metadata)
    Registry->>Registry: create PackageVersion entry
    Registry->>Registry: link to PackageWebc
    Registry-->>CLI: PackageVersion with version_id
    
    opt wait specified
        CLI->>Registry: subscribe to package_version_ready
        Registry-->>CLI: state updates (container, bindings, executables)
    end
```

**Metadata Included in Tag:**

| Field | Source | Required |
|-------|--------|----------|
| `name` | `package.name` in manifest | Yes |
| `version` | `package.version` in manifest | Yes |
| `description` | `package.description` | No |
| `license` | `package.license` | No |
| `readme` | File contents at `package.readme` | No |
| `repository` | `package.repository` | No |
| `manifest` | Full `wasmer.toml` serialized | No |

**Sources:** [lib/cli/src/commands/package/tag.rs:151-249](), [lib/backend-api/src/types.rs:478-505]()

### Wait Mechanism

After tagging, the package undergoes backend processing (container generation, native executables, bindings). The `wait_package()` function polls for completion.

**Wait States:**

```mermaid
stateDiagram-v2
    [*] --> Pushed: push_package_release
    Pushed --> Tagged: tag_package_release
    Tagged --> ContainerReady: webc processing
    ContainerReady --> BindingsReady: bindings generation
    ContainerReady --> ExecutablesReady: native compilation
    BindingsReady --> [*]
    ExecutablesReady --> [*]
    
    note right of ContainerReady: PublishWait::Container
    note right of BindingsReady: PublishWait::Bindings
    note right of ExecutablesReady: PublishWait::NativeExecutables
```

**WaitPackageState Structure:**

The `WaitPackageState` defines what to wait for:

```rust
pub struct WaitPackageState {
    pub container: bool,         // Wait for .webc availability
    pub native_executables: bool, // Wait for compiled binaries
    pub bindings: bool,           // Wait for language bindings
}
```

**Sources:** [lib/cli/src/commands/package/common/wait.rs:1-124](), [lib/backend-api/src/query.rs:79-231]()

---

## Package Querying and Retrieval

### Query Functions

The registry provides several query functions for retrieving package information:

**Package Lookup Functions:**

| Function | Input | Returns | Use Case |
|----------|-------|---------|----------|
| `get_package()` | `name` | `Package` | Get package by full name |
| `get_package_version()` | `name`, `version` | `PackageVersionWithPackage` | Get specific version |
| `get_package_release()` | `hash` | `PackageWebc` | Get release by hash |
| `fetch_webc_package()` | `PackageIdent` | `Container` | Download package bytes |

**Sources:** [lib/backend-api/src/query.rs:435-468](), [lib/backend-api/src/types.rs:407-470]()

### Package Version Resolution

```mermaid
graph TB
    PackageIdent["PackageIdent<br/>(user input)"]
    
    subgraph "Ident Types"
        NamedIdent["NamedPackageIdent<br/>namespace/name@version"]
        HashIdent["PackageHash<br/>sha256:..."]
    end
    
    subgraph "Registry Queries"
        GetPackageVersion["get_package_version<br/>(name, version)"]
        GetPackageRelease["get_package_release<br/>(hash)"]
    end
    
    subgraph "Result Types"
        PackageVersion["PackageVersionWithPackage"]
        PackageWebc["PackageWebc"]
    end
    
    PackageIdent -->|"Named"| NamedIdent
    PackageIdent -->|"Hash"| HashIdent
    
    NamedIdent --> GetPackageVersion
    HashIdent --> GetPackageRelease
    
    GetPackageVersion --> PackageVersion
    GetPackageRelease --> PackageWebc
    
    PackageVersion -->|"contains"| WebcURL["webc_url<br/>(download link)"]
    PackageWebc -->|"contains"| WebcURL
```

**Sources:** [lib/backend-api/src/query.rs:435-468](), [lib/backend-api/src/types.rs:166-213]()

### Package Download Flow

```mermaid
sequenceDiagram
    participant CLI
    participant Registry
    participant CDN["CDN/Storage"]
    
    CLI->>Registry: get_package_version("namespace/name", "1.0.0")
    Registry-->>CLI: PackageVersionWithPackage { webc_url }
    
    CLI->>CDN: GET webc_url
    Note over CLI,CDN: Direct download, no auth needed
    CDN-->>CLI: .webc bytes
    
    CLI->>CLI: parse with webc::Container
```

**Sources:** [lib/backend-api/src/query.rs:439-468]()

---

## GraphQL API Structure

### Schema Overview

The registry uses a GraphQL API defined in `schema.graphql`. Key types include:

**Core Package Types:**

```mermaid
classDiagram
    class Package {
        +id: ID
        +name: String
        +namespace: String
        +private: Boolean
        +lastVersion: PackageVersion
    }
    
    class PackageVersion {
        +id: ID
        +version: String
        +package: Package
        +webc: WebcImage
        +distribution: PackageDistribution
    }
    
    class PackageWebc {
        +id: ID
        +tag: String
        +webc_url: String
        +webc: WebcImage
    }
    
    class PackageDistribution {
        +pirita_download_url: String
        +download_url: String
        +webc_version: WebcVersion
    }
    
    Package "1" --> "*" PackageVersion
    PackageVersion "1" --> "1" PackageDistribution
    PackageVersion "1" --> "0..1" WebcImage
    PackageWebc "1" --> "0..1" WebcImage
```

**Sources:** [lib/backend-api/schema.graphql:407-547](), [lib/backend-api/src/types.rs:141-213]()

### Key Mutations

**Package Operations:**

| Mutation | Variables | Purpose |
|----------|-----------|---------|
| `push_package_release` | `namespace`, `signed_url`, `private` | Register uploaded package |
| `tag_package_release` | `package_release_id`, `name`, `version`, `manifest` | Create versioned release |
| `generate_upload_url` | `filename`, `expires_after_seconds` | Get signed upload URL |

**Sources:** [lib/backend-api/src/types.rs:457-627]()

### Query Pagination

The registry API uses Relay-style cursor pagination:

```mermaid
graph LR
    Request["Query Request"]
    Variables["Variables:<br/>first, after, before, last"]
    Connection["XXXConnection"]
    PageInfo["PageInfo:<br/>hasNextPage, endCursor"]
    Edges["edges: [XXXEdge]"]
    
    Request --> Variables
    Variables --> Connection
    Connection --> PageInfo
    Connection --> Edges
    Edges -->|"iterate"| Variables
```

**Example: All Package Versions**

```graphql
query GetAllPackageVersions(
  $first: Int,
  $after: String,
  $sortBy: PackageVersionSortBy
) {
  all_package_versions(
    first: $first,
    after: $after,
    sortBy: $sortBy
  ) {
    pageInfo {
      hasNextPage
      endCursor
    }
    edges {
      cursor
      node {
        id
        version
        package { name }
      }
    }
  }
}
```

**Sources:** [lib/backend-api/src/types.rs:512-579](), [lib/backend-api/src/query.rs:261-354]()

---

## App Deployment Integration

App deployment to Wasmer Edge integrates with the registry for package resolution and versioning.

### Deployment with Registry Packages

```mermaid
sequenceDiagram
    participant CLI
    participant Registry
    participant EdgeBackend["Edge Backend"]
    
    alt Package Source is Path
        CLI->>CLI: build local package
        CLI->>Registry: push_package_release
        CLI->>Registry: tag_package_release
        Registry-->>CLI: PackageIdent
    else Package Source is Named
        CLI->>Registry: validate package exists
        Registry-->>CLI: Package metadata
    end
    
    CLI->>EdgeBackend: deploy_app(app_config, package_ident)
    EdgeBackend->>Registry: fetch package
    Registry-->>EdgeBackend: .webc bytes
    EdgeBackend->>EdgeBackend: create deployment
    EdgeBackend-->>CLI: DeployAppVersion
```

**Package Source Types in App Config:**

The `app.yaml` file can reference packages in multiple ways:

| Source Type | Example | Behavior |
|-------------|---------|----------|
| `Path` | `"."` | Publishes local package first |
| `Ident::Named` | `"wasmer/python@3.12"` | Uses existing registry package |
| `Ident::Hash` | `"sha256:abc..."` | Uses specific release by hash |

**Sources:** [lib/cli/src/commands/app/deploy.rs:771-938](), [lib/cli/src/commands/app/deploy.rs:152-187]()

### Auto-Publishing for Apps

When deploying an app that references a local package path (`.`), the CLI automatically publishes the package:

**Auto-Publish Flow:**

```mermaid
graph TD
    CheckManifest["Check for wasmer.toml<br/>in package path"]
    Publish["PackagePublish::publish()<br/>push + tag"]
    UpdateAppConfig["Update app.package<br/>to PackageIdent"]
    Deploy["deploy_app()<br/>to Edge"]
    
    CheckManifest -->|"exists"| Publish
    CheckManifest -->|"missing + non-interactive"| Error["Error: no manifest"]
    CheckManifest -->|"missing + interactive"| PromptRemote["Prompt for remote build"]
    
    Publish --> UpdateAppConfig
    UpdateAppConfig --> Deploy
    
    PromptRemote -->|"yes"| RemoteBuild["Remote build flow"]
    PromptRemote -->|"no"| Error
```

**Sources:** [lib/cli/src/commands/app/deploy.rs:736-769](), [lib/cli/src/commands/app/deploy.rs:152-187]()

---

## Registry Cache Management

### Query Cache Invalidation

To prevent stale data after publishing, the CLI invalidates the local query cache stored in `~/.wasmer/cache/queries/`:

```rust
pub(super) fn invalidate_graphql_query_cache(cache_dir: &Path) -> Result<(), anyhow::Error> {
    let cache_dir = cache_dir.join("queries");
    std::fs::remove_dir_all(cache_dir)?;
    Ok(())
}
```

This ensures `wasmer run` commands immediately see newly published packages.

**Sources:** [lib/cli/src/commands/package/common/mod.rs:25-35](), [lib/cli/src/commands/package/push.rs:213-221]()

### Template Caching

App templates fetched from the registry are cached locally with a 1-hour TTL to improve performance:

```mermaid
graph TB
    Request["fetch_templates_cached()"]
    CheckCache["Check cache<br/>~/.wasmer/cache/templates/"]
    
    Request --> CheckCache
    CheckCache -->|"fresh (< 1h)"| ReturnCache["Return cached data"]
    CheckCache -->|"stale or missing"| FetchAPI["Fetch from registry API"]
    
    FetchAPI --> CompareFirst["Compare first item<br/>with cached first item"]
    CompareFirst -->|"same"| ReturnCache
    CompareFirst -->|"different"| FetchAll["Fetch all pages"]
    
    FetchAll --> PersistCache["Persist to cache file"]
    PersistCache --> ReturnCache
```

**Sources:** [lib/cli/src/commands/app/create.rs:368-436](), [lib/cli/src/commands/app/create.rs:457-518]()

---

## Error Handling and Resilience

### Common Error Scenarios

| Error Condition | Detection | Mitigation |
|-----------------|-----------|------------|
| Package not found (push) | `get_package_release()` returns `None` | Clear error message with publish hint |
| Duplicate version tag | `tag_package_release()` fails | Prompt for version bump |
| Network timeout | Upload exceeds timeout | Configurable timeout via `--timeout` |
| Insufficient permissions | `viewer_can()` returns `false` | Prompt for namespace selection |
| Stale cache | Package not found locally | Automatic cache invalidation |

**Sources:** [lib/cli/src/commands/package/tag.rs:256-315](), [lib/cli/src/commands/package/push.rs:112-116]()

### Retry and Timeout Configuration

Upload operations support configurable timeouts:

```rust
pub struct PackagePush {
    #[clap(long, default_value = "5m")]
    pub timeout: humantime::Duration,
}
```

The timeout applies per HTTP request, not for the entire operation.

**Sources:** [lib/cli/src/commands/package/push.rs:40-45](), [lib/cli/src/commands/package/common/mod.rs:70-73]()