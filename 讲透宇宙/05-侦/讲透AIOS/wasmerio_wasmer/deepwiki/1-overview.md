<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 1 Overview · fetched 2026-11-16 -->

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

