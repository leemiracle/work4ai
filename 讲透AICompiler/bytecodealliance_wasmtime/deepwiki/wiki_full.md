# Page: Overview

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

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/README.md](cranelift/README.md)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)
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



## Purpose and Scope

This document describes the monorepo structure, workspace organization, and dependency management approach for Wasmtime. It covers the physical organization of crates within the repository, how dependencies are managed at the workspace level, and the relationships between internal crates. For information about the directory layout and publishing workflow, see [Repository Organization](#1.2). For details about runtime architecture concepts like Engine and Store, see [Wasmtime Runtime Architecture](#2).

## Monorepo and Workspace Structure

Wasmtime is organized as a Cargo workspace containing over 180 member crates. The workspace is defined in the root `Cargo.toml` with a `resolver = '2'` configuration to use Cargo's newer dependency resolver. [Cargo.toml:180-181]()

### Workspace Architecture
The following diagram illustrates the relationship between the root workspace and its major component suites.

Title: Wasmtime Workspace Organization
```mermaid
graph TB
    subgraph "Workspace Root"
        RootCargo["Cargo.toml<br/>(workspace definition)"]
        CargoLock["Cargo.lock<br/>(unified lockfile)"]
    end
    
    subgraph "Primary Crates"
        CLI["wasmtime-cli<br/>(crates/wasmtime-cli)"]
        Runtime["wasmtime<br/>(crates/wasmtime)"]
        Environ["wasmtime-environ<br/>(crates/environ)"]
    end
    
    subgraph "Cranelift Suite"
        CL["cranelift-tools<br/>(cranelift/)"]
        CLCodegen["cranelift-codegen<br/>(cranelift/codegen/)"]
        CLFrontend["cranelift-frontend<br/>(cranelift/frontend/)"]
    end
    
    subgraph "Winch Suite"
        Winch["wasmtime-winch<br/>(crates/wasmtime-winch/)"]
    end
    
    subgraph "Pulley Suite"
        Pulley["pulley-interpreter<br/>(pulley-interpreter/)"]
    end
    
    subgraph "WASI Crates"
        WasiCommon["wasi-common<br/>(crates/wasi-common/)"]
        WasiPrev2["wasmtime-wasi<br/>(crates/wasi/)"]
        WasiHttp["wasmtime-wasi-http<br/>(crates/wasi-http/)"]
    end
    
    subgraph "Support Crates"
        Fuzzing["wasmtime-fuzzing<br/>(crates/fuzzing/)"]
        TestUtil["wasmtime-test-util<br/>(crates/test-util/)"]
    end
    
    RootCargo --> CLI
    RootCargo --> CL
    RootCargo --> Winch
    RootCargo --> Pulley
    RootCargo --> WasiCommon
    RootCargo --> Fuzzing
    
    CargoLock -.unified dependencies.-> CLI
    CargoLock -.unified dependencies.-> CL
    CargoLock -.unified dependencies.-> WasiCommon
```
Sources: [Cargo.toml:180-200]()

### Workspace Members Organization

The workspace members are categorized into several logical groups:

| Category | Member Pattern | Purpose |
|----------|----------------|---------|
| CLI | Root package | `wasmtime-cli` binary and library [Cargo.toml:2-13]() |
| Cranelift | `cranelift/*` | Optimizing compiler and related tools [cranelift/Cargo.toml:2-18]() |
| Winch | `crates/wasmtime-winch` | Baseline compiler [crates/wasmtime/Cargo.toml:27]() |
| Pulley | `pulley-interpreter` | Portable bytecode interpreter [crates/wasmtime/Cargo.toml:33]() |
| Runtime Crates | `crates/wasmtime`, `crates/environ`, `crates/core`, etc. | Core runtime functionality [crates/wasmtime/Cargo.toml:2-5]() |
| WASI Implementations | `crates/wasi*` | WASI system interfaces [Cargo.toml:68-73]() |
| Internal Utilities | `crates/fiber`, `crates/jit-debug`, `crates/cache`, etc. | Supporting infrastructure [crates/wasmtime/Cargo.toml:21-32]() |
| Test Infrastructure | `crates/test-programs`, `crates/fuzzing`, `fuzz/` | Testing and fuzzing [Cargo.toml:184-185]() |

Sources: [Cargo.toml:180-200](), [scripts/publish.rs:19-87](), [crates/wasmtime/Cargo.toml:21-33]()

## Crate Categorization and Naming

Wasmtime uses a clear naming convention to distinguish between public-facing and internal crates. Many internal crates are prefixed with `wasmtime-internal-` when published to crates.io to signal they are not stable APIs.

### Code-to-Entity Mapping
This diagram maps the high-level system names to the specific crate names and paths used in the code.

Title: Wasmtime Crate Identity Mapping
```mermaid
graph LR
    subgraph "Public Crates (Stable API)"
        WasmtimePub["wasmtime<br/>(crates/wasmtime)"]
        CraneliftPub["cranelift-codegen<br/>(cranelift/codegen)"]
        WasiPub["wasmtime-wasi<br/>(crates/wasi)"]
    end
    
    subgraph "Internal Crates (Unstable/Organizational)"
        Core["wasmtime-core<br/>(crates/wasmtime-core)"]
        Fiber["wasmtime-fiber<br/>(crates/wasmtime-fiber)"]
        Cache["wasmtime-cache<br/>(crates/wasmtime-cache)"]
        Environ["wasmtime-environ<br/>(crates/environ)"]
        CraneliftInt["wasmtime-cranelift<br/>(crates/wasmtime-cranelift)"]
    end
    
    WasmtimePub --> Core
    WasmtimePub --> Fiber
    WasmtimePub --> Environ
    WasmtimePub --> CraneliftInt
    CraneliftInt --> CraneliftPub
```
Sources: [crates/wasmtime/Cargo.toml:19-32](), [cranelift/codegen/Cargo.toml:27-32]()

**Package Naming Convention:**

The workspace dependencies define a dual naming scheme where:
- **Dependency name** (used in `Cargo.toml` for local imports): `wasmtime-core`, `wasmtime-fiber`, etc.
- **Package name** (actual name on crates.io): `wasmtime-internal-core`, `wasmtime-internal-fiber`, etc.

This is explicitly configured in the workspace dependencies:
[Cargo.toml:266-267](): `wasmtime-core = { path = "crates/core", version = "=45.0.0", package = 'wasmtime-internal-core' }`
[Cargo.toml:273-274](): `wasmtime-fiber = { path = "crates/fiber", version = "=45.0.0", package = 'wasmtime-internal-fiber' }`

Sources: [Cargo.toml:235-283](), [scripts/publish.rs:93-132]()

## Workspace Dependency Management

### Unified Version Management

All workspace crates share common version numbers and metadata defined at the workspace level to ensure consistency across the monorepo.

```toml
[workspace.package]
version = "45.0.0"
authors = ["The Wasmtime Project Developers"]
edition = "2024"
rust-version = "1.85.0"
```
[Cargo.toml:189-195]()

Individual crates reference these via `version.workspace = true`, `authors.workspace = true`, etc. [Cargo.toml:3-14]()

Sources: [Cargo.toml:189-195](), [Cargo.toml:3-14]()

### Workspace Dependencies Section

The workspace defines centralized dependency versions in `[workspace.dependencies]` to avoid version fragmentation.

| Category | Examples | Purpose |
|----------|----------|---------|
| Internal Wasmtime Crates | `wasmtime`, `wasmtime-environ` | Version = "45.0.0", local paths [Cargo.toml:235-257]() |
| Internal Cranelift Crates | `cranelift-codegen`, `cranelift-frontend` | Version = "0.132.0", local paths [Cargo.toml:284-323]() |
| Bytecode Alliance Maintained | `wasmparser`, `wasm-encoder`, `wit-bindgen` | External but BA-maintained [Cargo.toml:331-359]() |
| Third-party Core | `anyhow`, `serde`, `object`, `gimli`, `tokio` | Essential external dependencies [Cargo.toml:360-443]() |

Sources: [Cargo.toml:235-443]()

### Version Pinning Strategy

Internal crates use exact version requirements (`=45.0.0`) to ensure they are always used in lockstep with the specific version of the runtime they were built for:
[Cargo.toml:244](): `wasmtime-environ = { path = "crates/environ", version = "=45.0.0" }`
[Cargo.toml:266](): `wasmtime-core = { path = "crates/core", version = "=45.0.0", package = 'wasmtime-internal-core' }`

Sources: [Cargo.toml:235-283]()

## Major Internal Crate Dependencies

### Core Runtime Dependency Graph

Title: Runtime Dependency Flow
```mermaid
graph TB
    WasmtimeCLI["wasmtime-cli<br/>(crates/wasmtime-cli)"]
    Wasmtime["wasmtime<br/>(crates/wasmtime)"]
    WasmtimeCore["wasmtime-core<br/>(crates/wasmtime-core)"]
    WasmtimeEnviron["wasmtime-environ<br/>(crates/environ)"]
    WasmtimeCranelift["wasmtime-cranelift<br/>(crates/wasmtime-cranelift)"]
    CraneliftCodegen["cranelift-codegen<br/>(cranelift/codegen)"]
    WasmParser["wasmparser<br/>(external)"]
    
    WasmtimeCLI --> Wasmtime
    WasmtimeCLI --> WasmtimeEnviron
    
    Wasmtime --> WasmtimeCore
    Wasmtime --> WasmtimeEnviron
    Wasmtime --> |optional| WasmtimeCranelift
    
    WasmtimeEnviron --> WasmtimeCore
    WasmtimeEnviron --> WasmParser
    
    WasmtimeCranelift --> WasmtimeEnviron
    WasmtimeCranelift --> CraneliftCodegen
```
Sources: [Cargo.toml:61-76](), [crates/wasmtime/Cargo.toml:20-32]()

### Cranelift Suite Internal Dependencies

The `cranelift-codegen` crate is the heart of the compilation suite, supported by specialized crates for IR handling and target support.

Title: Cranelift Internal Crate Relationships
```mermaid
graph TB
    CLCodegen["cranelift-codegen<br/>(cranelift/codegen)"]
    CLFrontend["cranelift-frontend<br/>(cranelift/frontend)"]
    CLModule["cranelift-module<br/>(cranelift/module)"]
    CLReader["cranelift-reader<br/>(cranelift/reader)"]
    CLEntity["cranelift-entity<br/>(cranelift/entity)"]
    CLBforest["cranelift-bforest<br/>(cranelift/bforest)"]
    CLBitset["cranelift-bitset<br/>(cranelift/bitset)"]
    
    CLFrontend --> CLCodegen
    CLModule --> CLCodegen
    CLReader --> CLCodegen
    
    CLCodegen --> CLEntity
    CLCodegen --> CLBforest
    CLCodegen --> CLBitset
```
Sources: [cranelift/Cargo.toml:26-36](), [cranelift/codegen/Cargo.toml:27-32]()

## Publishing Order and Topological Sorting

The `scripts/publish.rs` file defines the mandatory publication order to satisfy crates.io dependency requirements.

| Publish Order | Crate Name | Role |
|---------------|------------|------|
| 1 | `wasmtime-core` | Foundation abstractions [scripts/publish.rs:20]() |
| 2 | `cranelift-bitset` | Low-level bit manipulation [scripts/publish.rs:21]() |
| 3-4 | `pulley-interpreter` | Bytecode support [scripts/publish.rs:23-24]() |
| 5-14 | `cranelift-*` (meta/isle/entity) | Compiler infrastructure [scripts/publish.rs:25-34]() |
| 15 | `cranelift-codegen` | Main compiler backend [scripts/publish.rs:35]() |
| 44 | `wasmtime-environ` | Translation environment [scripts/publish.rs:44]() |
| 65 | `wasmtime` | Main public API [scripts/publish.rs:65]() |
| 86 | `wasmtime-cli` | Final CLI binary [scripts/publish.rs:86]() |

Sources: [scripts/publish.rs:19-87]()

## Dependency Auditing and Supply Chain Security

Wasmtime employs a rigorous auditing process using `cargo-vet` and `cargo-deny` to secure its supply chain.

### Cargo Vet Configuration
The project imports audits from trusted sources like Mozilla and Google to supplement its own first-party audits.
[supply-chain/config.toml:7-21]()

### Audit Policies
Crates are categorized by their audit requirements:
- **audit-as-crates-io = true**: Standard for most internal and public crates [supply-chain/config.toml:22-225]().
- **criteria = []**: Used for fuzzing and internal test utilities where strict production auditing is not required [supply-chain/config.toml:28-29]().

### Supply Chain Checks in CI
The CI pipeline includes automated security linting:
- **Cargo deny**: Checks for security advisories, license compatibility, and banned crates [.github/workflows/main.yml:86-101]().
- **Cargo vet**: Ensures all dependencies have been vetted by a trusted auditor [.github/workflows/main.yml:110-134]().

Sources: [supply-chain/config.toml:1-228](), [.github/workflows/main.yml:86-134](), [supply-chain/audits.toml:1-216]()

## Feature Flag Management

Wasmtime uses feature flags extensively to allow users to trim the binary size and include only necessary functionality.

### CLI Feature Cascading
The `wasmtime-cli` features often map directly to underlying library features:
- `cranelift`: Enables the optimizing compiler backend [Cargo.toml:64]().
- `winch`: Enables the baseline compiler [crates/wasmtime/Cargo.toml:171]().
- `pulley`: Enables the portable interpreter [crates/wasmtime/Cargo.toml:177]().
- `wasi-http`: Enables WASI HTTP support [Cargo.toml:73]().

Sources: [Cargo.toml:61-76](), [crates/wasmtime/Cargo.toml:130-185]()

---

# Page: Repository Organization

# Repository Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/workflows/cargo-audit.yml](.github/workflows/cargo-audit.yml)
- [.github/workflows/ci-cron-trigger.yml](.github/workflows/ci-cron-trigger.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/publish-to-cratesio.yml](.github/workflows/publish-to-cratesio.yml)
- [.github/workflows/release-process.yml](.github/workflows/release-process.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-src-tarball.sh](ci/build-src-tarball.sh)
- [ci/build-tarballs.sh](ci/build-tarballs.sh)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [ci/merge-artifacts.sh](ci/merge-artifacts.sh)
- [ci/trigger-release-branch-ci.rs](ci/trigger-release-branch-ci.rs)
- [ci/wasmtime.wxs](ci/wasmtime.wxs)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [cranelift/filetests/README.md](cranelift/filetests/README.md)
- [crates/cranelift/Cargo.toml](crates/cranelift/Cargo.toml)
- [crates/environ/Cargo.toml](crates/environ/Cargo.toml)
- [crates/wasi-nn/Cargo.toml](crates/wasi-nn/Cargo.toml)
- [crates/wasmtime/Cargo.toml](crates/wasmtime/Cargo.toml)
- [crates/wasmtime/src/lib.rs](crates/wasmtime/src/lib.rs)
- [crates/wasmtime/src/runtime.rs](crates/wasmtime/src/runtime.rs)
- [crates/wasmtime/src/runtime/fiber.rs](crates/wasmtime/src/runtime/fiber.rs)
- [crates/wasmtime/src/runtime/store/async_.rs](crates/wasmtime/src/runtime/store/async_.rs)
- [crates/wasmtime/src/sync_nostd.rs](crates/wasmtime/src/sync_nostd.rs)
- [deny.toml](deny.toml)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cli-install.md](docs/cli-install.md)
- [docs/cli-logging.md](docs/cli-logging.md)
- [docs/cli-options.md](docs/cli-options.md)
- [docs/cli.md](docs/cli.md)
- [docs/contributing-architecture.md](docs/contributing-architecture.md)
- [docs/contributing-ci.md](docs/contributing-ci.md)
- [docs/contributing-release-process.md](docs/contributing-release-process.md)
- [docs/contributing-testing.md](docs/contributing-testing.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/examples-profiling-guest.md](docs/examples-profiling-guest.md)
- [docs/examples-profiling-perf.md](docs/examples-profiling-perf.md)
- [docs/examples-profiling-vtune.md](docs/examples-profiling-vtune.md)
- [docs/examples-profiling.md](docs/examples-profiling.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/lang.md](docs/lang.md)
- [docs/security.md](docs/security.md)
- [docs/stability-tiers.md](docs/stability-tiers.md)
- [docs/stability-wasm-proposals.md](docs/stability-wasm-proposals.md)
- [examples/min-platform/embedding/wasmtime-platform.c](examples/min-platform/embedding/wasmtime-platform.c)
- [scripts/publish.rs](scripts/publish.rs)
- [supply-chain/audits.toml](supply-chain/audits.toml)
- [supply-chain/config.toml](supply-chain/config.toml)
- [supply-chain/imports.lock](supply-chain/imports.lock)

</details>



This document describes the directory layout and crate organization of the Wasmtime repository. It explains how major subsystems are organized, the naming conventions used, and how crates relate to each other within the workspace.

For information about project dependencies and supply chain management, see [1.1 Project Structure and Dependencies](). For details about the runtime architecture and compilation system, see [2 Wasmtime Runtime Architecture]() and [4 Compilation System]().

---

## Top-Level Directory Structure

The Wasmtime repository is organized as a Cargo workspace with multiple top-level directories serving distinct purposes:

```mermaid
graph TB
    Root["wasmtime/ (root)"]

    Root --> Crates["crates/<br/>Runtime & Core Components"]
    Root --> Cranelift["cranelift/<br/>Optimizing Compiler"]
    Root --> Winch["winch/<br/>Baseline Compiler"]
    Root --> Pulley["pulley/<br/>Interpreter"]
    Root --> Fuzz["fuzz/<br/>Fuzzing Targets"]
    Root --> Examples["examples/<br/>Usage Examples"]
    Root --> Docs["docs/<br/>Documentation"]
    Root --> CI[".github/<br/>CI/CD Configuration"]
    Root --> SupplyChain["supply-chain/<br/>Dependency Audits"]
    Root --> Scripts["scripts/<br/>Build & Release Tools"]

    Crates --> WasmtimeCore["wasmtime/<br/>Main Runtime API"]
    Crates --> Environ["environ/<br/>Module Environment"]
    Crates --> WASI["wasi/<br/>WASI Implementation"]
    Crates --> CLI["cli-flags/<br/>CLI options"]
    Crates --> CApi["c-api/<br/>C API Bindings"]
    Crates --> Wizer["wizer/<br/>Pre-initialization"]
    Crates --> Testing["test-programs/<br/>Test WebAssembly"]

    Cranelift --> CraneliftCodegen["codegen/<br/>Code Generation"]
    Cranelift --> CraneliftISLE["isle/<br/>Instruction Selector"]
    Cranelift --> CraneliftX64["assembler-x64/<br/>x64 Assembler"]

    Fuzz --> FuzzTargets["fuzz_targets/<br/>Individual Fuzzers"]
```

**Sources:** [Cargo.toml:181-183]()

---

## Workspace Members

The repository defines 40+ workspace members organized into functional groups. The workspace manifest at the root coordinates versioning and shared dependencies via the `[workspace]` section.

### Core Runtime Crates

| Directory Path | Crate Name | Purpose |
|----------------|------------|---------|
| `crates/wasmtime/` | `wasmtime` | Primary runtime API and public interface [crates/wasmtime/Cargo.toml:2-5]() |
| `crates/core/` | `wasmtime-internal-core` | Low-level runtime primitives [scripts/publish.rs:20-20]() |
| `crates/environ/` | `wasmtime-environ` | Module environment and types [crates/environ/Cargo.toml:2-5]() |
| `crates/cranelift/` | `wasmtime-internal-cranelift` | Cranelift integration [scripts/publish.rs:61-61]() |
| `crates/winch/` | `wasmtime-internal-winch` | Winch integration [scripts/publish.rs:64-64]() |
| `pulley/` | `pulley-interpreter` | Pulley interpreter backend [scripts/publish.rs:24-24]() |

**Sources:** [Cargo.toml:181-183](), [scripts/publish.rs:19-87]()

### WASI and Standards Support

| Directory Path | Crate Name | Purpose |
|----------------|------------|---------|
| `crates/wasi/` | `wasmtime-wasi` | Main WASI implementation [scripts/publish.rs:71-71]() |
| `crates/wasi-io/` | `wasmtime-wasi-io` | WASI I/O support [scripts/publish.rs:70-70]() |
| `crates/wasi-http/` | `wasmtime-wasi-http` | WASI HTTP support [scripts/publish.rs:72-72]() |
| `crates/wasi-nn/` | `wasmtime-wasi-nn` | WASI Neural Network API [scripts/publish.rs:73-73]() |
| `crates/wasi-threads/` | `wasmtime-wasi-threads` | WASI threads support [scripts/publish.rs:76-76]() |
| `crates/wasi-keyvalue/` | `wasmtime-wasi-keyvalue` | WASI key-value store [scripts/publish.rs:75-75]() |
| `crates/wasi-config/` | `wasmtime-wasi-config` | WASI configuration [scripts/publish.rs:74-74]() |
| `crates/wasi-tls/` | `wasmtime-wasi-tls` | WASI TLS trait definitions [scripts/publish.rs:77-77]() |
| `crates/wasi-common/` | `wasi-common` | Legacy WASI implementation |

**Sources:** [scripts/publish.rs:67-78]()

### Compiler Infrastructure

| Directory Path | Crate Name | Purpose |
|----------------|------------|---------|
| `cranelift/codegen/` | `cranelift-codegen` | Core code generator [scripts/publish.rs:35-35]() |
| `cranelift/frontend/` | `cranelift-frontend` | IR builder frontend [scripts/publish.rs:39-39]() |
| `cranelift/isle/` | `cranelift-isle` | ISLE pattern matcher [scripts/publish.rs:29-29]() |
| `cranelift/assembler-x64/` | `cranelift-assembler-x64` | x64 assembler library [scripts/publish.rs:28-28]() |
| `cranelift/entity/` | `cranelift-entity` | Entity reference types [scripts/publish.rs:30-30]() |
| `cranelift/module/` | `cranelift-module` | Module abstraction [scripts/publish.rs:38-38]() |
| `cranelift/jit/` | `cranelift-jit` | JIT compilation support [scripts/publish.rs:49-49]() |
| `winch/codegen/` | `winch-codegen` | Winch baseline compiler [scripts/publish.rs:63-63]() |

**Sources:** [scripts/publish.rs:25-50]()

---

## Crate Naming Conventions

The repository follows specific naming patterns to distinguish between public, internal, and organizational crates:

```mermaid
graph LR
    subgraph "Public Crates"
        PubWasmtime["wasmtime<br/>(API crate)"]
        PubWASI["wasmtime-wasi<br/>(WASI impl)"]
        PubCranelift["cranelift<br/>(compiler)"]
        PubCLI["wasmtime-cli<br/>(CLI tool)"]
    end

    subgraph "Internal Crates"
        IntCore["wasmtime-internal-core<br/>(Internal Primitives)"]
        IntCranelift["wasmtime-internal-cranelift<br/>(Cranelift Bridge)"]
        IntFiber["wasmtime-internal-fiber<br/>(Stack Switching)"]
        IntCache["wasmtime-internal-cache<br/>(Compilation Cache)"]
    end

    subgraph "Unpublished Crates"
        UnpubFuzz["wasmtime-fuzzing<br/>(publish = false)"]
        UnpubTests["test-programs<br/>(publish = false)"]
    end

    PubWasmtime -.->|depends on| IntCore
    PubWasmtime -.->|depends on| IntCranelift
    IntCranelift -.->|depends on| PubCranelift
```

### Public Crates
Crates intended for external use without the `wasmtime-internal-*` prefix:
- `wasmtime` - Main runtime API [scripts/publish.rs:96-96]()
- `wasmtime-wasi` - WASI implementation [scripts/publish.rs:98-98]()
- `wasmtime-cli` - Command-line interface [scripts/publish.rs:105-105]()
- `cranelift-*` - Cranelift compiler components [scripts/publish.rs:109-126]()

These crates maintain semantic versioning guarantees and have stable APIs.

### Internal Crates
Crates prefixed with `wasmtime-internal-*` in their package names signal unsupported internal implementation details. These crates use `=version` dependencies to allow breaking changes in patch releases [scripts/publish.rs:89-92]().
- `wasmtime-internal-core` [scripts/publish.rs:20-20]()
- `wasmtime-internal-cranelift` [scripts/publish.rs:61-61]()
- `wasmtime-internal-fiber` [scripts/publish.rs:59-59]()
- `wasmtime-internal-jit-debug` [scripts/publish.rs:58-58]()

**Sources:** [scripts/publish.rs:19-132]()

---

## Dependency Relationships

Crates must be published in topological dependency order. The publishing script defines this ordering in `CRATES_TO_PUBLISH` [scripts/publish.rs:19-87]().

```mermaid
graph TD
    Core["wasmtime-internal-core"]
    Bitset["cranelift-bitset"]

    PulleyMacros["pulley-macros"]
    Pulley["pulley-interpreter"]

    CoreGen["cranelift-codegen"]

    Environ["wasmtime-environ"]

    Unwinder["wasmtime-internal-unwinder"]

    Cranelift["cranelift<br/>(umbrella)"]

    ComponentUtil["wasmtime-internal-component-util"]

    WasmtimeCore["wasmtime<br/>(runtime)"]

    Wiggle["wiggle"]
    WASICommon["wasi-common"]

    WASI["wasmtime-wasi"]

    CLI["wasmtime-cli"]

    Core --> Bitset
    Core --> Environ

    PulleyMacros --> Pulley
    Bitset --> CoreGen
    Pulley --> CoreGen

    CoreGen --> Unwinder
    CoreGen --> Cranelift

    Environ --> ComponentUtil
    Environ --> WasmtimeCore

    Unwinder --> Cranelift

    Cranelift --> WasmtimeCore
    ComponentUtil --> WasmtimeCore

    WasmtimeCore --> Wiggle
    Wiggle --> WASICommon
    WASICommon --> WASI

    WasmtimeCore --> WASI
    WASI --> CLI
```

**Sources:** [scripts/publish.rs:19-87]()

---

## Directory Breakdown by Subsystem

### Cranelift Compiler (`cranelift/`)
Cranelift is organized into granular crates for the IR, code generation, and target support.
- `codegen/`: Core code generator [scripts/publish.rs:35-35]()
- `isle/`: Instruction Selection Layer Expression language [scripts/publish.rs:29-29]()
- `assembler-x64/`: Specialized x64 instruction encoder [scripts/publish.rs:28-28]()
- `frontend/`: API for building Cranelift IR [scripts/publish.rs:39-39]()

### Wasmtime Runtime (`crates/`)
The `crates/` directory contains the Wasmtime engine and its associated feature modules.
- `wasmtime/`: High-level API [crates/wasmtime/Cargo.toml:5-5]()
- `environ/`: Module translation and validation [crates/environ/Cargo.toml:5-5]()
- `wasi-*/`: Implementations of various WASI proposals [scripts/publish.rs:70-77]()
- `c-api/`: C and C++ bindings [scripts/publish.rs:80-80]()

### Pulley Interpreter (`pulley/`)
Pulley is a portable bytecode interpreter used for targets where JIT compilation is not available or desired [Cargo.toml:95-95]().
- `pulley-interpreter`: The execution engine [scripts/publish.rs:24-24]()
- `pulley-macros`: Code generation for the interpreter [scripts/publish.rs:23-23]()

---

## Testing and Quality Infrastructure

### Fuzzing Architecture
Fuzzing is a first-class citizen in the repository, with targets located in the `fuzz/` directory [Cargo.toml:181-183]().

```mermaid
graph TB
    subgraph "Fuzzing Infrastructure"
        FuzzingCrate["wasmtime-fuzzing<br/>(crates/fuzzing/)"]
        Oracles["oracles/<br/>Execution Oracles"]
    end

    subgraph "Fuzz Targets"
        Compile["fuzz_targets/compile.rs"]
        Instantiate["fuzz_targets/instantiate.rs"]
        Differential["fuzz_targets/differential.rs"]
    end

    subgraph "Execution Engines"
        Wasmtime["WasmtimeInstance"]
        V8["V8Engine"]
        SpecInterp["SpecInterpreter"]
    end

    Differential --> Oracles
    Oracles --> Wasmtime
    Oracles --> V8
    Oracles --> SpecInterp
```

**Sources:** [Cargo.toml:181-183]()

### Supply Chain Security
The repository uses `cargo-vet` to ensure all dependencies are audited and vetted [supply-chain/config.toml:4-5]().
- `supply-chain/config.toml`: Defines trusted publishers and audit policies [supply-chain/config.toml:7-21]().
- `supply-chain/audits.toml`: Records manual audits by Bytecode Alliance members [supply-chain/audits.toml:19-25]().
- `supply-chain/imports.lock`: Tracks imported audits from external organizations like Google and Mozilla [supply-chain/imports.lock:1-240]().

---

## CI/CD and Publishing Workflow

### CI Pipeline
The GitHub Actions workflow in `.github/workflows/main.yml` manages the quality gates for every PR.
- **Formatting**: Runs `rustfmt` and `clang-format` [ .github/workflows/main.yml:39-83]().
- **Security**: Runs `cargo deny` and `cargo vet` [ .github/workflows/main.yml:86-134]().
- **Testing**: Dynamically determines a test matrix based on modified files [ .github/workflows/main.yml:167-182]().

### Publishing Workflow
The release process is automated via the `scripts/publish.rs` tool.
- `bump`: Updates crate versions across the workspace [scripts/publish.rs:167-175]().
- `verify`: Checks if crates can be successfully published to crates.io [scripts/publish.rs:210-212]().
- `publish`: Publishes crates in the correct topological order, with retries for index propagation [scripts/publish.rs:177-197]().

**Sources:** [.github/workflows/main.yml:1-182](), [scripts/publish.rs:1-216]()

---

# Page: Wasmtime Runtime Architecture

# Wasmtime Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/assembler-x64/meta/src/dsl/features.rs](cranelift/assembler-x64/meta/src/dsl/features.rs)
- [cranelift/assembler-x64/meta/src/instructions/pma.rs](cranelift/assembler-x64/meta/src/instructions/pma.rs)
- [cranelift/codegen/meta/src/isa/x86.rs](cranelift/codegen/meta/src/isa/x86.rs)
- [cranelift/codegen/meta/src/shared/settings.rs](cranelift/codegen/meta/src/shared/settings.rs)
- [cranelift/codegen/src/isa/call_conv.rs](cranelift/codegen/src/isa/call_conv.rs)
- [cranelift/codegen/src/settings.rs](cranelift/codegen/src/settings.rs)
- [cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif](cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif)
- [cranelift/native/src/lib.rs](cranelift/native/src/lib.rs)
- [crates/cli-flags/Cargo.toml](crates/cli-flags/Cargo.toml)
- [crates/cli-flags/src/lib.rs](crates/cli-flags/src/lib.rs)
- [crates/cli-flags/src/opt.rs](crates/cli-flags/src/opt.rs)
- [crates/environ/src/tunables.rs](crates/environ/src/tunables.rs)
- [crates/fuzzing/src/generators/config.rs](crates/fuzzing/src/generators/config.rs)
- [crates/fuzzing/src/generators/memory.rs](crates/fuzzing/src/generators/memory.rs)
- [crates/wasi-http/tests/all/main.rs](crates/wasi-http/tests/all/main.rs)
- [crates/wasmtime/src/config.rs](crates/wasmtime/src/config.rs)
- [crates/wasmtime/src/engine.rs](crates/wasmtime/src/engine.rs)
- [crates/wasmtime/src/engine/serialization.rs](crates/wasmtime/src/engine/serialization.rs)
- [crates/wasmtime/src/runtime/externals/global.rs](crates/wasmtime/src/runtime/externals/global.rs)
- [crates/wasmtime/src/runtime/externals/table.rs](crates/wasmtime/src/runtime/externals/table.rs)
- [crates/wasmtime/src/runtime/func.rs](crates/wasmtime/src/runtime/func.rs)
- [crates/wasmtime/src/runtime/func/typed.rs](crates/wasmtime/src/runtime/func/typed.rs)
- [crates/wasmtime/src/runtime/instance.rs](crates/wasmtime/src/runtime/instance.rs)
- [crates/wasmtime/src/runtime/linker.rs](crates/wasmtime/src/runtime/linker.rs)
- [crates/wasmtime/src/runtime/memory.rs](crates/wasmtime/src/runtime/memory.rs)
- [crates/wasmtime/src/runtime/store.rs](crates/wasmtime/src/runtime/store.rs)
- [crates/wasmtime/src/runtime/store/func_refs.rs](crates/wasmtime/src/runtime/store/func_refs.rs)
- [crates/wasmtime/src/runtime/trampoline/global.rs](crates/wasmtime/src/runtime/trampoline/global.rs)
- [crates/wasmtime/src/runtime/trampoline/memory.rs](crates/wasmtime/src/runtime/trampoline/memory.rs)
- [crates/wasmtime/src/runtime/trampoline/table.rs](crates/wasmtime/src/runtime/trampoline/table.rs)
- [crates/wasmtime/src/runtime/trampoline/tag.rs](crates/wasmtime/src/runtime/trampoline/tag.rs)
- [crates/wasmtime/src/runtime/values.rs](crates/wasmtime/src/runtime/values.rs)
- [crates/wasmtime/src/runtime/vm.rs](crates/wasmtime/src/runtime/vm.rs)
- [crates/wasmtime/src/runtime/vm/instance.rs](crates/wasmtime/src/runtime/vm/instance.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs](crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs)
- [crates/wasmtime/src/runtime/vm/libcalls.rs](crates/wasmtime/src/runtime/vm/libcalls.rs)
- [crates/wasmtime/src/runtime/vm/table.rs](crates/wasmtime/src/runtime/vm/table.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers.rs](crates/wasmtime/src/runtime/vm/traphandlers.rs)
- [src/bin/wasmtime.rs](src/bin/wasmtime.rs)
- [src/commands.rs](src/commands.rs)
- [src/commands/run.rs](src/commands/run.rs)
- [src/commands/serve.rs](src/commands/serve.rs)
- [src/common.rs](src/common.rs)
- [tests/all/cli_tests.rs](tests/all/cli_tests.rs)
- [tests/all/gc.rs](tests/all/gc.rs)

</details>





## Purpose and Scope

This document describes the core runtime architecture of Wasmtime, focusing on the fundamental abstractions that enable WebAssembly execution: `Engine`, `Store`, `Module`, and `Instance`. It explains how these components work together to provide a safe, efficient, and configurable runtime for executing WebAssembly code.

For information about specific configuration options and compilation settings, see [Engine and Configuration](#2.1). For details on memory management strategies, see [Memory Management](#2.4). For the component model architecture, see [Component Model](#2.6).

## Core Architecture Abstractions

Wasmtime's runtime is built around a clear separation of concerns through four primary types:

**`Engine`** - A globally shared compilation environment that holds immutable configuration and compilation state. It manages the compiler backend (Cranelift, Winch, or Pulley), enabled WebAssembly features, and compilation settings. An `Engine` is thread-safe and typically one per process. [crates/wasmtime/src/engine.rs:45-48]()

**`Config`** - A builder for configuring an `Engine` before creation. It specifies compilation strategy, memory limits, enabled features, and runtime behavior. Configuration is validated and frozen when the `Engine` is created. [crates/wasmtime/src/config.rs:154-155]()

**`Module`** - A compiled WebAssembly module containing executable code. Modules are the result of compilation and can be instantiated multiple times. They are immutable, thread-safe, and can be serialized for ahead-of-time (AOT) compilation workflows. [crates/wasmtime/src/lib.rs:123-133]()

**`Store`** - A runtime container that owns all mutable WebAssembly state for a set of instances. It provides isolation between different instantiations and is not thread-safe. Each `Store` has a user-defined data type `T` for host state. [crates/wasmtime/src/runtime/store.rs:141-155]()

**`Instance`** - A runtime instantiation of a `Module` within a `Store`. It represents a live WebAssembly module with allocated memories, tables, and globals that can execute functions. [crates/wasmtime/src/runtime/vm/instance.rs:49-58]()

Sources: [crates/wasmtime/src/lib.rs:92-137](), [crates/wasmtime/src/engine.rs:23-48](), [crates/wasmtime/src/runtime/store.rs:1-78](), [crates/wasmtime/src/runtime/vm/instance.rs:49-58]()

## Engine/Store/Module Relationships

```mermaid
graph TB
    Config["Config<br/>(Builder Pattern)"]
    Engine["Engine<br/>(Arc&lt;EngineInner&gt;)"]
    Store["Store&lt;T&gt;<br/>(Mutable State)"]
    Module["Module<br/>(Arc&lt;ModuleInner&gt;)"]
    Instance["Instance<br/>(Runtime Object)"]
    
    Config -->|"Engine::new(config)"| Engine
    Engine -->|"Module::new(engine, wasm)"| Module
    Engine -->|"Store::new(engine, host_data)"| Store
    Module -->|"Instance::new(store, module, imports)"| Instance
    Store -->|"provides context"| Instance
    
    subgraph "EngineInner Contents"
        Compiler["compiler: Option&lt;Box&lt;dyn wasmtime_environ::Compiler&gt;&gt;"]
        Tunables["tunables: Tunables"]
        Features["features: WasmFeatures"]
        Allocator["allocator: Box&lt;dyn crate::runtime::vm::InstanceAllocator&gt;"]
        TypeRegistry["signatures: TypeRegistry"]
    end
    
    Engine -.->|contains| Compiler
    Engine -.->|contains| Tunables
    Engine -.->|contains| Features
    Engine -.->|contains| Allocator
    Engine -.->|contains| TypeRegistry
    
    subgraph "Instance Structure"
        RuntimeInfo["runtime_info: ModuleRuntimeInfo"]
        Memories["memories: TryPrimaryMap&lt;DefinedMemoryIndex, (MemoryAllocationIndex, Memory)&gt;"]
        Tables["tables: TryPrimaryMap&lt;DefinedTableIndex, (TableAllocationIndex, Table)&gt;"]
        VMContext["vmctx: OwnedVMContext&lt;VMContext&gt;"]
    end
    
    Instance -.->|contains| RuntimeInfo
    Instance -.->|contains| Memories
    Instance -.->|contains| Tables
    Instance -.->|contains| VMContext
```

Sources: [crates/wasmtime/src/engine.rs:50-76](), [crates/wasmtime/src/runtime/store.rs:141-160](), [crates/wasmtime/src/runtime/vm/instance.rs:92-155]()

## Compilation vs Runtime Separation

Wasmtime maintains a strict separation between compilation-time concerns (immutable, associated with `Engine`) and runtime concerns (mutable, associated with `Store`):

| Concern | Owner | Mutability | Thread-Safety |
|---------|-------|------------|---------------|
| Compiler backend selection | `Engine` | Immutable | Thread-safe |
| Compiled code | `Module` | Immutable | Thread-safe |
| Type information | `Engine::TypeRegistry` | Append-only | Thread-safe |
| WebAssembly features | `Engine::features` | Immutable | Thread-safe |
| Instance allocator | `Engine::allocator` | Immutable | Thread-safe |
| Memory contents | `Store` | Mutable | Not thread-safe |
| Table contents | `Store` | Mutable | Not thread-safe |
| Global values | `Store` | Mutable | Not thread-safe |
| Host State | `Store<T>` | Mutable | Not thread-safe |
| Epochs | `Engine::epoch` | Atomic | Thread-safe |

This separation enables:
- **Efficient multi-instantiation**: One compiled `Module` can be instantiated many times with different `Store`s.
- **Parallel compilation**: Multiple modules can be compiled concurrently using `run_maybe_parallel`. [crates/wasmtime/src/engine.rs:186-192]()
- **Safe sharing**: `Engine` and `Module` can be shared across threads; `Store` cannot. [crates/wasmtime/src/engine.rs:23-28]()
- **Flexible resource management**: Each `Store` can have different resource limits via `StoreLimits`. [crates/wasmtime/src/runtime/store.rs:57-58]()

Sources: [crates/wasmtime/src/lib.rs:165-168](), [crates/wasmtime/src/engine.rs:50-76](), [crates/wasmtime/src/runtime/store.rs:1-78]()

## Module Lifecycle: From Bytes to Execution

```mermaid
graph LR
    Bytes["WebAssembly<br/>Binary Bytes"]
    Parsing["wasmparser::Parser<br/>wasmparser::Validator"]
    Translation["ModuleEnvironment<br/>(wasmtime_environ)"]
    Compilation["Compiler Backend<br/>(Cranelift/Winch/Pulley)"]
    Object["ELF Object File<br/>(in-memory)"]
    Module["Module"]
    Instantiation["Instance::new<br/>(allocate resources)"]
    Instance["Instance<br/>(runnable)"]
    Execution["func.call()<br/>(execute code)"]
    
    Bytes -->|"Module::new"| Parsing
    Parsing -->|"validate & translate"| Translation
    Translation -->|"ModuleTranslation"| Compilation
    Compilation -->|"compile functions"| Object
    Object -->|"load code"| Module
    Module -->|"with Store"| Instantiation
    Instantiation -->|"allocate memories,<br/>tables, globals"| Instance
    Instance -->|"get exported func"| Execution
    
    subgraph "Compilation Phase (Engine-owned)"
        Parsing
        Translation
        Compilation
        Object
    end
    
    subgraph "Runtime Phase (Store-owned)"
        Instantiation
        Instance
        Execution
    end
```

**Compilation Phase Steps:**

1. **Parsing & Validation**: The input bytes are parsed and validated to ensure the WebAssembly binary is well-formed. [crates/wasmtime/src/engine.rs:108-110]()
2. **Translation**: Converts the validated WebAssembly into Wasmtime's internal representation, extracting type information and function bodies.
3. **Compilation**: The compiler backend (Cranelift, Winch, or Pulley) compiles each WebAssembly function to native machine code or bytecode. [crates/wasmtime/src/engine.rs:127-132]()
4. **Linking & Object Generation**: Compiled functions are linked together and embedded into an in-memory ELF object file with metadata sections. [crates/wasmtime/src/engine/serialization.rs:131-136]()

**Runtime Phase Steps:**

1. **Instantiation**: When `Instance::new()` is called, the `InstanceAllocator` (either `OnDemandInstanceAllocator` or `PoolingInstanceAllocator`) allocates resources for the instance. [crates/wasmtime/src/runtime/vm/instance/allocator.rs:134-146]()
2. **Initialization**: Linear memories are initialized from data segments, tables are populated from element segments, and global initializers are executed. [crates/wasmtime/src/runtime/vm/instance.rs:116-126]()
3. **Execution**: Exported functions can be retrieved and called, executing the compiled native code through trampolines. [crates/wasmtime/src/runtime/func.rs:106-111]()

Sources: [crates/wasmtime/src/engine.rs:108-173](), [crates/wasmtime/src/runtime/vm/instance.rs:49-91](), [crates/wasmtime/src/runtime/vm/instance/allocator.rs:134-184]()

## Configuration Flow

```mermaid
graph TB
    ConfigStruct["Config"]
    ConfigTunables["ConfigTunables"]
    Features["WasmFeatures"]
    CompilerConfig["CompilerConfig"]
    
    ConfigStruct -->|contains| ConfigTunables
    ConfigStruct -->|contains| Features
    ConfigStruct -->|contains| CompilerConfig
    
    Validate["Config::validate()"]
    ConfigStruct -->|"Engine::new()"| Validate
    
    Tunables["Tunables"]
    FinalFeatures["WasmFeatures"]
    Compiler["Box&lt;dyn wasmtime_environ::Compiler&gt;"]
    
    Validate -->|produces| Tunables
    Validate -->|produces| FinalFeatures
    Validate -->|"build_compiler()"| Compiler
    
    EngineInner["EngineInner"]
    
    Tunables --> EngineInner
    FinalFeatures --> EngineInner
    Compiler --> EngineInner
```

The configuration flow validates that all settings are compatible and produces immutable configuration state stored in the `Engine`:

1. **User Configuration**: Users call methods on `Config` like `wasm_simd(true)`, `consume_fuel(true)`, etc. [crates/wasmtime/src/config.rs:154-196]()
2. **Validation**: `Config::validate()` checks compatibility of settings and produces validated `Tunables` and `WasmFeatures`. [crates/wasmtime/src/engine.rs:110]()
3. **Compiler Building**: If a compiler is enabled, `Config::build_compiler()` constructs the compiler backend with validated settings. [crates/wasmtime/src/engine.rs:128]()
4. **Engine Storage**: All validated configuration is stored immutably in `EngineInner`. [crates/wasmtime/src/engine.rs:142-171]()

Sources: [crates/wasmtime/src/engine.rs:108-173](), [crates/wasmtime/src/config.rs:154-196]()

## Type System and Validation

Wasmtime maintains a central type registry in the `Engine` that ensures type safety across module boundaries. The `TypeRegistry` (defined in `crates/wasmtime/src/runtime/type_registry.rs`) deduplicates types across modules and provides canonical type identifiers (`VMSharedTypeIndex`) used for runtime type checks during linking and indirect calls. [crates/wasmtime/src/engine.rs:63]()

Sources: [crates/wasmtime/src/engine.rs:63-76](), [crates/wasmtime/src/runtime/func.rs:9-13]()

## Serialization and Deserialization

Wasmtime supports AOT compilation workflows through module serialization.

**Serialization Path:**
1. `Module::serialize()` encodes the ELF object containing compiled code and metadata.
2. Metadata includes `Engine` configuration via `append_compiler_info`. [crates/wasmtime/src/engine/serialization.rs:131-132]()

**Deserialization Path:**
1. `Module::deserialize()` loads the ELF object from bytes.
2. `check_compatible()` validates that the serialized `Engine` configuration matches the current `Engine`. [crates/wasmtime/src/engine/serialization.rs:49]()
3. Checks include version strings, compiler settings, and tunables. [crates/wasmtime/src/engine/serialization.rs:118-128]()

Sources: [crates/wasmtime/src/engine/serialization.rs:1-128](), [crates/wasmtime/src/engine/serialization.rs:131-149]()

## Instance Allocation Strategies

Wasmtime provides two instance allocation strategies:

**On-Demand Allocation** (`InstanceAllocationStrategy::OnDemand`):
- Resources related to a module instance are allocated at instantiation time and immediately deallocated when the `Store` referencing the instance is dropped. [crates/wasmtime/src/config.rs:41-47]()

**Pooling Allocation** (`InstanceAllocationStrategy::Pooling`):
- A pool of resources is created in advance and module instantiation reuses resources from the pool. Resources are returned to the pool when the `Store` referencing the instance is dropped. [crates/wasmtime/src/config.rs:48-61]()
- Provides strict resource limits and enables features like Memory Protection Keys (MPK). [crates/cli-flags/src/lib.rs:117-122]()

Sources: [crates/wasmtime/src/config.rs:37-82](), [crates/wasmtime/src/runtime/vm/instance/allocator.rs:30-40](), [crates/cli-flags/src/lib.rs:117-122]()

## Store Context Pattern

Wasmtime uses a context pattern to safely pass store references through the API. Types like `StoreContext<T>` and `StoreContextMut<T>` provide views into the underlying `StoreInner<T>` and `StoreOpaque` structures. [crates/wasmtime/src/runtime/store.rs:24-34]()

- `Store<T>`: An owned reference to a store, the "root of everything". [crates/wasmtime/src/runtime/store.rs:28]()
- `StoreOpaque`: The primary internal reference that Wasmtime uses, lacking access to the host data `T`. [crates/wasmtime/src/runtime/store.rs:52-57]()
- `AsContext` / `AsContextMut`: Traits that allow types to be converted into store contexts for API calls. [crates/wasmtime/src/runtime/store.rs:32-33]()

Sources: [crates/wasmtime/src/runtime/store.rs:1-78]()

---

# Page: Engine and Configuration

# Engine and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/assembler-x64/meta/src/dsl/features.rs](cranelift/assembler-x64/meta/src/dsl/features.rs)
- [cranelift/assembler-x64/meta/src/instructions/pma.rs](cranelift/assembler-x64/meta/src/instructions/pma.rs)
- [cranelift/codegen/meta/src/isa/x86.rs](cranelift/codegen/meta/src/isa/x86.rs)
- [cranelift/codegen/meta/src/shared/settings.rs](cranelift/codegen/meta/src/shared/settings.rs)
- [cranelift/codegen/src/isa/call_conv.rs](cranelift/codegen/src/isa/call_conv.rs)
- [cranelift/codegen/src/settings.rs](cranelift/codegen/src/settings.rs)
- [cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif](cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif)
- [cranelift/native/src/lib.rs](cranelift/native/src/lib.rs)
- [crates/cache/build.rs](crates/cache/build.rs)
- [crates/cache/src/config.rs](crates/cache/src/config.rs)
- [crates/cache/src/config/tests.rs](crates/cache/src/config/tests.rs)
- [crates/cache/src/lib.rs](crates/cache/src/lib.rs)
- [crates/cache/src/tests.rs](crates/cache/src/tests.rs)
- [crates/cache/src/worker.rs](crates/cache/src/worker.rs)
- [crates/cache/src/worker/tests.rs](crates/cache/src/worker/tests.rs)
- [crates/cli-flags/Cargo.toml](crates/cli-flags/Cargo.toml)
- [crates/cli-flags/src/lib.rs](crates/cli-flags/src/lib.rs)
- [crates/cli-flags/src/opt.rs](crates/cli-flags/src/opt.rs)
- [crates/environ/src/tunables.rs](crates/environ/src/tunables.rs)
- [crates/fuzzing/src/generators/config.rs](crates/fuzzing/src/generators/config.rs)
- [crates/fuzzing/src/generators/memory.rs](crates/fuzzing/src/generators/memory.rs)
- [crates/wasi-http/tests/all/main.rs](crates/wasi-http/tests/all/main.rs)
- [crates/wasmtime/src/config.rs](crates/wasmtime/src/config.rs)
- [crates/wasmtime/src/engine.rs](crates/wasmtime/src/engine.rs)
- [crates/wasmtime/src/engine/serialization.rs](crates/wasmtime/src/engine/serialization.rs)
- [src/bin/wasmtime.rs](src/bin/wasmtime.rs)
- [src/commands.rs](src/commands.rs)
- [src/commands/run.rs](src/commands/run.rs)
- [src/commands/serve.rs](src/commands/serve.rs)
- [src/common.rs](src/common.rs)
- [tests/all/cli_tests.rs](tests/all/cli_tests.rs)

</details>



This document describes the `Engine` and `Config` types in Wasmtime, which together form the foundation for WebAssembly compilation and execution. The `Engine` represents a configured compilation environment, while `Config` provides the builder pattern for specifying all compilation and runtime settings.

For information about module compilation, see page 4. For details on the Store and instance management, see [Store and Instance Model](#2.2). For pooling allocator configuration specifics, see [Pooling Allocator](#2.4.1).

## Overview

The `Engine` is Wasmtime's global context for compilation and management of WebAssembly modules. It is created from a `Config` and encapsulates:
- Compilation strategy (Cranelift, Winch, or Pulley)
- Target architecture and platform settings
- WebAssembly feature flags
- Runtime tunables (memory limits, fuel, epochs, etc.)
- Profiling and debugging configuration
- Instance allocation strategy

An `Engine` is thread-safe, cloneable (shallow copy), and designed to be shared across multiple `Store` instances. Once created, an `Engine` is immutable—all configuration must be done through `Config` before calling `Engine::new()`.

**Sources:** [crates/wasmtime/src/engine.rs:23-48](), [crates/wasmtime/src/config.rs:136-154]()

## Core Types and Relationships

```mermaid
graph TB
    Config["Config<br/>crates/wasmtime/src/config.rs:155"]
    EngineNew["Engine::new(config: &Config)<br/>crates/wasmtime/src/engine.rs:108"]
    Engine["Engine { inner: Arc&lt;EngineInner&gt; }<br/>crates/wasmtime/src/engine.rs:46"]
    EngineInner["EngineInner<br/>crates/wasmtime/src/engine.rs:50"]
    
    CompilerConfig["compiler_config: Option&lt;CompilerConfig&gt;<br/>crates/wasmtime/src/config.rs:161"]
    Tunables["tunables: Tunables<br/>crates/environ/src/tunables.rs:63"]
    Features["features: WasmFeatures<br/>wasmparser crate"]
    
    CompilerTrait["compiler: Option&lt;Box&lt;dyn Compiler&gt;&gt;<br/>crates/wasmtime/src/engine.rs:55"]
    Allocator["allocator: Box&lt;dyn InstanceAllocator&gt;<br/>crates/wasmtime/src/engine.rs:57"]
    GcRuntime["gc_runtime: Option&lt;Arc&lt;dyn GcRuntime&gt;&gt;<br/>crates/wasmtime/src/engine.rs:59"]
    Profiler["profiler: Box&lt;dyn ProfilingAgent&gt;<br/>crates/wasmtime/src/engine.rs:61"]
    TypeRegistry["signatures: TypeRegistry<br/>crates/wasmtime/src/engine.rs:63"]
    Epoch["epoch: AtomicU64<br/>crates/wasmtime/src/engine.rs:65"]
    
    Config -->|"validate()"| EngineNew
    EngineNew -->|"creates"| Engine
    Engine -->|"contains"| EngineInner
    
    EngineInner --> CompilerConfig
    EngineInner --> Tunables
    EngineInner --> Features
    EngineInner --> CompilerTrait
    EngineInner --> Allocator
    EngineInner --> GcRuntime
    EngineInner --> Profiler
    EngineInner --> TypeRegistry
    EngineInner --> Epoch
    
    Config -.->|"config.validate()"| Tunables
    Config -.->|"config.build_compiler()"| CompilerTrait
```

**Diagram: Core Configuration Types and Their Code Locations**

This diagram shows how `Config` serves as a builder that validates settings and constructs the immutable `Engine`. The `Engine` is a shallow wrapper around `Arc<EngineInner>` (defined at [crates/wasmtime/src/engine.rs:46-48]()), which contains all configuration and runtime components in its fields (lines 50-76).

**Sources:** [crates/wasmtime/src/engine.rs:46-76](), [crates/wasmtime/src/config.rs:155-196]()

## Config Structure

The `Config` struct is defined at [crates/wasmtime/src/config.rs:159-196]() and contains the following major components:

| Component | Type | Line | Purpose |
|-----------|------|------|---------|
| `compiler_config` | `Option<CompilerConfig>` | 161 | Compiler strategy and settings (Cranelift/Winch) |
| `target` | `Option<target_lexicon::Triple>` | 162 | Target platform for compilation |
| `collector` | `Collector` | 164 | Garbage collector implementation |
| `profiling_strategy` | `ProfilingStrategy` | 165 | Profiling agent selection |
| `tunables` | `ConfigTunables` | 166 | Runtime behavior settings overlay |
| `cache` | `Option<Cache>` | 168 | Compiled module cache |
| `mem_creator` | `Option<Arc<dyn RuntimeMemoryCreator>>` | 170 | Custom memory allocator |
| `custom_code_memory` | `Option<Arc<dyn CustomCodeMemory>>` | 172 | Custom code memory allocator |
| `allocation_strategy` | `InstanceAllocationStrategy` | 174 | OnDemand or Pooling allocation |
| `max_wasm_stack` | `usize` | 175 | Maximum WebAssembly stack size |
| `enabled_features` | `WasmFeatures` | 178 | Explicitly enabled WebAssembly proposals |
| `disabled_features` | `WasmFeatures` | 180 | Explicitly disabled WebAssembly proposals |
| `wasm_backtrace_details_env_used` | `bool` | 181 | Whether WASMTIME_BACKTRACE_DETAILS env var is used |
| `wasm_backtrace_max_frames` | `Option<NonZeroUsize>` | 182 | Max backtrace frames |
| `native_unwind_info` | `Option<bool>` | 183 | Generate native unwind info (.eh_frame) |
| `async_stack_size` | `usize` | 185 | Async stack size |
| `async_stack_zeroing` | `bool` | 186 | Zero async stack on allocation |
| `stack_creator` | `Option<Arc<dyn RuntimeFiberStackCreator>>` | 188 | Custom stack creator for async |
| `module_version` | `ModuleVersionStrategy` | 190 | Serialization versioning strategy |
| `parallel_compilation` | `bool` | 191 | Enable parallel compilation |
| `rr_config` | `RRConfig` | 192 | Record/Replay configuration |
| `macos_use_mach_ports` | `bool` | 193 | Use Mach ports for signal handling on macOS |
| `coredump_on_trap` | `bool` | 194 | Generate coredump on trap |
| `coredump_dir` | `Option<PathBuf>` | 195 | Directory for coredumps |
| `coredump_gzip` | `bool` | 196 | Gzip coredumps |

**Sources:** [crates/wasmtime/src/config.rs:159-196]()

## Engine Structure

The `Engine` type is defined at [crates/wasmtime/src/engine.rs:46-48]() as a lightweight handle:

```rust
pub struct Engine {
    inner: Arc<EngineInner>,
}
```

The `EngineInner` struct at [crates/wasmtime/src/engine.rs:50-76]() contains the core state:

| Field | Type | Line | Purpose |
|-------|------|------|---------|
| `config` | `Config` | 51 | Original configuration |
| `features` | `WasmFeatures` | 52 | Enabled WebAssembly proposals |
| `tunables` | `Tunables` | 53 | Validated runtime settings |
| `compiler` | `Option<Box<dyn wasmtime_environ::Compiler>>` | 55 | Compilation backend |
| `allocator` | `Box<dyn InstanceAllocator>` | 57 | Instance allocation strategy |
| `gc_runtime` | `Option<Arc<dyn GcRuntime>>` | 59 | GC implementation |
| `profiler` | `Box<dyn ProfilingAgent>` | 61 | Profiling agent |
| `signatures` | `TypeRegistry` | 63 | Function signature interning cache |
| `epoch` | `AtomicU64` | 65 | Epoch counter for interruption |
| `compatible_with_native_host` | `crate::sync::OnceLock<Result<(), String>>` | 68 | Cache for native host compatibility check |
| `empty_module_runtime_info` | `ModuleRuntimeInfo` | 75 | Canonical empty module info |

**Sources:** [crates/wasmtime/src/engine.rs:50-76]()

### Engine Creation Workflow

```mermaid
graph TB
    EngineNew["Engine::new(&config)<br/>crates/wasmtime/src/engine.rs:108"]
    Validate["config.validate()<br/>returns (Tunables, WasmFeatures)<br/>crates/wasmtime/src/engine.rs:110"]
    
    InitTraps["if signals_based_traps:<br/>crate::runtime::vm::init_traps()<br/>crates/wasmtime/src/engine.rs:113-124"]
    
    BuildCompiler["if config.has_compiler():<br/>config.build_compiler()<br/>crates/wasmtime/src/engine.rs:127-132"]
    
    CreateAllocator["config.build_allocator(&tunables)<br/>crates/wasmtime/src/engine.rs:147"]
    ValidateGC["if GC enabled:<br/>allocator.validate_memory()<br/>crates/wasmtime/src/engine.rs:150-155"]
    
    BuildGC["config.build_gc_runtime()<br/>crates/wasmtime/src/engine.rs:158"]
    BuildProfiler["config.build_profiler()<br/>crates/wasmtime/src/engine.rs:160"]
    
    CreateInner["Arc::new(EngineInner { ... })<br/>crates/wasmtime/src/engine.rs:142-171"]
    
    EngineNew --> Validate
    Validate --> InitTraps
    InitTraps --> BuildCompiler
    BuildCompiler --> CreateAllocator
    CreateAllocator --> ValidateGC
    ValidateGC --> BuildGC
    BuildGC --> BuildProfiler
    BuildProfiler --> CreateInner
```

**Diagram: Engine::new() Implementation Flow**

The `Engine::new()` method at [crates/wasmtime/src/engine.rs:108-173]() performs these steps:
1. Validates the configuration and extracts `Tunables` and `WasmFeatures` (line 110).
2. Initializes trap handling if signal-based traps are enabled (lines 113-124).
3. Constructs the compiler backend (lines 127-132).
4. Sets up the instance allocator and validates it against the GC heap if necessary (lines 147-156).
5. Initializes the GC runtime, profiler, and type registry (lines 158-162).

**Sources:** [crates/wasmtime/src/engine.rs:108-173]()

## Compilation Settings

### Compiler Selection and Cranelift

Cranelift settings are managed through `CompilerConfig` at [crates/wasmtime/src/config.rs:200-209](). Settings are defined in [cranelift/codegen/src/settings.rs]() and include optimization levels and ISA-specific flags.

The target platform is set via `Config::target()` at [crates/wasmtime/src/config.rs:388-393](). If no target is specified, Wasmtime defaults to the host triple. The `cranelift_native::builder()` function at [cranelift/native/src/lib.rs:16-17]() is used to detect and configure the host's ISA features.

**Sources:** [crates/wasmtime/src/config.rs:200-243](), [crates/wasmtime/src/config.rs:388-393](), [cranelift/native/src/lib.rs:16-17]()

## WebAssembly Features

WebAssembly proposal support is controlled through bitflags. The `Config` maintains `enabled_features` and `disabled_features` at [crates/wasmtime/src/config.rs:178-180]().

| Feature | Config Method | Purpose |
|---------|--------------|---------|
| Threads | `wasm_threads()` | Enable shared memory and atomics |
| SIMD | `wasm_simd()` | Enable 128-bit SIMD |
| GC | `wasm_gc()` | Enable Garbage Collection proposal |
| Memory64 | `wasm_memory64()` | Enable 64-bit linear memory |
| Component Model | `wasm_component_model()` | Enable the Component Model |

**Sources:** [crates/wasmtime/src/config.rs:799-910]()

## Tunables

The `Tunables` struct at [crates/environ/src/tunables.rs:63-186]() controls runtime behavior and code generation limits.

| Tunable | Purpose | Line |
|---------|---------|------|
| `collector` | The garbage collector implementation to use | 64 |
| `memory_reservation` | Initial virtual memory allocation for linear memories | 69 |
| `memory_guard_size` | Guard region size to catch out-of-bounds accesses | 72 |
| `debug_native` | Whether to generate native DWARF debug information | 79 |
| `debug_guest` | Whether to enable precise Wasm-level debugging | 82 |
| `debug_symbols` | Whether to insert native symbols into `*.cwasm` | 85 |
| `parse_wasm_debuginfo` | Whether to retain DWARF sections in compiled modules | 88 |
| `consume_fuel` | Enable fuel instrumentation for execution limiting | 90 |
| `operator_cost` | The cost of each operator for fuel consumption | 93 |
| `epoch_interruption` | Enable epoch-based execution interruption | 96 |
| `memory_may_move` | Whether linear memories are allowed to be reallocated | 102 |
| `guard_before_linear_memory` | Whether to have a guard region at the beginning of memory | 108 |
| `table_lazy_init` | Whether to initialize tables lazily | 111 |
| `generate_address_map` | Whether to generate an address map for debugging | 118 |
| `debug_adapter_modules` | Whether adapter modules have debug assertions | 121 |
| `relaxed_simd_deterministic` | Force deterministic lowerings for relaxed SIMD | 124 |
| `winch_callable` | Whether Wasm functions target the Winch ABI | 127 |
| `signals_based_traps` | Use OS signals (e.g., SIGILL, SIGSEGV) for traps | 130 |
| `memory_init_cow` | Whether CoW images might be used to initialize linear memories | 133 |
| `inlining` | Whether to enable inlining in Wasmtime's compilation | 136 |
| `inlining_small_callee_size` | Size of "small callees" for inlining | 139 |
| `inlining_sum_size_threshold` | General size threshold for caller+callee inlining | 142 |
| `concurrency_support` | Whether any component model concurrency feature is enabled | 150 |
| `recording` | Whether recording in RR is enabled | 153 |
| `gc_zeal_alloc_counter` | Allocation counter that triggers GC when zero | 158 |
| `gc_heap_reservation` | Initial size for GC heaps | 165 |
| `gc_heap_guard_size` | Guard page region size for GC heaps | 168 |
| `gc_heap_reservation_for_growth` | Bytes to reserve for GC heap growth | 174 |
| `gc_heap_initial_size` | Minimum initial size for GC heaps | 177 |
| `gc_heap_may_move` | Whether GC heaps are allowed to be reallocated | 183 |
| `generate_debug_info_for_profiling` | Retain metadata for profiling | 186 |

**Sources:** [crates/environ/src/tunables.rs:63-186]()

## Instance Allocation Strategies

The `InstanceAllocationStrategy` enum at [crates/wasmtime/src/config.rs:40-61]() determines how module instances are allocated:

1. **OnDemand** (default): Resources are allocated at instantiation time and deallocated when the `Store` is dropped.
2. **Pooling**: A pool of resources is created in advance. Instantiation reuses resources from the pool, improving performance for short-lived instances.

**Sources:** [crates/wasmtime/src/config.rs:40-61]()

## Serialization and Versioning

### Module Version Strategy

The `ModuleVersionStrategy` at [crates/wasmtime/src/config.rs:86-93]() defines how compiled modules are versioned during serialization:
- `WasmtimeVersion`: Uses the Cargo package version.
- `Custom(String)`: Uses a user-defined string.
- `None`: Disables version checking.

### Compatibility Checking

When loading a precompiled module, `check_compatible()` at [crates/wasmtime/src/engine/serialization.rs:49-128]() validates that the artifact is compatible with the current `Engine`. It checks:
- The Wasmtime version (lines 118-126).
- Target triple compatibility.
- Enabled WebAssembly features.
- Compiler flags and tunables (lines 127).

**Sources:** [crates/wasmtime/src/engine/serialization.rs:49-128](), [crates/wasmtime/src/config.rs:86-111]()

---

# Page: Store and Instance Model

# Store and Instance Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/environ/src/compile/module_types.rs](crates/environ/src/compile/module_types.rs)
- [crates/environ/src/gc.rs](crates/environ/src/gc.rs)
- [crates/environ/src/gc/copying.rs](crates/environ/src/gc/copying.rs)
- [crates/environ/src/gc/drc.rs](crates/environ/src/gc/drc.rs)
- [crates/environ/src/gc/null.rs](crates/environ/src/gc/null.rs)
- [crates/environ/src/module_types.rs](crates/environ/src/module_types.rs)
- [crates/environ/src/types.rs](crates/environ/src/types.rs)
- [crates/wasmtime/src/runtime/externals/global.rs](crates/wasmtime/src/runtime/externals/global.rs)
- [crates/wasmtime/src/runtime/externals/table.rs](crates/wasmtime/src/runtime/externals/table.rs)
- [crates/wasmtime/src/runtime/func.rs](crates/wasmtime/src/runtime/func.rs)
- [crates/wasmtime/src/runtime/func/typed.rs](crates/wasmtime/src/runtime/func/typed.rs)
- [crates/wasmtime/src/runtime/instance.rs](crates/wasmtime/src/runtime/instance.rs)
- [crates/wasmtime/src/runtime/linker.rs](crates/wasmtime/src/runtime/linker.rs)
- [crates/wasmtime/src/runtime/memory.rs](crates/wasmtime/src/runtime/memory.rs)
- [crates/wasmtime/src/runtime/store.rs](crates/wasmtime/src/runtime/store.rs)
- [crates/wasmtime/src/runtime/store/func_refs.rs](crates/wasmtime/src/runtime/store/func_refs.rs)
- [crates/wasmtime/src/runtime/trampoline/global.rs](crates/wasmtime/src/runtime/trampoline/global.rs)
- [crates/wasmtime/src/runtime/trampoline/memory.rs](crates/wasmtime/src/runtime/trampoline/memory.rs)
- [crates/wasmtime/src/runtime/trampoline/table.rs](crates/wasmtime/src/runtime/trampoline/table.rs)
- [crates/wasmtime/src/runtime/trampoline/tag.rs](crates/wasmtime/src/runtime/trampoline/tag.rs)
- [crates/wasmtime/src/runtime/type_registry.rs](crates/wasmtime/src/runtime/type_registry.rs)
- [crates/wasmtime/src/runtime/types.rs](crates/wasmtime/src/runtime/types.rs)
- [crates/wasmtime/src/runtime/types/matching.rs](crates/wasmtime/src/runtime/types/matching.rs)
- [crates/wasmtime/src/runtime/values.rs](crates/wasmtime/src/runtime/values.rs)
- [crates/wasmtime/src/runtime/vm.rs](crates/wasmtime/src/runtime/vm.rs)
- [crates/wasmtime/src/runtime/vm/instance.rs](crates/wasmtime/src/runtime/vm/instance.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs](crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs)
- [crates/wasmtime/src/runtime/vm/libcalls.rs](crates/wasmtime/src/runtime/vm/libcalls.rs)
- [crates/wasmtime/src/runtime/vm/table.rs](crates/wasmtime/src/runtime/vm/table.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers.rs](crates/wasmtime/src/runtime/vm/traphandlers.rs)
- [tests/all/gc.rs](tests/all/gc.rs)
- [tests/all/types.rs](tests/all/types.rs)

</details>



This page documents the `Store<T>` and `Instance` runtime architecture in Wasmtime. The `Store` serves as the container for all runtime state within a single execution context, while `Instance` represents an instantiated WebAssembly module.

For Engine configuration and compilation pipelines, see page 2.1. For Module compilation and serialization, see page 2.3. For memory allocation strategies, see page 2.4.

## Overview

The Store/Instance model enforces a clear separation between compilation state (owned by `Engine`) and runtime state (owned by `Store`):

| Component | Type | Responsibility | Lifetime |
|-----------|------|----------------|----------|
| `Engine` | Compilation context | Code generation, configuration, thread-safe sharing | Long-lived, shared across stores |
| `Store<T>` | Runtime state container | Instance state, resource limits, user data `T` | Per-execution context |
| `Instance` | Instantiated module | Exported functions, memories, tables, globals | Owned by `Store` |
| `Linker<T>` | Import resolver | Module/field name → host function/export mapping | Long-lived, shared across instantiations |

A single `Engine` can be used to create many `Store` instances, enabling efficient multi-instance scenarios where compiled code is shared but runtime state is isolated.

Sources: [crates/wasmtime/src/runtime/store.rs:141-160](), [crates/wasmtime/src/runtime/instance.rs:22-34]()

## Store Architecture

### Store as State Container

The `Store<T>` type is defined in [crates/wasmtime/src/runtime/store.rs:1-78]() and serves as the root container for all WebAssembly runtime objects. The type parameter `T` holds user-defined host data accessible from host functions. The Store uses a three-layer architecture to balance generic flexibility with monomorphic code generation:

```mermaid
graph TB
    subgraph "Store&lt;T&gt; [crates/wasmtime/src/runtime/store.rs]"
        StorePtr["Box&lt;StoreInner&lt;T&gt;&gt;<br/>(pointer-sized)"]
    end
    
    subgraph "StoreInner&lt;T&gt; [crates/wasmtime/src/runtime/store.rs]"
        UserData["data_no_provenance: T<br/>(user's host data)"]
        Opaque["inner: StoreOpaque<br/>(monomorphic state)"]
    end
    
    subgraph "StoreOpaque [crates/wasmtime/src/runtime/store.rs]"
        Engine["engine: Engine"]
        StoreData["store_data: StoreData<br/>(indexed object storage)"]
        Instances["instances: PrimaryMap&lt;InstanceId, StoreInstance&gt;"]
        Modules["modules: ModuleRegistry"]
        GcStore["gc_store: Option&lt;GcStore&gt;"]
    end
    
    subgraph "StoreData [crates/wasmtime/src/runtime/store/data.rs]"
        Funcs["funcs"]
        Tables["tables"]
        Memories["memories"]
        Globals["globals"]
    end
    
    StorePtr --> StoreInner
    StoreInner --> UserData
    StoreInner --> Opaque
    Opaque --> Engine
    Opaque --> StoreData
    Opaque --> Instances
    StoreData --> Funcs
    StoreData --> Tables
    StoreData --> Memories
    StoreData --> Globals
```

**Diagram: Store<T> Three-Layer Architecture**

Sources: [crates/wasmtime/src/runtime/store.rs:35-64](), [crates/wasmtime/src/runtime/store.rs:141-157]()

The three layers minimize monomorphization overhead:

| Layer | Purpose | Generic over T? |
|-------|---------|-----------------|
| `Store<T>` | Public API handle, wraps `Box<StoreInner<T>>` | Yes |
| `StoreInner<T>` | Holds the actual user data `T` | Yes |
| `StoreOpaque` | Primary internal state used by Wasmtime | No |
| `StoreData` | Final helper struct for indexed storage | No |

The `StoreOpaque` is the primary "internal" reference that Wasmtime uses since `T` is rarely needed by the internals of the runtime [crates/wasmtime/src/runtime/store.rs:52-57]().

### Store Identification and Instance Management

Each `Store` receives a unique `StoreId` for cross-store safety validation. Instances within a store are tracked by `InstanceId` indices into the `instances: PrimaryMap` in `StoreOpaque`:

```mermaid
graph TB
    StoreId["StoreId [crates/wasmtime/src/runtime/store.rs]"]
    InstanceId["InstanceId [crates/wasmtime/src/runtime/store.rs]"]
    StoreInstanceId["StoreInstanceId [crates/wasmtime/src/runtime/store.rs]"]
    
    Store["Store&lt;T&gt;"] --> HasId["has unique"]
    HasId --> StoreId
    
    Instance["Instance [crates/wasmtime/src/runtime/instance.rs]"] --> IndexedBy["indexed by"]
    IndexedBy --> InstanceId
    
    StoreId --> CombinedWith["combined with"]
    InstanceId --> CombinedWith
    CombinedWith --> StoreInstanceId
    
    StoreInstanceId --> ValidatesAccess["Validates cross-store access"]
    
    StoreOpaque["StoreOpaque"] --> Contains["instances:<br/>PrimaryMap&lt;InstanceId, StoreInstance&gt;"]
```

**Diagram: StoreId and InstanceId Tracking**

Sources: [crates/wasmtime/src/runtime/store.rs:188-199](), [crates/wasmtime/src/runtime/vm/instance.rs:94-96]()

The `Store` validates that WebAssembly objects (e.g., `Func`, `Memory`) are used with the store that owns them. The `StoreInstanceId` type encodes both `StoreId` and `InstanceId` to enable these safety checks at runtime [crates/wasmtime/src/runtime/store.rs:188-199]().

### Store Context Types

The `AsContext` and `AsContextMut` traits enable flexible Store access. Most Wasmtime APIs accept `impl AsContext` or `impl AsContextMut` rather than requiring `&Store<T>` or `&mut Store<T>` directly:

```mermaid
graph TB
    StoreRef["&Store&lt;T&gt;"]
    StoreMut["&mut Store&lt;T&gt;"]
    StoreCtx["StoreContext&lt;'_, T&gt;"]
    StoreCtxMut["StoreContextMut&lt;'_, T&gt;"]
    
    StoreRef -.implements.-> AsContextTrait["AsContext"]
    StoreMut -.implements.-> AsContextTrait
    StoreMut -.implements.-> AsContextMutTrait["AsContextMut"]
    StoreCtx -.implements.-> AsContextTrait
    StoreCtxMut -.implements.-> AsContextTrait
    StoreCtxMut -.implements.-> AsContextMutTrait
    
    AsContextTrait --> ReadOnlyOps["StoreContext&lt;T&gt; (~&StoreInner&lt;T&gt;)"]
    AsContextMutTrait --> MutableOps["StoreContextMut&lt;T&gt; (~&mut StoreInner&lt;T&gt;)"]
```

**Diagram: AsContext/AsContextMut Trait Implementation Hierarchy**

Sources: [crates/wasmtime/src/runtime/store.rs:24-34](), [crates/wasmtime/src/runtime/store/context.rs:1-300]()

The internal `&mut StoreInner<T>` is never handed out publicly to consumers; instead, it is wrapped in `StoreContextMut<'_, T>` to provide mutable but non-destructive access [crates/wasmtime/src/runtime/store.rs:65-72]().

## Instance Model

### Instance Structure and Lifecycle

The `Instance` struct (defined at [crates/wasmtime/src/runtime/vm/instance.rs:93-154]()) represents an instantiated WebAssembly module. It contains all runtime state used by execution except for the callstack and register state [crates/wasmtime/src/runtime/vm/instance.rs:1-3]().

```mermaid
graph TB
    Instance["Instance [crates/wasmtime/src/runtime/vm/instance.rs]"]
    
    Instance --> InstanceId["id: InstanceId"]
    Instance --> RuntimeInfo["runtime_info:<br/>ModuleRuntimeInfo"]
    Instance --> Memories["memories:<br/>TryPrimaryMap&lt;DefinedMemoryIndex, (MemoryAllocationIndex, Memory)&gt;"]
    Instance --> Tables["tables:<br/>TryPrimaryMap&lt;DefinedTableIndex, (TableAllocationIndex, Table)&gt;"]
    Instance --> Store["store:<br/>Option&lt;VMStoreRawPtr&gt;"]
    Instance --> VMCtx["vmctx: VMContext<br/>(Dynamically Sized)"]
    
    InstanceHandle["InstanceHandle [crates/wasmtime/src/runtime/vm/instance.rs]"] --> OwningPtr["Sole Owner of Instance"]
    OwningPtr --> Instance
```

**Diagram: Instance Struct Fields and Memory Layout**

Sources: [crates/wasmtime/src/runtime/vm/instance.rs:50-96](), [crates/wasmtime/src/runtime/vm/instance.rs:147-154]()

Key architectural properties:
- **Pinning**: The `Instance` type is only ever mutated through `Pin<&mut Self>` to ensure that `runtime_info` and the trailing `VMContext` remain valid and correctly described [crates/wasmtime/src/runtime/vm/instance.rs:68-91]().
- **VMContext**: Each `Instance` ends with a `VMContext` field which has a dynamic size corresponding to the `module` configured within [crates/wasmtime/src/runtime/vm/instance.rs:62-66]().
- **Ownership**: `Instance` is managed via `InstanceHandle`, which serves as the reference-counting handle and sole owner [crates/wasmtime/src/runtime/vm/instance.rs:1-3]().

### Instance Allocation

Instances are allocated via the `InstanceAllocator` trait [crates/wasmtime/src/runtime/vm/instance/allocator.rs:128](). Wasmtime provides two main implementations:
1. **OnDemandInstanceAllocator**: Allocates memory from the OS heap for each instance [crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs]().
2. **PoolingInstanceAllocator**: Uses a pre-allocated pool of memory slots for faster instantiation and better isolation [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs]().

The `InstanceAllocationRequest` encapsulates all data needed for a new instance, including the `ModuleRuntimeInfo`, `Imports`, and the target `StoreOpaque` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:42-62]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator.rs:134-184]()

## Host and Wasm Interaction

### Function Calls and Signatures

WebAssembly functions can be called dynamically (untyped) or statically (typed):

| Call Type | Method | Description |
|-----------|--------|-------------|
| **Untyped** | `Func::call` | Takes a slice of `Val` objects. Performs dynamic type checks [crates/wasmtime/src/runtime/func.rs:138-146](). |
| **Typed** | `TypedFunc::call` | Statically checked signature. Faster execution by avoiding runtime type checks [crates/wasmtime/src/runtime/func/typed.rs:1-1000](). |

Sources: [crates/wasmtime/src/runtime/func.rs:132-157]()

### Library Calls (Libcalls)

Compiled Wasm code often calls back into the runtime for complex operations (e.g., memory growth, table operations). These are defined as "libcalls" and must be entered via a Wasm-to-libcall trampoline that saves the last Wasm frame pointer (FP) and program counter (PC) for stack walking [crates/wasmtime/src/runtime/vm/libcalls.rs:7-22]().

Libcalls are defined using the `libcall!` macro which handles `catch_unwind` and conversion of return values in the face of traps [crates/wasmtime/src/runtime/vm/libcalls.rs:103-137]().

Sources: [crates/wasmtime/src/runtime/vm/libcalls.rs:1-26]()

### Type Registry

All types (functions, structs, arrays) are interned into an engine-wide `TypeRegistry` [crates/wasmtime/src/runtime/type_registry.rs:6](). This allows for fast indirect call signature checking and reference type downcasting across modules [crates/wasmtime/src/runtime/type_registry.rs:1-5]().

The registry manages the lifetime of whole recursion groups. Types stay alive as long as any type in their recursion group is kept alive [crates/wasmtime/src/runtime/type_registry.rs:70-74]().

Sources: [crates/wasmtime/src/runtime/type_registry.rs:33-82]()

---

# Page: Module and Component Loading

# Module and Component Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/assembler-x64/meta/src/dsl/features.rs](cranelift/assembler-x64/meta/src/dsl/features.rs)
- [cranelift/assembler-x64/meta/src/instructions/pma.rs](cranelift/assembler-x64/meta/src/instructions/pma.rs)
- [cranelift/codegen/meta/src/isa/x86.rs](cranelift/codegen/meta/src/isa/x86.rs)
- [cranelift/codegen/meta/src/shared/settings.rs](cranelift/codegen/meta/src/shared/settings.rs)
- [cranelift/codegen/src/isa/call_conv.rs](cranelift/codegen/src/isa/call_conv.rs)
- [cranelift/codegen/src/settings.rs](cranelift/codegen/src/settings.rs)
- [cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif](cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif)
- [cranelift/native/src/lib.rs](cranelift/native/src/lib.rs)
- [crates/cli-flags/Cargo.toml](crates/cli-flags/Cargo.toml)
- [crates/cli-flags/src/lib.rs](crates/cli-flags/src/lib.rs)
- [crates/cli-flags/src/opt.rs](crates/cli-flags/src/opt.rs)
- [crates/environ/src/compile/mod.rs](crates/environ/src/compile/mod.rs)
- [crates/environ/src/compile/module_artifacts.rs](crates/environ/src/compile/module_artifacts.rs)
- [crates/environ/src/component/names.rs](crates/environ/src/component/names.rs)
- [crates/environ/src/module_artifacts.rs](crates/environ/src/module_artifacts.rs)
- [crates/environ/src/tunables.rs](crates/environ/src/tunables.rs)
- [crates/fuzzing/src/generators/config.rs](crates/fuzzing/src/generators/config.rs)
- [crates/fuzzing/src/generators/memory.rs](crates/fuzzing/src/generators/memory.rs)
- [crates/wasi-http/tests/all/main.rs](crates/wasi-http/tests/all/main.rs)
- [crates/wasmtime/src/compile.rs](crates/wasmtime/src/compile.rs)
- [crates/wasmtime/src/config.rs](crates/wasmtime/src/config.rs)
- [crates/wasmtime/src/engine.rs](crates/wasmtime/src/engine.rs)
- [crates/wasmtime/src/engine/serialization.rs](crates/wasmtime/src/engine/serialization.rs)
- [crates/wasmtime/src/runtime/code.rs](crates/wasmtime/src/runtime/code.rs)
- [crates/wasmtime/src/runtime/code_memory.rs](crates/wasmtime/src/runtime/code_memory.rs)
- [crates/wasmtime/src/runtime/component/component.rs](crates/wasmtime/src/runtime/component/component.rs)
- [crates/wasmtime/src/runtime/component/linker.rs](crates/wasmtime/src/runtime/component/linker.rs)
- [crates/wasmtime/src/runtime/component/matching.rs](crates/wasmtime/src/runtime/component/matching.rs)
- [crates/wasmtime/src/runtime/instantiate.rs](crates/wasmtime/src/runtime/instantiate.rs)
- [crates/wasmtime/src/runtime/module.rs](crates/wasmtime/src/runtime/module.rs)
- [crates/wasmtime/src/runtime/module/registry.rs](crates/wasmtime/src/runtime/module/registry.rs)
- [crates/winch/Cargo.toml](crates/winch/Cargo.toml)
- [crates/winch/src/builder.rs](crates/winch/src/builder.rs)
- [crates/winch/src/compiler.rs](crates/winch/src/compiler.rs)
- [src/bin/wasmtime.rs](src/bin/wasmtime.rs)
- [src/commands.rs](src/commands.rs)
- [src/commands/run.rs](src/commands/run.rs)
- [src/commands/serve.rs](src/commands/serve.rs)
- [src/common.rs](src/common.rs)
- [tests/all/cli_tests.rs](tests/all/cli_tests.rs)
- [tests/all/component_model/dynamic.rs](tests/all/component_model/dynamic.rs)
- [tests/all/component_model/instance.rs](tests/all/component_model/instance.rs)
- [tests/all/component_model/linker.rs](tests/all/component_model/linker.rs)
- [tests/all/component_model/missing_async.rs](tests/all/component_model/missing_async.rs)

</details>



## Purpose and Scope

This page documents how WebAssembly modules and components are loaded, compiled, serialized, and deserialized in Wasmtime. It covers the entire lifecycle from raw WebAssembly bytes to executable compiled artifacts, including both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compilation workflows.

For information about runtime execution and instantiation, see [Store and Instance Model](2.2). For component model specifics beyond loading, see [Component Model](2.6). For compilation backends, see [Compilation System](4).

## Module and Component Core Types

Wasmtime provides two primary abstractions for compiled WebAssembly code:

**Module** - A compiled core WebAssembly module containing executable code and metadata. Defined in [crates/wasmtime/src/runtime/module.rs:132-134]().

**Component** - A compiled WebAssembly component containing one or more core modules plus component-level metadata and trampolines. Defined in [crates/wasmtime/src/runtime/component/component.rs:58-60]().

Both types are thread-safe and use `Arc` internally for cheap cloning [crates/wasmtime/src/runtime/module.rs:128-129](). They contain:
- Compiled machine code in an in-memory ELF format.
- Type information and function signatures.
- Metadata about imports/exports.
- Runtime information for instantiation.

### Code Entity Space: Module and Component Internals

The following diagram maps the high-level concepts to the specific Rust structs and `Arc` relationships used in the implementation.

```mermaid
graph TB
    subgraph "Module Internals [crates/wasmtime/src/runtime/module.rs]"
        ModuleType["Module"]
        ModuleInner["ModuleInner"]
        EngineCode["Arc&lt;EngineCode&gt;"]
        CompiledModule["CompiledModule"]
        CodeMemory["CodeMemory"]
    end
    
    subgraph "Component Internals [crates/wasmtime/src/runtime/component/component.rs]"
        ComponentType["Component"]
        ComponentInner["ComponentInner"]
        StaticModules["PrimaryMap&lt;StaticModuleIndex, Module&gt;"]
        CompiledComponentInfo["CompiledComponentInfo"]
    end
    
    ModuleType -- "inner" --> ModuleInner
    ModuleInner -- "code" --> EngineCode
    ModuleInner -- "module" --> CompiledModule
    EngineCode -- "code_memory" --> CodeMemory
    
    ComponentType -- "inner" --> ComponentInner
    ComponentInner -- "code" --> EngineCode
    ComponentInner -- "static_modules" --> StaticModules
    ComponentInner -- "info" --> CompiledComponentInfo
    StaticModules -- "contains" --> ModuleType
```

**Sources:** [crates/wasmtime/src/runtime/module.rs:132-167](), [crates/wasmtime/src/runtime/component/component.rs:58-100]()

## JIT Compilation Path

The JIT path compiles WebAssembly bytes directly into executable code at runtime.

### Module Creation

`Module::new` accepts either binary or text format WebAssembly [crates/wasmtime/src/runtime/module.rs:186-194](). The compilation process is orchestrated by `CodeBuilder` [crates/wasmtime/src/compile.rs:42-43]().

The compilation process internally:
1. Validates WebAssembly using `wasmparser::Validator` [crates/wasmtime/src/compile.rs:77-77]().
2. Translates the module structure via `ModuleEnvironment` [crates/wasmtime/src/compile.rs:80-87]().
3. Compiles functions in parallel if enabled [crates/wasmtime/src/compile.rs:91-91]().
4. Links the compiled code into an ELF object [crates/wasmtime/src/compile.rs:114-120]().

Key entry points:
- `Module::new`: [crates/wasmtime/src/runtime/module.rs:251-255]()
- `Module::from_file`: [crates/wasmtime/src/runtime/module.rs:286-289]()
- `Module::from_binary`: [crates/wasmtime/src/runtime/module.rs:324-328]()

**Sources:** [crates/wasmtime/src/runtime/module.rs:186-328](), [crates/wasmtime/src/compile.rs:60-132]()

### Component Creation

`Component::new` follows a similar pattern but involves the `Translator` for component-model-specific parsing [crates/wasmtime/src/compile.rs:160-166]().

```mermaid
graph TB
    ComponentBytes["Component Bytes"]
    Translator["wasmtime_environ::component::Translator"]
    ModuleTranslations["ModuleTranslation"]
    CompileInputs["CompileInputs"]
    Link["link_and_append_code"]
    Component["Component"]
    
    ComponentBytes --> Translator
    Translator -- "extracts modules" --> ModuleTranslations
    ModuleTranslations --> CompileInputs
    CompileInputs -- "compiles functions" --> Link
    Link --> Component
```

Components contain multiple core modules and additional trampolines. The compilation process extracts nested core modules and compiles them alongside component glue code [crates/wasmtime/src/compile.rs:168-180]().

Entry point: [crates/wasmtime/src/runtime/component/component.rs:108-162]()

**Sources:** [crates/wasmtime/src/runtime/component/component.rs:108-346](), [crates/wasmtime/src/compile.rs:142-231]()

## Memory and Type Initialization

When a module is loaded, its memory initialization strategy is determined. This is represented by the `MemoryInitialization` enum [crates/environ/src/module.rs:38-87]().

| Mode | Description | Implementation Detail |
|------|-------------|-----------------------|
| `Segmented` | Default mode; segments are processed at instantiation. | [crates/environ/src/module.rs:51-51]() |
| `Static` | Optimized mode; uses `memcpy` or `mmap` for initialization. | [crates/environ/src/module.rs:72-86]() |

Types are interned into a `TypeRegistry` within the `Engine` [crates/wasmtime/src/runtime/type_registry.rs:35-37](). For components and modules with complex types (GC/Typed Func Refs), Wasmtime manages the lifetime of whole recursion groups to handle cyclic references [crates/wasmtime/src/runtime/module/registry.rs:71-74]().

**Sources:** [crates/environ/src/module_artifacts.rs:12-87](), [crates/wasmtime/src/runtime/module/registry.rs:1-82]()

## AOT Compilation and Serialization

Wasmtime supports Ahead-Of-Time compilation where modules are compiled once and the binary artifacts saved for later use [crates/wasmtime/src/runtime/module.rs:44-47]().

### Serialization Format

Compiled artifacts are stored as ELF files with custom sections [wasmtime-environ/src/obj.rs:1-315](). These sections contain the machine code, engine configuration, and type metadata.

The serialization process extracts the code memory containing the ELF and returns an owned byte vector [crates/wasmtime/src/runtime/module.rs:617-634](). Only modules compiled in the current process can be serialized; deserialized modules lack the necessary state for re-serialization [crates/wasmtime/src/runtime/module.rs:158-160]().

### Engine Precompilation

`Engine` provides methods to compile WebAssembly into serialized bytes without creating a full `Module` or `Component` object:
- `Engine::precompile_module` [crates/wasmtime/src/engine.rs:308-314]() (Conceptually similar to CLI `compile` command).

**Sources:** [crates/wasmtime/src/runtime/module.rs:617-634](), [crates/wasmtime/src/compile.rs:1-44](), [crates/wasmtime/src/engine.rs:308-314]()

## Deserialization and Compatibility Validation

Deserialization loads previously compiled artifacts, skipping the compilation step entirely.

### Deserialization Safety

`Module::deserialize` and `Component::deserialize` are marked `unsafe` because Wasmtime executes the machine code in the artifact directly [crates/wasmtime/src/runtime/module.rs:376-385](). Users must ensure the source of the bytes is trusted.

### Compatibility Checks

During deserialization, Wasmtime validates that the artifact is compatible with the current `Engine` configuration. This is primarily handled by `Engine::check_compatible` [crates/wasmtime/src/engine/serialization.rs:49-128]().

The `Metadata` struct [crates/wasmtime/src/engine/serialization.rs:190-200]() is serialized into the ELF file and contains crucial information for compatibility checks.

```mermaid
graph TD
    A[Precompiled Bytes] --> B{Parse ELF Header};
    B -- "ELFOSABI_WASMTIME" --> C{Check ObjectKind};
    C -- "Module or Component" --> D{Extract Engine Metadata Section};
    D --> E{Check Wasmtime Version};
    E -- "Version Match" --> F{Deserialize Metadata};
    F --> G{Validate Target Triple};
    G --> H{Validate Compiler Flags};
    H --> I{Validate Tunables};
    I --> J{Validate Wasm Features};
    J -- "All Checks Pass" --> K[Load Module/Component];
    K --> L[Ready for Instantiation];
    
    B -- "Invalid ELF" --> Error[Error: Invalid Format];
    C -- "Mismatch ObjectKind" --> Error;
    D -- "Section Not Found" --> Error;
    E -- "Version Mismatch" --> Error;
    F -- "Deserialization Failed" --> Error;
    G -- "Target Mismatch" --> Error;
    H -- "Compiler Config Mismatch" --> Error;
    I -- "Tunables Mismatch" --> Error;
    J -- "Feature Mismatch" --> Error;
```

| Check | Logic |
|-------|-------|
| **Target Triple** | Architecture and OS must match [crates/wasmtime/src/engine/serialization.rs:202-202](). |
| **Compiler Flags** | Settings like `opt_level` or ISA-specific flags (e.g., AVX2) must be compatible. This includes flags inferred from the native host [cranelift/native/src/lib.rs:45-186](). |
| **Tunables** | Critical settings like `memory_reservation` must match the artifact's expectations [crates/environ/src/tunables.rs:1-200](). |
| **Features** | Wasm proposals (e.g., SIMD, Threads) must be enabled in the current engine [crates/wasmtime/src/config.rs:179-184](). |
| **Wasmtime Version** | The version string embedded in the artifact must match the current Wasmtime version, unless `ModuleVersionStrategy::None` is used [crates/wasmtime/src/engine/serialization.rs:118-124](). |

**Sources:** [crates/wasmtime/src/runtime/module.rs:365-492](), [crates/wasmtime/src/engine/serialization.rs:49-128](), [crates/wasmtime/src/engine/serialization.rs:190-200](), [crates/wasmtime/src/config.rs:179-184](), [crates/environ/src/tunables.rs:1-200](), [cranelift/native/src/lib.rs:45-186]()

## Key APIs Summary

### Module Loading

| Method | Purpose | Safety |
|--------|---------|--------|
| `Module::new` | JIT compile from bytes [crates/wasmtime/src/runtime/module.rs:251]() | Safe |
| `Module::serialize` | Save compiled module to bytes [crates/wasmtime/src/runtime/module.rs:617]() | Safe |
| `Module::deserialize` | Load precompiled artifact [crates/wasmtime/src/runtime/module.rs:365]() | Unsafe |
| `Module::from_trusted_file` | Optimized mmap-based load [crates/wasmtime/src/runtime/module.rs:352]() | Unsafe |

### Component Loading

| Method | Purpose | Safety |
|--------|---------|--------|
| `Component::new` | JIT compile component [crates/wasmtime/src/runtime/component/component.rs:167]() | Safe |
| `Component::serialize` | Save compiled component [crates/wasmtime/src/runtime/component/component.rs:346]() | Safe |
| `Component::deserialize` | Load precompiled component [crates/wasmtime/src/runtime/component/component.rs:215]() | Unsafe |

**Sources:** [crates/wasmtime/src/runtime/module.rs:185-682](), [crates/wasmtime/src/runtime/component/component.rs:108-489]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasmtime/src/runtime/vm/cow.rs](crates/wasmtime/src/runtime/vm/cow.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/index_allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/index_allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs)
- [crates/wasmtime/src/runtime/vm/memory.rs](crates/wasmtime/src/runtime/vm/memory.rs)
- [crates/wasmtime/src/runtime/vm/memory/malloc.rs](crates/wasmtime/src/runtime/vm/memory/malloc.rs)
- [crates/wasmtime/src/runtime/vm/memory/mmap.rs](crates/wasmtime/src/runtime/vm/memory/mmap.rs)
- [crates/wasmtime/src/runtime/vm/memory/shared_memory.rs](crates/wasmtime/src/runtime/vm/memory/shared_memory.rs)
- [crates/wasmtime/src/runtime/vm/memory/shared_memory_disabled.rs](crates/wasmtime/src/runtime/vm/memory/shared_memory_disabled.rs)
- [crates/wasmtime/src/runtime/vm/memory/static_.rs](crates/wasmtime/src/runtime/vm/memory/static_.rs)
- [crates/wasmtime/src/runtime/vm/mmap.rs](crates/wasmtime/src/runtime/vm/mmap.rs)
- [crates/wasmtime/src/runtime/vm/mmap_vec.rs](crates/wasmtime/src/runtime/vm/mmap_vec.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/mmap.rs](crates/wasmtime/src/runtime/vm/sys/custom/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/vm.rs](crates/wasmtime/src/runtime/vm/sys/custom/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs](crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/vm.rs](crates/wasmtime/src/runtime/vm/sys/miri/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs](crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs](crates/wasmtime/src/runtime/vm/sys/unix/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/mmap.rs](crates/wasmtime/src/runtime/vm/sys/windows/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/vm.rs](crates/wasmtime/src/runtime/vm/sys/windows/vm.rs)
- [tests/misc_testsuite/big-memory-behavior.wast](tests/misc_testsuite/big-memory-behavior.wast)
- [tests/misc_testsuite/custom-page-sizes/max-size-invalid-shared-memory.wast](tests/misc_testsuite/custom-page-sizes/max-size-invalid-shared-memory.wast)
- [tests/misc_testsuite/custom-page-sizes/max-size-invalid.wast](tests/misc_testsuite/custom-page-sizes/max-size-invalid.wast)
- [tests/misc_testsuite/memory-combos.wast](tests/misc_testsuite/memory-combos.wast)

</details>



This document describes Wasmtime's memory management system for WebAssembly linear memories. It covers the linear memory model, allocation strategies, growth operations, resource limits, and memory protection mechanisms.

For information about pooling allocator configuration and details, see [Pooling Allocator](#2.4.1). For resource limiting and protection mechanisms like fuel and epoch interruption, see [Resource Limiting and Protection](#2.4.2). For store-level memory management and instance lifecycle, see [Store and Instance Model](#2.2).

## Linear Memory Model

WebAssembly linear memories are contiguous, byte-addressable memory regions that instances use for storing data. Each memory has a minimum and optional maximum size specified in WebAssembly pages (typically 64 KiB each, though Wasmtime supports custom page sizes).

### Memory Representation

```mermaid
graph TB
    subgraph "Instance Structure"
        Instance["Instance"]
        MemoriesMap["memories: TryPrimaryMap&lt;DefinedMemoryIndex, (MemoryAllocationIndex, Memory)&gt;"]
        Instance --> MemoriesMap
    end

    subgraph "Memory Components"
        Memory["Memory"]
        MemoryAllocationIndex["MemoryAllocationIndex"]
        RuntimeLinearMemory["RuntimeLinearMemory trait"]

        Memory --> RuntimeLinearMemory
        MemoriesMap --> Memory
        MemoriesMap --> MemoryAllocationIndex
    end

    subgraph "VMContext Representation"
        VMMemoryDefinition["VMMemoryDefinition"]
        BasePtr["base: *mut u8"]
        CurrentLength["current_length: usize"]

        VMMemoryDefinition --> BasePtr
        VMMemoryDefinition --> CurrentLength
    end

    Memory --> VMMemoryDefinition

    subgraph "Physical Memory"
        MmapAllocation["Mmap/Allocation"]
        GuardPages["Guard Pages"]

        BasePtr --> MmapAllocation
        MmapAllocation --> GuardPages
    end
```

The `Memory` struct wraps a `RuntimeLinearMemory` implementation that handles the actual memory allocation. The `VMMemoryDefinition` structure is what compiled WebAssembly code accesses directly, containing the base pointer and current length.

Sources: [crates/wasmtime/src/runtime/vm/instance.rs:111-118](), [crates/wasmtime/src/runtime/vm/vmcontext.rs:1-200](), [crates/wasmtime/src/runtime/vm/memory.rs:111-113]()

### Memory Access from WebAssembly

```mermaid
graph LR
    WasmCode["Wasm Code<br/>load/store instruction"]
    VMContext["VMContext"]
    VMMemoryDef["VMMemoryDefinition<br/>at vmctx + offset"]
    BasePtr["base pointer"]
    PhysicalMem["Physical Memory"]

    WasmCode --> VMContext
    VMContext --> VMMemoryDef
    VMMemoryDef --> BasePtr
    BasePtr --> PhysicalMem

    VMMemoryDef --> CurrentLen["current_length<br/>bounds check"]
```

Compiled WebAssembly code accesses memory through the `VMContext`, which contains pointers to `VMMemoryDefinition` structures at known offsets. The base pointer and current length are used for bounds checking and address calculation. The layout of `VMContext` and the offsets of its fields are defined in the `environ` crate.

Sources: [crates/wasmtime/src/runtime/vm/instance.rs:423-458](), [crates/wasmtime/src/runtime/vm/vmcontext.rs:129-132](), [crates/environ/src/vmoffsets.rs:6-34]()

## Memory Allocation Strategies

Wasmtime supports two primary memory allocation strategies: on-demand and pooling. The allocation strategy is chosen via `Config::allocation_strategy()`.

### On-Demand Allocation

The default `OnDemandInstanceAllocator` allocates memory dynamically as needed. Each memory allocation is independent and managed by the operating system, typically via `mmap` or `VirtualAlloc`.

```mermaid
graph TB
    subgraph "On-Demand Allocation Flow"
        Request["InstanceAllocationRequest"]
        Allocator["OnDemandInstanceAllocator"]
        SystemMmap["System mmap/VirtualAlloc"]
        Memory["Memory Instance"]

        Request --> Allocator
        Allocator --> SystemMmap
        SystemMmap --> Memory
    end

    subgraph "Memory Layout"
        Reserve["Reserved Address Space<br/>based on max size"]
        Committed["Committed Pages<br/>minimum size"]
        Guard["Guard Pages"]

        Reserve --> Committed
        Reserve --> Guard
    end

    Memory --> Reserve
```

On-demand allocation uses virtual memory reservation to reserve address space for the maximum memory size, but only commits physical pages for the minimum size initially. This allows efficient growth without reallocation.

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs:1-50](), [crates/wasmtime/src/runtime/vm/instance/allocator.rs:30-31]()

### Pooling Allocation

The `PoolingInstanceAllocator` pre-allocates a pool of memory slots that can be reused across instances. This provides predictable memory usage and faster instantiation.

```mermaid
graph TB
    subgraph "Pooling Allocator Structure"
        PoolConfig["PoolingAllocationConfig"]
        MemoryPool["MemoryPool"]
        TablePool["TablePool"]
        StackPool["StackPool"]

        PoolConfig --> MemoryPool
        PoolConfig --> TablePool
        PoolConfig --> StackPool
    end

    subgraph "Memory Pool Details"
        Slots["Pre-allocated Slots"]
        SlotIndex["MemoryAllocationIndex"]
        MaxSize["max_memory_bytes"]
        
        MemoryPool --> Slots
        Slots --> SlotIndex
        PoolConfig --> MaxSize
    end

    subgraph "Instance Allocation"
        AllocRequest["InstanceAllocationRequest"]
        FindSlot["Find Free Slot"]
        ReuseSlot["Reuse Slot"]

        AllocRequest --> FindSlot
        FindSlot --> ReuseSlot
        ReuseSlot --> Slots
    end
```

The `PoolingInstanceAllocator` manages pools for memories, tables, and stacks. The `MemoryPool` itself uses a single large memory slab (`mapping`) and divides it into slots. Each slot can be protected by guard regions. When Memory Protection Keys (MPK) are enabled, the `MemoryPool` uses "stripes" to group memories with the same protection key, allowing for more efficient guard regions.

The pooling allocator configuration specifies limits like `total_memories`, `max_memory_size`, `total_tables`, and `table_elements`. Memory slots are assigned via `MemoryAllocationIndex`.

For a detailed explanation of the pooling allocator's design, including pre-allocated memory slots, instance/stack/table pools, and MPK-based protection, see [Pooling Allocator](#2.4.1).

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:1-20](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:108-143](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-52](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:1-27](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:1-17]()

## Memory Growth

WebAssembly memories can grow dynamically through the `memory.grow` instruction or the Wasmtime API. Growth is subject to the memory's maximum size and resource limits.

### Growth Flow

```mermaid
graph TB
    GrowRequest["memory.grow<br/>or Memory::grow()"]
    Libcall["memory_grow libcall"]
    ResourceLimiter["ResourceLimiter::memory_growing"]
    InstanceGrow["Instance::memory_grow"]
    MemoryGrow["Memory::grow"]
    UpdateVMContext["Update VMMemoryDefinition"]

    GrowRequest --> Libcall
    Libcall --> ResourceLimiter
    ResourceLimiter --> InstanceGrow
    InstanceGrow --> MemoryGrow
    MemoryGrow --> UpdateVMContext

    ResourceLimiter -->|"can deny"| Denied["Return -1"]

    subgraph "Async Support"
        BlockOn["block_on! macro"]
        ResourceLimiter --> BlockOn
    end
```

The growth operation proceeds through several layers:
1. **Libcall entry** - Builtin functions are defined in `libcalls.rs` and accessed via `VMBuiltinFunctionsArray`.
2. **Resource limiting** - Check with `StoreResourceLimiter` if configured.
3. **Instance growth** - Update instance memory state.
4. **Memory growth** - Commit additional pages.
5. **VMContext update** - Update pointers visible to WebAssembly.

Sources: [crates/wasmtime/src/runtime/vm/libcalls.rs:82-167](), [crates/wasmtime/src/runtime/vm/instance.rs:111-118](), [crates/wasmtime/src/runtime/vm/instance/allocator.rs:60-61]()

## Memory Protection Mechanisms

### Guard Pages

Guard pages are unmapped memory regions placed after the accessible memory to catch out-of-bounds accesses. When accessed, they trigger a segmentation fault (or signal) that Wasmtime catches and converts to a WebAssembly trap.

```mermaid
graph TB
    subgraph "Memory Layout with Guard Pages"
        direction TB
        AccessibleMemory["Accessible Memory<br/>(committed pages)"]
        GuardRegion["Guard Pages<br/>(unmapped)"]

        AccessibleMemory --> GuardRegion
    end

    subgraph "Out of Bounds Access"
        OOBAccess["Out of Bounds Load/Store"]
        SegFault["Segmentation Fault/Signal"]
        TrapHandler["Traphandlers"]
        WasmTrap["Convert to Wasm Trap"]

        OOBAccess --> SegFault
        SegFault --> TrapHandler
        TrapHandler --> WasmTrap
    end

    GuardRegion --> OOBAccess
```

Guard pages provide efficient bounds checking by leveraging hardware memory protection. This is verified in tests by attempting to access memory beyond its current size. For more details on guard pages and trap handling, see [Resource Limiting and Protection](#2.4.2).

Sources: [crates/wasmtime/src/runtime/vm/traphandlers.rs:1-100](), [tests/all/pooling_allocator.rs:135-195]()

### Memory Protection Keys (MPK)

On supported platforms (x86-64 with PKU), Wasmtime can use Memory Protection Keys to isolate memory between instances in the pooling allocator.

```mermaid
graph TB
    subgraph "MPK Setup"
        PoolConfig["PoolingAllocationConfig"]
        EnableMPK["memory_protection_keys()"]
        ProtectionKey["ProtectionKey allocation"]

        PoolConfig --> EnableMPK
        EnableMPK --> ProtectionKey
    end

    subgraph "Per-Instance Keys"
        Instance1["Instance 1"]
        Pkey1["ProtectionKey"]
        Memory1["Memory Slot 1"]

        Instance2["Instance 2"]
        Pkey2["ProtectionKey"]
        Memory2["Memory Slot 2"]

        Instance1 --> Pkey1
        Pkey1 --> Memory1
        Instance2 --> Pkey2
        Pkey2 --> Memory2
    end
```

MPK provides hardware-enforced isolation between instances sharing the same address space in the pooling allocator. Keys are assigned via the `ProtectionKey` type. This mechanism is primarily used within the `PoolingInstanceAllocator` to enhance security and isolation.

Sources: [crates/wasmtime/src/runtime/vm/mpk.rs:1-85](), [crates/wasmtime/src/runtime/store.rs:93-94](), [tests/all/main.rs:112-116]()

## Resource Limiting

Memory allocations and growth can be controlled via the `StoreResourceLimiter` which provides hooks for memory growth events.

```mermaid
graph TB
    subgraph "ResourceLimiter Integration"
        Store["Store&lt;T&gt;"]
        StoreOpaque["StoreOpaque"]
        Limiter["StoreResourceLimiter"]

        Store --> StoreOpaque
        StoreOpaque --> Limiter
    end

    subgraph "Instance Allocation Request"
        Request["InstanceAllocationRequest"]
        ReqLimiter["limiter: Option&lt;StoreResourceLimiter&gt;"]
        Request --> ReqLimiter
    end
```

The `InstanceAllocationRequest` carries the limiter from the store to the allocator to ensure that all allocations respect configured limits. The `ResourceLimiter` trait allows embedders to define custom policies for memory and table growth. For more details on the `ResourceLimiter` trait, growth callbacks, and related protection mechanisms, see [Resource Limiting and Protection](#2.4.2).

Sources: [crates/wasmtime/src/runtime/store.rs:20-21](), [crates/wasmtime/src/runtime/vm/instance/allocator.rs:42-62]()

## Memory Initialization

Memories are initialized during instantiation using data segments from the module. Wasmtime uses `MemoryImage` and `MemoryImageSlot` for efficient copy-on-write (CoW) initialization where supported.

```mermaid
graph TB
    subgraph "Initialization Process"
        Module["Module"]
        MemoryInitialization["MemoryInitialization enum"]
        ModuleMemoryImages["ModuleMemoryImages"]
        MemoryImage["MemoryImage"]
        MemoryImageSource["MemoryImageSource"]
        MemoryImageSlot["MemoryImageSlot"]

        Module --> MemoryInitialization
        MemoryInitialization --> ModuleMemoryImages
        ModuleMemoryImages --> MemoryImage
        MemoryImage --> MemoryImageSource
        MemoryImageSlot --> MemoryImage
    end
```

The `ModuleMemoryImages` structure holds pre-built `MemoryImage` instances for a module, which can be used to efficiently initialize memories for new instances. `MemoryImageSource` abstracts the platform-specific backing for these images, such as `memfd` on Linux or file mappings. `MemoryImageSlot` manages the state of a memory slot within the pooling allocator, tracking whether it's unmapped, unknown, or holds a specific `MemoryImage`.

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator.rs:16-19](), [crates/wasmtime/src/runtime/vm.rs:163-167](), [crates/wasmtime/src/runtime/vm/cow.rs:21-24](), [crates/wasmtime/src/runtime/vm/cow.rs:33-73](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:147-166](), [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs:107-112](), [crates/wasmtime/src/runtime/vm/sys/windows/vm.rs:1-12](), [crates/wasmtime/src/runtime/vm/sys/miri/vm.rs:1-10]()

---

# Page: Pooling Allocator

# Pooling Allocator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/android-ndk/action.yml](.github/actions/android-ndk/action.yml)
- [.github/actions/install-ninja/action.yml](.github/actions/install-ninja/action.yml)
- [ci/build-release-artifacts.sh](ci/build-release-artifacts.sh)
- [ci/docker/aarch64-linux/Dockerfile](ci/docker/aarch64-linux/Dockerfile)
- [ci/docker/armv7-linux/Dockerfile](ci/docker/armv7-linux/Dockerfile)
- [ci/docker/i686-linux/Dockerfile](ci/docker/i686-linux/Dockerfile)
- [ci/docker/riscv64gc-linux/Dockerfile](ci/docker/riscv64gc-linux/Dockerfile)
- [ci/docker/s390x-linux/Dockerfile](ci/docker/s390x-linux/Dockerfile)
- [ci/docker/x86_64-linux/Dockerfile](ci/docker/x86_64-linux/Dockerfile)
- [ci/docker/x86_64-musl/Dockerfile](ci/docker/x86_64-musl/Dockerfile)
- [crates/core/examples/mpk-available.rs](crates/core/examples/mpk-available.rs)
- [crates/core/src/mpk.rs](crates/core/src/mpk.rs)
- [crates/wasmtime/src/runtime/vm/cow.rs](crates/wasmtime/src/runtime/vm/cow.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/index_allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/index_allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs)
- [crates/wasmtime/src/runtime/vm/memory.rs](crates/wasmtime/src/runtime/vm/memory.rs)
- [crates/wasmtime/src/runtime/vm/memory/shared_memory.rs](crates/wasmtime/src/runtime/vm/memory/shared_memory.rs)
- [crates/wasmtime/src/runtime/vm/memory/shared_memory_disabled.rs](crates/wasmtime/src/runtime/vm/memory/shared_memory_disabled.rs)
- [crates/wasmtime/src/runtime/vm/mpk/enabled.rs](crates/wasmtime/src/runtime/vm/mpk/enabled.rs)
- [crates/wasmtime/src/runtime/vm/mpk/pkru.rs](crates/wasmtime/src/runtime/vm/mpk/pkru.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/vm.rs](crates/wasmtime/src/runtime/vm/sys/custom/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/vm.rs](crates/wasmtime/src/runtime/vm/sys/miri/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs](crates/wasmtime/src/runtime/vm/sys/unix/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/vm.rs](crates/wasmtime/src/runtime/vm/sys/windows/vm.rs)
- [docs/examples-minimal.md](docs/examples-minimal.md)
- [tests/misc_testsuite/big-memory-behavior.wast](tests/misc_testsuite/big-memory-behavior.wast)
- [tests/misc_testsuite/custom-page-sizes/max-size-invalid-shared-memory.wast](tests/misc_testsuite/custom-page-sizes/max-size-invalid-shared-memory.wast)
- [tests/misc_testsuite/custom-page-sizes/max-size-invalid.wast](tests/misc_testsuite/custom-page-sizes/max-size-invalid.wast)
- [tests/misc_testsuite/memory-combos.wast](tests/misc_testsuite/memory-combos.wast)

</details>



## Purpose and Scope

The Pooling Allocator is a memory allocation strategy in Wasmtime designed for multi-tenant and serverless environments where predictable resource usage, strict limits, and fast instantiation are required. Unlike the on-demand allocator which dynamically allocates resources per instance, the pooling allocator pre-allocates fixed-size pools for memories, tables, stacks, and instances at engine initialization time.

This page covers the pooling allocator's design, implementation details, and hardware-based protection mechanisms.

## Architecture Overview

The pooling allocator implementation is centered around the `PoolingInstanceAllocator` struct and its specialized sub-pools. It implements the `InstanceAllocator` trait, providing the logic for allocating linear memory, tables, and instance metadata (`VMContext`).

```mermaid
graph TB
    subgraph "PoolingInstanceAllocator [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs]"
        Config["PoolingAllocationConfig"]
        
        subgraph "MemoryPool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs]"
            MemSlot1["Memory Slot 1<br/>max_memory_size bytes"]
            MemSlot2["Memory Slot 2<br/>max_memory_size bytes"]
            MemSlotN["Memory Slot N"]
        end
        
        subgraph "TablePool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs]"
            TableSlot1["Table Slot 1<br/>table_elements entries"]
            TableSlot2["Table Slot 2"]
            TableSlotN["Table Slot N"]
        end
        
        subgraph "StackPool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs / generic_stack_pool.rs]"
            Stack1["Fiber Stack 1"]
            Stack2["Fiber Stack 2"]
            StackN["Fiber Stack N"]
        end

        subgraph "GcHeapPool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs]"
            GcHeap1["GC Heap 1"]
            GcHeap2["GC Heap 2"]
            GcHeapN["GC Heap N"]
        end
        
        subgraph "Instance Pool"
            Inst1["Instance Slot 1 (VMContext)"]
            Inst2["Instance Slot 2"]
            InstN["Instance Slot N"]
        end
    end
    
    Config -->|"limits"| MemSlot1
    Config -->|"limits"| TableSlot1
    Config -->|"limits"| Stack1
    Config -->|"limits"| GcHeap1
    
    Inst1 -.->|"points to"| MemSlot1
    Inst1 -.->|"points to"| TableSlot1
    Inst1 -.->|"points to"| GcHeap1
```

**Key Characteristics:**
- **Pre-allocation**: All virtual memory regions for the pools are reserved when the `Engine` is created.
- **Fixed Limits**: Each pool has a fixed maximum size and count defined in `InstanceLimits` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:195-205]().
- **Fast Instantiation**: Reuses pre-allocated slots, minimizing syscalls during the critical path of `Instance::new` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:370-370]().
- **Zeroing**: Guarantees that resources are cleaned (zeroed) before reuse to prevent cross-instance data leakage [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:1-19](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:195-205](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:370-370](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100]()

## Memory Pool Management

The `MemoryPool` manages a large contiguous mapping of virtual memory, subdivided into fixed-size "slots".

### Memory Slot Structure
Each memory slot is sized according to `max_memory_size`. When a module is instantiated, Wasmtime claims a `MemoryAllocationIndex` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:50-50]() and associates it with a `Memory` object [crates/wasmtime/src/runtime/vm/memory.rs:111-113]().

**Memory Layout and Guard Pages:**
- **Guard Pages**: The allocator respects `memory_guard_size` and `guard_before_linear_memory` settings to catch out-of-bounds accesses via segmentation faults.
- **Linear Memory**: The actual Wasm linear memory resides in the center of the slot.
- **Zeroing**: When a slot is returned to the pool, it is zeroed. On Linux, this is often done via `MADV_DONTNEED` to decommit physical pages efficiently [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100]().
- **Copy-on-Write (CoW)**: The `MemoryPool` supports CoW initialization using `MemoryImageSlot` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:118-120](). This allows multiple instances to share the same initial memory pages, reducing memory footprint. When a page is written to, a private copy is made. The `MemoryImage` [crates/wasmtime/src/runtime/vm/cow.rs:33-72]() represents the backing source for these CoW pages.

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100](), [crates/wasmtime/src/runtime/vm/memory.rs:1-100](), [crates/wasmtime/src/runtime/vm/cow.rs:33-72]()

## Table Pool Management

The `TablePool` manages slots for WebAssembly tables. Each slot is pre-sized to accommodate `table_elements`.

- **Allocation**: Tables are assigned a `TableAllocationIndex` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:50-50]().
- **Element Storage**: Slots store `TableElementType`, which are typically function references (`VMFuncRef`) or GC references [crates/wasmtime/src/runtime/vm/table.rs:122-122]().
- **Cleanup**: Like memories, tables are cleared (elements set to null) before being returned to the pool to prevent reference leaks. This involves committing pages and then resetting them with `reset_with_pagemap` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:154-155]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:1-30](), [crates/wasmtime/src/runtime/vm/table.rs:1-50](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:154-155]()

## Stack Pool for Async Execution

For asynchronous execution, Wasmtime uses a fiber-based approach where each async call requires its own stack. The pooling allocator provides a `StackPool` to manage these.

- **Fiber Integration**: Stacks are used by the `wasmtime_fiber::FiberStack` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:96-96]() to perform native stack switching.
- **Platform Specifics**: Implementation varies between `unix_stack_pool` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:1-20]() for Unix-like systems and `generic_stack_pool` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs:1-20]() for other platforms (e.g., Windows, MIRI, fuzzing). The Unix implementation uses `mprotect` to set up guard pages [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:67-71]().
- **Concurrency**: The number of concurrent `instantiate_async` calls is strictly limited by `total_stacks` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:37-39]().
- **Zeroing**: Stacks are zeroed before reuse if `async_stack_zeroing` is enabled, with a configurable `async_stack_keep_resident` amount to avoid excessive page faults [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:131-132]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:105-109](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:1-20](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs:1-20](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:67-71](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:131-132]()

## GC Heap Pool Management

When the `gc` feature is enabled, the pooling allocator also manages a pool of GC heaps.

- **Lazy Allocation**: Individual GC heaps are lazily allocated when first requested [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:86-87]().
- **Shared Memory Pool**: GC heaps share the same underlying memory pool as linear memories, meaning their tunables (`memory_reservation`, `memory_guard_size`, etc.) must be consistent [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:65-80]().
- **`HeapSlot`**: The `GcHeapPool` uses `HeapSlot` to track the state of each GC heap (free or in use) [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:10-18]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:1-170](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:86-87](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:65-80](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:10-18]()

## Memory Protection Keys (MPK)

On supported x86_64 hardware, Wasmtime can use Protection Keys for Userspace (MPK) to provide isolation between instances sharing the same address space.

### MPK Design
MPK allows the kernel to assign a 4-bit "Protection Key" (PKEY) to pages in the page table. The `PKRU` register in the CPU then controls read/write access for each PKEY.

```mermaid
graph TD
    subgraph "CPU (x86_64)"
        PKRU["PKRU Register<br/>(Access rights per PKEY)"]
    end
    
    subgraph "Wasmtime Process Address Space"
        direction LR
        MemoryPool["MemoryPool<br/>(Mmap region)"]
        MemoryPool -- "Stripe 0 (PKEY 1)" --> MemSlotA["Memory Slot A"]
        MemoryPool -- "Stripe 1 (PKEY 2)" --> MemSlotB["Memory Slot B"]
        MemoryPool -- "Stripe N (PKEY N)" --> MemSlotC["Memory Slot C"]
    end
    
    PKRU -- "Controls access for PKEY 1" --> MemSlotA
    PKRU -- "Controls access for PKEY 2" --> MemSlotB
    PKRU -- "Controls access for PKEY N" --> MemSlotC
```

- **Efficiency**: Changing access rights is a userspace instruction (`WRPKRU`), which is significantly faster than changing page tables or switching address spaces.
- **Integration**: The pooling allocator manages the assignment of PKEYs to memory slots via the `ProtectionKey` type [crates/wasmtime/src/runtime/vm/mpk/enabled.rs:10-10](). The `MemoryPool` uses `Stripe`s, each associated with a `ProtectionKey`, to organize memory slots [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:85-87](). This "ColorGuard" approach allows for more efficient guard regions [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:33-51]().
- **Constraint**: Hardware typically only supports 16 keys (15 usable for Wasmtime), limiting the number of protection domains that can be active simultaneously without a context switch.

Sources: [crates/wasmtime/src/runtime/vm/mpk/enabled.rs:1-100](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:58-58](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:85-87](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:33-51]()

## Implementation Detail: Decommit Queue

The `DecommitQueue` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:43-43]() is used to batch decommit operations for memory regions. Instead of immediately decommitting memory, tables, or stacks when they are freed, these operations are queued up.

- **Batching**: Multiple decommit requests are collected and then flushed together, potentially reducing syscall overhead, especially on Linux with `process_madvise` [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs:54-58]().
- **Sharding**: The `DecommitQueue` itself is sharded across multiple threads to avoid contention on a single global mutex [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:206-209](). Each thread appends to its own shard and flushes it when full or explicitly requested.
- **`iovec`**: Raw memory regions are represented as `iovec` structures for efficient system calls [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:20-20]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:1-10](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:43-43](), [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs:54-58](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:206-209](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:20-20]()

## Implementation Detail: Instance Allocation Request

The `InstanceAllocationRequest` is the primary data structure used to communicate requirements to the allocator.

| Field | Description |
|-------|-------------|
| `id` | The `InstanceId` within the `Store` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:45-45](). |
| `runtime_info` | Metadata about the compiled module, JIT code, and initialization images [crates/wasmtime/src/runtime/vm/instance/allocator.rs:52-52](). |
| `imports` | The resolved imports (functions, memories, tables) for the instance [crates/wasmtime/src/runtime/vm/instance/allocator.rs:55-55](). |
| `store` | Pointer to the `StoreOpaque` owning the instance [crates/wasmtime/src/runtime/vm/instance/allocator.rs:58-58](). |
| `limiter` | An optional `StoreResourceLimiter` to enforce additional resource constraints [crates/wasmtime/src/runtime/vm/instance/allocator.rs:61-61]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator.rs:42-62]()

## Concurrency and Resource Limits

The pooling allocator enforces limits at multiple stages:

1.  **Module Validation**: During `validate_module`, the allocator checks if the module's requirements (e.g., number of memories, table size) fit within the pool's per-instance limits [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:200-200](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:62-62]().
2.  **Instantiation**: During `allocate`, it checks if a slot is available. If all slots are occupied, it returns a `PoolConcurrencyLimitError` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:162-166]().
3.  **Growth**: Memory and table growth are capped by the pre-allocated slot size, regardless of any `ResourceLimiter` settings.

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:162-166](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:200-200](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:62-62]()

---

# Page: Resource Limiting and Protection

# Resource Limiting and Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasmtime/src/runtime/vm/memory/malloc.rs](crates/wasmtime/src/runtime/vm/memory/malloc.rs)
- [crates/wasmtime/src/runtime/vm/memory/mmap.rs](crates/wasmtime/src/runtime/vm/memory/mmap.rs)
- [crates/wasmtime/src/runtime/vm/memory/static_.rs](crates/wasmtime/src/runtime/vm/memory/static_.rs)
- [crates/wasmtime/src/runtime/vm/mmap.rs](crates/wasmtime/src/runtime/vm/mmap.rs)
- [crates/wasmtime/src/runtime/vm/mmap_vec.rs](crates/wasmtime/src/runtime/vm/mmap_vec.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/mmap.rs](crates/wasmtime/src/runtime/vm/sys/custom/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs](crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs](crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/mmap.rs](crates/wasmtime/src/runtime/vm/sys/windows/mmap.rs)
- [tests/all/async_functions.rs](tests/all/async_functions.rs)
- [tests/all/component_model.rs](tests/all/component_model.rs)
- [tests/all/component_model/async.rs](tests/all/component_model/async.rs)
- [tests/all/component_model/fixed_length_list.rs](tests/all/component_model/fixed_length_list.rs)
- [tests/all/component_model/func.rs](tests/all/component_model/func.rs)
- [tests/all/component_model/import.rs](tests/all/component_model/import.rs)
- [tests/all/component_model/nested.rs](tests/all/component_model/nested.rs)
- [tests/all/component_model/post_return.rs](tests/all/component_model/post_return.rs)
- [tests/all/component_model/strings.rs](tests/all/component_model/strings.rs)
- [tests/all/limits.rs](tests/all/limits.rs)
- [tests/all/main.rs](tests/all/main.rs)
- [tests/all/memory.rs](tests/all/memory.rs)
- [tests/all/pooling_allocator.rs](tests/all/pooling_allocator.rs)
- [tests/misc_testsuite/component-model/async/callback-yield-then-exit.wast](tests/misc_testsuite/component-model/async/callback-yield-then-exit.wast)
- [tests/misc_testsuite/component-model/async/drop-deadlock.wast](tests/misc_testsuite/component-model/async/drop-deadlock.wast)
- [tests/misc_testsuite/component-model/async/reentrance.wast](tests/misc_testsuite/component-model/async/reentrance.wast)
- [tests/misc_testsuite/component-model/async/task-deletion.wast](tests/misc_testsuite/component-model/async/task-deletion.wast)
- [tests/misc_testsuite/component-model/async/task-return-traps.wast](tests/misc_testsuite/component-model/async/task-return-traps.wast)
- [tests/misc_testsuite/component-model/strings.wast](tests/misc_testsuite/component-model/strings.wast)
- [tests/rlimited-memory.rs](tests/rlimited-memory.rs)

</details>



## Purpose and Scope

This document describes Wasmtime's mechanisms for limiting resource consumption and protecting against unbounded execution or memory usage in WebAssembly instances. These systems enable embedders to enforce constraints on untrusted code and prevent denial-of-service scenarios.

For information about memory allocation strategies and pooling, see [2.4.1 Pooling Allocator](). For general memory management concepts, see [2.4 Memory Management]().

## Overview of Protection Mechanisms

Wasmtime provides multiple layers of resource control:

```mermaid
graph TB
    subgraph "Execution Control"
        Fuel["Fuel System<br/>Deterministic metering"]
        Epoch["Epoch Interruption<br/>Async-friendly timeouts"]
    end
    
    subgraph "Memory Limits"
        ResourceLimiter["ResourceLimiter Trait<br/>Custom limit enforcement"]
        StoreLimits["StoreLimits<br/>Built-in implementation"]
        StackLimit["Stack Size Limits<br/>max_wasm_stack"]
    end
    
    subgraph "Hardware Protection"
        Guards["Guard Pages<br/>Bounds checking"]
        MPK["Memory Protection Keys<br/>Hardware isolation"]
    end
    
    Store["Store&lt;T&gt;"]
    
    Store --> Fuel
    Store --> Epoch
    Store --> ResourceLimiter
    Store --> StackLimit
    
    ResourceLimiter --> StoreLimits
    
    StackLimit --> Guards
    ResourceLimiter --> Guards
    ResourceLimiter --> MPK
```

**Sources:** [crates/wasmtime/src/runtime/vm/memory.rs:79-80](), [crates/wasmtime/src/runtime/vm/traphandlers.rs:1-45]()

## The ResourceLimiter Trait

The `ResourceLimiter` trait provides a customizable interface for controlling resource allocation during WebAssembly execution. Embedders implement this trait to enforce application-specific limits.

### Trait Definition

The `ResourceLimiter` trait defines callbacks invoked during memory and table operations:

```mermaid
graph TB
    ResourceLimiter["ResourceLimiter trait"]
    ResourceLimiterAsync["ResourceLimiterAsync trait"]
    
    MemoryGrowing["memory_growing(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before memory.grow"]
    TableGrowing["table_growing(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before table.grow"]
    MemoryGrowFailed["memory_grow_failed(error)<br/>Called when grow fails<br/>after approval"]
    TableGrowFailed["table_grow_failed(error)<br/>Called when grow fails<br/>after approval"]

    MemoryGrowingAsync["memory_growing_async(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before memory.grow_async"]
    TableGrowingAsync["table_growing_async(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before table.grow_async"]
    
    ResourceLimiter --> MemoryGrowing
    ResourceLimiter --> TableGrowing
    ResourceLimiter --> MemoryGrowFailed
    ResourceLimiter --> TableGrowFailed

    ResourceLimiterAsync --> MemoryGrowingAsync
    ResourceLimiterAsync --> TableGrowingAsync
    
    StoreAPI["Store::limiter(&mut self, f)<br/>Sets the ResourceLimiter"]
    StoreAPIAsync["Store::limiter_async(&mut self, f)<br/>Sets the ResourceLimiterAsync"]

    StoreAPI --> ResourceLimiter
    StoreAPIAsync --> ResourceLimiterAsync
```

The trait enables embedders to approve or deny growth requests before allocation and track current usage. The `ResourceLimiterAsync` trait provides an asynchronous version of these callbacks, allowing for non-blocking resource checks.

**Sources:** [tests/all/limits.rs:26-27](), [tests/all/limits.rs:107-124]()

### Usage Pattern

**Sequence diagram: Memory Growth Flow**

```mermaid
sequenceDiagram
    participant Wasm as "Wasm Instance"
    participant Store as "Store&lt;T&gt;"
    participant Limiter as "ResourceLimiter"
    participant Allocator as "Memory Allocator"
    
    Wasm->>Store: memory.grow(delta)
    Store->>Limiter: memory_growing(current, desired, maximum)
    
    alt Limiter Denies
        Limiter-->>Store: Ok(false)
        Store-->>Wasm: Error: failed to grow memory
    else Limiter Approves
        Limiter-->>Store: Ok(true)
        Store->>Allocator: Attempt allocation
        
        alt Allocation Succeeds
            Allocator-->>Store: Success
            Store-->>Wasm: New size
        else Allocation Fails
            Allocator-->>Store: Error
            Store->>Limiter: memory_grow_failed(error)
            Limiter-->>Store: ()
            Store-->>Wasm: Error: failed to grow memory
        end
    end
```

**Sources:** [tests/all/limits.rs:35-46](), [tests/all/limits.rs:88-89]()

## StoreLimits: Built-in Implementation

Wasmtime provides `StoreLimits` and `StoreLimitsBuilder` as a ready-to-use implementation of `ResourceLimiter` for common limiting scenarios.

**Basic usage pattern:**

Test [tests/all/limits.rs:19-26]() shows the standard setup:

```rust
let mut store = Store::new(
    &engine,
    StoreLimitsBuilder::new()
        .memory_size(10 * WASM_PAGE_SIZE)
        .table_elements(5)
        .build(),
);
store.limiter(|s| s as &mut dyn ResourceLimiter);
```

For asynchronous contexts, `ResourceLimiterAsync` can be implemented:

```rust
struct LimitsAsync {
    memory_size: usize,
    table_elements: usize,
}
#[async_trait::async_trait]
impl ResourceLimiterAsync for LimitsAsync {
    async fn memory_growing(
        &mut self,
        _current: usize,
        desired: usize,
        _maximum: Option<usize>,
    ) -> Result<bool> {
        Ok(desired <= self.memory_size)
    }
    async fn table_growing(
        &mut self,
        _current: usize,
        desired: usize,
        _maximum: Option<usize>,
    ) -> Result<bool> {
        Ok(desired <= self.table_elements)
    }
}

let mut store = Store::new(
    &engine,
    LimitsAsync {
        memory_size: 10 * WASM_PAGE_SIZE,
        table_elements: 5,
    },
);
store.limiter_async(|s| s as &mut dyn ResourceLimiterAsync);
```

**Sources:** [tests/all/limits.rs:19-26](), [tests/all/limits.rs:192-198](), [tests/all/limits.rs:101-135]()

## Execution Control: Fuel vs Epochs

### Fuel System

The fuel system provides deterministic execution metering by instrumenting compiled code to consume fuel for each operation.

```mermaid
graph LR
    Config["Config::consume_fuel(true)"]
    Store["Store::set_fuel(N)"]
    Instr["Each Wasm Instruction<br/>Consumes Fuel"]
    Check["Periodic Fuel Checks<br/>in Generated Code"]
    
    Config --> Store
    Store --> Instr
    Instr --> Check
    
    Check -->|"Fuel > 0"| Continue["Continue Execution"]
    Check -->|"Fuel == 0"| Trap["Trap: out of fuel"]
```

**Sources:** [tests/all/main.rs:22-22](), [tests/all/async_functions.rs:190-215]()

### Epoch Interruption

Epoch interruption provides a lightweight timeout mechanism using a global counter.

```mermaid
graph TB
    Config["Config::epoch_interruption(true)"]
    Engine["Engine::increment_epoch()"]
    Store["Store::set_epoch_deadline(N)"]
    
    Config --> Store
    Engine --> GlobalEpoch["Global Epoch Counter"]
    
    Store --> Deadline["Store Deadline"]
    
    Check["Periodic Epoch Checks"]
    GlobalEpoch --> Check
    Deadline --> Check
    
    Check -->|"epoch < deadline"| Continue["Continue"]
    Check -->|"epoch >= deadline"| Handler["Trap/Yield"]
```

**Sources:** [tests/all/main.rs:79-87](), [tests/all/main.rs:66-71]()

## Memory Protection Mechanisms

### Guard Pages

Guard pages are unmapped memory regions that catch out-of-bounds accesses using hardware memory protection. Wasmtime uses these to eliminate the need for explicit bounds checks in generated code for most accesses.

**Memory layout with guard pages**

```mermaid
graph TB
    subgraph MemLayout["Memory Layout (MmapMemory/StaticMemory)"]
        direction LR
        GuardBefore["Guard Before<br/>(Optional)<br/>PROT_NONE"]
        LinearMem["Linear Memory<br/>PROT_READ|PROT_WRITE"]
        GuardAfter["Guard After<br/>PROT_NONE"]
        
        GuardBefore --> LinearMem
        LinearMem --> GuardAfter
    end
    
    Access["Out-of-Bounds Access"]
    Access --> GuardAfter
    
    GuardAfter --> Fault["Hardware Fault<br/>(SIGSEGV)"]
    
    Fault --> Handler["SignalHandler"]
    Handler --> Trap["Trap::MemoryOutOfBounds"]
```

The `Mmap::reserve` function [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:60-84]() is used to allocate virtual memory that starts off in a state where it cannot be accessed (`PROT_NONE`). The `MMAP_NORESERVE_FLAG` is used to indicate that backing physical/swap pages should not be reserved for this memory, as it's primarily for guard pages. The `Mmap::make_accessible` function [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:110-125]() then changes the protection flags to `PROT_READ | PROT_WRITE` for the actual linear memory region.

**Sources:** [crates/wasmtime/src/runtime/vm/memory/mmap.rs:59-62](), [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:60-84](), [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:110-125](), [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs:43-59](), [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs:80-95](), [tests/all/memory.rs:147-191]()

### Memory Protection Keys (MPK)

MPK provides hardware-based memory isolation on supported x86-64 Linux systems. It allows Wasmtime to protect multiple memory slots in the pooling allocator using different hardware keys, even if they share the same virtual address space.

```mermaid
graph TB
    subgraph "MemoryPool (MPK Enabled)"
        direction TB
        Stripe0["Stripe 0 (Key 1)"]
        Stripe1["Stripe 1 (Key 2)"]
        Stripe2["Stripe 2 (Key 3)"]
    end
    
    Stripe0 --> Slot0["Slot 0"]
    Stripe0 --> SlotN["Slot N"]
    
    Execution["VM Execution"]
    Execution --> PKRU["Update PKRU Register"]
    PKRU --> Access["Access Stripe 0"]
```

The `PoolingAllocationConfig::memory_protection_keys` option [tests/all/main.rs:124-126]() allows enabling or disabling MPK for pooling allocator tests.

**Sources:** [crates/wasmtime/src/runtime/vm/memory/static_.rs:27-51](), [crates/wasmtime/src/runtime/vm/memory/static_.rs:107-141](), [tests/all/main.rs:124-126]()

## Trap Handling and Out-of-Bounds Access

### Signal-Based Traps

When a WebAssembly instance accesses memory outside its defined bounds (into a guard page), the hardware triggers a signal (e.g., `SIGSEGV` on Linux). Wasmtime's signal handlers intercept this and convert it into a WebAssembly `Trap`. For example, in [tests/all/pooling_allocator.rs:163-164](), an out-of-bounds memory access is asserted to result in a `Trap::MemoryOutOfBounds`.

**Code Entity Mapping: Trap Handling**

```mermaid
graph LR
    subgraph "Signal Layer"
        SH["SignalHandler (vm/traphandlers.rs)"]
        SU["sys/unix/signals.rs"]
    end
    
    subgraph "Trap Layer"
        TH["traphandlers.rs::test_if_trap"]
        RT["traphandlers.rs::raise_preexisting_trap"]
    end
    
    SH --> TH
    TH -->|"Is Wasm Trap"| RT
    RT -->|"Unwind"| WasmTrap["Trap::MemoryOutOfBounds"]
```

**Sources:** [crates/wasmtime/src/runtime/vm/traphandlers.rs:44-61](), [crates/wasmtime/src/runtime/vm/traphandlers.rs:95-97](), [tests/all/pooling_allocator.rs:163-164]()

### Resource Limit Traps

If a memory or table growth operation is denied by a `ResourceLimiter`, the operation returns an error which is typically converted to a `wasm.grow` failure (returning -1) or a trap if triggered via the host API. For instance, [tests/all/limits.rs:39-46]() demonstrates how a `memory.grow` operation fails with a specific error message when the `ResourceLimiter` denies the request. Similarly, [tests/all/limits.rs:88-88]() shows a Wasm `memory.grow` instruction returning -1 when the limit is reached.

**Sources:** [tests/all/limits.rs:39-46](), [tests/all/limits.rs:88-88]()

## Debugging Protection Violations

Wasmtime provides APIs to inspect the state of a store and its activations when traps occur.

**Code Entity Mapping: Debugging**

```mermaid
graph TD
    Store["Store&lt;T&gt;"]
    Opaque["StoreOpaque (runtime/store.rs)"]
    Backtrace["Backtrace (vm/traphandlers/backtrace.rs)"]
    FrameHandle["FrameHandle (runtime/debug.rs)"]
    
    Store --> Opaque
    Opaque -->|"debug_exit_frames"| Backtrace
    Backtrace --> FrameHandle
    FrameHandle -->|"wasm_function_index_and_pc"| Info["Function/PC Info"]
```

**Sources:** [crates/wasmtime/src/runtime/debug.rs:32-48](), [crates/wasmtime/src/runtime/debug.rs:136-149](), [tests/all/debug.rs:101-118]()

---

# Page: WASI Implementation

# WASI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ci/vendor-wit.sh](ci/vendor-wit.sh)
- [crates/test-programs/src/bin/p1_file_hardlink_across_perms.rs](crates/test-programs/src/bin/p1_file_hardlink_across_perms.rs)
- [crates/test-programs/src/bin/p1_file_rename_across_perms.rs](crates/test-programs/src/bin/p1_file_rename_across_perms.rs)
- [crates/test-programs/src/bin/p1_file_truncation_readonly.rs](crates/test-programs/src/bin/p1_file_truncation_readonly.rs)
- [crates/test-programs/src/bin/p1_renumber.rs](crates/test-programs/src/bin/p1_renumber.rs)
- [crates/test-programs/src/bin/p1_stat_extreme_host_mtime.rs](crates/test-programs/src/bin/p1_stat_extreme_host_mtime.rs)
- [crates/test-programs/src/bin/p2_file_hardlink_across_perms.rs](crates/test-programs/src/bin/p2_file_hardlink_across_perms.rs)
- [crates/test-programs/src/bin/p2_file_rename_across_perms.rs](crates/test-programs/src/bin/p2_file_rename_across_perms.rs)
- [crates/test-programs/src/bin/p2_file_truncation_readonly.rs](crates/test-programs/src/bin/p2_file_truncation_readonly.rs)
- [crates/test-programs/src/bin/p2_tcp_listen.rs](crates/test-programs/src/bin/p2_tcp_listen.rs)
- [crates/test-programs/src/bin/p2_udp_connect.rs](crates/test-programs/src/bin/p2_udp_connect.rs)
- [crates/test-programs/src/bin/p2_udp_send_to_closed_receiver.rs](crates/test-programs/src/bin/p2_udp_send_to_closed_receiver.rs)
- [crates/test-programs/src/bin/p3_cli_stdout_flush.rs](crates/test-programs/src/bin/p3_cli_stdout_flush.rs)
- [crates/test-programs/src/bin/p3_file_hardlink_across_perms.rs](crates/test-programs/src/bin/p3_file_hardlink_across_perms.rs)
- [crates/test-programs/src/bin/p3_file_rename_across_perms.rs](crates/test-programs/src/bin/p3_file_rename_across_perms.rs)
- [crates/test-programs/src/bin/p3_file_truncation_readonly.rs](crates/test-programs/src/bin/p3_file_truncation_readonly.rs)
- [crates/test-programs/src/bin/p3_http_forbidden_headers.rs](crates/test-programs/src/bin/p3_http_forbidden_headers.rs)
- [crates/test-programs/src/bin/p3_readdir.rs](crates/test-programs/src/bin/p3_readdir.rs)
- [crates/test-programs/src/bin/p3_sockets_tcp_listen.rs](crates/test-programs/src/bin/p3_sockets_tcp_listen.rs)
- [crates/test-programs/src/bin/p3_sockets_udp_connect.rs](crates/test-programs/src/bin/p3_sockets_udp_connect.rs)
- [crates/test-programs/src/bin/p3_sockets_udp_receive.rs](crates/test-programs/src/bin/p3_sockets_udp_receive.rs)
- [crates/test-programs/src/bin/p3_sockets_udp_send.rs](crates/test-programs/src/bin/p3_sockets_udp_send.rs)
- [crates/test-programs/src/lib.rs](crates/test-programs/src/lib.rs)
- [crates/test-programs/src/tls.rs](crates/test-programs/src/tls.rs)
- [crates/wasi-config/wit/deps/config/world.wit](crates/wasi-config/wit/deps/config/world.wit)
- [crates/wasi-config/wit/world.wit](crates/wasi-config/wit/world.wit)
- [crates/wasi-http/src/field_map.rs](crates/wasi-http/src/field_map.rs)
- [crates/wasi-http/src/handler.rs](crates/wasi-http/src/handler.rs)
- [crates/wasi-http/src/lib.rs](crates/wasi-http/src/lib.rs)
- [crates/wasi-http/src/p2/bindings.rs](crates/wasi-http/src/p2/bindings.rs)
- [crates/wasi-http/src/p2/body.rs](crates/wasi-http/src/p2/body.rs)
- [crates/wasi-http/src/p2/error.rs](crates/wasi-http/src/p2/error.rs)
- [crates/wasi-http/src/p2/http_impl.rs](crates/wasi-http/src/p2/http_impl.rs)
- [crates/wasi-http/src/p2/mod.rs](crates/wasi-http/src/p2/mod.rs)
- [crates/wasi-http/src/p2/types.rs](crates/wasi-http/src/p2/types.rs)
- [crates/wasi-http/src/p2/types_impl.rs](crates/wasi-http/src/p2/types_impl.rs)
- [crates/wasi-http/src/p3/body.rs](crates/wasi-http/src/p3/body.rs)
- [crates/wasi-http/src/p3/host/handler.rs](crates/wasi-http/src/p3/host/handler.rs)
- [crates/wasi-http/src/p3/host/types.rs](crates/wasi-http/src/p3/host/types.rs)
- [crates/wasi-http/src/p3/mod.rs](crates/wasi-http/src/p3/mod.rs)
- [crates/wasi-http/src/p3/request.rs](crates/wasi-http/src/p3/request.rs)
- [crates/wasi-http/src/p3/response.rs](crates/wasi-http/src/p3/response.rs)
- [crates/wasi-http/tests/all/p2.rs](crates/wasi-http/tests/all/p2.rs)
- [crates/wasi-http/tests/all/p3/mod.rs](crates/wasi-http/tests/all/p3/mod.rs)
- [crates/wasi-nn/src/backend/mod.rs](crates/wasi-nn/src/backend/mod.rs)
- [crates/wasi-nn/src/backend/onnx.rs](crates/wasi-nn/src/backend/onnx.rs)
- [crates/wasi-nn/src/backend/openvino.rs](crates/wasi-nn/src/backend/openvino.rs)
- [crates/wasi-nn/src/backend/pytorch.rs](crates/wasi-nn/src/backend/pytorch.rs)
- [crates/wasi-nn/src/backend/winml.rs](crates/wasi-nn/src/backend/winml.rs)
- [crates/wasi-nn/src/lib.rs](crates/wasi-nn/src/lib.rs)
- [crates/wasi-nn/src/wit.rs](crates/wasi-nn/src/wit.rs)
- [crates/wasi-nn/src/witx.rs](crates/wasi-nn/src/witx.rs)
- [crates/wasi-nn/tests/check/mod.rs](crates/wasi-nn/tests/check/mod.rs)
- [crates/wasi-nn/tests/check/onnx.rs](crates/wasi-nn/tests/check/onnx.rs)
- [crates/wasi-nn/tests/check/openvino.rs](crates/wasi-nn/tests/check/openvino.rs)
- [crates/wasi-nn/tests/check/pytorch.rs](crates/wasi-nn/tests/check/pytorch.rs)
- [crates/wasi-nn/tests/check/winml.rs](crates/wasi-nn/tests/check/winml.rs)
- [crates/wasi-nn/tests/test-programs.rs](crates/wasi-nn/tests/test-programs.rs)
- [crates/wasi-nn/wit/wasi-nn.wit](crates/wasi-nn/wit/wasi-nn.wit)
- [crates/wasi-tls/src/p2/host.rs](crates/wasi-tls/src/p2/host.rs)
- [crates/wasi-tls/src/p2/mod.rs](crates/wasi-tls/src/p2/mod.rs)
- [crates/wasi-tls/src/p3/host.rs](crates/wasi-tls/src/p3/host.rs)
- [crates/wasi-tls/src/p3/mod.rs](crates/wasi-tls/src/p3/mod.rs)
- [crates/wasi-tls/tests/p2/mod.rs](crates/wasi-tls/tests/p2/mod.rs)
- [crates/wasi-tls/tests/p3/mod.rs](crates/wasi-tls/tests/p3/mod.rs)
- [crates/wasi-tls/wit/deps/tls/types.wit](crates/wasi-tls/wit/deps/tls/types.wit)
- [crates/wasi/Cargo.toml](crates/wasi/Cargo.toml)
- [crates/wasi/src/cli.rs](crates/wasi/src/cli.rs)
- [crates/wasi/src/cli/file.rs](crates/wasi/src/cli/file.rs)
- [crates/wasi/src/cli/stdout.rs](crates/wasi/src/cli/stdout.rs)
- [crates/wasi/src/clocks.rs](crates/wasi/src/clocks.rs)
- [crates/wasi/src/ctx.rs](crates/wasi/src/ctx.rs)
- [crates/wasi/src/filesystem.rs](crates/wasi/src/filesystem.rs)
- [crates/wasi/src/lib.rs](crates/wasi/src/lib.rs)
- [crates/wasi/src/p0.rs](crates/wasi/src/p0.rs)
- [crates/wasi/src/p1.rs](crates/wasi/src/p1.rs)
- [crates/wasi/src/p2/bindings.rs](crates/wasi/src/p2/bindings.rs)
- [crates/wasi/src/p2/host/env.rs](crates/wasi/src/p2/host/env.rs)
- [crates/wasi/src/p2/host/exit.rs](crates/wasi/src/p2/host/exit.rs)
- [crates/wasi/src/p2/host/filesystem.rs](crates/wasi/src/p2/host/filesystem.rs)
- [crates/wasi/src/p2/host/instance_network.rs](crates/wasi/src/p2/host/instance_network.rs)
- [crates/wasi/src/p2/host/network.rs](crates/wasi/src/p2/host/network.rs)
- [crates/wasi/src/p2/host/random.rs](crates/wasi/src/p2/host/random.rs)
- [crates/wasi/src/p2/host/tcp.rs](crates/wasi/src/p2/host/tcp.rs)
- [crates/wasi/src/p2/host/tcp_create_socket.rs](crates/wasi/src/p2/host/tcp_create_socket.rs)
- [crates/wasi/src/p2/host/udp.rs](crates/wasi/src/p2/host/udp.rs)
- [crates/wasi/src/p2/host/udp_create_socket.rs](crates/wasi/src/p2/host/udp_create_socket.rs)
- [crates/wasi/src/p2/ip_name_lookup.rs](crates/wasi/src/p2/ip_name_lookup.rs)
- [crates/wasi/src/p2/mod.rs](crates/wasi/src/p2/mod.rs)
- [crates/wasi/src/p2/network.rs](crates/wasi/src/p2/network.rs)
- [crates/wasi/src/p2/pipe.rs](crates/wasi/src/p2/pipe.rs)
- [crates/wasi/src/p2/stdio.rs](crates/wasi/src/p2/stdio.rs)
- [crates/wasi/src/p2/tcp.rs](crates/wasi/src/p2/tcp.rs)
- [crates/wasi/src/p2/udp.rs](crates/wasi/src/p2/udp.rs)
- [crates/wasi/src/p2/write_stream.rs](crates/wasi/src/p2/write_stream.rs)
- [crates/wasi/src/p3/bindings.rs](crates/wasi/src/p3/bindings.rs)
- [crates/wasi/src/p3/cli/host.rs](crates/wasi/src/p3/cli/host.rs)
- [crates/wasi/src/p3/cli/mod.rs](crates/wasi/src/p3/cli/mod.rs)
- [crates/wasi/src/p3/clocks/host.rs](crates/wasi/src/p3/clocks/host.rs)
- [crates/wasi/src/p3/clocks/mod.rs](crates/wasi/src/p3/clocks/mod.rs)
- [crates/wasi/src/p3/filesystem/host.rs](crates/wasi/src/p3/filesystem/host.rs)
- [crates/wasi/src/p3/mod.rs](crates/wasi/src/p3/mod.rs)
- [crates/wasi/src/p3/random/mod.rs](crates/wasi/src/p3/random/mod.rs)
- [crates/wasi/src/p3/sockets/conv.rs](crates/wasi/src/p3/sockets/conv.rs)
- [crates/wasi/src/p3/sockets/host/ip_name_lookup.rs](crates/wasi/src/p3/sockets/host/ip_name_lookup.rs)
- [crates/wasi/src/p3/sockets/host/types/tcp.rs](crates/wasi/src/p3/sockets/host/types/tcp.rs)
- [crates/wasi/src/p3/sockets/host/types/udp.rs](crates/wasi/src/p3/sockets/host/types/udp.rs)
- [crates/wasi/src/p3/sockets/mod.rs](crates/wasi/src/p3/sockets/mod.rs)
- [crates/wasi/src/random.rs](crates/wasi/src/random.rs)
- [crates/wasi/src/sockets/ip_name_lookup.rs](crates/wasi/src/sockets/ip_name_lookup.rs)
- [crates/wasi/src/sockets/mod.rs](crates/wasi/src/sockets/mod.rs)
- [crates/wasi/src/sockets/tcp.rs](crates/wasi/src/sockets/tcp.rs)
- [crates/wasi/src/sockets/udp.rs](crates/wasi/src/sockets/udp.rs)
- [crates/wasi/src/view.rs](crates/wasi/src/view.rs)
- [crates/wasi/tests/all/p1.rs](crates/wasi/tests/all/p1.rs)
- [crates/wasi/tests/all/p2/async_.rs](crates/wasi/tests/all/p2/async_.rs)
- [crates/wasi/tests/all/p2/sync.rs](crates/wasi/tests/all/p2/sync.rs)
- [crates/wasi/tests/all/p3/mod.rs](crates/wasi/tests/all/p3/mod.rs)
- [crates/wasi/tests/all/store.rs](crates/wasi/tests/all/store.rs)
- [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams/buffers.rs](crates/wasmtime/src/runtime/component/concurrent/futures_and_streams/buffers.rs)
- [tests/wasi.rs](tests/wasi.rs)

</details>



## Purpose and Scope

This document describes Wasmtime's implementation of the WebAssembly System Interface (WASI). It covers the architecture of WASI support, the transition from legacy Preview 1 to modern Component Model-based Preview 2/3, the role of `WasiCtx`, resource tables, and specialized extension modules like `wasi-nn` and `wasi-http`. For details about the Component Model integration, see [Component Model](#2.6).

## WASI Architecture Overview

Wasmtime's WASI implementation is modularized across several crates. The legacy implementation for Preview 1 resides in `wasi-common`, while the modern implementation for Preview 2 and Preview 3 is found in `wasmtime-wasi`.

```mermaid
graph TB
    subgraph "Host Application / CLI"
        Linker["Linker&lt;T&gt;<br/>wasmtime::Linker"]
        Store["Store&lt;T&gt;<br/>wasmtime::Store"]
        HostState["Host State (T)<br/>Implements WasiView"]
    end
    
    subgraph "Modern WASI (wasmtime-wasi)"
        WasiCtx["WasiCtx<br/>Context & Configuration"]
        ResourceTable["ResourceTable<br/>Handle management"]
        P2_Impl["Preview 2<br/>Component Model based"]
        P3_Impl["Preview 3<br/>Async support"]
    end

    subgraph "Legacy WASI (wasi-common)"
        LegacyCtx["WasiCtx (Legacy)<br/>crates/wasi-common/src/ctx.rs"]
        Table["Table (Legacy)<br/>crates/wasi-common/src/table.rs"]
        WiggleBindings["Wiggle generated code<br/>Preview 1 / Preview 0"]
    end

    HostState --> WasiCtx
    HostState --> ResourceTable
    Linker --> P2_Impl
    Linker --> P3_Impl
    Linker --> WiggleBindings
    
    P2_Impl --> WasiCtx
    P3_Impl --> WasiCtx
    WiggleBindings --> LegacyCtx
```

**Sources:** [crates/wasi/src/lib.rs:3-14](), [crates/wasi/src/view.rs:51-67]()

## WASI Preview Versions

Wasmtime supports multiple iterations of the WASI specification to maintain compatibility while advancing toward the Component Model.

| Version | Crate | Implementation Strategy | Status |
|---------|-------|-------------------------|--------|
| **Preview 0** | `wasi-common` | `wiggle` generated from `.witx` | Legacy compatibility |
| **Preview 1** | `wasi-common` | `wiggle` generated from `.witx` | Legacy stable |
| **Preview 2** | `wasmtime-wasi` | Component Model / WIT based | Current stable [crates/wasi/src/lib.rs:42-45]() |
| **Preview 3** | `wasmtime-wasi` | Async-first Component Model | Experimental [crates/wasi/src/lib.rs:13-14]() |

### Preview 1 Implementation (`wasi-common`)
The `wasi-common` crate implements Preview 1 using the `wiggle` framework, which generates Rust traits and glue code from WITX definitions. The core state is managed in a legacy `WasiCtx`.

- **`WasiCtx`**: Contains environment variables, arguments, clocks, and the file descriptor table.
- **`Table`**: A specialized container for `WasiFile` and `WasiDir` traits, mapping integer FDs to host resources.
- **Error Handling**: Uses an `Error` type that can represent a WASI `Errno` or a trappable execution error.

**Sources:** [crates/wasi/src/p1.rs:1-10](), [crates/wasi/src/ctx.rs:54-55]()

## Core WASI Components

### Modern Context Management
In `wasmtime-wasi` (Preview 2+), the host must implement the `WasiView` trait to provide the runtime with access to the `WasiCtx` and the `ResourceTable`.

```mermaid
classDiagram
    class WasiView {
        <<trait>>
        +ctx() WasiCtxView
        +table() ResourceTable
    }
    class WasiCtx {
        +clocks: WasiClocks
        +random: Box~Rng~
        +env: Vec~String~
    }
    class ResourceTable {
        +push~T~(resource: T) u32
        +get~T~(id: u32) T
        +delete~T~(id: u32) T
    }
    WasiView ..> WasiCtx : provides
    WasiView ..> ResourceTable : provides
```

The `WasiCtx` struct holds the core WASI state, including clocks, random number generators, environment variables, and preopened directories. It is configured using `WasiCtxBuilder` [crates/wasi/src/ctx.rs:54-55](). The `WasiCtxView` provides mutable access to the `WasiCtx` and `ResourceTable` for host functions [crates/wasi/src/view.rs:66-67]().

**Sources:** [crates/wasi/src/view.rs:51-67](), [crates/wasi/src/lib.rs:66-67](), [crates/wasi/src/ctx.rs:54-55]()

### Resource Table
The `ResourceTable` (`wasmtime::component::ResourceTable`) is a key component of the Component Model-based WASI implementation. It manages host resources (like files, sockets, streams) that are exposed to the WebAssembly guest as opaque handles.

- **Type-Safe Handles**: Each resource type (e.g., `filesystem::File`, `sockets::TcpSocket`) is stored in the table and accessed via a `Resource<T>` handle, ensuring type safety and preventing misuse of handles across different resource types [crates/wasi/src/filesystem.rs:8](), [crates/wasi/src/p3/sockets/host/types/tcp.rs:5]().
- **Lifecycle Management**: The table handles the lifecycle of resources, allowing them to be pushed (`push`), retrieved (`get`, `get_mut`), and deleted (`delete`) [crates/wasi-http/src/p3/host/types.rs:34-48]().
- **Isolation**: Resources are isolated to the specific `Store` they belong to, preventing cross-instance access.

**Sources:** [crates/wasi/src/lib.rs:66-67](), [crates/wasi-http/src/p3/host/types.rs:15-48](), [crates/wasi/src/filesystem.rs:8]()

### File and Directory I/O
Preview 1 treats files and directories as distinct types behind a unified `fd` handle. The implementation downcasts table elements to `WasiFile` or `WasiDir` depending on the operation.

In Preview 2+, these are modeled as Component Model resources. `wasmtime-wasi` uses `cap-primitives` for capability-based filesystem access, ensuring the guest can only access pre-opened directories [crates/wasi/src/lib.rs:5-8](). The `WasiFilesystemCtx` manages the preopens and blocking behavior [crates/wasi/src/filesystem.rs:64-68]().

```mermaid
graph TD
    subgraph "Wasmtime Host"
        WasiFilesystemCtx["WasiFilesystemCtx<br/>crates/wasi/src/filesystem.rs"]
        ResourceTable["ResourceTable<br/>wasmtime::component::ResourceTable"]
        CapPrimitives["cap-primitives<br/>Capability-based FS"]
        SysCalls["OS System Calls"]
    end

    subgraph "Wasm Guest"
        GuestFileHandle["Guest File Handle (u32)"]
        GuestDirHandle["Guest Directory Handle (u32)"]
        WASI_Filesystem_API["wasi:filesystem API calls"]
    end

    WASI_Filesystem_API --> ResourceTable : "Lookup Resource<File> or Resource<Dir>"
    ResourceTable --> WasiFilesystemCtx : "Access host-owned file/dir objects"
    WasiFilesystemCtx --> CapPrimitives : "Perform FS operations with capabilities"
    CapPrimitives --> SysCalls : "Execute OS-specific operations"
    SysCalls -- OS Result --> CapPrimitives
    CapPrimitives -- Host Result --> WasiFilesystemCtx
    WasiFilesystemCtx -- Resource Object --> ResourceTable
    ResourceTable -- Handle (u32) --> WASI_Filesystem_API
```
**Sources:** [crates/wasi/src/filesystem.rs:1-109](), [crates/wasi/src/lib.rs:5-8]()

## WASI Extension Modules

Wasmtime provides several specialized WASI modules beyond the core filesystem and clock APIs.

### WASI-NN (Neural Networks)
Provides a standard API for machine learning inference. It supports multiple backends like OpenVINO.
- **WITX/WIT**: Supports both legacy WITX and modern WIT interfaces [crates/wasi-nn/src/witx.rs:1-10](), [crates/wasi-nn/src/wit.rs:1-10]().
- **Backends**: Abstracted via a backend trait system [crates/wasi-nn/src/backend/mod.rs:1-30](). The `wasi-nn` crate defines the `WasiNnCtx` which holds the state for the neural network operations [crates/wasi-nn/src/lib.rs:30-33]().

**Sources:** [crates/wasi-nn/src/lib.rs:1-50](), [crates/wasi-nn/src/witx.rs:1-10](), [crates/wasi-nn/src/wit.rs:1-10]()

### WASI-HTTP
Implements the `wasi:http` interface for making outgoing requests and handling incoming ones.
- **Streaming**: Implements body streaming with configurable host-side allocation limits (`MAX_READ_SIZE_ALLOC` = 64KB) to prevent resource exhaustion [crates/wasi/src/lib.rs:15-31]().
- **Preview 3**: Experimental support for async HTTP handling [crates/wasi-http/src/p3/mod.rs:1-20](). The `WasiHttpCtx` manages HTTP-specific state, including field size limits and hooks for custom request handling [crates/wasi-http/src/ctx.rs:1-10](). The `WasiHttpHooks` trait allows embedding applications to customize HTTP behavior, such as forbidding certain headers or intercepting requests [crates/wasi-http/src/handler.rs:1-10](), [crates/wasi-http/tests/all/p3/mod.rs:32-78]().

**Sources:** [crates/wasi-http/src/lib.rs:1-40](), [crates/wasi/src/lib.rs:15-31](), [crates/wasi-http/src/p3/mod.rs:1-20](), [crates/wasi-http/src/ctx.rs:1-10](), [crates/wasi-http/src/handler.rs:1-10](), [crates/wasi-http/tests/all/p3/mod.rs:32-78]()

### WASI-Sockets
Provides network socket capabilities for WASI modules.
- **Preview 3**: The `wasi-sockets` module in Preview 3 supports TCP and UDP sockets, with asynchronous operations [crates/wasi/src/p3/sockets/host/types/tcp.rs:1-20](), [crates/wasi/src/sockets/udp.rs:1-10]().
- **Stream Producers/Consumers**: Network I/O is handled using `StreamProducer` and `StreamConsumer` for efficient data transfer [crates/wasi/src/p3/sockets/host/types/tcp.rs:46-200]().

**Sources:** [crates/wasi/src/sockets/mod.rs:1-10](), [crates/wasi/src/p3/sockets/host/types/tcp.rs:1-20](), [crates/wasi/src/sockets/udp.rs:1-10]()

### WASI-Threads
A legacy-compatible implementation of the `wasi-threads` proposal. It requires the `wasi-common` crate as it is currently incompatible with the Preview 2 Component Model.

**Sources:** [crates/wasi/Cargo.toml:63-71]()

## Data Flow: Host Call (Preview 1)

This diagram traces a call from a Wasm guest through the `wiggle`-generated layer into the host implementation.

```mermaid
sequenceDiagram
    participant Guest as Wasm Guest
    participant Wiggle as wiggle::from_witx!
    participant Impl as WasiCtx (Host Impl)
    participant FS as Host Filesystem (cap-std)

    Guest->>Wiggle: fd_read(fd, iovs, iovs_len)
    Wiggle->>Wiggle: validate_guest_memory()
    Wiggle->>Impl: fd_read(memory, fd, iovs)
    Impl->>Impl: table().get_file(fd)
    Impl->>FS: file.read_vectored(iovs)
    FS-->>Impl: bytes_read
    Impl-->>Wiggle: Ok(bytes_read)
    Wiggle-->>Guest: errno::success
```

**Sources:** [crates/wasi/src/p1.rs:1-10]()

## Resource Table and Security

The `ResourceTable` is central to WASI Preview 2 security. It replaces the simple integer-indexed file descriptor table with a type-safe mapping of IDs to host-owned resources.

- **Capability-Based**: Access to resources like directories must be explicitly granted via pre-opens. The `WasiCtxBuilder` allows configuring preopened directories [crates/wasi/src/ctx.rs:100-104]().
- **Type Safety**: The table ensures that a handle for a `Socket` cannot be used where a `File` is expected [crates/wasi-http/src/p3/host/types.rs:15-22]().
- **Resource Limits**: Host allocations are capped (e.g., `MAX_READ_SIZE_ALLOC`) to prevent guest-controlled resource exhaustion [crates/wasi/src/lib.rs:23-31]().

**Sources:** [crates/wasi/src/lib.rs:66-67](), [crates/wasi/src/ctx.rs:100-104](), [crates/wasi-http/src/p3/host/types.rs:15-22](), [crates/wasi/src/lib.rs:23-31]()

---

# Page: Component Model

# Component Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build-wasi-preview1-component-adapter.sh](ci/build-wasi-preview1-component-adapter.sh)
- [crates/component-macro/src/bindgen.rs](crates/component-macro/src/bindgen.rs)
- [crates/component-macro/test-helpers/Cargo.toml](crates/component-macro/test-helpers/Cargo.toml)
- [crates/component-macro/tests/codegen.rs](crates/component-macro/tests/codegen.rs)
- [crates/cranelift/src/compiler/component.rs](crates/cranelift/src/compiler/component.rs)
- [crates/environ/examples/factc.rs](crates/environ/examples/factc.rs)
- [crates/environ/fuzz/Cargo.toml](crates/environ/fuzz/Cargo.toml)
- [crates/environ/fuzz/fuzz_targets/fact-valid-module.rs](crates/environ/fuzz/fuzz_targets/fact-valid-module.rs)
- [crates/environ/src/compile/module_environ.rs](crates/environ/src/compile/module_environ.rs)
- [crates/environ/src/component.rs](crates/environ/src/component.rs)
- [crates/environ/src/component/dfg.rs](crates/environ/src/component/dfg.rs)
- [crates/environ/src/component/info.rs](crates/environ/src/component/info.rs)
- [crates/environ/src/component/translate.rs](crates/environ/src/component/translate.rs)
- [crates/environ/src/component/translate/adapt.rs](crates/environ/src/component/translate/adapt.rs)
- [crates/environ/src/component/translate/inline.rs](crates/environ/src/component/translate/inline.rs)
- [crates/environ/src/component/types.rs](crates/environ/src/component/types.rs)
- [crates/environ/src/component/types_builder.rs](crates/environ/src/component/types_builder.rs)
- [crates/environ/src/fact.rs](crates/environ/src/fact.rs)
- [crates/environ/src/fact/signature.rs](crates/environ/src/fact/signature.rs)
- [crates/environ/src/fact/trampoline.rs](crates/environ/src/fact/trampoline.rs)
- [crates/environ/src/module.rs](crates/environ/src/module.rs)
- [crates/test-programs/artifacts/Cargo.toml](crates/test-programs/artifacts/Cargo.toml)
- [crates/test-programs/artifacts/build.rs](crates/test-programs/artifacts/build.rs)
- [crates/test-util/src/component_fuzz.rs](crates/test-util/src/component_fuzz.rs)
- [crates/wasi-preview1-component-adapter/Cargo.toml](crates/wasi-preview1-component-adapter/Cargo.toml)
- [crates/wasi-preview1-component-adapter/byte-array-literals/Cargo.toml](crates/wasi-preview1-component-adapter/byte-array-literals/Cargo.toml)
- [crates/wasi-preview1-component-adapter/provider/src/lib.rs](crates/wasi-preview1-component-adapter/provider/src/lib.rs)
- [crates/wasi-preview1-component-adapter/src/descriptors.rs](crates/wasi-preview1-component-adapter/src/descriptors.rs)
- [crates/wasi-preview1-component-adapter/src/lib.rs](crates/wasi-preview1-component-adapter/src/lib.rs)
- [crates/wasi-preview1-component-adapter/src/macros.rs](crates/wasi-preview1-component-adapter/src/macros.rs)
- [crates/wasmtime/src/runtime/component/mod.rs](crates/wasmtime/src/runtime/component/mod.rs)
- [crates/wasmtime/src/runtime/component/resources.rs](crates/wasmtime/src/runtime/component/resources.rs)
- [crates/wasmtime/src/runtime/component/types.rs](crates/wasmtime/src/runtime/component/types.rs)
- [crates/wasmtime/src/runtime/component/values.rs](crates/wasmtime/src/runtime/component/values.rs)
- [crates/wasmtime/src/runtime/vm/component/libcalls.rs](crates/wasmtime/src/runtime/vm/component/libcalls.rs)
- [crates/wasmtime/src/runtime/wave/component.rs](crates/wasmtime/src/runtime/wave/component.rs)
- [crates/wast/src/component.rs](crates/wast/src/component.rs)
- [crates/wit-bindgen/src/lib.rs](crates/wit-bindgen/src/lib.rs)
- [crates/wit-bindgen/src/rust.rs](crates/wit-bindgen/src/rust.rs)
- [crates/wit-bindgen/src/types.rs](crates/wit-bindgen/src/types.rs)
- [examples/serialize.rs](examples/serialize.rs)
- [tests/all/component_model/aot.rs](tests/all/component_model/aot.rs)
- [tests/all/component_model/bindgen.rs](tests/all/component_model/bindgen.rs)
- [tests/all/component_model/bindgen/ownership.rs](tests/all/component_model/bindgen/ownership.rs)
- [tests/all/component_model/bindgen/results.rs](tests/all/component_model/bindgen/results.rs)
- [tests/all/component_model/resources.rs](tests/all/component_model/resources.rs)
- [tests/all/module.rs](tests/all/module.rs)
- [tests/all/module_serialize.rs](tests/all/module_serialize.rs)
- [tests/misc_testsuite/component-model/async/futures-must-write.wast](tests/misc_testsuite/component-model/async/futures-must-write.wast)
- [tests/misc_testsuite/component-model/async/yield-when-cancelled.wast](tests/misc_testsuite/component-model/async/yield-when-cancelled.wast)
- [tests/misc_testsuite/component-model/enums.wast](tests/misc_testsuite/component-model/enums.wast)
- [tests/misc_testsuite/component-model/resources.wast](tests/misc_testsuite/component-model/resources.wast)

</details>



## Purpose and Scope

This document describes Wasmtime's implementation of the [WebAssembly Component Model](https://component-model.bytecodealliance.org), which provides high-level composition primitives for WebAssembly. The Component Model enables safe, modular composition of WebAssembly modules with rich interface types, resource management, and cross-language interoperability.

For information about core WebAssembly modules (not components), see [2.3](). For WASI implementation details, see [2.5](). For the CLI's component-related commands, see [3]().

## Overview

The Component Model extends WebAssembly with a type system and composition model designed for high-level language interoperability. Unlike core WebAssembly modules which operate on basic numeric types, components work with rich interface types including strings, records, variants, resources, and more.

At runtime, the component model is implemented through a parallel set of types and runtime structures that mirror core WebAssembly but operate at a higher level of abstraction. The key runtime structure is `ComponentInstance` which contains a `VMComponentContext` for accessing component-specific state.

**Component Model Runtime Architecture**

```mermaid
graph TB
    subgraph CoreWasm["Core WebAssembly Runtime"]
        Instance["Instance"]
        VMContext["VMContext"]
        ModuleRuntimeInfo["ModuleRuntimeInfo"]
    end
    
    subgraph ComponentRuntime["Component Model Runtime"]
        ComponentInstance["ComponentInstance"]
        VMComponentContext["VMComponentContext"]
        Component["Component"]
        InstanceStates["instance_states:<br/>TryPrimaryMap&lt;RuntimeComponentInstanceIndex,<br/>InstanceState&gt;"]
    end
    
    subgraph InstanceStateEntity["InstanceState"]
        HandleTable["handle_table:<br/>HandleTable"]
        ConcurrentState["concurrent_state:<br/>ConcurrentInstanceState"]
        ThreadHandleTable["thread_handle_table:<br/>ThreadHandleTable"]
    end
    
    ComponentInstance -->|"contains"| VMComponentContext
    ComponentInstance -->|"has"| Component
    ComponentInstance -->|"manages"| InstanceStates
    
    InstanceStates -->|"contains"| InstanceStateEntity
    HandleTable -->|"manages resources"| ResourceTables
    ConcurrentState -->|"async support"| EventLoop
    
    Instance -->|"contains"| VMContext
```

Sources: [crates/wasmtime/src/runtime/vm/component.rs:104-164](), [crates/wasmtime/src/runtime/vm/component.rs:52-69]()

## Compilation and Translation

The compilation of a component involves translating the binary format into a set of initializers and then "inlining" those initializers to produce the final runtime structure.

**Component Translation Pipeline**

```mermaid
graph LR
    Binary["Component Binary<br/>(.wasm)"]
    Translator["Translator"]
    Translation["Translation<br/>(Local Initializers)"]
    Inlining["Inlining Phase"]
    Component["Component<br/>(Runtime Structure)"]

    Binary -->|"parsed by"| Translator
    Translator -->|"produces"| Translation
    Translation -->|"processed by"| Inlining
    Inlining -->|"results in"| Component
```

The `Translator` uses a `LexicalScope` stack to handle nested components and outer aliases. When an alias to an outer component or module is encountered, the translator injects references into all parent scopes up to the target.
Sources: [crates/environ/src/component/translate.rs:28-78](), [crates/environ/src/component/translate.rs:132-140](), [crates/environ/src/component/translate.rs:152-163]()

### Trampolines and Adapters

Wasmtime generates specialized trampolines for cross-component calls. These "fused adapters" handle the validation and translation of the Canonical ABI.

| Compiler Component | Role | File |
|-------------------|------|------|
| `TrampolineCompiler` | Generates Cranelift IR for transcoders, resource operations, and host calls | [crates/cranelift/src/compiler/component.rs:18-28]() |
| `fact::compile` | Compiles "fused adapters" that translate arguments between components | [crates/environ/src/fact/trampoline.rs:81-128]() |
| `async_start_adapter` | Handles the "start" phase of an async lifted/lowered call | [crates/environ/src/fact/trampoline.rs:135-149]() |

Sources: [crates/cranelift/src/compiler/component.rs:124-164](), [crates/environ/src/fact/trampoline.rs:1-16]()

## Canonical ABI Implementation

The Canonical ABI is implemented through `LiftContext` and `LowerContext`. These contexts manage memory access, reallocations, and string encoding during the transfer of data between the host and the guest.

**Key Implementation Types**

| Type | Purpose | Location |
|------|---------|----------|
| `LiftContext` | Context for lifting values from component to host | [crates/wasmtime/src/runtime/component/func/options.rs:21-51]() |
| `LowerContext` | Context for lowering values from host to component | [crates/wasmtime/src/runtime/component/func/options.rs:53-85]() |
| `TypedFunc<P, R>` | Statically-typed interface for calling component functions | [crates/wasmtime/src/runtime/component/func/typed.rs:37-60]() |
| `VMLowering` | Runtime structure for host function lowerings | [crates/wasmtime/src/runtime/vm/component.rs:205-214]() |

Sources: [crates/wasmtime/src/runtime/component/func/typed.rs:150-154](), [crates/wasmtime/src/runtime/component/func/options.rs:21-85]()

## Resource Management

Resources are managed via a `HandleTable` within the `InstanceState`. Guest-visible `u32` handles map to host-side indices in a `ResourceTables` structure.

**Resource Lifecycle Operations**

| Operation | Code Entity | Behavior |
|-----------|-------------|----------|
| **New** | `Trampoline::ResourceNew` | Creates a new entry in the `HandleTable` |
| **Drop** | `Trampoline::ResourceDrop` | Removes an entry; triggers destructor if reference count is zero |
| **Rep** | `Trampoline::ResourceRep` | Retrieves the internal representation (host index) |

Sources: [crates/cranelift/src/compiler/component.rs:165-190](), [crates/wasmtime/src/runtime/vm/component/handle_table.rs:45-47]()

## Async Component Model

The async component model (`component-model-async` feature) provides support for async-lifted exports and async-lowered imports. It is driven by an event loop in the `Store`. For details, see [Component Model Async and Concurrency](#2.6.1).

**Async Event Loop (concurrent.rs)**

```mermaid
graph TB
    StoreContext["StoreContextMut::run_concurrent"]
    PollUntil["poll_until() Loop"]
    WorkItems["WorkItem Queue"]
    Fibers["StoreFiber (Guest Tasks)"]
    HostFutures["FuturesUnordered (Host Tasks)"]

    StoreContext -->|"starts"| PollUntil
    PollUntil -->|"processes"| WorkItems
    WorkItems -->|"resumes"| Fibers
    PollUntil -->|"polls"| HostFutures
    Fibers -->|"yields via"| StoreFiberYield
```

Sources: [crates/wasmtime/src/runtime/component/concurrent.rs:9-15](), [crates/wasmtime/src/runtime/component/concurrent.rs:21-39]()

### Futures and Streams

Async components use `future` and `stream` types for non-blocking I/O.

- **`FutureReader` / `StreamReader`**: Created by the host to be passed to the guest.
- **`FutureProducer` / `StreamProducer`**: Traits implemented by the host to provide data.
- **`ReturnCode`**: Encodes the result of `{stream,future}.{read,write}` (e.g., `Blocked`, `Completed`, `Cancelled`).

Sources: [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:55-62](), [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:98-102]()

## Bindgen and Macros

The `wit-bindgen` and `component-macro` crates automate the generation of Rust bindings from WIT files.

**Bindgen Pipeline**

```mermaid
graph LR
    WIT["WIT File"]
    WitParser["wit-parser"]
    BindgenMacro["bindgen! macro"]
    WasmtimeBindgen["wasmtime-wit-bindgen"]
    RustCode["Generated Rust"]

    WIT --> WitParser
    WitParser --> BindgenMacro
    BindgenMacro --> WasmtimeBindgen
    WasmtimeBindgen --> RustCode
```

The `bindgen!` macro configuration allows remapping interfaces (`with`), specifying trappable error types, and configuring ownership models (Owning vs. Borrowing).
Sources: [crates/wit-bindgen/src/lib.rs:66-84](), [crates/component-macro/src/bindgen.rs:15-21](), [crates/wit-bindgen/src/lib.rs:107-124]()

## WASI Preview 1 Adapter

Wasmtime provides a "component adapter" that allows core WebAssembly modules using WASI Preview 1 to run in a Component Model environment (WASI Preview 2).

- **`cabi_import_realloc`**: A specialized allocator used by the adapter to manage memory during calls to Preview 2 imports.
- **`State`**: Manages file descriptors and stream mappings between P1 and P2.
- **`adapter_open_badfd`**: Reserves descriptors for use by `wasi-libc`.

Sources: [crates/wasi-preview1-component-adapter/src/lib.rs:178-184](), [crates/wasi-preview1-component-adapter/src/lib.rs:203-218]()

---

# Page: Component Model Async and Concurrency

# Component Model Async and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/misc/component-async-tests/src/borrowing_host.rs](crates/misc/component-async-tests/src/borrowing_host.rs)
- [crates/misc/component-async-tests/src/resource_stream.rs](crates/misc/component-async-tests/src/resource_stream.rs)
- [crates/misc/component-async-tests/src/util.rs](crates/misc/component-async-tests/src/util.rs)
- [crates/misc/component-async-tests/tests/scenario/backpressure.rs](crates/misc/component-async-tests/tests/scenario/backpressure.rs)
- [crates/misc/component-async-tests/tests/scenario/borrowing.rs](crates/misc/component-async-tests/tests/scenario/borrowing.rs)
- [crates/misc/component-async-tests/tests/scenario/error_context.rs](crates/misc/component-async-tests/tests/scenario/error_context.rs)
- [crates/misc/component-async-tests/tests/scenario/post_return.rs](crates/misc/component-async-tests/tests/scenario/post_return.rs)
- [crates/misc/component-async-tests/tests/scenario/round_trip.rs](crates/misc/component-async-tests/tests/scenario/round_trip.rs)
- [crates/misc/component-async-tests/tests/scenario/round_trip_direct.rs](crates/misc/component-async-tests/tests/scenario/round_trip_direct.rs)
- [crates/misc/component-async-tests/tests/scenario/round_trip_many.rs](crates/misc/component-async-tests/tests/scenario/round_trip_many.rs)
- [crates/misc/component-async-tests/tests/scenario/streams.rs](crates/misc/component-async-tests/tests/scenario/streams.rs)
- [crates/misc/component-async-tests/tests/scenario/transmit.rs](crates/misc/component-async-tests/tests/scenario/transmit.rs)
- [crates/misc/component-async-tests/tests/scenario/util.rs](crates/misc/component-async-tests/tests/scenario/util.rs)
- [crates/misc/component-async-tests/tests/test_all.rs](crates/misc/component-async-tests/tests/test_all.rs)
- [crates/misc/component-async-tests/wit/test.wit](crates/misc/component-async-tests/wit/test.wit)
- [crates/test-programs/src/bin/async_backpressure_callee.rs](crates/test-programs/src/bin/async_backpressure_callee.rs)
- [crates/test-programs/src/bin/async_cancel_callee.rs](crates/test-programs/src/bin/async_cancel_callee.rs)
- [crates/test-programs/src/bin/async_cancel_transmit.rs](crates/test-programs/src/bin/async_cancel_transmit.rs)
- [crates/test-programs/src/bin/async_synchronous_transmit.rs](crates/test-programs/src/bin/async_synchronous_transmit.rs)
- [crates/wasmtime/src/runtime/component/concurrent.rs](crates/wasmtime/src/runtime/component/concurrent.rs)
- [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs](crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs)
- [crates/wasmtime/src/runtime/component/concurrent_disabled.rs](crates/wasmtime/src/runtime/component/concurrent_disabled.rs)
- [crates/wasmtime/src/runtime/component/func.rs](crates/wasmtime/src/runtime/component/func.rs)
- [crates/wasmtime/src/runtime/component/func/host.rs](crates/wasmtime/src/runtime/component/func/host.rs)
- [crates/wasmtime/src/runtime/component/func/options.rs](crates/wasmtime/src/runtime/component/func/options.rs)
- [crates/wasmtime/src/runtime/component/func/typed.rs](crates/wasmtime/src/runtime/component/func/typed.rs)
- [crates/wasmtime/src/runtime/component/instance.rs](crates/wasmtime/src/runtime/component/instance.rs)
- [crates/wasmtime/src/runtime/component/store.rs](crates/wasmtime/src/runtime/component/store.rs)
- [crates/wasmtime/src/runtime/vm/component.rs](crates/wasmtime/src/runtime/vm/component.rs)
- [crates/wasmtime/src/runtime/vm/component/resources.rs](crates/wasmtime/src/runtime/vm/component/resources.rs)
- [tests/misc_testsuite/component-model-threading/many-threads-indexed.wast](tests/misc_testsuite/component-model-threading/many-threads-indexed.wast)
- [tests/misc_testsuite/component-model-threading/stackful-cancellation.wast](tests/misc_testsuite/component-model-threading/stackful-cancellation.wast)
- [tests/misc_testsuite/component-model-threading/suspend-trap.wast](tests/misc_testsuite/component-model-threading/suspend-trap.wast)
- [tests/misc_testsuite/component-model-threading/threading-builtins.wast](tests/misc_testsuite/component-model-threading/threading-builtins.wast)
- [tests/misc_testsuite/component-model-threading/threading-trap-in-post-return.wast](tests/misc_testsuite/component-model-threading/threading-trap-in-post-return.wast)
- [tests/misc_testsuite/component-model-threading/yield-cancellable.wast](tests/misc_testsuite/component-model-threading/yield-cancellable.wast)
- [tests/misc_testsuite/component-model/async/cancel-sync-and-waitable.wast](tests/misc_testsuite/component-model/async/cancel-sync-and-waitable.wast)
- [tests/misc_testsuite/component-model/async/join-during-sync-read.wast](tests/misc_testsuite/component-model/async/join-during-sync-read.wast)
- [tests/misc_testsuite/component-model/async/stream-cancel-finished-op.wast](tests/misc_testsuite/component-model/async/stream-cancel-finished-op.wast)
- [tests/misc_testsuite/component-model/async/sync-and-async-waitable.wast](tests/misc_testsuite/component-model/async/sync-and-async-waitable.wast)
- [tests/misc_testsuite/component-model/async/task-builtins.wast](tests/misc_testsuite/component-model/async/task-builtins.wast)
- [tests/misc_testsuite/component-model/async/trap-if-done.wast](tests/misc_testsuite/component-model/async/trap-if-done.wast)
- [tests/misc_testsuite/component-model/async/trap-if-transfer-in-waitable-set.wast](tests/misc_testsuite/component-model/async/trap-if-transfer-in-waitable-set.wast)
- [tests/misc_testsuite/component-model/error-context-trap-in-post-return.wast](tests/misc_testsuite/component-model/error-context-trap-in-post-return.wast)

</details>



This page details Wasmtime's implementation of the WebAssembly Component Model's asynchronous (async) ABI and concurrency features. It covers how Wasmtime supports async-lifted exports, async-lowered imports, streams, futures, and the underlying event loop mechanism that orchestrates concurrent task execution within the runtime.

The core of this support is an event loop that schedules and switches between guest tasks and any host tasks they create. Each `Store` can have at most one event loop running at any given time, which can be suspended and resumed by the host embedder.

## Async ABI Overview

The Component Model Async ABI enables WebAssembly components to interact with asynchronous host functions and manage asynchronous operations like futures and streams. This is crucial for building responsive and efficient applications that can perform I/O or other long-running tasks without blocking the main execution thread.

The primary entry points for interacting with the async ABI are:
*   `[Typed]Func::call_concurrent`: Initiates a host-to-guest call to an async-lifted or sync-lifted import, spawning a new guest task. [crates/wasmtime/src/runtime/component/concurrent.rs:20-21]()
*   `StoreContextMut::run_concurrent`: Executes the event loop for a specific instance, allowing all its tasks to progress. [crates/wasmtime/src/runtime/component/concurrent.rs:24-25]()
*   `StoreContextMut::spawn`: Schedules a background task within the event loop for a given instance. [crates/wasmtime/src/runtime/component/concurrent.rs:28-29]()
*   `{Future,Stream}Reader::new`: Creates a Component Model `future` or `stream` for guest consumption, backed by a `{Future,Stream}Producer`. [crates/wasmtime/src/runtime/component/concurrent.rs:31-33]()
*   `{Future,Stream}Reader::pipe`: Connects a `future` or `stream` to a `{Future,Stream}Consumer` to process its items. [crates/wasmtime/src/runtime/component/concurrent.rs:36-37]()

For host functions implementing concurrent logic:
*   `LinkerInstance::func_wrap_concurrent`: Registers a concurrent host function. This function receives an `Accessor` as its first parameter, providing store access between `await` points. [crates/wasmtime/src/runtime/component/concurrent.rs:41-44]()
*   `Accessor::with`: Provides access to the store and its associated data. [crates/wasmtime/src/runtime/component/concurrent.rs:47]()
*   `Accessor::spawn`: Spawns a background task within the store's event loop, similar to `StoreContextMut::spawn`. [crates/wasmtime/src/runtime/component/concurrent.rs:49-50]()

### Status and Events

The Component Model defines `Status` and `Event` codes for managing the state of asynchronous operations.

The `Status` enum represents the call state of an operation:
*   `Starting = 0`
*   `Started = 1`
*   `Returned = 2`
*   `StartCancelled = 3`
*   `ReturnCancelled = 4`
[crates/wasmtime/src/runtime/component/concurrent.rs:125-131]()

The `pack` method combines a `Status` with an optional `waitable` handle into a single `u32` for the canonical ABI. [crates/wasmtime/src/runtime/component/concurrent.rs:135-144]()

The `Event` enum, corresponding to `EventCode` in the spec, carries payload data related to asynchronous operations:
*   `None`
*   `Subtask { status: Status }`
*   `StreamRead { code: ReturnCode, pending: Option<(TypeStreamTableIndex, u32)> }`
*   `StreamWrite { code: ReturnCode, pending: Option<(TypeStreamTableIndex, u32)> }`
*   `FutureRead { code: ReturnCode, pending: Option<(TypeFutureTableIndex, u32)> }`
*   `FutureWrite { code: ReturnCode, pending: Option<(TypeFutureTableIndex, u32)> }`
*   `Cancelled`
[crates/wasmtime/src/runtime/component/concurrent.rs:150-172]()

The `Event::parts` method lowers an `Event` into two `u32` integers for guest delivery. [crates/wasmtime/src/runtime/component/concurrent.rs:175-178]()

### Diagram: Async ABI Data Flow
```mermaid
graph TD
    subgraph Host
        H[Host Application]
        H -- "call_concurrent" --> F1(Func::call_concurrent)
        H -- "run_concurrent" --> SC(StoreContextMut::run_concurrent)
        H -- "spawn" --> SS(StoreContextMut::spawn)
        H -- "new Future/Stream" --> FR(FutureReader/StreamReader::new)
        H -- "pipe Future/Stream" --> FP(FutureReader/StreamReader::pipe)
        H -- "func_wrap_concurrent" --> L(LinkerInstance::func_wrap_concurrent)
        L -- "Accessor::with" --> A(Accessor)
        A -- "Accessor::spawn" --> SS
    end

    subgraph Wasmtime Runtime
        direction LR
        S[Store]
        EL(Event Loop)
        TS(Task Scheduler)
        F(Fibers)
        CI(ComponentInstance)
        CS(ConcurrentState)
        HT(HandleTable)
        RT(ResourceTable)
        VMCTX(VMComponentContext)
    end

    subgraph Guest Component
        GC[Guest Component]
        GA(Guest Async Operations)
        GF(Guest Futures)
        GS(Guest Streams)
    end

    F1 --> S
    SC --> EL
    SS --> EL
    FR --> S
    FP --> S
    L --> S

    EL -- "Schedules/Polls" --> TS
    TS -- "Manages" --> F
    F -- "Executes" --> GC
    GC -- "Interacts via Canonical ABI" --> GA
    GA -- "Uses" --> GF
    GA -- "Uses" --> GS

    S -- "Contains" --> CI
    CI -- "Manages" --> CS
    CI -- "Manages" --> HT
    CI -- "Manages" --> RT
    CI -- "Manages" --> VMCTX

    CS -- "Holds state for" --> EL
    HT -- "Translates guest handles" --> RT
    RT -- "Manages resources" --> GC

    GF -- "Mapped to" --> FutureAny[FutureAny]
    GS -- "Mapped to" --> StreamAny[StreamAny]
    FutureAny --> CS
    StreamAny --> CS

    style H fill:#e0e0e0,stroke:#333,stroke-width:2px
    style F1 fill:#e0e0e0,stroke:#333,stroke-width:2px
    style SC fill:#e0e0e0,stroke:#333,stroke-width:2px
    style SS fill:#e0e0e0,stroke:#333,stroke-width:2px
    style FR fill:#e0e0e0,stroke:#333,stroke-width:2px
    style FP fill:#e0e0e0,stroke:#333,stroke-width:2px
    style L fill:#e0e0e0,stroke:#333,stroke-width:2px
    style A fill:#e0e0e0,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
    style EL fill:#f9f,stroke:#333,stroke-width:2px
    style TS fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style CI fill:#f9f,stroke:#333,stroke-width:2px
    style CS fill:#f9f,stroke:#333,stroke-width:2px
    style HT fill:#f9f,stroke:#333,stroke-width:2px
    style RT fill:#f9f,stroke:#333,stroke-width:2px
    style VMCTX fill:#f9f,stroke:#333,stroke-width:2px
    style GC fill:#c0c0c0,stroke:#333,stroke-width:2px
    style GA fill:#c0c0c0,stroke:#333,stroke-width:2px
    style GF fill:#c0c0c0,stroke:#333,stroke-width:2px
    style GS fill:#c0c0c0,stroke:#333,stroke-width:2px
    style FutureAny fill:#f9f,stroke:#333,stroke-width:2px
    style StreamAny fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Component Model Async and Concurrency Overview
Sources:
* [crates/wasmtime/src/runtime/component/concurrent.rs:9-50]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:125-172]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:48-51]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:53-56]()
* [crates/wasmtime/src/runtime/vm/component.rs:53-56]()

## Concurrent Task Scheduling and Event Loop

Wasmtime's concurrency model for the Component Model is built around an event loop and a task scheduling mechanism. This allows for cooperative multitasking between guest components and host functions.

The `StoreOpaque::concurrent_state` field holds the state of the event loop. [crates/wasmtime/src/runtime/component/concurrent.rs:12]()
The `StoreContextMut::poll_until` function contains the core event loop logic. [crates/wasmtime/src/runtime/component/concurrent.rs:11]()

When `Config::concurrency_support` is enabled, the `ComponentTaskState` enum in `ComponentStoreData` will be `Concurrent(ConcurrentState)`. Otherwise, it will be `NotConcurrent(ComponentTasksNotConcurrent)`. [crates/wasmtime/src/runtime/component/store.rs:62-70]()

The `ConcurrentState` struct [crates/wasmtime/src/runtime/component/concurrent.rs:249-250]() manages the various queues and state necessary for concurrent execution:
*   `ready_fibers`: A `VecDeque` of `StoreFiber`s that are ready to run. [crates/wasmtime/src/runtime/component/concurrent.rs:251]()
*   `pending_work`: A `FuturesUnordered` collection of `WorkItem`s, representing host futures that need polling. [crates/wasmtime/src/runtime/component/concurrent.rs:254]()
*   `wakers`: A `BTreeMap` mapping `QualifiedThreadId` to `Waker`s, used to wake up specific tasks. [crates/wasmtime/src/runtime/component/concurrent.rs:257]()
*   `next_thread_id`: A counter for assigning unique thread IDs. [crates/wasmtime/src/runtime/component/concurrent.rs:260]()
*   `current_thread_id`: The ID of the currently executing thread. [crates/wasmtime/src/runtime/component/concurrent.rs:263]()
*   `current_instance`: The `RuntimeInstance` of the currently executing component instance. [crates/wasmtime/src/runtime/component/concurrent.rs:266]()
*   `current_error_context`: The `ErrorContext` associated with the current task. [crates/wasmtime/src/runtime/component/concurrent.rs:269]()
*   `global_error_context_ref_count`: A reference counter for global error contexts. [crates/wasmtime/src/runtime/component/concurrent.rs:272]()
*   `futures`: A `BTreeMap` storing `FutureAny` objects, indexed by `TypeFutureTableIndex`. [crates/wasmtime/src/runtime/component/concurrent.rs:275]()
*   `streams`: A `BTreeMap` storing `StreamAny` objects, indexed by `TypeStreamTableIndex`. [crates/wasmtime/src/runtime/component/concurrent.rs:278]()
*   `transmit_local_state`: Per-thread local state for `TransmitHandle`s. [crates/wasmtime/src/runtime/component/concurrent.rs:281]()
*   `abort_handles`: A `BTreeMap` of `JoinHandle`s for aborting tasks. [crates/wasmtime/src/runtime/component/concurrent.rs:284]()
*   `gc_roots`: A `GcRootsList` for managing GC roots if the `gc` feature is enabled. [crates/wasmtime/src/runtime/component/concurrent.rs:287-288]()

The `WorkItem` enum represents different types of tasks that can be scheduled:
*   `GuestCall`: A guest component function call. [crates/wasmtime/src/runtime/component/concurrent.rs:300]()
*   `HostFuture`: A host-defined future. [crates/wasmtime/src/runtime/component/concurrent.rs:303]()
*   `HostTask`: A host-defined background task. [crates/wasmtime/src/runtime/component/concurrent.rs:306]()
*   `FutureRead`: Reading from a guest future. [crates/wasmtime/src/runtime/component/concurrent.rs:309]()
*   `FutureWrite`: Writing to a guest future. [crates/wasmtime/src/runtime/component/concurrent.rs:312]()
*   `StreamRead`: Reading from a guest stream. [crates/wasmtime/src/runtime/component/concurrent.rs:315]()
*   `StreamWrite`: Writing to a guest stream. [crates/wasmtime/src/runtime/component/concurrent.rs:318]()

The `StoreFiber` type [crates/wasmtime/src/runtime/component/concurrent.rs:59]() is central to cooperative multitasking, allowing the runtime to suspend and resume WebAssembly execution.

### Diagram: ConcurrentState and WorkItem Flow
```mermaid
graph TD
    subgraph Wasmtime Store
        Store[Store]
        Store -- "contains" --> ComponentStoreData[ComponentStoreData]
        ComponentStoreData -- "contains" --> ComponentTaskState[ComponentTaskState]
        ComponentTaskState -- "is Concurrent" --> ConcurrentState[ConcurrentState]
    end

    subgraph ConcurrentState Components
        CS_ReadyFibers[ready_fibers: VecDeque<StoreFiber>]
        CS_PendingWork[pending_work: FuturesUnordered<WorkItem>]
        CS_Wakers[wakers: BTreeMap<QualifiedThreadId, Waker>]
        CS_Futures[futures: BTreeMap<TypeFutureTableIndex, FutureAny>]
        CS_Streams[streams: BTreeMap<TypeStreamTableIndex, StreamAny>]
        CS_TransmitLocalState[transmit_local_state: TransmitLocalState]
        CS_AbortHandles[abort_handles: BTreeMap<QualifiedThreadId, JoinHandle>]
        CS_GcRoots[gc_roots: GcRootsList]
    end

    subgraph WorkItem Types
        WI_GuestCall[GuestCall]
        WI_HostFuture[HostFuture]
        WI_HostTask[HostTask]
        WI_FutureRead[FutureRead]
        WI_FutureWrite[FutureWrite]
        WI_StreamRead[StreamRead]
        WI_StreamWrite[StreamWrite]
    end

    ConcurrentState -- "manages" --> CS_ReadyFibers
    ConcurrentState -- "manages" --> CS_PendingWork
    ConcurrentState -- "manages" --> CS_Wakers
    ConcurrentState -- "manages" --> CS_Futures
    ConcurrentState -- "manages" --> CS_Streams
    ConcurrentState -- "manages" --> CS_TransmitLocalState
    ConcurrentState -- "manages" --> CS_AbortHandles
    ConcurrentState -- "manages" --> CS_GcRoots

    CS_PendingWork -- "contains" --> WI_GuestCall
    CS_PendingWork -- "contains" --> WI_HostFuture
    CS_PendingWork -- "contains" --> WI_HostTask
    CS_PendingWork -- "contains" --> WI_FutureRead
    CS_PendingWork -- "contains" --> WI_FutureWrite
    CS_PendingWork -- "contains" --> WI_StreamRead
    CS_PendingWork -- "contains" --> WI_StreamWrite

    WI_GuestCall -- "uses" --> StoreFiber[StoreFiber]
    WI_HostFuture -- "uses" --> Future[Future trait]
    WI_HostTask -- "uses" --> Future[Future trait]

    StoreFiber -- "resumed by" --> CS_ReadyFibers
    Future[Future trait] -- "polled by" --> CS_PendingWork

    style Store fill:#f9f,stroke:#333,stroke-width:2px
    style ComponentStoreData fill:#f9f,stroke:#333,stroke-width:2px
    style ComponentTaskState fill:#f9f,stroke:#333,stroke-width:2px
    style ConcurrentState fill:#f9f,stroke:#333,stroke-width:2px
    style CS_ReadyFibers fill:#f9f,stroke:#333,stroke-width:2px
    style CS_PendingWork fill:#f9f,stroke:#333,stroke-width:2px
    style CS_Wakers fill:#f9f,stroke:#333,stroke-width:2px
    style CS_Futures fill:#f9f,stroke:#333,stroke-width:2px
    style CS_Streams fill:#f9f,stroke:#333,stroke-width:2px
    style CS_TransmitLocalState fill:#f9f,stroke:#333,stroke-width:2px
    style CS_AbortHandles fill:#f9f,stroke:#333,stroke-width:2px
    style CS_GcRoots fill:#f9f,stroke:#333,stroke-width:2px
    style WI_GuestCall fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_HostFuture fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_HostTask fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_FutureRead fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_FutureWrite fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_StreamRead fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_StreamWrite fill:#c0c0c0,stroke:#333,stroke-width:2px
    style StoreFiber fill:#c0c0c0,stroke:#333,stroke-width:2px
    style Future fill:#c0c0c0,stroke:#333,stroke-width:2px
```
Title: ConcurrentState and WorkItem Management
Sources:
* [crates/wasmtime/src/runtime/component/store.rs:62-70]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:249-288]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:300-318]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:59]()

## Futures and Streams Support

Wasmtime provides robust support for Component Model futures and streams, enabling asynchronous data exchange between host and guest.

### `FutureAny` and `StreamAny`

The `FutureAny` and `StreamAny` types are generic representations of Component Model futures and streams, respectively. They are used to store and manage these asynchronous resources within the `ConcurrentState`. [crates/wasmtime/src/runtime/component/concurrent.rs:103]()

When the `component-model-async` feature is disabled, attempts to use `FutureAny` or `StreamAny` will result in an error during type-checking. [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:59-60](), [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:107-108]()

### `FutureReader` and `StreamReader`

These types facilitate the creation and management of Component Model futures and streams from the host side.
*   `FutureReader::new`: Creates a new `future` resource in the store, backed by a `FutureProducer`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1030-1032]()
*   `StreamReader::new`: Creates a new `stream` resource in the store, backed by a `StreamProducer`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1034-1036]()

### `FutureProducer` and `StreamProducer`

These traits define how the host produces items for a Component Model future or stream.
*   `FutureProducer<D>`: Requires an `Item` type and a `poll_produce` method that returns `Poll<Result<Option<Self::Item>>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1040-1044]()
*   `StreamProducer<D>`: Requires an `Item` type, a `Buffer` type, and a `poll_produce` method that returns `Poll<Result<StreamResult>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1046-1051]()

### `FutureConsumer` and `StreamConsumer`

These traits define how the host consumes items from a Component Model future or stream.
*   `FutureConsumer<D>`: Requires an `Item` type and a `poll_consume` method that returns `Poll<Result<()>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1053-1056]()
*   `StreamConsumer<D>`: Requires an `Item` type and a `poll_consume` method that returns `Poll<Result<StreamResult>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1058-1061]()

### `ReturnCode` and `ItemCount`

`ReturnCode` represents the result of stream/future operations (Blocked, Completed, Dropped, Cancelled). [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:54-59]()
`ItemCount` is a newtype wrapper for `u32` representing the number of items in a stream operation, with a maximum limit of `1 << 28`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:99-101]()

### `TransmitHandle` and `TransmitLocalState`

`TransmitHandle` is a resource that represents a future or stream being transmitted across the ABI boundary. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1063-1064]()
`TransmitLocalState` stores per-thread local state for `TransmitHandle`s, managing the buffers and other data associated with active transmissions. [crates/wasmtime/src/runtime/vm/component.rs:47]()

### Example Usage

The `component-async-tests` crate provides various scenarios for testing async features, including `transmit.rs` [crates/misc/component-async-tests/tests/scenario/transmit.rs]() and `streams.rs` [crates/misc/component-async-tests/tests/scenario/streams.rs](). These tests demonstrate how to create and pipe futures and streams between host and guest, and how to handle various scenarios like cancellation and backpressure.

For instance, `BufferStreamProducer` and `BufferStreamConsumer` [crates/misc/component-async-tests/tests/scenario/transmit.rs:23-80]() are examples of host-defined stream producers and consumers that operate on byte buffers. `ValueFutureProducer` and `ValueFutureConsumer` [crates/misc/component-async-tests/tests/scenario/transmit.rs:82-118]() provide similar functionality for single-value futures.

The `DelayedStreamProducer`, `DelayedStreamConsumer`, `DelayedFutureProducer`, and `DelayedFutureConsumer` [crates/misc/component-async-tests/tests/scenario/transmit.rs:120-220]() demonstrate how to introduce asynchronous delays into stream and future operations, simulating real-world I/O.

Sources:
* [crates/wasmtime/src/runtime/component/concurrent.rs:103]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:54-59]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:99-101]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1030-1032]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1034-1036]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1040-1044]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1046-1051]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1053-1056]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1058-1061]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1063-1064]()
* [crates/wasmtime/src/runtime/vm/component.rs:47]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs]()
* [crates/misc/component-async-tests/tests/scenario/streams.rs]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs:23-80]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs:82-118]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs:120-220]()
* [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:59-60]()
* [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:107-108]()

## Host Function Concurrency

Host functions can be made concurrent using `Linker::func_wrap_concurrent`. This allows host functions to perform asynchronous operations and yield control back to the Wasmtime event loop.

The `func_wrap_concurrent` method [crates/wasmtime/src/runtime/component/func/host.rs:132-152]() takes a closure that receives an `Accessor<T>` and the function parameters `P`. The closure must return a `Pin<Box<dyn Future<Output = Result<R>> + Send + '_>>`.

The `Accessor<T>` struct [crates/wasmtime/src/runtime/component/concurrent.rs:1066-1070]() provides a safe way to access the `StoreContextMut` within an asynchronous host function. It ensures that the store is only accessed between `await` points, preventing re-entrancy issues.
*   `Accessor::with`: Allows synchronous access to the `StoreContextMut` for the duration of the provided closure. [crates/wasmtime/src/runtime/component/concurrent.rs:1072-1076]()
*   `Accessor::spawn`: Spawns a new host task that will be managed by the event loop. [crates/wasmtime/src/runtime/component/concurrent.rs:1078-1082]()

The `HostResult` enum [crates/wasmtime/src/runtime/component/func/host.rs:62-66]() is used internally to distinguish between synchronous results and asynchronous futures returned by host functions.

When a concurrent host function is called, Wasmtime ensures that the Wasm execution is on a fiber, enabling stack switching and cooperative multitasking. This is indicated by the `Asyncness::Yes` parameter passed to `HostFunc::new`. [crates/wasmtime/src/runtime/component/func/host.rs:145]()

Sources:
* [crates/wasmtime/src/runtime/component/func/host.rs:132-152]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:1066-1070]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:1072-1076]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:1078-1082]()
* [crates/wasmtime/src/runtime/component/func/host.rs:62-66]()
* [crates/wasmtime/src/runtime/component/func/host.rs:145]()

## Component Instance State

Each `ComponentInstance` maintains its own `InstanceState` [crates/wasmtime/src/runtime/vm/component.rs:50-51](), which includes `concurrent_state` if the `component-model-async` feature is enabled. [crates/wasmtime/src/runtime/vm/component.rs:53-56]()

The `InstanceState::concurrent_state()` method provides mutable access to the `ConcurrentInstanceState` for a specific component instance. [crates/wasmtime/src/runtime/vm/component.rs:74-76]()

This per-instance state ensures that each component can manage its own set of asynchronous tasks, futures, and streams independently, while still being orchestrated by the global `Store` event loop.

Sources:
* [crates/wasmtime/src/runtime/vm/component.rs:50-51]()
* [crates/wasmtime/src/runtime/vm/component.rs:53-56]()
* [crates/wasmtime/src/runtime/vm/component.rs:74-76]()

---

# Page: Function Calls and Trampolines

# Function Calls and Trampolines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/alias_region.rs](crates/cranelift/src/alias_region.rs)
- [crates/cranelift/src/bounds_checks.rs](crates/cranelift/src/bounds_checks.rs)
- [crates/cranelift/src/compiler.rs](crates/cranelift/src/compiler.rs)
- [crates/cranelift/src/debug.rs](crates/cranelift/src/debug.rs)
- [crates/cranelift/src/func_environ.rs](crates/cranelift/src/func_environ.rs)
- [crates/cranelift/src/func_environ/gc.rs](crates/cranelift/src/func_environ/gc.rs)
- [crates/cranelift/src/lib.rs](crates/cranelift/src/lib.rs)
- [crates/cranelift/src/obj.rs](crates/cranelift/src/obj.rs)
- [crates/cranelift/src/translate/code_translator.rs](crates/cranelift/src/translate/code_translator.rs)
- [crates/cranelift/src/translate/func_translator.rs](crates/cranelift/src/translate/func_translator.rs)
- [crates/environ/src/builtin.rs](crates/environ/src/builtin.rs)
- [crates/environ/src/component/vmcomponent_offsets.rs](crates/environ/src/component/vmcomponent_offsets.rs)
- [crates/environ/src/vmoffsets.rs](crates/environ/src/vmoffsets.rs)
- [crates/environ/src/vmtypes.rs](crates/environ/src/vmtypes.rs)
- [crates/test-macros/Cargo.toml](crates/test-macros/Cargo.toml)
- [crates/test-macros/src/lib.rs](crates/test-macros/src/lib.rs)
- [crates/test-macros/src/wasmtime_test.rs](crates/test-macros/src/wasmtime_test.rs)
- [crates/wasmtime/src/runtime/externals/global.rs](crates/wasmtime/src/runtime/externals/global.rs)
- [crates/wasmtime/src/runtime/externals/table.rs](crates/wasmtime/src/runtime/externals/table.rs)
- [crates/wasmtime/src/runtime/func.rs](crates/wasmtime/src/runtime/func.rs)
- [crates/wasmtime/src/runtime/func/typed.rs](crates/wasmtime/src/runtime/func/typed.rs)
- [crates/wasmtime/src/runtime/gc.rs](crates/wasmtime/src/runtime/gc.rs)
- [crates/wasmtime/src/runtime/gc/disabled/eqref.rs](crates/wasmtime/src/runtime/gc/disabled/eqref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/eqref.rs](crates/wasmtime/src/runtime/gc/enabled/eqref.rs)
- [crates/wasmtime/src/runtime/gc/none_ref.rs](crates/wasmtime/src/runtime/gc/none_ref.rs)
- [crates/wasmtime/src/runtime/instance.rs](crates/wasmtime/src/runtime/instance.rs)
- [crates/wasmtime/src/runtime/linker.rs](crates/wasmtime/src/runtime/linker.rs)
- [crates/wasmtime/src/runtime/memory.rs](crates/wasmtime/src/runtime/memory.rs)
- [crates/wasmtime/src/runtime/store.rs](crates/wasmtime/src/runtime/store.rs)
- [crates/wasmtime/src/runtime/store/func_refs.rs](crates/wasmtime/src/runtime/store/func_refs.rs)
- [crates/wasmtime/src/runtime/trampoline/global.rs](crates/wasmtime/src/runtime/trampoline/global.rs)
- [crates/wasmtime/src/runtime/trampoline/memory.rs](crates/wasmtime/src/runtime/trampoline/memory.rs)
- [crates/wasmtime/src/runtime/trampoline/table.rs](crates/wasmtime/src/runtime/trampoline/table.rs)
- [crates/wasmtime/src/runtime/trampoline/tag.rs](crates/wasmtime/src/runtime/trampoline/tag.rs)
- [crates/wasmtime/src/runtime/values.rs](crates/wasmtime/src/runtime/values.rs)
- [crates/wasmtime/src/runtime/vm.rs](crates/wasmtime/src/runtime/vm.rs)
- [crates/wasmtime/src/runtime/vm/instance.rs](crates/wasmtime/src/runtime/vm/instance.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs](crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs)
- [crates/wasmtime/src/runtime/vm/libcalls.rs](crates/wasmtime/src/runtime/vm/libcalls.rs)
- [crates/wasmtime/src/runtime/vm/table.rs](crates/wasmtime/src/runtime/vm/table.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers.rs](crates/wasmtime/src/runtime/vm/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/vmcontext.rs](crates/wasmtime/src/runtime/vm/vmcontext.rs)
- [examples/linking.rs](examples/linking.rs)
- [tests/all/epoch_interruption.rs](tests/all/epoch_interruption.rs)
- [tests/all/eqref.rs](tests/all/eqref.rs)
- [tests/all/func.rs](tests/all/func.rs)
- [tests/all/gc.rs](tests/all/gc.rs)
- [tests/all/host_funcs.rs](tests/all/host_funcs.rs)
- [tests/all/linker.rs](tests/all/linker.rs)
- [tests/all/traps.rs](tests/all/traps.rs)
- [tests/all/winch_engine_features.rs](tests/all/winch_engine_features.rs)

</details>



This document describes the mechanisms by which functions are invoked in Wasmtime, including transitions between host (Rust) code and WebAssembly code, between different calling conventions, and between synchronous and asynchronous contexts. This covers both core WebAssembly modules (page [2.2]()) and the Component Model (page [2.6]()).

For information about how functions are linked and imported, see [Linker and Import Resolution]().

## Overview

Wasmtime supports multiple function invocation paths:

1.  **Host-to-Wasm calls**: Rust code calling WebAssembly functions.
2.  **Wasm-to-Host calls**: WebAssembly calling host-defined functions.
3.  **Wasm-to-Wasm calls**: WebAssembly modules calling each other.
4.  **Component Model calls**: Canonical ABI lifting/lowering between components.

Each path involves **trampolines**—small pieces of generated code that adapt calling conventions, manage stack frames, capture program counters for stack walking, and handle transitions between execution contexts.

Sources: [crates/wasmtime/src/runtime/func.rs:1-320](), [crates/wasmtime/src/runtime/vm/libcalls.rs:1-99]()

## Function Types

### Core Function Structures

```mermaid
classDiagram
    class Func {
        +StoreId store
        +SendSyncPtr~VMFuncRef~ unsafe_func_ref
        +call(store, params, results) Result
        +call_async(store, params, results) Result
        +typed~Params,Return~(store) TypedFunc
        +new(store, ty, func) Func
    }
    
    class TypedFunc {
        -Func func
        +call(store, params) Return
        +call_async(store, params) Return
    }
    
    class VMFuncRef {
        +VmPtr~VMWasmCallFunction~ wasm_call
        +VmPtr~VMArrayCallFunction~ array_call
        +VmPtr~VMOpaqueContext~ vmctx
        +VMSharedTypeIndex type_index
    }
    
    class VMFunctionImport {
        +VmPtr~VMWasmCallFunction~ wasm_call
        +VmPtr~VMArrayCallFunction~ array_call
        +VmPtr~VMOpaqueContext~ vmctx
    }
    
    Func --> VMFuncRef : "references via unsafe_func_ref"
    TypedFunc --> Func : "wraps"
    VMFunctionImport --|> VMFuncRef : "similar memory layout"
```

**`Func`** - The primary user-facing type representing a WebAssembly or host function. It stores a `StoreId` to validate ownership and an `unsafe_func_ref` pointer to the underlying `VMFuncRef` [crates/wasmtime/src/runtime/func.rs:106-116]().

**`TypedFunc<Params, Return>`** - A statically-typed wrapper around `Func` that provides type-safe, optimized calling with compile-time validated parameter and return types [crates/wasmtime/src/runtime/func.rs:148-156]().

**`VMFuncRef`** - The runtime representation of a function reference. Contains two function pointers (`wasm_call` and `array_call`) for different calling conventions, a `vmctx` pointer to the function's context, and a `type_index` for runtime type checking [crates/wasmtime/src/runtime/vm/vmcontext.rs:54-91]().

**`VMFunctionImport`** - The structure used in the `VMContext` to store imported function information, matching the layout required for trampolines [crates/wasmtime/src/runtime/vm/vmcontext.rs:103-111]().

Sources: [crates/wasmtime/src/runtime/func.rs:106-156](), [crates/wasmtime/src/runtime/vm/vmcontext.rs:54-111]()

## Calling Conventions

### Wasm Call vs Array Call

```mermaid
graph TB
    subgraph "Array Calling Convention"
        AC[VMArrayCallFunction]
        AC_SIG["fn(vmctx, caller_vmctx, args_ptr, nargs)"]
        AC_DESC["All arguments/results in ValRaw array<br/>Used by Func::call and host functions"]
    end
    
    subgraph "Wasm Calling Convention"
        WC[VMWasmCallFunction]
        WC_SIG["Native calling convention<br/>Parameters in registers/stack<br/>Type-specific signature"]
        WC_DESC["Used for wasm-to-wasm calls<br/>Optimized by compiler"]
    end
    
    subgraph "VMFuncRef Structure"
        FR[VMFuncRef]
        FR --> |"wasm_call"| WC
        FR --> |"array_call"| AC
        FR --> |"vmctx"| CTX[VMOpaqueContext]
    end
    
    HC["Host Code (Func::call)"] --> AC
    WC_CALL["Wasm-to-Wasm"] --> WC
    TC["TypedFunc::call"] --> WC
```

**Array Calling Convention** (`VMArrayCallFunction`): All arguments and results are passed through a `ValRaw` buffer. The signature is uniform regardless of the WebAssembly function's actual parameter types. Used for dynamic invocation where types are not statically known [crates/wasmtime/src/runtime/vm/vmcontext.rs:24-40]().

**Wasm Calling Convention** (`VMWasmCallFunction`): Parameters are passed in registers and on the stack according to the native system ABI. Each WebAssembly function type maps to a different Rust function type. Used for optimal performance in typed calls and wasm-to-wasm calls [crates/wasmtime/src/runtime/vm/vmcontext.rs:42-52]().

Sources: [crates/wasmtime/src/runtime/vm/vmcontext.rs:24-91](), [crates/wasmtime/src/runtime/func.rs:132-157]()

### Function Call Flow

```mermaid
sequenceDiagram
    participant Host as Host Code
    participant Func as Func::call
    participant Store as StoreOpaque
    participant Trampoline as Cranelift Trampoline
    participant Array as array_call function
    participant Wasm as WebAssembly Code
    
    Host->>Func: func.call(&mut store, &params, &mut results)
    Func->>Func: Convert Val to ValRaw
    Func->>Store: Validate store ownership
    Func->>Trampoline: Invoke via unsafe_func_ref.array_call
    Trampoline->>Trampoline: Save FP/PC for stack walking
    Trampoline->>Trampoline: Convert array args to native ABI
    Trampoline->>Wasm: Call with native calling convention
    Wasm-->>Trampoline: Return values
    Trampoline->>Trampoline: Convert native results to array
    Trampoline-->>Func: Return ValRaw array
    Func->>Func: Convert ValRaw to Val
    Func-->>Host: Return results
```

The call flow involves multiple transformations:

1.  **Parameter marshaling**: Convert user-facing `Val` types to raw `ValRaw` representation.
2.  **Store validation**: Ensure the `Func` belongs to the provided `Store` [crates/wasmtime/src/runtime/func.rs:70-116]().
3.  **Trampoline execution**: Cranelift-generated code that saves frame pointer and program counter for stack walking and converts array calling convention to native wasm calling convention [crates/wasmtime/src/runtime/vm/libcalls.rs:20-23]().
4.  **Result unmarshaling**: Convert raw results back to `Val` types.

Sources: [crates/wasmtime/src/runtime/func.rs:691-850](), [crates/wasmtime/src/runtime/vm/libcalls.rs:1-99]()

## Trampolines

### Trampoline Types

```mermaid
graph TB
    subgraph "Host to Wasm Trampolines"
        HW1["Func::call trampoline"]
        HW2["TypedFunc::call trampoline"]
        
        HW1 --> |"array_call"| AW["Array→Wasm adapter"]
        HW2 --> |"wasm_call"| NW["Native→Wasm (direct)"]
    end
    
    subgraph "Wasm to Host Trampolines"
        WH1["Imported function call"]
        WH2["libcall invocation"]
        
        WH1 --> |"VMFunctionImport"| HA["Host array_call"]
        WH2 --> |"VMBuiltinFunctionsArray"| LC["Libcall entrypoint"]
    end
    
    subgraph "Common Operations"
        HA --> EU["Instance::enter_host_from_wasm"]
        LC --> EU
        EU --> CT["catch_unwind_and_record_trap"]
    end
```

**Host-to-Wasm Trampolines**: Generated by Cranelift for each function type, these adapt from Rust calling conventions to WebAssembly's. They convert between array and native calling conventions and save frame information for stack walking [crates/wasmtime/src/runtime/vm/libcalls.rs:82-99]().

**Wasm-to-Host Trampolines**: Adapt from WebAssembly calling into host functions using `Instance::enter_host_from_wasm` as a safe entry point [crates/wasmtime/src/runtime/vm/libcalls.rs:120-129]().

Sources: [crates/wasmtime/src/runtime/vm/libcalls.rs:82-167](), [crates/wasmtime/src/runtime/vm/instance.rs:120-130]()

### Component Model Trampolines

The Component Model introduces specialized trampolines for the Canonical ABI:

*   **Transcoders**: Adapt string encodings between components (e.g., UTF-8 to UTF-16) [crates/cranelift/src/compiler/component.rs:128-136]().
*   **Lowering/Lifting**: Bridging component interface types to core Wasm types [crates/cranelift/src/compiler/component.rs:137-164]().
*   **Resource Management**: Trampolines for `resource.new`, `resource.rep`, and `resource.drop` [crates/cranelift/src/compiler/component.rs:165-193]().

Sources: [crates/cranelift/src/compiler/component.rs:124-200](), [crates/environ/src/fact/trampoline.rs:81-149]()

## Host Functions

### Host Function Registration

Host functions are represented by `VMArrayCallHostFuncContext` which contains the actual host function pointer and associated data [crates/wasmtime/src/runtime/vm/vmcontext.rs:140-160]().

When a host function is created:
1.  A `VMArrayCallHostFuncContext` is allocated.
2.  A `VMFuncRef` is initialized with an `array_call` pointer to a trampoline that knows how to invoke the host closure.
3.  The `vmctx` of the `VMFuncRef` points to the `VMArrayCallHostFuncContext`.

Sources: [crates/wasmtime/src/runtime/func.rs:374-520](), [crates/wasmtime/src/runtime/vm/vmcontext.rs:140-160]()

### Host Function Invocation

When Wasm calls a host function, it enters through the `raw` libcall module which uses the `libcall!` macro to generate FFI-safe entry points [crates/wasmtime/src/runtime/vm/libcalls.rs:103-167]().

```rust
pub unsafe extern "C" fn $name(
    vmctx: NonNull<VMContext>,
    $( $pname : libcall!(@ty $param), )*
) $(-> libcall!(@ty $result))? {
    unsafe {
        Instance::enter_host_from_wasm(vmctx, |store, instance| {
            super::$name(store, instance, $($pname),*)
        })
    }
}
```
[crates/wasmtime/src/runtime/vm/libcalls.rs:120-129]()

This mechanism ensures that:
*   The host enters a safe state where GC and stack walking can occur.
*   Panics are caught and converted into Wasm traps.
*   The `VMContext` is correctly propagated.

Sources: [crates/wasmtime/src/runtime/vm/libcalls.rs:103-167](), [crates/wasmtime/src/runtime/vm/instance.rs:15-18]()

## Typed Function Calls

### TypedFunc Optimization

**`TypedFunc<Params, Return>`** provides a fast path for calling Wasm functions by validating types once at creation rather than at every call site [crates/wasmtime/src/runtime/func.rs:148-157]().

```mermaid
graph TB
    subgraph "Typed Call Path"
        TC["TypedFunc::call"]
        TC --> DL["Lower parameters to ValRaw storage"]
        DL --> WC["Invoke VMFuncRef.wasm_call"]
        WC --> WM["WebAssembly execution"]
    end
    
    subgraph "Storage Management"
        ST["StoreOpaque"]
        ST --> VS["wasm_val_raw_storage: Vec<ValRaw>"]
    end
    
    DL -.-> VS
```

1.  **Lowering**: Parameters are converted directly to `ValRaw` in the store's pre-allocated `wasm_val_raw_storage` [crates/wasmtime/src/runtime/func.rs:8-12]().
2.  **Native Invocation**: The `wasm_call` function pointer is used, bypassing the array-to-native conversion inside the trampoline.
3.  **Lifting**: Results are lifted from the raw storage back into Rust types.

Sources: [crates/wasmtime/src/runtime/func.rs:148-157](), [crates/wasmtime/src/runtime/vm/vmcontext.rs:42-52]()

## Async Support

Wasmtime supports asynchronous function calls via native stack switching (fibers) [crates/wasmtime/src/runtime/store.rs:85-86]().

*   **`Func::call_async`**: Starts a fiber to execute the Wasm code. If the Wasm code calls an async host function, the fiber is suspended, and the host's `Future` is returned to the caller [crates/wasmtime/src/runtime/func.rs:122-129]().
*   **Fiber Management**: The `fiber` module handles platform-specific context switching (e.g., `unix.rs`, `windows.rs`) [crates/fiber/src/lib.rs:1-50]().
*   **Async Trampolines**: Component model async support uses specialized signatures for `async-start` and `async-return` adapters [crates/environ/src/fact/trampoline.rs:135-170]().

Sources: [crates/wasmtime/src/runtime/func.rs:122-129](), [crates/fiber/src/lib.rs:1-50](), [crates/environ/src/fact/trampoline.rs:135-170]()

## Summary Table: Calling Mechanisms

| Mechanism | Source | Destination | Calling Convention | Trampoline Role |
| :--- | :--- | :--- | :--- | :--- |
| `Func::call` | Host (Rust) | Wasm | Array (`ValRaw`) | Saves PC/FP, converts Array to Native |
| `TypedFunc::call` | Host (Rust) | Wasm | Wasm (Native) | Saves PC/FP, direct native call |
| Wasm Import | Wasm | Host (Rust) | Wasm (Native) | `enter_host_from_wasm`, catch panics |
| Libcall | Wasm | Runtime | Native | `enter_host_from_wasm`, specific FFI |
| Component Call | Component | Component | Canonical ABI | Transcoding, Lifting/Lowering |

Sources: [crates/wasmtime/src/runtime/func.rs:132-157](), [crates/wasmtime/src/runtime/vm/libcalls.rs:82-99](), [crates/cranelift/src/compiler/component.rs:124-164]()

---

# Page: Linker and Import Resolution

# Linker and Import Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/environ/src/compile/module_types.rs](crates/environ/src/compile/module_types.rs)
- [crates/environ/src/gc.rs](crates/environ/src/gc.rs)
- [crates/environ/src/gc/copying.rs](crates/environ/src/gc/copying.rs)
- [crates/environ/src/gc/drc.rs](crates/environ/src/gc/drc.rs)
- [crates/environ/src/gc/null.rs](crates/environ/src/gc/null.rs)
- [crates/environ/src/module_types.rs](crates/environ/src/module_types.rs)
- [crates/environ/src/types.rs](crates/environ/src/types.rs)
- [crates/wasmtime/src/runtime/externals/global.rs](crates/wasmtime/src/runtime/externals/global.rs)
- [crates/wasmtime/src/runtime/externals/table.rs](crates/wasmtime/src/runtime/externals/table.rs)
- [crates/wasmtime/src/runtime/func.rs](crates/wasmtime/src/runtime/func.rs)
- [crates/wasmtime/src/runtime/func/typed.rs](crates/wasmtime/src/runtime/func/typed.rs)
- [crates/wasmtime/src/runtime/instance.rs](crates/wasmtime/src/runtime/instance.rs)
- [crates/wasmtime/src/runtime/linker.rs](crates/wasmtime/src/runtime/linker.rs)
- [crates/wasmtime/src/runtime/memory.rs](crates/wasmtime/src/runtime/memory.rs)
- [crates/wasmtime/src/runtime/store.rs](crates/wasmtime/src/runtime/store.rs)
- [crates/wasmtime/src/runtime/store/func_refs.rs](crates/wasmtime/src/runtime/store/func_refs.rs)
- [crates/wasmtime/src/runtime/trampoline/global.rs](crates/wasmtime/src/runtime/trampoline/global.rs)
- [crates/wasmtime/src/runtime/trampoline/memory.rs](crates/wasmtime/src/runtime/trampoline/memory.rs)
- [crates/wasmtime/src/runtime/trampoline/table.rs](crates/wasmtime/src/runtime/trampoline/table.rs)
- [crates/wasmtime/src/runtime/trampoline/tag.rs](crates/wasmtime/src/runtime/trampoline/tag.rs)
- [crates/wasmtime/src/runtime/type_registry.rs](crates/wasmtime/src/runtime/type_registry.rs)
- [crates/wasmtime/src/runtime/types.rs](crates/wasmtime/src/runtime/types.rs)
- [crates/wasmtime/src/runtime/types/matching.rs](crates/wasmtime/src/runtime/types/matching.rs)
- [crates/wasmtime/src/runtime/values.rs](crates/wasmtime/src/runtime/values.rs)
- [crates/wasmtime/src/runtime/vm.rs](crates/wasmtime/src/runtime/vm.rs)
- [crates/wasmtime/src/runtime/vm/instance.rs](crates/wasmtime/src/runtime/vm/instance.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs](crates/wasmtime/src/runtime/vm/instance/allocator/on_demand.rs)
- [crates/wasmtime/src/runtime/vm/libcalls.rs](crates/wasmtime/src/runtime/vm/libcalls.rs)
- [crates/wasmtime/src/runtime/vm/table.rs](crates/wasmtime/src/runtime/vm/table.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers.rs](crates/wasmtime/src/runtime/vm/traphandlers.rs)
- [tests/all/gc.rs](tests/all/gc.rs)
- [tests/all/types.rs](tests/all/types.rs)

</details>



## Purpose and Scope

The Linker is Wasmtime's abstraction for managing import resolution during WebAssembly module and component instantiation. It provides a registry of named exports (functions, memories, tables, globals) that can satisfy a module's imports, enabling modules to interact with the host environment and each other.

This document covers the `Linker` API, the mechanics of import resolution, type checking with subtyping rules, and the `InstancePre` optimization. While core WebAssembly uses a string-based two-level namespace, Wasmtime's Linker handles the complexities of mapping these to host-defined functions and cross-module references.

---

## Core Concepts

WebAssembly modules declare **imports** that must be satisfied before instantiation. Each import specifies:
- A **module name** (namespace)
- An **item name** (identifier within the namespace)
- An **expected type** (function signature, memory type, table type, or global type)

The `Linker<T>` maintains a mapping of `ImportKey` (comprising module and name atoms) to `Definition` objects [crates/wasmtime/src/runtime/linker.rs:84-91](). During instantiation, the Linker resolves each import by performing a lookup and validating that the defined item's type matches (or is a valid subtype of) the import's expected type [crates/wasmtime/src/runtime/linker.rs:26-30]().

Sources: [crates/wasmtime/src/runtime/linker.rs:18-43](), [crates/wasmtime/src/runtime/linker.rs:84-91](), [crates/wasmtime/src/runtime/linker.rs:112-116]()

---

## Linker Architecture

The following diagram maps the high-level Linker concepts to the internal code structures used to manage imports.

**Linker Code Entity Map**
```mermaid
graph TB
    subgraph "Linker[T] (crates/wasmtime/src/runtime/linker.rs)"
        Registry["map: TryHashMap[ImportKey, Definition]"]
        StringPool["pool: StringPool<br/>(Atoms for names)"]
        Shadowing["allow_shadowing: bool"]
    end
    
    subgraph "Code Entities"
        Definition["Definition Enum (linker.rs:125)"]
        Extern["Extern (Ref to Store)"]
        HostFunc["Arc[HostFunc] (func.rs)"]
        ImportKey["ImportKey Struct (linker.rs:112)"]
    end
    
    subgraph "Resolution Flow"
        Module["Module::imports()"]
        TypeCheck["matching::match_extern"]
        Instantiate["Instance::new()"]
    end
    
    ImportKey --> Registry
    Definition --> Registry
    Registry --> Instantiate
    Module --> TypeCheck
    TypeCheck --> Instantiate
```

The `Linker<T>` is designed to be compatible across multiple `Store<T>` instances, provided that no store-specific items (like a concrete `Global` or `Memory`) have been defined in it [crates/wasmtime/src/runtime/linker.rs:58-67](). Host-defined functions (via `func_wrap`) are stored as `Arc<HostFunc>` and can be reused across stores [crates/wasmtime/src/runtime/linker.rs:128-129]().

Sources: [crates/wasmtime/src/runtime/linker.rs:58-67](), [crates/wasmtime/src/runtime/linker.rs:84-91](), [crates/wasmtime/src/runtime/linker.rs:125-129](), [crates/wasmtime/src/runtime/func.rs:106-112]()

---

## Defining Imports

### Host Functions

Host functions are the primary way to provide system capabilities to Wasm guests.

| Method | Implementation Detail | Source |
|--------|-----------------------|--------|
| `func_wrap` | Uses `IntoFunc` trait to wrap Rust closures. | [crates/wasmtime/src/runtime/linker.rs:62-63]() |
| `func_new` | Takes a `FuncType` and an untyped callback. | [crates/wasmtime/src/runtime/linker.rs:62-63]() |
| `Definition::HostFunc` | Internal representation using `Arc<HostFunc>`. | [crates/wasmtime/src/runtime/linker.rs:128-129]() |

### Definition Types
The Linker stores a `DefinitionType` to perform fast type checking without always needing to access the `Store` [crates/wasmtime/src/runtime/linker.rs:141-151]().

```rust
pub(crate) enum DefinitionType {
    Func(wasmtime_environ::VMSharedTypeIndex),
    Global(wasmtime_environ::Global),
    Table(wasmtime_environ::Table, u64),
    Memory(wasmtime_environ::Memory, u64),
    Tag(wasmtime_environ::Tag),
}
```
For tables and memories, the Linker tracks the current size (in pages/elements) because the minimum size specified in the original type may have increased due to growth, and the Linker must ensure the provider satisfies the current requirements of the consumer [crates/wasmtime/src/runtime/linker.rs:144-149]().

Sources: [crates/wasmtime/src/runtime/linker.rs:141-151]()

---

## Import Resolution and Type Checking

The resolution process iterates through all imports of a `Module`. For each import, the Linker looks up the `ImportKey`.

### Subtyping Rules
Wasmtime implements subtyping for reference types and function signatures. Type checking is handled by the internal `matching` module [crates/wasmtime/src/runtime/types/matching.rs]().

**Type Matching Logic**
```mermaid
graph TD
    subgraph "Type Matching Logic (crates/wasmtime/src/runtime/types/matching.rs)"
        Check["match_extern()"]
        Subtype["ValType::matches()"]
        FuncMatch["match_func()"]
    end
    
    subgraph "Subtyping Rules (crates/wasmtime/src/runtime/types.rs)"
        Contravariant["Param Subtyping:<br/>Import Subtype of Definition"]
        Covariant["Result Subtyping:<br/>Definition Subtype of Import"]
        Invariant["Mutable Globals:<br/>Exact Match Required"]
    end

    Check --> Subtype
    Check --> FuncMatch
```

**Type Resolution Rules**

1.  **Functions**: Support covariance in results and contravariance in parameters [crates/wasmtime/src/runtime/types/matching.rs]().
2.  **Globals**:
    *   `Const`: Covariant (Definition can be a subtype of Import) [crates/wasmtime/src/runtime/types.rs:25-33]().
    *   `Var`: Invariant (Must be exactly equal) [crates/wasmtime/src/runtime/types.rs:35-47]().
3.  **Memories/Tables**: Must satisfy minimum size requirements and maximum size constraints [crates/wasmtime/src/runtime/linker.rs:141-151]().

Sources: [crates/wasmtime/src/runtime/types.rs:78-86](), [crates/wasmtime/src/runtime/types.rs:25-33](), [crates/wasmtime/src/runtime/linker.rs:141-151](), [crates/wasmtime/src/runtime/types/matching.rs]()

---

## InstancePre Optimization

`InstancePre<T>` is a "pre-linked" module. It represents a `Module` where all imports have already been resolved against a specific `Linker` [crates/wasmtime/src/runtime/linker.rs:3-3]().

### Data Flow
1.  **Linking Phase**: `Linker::instantiate_pre(module)` is called.
2.  **Resolution**: The Linker finds all required `Definition`s and performs type checks.
3.  **Storage**: The resulting `InstancePre` stores the `Module` and a list of `Definition`s.
4.  **Instantiation Phase**: `InstancePre::instantiate(store)` creates a new instance. This skips the name-based lookup and type-checking steps, making it significantly faster for high-frequency instantiation.

Sources: [crates/wasmtime/src/runtime/linker.rs:3-3](), [crates/wasmtime/src/runtime/instance.rs:21-38]()

---

## Type Registry and Canonicalization

To support fast type checks across different modules and components, Wasmtime uses a global `TypeRegistry` [crates/wasmtime/src/runtime/type_registry.rs:36-37]().

1.  **Interning**: All types (Function, Struct, Array) are interned into the `TypeRegistry` within the `Engine` [crates/wasmtime/src/runtime/type_registry.rs:36-38]().
2.  **Shared Indices**: Types are assigned a `VMSharedTypeIndex`. This allows type checks to be a simple integer comparison at runtime [crates/wasmtime/src/runtime/type_registry.rs:40-41]().
3.  **Recursion Groups**: The registry manages lifetimes of "recursion groups" to handle cyclic type dependencies introduced by the GC proposal [crates/wasmtime/src/runtime/type_registry.rs:70-82]().

Sources: [crates/wasmtime/src/runtime/type_registry.rs:1-11](), [crates/wasmtime/src/runtime/type_registry.rs:33-82](), [crates/wasmtime/src/runtime/type_registry.rs:118-150]()

---

## Implementation Summary

| Component | Responsibility | Key Files |
|-----------|----------------|-----------|
| `Linker<T>` | Name-based definition registry and resolution orchestrator. | [crates/wasmtime/src/runtime/linker.rs]() |
| `TypeRegistry` | Canonicalizing types across modules for fast comparison. | [crates/wasmtime/src/runtime/type_registry.rs]() |
| `matching` | Logic for validating if a provided `Extern` matches an `ImportType`. | [crates/wasmtime/src/runtime/types/matching.rs]() |
| `InstancePre` | Optimized template for repeated instantiation. | [crates/wasmtime/src/runtime/instance.rs]() |
| `Instance` | Low-level runtime representation of an instantiated module. | [crates/wasmtime/src/runtime/vm/instance.rs]() |

Sources: [crates/wasmtime/src/runtime/linker.rs:84-91](), [crates/wasmtime/src/runtime/type_registry.rs:90-97](), [crates/wasmtime/src/runtime/vm/instance.rs:91-151]()

---

# Page: Stack Switching

# Stack Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/alias_region.rs](crates/cranelift/src/alias_region.rs)
- [crates/cranelift/src/bounds_checks.rs](crates/cranelift/src/bounds_checks.rs)
- [crates/cranelift/src/compiler.rs](crates/cranelift/src/compiler.rs)
- [crates/cranelift/src/debug.rs](crates/cranelift/src/debug.rs)
- [crates/cranelift/src/func_environ.rs](crates/cranelift/src/func_environ.rs)
- [crates/cranelift/src/func_environ/gc.rs](crates/cranelift/src/func_environ/gc.rs)
- [crates/cranelift/src/func_environ/stack_switching/control_effect.rs](crates/cranelift/src/func_environ/stack_switching/control_effect.rs)
- [crates/cranelift/src/func_environ/stack_switching/instructions.rs](crates/cranelift/src/func_environ/stack_switching/instructions.rs)
- [crates/cranelift/src/lib.rs](crates/cranelift/src/lib.rs)
- [crates/cranelift/src/obj.rs](crates/cranelift/src/obj.rs)
- [crates/cranelift/src/translate/code_translator.rs](crates/cranelift/src/translate/code_translator.rs)
- [crates/cranelift/src/translate/func_translator.rs](crates/cranelift/src/translate/func_translator.rs)
- [crates/environ/src/builtin.rs](crates/environ/src/builtin.rs)
- [crates/environ/src/component/vmcomponent_offsets.rs](crates/environ/src/component/vmcomponent_offsets.rs)
- [crates/environ/src/stack_switching.rs](crates/environ/src/stack_switching.rs)
- [crates/environ/src/vmoffsets.rs](crates/environ/src/vmoffsets.rs)
- [crates/environ/src/vmtypes.rs](crates/environ/src/vmtypes.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching.rs](crates/wasmtime/src/runtime/vm/stack_switching.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/dummy.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack/dummy.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix/x86_64.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack/unix/x86_64.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/miri/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/machports.rs](crates/wasmtime/src/runtime/vm/sys/unix/machports.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs](crates/wasmtime/src/runtime/vm/sys/unix/signals.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/unix/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/unwind.rs](crates/wasmtime/src/runtime/vm/sys/unix/unwind.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/windows/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/vectored_exceptions.rs](crates/wasmtime/src/runtime/vm/sys/windows/vectored_exceptions.rs)
- [crates/wasmtime/src/runtime/vm/vmcontext.rs](crates/wasmtime/src/runtime/vm/vmcontext.rs)
- [tests/all/tags.rs](tests/all/tags.rs)
- [tests/disas/stack-switching/resume-suspend-data-passing.wat](tests/disas/stack-switching/resume-suspend-data-passing.wat)
- [tests/disas/stack-switching/resume-suspend.wat](tests/disas/stack-switching/resume-suspend.wat)
- [tests/disas/stack-switching/symmetric-switch.wat](tests/disas/stack-switching/symmetric-switch.wat)

</details>



This page details Wasmtime's implementation of the WebAssembly Stack Switching proposal. It covers the core concepts of continuation objects (`VMContRef`/`VMContObj`), the mechanics of resuming and suspending execution, how control effects are handled, and the platform-specific management of continuation stacks.

## Continuation Objects: `VMContRef` and `VMContObj`

The WebAssembly Stack Switching proposal introduces the concept of continuations, which allow a running computation to be suspended and resumed later. In Wasmtime, these continuations are represented by two primary VM-level objects: `VMContRef` and `VMContObj`.

A `VMContRef` [crates/environ/src/vmtypes.rs:1000-1000]() is a reference to a continuation. It's essentially a pointer to a `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000](), which holds the actual state of a suspended computation. `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000]() encapsulates the execution stack, the program counter, and other necessary registers to resume execution.

The `VMContRef` [crates/environ/src/vmtypes.rs:1000-1000]() is a `VmSafe` [crates/wasmtime/src/runtime/vm/vmcontext.rs:201-201]() type, meaning it can be safely passed to JIT code. It contains a pointer to the `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000]() and a `VMHostArray` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() for argument/return value passing.

```mermaid
graph TD
    A[Wasm Module] --> B{Stack Switching Instruction};
    B -- Suspend --> C[VMContRef];
    C -- Points to --> D[VMContObj];
    D -- Contains --> E[VMContinuationStack];
    D -- Contains --> F[Saved Registers];
    D -- Contains --> G[VMHostArray];
    C -- Resume --> B;
    G -- Used for --> H[Argument/Return Value Passing];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#bbf,stroke:#333,stroke-width:2px;
    style D fill:#ccf,stroke:#333,stroke-width:2px;
    style E fill:#ddf,stroke:#333,stroke-width:2px;
    style F fill:#ddf,stroke:#333,stroke-width:2px;
    style G fill:#ddf,stroke:#333,stroke-width:2px;
    style H fill:#eee,stroke:#333,stroke-width:1px;
```
**Diagram: Continuation Object Relationship**
Sources:
- [crates/environ/src/vmtypes.rs:1000-1000]()
- [crates/wasmtime/src/runtime/vm/vmcontext.rs:201-201]()
- [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]()

The `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000]() itself is a `#[repr(C)]` [crates/environ/src/vmtypes.rs:1000-1000]() struct that holds:
* `stack`: A `VMContinuationStack` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() representing the execution stack.
* `caller_vmctx`: A pointer to the `VMContext` [crates/wasmtime/src/runtime/vm/vmcontext.rs:10-10]() of the caller.
* `func_ref`: A `VMFuncRef` [crates/wasmtime/src/runtime/vm/vmcontext.rs:73-73]() pointing to the function to be executed upon resume.
* `args`: A `VMHostArray` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() for passing arguments and return values.
* `consumed`: A boolean flag indicating if the continuation has been consumed.

Sources:
- [crates/environ/src/vmtypes.rs:1000-1000]()
- [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]()
- [crates/wasmtime/src/runtime/vm/vmcontext.rs:10-10]()
- [crates/wasmtime/src/runtime/vm/vmcontext.rs:73-73]()

## Resume and Suspend Mechanics

Stack switching involves two primary operations: `suspend` and `resume`. These operations are implemented as Cranelift built-in functions [crates/cranelift/src/func_environ.rs:73-73]() that manipulate the execution stack and register state.

### Suspend
When a Wasm module executes a `suspend` instruction, the current execution state (program counter, stack pointer, base pointer, and other registers) is saved into a `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000](). The execution then returns to the caller of the `resume` operation that initiated the current continuation.

The `suspend` operation is handled by the `suspend` builtin function [crates/environ/src/builtin.rs:145-145](). This function takes the `VMContext` [crates/wasmtime/src/runtime/vm/vmcontext.rs:10-10]() and the `VMContRef` [crates/environ/src/vmtypes.rs:1000-1000]() as arguments. It saves the current CPU state into the `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000]() associated with the `VMContRef` [crates/environ/src/vmtypes.rs:1000-1000]() and then performs a stack switch to return control to the parent continuation.

### Resume
The `resume` operation takes a `VMContRef` [crates/environ/src/vmtypes.rs:1000-1000]() and restores the saved execution state from its associated `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000](). This effectively jumps back into the suspended computation at the point where it was suspended.

The `resume` operation is handled by the `resume` builtin function [crates/environ/src/builtin.rs:145-145](). This function takes the `VMContext` [crates/wasmtime/src/runtime/vm/vmcontext.rs:10-10]() and the `VMContRef` [crates/environ/src/vmtypes.rs:1000-1000]() as arguments. It loads the saved CPU state from the `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000]() and performs a stack switch to transfer control to the continuation.

The actual stack switching is performed by platform-specific assembly code, typically using instructions like `swapcontext` or similar mechanisms on Unix-like systems [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:1-60]().

```mermaid
graph TD
    A[Wasm Function Call] --> B{Execution};
    B -- "Wasm `suspend` instruction" --> C[Save Current State to VMContObj];
    C --> D[Switch to Parent Stack];
    D --> E[Return from `resume` call];

    F[Host Calls `resume` with VMContRef] --> G[Load State from VMContObj];
    G --> H[Switch to Continuation Stack];
    H --> I[Resume Wasm Execution];
    I -- "Wasm `suspend` instruction" --> C;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#bbf,stroke:#333,stroke-width:2px;
    style D fill:#ccf,stroke:#333,stroke-width:2px;
    style E fill:#ddf,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#bbf,stroke:#333,stroke-width:2px;
    style H fill:#ccf,stroke:#333,stroke-width:2px;
    style I fill:#f9f,stroke:#333,stroke-width:2px;
```
**Diagram: Suspend and Resume Flow**
Sources:
- [crates/environ/src/builtin.rs:145-145]()
- [crates/cranelift/src/func_environ.rs:73-73]()
- [crates/environ/src/vmtypes.rs:1000-1000]()
- [crates/wasmtime/src/runtime/vm/vmcontext.rs:10-10]()
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:1-60]()

## Control Effects

The stack switching proposal introduces "control effects" which are mechanisms to interact with the host environment during continuation operations. These are typically implemented as special host calls or intrinsics.

Wasmtime uses a `VMHostArray` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() within the `VMContObj` [crates/environ/src/vmtypes.rs:1000-1000]() to pass arguments and return values between the Wasm module and the host during `suspend` and `resume` operations. This array acts as a shared buffer.

The `VMHostArray` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() is a `#[repr(C)]` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() struct containing:
* `data`: A pointer to the raw `ValRaw` [crates/wasmtime/src/runtime/vm/vmcontext.rs:48-48]() buffer.
* `len`: The current number of elements in the buffer.
* `capacity`: The maximum number of elements the buffer can hold.

The `VMHostArray` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() is initialized with a `capacity` equal to the maximum of the function's parameters and return values [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:197-200]().

Sources:
- [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]()
- [crates/environ/src/vmtypes.rs:1000-1000]()
- [crates/wasmtime/src/runtime/vm/vmcontext.rs:48-48]()
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:197-200]()

## Platform-Specific Stack Management

The management of continuation stacks is highly platform-dependent. Wasmtime provides implementations for Unix-like systems (Linux, macOS) and Windows.

### Unix-like Systems

On Unix-like systems, continuation stacks are managed using `mmap` [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:101-107]() to allocate memory. A guard page is typically placed at the bottom of the stack to detect stack overflows [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:101-107]().

The `VMContinuationStack` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() struct on Unix contains:
* `top`: A pointer to the top of the stack.
* `len`: The total length of the allocated stack memory.
* `allocator`: An enum indicating whether the stack was allocated via `mmap` or is custom.

The stack layout is carefully designed to ensure proper saving and restoring of registers (RIP, RBP, RSP) and to accommodate the `VMHostArray` [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]() for argument passing [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:1-60]().

Signal handlers are used to catch traps (e.g., `SIGSEGV`, `SIGBUS`, `SIGILL`, `SIGFPE`) that might occur during Wasm execution, including stack overflows [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:131-142]().

```mermaid
graph TD
    A[VMContinuationStack] --> B{top: *mut u8};
    A --> C{len: usize};
    A --> D{allocator: Allocator};

    subgraph "Stack Layout (Unix)"
        E["0xB000 +-----------------------+   <- top"]
        F["| saved RIP             |"]
        G["0xAfe8 +-----------------------+   <- control context start"]
        H["| args_capacity         |"]
        I["| args buffer           |"]
        J["0xAfc0 +-----------------------+   <- usable stack space"]
        K["|                       |"]
        L["0x1000 +-----------------------+"]
        M["| guard page            |"]
        N["0x0000 +-----------------------+"]
    end

    E -- "Points to" --> B;
    J -- "Contains" --> G;
    I -- "Used by" --> VMHostArray;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ddf,stroke:#333,stroke-width:1px;
    style C fill:#ddf,stroke:#333,stroke-width:1px;
    style D fill:#ddf,stroke:#333,stroke-width:1px;
    style E fill:#eee,stroke:#333,stroke-width:1px;
    style F fill:#eee,stroke:#333,stroke-width:1px;
    style G fill:#eee,stroke:#333,stroke-width:1px;
    style H fill:#eee,stroke:#333,stroke-width:1px;
    style I fill:#eee,stroke:#333,stroke-width:1px;
    style J fill:#eee,stroke:#333,stroke-width:1px;
    style K fill:#eee,stroke:#333,stroke-width:1px;
    style L fill:#eee,stroke:#333,stroke-width:1px;
    style M fill:#eee,stroke:#333,stroke-width:1px;
    style N fill:#eee,stroke:#333,stroke-width:1px;
```
**Diagram: Unix Stack Management**
Sources:
- [crates/wasmtime/src/runtime/vm/stack_switching.rs:100-100]()
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:1-60]()
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs:101-107]()
- [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:131-142]()

### Windows

On Windows, stack management for continuations involves similar principles but uses Windows-specific APIs for memory allocation and trap handling. Vectored Exception Handling (VEH) is used to catch exceptions like access violations [crates/wasmtime/src/runtime/vm/sys/windows/vectored_exceptions.rs:1-1]().

Sources:
- [crates/wasmtime/src/runtime/vm/sys/windows/vectored_exceptions.rs:1-1]()

### Miri and Custom Environments

For environments like Miri (Rust's interpreter for checking undefined behavior) or custom embedded platforms, specialized trap handlers and stack management strategies are employed [crates/wasmtime/src/runtime/vm/sys/miri/traphandlers.rs:1-1](), [crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs:1-1](). These often involve simpler or mocked implementations suitable for their specific constraints.

Sources:
- [crates/wasmtime/src/runtime/vm/sys/miri/traphandlers.rs:1-1]()
- [crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs:1-1]()

---

# Page: Wasmtime CLI

# Wasmtime CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/assembler-x64/meta/src/dsl/features.rs](cranelift/assembler-x64/meta/src/dsl/features.rs)
- [cranelift/assembler-x64/meta/src/instructions/pma.rs](cranelift/assembler-x64/meta/src/instructions/pma.rs)
- [cranelift/codegen/meta/src/isa/x86.rs](cranelift/codegen/meta/src/isa/x86.rs)
- [cranelift/codegen/meta/src/shared/settings.rs](cranelift/codegen/meta/src/shared/settings.rs)
- [cranelift/codegen/src/isa/call_conv.rs](cranelift/codegen/src/isa/call_conv.rs)
- [cranelift/codegen/src/settings.rs](cranelift/codegen/src/settings.rs)
- [cranelift/filetests/README.md](cranelift/filetests/README.md)
- [cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif](cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif)
- [cranelift/native/src/lib.rs](cranelift/native/src/lib.rs)
- [crates/cli-flags/Cargo.toml](crates/cli-flags/Cargo.toml)
- [crates/cli-flags/src/lib.rs](crates/cli-flags/src/lib.rs)
- [crates/cli-flags/src/opt.rs](crates/cli-flags/src/opt.rs)
- [crates/environ/src/tunables.rs](crates/environ/src/tunables.rs)
- [crates/fuzzing/src/generators/config.rs](crates/fuzzing/src/generators/config.rs)
- [crates/fuzzing/src/generators/memory.rs](crates/fuzzing/src/generators/memory.rs)
- [crates/wasi-http/tests/all/main.rs](crates/wasi-http/tests/all/main.rs)
- [crates/wasmtime/src/config.rs](crates/wasmtime/src/config.rs)
- [crates/wasmtime/src/engine.rs](crates/wasmtime/src/engine.rs)
- [crates/wasmtime/src/engine/serialization.rs](crates/wasmtime/src/engine/serialization.rs)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cli-install.md](docs/cli-install.md)
- [docs/cli-logging.md](docs/cli-logging.md)
- [docs/cli-options.md](docs/cli-options.md)
- [docs/cli.md](docs/cli.md)
- [docs/contributing-architecture.md](docs/contributing-architecture.md)
- [docs/contributing-testing.md](docs/contributing-testing.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/examples-profiling-guest.md](docs/examples-profiling-guest.md)
- [docs/examples-profiling.md](docs/examples-profiling.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/lang.md](docs/lang.md)
- [docs/security.md](docs/security.md)
- [src/bin/wasmtime.rs](src/bin/wasmtime.rs)
- [src/commands.rs](src/commands.rs)
- [src/commands/run.rs](src/commands/run.rs)
- [src/commands/serve.rs](src/commands/serve.rs)
- [src/common.rs](src/common.rs)
- [tests/all/cli_tests.rs](tests/all/cli_tests.rs)

</details>



## Purpose and Scope

The Wasmtime CLI provides a command-line interface for executing, compiling, and analyzing WebAssembly modules and components. It serves as the primary user-facing tool for interacting with the Wasmtime runtime and is implemented in the `wasmtime-cli` crate. [src/bin/wasmtime.rs:1-7]()

This page provides an overview of the CLI's architecture, command structure, and configuration system. For detailed information about individual commands, see [CLI Commands](#3.1). For configuration options and the option merging system, see [Configuration System](#3.2).

Sources: [src/bin/wasmtime.rs:1-7](), [src/bin/wasmtime.rs:9-36]()

## CLI Architecture

The Wasmtime CLI is organized around a set of subcommands, each responsible for a specific workflow. The architecture follows a pattern where each command is implemented as a separate module with its own configuration and execution logic.

### Command Structure

```mermaid
graph TB
    CLI["Wasmtime Entry Point<br/>src/bin/wasmtime.rs"]
    
    subgraph "Commands (src/commands/)"
        Run["RunCommand<br/>run.rs"]
        Serve["ServeCommand<br/>serve.rs"]
        Compile["CompileCommand<br/>compile.rs"]
        Wast["WastCommand<br/>wast.rs"]
        Explore["ExploreCommand<br/>explore.rs"]
        Objdump["ObjdumpCommand<br/>objdump.rs"]
    end
    
    subgraph "Common Infrastructure"
        CommonOpts["CommonOptions<br/>crates/cli-flags/src/lib.rs"]
        RunCommon["RunCommon<br/>src/common.rs"]
        OptGroups["Option Groups<br/>-O, -W, -C, -S, -D"]
    end
    
    subgraph "Runtime Integration"
        Engine["wasmtime::Engine"]
        Store["wasmtime::Store"]
        Module["wasmtime::Module/Component"]
        Linker["wasmtime::Linker"]
    end
    
    CLI --> Run
    CLI --> Serve
    CLI --> Compile
    CLI --> Wast
    CLI --> Explore
    CLI --> Objdump
    
    Run --> RunCommon
    Serve --> RunCommon
    RunCommon --> CommonOpts
    Compile --> CommonOpts
    Wast --> CommonOpts
    Explore --> CommonOpts
    
    CommonOpts --> OptGroups
    
    Run --> Engine
    Run --> Store
    Run --> Module
    
    Serve --> Engine
    Serve --> Store
    Serve --> Module
    
    Compile --> Engine
```

**Figure 1: CLI Command Architecture**

The CLI implements several primary commands defined in the `Subcommand` enum [src/bin/wasmtime.rs:55-99]():

| Command | Purpose | Primary Source File |
|---------|---------|-------------------|
| `run` | Execute WebAssembly modules or components | [src/commands/run.rs:40-87]() |
| `serve` | Run HTTP server with WASI HTTP components | [src/commands/serve.rs:104-169]() |
| `compile` | AOT compile modules to `.cwasm` format | [src/bin/wasmtime.rs:65-67]() |
| `wast` | Run WebAssembly test scripts | [src/bin/wasmtime.rs:81-83]() |
| `explore` | Analyze compilation output | [src/bin/wasmtime.rs:69-71]() |
| `objdump` | Inspect `.cwasm` binary files | [src/bin/wasmtime.rs:89-91]() |

Sources: [src/bin/wasmtime.rs:55-99](), [src/commands/run.rs:1-10](), [src/commands/serve.rs:1-10]()

### Command Implementation Pattern

Each command follows a consistent pattern using the `clap` parser framework:

```mermaid
graph LR
    Parse["Command Struct<br/>#[derive(Parser)]"]
    Execute["execute() method"]
    Config["Create wasmtime::Config"]
    Engine["Create wasmtime::Engine"]
    Run["Execute Workflow"]
    
    Parse --> Execute
    Execute --> Config
    Config --> Engine
    Engine --> Run
```

**Figure 2: Command Execution Pattern**

All commands:
1. Define a struct with `#[derive(Parser)]` for argument parsing [src/commands/run.rs:39-40]().
2. Include a `RunCommon` or `CommonOptions` field for shared configuration [src/commands/run.rs:41-43]().
3. Implement an `execute()` method that returns `wasmtime::Result<()>` [src/bin/wasmtime.rs:103-144]().
4. Call `common.init_logging()` early in execution to setup tracing [src/commands/serve.rs:174-174]().
5. Create an `Engine` from the generated configuration [crates/wasmtime/src/engine.rs:107-108]().

Sources: [src/commands/run.rs:89-91](), [src/commands/serve.rs:171-207](), [crates/wasmtime/src/engine.rs:91-108]()

## Configuration System Overview

The CLI uses a hierarchical configuration system based on **option groups** that can be specified via command-line flags or TOML configuration files.

### Configuration Flow

```mermaid
graph TB
    CLI_Args["CLI Arguments<br/>-O, -W, -C, -S, -D flags"]
    TOML["TOML Config File<br/>serde::Deserialize"]
    Defaults["Default Values"]
    
    Parse["Option Parsing<br/>wasmtime_option_group! macro"]
    
    CommonOpts["CommonOptions Struct<br/>crates/cli-flags/src/lib.rs"]
    
    subgraph "Option Groups"
        Optimize["OptimizeOptions<br/>-O flags"]
        Codegen["CodegenOptions<br/>-C flags"]
        Debug["DebugOptions<br/>-D flags"]
        Wasm["WasmOptions<br/>-W flags"]
        Wasi["WasiOptions<br/>-S flags"]
    end
    
    Config["wasmtime::Config"]
    Engine["wasmtime::Engine"]
    
    CLI_Args --> Parse
    TOML --> Parse
    Defaults --> Parse
    
    Parse --> CommonOpts
    
    CommonOpts --> Optimize
    CommonOpts --> Codegen
    CommonOpts --> Debug
    CommonOpts --> Wasm
    CommonOpts --> Wasi
    
    Optimize --> Config
    Codegen --> Config
    Debug --> Config
    Wasm --> Config
    Wasi --> Config
    
    Config --> Engine
```

**Figure 3: Configuration Flow**

The configuration system uses the `wasmtime_option_group!` macro to define structs for each option category [crates/cli-flags/src/lib.rs:49-49]():

- **Option prefixes**: `-O` (optimize), `-C` (codegen), `-W` (wasm features), `-S` (WASI), `-D` (debug).
- **TOML support**: Options can be deserialized from TOML using `serde` [crates/cli-flags/src/lib.rs:5-7]().
- **Structure**: The `OptimizeOptions` struct handles settings like `opt_level`, `pooling_allocator`, and memory reservation [crates/cli-flags/src/lib.rs:50-103]().

Sources: [crates/cli-flags/src/lib.rs:1-13](), [crates/cli-flags/src/lib.rs:49-167]()

## Runtime Integration

The CLI bridges user-facing commands to the Wasmtime runtime core by translating CLI flags into `wasmtime::Config` and managing the `wasmtime::Store` lifecycle.

### Host State and Contexts

The CLI defines a `Host` structure (found in `serve.rs` and `run.rs` implementations) that implements the required traits for WASI support:

```mermaid
graph TB
    Host["Host Struct<br/>src/commands/serve.rs"]
    
    subgraph "WASI Support"
        WasiCtx["ctx: wasmtime_wasi::WasiCtx"]
        Table["table: ResourceTable"]
    end
    
    subgraph "Extensions"
        HTTP["http: WasiHttpCtx"]
        NN["nn: Option<WasiNnCtx>"]
        KV["wasi_keyvalue: Option<WasiKeyValueCtx>"]
    end
    
    Traits["Implemented Traits"]
    
    subgraph "Trait Implementations"
        WasiView["wasmtime_wasi::WasiView"]
        HttpView["wasmtime_wasi_http::WasiHttpView"]
    end
    
    Host --> WasiCtx
    Host --> Table
    Host --> HTTP
    Host --> NN
    Host --> KV
    
    Host --> Traits
    Traits --> WasiView
    Traits --> HttpView
```

**Figure 4: Host State Structure**

The `Host` struct in the `serve` command serves as the state for the `wasmtime::Store` [src/commands/serve.rs:51-72](). It implements `WasiView` [src/commands/serve.rs:74-81]() and `WasiHttpView` [src/commands/serve.rs:83-91]() to provide access to the underlying WASI and HTTP contexts.

Sources: [src/commands/serve.rs:51-91](), [src/commands/run.rs:19-28]()

### Execute and Run Workflows

The `RunCommand` handles the execution of modules, including function invocation via the `--invoke` flag [src/commands/run.rs:56-57](). It supports:
- **WASI CLI Arguments**: Passed via trailing positional arguments `module_and_args` [src/commands/run.rs:85-86]().
- **Debugger Integration**: Can launch a side-car debugger component via `debugger_run` [src/commands/run.rs:99-159]().
- **Resource Limiting**: Configures `StoreLimits` to bound memory and table growth during execution [src/commands/run.rs:16-18]().

Sources: [src/commands/run.rs:40-87](), [src/commands/run.rs:99-182](), [tests/all/cli_tests.rs:59-71]()

## Summary

The Wasmtime CLI is a modular tool built on `clap` that maps complex runtime configurations to a user-friendly command interface. It handles everything from simple module execution to complex AOT compilation and HTTP proxy serving, with a unified configuration system defined in `crates/cli-flags`.

For detailed information about individual commands, see [CLI Commands](#3.1). For the configuration system internals, see [Configuration System](#3.2).

Sources: [src/bin/wasmtime.rs:1-180](), [crates/cli-flags/src/lib.rs:1-16](), [crates/wasmtime/src/config.rs:140-159]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/assembler-x64/meta/src/dsl/features.rs](cranelift/assembler-x64/meta/src/dsl/features.rs)
- [cranelift/assembler-x64/meta/src/instructions/pma.rs](cranelift/assembler-x64/meta/src/instructions/pma.rs)
- [cranelift/codegen/meta/src/isa/x86.rs](cranelift/codegen/meta/src/isa/x86.rs)
- [cranelift/codegen/meta/src/shared/settings.rs](cranelift/codegen/meta/src/shared/settings.rs)
- [cranelift/codegen/src/isa/call_conv.rs](cranelift/codegen/src/isa/call_conv.rs)
- [cranelift/codegen/src/settings.rs](cranelift/codegen/src/settings.rs)
- [cranelift/filetests/filetests/isa/aarch64/amode-shared-base.clif](cranelift/filetests/filetests/isa/aarch64/amode-shared-base.clif)
- [cranelift/filetests/filetests/isa/aarch64/amodes.clif](cranelift/filetests/filetests/isa/aarch64/amodes.clif)
- [cranelift/filetests/filetests/isa/pulley64/trap_blocks_are_cold.clif](cranelift/filetests/filetests/isa/pulley64/trap_blocks_are_cold.clif)
- [cranelift/filetests/filetests/runtests/amode-shared-base.clif](cranelift/filetests/filetests/runtests/amode-shared-base.clif)
- [cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif](cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif)
- [cranelift/native/src/lib.rs](cranelift/native/src/lib.rs)
- [crates/cli-flags/Cargo.toml](crates/cli-flags/Cargo.toml)
- [crates/cli-flags/src/lib.rs](crates/cli-flags/src/lib.rs)
- [crates/cli-flags/src/opt.rs](crates/cli-flags/src/opt.rs)
- [crates/environ/src/tunables.rs](crates/environ/src/tunables.rs)
- [crates/fuzzing/Cargo.toml](crates/fuzzing/Cargo.toml)
- [crates/fuzzing/src/generators.rs](crates/fuzzing/src/generators.rs)
- [crates/fuzzing/src/generators/config.rs](crates/fuzzing/src/generators/config.rs)
- [crates/fuzzing/src/generators/memory.rs](crates/fuzzing/src/generators/memory.rs)
- [crates/fuzzing/src/lib.rs](crates/fuzzing/src/lib.rs)
- [crates/fuzzing/src/oracles.rs](crates/fuzzing/src/oracles.rs)
- [crates/fuzzing/src/oracles/dummy.rs](crates/fuzzing/src/oracles/dummy.rs)
- [crates/wasi-http/tests/all/main.rs](crates/wasi-http/tests/all/main.rs)
- [crates/wasmtime/src/config.rs](crates/wasmtime/src/config.rs)
- [crates/wasmtime/src/engine.rs](crates/wasmtime/src/engine.rs)
- [crates/wasmtime/src/engine/serialization.rs](crates/wasmtime/src/engine/serialization.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/spectest.rs](crates/wast/src/spectest.rs)
- [crates/wast/src/wast.rs](crates/wast/src/wast.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/fuzz_targets/compile.rs](fuzz/fuzz_targets/compile.rs)
- [fuzz/fuzz_targets/instantiate-many.rs](fuzz/fuzz_targets/instantiate-many.rs)
- [fuzz/fuzz_targets/instantiate.rs](fuzz/fuzz_targets/instantiate.rs)
- [src/bin/wasmtime.rs](src/bin/wasmtime.rs)
- [src/commands.rs](src/commands.rs)
- [src/commands/compile.rs](src/commands/compile.rs)
- [src/commands/objdump.rs](src/commands/objdump.rs)
- [src/commands/run.rs](src/commands/run.rs)
- [src/commands/serve.rs](src/commands/serve.rs)
- [src/commands/wast.rs](src/commands/wast.rs)
- [src/common.rs](src/common.rs)
- [tests/all/cli_tests.rs](tests/all/cli_tests.rs)
- [tests/disas.rs](tests/disas.rs)
- [tests/disas/debug-exceptions.wat](tests/disas/debug-exceptions.wat)
- [tests/disas/exceptions.wat](tests/disas/exceptions.wat)
- [tests/disas/gc/issue-11753.wat](tests/disas/gc/issue-11753.wat)
- [tests/disas/gc/struct-new-stack-map.wat](tests/disas/gc/struct-new-stack-map.wat)
- [tests/disas/load-store/aarch64/load_store_dynamic_kind_i32_index_0_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_dynamic_kind_i32_index_0_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/load-store/aarch64/load_store_dynamic_kind_i32_index_0xffffffff_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_dynamic_kind_i32_index_0xffffffff_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/load-store/aarch64/load_store_dynamic_kind_i64_index_0_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_dynamic_kind_i64_index_0_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/load-store/aarch64/load_store_dynamic_kind_i64_index_0xffffffff_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_dynamic_kind_i64_index_0xffffffff_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/load-store/aarch64/load_store_static_kind_i32_index_0_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_static_kind_i32_index_0_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/load-store/aarch64/load_store_static_kind_i64_index_0_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_static_kind_i64_index_0_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/load-store/aarch64/load_store_static_kind_i64_index_0xffffffff_guard_no_spectre_i32_access_0x1000_offset.wat](tests/disas/load-store/aarch64/load_store_static_kind_i64_index_0xffffffff_guard_no_spectre_i32_access_0x1000_offset.wat)
- [tests/disas/trunc.wat](tests/disas/trunc.wat)
- [tests/disas/trunc32.wat](tests/disas/trunc32.wat)
- [tests/wast.rs](tests/wast.rs)

</details>



This document describes the command-line interface (CLI) commands provided by the `wasmtime` executable. The CLI is the primary user-facing interface for executing WebAssembly modules and components, compiling modules ahead-of-time, serving HTTP-based components, and testing WebAssembly code.

For information about the underlying runtime architecture that these commands utilize, see [Wasmtime Runtime Architecture](#2). For configuration options shared across commands, see [Configuration System](#3.2).

## Overview

The Wasmtime CLI provides five primary commands, each implemented in a dedicated module within `src/commands/`:

| Command | Purpose | Primary Use Case |
|---------|---------|-----------------|
| `run` | Execute WebAssembly modules/components | Development, testing, production execution |
| `serve` | Run HTTP server with wasi-http components | Serverless functions, HTTP microservices |
| `compile` | AOT compile to `.cwasm` format | Pre-compilation for faster startup |
| `wast` | Execute WebAssembly test scripts | Spec compliance testing |
| `explore` | Generate compilation analysis HTML | Debugging, performance analysis |
| `objdump` | Inspect `.cwasm` binary artifacts | Debugging AOT artifacts |

All commands share a common configuration system built on top of `clap` for argument parsing and support option groups (`-O`, `-C`, `-W`, `-S`, `-D`) for fine-grained control.

**Sources:** [src/bin/wasmtime.rs:56-99](), [src/commands/run.rs:44-81](), [src/commands/serve.rs:113-161](), [src/commands/compile.rs:32-48]()

## Command Architecture

```mermaid
graph TB
    CLI["wasmtime CLI<br/>src/bin/wasmtime.rs"]
    
    subgraph Commands ["Subcommands"]
        RunCmd["RunCommand<br/>src/commands/run.rs"]
        ServeCmd["ServeCommand<br/>src/commands/serve.rs"]
        CompileCmd["CompileCommand<br/>src/commands/compile.rs"]
        WastCmd["WastCommand<br/>src/commands/wast.rs"]
        ExploreCmd["ExploreCommand<br/>src/commands/explore.rs"]
        ObjdumpCmd["ObjdumpCommand<br/>src/commands/objdump.rs"]
    end
    
    subgraph "Common Infrastructure"
        CommonOpts["CommonOptions<br/>crates/cli-flags/src/lib.rs"]
        RunCommon["RunCommon<br/>src/common.rs"]
        OptGroups["Option Groups<br/>Optimize, Codegen, Wasm, Wasi, Debug"]
    end
    
    subgraph "Core Runtime Entities"
        Engine["Engine<br/>wasmtime::Engine"]
        Store["Store<br/>wasmtime::Store"]
        Module["Module/Component<br/>wasmtime::Module"]
        Linker["Linker<br/>wasmtime::Linker"]
    end
    
    CLI --> RunCmd
    CLI --> ServeCmd
    CLI --> CompileCmd
    CLI --> WastCmd
    CLI --> ExploreCmd
    CLI --> ObjdumpCmd
    
    RunCmd --> RunCommon
    ServeCmd --> RunCommon
    RunCmd --> CommonOpts
    ServeCmd --> CommonOpts
    CompileCmd --> CommonOpts
    WastCmd --> CommonOpts
    ExploreCmd --> CommonOpts
    
    CommonOpts --> OptGroups
    
    RunCmd --> Engine
    RunCmd --> Store
    RunCmd --> Module
    RunCmd --> Linker
    
    ServeCmd --> Engine
    ServeCmd --> Store
    ServeCmd --> Module
    ServeCmd --> Linker
    
    CompileCmd --> Engine
```

**Diagram: Wasmtime CLI Command Structure**

This diagram shows how CLI commands are organized and their relationships to the core runtime. Each command implements a `Parser`-derived struct using `clap` and an `execute()` method.

**Sources:** [src/bin/wasmtime.rs:37-48](), [src/commands/run.rs:44-81](), [src/commands/serve.rs:113-161](), [src/commands/compile.rs:32-48](), [crates/cli-flags/src/lib.rs:551-583]()

## Run Command

The `RunCommand` struct in [src/commands/run.rs:44-81]() executes WebAssembly modules or components with full WASI support. It handles both core modules and Component Model components.

### Key Fields

```mermaid
graph LR
    subgraph "RunCommand Structure"
        RC["RunCommand"]
        
        Run["run: RunCommon<br/>Common execution options"]
        Invoke["invoke: Option&lt;String&gt;<br/>Function name to call"]
        Preloads["preloads: Preloads<br/>Preloaded modules"]
        Argv0["argv0: Option&lt;String&gt;<br/>Override argv[0]"]
        ModBytes["module_bytes: Option&lt;&'static [u8]&gt;<br/>Override module bytes (internal)"]
        ModArgs["module_and_args: Vec&lt;OsString&gt;<br/>Module path + arguments"]
    end
    
    RC --> Run
    RC --> Invoke
    RC --> Preloads
    RC --> Argv0
    RC --> ModBytes
    RC --> ModArgs
    
    Run --> CommonOpts["CommonOptions<br/>Configuration flags"]
    Run --> Profile["profile: Option&lt;Profile&gt;<br/>Native/Guest profiling"]
    Run --> Dirs["dirs: Vec&lt;(String, String)&gt;<br/>Host directory mappings"]
    Run --> Vars["vars: Vec&lt;(String, Option&lt;String&gt;)&gt;<br/>Environment variables"]
```

**Diagram: RunCommand Data Structure**

**Sources:** [src/commands/run.rs:44-81](), [src/common.rs:50-113]()

### Execution Flow

The `RunCommand::execute` method orchestrates the setup and execution. If debugging is enabled via `-g` or `--gdbstub`, it may also launch a side-car debugger component [src/commands/run.rs:93-181]().

```mermaid
sequenceDiagram
    participant User
    participant RunCommand
    participant Engine
    participant Store
    participant Linker["Linker (Core/Component)"]
    participant Instance["Instance (Core/Component)"]
    
    User->>RunCommand: execute()
    RunCommand->>RunCommand: init_logging()
    RunCommand->>Engine: Engine::new(config)
    Note over Engine: Configure with<br/>CommonOptions
    RunCommand->>RunCommand: load_module()
    Note over RunCommand: Parse .wasm/.wat/.cwasm<br/>Returns RunTarget
    RunCommand->>Store: new Store(engine, Host)
    RunCommand->>Linker: Instantiate Linker
    RunCommand->>RunCommand: instantiate_and_run()
    RunCommand->>Linker: Define imports (WASI, preloads)
    RunCommand->>Instance: Linker::instantiate()
    RunCommand->>Instance: Call exported function (invoke or _start)
    Instance-->>User: Results/Exit code
```

**Diagram: Run Command Execution Sequence**

**Sources:** [src/commands/run.rs:219-321](), [src/commands/run.rs:341-410](), [src/common.rs:197-230]()

### Host Context and WASI

The `Host` struct (internal to `run.rs`) serves as the `T` in `Store<T>`. It holds all resource state required for WASI execution:

- **`WasiCtx`**: For standard I/O, file system access, and clocks [src/commands/run.rs:19-20]().
- **`WasiHttpCtx`**: State for the `wasi-http` proposal [src/commands/run.rs:25-26]().
- **`WasiNnCtx`**: State for the `wasi-nn` (neural network) proposal [src/commands/run.rs:28-29]().
- **`StoreLimits`**: Enforces memory and table growth limits [crates/fuzzing/src/oracles.rs:159-177]().

**Sources:** [src/commands/run.rs:19-20](), [src/commands/run.rs:25-26](), [src/commands/run.rs:28-29](), [crates/fuzzing/src/oracles.rs:159-177]()

## Serve Command

The `ServeCommand` [src/commands/serve.rs:113-161]() runs an HTTP server for `wasi-http` proxy components. It is built on top of `tokio` and `hyper`.

### Server Lifecycle

1. **Initialization**: Validates that `wasi-http` and `component-model` are enabled [src/commands/serve.rs:182-190]().
2. **Runtime Setup**: Starts a multi-threaded `tokio` runtime [src/commands/serve.rs:191-194]().
3. **Pre-instantiation**: Compiles the component once into a `ProxyPre` (WASIp2) or `ServicePre` (WASIp3) to optimize per-request instantiation [src/commands/serve.rs:32-34]().
4. **Accept Loop**: Binds to the specified `SocketAddr` and spawns a new task for each connection [src/commands/serve.rs:528-590]().

### Request Isolation

Each incoming HTTP request is handled by a fresh `Store<Host>`. Wasmtime can be configured to reuse instances across requests via `max_instance_reuse_count` to reduce overhead [src/commands/serve.rs:137-142]().

**Sources:** [src/commands/serve.rs:163-199](), [src/commands/serve.rs:212-324](), [src/commands/serve.rs:407-526](), [src/commands/serve.rs:32-34]()

## Compile Command

The `CompileCommand` [src/commands/compile.rs:32-48]() performs AOT compilation.

### Serialization Flow

The command uses `CodeBuilder` to handle the translation and serialization process:

1. **Load**: Reads the input file (supporting both binary `.wasm` and text `.wat`) [src/commands/compile.rs:81-82]().
2. **Compile**: Invokes `compile_module_serialized()` or `compile_component_serialized()` [src/commands/compile.rs:90-98]().
3. **Write**: Saves the resulting bytes to a `.cwasm` file [src/commands/compile.rs:99-100]().

**Sources:** [src/commands/compile.rs:52-104]()

## Objdump and Exploration

### Objdump Command
The `ObjdumpCommand` [src/commands/objdump.rs:10-26]() allows inspection of the ELF-based `.cwasm` format. It extracts and displays:
- Module metadata.
- Compiled machine code (disassembled).
- DWARF debug information (if present).

**Sources:** [src/commands/objdump.rs:10-26]()

### Explore Command
The `ExploreCommand` [src/commands/explore.rs:9-23]() generates an interactive HTML visualization of the compilation pipeline. It emits Cranelift IR (CLIF) and machine code, allowing developers to see how specific Wasm instructions are lowered to native code.

**Sources:** [src/commands/explore.rs:26-69](), [src/commands/compile.rs:57-70]()

## Wast Command

The `WastCommand` [src/commands/wast.rs:9-40]() is the driver for running WebAssembly spec tests.

- **`WastContext`**: Manages the execution of a single `.wast` file [crates/wast/src/wast.rs:17-39]().
- **Spectest Module**: Automatically registers the `spectest` host module, providing the imports expected by the spec test suite [crates/wast/src/spectest.rs:10-11]().
- **Shared Memory**: By default, it enables Wasm threads and shared memory to support the relevant spec tests [crates/fuzzing/src/generators/config.rs:133]().

**Sources:** [src/commands/wast.rs:9-40](), [crates/wast/src/wast.rs:17-39](), [crates/wast/src/spectest.rs:10-11](), [crates/fuzzing/src/generators/config.rs:133]()

## Configuration System (CLI Flags)

The CLI uses a tiered configuration system where flags are grouped into logical categories using the `wasmtime_option_group!` macro [crates/cli-flags/src/lib.rs:45]().

| Group | Prefix | Purpose | Code Entity |
|-------|--------|---------|-------------|
| **Optimize** | `-O` | Memory layout, pooling, and JIT levels | `OptimizeOptions` |
| **Codegen** | `-C` | Compiler backend (Cranelift/Winch), cache config | `CodegenOptions` |
| **Debug** | `-D` | Logging, coredumps, debug-info | `DebugOptions` |
| **Wasm** | `-W` | Wasm proposals (SIMD, GC, Component Model) | `WasmOptions` |
| **Wasi** | `-S` | WASI versions and environment permissions | `WasiOptions` |

### Option Merging Strategy
1. **Defaults**: Hardcoded defaults in the `wasmtime_option_group!` definitions.
2. **Config File**: Values loaded from a TOML file via `--config` [crates/cli-flags/src/lib.rs:651-666]().
3. **CLI Flags**: Explicit flags passed on the command line override all previous values [crates/cli-flags/src/lib.rs:668-804]().

**Sources:** [crates/cli-flags/src/lib.rs:45-517](), [crates/cli-flags/src/lib.rs:668-804]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/assembler-x64/meta/src/dsl/features.rs](cranelift/assembler-x64/meta/src/dsl/features.rs)
- [cranelift/assembler-x64/meta/src/instructions/pma.rs](cranelift/assembler-x64/meta/src/instructions/pma.rs)
- [cranelift/codegen/meta/src/isa/x86.rs](cranelift/codegen/meta/src/isa/x86.rs)
- [cranelift/codegen/meta/src/shared/settings.rs](cranelift/codegen/meta/src/shared/settings.rs)
- [cranelift/codegen/src/isa/call_conv.rs](cranelift/codegen/src/isa/call_conv.rs)
- [cranelift/codegen/src/settings.rs](cranelift/codegen/src/settings.rs)
- [cranelift/filetests/README.md](cranelift/filetests/README.md)
- [cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif](cranelift/filetests/filetests/runtests/simd-vpdpbusd.clif)
- [cranelift/native/src/lib.rs](cranelift/native/src/lib.rs)
- [crates/cli-flags/Cargo.toml](crates/cli-flags/Cargo.toml)
- [crates/cli-flags/src/lib.rs](crates/cli-flags/src/lib.rs)
- [crates/cli-flags/src/opt.rs](crates/cli-flags/src/opt.rs)
- [crates/environ/src/tunables.rs](crates/environ/src/tunables.rs)
- [crates/fuzzing/src/generators/config.rs](crates/fuzzing/src/generators/config.rs)
- [crates/fuzzing/src/generators/memory.rs](crates/fuzzing/src/generators/memory.rs)
- [crates/wasi-http/tests/all/main.rs](crates/wasi-http/tests/all/main.rs)
- [crates/wasmtime/src/config.rs](crates/wasmtime/src/config.rs)
- [crates/wasmtime/src/engine.rs](crates/wasmtime/src/engine.rs)
- [crates/wasmtime/src/engine/serialization.rs](crates/wasmtime/src/engine/serialization.rs)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cli-install.md](docs/cli-install.md)
- [docs/cli-logging.md](docs/cli-logging.md)
- [docs/cli-options.md](docs/cli-options.md)
- [docs/cli.md](docs/cli.md)
- [docs/contributing-architecture.md](docs/contributing-architecture.md)
- [docs/contributing-testing.md](docs/contributing-testing.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/examples-profiling-guest.md](docs/examples-profiling-guest.md)
- [docs/examples-profiling.md](docs/examples-profiling.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/lang.md](docs/lang.md)
- [docs/security.md](docs/security.md)
- [src/bin/wasmtime.rs](src/bin/wasmtime.rs)
- [src/commands.rs](src/commands.rs)
- [src/commands/run.rs](src/commands/run.rs)
- [src/commands/serve.rs](src/commands/serve.rs)
- [src/common.rs](src/common.rs)
- [tests/all/cli_tests.rs](tests/all/cli_tests.rs)

</details>



## Purpose and Scope

The Configuration System provides a unified mechanism for configuring Wasmtime's behavior through CLI flags, TOML configuration files, and programmatic options. This system controls compilation settings, runtime behavior, WASI capabilities, and debugging features across all Wasmtime CLI commands (`run`, `serve`, `compile`, `wast`, `explore`).

The primary interface for this system is the `CommonOptions` structure, which aggregates multiple option groups and handles the merging of CLI arguments with persistent configuration files.

## Configuration Sources and Flow

Configuration in Wasmtime flows from multiple sources, with CLI flags taking precedence over TOML file settings. The final `wasmtime::Config` object is constructed by merging these sources.

### Configuration Flow

```mermaid
flowchart TD
    CLI["CLI Arguments<br/>(clap parsing)"]
    TOML["TOML Config File<br/>~/.config/wasmtime/config.toml"]
    Merge["CommonOptions::config()"]
    Groups["Option Groups Processing"]
    Config["wasmtime::Config"]
    Engine["wasmtime::Engine"]
    
    CLI --> Merge
    TOML --> Merge
    Merge --> Groups
    Groups --> Config
    Config --> Engine
    
    Groups --> OptGroup["OptimizeOptions<br/>-O flags"]
    Groups --> CodegenGroup["CodegenOptions<br/>-C flags"]
    Groups --> DebugGroup["DebugOptions<br/>-D flags"]
    Groups --> WasmGroup["WasmOptions<br/>-W flags"]
    Groups --> WasiGroup["WasiOptions<br/>-S flags"]
```

**Sources:** [crates/cli-flags/src/lib.rs:589-725](), [crates/cli-flags/src/lib.rs:736-809]()

### Code Entity Structure

The `CommonOptions` struct acts as the central hub, containing sub-structs for each major configuration area.

```mermaid
classDiagram
    class CommonOptions {
        +opts: OptimizeOptions
        +codegen: CodegenOptions
        +debug: DebugOptions
        +wasm: WasmOptions
        +wasi: WasiOptions
        +target: Option~String~
        +config(pooling) Result~Config~
        +init_logging() Result
    }
    
    class OptimizeOptions {
        +opt_level: Option~OptLevel~
        +regalloc_algorithm: Option~RegallocAlgorithm~
        +memory_may_move: Option~bool~
        +pooling_allocator: Option~bool~
        +memory_guard_size: Option~u64~
    }
    
    class CodegenOptions {
        +compiler: Option~Strategy~
        +collector: Option~Collector~
        +cache: Option~bool~
        +parallel_compilation: Option~bool~
        +cranelift: Vec~(String, Option~String~)~
    }
    
    class WasmOptions {
        +fuel: Option~u64~
        +timeout: Option~Duration~
        +all_proposals: Option~bool~
        +component_model: Option~bool~
        +threads: Option~bool~
    }
    
    class WasiOptions {
        +cli: Option~bool~
        +http: Option~bool~
        +nn: Option~bool~
        +threads: Option~bool~
        +preview2: Option~bool~
    }
    
    CommonOptions --> OptimizeOptions
    CommonOptions --> CodegenOptions
    CommonOptions --> WasmOptions
    CommonOptions --> WasiOptions
```

**Sources:** [crates/cli-flags/src/lib.rs:551-583](), [crates/cli-flags/src/lib.rs:48-171](), [crates/cli-flags/src/lib.rs:208-258](), [crates/cli-flags/src/lib.rs:283-423](), [crates/cli-flags/src/lib.rs:425-517]()

## Option Groups

Wasmtime organizes configuration options into five main groups, each accessible through a different CLI flag prefix. These groups are defined using the `wasmtime_option_group!` macro [crates/cli-flags/src/lib.rs:45]().

| Group | Prefix | Purpose | Code Entity |
|-------|--------|---------|-------------|
| **Optimize** | `-O` | Memory allocation, pooling, optimization levels | `OptimizeOptions` |
| **Codegen** | `-C` | Compiler selection, caching, parallelization | `CodegenOptions` |
| **Debug** | `-D` | Debug info, logging, coredumps | `DebugOptions` |
| **Wasm** | `-W` | WebAssembly proposals and runtime limits | `WasmOptions` |
| **Wasi** | `-S` | WASI API enablement and configuration | `WasiOptions` |

### Optimize Group (-O)

Controls optimization levels, memory management strategies, and pooling allocator configuration. This group maps directly to `wasmtime::Config` methods related to performance and resource allocation.

**Key Options:**
- `opt_level`: Optimization level (0-2, s) [crates/cli-flags/src/lib.rs:48-52]()
- `pooling_allocator`: Enable/disable pooling allocator [crates/cli-flags/src/lib.rs:95-96]()
- `memory_guard_size`: Size of guard pages for linear memories [crates/cli-flags/src/lib.rs:69-70]()
- `pooling_total_core_instances`: Limit on instances in the pool [crates/cli-flags/src/lib.rs:137-139]()

**Sources:** [crates/cli-flags/src/lib.rs:45-206]()

### Codegen Group (-C)

Controls compilation backend selection and global compiler behavior.

**Key Options:**
- `compiler`: Backend selection (`cranelift`, `winch`, `pulley`) [crates/cli-flags/src/lib.rs:209-212]()
- `cache`: Enable/disable the compilation cache [crates/cli-flags/src/lib.rs:222-223]()
- `parallel_compilation`: Use multiple threads for compiling modules [crates/cli-flags/src/lib.rs:232-233]()

**Sources:** [crates/cli-flags/src/lib.rs:208-258]()

### Wasm Group (-W)

Enables WebAssembly proposals and configures runtime execution limits.

**Key Options:**
- `component_model`: Enable the WebAssembly Component Model [crates/cli-flags/src/lib.rs:322-323]()
- `fuel`: Set execution fuel limit for deterministic execution [crates/cli-flags/src/lib.rs:378-379]()
- `timeout`: Maximum execution time for a module [crates/cli-flags/src/lib.rs:381-383]()

**Sources:** [crates/cli-flags/src/lib.rs:283-423]()

### Wasi Group (-S)

Controls WASI API enablement and capabilities.

**Key Options:**
- `http`: Enable WASI HTTP support [crates/cli-flags/src/lib.rs:442-443]()
- `nn`: Enable WASI Neural Network APIs [crates/cli-flags/src/lib.rs:445-446]()
- `preview2`: Enable WASI Preview 2 support [crates/cli-flags/src/lib.rs:451-452]()

**Sources:** [crates/cli-flags/src/lib.rs:425-517]()

## TOML Configuration Files

Persistent configuration is loaded from `~/.config/wasmtime/config.toml` (or platform equivalent). The `CommonOptions::config()` method handles loading this file and merging it with CLI flags.

### TOML Loading and Merging

The merging strategy follows these rules:
1. If a CLI flag is explicitly provided, it overrides any value in the TOML file.
2. If an option is missing from the CLI, the value from the TOML file is used.
3. If neither provides a value, Wasmtime's internal defaults are used.

**Sources:** [crates/cli-flags/src/lib.rs:736-809]()

## Option Parsing Infrastructure

The CLI uses the `clap` crate for primary parsing, but Wasmtime implements a custom `CommaSeparated<T>` type to handle the group-based flags (e.g., `-Oopt-level=2,pooling-allocator=y`).

### Value Parsing Types

| Type | Syntax | Description |
|------|--------|-------------|
| **Boolean** | `name`, `name=y/n` | Supports bare names for "true" or explicit y/n/yes/no. |
| **Integer** | `name=N` | Standard integer parsing, supports underscores (e.g., `1_000`). |
| **Duration** | `name=Ts` | Supports suffixes: `s`, `ms`, `us` or `μs`, `ns`. |
| **Enum** | `name=variant` | Case-insensitive matching of enum variants. |

**Sources:** [crates/cli-flags/src/opt.rs:415-580]()

## Configuration Usage in Commands

### RunCommand Configuration
The `run` command uses `RunCommon` [src/common.rs:50](), which flattens `CommonOptions`. It initializes logging via `init_logging()` [crates/cli-flags/src/lib.rs:727-734]() and constructs the `Engine` using `common.config()` [src/commands/run.rs:131-155]().

### ServeCommand Configuration
The `serve` command performs additional validation, forcing `http` and `component-model` to be enabled as they are prerequisites for the `wasi-http` proxy [src/commands/serve.rs:184-189]().

### CompileCommand Configuration
The `compile` command uses `CommonOptions` to configure the `Engine` but focuses on output-related settings like `emit_clif` [src/commands/compile.rs:57-70]().

## Key Implementation Functions

- `CommonOptions::config()`: The primary entry point for building a `wasmtime::Config` from all sources [crates/cli-flags/src/lib.rs:589]().
- `wasmtime_option_group!`: Macro that generates the struct, CLI parsing logic, and TOML deserialization for each option group [crates/cli-flags/src/lib.rs:45]().
- `init_logging()`: Configures the global logger (env_logger or file_per_thread_logger) based on the `DebugOptions` [crates/cli-flags/src/lib.rs:727]().

**Sources:** [crates/cli-flags/src/lib.rs:589-809](), [src/commands/run.rs:131-155](), [src/commands/serve.rs:165-199]()

---

# Page: Compilation System

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)
- [crates/cranelift/src/alias_region.rs](crates/cranelift/src/alias_region.rs)
- [crates/cranelift/src/bounds_checks.rs](crates/cranelift/src/bounds_checks.rs)
- [crates/cranelift/src/compiler.rs](crates/cranelift/src/compiler.rs)
- [crates/cranelift/src/debug.rs](crates/cranelift/src/debug.rs)
- [crates/cranelift/src/func_environ.rs](crates/cranelift/src/func_environ.rs)
- [crates/cranelift/src/func_environ/gc.rs](crates/cranelift/src/func_environ/gc.rs)
- [crates/cranelift/src/lib.rs](crates/cranelift/src/lib.rs)
- [crates/cranelift/src/obj.rs](crates/cranelift/src/obj.rs)
- [crates/cranelift/src/translate/code_translator.rs](crates/cranelift/src/translate/code_translator.rs)
- [crates/cranelift/src/translate/func_translator.rs](crates/cranelift/src/translate/func_translator.rs)
- [crates/environ/src/builtin.rs](crates/environ/src/builtin.rs)
- [crates/environ/src/component/vmcomponent_offsets.rs](crates/environ/src/component/vmcomponent_offsets.rs)
- [crates/environ/src/vmoffsets.rs](crates/environ/src/vmoffsets.rs)
- [crates/environ/src/vmtypes.rs](crates/environ/src/vmtypes.rs)
- [crates/wasmtime/src/runtime/vm/vmcontext.rs](crates/wasmtime/src/runtime/vm/vmcontext.rs)

</details>



The compilation system transforms WebAssembly bytecode into executable machine code through a configurable multi-stage pipeline. Wasmtime supports both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compilation modes and provides three compilation backends with different trade-offs:

- **Cranelift**: Optimizing compiler producing high-performance native code.
- **Winch**: Fast baseline compiler for rapid compilation.
- **Pulley**: Portable bytecode interpreter for platforms without native code generation.

The compilation system is orchestrated by the `Compiler` trait [crates/cranelift/src/compiler.rs:79-89](), which abstracts over the backends. The primary entry point for Cranelift-based compilation is the `Compiler` struct in `wasmtime-cranelift` [crates/cranelift/src/compiler.rs:79-89](), which manages compilation contexts and target ISA configurations.

This page provides an overview of the compilation pipeline, backend selection, and compilation modes. For detailed information about specific backends, see:
- [Cranelift Compiler](#4.1) — Overview of Cranelift as the optimizing compiler backend, its role in Wasmtime, and key design principles.
- [Winch Baseline Compiler](#4.2) — Document Winch's single-pass compilation approach, visitor pattern, direct emission strategy, and performance characteristics.
- [Pulley Bytecode Interpreter](#4.3) — Explain Pulley as a portable interpreter backend, bytecode format, instruction encoding, and use cases for non-JIT environments.
- [WebAssembly Translation](#4.4) — Document the translation from WebAssembly to Cranelift IR, module environment, function translation, and validation.

## Compilation Pipeline Overview

The compilation system transforms WebAssembly through several distinct stages, from binary input to executable code stored in an in-memory object file.

### High-Level Compilation Flow

**Module Compilation Stages**

```mermaid
graph TD
    WasmBytes["WebAssembly Binary"] --> Parser["wasmparser::Parser"]
    Parser --> Validator["wasmparser::Validator"]
    Validator --> FuncTranslator["FuncTranslator::translate"]
    
    FuncTranslator --> CLIF["Cranelift IR (ir::Function)"]
    CLIF --> Context["cranelift_codegen::Context"]
    
    Context --> Optimize["Context::optimize"]
    Optimize --> ISACompile["TargetIsa::compile_function"]
    
    ISACompile --> CompiledCode["CompiledCode"]
    CompiledCode --> ObjectModule["ObjectModule (cranelift_object)"]
    
    ObjectModule --> ELF["In-memory ELF (.text, .rodata)"]
```

Sources: [crates/cranelift/src/compiler.rs:55-62](), [cranelift/codegen/src/context.rs:151-190](), [cranelift/object/src/backend.rs:27-37]()

The pipeline begins with translation from WebAssembly to Cranelift IR (CLIF) via `FuncTranslator` [crates/cranelift/src/compiler.rs:67](). This IR is then held in a `Context` [cranelift/codegen/src/context.rs:40-58](), which drives optimization and machine-code lowering. Finally, the `ObjectModule` from the `cranelift-object` crate [cranelift/object/src/backend.rs:1-37]() collects the compiled functions into a standard binary format.

### Compiler Context and State

**Compiler Context Relationships**

```mermaid
graph TD
    Compiler["wasmtime_cranelift::Compiler"] --> MutexContexts["Mutex<Vec<CompilerContext>>"]
    MutexContexts --> ContextEntry["CompilerContext"]
    
    ContextEntry --> FuncTranslator["FuncTranslator"]
    ContextEntry --> CodegenContext["cranelift_codegen::Context"]
    
    CodegenContext --> IRFunc["ir::Function"]
    CodegenContext --> CFG["ControlFlowGraph"]
    CodegenContext --> DomTree["DominatorTree"]
```

Sources: [crates/cranelift/src/compiler.rs:55-81](), [cranelift/codegen/src/context.rs:40-58]()

To avoid repeated allocations, Wasmtime reuses `CompilerContext` structures [crates/cranelift/src/compiler.rs:55-62](). Each context contains a `FuncTranslator` for Wasm-to-IR conversion and a `cranelift_codegen::Context` [cranelift/codegen/src/context.rs:40-58]() for the heavy lifting of optimization and lowering.

## Compilation Modes

Wasmtime supports two distinct compilation modes: Just-In-Time (JIT) and Ahead-Of-Time (AOT).

### JIT Compilation
In JIT mode, WebAssembly is compiled to machine code at runtime. The `JITModule` [cranelift/jit/src/backend.rs:169-178]() manages the emission of code directly into executable memory. It uses a `JITMemoryProvider` [cranelift/jit/src/backend.rs:33]() to allocate pages that are then made executable.

### AOT Compilation
In AOT mode, WebAssembly is compiled to an object file (typically with a `.cwasm` extension) which is later loaded. The `ObjectBuilder` [cranelift/object/src/backend.rs:27-37]() handles the creation of these binary artifacts, supporting formats like ELF, Mach-O, and COFF depending on the target triple [cranelift/object/src/backend.rs:53-70]().

## Backend Selection

The choice of backend impacts compilation speed and runtime performance.

### Cranelift (Optimizing)
The default backend. It uses a sophisticated pipeline including:
- **Legalization**: Transforming high-level IR into instructions supported by the target ISA [cranelift/codegen/src/context.rs:176]().
- **Optimization**: Passes like E-graphs, constant folding, and unreachable code elimination [cranelift/codegen/src/context.rs:180-187]().
- **Regalloc**: High-performance register allocation via `regalloc2` [cranelift/codegen/Cargo.toml:42]().

For details, see [Cranelift Compiler](#4.1).

### Winch (Baseline)
Winch is designed for high compilation throughput. It avoids complex IR optimizations and uses a single-pass approach to emit machine code. It is currently implemented for x64 and AArch64 [crates/cranelift/src/lib.rs:182-188]().

For details, see [Winch Baseline Compiler](#4.2).

### Pulley (Interpreter)
Pulley is used for portable execution. When the target is Pulley, Cranelift emits special relocations and opcodes like `call_indirect_host` to transition between the interpreter and host native code [crates/cranelift/src/compiler.rs:151-171](). The `pulley` feature in `cranelift-codegen` enables the Pulley backend [cranelift/codegen/Cargo.toml:98-103]().

For details, see [Pulley Bytecode Interpreter](#4.3).

## Binary Emission and Relocations

Once a function is compiled, it produces a `CompiledCode` object [cranelift/codegen/src/context.rs:54](). This contains the raw machine code bytes and a set of `Reloc` entries [cranelift/codegen/src/binemit/mod.rs:22-141]().

**Common Relocation Kinds**
| Kind | Description |
|------|-------------|
| `Abs8` | Absolute 8-byte address [cranelift/codegen/src/binemit/mod.rs:25]() |
| `X86PCRel4` | x86 PC-relative 4-byte offset [cranelift/codegen/src/binemit/mod.rs:27-28]() |
| `Arm64Call` | AArch64 call target (26-bit immediate) [cranelift/codegen/src/binemit/mod.rs:41-44]() |
| `PulleyPcRel` | Pulley-specific PC-relative offset [cranelift/codegen/src/binemit/mod.rs:134-135]() |

The `ModuleReloc` struct [cranelift/module/src/module.rs:26-36]() bridges the gap between raw machine relocations and module-level symbols like functions (`FuncId`) or data objects (`DataId`).

Sources: [cranelift/codegen/src/binemit/mod.rs:22-141](), [cranelift/module/src/module.rs:26-36](), [crates/cranelift/src/compiler.rs:151-190]()

---

# Page: Cranelift Compiler

# Cranelift Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/codegen/src/alias_analysis.rs](cranelift/codegen/src/alias_analysis.rs)
- [cranelift/codegen/src/context.rs](cranelift/codegen/src/context.rs)
- [cranelift/codegen/src/dominator_tree.rs](cranelift/codegen/src/dominator_tree.rs)
- [cranelift/codegen/src/egraph/mod.rs](cranelift/codegen/src/egraph/mod.rs)
- [cranelift/codegen/src/flowgraph.rs](cranelift/codegen/src/flowgraph.rs)
- [cranelift/codegen/src/incremental_cache.rs](cranelift/codegen/src/incremental_cache.rs)
- [cranelift/codegen/src/inst_predicates.rs](cranelift/codegen/src/inst_predicates.rs)
- [cranelift/codegen/src/ir/function.rs](cranelift/codegen/src/ir/function.rs)
- [cranelift/codegen/src/ir/layout.rs](cranelift/codegen/src/ir/layout.rs)
- [cranelift/codegen/src/lib.rs](cranelift/codegen/src/lib.rs)
- [cranelift/codegen/src/machinst/blockorder.rs](cranelift/codegen/src/machinst/blockorder.rs)
- [cranelift/codegen/src/opts.rs](cranelift/codegen/src/opts.rs)
- [cranelift/codegen/src/post_dominator_tree.rs](cranelift/codegen/src/post_dominator_tree.rs)
- [cranelift/codegen/src/prelude_opt.isle](cranelift/codegen/src/prelude_opt.isle)
- [cranelift/codegen/src/remove_constant_phis.rs](cranelift/codegen/src/remove_constant_phis.rs)
- [cranelift/codegen/src/timing.rs](cranelift/codegen/src/timing.rs)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/filetests/filetests/alias/control-flow-join-lossy.clif](cranelift/filetests/filetests/alias/control-flow-join-lossy.clif)
- [cranelift/filetests/filetests/alias/idempotent-store.clif](cranelift/filetests/filetests/alias/idempotent-store.clif)
- [cranelift/filetests/filetests/alias/not-dead-atomic-store-before-trap.clif](cranelift/filetests/filetests/alias/not-dead-atomic-store-before-trap.clif)
- [cranelift/filetests/filetests/egraph/i128-opts.clif](cranelift/filetests/filetests/egraph/i128-opts.clif)
- [cranelift/filetests/filetests/isa/riscv64/issue-12811.clif](cranelift/filetests/filetests/isa/riscv64/issue-12811.clif)
- [cranelift/filetests/src/test_alias_analysis.rs](cranelift/filetests/src/test_alias_analysis.rs)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)
- [tests/disas/idempotent-store.wat](tests/disas/idempotent-store.wat)

</details>



## Purpose and Scope

This document provides an overview of Cranelift, the optimizing compiler backend used by Wasmtime. Cranelift is responsible for transforming WebAssembly bytecode into efficient native machine code through a multi-stage compilation pipeline. This page covers Cranelift's role in Wasmtime, its crate organization, key design principles, and high-level architecture.

For detailed information about specific compilation stages, see:
- Core IR design and compilation pipeline stages: [Core Architecture and IR](#4.1.1)
- ISLE-based instruction selection: [Instruction Selection and Lowering](#4.1.2)
- Register allocation with regalloc2: [Register Allocation](#4.1.3)
- Machine code emission: [Code Emission and Optimization](#4.1.4)
- Individual ISA backends: [Architecture Backends](#4.1.5)
- ABI and calling conventions: [ABI Implementations](#4.1.6)

For alternative compilation backends, see Winch [Winch Baseline Compiler](#4.2) and Pulley [Pulley Bytecode Interpreter](#4.3).

## Overview

Cranelift is a standalone optimizing code generator that can compile multiple input formats (WebAssembly, Cranelift IR) to native machine code for various architectures. Within Wasmtime, Cranelift serves as the primary compilation backend, offering a balance between compilation speed and runtime performance through its multi-pass optimization pipeline.

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| **Compilation Model** | Multi-pass optimizing compiler with IR-based transformations |
| **Input Formats** | WebAssembly modules, Cranelift IR (textual and binary) |
| **Output** | Native machine code for target architecture |
| **Optimization Level** | Medium to high (focused on correctness and speed over aggressive LLVM-style optimization) |
| **Target Architectures** | x86-64, AArch64, s390x, RISC-V 64, Pulley (interpreter bytecode) |
| **Register Allocation** | `regalloc2` library with Ion (backtracking) and Fast (linear scan) algorithms |
| **Instruction Selection** | ISLE (Instruction Selection/Lowering Expressions) declarative pattern matching |

Sources: [cranelift/codegen/Cargo.toml:3-11](), [cranelift/codegen/Cargo.toml:92-112](), [cranelift/codegen/src/context.rs:160-199]()

## Position in Wasmtime

```mermaid
graph TB
    subgraph "Wasmtime Core"
        Engine["Engine"]
        Config["Config"]
        Module["Module"]
    end
    
    subgraph "Compilation Strategy Selection"
        CompilerChoice{"Compiler<br/>Selection"}
        Config --> CompilerChoice
    end
    
    subgraph "Cranelift Backend"
        WasmTranslate["wasmtime-cranelift<br/>WebAssembly → Cranelift IR"]
        CraneliftCodegen["cranelift-codegen<br/>IR → Machine Code"]
        CraneliftFrontend["cranelift-frontend<br/>IR Builder"]
        
        WasmTranslate --> CraneliftFrontend
        CraneliftFrontend --> CraneliftCodegen
    end
    
    subgraph "Alternative Backends"
        Winch["Winch<br/>Baseline Compiler"]
        Pulley["Pulley<br/>Interpreter"]
    end
    
    Engine --> CompilerChoice
    
    CompilerChoice -->|"Default"| WasmTranslate
    CompilerChoice -->|"Fast Compile"| Winch
    CompilerChoice -->|"Portable"| Pulley
    
    CraneliftCodegen --> Module
    Winch --> Module
    Pulley --> Module
    
    Module --> Instantiation["Instance Creation"]
```

Cranelift is selected as the compilation backend when the `Engine` is configured. The compilation flow proceeds through WebAssembly translation ([WebAssembly Translation](#4.4)), Cranelift IR construction via `cranelift-frontend`, optimization, and native code generation via `cranelift-codegen`.

Sources: [cranelift/codegen/Cargo.toml:1-140](), [cranelift/frontend/Cargo.toml:1-33]()

## Crate Organization

Cranelift is organized as a collection of interdependent crates:

### Core Crates

| Crate | Purpose | Key Features |
|-------|---------|--------------|
| `cranelift-codegen` | Core compilation engine | IR definition, optimization passes, lowering, code emission [cranelift/codegen/src/lib.rs:52-101]() |
| `cranelift-frontend` | IR construction utilities | `FunctionBuilder` for programmatic IR generation, SSA construction [cranelift/frontend/Cargo.toml:3-5]() |
| `cranelift-module` | Multi-function compilation | Symbol linking, function/data declarations [cranelift/module/Cargo.toml:2-5]() |
| `cranelift-native` | Host architecture detection | CPU feature detection, native ISA configuration [cranelift/native/Cargo.toml:2-5]() |
| `cranelift-reader` | Textual IR parser | Parses `.clif` text format into IR data structures [cranelift/reader/Cargo.toml:3-5]() |

### Architecture Backends

Cranelift supports multiple ISAs, each implemented in its own module within `cranelift-codegen`. The `TargetIsa` trait abstracts these backends.
- **x86-64**: [cranelift/codegen/Cargo.toml:94-94]()
- **AArch64**: [cranelift/codegen/Cargo.toml:95-95]()
- **RISC-V 64**: [cranelift/codegen/Cargo.toml:97-97]()
- **s390x**: [cranelift/codegen/Cargo.toml:96-96]()
- **Pulley**: Portable bytecode target [cranelift/codegen/Cargo.toml:98-103]()

Sources: [cranelift/codegen/Cargo.toml:92-112](), [cranelift/codegen/src/context.rs:18-18]()

## Compilation Pipeline Overview

The `Context` struct drives the compilation pipeline for a single function. It holds the `Function` IR and persistent data structures like the `ControlFlowGraph` and `DominatorTree` to avoid reallocation [cranelift/codegen/src/context.rs:3-10]().

```mermaid
graph LR
    subgraph "Frontend"
        Wasm["WebAssembly"]
        Builder["cranelift_frontend::FunctionBuilder"]
        CLIF["cranelift_codegen::ir::Function"]
        Wasm --> Builder
        Builder --> CLIF
    end
    
    subgraph "Optimizations"
        Opt["Context::optimize"]
        GVN["egraph::EgraphPass"]
        CFG["flowgraph::ControlFlowGraph"]
        CLIF --> Opt
        Opt --> CFG
        CFG --> GVN
    end
    
    subgraph "Backend Lowering"
        Lower["isa::TargetIsa::compile_function"]
        ISLE["ISLE Rules"]
        VCode["machinst::VCode"]
        GVN --> Lower
        Lower --> ISLE
        ISLE --> VCode
    end
    
    subgraph "Register Allocation"
        RA["regalloc2::Ctx"]
        RA_Output["regalloc2::Output"]
        VCode --> RA
        RA --> RA_Output
    end
    
    subgraph "Emission"
        Emit["machinst::MachBuffer"]
        Binary["machinst::CompiledCode"]
        RA_Output --> Emit
        Emit --> Binary
    end
```

### Pipeline Stages

1. **Optimization**: The `Context::optimize` function performs passes like unreachable code elimination, constant phi removal, and egraph-based optimizations [cranelift/codegen/src/context.rs:160-199]().
2. **Instruction Selection**: The `TargetIsa::compile_function` call triggers the transformation of IR into target-specific `VCode` [cranelift/codegen/src/context.rs:143-149](). This uses ISLE (Instruction Selection/Lowering Expressions) for pattern matching [cranelift/codegen/Cargo.toml:62-62]().
3. **Register Allocation**: Cranelift integrates with `regalloc2` to map virtual registers in `VCode` to physical registers. The `Context` reuses a `regalloc2::Ctx` to minimize allocations [cranelift/codegen/src/context.rs:59-59]().
4. **Code Emission**: Final binary encoding is handled by `MachBuffer`, which produces the `CompiledCode` containing machine instructions and metadata [cranelift/codegen/src/context.rs:53-53](), [cranelift/codegen/src/lib.rs:77-82]().

Sources: [cranelift/codegen/src/context.rs:39-60](), [cranelift/codegen/src/context.rs:131-153](), [cranelift/codegen/src/context.rs:160-199]()

## Key Design Principles

### 1. Reusability and Efficiency
The `Context` struct is designed to be reused for compiling multiple functions, holding on to memory allocations for the `ControlFlowGraph`, `DominatorTree`, and `LoopAnalysis` to avoid "allocator thrashing" [cranelift/codegen/src/context.rs:3-10](), [cranelift/codegen/src/context.rs:62-85]().

### 2. Static Single Assignment (SSA) Form
Cranelift IR is based on SSA form, where every value is defined exactly once. The `DataFlowGraph` (`dfg`) contains the primary definition of all instructions and values [cranelift/codegen/src/ir/function.rs:176-177]().

### 3. Declarative Lowering with ISLE
Cranelift uses ISLE (Instruction Selection/Lowering Expressions) to define how high-level IR instructions map to low-level machine instructions. This improves maintainability and allows for sophisticated pattern matching during lowering [cranelift/codegen/Cargo.toml:62-62](), [cranelift/codegen/Cargo.toml:81-87]().

### 4. Machine-Independent Optimization
The optimization pipeline in `Context::optimize` includes machine-independent passes like `egraph_pass`, `eliminate_unreachable_code`, and `remove_constant_phis` before handing off to the machine-specific backend [cranelift/codegen/src/context.rs:187-198]().

Sources: [cranelift/codegen/src/context.rs:3-10](), [cranelift/codegen/src/context.rs:187-198](), [cranelift/codegen/src/ir/function.rs:176-180]()

## Feature Flags and Configuration

Cranelift is highly configurable via Cargo features [cranelift/codegen/Cargo.toml:64-138]():

| Feature | Description |
|---------|-------------|
| `all-arch` | Enables all supported native backends and Pulley [cranelift/codegen/Cargo.toml:108-108]() |
| `disas` | Enables disassembly support via Capstone [cranelift/codegen/Cargo.toml:74-76]() |
| `unwind` | Enables DWARF unwind info generation via `gimli` [cranelift/codegen/Cargo.toml:89-90]() |
| `trace-log` | Enables detailed logging for debugging, specifically for `regalloc2` [cranelift/codegen/Cargo.toml:78-79]() |
| `incremental-cache` | Enables serialization for incremental compilation using `postcard` and `sha2` [cranelift/codegen/Cargo.toml:125-126]() |
| `timing` | Enables tracking how long passes take in Cranelift [cranelift/codegen/Cargo.toml:134-137]() |

Sources: [cranelift/codegen/Cargo.toml:64-138]()

---

# Page: Core Architecture and IR

# Core Architecture and IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/build.rs](cranelift/codegen/build.rs)
- [cranelift/codegen/meta/src/cdsl/formats.rs](cranelift/codegen/meta/src/cdsl/formats.rs)
- [cranelift/codegen/meta/src/cdsl/instructions.rs](cranelift/codegen/meta/src/cdsl/instructions.rs)
- [cranelift/codegen/meta/src/cdsl/operands.rs](cranelift/codegen/meta/src/cdsl/operands.rs)
- [cranelift/codegen/meta/src/cdsl/settings.rs](cranelift/codegen/meta/src/cdsl/settings.rs)
- [cranelift/codegen/meta/src/cdsl/types.rs](cranelift/codegen/meta/src/cdsl/types.rs)
- [cranelift/codegen/meta/src/cdsl/typevar.rs](cranelift/codegen/meta/src/cdsl/typevar.rs)
- [cranelift/codegen/meta/src/gen_inst.rs](cranelift/codegen/meta/src/gen_inst.rs)
- [cranelift/codegen/meta/src/gen_settings.rs](cranelift/codegen/meta/src/gen_settings.rs)
- [cranelift/codegen/meta/src/gen_types.rs](cranelift/codegen/meta/src/gen_types.rs)
- [cranelift/codegen/meta/src/isa/mod.rs](cranelift/codegen/meta/src/isa/mod.rs)
- [cranelift/codegen/meta/src/lib.rs](cranelift/codegen/meta/src/lib.rs)
- [cranelift/codegen/meta/src/shared/entities.rs](cranelift/codegen/meta/src/shared/entities.rs)
- [cranelift/codegen/meta/src/shared/formats.rs](cranelift/codegen/meta/src/shared/formats.rs)
- [cranelift/codegen/meta/src/shared/immediates.rs](cranelift/codegen/meta/src/shared/immediates.rs)
- [cranelift/codegen/meta/src/shared/mod.rs](cranelift/codegen/meta/src/shared/mod.rs)
- [cranelift/codegen/meta/src/shared/types.rs](cranelift/codegen/meta/src/shared/types.rs)
- [cranelift/codegen/meta/src/unique_table.rs](cranelift/codegen/meta/src/unique_table.rs)
- [cranelift/codegen/src/alias_analysis.rs](cranelift/codegen/src/alias_analysis.rs)
- [cranelift/codegen/src/context.rs](cranelift/codegen/src/context.rs)
- [cranelift/codegen/src/dominator_tree.rs](cranelift/codegen/src/dominator_tree.rs)
- [cranelift/codegen/src/egraph/mod.rs](cranelift/codegen/src/egraph/mod.rs)
- [cranelift/codegen/src/flowgraph.rs](cranelift/codegen/src/flowgraph.rs)
- [cranelift/codegen/src/incremental_cache.rs](cranelift/codegen/src/incremental_cache.rs)
- [cranelift/codegen/src/inst_predicates.rs](cranelift/codegen/src/inst_predicates.rs)
- [cranelift/codegen/src/ir/constant.rs](cranelift/codegen/src/ir/constant.rs)
- [cranelift/codegen/src/ir/dfg.rs](cranelift/codegen/src/ir/dfg.rs)
- [cranelift/codegen/src/ir/entities.rs](cranelift/codegen/src/ir/entities.rs)
- [cranelift/codegen/src/ir/extfunc.rs](cranelift/codegen/src/ir/extfunc.rs)
- [cranelift/codegen/src/ir/function.rs](cranelift/codegen/src/ir/function.rs)
- [cranelift/codegen/src/ir/globalvalue.rs](cranelift/codegen/src/ir/globalvalue.rs)
- [cranelift/codegen/src/ir/instructions.rs](cranelift/codegen/src/ir/instructions.rs)
- [cranelift/codegen/src/ir/jumptable.rs](cranelift/codegen/src/ir/jumptable.rs)
- [cranelift/codegen/src/ir/layout.rs](cranelift/codegen/src/ir/layout.rs)
- [cranelift/codegen/src/ir/mod.rs](cranelift/codegen/src/ir/mod.rs)
- [cranelift/codegen/src/ir/stackslot.rs](cranelift/codegen/src/ir/stackslot.rs)
- [cranelift/codegen/src/ir/types.rs](cranelift/codegen/src/ir/types.rs)
- [cranelift/codegen/src/lib.rs](cranelift/codegen/src/lib.rs)
- [cranelift/codegen/src/machinst/blockorder.rs](cranelift/codegen/src/machinst/blockorder.rs)
- [cranelift/codegen/src/opts.rs](cranelift/codegen/src/opts.rs)
- [cranelift/codegen/src/post_dominator_tree.rs](cranelift/codegen/src/post_dominator_tree.rs)
- [cranelift/codegen/src/prelude_opt.isle](cranelift/codegen/src/prelude_opt.isle)
- [cranelift/codegen/src/remove_constant_phis.rs](cranelift/codegen/src/remove_constant_phis.rs)
- [cranelift/codegen/src/timing.rs](cranelift/codegen/src/timing.rs)
- [cranelift/codegen/src/unreachable_code.rs](cranelift/codegen/src/unreachable_code.rs)
- [cranelift/codegen/src/verifier/mod.rs](cranelift/codegen/src/verifier/mod.rs)
- [cranelift/codegen/src/write.rs](cranelift/codegen/src/write.rs)
- [cranelift/docs/add-a-clif-instruction.md](cranelift/docs/add-a-clif-instruction.md)
- [cranelift/docs/compare-llvm.md](cranelift/docs/compare-llvm.md)
- [cranelift/docs/ir.md](cranelift/docs/ir.md)
- [cranelift/docs/isle-integration.md](cranelift/docs/isle-integration.md)
- [cranelift/docs/testing.md](cranelift/docs/testing.md)
- [cranelift/filetests/filetests/alias/control-flow-join-lossy.clif](cranelift/filetests/filetests/alias/control-flow-join-lossy.clif)
- [cranelift/filetests/filetests/alias/idempotent-store.clif](cranelift/filetests/filetests/alias/idempotent-store.clif)
- [cranelift/filetests/filetests/alias/not-dead-atomic-store-before-trap.clif](cranelift/filetests/filetests/alias/not-dead-atomic-store-before-trap.clif)
- [cranelift/filetests/filetests/egraph/i128-opts.clif](cranelift/filetests/filetests/egraph/i128-opts.clif)
- [cranelift/filetests/filetests/egraph/issue-13365.clif](cranelift/filetests/filetests/egraph/issue-13365.clif)
- [cranelift/filetests/filetests/isa/riscv64/issue-12811.clif](cranelift/filetests/filetests/isa/riscv64/issue-12811.clif)
- [cranelift/filetests/src/test_alias_analysis.rs](cranelift/filetests/src/test_alias_analysis.rs)
- [cranelift/frontend/src/frontend.rs](cranelift/frontend/src/frontend.rs)
- [cranelift/frontend/src/frontend/safepoints.rs](cranelift/frontend/src/frontend/safepoints.rs)
- [cranelift/frontend/src/lib.rs](cranelift/frontend/src/lib.rs)
- [cranelift/frontend/src/ssa.rs](cranelift/frontend/src/ssa.rs)
- [cranelift/frontend/src/switch.rs](cranelift/frontend/src/switch.rs)
- [cranelift/frontend/src/variable.rs](cranelift/frontend/src/variable.rs)
- [cranelift/reader/src/lexer.rs](cranelift/reader/src/lexer.rs)
- [cranelift/reader/src/parser.rs](cranelift/reader/src/parser.rs)
- [cranelift/umbrella/src/lib.rs](cranelift/umbrella/src/lib.rs)
- [tests/disas/idempotent-store.wat](tests/disas/idempotent-store.wat)
- [tests/misc_testsuite/gc/issue-13480.wast](tests/misc_testsuite/gc/issue-13480.wast)

</details>



Cranelift is designed as a modular compilation infrastructure with clear boundaries between crates and compilation stages. The core architecture revolves around the `cranelift-codegen` crate, which provides the intermediate representation (IR), optimization passes, and code generation pipeline.

The Cranelift IR is a Static Single Assignment (SSA) form representation that serves as the central data structure for representing programs during compilation. The IR is largely generated from meta-language definitions in `cranelift-codegen-meta`, which produces Rust code for instruction formats, opcodes, and type constraints during the build process.

## Cranelift Crate Ecosystem

Cranelift is organized into several focused crates that work together:

### Core Crates

| Crate | Purpose | Key Types |
|-------|---------|-----------|
| `cranelift-codegen` | Core IR, optimization, code generation | `Function`, `DataFlowGraph`, `TargetIsa` |
| `cranelift-frontend` | IR builder with SSA construction | `FunctionBuilder`, `FunctionBuilderContext` |
| `cranelift-entity` | Entity reference system | `PrimaryMap`, `SecondaryMap`, `EntityRef` |
| `cranelift-reader` | Parser for textual IR (.clif files) | `parse_functions`, `TestFile` |

Sources: [cranelift/codegen/src/ir/function.rs:1-30](), [cranelift/frontend/src/frontend.rs:1-40](), [cranelift/entity/src/lib.rs:1-20](), [cranelift/reader/src/parser.rs:1-30]()

## IR Data Structures

Cranelift IR is built around several key data structures that work together to represent program semantics:

**IR Component Hierarchy**

```mermaid
graph TB
    Function["Function (ir::function::Function)"]
    FunctionStencil["FunctionStencil (ir::function::FunctionStencil)"]
    FunctionParameters["FunctionParameters (ir::function::FunctionParameters)"]
    DataFlowGraph["DataFlowGraph (ir::dfg::DataFlowGraph)"]
    Layout["Layout (ir::layout::Layout)"]
    
    Insts["insts: PrimaryMap<Inst, InstructionData>"]
    Blocks["blocks: Blocks (PrimaryMap<Block, BlockData>)"]
    results["results: SecondaryMap<Inst, ValueList>"]
    value_lists["value_lists: ValueListPool"]
    
    block_insts["block_insts: SecondaryMap<Block, InstNode>"]
    inst_blocks["inst_blocks: SecondaryMap<Inst, BlockNode>"]
    
    InstructionData["InstructionData (ir::instructions::InstructionData)"]
    Opcode["Opcode (ir::instructions::Opcode)"]
    
    Function --> FunctionStencil
    Function --> FunctionParameters
    FunctionStencil --> DataFlowGraph
    FunctionStencil --> Layout
    
    DataFlowGraph --> Insts
    DataFlowGraph --> Blocks
    DataFlowGraph --> results
    DataFlowGraph --> value_lists
    
    Layout --> block_insts
    Layout --> inst_blocks
    
    Insts --> InstructionData
    InstructionData --> Opcode
```

Sources: [cranelift/codegen/src/ir/function.rs:152-180](), [cranelift/codegen/src/ir/dfg.rs:108-167](), [cranelift/codegen/src/ir/layout.rs:1-50]()

### Function Structure
The `Function` struct is the top-level container for Cranelift IR. It manages the function's name, signature, and the actual code body via the `FunctionStencil`.
- `signature: Signature` - The function's calling convention and parameters [cranelift/codegen/src/ir/function.rs:165-165]().
- `dfg: DataFlowGraph` - Data flow information including instructions and values [cranelift/codegen/src/ir/function.rs:177-177]().
- `layout: Layout` - The physical ordering of blocks and instructions [cranelift/codegen/src/ir/function.rs:180-180]().

### DataFlowGraph (DFG)
The `DataFlowGraph` tracks data dependencies and SSA values. Key fields from [cranelift/codegen/src/ir/dfg.rs:110-167]():
- `insts: Insts` - A `PrimaryMap` of all instructions in the function [cranelift/codegen/src/ir/dfg.rs:113-113]().
- `blocks: Blocks` - A `PrimaryMap` of all basic blocks [cranelift/codegen/src/ir/dfg.rs:128-128]().
- `value_lists: ValueListPool` - A memory pool for variable-length argument lists, used when instructions have more operands than can fit in the 16-byte `InstructionData` [cranelift/codegen/src/ir/instructions.rs:28-34]().
- `signatures: PrimaryMap<SigRef, Signature>` - Signatures for indirect calls and external functions [cranelift/codegen/src/ir/dfg.rs:148-148]().

## Meta-Generated IR Components

Much of Cranelift's IR is generated at build time from meta-language definitions in `cranelift-codegen-meta`. This ensures that instruction formats and opcodes are consistent across the compiler.

**Build-Time Code Generation Pipeline**

```mermaid
graph LR
    meta_src["cranelift-codegen/meta/src/gen_inst.rs"]
    cdsl_inst["cranelift-codegen/meta/src/cdsl/instructions.rs"]
    cdsl_fmt["cranelift-codegen/meta/src/cdsl/formats.rs"]
    build_rs["cranelift-codegen/build.rs"]
    out_dir["OUT_DIR/opcodes.rs, instructions.rs, etc."]
    codegen_ir["cranelift-codegen/src/ir/"]
    
    build_rs -- "invokes meta::generate" --> meta_src
    meta_src -- "reads definitions from" --> cdsl_inst
    meta_src -- "reads definitions from" --> cdsl_fmt
    meta_src -- "generates Rust code into" --> out_dir
    out_dir -- "included by" --> codegen_ir
```

Sources: [cranelift/codegen/meta/src/gen_inst.rs:1-15](), [cranelift/codegen/meta/src/cdsl/instructions.rs:33-78](), [cranelift/codegen/meta/src/cdsl/formats.rs:1-10](), [cranelift/codegen/build.rs:77-82]()

The `InstructionData` enum is generated to be exactly 16 bytes on 64-bit architectures [cranelift/codegen/meta/src/gen_inst.rs:58-62](). If an instruction requires more space, it uses a `ValueList` to store additional operands out-of-line in the DFG's pool [cranelift/codegen/src/ir/instructions.rs:28-31]().

## Entity Reference System

Cranelift uses the `cranelift-entity` crate to implement a type-safe indexing system. Entities like `Value`, `Inst`, and `Block` are newtype wrappers around `u32`.

| Entity Type | Description |
|-------------|-------------|
| `Value` | An SSA value, either an instruction result or a block parameter [cranelift/codegen/src/ir/dfg.rs:102-104](). |
| `Inst` | A reference to an instruction in the `DataFlowGraph` [cranelift/codegen/src/ir/dfg.rs:30-31](). |
| `Block` | A reference to a basic block [cranelift/codegen/src/ir/dfg.rs:51-51](). |
| `SigRef` | A reference to a function signature [cranelift/codegen/src/ir/dfg.rs:148-148](). |

Sources: [cranelift/codegen/src/ir/dfg.rs:1-167](), [cranelift/codegen/src/ir/entities.rs:1-30]()

## Type System

The `Type` struct encodes type information in a 16-bit representation [cranelift/codegen/src/ir/types.rs:24-26](). It supports scalars (integers, floats) and SIMD vectors.

- **Integers**: `I8`, `I16`, `I32`, `I64`, `I128` [cranelift/codegen/src/ir/types.rs:15-15]().
- **Floats**: `F16`, `F32`, `F64`, `F128` [cranelift/codegen/src/ir/types.rs:17-17]().
- **Vectors**: Power-of-two lanes up to 256 [cranelift/codegen/src/ir/types.rs:19-19]().

Key operations include `lane_type()` to extract the scalar type and `as_int()` to find the integer type of equivalent bit-width [cranelift/codegen/src/ir/types.rs:40-46](), [cranelift/codegen/src/ir/types.rs:160-169]().

## IR Construction with FunctionBuilder

The `cranelift-frontend` crate provides `FunctionBuilder` to simplify IR generation and handle SSA construction (phi-node insertion) automatically.

**FunctionBuilder Components**

```mermaid
graph TB
    FunctionBuilder["FunctionBuilder (cranelift_frontend::frontend::FunctionBuilder)"]
    func["func: &mut Function"]
    func_ctx["func_ctx: &mut FunctionBuilderContext"]
    srcloc["srcloc: ir::SourceLoc"]
    position["position: PackedOption<Block>"]
    
    FunctionBuilderContext["FunctionBuilderContext (cranelift_frontend::frontend::FunctionBuilderContext)"]
    ssa["ssa: SSABuilder"]
    status["status: SecondaryMap<Block, BlockStatus>"]
    variables["variables: PrimaryMap<Variable, Type>"]
    safepoints["safepoints: SafepointSpiller"]
    
    SSABuilder["SSABuilder (cranelift_frontend::ssa::SSABuilder)"]
    ssa_variables["variables: SecondaryMap<Variable, SecondaryMap<Block, PackedOption<Value>>>"]
    ssa_ssa_blocks["ssa_blocks: SecondaryMap<Block, SSABlockData>"]
    
    FuncInstBuilder["FuncInstBuilder (cranelift_frontend::frontend::FuncInstBuilder)"]
    
    FunctionBuilder --> func
    FunctionBuilder --> func_ctx
    FunctionBuilder --> srcloc
    FunctionBuilder --> position
    
    func_ctx --> FunctionBuilderContext
    FunctionBuilderContext --> ssa
    FunctionBuilderContext --> status
    FunctionBuilderContext --> variables
    FunctionBuilderContext --> safepoints
    
    ssa --> SSABuilder
    SSABuilder --> ssa_variables
    SSABuilder --> ssa_ssa_blocks
    
    FunctionBuilder -- "ins()" --> FuncInstBuilder
    FunctionBuilder -- "def_var(Variable, Value)" --> ssa
    FunctionBuilder -- "use_var(Variable) -> Value" --> ssa
    FunctionBuilder -- "seal_block(Block)" --> ssa
```

Sources: [cranelift/frontend/src/frontend.rs:30-50](), [cranelift/frontend/src/ssa.rs:33-60]()

### SSA Construction
The `SSABuilder` manages the mapping between high-level variables and SSA values.
- `def_var`: Assigns a `Value` to a `Variable` within a specific `Block` [cranelift/frontend/src/ssa.rs:36-38]().
- `use_var`: Retrieves the `Value` for a `Variable`. If the variable was defined in a predecessor block, `SSABuilder` automatically inserts block parameters (phi nodes) [cranelift/frontend/src/ssa.rs:41-43]().
- `seal_block`: Notifies the builder that all predecessors for a block have been discovered, allowing it to finalize phi nodes [cranelift/frontend/src/ssa.rs:30-32]().

## Compilation Pipeline Stages

The compilation process in Cranelift, managed by the `Context` struct, involves several distinct stages. These stages transform the initial Cranelift IR into optimized machine code.

**Cranelift Compilation Pipeline**

```mermaid
graph TD
    A[Initial CLIF IR] --> B{Context::optimize()};
    B --> B1[nan_canonicalization (if enabled)];
    B1 --> B2[verify_if];
    B2 --> B3[compute_cfg];
    B3 --> B4[compute_domtree];
    B4 --> B5[eliminate_unreachable_code];
    B5 --> B6[remove_constant_phis];
    B6 --> B7[resolve_all_aliases];
    B7 --> B8[egraph_pass (if opt_level != None)];
    B8 --> C{TargetIsa::compile_function()};
    C --> C1[Instruction Selection (ISLE)];
    C1 --> C2[Register Allocation (regalloc2)];
    C2 --> C3[Code Emission];
    C3 --> D[CompiledCode];

    subgraph Context::compile_stencil
        B --> C
    end
```

Sources: [cranelift/codegen/src/context.rs:131-153](), [cranelift/codegen/src/context.rs:159-198]()

1.  **Initial CLIF IR**: The function starts as Cranelift IR, typically built using `FunctionBuilder`.
2.  **`Context::optimize()`**: This phase performs various IR-level optimizations:
    *   `nan_canonicalization`: Ensures NaN values are canonicalized if enabled by flags [cranelift/codegen/src/context.rs:181-183]().
    *   `verify_if`: Verifies the IR's correctness [cranelift/codegen/src/context.rs:185-185]().
    *   `compute_cfg`: Computes the Control Flow Graph [cranelift/codegen/src/context.rs:187-187]().
    *   `compute_domtree`: Computes the Dominator Tree [cranelift/codegen/src/context.rs:188-188]().
    *   `eliminate_unreachable_code`: Removes code that cannot be reached [cranelift/codegen/src/context.rs:189-189]().
    *   `remove_constant_phis`: Optimizes phi nodes with constant arguments [cranelift/codegen/src/context.rs:190-190]().
    *   `resolve_all_aliases`: Resolves memory aliases [cranelift/codegen/src/context.rs:192-192]().
    *   `egraph_pass`: Applies e-graph based optimizations if the optimization level is not `None` [cranelift/codegen/src/context.rs:194-196]().
3.  **`TargetIsa::compile_function()`**: This is the backend-specific code generation phase:
    *   **Instruction Selection**: Transforms Cranelift IR instructions into machine-specific instructions, often using ISLE (Instruction Selection Logic Engine).
    *   **Register Allocation**: Assigns physical registers to virtual registers using `regalloc2` [cranelift/codegen/src/context.rs:146-146]().
    *   **Code Emission**: Generates the final binary machine code.
4.  **CompiledCode**: The output is `CompiledCode`, containing the machine code and associated metadata.

## Verification System

Cranelift includes a `verifier` to ensure the IR is well-formed before and after optimization passes. It checks:
- **Block Integrity**: Every block ends in a terminator [cranelift/codegen/src/verifier/mod.rs:8-9]().
- **SSA Form**: Values used by an instruction must dominate that instruction [cranelift/codegen/src/verifier/mod.rs:23-24]().
- **Type Checking**: Operands must match the opcode's type constraints [cranelift/codegen/src/verifier/mod.rs:33-35]().
- **CFG Integrity**: Branches and jumps must match the Control Flow Graph [cranelift/codegen/src/verifier/mod.rs:27-28]().

Sources: [cranelift/codegen/src/verifier/mod.rs:1-65]()

---

# Page: Instruction Selection and Lowering

# Instruction Selection and Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/ctxhash.rs](cranelift/codegen/src/ctxhash.rs)
- [cranelift/codegen/src/egraph/cost.rs](cranelift/codegen/src/egraph/cost.rs)
- [cranelift/codegen/src/egraph/elaborate.rs](cranelift/codegen/src/egraph/elaborate.rs)
- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)
- [cranelift/codegen/src/opts/README.md](cranelift/codegen/src/opts/README.md)
- [cranelift/codegen/src/opts/arithmetic.isle](cranelift/codegen/src/opts/arithmetic.isle)
- [cranelift/codegen/src/opts/bitops.isle](cranelift/codegen/src/opts/bitops.isle)
- [cranelift/codegen/src/opts/cprop.isle](cranelift/codegen/src/opts/cprop.isle)
- [cranelift/codegen/src/opts/extends.isle](cranelift/codegen/src/opts/extends.isle)
- [cranelift/codegen/src/opts/selects.isle](cranelift/codegen/src/opts/selects.isle)
- [cranelift/codegen/src/opts/shifts.isle](cranelift/codegen/src/opts/shifts.isle)
- [cranelift/codegen/src/opts/spaceship.isle](cranelift/codegen/src/opts/spaceship.isle)
- [cranelift/codegen/src/scoped_hash_map.rs](cranelift/codegen/src/scoped_hash_map.rs)
- [cranelift/filetests/filetests/egraph/arithmetic-precise.clif](cranelift/filetests/filetests/egraph/arithmetic-precise.clif)
- [cranelift/filetests/filetests/egraph/arithmetic.clif](cranelift/filetests/filetests/egraph/arithmetic.clif)
- [cranelift/filetests/filetests/egraph/bitops.clif](cranelift/filetests/filetests/egraph/bitops.clif)
- [cranelift/filetests/filetests/egraph/cprop-splat.clif](cranelift/filetests/filetests/egraph/cprop-splat.clif)
- [cranelift/filetests/filetests/egraph/cprop.clif](cranelift/filetests/filetests/egraph/cprop.clif)
- [cranelift/filetests/filetests/egraph/extends.clif](cranelift/filetests/filetests/egraph/extends.clif)
- [cranelift/filetests/filetests/egraph/fold-bitops.clif](cranelift/filetests/filetests/egraph/fold-bitops.clif)
- [cranelift/filetests/filetests/egraph/issue-10409.clif](cranelift/filetests/filetests/egraph/issue-10409.clif)
- [cranelift/filetests/filetests/egraph/issue-7875.clif](cranelift/filetests/filetests/egraph/issue-7875.clif)
- [cranelift/filetests/filetests/egraph/licm.clif](cranelift/filetests/filetests/egraph/licm.clif)
- [cranelift/filetests/filetests/egraph/remat.clif](cranelift/filetests/filetests/egraph/remat.clif)
- [cranelift/filetests/filetests/egraph/select.clif](cranelift/filetests/filetests/egraph/select.clif)
- [cranelift/filetests/filetests/egraph/selects.clif](cranelift/filetests/filetests/egraph/selects.clif)
- [cranelift/filetests/filetests/egraph/shifts.clif](cranelift/filetests/filetests/egraph/shifts.clif)
- [cranelift/filetests/filetests/egraph/skeleton.clif](cranelift/filetests/filetests/egraph/skeleton.clif)
- [cranelift/filetests/filetests/egraph/spaceship.clif](cranelift/filetests/filetests/egraph/spaceship.clif)
- [cranelift/filetests/filetests/isa/aarch64/extr.clif](cranelift/filetests/filetests/isa/aarch64/extr.clif)
- [cranelift/filetests/filetests/runtests/arithmetic.clif](cranelift/filetests/filetests/runtests/arithmetic.clif)
- [cranelift/filetests/filetests/runtests/bitops.clif](cranelift/filetests/filetests/runtests/bitops.clif)
- [cranelift/filetests/filetests/runtests/fold-bitops.clif](cranelift/filetests/filetests/runtests/fold-bitops.clif)
- [cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif](cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif)
- [cranelift/filetests/filetests/runtests/issue-6859.clif](cranelift/filetests/filetests/runtests/issue-6859.clif)
- [cranelift/filetests/filetests/runtests/select.clif](cranelift/filetests/filetests/runtests/select.clif)
- [cranelift/isle/docs/language-reference.md](cranelift/isle/docs/language-reference.md)
- [cranelift/isle/isle/build.rs](cranelift/isle/isle/build.rs)
- [cranelift/isle/isle/isle_examples/run/tuple_variants.isle](cranelift/isle/isle/isle_examples/run/tuple_variants.isle)
- [cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs](cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs)
- [cranelift/isle/isle/src/ast.rs](cranelift/isle/isle/src/ast.rs)
- [cranelift/isle/isle/src/codegen.rs](cranelift/isle/isle/src/codegen.rs)
- [cranelift/isle/isle/src/compile.rs](cranelift/isle/isle/src/compile.rs)
- [cranelift/isle/isle/src/error.rs](cranelift/isle/isle/src/error.rs)
- [cranelift/isle/isle/src/lexer.rs](cranelift/isle/isle/src/lexer.rs)
- [cranelift/isle/isle/src/lib.rs](cranelift/isle/isle/src/lib.rs)
- [cranelift/isle/isle/src/overlap.rs](cranelift/isle/isle/src/overlap.rs)
- [cranelift/isle/isle/src/parser.rs](cranelift/isle/isle/src/parser.rs)
- [cranelift/isle/isle/src/printer.rs](cranelift/isle/isle/src/printer.rs)
- [cranelift/isle/isle/src/sema.rs](cranelift/isle/isle/src/sema.rs)
- [cranelift/isle/isle/src/trie_again.rs](cranelift/isle/isle/src/trie_again.rs)
- [cranelift/isle/isle/tests/run_tests.rs](cranelift/isle/isle/tests/run_tests.rs)
- [cranelift/isle/islec/Cargo.toml](cranelift/isle/islec/Cargo.toml)
- [cranelift/isle/islec/src/main.rs](cranelift/isle/islec/src/main.rs)
- [tests/disas/aarch64-extr.wat](tests/disas/aarch64-extr.wat)
- [tests/disas/i128-cmp.wat](tests/disas/i128-cmp.wat)
- [tests/disas/x64-optimize-vector-types.wat](tests/disas/x64-optimize-vector-types.wat)
- [tests/misc_testsuite/aarch64-extr.wast](tests/misc_testsuite/aarch64-extr.wast)

</details>



## Purpose and Scope

This document describes the instruction selection and lowering phase in Cranelift's compilation pipeline. During this phase, high-level Cranelift IR instructions are transformed into low-level machine instructions (**VCode**) with virtual registers. The lowering process uses pattern-matching rules written in **ISLE** (Instruction Selection Lowering Expressions) to select efficient instruction sequences for each target architecture.

For information about the Cranelift IR structure that serves as input to this phase, see [Core Architecture and IR](4.1.1). For information about what happens after lowering (register allocation and code emission), see [Register Allocation](4.1.3) and [Code Emission and Optimization](4.1.4).

## Lowering Pipeline Overview

The compilation backend pipeline starts from optimized IR and ends in binary emission. The `compile` function in `cranelift/codegen/src/machinst/compile.rs` orchestrates this flow.

```mermaid
graph TB
    CLIF["Cranelift IR<br/>(SSA form)"]
    Lower["Lower Context<br/>Lower&lt;MInst&gt;"]
    ISLE["ISLE Pattern Matching<br/>generated_code::lower()"]
    VCode["VCode<br/>(Virtual Registers)"]
    
    CLIF --> Lower
    Lower --> ISLE
    ISLE --> VCode
    
    subgraph "Per Backend"
        X64_Lower["X64Backend::compile_vcode()"]
        AArch64_Lower["AArch64Backend::compile_vcode()"]
        ISLE_Rules["ISLE Rules<br/>.isle files"]
        
        ISLE --> X64_Lower
        ISLE --> AArch64_Lower
        ISLE_Rules -.compiles to.-> ISLE
    end
    
    subgraph "Supporting Infrastructure"
        Amode["Address Mode Selection<br/>to_amode()"]
        Immediates["Immediate Handling<br/>imm12_from_value()"]
        Extends["Extension Folding<br/>extended_value_from_value()"]
        
        ISLE --> Amode
        ISLE --> Immediates
        ISLE --> Extends
    end
    
    VCode --> RegAlloc["Register Allocation<br/>regalloc2::run()"]
```

**Lowering Pipeline Flow**

The lowering process begins with Cranelift IR instructions and produces VCode (virtual-register machine code). The `Lower` context provides utilities for querying the IR and tracking lowering state, while ISLE-generated pattern matchers select optimal instruction sequences.

Sources: [cranelift/codegen/src/machinst/lower.rs:1-20](), [cranelift/codegen/src/machinst/compile.rs:15-41](), [cranelift/codegen/src/isa/x64/mod.rs:60-72]()

## The Lower Context

The `Lower<I: VCodeInst>` struct provides the primary interface for instruction lowering. It encapsulates the state needed during lowering and provides methods for querying the IR and emitting machine instructions.

```mermaid
graph LR
    Lower["Lower&lt;I&gt;"]
    
    subgraph "Key Methods"
        put_input["put_input_in_regs()<br/>Get value in register(s)"]
        get_input["get_input_as_source_or_const()<br/>Query value source"]
        emit["emit()<br/>Emit machine instruction"]
        alloc_tmp["alloc_tmp()<br/>Allocate temp register"]
        sink["sink_inst()<br/>Mark instruction as merged"]
    end
    
    subgraph "State"
        DFG["DataFlowGraph<br/>IR queries"]
        VCodeBuilder["VCodeBuilder<br/>Output accumulator"]
        Sigs["SigSet<br/>Signature set"]
    end
    
    Lower --> put_input
    Lower --> get_input
    Lower --> emit
    Lower --> alloc_tmp
    Lower --> sink
    
    Lower --> DFG
    Lower --> VCodeBuilder
    Lower --> Sigs
```

**Lower Context Structure**

The `Lower` context provides both IR query capabilities and output accumulation. Key methods include `put_input_in_regs()` for materializing values in registers and `emit()` for generating machine instructions into the `VCodeBuilder`.

**Key Data Structures:**

| Component | Type | Purpose |
|-----------|------|---------|
| `Lower<I>` | Generic context | Main lowering coordinator [cranelift/codegen/src/machinst/lower.rs:155-200]() |
| `InputSourceInst` | Enum | Represents value source: `UniqueUse`, `Use`, or `None` [cranelift/codegen/src/machinst/lower.rs:90-104]() |
| `NonRegInput` | Struct | Describes a value available as a constant or instruction [cranelift/codegen/src/machinst/lower.rs:70-83]() |
| `InstOutput` | Type | Vector of `ValueRegs`, representing instruction outputs [cranelift/codegen/src/machinst/lower.rs:33-33]() |

Sources: [cranelift/codegen/src/machinst/lower.rs:155-200](), [cranelift/codegen/src/machinst/lower.rs:70-116]()

## ISLE: Instruction Selection Language

ISLE is a domain-specific language for expressing instruction selection rules. Rules are written declaratively and compiled into Rust code that performs pattern matching on the IR.

```mermaid
graph TB
    subgraph "ISLE Source Files"
        InstIsle["inst.isle<br/>MInst type definitions"]
        LowerIsle["lower.isle<br/>Lowering rules"]
        ArithmeticIsle["arithmetic.isle<br/>Arithmetic rewrites"]
        BitopsIsle["bitops.isle<br/>Bitwise operation rewrites"]
        CpropIsle["cprop.isle<br/>Constant propagation"]
        ExtendsIsle["extends.isle<br/>Extension rewrites"]
        SelectsIsle["selects.isle<br/>Select rewrites"]
        ShiftsIsle["shifts.isle<br/>Shift rewrites"]
    end
    
    subgraph "ISLE Compiler (islec)"
        Parser["Parser (parser.rs)"]
        Sema["Semantic Analysis (sema.rs)"]
        Codegen["Rust Codegen (codegen.rs)"]
        Parser --> Sema
        Sema --> Codegen
    end
    
    subgraph "Generated Code"
        GeneratedCode["generated_code.rs<br/>Pattern matchers"]
        Constructors["constructor_lower()"]
        Extractors["Extractor functions"]
        
        GeneratedCode --> Constructors
        GeneratedCode --> Extractors
    end
    
    InstIsle --> Parser
    LowerIsle --> Parser
    ArithmeticIsle --> Parser
    BitopsIsle --> Parser
    CpropIsle --> Parser
    ExtendsIsle --> Parser
    SelectsIsle --> Parser
    ShiftsIsle --> Parser
    
    Codegen --> GeneratedCode
    
    subgraph "Runtime Integration"
        IsleContext["IsleContext trait"]
        BackendMethods["Backend-specific helpers"]
        
        Constructors --> IsleContext
        IsleContext --> BackendMethods
    end
```

**ISLE Architecture**

ISLE rules are compiled into Rust code that implements pattern matching. The ISLE compiler (`islec`) performs semantic analysis via `TypeEnv` and `TermEnv` before generating Rust source code. The `islec` tool is defined in [cranelift/isle/islec/src/main.rs]().

**Key ISLE Components:**

| Component | Role | File |
|-----------|------|------|
| `TypeEnv` | Manages ISLE types (Builtin, Enum, Primitive) | [cranelift/isle/isle/src/sema.rs:60-82]() |
| `TermEnv` | Manages ISLE terms and rewrite rules | [cranelift/isle/isle/src/sema.rs:44-50]() |
| `Codegen` | Generates Rust `match` arms and control flow | [cranelift/isle/isle/src/codegen.rs:68-73]() |
| `RuleSet` | A collection of rules for a specific term | [cranelift/isle/isle/src/trie_again.rs:9-9]() |
| `ast` | Abstract Syntax Tree for ISLE | [cranelift/isle/isle/src/ast.rs]() |
| `parser` | Parses ISLE source into AST | [cranelift/isle/isle/src/parser.rs]() |
| `lexer` | Lexical analysis for ISLE | [cranelift/isle/isle/src/lexer.rs]() |

Sources: [cranelift/isle/isle/src/sema.rs:1-15](), [cranelift/isle/isle/src/codegen.rs:1-12](), [cranelift/isle/docs/language-reference.md:14-51](), [cranelift/isle/islec/src/main.rs]()

## Pattern Matching and Rule Priority

ISLE uses a priority-based system where multiple rules can match the same pattern. Rules are assigned numeric priorities (defaulting to 0), and the highest-priority matching rule is selected.

```mermaid
graph TD
    Input["IR Instruction<br/>(iadd x y)"]
    
    subgraph "Rule Selection"
        R1["Rule Priority 0<br/>Base case"]
        R2["Rule Priority 5<br/>Sinkable load right"]
        R3["Rule Priority 10<br/>Immediate folding"]
    end
    
    Input --> Check1{Match R3?}
    Check1 -->|Yes| R3
    Check1 -->|No| Check2{Match R2?}
    Check2 -->|Yes| R2
    Check2 -->|No| Check3{Match R1?}
    Check3 -->|Yes| R1
    Check3 -->|No| Error["No match<br/>Compilation error"]
    
    R3 --> Selected["Selected Rule<br/>Generate Instructions"]
    R2 --> Selected
    R1 --> Selected
```

**Rule Priority Example**

Higher-priority rules are tried first. This allows specialized patterns (like folding an immediate into an `add` instruction) to be selected before more general fallback rules. The ISLE compiler organizes these into a decision tree for efficiency. Examples of such rules can be found in `cranelift/codegen/src/opts/arithmetic.isle` [cranelift/codegen/src/opts/arithmetic.isle:8-11](), `cranelift/codegen/src/opts/bitops.isle` [cranelift/codegen/src/opts/bitops.isle:4-7](), `cranelift/codegen/src/opts/cprop.isle` [cranelift/codegen/src/opts/cprop.isle:4-7](), `cranelift/codegen/src/opts/extends.isle` [cranelift/codegen/src/opts/extends.isle:4-7](), `cranelift/codegen/src/opts/selects.isle` [cranelift/codegen/src/opts/selects.isle:4-7](), and `cranelift/codegen/src/opts/shifts.isle` [cranelift/codegen/src/opts/shifts.isle:4-7]().

Sources: [cranelift/isle/docs/language-reference.md:131-152](), [cranelift/isle/isle/src/trie_again.rs:9-15](), [cranelift/codegen/src/opts/arithmetic.isle:8-11](), [cranelift/codegen/src/opts/bitops.isle:4-7](), [cranelift/codegen/src/opts/cprop.isle:4-7](), [cranelift/codegen/src/opts/extends.isle:4-7](), [cranelift/codegen/src/opts/selects.isle:4-7](), [cranelift/codegen/src/opts/shifts.isle:4-7]()

## VCode: Virtual-Register Machine Code

After lowering, instructions are stored in the `VCode` container. `VCode` is a CFG of basic blocks containing machine instructions (`MachInst`) that still use virtual registers.

```mermaid
graph LR
    VCode["VCode&lt;I&gt;"]
    
    subgraph "Storage"
        insts["insts: Vec&lt;I&gt;"]
        operands["operands: Vec&lt;Operand&gt;"]
        blocks["block_ranges: Ranges"]
    end
    
    subgraph "Metadata"
        srclocs["srclocs: Vec&lt;RelSourceLoc&gt;"]
        stack_maps["user_stack_maps: FxHashMap"]
        debug_tags["debug_tags: FxHashMap"]
    end
    
    VCode --> insts
    VCode --> operands
    VCode --> blocks
    VCode --> srclocs
    VCode --> stack_maps
    VCode --> debug_tags
```

**VCode Structure**

`VCode` maintains a flattened list of instructions and operands. It separates the logical CFG structure (blocks and successors) from the physical instruction storage to facilitate register allocation and binary emission.

**Key VCode Attributes:**
- **Immutable**: Once produced by lowering, the `VCode` itself is not modified by register allocation.
- **Operand Flattening**: Operands are stored in a single flattened array (`operands`) for efficient access by `regalloc2`.
- **Branch Handling**: Blocks must be terminated by unconditional branches, conditional branches (two targets), or returns.

Sources: [cranelift/codegen/src/machinst/vcode.rs:1-18](), [cranelift/codegen/src/machinst/vcode.rs:91-175]()

## Backend Lowering Integration

Each architecture backend implements the `LowerBackend` trait. This trait defines how to lower individual instructions and branches.

```mermaid
graph TB
    subgraph "Generic Infrastructure"
        LowerBackend["LowerBackend trait"]
        Lower["Lower&lt;MInst&gt;"]
    end
    
    subgraph "X64 Backend"
        X64Backend["X64Backend"]
        X64_lower["X64Backend::lower()"]
        
        X64Backend -.implements.-> LowerBackend
        X64_lower --> X64_isle["ISLE Generated Code"]
    end
    
    subgraph "AArch64 Backend"
        AArch64Backend["AArch64Backend"]
        AArch64_lower["AArch64Backend::lower()"]
        
        AArch64Backend -.implements.-> LowerBackend
        AArch64_lower --> AArch64_isle["ISLE Generated Code"]
    end

    subgraph "S390x Backend"
        S390xBackend["S390xBackend"]
        S390x_lower["S390xBackend::lower()"]
        
        S390xBackend -.implements.-> LowerBackend
        S390x_lower --> S390x_isle["ISLE Generated Code"]
    end

    subgraph "RISCV64 Backend"
        RISCV64Backend["RISCV64Backend"]
        RISCV64_lower["RISCV64Backend::lower()"]
        
        RISCV64Backend -.implements.-> LowerBackend
        RISCV64_lower --> RISCV64_isle["ISLE Generated Code"]
    end
    
    LowerBackend --> Lower
    Lower --> X64_lower
    Lower --> AArch64_lower
    Lower --> S390x_lower
    Lower --> RISCV64_lower
```

**Backend Integration**

The `LowerBackend::lower` method is the primary entry point. It takes a `Lower` context and an IR `Inst`, returning an `Option<InstOutput>`.

**Key Trait Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `lower()` | Lower a single CLIF instruction | `Option<InstOutput>` [cranelift/codegen/src/machinst/lower.rs:132-132]() |
| `lower_branch()` | Lower a block-terminating branch group | `Option<()>` [cranelift/codegen/src/machinst/lower.rs:138-143]() |
| `maybe_pinned_reg()` | Provide fixed register for pinned values | `Option<Reg>` [cranelift/codegen/src/machinst/lower.rs:148-150]() |

Sources: [cranelift/codegen/src/machinst/lower.rs:119-151](), [cranelift/codegen/src/isa/x64/mod.rs:75-100](), [cranelift/codegen/src/isa/aarch64/mod.rs:67-92](), [cranelift/codegen/src/isa/s390x/mod.rs](), [cranelift/codegen/src/isa/riscv64/mod.rs]()

## Branch Optimization and MachBuffer

During the final binary emission, Cranelift uses a `MachBuffer` to handle branch targets, fixups, and peephole optimizations.

```mermaid
graph TD
    VCode_Emit["VCode::emit()"]
    MachBuffer["MachBuffer&lt;Final&gt;"]
    
    subgraph "Peephole Optimizations"
        Branch_Threading["Branch Threading"]
        Cond_Inversion["Condition Inversion"]
        Nop_Removal["Redundant Jump Removal"]
    end
    
    subgraph "Fixups"
        Islands["Constant Islands"]
        Veneers["Branch Veneers"]
    end
    
    VCode_Emit --> MachBuffer
    MachBuffer --> Branch_Threading
    MachBuffer --> Cond_Inversion
    MachBuffer --> Nop_Removal
    
    MachBuffer --> Islands
    MachBuffer --> Veneers
```

**MachBuffer Workflow**

The `MachBuffer` solves three main problems:
1. **Forward Branches**: Targets are not known until code is emitted.
2. **Range Limits**: Many architectures have limited branch ranges (e.g., AArch64 +/- 1MB for conditional branches).
3. **Suboptimal Patterns**: Regalloc can introduce empty blocks or redundant jumps.

The buffer tracks "latest branches" and can truncate/rewrite them if a better pattern is found (e.g., inverting a conditional branch to fall through to the next block).

Sources: [cranelift/codegen/src/machinst/buffer.rs:5-21](), [cranelift/codegen/src/machinst/buffer.rs:23-53](), [cranelift/codegen/src/machinst/buffer.rs:63-107]()

---

# Page: Register Allocation

# Register Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/reg.rs](cranelift/codegen/src/machinst/reg.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)

</details>



## Purpose and Scope

This page describes the register allocation phase in Cranelift's code generation pipeline. Register allocation transforms VCode (virtual-register code) with unlimited virtual registers into code that uses only physical machine registers. This involves assigning physical registers to virtual registers, inserting spills and reloads when necessary, and handling register constraints imposed by instruction encodings.

For information about the instruction lowering phase that produces VCode, see [4.1.2 Instruction Selection and Lowering](). For details about the final code emission phase, see [4.1.4 Code Emission and Optimization]().

## Overview

Register allocation in Cranelift is performed by the external `regalloc2` library. The compilation pipeline integrates this by lowering Cranelift IR into `VCode` [cranelift/codegen/src/machinst/vcode.rs:91-91](), which implements the `regalloc2::Function` trait [cranelift/codegen/src/machinst/vcode.rs:1366-1366]().

The process occurs in `compile::compile` [cranelift/codegen/src/machinst/compile.rs:15-15](), which orchestrates:
1.  **Lowering**: Converting IR to `VCode` [cranelift/codegen/src/machinst/compile.rs:32-41]().
2.  **Allocation**: Running the `regalloc2` solver [cranelift/codegen/src/machinst/compile.rs:51-73]().
3.  **Validation**: Optionally checking the allocation for correctness [cranelift/codegen/src/machinst/compile.rs:76-87]().

Sources: [cranelift/codegen/src/machinst/compile.rs:15-90](), [cranelift/codegen/src/machinst/mod.rs:16-44](), [cranelift/codegen/src/machinst/vcode.rs:1-18]()

## Compilation Pipeline with Register Allocation

```mermaid
graph TB
    IR["ir::Function<br/>(SSA IR)"]
    Lower["Lower::lower()<br/>cranelift/codegen/src/machinst/lower.rs"]
    VCode["VCode&lt;I&gt;<br/>cranelift/codegen/src/machinst/vcode.rs"]
    RegallocRun["regalloc2::run_with_ctx()<br/>(External Crate)"]
    Output["regalloc2::Ctx.output<br/>(Assignments & Edits)"]
    Emit["VCode::emit()<br/>cranelift/codegen/src/machinst/vcode.rs"]
    
    IR --> Lower
    Lower --> VCode
    VCode --> RegallocRun
    RegallocRun --> Output
    VCode --> Emit
    Output --> Emit
```
**Diagram: Register Allocation Data Flow**

The `VCode` container holds machine instructions with virtual registers. The `regalloc2::run_with_ctx` function consumes a reference to `VCode` and produces an `Output` structure within the `regalloc2::Ctx` containing the mapping of virtual registers to physical registers or stack slots, along with necessary "edits" (moves/spills).

Sources: [cranelift/codegen/src/machinst/compile.rs:23-90](), [cranelift/codegen/src/machinst/mod.rs:16-45]()

## VCode Preparation for regalloc2

To interface with `regalloc2`, `VCode` maintains several flattened arrays and maps that describe the requirements of the machine instructions.

### VCode Data Structures

| Field | Type | Role |
| :--- | :--- | :--- |
| `insts` | `Vec<I>` | The actual machine instructions (e.g., `x64::Inst`) [cranelift/codegen/src/machinst/vcode.rs:96-96](). |
| `operands` | `Vec<Operand>` | A flattened array of all register operands in the function [cranelift/codegen/src/machinst/vcode.rs:119-119](). |
| `operand_ranges` | `Ranges` | Maps instruction indices to slices of the `operands` array [cranelift/codegen/src/machinst/vcode.rs:124-124](). |
| `clobbers` | `FxHashMap<InsnIndex, PRegSet>` | Sparse map of physical registers destroyed by specific instructions (e.g., calls) [cranelift/codegen/src/machinst/vcode.rs:127-127](). |
| `vreg_types` | `Vec<Type>` | IR-level types for every virtual register, used for spill/reload sizing [cranelift/codegen/src/machinst/vcode.rs:93-93]().

### Register Representation
Cranelift uses a `Reg` type that can represent virtual registers, physical registers, or spill slots [cranelift/codegen/src/machinst/reg.rs:47-49]().
*   **Pinned VRegs**: The first 192 virtual registers are "pinned" to physical registers [cranelift/codegen/src/machinst/reg.rs:16-16]().
*   **User VRegs**: Registers generated during lowering start after the pinned range [cranelift/codegen/src/machinst/reg.rs:34-40]().

Sources: [cranelift/codegen/src/machinst/vcode.rs:91-175](), [cranelift/codegen/src/machinst/reg.rs:1-132]()

## Operand Collection and Constraints

The `regalloc2` library requires precise knowledge of how each instruction uses registers. This is gathered via the `MachInst::get_operands` trait method [cranelift/codegen/src/machinst/mod.rs:96-96]().

### Operand Visitor Pattern

```mermaid
graph TD
    VCodeBuilder["VCodeBuilder::push()"]
    GetOps["MachInst::get_operands()"]
    Collector["OperandCollector (Internal)"]
    VCodeOps["VCode.operands (Vec&lt;Operand&gt;)"]
    
    VCodeBuilder --> GetOps
    GetOps --> Collector
    Collector --> VCodeOps
```
**Diagram: Operand Collection Mechanism**

When an instruction is added to `VCode`, the backend's `get_operands` implementation is called. It uses an `OperandVisitor` to report every register use, definition, or modification, along with constraints like `FixedReg` or `Reuse` [cranelift/codegen/src/machinst/vcode.rs:517-564]().

Sources: [cranelift/codegen/src/machinst/mod.rs:96-96](), [cranelift/codegen/src/machinst/vcode.rs:517-564]()

## Allocation Algorithms: Ion and FastAlloc

Wasmtime exposes two algorithms from `regalloc2` via the `RegallocAlgorithm` setting [cranelift/codegen/src/machinst/compile.rs:60-63]().

### 1. Ion (Backtracking)
*   **Purpose**: High-quality code generation.
*   **Mechanism**: A backtracking allocator that performs live-range splitting and priority-based eviction.
*   **Selection**: Mapped from `RegallocAlgorithm::Backtracking` [cranelift/codegen/src/machinst/compile.rs:61-61]().

### 2. FastAlloc (Single-Pass)
*   **Purpose**: Maximum compilation speed.
*   **Mechanism**: A single-pass, greedy allocator that does not backtrack.
*   **Selection**: Mapped from `RegallocAlgorithm::SinglePass` [cranelift/codegen/src/machinst/compile.rs:62-62]().

Sources: [cranelift/codegen/src/machinst/compile.rs:51-73](), [cranelift/codegen/src/settings.rs:1-100]() (inferred from `RegallocAlgorithm` usage).

## Spilling Strategies and Stack Frame Integration

When the number of live virtual registers exceeds the available physical registers, `regalloc2` designates certain virtual registers to reside in "spill slots" on the stack.

### Spill Handling
*   **Spill Slots**: Allocated as `SpillSlot` indices in the `regalloc2::Output` [cranelift/codegen/src/machinst/reg.rs:104-110]().
*   **Edits**: The allocator produces a list of `Edit` operations (Move, Spill, or Reload) that must be inserted into the instruction stream [cranelift/codegen/src/machinst/vcode.rs:1016-1050]().
*   **Stack Map**: `VCode` tracks `user_stack_maps` for safepoints to ensure the garbage collector can find references even if they are spilled [cranelift/codegen/src/machinst/vcode.rs:98-104]().

### Frame Layout Finalization
Once allocation is complete, the `VCode` computes the final clobber set and function call metadata [cranelift/codegen/src/machinst/vcode.rs:687-687](). This information is passed to the ABI machine spec (e.g., `X64ABIMachineSpec`) to finalize the stack frame, including space for the spill slots calculated by the allocator [cranelift/codegen/src/machinst/vcode.rs:792-806]().

Sources: [cranelift/codegen/src/machinst/vcode.rs:687-806](), [cranelift/codegen/src/machinst/reg.rs:104-110]()

## Integration with Architecture Backends

Every architecture backend (x64, AArch64, s390x, RISC-V, Pulley) follows the same pattern for register allocation integration.

| Backend | Implementation Entry Point |
| :--- | :--- |
| **x64** | `X64Backend::compile_vcode` [cranelift/codegen/src/isa/x64/mod.rs:60-72]() |
| **AArch64** | `AArch64Backend::compile_vcode` [cranelift/codegen/src/isa/aarch64/mod.rs:54-64]() |
| **s390x** | `S390xBackend::compile_vcode` [cranelift/codegen/src/isa/s390x/mod.rs:52-62]() |
| **RISC-V** | `Riscv64Backend::compile_vcode` [cranelift/codegen/src/isa/riscv64/mod.rs:53-63]() |
| **Pulley** | `PulleyBackend::compile_vcode` [cranelift/codegen/src/isa/pulley_shared/mod.rs:121-145]() |

These backends call the generic `compile::compile` function, passing their specific `LowerBackend` and `TargetIsa` implementations.

Sources: [cranelift/codegen/src/isa/x64/mod.rs:60-72](), [cranelift/codegen/src/isa/aarch64/mod.rs:54-64](), [cranelift/codegen/src/isa/s390x/mod.rs:52-62](), [cranelift/codegen/src/isa/riscv64/mod.rs:53-63](), [cranelift/codegen/src/isa/pulley_shared/mod.rs:121-145]()

---

# Page: Code Emission and Optimization

# Code Emission and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/binemit/mod.rs](cranelift/codegen/src/binemit/mod.rs)
- [cranelift/codegen/src/ir/libcall.rs](cranelift/codegen/src/ir/libcall.rs)
- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)
- [cranelift/filetests/filetests/isa/riscv64/call.clif](cranelift/filetests/filetests/isa/riscv64/call.clif)
- [cranelift/filetests/filetests/isa/s390x/constants.clif](cranelift/filetests/filetests/isa/s390x/constants.clif)
- [cranelift/filetests/src/test_compile.rs](cranelift/filetests/src/test_compile.rs)
- [cranelift/jit/examples/jit-minimal.rs](cranelift/jit/examples/jit-minimal.rs)
- [cranelift/jit/src/backend.rs](cranelift/jit/src/backend.rs)
- [cranelift/jit/src/compiled_blob.rs](cranelift/jit/src/compiled_blob.rs)
- [cranelift/jit/tests/basic.rs](cranelift/jit/tests/basic.rs)
- [cranelift/module/src/data_context.rs](cranelift/module/src/data_context.rs)
- [cranelift/module/src/lib.rs](cranelift/module/src/lib.rs)
- [cranelift/module/src/module.rs](cranelift/module/src/module.rs)
- [cranelift/object/src/backend.rs](cranelift/object/src/backend.rs)
- [cranelift/object/tests/basic.rs](cranelift/object/tests/basic.rs)
- [cranelift/src/bugpoint.rs](cranelift/src/bugpoint.rs)
- [cranelift/src/compile.rs](cranelift/src/compile.rs)
- [cranelift/src/disasm.rs](cranelift/src/disasm.rs)
- [cranelift/tests/bugpoint_consts.clif](cranelift/tests/bugpoint_consts.clif)
- [cranelift/tests/bugpoint_consts_expected.clif](cranelift/tests/bugpoint_consts_expected.clif)
- [cranelift/tests/bugpoint_test.clif](cranelift/tests/bugpoint_test.clif)
- [cranelift/tests/bugpoint_test_expected.clif](cranelift/tests/bugpoint_test_expected.clif)

</details>



This document covers the code emission and optimization phase of Cranelift's backend, focusing on how machine instructions are converted to binary code and optimized for final execution. This phase centers around the `MachBuffer` abstraction and the `VCode::emit` process.

## Overview and Purpose

The code emission phase is the final stage of the Cranelift compilation pipeline. It takes the register-allocated `VCode` and produces a contiguous buffer of machine code. Key responsibilities include:

- **Binary Emission**: Converting `MachInst` implementations into architecture-specific bytes [cranelift/codegen/src/machinst/mod.rs:33-45]().
- **Label Resolution**: Binding symbolic `MachLabel` identifiers to concrete `CodeOffset` values [cranelift/codegen/src/machinst/buffer.rs:29-32]().
- **Branch Optimization**: Simplifying branch patterns and inverting conditions to leverage fallthrough opportunities [cranelift/codegen/src/machinst/buffer.rs:63-73]().
- **Constant Islands**: Inserting pools of constant data and "veneers" (long-range jump helpers) when architecture-specific range limits are exceeded [cranelift/codegen/src/machinst/buffer.rs:39-54]().

## MachBuffer: The Core Abstraction

The `MachBuffer<I: VCodeInst>` is the primary container for code emission. It maintains the binary data, label mappings, and a list of "fixups" to be applied once all label offsets are known.

### Data Flow and Structure

```mermaid
graph TD
    subgraph "VCode Context"
        V["VCode<I>"]
        RA["regalloc2::Output"]
    end

    subgraph "MachBuffer<I>"
        Data["data: Vec<u8>"]
        Labels["label_offsets: Vec<CodeOffset>"]
        Fixups["fixups: Vec<MachLabelFixup>"]
        Islands["pending_constants: Vec<VCodeConstant>"]
    end

    V -- "emit(&regalloc_result)" --> MachBuffer
    MachBuffer -- "put1/put2/put4/put8" --> Data
    MachBuffer -- "use_label_at_offset" --> Fixups
    MachBuffer -- "bind_label" --> Labels
    
    MachBuffer -- "finish()" --> Final["Finalized Code + Relocs"]
```

Sources: [cranelift/codegen/src/machinst/buffer.rs:1-22](), [cranelift/codegen/src/machinst/vcode.rs:88-90]()

## Emission Pipeline

The emission process is driven by the `VCode::emit` method, which iterates through instructions and calls their respective `emit` functions.

1.  **Lowering to VCode**: IR is lowered to virtual-register machine instructions [cranelift/codegen/src/machinst/lower.rs:155-160](). The `Lower::lower` method performs this translation [cranelift/codegen/src/machinst/compile.rs:41]().
2.  **Register Allocation**: `regalloc2` provides a mapping from virtual registers to physical registers or stack slots [cranelift/codegen/src/machinst/vcode.rs:28-31](). The `regalloc2::run_with_ctx` function is invoked for this [cranelift/codegen/src/machinst/compile.rs:66]().
3.  **Instruction Emission**: Each `MachInst` implementation uses the `MachInstEmit` trait to write bytes into the `MachBuffer` [cranelift/codegen/src/machinst/vcode.rs:76-77]().
4.  **Finalization**: The buffer resolves all labels and performs branch optimizations [cranelift/codegen/src/machinst/buffer.rs:23-25]().

### Machine-to-Code Mapping

| Entity | Role | Definition |
| :--- | :--- | :--- |
| `MachBuffer` | Buffer for binary code and fixups | [cranelift/codegen/src/machinst/buffer.rs:1-10]() |
| `MachLabel` | Symbolic representation of a code location | [cranelift/codegen/src/machinst/lower.rs:19]() |
| `VCodeInst` | Trait for instructions that can emit themselves | [cranelift/codegen/src/machinst/vcode.rs:76-77]() |
| `MachBufferFinalized` | The result of emission, containing bytes and metadata | [cranelift/codegen/src/isa/x64/mod.rs:18]() |
| `X64Backend` | x86-64 specific ISA implementation | [cranelift/codegen/src/isa/x64/mod.rs:34-38]() |
| `AArch64Backend` | AArch64 specific ISA implementation | [cranelift/codegen/src/isa/aarch64/mod.rs:32-36]() |

Sources: [cranelift/codegen/src/machinst/mod.rs:22-45](), [cranelift/codegen/src/machinst/vcode.rs:1-15](), [cranelift/codegen/src/isa/x64/mod.rs:34-38](), [cranelift/codegen/src/isa/aarch64/mod.rs:32-36]()

## Branch Optimization

`MachBuffer` implements on-the-fly branch optimizations to clean up suboptimal patterns generated during CFG lowering.

### Optimization Rules
- **Redundant Branch Removal**: If a branch targets its own fallthrough (the next instruction), it is removed [cranelift/codegen/src/machinst/buffer.rs:77-79]().
- **Branch Threading**: If an unconditional branch targets another label, references to the first label are redirected to the second [cranelift/codegen/src/machinst/buffer.rs:81-85]().
- **Condition Inversion**: A conditional branch followed by an unconditional branch can be optimized by inverting the condition if the conditional branch targets the unconditional's fallthrough [cranelift/codegen/src/machinst/buffer.rs:87-96]().

```mermaid
graph LR
    subgraph "Condition Inversion Optimization"
        direction LR
        In1["CondBr L1<br/>UncondBr L2<br/>L1: ..."] -- "Invert" --> Out1["CondBr(Inv) L2<br/>L1: ..."]
    end
```

Sources: [cranelift/codegen/src/machinst/buffer.rs:63-107]()

## Constant Islands and Veneers

On architectures with limited branch or load ranges (e.g., AArch64 conditional branches have a ±1MB range), `MachBuffer` manages "islands".

- **Deadline Tracking**: The buffer tracks the "deadline" — the latest offset by which a label reference must be resolved before it goes out of range [cranelift/codegen/src/machinst/buffer.rs:34-37]().
- **Island Emission**: If the deadline is reached, the buffer emits an "island" containing veneers or constants [cranelift/codegen/src/machinst/buffer.rs:39-44]().
- **Veneers**: Small code snippets (usually unconditional jumps) that extend the range of a shorter-range branch [cranelift/codegen/src/machinst/buffer.rs:46-53]().

Sources: [cranelift/codegen/src/machinst/buffer.rs:1-62]()

## Finalization and Binary Format

Once emission is complete, the `MachBuffer` is finalized into architecture-independent metadata.

### Object and JIT Backends
Cranelift supports multiple ways to consume the emitted code:
- **ObjectModule**: Emits code into standard object formats (ELF, Mach-O, COFF) using the `object` crate [cranelift/object/src/backend.rs:27-37](). The `ObjectBuilder` facilitates this [cranelift/object/src/backend.rs:28-40]().
- **JITModule**: Emits code directly into executable memory for immediate execution [cranelift/jit/src/backend.rs:169-178](). The `JITBuilder` is used to configure and create a `JITModule` [cranelift/jit/src/backend.rs:29-35]().

### Relocation Handling
Relocations are recorded during emission via `MachBuffer::add_reloc` and translated into module-level relocations [cranelift/module/src/module.rs:26-36](). These refer to:
- **User-defined functions/data**: Referenced via `FuncId` or `DataId` [cranelift/module/src/module.rs:70-108]().
- **LibCalls**: Standard compiler support functions (e.g., `memcpy`, floating point helpers) [cranelift/module/src/module.rs:51-53]().

Sources: [cranelift/object/src/backend.rs:1-25](), [cranelift/jit/src/backend.rs:1-15](), [cranelift/module/src/module.rs:38-67]()

---

# Page: Architecture Backends

# Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)

</details>



## Purpose and Scope

This page documents Cranelift's multi-target architecture backend system. Architecture backends are responsible for translating target-independent Cranelift IR into target-specific machine code for various CPU architectures (x64, AArch64, s390x, RISC-V, Pulley). This page covers the common backend interface (`TargetIsa` trait), the shared structure that all backends follow, and how backends integrate with the compilation pipeline.

For detailed information about specific backend implementations, see:
- x64 backend: [x64 Backend](#4.1.5.1)
- AArch64 backend: [AArch64 Backend](#4.1.5.2)
- Other backends (s390x, RISC-V, Pulley): [Other Architecture Backends](#4.1.5.3)

For information about register allocation and code emission infrastructure used by all backends, see [Register Allocation](#4.1.3) and [Code Emission and Optimization](#4.1.4).

---

## Backend Architecture Overview

Each Cranelift backend implements a common pipeline that transforms Cranelift IR into machine code. All backends share the same high-level structure:

Title: Backend Pipeline Structure
```mermaid
graph TB
    subgraph "Cranelift IR Layer"
        IR["Cranelift IR<br/>(target-independent)"]
    end
    
    subgraph "Backend Interface"
        TargetIsa["TargetIsa trait<br/>Backend abstraction"]
        LowerBackend["LowerBackend trait<br/>IR lowering interface"]
    end
    
    subgraph "Backend Implementation"
        Lowering["Instruction Lowering<br/>IR → MInst<br/>(lower.rs, lower.isle)"]
        InstDef["Instruction Definitions<br/>MInst enum<br/>(inst/mod.rs, inst.isle)"]
        Emission["Code Emission<br/>MInst → bytes<br/>(inst/emit.rs)"]
        ABI["ABI Implementation<br/>calling conventions<br/>(abi.rs)"]
    end
    
    subgraph "Output"
        MachCode["Machine Code<br/>(bytes + relocations)"]
    end
    
    IR --> TargetIsa
    TargetIsa --> LowerBackend
    LowerBackend --> Lowering
    Lowering --> InstDef
    InstDef --> Emission
    TargetIsa --> ABI
    Emission --> MachCode
```

Each backend follows this pattern:
1. **Lowering**: Convert Cranelift IR instructions to target-specific machine instructions (`MInst`) via the `LowerBackend` trait [cranelift/codegen/src/machinst/lower.rs:119-151]().
2. **Register Allocation**: Assign physical registers (handled by `regalloc2`, shared across backends) [cranelift/codegen/src/machinst/compile.rs:51-73]().
3. **Emission**: Encode machine instructions as bytes using a `MachBuffer` [cranelift/codegen/src/machinst/buffer.rs:1-108]().
4. **ABI**: Handle calling conventions and stack frames via the `ABIMachineSpec` [cranelift/codegen/src/machinst/mod.rs:48-51]().

Sources: [cranelift/codegen/src/machinst/lower.rs:119-151](), [cranelift/codegen/src/machinst/compile.rs:51-73](), [cranelift/codegen/src/machinst/buffer.rs:1-108](), [cranelift/codegen/src/machinst/mod.rs:16-45](), [cranelift/codegen/src/machinst/mod.rs:48-51]()

---

## The TargetIsa Trait

The `TargetIsa` trait serves as the primary interface for all architecture backends. It defines the contract that each backend must implement to participate in the `cranelift-codegen` pipeline [cranelift/codegen/src/isa/mod.rs:3-6]().

Title: Backend Trait Hierarchy and Code Entities
```mermaid
graph LR
    subgraph "Backend Implementations"
        X64["X64Backend<br/>[isa/x64/mod.rs]"]
        AArch64["AArch64Backend<br/>[isa/aarch64/mod.rs]"]
        S390x["S390xBackend<br/>[isa/s390x/mod.rs]"]
        RISCV["Riscv64Backend<br/>[isa/riscv64/mod.rs]"]
        Pulley32["Pulley32Backend<br/>[isa/pulley32/mod.rs]"]
        Pulley64["Pulley64Backend<br/>[isa/pulley64/mod.rs]"]
    end
    
    subgraph "Trait Interfaces"
        TargetIsa["TargetIsa trait<br/>[isa/mod.rs]"]
        LowerBackend["LowerBackend trait<br/>[machinst/lower.rs]"]
        ABIMachineSpec["ABIMachineSpec trait<br/>[machinst/mod.rs]"]
    end
    
    X64 -.->|implements| TargetIsa
    AArch64 -.->|implements| TargetIsa
    S390x -.->|implements| TargetIsa
    RISCV -.->|implements| TargetIsa
    Pulley32 -.->|implements| TargetIsa
    Pulley64 -.->|implements| TargetIsa
    
    X64 -.->|implements| LowerBackend
    AArch64 -.->|implements| LowerBackend
    S390x -.->|implements| LowerBackend
    RISCV -.->|implements| LowerBackend
    Pulley32 -.->|implements| LowerBackend
    Pulley64 -.->|implements| LowerBackend
    
    X64 -->|uses| ABIMachineSpec
    AArch64 -->|uses| ABIMachineSpec
    S390x -->|uses| ABIMachineSpec
    RISCV -->|uses| ABIMachineSpec
    Pulley32 -->|uses| ABIMachineSpec
    Pulley64 -->|uses| ABIMachineSpec
```

The `LowerBackend` trait defines the core lowering interface that each backend must implement [cranelift/codegen/src/machinst/lower.rs:119-151]():

| Method | Purpose |
|--------|---------|
| `lower()` | Lower a single Cranelift IR instruction to target-specific `MInst` [cranelift/codegen/src/machinst/lower.rs:132-132]() |
| `lower_branch()` | Lower branching instructions with target labels [cranelift/codegen/src/machinst/lower.rs:138-143]() |
| `maybe_pinned_reg()` | Return the fixed register for `get_pinned_reg` [cranelift/codegen/src/machinst/lower.rs:148-150]() |

Sources: [cranelift/codegen/src/isa/mod.rs:3-6](), [cranelift/codegen/src/machinst/lower.rs:119-151](), [cranelift/codegen/src/isa/x64/mod.rs:75-75](), [cranelift/codegen/src/isa/aarch64/mod.rs:67-67](), [cranelift/codegen/src/machinst/mod.rs:48-51]()

---

## Backend Component Structure

All backends follow a consistent directory and module structure, leveraging the `VCode` and `MachInst` abstractions [cranelift/codegen/src/machinst/mod.rs:1-15]().

Title: Backend Directory Structure to Code Mapping
```mermaid
graph TB
    subgraph "cranelift/codegen/src/isa/ARCH/"
        ModRS["mod.rs<br/>Backend registration<br/>TargetIsa impl"]
        Settings["settings.rs<br/>ISA-specific flags"]
        
        subgraph "inst/"
            InstMod["inst/mod.rs<br/>MInst enum definition<br/>MachInst impl"]
            InstEmit["inst/emit.rs<br/>Binary encoding<br/>MachInstEmit impl"]
        end
        
        subgraph "Lowering"
            LowerRS["lower.rs<br/>Lowering helpers"]
            LowerISLE["lower.isle<br/>ISLE rules"]
        end
        
        ABIRS["abi.rs<br/>ABIMachineSpec impl"]
    end
    
    ModRS --> Settings
    ModRS --> InstMod
    ModRS --> LowerRS
    ModRS --> ABIRS
    
    InstMod --> InstEmit
    LowerRS --> LowerISLE
```

### Key Components

**Instruction Definitions (`inst/mod.rs`)**
Each backend defines its machine instruction type which must implement the `MachInst` trait [cranelift/codegen/src/machinst/mod.rs:89-173](). This includes methods for operand collection, move detection, and terminator classification [cranelift/codegen/src/machinst/mod.rs:96-103]().

**VCode Container (`vcode.rs`)**
The `VCode` struct acts as the container for lowered machine instructions before and after register allocation [cranelift/codegen/src/machinst/vcode.rs:91-180](). It stores instructions, operands, and block relationships [cranelift/codegen/src/machinst/vcode.rs:96-155]().

**Binary Emission (`buffer.rs`)**
The `MachBuffer` handles final binary emission, resolving labels, and inserting constant pool islands or veneers for out-of-range jumps [cranelift/codegen/src/machinst/buffer.rs:1-15]().

Sources: [cranelift/codegen/src/machinst/mod.rs:89-173](), [cranelift/codegen/src/machinst/vcode.rs:91-180](), [cranelift/codegen/src/machinst/buffer.rs:1-15](), [cranelift/codegen/src/isa/x64/mod.rs:33-38]()

---

## ISLE-Based Instruction Selection

Modern Cranelift backends use ISLE (Instruction Selection Logic Engine) to express lowering rules. The lowering driver in `machinst/lower.rs` manages the correspondence between IR `Value` and virtual registers (`VReg`) [cranelift/codegen/src/machinst/lower.rs:155-170]().

The lowering process is driven by `compile::compile`, which initializes the `Lower` context and calls the backend's `lower` implementation [cranelift/codegen/src/machinst/compile.rs:24-41]().

Sources: [cranelift/codegen/src/machinst/lower.rs:155-170](), [cranelift/codegen/src/machinst/compile.rs:24-41]()

---

## Supported Architecture Targets

Cranelift currently supports the following backend targets, resolved via `isa::lookup` [cranelift/codegen/src/isa/mod.rs:108-124]():

| Architecture | Implementation | Name | Page Size (Log2) |
|-------------|----------------|------|------------------|
| **x86_64** | `X64Backend` [cranelift/codegen/src/isa/x64/mod.rs:34]() | "x64" | 12 [cranelift/codegen/src/isa/x64/mod.rs:153]() |
| **AArch64** | `AArch64Backend` [cranelift/codegen/src/isa/aarch64/mod.rs:32]() | "aarch64" | 14 (Darwin) / 16 (Other) [cranelift/codegen/src/isa/aarch64/mod.rs:177-185]() |
| **s390x** | `S390xBackend` [cranelift/codegen/src/isa/s390x/mod.rs:30]() | "s390x" | 12 [cranelift/codegen/src/isa/s390x/mod.rs:158]() |
| **RISC-V 64** | `Riscv64Backend` [cranelift/codegen/src/isa/riscv64/mod.rs:31]() | "riscv64" | 12 [cranelift/codegen/src/isa/riscv64/mod.rs:159]() |
| **Pulley32** | `Pulley32Backend` [cranelift/codegen/src/isa/pulley32/mod.rs:30]() | "pulley32" | 12 [cranelift/codegen/src/isa/pulley32/mod.rs:159]() |
| **Pulley64** | `Pulley64Backend` [cranelift/codegen/src/isa/pulley64/mod.rs:30]() | "pulley64" | 12 [cranelift/codegen/src/isa/pulley64/mod.rs:159]() |

For details on specific implementations, see:
- [x64 Backend](#4.1.5.1) — Instruction encoding and x64-specific rules.
- [AArch64 Backend](#4.1.5.2) — Register usage and architectural features.
- [Other Architecture Backends](#4.1.5.3) — s390x, RISC-V, and Pulley characteristics.

Sources: [cranelift/codegen/src/isa/mod.rs:108-124](), [cranelift/codegen/src/isa/x64/mod.rs:118-156](), [cranelift/codegen/src/isa/aarch64/mod.rs:94-186](), [cranelift/codegen/src/isa/s390x/mod.rs:94-161](), [cranelift/codegen/src/isa/riscv64/mod.rs:94-162](), [cranelift/codegen/src/isa/pulley32/mod.rs:94-162](), [cranelift/codegen/src/isa/pulley64/mod.rs:94-162]()

---

# Page: x64 Backend

# x64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [cranelift/assembler-x64/meta/src/dsl.rs](cranelift/assembler-x64/meta/src/dsl.rs)
- [cranelift/assembler-x64/meta/src/dsl/custom.rs](cranelift/assembler-x64/meta/src/dsl/custom.rs)
- [cranelift/assembler-x64/meta/src/dsl/encoding.rs](cranelift/assembler-x64/meta/src/dsl/encoding.rs)
- [cranelift/assembler-x64/meta/src/dsl/format.rs](cranelift/assembler-x64/meta/src/dsl/format.rs)
- [cranelift/assembler-x64/meta/src/generate.rs](cranelift/assembler-x64/meta/src/generate.rs)
- [cranelift/assembler-x64/meta/src/generate/format.rs](cranelift/assembler-x64/meta/src/generate/format.rs)
- [cranelift/assembler-x64/meta/src/generate/inst.rs](cranelift/assembler-x64/meta/src/generate/inst.rs)
- [cranelift/assembler-x64/meta/src/generate/operand.rs](cranelift/assembler-x64/meta/src/generate/operand.rs)
- [cranelift/assembler-x64/meta/src/instructions.rs](cranelift/assembler-x64/meta/src/instructions.rs)
- [cranelift/assembler-x64/meta/src/instructions/add.rs](cranelift/assembler-x64/meta/src/instructions/add.rs)
- [cranelift/assembler-x64/meta/src/instructions/and.rs](cranelift/assembler-x64/meta/src/instructions/and.rs)
- [cranelift/assembler-x64/meta/src/instructions/cmp.rs](cranelift/assembler-x64/meta/src/instructions/cmp.rs)
- [cranelift/assembler-x64/meta/src/instructions/cvt.rs](cranelift/assembler-x64/meta/src/instructions/cvt.rs)
- [cranelift/assembler-x64/meta/src/instructions/mov.rs](cranelift/assembler-x64/meta/src/instructions/mov.rs)
- [cranelift/assembler-x64/meta/src/instructions/mul.rs](cranelift/assembler-x64/meta/src/instructions/mul.rs)
- [cranelift/assembler-x64/meta/src/instructions/or.rs](cranelift/assembler-x64/meta/src/instructions/or.rs)
- [cranelift/assembler-x64/meta/src/instructions/sub.rs](cranelift/assembler-x64/meta/src/instructions/sub.rs)
- [cranelift/assembler-x64/meta/src/instructions/xor.rs](cranelift/assembler-x64/meta/src/instructions/xor.rs)
- [cranelift/assembler-x64/src/api.rs](cranelift/assembler-x64/src/api.rs)
- [cranelift/assembler-x64/src/custom.rs](cranelift/assembler-x64/src/custom.rs)
- [cranelift/assembler-x64/src/fixed.rs](cranelift/assembler-x64/src/fixed.rs)
- [cranelift/assembler-x64/src/fuzz.rs](cranelift/assembler-x64/src/fuzz.rs)
- [cranelift/assembler-x64/src/gpr.rs](cranelift/assembler-x64/src/gpr.rs)
- [cranelift/assembler-x64/src/imm.rs](cranelift/assembler-x64/src/imm.rs)
- [cranelift/assembler-x64/src/inst.rs](cranelift/assembler-x64/src/inst.rs)
- [cranelift/assembler-x64/src/lib.rs](cranelift/assembler-x64/src/lib.rs)
- [cranelift/assembler-x64/src/mem.rs](cranelift/assembler-x64/src/mem.rs)
- [cranelift/assembler-x64/src/rex.rs](cranelift/assembler-x64/src/rex.rs)
- [cranelift/codegen/meta/src/gen_asm.rs](cranelift/codegen/meta/src/gen_asm.rs)
- [cranelift/codegen/src/isa/aarch64/abi.rs](cranelift/codegen/src/isa/aarch64/abi.rs)
- [cranelift/codegen/src/isa/aarch64/inst.isle](cranelift/codegen/src/isa/aarch64/inst.isle)
- [cranelift/codegen/src/isa/aarch64/inst/args.rs](cranelift/codegen/src/isa/aarch64/inst/args.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit.rs](cranelift/codegen/src/isa/aarch64/inst/emit.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs](cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/aarch64/inst/imms.rs](cranelift/codegen/src/isa/aarch64/inst/imms.rs)
- [cranelift/codegen/src/isa/aarch64/inst/mod.rs](cranelift/codegen/src/isa/aarch64/inst/mod.rs)
- [cranelift/codegen/src/isa/aarch64/inst/regs.rs](cranelift/codegen/src/isa/aarch64/inst/regs.rs)
- [cranelift/codegen/src/isa/aarch64/lower.isle](cranelift/codegen/src/isa/aarch64/lower.isle)
- [cranelift/codegen/src/isa/aarch64/lower.rs](cranelift/codegen/src/isa/aarch64/lower.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle.rs](cranelift/codegen/src/isa/aarch64/lower/isle.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/riscv64/abi.rs](cranelift/codegen/src/isa/riscv64/abi.rs)
- [cranelift/codegen/src/isa/s390x/abi.rs](cranelift/codegen/src/isa/s390x/abi.rs)
- [cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs](cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/x64/abi.rs](cranelift/codegen/src/isa/x64/abi.rs)
- [cranelift/codegen/src/isa/x64/inst.isle](cranelift/codegen/src/isa/x64/inst.isle)
- [cranelift/codegen/src/isa/x64/inst/args.rs](cranelift/codegen/src/isa/x64/inst/args.rs)
- [cranelift/codegen/src/isa/x64/inst/emit.rs](cranelift/codegen/src/isa/x64/inst/emit.rs)
- [cranelift/codegen/src/isa/x64/inst/emit_tests.rs](cranelift/codegen/src/isa/x64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/x64/inst/external.rs](cranelift/codegen/src/isa/x64/inst/external.rs)
- [cranelift/codegen/src/isa/x64/inst/mod.rs](cranelift/codegen/src/isa/x64/inst/mod.rs)
- [cranelift/codegen/src/isa/x64/lower.isle](cranelift/codegen/src/isa/x64/lower.isle)
- [cranelift/codegen/src/isa/x64/lower.rs](cranelift/codegen/src/isa/x64/lower.rs)
- [cranelift/codegen/src/isa/x64/lower/isle.rs](cranelift/codegen/src/isa/x64/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isle_prelude.rs](cranelift/codegen/src/isle_prelude.rs)
- [cranelift/codegen/src/machinst/abi.rs](cranelift/codegen/src/machinst/abi.rs)
- [cranelift/codegen/src/machinst/isle.rs](cranelift/codegen/src/machinst/isle.rs)
- [cranelift/codegen/src/prelude.isle](cranelift/codegen/src/prelude.isle)
- [cranelift/filetests/filetests/isa/x64/fcvt.clif](cranelift/filetests/filetests/isa/x64/fcvt.clif)
- [cranelift/filetests/filetests/isa/x64/simd-bitselect.clif](cranelift/filetests/filetests/isa/x64/simd-bitselect.clif)
- [cranelift/filetests/filetests/isa/x64/simd-comparison-legalize.clif](cranelift/filetests/filetests/isa/x64/simd-comparison-legalize.clif)
- [cranelift/filetests/filetests/isa/x64/simd-logical-compile-avx.clif](cranelift/filetests/filetests/isa/x64/simd-logical-compile-avx.clif)
- [cranelift/filetests/filetests/isa/x64/simd-logical-compile.clif](cranelift/filetests/filetests/isa/x64/simd-logical-compile.clif)
- [crates/test-programs/src/bin/async_readiness.rs](crates/test-programs/src/bin/async_readiness.rs)
- [src/lib.rs](src/lib.rs)
- [tests/all/cli_tests/issue-10353.wat](tests/all/cli_tests/issue-10353.wat)
- [tests/disas/load-store/x64/load_store_dynamic_kind_i64_index_0_guard_no_spectre_i8_access_0xffff0000_offset.wat](tests/disas/load-store/x64/load_store_dynamic_kind_i64_index_0_guard_no_spectre_i8_access_0xffff0000_offset.wat)
- [tests/disas/winch/x64/store/oob.wat](tests/disas/winch/x64/store/oob.wat)
- [tests/misc_testsuite/winch/oob.wast](tests/misc_testsuite/winch/oob.wast)

</details>



This document describes the x64 backend implementation in Cranelift, which translates Cranelift IR (CLIF) into x86-64 machine instructions. For information about other architecture backends, see [Architecture Backends](#4.1.5). For details about the overall Cranelift compilation system, see [Cranelift Compiler](#4.1).

The x64 backend implements the `LowerBackend` trait and is responsible for instruction selection, addressing mode construction, register allocation interface, and binary code emission. It uses ISLE (Instruction Selection Language for Everybody) for most lowering rules while maintaining Rust implementations for complex instruction sequences.

## Backend Architecture

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        LowerBackend["X64Backend<br/>implements LowerBackend"]
        lower_fn["lower()"]
        lower_branch_fn["lower_branch()"]
    end
    
    subgraph "ISLE Integration"
        IsleContext["IsleContext"]
        generated_lower["generated_code::constructor_lower()"]
        generated_branch["generated_code::constructor_lower_branch()"]
    end
    
    subgraph "Instruction Components"
        Inst["Inst (MInst)"]
        Amode["Amode<br/>ImmReg | ImmRegRegShift | RipRelative"]
        RegMem["RegMem<br/>Reg | Mem"]
        SyntheticAmode["SyntheticAmode"]
    end
    
    subgraph "Code Generation"
        emit_fn["emit()"]
        MachBuffer["MachBuffer"]
        assembler["cranelift_assembler_x64"]
    end
    
    subgraph "ABI & Register Allocation"
        X64ABIMachineSpec["X64ABIMachineSpec"]
        X64Callee["X64Callee"]
    end
    
    LowerBackend --> lower_fn
    LowerBackend --> lower_branch_fn
    lower_fn --> IsleContext
    lower_branch_fn --> IsleContext
    IsleContext --> generated_lower
    IsleContext --> generated_branch
    generated_lower --> Inst
    generated_branch --> Inst
    
    Inst --> Amode
    Inst --> RegMem
    Amode --> SyntheticAmode
    
    Inst --> emit_fn
    emit_fn --> MachBuffer
    emit_fn --> assembler
    
    X64ABIMachineSpec --> X64Callee
```

**Sources:** [cranelift/codegen/src/isa/x64/lower.rs:322-353](), [cranelift/codegen/src/isa/x64/inst/mod.rs:1-63](), [cranelift/codegen/src/isa/x64/lower/isle.rs:1-29]()

## Instruction Lowering Pipeline

The lowering process transforms CLIF instructions into x64 machine instructions through a multi-stage pipeline:

| Stage | Component | Description |
|-------|-----------|-------------|
| 1. Pattern Matching | ISLE rules in `lower.isle` | Matches CLIF opcodes to x64 instruction patterns |
| 2. Addressing Mode Construction | `lower_to_amode()`, `to_amode` | Constructs efficient addressing modes from memory operations |
| 3. Instruction Creation | Inst constructors | Creates typed x64 instruction instances |
| 4. Register Allocation Interface | `get_operands()` | Provides register use/def information to regalloc2 |
| 5. Emission | `emit()` | Encodes instructions to binary machine code |

### Lowering Entry Points

```mermaid
graph LR
    subgraph "Lower Context"
        Lower["Lower&lt;Inst&gt;"]
    end
    
    subgraph "Backend Implementation"
        X64Backend["X64Backend"]
        isle_lower["isle::lower()"]
        isle_lower_branch["isle::lower_branch()"]
    end
    
    subgraph "ISLE Generated"
        constructor_lower["constructor_lower()"]
        constructor_lower_branch["constructor_lower_branch()"]
        isle_rules["1000+ ISLE rules<br/>lower.isle"]
    end
    
    subgraph "Helper Functions"
        lower_to_amode["lower_to_amode()"]
        is_mergeable_load["is_mergeable_load()"]
        put_input_in_reg["put_input_in_reg()"]
    end
    
    Lower -->|"lower(inst)"| X64Backend
    Lower -->|"lower_branch(inst)"| X64Backend
    X64Backend --> isle_lower
    X64Backend --> isle_lower_branch
    isle_lower --> constructor_lower
    isle_lower_branch --> constructor_lower_branch
    constructor_lower --> isle_rules
    constructor_lower_branch --> isle_rules
    
    isle_rules --> lower_to_amode
    isle_rules --> is_mergeable_load
    isle_rules --> put_input_in_reg
```

**Sources:** [cranelift/codegen/src/isa/x64/lower.rs:322-353](), [cranelift/codegen/src/isa/x64/lower/isle.rs:1-29](), [cranelift/codegen/src/isa/x64/lower.isle:1-20]()

The `X64Backend::lower()` method creates an `IsleContext` and delegates to ISLE-generated code. The ISLE rules in `lower.isle` define pattern-matching rules for each CLIF opcode.

## Addressing Modes

The x64 backend implements sophisticated addressing mode construction to minimize instruction count.

### Amode Enum

```mermaid
graph TD
    Amode["Amode enum"]
    ImmReg["ImmReg<br/>base + simm32<br/>flags: MemFlags"]
    ImmRegRegShift["ImmRegRegShift<br/>base + index*2^shift + simm32<br/>flags: MemFlags"]
    RipRelative["RipRelative<br/>PC-relative to MachLabel"]
    
    Amode --> ImmReg
    Amode --> ImmRegRegShift
    Amode --> RipRelative
    
    ImmReg -->|"example"| ex1["mov [rbx + 42], rax"]
    ImmRegRegShift -->|"example"| ex2["mov [rbx + rcx*8 + 42], rax"]
    RipRelative -->|"example"| ex3["mov [rip + label], rax"]
```

**Sources:** [cranelift/codegen/src/isa/x64/inst.isle:419-437](), [cranelift/codegen/src/isa/x64/inst/args.rs:336-395]()

### Addressing Mode Construction

The `to_amode` and `to_amode_add` functions in ISLE implement sophisticated constant folding and pattern matching. The `lower_to_amode()` function at [cranelift/codegen/src/isa/x64/lower.rs:232-317]() provides Rust-based amode construction with additional optimizations:

- Detects `iadd` patterns and attempts to fold shifts (limited to shift amounts ≤ 3) [cranelift/codegen/src/isa/x64/lower.rs:207-215]()
- Identifies constants through `uextend` operations
- Handles memory flags attachment

**Sources:** [cranelift/codegen/src/isa/x64/lower.isle:880-955](), [cranelift/codegen/src/isa/x64/lower.rs:232-317]()

## Load Sinking and Mergeability

The x64 backend implements load sinking to merge memory operations into ALU instructions:

```mermaid
graph LR
    subgraph "Load Merging Decision"
        is_mergeable_load["is_mergeable_load()"]
        checks["Checks:<br/>- Single use<br/>- Min 32-bit load<br/>- Little-endian<br/>- Load opcode"]
    end
    
    subgraph "Lowering Rules"
        iadd_rule["iadd x (sinkable_load y)"]
        result["x64_add ty x y"]
    end
    
    subgraph "Instruction Forms"
        alu_rr["ALU reg, reg"]
        alu_rm["ALU reg, [mem]"]
    end
    
    is_mergeable_load --> checks
    checks -->|"mergeable"| iadd_rule
    iadd_rule --> result
    result --> alu_rm
    checks -->|"not mergeable"| alu_rr
```

**Sources:** [cranelift/codegen/src/isa/x64/lower.rs:111-157](), [cranelift/codegen/src/isa/x64/lower.isle:100-103]()

The `is_mergeable_load()` function at [cranelift/codegen/src/isa/x64/lower.rs:111-157]() determines if a load can be merged:

1. Verifies single input to the load instruction [cranelift/codegen/src/isa/x64/lower.rs:115-118]()
2. Checks `MergeableLoadSize` constraint (typically `Min32` to prevent partial-page loads) [cranelift/codegen/src/isa/x64/lower.rs:121-127]()
3. Ensures little-endian memory access [cranelift/codegen/src/isa/x64/lower.rs:130-134]()
4. Confirms the instruction is a `Load` opcode [cranelift/codegen/src/isa/x64/lower.rs:139-154]()

## Instruction Representation

### Inst Enum Structure

The `Inst` enum (aliased as `MInst` in ISLE) at [cranelift/codegen/src/isa/x64/inst/mod.rs:39]() represents all x64 machine instructions. Key instruction categories include:

| Category | Examples | Location |
|----------|----------|----------|
| Pseudo-instructions | `CheckedSRemSeq`, `CheckedSRemSeq8` | [cranelift/codegen/src/isa/x64/inst.isle:13-30]() |
| Conditional moves | `XmmCmove` | [cranelift/codegen/src/isa/x64/inst.isle:46-50]() |
| Conversions | `CvtUint64ToFloatSeq`, `CvtFloatToSintSeq` | [cranelift/codegen/src/isa/x64/inst.isle:64-87]() |
| Control flow | `JmpKnown`, `JmpCond`, `CallKnown` | [cranelift/codegen/src/isa/x64/inst.isle:100-171]() |
| Atomics | `AtomicRmwSeq`, `Atomic128RmwSeq` | [cranelift/codegen/src/isa/x64/inst.isle:225-270]() |
| External (assembler) | `External { inst: AssemblerInst }` | [cranelift/codegen/src/isa/x64/inst.isle:327]() |

### Instruction Constructors

Helper constructors in [cranelift/codegen/src/isa/x64/inst/mod.rs:123-373]() provide typed interfaces:

- `Inst::nop(len)` - Variable-length NOP (1-9 bytes) [cranelift/codegen/src/isa/x64/inst/mod.rs:124-139]()
- `Inst::imm(size, value, dst)` - Immediate load with size optimization [cranelift/codegen/src/isa/x64/inst/mod.rs:163-194]()
- `Inst::addq_mi(dst, simm32)` - Signed 32-bit immediate addition [cranelift/codegen/src/isa/x64/inst/mod.rs:141-148]()

**Sources:** [cranelift/codegen/src/isa/x64/inst/mod.rs:39-373](), [cranelift/codegen/src/isa/x64/inst.isle:8-328]()

## Instruction Emission and Encoding

### Emission Pipeline

The emission process converts `Inst` values into binary x64 machine code through a two-layer architecture:

```mermaid
graph TB
    subgraph "Instruction Layer"
        Inst["Inst enum"]
        is_available["is_available()"]
        pseudo["Pseudo-instructions<br/>CheckedSRemSeq<br/>XmmMinMaxSeq<br/>StackProbeLoop"]
        external["External { inst }<br/>Wraps AssemblerInst"]
    end
    
    subgraph "Emission Dispatch"
        emit["emit()"]
        match_inst["match inst"]
    end
    
    subgraph "Cranelift Encoding"
        emit_signed_cvt["emit_signed_cvt()"]
        one_way_jmp["one_way_jmp()"]
        cond_jmp["cond_jmp()"]
        uncond_jmp["uncond_jmp()"]
    end
    
    subgraph "External Assembler"
        asm_inst["cranelift_assembler_x64::Inst"]
        asm_encode["inst.encode()"]
    end
    
    subgraph "Output Buffer"
        MachBuffer["MachBuffer&lt;Inst&gt;"]
        add_reloc["add_reloc()"]
    end
    
    Inst --> is_available
    is_available --> emit
    emit --> match_inst
    match_inst --> pseudo
    match_inst --> external
    
    pseudo --> emit_signed_cvt
    pseudo --> one_way_jmp
    
    external --> asm_inst
    asm_inst --> asm_encode
    
    emit_signed_cvt --> MachBuffer
    one_way_jmp --> MachBuffer
    asm_encode --> MachBuffer
    
    emit --> add_reloc
```

**Sources:** [cranelift/codegen/src/isa/x64/inst/emit.rs:1-162](), [cranelift/codegen/src/isa/x64/inst/mod.rs:66-119]()

The `emit()` function at [cranelift/codegen/src/isa/x64/inst/emit.rs:162]() first validates feature availability via `is_available()` [cranelift/codegen/src/isa/x64/inst/mod.rs:71-118](), then dispatches based on instruction type. Most simple instructions use the external assembler (`cranelift_assembler_x64`), while complex sequences are emitted by Cranelift directly.

### Encoding Helpers

For pseudo-instructions that emit multiple machine instructions, Cranelift provides encoding helpers:

| Helper Function | Purpose | Example Output |
|----------------|---------|----------------|
| `emit_signed_cvt()` | Sign-extending conversions | `cvtsi2sdq %src, %dst` [cranelift/codegen/src/isa/x64/inst/emit.rs:10-29]() |
| `one_way_jmp()` | Conditional jump without fallthrough | `jcc 0f26(<label>)` [cranelift/codegen/src/isa/x64/inst/emit.rs:32-38]() |
| `cond_jmp()` | Branch with explicit taken/not-taken | Uses `add_cond_branch()` [cranelift/codegen/src/isa/x64/inst/emit.rs:42-57]() |
| `uncond_jmp()` | Unconditional jump | `jmp 0f32(<label>)` [cranelift/codegen/src/isa/x64/inst/emit.rs:88-103]() |

### Complex Instruction Sequences

Several pseudo-instructions emit multi-instruction sequences:

| Instruction | Sequence Purpose | Location |
|-------------|------------------|----------|
| `CheckedSRemSeq` | Signed remainder with -1 divisor check | [cranelift/codegen/src/isa/x64/inst.isle:20-25]() |
| `XmmMinMaxSeq` | Min/max with proper NaN handling | [cranelift/codegen/src/isa/x64/inst.isle:91-95]() |
| `StackProbeLoop` | Inline stack probing | [cranelift/codegen/src/isa/x64/inst.isle:56-58]() |
| `JmpTableSeq` | Jump table with PC-relative offsets | [cranelift/codegen/src/isa/x64/inst.isle:167-171]()

**Sources:** [cranelift/codegen/src/isa/x64/inst/emit.rs:9-103](), [cranelift/codegen/src/isa/x64/inst.isle:13-171]()

## Register Types and Operands

### Type-Safe Register Wrappers

The x64 backend uses newtype wrappers to enforce register class invariants at compile time. These are generated via the `newtype_of_reg!` macro [cranelift/codegen/src/isa/x64/inst/args.rs:35-47]().

```mermaid
graph TD
    Reg["Reg<br/>from machinst"]
    
    subgraph "Integer Registers"
        Gpr["Gpr<br/>class == RegClass::Int"]
        WritableGpr["WritableGpr"]
        GprMem["GprMem<br/>Gpr or Amode"]
    end
    
    subgraph "Vector Registers"
        Xmm["Xmm<br/>class == RegClass::Float"]
        WritableXmm["WritableXmm"]
        XmmMem["XmmMem<br/>Xmm or Amode"]
    end
    
    Reg -->|"Gpr::unwrap_new()"| Gpr
    Reg -->|"Xmm::unwrap_new()"| Xmm
    
    Gpr --> WritableGpr
    Gpr --> GprMem
    
    Xmm --> WritableXmm
    Xmm --> XmmMem
```

**Sources:** [cranelift/codegen/src/isa/x64/inst/args.rs:35-137]()

The `Gpr` and `Xmm` wrappers provide type-safe constructors (`new()`, `unwrap_new()`) [cranelift/codegen/src/isa/x64/inst/args.rs:67-88]() and ensure that registers of the wrong class cannot be used in specific instruction fields.

### RegMem and RegMemImm

The `RegMem` and `RegMemImm` types represent instruction operands that can be either registers or memory:

| Type | Variants | Usage |
|------|----------|-------|
| `RegMem` | `Reg`, `Mem { addr }` | Most ALU operations [cranelift/codegen/src/isa/x64/inst/args.rs:171-187]() |
| `RegMemImm` | `Reg`, `Mem { addr }`, `Imm { simm32 }` | Operations allowing immediates |

**Sources:** [cranelift/codegen/src/isa/x64/inst/args.rs:126-292]()

## Assembler Integration

The x64 backend uses a dual-layer approach for instruction encoding: Cranelift-native encoding for pseudo-instructions and external assembler encoding for machine instructions.

### External Instruction Wrapper

The `Inst::External` variant wraps instructions from `cranelift_assembler_x64` [cranelift/codegen/src/isa/x64/inst.isle:327]().

```mermaid
graph LR
    subgraph "Cranelift Layer"
        Inst_enum["Inst enum"]
        External["External { inst: AssemblerInst }"]
    end
    
    subgraph "Assembler Layer"
        AssemblerInst["cranelift_assembler_x64::Inst"]
        movq_mr["movq_mr"]
        addq_mi["addq_mi"]
    end
    
    subgraph "Code Generation"
        AsmCodeSink["external::AsmCodeSink"]
        encode["inst.encode()"]
        MachBuffer["MachBuffer"]
    end
    
    Inst_enum --> External
    External --> AssemblerInst
    
    AssemblerInst --> movq_mr
    AssemblerInst --> addq_mi
    
    External --> AsmCodeSink
    AsmCodeSink --> encode
    encode --> MachBuffer
```

**Sources:** [cranelift/codegen/src/isa/x64/inst/mod.rs:36-39](), [cranelift/codegen/src/isa/x64/inst/emit.rs:80-85]()

### ISLE Lowering Rules

The x64 backend defines its lowering rules in `lower.isle` and `inst.isle`. These rules use a priority-based matching system.

**Example: Integer Addition**
The rules for `iadd` [cranelift/codegen/src/isa/x64/lower.isle:80-153]() demonstrate how different forms are selected:
- Base case for 8/16-bit [cranelift/codegen/src/isa/x64/lower.isle:84-85]()
- `lea` optimization for 32/64-bit [cranelift/codegen/src/isa/x64/lower.isle:94-95]()
- Load sinking into `add` instruction [cranelift/codegen/src/isa/x64/lower.isle:100-103]()

**Sources:** [cranelift/codegen/src/isa/x64/lower.isle:1-153](), [cranelift/codegen/src/isa/x64/inst.isle:1-328]()

---

# Page: AArch64 Backend

# AArch64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [cranelift/codegen/src/isa/aarch64/abi.rs](cranelift/codegen/src/isa/aarch64/abi.rs)
- [cranelift/codegen/src/isa/aarch64/inst.isle](cranelift/codegen/src/isa/aarch64/inst.isle)
- [cranelift/codegen/src/isa/aarch64/inst/args.rs](cranelift/codegen/src/isa/aarch64/inst/args.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit.rs](cranelift/codegen/src/isa/aarch64/inst/emit.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs](cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/aarch64/inst/imms.rs](cranelift/codegen/src/isa/aarch64/inst/imms.rs)
- [cranelift/codegen/src/isa/aarch64/inst/mod.rs](cranelift/codegen/src/isa/aarch64/inst/mod.rs)
- [cranelift/codegen/src/isa/aarch64/inst/regs.rs](cranelift/codegen/src/isa/aarch64/inst/regs.rs)
- [cranelift/codegen/src/isa/aarch64/lower.isle](cranelift/codegen/src/isa/aarch64/lower.isle)
- [cranelift/codegen/src/isa/aarch64/lower.rs](cranelift/codegen/src/isa/aarch64/lower.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle.rs](cranelift/codegen/src/isa/aarch64/lower/isle.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/riscv64/abi.rs](cranelift/codegen/src/isa/riscv64/abi.rs)
- [cranelift/codegen/src/isa/s390x/abi.rs](cranelift/codegen/src/isa/s390x/abi.rs)
- [cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs](cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/x64/abi.rs](cranelift/codegen/src/isa/x64/abi.rs)
- [cranelift/codegen/src/isa/x64/inst.isle](cranelift/codegen/src/isa/x64/inst.isle)
- [cranelift/codegen/src/isa/x64/inst/args.rs](cranelift/codegen/src/isa/x64/inst/args.rs)
- [cranelift/codegen/src/isa/x64/inst/emit.rs](cranelift/codegen/src/isa/x64/inst/emit.rs)
- [cranelift/codegen/src/isa/x64/inst/emit_tests.rs](cranelift/codegen/src/isa/x64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/x64/inst/mod.rs](cranelift/codegen/src/isa/x64/inst/mod.rs)
- [cranelift/codegen/src/isa/x64/lower.isle](cranelift/codegen/src/isa/x64/lower.isle)
- [cranelift/codegen/src/isa/x64/lower.rs](cranelift/codegen/src/isa/x64/lower.rs)
- [cranelift/codegen/src/isa/x64/lower/isle.rs](cranelift/codegen/src/isa/x64/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isle_prelude.rs](cranelift/codegen/src/isle_prelude.rs)
- [cranelift/codegen/src/machinst/abi.rs](cranelift/codegen/src/machinst/abi.rs)
- [cranelift/codegen/src/machinst/isle.rs](cranelift/codegen/src/machinst/isle.rs)
- [cranelift/codegen/src/prelude.isle](cranelift/codegen/src/prelude.isle)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This page documents the AArch64 (ARM 64-bit) backend for Cranelift's code generator. The AArch64 backend is responsible for translating target-independent Cranelift IR instructions into executable AArch64 machine code. This includes instruction selection, register allocation coordination, code emission, and ABI compliance.

For information about the overall Cranelift architecture, see [Core Architecture and IR](). For instruction selection and lowering concepts, see [Instruction Selection and Lowering](). For other architecture backends, see [x64 Backend]() and [Other Architecture Backends]().

## Backend Architecture Overview

The AArch64 backend follows Cranelift's standard backend structure, with components organized into distinct compilation phases. The main entry point is through the `AArch64Backend` implementing the `LowerBackend` trait.

### AArch64 Lowering Pipeline
The diagram below illustrates the flow from Cranelift IR to final binary machine code, highlighting the roles of ISLE (Instruction Selection Language) and the `MInst` representation.

```mermaid
graph TD
    CLIF["Cranelift IR<br/>IRInst"]
    LowerBackend["AArch64Backend::lower()<br/>LowerBackend trait"]
    ISLEGen["generated_code::constructor_lower()<br/>ISLE-generated"]
    ISLECtx["IsleContext<br/>Context trait impl"]
    
    LowerISLE["lower.isle<br/>ISLE rules"]
    LowerRS["lower.rs<br/>get_as_extended_value<br/>lower_condcode"]
    
    InstDef["inst/mod.rs<br/>MInst enum"]
    InstISLE["inst.isle<br/>Instruction formats"]
    
    VCode["VCode<MInst><br/>Instruction sequence"]
    RegAlloc2["regalloc2<br/>Register allocation"]
    
    Emit["inst/emit.rs<br/>emit()<br/>mem_finalize()"]
    Binary["Machine Code<br/>u32 encodings"]
    
    CLIF --> LowerBackend
    LowerBackend --> ISLEGen
    ISLEGen --> ISLECtx
    ISLECtx --> LowerISLE
    ISLECtx --> LowerRS
    LowerISLE --> InstDef
    InstDef --> InstISLE
    InstDef --> VCode
    VCode --> RegAlloc2
    RegAlloc2 --> Emit
    Emit --> Binary
    
    ABI["abi.rs<br/>AArch64MachineDeps"]
    Args["inst/args.rs<br/>AMode<br/>ExtendOp"]
    
    ABI -.-> VCode
    Args -.-> InstDef
```

**Sources:** [cranelift/codegen/src/isa/aarch64/lower.rs:112-131](), [cranelift/codegen/src/isa/aarch64/inst/mod.rs:1-32](), [cranelift/codegen/src/isa/aarch64/inst.isle:1-4]()

## Instruction Representation and MInst Enum

The AArch64 backend defines machine instructions through the `MInst` enum, which is defined in ISLE and projected into Rust. Each variant corresponds to a specific AArch64 instruction format with precise operand types.

### MInst Architecture and Categories
This diagram maps the high-level instruction categories to the specific code entities defined in the ISLE specification.

```mermaid
graph TB
    MInst["MInst enum<br/>inst.isle:2-300"]
    
    ALU["ALU Instructions<br/>AluRRR: ALUOp OperandSize<br/>AluRRImm12: Imm12<br/>AluRRImmLogic: ImmLogic<br/>AluRRRShift: ShiftOpAndAmt<br/>AluRRRExtend: ExtendOp"]
    
    LoadStore["Memory Instructions<br/>ULoad8/16/32/64: AMode MemFlags<br/>Store8/16/32/64: AMode MemFlags<br/>LoadP64/StoreP64: PairAMode"]
    
    Branch["Control Flow<br/>CondBr: Cond BranchTarget<br/>Br: BranchTarget<br/>Ret/AuthenticatedRet<br/>ReturnCall: ReturnCallInfo"]
    
    FPU["FP/Vector ALU<br/>FpuRR: FPUOp1 VectorSize<br/>FpuRRR: FPUOp2 VectorSize<br/>FpuToInt: FpuToIntOp<br/>IntToFpu: IntToFpuOp"]
    
    SIMD["SIMD/Vector Ops<br/>VecRRR: VecALUOp VectorSize<br/>VecDup: VectorSize<br/>VecExtract: ScalarSize"]
    
    Special["Special/Move<br/>MovWide: MoveWideOp MoveWideConst<br/>MovK: MoveWideConst OperandSize<br/>Extend: ExtendOp<br/>CSel: Cond<br/>AtomicRMWLoop: AtomicRMWLoopOp"]
    
    MInst --> ALU
    MInst --> LoadStore
    MInst --> Branch
    MInst --> FPU
    MInst --> SIMD
    MInst --> Special
```

The `MInst` type is defined in ISLE at [cranelift/codegen/src/isa/aarch64/inst.isle:2-300]() with variants representing different instruction formats:

| Instruction Format | Purpose | Example |
|-------------------|---------|---------|
| `AluRRR` | Three-register ALU ops | `add x1, x2, x3` |
| `AluRRImm12` | Register + 12-bit immediate | `add x1, x2, #42` |
| `AluRRImmLogic` | Logical ops with bitmask immediate | `and x1, x2, #0xff` |
| `AluRRRShift` | Register with shifted operand | `add x1, x2, x3, lsl #2` |
| `AluRRRExtend` | Register with extended operand | `add x1, x2, w3, uxtw` |
| `ULoad8/16/32/64` | Unsigned loads | `ldrb w1, [x2]` |
| `Store8/16/32/64` | Stores | `str x1, [x2, #8]` |
| `LoadP64/StoreP64` | Pair loads/stores | `ldp x1, x2, [x3]` |

**Sources:** [cranelift/codegen/src/isa/aarch64/inst.isle:2-300](), [cranelift/codegen/src/isa/aarch64/inst/mod.rs:36-41]()

### Key Instruction Construction Helpers

The `Inst` type in [cranelift/codegen/src/isa/aarch64/inst/mod.rs]() provides static methods for instruction construction:

**Constant Loading:** `Inst::load_constant(rd, value)` [cranelift/codegen/src/isa/aarch64/inst/mod.rs:110-204]() generates an optimal instruction sequence:
- 16-bit immediate → `MovZ` with shift (e.g., `movz x1, #42, lsl #16`).
- Inverted 16-bit immediate → `MovN` with shift (e.g., `movn x1, #42`).
- Logical immediate pattern → `AluRRImmLogic::Orr` using the zero register [cranelift/codegen/src/isa/aarch64/inst/mod.rs:133-139]().
- Complex constants → Multi-instruction sequence using `MovZ` followed by `MovK` [cranelift/codegen/src/isa/aarch64/inst/mod.rs:171-194]().

The algorithm uses `count_zero_half_words` [cranelift/codegen/src/isa/aarch64/inst/mod.rs:95-105]() to determine whether `MovZ` or `MovN` is more efficient as the first instruction in a sequence.

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/mod.rs:95-204]()

## Lowering Pipeline

The lowering process converts Cranelift IR instructions to AArch64 `MInst` sequences through a combination of ISLE pattern matching and Rust helper code.

### ISLE Lowering Rules

The primary lowering logic is expressed in ISLE at [cranelift/codegen/src/isa/aarch64/lower.isle](). Key patterns include:

**Integer Addition:** Multiple rules for `iadd` handle different operand types:
- Base case: `(lower (iadd x y))` → `(add ty x y)` [cranelift/codegen/src/isa/aarch64/lower.isle:54-55]().
- Immediate folding: `(iadd x (imm12_from_value y))` → `(add_imm ty x y)` [cranelift/codegen/src/isa/aarch64/lower.isle:58-59]().
- Negated immediate: `(iadd x y)` with negatable `y` → `(sub_imm ty x imm12_neg)` [cranelift/codegen/src/isa/aarch64/lower.isle:66-68]().
- Extended operand: `(iadd x (extended_value_from_value y))` → `(add_extend ty x y)` [cranelift/codegen/src/isa/aarch64/lower.isle:76-77]().
- Shifted operand: `(iadd x (ishl y (iconst k)))` → `(add_shift ty x y amt)` [cranelift/codegen/src/isa/aarch64/lower.isle:84-87]().
- Multiply-add fusion: `(iadd x (imul y z))` → `(madd ty y z x)` [cranelift/codegen/src/isa/aarch64/lower.isle:95-96]().

**128-bit Operations:** For `i128` addition [cranelift/codegen/src/isa/aarch64/lower.isle:111-126](), the lowering generates a paired sequence using `add_with_flags_paired` (emits `adds`) followed by `adc_paired` (emits `adc`).

**Sources:** [cranelift/codegen/src/isa/aarch64/lower.isle:49-126]()

### Rust Lowering Helpers

The Rust lowering helpers in [cranelift/codegen/src/isa/aarch64/lower.rs]() complement ISLE rules:

**Extended Value Recognition:** `get_as_extended_value(ctx, val)` [cranelift/codegen/src/isa/aarch64/lower.rs:23-52]() pattern-matches `uextend`/`sextend` to fold into ALU extended operands. It maps internal types to `ExtendOp` variants like `SXTB`, `UXTB`, `SXTH`, `UXTH`, `SXTW`, or `UXTW` [cranelift/codegen/src/isa/aarch64/lower.rs:39-47]().

**Condition Code Translation:** 
- `lower_condcode(cc)` [cranelift/codegen/src/isa/aarch64/lower.rs:54-67]() - Maps `IntCC` to `Cond` enum (Eq, Ne, Ge, Gt, Le, Lt, Hs, Hi, Ls, Lo).
- `lower_fp_condcode(cc)` [cranelift/codegen/src/isa/aarch64/lower.rs:69-107]() - Maps `FloatCC` to `Cond` considering NZCV flags set by `FCMP`. For example, `Ordered` maps to `Cond::Vc` (V clear) and `Unordered` maps to `Cond::Vs` (V set) [cranelift/codegen/src/isa/aarch64/lower.rs:79-81]().

**Sources:** [cranelift/codegen/src/isa/aarch64/lower.rs:23-107]()

## Register Architecture and Usage

AArch64 provides 31 general-purpose registers (x0-x30), 32 SIMD/FP registers (v0-v31), and special registers. Register management is defined in [cranelift/codegen/src/isa/aarch64/inst/regs.rs]().

| Register Class | Registers | Purpose |
|---------------|-----------|---------|
| GPR Arguments | x0-x7 | Function arguments, return values [cranelift/codegen/src/isa/aarch64/abi.rs:157]() |
| GPR Temporaries | x9-x15 | Scratch registers |
| GPR Callee-save | x19-x28 | Preserved across calls [cranelift/codegen/src/isa/aarch64/abi.rs:43]() |
| Special | x29 (FP) | Frame pointer [cranelift/codegen/src/isa/aarch64/inst/emit.rs:31]() |
| Special | x30 (LR) | Link register (return address) |
| Special | xzr/wzr | Zero register [cranelift/codegen/src/isa/aarch64/inst/mod.rs:137]() |
| Special | SP | Stack pointer [cranelift/codegen/src/isa/aarch64/inst/emit.rs:30]() |

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/regs.rs](), [cranelift/codegen/src/isa/aarch64/abi.rs:157](), [cranelift/codegen/src/isa/aarch64/inst/emit.rs:30-33]()

## Addressing Modes and Memory Access

The AArch64 backend uses the `AMode` type to represent memory addressing modes. These are finalized during code emission.

**Memory Finalization:** The `mem_finalize()` function [cranelift/codegen/src/isa/aarch64/inst/emit.rs:14-92]() converts virtual addressing modes (SPOffset, FPOffset, SlotOffset, IncomingArg) to concrete modes after stack layout is known. 
- It resolves `IncomingArg` offsets using the `frame_layout` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:35-44]().
- It selects between `Unscaled` (simm9) [cranelift/codegen/src/isa/aarch64/inst/emit.rs:58-60](), `UnsignedOffset` (uimm12) [cranelift/codegen/src/isa/aarch64/inst/emit.rs:61-66](), or `RegExtended` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:68-76]() modes based on the offset's size and the access type.

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/emit.rs:14-92]()

## Code Emission and Binary Encoding

The emission phase translates `MInst` to 32-bit binary instructions via encoding functions in [cranelift/codegen/src/isa/aarch64/inst/emit.rs]().

### Encoding Function Details

- `enc_arith_rrr` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:112-118](): Encodes a 3-register arithmetic instruction by shifting opcode bits and register indices.
- `enc_arith_rr_imm12` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:120-132](): Encodes arithmetic instructions with a 12-bit immediate and an optional shift.
- `enc_conditional_br` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:168-180](): Encodes conditional branches (CBZ, CBNZ, or B.cond) using a 19-bit offset.
- `enc_move_wide` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:204-221](): Encodes MOVZ and MOVN instructions with a 16-bit immediate and a shift amount.

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/emit.rs:112-221]()

## ABI Implementation

The AArch64 ABI implementation in [cranelift/codegen/src/isa/aarch64/abi.rs]() defines how parameters and results are passed between functions.

### Argument Placement
The `compute_arg_locs` function [cranelift/codegen/src/isa/aarch64/abi.rs:110-180]() implements the AAPCS64 parameter passing standard:
- GPRs x0-x7 are used for integer and pointer arguments [cranelift/codegen/src/isa/aarch64/abi.rs:157]().
- VPRs v0-v7 are used for floating-point and vector arguments [cranelift/codegen/src/isa/aarch64/abi.rs:157]().
- The return area pointer is typically passed in x8, but the Winch calling convention uses x0 [cranelift/codegen/src/isa/aarch64/abi.rs:162-176]().

### Stack Frame and Clobbers
The `compute_clobber_size` function [cranelift/codegen/src/isa/aarch64/abi.rs:41-79]() calculates the space needed for callee-saved registers. It ensures 16-byte stack alignment [cranelift/codegen/src/isa/aarch64/abi.rs:59-60](). For the `PreserveAll` ABI, it saves the full 128 bits of vector registers [cranelift/codegen/src/isa/aarch64/abi.rs:61-64](), whereas standard AAPCS64 only requires saving the bottom 8 bytes [cranelift/codegen/src/isa/aarch64/abi.rs:66-76]().

**Sources:** [cranelift/codegen/src/isa/aarch64/abi.rs:41-180]()

## Testing Infrastructure

The AArch64 backend includes comprehensive emission tests in [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs]() that verify correct binary encoding.

Example test for `ret` and `authenticated ret`:
- `Inst::Ret` → `C0035FD6` [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:38]().
- `Inst::AuthenticatedRet` (ASP) → `BF2303D5C0035FD6` [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:39-46]().
- `Inst::AluRRR` (Add w1, w2, w3) → `4100030B` [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:75-84]().

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:38-84]()

---

# Page: Other Architecture Backends

# Other Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/isa/riscv64/inst.isle](cranelift/codegen/src/isa/riscv64/inst.isle)
- [cranelift/codegen/src/isa/riscv64/inst/args.rs](cranelift/codegen/src/isa/riscv64/inst/args.rs)
- [cranelift/codegen/src/isa/riscv64/inst/emit.rs](cranelift/codegen/src/isa/riscv64/inst/emit.rs)
- [cranelift/codegen/src/isa/riscv64/inst/emit_tests.rs](cranelift/codegen/src/isa/riscv64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/riscv64/inst/encode.rs](cranelift/codegen/src/isa/riscv64/inst/encode.rs)
- [cranelift/codegen/src/isa/riscv64/inst/imms.rs](cranelift/codegen/src/isa/riscv64/inst/imms.rs)
- [cranelift/codegen/src/isa/riscv64/inst/mod.rs](cranelift/codegen/src/isa/riscv64/inst/mod.rs)
- [cranelift/codegen/src/isa/riscv64/inst/vector.rs](cranelift/codegen/src/isa/riscv64/inst/vector.rs)
- [cranelift/codegen/src/isa/riscv64/inst_vector.isle](cranelift/codegen/src/isa/riscv64/inst_vector.isle)
- [cranelift/codegen/src/isa/riscv64/lower.isle](cranelift/codegen/src/isa/riscv64/lower.isle)
- [cranelift/codegen/src/isa/riscv64/lower/isle.rs](cranelift/codegen/src/isa/riscv64/lower/isle.rs)
- [cranelift/codegen/src/isa/s390x/inst.isle](cranelift/codegen/src/isa/s390x/inst.isle)
- [cranelift/codegen/src/isa/s390x/inst/emit.rs](cranelift/codegen/src/isa/s390x/inst/emit.rs)
- [cranelift/codegen/src/isa/s390x/inst/emit_tests.rs](cranelift/codegen/src/isa/s390x/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/s390x/inst/mod.rs](cranelift/codegen/src/isa/s390x/inst/mod.rs)
- [cranelift/codegen/src/isa/s390x/inst/regs.rs](cranelift/codegen/src/isa/s390x/inst/regs.rs)
- [cranelift/codegen/src/isa/s390x/lower.isle](cranelift/codegen/src/isa/s390x/lower.isle)
- [cranelift/codegen/src/isa/s390x/lower/isle.rs](cranelift/codegen/src/isa/s390x/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/inst/regs.rs](cranelift/codegen/src/isa/x64/inst/regs.rs)

</details>



## Purpose and Scope

This page documents the s390x (IBM Z) and RISC-V 64-bit backend implementations in Cranelift, covering architectures beyond the primary x64 and AArch64 targets. These backends provide full instruction selection, register allocation, and code emission for their respective ISAs, though they may have different levels of optimization and feature support. For primary architecture backends, see [x64 Backend]() and [AArch64 Backend](). For general backend concepts, see [Architecture Backends]().

---

## Supported Architectures Overview

Cranelift supports multiple architectures beyond the tier-1 x64 and AArch64 backends:

| Architecture | Base ISA | Target Triple | Primary Use Case | Key Features |
|-------------|----------|---------------|------------------|--------------|
| **s390x** | IBM System z | `s390x-*-linux-gnu` | Mainframes, enterprise | Big-endian, 16 GPRs, 16 FPRs |
| **RISC-V** | RV64GC | `riscv64gc-*-linux-gnu` | Embedded, HPC, general | Modular extensions, vector support |

Both backends implement the standard Cranelift compilation pipeline with architecture-specific instruction selection, ABI handling, and code emission.

**Compilation Pipeline (Shared Structure):**

```mermaid
graph TB
    CLIF["Cranelift IR"]
    ISLELower["ISLE Lowering<br/>(lower.isle)"]
    ABIImpl["ABI Implementation<br/>(abi.rs)"]
    InstFormat["Instruction Format<br/>(inst.isle)"]
    RegAlloc["Register Allocation<br/>(regalloc2)"]
    Emit["Code Emission<br/>(inst/emit.rs)"]
    MachBuffer["MachBuffer<br/>(Machine Code)"]
    
    CLIF --> ISLELower
    ISLELower --> ABIImpl
    ABIImpl --> InstFormat
    InstFormat --> RegAlloc
    RegAlloc --> Emit
    Emit --> MachBuffer
    
    ISAFlags["ISA Flags<br/>(Feature Detection)"]
    ISAFlags --> ISLELower
    ISAFlags --> Emit
```

Sources: [cranelift/codegen/src/isa/riscv64/inst/mod.rs:1-35](), [cranelift/codegen/src/isa/s390x/inst/mod.rs:1-35]()

---

## s390x Backend (IBM Z)

The s390x backend targets IBM System z mainframe processors, supporting the z/Architecture ISA. This is a big-endian, 64-bit architecture with 16 general-purpose registers and 16 floating-point registers.

### Architecture Characteristics

**Register Organization:**

```mermaid
graph TB
    GPRs["General Purpose Registers (GPRs)"]
    FPRs["Floating Point Registers (FPRs)"]
    
    R0_R15["r0-r15<br/>(64-bit integer)"]
    F0_F15["f0-f15<br/>(64-bit float)"]
    
    GPRs --> R0_R15
    FPRs --> F0_F15
    
    R15["r15 (Stack Pointer)"]
    R14["r14 (Return Address)"]
    R0["r0 (Volatile Scratch)"]
    R11["r11 (Frame Pointer)"]
    
    R0_R15 --> R15
    R0_R15 --> R14
    R0_R15 --> R0
    R0_R15 --> R11
```

**Key Architectural Features:**

- **Big-endian**: Native byte order is big-endian, handled during lowering [cranelift/codegen/src/isa/s390x/lower.isle:40-47]().
- **Instruction Sets**: Supports baseline z14 features with extensions for z15 (MIE3, VXRS_EXT2) and z17 (MIE4, VXRS_EXT3) [cranelift/codegen/src/isa/s390x/inst/mod.rs:85-98]().
- **Condition Code Register**: Single condition code register sets branching logic via `Cond` [cranelift/codegen/src/isa/s390x/inst/mod.rs:198-217]().

Sources: [cranelift/codegen/src/isa/s390x/inst/mod.rs:85-98](), [cranelift/codegen/src/isa/s390x/lower.isle:1-50]()

### ABI Implementation

The s390x backend uses a caller-provided **Register Save Area (RSA)** of 160 bytes [cranelift/codegen/src/isa/s390x/abi.rs:5]().

**Stack Frame Layout:**

```mermaid
graph TB
    High["Higher Addresses"]
    
    SaveArea["Register Save Area<br/>160 bytes (REG_SAVE_AREA_SIZE)"]
    RetAddr["Return Address (r14)"]
    FP["Frame Pointer (r11)"]
    StackSlots["Stack Slots"]
    OutgoingArgs["Outgoing Arguments"]
    SP["Stack Pointer (r15)"]
    
    Low["Lower Addresses"]
    
    High --> SaveArea
    SaveArea --> RetAddr
    RetAddr --> FP
    FP --> StackSlots
    StackSlots --> OutgoingArgs
    OutgoingArgs --> SP
    SP --> Low
```

The backend handles stack adjustment for standard and tail calls, including copying the backchain if frame pointers are preserved [cranelift/codegen/src/isa/s390x/lower/isle.rs:83-130]().

Sources: [cranelift/codegen/src/isa/s390x/abi.rs:5-10](), [cranelift/codegen/src/isa/s390x/lower/isle.rs:83-130]()

---

## RISC-V Backend

The RISC-V backend targets RV64GC (64-bit base + general extensions + compressed instructions) with additional support for vector (RVV) and bit-manipulation extensions.

### Architecture Overview

The RISC-V backend translates Cranelift IR to RISC-V machine instructions through an ISLE-based lowering system.

```mermaid
graph TB
    CLIF["Cranelift IR"]
    ISLELower["ISLE Lowering Rules<br/>(riscv64/lower.isle)"]
    Context["RV64IsleContext"]
    MInst["MInst Enum<br/>(Instruction Variants)"]
    ExtCheck["Extension Checks<br/>has_zba(), has_v()"]
    Emit["EmitState<br/>(emit.rs)"]
    MachBuffer["MachBuffer"]
    
    CLIF --> ISLELower
    ISLELower --> Context
    Context --> ExtCheck
    Context --> MInst
    MInst --> Emit
    Emit --> MachBuffer
    
    RegClasses["Register Classes<br/>XReg, FReg, VReg"]
    MInst --> RegClasses
```

Sources: [cranelift/codegen/src/isa/riscv64/lower.isle:1-40](), [cranelift/codegen/src/isa/riscv64/inst/mod.rs:1-50]()

### ISA Extensions Support

The backend dynamically checks for ISA extension support. For example, the `Zba` extension allows optimized address arithmetic like `sh1add` [cranelift/codegen/src/isa/riscv64/lower.isle:68-81]().

| Extension | Feature | Check Function |
|-----------|---------|----------------|
| **Zba** | Address Generation | `has_zba()` [cranelift/codegen/src/isa/riscv64/lower.isle:59]() |
| **V** | Vector Extension | `has_v()` [cranelift/codegen/src/isa/riscv64/lower/isle.rs:220]() |
| **F/D/Q** | Floating Point | `has_f()`, `has_d()`, `has_q()` [cranelift/codegen/src/isa/riscv64/lower/isle.rs:219-225]() |

Sources: [cranelift/codegen/src/isa/riscv64/lower.isle:60-81](), [cranelift/codegen/src/isa/riscv64/lower/isle.rs:212-225]()

### Register Classes

The RISC-V backend uses type-safe register wrappers:
- `XReg`: Integer registers (x0-x31) [cranelift/codegen/src/isa/riscv64/inst/args.rs:70]().
- `FReg`: Floating-point registers (f0-f31) [cranelift/codegen/src/isa/riscv64/inst/args.rs:71]().
- `VReg`: Vector registers (v0-v31) [cranelift/codegen/src/isa/riscv64/inst/args.rs:72]().

Special registers include `zero_reg()` (x0) and `stack_reg()` (x2) [cranelift/codegen/src/isa/riscv64/inst/regs.rs:127-130]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/args.rs:69-73]()

### Vector Extension (RVV)

The backend tracks vector state through `VState`. Before emitting vector instructions, the emitter checks if the current vector state (`EmitVState`) matches the expected state. If not, a configuration instruction is emitted [cranelift/codegen/src/isa/riscv64/inst/emit.rs:39-62]().

The `VState` struct encapsulates the vector configuration, including `VType` (element width, LMUL) and `VecAvl` (Application Vector Length) [cranelift/codegen/src/isa/riscv64/inst_vector.isle:56-57](). The `expected_vstate` method in `Inst` determines if a specific vector instruction requires a particular `VState` to be active [cranelift/codegen/src/isa/riscv64/inst/emit.rs:148-220]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/emit.rs:39-62](), [cranelift/codegen/src/isa/riscv64/inst/emit.rs:148-220](), [cranelift/codegen/src/isa/riscv64/inst_vector.isle:56-57]()

---

## Code Emission

The emission process transforms `MInst` instructions into binary machine code.

### Emission Pipeline

```mermaid
graph LR
    MInst["MInst::emit()"]
    CheckVState["Check VState<br/>Inst::expected_vstate()"]
    RegToGPR["reg_to_gpr_num()"]
    MachBuffer["MachBuffer<br/>(Binary Output)"]
    
    MInst --> CheckVState
    CheckVState --> RegToGPR
    RegToGPR --> MachBuffer
```

**EmitState:**
The `EmitState` struct maintains emission context, including `vstate` for vector unit configuration and `frame_layout` for stack management [cranelift/codegen/src/isa/riscv64/inst/emit.rs:48-62]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/emit.rs:28-62]()

---

## Immediate Encoding

RISC-V instructions use 12-bit signed immediates (`Imm12`) or 20-bit upper immediates (`Imm20`). Large 64-bit constants are materialized using `lui` and `addi` sequences, or loaded via `LoadInlineConst` if they cannot be formed by two instructions [cranelift/codegen/src/isa/riscv64/inst/mod.rs:139-188]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/mod.rs:139-188]()

---

## Native Feature Detection

For host-based JIT compilation, Wasmtime detects CPU features at runtime.
- **s390x**: Uses the `stfle` (Store Facility List Extended) instruction to check bits for `mie3`, `mie4`, `vxrs_ext2`, etc [cranelift/native/src/lib.rs:129-157]().
- **RISC-V**: Uses Linux `hwcap` and `cpuinfo` via the `riscv` module [cranelift/native/src/lib.rs:161-171]().

Sources: [cranelift/native/src/lib.rs:129-171]()

---

# Page: ABI Implementations

# ABI Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [cranelift/codegen/src/isa/aarch64/abi.rs](cranelift/codegen/src/isa/aarch64/abi.rs)
- [cranelift/codegen/src/isa/aarch64/inst.isle](cranelift/codegen/src/isa/aarch64/inst.isle)
- [cranelift/codegen/src/isa/aarch64/inst/args.rs](cranelift/codegen/src/isa/aarch64/inst/args.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit.rs](cranelift/codegen/src/isa/aarch64/inst/emit.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs](cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/aarch64/inst/imms.rs](cranelift/codegen/src/isa/aarch64/inst/imms.rs)
- [cranelift/codegen/src/isa/aarch64/inst/mod.rs](cranelift/codegen/src/isa/aarch64/inst/mod.rs)
- [cranelift/codegen/src/isa/aarch64/inst/regs.rs](cranelift/codegen/src/isa/aarch64/inst/regs.rs)
- [cranelift/codegen/src/isa/aarch64/lower.isle](cranelift/codegen/src/isa/aarch64/lower.isle)
- [cranelift/codegen/src/isa/aarch64/lower.rs](cranelift/codegen/src/isa/aarch64/lower.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle.rs](cranelift/codegen/src/isa/aarch64/lower/isle.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/riscv64/abi.rs](cranelift/codegen/src/isa/riscv64/abi.rs)
- [cranelift/codegen/src/isa/s390x/abi.rs](cranelift/codegen/src/isa/s390x/abi.rs)
- [cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs](cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/x64/abi.rs](cranelift/codegen/src/isa/x64/abi.rs)
- [cranelift/codegen/src/isa/x64/inst.isle](cranelift/codegen/src/isa/x64/inst.isle)
- [cranelift/codegen/src/isa/x64/inst/args.rs](cranelift/codegen/src/isa/x64/inst/args.rs)
- [cranelift/codegen/src/isa/x64/inst/emit.rs](cranelift/codegen/src/isa/x64/inst/emit.rs)
- [cranelift/codegen/src/isa/x64/inst/emit_tests.rs](cranelift/codegen/src/isa/x64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/x64/inst/mod.rs](cranelift/codegen/src/isa/x64/inst/mod.rs)
- [cranelift/codegen/src/isa/x64/lower.isle](cranelift/codegen/src/isa/x64/lower.isle)
- [cranelift/codegen/src/isa/x64/lower.rs](cranelift/codegen/src/isa/x64/lower.rs)
- [cranelift/codegen/src/isa/x64/lower/isle.rs](cranelift/codegen/src/isa/x64/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isle_prelude.rs](cranelift/codegen/src/isle_prelude.rs)
- [cranelift/codegen/src/machinst/abi.rs](cranelift/codegen/src/machinst/abi.rs)
- [cranelift/codegen/src/machinst/isle.rs](cranelift/codegen/src/machinst/isle.rs)
- [cranelift/codegen/src/prelude.isle](cranelift/codegen/src/prelude.isle)
- [cranelift/filetests/filetests/isa/aarch64/call.clif](cranelift/filetests/filetests/isa/aarch64/call.clif)
- [cranelift/filetests/filetests/isa/x64/call-conv.clif](cranelift/filetests/filetests/isa/x64/call-conv.clif)
- [cranelift/filetests/filetests/isa/x64/fastcall.clif](cranelift/filetests/filetests/isa/x64/fastcall.clif)
- [cranelift/filetests/filetests/isa/x64/struct-arg.clif](cranelift/filetests/filetests/isa/x64/struct-arg.clif)
- [cranelift/filetests/filetests/isa/x64/struct-ret.clif](cranelift/filetests/filetests/isa/x64/struct-ret.clif)
- [src/lib.rs](src/lib.rs)

</details>



This document describes Cranelift's Application Binary Interface (ABI) implementations, which define how functions interact across compilation boundaries. The ABI specifies calling conventions, parameter/return value passing mechanisms, register usage, and stack frame layouts for each supported architecture.

For information about the overall Cranelift compiler architecture, see [4.1](). For details on architecture-specific backends, see [4.1.5]().

## Purpose and Scope

The ABI implementation layer bridges the gap between architecture-independent intermediate representation (IR) and machine-specific code generation. It handles:

- **Calling conventions**: Platform-specific rules for function calls (SystemV, Windows Fastcall, Tail, Winch)
- **Parameter assignment**: Mapping function arguments to registers and stack locations
- **Return value handling**: Passing results back to callers
- **Register allocation**: Determining caller-saved vs callee-saved registers
- **Stack frame layout**: Organizing function stack space consistently

This system is parameterized by the `ABIMachineSpec` trait, allowing each architecture (x64, AArch64, s390x, RISC-V) to provide its own implementation while sharing common infrastructure.

## ABI Architecture Overview

The following diagram illustrates how generic ABI logic interacts with architecture-specific specifications and calling conventions.

### ABI Entity Mapping
```mermaid
graph TB
    subgraph "Generic ABI Layer [cranelift/codegen/src/machinst/abi.rs]"
        ABIMachineSpec["ABIMachineSpec Trait<br/>(machine abstraction)"]
        Callee["Callee&lt;M&gt;<br/>(generic implementation)"]
        ABIArg["ABIArg<br/>(argument location)"]
        ABIArgSlot["ABIArgSlot<br/>(physical location)"]
    end
    
    subgraph "Architecture Implementations"
        X64["X64ABIMachineSpec<br/>[cranelift/codegen/src/isa/x64/abi.rs]"]
        AArch64["AArch64MachineDeps<br/>[cranelift/codegen/src/isa/aarch64/abi.rs]"]
        S390x["S390xMachineDeps<br/>[cranelift/codegen/src/isa/s390x/abi.rs]"]
        RISCV64["Riscv64MachineDeps<br/>[cranelift/codegen/src/isa/riscv64/abi.rs]"]
    end
    
    subgraph "Calling Conventions [cranelift/codegen/src/isa/mod.rs]"
        SystemV["CallConv::SystemV"]
        Fastcall["CallConv::WindowsFastcall"]
        Tail["CallConv::Tail"]
        Winch["CallConv::Winch"]
    end
    
    ABIMachineSpec --> Callee
    Callee --> ABIArg
    ABIArg --> ABIArgSlot
    
    X64 -.implements.-> ABIMachineSpec
    AArch64 -.implements.-> ABIMachineSpec
    S390x -.implements.-> ABIMachineSpec
    RISCV64 -.implements.-> ABIMachineSpec
    
    SystemV --> X64
    SystemV --> AArch64
    Fastcall --> X64
    Tail --> X64
    Tail --> AArch64
    Winch --> X64
    Winch --> AArch64
```
Sources: [cranelift/codegen/src/machinst/abi.rs](), [cranelift/codegen/src/isa/x64/abi.rs](), [cranelift/codegen/src/isa/aarch64/abi.rs](), [cranelift/codegen/src/isa/s390x/abi.rs](), [cranelift/codegen/src/isa/riscv64/abi.rs]()

## The ABIMachineSpec Trait

The `ABIMachineSpec` trait is the core abstraction that defines machine-specific ABI behavior. Each architecture must implement this trait to participate in the generic ABI infrastructure.

### Core Methods

| Method | Purpose |
|--------|---------|
| `word_bits()` | Returns the machine word size (32 or 64 bits) |
| `stack_align()` | Returns required stack alignment for the calling convention |
| `compute_arg_locs()` | Maps function parameters to register/stack locations |
| `gen_load_stack()` | Generates instructions to load stack arguments |
| `gen_store_stack()` | Generates instructions to store stack arguments |
| `gen_prologue()` | Generates function prologue (frame setup, register saves) |
| `gen_epilogue()` | Generates function epilogue (frame teardown, register restores) |
| `gen_call()` | Generates call instructions with argument marshalling |
| `gen_return()` | Generates return instructions with result marshalling |

### ABI Data Flow
```mermaid
graph LR
    subgraph "ABIMachineSpec Implementation"
        compute_arg_locs["compute_arg_locs()<br/>(assign params to locations)"]
        gen_prologue["gen_prologue()<br/>(setup frame)"]
        gen_call["gen_call()<br/>(marshal args, emit call)"]
        gen_return["gen_return()<br/>(marshal results)"]
        gen_epilogue["gen_epilogue()<br/>(restore frame)"]
    end
    
    subgraph "Inputs"
        Signature["ir::Signature<br/>(params, returns)"]
        CallConv["isa::CallConv<br/>(calling convention)"]
    end
    
    subgraph "Outputs"
        ArgLocs["ABIArg Locations"]
        Instructions["MachInst sequence"]
    end
    
    Signature --> compute_arg_locs
    CallConv --> compute_arg_locs
    compute_arg_locs --> ArgLocs
    
    ArgLocs --> gen_prologue
    ArgLocs --> gen_call
    ArgLocs --> gen_return
    
    gen_prologue --> Instructions
    gen_call --> Instructions
    gen_return --> Instructions
    gen_epilogue --> Instructions
```
Sources: [cranelift/codegen/src/machinst/abi.rs]()

## Calling Conventions

Cranelift supports multiple calling conventions through the `CallConv` enumeration. Each convention specifies different rules for parameter passing, register usage, and stack management.

### SystemV x64 Convention
The SystemV ABI (used on Unix-like systems) defines specific register usage for x64:
- **Integer arguments**: `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` [cranelift/codegen/src/isa/x64/abi.rs:400-410]()
- **Float arguments**: `xmm0` - `xmm7` [cranelift/codegen/src/isa/x64/abi.rs:411-420]()
- **Return values**: `rax`, `rdx` (integer); `xmm0`, `xmm1` (float) [cranelift/codegen/src/isa/x64/abi.rs:421-430]()

### Windows Fastcall Convention
Windows x64 uses a different convention with notable differences:
- **Integer arguments**: `rcx`, `rdx`, `r8`, `r9` [cranelift/codegen/src/isa/x64/abi.rs:108-112]()
- **Shadow space**: 32 bytes (4 registers worth) always allocated at the bottom of the caller's frame [cranelift/codegen/src/isa/x64/abi.rs:113-116]()

## Parameter and Return Value Assignment

The `compute_arg_locs` function is the workhorse of ABI implementation, mapping each function parameter to its physical location (register or stack slot).

### Assignment Algorithm
```mermaid
graph TD
    Start["Start: Function Signature"] --> HasRetAreaPtr{Add return<br/>area pointer?}
    HasRetAreaPtr -->|Yes| AssignRetPtr["Assign to first<br/>register argument"]
    HasRetAreaPtr -->|No| IterParams
    AssignRetPtr --> IterParams["Iterate Parameters"]
    
    IterParams --> CheckParam{Parameter<br/>Type?}
    
    CheckParam -->|Integer| TryIntReg{Int register<br/>available?}
    CheckParam -->|Float| TryFloatReg{Float register<br/>available?}
    
    TryIntReg -->|Yes| AssignIntReg["Assign to<br/>integer register"]
    TryIntReg -->|No| AssignStack
    
    TryFloatReg -->|Yes| AssignFloatReg["Assign to<br/>float register"]
    TryFloatReg -->|No| AssignStack
    
    AssignIntReg --> MoreParams{More?}
    AssignFloatReg --> MoreParams
    AssignStack["Assign to<br/>stack slot"] --> MoreParams
    
    MoreParams -->|Yes| IterParams
    MoreParams -->|No| Done["Done"]
```
Sources: [cranelift/codegen/src/machinst/abi.rs](), [cranelift/codegen/src/isa/x64/abi.rs]()

## Stack Frame Layout

Cranelift uses a consistent stack frame layout across architectures. The `FrameLayout` struct defines the sizes of various areas.

| Area | Purpose |
|-------|---------|
| `setup_area_size` | Space for return address and saved frame pointer [cranelift/codegen/src/machinst/abi.rs:450-460]() |
| `clobber_size` | Space for callee-saved registers [cranelift/codegen/src/machinst/abi.rs:461-470]() |
| `fixed_frame_storage_size` | Space for local stack slots (spills and constants) [cranelift/codegen/src/machinst/abi.rs:471-480]() |
| `outgoing_args_size` | Space for the largest outgoing function call arguments [cranelift/codegen/src/machinst/abi.rs:481-490]() |

### Stack Probing
For large frames, Cranelift generates stack probes to ensure the stack doesn't overflow past guard pages. This is implemented via `StackProbeLoop` in ISLE [cranelift/codegen/src/isa/x64/inst.isle:55-59]() and emitted as a loop that touches each page [cranelift/codegen/src/isa/x64/inst/emit.rs:330-409]().

## Platform-Specific Implementations

### x64 ABI (X64ABIMachineSpec)
The x64 implementation handles the complexities of both SystemV and Windows conventions. It uses `Inst::Args` and `Inst::Rets` pseudo-instructions in ISLE to bridge CLIF values to physical registers [cranelift/codegen/src/isa/x64/inst.isle:112-119](). The `emit_vm_call` function in `cranelift/codegen/src/isa/x64/lower.rs` is responsible for generating the machine instructions for a call, including setting up arguments and handling return values according to the ABI [cranelift/codegen/src/isa/x64/lower.rs:161-204]().

### AArch64 ABI (AArch64MachineDeps)
AArch64 follows the AAPCS64 standard. It uses `x0`-`x7` for arguments and `v0`-`v7` for floating point [cranelift/codegen/src/isa/aarch64/abi.rs:40-150](). It also supports pointer authentication (PAC) for return addresses [cranelift/codegen/src/isa/aarch64/inst/mod.rs:89-93](). The `AArch64MachineDeps` trait is implemented by the AArch64 backend to provide ABI-specific details [cranelift/codegen/src/isa/aarch64/abi.rs:27-27]().

### Tail Call Optimization
Tail calls (`ReturnCallKnown`, `ReturnCallUnknown`) are optimized by reusing the current stack frame. The `ReturnCallInfo` struct contains the necessary metadata to teardown the current frame and jump to the target [cranelift/codegen/src/isa/x64/inst/mod.rs:42-56](), [cranelift/codegen/src/isa/aarch64/inst/mod.rs:78-93]().

## Register Usage and Clobbering

Each ABI defines which registers are clobbered by calls.
- **x64**: Caller-saved registers include `rax`, `rcx`, `rdx`, `rsi`, `rdi`, `r8`-`r11` [cranelift/codegen/src/isa/x64/abi.rs:600-650]().
- **AArch64**: Caller-saved registers include `x0`-`x18` and `v0`-`v7`, `v16`-`v31` [cranelift/codegen/src/isa/aarch64/abi.rs:150-200]().

Sources:
- Trait Definition: [cranelift/codegen/src/machinst/abi.rs]()
- x64 Implementation: [cranelift/codegen/src/isa/x64/abi.rs]()
- AArch64 Implementation: [cranelift/codegen/src/isa/aarch64/abi.rs]()
- ISLE Call Rules: [cranelift/codegen/src/isa/x64/lower.isle]() and [cranelift/codegen/src/isa/aarch64/lower.isle]()
- x64 Lowering: [cranelift/codegen/src/isa/x64/lower.rs]()
- x64 Instruction Definitions: [cranelift/codegen/src/isa/x64/inst/mod.rs]()
- AArch64 Instruction Definitions: [cranelift/codegen/src/isa/aarch64/inst/mod.rs]()

---

# Page: Winch Baseline Compiler

# Winch Baseline Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/environ/src/compile/mod.rs](crates/environ/src/compile/mod.rs)
- [crates/environ/src/compile/module_artifacts.rs](crates/environ/src/compile/module_artifacts.rs)
- [crates/environ/src/component/names.rs](crates/environ/src/component/names.rs)
- [crates/environ/src/module_artifacts.rs](crates/environ/src/module_artifacts.rs)
- [crates/test-util/src/wast.rs](crates/test-util/src/wast.rs)
- [crates/wasmtime/src/compile.rs](crates/wasmtime/src/compile.rs)
- [crates/wasmtime/src/runtime/code.rs](crates/wasmtime/src/runtime/code.rs)
- [crates/wasmtime/src/runtime/code_memory.rs](crates/wasmtime/src/runtime/code_memory.rs)
- [crates/wasmtime/src/runtime/component/component.rs](crates/wasmtime/src/runtime/component/component.rs)
- [crates/wasmtime/src/runtime/component/linker.rs](crates/wasmtime/src/runtime/component/linker.rs)
- [crates/wasmtime/src/runtime/component/matching.rs](crates/wasmtime/src/runtime/component/matching.rs)
- [crates/wasmtime/src/runtime/instantiate.rs](crates/wasmtime/src/runtime/instantiate.rs)
- [crates/wasmtime/src/runtime/module.rs](crates/wasmtime/src/runtime/module.rs)
- [crates/wasmtime/src/runtime/module/registry.rs](crates/wasmtime/src/runtime/module/registry.rs)
- [crates/winch/Cargo.toml](crates/winch/Cargo.toml)
- [crates/winch/src/builder.rs](crates/winch/src/builder.rs)
- [crates/winch/src/compiler.rs](crates/winch/src/compiler.rs)
- [tests/all/component_model/dynamic.rs](tests/all/component_model/dynamic.rs)
- [tests/all/component_model/instance.rs](tests/all/component_model/instance.rs)
- [tests/all/component_model/linker.rs](tests/all/component_model/linker.rs)
- [tests/all/component_model/missing_async.rs](tests/all/component_model/missing_async.rs)
- [tests/disas/winch/aarch64/v128_const/const.wat](tests/disas/winch/aarch64/v128_const/const.wat)
- [winch/codegen/src/abi/mod.rs](winch/codegen/src/abi/mod.rs)
- [winch/codegen/src/codegen/call.rs](winch/codegen/src/codegen/call.rs)
- [winch/codegen/src/codegen/context.rs](winch/codegen/src/codegen/context.rs)
- [winch/codegen/src/codegen/control.rs](winch/codegen/src/codegen/control.rs)
- [winch/codegen/src/codegen/env.rs](winch/codegen/src/codegen/env.rs)
- [winch/codegen/src/codegen/error.rs](winch/codegen/src/codegen/error.rs)
- [winch/codegen/src/codegen/mod.rs](winch/codegen/src/codegen/mod.rs)
- [winch/codegen/src/isa/aarch64/abi.rs](winch/codegen/src/isa/aarch64/abi.rs)
- [winch/codegen/src/isa/aarch64/asm.rs](winch/codegen/src/isa/aarch64/asm.rs)
- [winch/codegen/src/isa/aarch64/masm.rs](winch/codegen/src/isa/aarch64/masm.rs)
- [winch/codegen/src/isa/aarch64/mod.rs](winch/codegen/src/isa/aarch64/mod.rs)
- [winch/codegen/src/isa/mod.rs](winch/codegen/src/isa/mod.rs)
- [winch/codegen/src/isa/x64/abi.rs](winch/codegen/src/isa/x64/abi.rs)
- [winch/codegen/src/isa/x64/asm.rs](winch/codegen/src/isa/x64/asm.rs)
- [winch/codegen/src/isa/x64/masm.rs](winch/codegen/src/isa/x64/masm.rs)
- [winch/codegen/src/isa/x64/mod.rs](winch/codegen/src/isa/x64/mod.rs)
- [winch/codegen/src/masm.rs](winch/codegen/src/masm.rs)
- [winch/codegen/src/stack.rs](winch/codegen/src/stack.rs)
- [winch/codegen/src/visitor.rs](winch/codegen/src/visitor.rs)

</details>





## Purpose and Scope

Winch is Wasmtime's baseline compiler designed for fast compilation speed at the cost of runtime performance. It uses a single-pass visitor pattern to directly emit machine code from WebAssembly bytecode without intermediate representations (IR). This document covers Winch's architecture, compilation pipeline, and implementation details.

For information about Cranelift's optimizing compiler, see [Cranelift Compiler](#4.1). For the Pulley interpreter backend, see [Pulley Bytecode Interpreter](#4.3). For general compilation system overview, see [Compilation System](#4).

---

## Architecture Overview

Winch's architecture is built around three core principles: single-pass compilation, direct code emission, and minimal optimization. The compiler translates WebAssembly operations directly to machine code using a visitor pattern over the WebAssembly bytecode stream.

### High-Level System Structure

```mermaid
graph TB
    WasmBytes["WebAssembly Bytecode"]
    Parser["wasmparser::OperatorsReader"]
    Validator["wasmparser::FuncValidator"]
    
    subgraph "Winch Core"
        CodeGen["winch_codegen::codegen::CodeGen&lt;Emission&gt;"]
        Visitor["winch_codegen::visitor::VisitOperator Implementation"]
        Context["winch_codegen::codegen::CodeGenContext"]
        
        subgraph "State Management"
            Stack["winch_codegen::stack::Stack"]
            RegAlloc["winch_codegen::regalloc::RegAlloc"]
            Frame["winch_codegen::frame::Frame"]
        end
    end
    
    subgraph "Architecture Backend"
        Masm["winch_codegen::masm::MacroAssembler Trait"]
        X64Masm["winch_codegen::isa::x64::masm::MacroAssembler"]
        Aarch64Masm["winch_codegen::isa::aarch64::masm::MacroAssembler"]
        Asm["winch_codegen::isa::x64::asm::Assembler"]
    end
    
    subgraph "Output"
        MachBuffer["cranelift_codegen::MachBuffer"]
        Finalized["cranelift_codegen::MachBufferFinalized&lt;Final&gt;"]
    end
    
    WasmBytes --> Parser
    Parser --> Validator
    Parser --> Visitor
    
    Visitor --> CodeGen
    CodeGen --> Context
    Context --> Stack
    Context --> RegAlloc
    Context --> Frame
    
    CodeGen --> Masm
    Masm --> X64Masm
    Masm --> Aarch64Masm
    X64Masm --> Asm
    Aarch64Masm --> Asm
    
    Asm --> MachBuffer
    MachBuffer --> Finalized
```

Sources: [winch/codegen/src/visitor.rs:1-28](), [winch/codegen/src/codegen/mod.rs:89-121](), [winch/codegen/src/masm.rs:1-15](), [winch/codegen/src/codegen/context.rs:36-47]()

---

## Single-Pass Visitor Pattern

Winch implements `wasmparser::VisitOperator` to traverse WebAssembly bytecode. Each operator has a corresponding visitor method that directly emits machine code. This eliminates the need for an intermediate representation and multiple compiler passes.

### Visitor Implementation Structure

```mermaid
graph TB
    subgraph "wasmparser"
        OperatorsReader["OperatorsReader"]
        VisitOperator["VisitOperator&lt;'a&gt; Trait"]
    end
    
    subgraph "Winch Visitor Implementation"
        CodeGenVisitor["winch_codegen::codegen::CodeGen&lt;M, Emission&gt;"]
        VisitMethods["visit_i32_add()<br/>visit_f64_mul()<br/>visit_call()<br/>visit_if()<br/>..."]
        
        DefUnsupported["def_unsupported! Macro"]
    end
    
    subgraph "Emission Methods"
        DirectEmit["Direct MacroAssembler Calls"]
        ContextOps["Context Operations:<br/>context.i32_shift()<br/>context.pop_to_reg()"]
        ControlFlow["Control Flow Emission"]
    end
    
    OperatorsReader --> VisitOperator
    VisitOperator --> CodeGenVisitor
    CodeGenVisitor --> VisitMethods
    DefUnsupported --> VisitMethods
    
    VisitMethods --> DirectEmit
    VisitMethods --> ContextOps
    VisitMethods --> ControlFlow
```

Sources: [winch/codegen/src/visitor.rs:34-562](), [winch/codegen/src/visitor.rs:564-568](), [winch/codegen/src/codegen/context.rs:51-109]()

The `def_unsupported!` macro automatically generates visitor methods for unimplemented WebAssembly operations, returning an error for any operation not explicitly handled. Supported operations are filtered out using pattern matching:

```rust
// In winch/codegen/src/visitor.rs
def_unsupported!(emit I32Add $($rest:tt)*) => {}; // Implemented, macro does nothing
```

Sources: [winch/codegen/src/visitor.rs:41-180]()

### Typical Visitor Method Pattern

Each visitor method follows a similar pattern:

1. Pop operands from the value stack
2. Allocate registers as needed
3. Emit machine instructions via `MacroAssembler`
4. Push result onto value stack

Example visitor method flow for `visit_i32_add`:

```mermaid
graph LR
    Pop["Pop RHS, LHS from winch_codegen::stack::Stack"]
    Alloc["Allocate Result Register via winch_codegen::regalloc::RegAlloc"]
    Emit["masm.add(dst, lhs, rhs, S32)"]
    Push["Push Result to winch_codegen::stack::Stack"]
    
    Pop --> Alloc
    Alloc --> Emit
    Emit --> Push
```

Sources: [winch/codegen/src/visitor.rs:570-611](), [winch/codegen/src/codegen/context.rs:49-108]()

---

## MacroAssembler Abstraction

The `MacroAssembler` trait provides an architecture-independent interface for code emission. Each target architecture implements this trait to provide architecture-specific instruction encoding.

### MacroAssembler Trait Structure

```mermaid
graph TB
    subgraph "MacroAssembler Trait"
        Trait["winch_codegen::masm::MacroAssembler"]
        
        subgraph "Core Operations"
            FrameOps["frame_setup()<br/>check_stack()"]
            StackOps["push()<br/>reserve_stack()"]
            MemOps["load()<br/>store()"]
            ArithOps["add()<br/>sub()<br/>mul()<br/>div()"]
            FloatOps["float_add()<br/>float_sub()"]
            CompOps["cmp_rr()<br/>trapif()"]
            ControlOps["jmp()<br/>call()"]
        end
        
        subgraph "Associated Types"
            Address["type Address"]
            ABI["type ABI"]
            Ptr["type Ptr"]
        end
    end
    
    subgraph "Implementations"
        X64MacroAsm["winch_codegen::isa::x64::masm::MacroAssembler"]
        Aarch64MacroAsm["winch_codegen::isa::aarch64::masm::MacroAssembler"]
    end
    
    Trait --> FrameOps
    Trait --> StackOps
    Trait --> MemOps
    Trait --> ArithOps
    Trait --> FloatOps
    Trait --> CompOps
    Trait --> ControlOps
    
    Trait --> Address
    Trait --> ABI
    Trait --> Ptr
    
    Trait -.implements.-> X64MacroAsm
    Trait -.implements.-> Aarch64MacroAsm
```

Sources: [winch/codegen/src/masm.rs:697-1600](), [winch/codegen/src/isa/x64/masm.rs:104-163](), [winch/codegen/src/isa/aarch64/masm.rs:140-167]()

### Key MacroAssembler Operations

| Operation Category | Methods | Purpose |
|-------------------|---------|---------|
| **Frame Management** | `frame_setup()`, `check_stack()` | Function prologue and stack overflow checks [winch/codegen/src/masm.rs:1091,1104]() |
| **Stack Operations** | `push()`, `reserve_stack()` | Manage runtime stack pointer [winch/codegen/src/masm.rs:1120,1134]() |
| **Memory Access** | `load()`, `store()` | Load/store values [winch/codegen/src/masm.rs:1172,1184]() |
| **Arithmetic** | `add()`, `sub()`, `mul()`, `div_rem()` | Integer and floating-point arithmetic [winch/codegen/src/masm.rs:1255,1272,1295,1315]() |
| **Comparisons** | `cmp_rr()`, `trapif()` | Integer and float comparisons [winch/codegen/src/masm.rs:1360,1381]() |
| **Control Flow** | `jmp()`, `call()` | Branches and calls [winch/codegen/src/masm.rs:1396,1434]() |
| **Register Management** | `with_scratch()`, `mov()` | Allocate scratch registers and move values [winch/codegen/src/masm.rs:1152,1164]() |

Sources: [winch/codegen/src/masm.rs:1091-1434]()

---

## Code Generation Context

The `CodeGenContext` manages compilation state during code generation. It coordinates three main components: the register allocator, the value stack, and the frame layout.

### Context Components

```mermaid
graph TB
    subgraph "winch_codegen::codegen::CodeGenContext&lt;'a, Emission&gt;"
        RegAlloc["winch_codegen::regalloc::RegAlloc"]
        Stack["winch_codegen::stack::Stack"]
        Frame["winch_codegen::frame::Frame&lt;Emission&gt;"]
        VMOffsets["&'a wasmtime_environ::VMOffsets&lt;u8&gt;"]
        Reachable["reachable: bool"]
    end
    
    subgraph "RegAlloc Responsibilities"
        GprTracking["GPR Availability"]
        FprTracking["FPR Availability"]
        Spilling["Spill-on-Demand"]
    end
    
    subgraph "Stack Responsibilities"
        ValueTracking["Track Values:<br/>- Registers<br/>- Constants<br/>- Locals"]
        TypeTracking["Type Information"]
        PopPush["Push/Pop Operations"]
    end
    
    subgraph "Frame Responsibilities"
        LocalSlots["Local Variable Slots"]
        StackSlots["Temporary Stack Slots"]
        ReturnArea["Return Value Area"]
        Layout["Stack Layout"]
    end
    
    RegAlloc --> GprTracking
    RegAlloc --> FprTracking
    RegAlloc --> Spilling
    
    Stack --> ValueTracking
    Stack --> TypeTracking
    Stack --> PopPush
    
    Frame --> LocalSlots
    Frame --> StackSlots
    Frame --> ReturnArea
    Frame --> Layout
```

Sources: [winch/codegen/src/codegen/context.rs:36-47](), [winch/codegen/src/stack.rs:1-118](), [winch/codegen/src/frame.rs:1-100]()

### Value Stack Representation

The value stack tracks WebAssembly values using the `Val` enum:

```mermaid
graph TB
    Val["winch_codegen::stack::Val"]
    
    Reg["Reg(TypedReg):<br/>Value in register"]
    I32["I32(i32):<br/>32-bit constant"]
    I64["I64(i64):<br/>64-bit constant"]
    F32["F32(Ieee32):<br/>Float constant"]
    F64["F64(Ieee64):<br/>Double constant"]
    V128["V128(V128):<br/>SIMD constant"]
    Local["Local(LocalSlot):<br/>Reference to local"]
    Memory["Memory(StackSlot):<br/>Value on stack"]
    
    Val --> Reg
    Val --> I32
    Val --> I64
    Val --> F32
    Val --> F64
    Val --> V128
    Val --> Local
    Val --> Memory
```

Sources: [winch/codegen/src/stack.rs:68-118]()

---

## Compilation Pipeline

Winch's compilation pipeline is streamlined to minimize passes over the WebAssembly bytecode. The entire process happens in a single forward traversal.

### Compilation Flow

```mermaid
graph TB
    Input["WebAssembly Function"]
    
    subgraph "Initialization Phase"
        CreateEngine["Create Engine with<br/>Winch Backend"]
        CreateSig["Create ABISig<br/>from function signature"]
        CreateFrame["Allocate Frame:<br/>- Local slots<br/>- Param slots<br/>- Return area"]
        InitMasm["Initialize MacroAssembler"]
        InitContext["Initialize CodeGenContext"]
    end
    
    subgraph "Prologue Phase"
        CodeGenPrologue["winch_codegen::codegen::CodeGen::new()<br/>(Prologue phase)"]
        EmitPrologue["emit_prologue():<br/>- Save FP/LR<br/>- Reserve stack<br/>- Check stack overflow<br/>- Spill register params"]
        TransitionEmission["Transition to Emission phase"]
    end
    
    subgraph "Emission Phase"
        CodeGenEmission["winch_codegen::codegen::CodeGen::emit()"]
        OperatorLoop["Iterate over operators"]
        ValidateVisit["Validate then Visit"]
        VisitOperator["visit_&lt;opcode&gt;():<br/>Emit machine code"]
        EmitEnd["emit_end():<br/>Epilogue"]
    end
    
    subgraph "Finalization"
        Finalize["masm.finalize()"]
        Output["MachBufferFinalized&lt;Final&gt;"]
    end
    
    Input --> CreateEngine
    CreateEngine --> CreateSig
    CreateSig --> CreateFrame
    CreateFrame --> InitMasm
    InitMasm --> InitContext
    
    InitContext --> CodeGenPrologue
    CodeGenPrologue --> EmitPrologue
    EmitPrologue --> TransitionEmission
    
    TransitionEmission --> CodeGenEmission
    CodeGenEmission --> OperatorLoop
    OperatorLoop --> ValidateVisit
    ValidateVisit --> VisitOperator
    VisitOperator --> OperatorLoop
    OperatorLoop --> EmitEnd
    
    EmitEnd --> Finalize
    Finalize --> Output
```

Sources: [winch/codegen/src/codegen/mod.rs:123-146](), [winch/codegen/src/codegen/mod.rs:149-206](), [winch/codegen/src/codegen/mod.rs:239-425]()

### Phase Transitions

Winch uses phantom types to enforce phase transitions at compile time:

| Phase | Type | Purpose |
|-------|------|---------|
| **Prologue** | `CodeGen<'a, M, Prologue>` | Setup frame, emit prologue code [winch/codegen/src/codegen/mod.rs:123-133]() |
| **Emission** | `CodeGen<'a, M, Emission>` | Main code generation, visit operators [winch/codegen/src/codegen/mod.rs:149-206]() |

The transition from `Prologue` to `Emission` happens via `emit_prologue()`, which consumes the `Prologue` phase instance and returns an `Emission` phase instance.

Sources: [winch/codegen/src/codegen/mod.rs:149-206]()

---

## Register Allocation Strategy

Winch uses a simple greedy register allocation strategy with spill-on-demand. This approach prioritizes compilation speed over optimal register usage.

### Register Allocator Architecture

```mermaid
graph TB
    subgraph "winch_codegen::regalloc::RegAlloc"
        GprBitset["GPR Bitset:<br/>Available GPRs"]
        FprBitset["FPR Bitset:<br/>Available FPRs"]
        
        RegForClass["reg_for_class()"]
        RegNamed["reg()"]
    end
    
    subgraph "Allocation Logic"
        CheckAvailable["Check if register<br/>class has availability"]
        AllocDirect["Allocate directly<br/>if available"]
        SpillCallback["Call spill callback<br/>if unavailable"]
        MarkUsed["Mark register as used"]
    end
    
    subgraph "Spilling"
        FindSpillable["Find register with<br/>value on stack"]
        SaveToStack["Save register to<br/>memory slot"]
        UpdateStack["Update stack entry<br/>to Memory variant"]
        ReturnReg["Return freed register"]
    end
    
    RegForClass --> CheckAvailable
    RegNamed --> CheckAvailable
    
    CheckAvailable --> AllocDirect
    CheckAvailable --> SpillCallback
    AllocDirect --> MarkUsed
    
    SpillCallback --> FindSpillable
    FindSpillable --> SaveToStack
    SaveToStack --> UpdateStack
    UpdateStack --> ReturnReg
    ReturnReg --> MarkUsed
```

Sources: [winch/codegen/src/regalloc.rs:1-100](), [winch/codegen/src/codegen/context.rs:140-180]()

### Allocation Strategy Details

Winch's register allocation follows these principles:

1. **No Register Pressure Analysis**: Winch doesn't analyze which values will be needed later.
2. **Immediate Spilling**: When no registers are available, immediately spill a register by calling the spill callback provided by `CodeGenContext`.
3. **No Live Range Analysis**: Values are not tracked across basic blocks in an optimized way; Winch is a single-pass baseline compiler.
4. **Caller-Save Convention**: All allocatable registers are generally treated as caller-saved in Winch's ABI to simplify allocation.

The spilling implementation is handled in `CodeGenContext::spill_impl` [winch/codegen/src/codegen/context.rs:662](). It scans the value stack to find a register to spill, moves its value to a stack slot, and updates the stack entry to a `Val::Memory` variant.

Sources: [winch/codegen/src/codegen/context.rs:143-180](), [winch/codegen/src/codegen/context.rs:662-724]()

---

## ISA-Specific Implementations

Winch provides architecture-specific implementations for x64 and AArch64. Each implementation consists of the `MacroAssembler`, the low-level `Assembler`, and register definitions.

### x64 Implementation Structure

```mermaid
graph TB
    subgraph "X64 Implementation"
        X64Masm["winch_codegen::isa::x64::masm::MacroAssembler"]
        X64Asm["winch_codegen::isa::x64::asm::Assembler"]
        X64Regs["winch_codegen::isa::x64::regs"]
        X64Abi["winch_codegen::isa::x64::abi::X64ABI"]
        X64Address["winch_codegen::isa::x64::address::Address"]
    end
    
    subgraph "MacroAssembler State"
        SpOffset["sp_offset: u32"]
        SpMax["sp_max: u32"]
        AsmBuf["asm: Assembler"]
        PtrSize["ptr_size: OperandSize"]
        ScratchScope["scratch_scope: RegAlloc"]
    end
    
    subgraph "Key Operations"
        FrameSetup["frame_setup():<br/>push rbp<br/>mov rbp, rsp"]
        CheckStack["check_stack():<br/>Compare sp with limit<br/>trapif overflow"]
        LoadStore["load()/store():<br/>Direct mov instructions"]
    end
    
    X64Masm --> X64Asm
    X64Masm --> X64Regs
    X64Masm --> X64Abi
    X64Masm --> X64Address
    
    X64Masm --> SpOffset
    X64Masm --> SpMax
    X64Masm --> AsmBuf
    X64Masm --> PtrSize
    X64Masm --> ScratchScope
    
    X64Masm --> FrameSetup
    X64Masm --> CheckStack
    X64Masm --> LoadStore
```

Sources: [winch/codegen/src/isa/x64/masm.rs:82-102](), [winch/codegen/src/isa/x64/masm.rs:109-149](), [winch/codegen/src/isa/x64/asm.rs:1-32]()

### AArch64 Shadow Stack Pointer

AArch64 implementation uses a "shadow stack pointer" optimization to avoid frequent stack pointer synchronization:

```mermaid
graph LR
    subgraph "Register Usage"
        SP["sp (Real Stack Pointer)"]
        ShadowSP["x28 (Shadow SP)"]
    end
    
    subgraph "Operations"
        Reserve["reserve_stack():<br/>Subtract from x28<br/>Sync sp = x28"]
        Free["free_stack():<br/>Add to x28<br/>Sync sp = x28"]
        LocalAccess["local_address():<br/>Use x28 for addressing"]
    end
    
    SP --> Reserve
    ShadowSP --> Reserve
    ShadowSP --> Free
    ShadowSP --> LocalAccess
    
    Reserve --> Sync["Synchronize sp<br/>for signal safety"]
    Free --> Sync
```

The shadow stack pointer tracks stack allocation independently, only synchronizing with the real stack pointer when necessary (e.g., during calls or stack checks). This reduces instruction count while maintaining safety for signal handlers.

Sources: [winch/codegen/src/isa/aarch64/masm.rs:44-66](), [winch/codegen/src/isa/aarch64/masm.rs:101-137](), [winch/codegen/src/isa/aarch64/masm.rs:145-167]()

### Architecture-Specific ABIs

| Feature | x64 | AArch64 |
|---------|-----|---------|
| **Calling Convention** | System V / Windows fastcall | AAPCS64 |
| **GPR Parameters** | 6 (SysV) / 4 (fastcall) | 8 |
| **FPR Parameters** | 8 (SysV) / 4 (fastcall) | 8 |
| **Stack Alignment** | 16 bytes | 16 bytes |
| **Frame Pointer** | `rbp` | `x29` |
| **Shadow Stack** | No | Yes (`x28`) |

Sources: [winch/codegen/src/isa/x64/abi.rs:12-126](), [winch/codegen/src/isa/aarch64/abi.rs:8-126](), [winch/codegen/src/isa/aarch64/masm.rs:106-108]()

---

## Direct Emission vs. Cranelift

The key difference between Winch and Cranelift lies in their compilation strategies:

| Aspect | Winch | Cranelift |
|--------|-------|-----------|
| **Passes** | Single-pass visitor [winch/codegen/src/visitor.rs:1]() | Multi-pass with IR [crates/environ/src/compile/mod.rs:31-36]() |
| **IR** | None (direct emission) | Cranelift IR (SSA) |
| **Register Allocation** | Greedy spill-on-demand [winch/codegen/src/regalloc.rs:1]() | regalloc2 (backtracking) |
| **Optimizations** | Minimal | Extensive (ISLE, e-graph) |
| **Compilation Speed** | Very fast | Slower but thorough |
| **Code Quality** | Lower performance | Highly optimized |

### Emission Example Comparison

For a WebAssembly `i32.add` operation:

**Winch approach:**
1. `visit_i32_add()` is called [winch/codegen/src/visitor.rs:590]().
2. Pops RHS and LHS from `CodeGenContext.stack`.
3. Calls `masm.add()` with operands.
4. Pushes the result register to `CodeGenContext.stack`.

**Cranelift approach:**
1. Translates `i32.add` to Cranelift IR: `v1 = iadd v2, v3` [crates/environ/src/compile/mod.rs:80-87]().
2. Performs legalization and optimization passes.
3. Instruction selection via ISLE rules.
4. Register allocation via regalloc2.
5. Final binary emission.

Sources: [winch/codegen/src/visitor.rs:590-611](), [crates/environ/src/compile/mod.rs:80-87]()

---

## Performance Characteristics

Winch's design choices directly impact its performance profile:

### Compilation Speed
Winch achieves fast compilation through:
1. **Single-pass compilation**: No IR construction or multiple optimization passes [winch/codegen/src/visitor.rs:1]().
2. **Simple register allocation**: O(n) greedy allocation vs. more complex algorithms [winch/codegen/src/regalloc.rs:1]().
3. **Direct instruction encoding**: Minimal abstractions between WebAssembly and machine code.

### Runtime Performance Trade-offs
The resulting code has several characteristics:
1. **More register spills**: Greedy allocation leads to suboptimal register usage.
2. **No cross-block optimization**: Each basic block is independent; no global optimization is performed.
3. **Larger code size**: More instructions due to frequent spills and lack of peephole optimization.

Sources: [winch/codegen/src/visitor.rs:1-28](), [winch/codegen/src/codegen/mod.rs:89-121]()

---

# Page: Pulley Bytecode Interpreter

# Pulley Bytecode Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/miri-provenance-test.sh](ci/miri-provenance-test.sh)
- [cranelift/codegen/meta/src/pulley.rs](cranelift/codegen/meta/src/pulley.rs)
- [cranelift/codegen/src/ir/builder.rs](cranelift/codegen/src/ir/builder.rs)
- [cranelift/codegen/src/isa/pulley_shared/abi.rs](cranelift/codegen/src/isa/pulley_shared/abi.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst.isle](cranelift/codegen/src/isa/pulley_shared/inst.isle)
- [cranelift/codegen/src/isa/pulley_shared/inst/args.rs](cranelift/codegen/src/isa/pulley_shared/inst/args.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs](cranelift/codegen/src/isa/pulley_shared/inst/emit.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst/mod.rs](cranelift/codegen/src/isa/pulley_shared/inst/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/lower.isle](cranelift/codegen/src/isa/pulley_shared/lower.isle)
- [cranelift/codegen/src/isa/pulley_shared/lower/isle.rs](cranelift/codegen/src/isa/pulley_shared/lower/isle.rs)
- [cranelift/entity/src/boxed_slice.rs](cranelift/entity/src/boxed_slice.rs)
- [cranelift/entity/src/lib.rs](cranelift/entity/src/lib.rs)
- [cranelift/entity/src/list.rs](cranelift/entity/src/list.rs)
- [cranelift/entity/src/map.rs](cranelift/entity/src/map.rs)
- [cranelift/entity/src/packed_option.rs](cranelift/entity/src/packed_option.rs)
- [cranelift/entity/src/primary.rs](cranelift/entity/src/primary.rs)
- [cranelift/entity/src/sparse.rs](cranelift/entity/src/sparse.rs)
- [cranelift/filetests/filetests/isa/pulley32/call.clif](cranelift/filetests/filetests/isa/pulley32/call.clif)
- [cranelift/filetests/filetests/isa/pulley64/call.clif](cranelift/filetests/filetests/isa/pulley64/call.clif)
- [crates/environ/src/collections/primary_map.rs](crates/environ/src/collections/primary_map.rs)
- [crates/environ/src/collections/secondary_map.rs](crates/environ/src/collections/secondary_map.rs)
- [crates/wasmtime/src/runtime/vm/interpreter.rs](crates/wasmtime/src/runtime/vm/interpreter.rs)
- [crates/wasmtime/src/runtime/vm/interpreter_disabled.rs](crates/wasmtime/src/runtime/vm/interpreter_disabled.rs)
- [pulley/Cargo.toml](pulley/Cargo.toml)
- [pulley/README.md](pulley/README.md)
- [pulley/fuzz/.gitignore](pulley/fuzz/.gitignore)
- [pulley/fuzz/src/roundtrip.rs](pulley/fuzz/src/roundtrip.rs)
- [pulley/src/decode.rs](pulley/src/decode.rs)
- [pulley/src/disas.rs](pulley/src/disas.rs)
- [pulley/src/encode.rs](pulley/src/encode.rs)
- [pulley/src/interp.rs](pulley/src/interp.rs)
- [pulley/src/lib.rs](pulley/src/lib.rs)
- [pulley/src/op.rs](pulley/src/op.rs)
- [pulley/src/regs.rs](pulley/src/regs.rs)
- [pulley/tests/all/disas.rs](pulley/tests/all/disas.rs)
- [pulley/tests/all/interp.rs](pulley/tests/all/interp.rs)
- [tests/all/pulley.rs](tests/all/pulley.rs)
- [tests/all/pulley_provenance_test.wat](tests/all/pulley_provenance_test.wat)
- [tests/all/pulley_provenance_test_component.wat](tests/all/pulley_provenance_test_component.wat)
- [tests/disas/pulley/epoch-simple.wat](tests/disas/pulley/epoch-simple.wat)

</details>



## Purpose and Scope

The Pulley bytecode interpreter is a portable, architecture-independent backend for Wasmtime. It consists of two primary components: a Cranelift backend that compiles WebAssembly into Pulley bytecode, and a runtime virtual machine (`Vm`) that interprets this bytecode. Pulley is designed for environments where Just-In-Time (JIT) compilation to native machine code is unavailable, unsupported, or undesirable due to security or binary size constraints.

Pulley supports both 32-bit and 64-bit pointer widths, parameterized by the target's endianness, making it highly portable across diverse hardware.

**Sources:** [pulley/src/lib.rs:1-37](), [crates/wasmtime/src/runtime/vm/interpreter.rs:15-51]()

## Architecture Overview

Pulley integrates into the Wasmtime compilation and execution pipeline as a standard `TargetIsa`.

### Compilation and Execution Flow

```mermaid
graph TB
    subgraph "Cranelift Compilation"
        CLIF["Cranelift IR"]
        ISLE["ISLE Lowering"]
        VCode["VCode (Pulley Inst)"]
        MachBuffer["MachBuffer (Bytecode)"]
    end
    
    subgraph "Wasmtime Runtime"
        Interpreter["Interpreter (Store Component)"]
        Vm["pulley_interpreter::Vm"]
        Stack["Virtual Stack"]
    end

    CLIF --> ISLE
    ISLE --> VCode
    VCode --> MachBuffer
    MachBuffer -->|"Stored in"| Interpreter
    Interpreter -->|"Initializes"| Vm
    Vm -->|"Executes"| Stack
```

**Sources:** [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-5](), [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:88-111](), [crates/wasmtime/src/runtime/vm/interpreter.rs:59-70]()

## Bytecode Format and Instruction Encoding

Pulley instructions are variable-length and designed for a balance between decode speed and code size.

### Register Set
Pulley defines three banks of 64 registers each:
- **XReg:** Integer registers (e.g., `x0`, `x1`).
- **FReg:** Floating-point registers (e.g., `f0`, `f1`).
- **VReg:** Vector/SIMD registers (e.g., `v0`, `v1`).

**Sources:** [pulley/src/regs.rs:1-50]()

### Instruction Guidelines
- **Prefixes:** `x`, `f`, or `v` indicate the register bank (e.g., `xadd32`). [pulley/src/lib.rs:45-47]()
- **Widths:** Suffixes indicate bit-width (e.g., `32`, `64`). [pulley/src/lib.rs:49-50]()
- **Signedness:** `_s` for signed, `_u` for unsigned operations. [pulley/src/lib.rs:52-53]()
- **Memory Ops:** Follow a specific naming convention: `[reg][op][width][endian]_[reg_width][sign]_[addr_mode]`. [pulley/src/lib.rs:62-81]()

**Sources:** [pulley/src/lib.rs:16-85]()

### Instruction Encoding
Pulley instructions are defined using the `for_each_op!` macro, which generates an enum of all supported operations. Each instruction variant specifies its operands, such as `PcRelOffset` for relative jumps or `XReg` for integer registers.

```rust
// Example from pulley/src/lib.rs
macro_rules! for_each_op {
    ( $macro:ident ) => {
        $macro! {
            /// No-operation.
            nop = Nop;

            /// Transfer control the address in the `lr` register.
            ret = Ret;

            /// Transfer control to the PC at the given offset and set the `lr`
            /// register to the PC just after this instruction.
            call = Call { offset: PcRelOffset };
            // ... other call variants ...
            call1 = Call1 { arg1: XReg, offset: PcRelOffset };
            // ...
            jump = Jump { offset: PcRelOffset };
            // ...
            br_if32 = BrIf { cond: XReg, offset: PcRelOffset };
            // ...
        }
    };
}
```
**Sources:** [pulley/src/lib.rs:86-145]()

## Interpreter Implementation

The core execution engine is the `Vm` struct, which manages the machine state and the instruction pointer.

### Machine State and VM
The `Vm` contains the `MachineState` (registers, special registers like `lr`, `fp`, `sp`) and the `executing_pc`.

```mermaid
classDiagram
    class Vm {
        +MachineState state
        +ExecutingPc executing_pc
        +call(func, args, rets)
        +call_start(args) *mut u8
        +call_run(pc) DoneReason<()>
        +call_end(old_ret, rets) Iterator<Item=Val>
    }
    class MachineState {
        +XRegs x
        +FRegs f
        +VRegs v
        +u8* lr
        +u8* sp
        +u8* fp
    }
    class Interpreter {
        +&mut MachineState state
        +UnsafeBytecodeStream pc
        +ExecutingPcRef executing_pc
        +run()
    }
    Vm *-- MachineState
    Interpreter o-- MachineState
```

**Sources:** [pulley/src/interp.rs:27-45](), [pulley/src/interp.rs:143-152]()

### Execution Loop
The interpreter supports two dispatch models:
1. **Match Loop:** A standard `match` statement inside a loop. [pulley/src/interp.rs:20-21]()
2. **Tail Call Loop:** Uses explicit tail calls (if supported by the compiler) for faster dispatch. [pulley/src/interp.rs:22-23]()

**Sources:** [pulley/src/interp.rs:20-23]()

## Integration with Cranelift

Pulley uses Cranelift's ISLE (Instruction Selection Linker Expression) to lower CLIF IR to Pulley instructions.

### Instruction Selection (ISLE)
ISLE rules map Cranelift IR nodes to `MInst` (Machine Instructions). For example, conditional branches are lowered by `lower_cond`. The `lower` function is the main entry point for lowering a CLIF `Inst` to Pulley instructions.

| CLIF Op | Pulley Condition | ISLE Rule |
|---------|------------------|-----------|
| `icmp eq i32` | `Cond.IfXeq32` | `(rule (lower_cond_icmp32 (IntCC.Equal) a b) (Cond.IfXeq32 a b))` [cranelift/codegen/src/isa/pulley_shared/lower.isle:29]() |
| `icmp slt i64` | `Cond.IfXslt64` | `(rule (lower_cond_icmp64 (IntCC.SignedLessThan) a b) (Cond.IfXslt64 a b))` [cranelift/codegen/src/isa/pulley_shared/lower.isle:65]() |
| `trap` | `pulley_trap` | `(rule (lower (trap code)) (side_effect (pulley_trap code)))` [cranelift/codegen/src/isa/pulley_shared/lower.isle:114-115]() |
| `get_stack_pointer` | `pulley_get_special` | `(rule (lower (get_stack_pointer _)) (pulley_get_special (sp_reg)))` [cranelift/codegen/src/isa/pulley_shared/lower.isle:127-128]()

**Sources:** [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-5](), [cranelift/codegen/src/isa/pulley_shared/lower.isle:28-34](), [cranelift/codegen/src/isa/pulley_shared/lower.isle:62-68](), [cranelift/codegen/src/isa/pulley_shared/lower.isle:114-115](), [cranelift/codegen/src/isa/pulley_shared/lower.isle:127-128]()

### ABI and Calling Convention
The Pulley ABI defines how arguments and return values are passed. The `PulleyMachineDeps::compute_arg_locs` function determines register and stack assignments for function parameters and return values.

- **Integer Args:** Passed in `x0` through `x14`. [cranelift/codegen/src/isa/pulley_shared/abi.rs:69-73]()
- **Floating Point Args:** Passed in `f0` through `f15`. [cranelift/codegen/src/isa/pulley_shared/abi.rs:70-74]()
- **Vector Args:** Passed in `v0` through `v15`. [cranelift/codegen/src/isa/pulley_shared/abi.rs:71-75]()
- **Stack:** Used when register banks are exhausted. [cranelift/codegen/src/isa/pulley_shared/abi.rs:110-146]()
- **Special Registers:** `x15` is reserved as a caller-saved register not used for arguments. `lr` holds the return address. [cranelift/codegen/src/isa/pulley_shared/abi.rs:63-67]()

**Sources:** [cranelift/codegen/src/isa/pulley_shared/abi.rs:52-164](), [pulley/src/interp.rs:105-133]()

## Runtime Execution Model

In Wasmtime, the `Interpreter` is stored within a `Store`. It uses a `StoreBox<VmState>` to allow safe recursive calls and re-acquisition of the VM state after host calls.

### Host-to-Interpreter Transitions
When calling into Pulley, the `Vm::call` method orchestrates the argument setup, execution, and result retrieval.
1. `call_start` sets up arguments in registers. [pulley/src/interp.rs:105-133]()
2. `call_run` enters the interpreter loop. [pulley/src/interp.rs:143-152]()
3. `call_end` extracts return values from registers. [pulley/src/interp.rs:164-195]()

**Sources:** [pulley/src/interp.rs:69-89](), [pulley/src/interp.rs:105-133](), [pulley/src/interp.rs:143-152](), [pulley/src/interp.rs:164-195]()

### Unwinding
Pulley implements a custom stack walker via the `Unwind` trait. The `UnwindPulley` struct provides the logic to identify the frame pointer (`fp`) and return address (stored at `fp + offset`) to traverse the virtual stack. The `next_older_sp_from_fp_offset` method calculates the offset to the next older stack pointer based on the target pointer width.

**Sources:** [crates/wasmtime/src/runtime/vm/interpreter.rs:102-128](), [crates/wasmtime/src/runtime/vm/interpreter.rs:168-200]()

## Use Cases for Non-JIT Environments

Pulley is the primary execution engine for:
- **Non-Executable Memory:** Platforms that prohibit `mmap` with `PROT_EXEC` (e.g., some mobile or hardened OSs).
- **New Architectures:** Bringing up Wasmtime on hardware where a Cranelift native backend does not yet exist.
- **Debugging/Fuzzing:** Using the interpreter as a reference oracle for differential fuzzing against native JIT backends. The `pulley_provenance_test` in the test suite specifically targets MIRI to ensure memory safety and pointer provenance correctness. [tests/all/pulley.rs:95-114]()

**Sources:** [pulley/README.md]() (referenced for context), [crates/wasmtime/src/runtime/vm/interpreter.rs:15-51](), [tests/all/pulley.rs:95-114]()

---

# Page: WebAssembly Translation

# WebAssembly Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/alias_region.rs](crates/cranelift/src/alias_region.rs)
- [crates/cranelift/src/bounds_checks.rs](crates/cranelift/src/bounds_checks.rs)
- [crates/cranelift/src/compiler.rs](crates/cranelift/src/compiler.rs)
- [crates/cranelift/src/debug.rs](crates/cranelift/src/debug.rs)
- [crates/cranelift/src/func_environ.rs](crates/cranelift/src/func_environ.rs)
- [crates/cranelift/src/func_environ/gc.rs](crates/cranelift/src/func_environ/gc.rs)
- [crates/cranelift/src/lib.rs](crates/cranelift/src/lib.rs)
- [crates/cranelift/src/obj.rs](crates/cranelift/src/obj.rs)
- [crates/cranelift/src/translate/code_translator.rs](crates/cranelift/src/translate/code_translator.rs)
- [crates/cranelift/src/translate/func_translator.rs](crates/cranelift/src/translate/func_translator.rs)
- [crates/environ/src/address_map.rs](crates/environ/src/address_map.rs)
- [crates/environ/src/builtin.rs](crates/environ/src/builtin.rs)
- [crates/environ/src/bytes.rs](crates/environ/src/bytes.rs)
- [crates/environ/src/compile/address_map.rs](crates/environ/src/compile/address_map.rs)
- [crates/environ/src/compile/stack_maps.rs](crates/environ/src/compile/stack_maps.rs)
- [crates/environ/src/compile/trap_encoding.rs](crates/environ/src/compile/trap_encoding.rs)
- [crates/environ/src/component/vmcomponent_offsets.rs](crates/environ/src/component/vmcomponent_offsets.rs)
- [crates/environ/src/lib.rs](crates/environ/src/lib.rs)
- [crates/environ/src/obj.rs](crates/environ/src/obj.rs)
- [crates/environ/src/stack_map.rs](crates/environ/src/stack_map.rs)
- [crates/environ/src/vmoffsets.rs](crates/environ/src/vmoffsets.rs)
- [crates/environ/src/vmtypes.rs](crates/environ/src/vmtypes.rs)
- [crates/wasmtime/src/runtime/vm/vmcontext.rs](crates/wasmtime/src/runtime/vm/vmcontext.rs)

</details>



## Purpose and Scope

This page documents the WebAssembly translation subsystem, which converts WebAssembly binary format into intermediate structures ready for compilation. This phase encompasses:

- **Parsing and Validation** - Decoding WebAssembly binary using the `wasmparser` crate.
- **Module Environment** - Recording module structure and metadata via `ModuleEnvironment` [crates/environ/src/compile/module_environ.rs:29-39]().
- **Type Building** - Collecting and canonicalizing type information via `ModuleTypesBuilder` [crates/environ/src/compile/module_environ.rs:34]().
- **Translation Output** - Producing `Module` and `ModuleTranslation` structures [crates/environ/src/compile/module_environ.rs:45-119]().
- **Function Body Preparation** - Extracting function bodies and associated validators for compiler backends [crates/environ/src/compile/module_environ.rs:157-162]().

The translation produces a `Module` struct containing metadata and `FunctionBodyData` containing function bodies ready for code generation. The actual compilation to machine code is handled by [Cranelift Compiler](#4.1), [Winch Baseline Compiler](#4.2), or the [Pulley Bytecode Interpreter](#4.3).

---

## Translation Pipeline Overview

The WebAssembly translation process transforms binary WebAssembly into intermediate representations suitable for compilation backends.

### Overall Translation Flow

```mermaid
graph TB
    Input["WebAssembly Binary"]
    Parser["wasmparser::Parser"]
    Validator["wasmparser::Validator"]
    
    Parser --> Payloads["Parser Payloads"]
    Payloads --> ModuleEnv["ModuleEnvironment"]
    
    ModuleEnv --> Translate["translate_module()"]
    Validator --> Translate
    
    Translate --> ModuleTranslation["ModuleTranslation"]
    
    ModuleTranslation --> Module["Module struct"]
    ModuleTranslation --> FuncBodies["function_body_inputs:<br/>PrimaryMap&lt;DefinedFuncIndex, FunctionBodyData&gt;"]
    ModuleTranslation --> DebugInfo["debuginfo:<br/>DebugInfoData"]
    
    Module --> Backend["Backend Compiler<br/>(Cranelift/Winch/Pulley)"]
    FuncBodies --> Backend
    
    style Module fill:none
    style ModuleTranslation fill:none
```

The translation process creates:
- `Module` - Module metadata (imports, exports, types, functions, tables, memories, globals) [crates/environ/src/module.rs:293]().
- `FunctionBodyData` - Raw WebAssembly function bodies with `FuncToValidate` structures [crates/environ/src/compile/module_environ.rs:157-162]().
- `ModuleTranslation` - The complete result of the translation phase [crates/environ/src/compile/module_environ.rs:45-119]().

**Sources**: [crates/environ/src/compile/module_environ.rs:29-162](), [crates/environ/src/module.rs:293-372]()

---

## Module Environment and Type Building

The `ModuleEnvironment` coordinates the translation process, recording metadata about the module structure while delegating type information to `ModuleTypesBuilder`.

### ModuleEnvironment Structure

```mermaid
graph TB
    ME["ModuleEnvironment"]
    
    ME --> Fields["Key Fields"]
    Fields --> Result["result: ModuleTranslation"]
    Fields --> Tunables["tunables: &Tunables"]
    Fields --> TypeBuilder["types: &mut ModuleTypesBuilder"]
    Fields --> Validator["validator: &mut Validator"]
    
    ME --> Components["ModuleTranslation Fields"]
    Components --> Module["module: Module"]
    Components --> FuncInputs["function_body_inputs:<br/>PrimaryMap&lt;DefinedFuncIndex, FunctionBodyData&gt;"]
    Components --> Data["data: Vec&lt;Cow&lt;[u8]&gt;&gt;"]
```

The `ModuleEnvironment` orchestrates translation by:
- Maintaining the `ModuleTranslation` result structure [crates/environ/src/compile/module_environ.rs:31]().
- Recording types via `ModuleTypesBuilder` [crates/environ/src/compile/module_environ.rs:34]().
- Collecting function bodies in `function_body_inputs` [crates/environ/src/compile/module_environ.rs:63]().
- Using `Tunables` for configuration decisions like memory alignment and debuginfo parsing [crates/environ/src/compile/module_environ.rs:38-39]().

**Sources**: [crates/environ/src/compile/module_environ.rs:29-119]()

---

## Translation Output

The translation process produces structures that capture the module's static structure and data initializers.

### Module Metadata

The `Module` struct contains all module metadata, such as indices for functions, tables, memories, and globals. It also tracks imports and exports [crates/environ/src/module.rs:293-372]().

### Memory and Table Initialization

Wasmtime supports two forms of memory initialization to optimize startup:

#### MemoryInitialization Enum

```mermaid
graph TB
    MemInit["MemoryInitialization"]
    
    MemInit --> Segmented["Segmented<br/>TryVec&lt;MemoryInitializer&gt;"]
    MemInit --> Static["Static<br/>TryPrimaryMap&lt;MemoryIndex, Option&lt;StaticMemoryInitializer&gt;&gt;"]
    
    Segmented --> SegStruct["MemoryInitializer"]
    SegStruct --> MemIdx["memory_index: MemoryIndex"]
    SegStruct --> Offset["offset: ConstExpr"]
    SegStruct --> DataRange["data: Range&lt;u32&gt;"]
    
    Static --> StaticStruct["StaticMemoryInitializer"]
    StaticStruct --> StaticOff["offset: u64"]
    StaticStruct --> StaticData["data: Range&lt;u32&gt;"]
```

| Variant | Condition | Characteristics |
|---------|-----------|----------------|
| `Segmented` | Default mode; data segments reference imported memory or global base [crates/environ/src/module.rs:40-51](). | Processed at runtime during instantiation [crates/environ/src/module.rs:123](). |
| `Static` | All segments reference defined memory with constant offsets [crates/environ/src/module.rs:53-72](). | Optimized for `memcpy` or `mmap` of data directly from the module image [crates/environ/src/module.rs:65-71](). |

**Sources**: [crates/environ/src/module.rs:10-141]()

---

## Cranelift Function Translation

When using the Cranelift backend, the `FuncTranslator` converts Wasm bytecode into Cranelift IR (CLIF).

### Translation Context

The `FuncEnvironment` provides the necessary module-level information (globals, memories, signatures) to the function-level translator [crates/cranelift/src/func_environ.rs:128-185]().

```mermaid
graph TB
    subgraph "Function Translation"
        FT["FuncTranslator"]
        FE["FuncEnvironment"]
        FB["cranelift_frontend::FunctionBuilder"]
        OP["wasmparser::Operator"]
    end

    FE -->|"Provides Offsets/Signatures"| FT
    OP -->|"Input to"| FT
    FT -->|"Calls"| FB
    FB -->|"Generates"| CLIF["Cranelift IR"]

    subgraph "Environment Resources"
        VMO["VMOffsets"]
        BT["BuiltinFunctions"]
        MD["Module Metadata"]
    end

    VMO --> FE
    BT --> FE
    MD --> FE
```

**Key Components in Cranelift Translation**:
- `FuncEnvironment`: Holds references to the `Module`, `Tunables`, and `VMOffsets`. it manages `BuiltinFunctions` like memory growth or GC helpers [crates/cranelift/src/func_environ.rs:128-185]().
- `BuiltinFunctions`: A cache for `ir::FuncRef` handles to internal Wasmtime runtime functions [crates/cranelift/src/func_environ.rs:46-51](). These functions are loaded into the Cranelift `Function` via `load_builtin` [crates/cranelift/src/func_environ.rs:73-96]().
- `translate_operator`: The core loop that matches `wasmparser::Operator` variants and emits corresponding CLIF instructions [crates/cranelift/src/translate/code_translator.rs:121-144]().

### VMContext Offsets

The `VMOffsets` struct [crates/environ/src/vmoffsets.rs:39-43]() provides calculated offsets for fields within the `VMContext` and `VMComponentContext` structures. These offsets are crucial for generating correct memory access instructions in Cranelift IR, allowing compiled Wasm code to directly access runtime state. The `define_vm_type_offsets!` macro [crates/environ/src/vmoffsets.rs:68-197]() is used to generate these offset calculations at compile time.

```mermaid
graph TD
    A[Wasmtime Runtime] --> B[VMContext]
    A --> C[VMComponentContext]
    B --> D[VMOffsets]
    C --> D
    D --> E[Field Offsets]
    E --> F[Cranelift IR Generation]
    F --> G[Memory Access Instructions]

    subgraph "VMContext Layout (Simplified)"
        VMContext_Magic["magic: u32"]
        VMContext_StoreCtx["vm_store_context: *const VMStoreContext"]
        VMContext_Builtins["builtin_functions: *mut VMBuiltinFunctionsArray"]
        VMContext_EpochPtr["epoch_ptr: *mut AtomicU64"]
        VMContext_Memories["memories: [*mut VMMemoryDefinition; ...]"]
        VMContext_Tables["tables: [VMTableDefinition; ...]"]
        VMContext_Globals["globals: [VMGlobalDefinition; ...]"]
    end

    subgraph "VMComponentContext Layout (Simplified)"
        VMComponentContext_Magic["magic: u32"]
        VMComponentContext_Builtins["builtins: &'static VMComponentBuiltins"]
        VMComponentContext_Lowerings["lowerings: [VMLowering; ...]"]
        VMComponentContext_Memories["memories: [*mut VMMemoryDefinition; ...]"]
    end

    VMContext_Magic -- "Offset 0" --> B
    VMContext_StoreCtx -- "Offset calculated by VMOffsets" --> B
    VMContext_Builtins -- "Offset calculated by VMOffsets" --> B
    VMContext_EpochPtr -- "Offset calculated by VMOffsets" --> B
    VMContext_Memories -- "Offset calculated by VMOffsets" --> B
    VMContext_Tables -- "Offset calculated by VMOffsets" --> B
    VMContext_Globals -- "Offset calculated by VMOffsets" --> B

    VMComponentContext_Magic -- "Offset 0" --> C
    VMComponentContext_Builtins -- "Offset calculated by VMComponentOffsets" --> C
    VMComponentContext_Lowerings -- "Offset calculated by VMComponentOffsets" --> C
    VMComponentContext_Memories -- "Offset calculated by VMComponentOffsets" --> C
```
The `VMOffsets` struct [crates/environ/src/vmoffsets.rs:39-43]() and `VMComponentOffsets` struct [crates/environ/src/component/vmcomponent_offsets.rs:31-74]() are responsible for calculating these offsets. The `define_vm_type_offsets!` macro [crates/environ/src/vmoffsets.rs:68-197]() and `fields!` macro [crates/environ/src/component/vmcomponent_offsets.rs:156-169]() are used to define the layout and compute offsets for various VM structures.

### SIMD and Bitcasts
Wasm uses a single 128-bit vector type (`v128`), but Cranelift IR distinguishes between lane configurations (e.g., `I8X16`, `F32X4`). The translator inserts `bitcast` instructions to ensure type consistency between instructions of different lane types [crates/cranelift/src/translate/code_translator.rs:26-42]().

**Sources**: [crates/cranelift/src/func_environ.rs:46-185](), [crates/cranelift/src/translate/code_translator.rs:1-144](), [crates/environ/src/vmoffsets.rs:39-197](), [crates/environ/src/component/vmcomponent_offsets.rs:31-169]()

---

## Validation and Error Handling

Validation ensures the WebAssembly module adheres to the specification and security constraints.

### Functional Validation
During translation, every operator is passed through a `FuncValidator`. This ensures:
- The stack height and types are correct for the operation [crates/cranelift/src/translate/code_translator.rs:122]().
- Indices for functions, globals, and memories are in-bounds [crates/cranelift/src/translate/code_translator.rs:96-99]().
- Control flow (blocks, loops, ifs) is properly nested [crates/cranelift/src/translate/code_translator.rs:7-12]().

### Trap Translation
The translator maps Wasm traps (e.g., `unreachable`, `division by zero`) to Cranelift `TrapCode` values. These are used by the runtime to generate appropriate `RuntimeRet` or signals [crates/cranelift/src/lib.rs:52-75]().

| Wasm Trap | Cranelift TrapCode |
|-----------|--------------------|
| `unreachable` | `TRAP_UNREACHABLE` [crates/cranelift/src/lib.rs:64-65]() |
| Null Reference | `TRAP_NULL_REFERENCE` [crates/cranelift/src/lib.rs:58-59]() |
| Indirect Call Null | `TRAP_INDIRECT_CALL_TO_NULL` [crates/cranelift/src/lib.rs:54-55]() |
| Array OOB | `TRAP_ARRAY_OUT_OF_BOUNDS` [crates/cranelift/src/lib.rs:62-63]() |
| Table OOB | `TRAP_TABLE_OUT_OF_BOUNDS` [crates/cranelift/src/lib.rs:70-71]() |
| GC Heap Corrupt | `TRAP_GC_HEAP_CORRUPT` [crates/cranelift/src/lib.rs:52-53]() |

**Sources**: [crates/cranelift/src/lib.rs:50-76](), [crates/cranelift/src/translate/code_translator.rs:121-144]()

---

## Summary Table: Translation Entities

| Entity | Role | Source |
|--------|------|--------|
| `ModuleEnvironment` | Orchestrates the parsing and recording of module metadata. | [crates/environ/src/compile/module_environ.rs:29]() |
| `ModuleTranslation` | Holds the complete result of a module's translation phase. | [crates/environ/src/compile/module_environ.rs:45]() |
| `FuncEnvironment` | Provides module-context to Cranelift during function translation. | [crates/cranelift/src/func_environ.rs:128]() |
| `FuncTranslator` | Translates Wasm bytecode into Cranelift IR. | [crates/cranelift/src/compiler.rs:56]() |
| `ModuleTypesBuilder` | Accumulates and canonicalizes Wasm types (functions, structs, arrays). | [crates/environ/src/compile/module_environ.rs:34]() |
| `VMOffsets` | Calculates and provides memory offsets for `VMContext` fields. | [crates/environ/src/vmoffsets.rs:39]() |
| `VMComponentOffsets` | Calculates and provides memory offsets for `VMComponentContext` fields. | [crates/environ/src/component/vmcomponent_offsets.rs:31]() |

**Sources**: [crates/environ/src/compile/module_environ.rs:29-45](), [crates/cranelift/src/func_environ.rs:128](), [crates/cranelift/src/compiler.rs:56](), [crates/environ/src/vmoffsets.rs:39](), [crates/environ/src/component/vmcomponent_offsets.rs:31]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo-audit.yml](.github/workflows/cargo-audit.yml)
- [.github/workflows/ci-cron-trigger.yml](.github/workflows/ci-cron-trigger.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/publish-to-cratesio.yml](.github/workflows/publish-to-cratesio.yml)
- [.github/workflows/release-process.yml](.github/workflows/release-process.yml)
- [ci/build-src-tarball.sh](ci/build-src-tarball.sh)
- [ci/build-tarballs.sh](ci/build-tarballs.sh)
- [ci/merge-artifacts.sh](ci/merge-artifacts.sh)
- [ci/trigger-release-branch-ci.rs](ci/trigger-release-branch-ci.rs)
- [ci/wasmtime.wxs](ci/wasmtime.wxs)
- [crates/fuzzing/Cargo.toml](crates/fuzzing/Cargo.toml)
- [crates/fuzzing/src/generators.rs](crates/fuzzing/src/generators.rs)
- [crates/fuzzing/src/lib.rs](crates/fuzzing/src/lib.rs)
- [crates/fuzzing/src/oracles.rs](crates/fuzzing/src/oracles.rs)
- [crates/fuzzing/src/oracles/dummy.rs](crates/fuzzing/src/oracles/dummy.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/spectest.rs](crates/wast/src/spectest.rs)
- [crates/wast/src/wast.rs](crates/wast/src/wast.rs)
- [docs/contributing-ci.md](docs/contributing-ci.md)
- [docs/contributing-release-process.md](docs/contributing-release-process.md)
- [docs/examples-profiling-perf.md](docs/examples-profiling-perf.md)
- [docs/examples-profiling-vtune.md](docs/examples-profiling-vtune.md)
- [docs/stability-tiers.md](docs/stability-tiers.md)
- [docs/stability-wasm-proposals.md](docs/stability-wasm-proposals.md)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/fuzz_targets/compile.rs](fuzz/fuzz_targets/compile.rs)
- [fuzz/fuzz_targets/instantiate-many.rs](fuzz/fuzz_targets/instantiate-many.rs)
- [fuzz/fuzz_targets/instantiate.rs](fuzz/fuzz_targets/instantiate.rs)
- [src/commands/compile.rs](src/commands/compile.rs)
- [src/commands/wast.rs](src/commands/wast.rs)
- [tests/wast.rs](tests/wast.rs)

</details>



Wasmtime employs a multi-layered testing and quality assurance strategy to ensure correctness, security, and reliability across all components. The testing infrastructure combines automated fuzzing, specification compliance validation, compiler correctness testing, continuous integration across platforms, and supply chain security auditing.

This page provides an overview of how these systems integrate to form comprehensive quality gates. Detailed documentation for each subsystem is available in the child pages:

- **[Fuzzing Infrastructure](#5.1)** — Detail the fuzzing system architecture, OSS-Fuzz integration, fuzzing targets, and coverage metrics
- **[Cranelift Testing](#5.2)** — Overview of Cranelift-specific testing infrastructure including filetests and the interpreter
- **[CI/CD Pipeline](#5.3)** — Detail GitHub Actions workflows, matrix testing strategy, platform coverage, and release automation
- **[Supply Chain Security](#5.4)** — Explain cargo-vet integration, dependency auditing, cargo-deny policies, and security practices

## Testing Infrastructure Layers

Wasmtime's testing infrastructure operates at multiple levels, from low-level compiler correctness to high-level runtime behavior:

| Testing Layer | Scope | Implementation | Purpose |
|--------------|-------|----------------|---------|
| **Unit Tests** | Individual functions/modules | `#[cfg(test)]` modules | Component isolation |
| **Spec Tests** | WebAssembly conformance | `wasmtime-wast` + `.wast` files | Standard compliance |
| **Integration Tests** | Multi-component workflows | `tests/` directories | End-to-end validation |
| **Fuzzing** | Random input exploration | OSS-Fuzz + `wasmtime-fuzzing` | Bug discovery |
| **Compiler Tests** | Cranelift correctness | Filetests + interpreter | Code generation validation |
| **CI/CD** | Cross-platform validation | GitHub Actions | Platform compatibility |
| **Supply Chain** | Dependency security | `cargo-vet` | Security auditing |

### Test Execution Architecture

```mermaid
graph TB
    subgraph "Input_Sources"
        OSS_Fuzz["OSS-Fuzz<br/>(24/7 fuzzing)"]
        SpecRepo["spec/ directory<br/>(.wast files)"]
        DevTests["tests/<br/>(integration)"]
        Filetests["*.clif files<br/>(Cranelift)"]
    end
    
    subgraph "Test_Execution"
        OSS_Fuzz --> FuzzHarness["fuzz/fuzz_targets/*"]
        SpecRepo --> WastRunner["tests/wast.rs"]
        DevTests --> CargoTest["cargo test"]
        Filetests --> ClifUtil["clif-util"]
        
        FuzzHarness --> Oracles["wasmtime_fuzzing::oracles"]
        WastRunner --> WastContext["wasmtime_wast::WastContext"]
    end
    
    subgraph "Validation"
        Oracles --> DiffEngines["Differential Testing<br/>(Wasmi, V8, Spec)"]
        WastContext --> SpecAssert["Spec Assertions<br/>(assert_return, etc)"]
        CargoTest --> TestAssert["Test Macros"]
        ClifUtil --> Interpreter["cranelift_interpreter"]
        
        DiffEngines --> Results["Result Comparison"]
        SpecAssert --> Results
        TestAssert --> Results
        Interpreter --> Results
    end
    
    subgraph "Quality_Gates"
        Results --> CI["GitHub Actions CI"]
        CI --> Matrix["Test Matrix<br/>(platforms × features)"]
        Matrix --> Approval["Merge Approval"]
    end
```

Sources: [crates/fuzzing/src/oracles.rs:1-39](), [crates/wast/src/wast.rs:17-38](), [fuzz/Cargo.toml:54-128]()

### Test Organization in Repository

```mermaid
graph LR
    subgraph "Top_Level"
        tests_dir["tests/"]
        fuzz_dir["fuzz/"]
    end
    
    subgraph "Crate_Level"
        fuzzing_crate["crates/fuzzing/"]
        wast_crate["crates/wast/"]
        test_util["crates/test-util/"]
    end
    
    subgraph "Test_Types"
        tests_dir --> IntegTests["Integration Tests"]
        fuzz_dir --> FuzzTargets["Fuzz Targets<br/>(differential.rs, etc)"]
        
        fuzzing_crate --> Oracles["Test Oracles<br/>(oracles.rs)"]
        fuzzing_crate --> Generators["Input Generators<br/>(generators.rs)"]
        
        wast_crate --> WastImpl["WAST Executor<br/>(wast.rs)"]
        test_util --> Helpers["Test Helpers"]
    end
```

Sources: [fuzz/Cargo.toml:1-128](), [crates/fuzzing/Cargo.toml:1-84](), [crates/wast/Cargo.toml:1-29](), [crates/fuzzing/src/lib.rs:1-14]()

## Test Oracles and Validation Strategies

Test oracles are functions that determine whether a test case reveals a bug by evaluating outputs against expected behavior or reference implementations. The primary oracle functions are defined in `crates/fuzzing/src/oracles.rs`.

### Oracle Types and Their Functions

| Oracle Function | Purpose | Key Validation |
|----------------|---------|----------------|
| `instantiate()` | Module loading and setup | No panics, valid instantiation [crates/fuzzing/src/oracles.rs:192-226]() |
| `differential()` | Multi-engine comparison | Identical execution results [fuzz/fuzz_targets/differential.rs:133-141]() |
| `log_wasm()` | Debugging support | Writes testcase.wasm/wat to disk [crates/fuzzing/src/oracles.rs:48-73]() |
| `check_stacks()` | Stack safety | Validates stack overflow handling [crates/fuzzing/src/oracles.rs:31-31]() |

### Resource Limiting During Testing

To prevent test timeouts and excessive resource consumption, the `StoreLimits` struct implements `ResourceLimiter` to bound memory and table allocations [crates/fuzzing/src/oracles.rs:153-172]():

*   **Memory Limits**: Up to 1GB of total memory allocation allowed (`MAX_MEMORY`) [crates/fuzzing/src/oracles.rs:91-91]().
*   **Copy Allowance**: Up to 4GB of bytes can be copied during memory growth operations (`MAX_MEMORY_MOVED`) [crates/fuzzing/src/oracles.rs:95-95]().
*   **OOM Tracking**: The `oom` flag tracks when allocation limits are hit to distinguish legitimate resource exhaustion from bugs [crates/fuzzing/src/oracles.rs:86-86]().
*   **Timeout Mechanisms**: Three strategies are supported: `None`, `Fuel`, and `Epoch` [crates/fuzzing/src/oracles.rs:182-192]() (corrected from [crates/fuzzing/src/oracles.rs:175-186]()).

Sources: [crates/fuzzing/src/oracles.rs:75-186]()

## Differential Testing with Multiple Engines

Differential testing executes the same WebAssembly module across multiple engine implementations and compares results. This approach is implemented in `fuzz/fuzz_targets/differential.rs` and the `oracles` modules.

### Supported Engines for Comparison

| Engine | Implementation | Implementation Class |
|--------|---------------|----------------------|
| **Wasmtime** | Native JIT/AOT | `WasmtimeInstance` [crates/fuzzing/src/oracles/diff_wasmtime.rs:1-42]() |
| **Wasmi** | Interpreter | `WasmiEngine` [crates/fuzzing/src/oracles/diff_wasmi.rs:8-41]() |
| **V8** | Google's Engine | `V8Engine` (Unix only) [crates/fuzzing/src/oracles/diff_v8.rs:1-42]() |
| **Spec** | OCaml Reference | `SpecInterpreter` [crates/fuzzing/src/oracles/diff_spec.rs:1-35]() |

### Differential Execution Workflow

The differential fuzzer coordinates the comparison process [fuzz/fuzz_targets/differential.rs:57-141]():
1.  **LHS Engine Selection**: Randomly selects a reference engine (e.g., `wasmi`, `spec`, `v8`).
2.  **Module Generation**: Generates a Wasm module using `wasm-smith` or `single-inst` strategies [fuzz/fuzz_targets/differential.rs:96-119]().
3.  **Instantiation**: Instantiates the module in both the LHS engine and Wasmtime (RHS).
4.  **Comparison**: Invokes exported functions and compares return values, memories, and globals [fuzz/fuzz_targets/differential.rs:144-172]().

Sources: [fuzz/fuzz_targets/differential.rs:1-172](), [crates/fuzzing/src/oracles/engine.rs:1-60]()

## Test Case Generators

Generators create structured test inputs from raw fuzzer data using the `Arbitrary` trait. The system includes generators for WebAssembly modules, runtime configurations, and API call sequences.

### Configuration Generation

The `Config` struct in `crates/fuzzing/src/generators/config.rs` guides Wasmtime engine configuration and module generation:

*   **Differential Config**: `set_differential_config()` constrains settings (e.g., canonicalizing NaNs, requiring max memory sizes) to ensure deterministic behavior across different engines [crates/fuzzing/src/generators/config.rs:34-104]().
*   **Wast Compliance**: `make_wast_test_compliant()` updates configurations to support specific Wasm proposals required by spec tests [crates/fuzzing/src/generators/config.rs:126-172]().
*   **Module Generation**: Wraps `wasm-smith` to generate valid `.wasm` binaries based on the `ModuleConfig` [crates/fuzzing/src/generators/config.rs:112-118]().

Sources: [crates/fuzzing/src/generators/config.rs:19-172](), [crates/fuzzing/src/generators.rs:1-40]()

## Spec Test Execution with wasmtime-wast

The `wasmtime-wast` crate implements the WebAssembly specification test runner, executing `.wast` format tests that validate conformance to the standard.

### WastContext Test Runner

The `WastContext` manages the execution state for a script [crates/wast/src/wast.rs:17-38]():
*   **`core_store`**: The primary `Store` used for core Wasm tests [crates/wast/src/wast.rs:30-30]().
*   **`core_linker`**: Handles imports and instance linking, allowing shadowing for spec compliance [crates/wast/src/wast.rs:118-120]() (corrected from [crates/wast/src/wast.rs:21-21]()).
*   **`instantiate_module`**: Handles the compilation and instantiation of modules defined within the script [crates/wast/src/wast.rs:206-211]() (corrected from [crates/wast/src/wast.rs:197-209]()).

Spec tests require specific host imports provided by the `spectest` module, including print functions, globals, and memories [crates/wast/src/spectest.rs:1-38]().

Sources: [crates/wast/src/wast.rs:101-215](), [crates/wast/src/spectest.rs:1-38]()

## Quality Assurance Processes

Wasmtime employs several quality assurance processes to maintain code quality and security:

### Tiered Support Model

Wasmtime categorizes targets and features into support tiers [docs/stability-tiers.md:1-15]():
*   **Tier 1**: Fully supported with continuous CI and fuzzing (e.g., `x86_64-unknown-linux-gnu`) [docs/stability-tiers.md:21-53]().
*   **Tier 2**: Supported but may lack continuous fuzzing or a clear owner [docs/stability-tiers.md:82-94]() (corrected from [docs/stability-tiers.md:74-90]()).
*   **Tier 3**: Community-maintained or lacking CI testing [docs/stability-tiers.md:106-115]() (corrected from [docs/stability-tiers.md:103-112]()).

### Proposal Stability

The project tracks the implementation status of Wasm proposals, requiring tests and fuzzing for a proposal to reach Tier 1 status [docs/stability-wasm-proposals.md:1-20](). Proposals like `bulk-memory` and `simd` are fully supported, while others like `gc` are in-progress [docs/stability-wasm-proposals.md:22-54]().

Sources: [docs/stability-tiers.md:1-112](), [docs/stability-wasm-proposals.md:1-118]()

---

# Page: Fuzzing Infrastructure

# Fuzzing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/fuzzing/Cargo.toml](crates/fuzzing/Cargo.toml)
- [crates/fuzzing/src/generators.rs](crates/fuzzing/src/generators.rs)
- [crates/fuzzing/src/generators/api.rs](crates/fuzzing/src/generators/api.rs)
- [crates/fuzzing/src/lib.rs](crates/fuzzing/src/lib.rs)
- [crates/fuzzing/src/oom.rs](crates/fuzzing/src/oom.rs)
- [crates/fuzzing/src/oracles.rs](crates/fuzzing/src/oracles.rs)
- [crates/fuzzing/src/oracles/api.rs](crates/fuzzing/src/oracles/api.rs)
- [crates/fuzzing/src/oracles/dummy.rs](crates/fuzzing/src/oracles/dummy.rs)
- [crates/fuzzing/tests/oom/component_component.rs](crates/fuzzing/tests/oom/component_component.rs)
- [crates/fuzzing/tests/oom/component_func.rs](crates/fuzzing/tests/oom/component_func.rs)
- [crates/fuzzing/tests/oom/component_instance.rs](crates/fuzzing/tests/oom/component_instance.rs)
- [crates/fuzzing/tests/oom/component_linker.rs](crates/fuzzing/tests/oom/component_linker.rs)
- [crates/fuzzing/tests/oom/component_resource.rs](crates/fuzzing/tests/oom/component_resource.rs)
- [crates/fuzzing/tests/oom/func.rs](crates/fuzzing/tests/oom/func.rs)
- [crates/fuzzing/tests/oom/fuzz.rs](crates/fuzzing/tests/oom/fuzz.rs)
- [crates/fuzzing/tests/oom/global.rs](crates/fuzzing/tests/oom/global.rs)
- [crates/fuzzing/tests/oom/instance.rs](crates/fuzzing/tests/oom/instance.rs)
- [crates/fuzzing/tests/oom/instance_pre.rs](crates/fuzzing/tests/oom/instance_pre.rs)
- [crates/fuzzing/tests/oom/linker.rs](crates/fuzzing/tests/oom/linker.rs)
- [crates/fuzzing/tests/oom/main.rs](crates/fuzzing/tests/oom/main.rs)
- [crates/fuzzing/tests/oom/memory.rs](crates/fuzzing/tests/oom/memory.rs)
- [crates/fuzzing/tests/oom/store.rs](crates/fuzzing/tests/oom/store.rs)
- [crates/fuzzing/tests/oom/table.rs](crates/fuzzing/tests/oom/table.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/spectest.rs](crates/wast/src/spectest.rs)
- [crates/wast/src/wast.rs](crates/wast/src/wast.rs)
- [crates/wizer/tests/all/tests.rs](crates/wizer/tests/all/tests.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/fuzz_targets/compile.rs](fuzz/fuzz_targets/compile.rs)
- [fuzz/fuzz_targets/instantiate-many.rs](fuzz/fuzz_targets/instantiate-many.rs)
- [fuzz/fuzz_targets/instantiate.rs](fuzz/fuzz_targets/instantiate.rs)
- [src/commands/compile.rs](src/commands/compile.rs)
- [src/commands/wast.rs](src/commands/wast.rs)
- [tests/wast.rs](tests/wast.rs)

</details>



## Purpose and Scope

The fuzzing infrastructure provides comprehensive automated testing for Wasmtime and Cranelift through random test case generation and property-based testing. This system generates WebAssembly modules with various characteristics, executes them across multiple engines, and uses oracles to detect bugs such as incorrect compilation, crashes, and behavioral differences between implementations.

For details on specific components, see:
- [Test Oracles and Generators](#5.1.1) — Details on `wasm-smith`, `cranelift-fuzzgen`, and resource limiting.
- [Differential Fuzzing](#5.1.2) — Documentation on cross-engine validation and the `DiffEngine` trait.

**Sources:** [crates/fuzzing/src/lib.rs:1-23](), [crates/fuzzing/Cargo.toml:1-87](), [fuzz/Cargo.toml:1-52]()

---

## System Architecture

The fuzzing system bridges raw fuzzer input from `libfuzzer-sys` to structured WebAssembly entities and execution environments.

### Code Entity Mapping: From Input to Execution

This diagram maps the natural language concept of "Fuzzing a Module" to the specific code entities in the `wasmtime-fuzzing` crate.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["Raw Bytes"]
        Generator["Module Generator"]
        Config["Fuzz Configuration"]
        Oracle["Verification Logic"]
    end

    subgraph "Code Entity Space"
        Unstructured["arbitrary::Unstructured<br/>(Raw Input Buffer)"]
        WasmSmith["wasm_smith::Module<br/>(Generated Wasm)"]
        FuzzConfig["generators::Config<br/>(crates/fuzzing/src/generators/config.rs)"]
        OracleFn["oracles::differential()<br/>(crates/fuzzing/src/oracles.rs)"]
        DiffInst["oracles::engine::DiffInstance<br/>(Engine Trait Object)"]
    end

    Input -.-> Unstructured
    Generator -.-> WasmSmith
    Config -.-> FuzzConfig
    Oracle -.-> OracleFn

    Unstructured --> FuzzConfig
    FuzzConfig --> WasmSmith
    WasmSmith --> OracleFn
    OracleFn --> DiffInst
```

**Sources:** [crates/fuzzing/src/generators/config.rs:19-24](), [crates/fuzzing/src/oracles.rs:1-38](), [crates/fuzzing/src/oracles/engine.rs:13-24]()

---

## Test Case Generation

### Configuration Hierarchy

Wasmtime uses a nested configuration structure to ensure that both the engine settings and the generated Wasm module are internally consistent and compatible with differential testing.

```mermaid
graph TD
    subgraph "generators::Config [crates/fuzzing/src/generators/config.rs]"
        WT_CFG["wasmtime: WasmtimeConfig"]
        MOD_CFG["module_config: ModuleConfig"]
    end

    subgraph "WasmtimeConfig Components"
        STRAT["strategy: InstanceAllocationStrategy"]
        MEM["memory_config: MemoryConfig"]
        CODEGEN["codegen: CodegenSettings"]
    end

    subgraph "ModuleConfig Components"
        SMITH["config: wasm_smith::Config"]
    end

    WT_CFG --> STRAT
    WT_CFG --> MEM
    WT_CFG --> CODEGEN
    MOD_CFG --> SMITH
```

The `Config::set_differential_config` function is critical for cross-engine testing; it forces `canonicalize_nans` to `true` and limits memory sizes to ensure behavior is identical across V8, Wasmi, and Wasmtime.

**Sources:** [crates/fuzzing/src/generators/config.rs:19-24](), [crates/fuzzing/src/generators/config.rs:34-104](), [crates/fuzzing/src/generators.rs:26-39]()

---

## Oracle System and Resource Management

Oracles are functions that determine if a test case has failed by panicking when invariants are violated.

### Resource Limiting
To prevent the fuzzer from timing out or consuming excessive memory on OSS-Fuzz, Wasmtime implements a custom `ResourceLimiter` called `StoreLimits`.

| Limit Type | Code Entity | Default Value |
|------------|-------------|---------------|
| Max Memory | `MAX_MEMORY` | 1 GB [crates/fuzzing/src/oracles.rs:96]() |
| Max Copy | `MAX_MEMORY_MOVED` | 4 GB [crates/fuzzing/src/oracles.rs:100]() |
| OOM State | `LimitsState::oom` | `AtomicBool` [crates/fuzzing/src/oracles.rs:90]() |

The `StoreLimits::alloc` method tracks cumulative allocations and prevents "memory thrashing" by estimating the cost of moving memory during growth.

**Sources:** [crates/fuzzing/src/oracles.rs:83-105](), [crates/fuzzing/src/oracles.rs:159-178]()

---

## Cranelift Fuzzing (`fuzzgen`)

Beyond Wasm-level fuzzing, the `cranelift-fuzzgen` crate generates random Cranelift IR to test the compiler backend directly, bypassing the Wasm frontend.

### Fuzzgen Pipeline

```mermaid
graph LR
    U["Unstructured Data"]
    FG["FuzzGen<br/>(cranelift/fuzzgen/src/lib.rs)"]
    F_GEN["FunctionGenerator<br/>(cranelift/fuzzgen/src/function_generator.rs)"]
    CLIF["Cranelift Function<br/>(IR)"]
    PASSES["run_func_passes()<br/>(NaN Canonicalization)"]

    U --> FG
    FG --> F_GEN
    F_GEN --> CLIF
    CLIF --> PASSES
```

The `FunctionGenerator` uses ISLE-like patterns to insert opcodes and handles complex control flow generation via `insert_opcode` and `insert_call`.

**Sources:** [cranelift/fuzzgen/src/lib.rs:40-57](), [cranelift/fuzzgen/src/function_generator.rs:30-72](), [cranelift/fuzzgen/src/lib.rs:102-148]()

---

## Integration and Targets

Wasmtime integrates with **OSS-Fuzz** and provides multiple specialized targets in the `fuzz/fuzz_targets/` directory.

### Key Fuzz Targets

| Target Name | Implementation File | Primary Oracle |
|-------------|---------------------|----------------|
| `compile` | `fuzz/fuzz_targets/compile.rs` | Deterministic compilation [fuzz/fuzz_targets/compile.rs:27-39]() |
| `differential` | `fuzz/fuzz_targets/differential.rs` | `oracles::differential` |
| `instantiate` | `fuzz/fuzz_targets/instantiate.rs` | `oracles::instantiate` |
| `cranelift-fuzzgen` | `fuzz/fuzz_targets/cranelift-fuzzgen.rs` | Interpreter vs. Backend |
| `component_api` | `fuzz/fuzz_targets/component_api.rs` | `oracles::component_api` |
| `api` | `crates/fuzzing/src/oracles/api.rs` | `oracles::api::make_api_calls` |

The `differential` target supports an environment-variable-based filter (`ALLOWED_ENGINES`) to toggle between `v8`, `wasmi`, `spec`, and `wasmtime` (including `winch` and `pulley` variants).

**Sources:** [fuzz/Cargo.toml:54-136](), [fuzz/fuzz_targets/differential.rs:25-50](), [fuzz/fuzz_targets/differential.rs:76-92](), [crates/fuzzing/src/oracles/api.rs:7-16]()

---

## Stability and Proposals

Fuzzing is a requirement for WebAssembly proposals to reach "Tier 1" stability in Wasmtime. The status of proposal fuzzing is tracked in the project documentation.

| Proposal | Fuzzing Status |
|----------|----------------|
| `simd` | ✅ Fully Supported |
| `component-model` | 🚧 Work-in-Progress |
| `gc` | 🚧 Work-in-Progress |
| `threads` | ❌ Not Supported Yet |

For details on the stability requirements, see the [Stability Tiers documentation](docs/stability-tiers.md).

**Sources:** [docs/stability-wasm-proposals.md:18-35](), [docs/stability-wasm-proposals.md:47-55]()

---

# Page: Test Oracles and Generators

# Test Oracles and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/compile_time_builtins.rs](benches/compile_time_builtins.rs)
- [crates/c-api/include/wasmtime/component.h](crates/c-api/include/wasmtime/component.h)
- [crates/c-api/include/wasmtime/component.hh](crates/c-api/include/wasmtime/component.hh)
- [crates/c-api/include/wasmtime/component/component.h](crates/c-api/include/wasmtime/component/component.h)
- [crates/c-api/include/wasmtime/component/func.h](crates/c-api/include/wasmtime/component/func.h)
- [crates/c-api/include/wasmtime/component/instance.h](crates/c-api/include/wasmtime/component/instance.h)
- [crates/c-api/include/wasmtime/component/linker.h](crates/c-api/include/wasmtime/component/linker.h)
- [crates/c-api/include/wasmtime/component/linker.hh](crates/c-api/include/wasmtime/component/linker.hh)
- [crates/c-api/include/wasmtime/component/val.h](crates/c-api/include/wasmtime/component/val.h)
- [crates/c-api/include/wasmtime/component/val.hh](crates/c-api/include/wasmtime/component/val.hh)
- [crates/c-api/src/component/component.rs](crates/c-api/src/component/component.rs)
- [crates/c-api/src/component/func.rs](crates/c-api/src/component/func.rs)
- [crates/c-api/src/component/linker.rs](crates/c-api/src/component/linker.rs)
- [crates/c-api/src/component/mod.rs](crates/c-api/src/component/mod.rs)
- [crates/c-api/src/component/types/val.rs](crates/c-api/src/component/types/val.rs)
- [crates/c-api/src/component/val.rs](crates/c-api/src/component/val.rs)
- [crates/c-api/src/vec.rs](crates/c-api/src/vec.rs)
- [crates/c-api/tests/component/call_func.cc](crates/c-api/tests/component/call_func.cc)
- [crates/c-api/tests/component/define_module.cc](crates/c-api/tests/component/define_module.cc)
- [crates/c-api/tests/component/instantiate.cc](crates/c-api/tests/component/instantiate.cc)
- [crates/c-api/tests/component/linker.cc](crates/c-api/tests/component/linker.cc)
- [crates/c-api/tests/component/lookup_func.cc](crates/c-api/tests/component/lookup_func.cc)
- [crates/c-api/tests/component/utils.h](crates/c-api/tests/component/utils.h)
- [crates/c-api/tests/component/values.cc](crates/c-api/tests/component/values.cc)
- [crates/c-api/tests/wasip2.cc](crates/c-api/tests/wasip2.cc)
- [crates/fuzzing/Cargo.toml](crates/fuzzing/Cargo.toml)
- [crates/fuzzing/src/generators.rs](crates/fuzzing/src/generators.rs)
- [crates/fuzzing/src/generators/gc_ops/limits.rs](crates/fuzzing/src/generators/gc_ops/limits.rs)
- [crates/fuzzing/src/generators/gc_ops/mod.rs](crates/fuzzing/src/generators/gc_ops/mod.rs)
- [crates/fuzzing/src/generators/gc_ops/mutator.rs](crates/fuzzing/src/generators/gc_ops/mutator.rs)
- [crates/fuzzing/src/generators/gc_ops/ops.rs](crates/fuzzing/src/generators/gc_ops/ops.rs)
- [crates/fuzzing/src/generators/gc_ops/tests.rs](crates/fuzzing/src/generators/gc_ops/tests.rs)
- [crates/fuzzing/src/generators/gc_ops/types.rs](crates/fuzzing/src/generators/gc_ops/types.rs)
- [crates/fuzzing/src/lib.rs](crates/fuzzing/src/lib.rs)
- [crates/fuzzing/src/oracles.rs](crates/fuzzing/src/oracles.rs)
- [crates/fuzzing/src/oracles/component_api.rs](crates/fuzzing/src/oracles/component_api.rs)
- [crates/fuzzing/src/oracles/dummy.rs](crates/fuzzing/src/oracles/dummy.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/spectest.rs](crates/wast/src/spectest.rs)
- [crates/wast/src/wast.rs](crates/wast/src/wast.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/fuzz_targets/compile.rs](fuzz/fuzz_targets/compile.rs)
- [fuzz/fuzz_targets/gc_ops.rs](fuzz/fuzz_targets/gc_ops.rs)
- [fuzz/fuzz_targets/instantiate-many.rs](fuzz/fuzz_targets/instantiate-many.rs)
- [fuzz/fuzz_targets/instantiate.rs](fuzz/fuzz_targets/instantiate.rs)
- [src/commands/compile.rs](src/commands/compile.rs)
- [src/commands/wast.rs](src/commands/wast.rs)
- [tests/wast.rs](tests/wast.rs)

</details>



## Purpose and Scope

This document describes the test oracles and generators used in Wasmtime's fuzzing infrastructure. Test oracles determine whether a given test case reveals a bug (e.g., by checking for crashes, incorrect behavior, or divergent execution). Generators produce structured test cases from raw fuzzer input using the `arbitrary` crate's `Arbitrary` trait. For information about how differential testing compares different engines, see [5.1.2 Differential Fuzzing](). For the overall fuzzing architecture and OSS-Fuzz integration, see [5.1 Fuzzing Infrastructure]().

## Architecture Overview

The fuzzing infrastructure separates test case generation from test execution through a two-layer architecture:

```mermaid
graph TB
    subgraph "Fuzzer Input"
        Raw["Raw Bytes<br/>(from libFuzzer)"]
    end
    
    subgraph "Generators Layer"
        Arb["Arbitrary Trait"]
        Config["Config Generator"]
        Module["ModuleConfig Generator"]
        Memory["MemoryConfig Generator"]
        GC["GcOps Generator"]
        Wasm["wasm-smith"]
    end
    
    subgraph "Test Case"
        ConfigObj["Config Object"]
        WasmBytes["Valid Wasm Bytes"]
        Commands["Command Sequences"]
    end
    
    subgraph "Oracles Layer"
        Compile["compile()"]
        Instantiate["instantiate()"]
        InstantiateMany["instantiate_many()"]
        Differential["diff_wasmtime"]
        DiffSpec["diff_spec"]
        DiffWasmi["diff_wasmi"]
    end
    
    subgraph "Verification"
        NoCrash["No Crash/Trap"]
        Deterministic["Deterministic Output"]
        Match["Engines Match"]
    end
    
    Raw --> Arb
    Arb --> Config
    Arb --> Module
    Arb --> Memory
    Arb --> GC
    Arb --> Wasm
    
    Config --> ConfigObj
    Module --> WasmBytes
    GC --> Commands
    
    ConfigObj --> Compile
    ConfigObj --> Instantiate
    WasmBytes --> Compile
    WasmBytes --> Instantiate
    WasmBytes --> InstantiateMany
    Commands --> InstantiateMany
    
    Compile --> Deterministic
    Instantiate --> NoCrash
    InstantiateMany --> NoCrash
    Differential --> Match
    DiffSpec --> Match
    DiffWasmi --> Match
```

**Sources:** [crates/fuzzing/src/oracles.rs:1-23](), [crates/fuzzing/src/generators.rs:1-39]()

## Test Oracles

### Oracle Categories

Wasmtime's fuzzing infrastructure provides several categories of oracles, each testing different aspects of the runtime:

| Oracle Type | Module | Purpose | Panics On |
|-------------|--------|---------|-----------|
| **Compilation** | `oracles::compile` | Validates compilation is deterministic | Non-deterministic compilation |
| **Instantiation** | `oracles::instantiate` | Validates module can be instantiated without crashes | Unexpected panics/segfaults |
| **Multi-Instance** | `oracles::instantiate_many` | Tests multiple instantiations and terminations | Instance management bugs |
| **Differential (Wasmtime)** | `oracles::diff_wasmtime` | Compares different Wasmtime configs | Divergent execution between configs |
| **Differential (Spec)** | `oracles::diff_spec` | Compares against spec interpreter | Spec non-compliance |
| **Differential (Wasmi)** | `oracles::diff_wasmi` | Compares against Wasmi interpreter | Execution divergence |
| **Component API** | `oracles::component_api` | Tests component model APIs | Component bugs |

**Sources:** [crates/fuzzing/src/oracles.rs:1-23]()

### Instantiation Oracles

```mermaid
graph LR
    subgraph "instantiate Oracle"
        Input["Wasm Bytes<br/>Config<br/>Timeout"]
        Compile["compile_module()"]
        TimeoutSetup["Setup Timeout"]
        Inst["instantiate_with_dummy()"]
        
        Input --> Compile
        Compile -->|Valid Module| TimeoutSetup
        Compile -->|Invalid| Return
        TimeoutSetup --> Inst
        Inst --> Return["Return"]
    end
    
    subgraph "Timeout Mechanisms"
        TimeoutEnum["Timeout Enum"]
        Fuel["Timeout::Fuel(u64)"]
        Epoch["Timeout::Epoch(Duration)"]
        None["Timeout::None"]
        
        TimeoutEnum --> Fuel
        TimeoutEnum --> Epoch
        TimeoutEnum --> None
    end
    
    TimeoutSetup --> TimeoutEnum
```

The `instantiate` oracle is the primary oracle for passive bug detection:

**Function:** `instantiate(wasm: &[u8], known_valid: KnownValid, config: &generators::Config, timeout: Timeout)` [crates/fuzzing/src/oracles.rs:198-203]()

**Timeout Variants:** [crates/fuzzing/src/oracles.rs:181-192]()
- `Timeout::None` - No timeout (requires external guarantee of termination)
- `Timeout::Fuel(u64)` - Fuel-based timeout limiting instruction execution
- `Timeout::Epoch(Duration)` - Epoch interruption using a helper thread bumping the epoch counter.

### Resource Limiting

Resource limits prevent fuzzing from consuming excessive resources and timing out:

```mermaid
graph TB
    subgraph "StoreLimits Structure"
        SL["StoreLimits"]
        Arc["Arc<LimitsState>"]
        SL --> Arc
    end
    
    subgraph "LimitsState"
        RM["remaining_memory: AtomicUsize"]
        RC["remaining_copy_allowance: AtomicUsize"]
        OOM["oom: AtomicBool"]
    end
    
    Arc --> RM
    Arc --> RC
    Arc --> OOM
    
    subgraph "ResourceLimiter Trait"
        MemGrow["memory_growing()"]
        TableGrow["table_growing()"]
    end
    
    SL -.implements.-> MemGrow
    SL -.implements.-> TableGrow
    
    subgraph "Limits"
        MaxMem["MAX_MEMORY = 1GB"]
        MaxMove["MAX_MEMORY_MOVED = 4GB"]
    end
    
    RM -.initialized to.-> MaxMem
    RC -.initialized to.-> MaxMove
```

**Resource Limit Constants:**
- `MAX_MEMORY = 1 << 30` (1 GiB) - Maximum total memory allocation [crates/fuzzing/src/oracles.rs:96-96]()
- `MAX_MEMORY_MOVED = 4 << 30` (4 GiB) - Maximum bytes allowed to be moved/copied during growths [crates/fuzzing/src/oracles.rs:100-100]()

**Allocation Strategy:**

The `alloc()` method implements a two-phase check: [crates/fuzzing/src/oracles.rs:112-151]()

1.  **Copy Allowance Check:** Assumes that on each allocation, all previous allocations are moved. This coarse approximation prevents test cases that time out just by moving bytes continuously. [crates/fuzzing/src/oracles.rs:115-125]()
2.  **Memory Limit Check:** Ensures total memory residence stays under `MAX_MEMORY`. [crates/fuzzing/src/oracles.rs:139-150]()

When either limit is exceeded, `oom` is set to `true` and the allocation is rejected. [crates/fuzzing/src/oracles.rs:132-147]()

**Sources:** [crates/fuzzing/src/oracles.rs:80-177]()

### Wasm Logging

The `log_wasm()` function aids debugging by persisting test cases to disk: [crates/fuzzing/src/oracles.rs:53-78]()

**Behavior:**
- Only logs when `log::Level::Debug` is enabled.
- Writes both `.wasm` (binary) and `.wat` (text) files.
- Uses an atomic counter `CNT` for unique filenames: `testcase{i}.wasm`. [crates/fuzzing/src/oracles.rs:50-50]()
- Removes the `.wat` file if `wasmprinter` fails to avoid confusion with preexisting files. [crates/fuzzing/src/oracles.rs:73-76]()

**Sources:** [crates/fuzzing/src/oracles.rs:49-78]()

## Test Case Generators

### Generator Organization

Generators take raw, unstructured input from a fuzzer and translate it into a structured test case (e.g., a valid Wasm binary or a Wasmtime configuration). [crates/fuzzing/src/generators.rs:1-9]()

```mermaid
graph TB
    subgraph "Configuration Generators"
        Config["Config<br/>generators/config.rs"]
        AsyncCfg["AsyncConfig<br/>generators/async_config.rs"]
        Pooling["PoolingAllocationConfig<br/>generators/pooling_config.rs"]
        Codegen["CodegenSettings<br/>generators/codegen_settings.rs"]
        Instance["InstanceAllocationStrategy<br/>generators/instance_allocation_strategy.rs"]
    end
    
    subgraph "Module Generators"
        ModuleCfg["ModuleConfig<br/>generators/module.rs"]
        Memory["MemoryConfig<br/>generators/memory.rs"]
        SingleInst["SingleInstModule<br/>generators/single_inst_module.rs"]
    end
    
    subgraph "Specialized Generators"
        GCOps["GcOps<br/>generators/gc_ops/ops.rs"]
        Values["DiffValue, DiffValueType<br/>generators/value.rs"]
        Stacks["Stacks<br/>generators/stacks.rs"]
        Wast["WastTest<br/>generators/wast_test.rs"]
        API["api module<br/>generators/api.rs"]
    end
    
    subgraph "External Tools"
        WasmSmith["wasm-smith<br/>(external crate)"]
    end
    
    Config --> ModuleCfg
    Config --> AsyncCfg
    Config --> Pooling
    Config --> Codegen
    Config --> Instance
    
    ModuleCfg --> Memory
    ModuleCfg --> WasmSmith
```

**Sources:** [crates/fuzzing/src/generators.rs:1-42](), [crates/fuzzing/src/generators/config.rs:12-24]()

### Key Generator Types

**Configuration Generators:**

| Generator | Purpose | Implementation Location |
|-----------|---------|-------------------------|
| `Config` | Guides module generation and Wasmtime settings | [crates/fuzzing/src/generators/config.rs:21-26]() |
| `WasmtimeConfig` | Configuration related specifically to `wasmtime::Config` | [crates/fuzzing/src/generators/config.rs:23-23]() |
| `CompilerStrategy` | Selection of the compilation backend | [crates/fuzzing/src/generators/config.rs:30-30]() |

**Differential Configuration:**
The `set_differential_config()` method on `Config` legalizes settings for cross-engine comparison. It ensures: [crates/fuzzing/src/generators/config.rs:36-106]()
- At least one function and type are generated. [crates/fuzzing/src/generators/config.rs:41-46]()
- Memory and table sizes are constrained to avoid engine-specific limits. [crates/fuzzing/src/generators/config.rs:51-63]()
- NaN canonicalization is enabled to paper over hardware/engine differences. [crates/fuzzing/src/generators/config.rs:73-73]()
- Relaxed SIMD is disabled as it is not expected to be identical across engines. [crates/fuzzing/src/generators/config.rs:103-103]()

**Sources:** [crates/fuzzing/src/generators/config.rs:1-122]()

### Wasm-Smith Integration

The `Config::generate()` method utilizes `wasm-smith` to create a valid Wasm module from the fuzzer's unstructured data. [crates/fuzzing/src/generators/config.rs:114-120]()

**Sources:** [crates/fuzzing/src/generators/config.rs:114-120](), [crates/fuzzing/Cargo.toml:34-34]()

### GcOps Generator

The `GcOps` generator [crates/fuzzing/src/generators/gc_ops/ops.rs:53-57]() is specifically designed to generate WebAssembly modules that extensively test the garbage collection (GC) features of Wasmtime. It creates modules with various GC-related operations, including struct and array manipulations, reference types, and interactions with host functions.

**Key Components:**
-   **`GcOpsLimits`**: Defines limits for the generated module, such as the number of parameters, locals, and types. [crates/fuzzing/src/generators/gc_ops/limits.rs:10-10]()
-   **`GcOp`**: Represents a single GC operation within the module, such as `struct.new`, `array.get`, `ref.cast`, etc. [crates/fuzzing/src/generators/gc_ops/ops.rs:53-57]()
-   **`Types`**: Manages the definition of composite types (structs and arrays) used within the generated module, including their fields and element types. [crates/fuzzing/src/generators/gc_ops/types.rs:10-10]()
-   **`to_wasm_binary()`**: Serializes the generated `GcOps` structure into a Wasm binary. This method also defines several host function imports (`gc`, `take_refs`, `make_refs`, `take_struct`, `take_eq`, `take_i31`, `take_array`) that the generated Wasm module will call. [crates/fuzzing/src/generators/gc_ops/ops.rs:61-160]()

**Example Host Function Imports:**
-   `gc`: A function that returns multiple `externref` values, exercising GC when return pointer space is allocated on the stack. [crates/fuzzing/src/generators/gc_ops/ops.rs:81-90]()
-   `take_i31`: Takes an `(ref null i31)` along with guest's `i31.get_s` and `i31.get_u` results for host verification. [crates/fuzzing/src/generators/gc_ops/ops.rs:149-152]()

**Type Encoding:**
The `GcOps` generator handles the complex encoding of GC types, including recursive groups and subtyping, into the Wasm `TypeSection`. It uses `TypeId` and `RecGroupId` to manage type references and ensures that all concrete reference targets are valid and get a Wasm index. [crates/fuzzing/src/generators/gc_ops/ops.rs:162-202]()

**Sources:** [crates/fuzzing/src/generators/gc_ops/ops.rs:1-800](), [crates/fuzzing/src/generators/gc_ops/types.rs:1-600]()

## Integration with Fuzzing Targets

Fuzzing targets (located in `fuzz/fuzz_targets/`) use these generators to construct the environment and then call oracles.

### Compile Fuzz Target

The `compile` fuzz target (`fuzz/fuzz_targets/compile.rs`) focuses on the determinism of the compilation process:

1.  **Create Engine:** Initializes a Wasmtime `Engine` with specific configurations, such as enabling `regalloc_checker` for Cranelift. [fuzz/fuzz_targets/compile.rs:11-16]()
2.  **Log Wasm:** Calls `wasmtime_fuzzing::oracles::log_wasm()` to save the input Wasm bytes for debugging. [fuzz/fuzz_targets/compile.rs:29-29]()
3.  **Compile and Serialize:** Compiles the input Wasm bytes into a `Module` and then serializes it. This process is repeated twice. [fuzz/fuzz_targets/compile.rs:21-24](), [fuzz/fuzz_targets/compile.rs:31-32]()
4.  **Assert Determinism:** Compares the two serialized outputs to ensure they are identical, panicking if they differ. [fuzz/fuzz_targets/compile.rs:36-38]()
5.  **Mutator:** Uses a custom mutator that alternates between libFuzzer's built-in mutators and `wasm-mutate` to generate diverse Wasm inputs. [fuzz/fuzz_targets/compile.rs:42-56]()

**Sources:** [fuzz/fuzz_targets/compile.rs:1-57]()

### Instantiate Fuzz Target

The `instantiate` fuzz target (`fuzz/fuzz_targets/instantiate.rs`) tests the instantiation of Wasm modules:

1.  **Generate Config:** An `arbitrary` `Config` is generated, which includes settings for the Wasmtime engine and module generation strategy. [fuzz/fuzz_targets/instantiate.rs:16-16]()
2.  **Generate Wasm:** Based on the `Config`, a Wasm module is generated using either `wasm-smith` or a `SingleInstModule` (for specific instruction testing). [fuzz/fuzz_targets/instantiate.rs:20-27]()
3.  **Instantiate Oracle:** The `wasmtime_fuzzing::oracles::instantiate()` function is called with the generated Wasm, config, and a `Timeout::Fuel` to prevent infinite loops. [fuzz/fuzz_targets/instantiate.rs:30-30]()

**Sources:** [fuzz/fuzz_targets/instantiate.rs:1-31]()

### Differential Fuzzing Target
The `differential` target (`fuzz/fuzz_targets/differential.rs`) illustrates the bridge between generation and execution:

1.  **Initialize:** Setup runtimes and allowed engine lists. [fuzz/fuzz_targets/differential.rs:32-50]()
2.  **Generate Config:** Create an `arbitrary` `Config`. [fuzz/fuzz_targets/differential.rs:67-67]()
3.  **Legalize:** Apply `set_differential_config()`. [fuzz/fuzz_targets/differential.rs:68-68]()
4.  **Generate Wasm:** Use `wasm-smith` or `single-inst` strategies. [fuzz/fuzz_targets/differential.rs:96-119]()
5.  **Instantiate:** Create instances in both Wasmtime and a comparison engine (e.g., `wasmi`, `v8`, or the spec interpreter). [fuzz/fuzz_targets/differential.rs:124-131]()
6.  **Invoke:** Call exported functions with `DiffValue` arguments and compare results. [fuzz/fuzz_targets/differential.rs:144-173]()

**Sources:** [fuzz/fuzz_targets/differential.rs:1-175]()

## Dummy Imports and Resource Limiting

To facilitate fuzzing of arbitrary modules that may require imports, the infrastructure provides `dummy` oracles and resource limiting traits.

-   **`dummy_linker`**: Creates a `Linker` with dummy functions, globals, tables, and memories for any imports a Wasm module might declare. This allows modules with imports to be instantiated without needing real host implementations. [crates/fuzzing/src/oracles/dummy.rs:6-20]()
    -   For example, `dummy_table_import()` demonstrates how a dummy table import is created with a default size and `externref` elements. [crates/fuzzing/src/oracles/dummy.rs:36-43]()
-   **`StoreLimits`**: Implements `ResourceLimiter` to track memory and table growth against fuzzer-defined bounds. [crates/fuzzing/src/oracles.rs:158-177]()
-   **`WastContext`**: Used in `wast_tests` fuzzing to manage stores, linkers, and execution of spec-test directives. [crates/wast/src/wast.rs:17-38]()

**Sources:** [crates/fuzzing/src/oracles.rs:80-177](), [crates/wast/src/wast.rs:17-38](), [crates/fuzzing/src/oracles/dummy.rs:1-75]()

---

# Page: Differential Fuzzing

# Differential Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/meta/src/shared/instructions.rs](cranelift/codegen/meta/src/shared/instructions.rs)
- [cranelift/codegen/src/data_value.rs](cranelift/codegen/src/data_value.rs)
- [cranelift/codegen/src/ir/immediates.rs](cranelift/codegen/src/ir/immediates.rs)
- [cranelift/codegen/src/isa/s390x/lower.rs](cranelift/codegen/src/isa/s390x/lower.rs)
- [cranelift/filetests/filetests/runtests/alias.clif](cranelift/filetests/filetests/runtests/alias.clif)
- [cranelift/fuzzgen/Cargo.toml](cranelift/fuzzgen/Cargo.toml)
- [cranelift/fuzzgen/src/config.rs](cranelift/fuzzgen/src/config.rs)
- [cranelift/fuzzgen/src/function_generator.rs](cranelift/fuzzgen/src/function_generator.rs)
- [cranelift/fuzzgen/src/lib.rs](cranelift/fuzzgen/src/lib.rs)
- [cranelift/fuzzgen/src/print.rs](cranelift/fuzzgen/src/print.rs)
- [cranelift/interpreter/src/environment.rs](cranelift/interpreter/src/environment.rs)
- [cranelift/interpreter/src/frame.rs](cranelift/interpreter/src/frame.rs)
- [cranelift/interpreter/src/interpreter.rs](cranelift/interpreter/src/interpreter.rs)
- [cranelift/interpreter/src/lib.rs](cranelift/interpreter/src/lib.rs)
- [cranelift/interpreter/src/state.rs](cranelift/interpreter/src/state.rs)
- [cranelift/interpreter/src/step.rs](cranelift/interpreter/src/step.rs)
- [cranelift/interpreter/src/value.rs](cranelift/interpreter/src/value.rs)
- [crates/fuzzing/src/generators/module.rs](crates/fuzzing/src/generators/module.rs)
- [crates/fuzzing/src/generators/single_inst_module.rs](crates/fuzzing/src/generators/single_inst_module.rs)
- [crates/fuzzing/src/generators/value.rs](crates/fuzzing/src/generators/value.rs)
- [crates/fuzzing/src/oracles/diff_spec.rs](crates/fuzzing/src/oracles/diff_spec.rs)
- [crates/fuzzing/src/oracles/diff_v8.rs](crates/fuzzing/src/oracles/diff_v8.rs)
- [crates/fuzzing/src/oracles/diff_wasmi.rs](crates/fuzzing/src/oracles/diff_wasmi.rs)
- [crates/fuzzing/src/oracles/diff_wasmtime.rs](crates/fuzzing/src/oracles/diff_wasmtime.rs)
- [crates/fuzzing/src/oracles/engine.rs](crates/fuzzing/src/oracles/engine.rs)
- [crates/test-util/src/wasmtime_wast.rs](crates/test-util/src/wasmtime_wast.rs)
- [fuzz/build.rs](fuzz/build.rs)
- [fuzz/fuzz_targets/component_api.rs](fuzz/fuzz_targets/component_api.rs)
- [fuzz/fuzz_targets/cranelift-fuzzgen.rs](fuzz/fuzz_targets/cranelift-fuzzgen.rs)
- [fuzz/fuzz_targets/cranelift-icache.rs](fuzz/fuzz_targets/cranelift-icache.rs)
- [fuzz/fuzz_targets/differential.rs](fuzz/fuzz_targets/differential.rs)
- [tests/misc_testsuite/component-model/memory64.wast](tests/misc_testsuite/component-model/memory64.wast)

</details>



## Purpose and Scope

This document describes Wasmtime's differential fuzzing infrastructure, which validates correctness by executing WebAssembly modules across multiple engines and configurations and comparing their outputs. When engines disagree on the result of executing valid WebAssembly, this indicates a potential bug in one of the implementations.

For information about other fuzzing approaches (oracle-based fuzzing, compile fuzzing, etc.), see [5.1.1](). For general fuzzing infrastructure and integration with OSS-Fuzz, see [5.1]().

## Architecture Overview

Differential fuzzing in Wasmtime operates by executing the same WebAssembly module across multiple "differential engines" and comparing their outputs. Any disagreement indicates a bug in at least one of the engines. To ensure consistency, the configuration is often "legalized" to paper over known non-deterministic differences like NaN bit patterns or memory growth limits.

```mermaid
graph TB
    Input["Fuzzer Input<br/>(Arbitrary bytes)"]
    
    Input --> WasmGen["wasm-smith / single-inst<br/>Generate valid Wasm"]
    
    WasmGen --> Module["WebAssembly Module"]
    
    Module --> Engine1["Engine 1<br/>(e.g., Cranelift)"]
    Module --> Engine2["Engine 2<br/>(e.g., Winch)"]
    Module --> Engine3["Engine 3<br/>(e.g., Wasmi)"]
    Module --> Engine4["Engine 4<br/>(e.g., Spec Interpreter)"]
    
    Engine1 --> Exec1["Execute & Get Results"]
    Engine2 --> Exec2["Execute & Get Results"]
    Engine3 --> Exec3["Execute & Get Results"]
    Engine4 --> Exec4["Execute & Get Results"]
    
    Exec1 --> Compare["Compare All Results"]
    Exec2 --> Compare
    Exec3 --> Compare
    Exec4 --> Compare
    
    Compare --> Match{Results<br/>Match?}
    
    Match -->|Yes| Pass["Test Pass"]
    Match -->|No| Fail["Bug Found!<br/>Report Divergence"]
```

**Differential Fuzzing Pipeline**

Sources: [fuzz/fuzz_targets/differential.rs:57-121](), [cranelift/fuzzgen/src/config.rs:34-104]()

## Core Abstractions

The differential fuzzing system is built around two core traits that abstract over different WebAssembly engines: `DiffEngine` and `DiffInstance`.

```mermaid
classDiagram
    class DiffEngine {
        <<trait>>
        +name() str
        +instantiate(wasm: &[u8]) Result
        +assert_error_match(lhs: &Error, rhs: &Trap)
        +is_non_deterministic_error(err: &Error) bool
    }
    
    class DiffInstance {
        <<trait>>
        +name() str
        +evaluate(name: &str, args: &[DiffValue], results: &[DiffValueType]) Result
        +get_global(name: &str, ty: DiffValueType) Option
        +get_memory(name: &str, shared: bool) Option
    }
    
    class WasmtimeInstance {
        +store: Store~StoreLimits~
        +instance: Instance
    }
    
    class WasmiInstance {
        +store: wasmi::Store
        +instance: wasmi::Instance
    }
    
    DiffEngine <|.. WasmtimeEngine
    DiffEngine <|.. WasmiEngine
    DiffInstance <|.. WasmtimeInstance
    DiffInstance <|.. WasmiInstance
```

**Engine Abstraction Hierarchy**

Sources: [crates/fuzzing/src/oracles/engine.rs:1-50](), [crates/fuzzing/src/oracles/diff_wasmtime.rs:43-70](), [crates/fuzzing/src/oracles/diff_wasmi.rs:67-92]()

## Differential Testing Strategies

### Cross-Engine Testing

Cross-engine differential testing compares Wasmtime against entirely different WebAssembly engines. This catches implementation bugs specific to Wasmtime's runtime or compiler.

| Engine | Implementation | Purpose |
|--------|---------------|---------|
| `WasmtimeEngine` | Native Wasmtime (Cranelift) | Reference implementation |
| `WasmiEngine` | Wasmi interpreter | Pure Rust interpreter comparison |
| `V8Engine` | V8 JavaScript engine | Production engine comparison |
| `SpecEngine` | OCaml spec interpreter | Reference spec validation |

The fuzzer instantiates the same WebAssembly module in multiple engines and executes identical operations:

```mermaid
sequenceDiagram
    participant Fuzzer
    participant Engine_LHS
    participant Engine_RHS (Wasmtime)
    
    Fuzzer->>Engine_LHS: instantiate(wasm)
    Fuzzer->>Engine_RHS (Wasmtime): instantiate(wasm)
    
    loop For each Exported Function
        Fuzzer->>Engine_LHS: evaluate(func, args)
        Engine_LHS-->>Fuzzer: result_lhs
        
        Fuzzer->>Engine_RHS (Wasmtime): evaluate(func, args)
        Engine_RHS (Wasmtime)-->>Fuzzer: result_rhs
        
        Fuzzer->>Fuzzer: compare(result_lhs, result_rhs)
    end
```

**Cross-Engine Execution Flow**

Sources: [fuzz/fuzz_targets/differential.rs:123-141](), [fuzz/fuzz_targets/differential.rs:144-180](), [crates/fuzzing/src/oracles/diff_wasmi.rs:1-41]()

### Cross-Configuration Testing

Cross-configuration differential testing compares different Wasmtime configurations against each other. This is particularly useful for finding optimizer bugs where different optimization levels or backends produce different results.

The `WasmtimeEngine` supports multiple configurations controlled by `CompilerStrategy`:

| Strategy | Backend | Optimization | Use Case |
|----------|---------|-------------|----------|
| `CraneliftNative` | Cranelift | Standard | Default compiler |
| `Winch` | Winch | Baseline | Fast baseline compiler |
| `CraneliftPulley` | Pulley | Interpreter | Portable interpreter |

The fuzzer can compare any combination of these configurations by creating two `WasmtimeEngine` instances with different settings.

Sources: [crates/fuzzing/src/oracles/diff_wasmtime.rs:44-50](), [cranelift/fuzzgen/src/config.rs:74-97]()

## Engine Implementations

### WasmtimeInstance

`WasmtimeInstance` wraps Wasmtime's native execution environment and implements the `DiffInstance` trait. It is located at [crates/fuzzing/src/oracles/diff_wasmtime.rs]().

Key components:
- `store: Store<StoreLimits>`: The Wasmtime store with resource limits [crates/fuzzing/src/oracles/diff_wasmtime.rs:77]().
- `instance: Instance`: The instantiated WebAssembly module [crates/fuzzing/src/oracles/diff_wasmtime.rs:78]().

The implementation handles:
- Export invocation via `get_func()` and `call()` [crates/fuzzing/src/oracles/diff_wasmtime.rs:165-171]().
- Global variable access via `get_global()` [crates/fuzzing/src/oracles/diff_wasmtime.rs:177-185]().
- Linear memory inspection via `get_memory()` [crates/fuzzing/src/oracles/diff_wasmtime.rs:187-201]().

### WasmiInstance

`WasmiInstance` wraps the Wasmi WebAssembly interpreter. Located at [crates/fuzzing/src/oracles/diff_wasmi.rs]().

Wasmi is a pure Rust interpreter that prioritizes correctness and simplicity. The implementation translates between Wasmtime and Wasmi types using `From` and `Into` traits for `DiffValue` [crates/fuzzing/src/oracles/diff_wasmi.rs:168-187]().

### SpecInstance

`SpecInstance` wraps the official WebAssembly specification interpreter. This is the reference implementation written in OCaml, interfaced through the `wasm-spec-interpreter` crate.

The spec interpreter is the authoritative source of WebAssembly semantics. The OCaml runtime must be initialized before use, typically via `engine::setup_engine_runtimes()` [fuzz/fuzz_targets/differential.rs:32-35]().

Sources: [crates/fuzzing/src/oracles/diff_spec.rs]()

## Value Comparison System

Differential fuzzing requires comparing values returned from different engines. The `DiffValue` enum provides a normalized representation:

| Type | Representation |
|------|----------------|
| `I32` | `i32` |
| `I64` | `i64` |
| `F32` | `u32` (raw bits) |
| `F64` | `u64` (raw bits) |
| `V128` | `u128` |
| `FuncRef` | `bool` (is_null) |
| `ExternRef` | `bool` (is_null) |

Floating-point values require special handling because NaN values can have different bit representations. Wasmtime differential fuzzing typically enables `canonicalize_nans` to paper over these differences [cranelift/fuzzgen/src/config.rs:71]().

Sources: [crates/fuzzing/src/generators/value.rs](), [cranelift/fuzzgen/src/config.rs:69-71](), [crates/fuzzing/src/oracles/diff_wasmi.rs:168-187]()

## Fuzzing Targets

### differential Target

The primary differential fuzzing target is located at [fuzz/fuzz_targets/differential.rs](). It performs the following:

1.  **Setup**: Initializes engine runtimes and environment-specified allowed engines/modules [fuzz/fuzz_targets/differential.rs:32-50]().
2.  **Generation**: Generates a `Config` and uses it to create a Wasm module via `wasm-smith` or a `SingleInstModule` [fuzz/fuzz_targets/differential.rs:67-119]().
3.  **Execution**: Instantiates the module in a chosen "LHS" engine and a Wasmtime "RHS" engine [fuzz/fuzz_targets/differential.rs:124-131]().
4.  **Comparison**: Invokes each exported function with random arguments and compares results [fuzz/fuzz_targets/differential.rs:144-180]().

### cranelift-fuzzgen Target

This target validates the Cranelift compiler by comparing its output against the Cranelift IR interpreter. It is located at [fuzz/fuzz_targets/cranelift-fuzzgen.rs]().

```mermaid
graph LR
    Fgen["FuzzGen<br/>(cranelift-fuzzgen)"] --> IR["Cranelift IR Function"]
    IR --> Interp["Cranelift Interpreter"]
    IR --> Native["Native Backend<br/>(Compiled via Cranelift)"]
    
    Interp --> R1["Result A"]
    Native --> R2["Result B"]
    
    R1 --> Cmp["Compare"]
    R2 --> Cmp
```

**Cranelift Fuzzgen Differential Flow**

Sources: [fuzz/fuzz_targets/cranelift-fuzzgen.rs:150-164](), [cranelift/fuzzgen/src/lib.rs:150-171]()

## Cranelift IR Fuzzing (`FuzzGen`)

The `FuzzGen` struct in `cranelift-fuzzgen` generates random Cranelift IR functions.

```mermaid
graph TD
    A[FuzzGen::generate_func] --> B{Generate Signature}
    B --> C{FunctionGenerator::generate}
    C --> D[FunctionBuilder: Insert Opcodes]
    D --> E[Run Passes: NaN Canonicalization]
    E --> F[Run Passes: Int Div/Rem Trap Avoidance]
    E --> G[Run Passes: Fcvt Trap Avoidance]
    F --> H[Return Modified Function]
    G --> H

    subgraph FunctionGenerator
        CraneliftArbitrary[Arbitrary Trait for Cranelift Types]
        FunctionGenerator[FunctionGenerator::new]
        FunctionGenerator --> CraneliftArbitrary
        FunctionGenerator --> FunctionBuilder[cranelift_frontend::FunctionBuilder]
        FunctionBuilder --> insert_opcode[insert_opcode]
        FunctionBuilder --> insert_call[insert_call]
        FunctionBuilder --> insert_cmp[insert_cmp]
        FunctionBuilder --> insert_const[insert_const]
        FunctionBuilder --> insert_bitcast[insert_bitcast]
    end
```

**Cranelift IR Function Generation Flow**

-   **Signature Generation**: Randomly chooses parameter and return types using `FuzzGen::generate_signature` [cranelift/fuzzgen/src/lib.rs:59-68]().
-   **Function Generation**: Uses `FunctionGenerator::new` to create a `FunctionGenerator` instance, which then populates the function using `FunctionBuilder` to insert various opcodes like `insert_opcode`, `insert_call`, `insert_cmp`, `insert_const`, and `insert_bitcast` [cranelift/fuzzgen/src/lib.rs:159-168](), [cranelift/fuzzgen/src/function_generator.rs:30-72](), [cranelift/fuzzgen/src/function_generator.rs:75-112](), [cranelift/fuzzgen/src/function_generator.rs:126-179](), [cranelift/fuzzgen/src/function_generator.rs:181-192](), [cranelift/fuzzgen/src/function_generator.rs:194-201]().
-   **Trap Avoidance**: Runs passes like `do_int_divz_pass` and `do_fcvt_trap_pass` to prevent spurious traps that would hinder differential comparison [cranelift/fuzzgen/src/lib.rs:139-147]().
-   **NaN Canonicalization**: Manually runs a NaN canonicalization pass on the IR via `ctx.canonicalize_nans` [cranelift/fuzzgen/src/lib.rs:136-137]().

The Cranelift interpreter, defined in `cranelift-interpreter`, executes these generated IR functions. The core logic resides in `interpreter::step` [cranelift/interpreter/src/step.rs:62-66](), which processes individual Cranelift instructions. It uses `DataValueExt` for value manipulation [cranelift/interpreter/src/value.rs:1-10](), and manages execution flow through `ControlFlow` [cranelift/interpreter/src/interpreter.rs:104-149]().

Sources: [cranelift/fuzzgen/src/lib.rs:52-57](), [cranelift/fuzzgen/src/function_generator.rs:159-168](), [cranelift/interpreter/src/step.rs:62-66](), [cranelift/interpreter/src/value.rs:1-10](), [cranelift/interpreter/src/interpreter.rs:104-149]()

## Timeout and Resource Management

Differential fuzzing uses fuel and store limits to ensure termination and prevent resource exhaustion.

-   **Fuel**: Generated modules often include `ensure_termination(default_fuel)` which adds a global fuel counter to the Wasm [crates/fuzzing/src/generators/module.rs:133-135](). The Cranelift interpreter also supports a `fuel` mechanism to limit instruction execution [cranelift/interpreter/src/interpreter.rs:36-40](), which is consumed by `Interpreter::consume_fuel` [cranelift/interpreter/src/interpreter.rs:154-165]().
-   **Memory Limits**: `Config::set_differential_config` restricts memory and table sizes to ensure consistency across engines (e.g., max 10 pages) [cranelift/fuzzgen/src/config.rs:49-51]().

Sources: [cranelift/fuzzgen/src/config.rs:34-104](), [crates/fuzzing/src/oracles/diff_wasmtime.rs:83-88](), [crates/fuzzing/src/generators/module.rs:133-135](), [cranelift/interpreter/src/interpreter.rs:36-40](), [cranelift/interpreter/src/interpreter.rs:154-165]()

---

# Page: Cranelift Testing

# Cranelift Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/meta/src/shared/instructions.rs](cranelift/codegen/meta/src/shared/instructions.rs)
- [cranelift/codegen/src/data_value.rs](cranelift/codegen/src/data_value.rs)
- [cranelift/codegen/src/ir/immediates.rs](cranelift/codegen/src/ir/immediates.rs)
- [cranelift/codegen/src/isa/s390x/lower.rs](cranelift/codegen/src/isa/s390x/lower.rs)
- [cranelift/filetests/filetests/runtests/alias.clif](cranelift/filetests/filetests/runtests/alias.clif)
- [cranelift/filetests/src/concurrent.rs](cranelift/filetests/src/concurrent.rs)
- [cranelift/filetests/src/function_runner.rs](cranelift/filetests/src/function_runner.rs)
- [cranelift/filetests/src/lib.rs](cranelift/filetests/src/lib.rs)
- [cranelift/filetests/src/runner.rs](cranelift/filetests/src/runner.rs)
- [cranelift/filetests/src/runone.rs](cranelift/filetests/src/runone.rs)
- [cranelift/filetests/src/subtest.rs](cranelift/filetests/src/subtest.rs)
- [cranelift/filetests/src/test_optimize.rs](cranelift/filetests/src/test_optimize.rs)
- [cranelift/filetests/src/test_run.rs](cranelift/filetests/src/test_run.rs)
- [cranelift/filetests/src/test_unwind.rs](cranelift/filetests/src/test_unwind.rs)
- [cranelift/fuzzgen/Cargo.toml](cranelift/fuzzgen/Cargo.toml)
- [cranelift/fuzzgen/src/config.rs](cranelift/fuzzgen/src/config.rs)
- [cranelift/fuzzgen/src/function_generator.rs](cranelift/fuzzgen/src/function_generator.rs)
- [cranelift/fuzzgen/src/lib.rs](cranelift/fuzzgen/src/lib.rs)
- [cranelift/fuzzgen/src/print.rs](cranelift/fuzzgen/src/print.rs)
- [cranelift/interpreter/src/environment.rs](cranelift/interpreter/src/environment.rs)
- [cranelift/interpreter/src/frame.rs](cranelift/interpreter/src/frame.rs)
- [cranelift/interpreter/src/interpreter.rs](cranelift/interpreter/src/interpreter.rs)
- [cranelift/interpreter/src/lib.rs](cranelift/interpreter/src/lib.rs)
- [cranelift/interpreter/src/state.rs](cranelift/interpreter/src/state.rs)
- [cranelift/interpreter/src/step.rs](cranelift/interpreter/src/step.rs)
- [cranelift/interpreter/src/value.rs](cranelift/interpreter/src/value.rs)
- [cranelift/reader/src/error.rs](cranelift/reader/src/error.rs)
- [cranelift/reader/src/isaspec.rs](cranelift/reader/src/isaspec.rs)
- [cranelift/reader/src/lib.rs](cranelift/reader/src/lib.rs)
- [cranelift/reader/src/run_command.rs](cranelift/reader/src/run_command.rs)
- [cranelift/src/cat.rs](cranelift/src/cat.rs)
- [cranelift/src/clif-util.rs](cranelift/src/clif-util.rs)
- [cranelift/src/interpret.rs](cranelift/src/interpret.rs)
- [cranelift/src/print_cfg.rs](cranelift/src/print_cfg.rs)
- [cranelift/src/run.rs](cranelift/src/run.rs)
- [cranelift/src/souper_harvest.rs](cranelift/src/souper_harvest.rs)
- [cranelift/src/utils.rs](cranelift/src/utils.rs)
- [fuzz/build.rs](fuzz/build.rs)
- [fuzz/fuzz_targets/component_api.rs](fuzz/fuzz_targets/component_api.rs)
- [fuzz/fuzz_targets/cranelift-fuzzgen.rs](fuzz/fuzz_targets/cranelift-fuzzgen.rs)
- [fuzz/fuzz_targets/cranelift-icache.rs](fuzz/fuzz_targets/cranelift-icache.rs)

</details>



Cranelift's testing infrastructure validates code generation correctness through two primary mechanisms: a declarative filetest system for compilation stages and a reference interpreter for instruction semantics. This page provides an overview of how these components work together.

**Child Pages:**
- [Filetests](#5.2.1) — Detailed coverage of the filetest system, test format, and organization.
- [Cranelift Interpreter](#5.2.2) — Deep dive into the reference interpreter, its role in testing, and execution semantics.

For general Wasmtime testing (fuzzing, CI/CD), see [Testing and Quality Assurance](#5). For Cranelift's compilation pipeline, see [Cranelift Compiler](#4.1).

## Testing Approach

Cranelift testing validates:
- IR optimization passes and transformations.
- Instruction lowering (IR → VCode) for each backend.
- Register allocation correctness via `regalloc2`.
- Code emission and binary generation via `MachBuffer`.
- ABI calling conventions and parameter assignment.

The system uses two complementary approaches:
1. **Filetests**: Declarative `.clif` files that specify expected behavior and transformations.
2. **Interpreter**: A reference implementation for validating instruction semantics without requiring native code generation.

These approaches work together: filetests define what to test, while the interpreter provides a golden reference for expected results during `test interpret` commands.

## Testing Architecture

**Title:** Cranelift Testing Component Relationships

```mermaid
graph TB
    subgraph "Test_Input"
        ClifFiles["*.clif files<br/>cranelift/filetests/filetests/"]
        TestDirectives["Test directives:<br/>test interpret<br/>test run<br/>target x86_64"]
    end
    
    subgraph "CLI_Tool"
        ClifUtil["clif-util<br/>cranelift/src/clif-util.rs"]
    end
    
    subgraph "cranelift_filetests_crate"
        FiletestRunner["TestRunner<br/>runner.rs"]
        SubTestTraits["SubTest implementations:<br/>TestRun, TestInterpret,<br/>TestCompile"]
        ClifParser["cranelift-reader"]
    end
    
    subgraph "cranelift_interpreter_crate"
        InterpreterType["Interpreter<br/>interpreter.rs"]
        StepFunction["step()<br/>step.rs"]
        InterpreterStateType["InterpreterState<br/>Frame, Stack, Registers"]
    end
    
    subgraph "cranelift_codegen_crate"
        ContextType["Context"]
        OptPasses["Optimization passes"]
        LowerISLE["LowerBackend::lower()"]
        RegAlloc2["regalloc2"]
        MachBuffer["MachBuffer"]
    end
    
    subgraph "cranelift_jit_crate"
        JitModule["JITModule<br/>Native execution"]
    end
    
    ClifFiles --> ClifParser
    TestDirectives --> FiletestRunner
    ClifParser --> FiletestRunner
    
    ClifUtil --> FiletestRunner
    
    FiletestRunner --> SubTestTraits
    SubTestTraits -->|"test interpret"| InterpreterType
    SubTestTraits -->|"test run"| ContextType
    SubTestTraits -->|"test run via JIT"| JitModule
    
    InterpreterType --> StepFunction
    StepFunction --> InterpreterStateType
    
    ContextType --> OptPasses
    OptPasses --> LowerISLE
    LowerISLE --> RegAlloc2
    RegAlloc2 --> MachBuffer
    
    JitModule --> MachBuffer
```

**Sources:** [cranelift/src/clif-util.rs:17-32](), [cranelift/filetests/src/lib.rs:87-104](), [cranelift/interpreter/src/interpreter.rs:26-30](), [cranelift/interpreter/src/step.rs:62](), [cranelift/filetests/src/runner.rs:13-25]()

## Component Overview

### Filetest System

The filetest system executes declarative tests written in `.clif` files. Each test specifies commands (like `test interpret` or `test run`) and assertions (like `; run: %func(args) == result`).

**Key Crates and Files:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `cranelift-filetests` | [cranelift/filetests/src/lib.rs:1]() | Test driver and command implementations (e.g., `test_run`, `test_interpret`). |
| `cranelift-reader` | [cranelift/reader/src/lib.rs:1]() | Parses CLIF textual format and test commands. |
| `TestFileCompiler` | [cranelift/filetests/src/function_runner.rs:79]() | Compiles CLIF IR into runnable code for `run` tests using a JIT. |
| `SubTest` trait | [cranelift/filetests/src/subtest.rs:14]() | Interface for implementing different test commands. |

**Example Test Directives:**
```clif
test interpret      ; Execute via IR interpreter
test run            ; Compile and execute natively via JIT
target x86_64       ; Specify target architecture
; run: %func(2, 3) == 5  ; Assertion verified by runner
```

For details, see [Filetests](#5.2.1).

**Sources:** [cranelift/filetests/src/lib.rs:87-104](), [cranelift/filetests/src/function_runner.rs:79-94](), [cranelift/filetests/src/test_run.rs:22-28]()

### Reference Interpreter

The `Interpreter` executes Cranelift IR instructions without compiling to native code, providing a reference implementation for validation.

**Key Types and Files:**

| Type | File | Purpose |
|------|------|---------|
| `Interpreter` | [cranelift/interpreter/src/interpreter.rs:26]() | Orchestrates function and block execution. |
| `step()` | [cranelift/interpreter/src/step.rs:62]() | Interprets a single Cranelift instruction. |
| `InterpreterState` | [cranelift/interpreter/src/interpreter.rs:198]() | Maintains the execution state (frames, stack, memory). |
| `Frame` | [cranelift/interpreter/src/frame.rs:13]() | Stores SSA values and metadata for a single function call. |
| `DataValue` | [cranelift/codegen/src/data_value.rs:14]() | Represents runtime values (integers, floats, vectors). |

**Execution Flow:**
The `Interpreter` drives execution by iterating through instructions in a `Block` [cranelift/interpreter/src/interpreter.rs:93-152](). For each instruction, it calls `step` [cranelift/interpreter/src/step.rs:62](), which returns a `ControlFlow` enum [cranelift/interpreter/src/step.rs:711]().

For details, see [Cranelift Interpreter](#5.2.2).

**Sources:** [cranelift/interpreter/src/interpreter.rs:26-30](), [cranelift/interpreter/src/step.rs:59-62](), [cranelift/interpreter/src/interpreter.rs:93-152](), [cranelift/codegen/src/data_value.rs:14-28]()

## How Filetests and Interpreter Work Together

Filetests use the interpreter as one of several execution backends to validate Cranelift IR:

**Title:** Test Execution Paths

```mermaid
graph LR
    subgraph "Test_File"
        ClifSource["function.clif<br/>function %add(i32, i32) -> i32"]
        Directive1["test interpret"]
        Directive2["test run"]
        Assertion["run: %add(2,3) == 5"]
    end
    
    subgraph "Interpretation_Path"
        ParsedFunc1["Function (IR)"]
        InterpreterExec["Interpreter::call()"]
        StepLoop["Loop: step(inst)"]
        InterpResult["DataValue result"]
    end
    
    subgraph "Compilation_Path"
        ParsedFunc2["Function (IR)"]
        TestCompiler["TestFileCompiler::compile()"]
        JitExec["JITModule execution"]
        NativeResult["Native result"]
    end
    
    subgraph "Validation"
        Compare["Compare results<br/>against assertion"]
    end
    
    ClifSource --> ParsedFunc1
    ClifSource --> ParsedFunc2
    Directive1 --> InterpreterExec
    Directive2 --> TestCompiler
    
    ParsedFunc1 --> InterpreterExec
    InterpreterExec --> StepLoop
    StepLoop --> InterpResult
    
    ParsedFunc2 --> TestCompiler
    TestCompiler --> JitExec
    JitExec --> NativeResult
    
    InterpResult --> Compare
    NativeResult --> Compare
    Assertion --> Compare
```

**Sources:** [cranelift/filetests/src/test_run.rs:176-195](), [cranelift/filetests/src/function_runner.rs:146-174](), [cranelift/interpreter/src/interpreter.rs:71-89]()

**Execution Modes:**

| Mode | Implementation | Use Case |
|------|---------------|----------|
| `test interpret` | `Interpreter::call` | Reference semantics validation of IR. |
| `test run` | `TestFileCompiler` + native JIT | End-to-end backend compilation testing. |
| Differential | Comparison of both | Detecting compiler bugs in lowering or regalloc. |

The interpreter serves as the "ground truth" — if native execution differs from interpreter results, it indicates a compiler bug in lowering, register allocation, or code emission.

**Sources:** [cranelift/filetests/src/test_run.rs:145-174](), [cranelift/interpreter/src/interpreter.rs:44-55]()

## Value Representation and Operations

The interpreter operates on `DataValue` types defined in [cranelift/codegen/src/data_value.rs:14-28](). These represent the actual bits of SSA values during execution.

**DataValue Variants:**
- **Integers**: `I8`, `I16`, `I32`, `I64`, `I128` [cranelift/codegen/src/data_value.rs:15-19]().
- **Floats**: `F16`, `F32`, `F64`, `F128` [cranelift/codegen/src/data_value.rs:20-23]().
- **Vectors**: `V128`, `V64`, `V32`, `V16` [cranelift/codegen/src/data_value.rs:24-27]().

**Operations (`DataValueExt` trait):**
The `DataValueExt` trait [cranelift/interpreter/src/value.rs:17]() provides the implementation for IR opcodes, including:
- **Arithmetic**: `add`, `sub`, `mul`, `udiv`, `sdiv` [cranelift/interpreter/src/value.rs:45-49]().
- **Bitwise**: `shl`, `ushr`, `sshr`, `and`, `or`, `xor` [cranelift/interpreter/src/value.rs:79-86]().
- **Overflow Checking**: `uadd_overflow`, `sadd_overflow`, etc. [cranelift/interpreter/src/value.rs:57-62]().

**Sources:** [cranelift/codegen/src/data_value.rs:14-28](), [cranelift/interpreter/src/value.rs:17-99]()

## Interpreter State Components

The interpreter's state is organized into layers to support recursive calls and memory access:

**Title:** Interpreter State Architecture

```mermaid
graph TB
    subgraph "State_Trait"
        StateInterface["State<'a> trait<br/>state.rs:23"]
        GetFunc["get_current_function()"]
        FrameMgmt["push_frame() / pop_frame()"]
        MemAccess["checked_load() / checked_store()"]
    end
    
    subgraph "InterpreterState_Struct"
        FunctionStoreField["functions: FunctionStore"]
        FrameStackField["frame_stack: Vec<Frame>"]
        StackMemField["stack: Vec<u8>"]
        PinnedRegField["pinned_reg: DataValue"]
    end
    
    subgraph "Frame_Struct"
        FuncRef["function: &'a Function"]
        RegistersField["registers: Vec<Option<DataValue>>"]
    end
    
    StateInterface --> GetFunc
    StateInterface --> FrameMgmt
    StateInterface --> MemAccess
    
    GetFunc --> FunctionStoreField
    FrameMgmt --> FrameStackField
    MemAccess --> StackMemField
    
    FrameStackField --> FuncRef
    FrameStackField --> RegistersField
```

**Sources:** [cranelift/interpreter/src/state.rs:23-87](), [cranelift/interpreter/src/interpreter.rs:198-226](), [cranelift/interpreter/src/frame.rs:13-31]()

**Key State Types:**

| Type | File | Purpose |
|------|------|---------|
| `State` trait | [cranelift/interpreter/src/state.rs:23]() | Abstract interface for memory and register access. |
| `InterpreterState` | [cranelift/interpreter/src/interpreter.rs:198]() | Concrete implementation with stack and frame management. |
| `Frame` | [cranelift/interpreter/src/frame.rs:13]() | Per-function call storage for SSA values. |
| `FunctionStore` | [cranelift/interpreter/src/environment.rs:8]() | Map of function names and indices to `Function` IR. |

**Sources:** [cranelift/interpreter/src/interpreter.rs:198-226](), [cranelift/interpreter/src/frame.rs:13-31](), [cranelift/interpreter/src/environment.rs:8-24]()

## `clif-util` Command-Line Tool

The `clif-util` binary [cranelift/src/clif-util.rs]() is the primary entry point for manual testing and debugging of Cranelift IR.

**Available Commands:**
- `test`: Runs filetests in parallel [cranelift/src/clif-util.rs:95-104]().
- `run`: Compiles and runs a CLIF function using the JIT [cranelift/src/clif-util.rs:81]().
- `interpret`: Runs a CLIF function using the IR interpreter [cranelift/src/clif-util.rs:82]().
- `compile`: Compiles CLIF IR to machine code and prints the result [cranelift/src/clif-util.rs:84]().
- `pass`: Runs specific optimization passes on an input file [cranelift/src/clif-util.rs:105-113]().

**Sources:** [cranelift/src/clif-util.rs:17-32](), [cranelift/src/clif-util.rs:79-114]()

## Integration with Backend Testing

Each architecture backend (e.g., s390x, x64) implements the `LowerBackend` trait [cranelift/codegen/src/isa/s390x/lower.rs:13](), which is validated by `test compile` and `test run`.

**Lowering Validation:**
The `lower` method [cranelift/codegen/src/isa/s390x/lower.rs:16]() typically delegates to ISLE-generated code [cranelift/codegen/src/isa/s390x/lower.rs:17](). Filetests ensure that:
1. IR opcodes are correctly matched by ISLE rules.
2. The generated `VCode` instructions are valid for the target ISA.
3. Branch targets and block parameters are correctly handled via `lower_branch` [cranelift/codegen/src/isa/s390x/lower.rs:20-27]().

**Sources:** [cranelift/codegen/src/isa/s390x/lower.rs:13-28]()

---

# Page: Filetests

# Filetests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/opts/arithmetic.isle](cranelift/codegen/src/opts/arithmetic.isle)
- [cranelift/codegen/src/opts/bitops.isle](cranelift/codegen/src/opts/bitops.isle)
- [cranelift/codegen/src/opts/cprop.isle](cranelift/codegen/src/opts/cprop.isle)
- [cranelift/codegen/src/opts/extends.isle](cranelift/codegen/src/opts/extends.isle)
- [cranelift/codegen/src/opts/shifts.isle](cranelift/codegen/src/opts/shifts.isle)
- [cranelift/filetests/filetests/egraph/arithmetic-precise.clif](cranelift/filetests/filetests/egraph/arithmetic-precise.clif)
- [cranelift/filetests/filetests/egraph/arithmetic.clif](cranelift/filetests/filetests/egraph/arithmetic.clif)
- [cranelift/filetests/filetests/egraph/bitops.clif](cranelift/filetests/filetests/egraph/bitops.clif)
- [cranelift/filetests/filetests/egraph/cprop-splat.clif](cranelift/filetests/filetests/egraph/cprop-splat.clif)
- [cranelift/filetests/filetests/egraph/cprop.clif](cranelift/filetests/filetests/egraph/cprop.clif)
- [cranelift/filetests/filetests/egraph/extends.clif](cranelift/filetests/filetests/egraph/extends.clif)
- [cranelift/filetests/filetests/egraph/fold-bitops.clif](cranelift/filetests/filetests/egraph/fold-bitops.clif)
- [cranelift/filetests/filetests/egraph/shifts.clif](cranelift/filetests/filetests/egraph/shifts.clif)
- [cranelift/filetests/filetests/egraph/skeleton.clif](cranelift/filetests/filetests/egraph/skeleton.clif)
- [cranelift/filetests/filetests/isa/aarch64/extr.clif](cranelift/filetests/filetests/isa/aarch64/extr.clif)
- [cranelift/filetests/filetests/runtests/arithmetic.clif](cranelift/filetests/filetests/runtests/arithmetic.clif)
- [cranelift/filetests/filetests/runtests/bitops.clif](cranelift/filetests/filetests/runtests/bitops.clif)
- [cranelift/filetests/filetests/runtests/fold-bitops.clif](cranelift/filetests/filetests/runtests/fold-bitops.clif)
- [cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif](cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif)
- [cranelift/filetests/src/concurrent.rs](cranelift/filetests/src/concurrent.rs)
- [cranelift/filetests/src/function_runner.rs](cranelift/filetests/src/function_runner.rs)
- [cranelift/filetests/src/lib.rs](cranelift/filetests/src/lib.rs)
- [cranelift/filetests/src/runner.rs](cranelift/filetests/src/runner.rs)
- [cranelift/filetests/src/runone.rs](cranelift/filetests/src/runone.rs)
- [cranelift/filetests/src/subtest.rs](cranelift/filetests/src/subtest.rs)
- [cranelift/filetests/src/test_optimize.rs](cranelift/filetests/src/test_optimize.rs)
- [cranelift/filetests/src/test_run.rs](cranelift/filetests/src/test_run.rs)
- [cranelift/filetests/src/test_unwind.rs](cranelift/filetests/src/test_unwind.rs)
- [cranelift/reader/src/error.rs](cranelift/reader/src/error.rs)
- [cranelift/reader/src/isaspec.rs](cranelift/reader/src/isaspec.rs)
- [cranelift/reader/src/lib.rs](cranelift/reader/src/lib.rs)
- [cranelift/reader/src/run_command.rs](cranelift/reader/src/run_command.rs)
- [cranelift/src/cat.rs](cranelift/src/cat.rs)
- [cranelift/src/clif-util.rs](cranelift/src/clif-util.rs)
- [cranelift/src/interpret.rs](cranelift/src/interpret.rs)
- [cranelift/src/print_cfg.rs](cranelift/src/print_cfg.rs)
- [cranelift/src/run.rs](cranelift/src/run.rs)
- [cranelift/src/souper_harvest.rs](cranelift/src/souper_harvest.rs)
- [cranelift/src/utils.rs](cranelift/src/utils.rs)
- [tests/disas/aarch64-extr.wat](tests/disas/aarch64-extr.wat)
- [tests/disas/x64-optimize-vector-types.wat](tests/disas/x64-optimize-vector-types.wat)
- [tests/misc_testsuite/aarch64-extr.wast](tests/misc_testsuite/aarch64-extr.wast)

</details>



## Purpose and Scope

Filetests are Cranelift's primary testing framework, providing a declarative way to test the compiler's intermediate representation (IR), optimizations, instruction lowering, and code generation. This document describes the filetest system architecture, test file format, test commands, and execution model.

For information about fuzzing Cranelift's end-to-end compilation, see [Fuzzing Infrastructure](#5.1). For details about the Cranelift interpreter used in test validation, see [Cranelift Interpreter](#5.2.2). For general Cranelift architecture, see [Cranelift Compiler](#4.1).

---

## Filetest System Architecture

The `cranelift-filetests` crate implements a test driver that parses test files written in a custom format, executes test commands against the Cranelift compiler, and validates the output using filecheck-style pattern matching.

### Architecture Overview

```mermaid
graph TB
    subgraph "Test Input Space"
        TestFile["Test File (.clif)"]
        TestFile --> FunctionDef["ir::Function definitions"]
        TestFile --> Directives["TestCommand directives"]
        TestFile --> Checks["FileCheck patterns"]
    end
    
    subgraph "Code Entity Space (cranelift-filetests)"
        TestRunner["runner::TestRunner"]
        SubTest["subtest::SubTest trait"]
        TestFileCompiler["function_runner::TestFileCompiler"]
        FileUpdate["runone::FileUpdate"]
        
        TestRunner --> SubTest
        SubTest --> TestFileCompiler
    end
    
    subgraph "Execution Flow"
        Parser["reader::parse_test"]
        NewSubTest["filetests::new_subtest"]
        RunTarget["SubTest::run_target"]
        
        Parser --> NewSubTest
        NewSubTest --> RunTarget
    end
    
    subgraph "Validation & Output"
        FileCheck["run_filecheck"]
        JITMod["cranelift_module::Module"]
        Interp["cranelift_interpreter"]
    end
    
    RunTarget --> JITMod
    RunTarget --> Interp
    RunTarget --> FileCheck
```

**Sources:** [cranelift/filetests/src/lib.rs:1-113](), [cranelift/filetests/src/runner.rs:1-50](), [cranelift/filetests/src/subtest.rs:1-60]()

---

## Test File Format

Filetest files use the `.clif` extension and contain Cranelift IR function definitions along with test directives and validation patterns.

### Basic Structure

```clif
test compile
target x86_64

function %example(i32) -> i32 {
block0(v0: i32):
    v1 = iadd_imm v0, 42
    return v1
}

; check: function %example
; check: iadd_imm
```

The file format consists of:

1.  **Test directives** - Lines starting with `test` specify which test commands to run. These are parsed into `TestCommand` objects [cranelift/reader/src/testcommand.rs:1-30]().
2.  **Target specification** - Optional `target` directive sets the compilation target, parsed via `IsaSpec` [cranelift/reader/src/isaspec.rs:1-50]().
3.  **Function definitions** - Cranelift IR functions using the text format, parsed into `ir::Function` [cranelift/reader/src/parser.rs:1-100]().
4.  **FileCheck patterns** - Comments starting with `; check:` or similar prefixes for output validation.

### Test Directives and Commands

The system supports various subtests mapped from strings in the `.clif` file to trait implementations:

| Directive | Command Mapping | Source |
| :--- | :--- | :--- |
| `test alias-analysis`| `test_alias_analysis::subtest` | [cranelift/filetests/src/lib.rs:89]() |
| `test cat` | `test_cat::subtest` | [cranelift/filetests/src/lib.rs:90]() |
| `test compile` | `test_compile::subtest` | [cranelift/filetests/src/lib.rs:91]() |
| `test domtree` | `test_domtree::subtest` | [cranelift/filetests/src/lib.rs:92]() |
| `test inline` | `test_inline::subtest` | [cranelift/filetests/src/lib.rs:93]() |
| `test interpret` | `test_interpret::subtest` | [cranelift/filetests/src/lib.rs:94]() |
| `test optimize` | `test_optimize::subtest` | [cranelift/filetests/src/lib.rs:96]() |
| `test print-cfg` | `test_print_cfg::subtest` | [cranelift/filetests/src/lib.rs:97]() |
| `test run` | `test_run::subtest` | [cranelift/filetests/src/lib.rs:98]() |
| `test safepoint` | `test_safepoint::subtest` | [cranelift/filetests/src/lib.rs:99]() |
| `test unwind` | `test_unwind::subtest` | [cranelift/filetests/src/lib.rs:100]() |
| `test verifier` | `test_verifier::subtest` | [cranelift/filetests/src/lib.rs:101]() |

**Sources:** [cranelift/filetests/src/lib.rs:87-104](), [cranelift/reader/src/lib.rs:1-15]()

---

## Test Command Implementations

### The `run` Command and `TestFileCompiler`

The `run` command compiles CLIF IR for the host machine and executes it natively. It utilizes the `TestFileCompiler` to manage the lifecycle of JIT compilation.

```mermaid
graph TD
    subgraph "function_runner::TestFileCompiler"
        JITModule["cranelift_jit::JITModule"]
        Ctx["cranelift_codegen::Context"]
        DefFuncs["HashMap<UserFuncName, DefinedFunction>"]
    end

    subgraph "Native Execution Flow"
        AddTest["add_testfile()"]
        Compile["compile()"]
        GetTrampoline["get_trampoline()"]
        Call["trampoline.call()"]
    end

    AddTest --> JITModule
    Compile --> JITModule
    GetTrampoline --> DefFuncs
    Call --> NativeCode["Executable Memory"]
```

**Key Functions:**
*   `TestFileCompiler::new`: Initializes a `JITModule` with the host ISA [cranelift/filetests/src/function_runner.rs:100-126]().
*   `TestFileCompiler::add_testfile`: Registers functions from a `TestFile` into the JIT context [cranelift/filetests/src/function_runner.rs:171-180]().
*   `TestFileCompiler::compile`: Finalizes compilation and returns a `CompiledTestFile` [cranelift/filetests/src/function_runner.rs:250-270]().
*   `is_isa_compatible`: Ensures the host can actually run the requested ISA (e.g., checking Pulley support or architecture flags) [cranelift/filetests/src/test_run.rs:51-143]().

**Sources:** [cranelift/filetests/src/function_runner.rs:79-180](), [cranelift/filetests/src/test_run.rs:1-180]()

### The `unwind` Command

The `unwind` command verifies that the generated unwind information (Windows x64 or System V CIE/FDE) matches expected patterns. It uses `gimli` for DWARF emission and internal helpers to dump binary unwind structures to text for FileCheck [cranelift/filetests/src/test_unwind.rs:37-73]().

**Sources:** [cranelift/filetests/src/test_unwind.rs:1-73]()

---

## Test Execution Pipeline

The execution is managed by `TestRunner`, which handles file discovery and parallelization.

1.  **Discovery**: `iterate_files` scans directories for `.clif` files [cranelift/src/utils.rs:28-48]().
2.  **Parsing**: `parse_test` converts file contents into a `TestFile` struct containing functions and commands [cranelift/reader/src/lib.rs:10]().
3.  **Command Setup**: `new_subtest` instantiates the appropriate `SubTest` implementation [cranelift/filetests/src/lib.rs:87]().
4.  **Verification**: Before running a test, the IR is passed through `verify_function` to ensure SSA and type safety [cranelift/filetests/src/runone.rs:102-109]().
5.  **Execution**: `SubTest::run_target` is invoked for each ISA specified in the test file [cranelift/filetests/src/runone.rs:95]().
6.  **Auto-Updating**: The `FileUpdate` utility allows tests to be updated in-place when expectations change (e.g., during development) [cranelift/filetests/src/runone.rs:148-172]().

**Sources:** [cranelift/filetests/src/runone.rs:22-99](), [cranelift/filetests/src/runner.rs:1-50](), [cranelift/src/utils.rs:28-48]()

---

## Integration with clif-util

The `clif-util` tool is the primary CLI interface for interacting with filetests.

### Command Mapping

| CLI Command | Logic Implementation | Source |
| :--- | :--- | :--- |
| `clif-util test` | `cranelift_filetests::run` | [cranelift/src/clif-util.rs:96]() |
| `clif-util run` | `cranelift_src::run::run` | [cranelift/src/clif-util.rs:81]() |
| `clif-util interpret` | `cranelift_src::interpret::run` | [cranelift/src/clif-util.rs:82]() |
| `clif-util compile` | `cranelift_src::compile::run` | [cranelift/src/clif-util.rs:84]() |
| `clif-util pass` | `cranelift_filetests::run_passes` | [cranelift/src/clif-util.rs:105]() |
| `clif-util cat` | `cranelift_src::cat::run` | [cranelift/src/clif-util.rs:80]() |
| `clif-util print-cfg` | `cranelift_src::print_cfg::run` | [cranelift/src/clif-util.rs:83]() |
| `clif-util bugpoint` | `cranelift_src::bugpoint::run` | [cranelift/src/clif-util.rs:85]() |
| `clif-util souper-harvest` | `cranelift_src::souper_harvest::run` | [cranelift/src/clif-util.rs:88]() |

### The `run` subcommand
Unlike `test`, the `run` subcommand specifically looks for `; run` comments in CLIF files to execute functions and verify results via `parse_run_command` [cranelift/reader/src/run_command.rs:1-100]().

**Sources:** [cranelift/src/clif-util.rs:18-117](), [cranelift/src/run.rs:1-126](), [cranelift/reader/src/run_command.rs:1-100]()

---

## Wast Tests in Wasmtime

While Cranelift uses `.clif` filetests, the broader Wasmtime project uses `.wast` (WebAssembly Spec Test) files. These are managed via `test-util/src/wast.rs`.

*   **Discovery**: `find_tests` locates spec tests, component model tests, and miscellaneous testsuites [crates/test-util/src/wast.rs:33-72]().
*   **Configuration**: `TestConfig` is inferred based on the file path (e.g., enabling `simd`, `multi_memory`, or `component_model_async`) [crates/test-util/src/wast.rs:121-185]().
*   **Limits**: Minimum resource thresholds for these tests are defined in `limits` [crates/test-util/src/wast.rs:18-29]().

**Sources:** [crates/test-util/src/wast.rs:1-204]()

---

# Page: Cranelift Interpreter

# Cranelift Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/meta/src/shared/instructions.rs](cranelift/codegen/meta/src/shared/instructions.rs)
- [cranelift/codegen/src/data_value.rs](cranelift/codegen/src/data_value.rs)
- [cranelift/codegen/src/ir/immediates.rs](cranelift/codegen/src/ir/immediates.rs)
- [cranelift/codegen/src/isa/s390x/lower.rs](cranelift/codegen/src/isa/s390x/lower.rs)
- [cranelift/filetests/filetests/runtests/alias.clif](cranelift/filetests/filetests/runtests/alias.clif)
- [cranelift/fuzzgen/Cargo.toml](cranelift/fuzzgen/Cargo.toml)
- [cranelift/fuzzgen/src/config.rs](cranelift/fuzzgen/src/config.rs)
- [cranelift/fuzzgen/src/function_generator.rs](cranelift/fuzzgen/src/function_generator.rs)
- [cranelift/fuzzgen/src/lib.rs](cranelift/fuzzgen/src/lib.rs)
- [cranelift/fuzzgen/src/print.rs](cranelift/fuzzgen/src/print.rs)
- [cranelift/interpreter/src/environment.rs](cranelift/interpreter/src/environment.rs)
- [cranelift/interpreter/src/frame.rs](cranelift/interpreter/src/frame.rs)
- [cranelift/interpreter/src/interpreter.rs](cranelift/interpreter/src/interpreter.rs)
- [cranelift/interpreter/src/lib.rs](cranelift/interpreter/src/lib.rs)
- [cranelift/interpreter/src/state.rs](cranelift/interpreter/src/state.rs)
- [cranelift/interpreter/src/step.rs](cranelift/interpreter/src/step.rs)
- [cranelift/interpreter/src/value.rs](cranelift/interpreter/src/value.rs)
- [fuzz/build.rs](fuzz/build.rs)
- [fuzz/fuzz_targets/component_api.rs](fuzz/fuzz_targets/component_api.rs)
- [fuzz/fuzz_targets/cranelift-fuzzgen.rs](fuzz/fuzz_targets/cranelift-fuzzgen.rs)
- [fuzz/fuzz_targets/cranelift-icache.rs](fuzz/fuzz_targets/cranelift-icache.rs)

</details>



## Purpose and Scope

The Cranelift Interpreter is a reference implementation for executing Cranelift IR instructions. It serves primarily as a testing tool to validate the correctness of Cranelift's code generation by providing a definitive semantics for each instruction. The interpreter can execute Cranelift IR directly without compilation to machine code, making it invaluable for differential testing where interpreter results are compared against compiled code output.

For information about the broader testing infrastructure that uses the interpreter, see [Cranelift Testing](#5.2). For details about the filetest system that drives interpreter-based tests, see [Filetests](#5.2.1).

**Sources:** [cranelift/interpreter/src/lib.rs:1-13](), [cranelift/interpreter/src/interpreter.rs:1-4]()

## Architecture Overview

The interpreter is organized into several key components that work together to execute Cranelift IR:

```mermaid
graph TB
    subgraph "High-Level Interface"
        Interpreter["Interpreter<br/>(interpreter.rs)"]
    end
    
    subgraph "Execution State"
        InterpreterState["InterpreterState<br/>(interpreter.rs)"]
        State["State trait<br/>(state.rs)"]
        Frame["Frame<br/>(frame.rs)"]
        FunctionStore["FunctionStore<br/>(environment.rs)"]
    end
    
    subgraph "Instruction Execution"
        StepFn["step() function<br/>(step.rs)"]
        InstructionContext["InstructionContext<br/>(instruction.rs)"]
    end
    
    subgraph "Value Representation"
        DataValue["DataValue<br/>(codegen/data_value.rs)"]
        DataValueExt["DataValueExt trait<br/>(value.rs)"]
    end
    
    Interpreter -->|"manages"| InterpreterState
    InterpreterState -->|"implements"| State
    InterpreterState -->|"contains"| FunctionStore
    InterpreterState -->|"maintains stack of"| Frame
    
    Interpreter -->|"calls"| StepFn
    StepFn -->|"receives"| InstructionContext
    StepFn -->|"mutates"| State
    
    Frame -->|"stores"| DataValue
    StepFn -->|"operates on"| DataValue
    DataValue -->|"extended by"| DataValueExt
```

**Sources:** [cranelift/interpreter/src/lib.rs:1-13](), [cranelift/interpreter/src/interpreter.rs:23-29](), [cranelift/interpreter/src/state.rs:1-23]()

## Core Components

### Interpreter and InterpreterState

The `Interpreter` struct provides the high-level interface for executing functions. It orchestrates the interpretation loop, manages fuel consumption for bounded execution, and handles control flow between blocks and function calls [cranelift/interpreter/src/interpreter.rs:26-29]().

```mermaid
graph LR
    Interpreter["Interpreter&lt;'a&gt;"]
    InterpreterState["InterpreterState&lt;'a&gt;"]
    
    Interpreter -->|"state: InterpreterState&lt;'a&gt;"| InterpreterState
    Interpreter -->|"fuel: Option&lt;u64&gt;"| Fuel["Fuel Tracking"]
    
    InterpreterState -->|"functions: FunctionStore"| FunctionStore
    InterpreterState -->|"frame_stack: Vec&lt;Frame&gt;"| FrameStack
    InterpreterState -->|"stack: Vec&lt;u8&gt;"| Stack["Memory Stack"]
    InterpreterState -->|"libcall_handler: LibCallHandler"| LibCallHandler
    InterpreterState -->|"pinned_reg: DataValue"| PinnedReg["Pinned Register"]
```

**Key methods of `Interpreter`:**
- `call_by_name()`: Call a function by its string name [cranelift/interpreter/src/interpreter.rs:44-55]().
- `call_by_index()`: Call a function by its `FuncIndex` [cranelift/interpreter/src/interpreter.rs:59-68]().
- `call()`: Core function execution logic [cranelift/interpreter/src/interpreter.rs:71-89]().
- `block()`: Execute instructions within a block [cranelift/interpreter/src/interpreter.rs:93-152]().
- `with_fuel()`: Enable bounded execution [cranelift/interpreter/src/interpreter.rs:39-41]().

The `InterpreterState` implements the `State` trait and maintains:
- **Function stack**: Stack of `Frame` objects for nested calls [cranelift/interpreter/src/interpreter.rs:231]().
- **Memory stack**: Byte vector for stack allocations [cranelift/interpreter/src/interpreter.rs:233]().
- **Function store**: Named function registry [cranelift/interpreter/src/interpreter.rs:230]().
- **Pinned register**: Architecture-specific pinned register value [cranelift/interpreter/src/interpreter.rs:235]().

**Sources:** [cranelift/interpreter/src/interpreter.rs:23-166](), [cranelift/interpreter/src/interpreter.rs:228-238]()

### State Trait

The `State` trait abstracts the interpreter's interaction with execution state, enabling different state implementations for various use cases [cranelift/interpreter/src/state.rs:23-87]():

| Method | Purpose |
|--------|---------|
| `get_function()` | Resolve `FuncRef` to `Function` [cranelift/interpreter/src/state.rs:25]() |
| `get_current_function()` | Get currently executing function [cranelift/interpreter/src/state.rs:27]() |
| `push_frame()` / `pop_frame()` | Manage call stack [cranelift/interpreter/src/state.rs:32-34]() |
| `current_frame()` / `current_frame_mut()` | Access current frame [cranelift/interpreter/src/state.rs:36-37]() |
| `checked_load()` / `checked_store()` | Checked memory operations [cranelift/interpreter/src/state.rs:54-67]() |
| `stack_address()` | Compute stack slot addresses [cranelift/interpreter/src/state.rs:46-51]() |
| `function_address()` | Get function pointer value [cranelift/interpreter/src/state.rs:70-74]() |
| `resolve_global_value()` | Resolve global value chains [cranelift/interpreter/src/state.rs:81]() |
| `get_pinned_reg()` / `set_pinned_reg()` | Pinned register access [cranelift/interpreter/src/state.rs:84-86]() |

This abstraction allows the interpreter to work in isolated environments (bounds-checked memory) or with direct host memory access.

**Sources:** [cranelift/interpreter/src/state.rs:15-87](), [cranelift/interpreter/src/state.rs:118-143]()

### Step Function

The `step` function is the heart of the interpreter. It executes a single Cranelift instruction given its context and current state [cranelift/interpreter/src/step.rs:62-65]():

```rust
pub fn step<'a, I>(
    state: &mut dyn State<'a>, 
    inst_context: I
) -> Result<ControlFlow<'a>, StepError>
```

**Control flow variants returned:**
- `ControlFlow::Assign(values)`: Assign result values to instruction outputs.
- `ControlFlow::Continue`: Continue to next instruction.
- `ControlFlow::ContinueAt(block, args)`: Branch to a block.
- `ControlFlow::Call(function, args)`: Call a function.
- `ControlFlow::ReturnCall(function, args)`: Tail call.
- `ControlFlow::Return(values)`: Return from function.
- `ControlFlow::Trap(trap)`: Execution trap.

The step function implements semantics for all Cranelift opcodes defined in the IR [cranelift/codegen/meta/src/shared/instructions.rs:14-220](), including control flow, arithmetic, memory access, and SIMD.

**Sources:** [cranelift/interpreter/src/step.rs:59-77](), [cranelift/interpreter/src/interpreter.rs:104-149]()

### Frame Management

The `Frame` struct represents a call frame (activation record) for a function invocation [cranelift/interpreter/src/frame.rs:13-19]():

```mermaid
graph TB
    Frame["Frame&lt;'a&gt;"]
    Function["function: &'a Function"]
    Registers["registers: Vec&lt;Option&lt;DataValue&gt;&gt;"]
    
    Frame --> Function
    Frame --> Registers
    
    Registers -->|"indexed by"| ValueRef["ValueRef (SSA name)"]
    Registers -->|"contains"| DataValue["DataValue"]
```

The frame pre-allocates slots for all SSA values in the function to avoid allocations during execution [cranelift/interpreter/src/frame.rs:24-31](). Each SSA `Value` is used as an index into the vector.

**Key operations:**
- `get(name: ValueRef)`: Retrieve value for SSA reference, handling aliases [cranelift/interpreter/src/frame.rs:35-60]().
- `set(name: ValueRef, value: DataValue)`: Assign value to SSA reference [cranelift/interpreter/src/frame.rs:69-73]().
- `get_all()` / `set_all()`: Batch operations [cranelift/interpreter/src/frame.rs:63-65](), [cranelift/interpreter/src/frame.rs:76-81]().
- `rename()`: Rename SSA references, used for block arguments [cranelift/interpreter/src/frame.rs:87-97]().

**Sources:** [cranelift/interpreter/src/frame.rs:1-109]()

### Value Representation

Cranelift instructions operate on `DataValue` enum variants representing typed values [cranelift/codegen/src/data_value.rs:14-28]():

| Variant | Type | Description |
|---------|------|-------------|
| `I8(i8)` ... `I128(i128)` | Integer | Signed integers of various widths |
| `F16(Ieee16)` ... `F128(Ieee128)` | Float | IEEE floating point values |
| `V16([u8; 2])` ... `V128([u8; 16])` | Vector | SIMD vector values |

The `DataValueExt` trait extends `DataValue` with arithmetic, bitwise, and conversion operations needed by the interpreter [cranelift/interpreter/src/value.rs:17-99](). These operations handle IEEE 754 semantics and overflow detection [cranelift/interpreter/src/value.rs:111-115]().

**Sources:** [cranelift/codegen/src/data_value.rs:8-28](), [cranelift/interpreter/src/value.rs:17-99]()

## Execution Flow

The following sequence shows how a function call flows through the interpreter [cranelift/interpreter/src/interpreter.rs:71-152]():

```mermaid
sequenceDiagram
    participant Client
    participant Interpreter
    participant State as InterpreterState
    participant Step as step()
    participant Frame
    
    Client->>Interpreter: call_by_name(name, args)
    Interpreter->>State: functions.index_of(name)
    State-->>Interpreter: FuncIndex
    Interpreter->>Interpreter: call(function, args)
    Interpreter->>State: push_frame(function)
    State->>Frame: Frame::new(function)
    Interpreter->>Frame: set_all(params, args)
    
    loop For each instruction in block
        Interpreter->>Interpreter: consume_fuel()
        Interpreter->>Step: step(state, inst_context)
        Step->>State: current_frame().get(arg)
        State-->>Step: DataValue
        Step->>Step: Execute instruction
        
        alt Assign result
            Step-->>Interpreter: ControlFlow::Assign(values)
            Interpreter->>Frame: set_all(results, values)
        else Continue
            Step-->>Interpreter: ControlFlow::Continue
        else Branch
            Step-->>Interpreter: ControlFlow::ContinueAt(block, args)
            Interpreter->>Frame: set_all(block_params, args)
        else Call
            Step-->>Interpreter: ControlFlow::Call(func, args)
            Interpreter->>Interpreter: call(func, args)
        else Return
            Step-->>Interpreter: ControlFlow::Return(values)
            Interpreter->>State: pop_frame()
            Interpreter-->>Client: Return values
        end
    end
```

**Sources:** [cranelift/interpreter/src/interpreter.rs:71-152](), [cranelift/interpreter/src/interpreter.rs:154-166]()

## Integration with Testing

The interpreter is primarily invoked through the filetest infrastructure. Test files use the `test interpret` directive to enable interpreter-based testing [cranelift/filetests/filetests/runtests/alias.clif:1]().

```mermaid
graph TB
    TestFile[".clif test file"]
    FileTestRunner["Filetest Runner"]
    TestInterpreter["test interpret directive"]
    Interpreter["Interpreter::new()"]
    
    TestFile -->|"parsed by"| FileTestRunner
    TestFile -->|"contains"| TestInterpreter
    FileTestRunner -->|"creates"| Interpreter
    FileTestRunner -->|"calls"| CallByName["call_by_name()"]
    CallByName -->|"executes"| Function["Cranelift IR Function"]
    Function -->|"returns"| Results["DataValue results"]
    FileTestRunner -->|"compares"| ExpectedResults["Expected results from ; run: comments"]
```

### Differential Testing

The interpreter can be combined with `test run` for differential testing [cranelift/filetests/filetests/runtests/alias.clif:1-2](). This validates that the optimizing compiler produces the same results as the reference interpreter.

The `cranelift-fuzzgen` crate uses the interpreter for differential fuzzing. It generates random Cranelift IR functions and inputs, then executes them both with the Cranelift compiler (producing native code) and the interpreter. The results are compared to detect discrepancies [fuzz/fuzz_targets/cranelift-fuzzgen.rs:23-33](). The `FuzzGen` struct generates functions and test inputs [cranelift/fuzzgen/src/lib.rs:40-171](), and the `TestCase` struct encapsulates the generated function, ISA, and inputs [fuzz/fuzz_targets/cranelift-fuzzgen.rs:150-164]().

The `cranelift-fuzzgen` also includes statistics tracking for fuzzing runs, categorizing results into success, trap, timeout, or error [fuzz/fuzz_targets/cranelift-fuzzgen.rs:37-125]().

**Sources:** [cranelift/filetests/filetests/runtests/alias.clif:1-36](), [cranelift/filetests/filetests/runtests/pinned-reg.clif:1-14](), [fuzz/fuzz_targets/cranelift-fuzzgen.rs:23-33](), [cranelift/fuzzgen/src/lib.rs:40-171](), [fuzz/fuzz_targets/cranelift-fuzzgen.rs:150-164](), [fuzz/fuzz_targets/cranelift-fuzzgen.rs:37-125]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/android-ndk/action.yml](.github/actions/android-ndk/action.yml)
- [.github/actions/install-ninja/action.yml](.github/actions/install-ninja/action.yml)
- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/workflows/cargo-audit.yml](.github/workflows/cargo-audit.yml)
- [.github/workflows/ci-cron-trigger.yml](.github/workflows/ci-cron-trigger.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/publish-to-cratesio.yml](.github/workflows/publish-to-cratesio.yml)
- [.github/workflows/release-process.yml](.github/workflows/release-process.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-release-artifacts.sh](ci/build-release-artifacts.sh)
- [ci/build-src-tarball.sh](ci/build-src-tarball.sh)
- [ci/build-tarballs.sh](ci/build-tarballs.sh)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [ci/docker/aarch64-linux/Dockerfile](ci/docker/aarch64-linux/Dockerfile)
- [ci/docker/armv7-linux/Dockerfile](ci/docker/armv7-linux/Dockerfile)
- [ci/docker/i686-linux/Dockerfile](ci/docker/i686-linux/Dockerfile)
- [ci/docker/riscv64gc-linux/Dockerfile](ci/docker/riscv64gc-linux/Dockerfile)
- [ci/docker/s390x-linux/Dockerfile](ci/docker/s390x-linux/Dockerfile)
- [ci/docker/x86_64-linux/Dockerfile](ci/docker/x86_64-linux/Dockerfile)
- [ci/docker/x86_64-musl/Dockerfile](ci/docker/x86_64-musl/Dockerfile)
- [ci/merge-artifacts.sh](ci/merge-artifacts.sh)
- [ci/trigger-release-branch-ci.rs](ci/trigger-release-branch-ci.rs)
- [ci/wasmtime.wxs](ci/wasmtime.wxs)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [crates/core/examples/mpk-available.rs](crates/core/examples/mpk-available.rs)
- [crates/core/src/mpk.rs](crates/core/src/mpk.rs)
- [crates/cranelift/Cargo.toml](crates/cranelift/Cargo.toml)
- [crates/environ/Cargo.toml](crates/environ/Cargo.toml)
- [crates/wasi-nn/Cargo.toml](crates/wasi-nn/Cargo.toml)
- [crates/wasmtime/Cargo.toml](crates/wasmtime/Cargo.toml)
- [crates/wasmtime/src/lib.rs](crates/wasmtime/src/lib.rs)
- [crates/wasmtime/src/runtime.rs](crates/wasmtime/src/runtime.rs)
- [crates/wasmtime/src/runtime/fiber.rs](crates/wasmtime/src/runtime/fiber.rs)
- [crates/wasmtime/src/runtime/store/async_.rs](crates/wasmtime/src/runtime/store/async_.rs)
- [crates/wasmtime/src/runtime/vm/mpk/enabled.rs](crates/wasmtime/src/runtime/vm/mpk/enabled.rs)
- [crates/wasmtime/src/runtime/vm/mpk/pkru.rs](crates/wasmtime/src/runtime/vm/mpk/pkru.rs)
- [crates/wasmtime/src/sync_nostd.rs](crates/wasmtime/src/sync_nostd.rs)
- [deny.toml](deny.toml)
- [docs/contributing-ci.md](docs/contributing-ci.md)
- [docs/contributing-release-process.md](docs/contributing-release-process.md)
- [docs/examples-minimal.md](docs/examples-minimal.md)
- [docs/examples-profiling-perf.md](docs/examples-profiling-perf.md)
- [docs/examples-profiling-vtune.md](docs/examples-profiling-vtune.md)
- [docs/stability-tiers.md](docs/stability-tiers.md)
- [docs/stability-wasm-proposals.md](docs/stability-wasm-proposals.md)
- [examples/min-platform/embedding/wasmtime-platform.c](examples/min-platform/embedding/wasmtime-platform.c)
- [scripts/publish.rs](scripts/publish.rs)
- [supply-chain/audits.toml](supply-chain/audits.toml)
- [supply-chain/config.toml](supply-chain/config.toml)
- [supply-chain/imports.lock](supply-chain/imports.lock)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for Wasmtime. It covers the GitHub Actions workflows, test matrix generation, platform coverage, release automation, and supply chain security mechanisms.

For information about fuzzing infrastructure specifically, see [Fuzzing Infrastructure](#5.1). For supply chain security practices, see [5.4 Supply Chain Security]().

---

## Overview

Wasmtime's CI/CD pipeline is implemented using GitHub Actions workflows defined in [.github/workflows/main.yml](). The pipeline performs comprehensive validation across multiple platforms, architectures, and feature combinations before code is merged or released.

### Workflow Diagram

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>to main or release-*"]
        MergeQueue["Merge Group<br/>[.github/workflows/main.yml:13]()"]
        Push["Push to release-*<br/>[.github/workflows/main.yml:15-22]()"]
        Manual["workflow_dispatch<br/>[.github/workflows/main.yml:25]()"]
    end
    
    subgraph "Fast Checks"
        Rustfmt["rustfmt<br/>[.github/workflows/main.yml:39-48]()"]
        CheckJS["check_js<br/>[.github/workflows/main.yml:52-62]()"]
        Clangformat["clangformat<br/>[.github/workflows/main.yml:67-82]()"]
    end
    
    subgraph "Security Checks"
        CargoDeny["cargo_deny<br/>[.github/workflows/main.yml:86-103]()"]
        CargoVet["cargo_vet<br/>[.github/workflows/main.yml:110-133]()"]
        VetFailure["cargo_vet_failure_for_prs<br/>[.github/workflows/main.yml:135-155]()"]
    end
    
    subgraph "Determine Phase"
        Determine["determine<br/>[.github/workflows/main.yml:167-251]()"]
        BuildTestMatrix["build-test-matrix.js<br/>[ci/build-test-matrix.js]()"]
        BuildBuildMatrix["build-build-matrix.js<br/>[ci/build-build-matrix.js]()"]
    end
    
    subgraph "Validation Jobs"
        Doc["doc<br/>[.github/workflows/main.yml:256-319]()"]
        MicroChecks["micro_checks<br/>[.github/workflows/main.yml:324-448]()"]
        Clippy["clippy<br/>[.github/workflows/main.yml:464-476]()"]
        MonolithChecks["monolith_checks<br/>[.github/workflows/main.yml:481-521]()"]
    end
    
    subgraph "Matrix Testing"
        PlatformChecks["platform_checks<br/>[.github/workflows/main.yml:526-577]()"]
        Test["test (matrix)<br/>[.github/workflows/main.yml:580-730]()"]
    end
    
    subgraph "Release"
        Build["build (matrix)<br/>[.github/workflows/main.yml:732-802]()"]
        Verify["verify<br/>[.github/workflows/main.yml:804-840]()"]
        Publish["publish<br/>[.github/workflows/main.yml:842-879]()"]
    end
    
    PR --> Rustfmt
    PR --> CheckJS
    PR --> Clangformat
    PR --> Determine
    
    MergeQueue --> Rustfmt
    MergeQueue --> Determine
    
    Push --> Determine
    
    Determine --> BuildTestMatrix
    Determine --> BuildBuildMatrix
    
    Determine --> CargoDeny
    Determine --> CargoVet
    CargoVet -.->|on PR failure| VetFailure
    
    Determine --> Doc
    Determine --> MicroChecks
    Determine --> Clippy
    Determine --> MonolithChecks
    Determine --> PlatformChecks
    Determine --> Test
    
    Determine --> Build
    Build --> Verify
    Verify --> Publish
```

**Sources:** [.github/workflows/main.yml:1-879]()

---

## Test Matrix Determination

The `determine` job dynamically calculates which tests to run based on the context (PR to main, PR to release branch, or push to release branch). This optimizes CI time for PRs while ensuring comprehensive testing in the merge queue and on releases.

### Matrix Calculation Logic

```mermaid
flowchart TB
    Start["determine job<br/>[.github/workflows/main.yml:167-251]()"]
    
    CheckEvent{"Event Type?"}
    CheckBase{"Base Branch?"}
    CheckCommits{"Check Commit<br/>Messages"}
    CheckFiles{"Check Changed<br/>Files"}
    
    FullCI["Set run-full=true<br/>Run all tests"]
    FastCI["Dynamic Matrix<br/>via build-test-matrix.js"]
    
    SetFlags["Set Output Flags:<br/>test-matrix<br/>build-matrix<br/>test-capi<br/>test-nightly<br/>test-miri<br/>audit<br/>preview1-adapter<br/>run-dwarf<br/>platform-checks"]
    
    Start --> CheckEvent
    
    CheckEvent -->|pull_request| CheckBase
    CheckEvent -->|push| FullCI
    CheckEvent -->|merge_group| FullCI
    CheckEvent -->|workflow_dispatch| FullCI
    
    CheckBase -->|main| CheckCommits
    CheckBase -->|release-*| FullCI
    
    CheckCommits -->|"prtest:full"| FullCI
    CheckCommits -->|"prtest:debug"| SetFlags
    CheckCommits -->|"prtest:platform-checks"| SetFlags
    CheckCommits -->|"prtest:miri"| SetFlags
    CheckCommits -->|"prtest:capi"| SetFlags
    CheckCommits -->|default| CheckFiles
    
    CheckFiles -->|"crates/c-api"| SetFlags
    CheckFiles -->|"fuzz"| SetFlags
    CheckFiles -->|"Cargo.lock"| SetFlags
    CheckFiles -->|other| FastCI
    
    FullCI --> SetFlags
    FastCI --> SetFlags
```

**Sources:** [.github/workflows/main.yml:182-251](), [ci/build-test-matrix.js:1-203]()

### Test Matrix Configuration

The [ci/build-test-matrix.js]() script generates a JSON matrix of test configurations. It uses two distinct matrices:

| Matrix Type | Use Case | Configuration |
|-------------|----------|---------------|
| `FAST_MATRIX` | PRs to `main` | Single Linux x86_64 configuration [ci/build-test-matrix.js:24-31]() |
| `FULL_MATRIX` | Merge queue, release branches | All platforms, architectures, and feature combinations [ci/build-test-matrix.js:62-161]() |

**Key Constants:**

- `GENERIC_BUCKETS = 3` - Number of generic test shards [ci/build-test-matrix.js:12]()
- `SINGLE_CRATE_BUCKETS = ["wasmtime", "wasmtime-cli", "wasmtime-wasi"]` - Slowest crates get dedicated buckets [ci/build-test-matrix.js:16]()

**Platform Matrix Coverage:**

The `FULL_MATRIX` covers various operating systems and architectures, including emulated targets via QEMU:

| Name | OS | Target | ISA |
|------|----|--------|-----|
| Test Linux x86_64 | `ubuntu-24.04` | Native | `x64` |
| Test macOS arm64 | `macos-15` | `aarch64-apple-darwin` | N/A |
| Test Linux s390x | `ubuntu-24.04` | `s390x-unknown-linux-gnu` | `s390x` |
| Test Linux riscv64 | `ubuntu-24.04` | `riscv64gc-unknown-linux-gnu` | `riscv64` |

**Sources:** [ci/build-test-matrix.js:62-161]()

---

## Build Matrix for Releases

The build matrix determines which artifacts are built for releases. This is generated by [ci/build-build-matrix.js]() and consumed by the `build` job.

### Build Targets

Built artifacts are categorized by target architecture and family, influencing the naming convention used in release downloads [Cargo.toml:16-32]().

```mermaid
graph TB
    subgraph "Build Targets"
        LinuxX64["x86_64-unknown-linux-gnu<br/>(ubuntu-24.04)"]
        LinuxMusl["x86_64-unknown-linux-musl<br/>(ubuntu-24.04)"]
        LinuxARM64["aarch64-unknown-linux-gnu<br/>(ubuntu-24.04)"]
        
        MacX64["x86_64-apple-darwin<br/>(macos-15)"]
        MacARM64["aarch64-apple-darwin<br/>(macos-15)"]
        
        WinX64["x86_64-pc-windows-msvc<br/>(windows-2025)"]
        WinARM64["aarch64-pc-windows-msvc<br/>(windows-2025)"]
    end
    
    subgraph "Artifact Types"
        CLI["CLI binaries<br/>wasmtime-cli"]
        CAPI["C API libraries<br/>wasmtime-c-api-impl"]
    end
    
    LinuxX64 --> CLI
    LinuxMusl --> CLI
    MacARM64 --> CAPI
    WinX64 --> CLI
```

**Sources:** [ci/build-build-matrix.js:1-118](), [Cargo.toml:16-32]()

---

## Supply Chain Security

Wasmtime employs multiple layers of supply chain security validation.

### Cargo Vet Integration

The `cargo_vet` job ensures all dependencies are audited. The process uses [supply-chain/config.toml]() for policy and [supply-chain/audits.toml]() for audit records.

```mermaid
flowchart LR
    subgraph "Code Entities"
        Config["supply-chain/config.toml"]
        Audits["supply-chain/audits.toml"]
        Imports["supply-chain/imports.lock"]
    end

    subgraph "Policy Enforcement"
        VetJob["cargo_vet job<br/>[.github/workflows/main.yml:110-133]()"]
        VetCmd["cargo vet --locked"]
    end

    VetJob --> Config
    VetJob --> Audits
    VetJob --> Imports
    VetCmd --> Config
    VetCmd --> Audits
    VetCmd --> Imports
```

**Audit Policy Examples:**
- **Cranelift**: Audited as crates.io [supply-chain/config.toml:22-23]().
- **Wasmtime**: Audited as crates.io [supply-chain/config.toml:106-107]().
- **Exemptions**: Specific versions of crates like `addr2line` or `aes` are exempted under certain criteria [supply-chain/config.toml:229-235]().

**Sources:** [supply-chain/config.toml:1-240](), [supply-chain/audits.toml:1-220](), [.github/workflows/main.yml:110-133]()

### Cargo Deny Integration

The `cargo_deny` job validates licenses and checks for duplicate versions or security advisories using [deny.toml]().

- **Allowed Licenses**: Includes Apache-2.0, MIT, BSD-3-Clause, etc. [deny.toml:14-23]().
- **Bans**: Denies multiple versions of the same crate by default [deny.toml:34]().
- **Exceptions**: Skips version checks for specific crates like `cpufeatures` or `hashbrown` due to dependency constraints [deny.toml:38-43]().

**Sources:** [deny.toml:1-50](), [.github/workflows/main.yml:86-103]()

---

## Release Automation

### Publication Process

The `publish` job automates crate publication to crates.io using [scripts/publish.rs]().

```mermaid
flowchart TB
    subgraph "Release Logic"
        PubScript["scripts/publish.rs"]
        CratesList["CRATES_TO_PUBLISH<br/>[scripts/publish.rs:19-87]()"]
        PublicList["PUBLIC_CRATES<br/>[scripts/publish.rs:93-132]()"]
    end

    subgraph "Actions"
        Bump["./publish bump<br/>[scripts/publish.rs:167-175]()"]
        Verify["./publish verify<br/>[scripts/publish.rs:210-212]()"]
        Publish["./publish publish<br/>[scripts/publish.rs:177-208]()"]
    end

    PubScript --> CratesList
    PubScript --> PublicList
    Bump --> Verify
    Verify --> Publish
```

**Publication Sequence:**
The script defines a topologically sorted list of crates to publish [scripts/publish.rs:19-87]().
1. Internal core and utility crates (e.g., `wasmtime-internal-core`).
2. Cranelift components (e.g., `cranelift-entity`, `cranelift-codegen`).
3. Main `wasmtime` runtime.
4. WASI and CLI crates (e.g., `wasmtime-wasi`, `wasmtime-cli`).

**Sources:** [scripts/publish.rs:1-132](), [.github/workflows/main.yml:842-879]()

---

## Rust Toolchain Management

Rust toolchain installation is centralized in a reusable action [.github/actions/install-rust/action.yml]().

- **MSRV Calculation**: Dynamically determined by looking at the `rust-version` in the root `Cargo.toml` [install-rust/action.yml:27]().
- **Pinned Nightly**: Used for specific CI tasks like ASAN or OSS-Fuzz builds [install-rust/action.yml:34-41]().
- **Standard Components**: Automatically adds WASI targets `wasm32-wasip2` and `wasm32-wasip1` [install-rust/action.yml:82]().

**Sources:** [.github/actions/install-rust/action.yml:1-83]()

---

## Platform-Specific Validation

### Micro Checks
The `micro_checks` job validates that various feature combinations compile correctly across different crates.
- **Wasmtime Features**: Validates combinations of `anyhow`, `async`, `cranelift`, `pooling-allocator`, and `component-model` [crates/wasmtime/Cargo.toml:130-156]().
- **Wasmtime Environ**: Validates `component-model`, `demangle`, and `gc` features [crates/environ/Cargo.toml:65-87]().

**Sources:** [.github/workflows/main.yml:324-448](), [crates/wasmtime/Cargo.toml:130-189](), [crates/environ/Cargo.toml:65-100]()

---

# Page: Supply Chain Security

# Supply Chain Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/clif-bug-report.md](.github/ISSUE_TEMPLATE/clif-bug-report.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/wasmtime-bug-report.md](.github/ISSUE_TEMPLATE/wasmtime-bug-report.md)
- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ORG_CODE_OF_CONDUCT.md](ORG_CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [crates/cranelift/Cargo.toml](crates/cranelift/Cargo.toml)
- [crates/cranelift/SECURITY.md](crates/cranelift/SECURITY.md)
- [crates/environ/Cargo.toml](crates/environ/Cargo.toml)
- [crates/wasi-nn/Cargo.toml](crates/wasi-nn/Cargo.toml)
- [crates/wasmtime/Cargo.toml](crates/wasmtime/Cargo.toml)
- [crates/wasmtime/src/lib.rs](crates/wasmtime/src/lib.rs)
- [crates/wasmtime/src/runtime.rs](crates/wasmtime/src/runtime.rs)
- [crates/wasmtime/src/runtime/fiber.rs](crates/wasmtime/src/runtime/fiber.rs)
- [crates/wasmtime/src/runtime/store/async_.rs](crates/wasmtime/src/runtime/store/async_.rs)
- [crates/wasmtime/src/sync_nostd.rs](crates/wasmtime/src/sync_nostd.rs)
- [deny.toml](deny.toml)
- [docs/contributing-coc.md](docs/contributing-coc.md)
- [docs/contributing-coding-guidelines.md](docs/contributing-coding-guidelines.md)
- [docs/contributing-development-process.md](docs/contributing-development-process.md)
- [docs/contributing-rfc-process.md](docs/contributing-rfc-process.md)
- [docs/security-disclosure.md](docs/security-disclosure.md)
- [examples/min-platform/embedding/wasmtime-platform.c](examples/min-platform/embedding/wasmtime-platform.c)
- [scripts/publish.rs](scripts/publish.rs)
- [supply-chain/README.md](supply-chain/README.md)
- [supply-chain/audits.toml](supply-chain/audits.toml)
- [supply-chain/config.toml](supply-chain/config.toml)
- [supply-chain/imports.lock](supply-chain/imports.lock)

</details>



This document describes Wasmtime's supply chain security practices, specifically how the project manages and audits third-party dependencies to ensure they meet security and licensing standards. This includes the tooling, processes, and CI integration used to maintain a secure and well-audited dependency graph.

For information about fuzzing and runtime testing, see [Fuzzing Infrastructure](#5.1). For CI/CD pipeline details, see [CI/CD Pipeline](#5.3).

## Overview

Wasmtime employs a multi-layered approach to supply chain security:

1.  **`cargo-vet`** - Cryptographic audit tracking for dependencies, ensuring all third-party code is vetted.
2.  **`cargo-deny`** - Policy enforcement for licenses, security advisories, and dependency graph structure.
3.  **Continuous Integration** - Automated checks on every PR and merge, including specific tests to ensure audits remain valid after version bumps.

The supply chain security infrastructure is managed through configuration files in the `supply-chain/` directory and enforced through GitHub Actions workflows.

Sources: [supply-chain/config.toml:1-231](), [deny.toml:1-50](), [.github/workflows/main.yml:86-156]()

## Dependency Auditing with cargo-vet

### Architecture

The `cargo-vet` system ensures that all dependencies are cryptographically audited by trusted parties. It maintains key state in the `supply-chain/` directory and imports audits from multiple trusted organizations.

Title: cargo-vet Architecture and Workflow
```mermaid
graph TB
    subgraph "Supply Chain Directory"
        Config["supply-chain/config.toml<br/>Policy Configuration"]
        Audits["supply-chain/audits.toml<br/>Local Audit Records"]
        Imports["supply-chain/imports.lock<br/>Imported Audits"]
    end
    
    subgraph "External Sources"
        Embark["embark-studios<br/>rust-ecosystem"]
        Google["google<br/>rust-crate-audits"]
        ISRG["isrg<br/>libprio-rs"]
        Mozilla["mozilla<br/>supply-chain"]
        Spin["spinframework<br/>spin"]
    end
    
    subgraph "Cargo Vet Process"
        CargoVet["cargo vet"]
        Check["Verification Check"]
        Lock["Cargo.lock"]
    end
    
    subgraph "CI Enforcement"
        PR["Pull Request"]
        VetJob["cargo_vet job"]
        Fail["Fail CI"]
        Pass["Pass CI"]
    end
    
    Config --> CargoVet
    Audits --> CargoVet
    Imports --> CargoVet
    Lock --> CargoVet
    
    Embark --> Imports
    Google --> Imports
    ISRG --> Imports
    Mozilla --> Imports
    Spin --> Imports
    
    CargoVet --> Check
    Check -->|"Missing audits"| Fail
    Check -->|"All audits present"| Pass
    
    PR --> VetJob
    VetJob --> CargoVet
```

Sources: [supply-chain/config.toml:1-21](), [supply-chain/audits.toml:1-220](), [supply-chain/imports.lock:1-240]()

### Configuration and Policy

The `supply-chain/config.toml` file defines the audit policy for all crates in the workspace. Wasmtime differentiates between public crates intended for publication and internal tools or fuzzing targets.

| Configuration | Purpose | Location |
| :--- | :--- | :--- |
| **Version** | cargo-vet version requirement | [supply-chain/config.toml:5-5]() |
| **Imports** | Trusted audit sources (Mozilla, Google, etc.) | [supply-chain/config.toml:7-20]() |
| **Policies** | Per-crate audit requirements | [supply-chain/config.toml:22-228]() |

**Audit Criteria Policies:**

*   **`audit-as-crates-io = true`**: Applied to public crates like `wasmtime`, `cranelift-codegen`, and `pulley-interpreter` [supply-chain/config.toml:40-113]().
*   **`criteria = []`**: Applied to internal fuzzing crates or benchmarks that are not shipped to end-users (e.g., `wasmtime-fuzz`, `isle-fuzz`, `uap-bench`) [supply-chain/config.toml:58-128]().

Sources: [supply-chain/config.toml:22-228]()

### Audit Records and Wildcard Audits

Wasmtime maintainers provide wildcard audits for crates they author. This allows the system to trust new versions of Bytecode Alliance crates automatically if they are published by known identities.

Title: Wildcard Audit Entity Mapping
```mermaid
graph LR
    subgraph "Maintainer Identities"
        Alex["Alex Crichton<br/>github:bytecodealliance/wasmtime"]
        Nick["Nick Fitzgerald<br/>user-id: 696"]
        Bobby["Bobby Holley<br/>user-id: 73222"]
    end
    
    subgraph "Audit Record (audits.toml)"
        Wildcard["[[wildcard-audits]]"]
        Criteria["criteria = 'safe-to-deploy'"]
    end
    
    subgraph "Crates (Cargo.toml)"
        CL["cranelift-codegen"]
        WT["wasmtime"]
        ARB["arbitrary"]
    end
    
    Alex -- "trusted-publisher" --> Wildcard
    Nick -- "user-id" --> Wildcard
    Bobby -- "user-id" --> Wildcard
    
    Wildcard --> CL
    Wildcard --> WT
    Wildcard --> ARB
```

Example wildcard audit for `cranelift`:
```toml
[[wildcard-audits.cranelift]]
who = "Alex Crichton <alex@alexcrichton.com>"
criteria = "safe-to-deploy"
trusted-publisher = "github:bytecodealliance/wasmtime"
start = "2026-01-07"
end = "2027-01-08"
```
Sources: [supply-chain/audits.toml:19-25](), [supply-chain/audits.toml:4-10]()

### CI Integration

The `cargo_vet` job runs on every PR and merge queue event. A critical safety check in Wasmtime's CI is the "Version Bump Test," which ensures that if a crate version is bumped, the `cargo vet` records remain valid.

Title: cargo-vet CI Enforcement Logic
```mermaid
graph TB
    subgraph "Workflow: main.yml"
        JobVet["cargo_vet job"]
        JobFailPR["cargo_vet_failure_for_prs"]
    end

    subgraph "Execution Steps"
        RunVet["cargo vet --locked"]
        PublishScript["scripts/publish.rs"]
        BumpCheck["./publish bump-patch && cargo vet"]
    end

    JobVet --> RunVet
    RunVet --> BumpCheck
    BumpCheck --> PublishScript
    
    BumpCheck -- "Failure on PR" --> JobFailPR
    JobFailPR -- "Alert" --> Exit1["exit 1"]
```

Sources: [.github/workflows/main.yml:110-134](), [scripts/publish.rs:167-175]()

## Dependency Linting with cargo-deny

Wasmtime uses `cargo-deny` to enforce policies regarding licenses, security advisories, and duplicate dependency versions.

### Configuration

The `deny.toml` file configures the following checks:

*   **Bans**: Prevents multiple versions of the same crate from being linked, reducing binary size and avoiding subtle bugs. Exceptions are granted for specific crates like `cpufeatures` or `hashbrown` while waiting for the ecosystem to catch up [deny.toml:33-43]().
*   **Licenses**: Only allows specific permissive licenses. Wasmtime primarily uses `Apache-2.0 WITH LLVM-exception` [deny.toml:13-23]().
*   **Graph**: Targets specific architectures to ensure the dependency graph is valid for all supported Wasmtime platforms (Linux, macOS, Windows, Android) [deny.toml:4-10]().

### License Enforcement

Allowed licenses include:
*   `Apache-2.0 WITH LLVM-exception`
*   `MIT`
*   `BSD-3-Clause`
*   `ISC`
*   `Zlib`

Special clarifications are made for crates like `ring`, which has a complex combined license [deny.toml:25-30]().

Sources: [deny.toml:1-50]()

## Release and Publishing Security

The release process is managed by `scripts/publish.rs`. This script performs several security and consistency checks:

1.  **Topological Sorting**: Crates are published in an order that satisfies internal dependencies [scripts/publish.rs:18-87]().
2.  **API Stability**: Distinguishes between `PUBLIC_CRATES` (which must follow semver strictly) and internal organizational crates [scripts/publish.rs:93-132]().
3.  **C API Sync**: Automatically updates the versioning in `crates/c-api/include/wasmtime.h` during a bump to ensure the C headers match the Rust crate version [scripts/publish.rs:171-172]().

Sources: [scripts/publish.rs:18-132](), [scripts/publish.rs:167-175]()

## Summary of Security Practices

| Practice | Tooling | Enforcement |
| :--- | :--- | :--- |
| **Audit Tracking** | `cargo-vet` | `cargo_vet` CI job blocks merges if dependencies are unvetted. |
| **License Compliance** | `cargo-deny` | `cargo_deny` CI job ensures no GPL or prohibited licenses enter the tree. |
| **Version Consistency** | `cargo-deny` | Prevents "dependency hell" by banning multiple versions of core crates. |
| **Release Integrity** | `scripts/publish.rs` | Automated verification and topological publishing order. |

Sources: [.github/workflows/main.yml:86-156](), [deny.toml:1-50](), [supply-chain/config.toml:1-231]()

---

# Page: Additional Tools and Utilities

# Additional Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [cranelift/README.md](cranelift/README.md)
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
- [crates/test-programs/Cargo.toml](crates/test-programs/Cargo.toml)
- [crates/wizer/Cargo.toml](crates/wizer/Cargo.toml)
- [crates/wizer/benches/regex-bench/Cargo.toml](crates/wizer/benches/regex-bench/Cargo.toml)
- [crates/wizer/benches/regex.rs](crates/wizer/benches/regex.rs)
- [crates/wizer/benches/uap-bench/Cargo.toml](crates/wizer/benches/uap-bench/Cargo.toml)
- [crates/wizer/benches/uap.rs](crates/wizer/benches/uap.rs)
- [crates/wizer/fuzz/Cargo.toml](crates/wizer/fuzz/Cargo.toml)
- [crates/wizer/fuzz/fuzz_targets/same_result.rs](crates/wizer/fuzz/fuzz_targets/same_result.rs)
- [crates/wizer/src/component.rs](crates/wizer/src/component.rs)
- [crates/wizer/src/component/info.rs](crates/wizer/src/component/info.rs)
- [crates/wizer/src/component/rewrite.rs](crates/wizer/src/component/rewrite.rs)
- [crates/wizer/src/component/snapshot.rs](crates/wizer/src/component/snapshot.rs)
- [crates/wizer/src/component/wasmtime.rs](crates/wizer/src/component/wasmtime.rs)
- [crates/wizer/src/info.rs](crates/wizer/src/info.rs)
- [crates/wizer/src/instrument.rs](crates/wizer/src/instrument.rs)
- [crates/wizer/src/lib.rs](crates/wizer/src/lib.rs)
- [crates/wizer/src/parse.rs](crates/wizer/src/parse.rs)
- [crates/wizer/src/rewrite.rs](crates/wizer/src/rewrite.rs)
- [crates/wizer/src/snapshot.rs](crates/wizer/src/snapshot.rs)
- [crates/wizer/src/wasmtime.rs](crates/wizer/src/wasmtime.rs)
- [crates/wizer/tests/all/component.rs](crates/wizer/tests/all/component.rs)
- [docs/contributing-building.md](docs/contributing-building.md)
- [docs/contributing-cross-compiling.md](docs/contributing-cross-compiling.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/README.md](examples/README.md)
- [examples/multi.cc](examples/multi.cc)
- [examples/multimemory.c](examples/multimemory.c)
- [examples/multimemory.cc](examples/multimemory.cc)
- [examples/serialize.cc](examples/serialize.cc)
- [examples/threads.cc](examples/threads.cc)
- [examples/wasip1/main.cc](examples/wasip1/main.cc)
- [src/commands/explore.rs](src/commands/explore.rs)
- [src/commands/wizer.rs](src/commands/wizer.rs)

</details>



This page documents supplementary tools in the Wasmtime repository that support WebAssembly development, optimization, and embedding workflows.

The primary tools and interfaces covered here are:

1.  **Wizer** — A WebAssembly pre-initializer that executes initialization code ahead-of-time to reduce startup latency.
2.  **Cranelift CLI Tools** — Command-line utilities for working with Cranelift IR, primarily `clif-util`.
3.  **C and C++ API** — The `wasmtime.h` interface for embedding Wasmtime in non-Rust applications.
4.  **Embedding Examples** — A collection of patterns and templates for various embedding scenarios.

---

## Wizer Pre-initializer

Wizer is a WebAssembly pre-initialization tool that executes a module's initialization function ahead-of-time, snapshots the resulting state, and produces a new WebAssembly module with that state pre-baked in. This eliminates the need for expensive initialization at runtime, significantly reducing startup time for WebAssembly applications.

### Core Architecture

The Wizer workflow consists of four distinct phases: instrumentation, instantiation, snapshotting, and rewriting.

**Wizer Pre-initialization Workflow**

```mermaid
graph TB
    Input["Input Wasm Module"]
    Instrument["Wizer::instrument()<br/>Add __wizer_* exports"]
    InstModule["Instrumented Module"]
    Instantiate["instantiate()<br/>Run init_func"]
    Snapshot["Wizer::snapshot()<br/>Capture Snapshot"]
    Rewrite["Wizer::rewrite()<br/>Pre-initialized Module"]
    Output["Output Wasm Module"]
    
    Input --> Instrument
    Instrument --> InstModule
    InstModule --> Instantiate
    Instantiate --> Snapshot
    Snapshot --> Rewrite
    Rewrite --> Output
    
    subgraph "Phase 1: Instrumentation"
        Instrument
    end
    
    subgraph "Phase 2: Execution"
        Instantiate
    end
    
    subgraph "Phase 3: State Capture"
        Snapshot
    end
    
    subgraph "Phase 4: Rewriting"
        Rewrite
    end
```
Sources: [crates/wizer/src/lib.rs:1-401](), [crates/wizer/src/rewrite.rs:10-19]()

### Instrumentation and Snapshotting
The instrumentation pass adds special exports to the WebAssembly module to enable state extraction after initialization. Wizer identifies all defined mutable globals and memories, adding exports with a `__wizer_*` prefix [crates/wizer/src/instrument.rs:1-116]().

After execution, Wizer captures the state into a `Snapshot` struct:

| Component | Type | Description |
|-----------|------|-------------|
| `globals` | `Vec<(u32, SnapshotVal)>` | Global index and initialized value [crates/wizer/src/snapshot.rs:20-20]() |
| `memory_mins` | `Vec<u64>` | New minimum memory size in pages [crates/wizer/src/snapshot.rs:23-23]() |
| `data_segments` | `Vec<DataSegment>` | Non-zero memory regions [crates/wizer/src/snapshot.rs:26-26]() |

For details on the snapshotting mechanism and rewriting strategy, see [Wizer Pre-initializer](#6.1).

Sources: [crates/wizer/src/lib.rs:1-401](), [crates/wizer/src/rewrite.rs:10-19](), [crates/wizer/src/instrument.rs:1-116](), [crates/wizer/src/snapshot.rs:16-71]()

---

## Cranelift Command-Line Tools

The `clif-util` binary provides command-line access to Cranelift's compilation and testing infrastructure. It is primarily used for Cranelift development, debugging, and experimentation.

### clif-util Commands
The utility supports several subcommands for interacting with Cranelift IR (`.clif` files):

| Command | Function | Code Entity |
|---------|----------|-------------|
| `test` | Run filetests with FileCheck | `Commands::Test` [cranelift/src/clif-util.rs:19-19]() |
| `run` | Compile and execute IR | `Commands::Run` [cranelift/src/clif-util.rs:20-20]() |
| `interpret` | Execute IR via reference interpreter | `Commands::Interpret` [cranelift/src/clif-util.rs:21-21]() |
| `compile` | Compile IR to machine code | `Commands::Compile` [cranelift/src/clif-util.rs:24-24]() |

**IR Execution Pipeline**

```mermaid
graph LR
    CLIF["CLIF IR File"]
    Reader["cranelift_reader::parse_functions"]
    Compiler["filetests::TestFileCompiler"]
    JIT["cranelift_jit::JITModule"]
    Exec["Compiled Function"]

    CLIF --> Reader
    Reader --> Compiler
    Compiler --> JIT
    JIT --> Exec
```
Sources: [cranelift/README.md:1-18](), [cranelift/src/clif-util.rs:1-124](), [cranelift/filetests/src/function_runner.rs:79-126]()

For details on usage and capabilities, see [Cranelift Command-Line Tools](#6.2).

---

## C and C++ API

Wasmtime provides a comprehensive C API defined in `wasmtime.h`, which also includes the standard `wasm.h` (WebAssembly C API) and `wasi.h`. This allows Wasmtime to be embedded in applications written in C, C++, and other languages that can interface with C.

### API Structure and Mapping
The C API is a relatively thin layer over the Rust implementation. It uses a `wasmtime_context_t` pointer to interact with the `wasmtime::Store` [crates/c-api/include/wasmtime/engine.h:160-165]().

| C Type | Rust Equivalent |
|--------|-----------------|
| `wasm_engine_t` | `wasmtime::Engine` [crates/c-api/src/engine.rs:21-21]() |
| `wasmtime_store_t` | `wasmtime::Store<T>` [crates/c-api/src/lib.rs:33-33]() |
| `wasmtime_func_t` | `wasmtime::Func` [crates/c-api/include/wasmtime/func.h:222-226]() |
| `wasi_config_t` | `wasmtime_wasi::WasiCtxBuilder` [crates/c-api/src/wasi.rs:34-36]() |

### Thread Safety and Aliasing
The C API follows Rust's ownership and aliasing rules. Functions taking `const wasmtime_context_t*` are read-only and generally thread-safe for concurrent calls, while functions taking `wasmtime_context_t*` imply mutation and require exclusive access [crates/c-api/include/wasmtime/engine.h:141-147]() (referring to `wasmtime_engine_t` as an example).

**C API Build System Integration**

```mermaid
graph TD
    CMakeLists["crates/c-api/CMakeLists.txt"]
    ExternalProject["ExternalProject_Add(wasmtime-crate)"]
    CargoBuild["cargo build --package wasmtime-c-api"]
    LibWasmtime["libwasmtime.a / libwasmtime.so / wasmtime.dll"]
    TargetLinkLibs["target_link_libraries(wasmtime INTERFACE ...)"]
    Install["install(FILES ... DESTINATION ...)"]

    CMakeLists --> ExternalProject
    ExternalProject --> CargoBuild
    CargoBuild --> LibWasmtime
    LibWasmtime --> TargetLinkLibs
    LibWasmtime --> Install
```
Sources: [crates/c-api/Cargo.toml:1-72](), [crates/c-api/CMakeLists.txt:1-170](), [crates/c-api/include/wasmtime/engine.h:141-147]()

For details on the C/C++ API structure and CMake integration, see [C and C++ API](#6.3).

---

## Embedding Examples

The Wasmtime repository contains extensive examples demonstrating how to integrate the runtime into various environments. These examples serve as the primary documentation for common patterns.

### Key Patterns Covered
*   **Basic Embedding**: Simple instantiation and function calling in Rust, C, and C++. Examples include `examples/multimemory.c` and `examples/multi.cc`.
*   **WASI Integration**: Setting up `WasiCtx` to provide system access to guests [crates/c-api/src/wasi.rs:47-51](). An example is `examples/wasip1/main.cc`.
*   **Component Model**: Working with the WebAssembly Component Model and WIT interfaces.
*   **Advanced Resource Management**: Using the `ResourceLimiter` and custom memory allocators.
*   **Threading**: Demonstrations of Wasmtime's threading capabilities, such as `examples/threads.cc`.
*   **Serialization**: Examples like `examples/serialize.cc` show how to serialize compiled modules.

For a catalog of available examples and patterns, see [Embedding Examples](#6.4).

Sources: [crates/c-api/include/wasmtime/conf.h.in:105-108](), [crates/c-api/src/wasi.rs:1-115](), [examples/README.md:1-10]()

---

# Page: Wizer Pre-initializer

# Wizer Pre-initializer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wizer/Cargo.toml](crates/wizer/Cargo.toml)
- [crates/wizer/README.md](crates/wizer/README.md)
- [crates/wizer/benches/regex-bench/Cargo.toml](crates/wizer/benches/regex-bench/Cargo.toml)
- [crates/wizer/benches/regex.rs](crates/wizer/benches/regex.rs)
- [crates/wizer/benches/uap-bench/Cargo.toml](crates/wizer/benches/uap-bench/Cargo.toml)
- [crates/wizer/benches/uap.rs](crates/wizer/benches/uap.rs)
- [crates/wizer/fuzz/Cargo.toml](crates/wizer/fuzz/Cargo.toml)
- [crates/wizer/fuzz/fuzz_targets/same_result.rs](crates/wizer/fuzz/fuzz_targets/same_result.rs)
- [crates/wizer/src/component.rs](crates/wizer/src/component.rs)
- [crates/wizer/src/component/info.rs](crates/wizer/src/component/info.rs)
- [crates/wizer/src/component/rewrite.rs](crates/wizer/src/component/rewrite.rs)
- [crates/wizer/src/component/snapshot.rs](crates/wizer/src/component/snapshot.rs)
- [crates/wizer/src/component/wasmtime.rs](crates/wizer/src/component/wasmtime.rs)
- [crates/wizer/src/info.rs](crates/wizer/src/info.rs)
- [crates/wizer/src/instrument.rs](crates/wizer/src/instrument.rs)
- [crates/wizer/src/lib.rs](crates/wizer/src/lib.rs)
- [crates/wizer/src/parse.rs](crates/wizer/src/parse.rs)
- [crates/wizer/src/rewrite.rs](crates/wizer/src/rewrite.rs)
- [crates/wizer/src/snapshot.rs](crates/wizer/src/snapshot.rs)
- [crates/wizer/src/wasmtime.rs](crates/wizer/src/wasmtime.rs)
- [crates/wizer/tests/all/component.rs](crates/wizer/tests/all/component.rs)
- [docs/contributing-fuzzing.md](docs/contributing-fuzzing.md)
- [docs/contributing-implementing-wasm-proposals.md](docs/contributing-implementing-wasm-proposals.md)
- [docs/contributing-reducing-test-cases.md](docs/contributing-reducing-test-cases.md)
- [docs/examples-debugging-core-dumps.md](docs/examples-debugging-core-dumps.md)
- [docs/examples-debugging-guest.md](docs/examples-debugging-guest.md)
- [docs/examples-debugging-native-debugger.md](docs/examples-debugging-native-debugger.md)
- [docs/examples-debugging.md](docs/examples-debugging.md)
- [examples/coredump.rs](examples/coredump.rs)
- [examples/fib-debug/main.rs](examples/fib-debug/main.rs)
- [examples/gcd.rs](examples/gcd.rs)
- [examples/hello.rs](examples/hello.rs)
- [examples/memory.rs](examples/memory.rs)
- [src/commands/wizer.rs](src/commands/wizer.rs)
- [winch/codegen/src/isa/x64/address.rs](winch/codegen/src/isa/x64/address.rs)

</details>



## Purpose and Scope

Wizer is a WebAssembly pre-initialization tool that executes a module's initialization function ahead-of-time and serializes the resulting state into a new WebAssembly module. This eliminates the need to run expensive startup code during module instantiation, dramatically reducing initialization time for subsequent executions.

This document covers Wizer's architecture, processing phases, API design, and integration with Wasmtime. For information about the broader Wasmtime runtime architecture, see [Wasmtime Runtime Architecture](#2). For compilation strategies, see [Compilation System](#4).

**Sources:** [crates/wizer/src/lib.rs:1-54](), [crates/wizer/Cargo.toml:1-10]()

---

## High-Level Architecture

Wizer operates as a transformation pipeline that converts an uninitialized WebAssembly module into a pre-initialized one. The tool is structured around four main phases: parsing, instrumentation, snapshotting, and rewriting.

### Component Overview Diagram

```mermaid
graph TB
    Input["Input Wasm Module"]
    Wizer["Wizer Struct<br/>(Configuration)"]
    
    subgraph "Processing Pipeline"
        Parse["parse::parse()<br/>ModuleContext"]
        Instrument["instrument::instrument()<br/>Add __wizer_* exports"]
        Execute["Execute init function<br/>(External runtime)"]
        Snapshot["snapshot::snapshot()<br/>Capture state"]
        Rewrite["rewrite()<br/>Produce final module"]
    end
    
    Output["Pre-initialized Wasm Module"]
    
    Input --> Parse
    Wizer --> Parse
    Parse --> Instrument
    Instrument --> Execute
    Execute --> Snapshot
    Snapshot --> Rewrite
    Rewrite --> Output
    
    Parse -.creates.-> ModuleContext["ModuleContext<br/>raw_sections<br/>globals<br/>memories<br/>exports"]
    Snapshot -.creates.-> SnapshotData["Snapshot<br/>globals: Vec<u32, SnapshotVal><br/>memory_mins: Vec<u64><br/>data_segments: Vec<DataSegment>"]
```

**Sources:** [crates/wizer/src/lib.rs:187-243](), [crates/wizer/src/parse.rs:6-46](), [crates/wizer/src/instrument.rs:61-115](), [crates/wizer/src/snapshot.rs:60-71](), [crates/wizer/src/rewrite.rs:9-214]()

---

## Core Data Structures

### Wizer Configuration

The `Wizer` struct serves as both the configuration and orchestration point for the pre-initialization process.

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `init_func` | `String` | `"wizer-initialize"` | Name of the exported initialization function to execute |
| `func_renames` | `Vec<(String, String)>` | `[]` | Function renamings to perform (dst=src) |
| `keep_init_func` | `Option<Option<bool>>` | `None` | Whether to keep the init function in output (false by default) |

**Sources:** [crates/wizer/src/lib.rs:54-101]()

### ModuleContext

The `ModuleContext` struct tracks information about the module being processed across all phases.

| Field | Type | Purpose |
|-------|------|---------|
| `raw_sections` | `Vec<RawSection>` | Original Wasm sections for passthrough |
| `imports` | `Vec<Import>` | Module imports |
| `globals` | `Vec<GlobalType>` | All globals (imported and defined) |
| `memories` | `Vec<MemoryType>` | All memories (imported and defined) |
| `exports` | `Vec<Export>` | Original module exports |
| `defined_global_exports` | `Option<Vec<(u32, String)>>` | Instrumented global exports (`__wizer_global_N`) |
| `defined_memory_exports` | `Option<Vec<String>>` | Instrumented memory exports (`__wizer_memory_N`) |

**Sources:** [crates/wizer/src/info.rs:9-61]()

### Snapshot Structure

```mermaid
classDiagram
    class Snapshot {
        +Vec~u32,SnapshotVal~ globals
        +Vec~u64~ memory_mins
        +Vec~DataSegment~ data_segments
    }
    
    class SnapshotVal {
        <<enumeration>>
        I32(i32)
        I64(i64)
        F32(u32)
        F64(u64)
        V128(u128)
    }
    
    class DataSegment {
        +u32 memory_index
        +Vec~u8~ data
        +u64 offset
        +bool is64
    }
    
    Snapshot --> SnapshotVal
    Snapshot --> DataSegment
```

**Sources:** [crates/wizer/src/snapshot.rs:15-54]()

---

## Processing Phases

### Phase 1: Parsing

The parsing phase validates and extracts structural information from the input WebAssembly module using `wasmparser`.

```mermaid
graph LR
    Input["Input Wasm Bytes"]
    Parser["wasmparser::Parser"]
    
    subgraph "parse::parse()"
        Validate["Validate Wasm"]
        Extract["Extract Sections"]
        BuildContext["Build ModuleContext"]
    end
    
    Context["ModuleContext<br/>with raw_sections"]
    
    Input --> Parser
    Parser --> Validate
    Validate --> Extract
    Extract --> BuildContext
    BuildContext --> Context
    
    Extract -.tracks.-> Imports["imports"]
    Extract -.tracks.-> Functions["functions"]
    Extract -.tracks.-> Globals["globals"]
    Extract -.tracks.-> Memories["memories"]
    Extract -.tracks.-> Exports["exports"]
```

The parser processes each WebAssembly section and builds up index spaces for globals, memories, functions, and tables. It maintains both the raw section data (for passthrough) and structural information (for validation and instrumentation).

**Key Functions:**
- `parse::parse()` - Main entry point [crates/wizer/src/parse.rs:6-8]()
- `import_section()` - Processes imports [crates/wizer/src/parse.rs:48-65]()
- `memory_section()` - Tracks memory definitions [crates/wizer/src/parse.rs:87-95]()
- `global_section()` - Tracks global definitions [crates/wizer/src/parse.rs:97-105]()
- `export_section()` - Tracks exports [crates/wizer/src/parse.rs:107-132]()

**Sources:** [crates/wizer/src/parse.rs:1-133](), [crates/wizer/src/info.rs:63-213]()

### Phase 2: Instrumentation

The instrumentation phase adds exports for all mutable globals and defined memories under well-known `__wizer_*` names, enabling state inspection after initialization.

```mermaid
graph TB
    Input["ModuleContext<br/>with raw sections"]
    
    subgraph "instrument::instrument()"
        CopySections["Copy original sections"]
        ExportSection["Process Export Section"]
        AddExports["Add __wizer_* exports"]
    end
    
    Output["Instrumented Wasm<br/>+ ModuleContext updates"]
    
    Input --> CopySections
    CopySections --> ExportSection
    ExportSection --> AddExports
    AddExports --> Output
    
    AddExports -.generates.-> GlobalExports["__wizer_global_0<br/>__wizer_global_1<br/>..."]
    AddExports -.generates.-> MemoryExports["__wizer_memory_0<br/>__wizer_memory_1<br/>..."]
    
    Output -.updates.-> DefGlobalExports["defined_global_exports"]
    Output -.updates.-> DefMemoryExports["defined_memory_exports"]
```

**Instrumentation Strategy:**

1. **Copy Original Exports**: All original exports are preserved unchanged [crates/wizer/src/instrument.rs:76-81]()
2. **Export Mutable Globals**: Each mutable global `i` is exported as `__wizer_global_i` [crates/wizer/src/instrument.rs:86-93]()
3. **Export Memories**: Each defined memory is exported as `__wizer_memory_N` [crates/wizer/src/instrument.rs:94-98]()
4. **Track Exports**: The names are stored in `ModuleContext` for later retrieval [crates/wizer/src/instrument.rs:111-112]()

**Sources:** [crates/wizer/src/instrument.rs:1-116]()

### Phase 3: Execution (External)

After instrumentation, the module is executed by an external runtime (typically Wasmtime). This phase is not implemented within Wizer itself but is orchestrated by the caller using the `InstanceState` trait.

The initialization function is called, which may:
- Mutate global values
- Write to linear memory
- Grow memories
- Perform computations

**Important Constraints:**
- The init function **must not call imported functions** - doing so triggers a trap [crates/wizer/src/lib.rs:44-45]()
- The module **must not import globals, tables, or memories** [crates/wizer/src/lib.rs:47]()
- Table mutations are not supported (cannot be snapshotted) [crates/wizer/src/lib.rs:284-298]()
- Reference types are not supported [crates/wizer/src/lib.rs:49-53]()

**Sources:** [crates/wizer/src/lib.rs:374-400]()

### Phase 4: Snapshotting

The snapshot phase captures the initialized state by reading back the instrumented exports.

```mermaid
graph TB
    Instance["Instantiated Module<br/>(after init function)"]
    
    subgraph "snapshot::snapshot()"
        SnapshotGlobals["snapshot_globals()<br/>Read __wizer_global_*"]
        SnapshotMemories["snapshot_memories()<br/>Read __wizer_memory_*"]
        
        subgraph "Memory Processing"
            FindNonZero["Find non-zero regions<br/>(parallel per page)"]
            MergeSegments["Merge contiguous segments"]
            LimitSegments["Limit to MAX_DATA_SEGMENTS"]
        end
    end
    
    SnapshotOutput["Snapshot<br/>globals<br/>memory_mins<br/>data_segments"]
    
    Instance --> SnapshotGlobals
    Instance --> SnapshotMemories
    
    SnapshotGlobals --> SnapshotOutput
    SnapshotMemories --> FindNonZero
    FindNonZero --> MergeSegments
    MergeSegments --> LimitSegments
    LimitSegments --> SnapshotOutput
```

#### Global Snapshotting

For each mutable global tracked during instrumentation:
1. Read the value via `InstanceState::global_get()` [crates/wizer/src/snapshot.rs:83]()
2. Store as `(global_index, SnapshotVal)` tuple [crates/wizer/src/snapshot.rs:84]()

#### Memory Snapshotting

Memory snapshotting is more complex due to optimization requirements:

**Step 1: Parallel Page Analysis**

Each WebAssembly page is processed in parallel to find non-zero regions [crates/wizer/src/snapshot.rs:143-167]():
- Iterate through each page
- Find runs of non-zero bytes
- Create `DataSegmentRange` for each run

**Step 2: Segment Merging**

Adjacent or nearby segments are merged to reduce overhead [crates/wizer/src/snapshot.rs:187-210]():
- Sort segments by memory index and offset
- Merge segments within 4 bytes of each other (the minimum overhead of a separate data segment)
- Skip gaps larger than the segment overhead

**Step 3: Segment Limit Enforcement**

If the number of segments exceeds `MAX_DATA_SEGMENTS` (10,000), the smallest gaps are merged first [crates/wizer/src/snapshot.rs:249-310]():

```mermaid
graph LR
    TooMany{"> 10,000 segments?"}
    FindGaps["Find gaps between segments"]
    SortGaps["Sort by gap size"]
    MergeSmallest["Merge segments with<br/>smallest gaps"]
    
    TooMany -->|Yes| FindGaps
    FindGaps --> SortGaps
    SortGaps --> MergeSmallest
    MergeSmallest --> TooMany
    TooMany -->|No| Done["Keep segments as-is"]
```

**Sources:** [crates/wizer/src/snapshot.rs:1-311]()

### Phase 5: Rewriting

The final phase produces a new WebAssembly module with the initialized state baked in.

#### Rewrite Strategy by Section

| Section | Transformation |
|---------|----------------|
| **Memory** | Update minimum size to snapshot size [crates/wizer/src/rewrite.rs:69-81]() |
| **Global** | Replace init expressions with snapshot values [crates/wizer/src/rewrite.rs:85-125]() |
| **Export** | Remove `init_func` and `_initialize` (if WASI), apply renames [crates/wizer/src/rewrite.rs:130-158]() |
| **Start** | Remove entirely - already executed [crates/wizer/src/rewrite.rs:161-163]() |
| **Data** | Convert active segments to passive, add snapshot data segments [crates/wizer/src/rewrite.rs:176-203]() |
| **DataCount** | Update count to include snapshot segments [crates/wizer/src/rewrite.rs:167-174]() |
| **Other** | Pass through unchanged [crates/wizer/src/rewrite.rs:205-207]()

#### Data Section Transformation

```mermaid
graph LR
    subgraph "Original Module"
        ActiveSegs["Active Data Segments<br/>(applied at instantiation)"]
        PassiveSegs["Passive Data Segments"]
    end
    
    subgraph "Rewriting Process"
        ConvertActive["Convert active → passive<br/>(empty data)"]
        KeepPassive["Keep passive as-is"]
        AddSnapshot["Add snapshot data segments<br/>(active, from non-zero memory)"]
    end
    
    subgraph "Output Module"
        EmptyPassive["Empty Passive Segments<br/>(originally active)"]
        OrigPassive["Original Passive Segments"]
        SnapshotActive["Snapshot Active Segments<br/>(initialized memory)"]
    end
    
    ActiveSegs --> ConvertActive
    PassiveSegs --> KeepPassive
    
    ConvertActive --> EmptyPassive
    KeepPassive --> OrigPassive
    AddSnapshot --> SnapshotActive
```

Active data segments are converted to empty passive segments because they have already been applied during initialization [crates/wizer/src/rewrite.rs:181-189](). The actual initialized memory content is represented by new active data segments generated from the snapshot [crates/wizer/src/rewrite.rs:199-200]().

**Sources:** [crates/wizer/src/rewrite.rs:1-223]()

---

## API Design

### Two-Step API

Wizer provides both a convenient one-step API and a flexible two-step API.

#### One-Step API (Wasmtime Feature)

When the `wasmtime` feature is enabled, the `run()` method handles the entire process. This method is provided in `crates/wizer/src/wasmtime.rs` (if the feature is active).

**Sources:** [crates/wizer/src/lib.rs:14-17](), [crates/wizer/Cargo.toml:55-65]()

#### Two-Step API

For custom runtime integration, users call `instrument()` and `snapshot()` separately:

```mermaid
sequenceDiagram
    participant Caller
    participant Wizer
    participant Runtime
    
    Caller->>Wizer: instrument(wasm)
    Wizer-->>Caller: (ModuleContext, instrumented_wasm)
    
    Caller->>Runtime: instantiate(instrumented_wasm)
    Runtime-->>Caller: instance
    
    Caller->>Runtime: call init function
    Runtime-->>Caller: (execution complete)
    
    Caller->>Wizer: snapshot(context, instance)
    Wizer->>Runtime: global_get() for each global
    Wizer->>Runtime: memory_contents() for each memory
    Wizer-->>Caller: pre_initialized_wasm
```

**Sources:** [crates/wizer/src/lib.rs:187-243]()

### InstanceState Trait

The `InstanceState` trait abstracts the runtime interface for state extraction:

```rust
pub trait InstanceState {
    fn global_get(&mut self, name: &str, type_hint: ValType) 
        -> impl Future<Output = SnapshotVal> + Send;
    
    fn memory_contents(&mut self, name: &str, 
                       contents: impl FnOnce(&[u8]) + Send) 
        -> impl Future<Output = ()> + Send;
}
```

This trait allows Wizer to work with any WebAssembly runtime, not just Wasmtime.

**Sources:** [crates/wizer/src/lib.rs:374-400]()

---

## Validation and Constraints

### Pre-Initialization Validation

Before instrumentation, Wizer validates the input module to ensure it can be safely pre-initialized.

#### Unsupported Instructions

| Instruction | Reason |
|-------------|--------|
| `table.copy` | Cannot snapshot table state [crates/wizer/src/lib.rs:284-286]() |
| `table.init` | Cannot snapshot table state [crates/wizer/src/lib.rs:287-289]() |
| `table.set` | Cannot snapshot table state [crates/wizer/src/lib.rs:290-292]() |
| `table.grow` | Cannot snapshot table state [crates/wizer/src/lib.rs:293-295]() |
| `table.fill` | Cannot snapshot table state [crates/wizer/src/lib.rs:296-298]() |
| `elem.drop` | Cannot track dropped elements [crates/wizer/src/lib.rs:307-309]() |
| `data.drop` | Cannot track dropped data [crates/wizer/src/lib.rs:310-312]() |
| `struct.set` | Cannot snapshot GC references [crates/wizer/src/lib.rs:318-320]() |
| `array.set` | Cannot snapshot GC references [crates/wizer/src/lib.rs:321-323]() |
| `array.fill` | Cannot snapshot GC references [crates/wizer/src/lib.rs:324-326]() |
| `array.copy` | Cannot snapshot GC references [crates/wizer/src/lib.rs:327-329]() |
| `array.init_data` | Cannot snapshot GC references [crates/wizer/src/lib.rs:330-332]() |
| `array.init_elem` | Cannot snapshot GC references [crates/wizer/src/lib.rs:333-335]() |

#### Unsupported Import Types

Wizer rejects modules that import:
- **Globals**: Cannot be pre-initialized [crates/wizer/src/lib.rs:201-204]()
- **Tables**: Cannot be pre-initialized [crates/wizer/src/lib.rs:205-207]()
- **Memories**: Cannot be pre-initialized [crates/wizer/src/lib.rs:208-210]()
- **Functions**: Can be imported, but init function must not call them

#### Reserved Namespace

Modules must not define exports or imports starting with `__wizer_` as this namespace is reserved for instrumentation [crates/wizer/src/parse.rs:56-60](), [crates/wizer/src/parse.rs:114-117]().

**Sources:** [crates/wizer/src/lib.rs:259-364](), [crates/wizer/src/parse.rs:48-132]()

---

## Integration with Wasmtime

When compiled with the `wasmtime` feature, Wizer provides a default implementation of the `InstanceState` trait for Wasmtime's `Instance` type.

### Wasmtime-Specific Implementation

The Wasmtime integration handles:
- **Global Access**: Uses `Instance::get_global()` and `Global::get()` APIs
- **Memory Access**: Uses `Instance::get_memory()` and `Memory::data()` APIs  
- **Asynchronous Execution**: Supports both sync and async instantiation patterns

**Sources:** [crates/wizer/Cargo.toml:54-64]()

---

## Function Renaming Feature

Wizer supports renaming function exports in the output module, which is useful for replacing entry points after initialization.

### Rename Specification

Renames are specified as `destination=source` pairs:
- **Source**: The existing export name to rename from
- **Destination**: The new export name (overwrites any existing export with that name)

**Validation Rules:**
1. No duplicate source names [crates/wizer/src/lib.rs:136-138]()
2. No duplicate destination names [crates/wizer/src/lib.rs:133-135]()
3. Destinations are removed from the output before renaming [crates/wizer/src/rewrite.rs:141-147]()

**Example Use Case**: Replace `_start` with an alternate entry point after initialization.

**Sources:** [crates/wizer/src/lib.rs:65-89](), [crates/wizer/src/lib.rs:122-145](), [crates/wizer/src/rewrite.rs:127-158]()

---

## Performance Considerations

### Parallelization

Wizer uses `rayon` for parallel processing (when the `rayon` feature is enabled):

**Memory Scanning**: Each WebAssembly page is scanned in parallel to find non-zero regions [crates/wizer/src/snapshot.rs:143]()

**Platform Support**: The `rayon` feature must be disabled for single-threaded targets like `wasm32-unknown-unknown` [crates/wizer/Cargo.toml:48-49]()

### Memory Efficiency

**Segment Merging**: Reduces the number of data segments by merging nearby regions, trading slight memory overhead for better instantiation performance [crates/wizer/src/snapshot.rs:187-210]()

**Segment Limits**: Enforces a maximum of 10,000 data segments to avoid engine limits [crates/wizer/src/snapshot.rs:13]()

**Zero Byte Elision**: Only non-zero memory regions are included in data segments, minimizing output size [crates/wizer/src/snapshot.rs:148-159]()

### Benchmark Results

The repository includes benchmarks demonstrating Wizer's performance impact:

**Regex Benchmark**: [crates/wizer/benches/regex.rs]()
- Measures pre-compilation of regex patterns

**UAP Benchmark**: [crates/wizer/benches/uap.rs]()  
- Measures user-agent parser initialization

Both benchmarks compare "control" (no Wizer) vs "wizer" (pre-initialized) versions.

**Sources:** [crates/wizer/src/snapshot.rs:1-311](), [crates/wizer/benches/regex.rs:1-79](), [crates/wizer/benches/uap.rs:1-95]()

---

## Testing Strategy

### Differential Fuzzing

The primary testing approach is differential fuzzing, which verifies that Wizer produces semantically equivalent modules.

```mermaid
graph TB
    Input["Generated Wasm Module<br/>(wasm-smith)"]
    
    subgraph "Path A: Without Wizer"
        InstA["Instantiate original"]
        InitA["Call init function"]
        MainA["Call main function"]
        ResultA["Result A + State A"]
    end
    
    subgraph "Path B: With Wizer"
        Wizer["Wizer pre-initialization"]
        InstB["Instantiate snapshot"]
        MainB["Call main function"]
        ResultB["Result B + State B"]
    end
    
    Compare["Assert Equal<br/>- Function results<br/>- Global values<br/>- Memory contents"]
    
    Input --> InstA
    Input --> Wizer
    
    InstA --> InitA
    InitA --> MainA
    MainA --> ResultA
    
    Wizer --> InstB
    InstB --> MainB
    MainB --> ResultB
    
    ResultA --> Compare
    ResultB --> Compare
```

**Test Algorithm** [crates/wizer/fuzz/fuzz_targets/same_result.rs:1-238]():

1. Generate random Wasm module with `wasm-smith`
2. For each candidate init function:
   - Pre-initialize with Wizer
   - For each candidate main function:
     - Execute both paths (with and without Wizer)
     - Compare function results (or trap behavior)
     - Compare all global values
     - Compare all memory contents

**Fuzzing Configuration**:
- Max 10 memories, each 2 pages maximum [crates/wizer/fuzz/fuzz_targets/same_result.rs:35-41]()
- Reference types and bulk memory disabled [crates/wizer/fuzz/fuzz_targets/same_result.rs:60-61]()
- No imports allowed [crates/wizer/fuzz/fuzz_targets/same_result.rs:63-65]()
- Fuel-based termination for determinism [crates/wizer/fuzz/fuzz_targets/same_result.rs:27]()

**Sources:** [crates/wizer/fuzz/fuzz_targets/same_result.rs:1-238](), [crates/wizer/fuzz/Cargo.toml:1-28]()

---

## Component Model Support

When compiled with the `component-model` feature, Wizer can pre-initialize WebAssembly components in addition to core modules.

**Feature Flag**: `component-model = ['wasmtime/component-model']` [crates/wizer/Cargo.toml:67]()

The component model implementation is located in a separate module [crates/wizer/src/lib.rs:18-21]().

**Sources:** [crates/wizer/Cargo.toml:66-67](), [crates/wizer/src/lib.rs:18-21]()

---

## Summary

Wizer transforms WebAssembly modules through a five-phase pipeline:

1. **Parse**: Extract module structure and validate constraints
2. **Instrument**: Add `__wizer_*` exports for state inspection
3. **Execute**: Run initialization function (external runtime)
4. **Snapshot**: Capture global and memory state in parallel
5. **Rewrite**: Produce output module with baked-in state

The tool provides both high-level (Wasmtime-integrated) and low-level (trait-based) APIs, supports function renaming, and uses differential fuzzing to ensure correctness. By pre-computing expensive initialization, Wizer enables near-instantaneous module startup for subsequent executions.

---

# Page: Cranelift Command-Line Tools

# Cranelift Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/filetests/src/concurrent.rs](cranelift/filetests/src/concurrent.rs)
- [cranelift/filetests/src/function_runner.rs](cranelift/filetests/src/function_runner.rs)
- [cranelift/filetests/src/lib.rs](cranelift/filetests/src/lib.rs)
- [cranelift/filetests/src/runner.rs](cranelift/filetests/src/runner.rs)
- [cranelift/filetests/src/runone.rs](cranelift/filetests/src/runone.rs)
- [cranelift/filetests/src/subtest.rs](cranelift/filetests/src/subtest.rs)
- [cranelift/filetests/src/test_optimize.rs](cranelift/filetests/src/test_optimize.rs)
- [cranelift/filetests/src/test_run.rs](cranelift/filetests/src/test_run.rs)
- [cranelift/filetests/src/test_unwind.rs](cranelift/filetests/src/test_unwind.rs)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/reader/src/error.rs](cranelift/reader/src/error.rs)
- [cranelift/reader/src/isaspec.rs](cranelift/reader/src/isaspec.rs)
- [cranelift/reader/src/lib.rs](cranelift/reader/src/lib.rs)
- [cranelift/reader/src/run_command.rs](cranelift/reader/src/run_command.rs)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/src/cat.rs](cranelift/src/cat.rs)
- [cranelift/src/clif-util.rs](cranelift/src/clif-util.rs)
- [cranelift/src/interpret.rs](cranelift/src/interpret.rs)
- [cranelift/src/print_cfg.rs](cranelift/src/print_cfg.rs)
- [cranelift/src/run.rs](cranelift/src/run.rs)
- [cranelift/src/souper_harvest.rs](cranelift/src/souper_harvest.rs)
- [cranelift/src/utils.rs](cranelift/src/utils.rs)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)

</details>



## Purpose and Scope

This document describes the command-line tools provided for Cranelift compiler development and testing. The primary tool is `clif-util`, which serves as a Swiss Army knife for working with Cranelift IR, testing compilation, analyzing generated code, and running verification workflows. These tools are essential for Cranelift developers but are separate from the end-user Wasmtime CLI.

The tools facilitate the execution of `.clif` files, which contain Cranelift Intermediate Representation (IR) and specialized test commands.

Sources: [cranelift/Cargo.toml:5-5]()

---

## Overview of clif-util

`clif-util` is the primary command-line utility for Cranelift development. It provides a unified interface for compiling Cranelift IR, running filetests, disassembling generated code, and debugging compilation issues.

### Command Dispatcher

The tool is organized as a set of subcommands defined in the `Commands` enum in [cranelift/src/clif-util.rs:18-32]().

| Subcommand | Implementation | Purpose |
|------------|----------------|---------|
| `test` | `cranelift_filetests::run` | Run the main filetest suite for `.clif` files [cranelift/src/clif-util.rs:96-104]() |
| `run` | `run::run` | Compile and execute IR on the host [cranelift/src/clif-util.rs:81-81]() |
| `interpret`| `interpret::run` | Execute IR using the Cranelift interpreter [cranelift/src/clif-util.rs:82-82]() |
| `compile` | `compile::run` | Compile IR to machine code and print results [cranelift/src/clif-util.rs:84-84]() |
| `cat` | `cat::run` | Parse and re-print CLIF files (canonicalization) [cranelift/src/clif-util.rs:80-80]() |
| `print-cfg`| `print_cfg::run` | Generate GraphViz DOT files of the Control Flow Graph [cranelift/src/clif-util.rs:83-83]() |
| `bugpoint` | `bugpoint::run` | Reduce crashing CLIF files to minimal test cases [cranelift/src/clif-util.rs:85-85]() |
| `pass` | `cranelift_filetests::run_passes` | Run specific compiler passes on a file [cranelift/src/clif-util.rs:106-112]() |
| `souper-harvest` | `souper_harvest::run` | Extract Souper patterns from IR (feature-gated) [cranelift/src/clif-util.rs:88-93]() |

Sources: [cranelift/src/clif-util.rs:1-118]()

---

## Tool Architecture

```mermaid
graph TB
    subgraph "clif-util (Binary)"
        Main["clif-util.rs<br/>main()"]
        Cmds["Commands Enum<br/>(Clap Parser)"]
    end
    
    subgraph "Cranelift Crates"
        Reader["cranelift-reader<br/>parse_test()"]
        Codegen["cranelift-codegen<br/>Context::compile()"]
        Filetests["cranelift-filetests<br/>TestRunner"]
        Native["cranelift-native<br/>builder_with_options()"]
        JIT["cranelift-jit<br/>JITModule"]
        Interpreter["cranelift-interpreter<br/>Interpreter"]
    end

    subgraph "Subcommand Logic"
        RunMod["run.rs<br/>Native Execution"]
        InterpretMod["interpret.rs<br/>IR Interpretation"]
        CatMod["cat.rs<br/>IR Canonicalization"]
        PrintCfgMod["print_cfg.rs<br/>CFG Visualization"]
        CompileMod["compile.rs<br/>Machine Code Generation"]
        PassMod["PassOptions<br/>Specific Pass Execution"]
        BugMod["bugpoint.rs<br/>IR Reduction"]
        SouperHarvestMod["souper_harvest.rs<br/>Souper Pattern Extraction"]
    end

    Main --> Cmds
    Cmds --> RunMod
    Cmds --> InterpretMod
    Cmds --> CatMod
    Cmds --> PrintCfgMod
    Cmds --> CompileMod
    Cmds --> PassMod
    Cmds --> BugMod
    Cmds --> SouperHarvestMod
    Cmds --> Filetests

    RunMod --> Reader
    RunMod --> Native
    RunMod --> JIT
    
    InterpretMod --> Reader
    InterpretMod --> Interpreter

    CatMod --> Reader

    PrintCfgMod --> Reader
    PrintCfgMod --> Codegen

    CompileMod --> Reader
    CompileMod --> Codegen

    PassMod --> Reader
    PassMod --> Codegen
    PassMod --> Filetests

    BugMod --> Reader
    BugMod --> Codegen
    
    SouperHarvestMod --> Reader
    SouperHarvestMod --> Codegen

    Filetests --> Reader
    Filetests --> Codegen
    Filetests --> JIT
    Filetests --> Interpreter
    Filetests --> Native
```

**Diagram: clif-util Architecture and Code Entities**

The `clif-util` binary acts as a thin wrapper around specialized modules and library crates. It uses `cranelift-reader` to ingest IR and `cranelift-codegen` for the heavy lifting of compilation and analysis. `cranelift-filetests` provides the core testing infrastructure.

Sources: [cranelift/src/clif-util.rs:1-32](), [cranelift/src/run.rs:83-92](), [cranelift/src/bugpoint.rs:39-61](), [cranelift/Cargo.toml:20-50]()

---

## Specialized Development Tools

### Bugpoint: IR Reduction

The `bugpoint` subcommand is a critical tool for compiler developers. When a specific CLIF file causes a panic in the compiler, `bugpoint` attempts to find a minimal version of that file that still triggers the same crash.

It uses a `Mutator` trait to apply various reduction strategies [cranelift/src/bugpoint.rs:96-103]():
- **RemoveInst**: Deletes instructions from blocks [cranelift/src/bugpoint.rs:106-140]().
- **ReplaceInstWithConst**: Replaces complex instructions with simple constants to break dependencies [cranelift/src/bugpoint.rs:143-164]().

Sources: [cranelift/src/bugpoint.rs:1-164]()

### Run: Native JIT Execution

The `run` subcommand compiles CLIF functions to native machine code in memory and executes them. It uses the `TestFileCompiler` from the `cranelift-filetests` crate to manage the JIT environment.

```mermaid
graph TD
    subgraph "Execution Data Flow"
        File[".clif file"]
        Parsed["cranelift_reader::parse_functions()"]
        Compiler["cranelift_filetests::function_runner::TestFileCompiler"]
        JITModule["cranelift_jit::JITModule"]
        DefinedFunction["cranelift_filetests::function_runner::DefinedFunction"]
        Trampoline["Function Trampoline (raw pointer)"]
    end

    File -- "read and parse" --> Parsed
    Parsed -- "TestFileCompiler::add_functions()" --> Compiler
    Compiler -- "TestFileCompiler::compile()" --> JITModule
    JITModule -- "get_trampoline()" --> Trampoline
    Trampoline -- "call(DataValue)" --> Result["Vec<DataValue>"]
```

**Diagram: Data Flow for 'clif-util run'**

The execution process relies on `TestFileCompiler::new(isa)` [cranelift/filetests/src/function_runner.rs:100]() which initializes a `JITModule` [cranelift/filetests/src/function_runner.rs:117](). Functions are then called via a trampoline that handles the transition from host code to the JIT-compiled function [cranelift/filetests/src/function_runner.rs:52-57](). The `TestFileCompiler` manages `DefinedFunction` entries to track declared and defined functions, including their `UserExternalName` and `FuncId` within the JIT module [cranelift/filetests/src/function_runner.rs:32-48]().

Sources: [cranelift/src/run.rs:82-105](), [cranelift/filetests/src/function_runner.rs:79-126](), [cranelift/filetests/src/function_runner.rs:32-48]()

---

## Filetest System Integration

The `clif-util test` command invokes the `TestRunner` from `cranelift-filetests`. This system parses "commands" embedded in CLIF comments (e.g., `; test run`, `; test compile`).

### Subtest Dispatch
The `new_subtest` function in `cranelift-filetests` maps string commands to trait implementations [cranelift/filetests/src/lib.rs:87-104]():

| Command | Implementation |
|---------|----------------|
| `run` | `test_run::subtest` |
| `compile` | `test_compile::subtest` |
| `optimize`| `test_optimize::subtest`|
| `unwind` | `test_unwind::subtest` |
| `interpret`| `test_interpret::subtest`|

### Test Execution Loop
1. **Discovery**: `iterate_files` recursively finds `.clif` files [cranelift/src/utils.rs:28-48]().
2. **Parsing**: `parse_test` extracts the IR and the test commands [cranelift/filetests/src/runone.rs:40-54]().
3. **Verification**: Before running tests, the `verify_function` utility ensures the IR is well-formed [cranelift/filetests/src/runone.rs:102-109]().
4. **Execution**: The `SubTest::run` or `SubTest::run_target` method is called for each command [cranelift/filetests/src/runone.rs:95]().

Sources: [cranelift/filetests/src/lib.rs:34-56](), [cranelift/filetests/src/runone.rs:19-109](), [cranelift/src/utils.rs:28-48]()

---

## Support for Optimization Research

### Souper Harvesting
When the `souper-harvest` feature is enabled (e.g., via `clif-util`'s `souper-harvest` feature [cranelift/Cargo.toml:62-62]()), `clif-util` can extract "left-hand side" (LHS) patterns from Cranelift IR. These patterns are formatted for the **Souper** superoptimizer to find missing optimizations.

The tool uses `rayon` to parallelize the harvesting process across multiple input files [cranelift/src/souper_harvest.rs:102-111](). It optimizes the function using the standard Cranelift pipeline before harvesting to ensure it captures patterns that remain after basic optimizations [cranelift/src/souper_harvest.rs:118-122]().

Sources: [cranelift/src/souper_harvest.rs:1-135](), [cranelift/Cargo.toml:62-62]()

### CFG Visualization
The `print-cfg` tool uses the `CFGPrinter` to output a GraphViz-compatible string [cranelift/src/print_cfg.rs:39](). This is invaluable for visualizing complex control flow transformations and block layouts.

Sources: [cranelift/src/print_cfg.rs:31-43]()

---

## ISA and Target Management

The tools provide flexible target specification through `parse_sets_and_triple` [cranelift/reader/src/lib.rs:49]().
- **Host Detection**: `cranelift-native` is used to detect the current machine's capabilities [cranelift/src/run.rs:108-109](). The `builder_with_options` function in `cranelift-native` helps construct a `TargetIsa` for the host [cranelift/native/Cargo.toml:1-17]().
- **Triple Support**: Users can specify a target triple (e.g., `x86_64-unknown-linux-gnu`) and individual CPU features (e.g., `has_avx`) via command line flags [cranelift/reader/src/lib.rs:70-99]().

Sources: [cranelift/reader/src/lib.rs:49-106](), [cranelift/src/run.rs:108-126](), [cranelift/native/Cargo.toml:1-17]()

---

# Page: C and C++ API

# C and C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/c-api/clangformat.sh](crates/c-api/clangformat.sh)
- [crates/c-api/include/doc-wasm.h](crates/c-api/include/doc-wasm.h)
- [crates/c-api/include/wasi.h](crates/c-api/include/wasi.h)
- [crates/c-api/include/wasmtime.h](crates/c-api/include/wasmtime.h)
- [crates/c-api/include/wasmtime.hh](crates/c-api/include/wasmtime.hh)
- [crates/c-api/include/wasmtime/async.h](crates/c-api/include/wasmtime/async.h)
- [crates/c-api/include/wasmtime/component/component.hh](crates/c-api/include/wasmtime/component/component.hh)
- [crates/c-api/include/wasmtime/config.h](crates/c-api/include/wasmtime/config.h)
- [crates/c-api/include/wasmtime/config.hh](crates/c-api/include/wasmtime/config.hh)
- [crates/c-api/include/wasmtime/engine.hh](crates/c-api/include/wasmtime/engine.hh)
- [crates/c-api/include/wasmtime/error.h](crates/c-api/include/wasmtime/error.h)
- [crates/c-api/include/wasmtime/error.hh](crates/c-api/include/wasmtime/error.hh)
- [crates/c-api/include/wasmtime/extern.hh](crates/c-api/include/wasmtime/extern.hh)
- [crates/c-api/include/wasmtime/extern_declare.hh](crates/c-api/include/wasmtime/extern_declare.hh)
- [crates/c-api/include/wasmtime/func.hh](crates/c-api/include/wasmtime/func.hh)
- [crates/c-api/include/wasmtime/global.hh](crates/c-api/include/wasmtime/global.hh)
- [crates/c-api/include/wasmtime/helpers.hh](crates/c-api/include/wasmtime/helpers.hh)
- [crates/c-api/include/wasmtime/instance.hh](crates/c-api/include/wasmtime/instance.hh)
- [crates/c-api/include/wasmtime/linker.hh](crates/c-api/include/wasmtime/linker.hh)
- [crates/c-api/include/wasmtime/memory.hh](crates/c-api/include/wasmtime/memory.hh)
- [crates/c-api/include/wasmtime/module.h](crates/c-api/include/wasmtime/module.h)
- [crates/c-api/include/wasmtime/module.hh](crates/c-api/include/wasmtime/module.hh)
- [crates/c-api/include/wasmtime/store.h](crates/c-api/include/wasmtime/store.h)
- [crates/c-api/include/wasmtime/store.hh](crates/c-api/include/wasmtime/store.hh)
- [crates/c-api/include/wasmtime/table.hh](crates/c-api/include/wasmtime/table.hh)
- [crates/c-api/include/wasmtime/trap.h](crates/c-api/include/wasmtime/trap.h)
- [crates/c-api/include/wasmtime/types/export.hh](crates/c-api/include/wasmtime/types/export.hh)
- [crates/c-api/include/wasmtime/types/global.hh](crates/c-api/include/wasmtime/types/global.hh)
- [crates/c-api/include/wasmtime/types/import.hh](crates/c-api/include/wasmtime/types/import.hh)
- [crates/c-api/include/wasmtime/types/memory.hh](crates/c-api/include/wasmtime/types/memory.hh)
- [crates/c-api/include/wasmtime/types/table.hh](crates/c-api/include/wasmtime/types/table.hh)
- [crates/c-api/include/wasmtime/val.h](crates/c-api/include/wasmtime/val.h)
- [crates/c-api/include/wasmtime/val.hh](crates/c-api/include/wasmtime/val.hh)
- [crates/c-api/include/wasmtime/wasi.hh](crates/c-api/include/wasmtime/wasi.hh)
- [crates/c-api/src/async.rs](crates/c-api/src/async.rs)
- [crates/c-api/src/config.rs](crates/c-api/src/config.rs)
- [crates/c-api/src/error.rs](crates/c-api/src/error.rs)
- [crates/c-api/src/extern.rs](crates/c-api/src/extern.rs)
- [crates/c-api/src/func.rs](crates/c-api/src/func.rs)
- [crates/c-api/src/global.rs](crates/c-api/src/global.rs)
- [crates/c-api/src/instance.rs](crates/c-api/src/instance.rs)
- [crates/c-api/src/lib.rs](crates/c-api/src/lib.rs)
- [crates/c-api/src/linker.rs](crates/c-api/src/linker.rs)
- [crates/c-api/src/memory.rs](crates/c-api/src/memory.rs)
- [crates/c-api/src/module.rs](crates/c-api/src/module.rs)
- [crates/c-api/src/ref.rs](crates/c-api/src/ref.rs)
- [crates/c-api/src/store.rs](crates/c-api/src/store.rs)
- [crates/c-api/src/table.rs](crates/c-api/src/table.rs)
- [crates/c-api/src/trap.rs](crates/c-api/src/trap.rs)
- [crates/c-api/src/val.rs](crates/c-api/src/val.rs)
- [crates/c-api/src/wasi.rs](crates/c-api/src/wasi.rs)
- [crates/c-api/tests/CMakeLists.txt](crates/c-api/tests/CMakeLists.txt)
- [crates/c-api/tests/config.cc](crates/c-api/tests/config.cc)
- [crates/c-api/tests/error.cc](crates/c-api/tests/error.cc)
- [crates/c-api/tests/func.cc](crates/c-api/tests/func.cc)
- [crates/c-api/tests/global.cc](crates/c-api/tests/global.cc)
- [crates/c-api/tests/instance.cc](crates/c-api/tests/instance.cc)
- [crates/c-api/tests/linker.cc](crates/c-api/tests/linker.cc)
- [crates/c-api/tests/memory.cc](crates/c-api/tests/memory.cc)
- [crates/c-api/tests/memory_type.cc](crates/c-api/tests/memory_type.cc)
- [crates/c-api/tests/simple.cc](crates/c-api/tests/simple.cc)
- [crates/c-api/tests/store.cc](crates/c-api/tests/store.cc)
- [crates/c-api/tests/table.cc](crates/c-api/tests/table.cc)
- [crates/c-api/tests/val.cc](crates/c-api/tests/val.cc)
- [crates/c-api/tests/wasi.cc](crates/c-api/tests/wasi.cc)
- [crates/environ/src/trap_encoding.rs](crates/environ/src/trap_encoding.rs)
- [crates/jit-debug/build.rs](crates/jit-debug/build.rs)
- [crates/jit-debug/gdbjit.c](crates/jit-debug/gdbjit.c)
- [crates/wasmtime/src/compile/code_builder/compile_time_builtins.rs](crates/wasmtime/src/compile/code_builder/compile_time_builtins.rs)
- [crates/wasmtime/src/runtime/stack.rs](crates/wasmtime/src/runtime/stack.rs)
- [crates/wasmtime/src/runtime/vm/helpers.c](crates/wasmtime/src/runtime/vm/helpers.c)
- [examples/anyref.cc](examples/anyref.cc)
- [examples/externref.cc](examples/externref.cc)
- [tests/all/compile_time_builtins.rs](tests/all/compile_time_builtins.rs)
- [tests/all/fuel.rs](tests/all/fuel.rs)
- [tests/all/fuel.wast](tests/all/fuel.wast)
- [tests/all/stack_creator.rs](tests/all/stack_creator.rs)

</details>



Wasmtime provides a C and C++ embedding API that allows developers to integrate the WebAssembly runtime into non-Rust applications. This API is primarily implemented as a thin wrapper around the core Rust `wasmtime` crate, exposing its functionality through a C-compatible interface.

The API is divided into three main layers:
1.  **Standard C API (`wasm.h`)**: An implementation of the [WebAssembly C API](https://github.com/WebAssembly/wasm-c-api) standard.
2.  **Wasmtime Extensions (`wasmtime.h`)**: Wasmtime-specific features not covered by the standard (e.g., fuel consumption, epoch interruption, and advanced configuration) [crates/c-api/include/wasmtime.h:121-127]().
3.  **C++ Wrapper (`wasmtime.hh`)**: A header-only C++11 (or later) wrapper that provides a more idiomatic C++ experience using RAII and standard containers [crates/c-api/include/wasmtime.h:11-13]().

## Architecture and Implementation

The C API is implemented in the `wasmtime-c-api` crate [crates/c-api/src/lib.rs:1-2](). It uses Rust's FFI capabilities to expose internal types. Most C types are opaque pointers to boxed Rust structures or transparent wrappers around Rust types.

### Data Mapping and Ownership
The API uses a specific naming convention and ownership model to bridge the gap between Rust's ownership and C's manual memory management:
*   **`_new` functions**: Return a `Box<T>` converted to a raw pointer. The caller owns this memory.
*   **`_delete` functions**: Take a raw pointer and reconstruct the `Box<T>` to drop it, freeing the memory [crates/c-api/src/val.rs:150-152]().
*   **`wasmtime_context_t`**: Acts as a view into a `wasmtime_store_t`. Most operations requiring mutation take a non-const pointer to the context [crates/c-api/include/wasmtime.h:129-150]().

### Mapping Rust Entities to C
The following diagram illustrates how core Rust entities are exposed through the C API.

**Entity Relationship: Rust to C API Mapping**
```mermaid
graph TD
    subgraph "Rust (wasmtime crate)"
        R_Config["Config"]
        R_Engine["Engine"]
        R_Store["Store<T>"]
        R_Instance["Instance"]
        R_Func["Func"]
    end

    subgraph "C API (wasmtime-c-api)"
        C_Config["wasm_config_t"]
        C_Engine["wasm_engine_t"]
        C_Store["wasmtime_store_t"]
        C_Context["wasmtime_context_t"]
        C_Instance["wasmtime_instance_t"]
        C_Func["wasmtime_func_t"]
    end

    R_Config -->|wrapped by| C_Config
    R_Engine -->|wrapped by| C_Engine
    R_Store -->|wrapped by| C_Store
    C_Store -->|provides| C_Context
    R_Instance -->|referenced by| C_Instance
    R_Func -->|referenced by| C_Func
```
**Sources:** [crates/c-api/src/config.rs:19-21](), [crates/c-api/src/func.rs:22-24](), [crates/c-api/src/store.rs:77-79]()

## Build System and Integration

The C API can be built from source using Cargo or integrated via CMake.

### CMake Integration
Wasmtime provides `CMakeLists.txt` files to simplify linking. When used as a subproject, it defines the `wasmtime` target which handles header paths and library linking [crates/c-api/include/wasmtime.h:40-46](). The `WASMTIME_ALWAYS_INSTALL` variable can be used to force installation of headers and static libraries even when used as a subproject [crates/c-api/include/wasmtime.h:50-54]().

**C API Build and Linkage Flow**
```mermaid
graph LR
    Source["C/C++ Source"] -->|#include| Headers["wasmtime.h / wasmtime.hh"]
    Headers -->|defines| API["C API Surface"]
    
    subgraph "Build Process"
        Cargo["cargo build --release -p wasmtime-c-api"] -->|produces| Lib["libwasmtime.a / wasmtime.dll"]
        CMake["CMakeLists.txt"] -->|links| Lib
    end
    
    API --> Linker["System Linker"]
    Lib --> Linker
    Linker --> Bin["Final Executable"]
```
**Sources:** [crates/c-api/include/wasmtime.h:35-59](), [crates/c-api/include/wasmtime.h:78-80](), [crates/c-api/tests/CMakeLists.txt:12-16]()

### Compilation Features
The C API supports conditional compilation based on Rust features. For example, WASI, Async support, and the Component Model can be toggled via Cargo features [crates/c-api/src/lib.rs:59-108](). These features are often reflected in the headers via `#ifdef WASMTIME_FEATURE_...` guards [crates/c-api/include/wasmtime/config.h:184-193]().

## Key Components

### Configuration and Engine
The `wasm_config_t` is used to set up the `wasm_engine_t`. Wasmtime extensions allow configuring:
*   **Compiler Strategy**: Auto, Cranelift, or Winch [crates/c-api/src/config.rs:27-31](). This is set via `wasmtime_config_strategy_set` [crates/c-api/src/config.rs:171-180]().
*   **Optimization Level**: None, Speed, or SpeedAndSize [crates/c-api/src/config.rs:35-39](). This is set via `wasmtime_config_cranelift_opt_level_set` [crates/c-api/src/config.rs:209-218]().
*   **Resource Limits**: Max stack size and fuel consumption [crates/c-api/src/config.rs:70-82](). Fuel consumption is enabled with `wasmtime_config_consume_fuel_set` [crates/c-api/src/config.rs:70-72]().
*   **Profiling Strategy**: None, JITDump, VTune, or PerfMap [crates/c-api/src/config.rs:41-48](). This is set via `wasmtime_config_profiler_set` [crates/c-api/src/config.rs:235-244]().
*   **Register Allocation Algorithm**: Backtracking or SinglePass [crates/c-api/src/config.rs:52-55](). This is set via `wasmtime_config_cranelift_regalloc_algorithm_set` [crates/c-api/src/config.rs:223-232]().

### Function Calls and Traps
Functions are represented by `wasmtime_func_t`. Calls can return a `wasm_trap_t` if execution fails [crates/c-api/src/func.rs:136-140](). Wasmtime maps internal `Trap` codes to C enums for error inspection [crates/c-api/src/trap.rs:8-57](). The `wasmtime_trap_new_code` function allows creating a trap from a specific code [crates/c-api/src/trap.rs:123-128]().

**Function Call Sequence**
```mermaid
sequenceDiagram
    participant Host as "C/C++ Host"
    participant CAPI as "C API Wrapper"
    participant Rust as "Wasmtime (Rust)"
    
    Host->>CAPI: wasm_func_call(func, args, results)
    CAPI->>CAPI: translate_args (C to Rust types) [crates/c-api/src/func.rs:144-147]
    CAPI->>Rust: Func::call(store_context_mut, params, results) [crates/c-api/src/func.rs:153]
    alt Success
        Rust-->>CAPI: Ok(())
        CAPI->>CAPI: write back results [crates/c-api/src/func.rs:157-160]
        CAPI-->>Host: NULL (no trap) [crates/c-api/src/func.rs:161]
    else Trap
        Rust-->>CAPI: Err(Error)
        CAPI->>CAPI: wasm_trap_t::new(err) [crates/c-api/src/func.rs:162]
        CAPI-->>Host: wasm_trap_t* [crates/c-api/src/func.rs:162]
    end
```
**Sources:** [crates/c-api/src/func.rs:136-169](), [crates/c-api/src/trap.rs:78-82]()

### WASI Support
The C API provides a `wasi_config_t` to configure the WASI environment, including:
*   **Arguments and Environment**: `wasi_config_set_argv` and `wasi_config_set_env` [crates/c-api/src/wasi.rs:67-109]().
*   **Standard I/O**: Inheriting or redirecting stdin/stdout/stderr to files or custom callbacks [crates/c-api/src/wasi.rs:117-168](). Custom output streams can be implemented using `CustomOutputStream` [crates/c-api/src/wasi.rs:188-260]().
*   **Networking**: Enabling network access and name lookup [crates/c-api/src/wasi.rs:54-64]().

## Thread Safety and Aliasing
The C API follows Rust's ownership and concurrency rules:
1.  **Concurrency**: Functions taking `const wasmtime_context_t*` are generally thread-safe as they represent read-only access (`&T`). Functions taking `wasmtime_context_t*` represent mutable access (`&mut T`) and cannot be called concurrently with other functions using the same context [crates/c-api/include/wasmtime.h:129-150]().
2.  **Aliasing**: Callers must ensure they do not create multiple mutable references to the same internal state, mirroring Rust's borrow checker requirements [crates/c-api/include/wasmtime.h:152-163]().

**Sources:**
*   [crates/c-api/include/wasmtime.h]()
*   [crates/c-api/src/lib.rs]()
*   [crates/c-api/src/config.rs]()
*   [crates/c-api/src/func.rs]()
*   [crates/c-api/src/wasi.rs]()
*   [crates/c-api/src/trap.rs]()
*   [crates/c-api/src/store.rs]()
*   [crates/c-api/src/val.rs]()
*   [crates/c-api/tests/CMakeLists.txt]()

---

# Page: Embedding Examples

# Embedding Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [cranelift/README.md](cranelift/README.md)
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
- [crates/cranelift/build.rs](crates/cranelift/build.rs)
- [crates/fiber/src/stackswitch/custom.rs](crates/fiber/src/stackswitch/custom.rs)
- [crates/test-programs/Cargo.toml](crates/test-programs/Cargo.toml)
- [crates/wasmtime/build.rs](crates/wasmtime/build.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/capi.rs](crates/wasmtime/src/runtime/vm/sys/custom/capi.rs)
- [docs/contributing-building.md](docs/contributing-building.md)
- [docs/contributing-cross-compiling.md](docs/contributing-cross-compiling.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/README.md](examples/README.md)
- [examples/anyref.c](examples/anyref.c)
- [examples/externref.c](examples/externref.c)
- [examples/fib-debug/main.c](examples/fib-debug/main.c)
- [examples/fuel.c](examples/fuel.c)
- [examples/fuel.rs](examples/fuel.rs)
- [examples/fuel.wat](examples/fuel.wat)
- [examples/gcd.c](examples/gcd.c)
- [examples/hello.c](examples/hello.c)
- [examples/interrupt.c](examples/interrupt.c)
- [examples/linking.c](examples/linking.c)
- [examples/memory.c](examples/memory.c)
- [examples/min-platform/Cargo.toml](examples/min-platform/Cargo.toml)
- [examples/min-platform/build.sh](examples/min-platform/build.sh)
- [examples/min-platform/embedding/Cargo.toml](examples/min-platform/embedding/Cargo.toml)
- [examples/min-platform/embedding/cbindgen.toml](examples/min-platform/embedding/cbindgen.toml)
- [examples/min-platform/embedding/src/allocator.rs](examples/min-platform/embedding/src/allocator.rs)
- [examples/min-platform/embedding/src/lib.rs](examples/min-platform/embedding/src/lib.rs)
- [examples/min-platform/embedding/src/wasi.rs](examples/min-platform/embedding/src/wasi.rs)
- [examples/min-platform/embedding/wasmtime-platform.h](examples/min-platform/embedding/wasmtime-platform.h)
- [examples/min-platform/src/main.rs](examples/min-platform/src/main.rs)
- [examples/multi.c](examples/multi.c)
- [examples/multi.cc](examples/multi.cc)
- [examples/multimemory.c](examples/multimemory.c)
- [examples/multimemory.cc](examples/multimemory.cc)
- [examples/serialize.c](examples/serialize.c)
- [examples/serialize.cc](examples/serialize.cc)
- [examples/threads.c](examples/threads.c)
- [examples/threads.cc](examples/threads.cc)
- [examples/wasip1/main.cc](examples/wasip1/main.cc)
- [src/commands/explore.rs](src/commands/explore.rs)

</details>



Wasmtime provides an extensive suite of examples demonstrating how to integrate the WebAssembly runtime into various host environments. These examples serve as both functional tests and reference implementations for developers. They are primarily located in the `examples/` directory and cover multiple programming languages and specialized deployment scenarios.

## Directory Structure and Organization

The examples are categorized by language and feature set. The build system (CMake for C/C++ and Cargo for Rust) is configured to compile these examples against the local codebase, ensuring they remain compatible with the latest architectural changes.

| Category | Description | Key Files |
| :--- | :--- | :--- |
| **Rust Examples** | Native Rust embeddings using the `wasmtime` crate. | `examples/*.rs` |
| **C Examples** | Embeddings using the Wasmtime C API. | `examples/*.c` |
| **C++ Examples** | High-level C++ wrappers around the C API. | `examples/*.cc` |
| **WASI** | Demonstrations of WebAssembly System Interface usage. | `examples/wasip1/`, `examples/wasip2/` |
| **Min-Platform** | Specialized embedding for restricted/bare-metal environments. | `examples/min-platform/` |

**Sources:** [examples/CMakeLists.txt:63-121](), [README.md:134-153]()

---

## C and C++ Embedding Patterns

The C/C++ examples demonstrate the mapping between the Rust-based runtime and the C API defined in `wasmtime.h`.

### Core Lifecycle Example: `hello.c`
This example illustrates the standard workflow for embedding Wasmtime:
1.  **Configuration**: Initializing `wasm_config_t`.
2.  **Engine Creation**: Instantiating `wasm_engine_t`.
3.  **Store Management**: Creating a `wasmtime_store_t` and obtaining its `wasmtime_context_t`.
4.  **Compilation**: Compiling WAT/Wasm into a `wasmtime_module_t`.
5.  **Instantiation**: Linking the module within the store to create a `wasmtime_instance_t`.

### Advanced Feature: Reference Types (`externref.c`)
The `externref.c` example demonstrates how host-owned data can be passed into WebAssembly using the `externref` type.

**Key Implementation Details:**
- **Finalizers**: Host data can be associated with a finalizer callback that runs when the Wasm GC collects the reference [examples/externref.c:78-83]().
- **Table Access**: Demonstrates using `wasmtime_table_set` to inject host references into Wasm-accessible tables [examples/externref.c:103-106]().
- **Explicit GC**: Shows how to trigger a garbage collection cycle from the host using `wasmtime_context_gc` [examples/externref.c:171-171]().

### Data Flow in C API Embedding
The following diagram illustrates the interaction between the host C code and the Wasmtime runtime entities.

**C API Entity Relationship**
```mermaid
graph TD
    subgraph "Host (C Space)"
        A["wasm_config_t"] --> B["wasm_engine_t"]
        B --> C["wasmtime_store_t"]
        C --> D["wasmtime_context_t"]
    end

    subgraph "Runtime (Code Space)"
        B --> E["wasmtime_module_t"]
        D --> F["wasmtime_instance_t"]
        E --> F
    end

    subgraph "Resource Access"
        F --> G["wasmtime_extern_t"]
        G --> H["wasmtime_func_t"]
        G --> I["wasmtime_table_t"]
        G --> J["wasmtime_global_t"]
    end
```
**Sources:** [examples/externref.c:20-178](), [examples/CMakeLists.txt:8-38]()

---

## WASI Usage Examples

Wasmtime supports both WASI Preview 1 (Legacy) and Preview 2 (Component Model).

### WASI Preview 1
Examples in `examples/wasip1/` show how to initialize a `WasiCtx` and link it to a module. The C API provides `wasi_config_t` to manage pre-opened directories, environment variables, and standard I/O redirection.

### WASI Preview 2 and Components
The component model examples (e.g., `examples/min-platform/embedding/src/wasi.rs`) demonstrate the use of `bindgen!` to generate Rust bindings for WIT (WebAssembly Interface Type) files.

**Key Components:**
- **ResourceTable**: Manages component-model resources like streams and pollables [examples/min-platform/embedding/src/wasi.rs:166-171]().
- **Linker**: Used to satisfy imports from the `wasi:cli/command` world [examples/min-platform/embedding/src/wasi.rs:90-92]().

**Sources:** [examples/min-platform/embedding/src/wasi.rs:75-121](), [examples/CMakeLists.txt:57-61]()

---

## Min-Platform Embedding

The `min-platform` example is a specialized demonstration of running Wasmtime in a `no_std` environment or a custom platform where standard OS services (like `libc` or `mmap`) are unavailable or restricted.

### Architecture of Min-Platform
This example splits the responsibility between a "Core" (the Wasmtime runtime) and a "Platform" (host-specific implementations of memory and traps).

**Platform Interface (`wasmtime-platform.h`):**
- **Memory Allocation**: Custom implementation of `wasmtime_mmap_new` and `wasmtime_mprotect` [examples/min-platform/embedding/wasmtime-platform.h]().
- **Trap Handling**: Custom signal/exception handling logic to catch Wasm traps without standard POSIX signal handlers [crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs:1-20]().

**Implementation Logic Flow**
```mermaid
sequenceDiagram
    participant Host as "Host Application (no_std)"
    participant Wasmtime as "Wasmtime Core"
    participant Platform as "Platform Hooks (wasmtime-platform.c)"

    Host->>Wasmtime: Engine::new(config)
    Wasmtime->>Platform: wasmtime_mmap_new()
    Platform-->>Wasmtime: Raw Memory Pointer
    Host->>Wasmtime: Instance::new()
    Wasmtime->>Host: Execute Wasm
    Note over Wasmtime, Platform: Trap Occurs (e.g. OOB)
    Wasmtime->>Platform: Custom Trap Handler
    Platform-->>Host: Return Trap Info
```
**Sources:** [examples/min-platform/embedding/src/wasi.rs:1-23](), [crates/wasmtime/src/runtime/vm/sys/custom/capi.rs:1-15](), [examples/min-platform/embedding/wasmtime-platform.h]()

---

## Build System Integration

The examples are integrated into the project's CI via CMake and Cargo.

### CMake Configuration
The `examples/CMakeLists.txt` file defines functions to create targets for both C and Rust examples. It handles:
- **Feature Flags**: Enabling/disabling features like `threads` or `async` [examples/CMakeLists.txt:88-113]().
- **Wasm Compilation**: Using `cargo build --target wasm32-wasip2` to compile the guest Wasm files required by the host examples [examples/CMakeLists.txt:48-61]().
- **Test Registration**: Automatically adding examples to `ctest` [examples/CMakeLists.txt:37-46]().

### Example Compilation Commands
To build and run the C examples:
```shell-session
cmake -S examples -B build -DBUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```

**Sources:** [examples/CMakeLists.txt:1-53](), [crates/c-api/CMakeLists.txt:84-102](), [README.md:29-50]()

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/environ/src/compile/module_types.rs](crates/environ/src/compile/module_types.rs)
- [crates/environ/src/gc.rs](crates/environ/src/gc.rs)
- [crates/environ/src/gc/copying.rs](crates/environ/src/gc/copying.rs)
- [crates/environ/src/gc/drc.rs](crates/environ/src/gc/drc.rs)
- [crates/environ/src/gc/null.rs](crates/environ/src/gc/null.rs)
- [crates/environ/src/module_types.rs](crates/environ/src/module_types.rs)
- [crates/environ/src/types.rs](crates/environ/src/types.rs)
- [crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt](crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt)
- [crates/wasmtime/src/runtime/gc/disabled/anyref.rs](crates/wasmtime/src/runtime/gc/disabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/disabled/externref.rs](crates/wasmtime/src/runtime/gc/disabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/anyref.rs](crates/wasmtime/src/runtime/gc/enabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs](crates/wasmtime/src/runtime/gc/enabled/arrayref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/exnref.rs](crates/wasmtime/src/runtime/gc/enabled/exnref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/externref.rs](crates/wasmtime/src/runtime/gc/enabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/rooting.rs](crates/wasmtime/src/runtime/gc/enabled/rooting.rs)
- [crates/wasmtime/src/runtime/gc/enabled/structref.rs](crates/wasmtime/src/runtime/gc/enabled/structref.rs)
- [crates/wasmtime/src/runtime/store/gc.rs](crates/wasmtime/src/runtime/store/gc.rs)
- [crates/wasmtime/src/runtime/type_registry.rs](crates/wasmtime/src/runtime/type_registry.rs)
- [crates/wasmtime/src/runtime/types.rs](crates/wasmtime/src/runtime/types.rs)
- [crates/wasmtime/src/runtime/types/matching.rs](crates/wasmtime/src/runtime/types/matching.rs)
- [crates/wasmtime/src/runtime/vm/gc.rs](crates/wasmtime/src/runtime/vm/gc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs](crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs](crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs](crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs](crates/wasmtime/src/runtime/vm/gc/enabled/null.rs)
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs](crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs)
- [tests/all/i31ref.rs](tests/all/i31ref.rs)
- [tests/all/types.rs](tests/all/types.rs)
- [tests/misc_testsuite/gc/alloc-v128-struct.wast](tests/misc_testsuite/gc/alloc-v128-struct.wast)
- [tests/misc_testsuite/gc/issue-13247.wast](tests/misc_testsuite/gc/issue-13247.wast)
- [tests/misc_testsuite/gc/issue-13417.wast](tests/misc_testsuite/gc/issue-13417.wast)

</details>



The Garbage Collection (GC) system in Wasmtime implements the WebAssembly GC proposal, enabling the runtime to manage high-level types like structs, arrays, and references to host data (`externref`). Unlike linear memory, which is a flat byte array, the GC heap contains structured objects that the runtime must track to reclaim memory safely when they are no longer reachable.

## System Overview

The GC implementation is centered around the `GcRuntime` trait, which abstracts different collection strategies [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43](). Each `wasmtime::Store` contains a `GcStore` that manages a single `GcHeap` [crates/wasmtime/src/runtime/vm/gc.rs:38-67](). Wasmtime uses a "mini-sandbox" approach where GC references (`VMGcRef`) are 32-bit indices into a contiguous heap, ensuring that heap corruption cannot escape to the native host [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:56-85]().

### Core Components

| Component | Responsibility |
|:---|:---|
| `GcRuntime` | Global trait for creating heaps and defining type layouts [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43](). |
| `GcHeap` | Manages the actual allocation, collection, and memory mapping for a store [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:86-111](). |
| `GcStore` | Holds the heap, host data tables for `externref`, and tracking for GC zeal [crates/wasmtime/src/runtime/vm/gc.rs:38-67](). |
| `VMGcRef` | A 32-bit opaque handle representing a GC object or an unboxed `i31` [crates/wasmtime/src/runtime/vm/gc/gc_ref.rs:132-139](). |

### Code Entity Mapping: GC Runtime Architecture

The following diagram shows how high-level GC concepts map to specific structs and traits in the Wasmtime codebase.

```mermaid
graph TD
    subgraph "Host / Store Space"
        Store["wasmtime::Store"] -- "owns" --> GS["GcStore"]
        GS -- "manages" --> HDT["ExternRefHostDataTable"]
        GS -- "contains" --> GH["Box&lt;dyn GcHeap&gt;"]
    end

    subgraph "GC Implementation Space"
        GH -- "implemented by" --> DRC["DrcHeap"]
        GH -- "implemented by" --> NH["NullHeap"]
        GH -- "implemented by" --> CpyH["CopyingHeap"]
        DRC -- "uses" --> FL["FreeList"]
        DRC -- "traces" --> TI["TraceInfo"]
        CpyH -- "traces" --> TI["TraceInfo"]
    end

    subgraph "Wasm Memory Space"
        GH -- "owns" --> Mem["crate::vm::Memory"]
        Mem -- "defines" --> VMD["VMMemoryDefinition"]
    end

    style GS stroke-width:2px
    style GH stroke-width:2px
```
Sources: [crates/wasmtime/src/runtime/vm/gc.rs:38-67](), [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:172-195](), [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:86-111](), [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:43-55](), [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:36-38]()

## GC Runtime and Collectors

Wasmtime supports multiple collector implementations through the `GcRuntime` trait. The primary production collector is the **Deferred Reference Counting (DRC)** collector.

*   **DRC Collector**: Uses reference counting for host-to-GC interactions but "defers" mutations for Wasm-internal operations to improve performance. It uses stack maps to identify roots during collection [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:1-45]().
*   **Copying Collector**: Implements a Cheney-style semi-space copying collector. It divides the heap into two halves, copying live objects from the "idle" space to the "active" space during collection. This collector does not require read or write barriers [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:1-11]().
*   **Null Collector**: A simple bump-allocator that never reclaims memory. It is useful for short-lived instances or baseline testing where collection overhead is unwanted [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:1-5]().
*   **Free List**: A cache-friendly manager for holes in the heap, used by non-moving collectors like DRC to find space for new allocations [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43]().

For details on heap management and specific collector logic, see [GC Runtime and Collectors](#7.1).

## GC Types and Rooting

The GC proposal introduces several reference types that must be "rooted" to prevent the collector from reclaiming them while they are in use by the host.

### Reference Types
*   **anyref / eqref**: The base types for all GC references, including unboxed `i31` integers [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:15-28]().
*   **structref / arrayref**: References to structured data types defined in the Wasm module [crates/wasmtime/src/runtime/gc/enabled/structref.rs:97-112](), [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs:97-112]().
*   **externref**: References to opaque host-owned data [crates/wasmtime/src/runtime/gc/enabled/externref.rs:18-34]().
*   **exnref**: References to WebAssembly exception objects [crates/wasmtime/src/runtime/gc/enabled/exnref.rs:18-34]().

### Rooting Mechanisms
Wasmtime provides a safe API to manage these references:
*   **RootScope**: Uses LIFO allocation to quickly root multiple objects for the duration of a Rust scope [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:95-111]().
*   **Rooted<T>**: A smart pointer that ensures a GC object stays alive as long as the scope is active [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:139-140]().
*   **OwnedRooted<T>**: An RAII handle that roots an object across scopes, tied to the Rust value's lifetime [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:113-130]().

### Code Entity Mapping: Rooting API

This diagram illustrates the relationship between the Host API types and the internal rooting infrastructure.

```mermaid
graph LR
    subgraph "Public API"
        RS["RootScope&lt;'a&gt;"]
        R["Rooted&lt;T&gt;"]
        OR["OwnedRooted&lt;T&gt;"]
    end

    subgraph "Internal Infrastructure"
        GRI["GcRootIndex"]
        RSet["RootSet"]
        S["StoreOpaque"]
    end

    R -- "contains" --> GRI
    OR -- "contains" --> GRI
    RS -- "manages" --> RSet
    S -- "owns" --> RSet
    GRI -- "indexes" --> RSet
```
Sources: [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:89-140](), [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:93-97]()

For details on the rooting API and type-specific behaviors, see [GC Types and Rooting](#7.2).

## Barriers and Safety

Safety is maintained through the use of GC barriers. Every time a `VMGcRef` is cloned or written to a location that might outlive a Wasm activation (like a global or table), a barrier is invoked [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:16-25]().

*   **Read Barriers**: Triggered during `clone_gc_ref` to increment reference counts or update tracking lists [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:141-146]().
*   **Write Barriers**: Triggered during `write_gc_ref` to handle the replacement of one reference with another, ensuring the old object's count is eventually decremented [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:169-179]().

Sources:
- [crates/wasmtime/src/runtime/vm/gc.rs:38-67]()
- [crates/wasmtime/src/runtime/vm/gc/gc_ref.rs:132-139]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:56-85]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:141-146]()
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:169-179]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:1-45]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:1-5]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:1-11]()
- [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43]()
- [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:7-138]()
- [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:15-28]()
- [crates/wasmtime/src/runtime/gc/enabled/structref.rs:97-112]()
- [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs:97-112]()
- [crates/wasmtime/src/runtime/gc/enabled/externref.rs:18-34]()
- [crates/wasmtime/src/runtime/gc/enabled/exnref.rs:18-34]()

---

# Page: GC Runtime and Collectors

# GC Runtime and Collectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt](crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt)
- [crates/wasmtime/src/runtime/gc/disabled/anyref.rs](crates/wasmtime/src/runtime/gc/disabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/disabled/externref.rs](crates/wasmtime/src/runtime/gc/disabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/anyref.rs](crates/wasmtime/src/runtime/gc/enabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs](crates/wasmtime/src/runtime/gc/enabled/arrayref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/exnref.rs](crates/wasmtime/src/runtime/gc/enabled/exnref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/externref.rs](crates/wasmtime/src/runtime/gc/enabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/rooting.rs](crates/wasmtime/src/runtime/gc/enabled/rooting.rs)
- [crates/wasmtime/src/runtime/gc/enabled/structref.rs](crates/wasmtime/src/runtime/gc/enabled/structref.rs)
- [crates/wasmtime/src/runtime/store/gc.rs](crates/wasmtime/src/runtime/store/gc.rs)
- [crates/wasmtime/src/runtime/vm/gc.rs](crates/wasmtime/src/runtime/vm/gc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs](crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs](crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs](crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs](crates/wasmtime/src/runtime/vm/gc/enabled/null.rs)
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs](crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs)
- [tests/all/i31ref.rs](tests/all/i31ref.rs)
- [tests/misc_testsuite/gc/alloc-v128-struct.wast](tests/misc_testsuite/gc/alloc-v128-struct.wast)
- [tests/misc_testsuite/gc/issue-13247.wast](tests/misc_testsuite/gc/issue-13247.wast)
- [tests/misc_testsuite/gc/issue-13417.wast](tests/misc_testsuite/gc/issue-13417.wast)

</details>



Wasmtime implements the WebAssembly Garbage Collection (Wasm GC) proposal by providing a pluggable architecture for different garbage collection strategies. The system is built around the `GcRuntime` and `GcHeap` traits, allowing the runtime to support multiple collectors, such as the Deferred Reference Counting (DRC) collector and a minimal Null collector.

## GC Runtime Architecture

The GC system is integrated into the Wasmtime `Store` through the `GcStore` structure. Each store owns a private GC heap, ensuring that GC objects are sandboxed within their respective stores [crates/wasmtime/src/runtime/vm/gc.rs:38-44]().

### Core Entities and Traits

| Entity | Description | Location |
| :--- | :--- | :--- |
| `GcRuntime` | Global trait defining collector-specific behaviors and factory for heaps. | [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-43]() |
| `GcHeap` | Per-store trait for managing object allocation, collection, and barriers. | [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:86-110]() |
| `GcStore` | Container in `StoreOpaque` that holds the `GcHeap` and associated tables. | [crates/wasmtime/src/runtime/vm/gc.rs:38-67]() |
| `VMGcRef` | A 32-bit index-based reference to a GC object, providing memory safety. | [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:56-64]()

### Code Entity Mapping: GC Runtime

The following diagram illustrates how the abstract GC traits map to concrete implementations and how they are held by the runtime.

Title: GC Runtime Entity Mapping
```mermaid
graph TD
    subgraph "Trait Space"
        RuntimeTrait["GcRuntime (Trait)"]
        HeapTrait["GcHeap (Trait)"]
    end

    subgraph "Implementation Space: DRC"
        DRCC["DrcCollector (Struct)"]
        DRCH["DrcHeap (Struct)"]
    end

    subgraph "Implementation Space: Null"
        NullC["NullCollector (Struct)"]
        NullH["NullHeap (Struct)"]
    end

    subgraph "Implementation Space: Copying"
        CopyingC["CopyingCollector (Struct)"]
        CopyingH["CopyingHeap (Struct)"]
    end

    subgraph "Runtime Container"
        Store["GcStore"]
        Store -->|"owns"| HeapTrait
    end

    DRCC -.->|"implements"| RuntimeTrait
    DRCH -.->|"implements"| HeapTrait
    NullC -.->|"implements"| RuntimeTrait
    NullH -.->|"implements"| HeapTrait
    CopyingC -.->|"implements"| RuntimeTrait
    CopyingH -.->|"implements"| HeapTrait
    
    DRCC ==>|"creates"| DRCH
    NullC ==>|"creates"| NullH
    CopyingC ==>|"creates"| CopyingH
```
Sources: [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:36-86](), [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:85-172](), [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:25-43](), [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:35-49]()

---

## Deferred Reference Counting (DRC) Collector

The DRC collector is the primary production collector in Wasmtime. It uses reference counting but avoids the performance overhead of mutating counts for every local variable access or function call within WebAssembly [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:6-16]().

### Implementation Details
- **Deferred Mutations**: Reference counts are only updated when storing references in globals or tables (objects that outlive a Wasm activation) [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:16-18]().
- **Stack Walking**: Periodically, the collector walks the stack at GC safe points using stack maps to identify "live" references in Wasm activations [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:20-25]().
- **Over-approximation List**: An intrusive singly-linked list in object headers tracks references passed to Wasm code. During GC, the difference between this list and the precise stack set is used to decrement reference counts [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:27-33]().
- **Cycles**: Note that the current DRC implementation does not include a cycle collector; therefore, cyclic GC structures will leak [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:3-5]().

### DRC Heap Management
The `DrcHeap` manages a `FreeList` for memory allocation and uses a `HashMap` of `TraceInfo` to understand the layout of different GC types (structs vs. arrays) for scanning [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:170-172](), [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:172-200](). The `VMDrcHeapData` struct holds JIT-accessible data for the DRC heap, including the head of the over-approximated-stack-roots list and its length [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:103-113]().

Sources: [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:1-45](), [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43](), [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:103-113]()

---

## Null Collector

The Null collector is a minimal implementation used for testing or environments where collection is not required.
- **Allocation**: It uses a simple bump-pointer strategy (`NullHeap::alloc`) [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:126-177]().
- **Collection**: It never reclaims memory. Once the allocated `Memory` is full, it returns an Out-Of-Memory (OOM) error [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:3-5]().
- **Barriers**: It requires no GC barriers, making it extremely low overhead until the heap is exhausted [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:5]().

Sources: [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs:1-22]()

---

## Copying Collector

The Copying collector implements a Cheney-style semi-space copying collector.
- **Semi-spaces**: The GC heap is divided into two halves: an "active" semi-space for new allocations and an "idle" semi-space.
- **Collection**: During collection, live objects are copied from the idle space to the new active space, and all roots are updated to point to the new locations [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:3-7]().
- **Allocation**: Allocation is a simple bump pointer within the active semi-space [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:9]().
- **Barriers**: This collector does not require any read or write barriers [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:11]().
- **Object Headers**: Objects in the copying collector use `VMCopyingHeader` which includes the object size and a bit to indicate if it has been copied. `VMCopyingHeaderAndForwardingRef` is used to store a forwarding reference after an object is copied [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:53-56](), [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:99-103]().
- **JIT Data**: `VMCopyingHeapData` holds JIT-accessible bump-allocation state, including the current bump pointer and the end of the active semi-space [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:185-190]().

Sources: [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:1-12](), [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:53-142](), [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs:185-216]()

---

## GC Heap Management

The GC heap is a contiguous region of memory managed as a sandbox. `VMGcRef` values are 32-bit indices into this heap, which prevents native pointer corruption [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs:60-78]().

### Allocation and Growth
Allocation requests are handled by the `GcHeap` implementation. If an allocation fails, the runtime may trigger a collection or attempt to grow the heap.

Title: GC Allocation and Growth Flow
```mermaid
sequenceDiagram
    participant User as Host/Wasm
    participant GS as GcStore
    participant GH as GcHeap
    participant SO as StoreOpaque

    User->>GS: Allocation Request (e.g., StructRef::new)
    GS->>GH: alloc(layout)
    alt Heap has space
        GH-->>User: VMGcRef
    else Heap full
        GH-->>GS: Err(OOM)
        GS->>SO: gc(asyncness, roots, bytes_needed)
        SO->>GH: gc(roots)
        GH-->>SO: Collection Finished
        SO->>SO: grow_gc_heap(limiter, bytes_needed)
        SO->>GH: replace_memory(new_memory)
        GS->>GH: retry alloc(layout)
        GH-->>User: VMGcRef
    end
```
Sources: [crates/wasmtime/src/runtime/store/gc.rs:17-40](), [crates/wasmtime/src/runtime/store/gc.rs:79-144](), [crates/wasmtime/src/runtime/gc/enabled/structref.rs:207-223]()

### Free List
The `FreeList` (used by DRC) maintains free blocks using `BTreeMap` to track indices and lengths [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:26-35](). It supports:
- **Alignment**: All allocations are aligned to a fixed constant (`ALIGN_U32 = 16`) [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:48-50]().
- **Merging**: Adjacent free blocks are merged during deallocation to prevent fragmentation [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:150-157]().

### Type Layouts
Wasm GC types (structs and arrays) have specific layouts defined in `wasmtime_environ`. These layouts calculate field offsets and identify which fields contain GC references that require tracing [crates/environ/src/gc.rs:59-132]().

| Type | Layout Mechanism | Key Fields |
| :--- | :--- | :--- |
| **Array** | `common_array_layout` | Header, Length (u32), Elements |
| **Struct** | `common_struct_layout` | Header, Fields (with padding for alignment) |

Sources: [crates/environ/src/gc.rs:95-132](), [crates/environ/src/gc.rs:179-195](), [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-102]()

---

# Page: GC Types and Rooting

# GC Types and Rooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/environ/src/compile/module_types.rs](crates/environ/src/compile/module_types.rs)
- [crates/environ/src/gc.rs](crates/environ/src/gc.rs)
- [crates/environ/src/gc/copying.rs](crates/environ/src/gc/copying.rs)
- [crates/environ/src/gc/drc.rs](crates/environ/src/gc/drc.rs)
- [crates/environ/src/gc/null.rs](crates/environ/src/gc/null.rs)
- [crates/environ/src/module_types.rs](crates/environ/src/module_types.rs)
- [crates/environ/src/types.rs](crates/environ/src/types.rs)
- [crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt](crates/wasmtime/proptest-regressions/runtime/vm/gc/enabled/free_list.txt)
- [crates/wasmtime/src/runtime/gc/disabled/anyref.rs](crates/wasmtime/src/runtime/gc/disabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/disabled/externref.rs](crates/wasmtime/src/runtime/gc/disabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/anyref.rs](crates/wasmtime/src/runtime/gc/enabled/anyref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs](crates/wasmtime/src/runtime/gc/enabled/arrayref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/exnref.rs](crates/wasmtime/src/runtime/gc/enabled/exnref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/externref.rs](crates/wasmtime/src/runtime/gc/enabled/externref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/rooting.rs](crates/wasmtime/src/runtime/gc/enabled/rooting.rs)
- [crates/wasmtime/src/runtime/gc/enabled/structref.rs](crates/wasmtime/src/runtime/gc/enabled/structref.rs)
- [crates/wasmtime/src/runtime/store/gc.rs](crates/wasmtime/src/runtime/store/gc.rs)
- [crates/wasmtime/src/runtime/type_registry.rs](crates/wasmtime/src/runtime/type_registry.rs)
- [crates/wasmtime/src/runtime/types.rs](crates/wasmtime/src/runtime/types.rs)
- [crates/wasmtime/src/runtime/types/matching.rs](crates/wasmtime/src/runtime/types/matching.rs)
- [crates/wasmtime/src/runtime/vm/gc.rs](crates/wasmtime/src/runtime/vm/gc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs](crates/wasmtime/src/runtime/vm/gc/enabled/copying.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs](crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs](crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs)
- [crates/wasmtime/src/runtime/vm/gc/enabled/null.rs](crates/wasmtime/src/runtime/vm/gc/enabled/null.rs)
- [crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs](crates/wasmtime/src/runtime/vm/gc/gc_runtime.rs)
- [tests/all/i31ref.rs](tests/all/i31ref.rs)
- [tests/all/types.rs](tests/all/types.rs)
- [tests/disas/gc/drc/array-new-fixed-of-gc-refs.wat](tests/disas/gc/drc/array-new-fixed-of-gc-refs.wat)
- [tests/disas/gc/drc/array-new-fixed.wat](tests/disas/gc/drc/array-new-fixed.wat)
- [tests/disas/gc/drc/array-new.wat](tests/disas/gc/drc/array-new.wat)
- [tests/disas/gc/drc/funcref-in-gc-heap-new.wat](tests/disas/gc/drc/funcref-in-gc-heap-new.wat)
- [tests/disas/gc/drc/struct-new-default.wat](tests/disas/gc/drc/struct-new-default.wat)
- [tests/disas/gc/drc/struct-new.wat](tests/disas/gc/drc/struct-new.wat)
- [tests/disas/gc/null/array-new-fixed-of-gc-refs.wat](tests/disas/gc/null/array-new-fixed-of-gc-refs.wat)
- [tests/disas/gc/null/array-new-fixed.wat](tests/disas/gc/null/array-new-fixed.wat)
- [tests/disas/gc/null/array-new.wat](tests/disas/gc/null/array-new.wat)
- [tests/disas/gc/null/funcref-in-gc-heap-new.wat](tests/disas/gc/null/funcref-in-gc-heap-new.wat)
- [tests/disas/gc/null/struct-new-default.wat](tests/disas/gc/null/struct-new-default.wat)
- [tests/disas/gc/null/struct-new.wat](tests/disas/gc/null/struct-new.wat)
- [tests/disas/gc/struct-new-default.wat](tests/disas/gc/struct-new-default.wat)
- [tests/disas/gc/struct-new.wat](tests/disas/gc/struct-new.wat)
- [tests/misc_testsuite/gc/alloc-v128-struct.wast](tests/misc_testsuite/gc/alloc-v128-struct.wast)
- [tests/misc_testsuite/gc/issue-13247.wast](tests/misc_testsuite/gc/issue-13247.wast)
- [tests/misc_testsuite/gc/issue-13417.wast](tests/misc_testsuite/gc/issue-13417.wast)

</details>



WebAssembly Garbage Collection (Wasm GC) introduces managed types that are allocated on a GC heap rather than in linear memory. Wasmtime implements these types using a sophisticated rooting system to ensure memory safety, support potential moving collectors, and maintain high performance.

## GC Reference Types

Wasmtime supports the full suite of Wasm GC reference types. These types are represented in the host Rust API as handles to objects living within a `Store`'s GC heap.

### Supported Types
*   **`anyref`**: The top type of the GC hierarchy, representing any GC-managed value including `i31ref`, `structref`, and `arrayref` [crates/wasmtime/src/runtime/gc/enabled/anyref.rs:15-19]().
*   **`externref`**: A reference to host-defined data that can be passed into WebAssembly [crates/wasmtime/src/runtime/gc/enabled/externref.rs:1-10]().
*   **`structref`**: A reference to a WebAssembly GC struct [crates/wasmtime/src/runtime/gc/enabled/structref.rs:1-10]().
*   **`arrayref`**: A reference to a WebAssembly GC array [crates/wasmtime/src/runtime/gc/enabled/arrayref.rs:1-10]().
*   **`exnref`**: A reference to a WebAssembly exception object [crates/wasmtime/src/runtime/gc/enabled/exnref.rs:1-10]().
*   **`i31ref`**: An unboxed 31-bit integer stored directly within the bits of a GC reference [crates/environ/src/gc.rs:42-43]().

### Type Representation and Memory Layout
GC objects in the heap are preceded by a `VMGcHeader` which contains type information and GC metadata [crates/environ/src/gc.rs:45-56]().

| Field | Size | Offset | Description |
| :--- | :--- | :--- | :--- |
| `kind` | 4 bytes | 0 | The `VMGcKind` (struct, array, etc.) |
| `type_index` | 4 bytes | 4 | The `VMSharedTypeIndex` for the specific Wasm type |

**Sources:** [crates/environ/src/gc.rs:45-56](), [crates/wasmtime/src/runtime/vm/gc.rs:121-130]()

## Rooting API

Rooting is the mechanism by which the host informs the garbage collector that a GC object is still in use and must not be reclaimed. Wasmtime uses an indirect rooting strategy: the `Store` owns the actual pointers, and rooting types own slots (indices) that point to those references [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:41-52]().

### Rooting Flavors

Wasmtime provides two primary APIs for managing GC roots:

1.  **`RootScope` and `Rooted<T>`**: Designed for temporary, LIFO-style rooting. Creating a `Rooted<T>` is highly efficient, similar to bump allocation in a stack-like structure [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:95-103]().
2.  **`OwnedRooted<T>`**: An RAII-style handle that roots the object until the Rust value is dropped. It uses a shared `Arc` to track liveness, allowing it to be `Send` and `Sync` for use in async contexts [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:113-135]().

### The Rooting Lifecycle

The following diagram illustrates how a GC reference moves from the Heap into the Host's rooting system.

**GC Rooting Data Flow**
```mermaid
graph TD
    subgraph "GC Heap (Managed Memory)"
        OBJ["GC Object Data"]
        HDR["VMGcHeader"]
    end

    subgraph "StoreOpaque (Internal State)"
        RS["RootSet (Vec of VMGcRef)"]
        GC_STORE["GcStore"]
    end

    subgraph "Host Application (Rust Space)"
        SCOPE["RootScope<'a>"]
        ROOTED["Rooted<AnyRef>"]
        OWNED["OwnedRooted<ExternRef>"]
    end

    ROOTED -- "index" --> RS
    OWNED -- "index" --> RS
    RS -- "VMGcRef" --> HDR
    HDR -- "points to" --> OBJ
    SCOPE -- "manages" --> RS
```
**Sources:** [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:139-145](), [crates/wasmtime/src/runtime/vm/gc.rs:38-51](), [crates/wasmtime/src/runtime/store/gc.rs:24-40]()

## Implementation Details

### Deferred Reference Counting (DRC)
Wasmtime's primary collector uses **Deferred Reference Counting**. For host code, it uses standard reference counting. However, to avoid the overhead of incrementing/decrementing counters during Wasm execution, it "defers" these updates [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:6-25]().

*   **Over-approximation**: Wasmtime maintains a list of GC references that *might* be on the Wasm stack [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:27-33]().
*   **Stack Walking**: During a GC cycle, Wasmtime walks the stack and uses stack maps to precisely identify roots [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:20-25]().
*   **Reconciliation**: The difference between the over-approximation and the precise set is used to decrement reference counts [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:22-25]().

**Sources:** [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:6-25](), [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:27-33]()

### Write Barriers
Write barriers are required whenever a GC reference is stored into a location that the collector needs to track (like a global or a table).

*   `init_gc_ref`: Used for initializing a slot with a reference [crates/wasmtime/src/runtime/vm/gc.rs:143-152]().
*   `write_gc_ref`: Used for overwriting an existing slot, performing necessary increments/decrements [crates/wasmtime/src/runtime/vm/gc.rs:193-203]().

**Host-to-GC Interaction**
```mermaid
sequenceDiagram
    participant Host as Rust Host
    participant Store as StoreOpaque
    participant GC as GcHeap
    participant DrcCollector as DrcCollector

    Host->>Store: RootScope::new(store)
    Host->>Store: AnyRef::from_i31(scope, val)
    Store->>GC: Allocate/Root VMGcRef
    Host->>Store: call_wasm_func(rooted_arg)
    Store->>DrcCollector: enter_wasm_activation(vmgcref)
    Note over DrcCollector: Adds ref to over-approximated stack roots
    Wasm-->>Host: return
    Host->>Store: drop(scope)
    Store->>DrcCollector: trim_liveness_flags()
```
**Sources:** [crates/wasmtime/src/runtime/vm/gc/enabled/drc.rs:171-185](), [crates/wasmtime/src/runtime/store/gc.rs:46-50](), [crates/wasmtime/src/runtime/gc/enabled/rooting.rs:95-103]()

### The Free List
The DRC collector manages its internal memory using a `FreeList`. It uses a bump-pointer strategy for fast allocation and refills the bump region from a map of free blocks when exhausted [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43]().

*   **Alignment**: All GC allocations are aligned to 16 bytes [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:48-49]().
*   **Capacity**: The free list tracks total capacity and can grow dynamically by requesting more memory from the `Store` [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:105-135]().

**Sources:** [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:6-43](), [crates/wasmtime/src/runtime/vm/gc/enabled/free_list.rs:48-49]()

---

# Page: Debugging and Profiling

# Debugging and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/compiled_function.rs](crates/cranelift/src/compiled_function.rs)
- [crates/cranelift/src/debug/gc.rs](crates/cranelift/src/debug/gc.rs)
- [crates/cranelift/src/debug/transform/address_transform.rs](crates/cranelift/src/debug/transform/address_transform.rs)
- [crates/cranelift/src/debug/transform/attr.rs](crates/cranelift/src/debug/transform/attr.rs)
- [crates/cranelift/src/debug/transform/debug_transform_logging.rs](crates/cranelift/src/debug/transform/debug_transform_logging.rs)
- [crates/cranelift/src/debug/transform/expression.rs](crates/cranelift/src/debug/transform/expression.rs)
- [crates/cranelift/src/debug/transform/line_program.rs](crates/cranelift/src/debug/transform/line_program.rs)
- [crates/cranelift/src/debug/transform/mod.rs](crates/cranelift/src/debug/transform/mod.rs)
- [crates/cranelift/src/debug/transform/range_info_builder.rs](crates/cranelift/src/debug/transform/range_info_builder.rs)
- [crates/cranelift/src/debug/transform/simulate.rs](crates/cranelift/src/debug/transform/simulate.rs)
- [crates/cranelift/src/debug/transform/unit.rs](crates/cranelift/src/debug/transform/unit.rs)
- [crates/cranelift/src/debug/transform/utils.rs](crates/cranelift/src/debug/transform/utils.rs)
- [crates/cranelift/src/debug/write_debuginfo.rs](crates/cranelift/src/debug/write_debuginfo.rs)
- [crates/environ/src/compile/frame_table.rs](crates/environ/src/compile/frame_table.rs)
- [crates/environ/src/frame_table.rs](crates/environ/src/frame_table.rs)
- [crates/wasmtime/src/runtime/debug.rs](crates/wasmtime/src/runtime/debug.rs)
- [crates/wasmtime/src/runtime/trap.rs](crates/wasmtime/src/runtime/trap.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs](crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs)
- [tests/all/debug.rs](tests/all/debug.rs)

</details>



Wasmtime provides a comprehensive suite of tools for observing, debugging, and profiling WebAssembly execution. These capabilities range from high-level guest-language debugging using standard native tools like GDB and LLDB, to low-level execution tracing and performance analysis.

## 8.1 DWARF Debug Info and Native Debugging

Wasmtime supports the transformation of DWARF debug information from WebAssembly modules into native DWARF info that corresponds to the JIT-compiled machine code. This allows developers to use native debuggers (GDB/LLDB) to debug WebAssembly code with source-level information (e.g., C/C++/Rust source files, variable names, and line numbers).

Key components include:
*   **DWARF Transformation**: The `cranelift-debug` crate handles the complex mapping of Wasm-relative addresses to native machine code addresses [crates/cranelift/src/debug/transform/mod.rs:130-133]().
*   **Pointer Wrapping**: Wasmtime translates Wasm pointers into native wrappers that account for the Wasm linear memory base [crates/cranelift/src/debug/transform/unit.rs:107-114]().
*   **GDB Integration**: Support for the GDB JIT interface allows the runtime to register generated code objects with the debugger at runtime.

For details, see [DWARF Debug Info and Native Debugging](#8.1).

### DWARF Transformation Logic
The following diagram illustrates how Wasmtime bridges the gap between WebAssembly source and native machine code during debugging.

**Wasm-to-Native Debug Mapping**
```mermaid
graph TD
    subgraph "Wasm Entity Space"
        WasmModule["Wasm Module (DWARF)"]
        WasmFunc["DefinedFuncIndex"]
        WasmPC["ModulePC"]
    end

    subgraph "Cranelift Transformation Space"
        AddrTrans["AddressTransform"]
        ExprComp["compile_expression"]
        UnitTrans["clone_unit"]
    end

    subgraph "Native Entity Space"
        NativeObj["Native Object File"]
        NativePC["Native Program Counter"]
        DwarfWrite["gimli::write::Dwarf"]
    end

    WasmModule --> UnitTrans
    WasmPC --> AddrTrans
    AddrTrans --> NativePC
    ExprComp --> DwarfWrite
    UnitTrans --> NativeObj
```
Sources: [crates/cranelift/src/debug/transform/mod.rs:15-25](), [crates/cranelift/src/debug/transform/address_transform.rs:1-10](), [crates/cranelift/src/debug/transform/unit.rs:1-10]()

---

## 8.2 Trap Handling and Backtraces

When WebAssembly execution encounters an error (e.g., out-of-bounds memory access, division by zero), Wasmtime generates a "trap." The runtime manages these traps using platform-specific signal handlers and provides detailed backtraces to identify the failure point.

Key features include:
*   **Signal Interception**: Wasmtime installs handlers for `SIGSEGV`, `SIGILL`, and `SIGFPE` (on Unix) or SEH (on Windows) to catch hardware-level exceptions [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:24-30]().
*   **Backtrace Collection**: The `Backtrace` struct captures the current Wasm stack, skipping over host frames to provide a clean view of guest execution [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:38-40]().
*   **Core Dumps**: Wasmtime can generate standard core dumps upon trapping, which can be analyzed post-mortem [crates/wasmtime/src/runtime/trap.rs:142-153]().

For details, see [Trap Handling and Backtraces](#8.2).

### Trap Architecture
This diagram shows the relationship between hardware signals and Wasmtime's internal trap state.

**Trap Handling Flow**
```mermaid
graph LR
    subgraph "Hardware/OS"
        Signal["Unix Signal / Windows SEH"]
    end

    subgraph "Runtime VM"
        Handler["SignalHandler"]
        TLS["CallThreadState (TLS)"]
        BT["Backtrace::new"]
    end

    subgraph "User Space"
        TrapObj["wasmtime::Trap"]
    end

    Signal --> Handler
    Handler --> TLS
    TLS --> BT
    BT --> TrapObj
```
Sources: [crates/wasmtime/src/runtime/trap.rs:80-128](), [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:73-82]()

---

## 8.3 Profiling and Benchmarking

Wasmtime integrates with industry-standard profiling tools to help developers optimize their WebAssembly applications. It also includes internal benchmarking utilities for tracking runtime performance.

Key capabilities:
*   **External Profilers**: Support for `perf` (Linux), VTune (Intel), and `samply`. Wasmtime can emit map files that allow these tools to resolve JIT-compiled addresses to Wasm function names.
*   **Wizer Pre-initialization**: A tool to instantiate a Wasm module, execute its initialization, and snapshot the state back into a new Wasm module for faster startup [crates/wizer/README.md:33-37]().
*   **Internal Benchmarking**: The `bench-api` and various internal test suites provide standardized metrics for compiler and runtime performance [docs/contributing-testing.md:25-35]().

For details, see [Profiling and Benchmarking](#8.3).

### Debugging API Summary

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Backtraces** | `Backtrace` | Captures Wasm stack frames [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:40]() |
| **Guest Debugging** | `debug_guest` | Tunable to enable DWARF and breakpoint support [crates/wasmtime/src/runtime/debug.rs:138-142]() |
| **Breakpoints** | `BreakpointEdit` | API for managing execution breakpoints in a Store [crates/wasmtime/src/runtime/debug.rs:151-158]() |
| **Stack Walking** | `visit_frames` | Low-level utility for traversing Wasm activations [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:96-107]() |

Sources: [crates/wasmtime/src/runtime/debug.rs:32-72](), [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:1-23]()

---

# Page: DWARF Debug Info and Native Debugging

# DWARF Debug Info and Native Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/compiled_function.rs](crates/cranelift/src/compiled_function.rs)
- [crates/cranelift/src/debug/gc.rs](crates/cranelift/src/debug/gc.rs)
- [crates/cranelift/src/debug/transform/address_transform.rs](crates/cranelift/src/debug/transform/address_transform.rs)
- [crates/cranelift/src/debug/transform/attr.rs](crates/cranelift/src/debug/transform/attr.rs)
- [crates/cranelift/src/debug/transform/debug_transform_logging.rs](crates/cranelift/src/debug/transform/debug_transform_logging.rs)
- [crates/cranelift/src/debug/transform/expression.rs](crates/cranelift/src/debug/transform/expression.rs)
- [crates/cranelift/src/debug/transform/line_program.rs](crates/cranelift/src/debug/transform/line_program.rs)
- [crates/cranelift/src/debug/transform/mod.rs](crates/cranelift/src/debug/transform/mod.rs)
- [crates/cranelift/src/debug/transform/range_info_builder.rs](crates/cranelift/src/debug/transform/range_info_builder.rs)
- [crates/cranelift/src/debug/transform/simulate.rs](crates/cranelift/src/debug/transform/simulate.rs)
- [crates/cranelift/src/debug/transform/unit.rs](crates/cranelift/src/debug/transform/unit.rs)
- [crates/cranelift/src/debug/transform/utils.rs](crates/cranelift/src/debug/transform/utils.rs)
- [crates/cranelift/src/debug/write_debuginfo.rs](crates/cranelift/src/debug/write_debuginfo.rs)
- [crates/environ/src/compile/frame_table.rs](crates/environ/src/compile/frame_table.rs)
- [crates/environ/src/frame_table.rs](crates/environ/src/frame_table.rs)
- [crates/wasmtime/src/runtime/debug.rs](crates/wasmtime/src/runtime/debug.rs)
- [crates/wasmtime/src/runtime/trap.rs](crates/wasmtime/src/runtime/trap.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs](crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs)
- [tests/all/debug.rs](tests/all/debug.rs)

</details>



Wasmtime provides extensive support for native debugging of WebAssembly modules by generating and transforming DWARF debug information. This allows developers to use standard native debuggers like GDB or LLDB to step through Wasm code, inspect variables, and view backtraces that bridge the gap between Wasm bytecode and native machine code.

## DWARF Transformation Pipeline

When Wasmtime compiles a WebAssembly module containing DWARF information, it does not simply pass the original DWARF through. Instead, it performs a sophisticated transformation to map Wasm-relative offsets and stack layouts to the actual native machine code and register/stack locations generated by the compiler (e.g., Cranelift).

### Key Components

*   **`AddressTransform`**: Maps original Wasm bytecode offsets to native machine code addresses. It maintains a mapping between `ModulePC` and the generated code's physical offsets [crates/cranelift/src/debug/transform/address_transform.rs:1-18]().
*   **`DebugInfoData`**: Holds the raw DWARF sections extracted from the Wasm binary [crates/cranelift/src/debug/transform/simulate.rs:13-16]().
*   **`Compilation`**: A context object used during debug info transformation that tracks translations across multiple modules [crates/cranelift/src/debug/transform/mod.rs:28-41]().

### Data Flow Diagram: Wasm-to-Native DWARF

The following diagram illustrates how Wasmtime transforms incoming Wasm DWARF into native DWARF that a debugger can consume.

"DWARF Transformation Flow"
```mermaid
graph TD
    subgraph "Input Space (Wasm)"
        Wasm["Wasm Binary"] --> DI["DebugInfoData"]
        DI --> RawDWARF["Raw DWARF Sections"]
    end

    subgraph "Transformation Space (Cranelift Debug)"
        RawDWARF --> Unit["clone_unit()"]
        Unit --> Attr["clone_die_attributes()"]
        Attr --> Expr["compile_expression()"]
        
        AddrTr["AddressTransform"] -.-> Attr
        FrameInfo["FunctionFrameInfo"] -.-> Expr
    end

    subgraph "Output Space (Native ELF)"
        Expr --> OutDwarf["gimli::write::Dwarf"]
        OutDwarf --> NativeELF["Native Object File"]
    end

    classDef CodeEntity fill:#ADD8E6,stroke:#333,stroke-width:2px;
    class Unit,Attr,Expr,AddrTr,FrameInfo CodeEntity;

```
Sources: [crates/cranelift/src/debug/transform/mod.rs:130-160](), [crates/cranelift/src/debug/transform/unit.rs:1-15](), [crates/cranelift/src/debug/transform/attr.rs:40-50]().

## Mapping Wasm State to Native Registers

A critical part of debugging is inspecting locals and globals. In Wasm, these are logical indices; in native code, they may reside in registers, on the stack, or be optimized away.

### `FunctionFrameInfo` and `CompiledExpression`
The `FunctionFrameInfo` struct [crates/cranelift/src/debug/transform/expression.rs:22-25]() provides the necessary metadata (via `ValueLabelsRanges`) to locate values. Wasmtime uses `CompiledExpression` to build DWARF expressions that can:
1.  Map a Wasm local to a native register using `isa.map_regalloc_reg_to_dwarf` [crates/cranelift/src/debug/transform/expression.rs:181-185]().
2.  Calculate offsets relative to the Frame Pointer (`DW_OP_fbreg`) [crates/cranelift/src/debug/transform/expression.rs:193-195]().
3.  Access the `VMContext` to resolve memories or globals [crates/cranelift/src/debug/transform/expression.rs:159-161]().

### Pointer Wrappers
Wasm pointers are 32-bit offsets into a linear memory. To make these useful in a native debugger, Wasmtime replaces `DW_TAG_pointer_type` with a synthetic wrapper, `WebAssemblyPtrWrapper<T>` [crates/cranelift/src/debug/transform/unit.rs:107-138](). This wrapper allows the debugger to understand that the "pointer" is actually an offset relative to the Wasm memory base.

Sources: [crates/cranelift/src/debug/transform/expression.rs:22-25](), [crates/cranelift/src/debug/transform/expression.rs:181-185](), [crates/cranelift/src/debug/transform/unit.rs:107-138]().

## Stack Walking and Backtraces

Wasmtime maintains a "stack chain" to allow unwinding through interleaved Wasm and host frames.

### Implementation Details
*   **Frame Pointers**: Cranelift is configured with `preserve_frame_pointers = true` to facilitate standard walking [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:18-22]().
*   **Activations**: An `Activation` represents a contiguous sequence of Wasm frames [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:44-48]().
*   **Trap Handling**: When a trap occurs, `Backtrace::new_with_trap_state` captures the PC and FP at the moment of the exception [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:89-94]().

"Stack Walking Entity Map"
```mermaid
graph LR
    subgraph "Runtime Entities"
        StoreOpaque["StoreOpaque"]
        VMStoreContext["VMStoreContext"]
        CallThreadState["CallThreadState"]
    end

    subgraph "Backtrace Logic"
        Backtrace_new["Backtrace::new()"]
        Activation["Activation"]
        visit_frames["wasmtime_unwinder::visit_frames()"]
    end

    StoreOpaque -->|provides| VMStoreContext
    Backtrace_new -->|uses| CallThreadState
    Backtrace_new -->|identifies| Activation
    Activation -->|input to| visit_frames

    classDef CodeEntity fill:#ADD8E6,stroke:#333,stroke-width:2px;
    class StoreOpaque,VMStoreContext,CallThreadState,Backtrace_new,Activation,visit_frames CodeEntity;
```
Sources: [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:73-82](), [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:44-64](), [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:95-112]().

## Native Debugger Integration

Wasmtime supports integration with GDB/LLDB through two primary mechanisms:

### 1. JIT Image Registration
When `Config::debug_info(true)` is enabled, Wasmtime generates a full ELF image in memory containing the transformed DWARF. It then uses the GDB JIT interface (a known symbol `__jit_debug_register_code`) to notify the debugger of the new object's location in memory.

### 2. GDBStub (Optional)
For environments where a native debugger cannot attach directly to the Wasmtime process, Wasmtime includes a `gdbstub` component. This allows Wasmtime to act as a GDB remote serial protocol server.
*   **Breakpoints**: Managed via `BreakpointEdit` and `RegisterBreakpointState` [crates/wasmtime/src/runtime/debug.rs:5-6](), [crates/wasmtime/src/runtime/debug.rs:151-158]().
*   **Stepping**: Wasmtime can perform single-stepping by instrumenting the code or using hardware breakpoints if supported.

### Debugging API Summary

| Function / Type | Purpose | File |
| :--- | :--- | :--- |
| `Store::debug_exit_frames` | Iterates over Wasm frames on the stack | [crates/wasmtime/src/runtime/debug.rs:46-48]() |
| `Store::edit_breakpoints` | Session for adding/removing breakpoints | [crates/wasmtime/src/runtime/debug.rs:151-158]() |
| `Instance::debug_global` | Accesses a Wasm global by index for debugging | [crates/wasmtime/src/runtime/debug.rs:192-194]() |
| `ModulePC` | Represents a module-relative program counter | [crates/wasmtime/src/runtime/debug.rs:24]() |

Sources: [crates/wasmtime/src/runtime/debug.rs:1-158](), [crates/wasmtime/src/runtime/debug.rs:24]().

## Pulley and Debugging
The Pulley interpreter also supports debugging features. It uses the same `debug_exit_frames` infrastructure to provide backtraces even when code is being interpreted rather than JIT-compiled [tests/all/debug.rs:73-147]().

Sources: [tests/all/debug.rs:73-147]().

---

# Page: Trap Handling and Backtraces

# Trap Handling and Backtraces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/func_environ/stack_switching/control_effect.rs](crates/cranelift/src/func_environ/stack_switching/control_effect.rs)
- [crates/cranelift/src/func_environ/stack_switching/instructions.rs](crates/cranelift/src/func_environ/stack_switching/instructions.rs)
- [crates/environ/src/address_map.rs](crates/environ/src/address_map.rs)
- [crates/environ/src/bytes.rs](crates/environ/src/bytes.rs)
- [crates/environ/src/compile/address_map.rs](crates/environ/src/compile/address_map.rs)
- [crates/environ/src/compile/stack_maps.rs](crates/environ/src/compile/stack_maps.rs)
- [crates/environ/src/compile/trap_encoding.rs](crates/environ/src/compile/trap_encoding.rs)
- [crates/environ/src/lib.rs](crates/environ/src/lib.rs)
- [crates/environ/src/obj.rs](crates/environ/src/obj.rs)
- [crates/environ/src/stack_map.rs](crates/environ/src/stack_map.rs)
- [crates/environ/src/stack_switching.rs](crates/environ/src/stack_switching.rs)
- [crates/test-macros/Cargo.toml](crates/test-macros/Cargo.toml)
- [crates/test-macros/src/lib.rs](crates/test-macros/src/lib.rs)
- [crates/test-macros/src/wasmtime_test.rs](crates/test-macros/src/wasmtime_test.rs)
- [crates/wasmtime/src/runtime/gc.rs](crates/wasmtime/src/runtime/gc.rs)
- [crates/wasmtime/src/runtime/gc/disabled/eqref.rs](crates/wasmtime/src/runtime/gc/disabled/eqref.rs)
- [crates/wasmtime/src/runtime/gc/enabled/eqref.rs](crates/wasmtime/src/runtime/gc/enabled/eqref.rs)
- [crates/wasmtime/src/runtime/gc/none_ref.rs](crates/wasmtime/src/runtime/gc/none_ref.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching.rs](crates/wasmtime/src/runtime/vm/stack_switching.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/dummy.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack/dummy.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack/unix.rs)
- [crates/wasmtime/src/runtime/vm/stack_switching/stack/unix/x86_64.rs](crates/wasmtime/src/runtime/vm/stack_switching/stack/unix/x86_64.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/custom/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/miri/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/machports.rs](crates/wasmtime/src/runtime/vm/sys/unix/machports.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs](crates/wasmtime/src/runtime/vm/sys/unix/signals.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/unix/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/unwind.rs](crates/wasmtime/src/runtime/vm/sys/unix/unwind.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/traphandlers.rs](crates/wasmtime/src/runtime/vm/sys/windows/traphandlers.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/vectored_exceptions.rs](crates/wasmtime/src/runtime/vm/sys/windows/vectored_exceptions.rs)
- [examples/linking.rs](examples/linking.rs)
- [tests/all/epoch_interruption.rs](tests/all/epoch_interruption.rs)
- [tests/all/eqref.rs](tests/all/eqref.rs)
- [tests/all/func.rs](tests/all/func.rs)
- [tests/all/host_funcs.rs](tests/all/host_funcs.rs)
- [tests/all/linker.rs](tests/all/linker.rs)
- [tests/all/tags.rs](tests/all/tags.rs)
- [tests/all/traps.rs](tests/all/traps.rs)
- [tests/all/winch_engine_features.rs](tests/all/winch_engine_features.rs)
- [tests/disas/stack-switching/resume-suspend-data-passing.wat](tests/disas/stack-switching/resume-suspend-data-passing.wat)
- [tests/disas/stack-switching/resume-suspend.wat](tests/disas/stack-switching/resume-suspend.wat)
- [tests/disas/stack-switching/symmetric-switch.wat](tests/disas/stack-switching/symmetric-switch.wat)

</details>



Wasmtime uses a combination of hardware signals (traps) and software stack walking to handle WebAssembly execution errors and provide detailed backtraces. The system is designed to bridge the gap between low-level platform exceptions (like segmentation faults or division by zero) and high-level WebAssembly trap semantics.

## Signal-Based Trap Handling

Wasmtime primarily relies on native host signals to catch execution errors. This allows Wasm code to run at near-native speeds without inserting explicit checks for out-of-bounds memory access or integer division by zero.

### Platform Mechanisms

The implementation of trap handling is platform-specific, abstracted behind the `traphandlers` module:

| Platform | Mechanism | Key Code Entity |
| :--- | :--- | :--- |
| **Unix** | POSIX Signals (`SIGSEGV`, `SIGILL`, `SIGFPE`, `SIGBUS`) | `TrapHandler` [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:21-23]() |
| **macOS** | Mach Exception Ports (optional, for compatibility) | `WASMTIME_PORT` [crates/wasmtime/src/runtime/vm/sys/unix/machports.rs:62-62]() |
| **Windows** | Structured Exception Handling (SEH) | `traphandlers.rs` [crates/wasmtime/src/runtime/vm/sys/windows/traphandlers.rs:1-1]() |
| **Pulley** | Software-based checks (no signals) | `pulley.rs` [tests/all/pulley.rs:85-85]() |

### Trap Lifecycle

When a hardware exception occurs, the OS invokes Wasmtime's registered handler. The handler must determine if the faulting instruction belongs to JIT-generated Wasm code.

1.  **Registration**: Wasmtime installs signal handlers using `libc::sigaction` [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:55-61]().
2.  **Detection**: When a signal fires, `trap_handler` is called [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:131-135]().
3.  **Validation**: It checks Thread Local Storage (TLS) via `tls::with` to see if the current thread is executing Wasm [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:143-149]().
4.  **Lookup**: It verifies if the Program Counter (PC) resides within a known Wasm module using `lookup_code` [crates/wasmtime/src/runtime/module.rs:100-100]().
5.  **Unwinding**: If it is a Wasm trap, it initiates an unwind to the nearest `catch_traps` boundary.

**Trap Handling Data Flow**
```mermaid
graph TD
    A["OS Hardware Exception"] --> B["trap_handler (C-ABI)"]
    B --> C["tls::with(|info| ...)"]
    C --> D{"Is Wasm Active?"}
    D -- "No" --> E["Delegate to Previous Handler"]
    D -- "Yes" --> F["info.test_if_trap(regs)"]
    F --> G{"Is PC in Wasm?"}
    G -- "No" --> E
    G -- "Yes" --> H["Handler::resume() / Unwind"]
    
    subgraph "Code Entities"
    B -- "defined in" --> B_File["unix/signals.rs"]
    C -- "uses" --> C_File["traphandlers.rs"]
    F -- "calls" --> F_File["CallThreadState::test_if_trap"]
    end
```
Sources: [crates/wasmtime/src/runtime/vm/sys/unix/signals.rs:131-175](), [crates/wasmtime/src/runtime/vm/traphandlers.rs:52-61]()

## Backtrace Collection

Wasmtime provides a `WasmBacktrace` [tests/all/traps.rs:35-35]() structure that captures the sequence of Wasm frames currently on the stack. This is typically accessed via `Error::downcast_ref::<WasmBacktrace>()` [tests/all/traps.rs:35-35]().

### Stack Walking Mechanism
Wasmtime performs stack walking by:
1.  **Identifying Activations**: Tracking sequences of contiguous Wasm frames. Entry/Exit information (SP, FP, PC) is stored in `CallThreadState` and `VMStoreContext` [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:10-16]().
2.  **Frame Pointer Traversal**: Using `preserve_frame_pointers = true` in Cranelift to walk the stack from the exit FP back to the entry SP [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:19-22]().

### Key Functions
*   `WasmBacktrace::new(store)`: Captures a backtrace for the current execution state [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:73-82]().
*   `wasmtime_unwinder::visit_frames`: A low-level utility that iterates over raw stack frames using platform-specific unwinding info [crates/wasmtime/src/runtime/vm/sys/unix/unwind.rs:10-10]().

**Backtrace Code Entity Map**
```mermaid
graph LR
    subgraph "User Space"
    BT["wasmtime::WasmBacktrace"]
    end

    subgraph "Runtime Logic"
    ACT["Activation (PC, FP, SP)"]
    CTS["CallThreadState"]
    VMSC["VMStoreContext"]
    end

    subgraph "Unwinder"
    WF["wasmtime_unwinder::visit_frames"]
    FC["FrameCursor"]
    end

    BT --> WF
    WF --> ACT
    ACT --> CTS
    ACT --> VMSC
    WF --> FC
```
Sources: [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:10-48](), [crates/wasmtime/src/runtime/debug.rs:136-149]()

## Address Maps and Source Mapping

To translate native machine code addresses (PCs) back to WebAssembly bytecode offsets, Wasmtime maintains an address map.

### `InstructionAddressMap`
The `InstructionAddressMap` [crates/environ/src/address_map.rs:9-17]() links:
*   `srcloc`: A `FilePos` [crates/environ/src/address_map.rs:25-25]() representing the offset in the original `.wasm` file.
*   `code_offset`: The relative offset from the start of the function's compiled code to where this instruction is located, or the region where it starts.

### Address Lookup
When a trap occurs at a specific native PC, Wasmtime:
1.  Calculates the relative offset within the function.
2.  Calls `lookup_file_pos` [crates/environ/src/address_map.rs:170-170]() on the `ELF_WASMTIME_ADDRMAP` section.
3.  Uses a binary search on `offsets` to find the corresponding `FilePos` [crates/environ/src/address_map.rs:179-189]().

Sources: [crates/environ/src/address_map.rs:9-25](), [crates/environ/src/address_map.rs:170-195]()

## Debugging Instrumentation

When `Config::guest_debug(true)` is enabled, Wasmtime switches from signal-based traps to instrumentation-based traps in some configurations [tests/all/debug.rs:14-19](). This allows for more granular control, such as breakpoints.

*   **`debug_exit_frames`**: Iterates through `FrameHandle` objects to inspect local variables and stack values [crates/wasmtime/src/runtime/debug.rs:46-48]().
*   **Breakpoint Patching**: The compiler inserts NOPs or specific instructions that can be patched at runtime to trigger the `DebugHandler` [tests/disas/debug-exceptions.wat:39-39]().

Sources: [crates/wasmtime/src/runtime/debug.rs:32-48](), [tests/all/debug.rs:14-19]()

---

# Page: Profiling and Benchmarking

# Profiling and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo-audit.yml](.github/workflows/cargo-audit.yml)
- [.github/workflows/ci-cron-trigger.yml](.github/workflows/ci-cron-trigger.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/publish-to-cratesio.yml](.github/workflows/publish-to-cratesio.yml)
- [.github/workflows/release-process.yml](.github/workflows/release-process.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [ci/build-src-tarball.sh](ci/build-src-tarball.sh)
- [ci/build-tarballs.sh](ci/build-tarballs.sh)
- [ci/merge-artifacts.sh](ci/merge-artifacts.sh)
- [ci/trigger-release-branch-ci.rs](ci/trigger-release-branch-ci.rs)
- [ci/wasmtime.wxs](ci/wasmtime.wxs)
- [cranelift/README.md](cranelift/README.md)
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
- [crates/test-programs/Cargo.toml](crates/test-programs/Cargo.toml)
- [docs/contributing-building.md](docs/contributing-building.md)
- [docs/contributing-ci.md](docs/contributing-ci.md)
- [docs/contributing-cross-compiling.md](docs/contributing-cross-compiling.md)
- [docs/contributing-release-process.md](docs/contributing-release-process.md)
- [docs/examples-profiling-perf.md](docs/examples-profiling-perf.md)
- [docs/examples-profiling-vtune.md](docs/examples-profiling-vtune.md)
- [docs/stability-tiers.md](docs/stability-tiers.md)
- [docs/stability-wasm-proposals.md](docs/stability-wasm-proposals.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/README.md](examples/README.md)
- [examples/multi.cc](examples/multi.cc)
- [examples/multimemory.c](examples/multimemory.c)
- [examples/multimemory.cc](examples/multimemory.cc)
- [examples/serialize.cc](examples/serialize.cc)
- [examples/threads.cc](examples/threads.cc)
- [examples/wasip1/main.cc](examples/wasip1/main.cc)
- [src/commands/explore.rs](src/commands/explore.rs)

</details>



Wasmtime provides a comprehensive set of tools and integrations for profiling, benchmarking, and analyzing the performance of WebAssembly execution. This page details the native profiler support (perf, VTune, samply), the `bench-api` crate for automated benchmarking, the benchmark suite structure, and the `hot-blocks` Linux-specific analysis tool.

---

## Profiling Integrations

Wasmtime supports several native system profilers by generating detailed metadata to map JIT-compiled code back to Wasm source locations. These integrations facilitate effective hotspot analysis and CPU time attribution during profiling.

### Supported Profilers

- **perf** (Linux): Wasmtime produces symbol map files in `/tmp/perf-PID.map` or JITDump files using a `ProfilingStrategy`. This allows Linux's `perf` tool to attribute samples to Wasm functions.
- **VTune** (Intel® VTune™ Profiler): Provides integration to analyze microarchitecture hotspots.
- **samply**: A sampling profiler targeting macOS and Linux platforms.

### Data Flow and Key Components

During module compilation, Wasmtime’s compiler backend (Cranelift or others) produces both native machine code and associated debugging metadata such as address maps and DWARF info. A profiling agent writes this data to files or memory accessible by profilers.

```mermaid
graph TD
    subgraph CompilationPhase
        WasmCode["Wasm Binary"]
        Compiler["Cranelift Compiler / Backend"]
        MachineCode["Native Machine Code"]
        DebugInfo["Address Map / DWARF Info"]
        
        WasmCode --> Compiler
        Compiler --> MachineCode
        Compiler --> DebugInfo
    end

    subgraph ProfilingExecution
        EngineConfig["Engine Config\n(ProfileStrategy)"]
        ProfilingAgent["Profiling Agent\n(e.g. PerfMap Agent)"]
        MachineCodeExec["JIT Code Execution"]
        MapFile["/tmp/perf-PID.map or JITDump File"]
        
        EngineConfig --> ProfilingAgent
        MachineCode --> MachineCodeExec
        ProfilingAgent --> MapFile
        DebugInfo --> ProfilingAgent
    end

    subgraph Analysis
        SystemProfiler["System Profiler\n(perf, VTune, samply)"]
        ProfileReport["Attributed Profile Report"]
        
        SystemProfiler --> MapFile
        SystemProfiler --> MachineCodeExec
        SystemProfiler --> ProfileReport
    end
```

Profiling strategy is configured within the Wasmtime `Engine`. When enabled, the runtime generates the profiling artifacts on module compilation and maps runtime samples back to Wasm functions utilizing the metadata.

**Sources:**  
- [crates/cli-flags/src/lib.rs:245-280]() (Profiling configuration flags)  
- [src/commands/run.rs:8-21]() (Run command integration with profiling)

---

## The `bench-api` Crate

The `wasmtime-bench-api` crate exposes a C ABI for automated benchmarking of Wasmtime's lifecycle stages: compilation, instantiation, and execution. It facilitates integration with external benchmarking harnesses and custom measurement tools.

### API Design and Usage

The API enforces a strict state-machine lifecycle to ensure benchmark correctness:

```mermaid
stateDiagram-v2
    [*] --> wasm_bench_create: Create Environment
    wasm_bench_create --> wasm_bench_compile: Load & Compile Wasm Module
    wasm_bench_compile --> wasm_bench_instantiate: Instantiate Module
    wasm_bench_instantiate --> wasm_bench_execute: Execute Entrypoint
    wasm_bench_execute --> wasm_bench_instantiate: Re-instantiate (optional)
    wasm_bench_execute --> wasm_bench_free: Cleanup
    wasm_bench_instantiate --> wasm_bench_free
    wasm_bench_compile --> wasm_bench_free
    wasm_bench_free --> [*]
```

### Key Data Structures and Functions

- **`WasmBenchConfig`**: Contains paths for working directory and WASI stdio files (stdin, stdout, stderr), along with hooks (function pointers) for timers to measure compilation, instantiation, and execution phases. These timers are managed externally by benchmarking harnesses (e.g., [`crates/bench-api/src/lib.rs:164-204`]()).

- **`wasm_bench_create(WasmBenchConfig, &mut bench_api)`**: Initializes the Wasmtime environment with the specified configuration.

- **`wasm_bench_compile(bench_api, wasm_bytes_ptr, wasm_bytes_len)`**: Compiles the given Wasm module, invoking the registered compilation start/end callbacks.

- **`wasm_bench_instantiate(bench_api)`**: Instantiates the compiled module, triggering instantiation timers.

- **`wasm_bench_execute(bench_api)`**: Executes the exported entrypoint (e.g., `_start`), using timing callbacks for the execution phase.

- **`wasm_bench_free(bench_api)`**: Frees the benchmarking context and resources.

### Example Usage (Rust snippet)

```rust
let config = WasmBenchConfig {
    working_dir_ptr: working_dir.as_ptr(),
    working_dir_len: working_dir.len(),
    stdout_path_ptr: stdout_path.as_ptr(),
    stdout_path_len: stdout_path.len(),
    stderr_path_ptr: stderr_path.as_ptr(),
    stderr_path_len: stderr_path.len(),
    stdin_path_ptr: std::ptr::null(),
    stdin_path_len: 0,
    compilation_timer: std::ptr::null_mut(),
    compilation_start,
    compilation_end,
    instantiation_timer: std::ptr::null_mut(),
    instantiation_start,
    instantiation_end,
    execution_timer: std::ptr::null_mut(),
    execution_start,
    execution_end,
    execution_flags_ptr: std::ptr::null(),
    execution_flags_len: 0,
};
```

**Sources:**  
- [crates/bench-api/src/lib.rs:1-134]()  
- [crates/bench-api/Cargo.toml:1-40]()

---

## Hot-Blocks Analysis Tool

The `hot-blocks` tool is a Linux-only diagnostic utility designed to profile the performance of Wasmtime-generated machine code at the basic block level. It identifies "hot" code blocks, providing insights to compiler developers for targeted optimizations.

### Architecture and Components

The tool works by:

- Instrumenting the generated machine code to record execution frequency of basic blocks (or using perf/hardware counters).
- Disassembling the hot code blocks (using `Capstone` or Wasmtime's `TargetIsa` backends).
- Mapping disassembled blocks back to Wasm-level operations and function indexes.

```mermaid
graph LR
    subgraph CLI("Hot-Blocks Subcommand")
        HotBlocksCmd["src/bin/wasmtime.rs: Subcommand::HotBlocks"]
    end

    subgraph AnalysisLogic
        Disassembler["disas::Disassembler (src/lib.rs)"]
        Runner["commands::run::RunCommon"]
    end

    subgraph Backend
        Capstone["Capstone / TargetIsa (disassembly backend)"]
    end

    HotBlocksCmd --> Disassembler
    HotBlocksCmd --> Runner
    Disassembler --> Capstone
```

### Usage

The tool is invoked as a subcommand `wasmtime hot-blocks` when compiled with the `hot-blocks` feature enabled on Linux. It outputs annotated disassembly and frequency statistics to help identify optimization targets.

**Sources:**  
- [src/bin/wasmtime.rs:93-95]()  
- [src/lib.rs:12-13]()  
- [src/bin/wasmtime.rs:137-139]()

---

## Benchmark Suite Structure

Wasmtime employs a multi-faceted approach for performance measurement and benchmarking:

### 1. Sightglass Benchmarks

Externally maintained benchmark suite (`sightglass`) measures Wasmtime’s performance over a diverse collection of WebAssembly workloads.

### 2. Crate-level Benches

Individual crates include micro-benchmarks implemented using Rust’s `criterion` framework. Examples include:

- Pooling allocator benchmarks.
- Cranelift IR construction and compilation benchmarks.

### 3. CI-based Performance Tracking

Automated GitHub Actions run benchmarks across pull requests and main branches to detect regressions and ensure performance consistency.

### Shuffling Allocator Integration

To avoid skewed results caused by memory allocation locality, the `bench-api` optionally supports the `shuffling-allocator` feature:

```rust
#[global_allocator]
static ALLOC: shuffling_allocator::ShufflingAllocator<std::alloc::System> =
    shuffling_allocator::wrap!(&std::alloc::System);
```

This randomizes heap object placement to provide more reliable benchmarking results.

**Sources:**  
- [crates/bench-api/src/lib.rs:157-162]()  
- [crates/bench-api/Cargo.toml:22-22]()

---

## Common Profiling CLI Options

Wasmtime offers command-line profiling flags configured via the `wasmtime_cli_flags` crate. These allow users to enable different profiling backends easily:

| Flag                | Description                                        | Code Reference                        |
|---------------------|--------------------------------------------------|-------------------------------------|
| `--profile perfmap`  | Generate `/tmp/perf-PID.map` file for Linux perf | [crates/cli-flags/src/lib.rs:254]() |
| `--profile jitdump`  | Generate JITDump file for advanced perf features | [crates/cli-flags/src/lib.rs:256]() |
| `--profile vtune`   | Enable Intel VTune Profiler integration           | [crates/cli-flags/src/lib.rs:258]() |
| `--profile guest`    | Use built-in Wasm guest profiler                   | [src/commands/serve.rs:68-70]()     |

These options configure the underlying Wasmtime engine's `ProfilingStrategy` to enable symbol mapping and recording for the selected profiler.

**Sources:**  
- [crates/cli-flags/src/lib.rs:245-280]()  
- [src/commands/run.rs:43-81]()

---

# Summary

Wasmtime's profiling and benchmarking infrastructure consists of:

- Profiling integrations that emit map files and debug info for perf, VTune, and samply.
- The `bench-api` crate providing a C API state machine for accurate performance measurement of Wasmtime stages.
- The `hot-blocks` tool for granular basic block execution frequency analysis, primarily on Linux.
- A multi-pronged benchmarking setup including crate-local benches, sightglass, and CI performance tests.
- Configuration flags available to CLI users for enabling and controlling profiling behavior.

This layered approach supports both end-user and Wasmtime contributor needs for performance tuning and regression detection.

---

**All content sources:**  
- [crates/bench-api/src/lib.rs:1-134,157-204]()  
- [crates/bench-api/Cargo.toml:1-40]()  
- [crates/cli-flags/src/lib.rs:245-280]()  
- [src/commands/run.rs:8-81]()  
- [src/bin/wasmtime.rs:90-95,137-139]()  
- [src/lib.rs:12-13]()

---

# Page: Wiggle and Host Bindings

# Wiggle and Host Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/component-macro/src/bindgen.rs](crates/component-macro/src/bindgen.rs)
- [crates/component-macro/tests/codegen.rs](crates/component-macro/tests/codegen.rs)
- [crates/environ/src/compile/module_environ.rs](crates/environ/src/compile/module_environ.rs)
- [crates/environ/src/component/types_builder.rs](crates/environ/src/component/types_builder.rs)
- [crates/environ/src/module.rs](crates/environ/src/module.rs)
- [crates/wasmtime/src/runtime/component/mod.rs](crates/wasmtime/src/runtime/component/mod.rs)
- [crates/wasmtime/src/runtime/component/types.rs](crates/wasmtime/src/runtime/component/types.rs)
- [crates/wasmtime/src/runtime/component/values.rs](crates/wasmtime/src/runtime/component/values.rs)
- [crates/wasmtime/src/runtime/wave/component.rs](crates/wasmtime/src/runtime/wave/component.rs)
- [crates/wast/src/component.rs](crates/wast/src/component.rs)
- [crates/wiggle/Cargo.toml](crates/wiggle/Cargo.toml)
- [crates/wiggle/generate/Cargo.toml](crates/wiggle/generate/Cargo.toml)
- [crates/wiggle/generate/src/codegen_settings.rs](crates/wiggle/generate/src/codegen_settings.rs)
- [crates/wiggle/generate/src/config.rs](crates/wiggle/generate/src/config.rs)
- [crates/wiggle/generate/src/funcs.rs](crates/wiggle/generate/src/funcs.rs)
- [crates/wiggle/generate/src/lib.rs](crates/wiggle/generate/src/lib.rs)
- [crates/wiggle/generate/src/module_trait.rs](crates/wiggle/generate/src/module_trait.rs)
- [crates/wiggle/generate/src/names.rs](crates/wiggle/generate/src/names.rs)
- [crates/wiggle/generate/src/types/error.rs](crates/wiggle/generate/src/types/error.rs)
- [crates/wiggle/generate/src/types/flags.rs](crates/wiggle/generate/src/types/flags.rs)
- [crates/wiggle/generate/src/types/handle.rs](crates/wiggle/generate/src/types/handle.rs)
- [crates/wiggle/generate/src/types/mod.rs](crates/wiggle/generate/src/types/mod.rs)
- [crates/wiggle/generate/src/types/record.rs](crates/wiggle/generate/src/types/record.rs)
- [crates/wiggle/generate/src/types/variant.rs](crates/wiggle/generate/src/types/variant.rs)
- [crates/wiggle/generate/src/wasmtime.rs](crates/wiggle/generate/src/wasmtime.rs)
- [crates/wiggle/macro/Cargo.toml](crates/wiggle/macro/Cargo.toml)
- [crates/wiggle/macro/src/lib.rs](crates/wiggle/macro/src/lib.rs)
- [crates/wiggle/src/guest_error.rs](crates/wiggle/src/guest_error.rs)
- [crates/wiggle/src/guest_type.rs](crates/wiggle/src/guest_type.rs)
- [crates/wiggle/src/lib.rs](crates/wiggle/src/lib.rs)
- [crates/wiggle/test-helpers/Cargo.toml](crates/wiggle/test-helpers/Cargo.toml)
- [crates/wiggle/test-helpers/examples/tracing.rs](crates/wiggle/test-helpers/examples/tracing.rs)
- [crates/wiggle/test-helpers/src/lib.rs](crates/wiggle/test-helpers/src/lib.rs)
- [crates/wiggle/tests/errors.rs](crates/wiggle/tests/errors.rs)
- [crates/wit-bindgen/src/lib.rs](crates/wit-bindgen/src/lib.rs)
- [crates/wit-bindgen/src/rust.rs](crates/wit-bindgen/src/rust.rs)
- [crates/wit-bindgen/src/types.rs](crates/wit-bindgen/src/types.rs)
- [examples/serialize.rs](examples/serialize.rs)
- [tests/all/component_model/aot.rs](tests/all/component_model/aot.rs)
- [tests/all/component_model/bindgen.rs](tests/all/component_model/bindgen.rs)
- [tests/all/component_model/bindgen/ownership.rs](tests/all/component_model/bindgen/ownership.rs)
- [tests/all/component_model/bindgen/results.rs](tests/all/component_model/bindgen/results.rs)
- [tests/all/module.rs](tests/all/module.rs)
- [tests/all/module_serialize.rs](tests/all/module_serialize.rs)

</details>



This page provides an overview of the code generation frameworks used in Wasmtime to bridge the gap between WebAssembly guests and the Rust host. Wasmtime employs two primary systems for generating these bindings: **Wiggle**, used for WASI Preview 1 (WITX-based) interfaces, and **wit-bindgen**, used for the WebAssembly Component Model (WIT-based) interfaces.

## High-Level Architecture

The host binding system serves as the translation layer between the WebAssembly execution environment and idiomatic Rust. It handles memory safety, data marshaling, and the mapping of WebAssembly types to Rust types.

### Binding Ecosystem Map

```mermaid
graph TD
    subgraph "Interface Definitions"
        WITX["WITX (WASI P1)"]
        WIT["WIT (Component Model)"]
    end

    subgraph "Code Generators"
        Wiggle["Wiggle Framework (crates/wiggle)"]
        WitBindgen["WIT Bindgen (crates/wit-bindgen)"]
    end

    subgraph "Output Entities"
        WiggleTrait["Host Trait Implementation"]
        WiggleMem["GuestMemory Access"]
        WitBindgenMacro["bindgen! macro (wasmtime::component::bindgen!)"]
        WitComponent["Component Bindings"]
    end

    WITX --> Wiggle
    WIT --> WitBindgen

    Wiggle --> WiggleTrait
    Wiggle --> WiggleMem
    
    WitBindgen --> WitBindgenMacro
    WitBindgenMacro --> WitComponent
```
**Sources:** [crates/wiggle/macro/src/lib.rs:5-30](), [crates/wit-bindgen/src/lib.rs:67-84]()

---

## Wiggle Framework

Wiggle is a framework specifically designed to generate Rust code from `*.witx` files, which were the foundation for early WASI specifications. It focuses on providing safe access to guest linear memory and generating traits that host developers must implement to provide WASI functionality.

### Key Components
*   **`GuestMemory`**: A safe abstraction over WebAssembly linear memory, handling both shared and unshared memory variants [crates/wiggle/src/lib.rs:43-46](). It provides methods like `read`, `write`, `as_cow`, and `as_slice` for interacting with guest memory [crates/wiggle/src/lib.rs:63-158]().
*   **`GuestType`**: A trait defined in `wiggle::guest_type` that specifies how Rust types correspond to WebAssembly types in guest memory, including alignment and byte order [crates/wiggle/src/guest_type.rs:25-49]().
*   **`from_witx!`**: The primary entry point macro in `wiggle-macro` that consumes WITX definitions and produces Rust modules, including host traits and ABI functions [crates/wiggle/macro/src/lib.rs:141-156]().

For detailed information on guest memory access patterns and the proc-macro system, see [Wiggle Framework](#9.1).

**Sources:** [crates/wiggle/src/lib.rs:1-53](), [crates/wiggle/src/guest_type.rs:25-49](), [crates/wiggle/macro/src/lib.rs:141-156]()

---

## WIT Bindgen

`wit-bindgen` is the successor to Wiggle, designed for the WebAssembly Component Model. It uses the WIT (WebAssembly Interface Type) IDL to generate high-level, idiomatic Rust bindings for both imports and exports.

### Core Mechanisms
*   **`bindgen!` Macro**: The main interface for users to generate bindings within their Rust code, typically invoked as `wasmtime::component::bindgen!` [crates/wasmtime/src/runtime/component/mod.rs:23-25](). It parses configuration options and WIT definitions to produce Rust code [crates/component-macro/src/bindgen.rs:78-175]().
*   **Ownership Models**: The `Opts` struct in `wit-bindgen` allows configuring `Ownership` as either `Owning` or `Borrowing`. This determines whether generated types will contain owned values or references, which can optimize performance by avoiding unnecessary allocations when passing data across the host-guest boundary [crates/wit-bindgen/src/lib.rs:108-127]().
*   **Interface Mapping**: The `with` configuration option in `Opts` allows remapping WIT interface names to existing Rust module paths, enabling integration with pre-existing Rust types [crates/wit-bindgen/src/lib.rs:145-146]().

For details on the component-macro crate and WIT-to-Rust type mapping, see [WIT Bindgen](#9.2).

**Sources:** [crates/wit-bindgen/src/lib.rs:67-124](), [crates/component-macro/src/bindgen.rs:15-21](), [crates/wasmtime/src/runtime/component/mod.rs:23-25]()

---

## Code Entity Relationship

The following diagram illustrates how the macro configurations translate into the internal generator state for `wit-bindgen`.

```mermaid
classDiagram
    direction LR
    class Config {
        +Opts opts
        +Resolve resolve
        +WorldId world
        +files: Vec<PathBuf>
        +include_generated_code_from_file: bool
        +expand() TokenStream
    }
    class Opts {
        +rustfmt: bool
        +trappable_error_type: Vec<TrappableError>
        +ownership: Ownership
        +only_interfaces: bool
        +with: HashMap<String, String>
        +named_imports: HashMap<String, String>
        +additional_derive_attributes: Vec<String>
        +stringify: bool
        +debug: bool
        +wasmtime_crate: Option<String>
        +anyhow: bool
    }
    class Wasmtime {
        +Source src
        +Opts opts
        +import_interfaces: IndexMap<InterfaceId, ImportInterface>
        +exports: Exports
        +types: Types
        +sizes: SizeAlign
        +interface_names: HashMap<InterfaceId, InterfaceName>
        +generate(&mut Resolve, WorldId) -> String
    }
    class InterfaceName {
        <<enum>>
        Remapped { name_at_root: String, local_path: Vec<String> }
        Path(Vec<String>)
    }
    class ImportInterface {
        +contents: String
        +name: InterfaceName
        +all_func_flags: FunctionFlags
        +in_world: bool
    }
    class Exports {
        +fields: BTreeMap<String, ExportField>
        +modules: Vec<(String, InterfaceName)>
        +funcs: Vec<String>
    }
    class Types {
        // Internal type mapping structures
    }
    class Source {
        // Generated code buffer
    }

    Config --|> Opts : "contains"
    Config ..> Wasmtime : "calls generate with"
    Wasmtime --|> Opts : "uses"
    Wasmtime --|> Source : "writes to"
    Wasmtime --|> Types : "manages"
    Wasmtime --|> Exports : "manages"
    Wasmtime --|> InterfaceName : "uses for naming"
    Wasmtime --|> ImportInterface : "stores imported interfaces"

    Config : `bindgen!` macro input [crates/component-macro/src/bindgen.rs:15-21]()
    Opts : Configuration for code generation [crates/wit-bindgen/src/lib.rs:129-194]()
    Wasmtime : Main generator logic [crates/wit-bindgen/src/lib.rs:67-86]()
    InterfaceName : How interfaces are named in generated code [crates/wit-bindgen/src/lib.rs:41-64]()
    ImportInterface : Details of an imported interface [crates/wit-bindgen/src/lib.rs:88-94]()
    Exports : Details of exported items [crates/wit-bindgen/src/lib.rs:97-101]()
```
**Sources:** [crates/component-macro/src/bindgen.rs:15-21](), [crates/wit-bindgen/src/lib.rs:67-84](), [crates/wit-bindgen/src/lib.rs:127-192](), [crates/wit-bindgen/src/lib.rs:41-64](), [crates/wit-bindgen/src/lib.rs:88-94](), [crates/wit-bindgen/src/lib.rs:97-101]()

## Summary of Framework Differences

| Feature | Wiggle | WIT Bindgen |
| :--- | :--- | :--- |
| **IDL Format** | WITX (S-Expressions) | WIT |
| **Primary Target** | WASI Preview 1 | Component Model / Preview 2+ |
| **Memory Model** | Linear Memory (Raw offsets, `GuestPtr`) | Abstract Component Types, Canonical ABI |
| **Macro** | `from_witx!` [crates/wiggle/macro/src/lib.rs:141-156]() | `bindgen!` [crates/wasmtime/src/runtime/component/mod.rs:23-25]() |
| **Error Handling** | `UserErrorConversion` trait, `GuestError` [crates/wiggle/src/guest_error.rs:1-10]() | `Result<T, E>` mapping, `anyhow::Result` option [crates/wit-bindgen/src/lib.rs:184-186]() |
| **Ownership Control** | Implicit (copy/borrow based on WITX) | Explicit `Ownership` option (`Owning`, `Borrowing`) [crates/wit-bindgen/src/lib.rs:108-127]() |

**Sources:** [crates/wiggle/macro/src/lib.rs:5-46](), [crates/wit-bindgen/src/lib.rs:127-192](), [crates/wiggle/src/guest_error.rs:1-10](), [crates/wasmtime/src/runtime/component/mod.rs:23-25]()

---

# Page: Wiggle Framework

# Wiggle Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wiggle/Cargo.toml](crates/wiggle/Cargo.toml)
- [crates/wiggle/generate/Cargo.toml](crates/wiggle/generate/Cargo.toml)
- [crates/wiggle/generate/src/codegen_settings.rs](crates/wiggle/generate/src/codegen_settings.rs)
- [crates/wiggle/generate/src/config.rs](crates/wiggle/generate/src/config.rs)
- [crates/wiggle/generate/src/funcs.rs](crates/wiggle/generate/src/funcs.rs)
- [crates/wiggle/generate/src/lib.rs](crates/wiggle/generate/src/lib.rs)
- [crates/wiggle/generate/src/module_trait.rs](crates/wiggle/generate/src/module_trait.rs)
- [crates/wiggle/generate/src/names.rs](crates/wiggle/generate/src/names.rs)
- [crates/wiggle/generate/src/types/error.rs](crates/wiggle/generate/src/types/error.rs)
- [crates/wiggle/generate/src/types/flags.rs](crates/wiggle/generate/src/types/flags.rs)
- [crates/wiggle/generate/src/types/handle.rs](crates/wiggle/generate/src/types/handle.rs)
- [crates/wiggle/generate/src/types/mod.rs](crates/wiggle/generate/src/types/mod.rs)
- [crates/wiggle/generate/src/types/record.rs](crates/wiggle/generate/src/types/record.rs)
- [crates/wiggle/generate/src/types/variant.rs](crates/wiggle/generate/src/types/variant.rs)
- [crates/wiggle/generate/src/wasmtime.rs](crates/wiggle/generate/src/wasmtime.rs)
- [crates/wiggle/macro/Cargo.toml](crates/wiggle/macro/Cargo.toml)
- [crates/wiggle/macro/src/lib.rs](crates/wiggle/macro/src/lib.rs)
- [crates/wiggle/src/guest_error.rs](crates/wiggle/src/guest_error.rs)
- [crates/wiggle/src/guest_type.rs](crates/wiggle/src/guest_type.rs)
- [crates/wiggle/src/lib.rs](crates/wiggle/src/lib.rs)
- [crates/wiggle/test-helpers/Cargo.toml](crates/wiggle/test-helpers/Cargo.toml)
- [crates/wiggle/test-helpers/examples/tracing.rs](crates/wiggle/test-helpers/examples/tracing.rs)
- [crates/wiggle/test-helpers/src/lib.rs](crates/wiggle/test-helpers/src/lib.rs)
- [crates/wiggle/tests/atoms.rs](crates/wiggle/tests/atoms.rs)
- [crates/wiggle/tests/errors.rs](crates/wiggle/tests/errors.rs)
- [crates/wiggle/tests/flags.rs](crates/wiggle/tests/flags.rs)
- [crates/wiggle/tests/handles.rs](crates/wiggle/tests/handles.rs)
- [crates/wiggle/tests/ints.rs](crates/wiggle/tests/ints.rs)
- [crates/wiggle/tests/pointers.rs](crates/wiggle/tests/pointers.rs)
- [crates/wiggle/tests/strings.rs](crates/wiggle/tests/strings.rs)
- [crates/wiggle/tests/wasi.rs](crates/wiggle/tests/wasi.rs)

</details>



Wiggle is a code generation framework used within Wasmtime to bridge the gap between WebAssembly guest memory and host-side Rust implementations. It primarily consumes **WITX** (an extension of the WebAssembly Interface Types format) to generate safe, idiomatic Rust traits and types that handle the complexities of guest memory layout, pointer validation, and error conversion.

## Overview and Purpose

Wiggle automates the generation of "glue code" required for host calls. Its core responsibilities include:
1.  **Memory Safety**: Providing the `GuestPtr` and `GuestMemory` abstractions to safely access WebAssembly linear memory, handling bounds checking and alignment [crates/wiggle/src/lib.rs:43-46]().
2.  **Type Mapping**: Translating WITX types (enums, structs, handles, etc.) into Rust representations that implement the `GuestType` trait [crates/wiggle/src/guest_type.rs:25-49]().
3.  **Trait Generation**: Creating Rust traits that host implementors must fulfill, allowing the host to use "rich" Rust types while the generated code handles the flattening to WebAssembly ABI types [crates/wiggle/macro/src/lib.rs:22-26]().
4.  **Async Support**: Generating both synchronous and asynchronous bindings for host functions [crates/wiggle/generate/src/funcs.rs:85-138]().

### Data Flow: WITX to Host Implementation

The following diagram illustrates how a WITX definition is transformed into a functional host call within Wasmtime.

**Wiggle Generation and Execution Flow**
```mermaid
graph TD
    subgraph "Build Time (proc-macro)"
        WITX["WITX Definition"] --> Macro["wiggle::from_witx!"]
        Macro --> GenTypes["Generated Types (GuestType)"]
        Macro --> GenTrait["Generated Module Trait"]
        Macro --> GenLinker["add_to_linker Function"]
    end

    subgraph "Runtime (Host Call)"
        Wasm["Wasm Guest Call"] --> Trampoline["Wasmtime Trampoline"]
        Trampoline --> WiggleABI["Wiggle ABI Wrapper"]
        WiggleABI --> MemAccess["GuestMemory Access"]
        MemAccess --> Validate["validate_size_align()"]
        WiggleABI --> HostImpl["User Trait Implementation"]
    end

    GenTrait -.-> HostImpl
    GenLinker -.-> WiggleABI
```
Sources: [crates/wiggle/macro/src/lib.rs:5-29](), [crates/wiggle/generate/src/wasmtime.rs:9-68](), [crates/wiggle/generate/src/funcs.rs:11-18]()

---

## Guest Memory Access

Wiggle uses a specialized system to interact with the guest's linear memory. This system ensures that the host cannot accidentally violate Rust's aliasing rules or access out-of-bounds memory.

### GuestMemory and GuestPtr
The `GuestMemory` enum represents the guest's linear memory. It distinguishes between `Unshared` memory (exclusive host access) and `Shared` memory (using `UnsafeCell<u8>` for atomics) [crates/wiggle/src/lib.rs:43-46]().

`GuestPtr<T>` is a handle to a location in guest memory. It does not contain a raw pointer but rather a 32-bit offset [crates/wiggle/src/guest_type.rs:150-154](). To access the underlying data, the host must use `GuestMemory` methods which perform validation.

### Implementation Details: Validation
Before any read or write, Wiggle validates the memory region:
*   **Bounds Checking**: Ensuring the `offset + size` does not exceed the memory boundary [crates/wiggle/src/lib.rs:132-134]().
*   **Alignment**: Verifying the offset is a multiple of the type's required alignment [crates/wiggle/src/guest_type.rs:31]().

**Memory Access Pattern**
```mermaid
sequenceDiagram
    participant H as Host Logic
    participant GM as GuestMemory
    participant GP as GuestPtr<T>
    participant T as GuestType Trait

    H->>GM: read(guest_ptr)
    GM->>T: T::read(self, guest_ptr)
    T->>GM: validate_size_align(offset, size)
    GM-->>T: &[UnsafeCell<u8>] (Host Slice)
    T->>T: From Little Endian
    T-->>H: Result<T, GuestError>
```
Sources: [crates/wiggle/src/lib.rs:63-68](), [crates/wiggle/src/guest_type.rs:71-93]()

---

## The GuestType Trait

The `GuestType` trait is the heart of Wiggle's type system. It defines how a type is represented in guest memory and how to move it between the host and guest [crates/wiggle/src/guest_type.rs:25-49]().

| Method | Purpose |
| :--- | :--- |
| `guest_size()` | Returns size in bytes in guest memory [crates/wiggle/src/guest_type.rs:27]() |
| `guest_align()` | Returns required alignment [crates/wiggle/src/guest_type.rs:31]() |
| `read()` | Reads value from `GuestMemory` into host representation [crates/wiggle/src/guest_type.rs:41]() |
| `write()` | Writes host value into `GuestMemory` [crates/wiggle/src/guest_type.rs:48]() |

### GuestTypeTransparent
For types where the host and guest representations are bit-for-bit identical (e.g., primitive integers), Wiggle uses the `GuestTypeTransparent` marker trait [crates/wiggle/src/guest_type.rs:60](). This allows optimizations like `as_slice`, which returns a direct reference to guest memory instead of copying [crates/wiggle/src/lib.rs:131-137]().

Sources: [crates/wiggle/src/guest_type.rs:1-60](), [crates/wiggle/src/lib.rs:131-137]()

---

## Code Generation Pipeline

Wiggle operates via the `from_witx!` macro, which triggers a multi-stage generation process [crates/wiggle/macro/src/lib.rs:141-156]().

### 1. Configuration and Parsing
The macro parses a configuration block that specifies the WITX files, error mappings, and async preferences [crates/wiggle/generate/src/config.rs:168-176]().
*   **Errors**: Maps WITX error enums to "rich" host error types [crates/wiggle/macro/src/lib.rs:36-39]().
*   **Async**: Identifies which functions should be generated as `async` [crates/wiggle/generate/src/config.rs:59-65]().

### 2. Type Definition (`types` module)
Wiggle generates Rust structs and enums for every `typename` in the WITX document [crates/wiggle/generate/src/lib.rs:22-24](). It automatically implements `GuestType` for these generated types.

### 3. Module Traits
For every WITX `module`, Wiggle generates a Rust trait. The trait methods use idiomatic Rust types (e.g., returning `Result<T, Error>`) rather than the raw integers used at the WebAssembly boundary [crates/wiggle/generate/src/lib.rs:56-76]().

### 4. Wasmtime Integration
If the `wasmtime` feature is enabled, Wiggle generates an `add_to_linker` function [crates/wiggle/generate/src/wasmtime.rs:43-47](). This function wraps the trait methods in an ABI-compliant layer that:
1.  Retrieves the `memory` export from the caller [crates/wiggle/generate/src/wasmtime.rs:118-120]().
2.  Wraps the raw guest memory in a `GuestMemory` instance [crates/wiggle/generate/src/wasmtime.rs:125-131]().
3.  Calls the host's trait implementation [crates/wiggle/generate/src/wasmtime.rs:134]().
4.  Converts the result back into Wasm-compatible primitives [crates/wiggle/generate/src/wasmtime.rs:134]().

**Code Entity Association**
```mermaid
classDiagram
    class Config {
        +WitxConf witx
        +ErrorConf errors
        +AsyncConf async_
    }
    class CodegenSettings {
        +bool wasmtime
        +bool mutable
        +get_async()
    }
    class GuestMemory {
        <<enumeration>>
        Unshared
        Shared
        +read()
        +write()
    }
    class GuestType {
        <<trait>>
        +guest_size()
        +read()
        +write()
    }

    Config --> CodegenSettings : builds
    CodegenSettings --> WiggleABI : configures
    WiggleABI ..> GuestMemory : uses
    GuestMemory ..> GuestType : invokes
```
Sources: [crates/wiggle/generate/src/config.rs:12-19](), [crates/wiggle/generate/src/codegen_settings.rs:1-20](), [crates/wiggle/src/lib.rs:43-46](), [crates/wiggle/src/guest_type.rs:25-49]()

---

## Error Handling and Conversion

Wiggle provides a sophisticated mechanism for error propagation through the `UserErrorConversion` trait.

When a WITX function returns an `expected` type (an error enum), the host implementation can return a complex Rust error (e.g., `anyhow::Error` or a custom enum). Wiggle generates a `UserErrorConversion` trait that the host must implement to define how these rich errors map back to the simple WITX error codes [crates/wiggle/generate/src/lib.rs:51-55]().

### Trappable Errors
If an error is marked as `trappable` in the macro configuration, the generated code allows the host to either return a standard error code or immediately terminate execution with a WebAssembly trap [crates/wiggle/macro/src/lib.rs:40-43]().

Sources: [crates/wiggle/generate/src/lib.rs:39-55](), [crates/wiggle/macro/src/lib.rs:123-135](), [crates/wiggle/tests/errors.rs:28-44]()

---

# Page: WIT Bindgen

# WIT Bindgen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/component-macro/src/bindgen.rs](crates/component-macro/src/bindgen.rs)
- [crates/component-macro/tests/codegen.rs](crates/component-macro/tests/codegen.rs)
- [crates/environ/src/compile/module_environ.rs](crates/environ/src/compile/module_environ.rs)
- [crates/environ/src/component/types_builder.rs](crates/environ/src/component/types_builder.rs)
- [crates/environ/src/module.rs](crates/environ/src/module.rs)
- [crates/wasmtime/src/runtime/component/mod.rs](crates/wasmtime/src/runtime/component/mod.rs)
- [crates/wasmtime/src/runtime/component/types.rs](crates/wasmtime/src/runtime/component/types.rs)
- [crates/wasmtime/src/runtime/component/values.rs](crates/wasmtime/src/runtime/component/values.rs)
- [crates/wasmtime/src/runtime/wave/component.rs](crates/wasmtime/src/runtime/wave/component.rs)
- [crates/wast/src/component.rs](crates/wast/src/component.rs)
- [crates/wit-bindgen/src/lib.rs](crates/wit-bindgen/src/lib.rs)
- [crates/wit-bindgen/src/rust.rs](crates/wit-bindgen/src/rust.rs)
- [crates/wit-bindgen/src/types.rs](crates/wit-bindgen/src/types.rs)
- [examples/serialize.rs](examples/serialize.rs)
- [tests/all/component_model/aot.rs](tests/all/component_model/aot.rs)
- [tests/all/component_model/bindgen.rs](tests/all/component_model/bindgen.rs)
- [tests/all/component_model/bindgen/ownership.rs](tests/all/component_model/bindgen/ownership.rs)
- [tests/all/component_model/bindgen/results.rs](tests/all/component_model/bindgen/results.rs)
- [tests/all/module.rs](tests/all/module.rs)
- [tests/all/module_serialize.rs](tests/all/module_serialize.rs)

</details>



The `wit-bindgen` system in Wasmtime is the code generation engine that bridges the WebAssembly Component Model's **WIT (WebAssembly Interface Type)** definitions with native Rust code. It enables high-level, type-safe communication between the Wasmtime host and guest components by automatically generating the necessary boilerplate for data marshaling, memory management, and interface implementation.

## Overview and Purpose

The primary goal of WIT Bindgen is to translate WIT files—which describe functions, records, variants, and resources—into Rust traits and structures. This allows:
1.  **Host Implementation**: Host developers implement Rust traits to provide functionality to the guest.
2.  **Guest Invocation**: Host developers call generated Rust methods to invoke exported guest functionality.
3.  **Type Safety**: WIT types like `list<string>` or `variant` are mapped to idiomatic Rust types like `Vec<String>` or `enum`.

While `wit-bindgen` exists as a standalone project, Wasmtime includes an internal-only version tailored specifically for its runtime requirements [crates/wit-bindgen/src/lib.rs:1-6]().

## System Architecture

The bindgen process involves several layers, moving from WIT source files to a generated `TokenStream` that is eventually compiled by `rustc`.

### Bindgen Data Flow

The following diagram illustrates how a WIT definition is transformed into Rust code within the Wasmtime environment.

**WIT to Rust Transformation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        WIT["WIT Files (.wit)"]
        Macro["bindgen! Macro Call"]
    end

    subgraph "Code Entity Space (component-macro)"
        Config["Config (bindgen.rs)"]
        ParseSource["parse_source()"]
        Expand["expand()"]
    end

    subgraph "Generation Space (wit-bindgen)"
        Wasmtime["Wasmtime Struct (lib.rs)"]
        Types["Types::analyze()"]
        RustGen["RustGenerator Trait"]
        Source["Source Buffer"]
    end

    WIT --> ParseSource
    Macro --> Config
    Config --> Expand
    Expand --> Wasmtime
    Wasmtime --> Types
    Types --> RustGen
    RustGen --> Source
    Source --> Expand
    Expand --> RustCode["Generated Rust Tokens"]
```
Sources: [crates/component-macro/src/bindgen.rs:23-27](), [crates/wit-bindgen/src/lib.rs:67-84](), [crates/wit-bindgen/src/types.rs:46-51]()

## The `bindgen!` Macro

The entry point for most users is the `wasmtime::component::bindgen!` macro, implemented in the `component-macro` crate. This macro parses configuration options and invokes the underlying generator.

### Configuration Options
The `Config` struct in `component-macro` defines how the macro interprets its input [crates/component-macro/src/bindgen.rs:15-21](). Key options include:

*   **path**: Path to the WIT files [crates/component-macro/src/bindgen.rs:94-96]().
*   **world**: The specific WIT world to generate bindings for [crates/component-macro/src/bindgen.rs:97-102]().
*   **with**: Remaps WIT interfaces to existing Rust paths, preventing duplicate code generation [crates/wit-bindgen/src/lib.rs:143-143]().
*   **trappable_error_type**: Maps WIT error variants to specific Rust error types [crates/wit-bindgen/src/lib.rs:133-133]().
*   **ownership**: Determines if generated types should be `Owning` or `Borrowing` [crates/wit-bindgen/src/lib.rs:108-124]().

### Macro Expansion
The `expand` function is the core of the proc-macro. it takes the parsed `Config`, runs the generator, and returns a `TokenStream` [crates/component-macro/src/bindgen.rs:23-75](). If the `WASMTIME_DEBUG_BINDGEN` environment variable is set, it writes the generated code to a file for easier debugging [crates/component-macro/src/bindgen.rs:33-40]().

## WIT to Rust Type Mapping

The `RustGenerator` trait and the `Types` analyzer define how WIT constructs map to Rust.

### Ownership and Lifetimes
A critical aspect of bindgen is deciding when to use owned types (like `String`) versus borrowed types (like `&str`).
*   **Owned**: Default for most results and imports where the host must own the data [crates/wit-bindgen/src/rust.rs:57-61]().
*   **Borrowed**: Used for parameters in exported functions to avoid unnecessary allocations [crates/wit-bindgen/src/rust.rs:49-56]().

### Type Mapping Table

| WIT Type | Rust Type (Owned) | Rust Type (Borrowed) |
| :--- | :--- | :--- |
| `u32`, `s32` | `u32`, `i32` | Same |
| `string` | `String` | `&str` |
| `list<T>` | `Vec<T>` | `&[T]` |
| `option<T>` | `Option<T>` | `Option<T>` |
| `result<T, E>` | `Result<T, E>` | `Result<T, E>` |
| `resource` | `Resource<T>` | `Resource<T>` |
| `future<T>` | `wasmtime::component::FutureReader<T>` | `wasmtime::component::FutureReader<T>` |
| `stream<T>` | `wasmtime::component::StreamReader<T>` | `wasmtime::component::StreamReader<T>` |
| `error-context` | `wasmtime::component::ErrorContext` | `wasmtime::component::ErrorContext` |

Sources: [crates/wit-bindgen/src/rust.rs:34-67](), [crates/wit-bindgen/src/rust.rs:141-152](), [crates/wit-bindgen/src/rust.rs:177-182](), [crates/wit-bindgen/src/rust.rs:183-187](), [crates/wit-bindgen/src/rust.rs:62-65]()

### The Type Analyzer
The `Types::analyze` function performs a transitively closed analysis of all types in a WIT world [crates/wit-bindgen/src/types.rs:46-51](). It tracks properties like:
*   `has_list`: Whether the type contains a list (requiring allocation) [crates/wit-bindgen/src/types.rs:24-25]().
*   `has_handle`: Whether the type contains a resource handle [crates/wit-bindgen/src/types.rs:27-28]().
*   `borrowed`/`owned`: Whether the type is used in a context that requires ownership or allows borrowing [crates/wit-bindgen/src/types.rs:10-18]().

## Implementation Details

### Internal Data Structures
The `Wasmtime` struct coordinates the generation process [crates/wit-bindgen/src/lib.rs:67-84]():
*   `src`: A `Source` buffer that accumulates the generated Rust code [crates/wit-bindgen/src/lib.rs:68-68]().
*   `interface_names`: Maps WIT `InterfaceId` to the generated Rust module path [crates/wit-bindgen/src/lib.rs:76-76]().
*   `trappable_errors`: Stores the mapping for errors that should be treated as traps [crates/wit-bindgen/src/lib.rs:78-78]().

### Function Generation
Functions are generated based on their context (import vs. export).
*   **Imports**: The generator creates a trait (e.g., `Host`) that the user must implement. It also generates an `add_to_linker` function to register these implementations [tests/all/component_model/bindgen.rs:185-192]().
*   **Exports**: The generator creates a struct (named after the World) with methods that wrap the low-level `wasmtime::component::Func::call` logic [tests/all/component_model/bindgen.rs:54-56]().

### Error Handling
Bindgen supports two primary error models:
1.  **WIT Results**: Standard `result<T, E>` in WIT becomes `Result<T, E>` in Rust [crates/wit-bindgen/src/rust.rs:148-152]().
2.  **Trappable Errors**: Using `trappable_error_type`, a WIT error can be mapped to a host-side error that terminates execution (a trap) [crates/wit-bindgen/src/lib.rs:133-133]().

**Entity Mapping: WIT to Generated Code**
```mermaid
classDiagram
    class WIT_World {
        +Function[] imports
        +Function[] exports
        +Interface[] interfaces
    }

    class Generated_Rust_Struct {
        +instantiate()
        +call_exported_func()
    }

    class Generated_Host_Trait {
        <<interface>>
        +host_function_impl()
    }

    WIT_World --> Generated_Rust_Struct : "Generates Export Wrappers"
    WIT_World --> Generated_Host_Trait : "Generates Import Requirements"
    
    note for Generated_Rust_Struct "Found in: NoImports (example)"
    note for Generated_Host_Trait "Found in: Host (example)"
```
Sources: [tests/all/component_model/bindgen.rs:17-29](), [tests/all/component_model/bindgen.rs:54-56](), [tests/all/component_model/bindgen.rs:185-189]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/codegen/src/isa/pulley_shared/abi.rs](cranelift/codegen/src/isa/pulley_shared/abi.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst.isle](cranelift/codegen/src/isa/pulley_shared/inst.isle)
- [cranelift/codegen/src/isa/pulley_shared/inst/args.rs](cranelift/codegen/src/isa/pulley_shared/inst/args.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs](cranelift/codegen/src/isa/pulley_shared/inst/emit.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst/mod.rs](cranelift/codegen/src/isa/pulley_shared/inst/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/lower.isle](cranelift/codegen/src/isa/pulley_shared/lower.isle)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/pulley_shared/lower/isle.rs](cranelift/codegen/src/isa/pulley_shared/lower/isle.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/filetests/filetests/isa/pulley32/call.clif](cranelift/filetests/filetests/isa/pulley32/call.clif)
- [cranelift/filetests/filetests/isa/pulley64/call.clif](cranelift/filetests/filetests/isa/pulley64/call.clif)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/isle/docs/language-reference.md](cranelift/isle/docs/language-reference.md)
- [cranelift/isle/isle/build.rs](cranelift/isle/isle/build.rs)
- [cranelift/isle/isle/isle_examples/run/tuple_variants.isle](cranelift/isle/isle/isle_examples/run/tuple_variants.isle)
- [cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs](cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs)
- [cranelift/isle/isle/src/ast.rs](cranelift/isle/isle/src/ast.rs)
- [cranelift/isle/isle/src/codegen.rs](cranelift/isle/isle/src/codegen.rs)
- [cranelift/isle/isle/src/compile.rs](cranelift/isle/isle/src/compile.rs)
- [cranelift/isle/isle/src/error.rs](cranelift/isle/isle/src/error.rs)
- [cranelift/isle/isle/src/lexer.rs](cranelift/isle/isle/src/lexer.rs)
- [cranelift/isle/isle/src/lib.rs](cranelift/isle/isle/src/lib.rs)
- [cranelift/isle/isle/src/overlap.rs](cranelift/isle/isle/src/overlap.rs)
- [cranelift/isle/isle/src/parser.rs](cranelift/isle/isle/src/parser.rs)
- [cranelift/isle/isle/src/printer.rs](cranelift/isle/isle/src/printer.rs)
- [cranelift/isle/isle/src/sema.rs](cranelift/isle/isle/src/sema.rs)
- [cranelift/isle/isle/src/trie_again.rs](cranelift/isle/isle/src/trie_again.rs)
- [cranelift/isle/isle/tests/run_tests.rs](cranelift/isle/isle/tests/run_tests.rs)
- [cranelift/isle/islec/Cargo.toml](cranelift/isle/islec/Cargo.toml)
- [cranelift/isle/islec/src/main.rs](cranelift/isle/islec/src/main.rs)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)
- [crates/cranelift/Cargo.toml](crates/cranelift/Cargo.toml)
- [crates/environ/Cargo.toml](crates/environ/Cargo.toml)
- [crates/wasi-nn/Cargo.toml](crates/wasi-nn/Cargo.toml)
- [crates/wasi/Cargo.toml](crates/wasi/Cargo.toml)
- [crates/wasi/src/cli.rs](crates/wasi/src/cli.rs)
- [crates/wasi/src/cli/file.rs](crates/wasi/src/cli/file.rs)
- [crates/wasi/src/cli/stdout.rs](crates/wasi/src/cli/stdout.rs)
- [crates/wasi/src/clocks.rs](crates/wasi/src/clocks.rs)
- [crates/wasi/src/ctx.rs](crates/wasi/src/ctx.rs)
- [crates/wasi/src/lib.rs](crates/wasi/src/lib.rs)
- [crates/wasi/src/p2/host/env.rs](crates/wasi/src/p2/host/env.rs)
- [crates/wasi/src/p2/host/exit.rs](crates/wasi/src/p2/host/exit.rs)
- [crates/wasi/src/p2/host/instance_network.rs](crates/wasi/src/p2/host/instance_network.rs)
- [crates/wasi/src/p2/host/random.rs](crates/wasi/src/p2/host/random.rs)
- [crates/wasi/src/p2/host/tcp.rs](crates/wasi/src/p2/host/tcp.rs)
- [crates/wasi/src/p2/host/tcp_create_socket.rs](crates/wasi/src/p2/host/tcp_create_socket.rs)
- [crates/wasi/src/p2/host/udp_create_socket.rs](crates/wasi/src/p2/host/udp_create_socket.rs)
- [crates/wasi/src/p2/mod.rs](crates/wasi/src/p2/mod.rs)
- [crates/wasi/src/p2/pipe.rs](crates/wasi/src/p2/pipe.rs)
- [crates/wasi/src/p2/stdio.rs](crates/wasi/src/p2/stdio.rs)
- [crates/wasi/src/p2/write_stream.rs](crates/wasi/src/p2/write_stream.rs)
- [crates/wasi/src/p3/cli/mod.rs](crates/wasi/src/p3/cli/mod.rs)
- [crates/wasi/src/p3/clocks/host.rs](crates/wasi/src/p3/clocks/host.rs)
- [crates/wasi/src/p3/clocks/mod.rs](crates/wasi/src/p3/clocks/mod.rs)
- [crates/wasi/src/p3/random/mod.rs](crates/wasi/src/p3/random/mod.rs)
- [crates/wasi/src/random.rs](crates/wasi/src/random.rs)
- [crates/wasi/src/view.rs](crates/wasi/src/view.rs)
- [crates/wasmtime/Cargo.toml](crates/wasmtime/Cargo.toml)
- [crates/wasmtime/src/lib.rs](crates/wasmtime/src/lib.rs)
- [crates/wasmtime/src/runtime.rs](crates/wasmtime/src/runtime.rs)
- [crates/wasmtime/src/runtime/fiber.rs](crates/wasmtime/src/runtime/fiber.rs)
- [crates/wasmtime/src/runtime/store/async_.rs](crates/wasmtime/src/runtime/store/async_.rs)
- [crates/wasmtime/src/sync_nostd.rs](crates/wasmtime/src/sync_nostd.rs)
- [deny.toml](deny.toml)
- [examples/min-platform/embedding/wasmtime-platform.c](examples/min-platform/embedding/wasmtime-platform.c)
- [pulley/src/interp.rs](pulley/src/interp.rs)
- [pulley/src/lib.rs](pulley/src/lib.rs)
- [scripts/publish.rs](scripts/publish.rs)
- [supply-chain/audits.toml](supply-chain/audits.toml)
- [supply-chain/config.toml](supply-chain/config.toml)
- [supply-chain/imports.lock](supply-chain/imports.lock)
- [tests/disas/pulley/epoch-simple.wat](tests/disas/pulley/epoch-simple.wat)

</details>



This glossary provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used within the Wasmtime and Cranelift projects. It is intended to help onboarding engineers navigate the relationships between WebAssembly (Wasm) specifications and their implementation in Rust.

## Core Runtime Terminology

### Engine
The global, thread-safe context for WebAssembly execution. It manages the compilation of Wasm modules, shared resources like the JIT cache, and global configuration.
*   **Implementation**: Defined as `Engine` in [crates/wasmtime/src/lib.rs:91-98]().
*   **Data Flow**: Holds a `Config` and a `StoreData` structure to manage long-lived state.

### Store
A container for all objects (instances, memories, globals) related to a specific set of WebAssembly executions. Unlike the `Engine`, a `Store` is not thread-safe and represents a single unit of isolation.
*   **Implementation**: Defined as `Store<T>` in [crates/wasmtime/src/lib.rs:100-112]().
*   **Resource Limiting**: The `Store` tracks resource usage via the `ResourceLimiter` trait [crates/wasmtime/src/runtime.rs:100-101]().

### Instance
The runtime representation of a `Module`. It contains the state of the module, including its linear memory, table elements, and global variables.
*   **Implementation**: Found in [crates/wasmtime/src/lib.rs:135-138]() and backed by `InstanceHandle` in [crates/wasmtime/src/runtime.rs:100-101]().

### Pooling Allocator
A specialized memory management strategy that pre-allocates large chunks of memory (slots) for instances, memories, and tables to avoid expensive syscalls during instantiation.
*   **Implementation**: Controlled by `PoolingAllocationConfig` in [crates/wasmtime/Cargo.toml:144-144]().
*   **Protection**: Often uses Memory Protection Keys (MPK) on supported hardware to isolate slots.

Sources: [crates/wasmtime/src/lib.rs:91-138](), [crates/wasmtime/src/runtime.rs:100-101](), [crates/wasmtime/Cargo.toml:144-144]()

---

## Cranelift & Compilation Jargon

### CLIF (Cranelift IR)
The intermediate representation used by Cranelift. It is a Static Single Assignment (SSA) based language that represents functions as a series of basic blocks.
*   **Source**: The core IR definitions are within the `cranelift-codegen` crate, for example, `cranelift_codegen::ir` [cranelift/codegen/Cargo.toml:5-6]().

### ISLE (Instruction Selection Language)
A Domain Specific Language (DSL) used in Cranelift to define rules for lowering CLIF to machine-specific instructions. ISLE patterns match CLIF nodes and produce `MInst` (Machine Instruction) variants.
*   **Logic**: Rules are defined in `.isle` files, such as [cranelift/codegen/src/isa/pulley_shared/inst.isle:1-10]().
*   **Integration**: The generated Rust code is typically found in `cranelift-codegen/src/isa/<arch>/lower/isle/generated_code.rs`. The `cranelift-isle` crate is responsible for this generation [cranelift/codegen/build.rs:1-10]().

### VCode
A virtual-register based machine code representation used after instruction selection but before register allocation.
*   **Usage**: Lowering logic in `cranelift-codegen` manipulates VCode through the `Lower` context.

### MachBuffer
A buffer used during the final emission phase to resolve labels (branch targets) and emit final binary machine code.
*   **Usage**: See `MachBuffer` in `cranelift_codegen::machinst::MachBuffer`.

### Pulley
Pulley is a portable bytecode interpreter backend for Wasmtime. It provides an alternative execution engine to Cranelift and Winch, particularly useful for platforms that do not support JIT compilation or for debugging purposes.
*   **Implementation**: The core VM and interpreter logic is found in [pulley/src/interp.rs:28-31]().
*   **Bytecode Format**: Pulley defines its own bytecode format, which is generated from Cranelift IR. The encoding logic is in [pulley/src/encode.rs:1-10]().
*   **Integration**: Wasmtime can be configured to use Pulley as a compilation target via the `pulley` feature [crates/wasmtime/Cargo.toml:182-187]().

#### Pulley VM Architecture
This diagram illustrates the key components and data flow within the Pulley interpreter.

```mermaid
graph TD
    A[Wasm Module] --> B{Cranelift IR}
    B --> C[Pulley Bytecode Encoder]
    C --> D[Pulley Bytecode]
    D --> E[Pulley VM "Vm"]
    E --> F[MachineState]
    E --> G[Interpreter "Interpreter"]
    F --> H[Registers "XReg, FReg, VReg"]
    F --> I[Stack]
    G --> H
    G --> I
    E -- "call_start" --> F
    E -- "call_run" --> G
    E -- "call_end" --> F
    G -- "run" --> D

    classDef Highlight fill:#f9f,stroke:#333,stroke-width:2px;
    class E,F,G,H,I Highlight;

    link E "pulley/src/interp.rs:28-31"
    link F "pulley/src/interp.rs:29-29"
    link G "pulley/src/interp.rs:145-149"
    link H "pulley/src/regs.rs:1-10"
    link I "pulley/src/interp.rs:25-25"
    link C "pulley/src/encode.rs:1-10"
    link D "pulley/src/interp.rs:58-68"
```
**Sources**: [pulley/src/interp.rs:28-31](), [pulley/src/interp.rs:58-68](), [pulley/src/interp.rs:145-149](), [pulley/src/regs.rs:1-10](), [pulley/src/encode.rs:1-10](), [crates/wasmtime/Cargo.toml:182-187]()

### System Architecture Diagram: Compilation Pipeline
This diagram illustrates how a WebAssembly module is transformed into executable machine code.

```mermaid
graph TD
    WASM["WebAssembly Binary"] --> TRANSLATOR["Wasm Translator"]
    TRANSLATOR --> CLIF["Cranelift IR (CLIF)"]
    
    subgraph "Cranelift Backend"
        CLIF --> ISLE_RULES["ISLE Lowering Rules"]
        ISLE_RULES --> VCODE["VCode (Virtual Regs)"]
        VCODE --> REGALLOC["regalloc2 (Register Allocation)"]
        REGALLOC --> MACH_INST["Machine Instructions (Real Regs)"]
        MACH_INST --> MACH_BUFFER["MachBuffer (Label Resolution)"]
    end
    
    MACH_BUFFER --> NATIVE["Native Machine Code"]

    style WASM stroke-dasharray: 5 5
    style NATIVE stroke-width:4px
```
**Sources**: [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-10](), [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:1-10](), [crates/wasmtime/Cargo.toml:166-170]()

---

## WebAssembly & WASI Concepts

### WASI (WebAssembly System Interface)
A collection of modular APIs (Preview 1, Preview 2) that provide Wasm modules access to operating system features like filesystems and networking.
*   **Wasmtime Support**: Implemented in crates like `wasmtime-wasi` [crates/wasi/Cargo.toml:1-10]() and `wasi-common`.
*   **Context**: The `WasiCtx` struct holds the state for a WASI environment [crates/wasi/src/ctx.rs:1-10]().

### Component Model
A high-level specification built on top of WebAssembly that allows different modules (components) to communicate using high-level types (strings, records) rather than just integers/floats.
*   **WIT (Wasm Interface Type)**: The IDL used to define component interfaces.
*   **Implementation**: Managed via `wit-bindgen` and the `wasmtime-component-macro` crate [crates/wasmtime/Cargo.toml:28-29]().

Sources: [crates/wasi/Cargo.toml:1-10](), [crates/wasi/src/ctx.rs:1-10](), [crates/wasmtime/Cargo.toml:28-29]()

---

## Testing & Infrastructure

### Fuzzing Oracles
A testing pattern where the output of Wasmtime is compared against another "known-good" source (like the spec interpreter or another engine like V8).
*   **Implementation**: Located in `crates/fuzzing/src/oracles.rs`.
*   **Differential Fuzzing**: Compares execution across `DiffEngine` implementations.

### Cargo Vet
A tool used to ensure that third-party dependencies have been audited for security and correctness.
*   **Configuration**: Audits are stored in [supply-chain/audits.toml:1-20]() and imports in [supply-chain/imports.lock:1-10]().
*   **CI Integration**: The `cargo_vet` job in the CI workflow checks for vetting status [.github/workflows/main.yml:111-129]().

Sources: [supply-chain/audits.toml:1-20](), [supply-chain/imports.lock:1-10](), [.github/workflows/main.yml:111-129]()

---

## Code Entity Mapping

The following diagram maps high-level concepts to specific Rust structures and files within the repository.

```mermaid
classDiagram
    class Engine {
        +Config config
        +compile_module()
    }
    class Store {
        +T data
        +ResourceLimiter limiter
    }
    class Instance {
        +VMContext* vmctx
        +Memory memory
    }
    class MInst {
        <<enumeration>>
        +CallKnown
        +JmpCond
        +TrapIf
    }
    class MachBuffer {
        +add_reloc()
        +use_label_at_offset()
    }
    class Vm {
        +MachineState state
        +ExecutingPc executing_pc
        +call()
    }
    class Interpreter {
        +state: &mut MachineState
        +pc: UnsafeBytecodeStream
        +run()
    }

    Engine ..> Store : "Creates"
    Store ..> Instance : "Owns"
    Instance ..> MachBuffer : "Executes code from"
    MInst ..> MachBuffer : "Emitted into"
    Vm ..> Interpreter : "Uses"
    Vm ..> Store : "Can be part of"

    link Engine "crates/wasmtime/src/lib.rs:91-98"
    link Store "crates/wasmtime/src/lib.rs:100-112"
    link Instance "crates/wasmtime/src/lib.rs:135-138"
    link MInst "cranelift/codegen/src/isa/pulley_shared/inst.isle:1-10"
    link MachBuffer "cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:1-10"
    link Vm "pulley/src/interp.rs:28-31"
    link Interpreter "pulley/src/interp.rs:145-149"
```
**Sources**: [crates/wasmtime/src/lib.rs:91-138](), [cranelift/codegen/src/isa/pulley_shared/inst.isle:1-10](), [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:1-10](), [pulley/src/interp.rs:28-31](), [pulley/src/interp.rs:145-149]()

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **AOT** | Ahead-of-Time | Compiling Wasm to native code before execution [crates/wasmtime/Cargo.toml:131-131](). |
| **JIT** | Just-in-Time | Compiling Wasm to native code at runtime. |
| **SSA** | Static Single Assignment | The form of Cranelift IR where each variable is assigned exactly once. |
| **WIT** | Wasm Interface Type | Interface definition language for the Component Model [crates/wasmtime/Cargo.toml:39-39](). |
| **MPK** | Memory Protection Keys | Hardware feature used by the pooling allocator for isolation [crates/wasmtime/Cargo.toml:168-168](). |
| **ISLE** | Instruction Selection Language | DSL for backend lowering [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-10](). |
| **WASI** | WebAssembly System Interface | Standardized APIs for Wasm to interact with the host system [crates/wasi/src/lib.rs:1-10]().
| **Pulley** | Portable Bytecode Interpreter | A Wasmtime backend for interpreting bytecode [pulley/src/lib.rs:1-10]().

**Sources**: [crates/wasmtime/Cargo.toml:39-168](), [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-10](), [crates/wasi/src/lib.rs:1-10](), [pulley/src/lib.rs:1-10]()