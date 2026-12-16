<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 6 Additional Tools and Utilities · fetched 2026-11-17 -->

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

