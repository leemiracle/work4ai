<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 3 Wasmtime CLI · fetched 2026-11-17 -->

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

