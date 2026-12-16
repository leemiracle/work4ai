<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [cranelift/README.md](cranelift/README.md)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [crates/bench-api/Cargo.toml](crates/bench-api/Cargo.toml)
- [crates/bench-api/src/lib.rs](crates/bench-api/src/lib.rs)
- [crates/c-api/CMakeLists.txt](crates/c-api/CMakeLists.txt)
- [crates/c-api/Cargo.toml](crates/c-api/Cargo.toml)
- [crates/c-api/README.md](crates/c-api/README.md)
- [crates/c-api/artifact/Cargo.toml](crates/c-api/artifact/Cargo.toml)
- [crates/c-api/build.rs](crates/c-api/build.rs)
- [crates/c-api/cmake/features.cmake](crates/c-api/cmake/features.cmake)
- [crates/c-api/doxygen.conf.in](crates/c-api/doxygen.conf.in)
- [crates/c-api/include/wasmtime/conf.h.in](crates/c-api/include/wasmtime/conf.h.in)
- [crates/c-api/include/wasmtime/engine.h](crates/c-api/include/wasmtime/engine.h)
- [crates/c-api/include/wasmtime/global.h](crates/c-api/include/wasmtime/global.h)
- [crates/c-api/src/engine.rs](crates/c-api/src/engine.rs)
- [crates/cranelift/Cargo.toml](crates/cranelift/Cargo.toml)
- [crates/environ/Cargo.toml](crates/environ/Cargo.toml)
- [crates/test-programs/Cargo.toml](crates/test-programs/Cargo.toml)
- [crates/wasi-nn/Cargo.toml](crates/wasi-nn/Cargo.toml)
- [crates/wasmtime/Cargo.toml](crates/wasmtime/Cargo.toml)
- [crates/wasmtime/src/lib.rs](crates/wasmtime/src/lib.rs)
- [crates/wasmtime/src/runtime.rs](crates/wasmtime/src/runtime.rs)
- [crates/wasmtime/src/runtime/fiber.rs](crates/wasmtime/src/runtime/fiber.rs)
- [crates/wasmtime/src/runtime/store/async_.rs](crates/wasmtime/src/runtime/store/async_.rs)
- [crates/wasmtime/src/sync_nostd.rs](crates/wasmtime/src/sync_nostd.rs)
- [deny.toml](deny.toml)
- [docs/contributing-building.md](docs/contributing-building.md)
- [docs/contributing-cross-compiling.md](docs/contributing-cross-compiling.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/README.md](examples/README.md)
- [examples/min-platform/embedding/wasmtime-platform.c](examples/min-platform/embedding/wasmtime-platform.c)
- [examples/multi.cc](examples/multi.cc)
- [examples/multimemory.c](examples/multimemory.c)
- [examples/multimemory.cc](examples/multimemory.cc)
- [examples/serialize.cc](examples/serialize.cc)
- [examples/threads.cc](examples/threads.cc)
- [examples/wasip1/main.cc](examples/wasip1/main.cc)
- [scripts/publish.rs](scripts/publish.rs)
- [src/commands/explore.rs](src/commands/explore.rs)
- [supply-chain/audits.toml](supply-chain/audits.toml)
- [supply-chain/config.toml](supply-chain/config.toml)
- [supply-chain/imports.lock](supply-chain/imports.lock)

</details>





This document provides a high-level introduction to the Wasmtime repository, its purpose as a WebAssembly runtime, and how the codebase is organized into subsystems. Wasmtime is developed by the Bytecode Alliance and serves as a standalone runtime for executing WebAssembly modules with support for WASI (WebAssembly System Interface).

For detailed information about specific subsystems:
- Project and monorepo organization: see [Project Structure and Dependencies](#1.1) and [Repository Organization](#1.2)
- CLI implementation and commands: see [Wasmtime CLI](#3)
- Runtime architecture and execution model: see [Wasmtime Runtime Architecture](#2)
- Compilation infrastructure: see [Compilation System](#4)
- Testing infrastructure: see [Testing and Quality Assurance](#5)

**Sources**: [README.md:1-132](), [Cargo.toml:1-153]()

## What is Wasmtime

Wasmtime is a fast, secure, and standards-compliant WebAssembly runtime designed for both standalone execution and embedding in other applications. The project provides:

| Feature | Description |
|---------|-------------|
| **Fast execution** | Built on the optimizing Cranelift code generator to generate high-quality machine code [README.md:91-95](). |
| **Security focus** | Leverages Rust's safety, undergoes 24/7 fuzzing via OSS-Fuzz, and follows a strict security policy [README.md:96-106](). |
| **WASI support** | Comprehensive implementation of WASI standards for host interaction [README.md:113-115](). |
| **Multi-language** | Embeddable from Rust, C/C++, Python, .NET, Go, Ruby, and others [README.md:136-148](). |
| **Component Model** | Support for the WebAssembly Component Model and the `wasm32-wasip2` target [README.md:63-74](). |

The runtime supports multiple compiler backends: Cranelift (optimizing), Winch (baseline), and Pulley (portable interpreter), and can target x64, AArch64, s390x, and RISC-V [cranelift/README.md:54-60]().

**Sources**: [README.md:89-132](), [cranelift/README.md:37-70](), [Cargo.toml:45-84]()

## Workspace Structure

The Wasmtime repository is organized as a Cargo workspace [Cargo.toml:153-183](). The workspace includes several major categories of crates:

```mermaid
graph TB
    subgraph "Workspace Root"
        WorkspaceCargo["Cargo.toml<br/>[workspace]"]
    end
    
    subgraph "Core Crates"
        Wasmtime["wasmtime<br/>(public API)"]
        WasmtimeCore["wasmtime-internal-core"]
        WasmtimeCLI["wasmtime-cli<br/>(CLI binary)"]
        WasmtimeEnviron["wasmtime-environ<br/>(module environment)"]
    end
    
    subgraph "Compiler Crates"
        CraneliftUmbrella["cranelift<br/>(umbrella crate)"]
        CraneliftCodegen["cranelift-codegen"]
        WasmtimeCranelift["wasmtime-internal-cranelift"]
        WasmtimeWinch["wasmtime-internal-winch"]
        Pulley["pulley-interpreter"]
    end
    
    subgraph "WASI Crates"
        WasmtimeWasi["wasmtime-wasi"]
        WasmtimeWasiHttp["wasmtime-wasi-http"]
        WasmtimeWasiNN["wasmtime-wasi-nn"]
        WasiCommon["wasi-common"]
    end
    
    subgraph "Testing Crates"
        WasmtimeWast["wasmtime-wast"]
        CraneliftFiletests["cranelift-filetests"]
    end
    
    subgraph "Tooling"
        WasmtimeWizer["wasmtime-wizer"]
    end
    
    WorkspaceCargo --> Wasmtime
    WorkspaceCargo --> WasmtimeCLI
    WorkspaceCargo --> CraneliftUmbrella
    WorkspaceCargo --> WasmtimeWasi
    WorkspaceCargo --> WasmtimeWizer
    
    Wasmtime --> WasmtimeCore
    Wasmtime --> WasmtimeEnviron
    Wasmtime --> WasmtimeCranelift
    Wasmtime --> WasmtimeWinch
    
    WasmtimeCLI --> Wasmtime
    WasmtimeCLI --> WasmtimeWasi
    
    CraneliftUmbrella --> CraneliftCodegen
    WasmtimeCranelift --> CraneliftCodegen
    
    WasmtimeWasi --> Wasmtime
    WasmtimeWasiHttp --> WasmtimeWasi
    WasmtimeWasiNN --> Wasmtime
    
    WasmtimeWast --> Wasmtime
```

**Workspace Structure Diagram**: This diagram shows the major crate categories in the Wasmtime workspace and their high-level dependencies.

**Sources**: [Cargo.toml:153-183](), [scripts/publish.rs:19-87]()

### Crate Naming and Visibility

The workspace distinguishes between public and internal crates. Public crates are those intended for external consumption, while internal crates (often prefixed with `wasmtime-internal-*`) are organizational details [scripts/publish.rs:89-132]().

| Category | Crate Examples | Visibility |
|----------|----------------|------------|
| **Public Wasmtime** | `wasmtime`, `wasmtime-wasi`, `wasmtime-cli` | Public API |
| **Public Cranelift**| `cranelift-codegen`, `cranelift-native` | Public API |
| **Internal** | `wasmtime-internal-core`, `wasmtime-internal-fiber` | Internal use only |

**Sources**: [scripts/publish.rs:19-87](), [scripts/publish.rs:93-132]()

## Major Subsystems and Their Crates

### Command-Line Interface

The `wasmtime-cli` crate [Cargo.toml:1-15]() provides the primary `wasmtime` executable [Cargo.toml:40-43](). It integrates the runtime with various optional features like the cache system, explorer, and debugger [Cargo.toml:45-64]().

**Sources**: [Cargo.toml:1-84]()

### Runtime Core

The runtime is split across several crates with distinct responsibilities:

```mermaid
graph LR
    WasmtimeAPI["wasmtime<br/>(public API)"]
    Core["wasmtime-internal-core<br/>(low-level runtime)"]
    Environ["wasmtime-environ<br/>(module parsing/validation)"]
    JitDebug["wasmtime-internal-jit-debug"]
    Fiber["wasmtime-internal-fiber"]
    
    WasmtimeAPI --> Core
    WasmtimeAPI --> Environ
    WasmtimeAPI --> JitDebug
    WasmtimeAPI --> Fiber
```

**Runtime Core Architecture**: Shows the key internal crates that implement Wasmtime's runtime functionality.

- `wasmtime` ([crates/wasmtime/Cargo.toml:1-12]()): High-level API exposing `Engine`, `Store`, and `Module`.
- `wasmtime-internal-core`: Low-level runtime primitives and instance management [scripts/publish.rs:20]().
- `wasmtime-environ` ([crates/environ/Cargo.toml:1-12]()): Module environment and type translation [crates/environ/Cargo.toml:5-10]().
- `wasmtime-internal-fiber`: Cooperative multitasking for async execution [crates/wasmtime/Cargo.toml:24]().

**Sources**: [crates/wasmtime/Cargo.toml:19-61](), [crates/environ/Cargo.toml:1-44](), [scripts/publish.rs:19-87]()

### Compilation Infrastructure

Wasmtime supports three compilation strategies:

| Backend | Crate | Strategy | Use Case |
|---------|-------|----------|----------|
| **Cranelift** | `wasmtime-internal-cranelift` | Optimizing compiler | Default, high performance [crates/wasmtime/Cargo.toml:164-168]() |
| **Winch** | `wasmtime-internal-winch` | Baseline compiler | Fast compilation [crates/wasmtime/Cargo.toml:170-173]() |
| **Pulley** | `pulley-interpreter` | Portable interpreter | Non-JIT platforms [crates/wasmtime/Cargo.toml:175-179]() |

**Sources**: [crates/wasmtime/Cargo.toml:164-185](), [scripts/publish.rs:22-42]()

### WASI Implementation

WASI support is distributed across multiple crates supporting different proposals like HTTP, NN, and Threads [scripts/publish.rs:70-77]().

**Sources**: [scripts/publish.rs:70-77](), [Cargo.toml:53-60]()

## Configuration and Feature Management

### Feature Flags

The `wasmtime` crate uses extensive feature flags to control binary size and functionality [crates/wasmtime/Cargo.toml:130-156]().

- `cranelift`: Enables runtime compilation with Cranelift [crates/wasmtime/Cargo.toml:168]().
- `component-model`: Enables the WebAssembly Component Model [crates/wasmtime/Cargo.toml:149]().
- `pooling-allocator`: Enables the pooling instance allocator [crates/wasmtime/Cargo.toml:143]().
- `gc`: Enables WebAssembly Garbage Collection support [crates/wasmtime/Cargo.toml:136]().

**Sources**: [crates/wasmtime/Cargo.toml:130-200]()

### Supply Chain Security

Wasmtime uses `cargo-vet` to audit dependencies [supply-chain/config.toml:4-5](). The project imports audits from trusted sources like Google, Mozilla, and ISRG [supply-chain/config.toml:7-21]().

**Sources**: [supply-chain/config.toml:1-21](), [supply-chain/audits.toml:1-34]()

## Architecture Overview

```mermaid
graph TB
    subgraph "User Input"
        WasmBinary["WebAssembly Binary<br/>.wasm file"]
        CLI["wasmtime CLI<br/>src/bin/wasmtime.rs"]
    end
    
    subgraph "Compilation Pipeline"
        Parser["wasmparser"]
        Environ["wasmtime-environ<br/>ModuleEnvironment"]
        Compiler["Compiler Backend<br/>Cranelift / Winch / Pulley"]
    end
    
    subgraph "Runtime Execution"
        Engine["Engine<br/>wasmtime::Engine"]
        Module["Module<br/>wasmtime::Module"]
        Store["Store<T><br/>wasmtime::Store"]
    end
    
    subgraph "Backend Execution"
        VMContext["VMContext<br/>wasmtime-internal-core"]
        PulleyInterp["Pulley Interpreter<br/>pulley-interpreter"]
    end
    
    WasmBinary --> Parser
    CLI --> Engine
    
    Parser --> Environ
    Environ --> Compiler
    
    Compiler --> Module
    Engine --> Module
    Module --> VMContext
    VMContext --> PulleyInterp
```

**Complete System Data Flow**: Illustrates the path from WebAssembly input through compilation to execution.

**Sources**: [Cargo.toml:1-132](), [crates/wasmtime/Cargo.toml:19-61](), [crates/environ/Cargo.toml:20-44]()

## CI/CD and Release Process

The project uses GitHub Actions for continuous integration, including formatting, linting, and auditing [ .github/workflows/main.yml:37-101](). The release process is automated via the `publish` script [scripts/publish.rs:1-17]().

**Sources**: [.github/workflows/main.yml:1-182](), [scripts/publish.rs:1-87]()

---

