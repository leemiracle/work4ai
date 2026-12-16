# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clear_cache.yaml](.github/workflows/clear_cache.yaml)
- [.github/workflows/commit.yaml](.github/workflows/commit.yaml)
- [.github/workflows/examples.yaml](.github/workflows/examples.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/internal-images.yml](.github/workflows/internal-images.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [RATIONALE.md](RATIONALE.md)
- [README.md](README.md)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/integration_test/fuzz/go.mod](internal/integration_test/fuzz/go.mod)
- [internal/integration_test/fuzz/go.sum](internal/integration_test/fuzz/go.sum)
- [internal/integration_test/stdlibs/bench_test.go](internal/integration_test/stdlibs/bench_test.go)
- [internal/platform/cpuid_arm64.go](internal/platform/cpuid_arm64.go)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [internal/version/testdata/go.mod](internal/version/testdata/go.mod)
- [internal/version/testdata/go.sum](internal/version/testdata/go.sum)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [site/layouts/_default/home.html](site/layouts/_default/home.html)
- [site/layouts/partials/footer.html](site/layouts/partials/footer.html)
- [site/static/install.sh](site/static/install.sh)
- [sys/clock.go](sys/clock.go)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of **wazero**, a zero-dependency WebAssembly runtime for the Go programming language. It explains wazero's core purpose, its key features including interpreter and compiler modes, and a detailed high-level architecture. The page covers wazero’s internal design, execution engines, module lifecycle, and key design principles with extensive references to its Go implementation.

## What is wazero

**wazero** is a pure Go implementation of a WebAssembly runtime that supports running WebAssembly modules in Go applications without relying on CGO or any third-party dependencies. It fully implements the [WebAssembly Core Specification](https://www.w3.org/TR/2019/REC-wasm-core-1-20191205/) (versions 1.0 and 2.0) along with support for the WASI system interface (e.g., wasi_snapshot_preview1).

### Key Characteristics

- **Zero Dependencies:** No CGO, no native modules; pure Go
- **Dual Execution Engines:**
  - **Interpreter:** Platform-independent, guarantees compatibility on all Go-supported architectures
  - **Compiler:** Ahead-of-time compilation to native code on amd64 and arm64 for orders-of-magnitude performance gains
- **Cross-Platform:** Runs anywhere Go runs, with optimized paths for amd64 and arm64 CPUs
- **Standards-Compliant:** Passes WebAssembly core spec test suites
- **Production-Ready:** Used in production with semantic versioning and stability guarantees

### Interaction Flow

```mermaid
graph TB
    User["Go Application"]
    Runtime["wazero.Runtime"]
    Wasm["WebAssembly Module (.wasm)"]
    
    User -->|"NewRuntime()"| Runtime
    User -->|"Compile/Instantiate"| Runtime
    Wasm -->|"Binary Input"| Runtime
    Runtime -->|"api.Module"| User
    
    subgraph "Execution Engines"
        Runtime -->|"Interpreter Mode"| InterpEngine["Interpreter (All Platforms)"]
        Runtime -->|"Compiler Mode"| CompEngine["Compiler (amd64/arm64)"]
    end
    
    subgraph "System Interface Support"
        Runtime -->|"Optional WASI Support"| WASI["wasi_snapshot_preview1 (WASI)"]
    end
```

**Sources:** [runtime.go:1-144](), [RATIONALE.md:1-50](), [README.md:1-134]()

---

## Core Architecture Components

The wazero runtime is composed of several layered components managing the lifecycle of WebAssembly modules — from decoding and compilation to instantiation and execution.

### Component Overview

```mermaid
graph TB
    subgraph "Public API Layer"
        RuntimeIface["wazero.Runtime<br/>(interface)"]
        ModuleIface["api.Module<br/>(interface)"]
        CompiledIface["wazero.CompiledModule<br/>(interface)"]
        FunctionIface["api.Function<br/>(interface)"]
    end
    
    subgraph "Internal Implementation"
        RuntimeImpl["runtime struct<br/>runtime.go"]
        StoreImpl["wasm.Store<br/>internal/wasm/store.go"]
        ModuleInstanceImpl["wasm.ModuleInstance<br/>internal/wasm/store.go"]
        EngineIface["wasm.Engine<br/>(interface)"]
        ModuleEngineIface["wasm.ModuleEngine<br/>(interface)"]
    end
    
    subgraph "Execution Engines"
        InterpEngine["interpreter.engine<br/>internal/engine/interpreter"]
        CompilerEngine["wazevo.Engine<br/>internal/engine/wazevo"]
    end
    
    RuntimeIface -.implements.- RuntimeImpl
    ModuleIface -.implements.- ModuleInstanceImpl
    
    RuntimeImpl -->|"owns"| StoreImpl
    RuntimeImpl -->|"interacts with"| EngineIface
    StoreImpl -->|"contains modules"| ModuleInstanceImpl
    
    EngineIface -->|"implemented by"| InterpEngine
    EngineIface -->|"implemented by"| CompilerEngine
    
    ModuleInstanceImpl -->|"uses"| ModuleEngineIface
    
    InterpEngine -->|"creates"| ModuleEngineIface
    CompilerEngine -->|"creates"| ModuleEngineIface
```

### Runtime (`wazero.Runtime`)

- Top-level API for creating runtimes that manage WebAssembly module lifecycle.
- Holds a pointer to a `wasm.Store` to manage modules and a `wasm.Engine` to execute Wasm code.
- Configured by `RuntimeConfig` (choice of interpreter/compiler, feature flags, memory limits).
  
| Component Field         | Description                                 | Location         |
|------------------------|---------------------------------------------|------------------|
| `store`                | Encapsulates module instances, type system | [runtime.go:195]() |
| `enabledFeatures`       | Set of enabled WebAssembly features         | [runtime.go:197]() |
| `engine`               | Execution engine (interpreter or compiler)  | [runtime.go:178-179]() |

### Store (`wasm.Store`)

- The store maintains all instantiated modules within a runtime.
- Responsible for maintaining module registry (`nameToModule`), function type IDs (`typeIDs`), and linked list of modules.
- Not thread-safe by design; concurrency must be guarded externally.
- Facilitates lookup of modules by name and manages lifecycle of instances.

```mermaid
graph TB
    Store["wasm.Store"]
    
    Store -->|"nameToModule<br/>map[string]*ModuleInstance"| ModMap["Module Registry"]
    Store -->|"typeIDs<br/>map[string]FunctionTypeID"| TypeMap["Function Types"]
    Store -->|"moduleList<br/>linked list"| ModList["Modules List"]
    Store -->|"Engine"| Eng["wasm.Engine"]
    
    ModMap -->|"lookup"| Mod1["ModuleInstance 'env'"]
    ModMap -->|"lookup"| Mod2["ModuleInstance 'app'"]
    
    TypeMap -->|"assign ID"| FuncType["FunctionType signatures"]
```

### ModuleInstance (`wasm.ModuleInstance`)

- Concrete runtime instantiation of a WebAssembly module.
- Holds memory, tables, globals, exports, and engine execution context.
- Owned and managed by the store.
- Contains a pointer to an `internalsys.Context` for WASI system calls and resource tracking.
- Supports lifecycle hooks like close.

```mermaid
graph TB
    ModuleInstance["wasm.ModuleInstance"]
    
    ModuleInstance --> Exports["Exports Map<br/>(name → Export)"]
    ModuleInstance --> Memory["MemoryInstance<br/>Linear memory byte slice"]
    ModuleInstance --> Globals["Global variables"]
    ModuleInstance --> Tables["Tables of function references"]
    ModuleInstance --> Engine["ModuleEngine interface<br/>Engine specific implementation"]
    ModuleInstance --> SysCtx["System Context<br/>(*internalsys.Context)"]
    
    Exports --> Export1["Memory Export"]
    Exports --> Export2["Function Export 'foo'"]
```

**Sources:** [runtime.go:21-144](), [internal/wasm/store.go:26-130](), [internal/wasm/module_instance.go:1-108](), [internal/wasm/store.go:300-365]()

---

## Execution Models

wazero supports two distinct execution engines implementing the `wasm.Engine` interface.

### Engine Interface

Defines methods for compiling modules, creating module engines, function executions, and cleanup.

```mermaid
graph TB
    EngineIface["wasm.Engine<br/>interface"]
    
    EngineIface -->|"Implementations"| InterpEngine["interpreter.engine"]
    EngineIface -->|"Implementations"| CompilerEngine["wazevo.Engine"]
```

### Interpreter Engine

- Interprets Wasm instructions in a virtual machine fashion.
- Platform independent (supports all Go GOARCH and GOOS).
- Slower performance, but zero compilation overhead.
- Uses pure Go stack machine interpreter with IR operation translation.

Execution is split into:

| Component           | Location                                            | Role                                   |
|---------------------|----------------------------------------------------|--------------------------------------|
| `engine`            | `internal/engine/interpreter/interpreter.go` lines 36-48 | Compiles Wasm to internal IR          |
| `moduleEngine`      | lines 107-115                                        | Per module function wrappers          |
| `callEngine`        | lines 137-152                                        | Function invocation context, stacks   |
| `compiledFunction`  | lines 233-241                                        | Holds operation lists and metadata    |

Execution flow:

```mermaid
graph TB
    CompileModule["CompileModule()"]
    NewModuleEngine["NewModuleEngine()"]
    callNativeFunc["callEngine.callNativeFunc()"]

    CompileModule --> NewModuleEngine --> callNativeFunc
```

- The interpreter executes a large switch statement over opcodes.
- Supports all WebAssembly features enabled via `RuntimeConfig`.
- Designed for maximal architecture portability.

**Sources:** [internal/engine/interpreter/interpreter.go:1-700](), [runtime.go:260-267]()

### Compiler Engine (Wazevo)

- Ahead-of-time compiles Wasm into native machine code.
- Supports amd64 and arm64 architectures.
- Uses SSA (Static Single Assignment) intermediate representation and multiple optimization passes.
- Produces machine code loaded into executable memory for direct hardware execution.

Compilation pipeline includes stages:

- **Frontend:** Parses Wasm binary, validates, and lowers to SSA IR.
- **SSA passes:** Performs optimizations like Dead Code Elimination, PHI node simplification, block layout, dominator tree construction, loop analysis.
- **Backend:** Instruction selection tailored to target ISA (amd64 or arm64).
- **Register Allocation:** Maps virtual registers to physical CPU registers via linear scan allocator.
- **Code Emission:** Binary encoding of machine instructions into executable memory.

```mermaid
graph TD
    Wasm["Wasm Binary"] --> Frontend["Frontend: Wasm→SSA IR"]
    Frontend --> SSAOpt["SSA Optimizations"]
    SSAOpt --> Backend["Backend: SSA→Machine"]
    Backend --> RegAlloc["Register Allocator"]
    RegAlloc --> CodeGen["Native Machine Code"]
```

Advantages:

- Up to 10x or more performance improvement over interpreter.
- Native code cached across module instantiations.
- Platform-specific optimizations.

**Sources:** [runtime.go:260-267](), [internal/engine/wazevo/]()

---

## Module Lifecycle

The lifecycle of a Wasm module in wazero traverses several distinct phases from raw bytes to executable module and its eventual lifecycle end.

```mermaid
graph TB
    WasmBinary["WebAssembly Binary<br/>(.wasm)"]
    
    WasmBinary -->|"CompileModule()"| DecodeValidate["Decode & Validate"]
    
    DecodeValidate --> CompiledModule["CompiledModule (wasm.Module + typeIDs)"]
    
    CompiledModule -->|"InstantiateModule()"| Instantiation["Instantiation (wasm.Store.Instantiate())"]
    
    Instantiation --> ResolveImports["Resolve Imports"]
    ResolveImports --> CreateModuleEngine["Create Module Engine"]
    CreateModuleEngine --> BuildState["Initialize Tables, Globals, Memory"]
    BuildState --> ApplyDataSegments["Apply Data Segments"]
    ApplyDataSegments --> ApplyElementSegments["Apply Element Segments"]
    ApplyElementSegments --> ExecuteStartFunc["Execute Start Function (if any)"]
    
    ExecuteStartFunc --> ModuleInstance["ModuleInstance (api.Module)"]
    
    ModuleInstance -->|"Call Exported Functions"| ExecuteExports["Wasm Function Execution"]
    
    ModuleInstance -->|"Close()"| Cleanup["Cleanup & Resource Release"]
```

### Compilation Phase

- `Runtime.CompileModule(ctx, wasmBytes)` decodes and validates Wasm binary.
- Assigns unique type IDs for function signatures.
- Calls underlying engine to compile (interpreter IR or compiler native code).
- Returns `CompiledModule` handle.

```mermaid
graph LR
    Bytes["[]byte wasm"] --> Decode["binaryformat.DecodeModule()"]
    Decode --> Validate["wasm.Module.Validate()"]
    Validate --> CompileEngine["Engine.CompileModule()"]
    CompileEngine --> TypeIDs["Assign FunctionTypeIDs"]
    TypeIDs --> CompiledMod["compiledModule"]
```

### Instantiation Phase

- `Runtime.InstantiateModule(ctx, compiledModule, config)` creates `ModuleInstance`.
- Resolves imports by looking up in `Store.nameToModule`.
- Validates that imports match required signatures.
- Creates per-instance execution context from engine (`NewModuleEngine`).
- Initializes tables, globals, and linear memory.
- Copies data segments into memory.
- Applies element segments into tables.
- Executes start function if present.

```mermaid
graph TB
    Instantiate["InstantiateModule()"] --> CreateInst["Create wasm.ModuleInstance"]
    CreateInst --> Resolve["Resolve Imports"]
    Resolve --> EngineCreate["Engine.NewModuleEngine()"]
    EngineCreate --> InitState["Initialize module state"]
    InitState --> ApplyData["Apply Data Segments"]
    ApplyData --> ApplyElems["Apply Element Segments"]
    ApplyElems --> StartFunc["Execute Start function"]
    StartFunc --> ModuleInst["ModuleInstance"]
```

### Execution Phase

- Invoking exported functions leads to a call through the engine's execution context.
- Interpreter executes instructions in a stack machine model.
- Compiler executes native machine code directly.
- Functions interact with `api.Memory`, globals, tables.
- Function calls can trap or return exit codes (especially relevant for WASI).

```mermaid
graph TB
    Module["api.Module (ModuleInstance)"] --> ExportLookup["Lookup Exported Functions"]
    ExportLookup --> FunctionExec["api.Function: Call()"]
    FunctionExec --> ExecutionPath{"Engine Type?"}
    ExecutionPath -->|"Interpreter"| InterpreterExec["Interpreter callEngine.callNativeFunc()"]
    ExecutionPath -->|"Compiler"| NativeExec["Native machine code execution"]
    InterpreterExec --> ReturnResults["Results returned"]
    NativeExec --> ReturnResults
    ReturnResults --> Caller["Caller receives results"]
```

### Cleanup Phase

- Modules must be explicitly closed with `Module.Close(ctx)` to free resources.
- Closing atomically marks `module.Closed` flag.
- Engine resources are released (`Engine.Close()`).
- System context (files/sockets) closed.
- Module unregistered from Store.
- Experimentally, listeners are notified of the close.

```mermaid
graph TB
    Close["Module.Close(ctx)"] --> AtomicFlag["Atomic check and set Closed flag"]
    AtomicFlag -->|"Already closed"| Return
    AtomicFlag -->|"First close"| CloseEngine["Engine.Close()"]
    CloseEngine --> CloseSysCtx["System context cleanup"]
    CloseSysCtx --> Unregister["Unregister module from Store"]
    Unregister --> CloseHooks["Execute Close hooks/notify listeners"]
```

**Sources:** [internal/wasm/store.go:340-412](), [internal/wasm/module_instance.go:60-108](), [runtime.go:283-383]()

---

## Key Design Principles

### Zero Dependencies

wazero’s core philosophy is to be written entirely in Go with no runtime dependencies on C libraries or CGO, ensuring:

- Full cross-compilation support
- Smaller static binaries
- Minimal deployment friction
- Platform compatibility leveraging Go’s standard library and `golang.org/x/sys` when needed

Tradeoffs include implementing necessary platform abstractions internally, and occasional platform-specific code paths under `internal/platform`.

**Sources:** [RATIONALE.md:1-62](), [runtime.go:147-160]()

### Internal Package Structure and API Design

- Client-facing APIs expose only interfaces (`wazero.Runtime`, `api.Module`).
- Actual implementations are internal types, e.g., `runtime`, `wasm.ModuleInstance`.
- Prevents unsafe mutable access or inconsistent states.
- Avoids cyclic dependency by keeping shared symbols in `api` package.

### Execution Engines Separation

- Interpreter engine (pure Go stack machine) developed for universal platform support.
- Compiler (Wazevo) leverages advanced SSA IR and native codegen for performance but is limited to amd64/arm64.
- Runtime chooses engine based on platform support and user configuration.

### RuntimeConfig & ModuleConfig Immutability

- Configurations are immutable, each `WithXXX()` returns a new config object.
- Enables safe concurrent usage across goroutines.
- Simplifies error handling during instantiation.
- Config controls feature toggles, memory limits, debug info, execution engine selection.

**Sources:** [config.go:38-160](), [RATIONALE.md:240-294]()

### Threading and Concurrency Model

- `wasm.Store` is NOT thread-safe; callers must serialize accesses.
- Typically single Runtime instance manages Store.
- Module `Closed` flag uses atomic operations to coordinate close calls across goroutines safely.
- Threading choice optimizes common single-threaded execution path performance.

**Sources:** [internal/wasm/store.go:26-66](), [RATIONALE.md:200-250]()

---

## Summary

wazero is a fully-featured WebAssembly runtime implemented in Go with zero external dependencies. It offers:

- Two execution engines providing flexibility between compatibility (interpreter) and performance (compiler).
- A modular architecture with clear separations: Public API, internal Store and ModuleInstance management, pluggable engines.
- A comprehensive module lifecycle from decoding, validation, compilation, instantiation, execution, to cleanup.
- Standard WASI support for system calls and runtime environment.
- Careful API and concurrency design for safe embedding inside Go applications.

```mermaid
graph LR
    Runtime["wazero.Runtime"]
    Store["wasm.Store"]
    Engine["wasm.Engine"]
    ModuleInstance["wasm.ModuleInstance"]

    Runtime --> Store
    Runtime --> Engine
    Store --> ModuleInstance
    ModuleInstance --> Engine

    Engine --> Interpreter["interpreter.engine"]
    Engine --> Compiler["wazevo.Engine"]
```

This architecture ensures high portability, low dependence on external tooling, and provides a production-ready platform for running WebAssembly modules embedded in Go.

**Sources:** Entire referenced files above including [runtime.go](), [config.go](), [internal/wasm/store.go](), [internal/wasm/module_instance.go](), [internal/engine/interpreter/interpreter.go](), [internal/engine/wazevo/](), [RATIONALE.md]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RATIONALE.md](RATIONALE.md)
- [builder.go](builder.go)
- [builder_test.go](builder_test.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [examples/README.md](examples/README.md)
- [examples/concurrent-instantiation/README.md](examples/concurrent-instantiation/README.md)
- [examples/concurrent-instantiation/main.go](examples/concurrent-instantiation/main.go)
- [examples/concurrent-instantiation/main_test.go](examples/concurrent-instantiation/main_test.go)
- [examples/concurrent-instantiation/testdata/add.wasm](examples/concurrent-instantiation/testdata/add.wasm)
- [examples/concurrent-instantiation/testdata/add.wat](examples/concurrent-instantiation/testdata/add.wat)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [internal/wasm/host_test.go](internal/wasm/host_test.go)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [sys/clock.go](sys/clock.go)

</details>





This guide provides practical information for users who want to run WebAssembly modules using wazero. It covers both command-line usage and programmatic usage as a Go library.

For implementation details about the runtime architecture, see [Core Runtime](#3). For details on WASI support and filesystem operations, see [WASI and System Interface](#5). For advanced topics like compilation internals, see [Wazevo Compiler](#4).

## Overview

wazero is a zero-dependency WebAssembly runtime for Go that can be used in two ways:

1. **As a CLI tool** - Run WebAssembly binaries directly from the command line
2. **As a Go library** - Embed WebAssembly modules in Go applications

Both approaches support the same core features:
- Two execution modes: interpreter (universal) and compiler (high-performance on amd64/arm64)
- WASI (WebAssembly System Interface) support for filesystem, environment, and I/O operations
- Custom host functions to expose Go functionality to WebAssembly
- Module compilation caching for improved performance

Sources: [runtime.go:1-400](), [config.go:1-147](), [RATIONALE.md:1-130]()

## Basic Concepts

### Runtime and Module Lifecycle

```mermaid
graph TB
    Source["WebAssembly Binary<br/>(*.wasm file)"]
    Compile["CompileModule()<br/>Decode & Validate"]
    Compiled["CompiledModule<br/>(Reusable)"]
    Instantiate["InstantiateModule()<br/>with ModuleConfig"]
    Module["api.Module<br/>(Running Instance)"]
    Execute["Call Exported Functions"]
    Close["Close()<br/>Release Resources"]
    
    Source --> Compile
    Compile --> Compiled
    Compiled --> Instantiate
    Instantiate --> Module
    Module --> Execute
    Execute --> Module
    Module --> Close
    
    style Compiled fill:#f9f9f9
    style Module fill:#f9f9f9
```

**Core Types:**

| Type            | Purpose                                | File Reference           |
|-----------------|--------------------------------------|--------------------------|
| `Runtime`       | Top-level runtime managing modules   | [runtime.go:36-144]()    |
| `CompiledModule`| Validated, compiled module (reusable)| [config.go:307-358]()    |
| `api.Module`    | Running module instance               | [api/wasm.go:132-217]()  |
| `api.Function`  | Exported function callable from Go   | [api/wasm.go:356-422]()  |
| `api.Memory`    | Module's linear memory                | [api/wasm.go:552-703]()  |

Sources: [runtime.go:21-144](), [config.go:307-431](), [api/wasm.go:132-703]()

## CLI Usage

Using the `wazero` command-line tool is ideal for running WebAssembly modules without embedding in Go code. The CLI provides commands like `run`, `compile`, and `version` with flags to control runtime behavior.

### Running WebAssembly Modules

You can run a `.wasm` file directly from the CLI:

```bash
wazero run module.wasm
```

Arguments for the module can be passed after the module path:

```bash
wazero run module.wasm arg1 arg2
```

To separate wazero flags from module arguments, use `--`:

```bash
wazero run --env=FOO=bar module.wasm -- --module-flag
```

### Common Flags for `wazero run`

| Flag            | Purpose                         | Example                         |
|-----------------|--------------------------------|--------------------------------|
| `--interpreter` | Use the interpreter instead of compiler engine | `--interpreter`                 |
| `--env=KEY=VALUE` | Set environment variable        | `--env=PATH=/usr/bin`           |
| `--env-inherit`  | Inherit host environment        | `--env-inherit`                 |
| `--mount=PATH:GUEST` | Mount host directory to guest | `--mount=/tmp:/scratch`          |
| `--mount=PATH:GUEST:ro` | Mount readonly             | `--mount=/data:/data:ro`         |
| `--timeout=DURATION` | Timeout execution             | `--timeout=30s`                 |
| `--cachedir=DIR` | Use compilation cache directory | `--cachedir=/tmp/cache`          |
| `--hostlogging=SCOPE` | Enable logging for host functions | `--hostlogging=filesystem`       |

Sources: [runtime.go:21-144](), [cmd/wazero/wazero.go:160-380]() (not provided here but referenced in source)

### Filesystem Mounting

Mount host directories for guest Wasm filesystem access:

```bash
# Mount root filesystem (rw)
wazero run --mount=/:/host module.wasm

# Mount directory as read-only
wazero run --mount=/var/log:/data:ro module.wasm

# Multiple mounts
wazero run --mount=/tmp:/scratch --mount=/etc:/config:ro module.wasm
```

If guest path is omitted, it defaults to the host path:

```bash
# Mount /tmp to /tmp in guest
wazero run --mount=/tmp module.wasm
```

Sources: [runtime.go:21-144](), [cmd/wazero/wazero.go:180-188]() (not provided here but referenced)

### Pre-compilation

The CLI allows compilation to be cached to speed up repeated runs:

```bash
# Compile the module ahead-of-time
wazero compile module.wasm

# Run with cached compilation
wazero run --cachedir=/tmp/cache module.wasm
```

Compile once to skip decoding and validation on repeated instantiations.

Sources: [runtime.go:21-144]()

### Host Function Logging

You can log host function activity:

```bash
# Log all host calls
wazero run --hostlogging=all module.wasm

# Log specific scopes
wazero run --hostlogging=filesystem module.wasm

# Multiple scopes
wazero run --hostlogging=filesystem,random module.wasm
```

Supported scopes include `all`, `clock`, `filesystem`, `memory`, `proc`, `poll`, `random`, `sock`.

Sources: [runtime.go:21-144]()

## Go API Usage

wazero can be embedded in Go applications for enhanced control over module instantiation, execution, and integration.

### Creating a Runtime

The `Runtime` manages WebAssembly modules and their lifecycles.

```mermaid
graph LR
    NewRuntime["wazero.NewRuntime(ctx)"]
    NewRuntimeWithConfig["wazero.NewRuntimeWithConfig(ctx, config)"]
    RuntimeConfig["wazero.NewRuntimeConfig()"]
    
    ConfigOptions["RuntimeConfig Options:<br/>- WithCoreFeatures()<br/>- WithMemoryLimitPages()<br/>- WithCompilationCache()<br/>- WithCloseOnContextDone()"]
    
    Runtime["Runtime Instance"]
    
    NewRuntime --> Runtime
    RuntimeConfig --> ConfigOptions
    ConfigOptions --> NewRuntimeWithConfig
    NewRuntimeWithConfig --> Runtime
    
    style Runtime fill:#f9f9f9
```

Basic usage:

```go
import (
    "context"
    "github.com/tetratelabs/wazero"
)

ctx := context.Background()
r := wazero.NewRuntime(ctx)
defer r.Close(ctx)
```

To customize the runtime features and behavior, use `RuntimeConfig`:

```go
config := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV2).
    WithMemoryLimitPages(100)  // Limit max memory to ~6MB

r := wazero.NewRuntimeWithConfig(ctx, config)
defer r.Close(ctx)
```

Sources: [runtime.go:146-191](), [config.go:24-153]()

### Instantiating Modules

You can directly instantiate WebAssembly binaries with default or custom module configurations.

**Simple instantiation:**

```go
wasmBinary, _ := os.ReadFile("module.wasm")
mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}
defer mod.Close(ctx)
```

**Instantiation with configuration:**

```go
config := wazero.NewModuleConfig().
    WithName("my-module").
    WithArgs("arg1", "arg2").
    WithEnv("KEY", "value").
    WithStdout(os.Stdout).
    WithStderr(os.Stderr).
    WithFS(os.DirFS("/tmp"))

mod, err := r.InstantiateWithConfig(ctx, wasmBinary, config)
```

Sources: [runtime.go:290-312](), [config.go:434-843]()

### Reusable Compilation

To improve performance when instantiating the same module multiple times, compile once and instantiate repeatedly:

```go
compiled, err := r.CompileModule(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}

mod1, _ := r.InstantiateModule(ctx, compiled,
    wazero.NewModuleConfig().WithName("instance1"))

mod2, _ := r.InstantiateModule(ctx, compiled,
    wazero.NewModuleConfig().WithName("instance2"))

mod1.Close(ctx)
mod2.Close(ctx)
compiled.Close(ctx)
```

Sources: [runtime.go:228-266]()

### Calling Exported Functions

After instance creation, retrieve and call exported functions:

```mermaid
graph TB
    Module["api.Module"]
    GetFunc["ExportedFunction(name)"]
    Function["api.Function"]
    
    Call1["Call(ctx, params...)"]
    Call2["CallWithStack(ctx, stack)"]
    
    Results["Results []uint64"]
    Error["error"]
    
    Module --> GetFunc
    GetFunc --> Function
    Function --> Call1
    Function --> Call2
    Call1 --> Results
    Call1 --> Error
    Call2 --> Error
    
    style Function fill:#f9f9f9
```

Example using `Call()`:

```go
add := mod.ExportedFunction("add")
if add == nil {
    log.Fatal("function not exported")
}

results, err := add.Call(ctx, 10, 20)
if err != nil {
    log.Fatal(err)
}

sum := api.DecodeI32(results[0])
```

For better performance, `CallWithStack()` allows reusing a stack buffer:

```go
stack := make([]uint64, 2)
for i := 0; i < 1000; i++ {
    stack[0] = uint64(i)
    stack[1] = uint64(i + 1)
    
    if err := add.CallWithStack(ctx, stack); err != nil {
        log.Fatal(err)
    }
    
    result := api.DecodeI32(stack[0])
    fmt.Println(result)
}
```

Sources: [runtime.go:306-376](), [api/wasm.go:356-422]()

### Encoding and Decoding WebAssembly Values

WebAssembly numeric values are 64-bit `uint64`. Helper functions convert between Go types and encoded WebAssembly values:

| Go Type   | Encode            | Decode            |
|-----------|-------------------|-------------------|
| `int32`   | `api.EncodeI32(v)` | `api.DecodeI32(v)` |
| `uint32`  | `api.EncodeU32(v)` | `api.DecodeU32(v)` |
| `int64`   | `uint64(v)`       | `int64(v)`        |
| `uint64`  | `v`               | `v`               |
| `float32` | `api.EncodeF32(v)` | `api.DecodeF32(v)` |
| `float64` | `api.EncodeF64(v)` | `api.DecodeF64(v)` |

Example:

```go
x := api.EncodeF32(3.14)
y := api.EncodeF32(2.71)
results, _ := multiply.Call(ctx, x, y)

product := api.DecodeF32(results[0])
```

Sources: [api/wasm.go:54-80]()

## Working with Memory

### Reading Memory

Access guest WebAssembly memory safely:

```go
mem := mod.Memory()
if mem == nil {
    log.Fatal("no memory exported")
}

b, ok := mem.ReadByte(offset)
u32, ok := mem.ReadUint32Le(offset)
u64, ok := mem.ReadUint64Le(offset)
f32, ok := mem.ReadFloat32Le(offset)
buf, ok := mem.Read(offset, length)
if !ok {
    log.Fatal("read out of bounds")
}
```

Note: `Read()` returns a zero-copy slice backed by Wasm memory.

Sources: [api/wasm.go:590-648](), [internal/wasm/memory.go:116-166]()

### Writing Memory

Write values and slices into guest memory:

```go
ok := mem.WriteByte(offset, 42)
ok := mem.WriteUint32Le(offset, 12345)
ok := mem.WriteFloat64Le(offset, 3.14159)

data := []byte("hello")
ok := mem.Write(offset, data)
ok := mem.WriteString(offset, "hello")
```

Sources: [api/wasm.go:649-682](), [internal/wasm/memory.go:168-222]()

### Growing Memory

Grow the Wasm linear memory:

```go
size := mem.Size()          // bytes
pages := mem.Pages()        // 64KB pages
prevPages, ok := mem.Grow(1) // attempts grow by 1 page
if !ok {
    log.Fatal("grow failed")
}
```

Sources: [api/wasm.go:576-589](), [internal/wasm/memory.go:229-281]()

## Configuration Options

### RuntimeConfig Options

The runtime configuration controls supported features, memory constraints, caching, and debugging:

```mermaid
graph TB
    RuntimeConfig["wazero.NewRuntimeConfig()"]
    
    Features["WithCoreFeatures(features)<br/>Enable/disable Wasm features"]
    MemLimit["WithMemoryLimitPages(pages)<br/>Limit maximum memory"]
    MemCap["WithMemoryCapacityFromMax(bool)<br/>Pre-allocate max memory"]
    Debug["WithDebugInfoEnabled(bool)<br/>DWARF-based stack traces"]
    Cache["WithCompilationCache(cache)<br/>Share compiled code"]
    Custom["WithCustomSections(bool)<br/>Parse custom sections"]
    Context["WithCloseOnContextDone(bool)<br/>Terminate on context done"]
    
    RuntimeConfig --> Features
    RuntimeConfig --> MemLimit
    RuntimeConfig --> MemCap
    RuntimeConfig --> Debug
    RuntimeConfig --> Cache
    RuntimeConfig --> Custom
    RuntimeConfig --> Context
    
    style RuntimeConfig fill:#f9f9f9
```

Examples:

```go
// Use WebAssembly 1.0 features only
config := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV1)

// Limit memory to 1MB (16 pages)
config = config.WithMemoryLimitPages(16)

// Enable DWARF debug info for better stack traces
config = config.WithDebugInfoEnabled(true)

// Share compilation cache between runtimes
cache := wazero.NewCompilationCache()
defer cache.Close()
config = config.WithCompilationCache(cache)

// Enable termination if context is canceled
config = config.WithCloseOnContextDone(true)
```

Sources: [config.go:24-150]()

### ModuleConfig Options

The module configuration specifies instance-specific options such as name, environment variables, args, standard I/O, filesystem mounts, clocks, and random sources:

```mermaid
graph TB
    ModuleConfig["wazero.NewModuleConfig()"]
    
    Name["WithName(name)<br/>Instance name"]
    Args["WithArgs(args...)<br/>Command-line arguments"]
    Env["WithEnv(key, value)<br/>Environment variables"]
    FS["WithFS(fs) / WithFSConfig(config)<br/>Filesystem access"]
    Stdio["WithStdin/Stdout/Stderr<br/>Standard I/O"]
    Time["WithWalltime/Nanotime<br/>Clock access"]
    Sleep["WithNanosleep()<br/>Sleep capability"]
    Random["WithRandSource(reader)<br/>Randomness source"]
    Start["WithStartFunctions(names...)<br/>Override start functions"]
    
    ModuleConfig --> Name
    ModuleConfig --> Args
    ModuleConfig --> Env
    ModuleConfig --> FS
    ModuleConfig --> Stdio
    ModuleConfig --> Time
    ModuleConfig --> Sleep
    ModuleConfig --> Random
    ModuleConfig --> Start
    
    style ModuleConfig fill:#f9f9f9
```

Standard configuration example:

```go
config := wazero.NewModuleConfig().
    WithName("app").
    WithArgs("app", "arg1", "arg2").
    WithEnv("HOME", "/home/user").
    WithStdin(os.Stdin).
    WithStdout(os.Stdout).
    WithStderr(os.Stderr).
    WithFS(os.DirFS("/tmp")).
    WithSysWalltime().
    WithSysNanotime().
    WithSysNanosleep().
    WithRandSource(rand.Reader)
```

Advanced configuration using custom clocks:

```go
config := wazero.NewModuleConfig().
    WithWalltime(
        func(context.Context) (int64, int32) {
            return customClock.Now()
        },
        sys.ClockResolution(time.Microsecond.Nanoseconds()),
    ).
    WithNanotime(
        func(context.Context) int64 {
            return customTimer.Elapsed()
        },
        sys.ClockResolution(1),
    )
```

Filesystem mounts can be configured via `FSConfig` for granular control.

Sources: [config.go:433-843]()

## Host Functions

Host functions expose Go functions to be callable in WebAssembly modules, enabling rich interaction between host and guest.

### Defining Host Functions

```mermaid
graph TB
    Runtime["Runtime"]
    Builder["NewHostModuleBuilder(name)"]
    HostModule["HostModuleBuilder"]
    
    FuncBuilder["NewFunctionBuilder()"]
    HostFunc["HostFunctionBuilder"]
    
    WithFunc["WithFunc(goFunc)"]
    WithGo["WithGoFunction(fn, params, results)"]
    WithGoMod["WithGoModuleFunction(fn, params, results)"]
    
    Export["Export(name)"]
    Instantiate["Instantiate(ctx)"]
    Module["api.Module"]
    
    Runtime --> Builder
    Builder --> HostModule
    HostModule --> FuncBuilder
    FuncBuilder --> HostFunc
    
    HostFunc --> WithFunc
    HostFunc --> WithGo
    HostFunc --> WithGoMod
    
    WithFunc --> Export
    WithGo --> Export
    WithGoMod --> Export
    Export --> HostModule
    HostModule --> Instantiate
    Instantiate --> Module
    
    style HostModule fill:#f9f9f9
    style Module fill:#f9f9f9
```

Using reflection (`WithFunc`) makes defining host functions simple:

```go
logger := func(ctx context.Context, msg uint32, len uint32) {
    mod := api.GetModule(ctx)
    buf, _ := mod.Memory().Read(msg, len)
    fmt.Println(string(buf))
}

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithFunc(logger).
    Export("log").
    Instantiate(ctx)
```

If accessing guest memory or module state is needed, `api.Module` can be passed as a parameter:

```go
readString := func(ctx context.Context, mod api.Module, offset uint32) string {
    mem := mod.Memory()
    buf, _ := mem.Read(offset, 1024)
    end := bytes.IndexByte(buf, 0)
    return string(buf[:end])
}

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithFunc(readString).
    Export("read_string").
    Instantiate(ctx)
```

Sources: [builder.go:10-138]()

### High-Performance Host Functions

For performance-critical scenarios, use `WithGoFunction` or `WithGoModuleFunction` which operate on raw stacks of `uint64`:

```go
// Without module access
add := api.GoFunc(func(ctx context.Context, stack []uint64) {
    x := api.DecodeU32(stack[0])
    y := api.DecodeU32(stack[1])
    stack[0] = api.EncodeU32(x + y)
})

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithGoFunction(add, 
        []api.ValueType{api.ValueTypeI32, api.ValueTypeI32},
        []api.ValueType{api.ValueTypeI32}).
    Export("add").
    Instantiate(ctx)
```

```go
// With module access
readMem := api.GoModuleFunc(func(ctx context.Context, mod api.Module, stack []uint64) {
    offset := api.DecodeU32(stack[0])
    length := api.DecodeU32(stack[1])
    
    mem := mod.Memory()
    buf, ok := mem.Read(offset, length)
    if !ok {
        stack[0] = 1 // error
        return
    }
    // Process buf...
    stack[0] = 0 // success
})

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithGoModuleFunction(readMem,
        []api.ValueType{api.ValueTypeI32, api.ValueTypeI32},
        []api.ValueType{api.ValueTypeI32}).
    Export("read_memory").
    Instantiate(ctx)
```

Sources: [builder.go:40-138](), [api/wasm.go:424-500]()

## Error Handling

### Exit Errors

Modules can signal programmatic exits via WASI's `proc_exit`. This typically results in an error of type `sys.ExitError`.

```go
mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    if exitErr, ok := err.(*sys.ExitError); ok {
        fmt.Printf("Module exited with code: %d\n", exitErr.ExitCode())
        os.Exit(int(exitErr.ExitCode()))
    }
    log.Fatal(err)
}
```

Sources: [runtime.go:306-376]()

### Context Cancellation

With `RuntimeConfig.WithCloseOnContextDone(true)`, executing modules will be terminated when the associated Go context is cancelled or times out, avoiding blocking goroutines or leaking OS threads.

```go
config := wazero.NewRuntimeConfig().
    WithCloseOnContextDone(true)

r := wazero.NewRuntimeWithConfig(ctx, config)

// Create a context with timeout
ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
defer cancel()

mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    if exitErr, ok := err.(*sys.ExitError); ok {
        if exitErr.ExitCode() == sys.ExitCodeDeadlineExceeded {
            fmt.Println("Module timed out")
        }
    }
}
```

Sources: [config.go:149-172]()

### Validation Errors

Invalid WebAssembly binaries, feature mismatches, or memory limit violations cause compilation or instantiation errors at the API boundary:

```go
compiled, err := r.CompileModule(ctx, wasmBinary)
if err != nil {
    // Could be:
    // - Invalid WebAssembly binary
    // - Unsupported features
    // - Memory limits exceeded
    log.Fatal(err)
}
```

Sources: [runtime.go:228-266]()

## Engine Selection

wazero supports two WebAssembly execution engines:

```mermaid
graph TB
    Source["WebAssembly Source"]
    
    Auto["NewRuntimeConfig()<br/>(Auto-detect engine)"]
    Compiler["NewRuntimeConfigCompiler()<br/>(Explicit compiler)"]
    Interpreter["NewRuntimeConfigInterpreter()<br/>(Explicit interpreter)"]
    
    PlatformCheck{Platform Supported?}
    
    CompilerEngine["Wazevo Compiler<br/>High Performance<br/>amd64/arm64 only"]
    InterpreterEngine["Interpreter<br/>Universal<br/>All platforms"]
    
    Source --> Auto
    Source --> Compiler
    Source --> Interpreter
    
    Auto --> PlatformCheck
    Compiler --> PlatformCheck
    Interpreter --> InterpreterEngine
    
    PlatformCheck -->|Yes| CompilerEngine
    PlatformCheck -->|No| InterpreterEngine
    
    style CompilerEngine fill:#f9f9f9
    style InterpreterEngine fill:#f9f9f9
```

- **Auto** (default): chooses compiler on supported platforms (amd64, arm64), else interpreter.
- **Compiler**: use Wazevo compiler exclusively (panics on unsupported platforms).
- **Interpreter**: use interpreter exclusively (supported everywhere, slower).

Example:

```go
config := wazero.NewRuntimeConfigCompiler()
r := wazero.NewRuntimeWithConfig(ctx, config)
```

Sources: [config.go:173-246](), [runtime.go:146-191]()

## Common Patterns

### WASI Module Execution

WASI support enables POSIX-like functionality for Wasm modules:

```go
import (
    "github.com/tetratelabs/wazero"
    "github.com/tetratelabs/wazero/imports/wasi_snapshot_preview1"
)

ctx := context.Background()
r := wazero.NewRuntime(ctx)
defer r.Close(ctx)

// Instantiate WASI
wasi_snapshot_preview1.MustInstantiate(ctx, r)

// Configure module with stdio and filesystem
config := wazero.NewModuleConfig().
    WithStdout(os.Stdout).
    WithStderr(os.Stderr).
    WithFS(os.DirFS(".")).
    WithArgs("app", "arg1", "arg2")

wasmBinary, _ := os.ReadFile("app.wasm")
mod, err := r.InstantiateWithConfig(ctx, wasmBinary, config)
if err != nil {
    log.Fatal(err)
}
defer mod.Close(ctx)
```

Sources: [runtime.go:290-312]()

### Multiple Module Instances

Reuse compiled modules with different configurations:

```go
compiled, _ := r.CompileModule(ctx, wasmBinary)
defer compiled.Close(ctx)

var instances []api.Module
for i := 0; i < 10; i++ {
    config := wazero.NewModuleConfig().WithName("")
    mod, _ := r.InstantiateModule(ctx, compiled, config)
    instances = append(instances, mod)
}

for _, mod := range instances {
    mod.Close(ctx)
}
```

Sources: [config.go:499-509]()

### Shared Compilation Cache

Share compiled code across multiple runtimes using a `CompilationCache`:

```go
cache := wazero.NewCompilationCache()
defer cache.Close()

config := wazero.NewRuntimeConfig().
    WithCompilationCache(cache)

r1 := wazero.NewRuntimeWithConfig(ctx, config)
r2 := wazero.NewRuntimeWithConfig(ctx, config)

defer r1.Close(ctx)
defer r2.Close(ctx)

mod1, _ := r1.Instantiate(ctx, wasmBinary)
mod2, _ := r2.Instantiate(ctx, wasmBinary)
```

Sources: [config.go:115-137]()

---

This concludes the high-level user guide for wazero. For complete CLI flags and usage, see [CLI Usage](#2.1). For in-depth Go API usage, see [Go API](#2.2). For detailed configuration, see [Configuration](#2.3). For comprehensive host function implementation and patterns, see [Host Functions](#2.4).

Sources: [runtime.go](), [config.go](), [builder.go](), [api/wasm.go]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/wazero/README.md](cmd/wazero/README.md)
- [cmd/wazero/testdata/wasi_arg.wasm](cmd/wazero/testdata/wasi_arg.wasm)
- [cmd/wazero/testdata/wasi_arg.wat](cmd/wazero/testdata/wasi_arg.wat)
- [cmd/wazero/wazero.go](cmd/wazero/wazero.go)
- [cmd/wazero/wazero_test.go](cmd/wazero/wazero_test.go)
- [experimental/logging/log_listener.go](experimental/logging/log_listener.go)
- [imports/assemblyscript/assemblyscript_test.go](imports/assemblyscript/assemblyscript_test.go)
- [imports/wasi_snapshot_preview1/wasi_test.go](imports/wasi_snapshot_preview1/wasi_test.go)
- [internal/logging/logging.go](internal/logging/logging.go)
- [internal/logging/logging_test.go](internal/logging/logging_test.go)
- [internal/version/version.go](internal/version/version.go)

</details>





## Purpose and Scope

This document describes the `wazero` command-line interface (CLI) tool, which provides a standalone executable for compiling and running WebAssembly modules without writing Go code. The CLI offers direct access to wazero's runtime capabilities through a simple command-line interface.

For information about using wazero programmatically as a Go library, see [Go API](#2.2). For configuration details applicable to both CLI and API usage, see [Configuration](#2.3).

Sources: [cmd/wazero/wazero.go:1-68]()

## Command Structure

```mermaid
graph TB
    CLI["wazero CLI<br/>(main entry point)"]
    
    subgraph "Commands"
        CompileCmd["compile<br/>doCompile()"]
        RunCmd["run<br/>doRun()"]
        VersionCmd["version"]
    end
    
    subgraph "Core Components"
        Runtime["wazero.Runtime"]
        CompileModule["rt.CompileModule()"]
        InstantiateModule["rt.InstantiateModule()"]
    end
    
    subgraph "Configuration"
        RuntimeConfig["wazero.RuntimeConfig"]
        ModuleConfig["wazero.ModuleConfig"]
        Cache["CompilationCache"]
    end
    
    subgraph "WASI Integration"
        WASIImports["wasi_snapshot_preview1"]
        FSContext["FSConfig + mounts"]
        Env["Environment variables"]
    end
    
    CLI --> CompileCmd
    CLI --> RunCmd
    CLI --> VersionCmd
    
    CompileCmd --> Runtime
    CompileCmd --> RuntimeConfig
    CompileCmd --> Cache
    Runtime --> CompileModule
    
    RunCmd --> Runtime
    RunCmd --> RuntimeConfig
    RunCmd --> ModuleConfig
    RunCmd --> WASIImports
    Runtime --> InstantiateModule
    
    ModuleConfig --> FSContext
    ModuleConfig --> Env
    
    style CLI fill:#f9f9f9
    style Runtime fill:#e8e8e8
    style WASIImports fill:#e8e8e8
```

The CLI routes commands through `doMain()` which parses the first argument to determine the subcommand. Each command has its own handler function that configures the runtime and invokes the appropriate wazero APIs.

Sources: [cmd/wazero/wazero.go:30-68]()

---

## Commands

### compile

Pre-compiles a WebAssembly module to native machine code without executing it. This is useful for ahead-of-time (AOT) compilation scenarios, benchmarking compilation performance, or validating modules.

**Syntax:**
```
wazero compile [options] <path to wasm file>
```

**Options:**

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-h` | bool | false | Print help information |
| `--cachedir` | string | "" | Directory to cache compiled native code (reused across runs) |
| `--workers` | int | 1 | Number of parallel compilation workers (experimental) |
| `--count` | int | 1 | Number of times to compile (for benchmarking)* |
| `--cpuprofile` | string | "" | Enable CPU profiling and write to specified path* |
| `--memprofile` | string | "" | Enable memory profiling and write to specified path* |

\* Only available in development builds (not in released binaries)

**Implementation Flow:**

```mermaid
graph LR
    Input["WebAssembly<br/>Binary File"]
    Parse["Parse CLI args<br/>(doCompile)"]
    ReadFile["os.ReadFile()"]
    ConfigRuntime["Configure<br/>RuntimeConfig"]
    CreateCache["Setup cache<br/>(if --cachedir)"]
    SetWorkers["WithCompilationWorkers()"]
    CreateRuntime["wazero.NewRuntimeWithConfig()"]
    CompileLoop["Compilation Loop<br/>(--count times)"]
    CompileCall["rt.CompileModule()"]
    Cleanup["compiledModule.Close()"]
    
    Input --> Parse
    Parse --> ReadFile
    ReadFile --> ConfigRuntime
    ConfigRuntime --> CreateCache
    CreateCache --> SetWorkers
    SetWorkers --> CreateRuntime
    CreateRuntime --> CompileLoop
    CompileLoop --> CompileCall
    CompileCall --> Cleanup
    
    style Input fill:#f9f9f9
    style CompileCall fill:#e8e8e8
```

**Key Behaviors:**

- **Cache reuse**: When `--cachedir` is specified, compiled native code is stored and reused for the same wazero version, improving subsequent compilation times
- **Worker parallelism**: The `--workers` flag enables parallel compilation of functions (capped at `GOMAXPROCS`)
- **Validation**: The compilation process validates the WebAssembly module structure
- **No execution**: The module is not instantiated or executed

**Exit Codes:**
- `0` - Success
- `1` - Error (invalid file, compilation error, invalid flags)

Sources: [cmd/wazero/wazero.go:70-158]()

---

### run

Executes a WebAssembly module with full WASI support and configurable I/O, filesystem access, and networking.

**Syntax:**
```
wazero run [options] <path to wasm file> [--] <wasm args>
```

**Options:**

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-h` | bool | false | Print help information |
| `--interpreter` | bool | false | Use interpreter instead of compiler (portable but slower) |
| `--env` | string | - | Environment variable as `KEY=VALUE` (repeatable) |
| `--env-inherit` | bool | false | Inherit environment variables from host process |
| `--mount` | string | - | Mount host directory: `<host-path>[:<wasm-path>][:ro]` (repeatable) |
| `--listen` | string | - | Open TCP socket: `<host:port>` (repeatable) |
| `--timeout` | duration | 0 | Maximum execution time (e.g., "300ms", "1.5h") |
| `--hostlogging` | string | - | Log host function calls to stderr (see scopes below) |
| `--cachedir` | string | "" | Directory to cache compiled native code |
| `--workers` | int | 1 | Number of parallel compilation workers (experimental) |
| `--cpuprofile` | string | "" | Enable CPU profiling* |
| `--memprofile` | string | "" | Enable memory profiling* |

\* Only available in development builds

**Host Logging Scopes:**

The `--hostlogging` flag accepts comma-separated scope names:

| Scope | Functions Logged |
|-------|------------------|
| `all` | All host function calls |
| `clock` | `clock_time_get`, time-related functions |
| `filesystem` | `fd_read`, `fd_write`, `path_open`, filesystem operations |
| `memory` | `emscripten_notify_memory_growth`, memory operations |
| `proc` | `proc_exit`, process control functions |
| `poll` | `poll_oneoff`, polling operations |
| `random` | `random_get`, randomness functions |
| `sock` | `sock_accept`, socket operations |

**Execution Flow:**

```mermaid
graph TB
    Input["Command Line<br/>Arguments"]
    
    subgraph "Initialization"
        ParseArgs["Parse flags<br/>(doRun)"]
        ReadWasm["os.ReadFile()"]
        ConfigRT["Create RuntimeConfig"]
        ConfigMod["Create ModuleConfig"]
        SetupFS["Configure FSConfig<br/>(--mount)"]
        SetupEnv["Set environment<br/>(--env, --env-inherit)"]
        SetupNet["Configure sockets<br/>(--listen)"]
    end
    
    subgraph "Compilation"
        CompileWasm["rt.CompileModule()"]
        DetectImports["detectImports()<br/>Check for WASI"]
    end
    
    subgraph "Instantiation"
        InstallWASI["wasi_snapshot_preview1<br/>.MustInstantiate()"]
        InstantiateGuest["rt.InstantiateModule()"]
        StartFunc["_start() called<br/>automatically"]
    end
    
    subgraph "Execution"
        WasmExec["Module executes"]
        HostCalls["Host function calls<br/>(WASI)"]
        Timeout["Check timeout<br/>(if --timeout)"]
    end
    
    Exit["Exit with code"]
    
    Input --> ParseArgs
    ParseArgs --> ReadWasm
    ReadWasm --> ConfigRT
    ConfigRT --> ConfigMod
    ConfigMod --> SetupFS
    SetupFS --> SetupEnv
    SetupEnv --> SetupNet
    SetupNet --> CompileWasm
    CompileWasm --> DetectImports
    DetectImports --> InstallWASI
    InstallWASI --> InstantiateGuest
    InstantiateGuest --> StartFunc
    StartFunc --> WasmExec
    WasmExec --> HostCalls
    WasmExec --> Timeout
    HostCalls --> Exit
    Timeout --> Exit
    
    style CompileWasm fill:#e8e8e8
    style WasmExec fill:#e8e8e8
```

**Filesystem Mounting:**

The `--mount` flag syntax: `<host-path>[:<wasm-path>][:ro]`

- **host-path**: Absolute or relative path on the host system
- **wasm-path**: Path as seen by the WebAssembly module (defaults to host-path if omitted)
- **:ro**: Optional read-only suffix

Examples:
```bash
# Mount current directory as root (read-write)
wazero run --mount=.:/ app.wasm

# Mount specific directory read-only
wazero run --mount=/data:/mnt/data:ro app.wasm

# Multiple mounts
wazero run --mount=/tmp:/tmp --mount=/etc:/etc:ro app.wasm
```

The implementation uses `sysfs.DirFS` to create filesystem abstractions and validates paths at CLI startup.

Sources: [cmd/wazero/wazero.go:160-380](), [cmd/wazero/wazero.go:382-432]()

**Environment Variables:**

```bash
# Set individual variables
wazero run --env=DATABASE_URL=sqlite:///app.db --env=LOG_LEVEL=debug app.wasm

# Inherit from host
wazero run --env-inherit app.wasm

# Combine: inherit and override/add
wazero run --env-inherit --env=LOG_LEVEL=trace app.wasm
```

Variables specified with `--env` are appended after inherited ones, allowing overrides.

Sources: [cmd/wazero/wazero.go:252-264]()

**TCP Socket Support:**

```bash
# Listen on localhost:8080
wazero run --listen=localhost:8080 server.wasm

# Random port on all interfaces
wazero run --listen=:0 server.wasm

# Multiple listeners
wazero run --listen=:8080 --listen=:8443 server.wasm
```

The implementation validates socket addresses and creates `sock.Config` for the runtime context.

Sources: [cmd/wazero/wazero.go:435-453]()

**Timeout Handling:**

When a timeout is specified, the runtime context is wrapped with `context.WithTimeout()`. If execution exceeds the duration:
- The module is closed with `ExitCodeDeadlineExceeded`
- An error message is printed to stderr
- The CLI exits with the deadline exceeded code

Sources: [cmd/wazero/wazero.go:306-315](), [cmd/wazero/wazero.go:367-372]()

**WASI Import Detection:**

The CLI automatically detects whether a module imports WASI functions and instantiates the appropriate host module:

```mermaid
graph LR
    Detect["detectImports()<br/>Scan imports"]
    
    Decision{"Import<br/>Module?"}
    
    WASICurrent["wasi_snapshot_preview1<br/>.MustInstantiate()"]
    WASIUnstable["Export to<br/>wasi_unstable"]
    Default["No WASI<br/>(bare module)"]
    
    Instantiate["rt.InstantiateModule()"]
    
    Detect --> Decision
    Decision -->|"wasi_snapshot_preview1"| WASICurrent
    Decision -->|"wasi_unstable"| WASIUnstable
    Decision -->|"other/none"| Default
    
    WASICurrent --> Instantiate
    WASIUnstable --> Instantiate
    Default --> Instantiate
    
    style Detect fill:#e8e8e8
```

This supports both the current WASI standard (`wasi_snapshot_preview1`) and the legacy unstable version.

Sources: [cmd/wazero/wazero.go:348-364](), [cmd/wazero/wazero.go:455-474]()

**Exit Codes:**
- `0` - Success (normal exit)
- `1` - CLI error (invalid flags, file not found, compilation error)
- `2+` - Application exit code (from `proc_exit` or returned by `_start`)
- `64` - Deadline exceeded (timeout)

Sources: [cmd/wazero/wazero.go:367-376]()

---

### version

Displays the version of the wazero CLI.

**Syntax:**
```
wazero version
```

**Output:**
Prints the version string to stdout. The version is determined at build time from the `internal/version` package.

**Example:**
```bash
$ wazero version
v1.7.0
```

Sources: [cmd/wazero/wazero.go:60-62]()

---

## Configuration Options

### Compilation Cache

Both `compile` and `run` commands support `--cachedir` to persist compiled native code:

```mermaid
graph LR
    CacheDir["--cachedir<br/>flag"]
    
    Validate["Validate directory<br/>(maybeUseCacheDir)"]
    
    Create["NewCompilationCacheWithDir()"]
    
    RuntimeCfg["RuntimeConfig<br/>.WithCompilationCache()"]
    
    subgraph "Cache Behavior"
        CheckExists["Check if<br/>code exists"]
        Reuse["Reuse if<br/>same version"]
        Store["Store new<br/>compilation"]
    end
    
    Runtime["wazero.Runtime"]
    
    CacheDir --> Validate
    Validate --> Create
    Create --> RuntimeCfg
    RuntimeCfg --> Runtime
    
    Runtime --> CheckExists
    CheckExists --> Reuse
    CheckExists --> Store
    
    style Create fill:#e8e8e8
```

The cache is version-specific: compiled code is only reused if the wazero version matches.

Sources: [cmd/wazero/wazero.go:483-503]()

### Parallel Compilation

The `--workers` flag controls compilation parallelism:

```go
// Set number of compilation workers
ctx = experimental.WithCompilationWorkers(ctx, workers)
rt := wazero.NewRuntimeWithConfig(ctx, config)
```

- Automatically capped at `GOMAXPROCS` if the specified value exceeds it
- Warning printed to stderr when capping occurs
- Only affects compilation time, not runtime execution

Sources: [cmd/wazero/wazero.go:135-140](), [cmd/wazero/wazero.go:488-491]()

### Engine Selection

The `--interpreter` flag switches from the high-performance compiler to the portable interpreter:

| Mode | Configuration | Platforms | Performance |
|------|---------------|-----------|-------------|
| Compiler (default) | `wazero.NewRuntimeConfig()` | amd64, arm64 | 10x-100x faster |
| Interpreter | `wazero.NewRuntimeConfigInterpreter()` | All Go platforms | Portable fallback |

Sources: [cmd/wazero/wazero.go:279-284]()

---

## Profiling Support

Development builds include CPU and memory profiling capabilities:

**CPU Profiling:**
```bash
wazero run --cpuprofile=cpu.prof app.wasm
go tool pprof cpu.prof
```

**Memory Profiling:**
```bash
wazero compile --memprofile=mem.prof app.wasm
go tool pprof mem.prof
```

The profiling flags are only available when `version.GetWazeroVersion() == version.Default`, which is true for development builds but false for releases.

Sources: [cmd/wazero/wazero.go:80-91](), [cmd/wazero/wazero.go:210-216](), [cmd/wazero/wazero.go:534-564]()

---

## Common Usage Examples

### Basic Execution

```bash
# Run a simple WASI application
wazero run hello.wasm

# Run with arguments
wazero run app.wasm arg1 arg2

# Run with explicit argument separator
wazero run app.wasm -- --flag value
```

### Filesystem Access

```bash
# Read-write access to current directory
wazero run --mount=.:/ cat.wasm /file.txt

# Read-only access to data directory
wazero run --mount=/data:/data:ro processor.wasm

# Multiple mounts with different permissions
wazero run \
  --mount=/input:/input:ro \
  --mount=/output:/output \
  --mount=/config:/config:ro \
  processor.wasm
```

### Environment Configuration

```bash
# Set environment variables
wazero run \
  --env=DATABASE_URL=postgres://localhost/mydb \
  --env=API_KEY=secret123 \
  server.wasm

# Inherit and override
wazero run --env-inherit --env=PORT=8080 server.wasm
```

### Debugging and Logging

```bash
# Log all WASI calls
wazero run --hostlogging=all app.wasm 2>wasi.log

# Log only filesystem operations
wazero run --hostlogging=filesystem file-processor.wasm

# Log multiple scopes
wazero run --hostlogging=filesystem,random,proc app.wasm
```

### Performance Optimization

```bash
# Pre-compile for faster subsequent runs
wazero compile --cachedir=~/.wazero/cache app.wasm

# Run with cached compilation
wazero run --cachedir=~/.wazero/cache app.wasm

# Parallel compilation (faster for large modules)
wazero compile --workers=8 --cachedir=./cache large-app.wasm
```

### Network Services

```bash
# Start a server on port 8080
wazero run --listen=:8080 server.wasm

# Listen on specific interface
wazero run --listen=192.168.1.10:8080 server.wasm

# Multiple ports
wazero run --listen=:8080 --listen=:8443 server.wasm
```

### Timeouts

```bash
# Kill after 5 seconds
wazero run --timeout=5s long-running.wasm

# Use for tests/CI with strict time limits
wazero run --timeout=100ms --env=MODE=test test-suite.wasm
```

Sources: [cmd/wazero/wazero_test.go:251-483]()

---

## Standard I/O Configuration

The CLI automatically configures standard I/O streams for WASI modules:

| Stream | Configuration | Source |
|--------|---------------|--------|
| stdin | `os.Stdin` | Host process stdin |
| stdout | `os.Stdout` | Host process stdout |
| stderr | `os.Stderr` | Host process stderr |

These are configured via `ModuleConfig` in the `doRun()` function and correspond to WASI file descriptors 0, 1, and 2 respectively.

```go
conf := wazero.NewModuleConfig().
    WithStdout(stdOut).
    WithStderr(stdErr).
    WithStdin(os.Stdin)
```

Sources: [cmd/wazero/wazero.go:328-331]()

---

## Error Handling

The CLI uses exit codes to communicate results:

```mermaid
graph TB
    Start["CLI Execution"]
    
    ParseError{"Parse<br/>error?"}
    FileError{"File read<br/>error?"}
    CompileError{"Compile<br/>error?"}
    RuntimeError{"Runtime<br/>error?"}
    
    ExitError{"sys.ExitError?"}
    
    PrintUsage["Print usage to stderr"]
    PrintError["Print error to stderr"]
    
    Exit1["Exit code 1"]
    ExitN["Exit code N<br/>(from WASM)"]
    Exit64["Exit code 64<br/>(deadline)"]
    Exit0["Exit code 0"]
    
    Start --> ParseError
    ParseError -->|Yes| PrintUsage
    ParseError -->|No| FileError
    
    FileError -->|Yes| PrintError
    FileError -->|No| CompileError
    
    CompileError -->|Yes| PrintError
    CompileError -->|No| RuntimeError
    
    RuntimeError -->|Yes| ExitError
    RuntimeError -->|No| Exit0
    
    ExitError -->|Yes| ExitN
    ExitError -->|No| PrintError
    
    PrintUsage --> Exit1
    PrintError --> Exit1
    
    ExitN -->|64| Exit64
    ExitN -->|other| ExitN
    
    style Start fill:#f9f9f9
    style Exit0 fill:#e8e8e8
```

All error messages are written to stderr to keep stdout clean for application output.

Sources: [cmd/wazero/wazero.go:35-67](), [cmd/wazero/wazero.go:367-376]()

---

# Page: Go API

# Go API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RATIONALE.md](RATIONALE.md)
- [api/wasm.go](api/wasm.go)
- [cache.go](cache.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [example_test.go](example_test.go)
- [examples/allocation/rust/greet.go](examples/allocation/rust/greet.go)
- [examples/allocation/rust/testdata/Cargo.toml](examples/allocation/rust/testdata/Cargo.toml)
- [examples/allocation/rust/testdata/greet.rs](examples/allocation/rust/testdata/greet.rs)
- [examples/allocation/rust/testdata/greet.wasm](examples/allocation/rust/testdata/greet.wasm)
- [examples/basic/README.md](examples/basic/README.md)
- [examples/basic/add.go](examples/basic/add.go)
- [examples/basic/add_test.go](examples/basic/add_test.go)
- [examples/basic/testdata/add.go](examples/basic/testdata/add.go)
- [examples/import-go/age-calculator.go](examples/import-go/age-calculator.go)
- [examples/import-go/age-calculator_test.go](examples/import-go/age-calculator_test.go)
- [examples/multiple-results/multiple-results.go](examples/multiple-results/multiple-results.go)
- [examples/multiple-results/multiple-results_test.go](examples/multiple-results/multiple-results_test.go)
- [experimental/checkpoint.go](experimental/checkpoint.go)
- [experimental/close.go](experimental/close.go)
- [experimental/close_test.go](experimental/close_test.go)
- [experimental/memory.go](experimental/memory.go)
- [experimental/wazerotest/wazerotest.go](experimental/wazerotest/wazerotest.go)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [internal/testing/maintester/maintester.go](internal/testing/maintester/maintester.go)
- [internal/wasm/memory.go](internal/wasm/memory.go)
- [internal/wasm/memory_test.go](internal/wasm/memory_test.go)
- [internal/wasm/module_instance.go](internal/wasm/module_instance.go)
- [internal/wasm/module_instance_test.go](internal/wasm/module_instance_test.go)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [sys/clock.go](sys/clock.go)

</details>



This page documents the programmatic Go API for using wazero as an embedded WebAssembly runtime. It covers creating runtimes, compiling modules, instantiating them, and executing functions. For runtime and module configuration options, see [Configuration](#2.3). For creating host functions in Go, see [Host Functions](#2.4).

## Core API Types

The wazero Go API provides a layered abstraction for WebAssembly execution:

```mermaid
graph TB
    Runtime["Runtime<br/>(runtime.go)"]
    CompiledModule["CompiledModule<br/>(config.go)"]
    Module["api.Module<br/>(api/wasm.go)"]
    Function["api.Function<br/>(api/wasm.go)"]
    Memory["api.Memory<br/>(api/wasm.go)"]
    Global["api.Global<br/>(api/wasm.go)"]
    Store["wasm.Store<br/>(internal/wasm/store.go)"]
    ModuleInstance["wasm.ModuleInstance<br/>(internal/wasm/store.go)"]
    
    Runtime -->|"CompileModule()"| CompiledModule
    Runtime -->|"InstantiateModule()"| Module
    CompiledModule -->|"InstantiateModule()"| Module
    Module -->|"ExportedFunction()"| Function
    Module -->|"Memory() / ExportedMemory()"| Memory
    Module -->|"ExportedGlobal()"| Global
    
    Runtime -.->|"contains"| Store
    Store -.->|"manages"| ModuleInstance
    Module -.->|"wraps"| ModuleInstance
    
    style Runtime fill:#f9f9f9
    style Module fill:#f9f9f9
    style Store fill:#e8e8e8
```

**Sources:** [runtime.go:21-144](), [config.go:307-358](), [api/wasm.go:133-217](), [internal/wasm/store.go:26-66]()

| Type | Description | Key Methods |
|------|-------------|-------------|
| `Runtime` | Main entry point for the WebAssembly runtime | `CompileModule()`, `InstantiateModule()`, `Close()` |
| `CompiledModule` | Decoded and validated WebAssembly module, ready for instantiation | `Name()`, `ExportedFunctions()`, `Close()` |
| `api.Module` | Instantiated module with live state (memory, globals, functions) | `ExportedFunction()`, `Memory()`, `Close()` |
| `api.Function` | Callable WebAssembly or host function | `Call()`, `Definition()` |
| `api.Memory` | Linear memory instance | `Read()`, `Write()`, `Grow()` |
| `wasm.Store` | Internal registry of instantiated modules and type system | `Instantiate()`, `Module()` |

---

## Runtime Creation

The `Runtime` interface is the main entry point and represents an embedded WebAssembly runtime that manages modules and their lifecycles.

The runtime can be created via:

```mermaid
graph LR
    NewRuntime["NewRuntime(ctx)"]
    NewRuntimeWithConfig["NewRuntimeWithConfig(ctx, config)"]
    NewRuntimeConfig["NewRuntimeConfig()"]
    NewRuntimeConfigCompiler["NewRuntimeConfigCompiler()"]
    NewRuntimeConfigInterpreter["NewRuntimeConfigInterpreter()"]
    
    Runtime["Runtime implementation<br/>(runtime.go:194-212)"]
    Store["wasm.Store"]
    Engine["wasm.Engine<br/>(compiler or interpreter)"]
    
    NewRuntime --> NewRuntimeConfig
    NewRuntimeConfig --> NewRuntimeWithConfig
    NewRuntimeConfigCompiler --> NewRuntimeWithConfig
    NewRuntimeConfigInterpreter --> NewRuntimeWithConfig
    
    NewRuntimeWithConfig --> Runtime
    Runtime --> Store
    Runtime --> Engine
    
    style Runtime fill:#f9f9f9
```

- `NewRuntime(ctx)` creates a runtime with default configuration.
- `NewRuntimeWithConfig(ctx, config)` uses a custom runtime configuration.
- Configuration can select engine type explicitly or use auto-detection between compiled (wazevo) or interpreter engine.

### Basic Runtime Creation

```go
ctx := context.Background()
r := wazero.NewRuntime(ctx)
defer r.Close(ctx)
```

This creates a runtime with default configuration enabling WebAssembly Core Features V2 and selecting the engine automatically between compiler and interpreter.

### Runtime with Custom Configuration

```go
config := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV1).
    WithMemoryLimitPages(1024).
    WithCloseOnContextDone(true)

r := wazero.NewRuntimeWithConfig(ctx, config)
defer r.Close(ctx)
```

Key configurable parameters include:

- `enabledFeatures`: WebAssembly features enabled (default `api.CoreFeaturesV2`)
- `memoryLimitPages`: maximum allowed memory pages per module (default 65536)
- `memoryCapacityFromMax`: whether to eagerly allocate max memory capacity
- `engineKind`: choice between compiler or interpreter backend or auto
- `ensureTermination`: enable module termination on context cancellation
- `cache`: compilation cache to share compiled modules among runtimes

**Sources:** [runtime.go:146-191](), [config.go:175-305]()

---

## Engine Selection

wazero supports two main execution engines:

| Engine       | Selection Criteria                         | Use Case                           |
|--------------|-------------------------------------------|----------------------------------|
| Compiler (wazevo) | Selected if platform supports compiler | High-performance scenarios on amd64 or arm64 |
| Interpreter  | Fallback or explicit interpreter config  | Universal platform support, debugging or low resources |

Example forcing an engine:

```go
// Force compiler engine
config := wazero.NewRuntimeConfigCompiler()

// Force interpreter engine
config := wazero.NewRuntimeConfigInterpreter()
```

**Sources:** [runtime.go:152-191](), [config.go:212-246]()

---

## Module Compilation

WebAssembly binaries must be compiled before instantiation. Compilation performs decoding, validation, and optionally ahead-of-time (AOT) or just-in-time compilation for faster execution.

```mermaid
graph LR
    Binary["WebAssembly Binary<br/>([]byte)"]
    CompileModule["Runtime.CompileModule(ctx, binary)"]
    Decode["binaryformat.DecodeModule()"]
    Validate["Module.Validate()"]
    TypeIDs["Store.GetFunctionTypeIDs()"]
    EngineCompile["Engine.CompileModule()"]
    CompiledModule["CompiledModule<br/>(compiledModule struct)"]
    
    Binary --> CompileModule
    CompileModule --> Decode
    Decode --> Validate
    Validate --> TypeIDs
    TypeIDs --> EngineCompile
    EngineCompile --> CompiledModule
    
    CompiledModule -.contains.-> WasmModule["wasm.Module"]
    CompiledModule -.contains.-> TypeIDList["[]FunctionTypeID"]
    
    style CompiledModule fill:#f9f9f9
```

### Basic Compilation Usage

```go
wasmBinary, _ := os.ReadFile("module.wasm")
compiled, err := r.CompileModule(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}
defer compiled.Close(ctx)
```

Compilation steps:

1. Decode the binary format via `binaryformat.DecodeModule()`.
2. Validate module structure and semantics via `Module.Validate()`.
3. Assign unique type identifiers to function types (`Store.GetFunctionTypeIDs()`).
4. Compile code with the engine (`Engine.CompileModule()`).

`CompiledModule` allows inspection of exports and metadata without instantiation.

### Inspecting Compiled Modules

```go
name := compiled.Name()
for fname, fdef := range compiled.ExportedFunctions() {
    fmt.Printf("Function %s - params: %v, results: %v\n", 
        fname, fdef.ParamTypes(), fdef.ResultTypes())
}
for mname, mem := range compiled.ExportedMemories() {
    min := mem.Min()
    max, ok := mem.Max()
    fmt.Printf("Memory %s - min %d, max %v\n", mname, min, max)
}
```

### Compilation Caching

Sharing compilation cache improves performance when multiple runtimes instantiate the same modules:

```go
cache := wazero.NewCompilationCache()
defer cache.Close(ctx)

config := wazero.NewRuntimeConfig().WithCompilationCache(cache)
r1 := wazero.NewRuntimeWithConfig(ctx, config)
r2 := wazero.NewRuntimeWithConfig(ctx, config)
```

The shared cache is keyed by the module content hash plus configuration.

**Sources:** [config.go:115-137](), [runtime.go:228-264]()

---

## Module Instantiation

Instantiation creates a live module instance, allocating memory, initializing globals, tables, and making functions callable.

```mermaid
graph TB
    CompiledOrBinary["CompiledModule or []byte"]
    Instantiate["Runtime.Instantiate() or InstantiateModule()"]
    StoreInstantiate["Store.Instantiate()"]
    NewModuleEngine["Engine.NewModuleEngine()"]
    ResolveImports["resolveImports()"]
    BuildMemory["buildMemory()"]
    BuildGlobals["buildGlobals()"]
    BuildTables["buildTables()"]
    ApplyData["applyData()"]
    ApplyElements["applyElements()"]
    RunStart["Execute start function"]
    Module["api.Module"]
    
    CompiledOrBinary --> Instantiate
    Instantiate --> StoreInstantiate
    StoreInstantiate --> NewModuleEngine
    StoreInstantiate --> ResolveImports
    StoreInstantiate --> BuildMemory
    StoreInstantiate --> BuildGlobals
    StoreInstantiate --> BuildTables
    StoreInstantiate --> ApplyData
    StoreInstantiate --> ApplyElements
    StoreInstantiate --> RunStart
    RunStart --> Module
    
    style Module fill:#f9f9f9
```

### Quick Instantiation (Compile + Instantiate)

```go
mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}
defer mod.Close(ctx)
```

This convenience method compiles and instantiates with default module configuration.

### Two-Phase Instantiation (Recommend for Reuse)

```go
compiled, err := r.CompileModule(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}

mod1, err := r.InstantiateModule(ctx, compiled, wazero.NewModuleConfig().WithName("instance1"))
mod2, err := r.InstantiateModule(ctx, compiled, wazero.NewModuleConfig().WithName("instance2"))
```

Better for instantiating multiple times from the same compiled module.

### Instantiation Workflow Summary

`Store.Instantiate()` creates the module instance steps:

- Create low-level `ModuleEngine` to execute compiled/interpreter code.
- Resolve imported functions, memories, globals, and tables from other modules.
- Build module memory instance and assign memory limits.
- Initialize globals with constant or imported values.
- Build function tables for indirect calls.
- Copy active data segments to memory.
- Initialize element segments for tables.
- Execute module start function if any.

### Module Configuration Example

```go
config := wazero.NewModuleConfig().
    WithName("my-module").
    WithStdout(os.Stdout).
    WithStdin(os.Stdin).
    WithFS(os.DirFS("/tmp")).
    WithStartFunctions() // Skip calling _start function automatically
```

**Sources:** [runtime.go:266-341](), [internal/wasm/store.go:311-412](), [config.go:433-853]()

---

## Import Resolution

Modules may import functions, memories, tables, and globals. These imports must be resolved during instantiation by satisfying references from already instantiated modules or host modules.

```go
// First instantiate the host module exporting "env" functions
_, err := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().WithFunc(myHostFunc).Export("log").
    Instantiate(ctx)

// Then instantiate Wasm module importing from "env"
mod, err := r.Instantiate(ctx, wasmBinary)
```

Import resolution validates the signatures and types for compatibility.

**Sources:** [internal/wasm/store.go:414-516]()

---

## Accessing Module Exports

Once instantiated, use the `api.Module` interface to access exports.

```mermaid
graph LR
    Module["api.Module"]
    ExportedFunction["ExportedFunction(name)"]
    Memory["Memory()"]
    ExportedMemory["ExportedMemory(name)"]
    ExportedGlobal["ExportedGlobal(name)"]
    
    Function["api.Function"]
    MemoryInstance["api.Memory"]
    GlobalInstance["api.Global"]
    
    Module --> ExportedFunction
    Module --> Memory
    Module --> ExportedMemory
    Module --> ExportedGlobal
    
    ExportedFunction --> Function
    Memory --> MemoryInstance
    ExportedMemory --> MemoryInstance
    ExportedGlobal --> GlobalInstance
    
    Function --> Call["Call(ctx, ...params) ([]uint64, error)"]
    MemoryInstance --> ReadWrite["Read/Write/Grow methods"]
    GlobalInstance --> GetSet["Get(), optionally Set() if mutable"]
    
    style Module fill:#f9f9f9
```

### Functions

```go
add := mod.ExportedFunction("add")
if add == nil {
    log.Fatal("function not found")
}
params, results := []uint64{5, 3}, []uint64{}
results, err := add.Call(ctx, params...)
if err != nil {
    log.Fatal(err)
}
fmt.Println("5 + 3 =", results[0])
```

You can inspect function signatures through `api.FunctionDefinition`.

### Memory

```go
mem := mod.Memory()
if mem == nil {
    log.Fatal("module has no memory")
}
data, ok := mem.Read(0, 128)
if ok {
    fmt.Printf("First 128 bytes: %x\n", data)
}
```

Or access named exported memory:

```go
mem = mod.ExportedMemory("memory")
```

### Globals

```go
counter := mod.ExportedGlobal("counter")
if counter != nil {
    val := counter.Get()
    fmt.Println("Counter value:", val)
}
```

**Sources:** [api/wasm.go:133-217](), [internal/wasm/store.go:280-315]()

---

## Calling Functions

The `api.Function` interface exposes two calling conventions:

```mermaid
graph TB
    Function["api.Function"]
    Call["Call(ctx, params...) ([]uint64, error)"]
    CallWithStack["CallWithStack(ctx, stack) error"]
    
    Function --> Call
    Function --> CallWithStack
    
    Call --> ValidateAndInvoke["Validate params count and invoke engine"]
    CallWithStack --> InvokeEngine
    
    InvokeEngine --> HostFunc["Host Function (Go fn)"]
    InvokeEngine --> WasmFunc["WebAssembly Function (compiled or interpreter)"]
    
    HostFunc --> ReturnResults["Return results"]
    WasmFunc --> ReturnResults
    
    style Function fill:#f9f9f9
```

### Basic Function Call Example

```go
add := mod.ExportedFunction("add")
results, err := add.Call(ctx, 5, 3)
if err != nil {
    log.Fatal(err)
}
fmt.Printf("5 + 3 = %d\n", results[0])
```

Function parameters and results are 64-bit unsigned integers (`uint64`). Use encoding helpers from `api` package to convert other types (e.g., `api.EncodeI32()`, `api.DecodeF64()`).

### Stack-Based Call (Advanced)

For performance sensitive or repeated calls, use the stack interface to avoid allocations:

```go
stack := make([]uint64, 2) // 2 params
stack[0] = 5
stack[1] = 3

err := add.CallWithStack(ctx, stack)
if err != nil {
    log.Fatal(err)
}

// Result is in stack[0]
fmt.Println("Result:", stack[0])
```

This method avoids slice allocations and copies by reusing the stack buffer.

### Function Call Flow Details

The interpreter engine performs these steps during `Call`:

1. Validate parameter count.
2. Check context cancellation if enabled.
3. Push parameters onto the value stack.
4. Create the call frame.
5. Invoke the function (host function or compiled instructions).
6. Capture results and return.
7. Handle traps and translate to Go errors with detailed stack traces.

**Sources:** [internal/engine/interpreter/interpreter.go:552-628](), [api/wasm.go:350-412]()

---

## Memory Operations

The `api.Memory` interface provides access to WebAssembly linear memory, supporting reading, writing, and growth.

```mermaid
graph TB
    Memory["api.Memory"]
    
    ReadOps["Read methods"]
    WriteOps["Write methods"]
    Grow["Grow()"]
    Size["Size() / Pages()"]
    
    Memory --> ReadOps
    Memory --> WriteOps
    Memory --> Grow
    Memory --> Size
    
    ReadOps --> ReadByte["ReadByte(offset)"]
    ReadOps --> ReadUint32Le["ReadUint32Le(offset)"]
    ReadOps --> ReadUint64Le["ReadUint64Le(offset)"]
    ReadOps --> ReadSlice["Read(offset, byteCount)"]
    
    WriteOps --> WriteByte["WriteByte(offset, v)"]
    WriteOps --> WriteUint32Le["WriteUint32Le(offset, v)"]
    WriteOps --> WriteUint64Le["WriteUint64Le(offset, v)"]
    WriteOps --> WriteSlice["Write(offset, bytes)"]
    WriteOps --> WriteString["WriteString(offset, str)"]
    
    style Memory fill:#f9f9f9
```

### Reading Memory

```go
mem := mod.Memory()

b, ok := mem.ReadByte(10)
if !ok {
    log.Fatal("out of bounds")
}

val32, ok := mem.ReadUint32Le(100)

data, ok := mem.Read(0, 64)
if ok {
    fmt.Printf("First 64 bytes: %x\n", data)
}
```

All read methods include bounds checking and return a boolean success indicator.

### Writing Memory

```go
success := mem.WriteByte(10, 42)
success = mem.WriteUint32Le(100, 0xdeadbeef)
success = mem.Write(1000, []byte("hello"))
success = mem.WriteString(1024, "world")
```

Bound checks ensure safe memory access.

### Growing Memory

```go
oldPages, ok := mem.Grow(10)
if !ok {
    log.Fatal("memory growth failed, possibly exceeding max")
}
fmt.Printf("Grew memory from %d to %d pages\n", oldPages, mem.Pages())
```

Growth is limited by the module-specified or runtime-configured maximum.

**Sources:** [internal/wasm/memory.go:40-286](), [api/wasm.go:420-537]()

---

## Module Lifecycle

Modules and runtimes require explicit closure to release resources such as memory, opened files, and native code.

```mermaid
graph TB
    Runtime["Runtime"]
    Module1["Module instance 1"]
    Module2["Module instance 2"]
    
    Runtime -->|"Instantiate"| Module1
    Runtime -->|"Instantiate"| Module2
    
    Module1 --> CloseMod1["mod1.Close(ctx)"]
    Module2 --> CloseMod2["mod2.Close(ctx)"]
    Runtime --> CloseRuntime["runtime.Close(ctx)"]
    
    CloseMod1 --> FreeMod1["Release memory, close sys.Context"]
    CloseMod2 --> FreeMod2["Release memory, close sys.Context"]
    CloseRuntime --> CloseAll["Close all modules and engine"]
    
    CloseAll --> FreeMod1
    CloseAll --> FreeMod2
    
    style Runtime fill:#f9f9f9
    style Module1 fill:#f9f9f9
    style Module2 fill:#f9f9f9
```

### Closing Modules

```go
mod, _ := r.Instantiate(ctx, wasmBinary)

// Close and release resources
err := mod.Close(ctx)
if err != nil {
    log.Fatal(err)
}

// Close with a specific exit code
err = mod.CloseWithExitCode(ctx, 1)
```

Closing a module frees:

- Memory buffers and allocated resources
- Filesystem handles via `sys.Context`
- Native resources held by compiled code modules

### Closing Runtimes

```go
r := wazero.NewRuntime(ctx)
defer r.Close(ctx) // closes all instantiated modules

// Or with an exit code
defer r.CloseWithExitCode(ctx, 0)
```

Closing a runtime closes all instantiated modules in reverse order and then releases the shared engine.

### Module Closed State

Check if a module is closed before using it:

```go
if mod.IsClosed() {
    log.Println("module is closed")
    return
}

fn := mod.ExportedFunction("foo")
res, err := fn.Call(ctx)
```

Modules may close asynchronously upon explicit close, context cancellation (if `WithCloseOnContextDone` enabled), or WASI exit calls.

**Sources:** [runtime.go:343-383](), [internal/wasm/store.go:662-679](), [api/wasm.go:200-214]()

---

## Retrieving Instantiated Modules by Name

The runtime registry allows retrieving a module instance by its instantiation name:

```go
mod1, _ := r.InstantiateModule(ctx, compiled,
    wazero.NewModuleConfig().WithName("mod1"))

retrieved := r.Module("mod1")
if retrieved != nil {
    fn := retrieved.ExportedFunction("exported_func")
    fn.Call(ctx)
}
```

`Runtime.Module()` returns the module or nil if not found.

**Sources:** [runtime.go:214-226](), [internal/wasm/store.go:26-65]()

---

## Complete Example

```go
package main

import (
    "context"
    "fmt"
    "log"
    "os"

    "github.com/tetratelabs/wazero"
    "github.com/tetratelabs/wazero/api"
)

func main() {
    ctx := context.Background()

    // 1. Create the runtime
    r := wazero.NewRuntime(ctx)
    defer r.Close(ctx)

    // 2. Load and compile the module
    wasmBinary, err := os.ReadFile("module.wasm")
    if err != nil {
        log.Fatal(err)
    }

    compiled, err := r.CompileModule(ctx, wasmBinary)
    if err != nil {
        log.Fatal(err)
    }
    defer compiled.Close(ctx)

    // 3. Instantiate the module with a name and stdout attached
    config := wazero.NewModuleConfig().
        WithName("example").
        WithStdout(os.Stdout)

    mod, err := r.InstantiateModule(ctx, compiled, config)
    if err != nil {
        log.Fatal(err)
    }
    defer mod.Close(ctx)

    // 4. Call an exported function
    add := mod.ExportedFunction("add")
    results, err := add.Call(ctx, 10, 20)
    if err != nil {
        log.Fatal(err)
    }
    fmt.Printf("10 + 20 = %d\n", results[0])

    // 5. Access linear memory
    mem := mod.Memory()
    if mem != nil {
        data, ok := mem.Read(0, 256)
        if ok {
            fmt.Printf("Memory bytes: % x\n", data[:16])
        }
    }
}
```

This illustrates typical usage: create runtime, compile module, instantiate with configuration, call an exported function, and access memory.

**Sources:** [runtime.go:21-144](), [config.go:307-358](), [api/wasm.go:133-217]()

---

# Summary

The wazero Go API allows embedding a zero-dependency WebAssembly runtime into Go programs with a straightforward interface for creating runtimes, compiling and instantiating modules, calling functions, accessing memory, and managing the module lifecycle. It balances simple convenience methods with advanced control over execution engines, caching, configuration, and host integration.

# Sources

- runtime.go:21-144,146-191,214-341,343-383
- config.go:175-305,307-414,433-853
- api/wasm.go:133-217,350-412,420-537
- internal/wasm/store.go:26-516,662-679
- internal/wasm/memory.go:40-286
- internal/engine/interpreter/interpreter.go:550-680
- cache.go

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RATIONALE.md](RATIONALE.md)
- [api/features.go](api/features.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [context_done_example_test.go](context_done_example_test.go)
- [experimental/features.go](experimental/features.go)
- [experimental/features_example_test.go](experimental/features_example_test.go)
- [experimental/testdata/memory.wasm](experimental/testdata/memory.wasm)
- [experimental/testdata/pthread.c](experimental/testdata/pthread.c)
- [experimental/testdata/pthread.wasm](experimental/testdata/pthread.wasm)
- [fsconfig.go](fsconfig.go)
- [fsconfig_test.go](fsconfig_test.go)
- [internal/integration_test/engine/tailcall_test.go](internal/integration_test/engine/tailcall_test.go)
- [internal/integration_test/fuzz/wazerolib/extern.go](internal/integration_test/fuzz/wazerolib/extern.go)
- [internal/integration_test/spectest/extended-const/spec_test.go](internal/integration_test/spectest/extended-const/spec_test.go)
- [internal/integration_test/spectest/extended-const/testdata/data.0.wasm](internal/integration_test/spectest/extended-const/testdata/data.0.wasm)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [sys/clock.go](sys/clock.go)
- [sys/error.go](sys/error.go)
- [sys/error_test.go](sys/error_test.go)

</details>





This page documents wazero's configuration system, which controls runtime behavior and module instantiation through `RuntimeConfig` and `ModuleConfig`. Configuration types are immutable interfaces that use method chaining for customization.

For information about defining host functions, see [Host Functions](#2.4). For CLI configuration, see [CLI Usage](#2.1).

## Overview

wazero provides two primary configuration scopes:

- **RuntimeConfig**: Controls the `Runtime` scope, including WebAssembly feature support, execution engine selection, memory limits, and compilation caching
- **ModuleConfig**: Controls individual module instantiation, including module naming, I/O redirection, filesystem access, environment variables, and system interfaces

Both configuration types are immutable interfaces where each `WithXXX` method returns a new configuration instance with the specified change applied.

```mermaid
graph TB
    subgraph "Configuration Types"
        RC["RuntimeConfig<br/>(interface)"]
        MC["ModuleConfig<br/>(interface)"]
        FSC["FSConfig<br/>(interface)"]
        CC["CompilationCache<br/>(interface)"]
    end
    
    subgraph "Constructors"
        NRC["NewRuntimeConfig()"]
        NRCC["NewRuntimeConfigCompiler()"]
        NRCI["NewRuntimeConfigInterpreter()"]
        NMC["NewModuleConfig()"]
        NFSC["NewFSConfig()"]
        NCC["NewCompilationCache()"]
    end
    
    subgraph "Core Components"
        Runtime["Runtime"]
        Module["api.Module"]
    end
    
    NRC --> RC
    NRCC --> RC
    NRCI --> RC
    NMC --> MC
    NFSC --> FSC
    NCC --> CC
    
    RC --> Runtime
    MC --> Module
    FSC --> MC
    CC --> RC
    
    Runtime --> Module
```

Sources: [config.go:24-171](), [config.go:433-661]()

## RuntimeConfig

`RuntimeConfig` controls compilation and runtime-wide settings. Create instances via `NewRuntimeConfig()`, `NewRuntimeConfigCompiler()`, or `NewRuntimeConfigInterpreter()`.

### Core Features

Control which WebAssembly specification features are enabled via `WithCoreFeatures(api.CoreFeatures)`. The default is `api.CoreFeaturesV2`, which includes features beyond WebAssembly 1.0 that many compilers require (e.g., bulk memory operations needed by TinyGo v0.24+).

```go
// Restrict to WebAssembly 1.0 features only
config := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV1)

// Disable specific features
features := api.CoreFeaturesV2.SetEnabled(api.CoreFeatureMutableGlobal, false)
config := wazero.NewRuntimeConfig().WithCoreFeatures(features)
```

Sources: [config.go:39-53]()

### Execution Engine Selection

The execution engine is selected automatically or explicitly:

| Constructor | Engine Selection | Platform Support |
|-------------|------------------|------------------|
| `NewRuntimeConfig()` | Auto-selects compiler on supported platforms, interpreter otherwise | All platforms |
| `NewRuntimeConfigCompiler()` | Forces compiler (panics if unsupported) | amd64, arm64 only |
| `NewRuntimeConfigInterpreter()` | Forces interpreter | All platforms |

```mermaid
graph LR
    Config["RuntimeConfig"]
    Auto["engineKind=Auto"]
    Compiler["engineKind=Compiler"]
    Interpreter["engineKind=Interpreter"]
    
    PlatformCheck{"platform.CompilerSupports()"}
    WazevoEngine["wazevo.NewEngine"]
    InterpEngine["interpreter.NewEngine"]
    
    Config --> Auto
    Config --> Compiler
    Config --> Interpreter
    
    Auto --> PlatformCheck
    PlatformCheck -->|"true"| WazevoEngine
    PlatformCheck -->|"false"| InterpEngine
    
    Compiler --> WazevoEngine
    Interpreter --> InterpEngine
```

The engine is instantiated in `NewRuntimeWithConfig` at [runtime.go:152-179]().

Sources: [config.go:173-246](), [runtime.go:152-179]()

### Memory Configuration

Control WebAssembly linear memory behavior:

**Memory Limit Pages**: Override maximum pages allowed per memory instance (default: 65536 pages = 4GB).

```go
// Limit memory to 128KB (2 pages of 64KB each)
config := wazero.NewRuntimeConfig().WithMemoryLimitPages(2)
```

**Memory Capacity From Max**: Pre-allocate maximum memory instead of growing incrementally.

```go
// Allocate max memory upfront to avoid memory.grow reallocations
config := wazero.NewRuntimeConfig().WithMemoryCapacityFromMax(true)
```

When `memoryCapacityFromMax` is false (default), memory starts at minimum size and reallocates on growth. When true, memory is allocated to its maximum size immediately, preventing reallocation but using more address space upfront.

Sources: [config.go:55-78](), [config.go:268-291]()

### Debug Information

Toggle DWARF-based stack traces via `WithDebugInfoEnabled(bool)` (default: `true`).

When enabled, stack traces include source file locations:
```
wasm stack trace:
  .runtime._panic(i32)
    0x16e2: /opt/homebrew/Cellar/tinygo/0.26.0/src/runtime/runtime_tinygowasm.go:73:6
  .myFunc()
    0x190b: /Users/user/project/main.go:19:7
```

When disabled, stack traces only show function names:
```
wasm stack trace:
  .runtime._panic(i32)
  .myFunc()
```

Note: DWARF information must be present in the original Wasm binary (often stripped by optimization flags).

Sources: [config.go:80-113](), [config.go:293-298]()

### Compilation Cache

Share compiled modules across multiple `Runtime` instances via `WithCompilationCache(CompilationCache)`.

```go
// Shared cache across multiple runtimes
cache := wazero.NewCompilationCache()
defer cache.Close(ctx)

config := wazero.NewRuntimeConfig().WithCompilationCache(cache)

runtime1 := wazero.NewRuntimeWithConfig(ctx, config)
runtime2 := wazero.NewRuntimeWithConfig(ctx, config)
```

The cache is keyed on wazero version and module bytes. Without a cache, compiled code is runtime-scoped and not shared. Cache implementation uses reference counting to share engine instances at [runtime.go:172-179]().

Sources: [config.go:115-137](), [runtime.go:172-179]()

### Custom Sections

Enable parsing of custom sections via `WithCustomSections(bool)` (default: `false`).

When enabled, retrieve custom sections from `CompiledModule`:
```go
config := wazero.NewRuntimeConfig().WithCustomSections(true)
r := wazero.NewRuntimeWithConfig(ctx, config)
compiled, _ := r.CompileModule(ctx, wasm)
sections := compiled.CustomSections()
```

Sources: [config.go:139-147](), [config.go:300-305](), [config.go:407-414]()

### Context Termination

Enable automatic termination of function execution via `WithCloseOnContextDone(bool)` (default: `false`).

When enabled, function execution terminates if:
1. The `context.Context` passed to `Call()` is canceled
2. The context deadline is exceeded
3. `Module.Close()` or `Module.CloseWithExitCode()` is called during execution

This requires periodic checks during execution, adding slight overhead but enabling safe execution of untrusted code with timeouts.

Sources: [config.go:149-170](), [config.go:261-266]()

### Configuration Structure

```mermaid
graph TB
    subgraph "runtimeConfig struct"
        enabledFeatures["enabledFeatures: api.CoreFeatures"]
        memoryLimitPages["memoryLimitPages: uint32"]
        memoryCapacityFromMax["memoryCapacityFromMax: bool"]
        engineKind["engineKind: engineKind"]
        dwarfDisabled["dwarfDisabled: bool"]
        cache["cache: CompilationCache"]
        storeCustomSections["storeCustomSections: bool"]
        ensureTermination["ensureTermination: bool"]
    end
    
    subgraph "Methods Create New Instance"
        Clone["clone() *runtimeConfig"]
        WithCoreFeatures["WithCoreFeatures() RuntimeConfig"]
        WithMemoryLimit["WithMemoryLimitPages() RuntimeConfig"]
        WithCache["WithCompilationCache() RuntimeConfig"]
    end
    
    Clone --> WithCoreFeatures
    Clone --> WithMemoryLimit
    Clone --> WithCache
```

The `clone()` method at [config.go:248-252]() creates a deep copy before applying changes, ensuring immutability.

Sources: [config.go:183-210](), [config.go:248-305]()

## ModuleConfig

`ModuleConfig` controls module instantiation, including I/O, environment, filesystem access, and system time functions. Create via `NewModuleConfig()`.

### Module Naming

Set the module name via `WithName(string)`. The name determines how other modules import it.

```go
// Named module can be imported
config := wazero.NewModuleConfig().WithName("env")

// Anonymous instantiation (empty string)
for i := 0; i < N; i++ {
    instance, _ := r.InstantiateModule(ctx, compiled, 
        wazero.NewModuleConfig().WithName(""))
}
```

If not set, the name defaults to the `NameSection.ModuleName` from the Wasm binary at [runtime.go:331-334]().

Sources: [config.go:496-511](), [config.go:753-759]()

### Start Functions

Configure which functions to call after instantiation via `WithStartFunctions(...string)`. Default is `["_start"]`.

```go
// Clear default start function
config := wazero.NewModuleConfig().WithStartFunctions()

// Multiple start functions (called in order)
config := wazero.NewModuleConfig().
    WithStartFunctions("_start", "_initialize")
```

The WASI `_start` function is included by default to support TinyGo and other compilers that require initialization before exports are usable. Functions that don't exist are silently skipped. Start functions are invoked at [runtime.go:356-374]().

Sources: [config.go:513-529](), [config.go:761-766](), [runtime.go:356-374]()

### Standard I/O

Redirect stdin, stdout, and stderr:

| Method | File Descriptor | Default | Notes |
|--------|----------------|---------|-------|
| `WithStdin(io.Reader)` | 0 | Returns `io.EOF` | Used by WASI `fd_read` |
| `WithStdout(io.Writer)` | 1 | `io.Discard` | Used by WASI `fd_write` |
| `WithStderr(io.Writer)` | 2 | `io.Discard` | Used by WASI `fd_write` |

```go
var buf bytes.Buffer
config := wazero.NewModuleConfig().
    WithStdin(strings.NewReader("input data")).
    WithStdout(&buf).
    WithStderr(os.Stderr)
```

Defaults do not use `os.Stdin`, `os.Stdout`, or `os.Stderr` to maintain sandboxing. The caller is responsible for closing any readers/writers they provide.

Sources: [config.go:531-568](), [config.go:768-787]()

### Command-Line Arguments

Set command-line arguments visible via WASI `args_get`:

```go
config := wazero.NewModuleConfig().WithArgs("program", "arg1", "arg2")
```

Arguments are stored as `[][]byte` internally at [config.go:677]() and passed to `sys.NewContext` at [config.go:885-898](). Unlike `os.Args`, no defaults are set to preserve sandboxing.

Sources: [config.go:455-468](), [config.go:706-722]()

### Environment Variables

Set environment variables visible via WASI `environ_get`:

```go
config := wazero.NewModuleConfig().
    WithEnv("HOME", "/home/user").
    WithEnv("PATH", "/usr/bin")
```

Validation follows `os.Setenv` rules on Linux: keys cannot be empty or contain `=` or NULL characters. Environment variables are stored in pair-indexed format `[key1, value1, key2, value2, ...]` at [config.go:678-681]() with a lookup map for updates at [config.go:681](). They are converted to `key=value` format at [config.go:847-870]() before passing to `sys.NewContext`.

Sources: [config.go:470-484](), [config.go:724-735](), [config.go:847-870]()

### Filesystem Access

Control filesystem access via `WithFS(fs.FS)` or `WithFSConfig(FSConfig)`:

```go
// Simple: mount single filesystem at root
config := wazero.NewModuleConfig().WithFS(os.DirFS("/tmp"))

// Advanced: multiple mounts
fsConfig := wazero.NewFSConfig().
    WithFSMount(os.DirFS("/tmp"), "/tmp").
    WithFSMount(embedFS, "/app/data").
    WithReadOnlyDirMount("/etc", "/etc")

config := wazero.NewModuleConfig().WithFSConfig(fsConfig)
```

Without filesystem configuration, all file operations return `ENOSYS`. The filesystem configuration is processed at [config.go:872-876]() and passed to `sys.NewContext` at [config.go:895-897]().

Sources: [config.go:486-494](), [config.go:737-751]()

### System Time Functions

Configure monotonic and wall time sources:

**Nanotime** (monotonic clock):
```go
// Custom implementation
config := wazero.NewModuleConfig().
    WithNanotime(func(ctx context.Context) int64 {
        return customMonotonicTime()
    }, sys.ClockResolution(time.Microsecond.Nanoseconds()))

// Use system time
config := wazero.NewModuleConfig().WithSysNanotime()
```

**Walltime** (real-time clock):
```go
// Custom implementation
config := wazero.NewModuleConfig().
    WithWalltime(func(ctx context.Context) (sec int64, nsec int32) {
        return customWalltime()
    }, sys.ClockResolution(time.Microsecond.Nanoseconds()))

// Use system time  
config := wazero.NewModuleConfig().WithSysWalltime()
```

Defaults return fake time that increases by 1ms per call. Real time is not used by default to preserve sandboxing and test determinism. System time implementations use `platform.Walltime` at [config.go:803]() and `platform.Nanotime` at [config.go:816]().

Sources: [config.go:570-616](), [config.go:789-817]()

### Sleep and Yield

Configure sleep and cooperative yield:

```go
// Sleep implementation (used by WASI poll_oneoff)
config := wazero.NewModuleConfig().
    WithNanosleep(func(ctx context.Context, ns int64) {
        time.Sleep(time.Duration(ns))
    })

// Or use system sleep
config := wazero.NewModuleConfig().WithSysNanosleep()

// Cooperative yield (used by WASI sched_yield)
config := wazero.NewModuleConfig().
    WithOsyield(func(ctx context.Context) {
        runtime.Gosched()
    })
```

Defaults do nothing to avoid impacting the host. If you set `WithNanotime`, you should typically also set `WithNanosleep` as some compilers implement sleep by polling nanotime.

Sources: [config.go:618-649](), [config.go:819-836]()

### Random Source

Configure random byte source via `WithRandSource(io.Reader)`:

```go
import "crypto/rand"

config := wazero.NewModuleConfig().WithRandSource(rand.Reader)
```

The default is a deterministic source (not `crypto/rand`). Used by WASI `random_get` and other randomness functions. The caller is responsible for closing the reader.

Sources: [config.go:651-660](), [config.go:838-843]()

## ModuleConfig Conversion to System Context

```mermaid
graph TB
    ModuleConfig["moduleConfig"]
    ToSysContext["toSysContext()"]
    SysContext["*internalsys.Context"]
    
    subgraph "Processing Steps"
        EnvProcess["Process environ<br/>pair-indexed to key=value"]
        FSProcess["Extract preopens<br/>from fsConfig"]
        SockProcess["Build TCP listeners<br/>from sockConfig"]
        Validation["Validate environ keys<br/>(no empty, no '=')"]
    end
    
    subgraph "sys.Context Contents"
        Args["args: [][]byte"]
        Environ["environ: [][]byte"]
        Stdin["stdin: io.Reader"]
        Stdout["stdout: io.Writer"]
        Stderr["stderr: io.Writer"]
        RandSource["randSource: io.Reader"]
        Walltime["walltime + resolution"]
        Nanotime["nanotime + resolution"]
        Nanosleep["nanosleep: sys.Nanosleep"]
        Osyield["osyield: sys.Osyield"]
        FS["fs: []experimentalsys.FS"]
        GuestPaths["guestPaths: []string"]
        Listeners["listeners: []*net.TCPListener"]
    end
    
    ModuleConfig --> ToSysContext
    ToSysContext --> EnvProcess
    ToSysContext --> FSProcess
    ToSysContext --> SockProcess
    ToSysContext --> Validation
    
    EnvProcess --> Environ
    FSProcess --> FS
    FSProcess --> GuestPaths
    SockProcess --> Listeners
    
    ToSysContext --> SysContext
    
    SysContext --> Args
    SysContext --> Environ
    SysContext --> Stdin
    SysContext --> Stdout
    SysContext --> Stderr
    SysContext --> RandSource
    SysContext --> Walltime
    SysContext --> Nanotime
    SysContext --> Nanosleep
    SysContext --> Osyield
    SysContext --> FS
    SysContext --> GuestPaths
    SysContext --> Listeners
```

The conversion happens at [config.go:845-899]() when `InstantiateModule` calls `config.toSysContext()` at [runtime.go:327]().

Sources: [config.go:845-899](), [runtime.go:327-329]()

## Configuration Lifecycle

```mermaid
graph TB
    subgraph "1. Configuration Creation"
        NewRC["NewRuntimeConfig()"]
        NewMC["NewModuleConfig()"]
    end
    
    subgraph "2. Configuration Customization"
        WithFeatures["config.WithCoreFeatures(...)"]
        WithMemory["config.WithMemoryLimitPages(...)"]
        WithName["config.WithName(...)"]
        WithStdout["config.WithStdout(...)"]
        Clone["Internal: clone() creates new instance"]
    end
    
    subgraph "3. Runtime/Module Creation"
        NewRuntimeWithConfig["NewRuntimeWithConfig(ctx, runtimeConfig)"]
        CompileModule["runtime.CompileModule(ctx, wasm)"]
        InstantiateModule["runtime.InstantiateModule(ctx, compiled, moduleConfig)"]
    end
    
    subgraph "4. Internal Usage"
        EngineSelection["Select engine based on<br/>engineKind and platform"]
        MemoryInstance["Create MemoryInstance with<br/>memoryLimitPages, memoryCapacityFromMax"]
        SysContext["Convert moduleConfig to<br/>*internalsys.Context"]
        StoreInstantiate["store.Instantiate(ctx, module,<br/>name, sysContext, typeIDs)"]
    end
    
    NewRC --> WithFeatures
    NewRC --> WithMemory
    WithFeatures --> Clone
    WithMemory --> Clone
    Clone --> NewRuntimeWithConfig
    
    NewMC --> WithName
    NewMC --> WithStdout
    WithName --> Clone
    WithStdout --> Clone
    Clone --> InstantiateModule
    
    NewRuntimeWithConfig --> EngineSelection
    NewRuntimeWithConfig --> MemoryInstance
    
    CompileModule --> InstantiateModule
    InstantiateModule --> SysContext
    InstantiateModule --> StoreInstantiate
```

Sources: [runtime.go:147-191](), [runtime.go:307-376](), [config.go:845-899]()

## Configuration Immutability

All configuration types are immutable. Each `WithXXX` method returns a new instance:

```go
base := wazero.NewRuntimeConfig()

// These create NEW instances, base is unchanged
config1 := base.WithCoreFeatures(api.CoreFeaturesV1)
config2 := base.WithMemoryLimitPages(10)

// Can chain methods (each returns new instance)
config3 := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV1).
    WithMemoryLimitPages(10).
    WithDebugInfoEnabled(false)
```

Immutability is implemented by the `clone()` methods:
- `runtimeConfig.clone()` at [config.go:248-252]()
- `moduleConfig.clone()` at [config.go:696-704]()

This design allows safe reuse of base configurations across goroutines and prevents accidental mutation. Methods do not return errors to enable chaining; validation is deferred until `CompileModule` or `InstantiateModule`.

Sources: [config.go:248-252](), [config.go:696-704](), [RATIONALE.md:280-302]()

## Key Data Structures

```mermaid
classDiagram
    class RuntimeConfig {
        <<interface>>
        +WithCoreFeatures(api.CoreFeatures) RuntimeConfig
        +WithMemoryLimitPages(uint32) RuntimeConfig
        +WithMemoryCapacityFromMax(bool) RuntimeConfig
        +WithDebugInfoEnabled(bool) RuntimeConfig
        +WithCompilationCache(CompilationCache) RuntimeConfig
        +WithCustomSections(bool) RuntimeConfig
        +WithCloseOnContextDone(bool) RuntimeConfig
    }
    
    class runtimeConfig {
        -enabledFeatures: api.CoreFeatures
        -memoryLimitPages: uint32
        -memoryCapacityFromMax: bool
        -engineKind: engineKind
        -dwarfDisabled: bool
        -cache: CompilationCache
        -storeCustomSections: bool
        -ensureTermination: bool
        +clone() *runtimeConfig
    }
    
    class ModuleConfig {
        <<interface>>
        +WithArgs(...string) ModuleConfig
        +WithEnv(key, value string) ModuleConfig
        +WithFS(fs.FS) ModuleConfig
        +WithFSConfig(FSConfig) ModuleConfig
        +WithName(string) ModuleConfig
        +WithStartFunctions(...string) ModuleConfig
        +WithStdin(io.Reader) ModuleConfig
        +WithStdout(io.Writer) ModuleConfig
        +WithStderr(io.Writer) ModuleConfig
        +WithWalltime(sys.Walltime, sys.ClockResolution) ModuleConfig
        +WithNanotime(sys.Nanotime, sys.ClockResolution) ModuleConfig
        +WithNanosleep(sys.Nanosleep) ModuleConfig
        +WithRandSource(io.Reader) ModuleConfig
    }
    
    class moduleConfig {
        -name: string
        -nameSet: bool
        -startFunctions: []string
        -stdin: io.Reader
        -stdout: io.Writer
        -stderr: io.Writer
        -randSource: io.Reader
        -walltime: sys.Walltime
        -nanotime: sys.Nanotime
        -nanosleep: sys.Nanosleep
        -args: [][]byte
        -environ: [][]byte
        -environKeys: map[string]int
        -fsConfig: FSConfig
        +clone() *moduleConfig
        +toSysContext() (*internalsys.Context, error)
    }
    
    RuntimeConfig <|.. runtimeConfig
    ModuleConfig <|.. moduleConfig
```

Sources: [config.go:24-171](), [config.go:183-210](), [config.go:433-661](), [config.go:663-686]()

---

# Page: Host Functions

# Host Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/wasm_test.go](api/wasm_test.go)
- [builder.go](builder.go)
- [builder_test.go](builder_test.go)
- [experimental/listener.go](experimental/listener.go)
- [experimental/listener_example_test.go](experimental/listener_example_test.go)
- [experimental/listener_test.go](experimental/listener_test.go)
- [experimental/logging/log_listener_test.go](experimental/logging/log_listener_test.go)
- [experimental/table/lookup.go](experimental/table/lookup.go)
- [experimental/table/lookup_test.go](experimental/table/lookup_test.go)
- [imports/emscripten/emscripten_test.go](imports/emscripten/emscripten_test.go)
- [imports/emscripten/testdata/invoke.wasm](imports/emscripten/testdata/invoke.wasm)
- [imports/emscripten/testdata/invoke.wat](imports/emscripten/testdata/invoke.wat)
- [internal/emscripten/emscripten.go](internal/emscripten/emscripten.go)
- [internal/engine/interpreter/compiler_test.go](internal/engine/interpreter/compiler_test.go)
- [internal/testing/nodiff/nodiff.go](internal/testing/nodiff/nodiff.go)
- [internal/testing/proxy/proxy.go](internal/testing/proxy/proxy.go)
- [internal/wasm/function_definition.go](internal/wasm/function_definition.go)
- [internal/wasm/function_definition_test.go](internal/wasm/function_definition_test.go)
- [internal/wasm/gofunc.go](internal/wasm/gofunc.go)
- [internal/wasm/gofunc_test.go](internal/wasm/gofunc_test.go)
- [internal/wasm/host_test.go](internal/wasm/host_test.go)

</details>



Host functions enable WebAssembly (Wasm) modules to call Go functions defined in the host environment. This document provides a detailed technical overview on how to expose Go functions to WebAssembly modules using wazero's `HostModuleBuilder` and its associated function builder patterns. It covers the internal representation, compilation, instantiation, execution, memory access, and debugging capabilities related to host functions.

**Related pages**: For module lifecycle and imports, see [Module Lifecycle](#3.3). For WASI host functions, see [WASI Overview](#5.1).

---

## Overview

Host functions in wazero are Go functions that a Wasm module imports and calls at runtime. These functions enable interaction between Wasm code and host environment features like I/O, system APIs, or native libraries.

Key aspects:

- Host functions are defined in Go using builder patterns within a `HostModuleBuilder`.
- They are exported under module names and are resolved by importing modules.
- They execute with access to the importing module’s resources such as memory.
- wazero provides three main patterns for defining host functions based on trade-offs of convenience, expressiveness, and performance:

  1. **WithFunc** - Reflective Go function mapping with automatic signature inference.
  2. **WithGoModuleFunction** - Explicit stack and module access with declared Wasm types.
  3. **WithGoFunction** - Raw stack manipulation for highest performance, requiring manual encoding/decoding.

**Sources**: [builder.go:10-40](), [internal/wasm/host.go:1-38]()

---

## Host Module Builder

The `HostModuleBuilder` interface allows defining one or more host functions, then compiling and instantiating them as a module that other Wasm modules can import.

```mermaid
graph TD
    Runtime["wazero.Runtime"]
    HMB["HostModuleBuilder"]
    HFB["HostFunctionBuilder"]
    HostMod["api.Module<br>(Host Module)"]
    GuestMod["api.Module<br>(Guest Module)"]
    
    Runtime -->|"NewHostModuleBuilder(name)"| HMB
    HMB -->|"NewFunctionBuilder()"| HFB
    HFB -->|"WithFunc(fn)"| HFB
    HFB -->|"Export(name)"| HMB
    HMB -->|"Instantiate(ctx)"| HostMod
    HostMod -->|"Imported by"| GuestMod
```

### Typical usage:

```go
r := wazero.NewRuntime(ctx)
_, err := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithFunc(func(ctx context.Context, x, y uint32) uint32 {
        return x + y
    }).
    Export("add").
    Instantiate(ctx)
```

- `NewHostModuleBuilder(name string)` creates a new host module builder.
- `NewFunctionBuilder()` creates a host function builder for defining one function.
- `WithFunc(...)`, `WithGoModuleFunction(...)`, or `WithGoFunction(...)` defines the host implementation.
- `Export(name string)` declares the export name and returns the containing module builder.
- Finally, `Instantiate(ctx)` compiles and instantiates the host module.

**Note:** Host modules support multiple functions. The order of `NewFunctionBuilder` calls is important because ABI conventions may rely on insertion ordering (e.g. Emscripten).

**Sources**: [builder.go:140-195](), [runtime.go:75-88]()

---

## Function Builder Patterns

`HostFunctionBuilder` defines the Go function to expose as Wasm host functions. There are three main builder methods:

| Method                  | Description                                      | Performance            | Complexity         |
|-------------------------|------------------------------------------------|------------------------|--------------------|
| `WithFunc(func)`        | Reflection-based Go function mapping            | Medium                 | Low                |
| `WithGoModuleFunction`  | Manual stack + module access (explicit types)  | Higher                 | Medium             |
| `WithGoFunction`        | Raw stack array, no module                      | Highest performance    | Highest complexity |

### 1. WithFunc - Reflection-Based

Simplest pattern: pass a Go function; wazero uses reflection to infer parameter/result types and wrap it:

```go
WithFunc(func(ctx context.Context, x, y uint32) uint32 {
    return x + y
})
```

Supported param/result types:
- `context.Context` (optional, must be first argument if present)
- `api.Module` (optional, usually second argument, for memory access)
- WebAssembly numeric types: `uint32`, `int32`, `uint64`, `int64`, `float32`, `float64`
- Other Go types lead to instantiation error

Wazero verifies function signature at runtime, and marshals calls via reflection.

**Sources**: [builder.go:80-115](), [internal/wasm/gofunc.go:30-244]()

---

### 2. WithGoModuleFunction - Manual Stack and Module

This pattern specifies the host function as an `api.GoModuleFunction`, which receives:

- `ctx context.Context`
- `mod api.Module` representing the importing Wasm module (giving memory, exports)
- `stack []uint64` holding encoded parameters and results

You declare explicit WASM parameter and result types upfront:

```go
WithGoModuleFunction(api.GoModuleFunc(func(ctx context.Context, m api.Module, stack []uint64) {
    mem := m.Memory()
    offset := api.DecodeU32(stack[0])
    x, _ := mem.ReadUint32Le(ctx, offset)
    stack[0] = api.EncodeU32(x)
}), []api.ValueType{api.ValueTypeI32}, []api.ValueType{api.ValueTypeI32})
```

- Allows zero-copy access to Wasm memory via `mod.Memory()`.
- Requires manual value encoding/decoding using `api.Encode*` / `api.Decode*` functions.
- Enables more efficient execution by avoiding reflection overhead at call time.

**Sources**: [builder.go:58-78]()

---

### 3. WithGoFunction - Raw Stack Function (Fastest)

The most performant approach provides a `api.GoFunc` which receives only:

- `ctx context.Context`
- `stack []uint64` which contains parameters and result slots

Parameters and results are encoded as `uint64`, with explicit knowledge of WebAssembly types.

Example addition function:

```go
WithGoFunction(api.GoFunc(func(ctx context.Context, stack []uint64) {
    x, y := api.DecodeI32(stack[0]), api.DecodeI32(stack[1])
    stack[0] = api.EncodeI32(x + y)
}), []api.ValueType{api.ValueTypeI32, api.ValueTypeI32}, []api.ValueType{api.ValueTypeI32})
```

This requires fully manual encoding/decoding but avoids reflection and module indirections, offering minimal overhead.

**Sources**: [builder.go:40-56]()

---

## Host Function Representation

Internally, a host function is represented by the `wasm.HostFunc` struct storing all metadata:

```mermaid
graph LR
    HostFunc["wasm.HostFunc"]
    ExportName["ExportName: string"]
    Name["Name: string"]
    ParamTypes["ParamTypes: []wasm.ValueType"]
    ParamNames["ParamNames: []string"]
    ResultTypes["ResultTypes: []wasm.ValueType"]
    ResultNames["ResultNames: []string"]
    Code["Code: wasm.Code"]
    
    HostFunc --> ExportName
    HostFunc --> Name
    HostFunc --> ParamTypes
    HostFunc --> ParamNames
    HostFunc --> ResultTypes
    HostFunc --> ResultNames
    HostFunc --> Code
    
    Code -->|may hold| GoModuleFunc["api.GoModuleFunction"]
    Code -->|may hold| GoFunc["api.GoFunction"]
    Code -->|may hold| RawFunc["func() signature"]
```

Fields explained:

- `ExportName`: The name used in the module’s export section (e.g. "random_get").
- `Name`: Optional internal function name for debugging.
- `ParamTypes`, `ResultTypes`: WebAssembly value types defining the function signature.
- `ParamNames`, `ResultNames`: Optional parameter and result names for introspection and debugging.
- `Code.GoFunc`: The actual Go function implementing this host function.

**Sources**: [internal/wasm/host.go:15-38]()

---

## Host Module Creation

Host modules are constructed from a set of host functions via `NewHostModule` function internally. This assembles the binary `wasm.Module` data structure representing the module.

```mermaid
graph TD
    Input["nameToHostFunc map[string]*HostFunc"]
    NewHostModule["NewHostModule()"]
    CreateModule["Create wasm.Module"]
    AddFuncs["Add functions from map"]
    ParseGoFuncs["parseGoReflectFunc() for raw funcs"]
    AddTypes["Add and deduplicate FunctionTypes"]
    BuildSections["Build sections: Type, Function, Code, Export, Name"]
    ReturnModule["Return wasm.Module"]
    
    Input --> NewHostModule
    NewHostModule --> CreateModule
    CreateModule --> AddFuncs
    AddFuncs --> ParseGoFuncs
    ParseGoFuncs --> AddTypes
    AddTypes --> BuildSections
    BuildSections --> ReturnModule
```

Process details:

1. Create new `wasm.Module` with a NameSection for the host module's name.
2. For each `HostFunc`:
   - Parse the Go function if raw Go function is provided (reflection).
   - Deduplicate function types for reuse.
   - Aggregate metadata into the module’s sections.
3. Build the standard WebAssembly sections (`TypeSection`, `FunctionSection`, `CodeSection`, `ExportSection`, `NameSection`).
4. Assign a unique module ID for engine caching.
5. The `IsHostModule` flag is set for special handling distinguishing from Wasm binary modules.

**Sources**: [internal/wasm/host.go:48-160]()

---

## Import Resolution and Instantiation

When instantiating WebAssembly modules with imports from host modules, the runtime resolves host functions via these steps:

```mermaid
sequenceDiagram
    participant Guest as GuestModule
    participant Store as wasm.Store
    participant Host as HostModuleInstance
    participant Engine as ModuleEngine
    
    Guest->>Store: Instantiate (with host module imports)
    Store->>Store: resolveImports()
    Store->>Host: getExport(functionName, ExternTypeFunc)
    Host-->>Store: HostFunc Export (index, type)
    Store->>Host: validate function signature
    Host-->>Store: success
    Store->>Engine: ResolveImportedFunction()
    Engine-->>Store: link host function
    Store-->>Guest: Module instantiated with imports
```

- The `Store` looks up the imported module by name.
- It retrieves the host function export based on its name and type (`ExternTypeFunc`).
- The signature (`FunctionType`) is verified for compatibility.
- The module engine links the imported function to the internal function index.
- Finally, the guest module is instantiated with the resolved imports.

**Sources**: [internal/wasm/store.go:414-516](), [internal/wasm/engine.go:46-50]()

---

## Host Function Execution

Host function invocation depends on the execution engine used (interpreter or compiler).

```mermaid
graph TD
    Call["Function call from Wasm"]
    EngineCheck{Engine type?}
    
    subgraph Interpreter Mode
        CE_callFunction["callEngine.callFunction()"]
        IsHostFunc{"Is host function?"}
        CallGoFunc["callGoFunc(ctx, m, fn, stack)"]
        CallNative["callNativeFunc()"]
        ListenerCheck{"Has FunctionListener?"}
        CallWithListener["callNativeFuncWithListener()"]
    end
    
    subgraph Compiler Mode
        NativeCall["Native trampoline generated by compiler"]
        CallCGo["Calls Go function via CGo boundary"]
    end
    
    Call --> EngineCheck
    EngineCheck -->|Interpreter| CE_callFunction
    EngineCheck -->|Compiler| NativeCall
    
    CE_callFunction --> IsHostFunc
    IsHostFunc -->|Yes| CallGoFunc
    IsHostFunc -->|No| ListenerCheck
    ListenerCheck -->|Yes| CallWithListener
    ListenerCheck -->|No| CallNative
    
    NativeCall --> CallCGo
```

### Interpreter Execution

Interpreter decides if a function is a host function (`GoFunc` non-nil). If yes, calls `callGoFunc`, passing the stack and module instance.

`callGoFunc` invokes:

- `api.GoModuleFunction.Call(ctx, mod, stack)` if applicable
- Or `api.GoFunction.Call(ctx, stack)` otherwise

Results written back to the stack. Function listeners are triggered before/after.

```go
func (ce *callEngine) callFunction(ctx context.Context, m *wasm.ModuleInstance, f *function) {
    if f.parent.hostFn != nil {
        ce.callGoFuncWithStack(ctx, m, f)
    } else if lsn := f.parent.listener; lsn != nil {
        ce.callNativeFuncWithListener(ctx, m, f, lsn)
    } else {
        ce.callNativeFunc(ctx, m, f)
    }
}

func (ce *callEngine) callGoFunc(ctx context.Context, m *wasm.ModuleInstance, f *function, stack []uint64) {
    fn := f.parent.hostFn
    switch fn := fn.(type) {
    case api.GoModuleFunction:
        fn.Call(ctx, m, stack)
    case api.GoFunction:
        fn.Call(ctx, stack)
    }
}
```

**Stack semantics**:
- Parameters are on the stack slice input, already decoded.
- The host function reads parameters, writes results in place.
- Context propagation supports cancellation and deadlines.

**Sources**: [internal/engine/interpreter/interpreter.go:681-717]()

---

### Compiler Execution

When compiled with Wazevo, host functions are called via native trampolines which cross the Go/CGo boundary into Go code implementing the host function. Overhead is minimized by the ABI and native code generation, but specifics are handled in the compiler backend.

**Sources**: Indirectly referenced from internal/engine/wazevo (not in provided files) and general architecture.

---

## Memory Access from Host Functions

Host functions commonly manipulate or read data from the importing Wasm module’s linear memory using `api.Module.Memory()` interface.

Example:

```go
func readString(ctx context.Context, mod api.Module, offset, length uint32) string {
    mem := mod.Memory()
    bytes, ok := mem.Read(offset, length)
    if !ok {
        panic("memory out of bounds")
    }
    return string(bytes)
}
```

Memory methods include:

| Method                  | Purpose                         | Returns        |
|-------------------------|--------------------------------|----------------|
| `Memory()`              | Get `api.Memory` instance       | `api.Memory` or nil |
| `ReadByte(offset)`      | Read one byte                   | `(byte, bool)`  |
| `ReadUint32Le(offset)`  | Read uint32 in little-endian    | `(uint32, bool)`|
| `ReadUint64Le(offset)`  | Read uint64 in little-endian    | `(uint64, bool)`|
| `Read(offset, length)`  | Read a byte slice               | `([]byte, bool)`|
| `Write(offset, data)`   | Write bytes                    | `bool`         |

All memory operations are sandboxed and return `false` on out-of-bounds or failure rather than panicking.

**Sources**: [api/wasm.go:407-465]()

---

## Function Listeners

Experimental support enables defining function listeners intercepting host and guest function calls for debugging and diagnostics.

The `experimental.FunctionListener` interface defines:

```go
type FunctionListener interface {
    // Before is invoked before function execution.
    Before(ctx context.Context, mod api.Module, def api.FunctionDefinition, params []uint64, stackIterator experimental.StackIterator)
    
    // After is invoked after successful completion.
    After(ctx context.Context, mod api.Module, def api.FunctionDefinition, results []uint64)
    
    // Abort is called when a function traps or panics.
    Abort(ctx context.Context, mod api.Module, def api.FunctionDefinition, err error)
}
```

Listeners receive the full call stack as an iterator, enabling stack traces.

Listener invocation lifecycle during interpreter execution [internal/engine/interpreter/interpreter.go]:

- Before calling the function, call `Before`.
- After successful return, call `After`.
- On panic/trap, call `Abort`.

This allows usage for profiling, debugging, or logging.

**Sources**: [internal/engine/interpreter/interpreter.go:630-678](), [experimental/listener.go:10-97]()

---

## Encoding and Decoding Parameters

For `WithGoModuleFunction` and `WithGoFunction`, callers need to encode and decode values manually between Go types and WASM types encoded as `uint64` on the stack.

| Go Representation           | Encode                           | Decode                           |
|----------------------------|---------------------------------|---------------------------------|
| `int32` / `uint32`         | `api.EncodeI32/i.EncodeU32`      | `api.DecodeI32/DecodeU32`        |
| `int64` / `uint64`         | Direct cast to/from `uint64`     | Direct cast                     |
| `float32`                  | `api.EncodeF32` (float32 bits)   | `api.DecodeF32`                 |
| `float64`                  | `api.EncodeF64` (float64 bits)   | `api.DecodeF64`                 |
| `uint64` for externref/ref | Plain `uint64`                   | Plain `uint64`                  |

Example:

```go
WithGoFunction(api.GoFunc(func(ctx context.Context, stack []uint64) {
    x := api.DecodeF32(stack[0])
    y := api.DecodeF32(stack[1])
    stack[0] = api.EncodeF32(x * y)
}), []api.ValueType{api.ValueTypeF32, api.ValueTypeF32}, []api.ValueType{api.ValueTypeF32})
```

**Sources**: [api/wasm.go:536-601](), [builder.go:40-80]()

---

## Performance Considerations

Host function overhead varies by definition strategy:

```mermaid
graph LR
    A[WithGoFunction<br/>(Raw Stack Functions)] -->|Fastest| B[WithGoModuleFunction<br/>(Module Awareness)]
    B -->|Faster than| C[WithFunc<br/>(Reflection-Based)]

    subgraph OverheadFactors
        Reflection["Reflection overhead at execution"]
        ModuleAccess["Module context access overhead"]
        ManualEncoding["Manual encode/decode of parameters"]
    end

    C -.-> Reflection
    B -.-> ModuleAccess
    A -.-> ManualEncoding
```

Benchmarks indicate:

- `WithGoFunction`: fastest, minimal calls, no reflection
- `WithGoModuleFunction`: slightly slower due to module argument and safety checks
- `WithFunc`: slowest due to reflection on every call

Guidelines:

- Use `WithFunc` for rapid development and prototyping.
- Use `WithGoModuleFunction` when host function needs module resources.
- Use `WithGoFunction` for hot path, performance sensitive code.
- Batch expensive host calls to reduce overhead.

**Sources**: [internal/integration_test/bench/hostfunc_bench_test.go]()

---

## Error Handling

Host functions can signal errors by panicking, which wazero transforms into Wasm traps.

Example:

```go
.WithFunc(func(ctx context.Context, m api.Module, offset uint32) {
    mem := m.Memory()
    if mem == nil {
        panic("module has no memory")
    }

    _, ok := mem.ReadByte(offset)
    if !ok {
        panic(fmt.Sprintf("memory out of bounds: %d", offset))
    }
})
```

Error propagation:

- `callEngine` catches panics from host functions.
- Panics are converted to traps with accurate trap origin information.
- Stack traces include assembly of Go and Wasm frames.
- Host functions can call `Module.Close()` to terminate as needed.

**Sources**: [internal/engine/interpreter/interpreter.go:630-678]()

---

## Summary

Host functions in wazero enable Go-hosted native functionalities to be imported and executed by Wasm modules. They provide flexible builder patterns with trade-offs between ease-of-use and performance, and integrate tightly with module memory for sandboxed access.

| Aspect               | Details                                                |
|----------------------|--------------------------------------------------------|
| Definition           | Via `HostModuleBuilder` and `HostFunctionBuilder`     |
| Export               | Named exports from the host module                      |
| Import Resolution    | Resolved at instantiation by module name and function   |
| Execution            | Via interpreter (reflection or direct calls) or compiler|
| Memory Access        | Sandboxed access via `api.Module.Memory()`              |
| Performance          | Hierarchy: `WithGoFunction` > `WithGoModuleFunction` > `WithFunc` (reflection) |
| Error Handling       | Host panics become Wasm traps, with stack traces       |
| Debugging Support    | FunctionListeners observe invocation lifecycle          |

Host functions form the primary mechanism for implementing system APIs, runtime environment behaviors (like WASI), and bridging native capabilities in wazero.

---

**Sources**:  
- builder.go:1-195  
- internal/wasm/host.go:1-180  
- internal/wasm/store.go:414-516  
- internal/engine/interpreter/interpreter.go:630-717  
- experimental/listener.go:10-97  
- api/wasm.go:407-465,536-601  
- internal/wasm/gofunc.go:30-244  
- internal/integration_test/bench/hostfunc_bench_test.go:1-150

---

# Page: Core Runtime

# Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/wasm.go](api/wasm.go)
- [experimental/checkpoint.go](experimental/checkpoint.go)
- [experimental/close.go](experimental/close.go)
- [experimental/close_test.go](experimental/close_test.go)
- [experimental/memory.go](experimental/memory.go)
- [experimental/wazerotest/wazerotest.go](experimental/wazerotest/wazerotest.go)
- [internal/engine/interpreter/interpreter.go](internal/engine/interpreter/interpreter.go)
- [internal/engine/interpreter/interpreter_test.go](internal/engine/interpreter/interpreter_test.go)
- [internal/integration_test/bench/hostfunc_bench_test.go](internal/integration_test/bench/hostfunc_bench_test.go)
- [internal/integration_test/fuzzcases/fuzzcases_test.go](internal/integration_test/fuzzcases/fuzzcases_test.go)
- [internal/wasm/engine.go](internal/wasm/engine.go)
- [internal/wasm/host.go](internal/wasm/host.go)
- [internal/wasm/memory.go](internal/wasm/memory.go)
- [internal/wasm/memory_test.go](internal/wasm/memory_test.go)
- [internal/wasm/module.go](internal/wasm/module.go)
- [internal/wasm/module_instance.go](internal/wasm/module_instance.go)
- [internal/wasm/module_instance_test.go](internal/wasm/module_instance_test.go)
- [internal/wasm/module_test.go](internal/wasm/module_test.go)
- [internal/wasm/store.go](internal/wasm/store.go)
- [internal/wasm/store_test.go](internal/wasm/store_test.go)

</details>



## Purpose and Scope

This page provides a deep dive into wazero's core runtime architecture, focusing on the fundamental components that manage WebAssembly module instantiation and execution: `Runtime`, `Store`, `Module`, `ModuleInstance`, and the `Engine` abstraction. These components form the foundation upon which all WebAssembly execution in wazero is built.

For information about specific execution engine implementations, see [Execution Engines](#3.2). For details on the complete module lifecycle from loading to cleanup, see [Module Lifecycle](#3.3). For memory management specifics, see [Memory Management](#3.4). For WASI system interface integration, see [WASI and System Interface](#5).

## Architecture Overview

The core runtime follows a hierarchical structure where a `Runtime` creates and manages a `Store`, which in turn manages module instances and compilation through an `Engine`.

```mermaid
graph TB
    Runtime["runtime<br/>(runtime.go)"]
    Store["Store<br/>(store.go)"]
    Engine["Engine Interface<br/>(engine.go)"]
    ModuleEngine["ModuleEngine Interface<br/>(engine.go)"]
    
    Interpreter["interpreter.engine<br/>(interpreter.go)"]
    Compiler["wazevo.engine<br/>(wazevo)"]
    
    Module["Module<br/>(module.go)<br/>Decoded Wasm"]
    CompiledModule["compiledModule<br/>(config.go)<br/>Validated + Compiled"]
    ModuleInstance["ModuleInstance<br/>(store.go)<br/>Instantiated"]
    
    Runtime -->|"creates"| Store
    Runtime -->|"configures"| Engine
    Store -->|"uses"| Engine
    
    Engine -.->|"implements"| Interpreter
    Engine -.->|"implements"| Compiler
    
    Engine -->|"CompileModule()"| Module
    Module -->|"validates to"| CompiledModule
    Engine -->|"NewModuleEngine()"| ModuleEngine
    Store -->|"Instantiate()"| ModuleInstance
    
    ModuleInstance -->|"Engine field"| ModuleEngine
    ModuleInstance -->|"Source field"| Module
    
    style Runtime fill:#f9f9f9
    style Store fill:#f9f9f9
    style ModuleInstance fill:#f9f9f9
```

**Core Runtime Component Hierarchy**

Sources: [runtime.go:193-212](), [internal/wasm/store.go:25-66](), [internal/wasm/engine.go:10-35]()

## Core Components

### Runtime

The `Runtime` is the top-level entry point for all WebAssembly operations. It owns a `Store` and manages the lifecycle of compiled modules and their instances.

**Runtime Structure:**

```mermaid
graph LR
    subgraph "runtime struct (runtime.go)"
        store["store: *wasm.Store"]
        cache["cache: *cache"]
        enabledFeatures["enabledFeatures: api.CoreFeatures"]
        memoryLimitPages["memoryLimitPages: uint32"]
        closed["closed: atomic.Uint64"]
        ensureTermination["ensureTermination: bool"]
    end
    
    store -->|"manages"| Store["Store with Engines<br/>and Instances"]
    cache -->|"shares"| CompilationCache["Compilation Cache<br/>across Runtimes"]
    
    style store fill:#f9f9f9
    style cache fill:#f9f9f9
```

**Runtime Key Responsibilities**

Sources: [runtime.go:193-212](), [runtime.go:228-243]()

The `runtime` struct [runtime.go:193-212]() manages:

| Field              | Type                 | Purpose                              |
|--------------------|----------------------|------------------------------------|
| `store`            | `*wasm.Store`        | Module registry and type system    |
| `cache`            | `*cache`             | Optional compilation cache shared across runtimes |
| `enabledFeatures`  | `api.CoreFeatures`    | WebAssembly feature flags          |
| `memoryLimitPages` | `uint32`             | Maximum memory pages per instance  |
| `closed`           | `atomic.Uint64`      | Atomic flag for shutdown state     |
| `ensureTermination`| `bool`               | Whether to enable context-based termination |

**Runtime Methods:**

- `CompileModule(ctx, binary)` [runtime.go:228-260]() - Decodes and validates WebAssembly binary, returns `CompiledModule`
- `InstantiateModule(ctx, compiled, config)` [runtime.go:267-309]() - Creates `ModuleInstance` from `CompiledModule`
- `Module(moduleName)` [runtime.go:214-226]() - Retrieves instantiated module by name
- `CloseWithExitCode(ctx, exitCode)` [runtime.go:324-331]() - Shuts down all modules

Sources: [runtime.go:193-331]()

### Store

The `Store` is the central registry that maintains all instantiated modules, manages the type system for function type checking, and coordinates with the execution engine.

**Store Structure:**

```mermaid
graph TB
    subgraph "Store Fields"
        moduleList["moduleList: *ModuleInstance<br/>(linked list)"]
        nameToModule["nameToModule: map[string]*ModuleInstance<br/>(by name lookup)"]
        EnabledFeatures["EnabledFeatures: api.CoreFeatures<br/>(read-only)"]
        Engine["Engine: Engine<br/>(compilation & execution)"]
        typeIDs["typeIDs: map[string]FunctionTypeID<br/>(type uniqueness)"]
        mux["mux: sync.RWMutex<br/>(concurrency control)"]
    end
    
    moduleList -->|"tracks order"| Instances["Module Instances<br/>for cleanup"]
    nameToModule -->|"fast lookup"| Instances
    typeIDs -->|"maps"| TypeStrings["FunctionType.String()<br/>to unique IDs"]
    
    style moduleList fill:#f9f9f9
    style nameToModule fill:#f9f9f9
    style typeIDs fill:#f9f9f9
```

**Store Concurrency Model**

Sources: [internal/wasm/store.go:25-66](), [internal/wasm/store.go:300-308]()

The `Store` struct [internal/wasm/store.go:37-65]() is **not thread-safe** by design. It uses a `sync.RWMutex` to guard specific operations:

- `Instantiate()` - Guarded to prevent concurrent instantiation with same name
- `CloseWithExitCode()` - Guarded to prevent races during shutdown
- `GetFunctionTypeID()` - Guarded for concurrent type ID assignment

**Module Storage Strategy:**

The Store maintains modules in two structures [internal/wasm/store.go:38-47]():

1. **Linked List** (`moduleList`): Ensures modules close in reverse initialization order
2. **Name Map** (`nameToModule`): Provides O(1) lookup by module name

**Store Type System:**

```mermaid
graph LR
    FunctionType["FunctionType<br/>Params + Results"]
    TypeString["type.String()<br/>'i32i64_v'"]
    TypeID["FunctionTypeID<br/>uint32"]
    
    FunctionType -->|"key()"| TypeString
    TypeString -->|"stored in"| typeIDsMap["typeIDs map"]
    typeIDsMap -->|"returns"| TypeID
    
    TypeID -->|"used for"| RuntimeCheck["Runtime Type Checking<br/>on indirect calls"]
    
    style typeIDsMap fill:#f9f9f9
```

**Function Type ID Assignment**

Sources: [internal/wasm/store.go:627-660]()

The `GetFunctionTypeID()` method [internal/wasm/store.go:640-660]() assigns unique IDs to function types:

1. Computes type signature as string (e.g., `"i32i64_v"`)
2. Checks if ID exists in `typeIDs` map (with read lock)
3. If not found, assigns next sequential ID (with write lock)
4. Limit: 2^27 function types per store [internal/wasm/store.go:161]()

This enables fast type checking during indirect function calls without comparing full function signatures.

Sources: [internal/wasm/store.go:154-157](), [internal/wasm/store.go:627-660]()

### Module vs ModuleInstance vs CompiledModule

wazero distinguishes between three module representations, each serving a different phase in the WebAssembly lifecycle:

```mermaid
graph TB
    Binary["WebAssembly Binary<br/>.wasm file"]
    Module["Module<br/>(module.go)<br/>Decoded + Sections"]
    CompiledModule["CompiledModule<br/>(config.go)<br/>Validated + Engine Cache"]
    ModuleInstance["ModuleInstance<br/>(store.go)<br/>Instantiated + State"]
    
    Binary -->|"DecodeModule()"| Module
    Module -->|"Validate()<br/>CompileModule()"| CompiledModule
    CompiledModule -->|"InstantiateModule()"| ModuleInstance
    
    Module -->|"contains"| TypeSection["TypeSection<br/>FunctionSection<br/>MemorySection<br/>etc."]
    CompiledModule -->|"contains"| EngineCache["Engine-compiled code<br/>typeIDs"]
    ModuleInstance -->|"contains"| RuntimeState["Exports map<br/>MemoryInstance<br/>Globals<br/>Tables<br/>Engine"]
    
    style Module fill:#f9f9f9
    style CompiledModule fill:#f9f9f9
    style ModuleInstance fill:#f9f9f9
```

**Three Module Representations**

Sources: [internal/wasm/module.go:21-188](), [config.go:363-370](), [internal/wasm/store.go:67-130]()

**1. Module** [internal/wasm/module.go:28-188]()

The decoded WebAssembly binary representation containing all sections:

| Section | Field                         | Purpose                              |
|---------|-------------------------------|------------------------------------|
| Type    | `TypeSection`                 | Function type signatures           |
| Import  | `ImportSection`               | Imported functions/memories/globals/tables |
| Function| `FunctionSection`             | Type indices for defined functions |
| Table   | `TableSection`                | Table definitions                   |
| Memory  | `MemorySection`               | Memory definition                  |
| Global  | `GlobalSection`               | Global variable definitions        |
| Export  | `ExportSection` / `Exports`   | Exported items                    |
| Start   | `StartSection`                | Optional start function index      |
| Element | `ElementSection`              | Table initializers                 |
| Code    | `CodeSection`                 | Function bodies                   |
| Data    | `DataSection`                 | Memory initializers                 |
| Custom  | `NameSection`, `CustomSections` | Debugging and metadata          |

The `Module` is immutable after validation and can be instantiated multiple times.

Sources: [internal/wasm/module.go:28-188]()

**2. CompiledModule** [config.go:363-370]()

A validated and compiled module ready for instantiation:

```go
type compiledModule struct {
    module         *wasm.Module          // Source module
    compiledEngine wasm.Engine           // Engine with compiled code
    closeWithModule bool                 // Auto-cleanup flag
    typeIDs        []wasm.FunctionTypeID // Pre-computed type IDs
}
```

The `CompiledModule` holds:
- Reference to source `Module`
- Engine-specific compiled code (cached)
- Pre-computed `FunctionTypeID` array for fast type checking

Sources: [config.go:363-370](), [runtime.go:248-256]()

**3. ModuleInstance** [internal/wasm/store.go:67-130]()

An instantiated module with runtime state:

| Field            | Type                | Purpose                                  |
|------------------|---------------------|------------------------------------------|
| `ModuleName`     | `string`            | Instance name in Store                   |
| `Exports`        | `map[string]*Export`| Exported functions/memory/globals      |
| `Globals`        | `[]*GlobalInstance` | Global variable instances                |
| `MemoryInstance` | `*MemoryInstance`   | Linear memory                            |
| `Tables`         | `[]*TableInstance`  | Function reference tables                 |
| `Engine`         | `ModuleEngine`      | Engine-specific execution context        |
| `TypeIDs`        | `[]FunctionTypeID`  | Type IDs from CompiledModule              |
| `DataInstances`  | `[]DataInstance`    | Data segment bytes                        |
| `ElementInstances` | `[]ElementInstance` | Element segment references              |
| `Sys`            | `*internalsys.Context`| System context (WASI, etc.)             |
| `Closed`         | `atomic.Uint64`     | Closure state and exit code               |
| `Source`         | `*Module`           | Original module definition                |

Each `ModuleInstance` has its own runtime state (memory, globals, tables) and can be closed independently.

Sources: [internal/wasm/store.go:67-130]()

### Engine Abstraction

The `Engine` interface defines the compilation and execution abstraction, allowing wazero to support both interpreted and compiled execution modes.

```mermaid
graph TB
    subgraph "Engine Interface"
        CompileModule["CompileModule(module, listeners, ensureTermination)"]
        NewModuleEngine["NewModuleEngine(module, instance) → ModuleEngine"]
        DeleteCompiledModule["DeleteCompiledModule(module)"]
        Close["Close()"]
    end
    
    subgraph "ModuleEngine Interface"
        NewFunction["NewFunction(index) → api.Function"]
        ResolveImportedFunction["ResolveImportedFunction(...)"]
        ResolveImportedMemory["ResolveImportedMemory(...)"]
        LookupFunction["LookupFunction(table, typeID, offset)"]
        FunctionInstanceReference["FunctionInstanceReference(index)"]
        DoneInstantiation["DoneInstantiation()"]
    end
    
    CompileModule -->|"caches compiled code"| Cache["Compilation Cache<br/>per Module.ID"]
    NewModuleEngine -->|"creates per-instance"| EngineState["Engine-specific state<br/>for ModuleInstance"]
    
    NewFunction -->|"wraps function"| CallEngine["CallEngine/api.Function<br/>for invocation"]
    
    style CompileModule fill:#f9f9f9
    style NewModuleEngine fill:#f9f9f9
```

**Engine vs ModuleEngine**

Sources: [internal/wasm/engine.go:10-71]()

The two-level engine architecture separates concerns:

**1. Engine** [internal/wasm/engine.go:12-35]() - Store-scoped compilation and caching:
- `CompileModule()` - Compiles and caches function code for a Module
- `NewModuleEngine()` - Creates per-instance execution context
- `DeleteCompiledModule()` - Removes cached compilation
- `Close()` - Releases all compilation caches

**2. ModuleEngine** [internal/wasm/engine.go:37-71]() - Instance-scoped execution:
- `NewFunction(index)` - Creates callable function wrapper
- `ResolveImportedFunction()` - Links imported function references
- `ResolveImportedMemory()` - Links imported memory
- `LookupFunction()` - Resolves indirect function calls
- `FunctionInstanceReference()` - Gets function reference for tables/globals
- `DoneInstantiation()` - Finalizes instance initialization

**Engine Implementations:**

| Implementation | Package                     | Platform           | Performance   |
|----------------|-----------------------------|--------------------|---------------|
| Interpreter    | `internal/engine/interpreter`| Universal (all GOOS/GOARCH) | Baseline      |
| Wazevo Compiler| `internal/engine/wazevo`    | amd64, arm64       | 10x-100x faster |

The compiler is automatically selected when available [runtime.go:154-162](), with fallback to interpreter for unsupported platforms.

Sources: [internal/wasm/engine.go:10-71](), [runtime.go:152-179]()

## Module Registration and Naming

The Store enforces unique module names and maintains registration order for proper cleanup.

```mermaid
graph TB
    Store["Store"]
    
    subgraph "Registration Process"
        CheckName["Check name in<br/>nameToModule"]
        AddToList["Add to moduleList<br/>(linked list)"]
        AddToMap["Add to nameToModule<br/>(map)"]
    end
    
    subgraph "Module Instances (Linked List)"
        M1["ModuleInstance 'env'<br/>prev=nil, next=M2"]
        M2["ModuleInstance 'wasi'<br/>prev=M1, next=M3"]
        M3["ModuleInstance 'app'<br/>prev=M2, next=nil"]
    end
    
    Store -->|"registerModule()"| CheckName
    CheckName -->|"name unique"| AddToList
    AddToList --> AddToMap
    
    AddToList --> M1
    M1 --> M2
    M2 --> M3
    
    Store -->|"CloseWithExitCode()"| M3
    M3 -->|"close order"| M2
    M2 -->|"reverse"| M1
    
    style CheckName fill:#f9f9f9
    style M1 fill:#f9f9f9
    style M2 fill:#f9f9f9
    style M3 fill:#f9f9f9
```

**Module Registration Flow**

Sources: [internal/wasm/store.go:311-338](), [internal/wasm/store_test.go:97-118]()

When `Store.Instantiate()` successfully creates a `ModuleInstance`, the `registerModule()` method [internal/wasm/store.go:311-338]() performs:

1. **Name Uniqueness Check** - Verifies module name not already in `nameToModule`
2. **Linked List Insertion** - Adds to front of `moduleList` (making it the head)
3. **Map Registration** - Adds to `nameToModule` for fast lookup

The linked list structure [internal/wasm/store.go:38-39](), [internal/wasm/store.go:123-124]() allows closing modules in reverse initialization order:

```
moduleList → ModuleC → ModuleB → ModuleA → nil
             (newest)             (oldest)
```

During `CloseWithExitCode()` [internal/wasm/store.go:663-679](), modules close from newest to oldest, ensuring dependencies close before dependents.

Sources: [internal/wasm/store.go:311-338](), [internal/wasm/store.go:663-679]()

## Import Resolution

Module instantiation resolves imports by looking up exported items from other instantiated modules in the Store.

```mermaid
graph LR
    subgraph "Importing Module"
        ImportSection["ImportSection<br/>func: env.add<br/>memory: env.mem"]
        ImportPerModule["ImportPerModule<br/>map[string][]*Import"]
    end
    
    subgraph "Store"
        nameToModule["nameToModule<br/>map[string]*ModuleInstance"]
    end
    
    subgraph "Imported Module 'env'"
        Exports["Exports<br/>add: Export(Func, idx=0)<br/>mem: Export(Memory, idx=0)"]
    end
    
    subgraph "Resolution"
        GetExport["getExport(name, type)<br/>validates type match"]
        ResolveFunc["Engine.ResolveImportedFunction()"]
        ResolveMemory["Engine.ResolveImportedMemory()"]
    end
    
    ImportPerModule -->|"lookup 'env'"| nameToModule
    nameToModule -->|"returns instance"| Exports
    Exports --> GetExport
    GetExport -->|"func"| ResolveFunc
    GetExport -->|"memory"| ResolveMemory
    
    style ImportPerModule fill:#f9f9f9
    style GetExport fill:#f9f9f9
```

**Import Resolution Process**

Sources: [internal/wasm/store.go:414-516]()

The `resolveImports()` method [internal/wasm/store.go:414-516]() performs these steps for each import:

1. **Module Lookup** - Finds imported module in `Store.nameToModule` [internal/wasm/store.go:426-430]()
2. **Export Lookup** - Calls `getExport(name, type)` [internal/wasm/store.go:289-298]() to get exported item
3. **Type Validation** - Verifies import requirements match export:
   - Functions: Signature must match [internal/wasm/store.go:441-447]()
   - Tables: Type and size constraints [internal/wasm/store.go:452-474]()
   - Memories: Size limits [internal/wasm/store.go:482-494]()
   - Globals: Mutability and value type [internal/wasm/store.go:497-511]()
4. **Engine Resolution** - Notifies engine of imports:
   - `ResolveImportedFunction()` [internal/wasm/store.go:449]()
   - `ResolveImportedMemory()` [internal/wasm/store.go:495]()

**Type Validation Example - Function Import:**

For a function import, the type checking [internal/wasm/store.go:441-447]() ensures:

```
expected: module.TypeSection[import.DescFunc]
actual:   importedModule.Source.typeOfFunction(export.Index)

if !actual.EqualsSignature(expected.Params, expected.Results) {
    return signature mismatch error
}
```

Sources: [internal/wasm/store.go:414-516](), [internal/wasm/store.go:289-298]()

## Runtime Configuration and Initialization

The Runtime is created with a `RuntimeConfig` that determines execution characteristics.

```mermaid
graph TB
    subgraph "RuntimeConfig Creation"
        NewRuntimeConfig["NewRuntimeConfig()"]
        WithCoreFeatures["WithCoreFeatures()"]
        WithMemoryLimitPages["WithMemoryLimitPages()"]
        WithCloseOnContextDone["WithCloseOnContextDone()"]
        WithCompilationCache["WithCompilationCache()"]
    end
    
    subgraph "Runtime Initialization"
        SelectEngine["Select Engine<br/>(Auto/Compiler/Interpreter)"]
        CreateEngine["Create or reuse Engine"]
        CreateStore["Create Store<br/>(EnabledFeatures, Engine)"]
        CreateRuntime["Create runtime struct"]
    end
    
    NewRuntimeConfig --> WithCoreFeatures
    WithCoreFeatures --> WithMemoryLimitPages
    WithMemoryLimitPages --> WithCloseOnContextDone
    WithCloseOnContextDone --> WithCompilationCache
    
    WithCompilationCache -->|"engineKind"| SelectEngine
    SelectEngine -->|"platform check"| CreateEngine
    CreateEngine --> CreateStore
    CreateStore --> CreateRuntime
    
    CreateRuntime -->|"returns"| RuntimeInterface["Runtime interface"]
    
    style NewRuntimeConfig fill:#f9f9f9
    style CreateRuntime fill:#f9f9f9
```

**Runtime Initialization Flow**

Sources: [runtime.go:146-191](), [config.go:175-239]()

`NewRuntimeWithConfig()` [runtime.go:152-191]() performs:

1. **Engine Selection** [runtime.go:154-162]():
   - If `engineKind == engineKindAuto`: Check platform support
   - If compiler supported: Use `wazevo.NewEngine`
   - Else: Use `interpreter.NewEngine`

2. **Engine Creation** [runtime.go:170-179]():
   - If `CompilationCache` configured: Share engine across Runtimes
   - Else: Create new engine instance

3. **Store Creation** [runtime.go:180]():
   - `wasm.NewStore(enabledFeatures, engine)`
   - Store gets reference to shared or private engine

4. **Runtime Struct** [runtime.go:181-190]():
   - Initializes with Store, cache reference, feature flags
   - Sets memory limits and termination behavior

**Configuration Options:**

| Method                   | Default        | Purpose                                  |
|--------------------------|----------------|------------------------------------------|
| `WithCoreFeatures()`      | `api.CoreFeaturesV2` | WebAssembly feature support          |
| `WithMemoryLimitPages()`  | 65536 (4GB)    | Maximum memory per instance              |
| `WithMemoryCapacityFromMax()` | false     | Pre-allocate max memory                  |
| `WithDebugInfoEnabled()`  | true           | DWARF stack traces                       |
| `WithCompilationCache()`  | none           | Share compiled code across Runtimes     |
| `WithCloseOnContextDone()`| false          | Context-based termination                |

Sources: [config.go:175-306](), [runtime.go:152-191]()

## Module Instantiation Overview

Module instantiation transforms a `CompiledModule` into a runnable `ModuleInstance` with runtime state.

```mermaid
graph TB
    CompiledModule["CompiledModule<br/>(validated)"]
    
    subgraph "Instantiate Steps"
        CreateInstance["Create ModuleInstance<br/>allocate structures"]
        ResolveImports["resolveImports()<br/>link to other modules"]
        BuildTables["buildTables()<br/>initialize tables"]
        BuildGlobals["buildGlobals()<br/>initialize globals"]
        BuildMemory["buildMemory()<br/>allocate memory"]
        BuildElements["buildElementInstances()<br/>funcref elements"]
        ApplyData["applyData()<br/>initialize memory"]
        ApplyElements["applyElements()<br/>initialize tables"]
        CreateEngine["Engine.NewModuleEngine()"]
        DoneInstantiation["Engine.DoneInstantiation()"]
        StartFunc["Execute StartSection<br/>(if present)"]
    end
    
    Register["Store.registerModule()<br/>add to registry"]
    
    CompiledModule --> CreateInstance
    CreateInstance --> CreateEngine
    CreateEngine --> ResolveImports
    ResolveImports --> BuildTables
    BuildTables --> BuildGlobals
    BuildGlobals --> BuildMemory
    BuildMemory --> BuildElements
    BuildElements --> ApplyData
    ApplyData --> ApplyElements
    ApplyElements --> DoneInstantiation
    DoneInstantiation --> StartFunc
    StartFunc -->|"success"| Register
    StartFunc -->|"error"| Cleanup["Module.Close()"]
    
    style CreateInstance fill:#f9f9f9
    style ResolveImports fill:#f9f9f9
    style Register fill:#f9f9f9
```

**Instantiation Process**

Sources: [internal/wasm/store.go:319-412]()

The `instantiate()` method [internal/wasm/store.go:340-412]() orchestrates module instantiation:

1. **Create ModuleInstance** [internal/wasm/store.go:347]() - Allocate structure with module name, TypeIDs, sys context
2. **Allocate Structures** [internal/wasm/store.go:349-350]() - Pre-allocate tables and globals arrays
3. **Create Engine** [internal/wasm/store.go:351-354]() - `Engine.NewModuleEngine(module, instance)`
4. **Resolve Imports** [internal/wasm/store.go:356-358]() - Link to exports from other modules
5. **Build Tables** [internal/wasm/store.go:360-365]() - Initialize table instances with min/max
6. **Build Globals** [internal/wasm/store.go:369]() - Initialize global variables from const expressions
7. **Build Memory** [internal/wasm/store.go:370]() - Allocate linear memory
8. **Assign Exports** [internal/wasm/store.go:371-377]() - Copy export map, track table involvement
9. **Validate Data** [internal/wasm/store.go:382-386]() - Check memory bounds (V1.0 only)
10. **Build Elements** [internal/wasm/store.go:389]() - Create funcref element instances
11. **Apply Data** [internal/wasm/store.go:392-394]() - Copy data segments to memory
12. **Apply Elements** [internal/wasm/store.go:396]() - Initialize table contents
13. **Done Instantiation** [internal/wasm/store.go:398]() - Notify engine
14. **Execute Start** [internal/wasm/store.go:400-410]() - Run start function if defined

If any step fails, the partially-constructed instance is not registered.

Sources: [internal/wasm/store.go:340-412]()

## Module Closure and Cleanup

Module instances maintain closure state atomically and can be closed independently or as part of Store shutdown.

```mermaid
graph TB
    subgraph "Closure State (atomic.Uint64)"
        Open["0: Open"]
        Closed["1 + (exitCode << 32): Closed"]
    end
    
    subgraph "Closure Methods"
        Close["Close(ctx)<br/>exitCode = 0"]
        CloseWithExitCode["CloseWithExitCode(ctx, code)"]
    end
    
    subgraph "Closure Process"
        CheckClosed["Check Closed atomic flag"]
        SetClosed["Set Closed atomically"]
        CloseEngine["Engine.Close()"]
        CloseSys["Sys.Close()<br/>(WASI resources)"]
        CloseCode["CodeCloser.Close()<br/>(if present)"]
        RemoveFromStore["Remove from Store"]
        CloseNotifier["Call CloseNotifier<br/>(if set)"]
    end
    
    Close --> CloseWithExitCode
    CloseWithExitCode --> CheckClosed
    CheckClosed -->|"not closed"| SetClosed
    CheckClosed -->|"already closed"| Return["return nil"]
    
    SetClosed --> CloseEngine
    CloseEngine --> CloseSys
    CloseSys --> CloseCode
    CloseCode --> RemoveFromStore
    RemoveFromStore --> CloseNotifier
    
    style CheckClosed fill:#f9f9f9
    style SetClosed fill:#f9f9f9
```

**Module Closure Mechanism**

Sources: [internal/wasm/store.go:110-119](), [internal/wasm/module_instance.go:36-99]()

The `ModuleInstance.Closed` field [internal/wasm/store.go:116]() uses an `atomic.Uint64` to store:
- Low 32 bits: Closure flag (non-zero when closed)
- High 32 bits: Exit code

**Closure Process** [internal/wasm/module_instance.go:36-99]():

1. **Atomic Check-and-Set** - CAS operation to ensure single closure
2. **Engine Close** - `Engine.Close(ctx)` releases engine resources
3. **System Context Close** - `Sys.Close(ctx)` closes WASI resources (files, sockets)
4. **Code Close** - `CodeCloser.Close(ctx)` if module owns compiled code
5. **Store Removal** - Remove from linked list and name map
6. **Notify** - Call `CloseNotifier` if set (experimental)

**Store Shutdown:**

`Store.CloseWithExitCode()` [internal/wasm/store.go:663-679]() closes all modules in reverse order:

```go
for m := s.moduleList; m != nil; m = m.next {
    err := m.closeWithExitCode(ctx, exitCode)
    // Collect errors but continue closing remaining modules
}
```

This ensures modules with dependencies close before their dependencies.

Sources: [internal/wasm/store.go:663-679](), [internal/wasm/module_instance.go:36-99]()

## Summary

The Core Runtime provides the foundational architecture for WebAssembly execution in wazero:

- **Runtime** - Top-level API managing Store and configuration
- **Store** - Central registry for module instances, type system, and engine coordination
- **Module/CompiledModule/ModuleInstance** - Three representations for decode/compile/execute phases
- **Engine/ModuleEngine** - Two-level abstraction for compilation and per-instance execution

The architecture separates concerns cleanly: the Runtime handles lifecycle and configuration, the Store manages registration and types, and the Engine abstractions allow pluggable execution strategies (interpreter vs compiler) without affecting higher-level code.

For deeper dives into specific aspects:
- Module management and instantiation details: [Store and Module Management](#3.1)
- Execution engine implementations: [Execution Engines](#3.2)
- Complete lifecycle from load to cleanup: [Module Lifecycle](#3.3)
- Memory allocation and management: [Memory Management](#3.4)

Sources: [runtime.go](), [internal/wasm/store.go](), [internal/wasm/engine.go](), [internal/wasm/module.go]()

---

# Page: Store and Module Management

# Store and Module Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/interpreter/interpreter.go](internal/engine/interpreter/interpreter.go)
- [internal/engine/interpreter/interpreter_test.go](internal/engine/interpreter/interpreter_test.go)
- [internal/ieee754/ieee754.go](internal/ieee754/ieee754.go)
- [internal/integration_test/bench/hostfunc_bench_test.go](internal/integration_test/bench/hostfunc_bench_test.go)
- [internal/integration_test/engine/threads_test.go](internal/integration_test/engine/threads_test.go)
- [internal/integration_test/fuzzcases/fuzzcases_test.go](internal/integration_test/fuzzcases/fuzzcases_test.go)
- [internal/integration_test/spectest/threads/spec_test.go](internal/integration_test/spectest/threads/spec_test.go)
- [internal/leb128/leb128.go](internal/leb128/leb128.go)
- [internal/leb128/leb128_alloc_test.go](internal/leb128/leb128_alloc_test.go)
- [internal/leb128/leb128_test.go](internal/leb128/leb128_test.go)
- [internal/testing/binaryencoding/code_test.go](internal/testing/binaryencoding/code_test.go)
- [internal/testing/binaryencoding/import.go](internal/testing/binaryencoding/import.go)
- [internal/testing/binaryencoding/table.go](internal/testing/binaryencoding/table.go)
- [internal/testing/binaryencoding/value.go](internal/testing/binaryencoding/value.go)
- [internal/testing/binaryencoding/value_test.go](internal/testing/binaryencoding/value_test.go)
- [internal/wasm/binary/decoder.go](internal/wasm/binary/decoder.go)
- [internal/wasm/binary/decoder_test.go](internal/wasm/binary/decoder_test.go)
- [internal/wasm/binary/function.go](internal/wasm/binary/function.go)
- [internal/wasm/binary/function_test.go](internal/wasm/binary/function_test.go)
- [internal/wasm/binary/import.go](internal/wasm/binary/import.go)
- [internal/wasm/binary/memory.go](internal/wasm/binary/memory.go)
- [internal/wasm/binary/memory_test.go](internal/wasm/binary/memory_test.go)
- [internal/wasm/binary/section.go](internal/wasm/binary/section.go)
- [internal/wasm/binary/section_test.go](internal/wasm/binary/section_test.go)
- [internal/wasm/binary/table.go](internal/wasm/binary/table.go)
- [internal/wasm/binary/table_test.go](internal/wasm/binary/table_test.go)
- [internal/wasm/binary/value.go](internal/wasm/binary/value.go)
- [internal/wasm/binary/value_test.go](internal/wasm/binary/value_test.go)
- [internal/wasm/engine.go](internal/wasm/engine.go)
- [internal/wasm/host.go](internal/wasm/host.go)
- [internal/wasm/module.go](internal/wasm/module.go)
- [internal/wasm/module_test.go](internal/wasm/module_test.go)
- [internal/wasm/store.go](internal/wasm/store.go)
- [internal/wasm/store_module_list.go](internal/wasm/store_module_list.go)
- [internal/wasm/store_module_list_test.go](internal/wasm/store_module_list_test.go)
- [internal/wasm/store_test.go](internal/wasm/store_test.go)

</details>



This page describes the **Store** and **ModuleInstance** structures in wazero's core runtime, explaining how WebAssembly modules are instantiated, registered, and managed within a Store. The Store serves as a module registry, maintains the function type system for runtime type checking, and orchestrates the lifecycle of module instances.

For information about the compilation and execution engines (Interpreter vs. Compiler), see [Execution Engines](#3.2). For details on the complete module lifecycle from loading through cleanup, see [Module Lifecycle](#3.3).

## Store: The Module Registry

The `Store` is the central data structure for managing instantiated WebAssembly modules. It maintains a registry of module instances by name, enforces uniqueness constraints, and provides a unified function type system for runtime type checking during indirect calls.

### Store Structure

```mermaid
graph TB
    Store["Store"]
    Store --> moduleList["moduleList: *ModuleInstance<br/>(linked list)"]
    Store --> nameToModule["nameToModule: map[string]*ModuleInstance"]
    Store --> Engine["Engine: Engine<br/>(Interpreter or Compiler)"]
    Store --> typeIDs["typeIDs: map[string]FunctionTypeID"]
    Store --> EnabledFeatures["EnabledFeatures: api.CoreFeatures"]
    
    moduleList --> MI1["ModuleInstance"]
    moduleList --> MI2["ModuleInstance"]
    MI1 --> MI2
    MI2 --> MI3["ModuleInstance"]
    
    nameToModule --> MI1
    nameToModule --> MI3
```

**Store Fields and Responsibilities**

- **`moduleList`**: A doubly-linked list of all instantiated `ModuleInstance` objects, ordered by instantiation time. Facilitates closing modules in reverse initialization order.

- **`nameToModule`**: Map from module name to `ModuleInstance`, providing fast lookup and preventing duplicate module instantiations with the same name.

- **`Engine`**: Reference to the `Engine` interface implementation responsible for compiling and executing the WebAssembly module functions. This may be an interpreter or AOT compiler engine.

- **`typeIDs`**: Maps each function type signature string (e.g., `"i32_i64"`) to a unique `FunctionTypeID`. Enables fast runtime validation of indirect function call signatures.

- **`EnabledFeatures`**: The set of enabled WebAssembly and experimental features for the Store.

- **`mux`**: A read-write mutex protecting the Store’s state to enable safe concurrent access (instantiations, module lookups, and cleanup) by goroutines.

- **`functionMaxTypes`**: Limits the number of unique function types for type ID assignments (fixed to 2^27).

Internally, the Store is **not inherently thread-safe** for all operations: users must guard Store method calls with synchronization if calling from multiple goroutines. The embedded mutex guards internal fields during instantiation and closure.

Sources: [internal/wasm/store.go:23-63]()

### Concurrency and Thread Safety

The Store manages concurrent access by locking `mux` during critical steps such as instantiation, module registration, and cleanup operations. This prevents race conditions on `nameToModule` and `moduleList`.

```mermaid
sequenceDiagram
    participant G1 as Goroutine 1
    participant G2 as Goroutine 2
    participant Store
    participant mux as Store.mux
    
    G1->>Store: Instantiate(ctx, module, "mod1", ...)
    Store->>mux: Lock()
    Note over Store: Lookup nameToModule["mod1"]
    Store->>mux: Unlock()
    
    G2->>Store: Instantiate(ctx, module, "mod2", ...)
    Store->>mux: Lock()
    Note over Store: Lookup nameToModule["mod2"]
    Note over Store: Register module
    Store->>mux: Unlock()
    
    G1->>Store: Continue instantiation
    Store->>mux: Lock()
    Note over Store: Register module
    Store->>mux: Unlock()
```

This locking strategy is used to ensure only one module per name is instantiated and to synchronize insertion into internal registries safely.

Sources: [internal/wasm/store.go:30-33](), [internal/wasm/store.go:664-679]()

## ModuleInstance: Instantiated WebAssembly Modules

`ModuleInstance` represents a fully instantiated WebAssembly module including its exported functions, memory, globals, tables, and associated runtime data structures.

### ModuleInstance Structure

```mermaid
graph TB
    MI["ModuleInstance"]
    MI --> ModuleName["ModuleName: string"]
    MI --> Exports["Exports: map[string]*Export"]
    MI --> Globals["Globals: []*GlobalInstance"]
    MI --> MemoryInstance["MemoryInstance: *MemoryInstance"]
    MI --> Tables["Tables: []*TableInstance"]
    MI --> Engine["Engine: ModuleEngine"]
    MI --> TypeIDs["TypeIDs: []FunctionTypeID"]
    MI --> DataInstances["DataInstances: []DataInstance"]
    MI --> ElementInstances["ElementInstances: []ElementInstance"]
    MI --> Sys["Sys: *internalsys.Context"]
    MI --> Source["Source: *Module"]
    MI --> Store["s: *Store"]
    MI --> LinkedList["prev, next: *ModuleInstance"]
    MI --> Closed["Closed: atomic.Uint64"]
    
    Exports --> Export1["Export (Function)"]
    Exports --> Export2["Export (Memory)"]
    Exports --> Export3["Export (Global)"]
    
    Globals --> GI1["GlobalInstance"]
    Globals --> GI2["GlobalInstance"]
    
    Tables --> TI1["TableInstance"]
```

| Field               | Type                  | Description                                                                                      |
|---------------------|-----------------------|--------------------------------------------------------------------------------------------------|
| `ModuleName`        | `string`              | The instantiation name, used in the Store map, may differ from the original Module's name        |
| `Exports`           | `map[string]*Export`  | Named exports of this instantiated module (functions, globals, memory, etc)                      |
| `Globals`           | `[]*GlobalInstance`   | Runtime global variables, both imported and defined                                               |
| `MemoryInstance`    | `*MemoryInstance`      | The linear memory instance if the module defines or imports one                                 |
| `Tables`            | `[]*TableInstance`    | Table instances for function references                                                         |
| `Engine`            | `ModuleEngine`        | The compiled/interpreted code engine for this module's functions                                 |
| `TypeIDs`           | `[]FunctionTypeID`    | Per-function function-type IDs allocated by the Store for fast indirect call checks              |
| `DataInstances`     | `[]DataInstance`      | Data segments present in memory (used by bulk memory operations)                                |
| `ElementInstances`  | `[]ElementInstance`   | Element segments initialized in tables                                                          |
| `Sys`               | `*internalsys.Context` | Host-system context passed to imports such as WASI or assemblyscript                            |
| `Source`            | `*Module`             | The source `Module` from which this instance was created                                        |
| `s` (store)         | `*Store`              | Backpointer to the owning Store                                                                 |
| `prev, next`        | `*ModuleInstance`     | Linked list pointers for Store's `moduleList`                                                   |
| `Closed`            | `atomic.Uint64`       | Atomic flag encoding closure state and exit code                                                |

Sources: [internal/wasm/store.go:65-130]()

### Module Instance Lifecycle and Closure State

`ModuleInstance` tracks closure and exit status in an atomic 64-bit integer field `Closed`:

```
Closed = closedType + (exitCode << 32)
```

This ensures that an exit code of zero is distinguishable from "not closed". Atomic operations ensure cross-goroutine visibility of changes to module lifecycle state.

Sources: [internal/wasm/store.go:109-116]()

## Module Registration and Instantiation

Instantiation is orchestrated by the Store method `Instantiate`, performing these main steps:

```mermaid
sequenceDiagram
    participant Client
    participant Store
    participant Module
    participant Engine
    participant ModuleInstance as MI
    
    Client->>Store: Instantiate(ctx, module, name, sysCtx, typeIDs)
    Store->>Store: instantiate() internal
    
    Note over Store: Create ModuleInstance with name, typeIDs, sysCtx
    Store->>MI: Create structure
    
    Store->>Engine: NewModuleEngine(module, instance)
    Engine-->>Store: ModuleEngine
    
    Store->>MI: resolveImports(ctx, module)
    Note over MI: Link imported functions, tables, memories, globals
    
    Store->>MI: buildTables(module)
    Store->>MI: buildGlobals(module)
    Store->>MI: buildMemory(module, allocator)
    
    Store->>MI: validateData(module.DataSection)
    Store->>MI: buildElementInstances(module.ElementSection)
    Store->>MI: applyData(module.DataSection)
    Store->>MI: applyElements(module.ElementSection)
    
    Store->>Engine: DoneInstantiation()
    
    alt StartSection exists
        Store->>Engine: NewFunction(startIdx)
        Store->>Engine: Call(ctx)
    end
    
    Store->>Store: registerModule(instance)
    Note over Store: Insert into nameToModule and moduleList
    
    Store-->>Client: ModuleInstance
```

### Step Details

1. **ModuleInstance creation**: Allocate and initialize the instance struct for the module.
2. **Module engine creation**: Obtain a module-specific engine instance for compiled/interpreted function execution.
3. **Import resolution**: Match each import against registered modules, validating types and linking them.
4. **Runtime state building**: Set up module tables, globals, and memory instances.
5. **Data and element segments**: Copy memory initializers and fill tables from element segments.
6. **Start function execution**: If the module defines a start function, invoke it immediately.
7. **Module registration**: Add to Store registries for future lookups.

Sources: [internal/wasm/store.go:320-412]()

### Import Resolution

Imports are resolved by looking up previously instantiated modules in the Store's `nameToModule` map and verifying type compatibility:

```mermaid
graph LR
    ImportingMod["Importing Module<br/>(instantiating)"]
    Store["Store.nameToModule"]
    ImportedMod1["Imported Module 'env'<br/>(registered)"]
    ImportedMod2["Imported Module 'wasi'<br/>(registered)"]
    
    ImportingMod -->|"Import: env.memory"| Store
    ImportingMod -->|"Import: env.table"| Store
    ImportingMod -->|"Import: wasi.fd_read"| Store
    
    Store --> ImportedMod1
    Store --> ImportedMod2
    
    ImportedMod1 -->|"Export: memory"| ImportingMod
    ImportedMod1 -->|"Export: table"| ImportingMod
    ImportedMod2 -->|"Export: fd_read"| ImportingMod
```

**Validation checks include:**

- *Functions*: Parameters and results must exactly match.
- *Tables*: Element type and limits must be compatible.
- *Memories*: Minimum and maximum pages must be compatible.
- *Globals*: Value type and mutability must match.
  
On failure, instantiation returns an error.

Sources: [internal/wasm/store.go:414-516]()

### Module Registration

Modules are registered in the Store after successful instantiation. The registration ensures module names are unique and adds the module to the linked list for ordered cleanup:

```go
func (s *Store) registerModule(m *ModuleInstance) error {
    s.mux.Lock()
    defer s.mux.Unlock()
    
    if _, exists := s.nameToModule[m.ModuleName]; exists {
        return fmt.Errorf("module[%s] has already been instantiated", m.ModuleName)
    }
    
    s.nameToModule[m.ModuleName] = m
    
    m.next = s.moduleList
    if s.moduleList != nil {
        s.moduleList.prev = m
    }
    s.moduleList = m
    
    return nil
}
```

This ensures a consistent view of all active modules and provides iteration order for cleanup.

Sources: [internal/wasm/store.go:319-338]()

## Function Type System

The Store maintains a global registry of function type signatures mapped to unique `FunctionTypeID`s. This accelerates runtime type checking for indirect calls.

### FunctionTypeID Management

```mermaid
graph TB
    Store["Store"]
    Store --> typeIDs["typeIDs: map[string]FunctionTypeID"]
    
    FT1["FunctionType:<br/>i32_v<br/>(params: [i32], results: [])"]
    FT2["FunctionType:<br/>i32i32_i32<br/>(params: [i32,i32], results: [i32])"]
    FT3["FunctionType:<br/>v_v<br/>(params: [], results: [])"]
    
    typeIDs -->|"'i32_v' → 0"| FT1
    typeIDs -->|"'i32i32_i32' → 1"| FT2
    typeIDs -->|"'v_v' → 2"| FT3
    
    MI1["ModuleInstance 1<br/>TypeIDs: [0, 1]"]
    MI2["ModuleInstance 2<br/>TypeIDs: [2, 0]"]
    
    Store --> MI1
    Store --> MI2
    
    MI1 -->|"function 0 has type"| FT1
    MI1 -->|"function 1 has type"| FT2
    MI2 -->|"function 0 has type"| FT3
    MI2 -->|"function 1 has type"| FT1
```

The Store implements `GetFunctionTypeID(t *FunctionType) (FunctionTypeID, error)` that:

1. Generates a string key representing the function signature.
2. Acquires a read lock to check if this key already has an ID.
3. If not found, upgrades to a write lock to assign a new unique ID.
4. Uses a `functionMaxTypes` limit to prevent explosion of types.
5. Returns the cached or freshly assigned ID.

This ensures each distinct function type corresponds to a unique numeric ID.

Sources: [internal/wasm/store.go:154-162](), [internal/wasm/store.go:640-660]()

### Runtime Type Checking with FunctionTypeID

When executing a WebAssembly `call_indirect`, the engine uses the `FunctionTypeID` for fast type equality checks instead of signature comparisons:

```mermaid
sequenceDiagram
    participant Caller as Calling Function
    participant Table as TableInstance
    participant Engine as ModuleEngine
    participant Target as Target Function
    
    Caller->>Table: Read reference at tableOffset
    Table-->>Caller: Function reference
    
    Caller->>Engine: LookupFunction(table, expectedTypeID, tableOffset)
    Engine->>Engine: functionFromUintptr(reference)
    
    Note over Engine: Compare function.typeID with expectedTypeID
    
    alt Type IDs match
        Engine-->>Caller: (moduleInstance, funcIndex)
        Caller->>Target: Call function
    else Type IDs don't match
        Engine-->>Caller: Panic: IndirectCallTypeMismatch
    end
```

This integer comparison reduces overhead significantly compared to comparing full signatures.

Sources: [internal/wasm/store.go:56-62](), [internal/engine/interpreter/interpreter.go:536-550]()

## Store Cleanup and Module Closing

Closing a Store via `CloseWithExitCode` cleans up all registered modules in reverse instantiation order to respect dependencies.

### Cleanup Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Store
    participant MI1 as ModuleInstance 1<br/>(oldest)
    participant MI2 as ModuleInstance 2
    participant MI3 as ModuleInstance 3<br/>(newest)
    
    Client->>Store: CloseWithExitCode(ctx, exitCode)
    Store->>Store: Lock mux
    
    Note over Store: Iterate moduleList in forward order
    
    Store->>MI1: closeWithExitCode(ctx, exitCode)
    Note over MI1: Close ModuleEngine, notify CloseNotifier, release Sys and CodeCloser
    
    Store->>MI2: closeWithExitCode(ctx, exitCode)
    Note over MI2: Same cleanup steps
    
    Store->>MI3: closeWithExitCode(ctx, exitCode)
    Note over MI3: Same cleanup steps
    
    Note over Store: Clear moduleList, nameToModule, typeIDs
    
    Store->>Store: Unlock mux
    Store-->>Client: Aggregate errors from all closes
```

**Close Steps for each ModuleInstance:**

- Atomically mark as closed along with the exit code.
- Call `ModuleEngine.CloseWithExitCode` to free compiled/interpreted resources.
- Invoke the experimental `CloseNotifier` if provided.
- Close the system context (`Sys`).
- Close any associated function code cache (`CodeCloser`).

Sources: [internal/wasm/store.go:662-679]()

### Shared Table Management During Close

Tables shared by multiple modules track all involved `ModuleInstance`s via `involvingModuleInstances`, protected by a mutex. This reference tracking prevents premature cleanup when multiple modules share the same table instance.

```mermaid
graph TB
    Table["TableInstance<br/>involvingModuleInstances: []"]
    
    MI1["ModuleInstance 'env'<br/>(exports table)"]
    MI2["ModuleInstance 'app1'<br/>(imports table)"]
    MI3["ModuleInstance 'app2'<br/>(imports table)"]
    
    MI1 -->|"owns"| Table
    MI2 -->|"imports"| Table
    MI3 -->|"imports"| Table
    
    Table -->|"tracks"| MI1
    Table -->|"tracks"| MI2
    Table -->|"tracks"| MI3
```

Sources: [internal/wasm/store.go:371-377](), [internal/wasm/store.go:474-480]()

## Module Registry Optimization: Map Shrinking

Because the `nameToModule` map can grow during long runtimes with many instantiations, the Store implements a shrinking mechanism once capacity exceeds a threshold:

- The threshold constant `nameToModuleShrinkThreshold` is 100 entries.
- If the map is much emptier than its capacity, the Store may allocate a smaller map during future insertions.
- The `nameToModuleCap` field tracks the map’s capacity for when to consider shrinking.

This reduces memory fragmentation and growth from frequent module creation/deletion cycles.

Sources: [internal/wasm/store.go:18-23](), [internal/wasm/store.go:43-47]()

## Summary

- The **Store** manages all instantiated modules, acting as a registry and type system authority.
- Modules are represented by **ModuleInstance** objects holding all runtime data (exports, memory, globals, tables).
- Instantiation involves creating the instance, resolving imports, preparing runtime state, and running start functions.
- The Store manages a global function type dictionary assigning numeric **FunctionTypeIDs** to enable fast runtime type checking.
- Closing the Store cleanly closes modules in reverse order and cleans up all associated state.
- Internal locking ensures safe concurrent module management and registration in the Store.
- Shared tables are tracked across importing modules ensuring correct lifecycle management.
- The Store may shrink its module registry map to reduce memory over time.

For more on the interaction with execution engines, see [Execution Engines](#3.2). For the full module lifecycle detail, see [Module Lifecycle](#3.3).

---

**Sources:**  
- internal/wasm/store.go:18-130, 319-679  
- internal/engine/interpreter/interpreter.go:536-550  
- internal/wasm/engine.go:10-77

---

# Page: Execution Engines

# Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/interpreter/compiler.go](internal/engine/interpreter/compiler.go)
- [internal/engine/interpreter/format.go](internal/engine/interpreter/format.go)
- [internal/engine/interpreter/interpreter.go](internal/engine/interpreter/interpreter.go)
- [internal/engine/interpreter/interpreter_test.go](internal/engine/interpreter/interpreter_test.go)
- [internal/engine/interpreter/operations.go](internal/engine/interpreter/operations.go)
- [internal/engine/interpreter/operations_test.go](internal/engine/interpreter/operations_test.go)
- [internal/engine/interpreter/signature.go](internal/engine/interpreter/signature.go)
- [internal/engine/interpreter/signature_test.go](internal/engine/interpreter/signature_test.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/isa_amd64.go](internal/engine/wazevo/isa_amd64.go)
- [internal/engine/wazevo/isa_arm64.go](internal/engine/wazevo/isa_arm64.go)
- [internal/engine/wazevo/isa_other.go](internal/engine/wazevo/isa_other.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/bench/hostfunc_bench_test.go](internal/integration_test/bench/hostfunc_bench_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)
- [internal/integration_test/fuzzcases/fuzzcases_test.go](internal/integration_test/fuzzcases/fuzzcases_test.go)
- [internal/wasm/engine.go](internal/wasm/engine.go)
- [internal/wasm/host.go](internal/wasm/host.go)
- [internal/wasm/module.go](internal/wasm/module.go)
- [internal/wasm/module_test.go](internal/wasm/module_test.go)
- [internal/wasm/store.go](internal/wasm/store.go)
- [internal/wasm/store_test.go](internal/wasm/store_test.go)

</details>



## Purpose and Scope

This document describes wazero's execution engine architecture, comparing the two engine implementations: the **interpreter engine** and the **compiler engine** (Wazevo). It covers the `Engine` and `ModuleEngine` interfaces, platform support requirements, performance characteristics, and when each engine is selected.

For information about how the Store manages modules and uses engines, see [Store and Module Management](#3.1). For details on the full module lifecycle including instantiation, see [Module Lifecycle](#3.3). For compiler-specific implementation details, see [Wazevo Compiler](#4).

---

## Engine Architecture Overview

wazero provides two execution engines that implement the same interfaces but with different performance and portability characteristics:

```mermaid
graph TB
    subgraph "Engine Interface"
        Engine["wasm.Engine<br/>(interface)"]
    end
    
    subgraph "Interpreter Engine"
        InterpEngine["interpreter.engine"]
        InterpModuleEngine["interpreter.moduleEngine"]
        InterpCallEngine["interpreter.callEngine"]
        InterpFunctions["compiledFunctions<br/>map[ModuleID]*compiledFunctionWithCount"]
        InterpBody["[]unionOperation<br/>(bytecode instructions)"]
    end
    
    subgraph "Compiler Engine (Wazevo)"
        CompilerEngine["wazevo.engine"]
        CompilerModuleEngine["wazevo.moduleEngine"]
        CompilerCallEngine["wazevo.callEngine"]
        CompiledModules["compiledModules<br/>map[ModuleID]*compiledModuleWithCount"]
        Executable["[]byte<br/>(native machine code)"]
    end
    
    subgraph "Platform Support"
        Universal["All Go platforms<br/>(interpreter)"]
        Limited["amd64, arm64 only<br/>(compiler)"]
    end
    
    Engine --> InterpEngine
    Engine --> CompilerEngine
    
    InterpEngine --> InterpModuleEngine
    InterpEngine --> InterpFunctions
    InterpModuleEngine --> InterpCallEngine
    InterpCallEngine --> InterpBody
    
    CompilerEngine --> CompilerModuleEngine
    CompilerEngine --> CompiledModules
    CompilerModuleEngine --> CompilerCallEngine
    CompilerCallEngine --> Executable
    
    InterpEngine -.supports.-> Universal
    CompilerEngine -.supports.-> Limited
    
    style Universal fill:#f9f9f9
    style Limited fill:#f9f9f9
```

**Diagram: Two-Engine Architecture**

The architecture separates concerns into three layers:

1. **Engine**: Compilation and caching (shared across module instances in a Store)
2. **ModuleEngine**: Per-module-instance execution state and function resolution
3. **CallEngine**: Individual function environment for runtime execution

Sources: [internal/wasm/engine.go:10-83](), [internal/engine/interpreter/interpreter.go:36-48](), [internal/engine/wazevo/engine.go:32-103]()

---

## The Engine Interface

The `wasm.Engine` interface defines the contract that both execution engines implement:

```mermaid
classDiagram
    class Engine {
        <<interface>>
        +Close() error
        +CompileModule(ctx, module, listeners, ensureTermination) error
        +CompiledModuleCount() uint32
        +DeleteCompiledModule(module)
        +NewModuleEngine(module, instance) ModuleEngine
    }
    
    class interpreter_engine {
        -enabledFeatures api.CoreFeatures
        -compiledFunctions map[ModuleID]*compiledFunctionWithCount
        -mux sync.Mutex
    }
    
    class wazevo_engine {
        -compiledModules map[ModuleID]*compiledModuleWithCount
        -sortedCompiledModules []*compiledModule
        -sharedFunctions *sharedFunctions
        -fileCache filecache.Cache
        -mux sync.RWMutex
    }
    
    Engine <|.. interpreter_engine
    Engine <|.. wazevo_engine
```

**Diagram: Engine Interface and Implementations**

| Method               | Description                                                                                       |
|----------------------|-------------------------------------------------------------------------------------------------|
| `CompileModule`       | Compiles a `wasm.Module` into engine-specific structures: bytecode for interpreter or native code for compiler |
| `NewModuleEngine`     | Creates a `ModuleEngine` implementation using compiled code, bound to a `ModuleInstance`         |
| `DeleteCompiledModule`| Removes compiled data for a module, reducing reference counts and freeing resources              |
| `Close`              | Cleans up all resources held by the engine                                                      |
| `CompiledModuleCount` | Returns the number of compiled modules cached in the engine (for introspection/debugging)       |

Sources: [internal/wasm/engine.go:10-35](), [internal/engine/interpreter/interpreter.go:36-48](), [internal/engine/wazevo/engine.go:32-48]()

---

## Interpreter Engine

The interpreter engine executes WebAssembly by interpreting bytecode instructions in Go, providing universal platform support at the cost of performance.

### Interpreter Architecture

```mermaid
graph TB
    subgraph "Compilation Phase"
        WasmBinary["WebAssembly Binary"]
        IRCompiler["interpreterir.Compiler"]
        Operations["[]unionOperation<br/>(interpreter bytecode)"]
    end
    
    subgraph "Execution Phase"
        CallEngine["interpreter.callEngine"]
        Stack["[]uint64<br/>(operand stack)"]
        Frames["[]*callFrame<br/>(call stack)"]
        Body["body []unionOperation"]
        Loop["Instruction Loop<br/>(switch statement)"]
    end
    
    WasmBinary --> IRCompiler
    IRCompiler --> Operations
    Operations --> Body
    
    CallEngine --> Stack
    CallEngine --> Frames
    CallEngine --> Loop
    Body --> Loop
    
    Loop -.executes.-> Loop
```

**Diagram: Interpreter Execution Model**

### Key Implementation Details

- **compiledFunction** structure holds:
  - `body []unionOperation`: Interpreter bytecode instructions representing the function body
  - `offsetsInWasmBinary []uint64`: Maps bytecode program counters to wasm source offsets for debugging
  - `hostFn interface{}`: Associated Go host function if applicable
  - `ensureTermination bool`: Flag to enable preemption checks for `context.Context` cancellation  
  
  _See [internal/engine/interpreter/interpreter.go:233-241]()_

- **callEngine** manages runtime execution:
  - `stack []uint64`: Operand stack containing wasm scalar values (pointers and vectors encoded as uint64)
  - `frames []*callFrame`: Call stack entries holding return addresses, locals base, and program counters
  - `f *function`: Current function being executed 

  _Implementation and execution loop spans [internal/engine/interpreter/interpreter.go:137-152]() and main instruction dispatch loop [internal/engine/interpreter/interpreter.go:719-1644]()_

- The instruction dispatch uses a large `switch` over `unionOperation` kinds to simulate Wasm instructions:
  
  | Operation              | Purpose                          |
  |------------------------|---------------------------------|
  | `operationKindConstI32`| Push constant 32-bit integer    |
  | `operationKindAdd`     | Arithmetic addition              |
  | `operationKindCall`    | Direct function call             |
  | `operationKindCallIndirect` | Indirect function call (via table) |
  | `operationKindBr`      | Branch unconditional             |
  | `operationKindBrIf`    | Conditional branch               |
  | `operationKindLoad`    | Load from linear memory          |
  | `operationKindStore`   | Store into linear memory         |

### Platform Compatibility

- Interpreter runs on **all Go-supported platforms** without special native code support.
- No reliance on JIT, no executable memory, or assembly code generation.
- Ensures maximum portability and simplicity.
- Preferred when running on platforms that do not support native compilation.

Sources: [internal/engine/interpreter/interpreter.go:36-158](), [internal/engine/interpreter/interpreter.go:381-422](), [internal/engine/interpreter/interpreter.go:719-1644]()

---

## Compiler Engine (Wazevo)

The Wazevo compiler engine compiles Wasm modules into native machine code for high performance at the expense of limited platform support.

### Compiler Architecture

```mermaid
graph TB
    subgraph "Compilation Pipeline"
        Wasm["WebAssembly Module"]
        Frontend["frontend.Compiler<br/>(Wasm → SSA)"]
        SSA["SSA IR"]
        Optimize["SSA Optimization Passes"]
        Backend["backend.Compiler<br/>(SSA → Machine Code)"]
        MachineCode["Native Machine Code<br/>([]byte executable)"]
    end
    
    subgraph "Runtime Structures"
        CompiledModule["compiledModule"]
        ExecutableMemory["executable []byte<br/>(RX mprotect memory)"]
        FunctionOffsets["functionOffsets []int offset in executable"]
        ModuleContext["moduleContextOpaque"]
    end
    
    subgraph "Execution"
        CallEngineComp["wazevo.callEngine"]
        Stack["stack []byte<br/>(native stack memory)"]
        ExecCtx["executionContext"]
        EntryPoint["entrypoint() (assembly)"]
    end
    
    Wasm --> Frontend
    Frontend --> SSA
    SSA --> Optimize
    Optimize --> Backend
    Backend --> MachineCode
    
    MachineCode --> ExecutableMemory
    CompiledModule --> ExecutableMemory
    CompiledModule --> FunctionOffsets
    CompiledModule --> ModuleContext
    
    CallEngineComp --> Stack
    CallEngineComp --> ExecCtx
    CallEngineComp --> EntryPoint
    ExecutableMemory --> EntryPoint
```

**Diagram: Compiler Engine Architecture**

### Key Implementation Details

- **compiledModule**:
  - Contains the native machine code executable (`executable []byte`) mapped with RX permission.
  - `functionOffsets []int`: offsets for each function's entry in the native code.
  - `offsets wazevoapi.ModuleContextOffsetData`: defines layout offsets for module context fields.
  - `sourceMap`: mapping from machine code offsets back to Wasm source for debugging.
  - Supports experimental features like function listeners (instrumentation).  
  
  _See [internal/engine/wazevo/engine.go:89-115]()_

- **callEngine**:
  - Holds native stack as `[]byte` (with initial size ~10KB).
  - `stackTop uintptr`: pointer to aligned stack top used for function calls.
  - `executable *byte`: pointer to native machine code entrypoint.
  - `execCtx executionContext`: shared struct communicating function status and environment between Go and assembly.
  - Parent `moduleEngine` reference links to modulewide data.  
  
  _See [internal/engine/wazevo/call_engine.go:23-141]()_

- **executionContext**:
  - Core structure passed to assembly and native code managing:
    - Exit codes, stack pointers, frame pointers
    - Function call linkage (Go ↔ native)
    - Stack growth triggers
    - Exception/throw handler trampoline addresses
    - Register spill space, etc.  
  
  _Detailed in [internal/engine/wazevo/call_engine.go:71-139]()_

### Platform Requirements and Support

The compiler engine requires:
- Supported CPU architecture: **amd64** or **arm64**
- Supported OS: Linux, macOS (Darwin), Windows for amd64; Linux and macOS for arm64

| Platform | Support | Backend Implementation |
|----------|---------|------------------------|
| linux/amd64 | Supported | [internal/engine/wazevo/backend/isa/amd64]() |
| darwin/amd64 | Supported | Same as linux/amd64 |
| windows/amd64 | Supported | Same as linux/amd64 |
| linux/arm64 | Supported | [internal/engine/wazevo/backend/isa/arm64]() |
| darwin/arm64 | Supported | Same as linux/arm64 |
| others | Unsupported | Falls back to interpreter |

Platform availability is confirmed via `platform.CompilerSupported()` helper.

Sources: [internal/engine/wazevo/engine.go:79-103](), [internal/engine/wazevo/call_engine.go:22-94]().

---

## Platform Support and Engine Selection

### Automatic Engine Selection Flow

```mermaid
graph TD
    Start["Runtime Creation"]
    CheckConfig{"Is RuntimeConfig Compiler?"}
    CheckPlatform{"platform.CompilerSupported()?"}
    UseCompiler["Use wazevo.engine (Compiler Engine)"]
    UseInterpreter["Use interpreter.engine (Interpreter Engine)"]
    
    Start --> CheckConfig
    CheckConfig -->|"Yes"| CheckPlatform
    CheckConfig -->|"No"| UseInterpreter
    
    CheckPlatform -->|"true (amd64/arm64)"| UseCompiler
    CheckPlatform -->|"false (unsupported platform)"| UseInterpreter
```

**Diagram: Engine Selection Logic**

### User Configuration APIs

- **Compiler Mode**: `wazero.NewRuntimeConfigCompiler()`  
  Tries to use the compiler engine for speed, with fallback to interpreter if unsupported platform.  
  (Source: [internal/integration_test/engine/adhoc_test.go:80-88]())

- **Interpreter Mode**: `wazero.NewRuntimeConfigInterpreter()`  
  Always uses the interpreter engine, ensures maximum portability across all Go-supported platforms.  
  (Source: [internal/integration_test/engine/adhoc_test.go:88]())

---

## ModuleEngine Interface

The `ModuleEngine` interface abstracts a module instance's execution environment; it is implemented differently by each engine.

```mermaid
classDiagram
    class ModuleEngine {
        <<interface>>
        +NewFunction(index) api.Function
        +ResolveImportedFunction(index, descFunc, importedIndex, importedEngine)
        +ResolveImportedMemory(importedEngine)
        +LookupFunction(table, typeID, offset) (ModuleInstance, Index)
        +FunctionInstanceReference(index) Reference
        +DoneInstantiation()
        +OwnsGlobals() bool
        +GetGlobalValue(index) (lo, hi uint64)
        +SetGlobalValue(index, lo, hi)
        +MemoryGrown()
    }
    
    class interpreter_moduleEngine {
        -functions []function
        -parentEngine *engine
    }
    
    class wazevo_moduleEngine {
        -opaquePtr *byte
        -parent *compiledModule
        -module *ModuleInstance
        -opaque moduleContextOpaque
        -localFunctionInstances []*functionInstance
        -importedFunctions []importedFunction
    }
    
    ModuleEngine <|.. interpreter_moduleEngine
    ModuleEngine <|.. wazevo_moduleEngine
```

**Diagram: ModuleEngine Interface**

### Responsibilities

| Method                     | Description                                                                                          |
|----------------------------|----------------------------------------------------------------------------------------------------|
| `NewFunction`              | Returns an API function instance for a function index, usable to call functions in the module.     |
| `ResolveImportedFunction` | Links an imported function to its implementation in another module's engine during instantiation.   |
| `ResolveImportedMemory`   | Links imported memory references between modules.                                                  |
| `LookupFunction`          | Performs an indirect function call lookup through a table using a `typeID`.                         |
| `FunctionInstanceReference`| Returns a runtime `funcref` reference to a function instance (used for `ref.func` and tables).    |
| `DoneInstantiation`       | Finalizes the module instance setup after all imports are resolved.                                |
| `OwnsGlobals`             | Indicates if this engine is responsible for managing global variables (false for interpreter).      |
| `GetGlobalValue`          | Reads a global index's 64-bit or 128-bit low/high component value.                                  |
| `SetGlobalValue`          | Sets a global index's values (used in compiler engine for mutable globals).                         |
| `MemoryGrown`             | Hook called after linear memory grows to update internal pointers if needed.                        |

### Interpreter ModuleEngine

- Has a simple slice of `functions []function` representing all functions (imported + module-defined)  
- Each function points to a `compiledFunction` (bytecode)  
- Calls `callEngine` for runtime execution.  

_See [internal/engine/interpreter/interpreter.go:107-128]()_

### Compiler ModuleEngine (Wazevo)

- Maintains a carefully aligned and memory-mapped opaque **module context** (`moduleContextOpaque`)  
- Contains pointers and state needed by native code (memory, globals, tables, imported functions)  
- Maintains slices of `functionInstance` structs with function entrypoints  
- Has `opaquePtr *byte` pointer passed to assembly code for native call context  
- Resolves imports and manages instrumented listeners.  

The `moduleContextOpaque` memory layout includes pointers to:

- `*wasm.ModuleInstance`
- Local and imported memories and globals
- Imported functions and their instances
- Tables and tags
- Listener trampolines
- Data and element instances

_See [internal/engine/wazevo/module_engine.go:18-160]()_

---

## Performance Characteristics

### Execution Speed Comparison

| Engine      | Execution Method         | Typical Speedup (vs. interpreter baseline) |
|-------------|-------------------------|--------------------------------------------|
| Interpreter | Switch loop in Go        | 1x (baseline)                              |
| Compiler    | Native machine code      | 10x - 100x                                 |

### Compilation Overhead

| Aspect      | Interpreter                          | Compiler (Wazevo)               |
|-------------|------------------------------------|--------------------------------|
| Compilation | Fast, simple IR/codegen, no optimization | Slower, full SSA pipeline with optimization passes |
| Latency     | Milliseconds                       | Hundreds of milliseconds to seconds (large modules) |
| Main Use    | Quick startup, small modules       | Long-running, performance sensitive workloads |

### Memory Usage

- Interpreter: smaller memory footprint; bytecode stored as `[]unionOperation` (approx. 20 bytes per instruction)
- Compiler: larger footprints; holds RX memory pages with native code, plus debug info and metadata

### Concurrency and Caching

Both engines use **reference-counted maps** to cache compiled representations and share compiled code across module instances.

- Interpreter's `compiledFunctionsWithCount` wraps an array of compiled functions with a reference count  
- Compiler's `compiledModuleWithCount` wraps a compiled native module with a ref count  

These prevent redundant recompilation and allow safe concurrent instantiations.

Sources: [internal/engine/interpreter/interpreter.go:31-92](), [internal/engine/wazevo/engine.go:28-103](), [internal/engine/wazevo/engine.go:252-349]()

---

## Compilation and Instantiation Flow

### Overall Flow of Compilation and Execution

```mermaid
sequenceDiagram
    participant User
    participant Runtime
    participant Store
    participant Engine
    participant CompiledCode
    participant ModuleEngine
    participant CallEngine
    
    User->>Runtime: Instantiate(wasmBinary)
    Runtime->>Store: Instantiate(module, name)
    Store->>Engine: CompileModule(module, listeners, ensureTermination)
    
    alt Module Not Cached
        Engine->>Engine: Compile WebAssembly
        alt Interpreter
            Engine->>CompiledCode: Generate bytecode
        else Compiler
            Engine->>CompiledCode: Generate native code
        end
        Engine->>Engine: Cache compiled code (refCount = 1)
    else Module Cached
        Engine->>Engine: Increment refCount
    end
    
    Engine-->>Store: Compilation complete
    Store->>Engine: NewModuleEngine(module, instance)
    Engine->>ModuleEngine: Create with compiled code
    ModuleEngine-->>Store: ModuleEngine instance
    
    Store->>ModuleEngine: ResolveImportedFunction(...)
    Store->>ModuleEngine: ResolveImportedMemory(...)
    Store->>ModuleEngine: DoneInstantiation()
    Store-->>Runtime: ModuleInstance
    
    User->>Runtime: Call ExportedFunction("...")()
    Runtime->>ModuleEngine: NewFunction(index)
    ModuleEngine->>CallEngine: Create with executable pointer
    CallEngine-->>Runtime: api.Function
    
    User->>CallEngine: Call(ctx, params...)
    
    alt Interpreter
        CallEngine->>CallEngine: Execute bytecode loop
    else Compiler
        CallEngine->>CallEngine: Call assembly entrypoint
        CallEngine->>CompiledCode: Execute native machine code
    end
    
    CallEngine-->>User: results, error
```

**Diagram: Engine Compilation and Execution Flow**

### Phase Details

1. **Compilation Phase:**  
   - The `Engine.CompileModule()` method transforms the WebAssembly module into executable code (bytecode or native machine code).  
   - Compiled code is cached with reference counting.

2. **Instantiation Phase:**  
   - `Engine.NewModuleEngine()` creates a per-instance `ModuleEngine`, setting up the module's execution context.  
   - Imported functions, memories, and other imports are resolved.

3. **Execution Phase:**  
   - A `ModuleEngine.NewFunction()` call returns a callable function object (`callEngine`).  
   - Function calls dispatch to either interpreter bytecode execution loop or assembly native code.

Sources: [internal/wasm/store.go:311-412](), [internal/engine/interpreter/interpreter.go:380-448](), [internal/engine/wazevo/engine.go:133-178](), [internal/engine/wazevo/engine.go:216-381]()

---

## Summary

wazero adopts a dual-engine design to balance portability and performance:

| Engine           | Platform Support          | Performance       | Notes                                                                              |
|------------------|--------------------------|-------------------|------------------------------------------------------------------------------------|
| Interpreter      | All Go-supported platforms | Baseline (slow)   | Simple, portable, guaranteed consistent behavior; fallback engine                  |
| Compiler (Wazevo)| amd64 and arm64 on Linux, macOS, Windows | 10x-100x faster | Native code generation with full optimization, requiring platform support          |

Both engines share the same public interfaces (`Engine`, `ModuleEngine`, `api.Function`), enabling seamless runtime configuration and consistent semantics across platforms.

For production and performance-critical use cases on supported platforms, the compiler engine (Wazevo) is recommended. For maximum compatibility or cross-platform testing, the interpreter provides a reliable alternative.

---

# Sources

- internal/wasm/engine.go:10-83
- internal/engine/interpreter/interpreter.go:36-158, 107-128, 719-1644
- internal/engine/wazevo/engine.go:32-103, 89-115, 133-178, 216-381, 252-349
- internal/engine/wazevo/call_engine.go:22-141
- internal/engine/wazevo/module_engine.go:18-160
- internal/engine/wazevo/frontend/frontend.go:14-180
- internal/integration_test/engine/adhoc_test.go:80-88
- internal/platform/platform.go

---

# Page: Module Lifecycle

# Module Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/wasm.go](api/wasm.go)
- [experimental/checkpoint.go](experimental/checkpoint.go)
- [experimental/close.go](experimental/close.go)
- [experimental/close_test.go](experimental/close_test.go)
- [experimental/memory.go](experimental/memory.go)
- [experimental/wazerotest/wazerotest.go](experimental/wazerotest/wazerotest.go)
- [internal/engine/interpreter/interpreter.go](internal/engine/interpreter/interpreter.go)
- [internal/engine/interpreter/interpreter_test.go](internal/engine/interpreter/interpreter_test.go)
- [internal/integration_test/bench/hostfunc_bench_test.go](internal/integration_test/bench/hostfunc_bench_test.go)
- [internal/integration_test/fuzzcases/fuzzcases_test.go](internal/integration_test/fuzzcases/fuzzcases_test.go)
- [internal/wasm/binary/const_expr.go](internal/wasm/binary/const_expr.go)
- [internal/wasm/binary/const_expr_test.go](internal/wasm/binary/const_expr_test.go)
- [internal/wasm/binary/element.go](internal/wasm/binary/element.go)
- [internal/wasm/binary/element_test.go](internal/wasm/binary/element_test.go)
- [internal/wasm/counts.go](internal/wasm/counts.go)
- [internal/wasm/counts_test.go](internal/wasm/counts_test.go)
- [internal/wasm/engine.go](internal/wasm/engine.go)
- [internal/wasm/func_validation.go](internal/wasm/func_validation.go)
- [internal/wasm/func_validation_test.go](internal/wasm/func_validation_test.go)
- [internal/wasm/global.go](internal/wasm/global.go)
- [internal/wasm/host.go](internal/wasm/host.go)
- [internal/wasm/instruction.go](internal/wasm/instruction.go)
- [internal/wasm/memory.go](internal/wasm/memory.go)
- [internal/wasm/memory_test.go](internal/wasm/memory_test.go)
- [internal/wasm/module.go](internal/wasm/module.go)
- [internal/wasm/module_instance.go](internal/wasm/module_instance.go)
- [internal/wasm/module_instance_test.go](internal/wasm/module_instance_test.go)
- [internal/wasm/module_test.go](internal/wasm/module_test.go)
- [internal/wasm/store.go](internal/wasm/store.go)
- [internal/wasm/store_test.go](internal/wasm/store_test.go)
- [internal/wasm/table.go](internal/wasm/table.go)
- [internal/wasm/table_test.go](internal/wasm/table_test.go)

</details>



This page details the complete lifecycle of a WebAssembly module in wazero, from initial binary loading through validation, compilation, instantiation, execution, and final cleanup. Each phase involves specific code paths and state transitions that transform raw bytes into executable instances.

For information about compilation internals, see [Compilation Pipeline](#4.1). For memory-specific lifecycle details, see [Memory Management](#3.4). For the overall runtime architecture, see [Core Runtime](#3).

---

## Lifecycle Overview

A WebAssembly module progresses through six distinct phases in wazero:

```mermaid
stateDiagram-v2
    [*] --> Binary: Load .wasm bytes
    Binary --> Decoded: DecodeModule()
    Decoded --> Validated: Module.Validate()
    Validated --> Compiled: Engine.CompileModule()
    Compiled --> Instantiated: Store.Instantiate()
    Instantiated --> Executing: Function.Call()
    Executing --> Executing: Continue execution
    Executing --> Closed: Module.Close()
    Compiled --> Closed: CompiledModule.Close()
    Closed --> [*]
    
    note right of Decoded
        wasm.Module created
        Structure decoded
    end note
    
    note right of Compiled
        CompiledModule created
        Machine code generated
    end note
    
    note right of Instantiated
        ModuleInstance created
        Memory allocated
        Imports resolved
    end note
```

**Sources:** [internal/wasm/store.go:319-338](), [internal/wasm/module.go:22-188](), [runtime.go:229-276]() (implicit from context)

---

## Phase 1: Loading and Decoding

The lifecycle begins when binary WebAssembly bytes are provided to `Runtime.CompileModule` or `Runtime.Instantiate`. 

The binary decoder parses the bytes into an internal `wasm.Module` structure, organizing the binary sections into dedicated fields.

### Decoding Process

| Step | Component                | Action                                                              |
|-------|-------------------------|---------------------------------------------------------------------|
| 1    | `binaryformat.DecodeModule` | Parse binary sections (type, import, function, code, export, etc.) |
| 2    | Feature validation       | Validate the used WebAssembly features against enabled `CoreFeatures` |
| 3    | Structure creation       | Populate `Module` fields such as `TypeSection`, `FunctionSection`, etc. |
| 4    | Name section             | Extract debug names if present                                       |
| 5    | DWARF parsing            | Parse debug info if enabled (used for wasm stack traces)            |

The `Module` structure holds all decoded sections, including function types, imports, exports, memory definitions, globals, tables, data segments, element segments, start function index, and custom name information.

**Sources:** [internal/wasm/module.go:19-188](), [runtime.go:235-242]() (implied)

---

## Phase 2: Validation

Once decoded, the module is validated in detail by `Module.Validate()` to ensure the binary is safe and consistent for execution.

### Validation Stages

```mermaid
graph TB
    Start["Module.Validate()"] --> StartFunc["validateStartSection()"]
    StartFunc --> Imports["validateImports()"]
    Imports --> Globals["validateGlobals()"]
    Globals --> Memory["validateMemory()"]
    Memory --> Exports["validateExports()"]
    Exports --> Functions["validateFunctions()"]
    Functions --> Tables["validateTable()"]
    Tables --> DataCount["validateDataCountSection()"]
    DataCount --> Complete["Validation Complete"]
    
    Functions --> FuncLoop["For each function"]
    FuncLoop --> FuncValidate["validateFunction()"]
    FuncValidate --> FuncLoop
    
    style Start fill:#f9f9f9
    style Complete fill:#f9f9f9
```

### Key Validation Points

- **Start Function**: Must be valid and have void signature (`() -> ()`). [internal/wasm/module.go:307-321]()
- **Imports**: Verify module and import names, types indices correctness, and feature flags for mutability. [internal/wasm/module.go:478-499]()
- **Globals**: Check global counts, initialization expressions, and referencing only imported globals. [internal/wasm/module.go:323-338]()
- **Memory**: Validate memory existence if data segments are active, check memory limits. [internal/wasm/module.go:452-476]()
- **Functions**: Validate type references, index bounds, and individual function bytecode correctness. [internal/wasm/module.go:340-379]()
- **Exports**: Confirm export indexes and enforce feature flags for mutable globals. [internal/wasm/module.go:501-531]()

Function validation follows WebAssembly core rules to ensure stack integrity, type safety, and control structure correctness.

**Sources:** [internal/wasm/module.go:260-321](), [internal/wasm/module.go:478-531](), [internal/wasm/func_validation.go:20-36]()

---

## Phase 3: Compilation

Compilation transforms the validated `wasm.Module` into an executable `CompiledModule` specific to an engine (interpreter or compiler). This phase may be cached.

```mermaid
graph LR
    Module["wasm.Module<br/>(validated)"] --> AssignID["AssignModuleID()"]
    AssignID --> EngineCompile["Engine.CompileModule()"]
    EngineCompile --> TypeIDs["Store.GetFunctionTypeIDs()"]
    TypeIDs --> CompiledMod["compiledModule"]
    
    EngineCompile --> Interp["interpreter.CompileModule()"]
    EngineCompile --> Compiler["wazevo.CompileModule()"]
    
    Interp --> IR["Generate interpreter IR"]
    Compiler --> SSA["Generate SSA IR"]
    
    IR --> InterpCache["Cached by Interpreter engine"]
    SSA --> NativeCode["Native machine code"]
    NativeCode --> CompCache["Cached by Compiler engine"]
    
    style Module fill:#f9f9f9
    style CompiledMod fill:#f9f9f9
```

### Module ID Assignment

Each module is assigned a unique `ModuleID` hash, a SHA256 summary of:

- The WebAssembly binary bytes
- Enabled features in the runtime
- Function listeners attached
- Context termination config

This `ModuleID` serves as the key for caching compiled modules.

### Engine-Specific Compilation

**Interpreter Engine** `[internal/engine/interpreter/interpreter.go:43-105]()`  
- Compiles each function into an internal representation of interpreter operations.  
- Resolves branch labels and stores compiled instructions.  
- Functions are stored in the engine's `compiledFunctions` map keyed by module ID.

**Compiler Engine (Wazevo)** (not fully detailed here)  
- Generates SSA IR from WebAssembly bytecode.  
- Applies optimization passes, register allocation.  
- Emits native machine code in executable memory.  
- Native code and metadata cached per module ID.

### Function Type ID Resolution

`Store.GetFunctionTypeID` assigns a unique runtime ID to each function signature for efficient indirect call checking.

```go
id, err := store.GetFunctionTypeID(functionType)
```

The store maps `FunctionType.String()` to a unique `FunctionTypeID` number.

**Sources:** [internal/wasm/module.go:201-226](), [internal/wasm/store.go:627-660](), [internal/engine/interpreter/interpreter.go:43-105]()

---

## Phase 4: Instantiation

Instantiation creates a `ModuleInstance` from a compiled module, allocating required runtime resources and resolving imports.

```mermaid
sequenceDiagram
    participant R as Runtime
    participant S as Store
    participant MI as ModuleInstance
    participant E as Engine
    participant Imp as ImportedModules
    
    R->>S: Instantiate(module, name, sysCtx, typeIDs)
    S->>MI: Create ModuleInstance
    
    S->>E: NewModuleEngine(module, instance)
    E-->>S: ModuleEngine created
    
    S->>MI: resolveImports(module)
    MI->>Imp: lookup functions, globals, memory, tables
    Imp-->>MI: Imported References
    
    S->>MI: buildTables(module)
    S->>MI: buildGlobals(module)
    S->>MI: buildMemory(module)
    S->>MI: buildElementInstances(module)
    
    S->>MI: validateData(module)
    S->>MI: applyData(module)
    S->>MI: applyElements(module)
    
    S->>E: DoneInstantiation()
    
    alt start function defined
        S->>E: NewFunction(startIndex)
        S->>E: Call(ctx)
    end
    
    S->>S: registerModule(instance)
    S-->>R: ModuleInstance
```

### Instantiation Details

- **ModuleInstance Creation**  
  Created in [`Store.Instantiate()` internal/wasm/store.go:319-350]() including setting `ModuleName`, referencing `Store`, attaching type IDs, and system context.

- **Module Engine Creation**  
  Created by the Engine (`interpreter` or `compiler` engine) bound to this `ModuleInstance`. Reads compiled function metadata for execution [`internal/wasm/store.go:351-354`]()

- **Import Resolution**  
  The store resolves each import by matching requested module and export names. Functions, globals, memories, and tables are linked with exact type and limit checks. Errors occur on unresolved or mismatched imports. [`internal/wasm/store.go:414-516`]().

- **Table Instances**  
  Allocated for tables defined or imported, with reference counts to detect sharing. Tables track elements for reference types. [`internal/wasm/store.go:360-365`]()

- **Globals Initialization**  
  Init expressions are evaluated, letting globals hold runtime values, possibly referring to imported globals. Supports both immutable and mutable globals. [`internal/wasm/store.go:369`]()

- **Memory Instance Creation**  
  Allocated according to module’s memory definition; respects minimum, maximum and cap sizes, shared flag, and optional allocator. [`internal/wasm/store.go:370`]()

- **Element Instances**  
  Element segments produce `ElementInstance` holding references to functions or externs for table initialization and bulk operations. [`internal/wasm/store.go:389`]()

- **Data Initialization**  
  Copies active data segment contents into module memory at specified offsets, applying bounds checks. [`internal/wasm/store.go:392-394`]()

- **Tables Initialization**  
  Initializes tables with element segments' content, writing references at specified offsets. [`internal/wasm/store.go:396`]()

- **Engine Finalization**  
  Calls `ModuleEngine.DoneInstantiation()` to finalize module engine state. [`internal/wasm/store.go:398`]()

- **Start Function Execution**  
  If the module has a start function index, the engine executes it immediately, and propagates exit errors properly. [`internal/wasm/store.go:401-410`]()

- **Module Registration**  
  The instance is added to the store’s `nameToModule` map and doubly linked list for reverse cleanup ordering. [`internal/wasm/store.go:333-336`]()

**Sources:** [internal/wasm/store.go:319-412](), [internal/wasm/store.go:414-516]()

---

## Phase 5: Execution

Once instantiated, functions exported by the module can be called from Go code via `api.Function`.

```mermaid
graph TB
    subgraph "Function Call Flow"
        GetExport["Module.ExportedFunction(name)"] --> NewFunc["ModuleEngine.NewFunction(index)"]
        NewFunc --> Call["Function.Call(ctx, params...)"]
        
        Call --> InterpExec["Interpreter engine: instruction loop"]
        Call --> CompilerExec["Compiler engine: native execution"]
        
        InterpExec --> MemOps["Memory access"]
        InterpExec --> StackOps["Operand stack ops"]
        InterpExec --> ControlFlow["Control instructions"]
        InterpExec --> CallInstr["Calling nested functions"]
        
        CompilerExec --> NativeCall["Direct CPU execution"]
        
        CallInstr --> RecursiveCall["Recursive Function.Call calls"]
        RecursiveCall --> InterpExec
        
        InterpExec --> ReturnRes["Return results"]
        CompilerExec --> ReturnRes
        ReturnRes --> Caller["Caller receives results"]
    end
    
    style GetExport fill:#f9f9f9
    style Caller fill:#f9f9f9
```

### Function Invocation

- Obtained by `module.ExportedFunction(name)`, returning `api.Function` interface or `nil` if not exported. [api/wasm.go:152-161]()
- Called via `Call(ctx, params...)` or `CallWithStack(ctx, stack)`, the latter allowing optimized reuse of operand stacks. [api/wasm.go:329-369]()

### Execution Context

- **Interpreter Mode** uses a `callEngine` which handles:
  - Operand stack (`[]uint64`)
  - Call frames stack (`[]*callFrame`)
  - Instruction dispatch loop based on `operationKind`  
  [internal/engine/interpreter/interpreter.go:563-628]()

- **Compiler Mode** executes native machine instructions:
  - Uses `executionContext` to manage Go-native transitions
  - Runs machine code directly on the CPU
  - Handles stack and register state in native code  
  (details in Wazevo-related packages; see compilation overview)

### Context Termination Support

When configured with `RuntimeConfig.WithCloseOnContextDone(true)`, wazero monitors the Go context associated with execution:

- Stops executing if context is canceled or times out
- Returns a `sys.ExitError` to indicate premature termination
- Modules are closed automatically to release resources

**Sources:** [api/wasm.go:152-161](), [internal/engine/interpreter/interpreter.go:563-628](), [internal/engine/interpreter/interpreter.go:719-1657]()

---

## Phase 6: Cleanup

Modules can be explicitly closed or cleaned up automatically when the runtime closes.

```mermaid
graph TB
    subgraph "Module Close"
        CloseCall["Module.Close(ctx)"] --> CloseWithExit["Module.CloseWithExitCode(ctx, 0)"]
        DirectExit["Module.CloseWithExitCode(ctx, code)"] --> CloseWithExit
        
        CloseWithExit --> CheckClosed["Check Closed atomic flag"]
        CheckClosed --> AlreadyClosed["Already closed?"]
        AlreadyClosed -->|Yes| ReturnEarly["Return previous exit code"]
        AlreadyClosed -->|No| SetClosed["Set Closed atomic.Uint64 flag"]
        
        SetClosed --> CloseEngine["ModuleEngine.Close()"]
        SetClosed --> CloseSys["Sys.FS().Close()"]
        SetClosed --> CloseCode["CodeCloser.Close()"]
        SetClosed --> Notify["CloseNotifier.CloseNotify()"]
        
        CloseEngine --> RemoveFromStore["Remove from Store.nameToModule"]
        RemoveFromStore --> UnlinkList["Unlink from Store.moduleList"]
    end
    
    subgraph "Store Close"
        StoreClose["Store.CloseWithExitCode(ctx, code)"] --> CloseAllModules["Close modules in reverse order"]
        CloseAllModules --> ClearStore["Clear Store.nameToModule and Store.moduleList"]
        ClearStore --> ClearTypeIDs["Clear Store.typeIDs"]
    end
    
    style CloseCall fill:#f9f9f9
    style StoreClose fill:#f9f9f9
```

### Module Close

- `Module.Close(ctx)` calls `CloseWithExitCode(ctx, 0)` internally. [`internal/wasm/module_instance.go:155-184`]()

- `CloseWithExitCode(ctx, exitCode)` follows:

  1. Check and set closed state atomically (`Closed` uint64) to avoid double-close race. [`internal/wasm/module_instance.go:186-263`]()

  2. Release resources:

     - Call `ModuleEngine.Close(ctx)` to release engine resources.

     - Close file descriptors via `Sys.FS().Close(ctx)` if applicable.

     - Release compiled code references via `CodeCloser.Close(ctx)`.

     - Invoke any registered `CloseNotifier` hooks.

  3. Remove the module instance from the store’s name registry and doubly linked module list.

  4. Possibly shrink the module map if it grown large.

### Store Close

- `Store.CloseWithExitCode(ctx, code)` closes all instantiated modules in reverse order. [internal/wasm/store.go:663-679]()

- Iterates module linked list backwards, calling `closeWithExitCode` on each module.

- Clears all internal maps and lists to release state and prevent leaks.

### Concurrency and Safety

- The atomic `Closed` field in `ModuleInstance` guarantees safe repeated closes.

- It is safe to close modules during active execution or from host function calls.

- Errors during close are aggregated but cleanup continues to maximize resource release.

**Sources:** [internal/wasm/module_instance.go:155-263](), [internal/wasm/store.go:663-679]()

---

## Lifecycle State Tracking

`ModuleInstance` holds key internal state for lifecycle management.

### Closed State Atomic Flag

- Field: `ModuleInstance.Closed` (type `atomic.Uint64`)

- Encoding (uint64):

  ```
  Lower 32 bits: Flags (e.g. closedType flags)
  Upper 32 bits: Exit code (uint32)
  ```

- Checked via `IsClosed()`, updated atomically to prevent race conditions.

- Used to propagate exit status consistently.

**Sources:** [internal/wasm/store.go:110-130]()

### Module Registry

The `Store` tracks modules using:

- `nameToModule` map from module name to `ModuleInstance` (with locking).

- Doubly linked list `moduleList` referencing `ModuleInstance.prev` and `next` fields to maintain reverse instantiation order.

- Used for import resolution, execution, and orderly cleanup.

**Sources:** [internal/wasm/store.go:37-65]()

---

## Lifecycle Error Scenarios

### During Decoding and Validation

- Invalid magic number or binary header

- Malformed LEB128 encodings or invalid UTF-8 strings

- Exceeding module limits (functions, globals, memory)

- Disabled or unknown features usage

- Invalid symbol resolutions and index out of bounds

### During Instantiation

- Missing or mismatched imports (function, memory, globals, tables)

- Memory allocation or table initialization failure

- Out of bounds offsets when copying data segments or element segments

- Start function traps or exits prematurely

- Context deadline exceeded or cancellation during start

### During Execution

- Trap errors such as out-of-bounds memory access, integer overflow, division by zero, unreachable code

- Indirect call signature mismatches

- Stack overflow (call depth over 2000)

- Memory or table grow failures

- Context cancellation or timeout interruption

### During Close

- Multiple closes race handled by atomic flag

- Errors aggregated while ensuring maximum cleanup

**Sources:** [internal/wasm/module.go:260-305](), [internal/wasm/store.go:319-412](), [internal/engine/interpreter/interpreter.go:563-628]()

---

## Lifecycle and Caching

### Compilation Cache

- The key is the module `ModuleID` (SHA256 hash) reflecting binary plus configuration.

- Cached compiled modules are shared among multiple instantiations of the same module binary.

- Cached compiled modules are reference counted; released only when no instances require them.

- Using `CompilationCache` improves performance by avoiding redundant recompilation across runtime instances.

### Engine-Specific Caches

- **Interpreter Engine** caches compiled function IR arrays keyed by module ID with reference counting. [internal/engine/interpreter/interpreter.go:39-105]()

- **Compiler Engine (Wazevo)** caches generated native machine code keyed by module ID.

**Sources:** [internal/wasm/module.go:201-219](), [internal/engine/interpreter/interpreter.go:39-105]()

---

## Summary

The WebAssembly module lifecycle in wazero comprises six well-separated phases:

1. **Loading/Decoding:** Raw binary bytes parsed into `wasm.Module`.

2. **Validation:** Verified for safety, correctness, conformance.

3. **Compilation:** `wasm.Module` compiled into engine-specific `CompiledModule`.

4. **Instantiation:** `CompiledModule` becomes a `ModuleInstance`, with resources allocated and imports resolved.

5. **Execution:** Exported functions called via `ModuleEngine`, executing WebAssembly bytecode or native code.

6. **Cleanup:** Modules closed explicitly or with runtime shutdown, releasing resources safely.

This architecture encapsulates clear interfaces (`Store`, `Engine`, `ModuleInstance`, `Module`) enabling caching, concurrency management, and safe lifecycle transitions. Atomic flags and maps ensure resource integrity and safe cleanup even under concurrent workloads.

**Sources:** [internal/wasm/store.go](), [internal/wasm/module.go](), [internal/engine/interpreter/interpreter.go](), [api/wasm.go]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/features.go](api/features.go)
- [api/wasm.go](api/wasm.go)
- [experimental/checkpoint.go](experimental/checkpoint.go)
- [experimental/close.go](experimental/close.go)
- [experimental/close_test.go](experimental/close_test.go)
- [experimental/features.go](experimental/features.go)
- [experimental/features_example_test.go](experimental/features_example_test.go)
- [experimental/memory.go](experimental/memory.go)
- [experimental/testdata/memory.wasm](experimental/testdata/memory.wasm)
- [experimental/testdata/pthread.c](experimental/testdata/pthread.c)
- [experimental/testdata/pthread.wasm](experimental/testdata/pthread.wasm)
- [experimental/wazerotest/wazerotest.go](experimental/wazerotest/wazerotest.go)
- [internal/integration_test/engine/tailcall_test.go](internal/integration_test/engine/tailcall_test.go)
- [internal/integration_test/engine/threads_test.go](internal/integration_test/engine/threads_test.go)
- [internal/integration_test/fuzz/wazerolib/extern.go](internal/integration_test/fuzz/wazerolib/extern.go)
- [internal/integration_test/spectest/extended-const/spec_test.go](internal/integration_test/spectest/extended-const/spec_test.go)
- [internal/integration_test/spectest/extended-const/testdata/data.0.wasm](internal/integration_test/spectest/extended-const/testdata/data.0.wasm)
- [internal/integration_test/spectest/threads/spec_test.go](internal/integration_test/spectest/threads/spec_test.go)
- [internal/wasm/binary/decoder.go](internal/wasm/binary/decoder.go)
- [internal/wasm/binary/decoder_test.go](internal/wasm/binary/decoder_test.go)
- [internal/wasm/binary/import.go](internal/wasm/binary/import.go)
- [internal/wasm/binary/memory.go](internal/wasm/binary/memory.go)
- [internal/wasm/binary/memory_test.go](internal/wasm/binary/memory_test.go)
- [internal/wasm/binary/section.go](internal/wasm/binary/section.go)
- [internal/wasm/binary/section_test.go](internal/wasm/binary/section_test.go)
- [internal/wasm/memory.go](internal/wasm/memory.go)
- [internal/wasm/memory_test.go](internal/wasm/memory_test.go)
- [internal/wasm/module_instance.go](internal/wasm/module_instance.go)
- [internal/wasm/module_instance_test.go](internal/wasm/module_instance_test.go)

</details>



## Purpose and Scope

This document explains how wazero implements WebAssembly linear memory, covering memory instances, page-based allocation, growth operations, data segment initialization, and shared memory with atomic operations. For details on memory configuration options such as limits and capacity settings, see [Configuration](#memory-configuration). For WASI filesystem operations interacting with memory, refer to [Filesystem Operations](#filesystem-operations).

---

## Memory Instance Architecture

WebAssembly linear memory is represented by the `MemoryInstance` struct, implementing the `api.Memory` interface. It exposes a contiguous byte buffer accessible by both WebAssembly code and host functions. Each WebAssembly store may have up to one memory instance, with properties like minimum, capacity, and maximum page counts, as well as support for shared memory.

```mermaid
graph TB
    subgraph "ModuleInstance"
        MI[ModuleInstance]
        MI_Mem["*MemoryInstance"]
        MI_Engine["ModuleEngine ownerModuleEngine"]
    end

    subgraph "MemoryInstance"
        Mem[MemoryInstance]
        Buffer["Buffer []byte"]
        MinPages["Min uint32"]
        CapPages["Cap uint32"]
        MaxPages["Max uint32"]
        Shared["Shared bool"]
        Mux["Mux sync.Mutex"]
        Waiters["waiters sync.Map"]
        ExpBuffer["expBuffer experimental.LinearMemory"]
        OwnerEngine["ownerModuleEngine ModuleEngine"]
    end

    subgraph "Memory Section (WASM Definition)"
        MemSec["Memory struct"]
        SecMin["Min uint32"]
        SecCap["Cap uint32"]
        SecMax["Max uint32"]
        SecShared["IsShared bool"]
    end

    MI --> MI_Mem
    MI_Mem --> Mem
    MI --> MI_Engine

    Mem --> Buffer
    Mem --> MinPages
    Mem --> CapPages
    Mem --> MaxPages
    Mem --> Shared
    Mem --> Mux
    Mem --> Waiters
    Mem --> ExpBuffer
    Mem --> OwnerEngine

    MemSec --> SecMin
    MemSec --> SecCap
    MemSec --> SecMax
    MemSec --> SecShared

    MemSec -.instantiates.-> Mem
```

The `MemoryInstance` struct holds the actual linear memory buffer for the module, as well as size information in pages. It also keeps synchronization primitives (`Mux` and `waiters`) to coordinate atomic operations and growth, especially for the WebAssembly threads proposal allowing shared memory across threads.

**Sources:** [internal/wasm/memory.go:40-67](), [internal/wasm/store.go:67-131]()

---

## Memory Pages and Constants

Wasm linear memory is organized into pages, each fixed at 64KiB (`65536` bytes). The key constants used are:

| Constant             | Value          | Description                                  |
|---------------------|----------------|----------------------------------------------|
| `MemoryPageSize`       | 65536 (2^16)   | Size of one WebAssembly memory page in bytes |
| `MemoryPageSizeInBits` | 16             | Number of bits to shift for page-byte conversion |
| `MemoryLimitPages`     | 65536 (2^16)   | Maximum number of pages (allowing 4GiB max)    |

Conversion functions:

- `MemoryPagesToBytesNum(pages uint32) uint64` converts pages to bytes via `(pages << 16)`
- `memoryBytesNumToPages(bytes uint64) uint32` converts bytes to pages via `(bytes >> 16)`

```mermaid
graph LR
    Pages[Pages] -->|MemoryPagesToBytesNum: pages << 16| Bytes[Bytes]
    Bytes -->|memoryBytesNumToPages: bytes >> 16| Pages
```

**Sources:** [internal/wasm/memory.go:20-30](), [internal/wasm/memory.go:224-330]()

---

## Memory Allocation Strategies

When instantiating memory, wazero chooses one of three allocation strategies depending on the runtime configuration and memory properties:

```mermaid
graph TB
    NewMem["NewMemoryInstance(memSec, allocator, engine)"]
    HasAllocator{Custom MemoryAllocator?}

    HasAllocator -->|Yes| CustomAlloc["Call allocator.Allocate(capBytes, maxBytes)"]
    HasAllocator -->|No| IsShared{Is Shared Memory?}

    IsShared -->|Yes| SharedAlloc["Allocate fixed buffer: make([]byte, minBytes, maxBytes)"]
    IsShared -->|No| DynamicAlloc["Allocate dynamic buffer: make([]byte, minBytes, capBytes)"]

    SharedAlloc --> Buffer["Buffer []byte"]
    DynamicAlloc --> Buffer
    CustomAlloc --> Buffer
```

### Strategy Details

1. **Custom Allocator** (`experimental.MemoryAllocator` provided):

   - Delegates allocation responsibility to the provided allocator.
   - Calls `allocator.Allocate(capBytes, maxBytes)` once to create `expBuffer`.
   - The initial buffer is obtained via `expBuffer.Reallocate(minBytes)`.
   - Growth calls use `expBuffer.Reallocate(newSize)` to potentially grow with more control.

2. **Shared Memory Allocation** (`memSec.IsShared == true`):

   - Since addresses must remain fixed for atomic operations, wazero allocates a fixed buffer of max size upfront: `make([]byte, minBytes, maxBytes)`
   - The slice's underlying array address must never change; wazero panics if it relocates during growth.
   - This approach leverages Go's runtime behavior where large allocations use mmap and only consume physical memory when touched.
   - Growth updates the visible length atomically to ensure thread safety.

3. **Dynamic Allocation** (default for non-shared):

   - Allocates a slice with length `minBytes` and capacity `capBytes`, allowing the buffer to grow dynamically.
   - Growth may trigger `append()` and change the underlying array address, which is acceptable for non-shared memory.
   - The capacity and length correspond to pages converted to bytes.

**Sources:** [internal/wasm/memory.go:69-104]()

---

## Memory Read and Write Operations

`MemoryInstance` implements `api.Memory` and exposes type-safe, bounds-checked read and write operations for WASM data types:

```mermaid
graph TB
    subgraph Reads
        RByte["ReadByte(offset) (byte, bool)"]
        RUint16["ReadUint16Le(offset) (uint16, bool)"]
        RUint32["ReadUint32Le(offset) (uint32, bool)"]
        RUint64["ReadUint64Le(offset) (uint64, bool)"]
        RFloat32["ReadFloat32Le(offset) (float32, bool)"]
        RFloat64["ReadFloat64Le(offset) (float64, bool)"]
        RSlice["Read(offset, byteCount) ([]byte, bool)"]
    end

    subgraph Writes
        WByte["WriteByte(offset, v) bool"]
        WUint16["WriteUint16Le(offset, v) bool"]
        WUint32["WriteUint32Le(offset, v) bool"]
        WUint64["WriteUint64Le(offset, v) bool"]
        WFloat32["WriteFloat32Le(offset, v) bool"]
        WFloat64["WriteFloat64Le(offset, v) bool"]
        WSlice["Write(offset, val) bool"]
        WString["WriteString(offset, val) bool"]
    end

    RByte --> HasSize
    RUint32 --> HasSize
    RUint64 --> HasSize
    RSlice --> HasSize

    WByte --> HasSize
    WUint32 --> HasSize
    WUint64 --> HasSize
    WSlice --> HasSize

    subgraph HasSize ["Bounds Checking: hasSize(offset, byteCount)"]
    end
```

All memory accesses perform bounds checks before reading or writing, preventing panics and returning a boolean for success or failure.

Example bounds check implementation:

```go
func (m *MemoryInstance) hasSize(offset uint32, byteCount uint64) bool {
    return uint64(offset)+byteCount <= uint64(len(m.Buffer))
}
```

Reads and writes use little-endian encoding per WebAssembly specification.

**Sources:** [internal/wasm/memory.go:116-223](), [internal/wasm/memory.go:332-375]()

---

## Memory Growth

The `Grow(delta uint32) (uint32, bool)` method implements the WASM `memory.grow` instruction semantics:

```mermaid
graph TB
    Start["Grow(delta uint32)"] --> IsShared{Shared Memory?}
    IsShared -->|Yes| LockMux["Acquire Mux.Lock()"]
    LockMux --> CheckDelta

    IsShared -->|No| CheckDelta
    CheckDelta{Is delta==0?} -->|Yes| ReturnCurrent["Return current pages, true"]
    CheckDelta -->|No| CheckMax

    CheckMax{current+delta <= Max?} -->|No| ReturnFail["Return 0, false (failure)"]
    CheckMax -->|Yes| HasExpBuffer{Has expBuffer?}

    HasExpBuffer -->|Yes| ReAllocate["Call expBuffer.Reallocate(newSize)"]
    ReAllocate --> CheckNil

    CheckNil{result nil?} -->|Yes| ReturnFail
    CheckNil -->|No| AtomicallyUpdateLen["Atomically update Buffer slice length if shared"]
    AtomicallyUpdateLen --> NotifyEngine

    HasExpBuffer -->|No| NeedMoreCapacity{newPages > Cap?}

    NeedMoreCapacity -->|Yes| AppendBytes["Grow with append(newBytes) and update Cap"]
    AppendBytes --> NotifyEngine

    NeedMoreCapacity -->|No| SliceExtend["Extend slice length Buffer = Buffer[:newBytes]"]
    SliceExtend --> NotifyEngine

    NotifyEngine --> OwnerEngine.MemoryGrown()
    OwnerEngine.MemoryGrown() --> ReturnSuccess["Return oldPages, true"]
```

Growth process overview:

- No-op if delta is zero (return current pages).
- Fail if new page count exceeds maximum allowed.
- If a custom allocator (`expBuffer`) exists, use it to reallocate the buffer.
- If no custom allocator:
  - If new page count exceeds capacity, grow buffer using `append()` and update capacity.
  - Else extend the slice length.
- For shared memory, length update uses atomic store to avoid races.
- Notify owning module engine of memory growth via `MemoryGrown()`.

The notification allows the engine to update internal metadata/cache (e.g., pointers to memory buffer) for efficient execution.

**Sources:** [internal/wasm/memory.go:229-281](), [internal/wasm/store_test.go:34-115]()

---

## Shared Memory and Atomic Operations

The WebAssembly threads proposal enables shared memory across threads with atomic wait and notify instructions.

```mermaid
graph TB
    Shared["Shared = true"] --> FixedBuffer["Fixed Buffer Address (no relocation)"]
    Shared --> AtomicLen["Atomic length updates on Grow"]

    Shared --> MuxLock["Mux sync.Mutex protects:"]
    MuxLock --> GrowOps["- Grow operations"]
    MuxLock --> AtomicInstr["- Atomic instructions (interpreter)"]

    subgraph WaitersMechanism
        WaitersMap["waiters sync.Map<offset, *waiters>"]
        WaitersList["Each waiters.l *list.List of chan struct{} guards"]
        Wait32["Wait32(offset, exp, timeout)"]
        Wait64["Wait64(offset, exp, timeout)"]
        Notify["Notify(offset, count)"]
    end

    Shared --> WaitersMap
    WaitersMap --> WaitersList
    Wait32 --> WaitersMap
    Wait64 --> WaitersMap
    Notify --> WaitersMap
```

### Shared Memory Allocation

Shared memories allocate the buffer upfront at maximum capacity (`make([]byte, minBytes, maxBytes)`) to ensure the backing address never moves. This stability is crucial for atomic wait/notify and other atomic memory operations across threads.

The runtime panics if relocation occurs on growth:

```go
if unsafe.SliceData(buffer) != unsafe.SliceData(m.Buffer) {
    panic("shared memory cannot move, this is a bug in the memory allocator")
}
```

### Atomic Wait/Notify Implementation

- `Wait32` and `Wait64` implement suspending the current goroutine if the memory at the offset equals an expected value, with an optional timeout.
- `Notify` wakes waiting goroutines on a specified offset up to a count limit.
- Each offset maps to a `waiters` struct containing a mutex and a linked list of waiting goroutines.
- The waiter list supports efficient enqueue/dequeue and safeguards against spurious notifications with explicit waiter channels.

**Sources:** [internal/wasm/memory.go:54-67](), [internal/wasm/memory.go:376-476]()

---

## Data Segments

Data segments provide the initial contents for linear memory during module instantiation. They can be **active** (copied immediately at a computed offset) or **passive** (used later via instructions).

```mermaid
graph TB
    DataSeg["DataSegment"]
    OffsetExpr["OffsetExpression (Opcode + Data)"]
    InitBytes["Init []byte"]
    PassiveFlag["passive mode flag (bool)"]

    DataSeg --> OffsetExpr
    DataSeg --> InitBytes
    DataSeg --> PassiveFlag

    subgraph ValidationPhase
        Validate["validateData()"]
        OffsetExpr --> ConstExpr["executeConstExpressionI32()"]
        Validate --> SuccessOrError["Check offset + len(Init) <= Memory size"]
    end

    subgraph ApplicationPhase
        Apply["applyData()"]
        Apply --> CopyInit["Copy Init bytes into Memory.Buffer at offset (if active)"]
        Apply --> StoreData["Store passive segments in ModuleInstance.DataInstances"]
    end

    DataSeg -.validation.-> ValidationPhase
    DataSeg -.application.-> ApplicationPhase
```

### Validation and Application Phases

- **Validation**: Pre-reference-types WASM requires validating offset expressions and memory bounds before any modification.
- **Application**: Actually copies data to memory buffer for active segments or stores passive segments for runtime use.

### Offset Expression Evaluation

Offset expressions are evaluated as constants by:

- `OpcodeI32Const`: immediate integer constant
- `OpcodeGlobalGet`: gets an immutable imported global's value

```go
func executeConstExpressionI32(importedGlobals []*GlobalInstance, expr *ConstantExpression) int32 {
	switch expr.Opcode {
	case OpcodeI32Const:
		ret, _, _ = leb128.LoadInt32(expr.Data)
	case OpcodeGlobalGet:
		id, _, _ := leb128.LoadUint32(expr.Data)
		ret = int32(importedGlobals[id].Val)
	}
	return ret
}
```

**Sources:** [internal/wasm/store.go:253-286](), [internal/wasm/store.go:534-548]()

---

## Memory Configuration

Memory management behavior is refined via runtime and module configuration:

```mermaid
graph TB
    RuntimeConfig["RuntimeConfig"]
    LimitPages["memoryLimitPages uint32\n(default: 65536)"]
    CapFromMax["memoryCapacityFromMax bool\n(default: false)"]

    Instantiate["Store.Instantiate()"]
    GetAllocator["Get memory allocator from context\n(expctxkeys.MemoryAllocatorKey)"]
    BuildMemory["buildMemory(module, allocator)"]
    NewMemory["NewMemoryInstance()"]

    LimitPages --> BuildMemory
    CapFromMax --> BuildMemory
    GetAllocator --> BuildMemory
    BuildMemory --> NewMemory
```

- `WithMemoryLimitPages(pages uint32)`: overrides the maximum pages permitted for all memories (default 65536 = 4GB).
- `WithMemoryCapacityFromMax(true)`: configures initial capacity as maximum pages (instead of minimum), pre-allocating all memory space.
- Providing a custom allocator via context key `expctxkeys.MemoryAllocatorKey` lets a user supply a specialized allocator for memory.

### Memory Limit Pages

- Enforced at module validation and instantiation.
- Useful for sandboxing environments with strict memory budgets.
- Default is 65,536 pages (4 GiB).

Example:
```go
config := wazero.NewRuntimeConfig().WithMemoryLimitPages(2) // Limit to 128KiB (2 pages)
```

### Memory Capacity from Max

- If enabled (`WithMemoryCapacityFromMax(true)`), the backing array capacity is set to max pages instead of min.
- This can avoid reallocations and realloc races for long-running modules with predictable memory growth.

Example:
```go
config := wazero.NewRuntimeConfig().WithMemoryCapacityFromMax(true)
```

Note: If the module omits specifying max pages, this allocates up to the runtime limit.

**Sources:** [config.go:54-78](), [internal/wasm/store.go:360-378](), [internal/wasm/memory.go:69-104]()

---

## Summary Table

| Aspect                      | Code Entity / Function               | Description                              |
|-----------------------------|------------------------------------|------------------------------------------|
| MemoryInstance representation | `wasm.MemoryInstance`               | Linear memory buffer and metadata        |
| Memory page size constants   | `MemoryPageSize`, `MemoryLimitPages` | Defines limits and unit of memory pages  |
| Memory allocation initialization | `NewMemoryInstance()`                 | Allocates memory buffer based on config  |
| Memory growth implementation | `MemoryInstance.Grow()`             | Implements wasm `memory.grow` instruction |
| Memory read/write accesses   | `ReadByte()`, `WriteUint32Le()`, etc. | Type-safe read/write with bounds checking |
| Shared memory synchronization| `waiters` struct, atomic wait/notify | Enables thread-safe shared memory support |
| Data segment initialization | `store.applyData()`, `executeConstExpressionI32()` | Memory initialization during module instantiation |
| Memory configuration           | Config methods and context keys      | Control memory limits, initial capacity, and custom allocators |

---

This architecture and implementation enable wazero to precisely conform to the WebAssembly specification for linear memory semantics while supporting advanced features like shared memory and atomic operations, with flexibility for custom memory allocators and configurable resource limits.

---

**Sources:**  
- internal/wasm/memory.go:20-104, 116-281, 332-476  
- internal/wasm/store.go:67-131, 253-286, 360-378, 534-548  
- config.go:54-78  
- experimental/memory.go:9-53

---

# Page: Wazevo Compiler

# Wazevo Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/backend_test.go](internal/engine/wazevo/backend/backend_test.go)
- [internal/engine/wazevo/backend/isa/arm64/instr.go](internal/engine/wazevo/backend/isa/arm64/instr.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr.go](internal/engine/wazevo/backend/isa/arm64/lower_instr.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/frontend_test.go](internal/engine/wazevo/frontend/frontend_test.go)
- [internal/engine/wazevo/frontend/lower.go](internal/engine/wazevo/frontend/lower.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/ssa/instructions.go](internal/engine/wazevo/ssa/instructions.go)
- [internal/engine/wazevo/testcases/testcases.go](internal/engine/wazevo/testcases/testcases.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)

</details>



## Purpose and Scope

The Wazevo compiler is wazero's high-performance ahead-of-time (AOT) compilation engine that translates WebAssembly (Wasm) bytecode into native machine code targeting ARM64 and AMD64 architectures. This page presents an architectural overview of Wazevo, including its major components, compilation stages, and its integration with the wazero runtime system.

Wazevo achieves significant speedups over interpretation by using a multi-stage compilation model: WebAssembly bytecode is lowered to a Static Single Assignment (SSA) intermediate representation, optimized through various passes, then transformed into architecture-specific machine instructions with register allocation and finally encoded into executable memory.

For detailed exploration of individual compilation stages and backend implementations, consult the respective child pages such as [Compilation Pipeline](#4.1) and [ARM64 Backend](#4.5).

Sources: [internal/engine/wazevo/engine.go:1-131](), [internal/engine/wazevo/frontend/lower.go:17-177](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:19-124]()

---

## Architecture Overview

The Wazevo compiler and runtime system are composed of distinct layers that separate concerns such as runtime management, compilation, and architecture-specific machine code generation. The following diagram outlines the core components and their relationships:

```mermaid
graph TB
    subgraph "Runtime Layer"
        Engine["engine<br/>(wazevo.engine)"]
        Store["wasm.Store<br/>(module registry)"]
    end
    
    subgraph "Compiled Module"
        CompiledModule["compiledModule<br/>(wazevo.compiledModule)"]
        Executables["executables<br/>(machine code + metadata)"]
        FunctionOffsets["functionOffsets []int"]
        SourceMap["sourceMap<br/>(debug info)"]
    end
    
    subgraph "Compilation Components"
        Frontend["frontend.Compiler<br/>(Wasm → SSA)"]
        SSABuilder["ssa.Builder<br/>(IR construction)"]
        Backend["backend.Compiler<br/>(SSA → Machine)"]
        Machine["backend.Machine<br/>(ISA-specific)"]
    end
    
    subgraph "Machine Implementations"
        ARM64["arm64.machine"]
        AMD64["amd64.machine"]
    end
    
    subgraph "Instance Layer"
        ModuleEngine["moduleEngine<br/>(wazevo.moduleEngine)"]
        CallEngine["callEngine<br/>(wazevo.callEngine)"]
        ExecCtx["executionContext<br/>(wazevoapi.ExecutionContext)"]
    end
    
    Engine --> CompiledModule
    CompiledModule --> Executables
    CompiledModule --> FunctionOffsets
    CompiledModule --> SourceMap
    
    Engine --> Frontend
    Frontend --> SSABuilder
    Engine --> Backend
    Backend --> Machine
    
    Machine --> ARM64
    Machine --> AMD64
    
    Store --> ModuleEngine
    ModuleEngine --> CompiledModule
    ModuleEngine --> CallEngine
    CallEngine --> ExecCtx
    CallEngine --> Executables
    
    style Engine fill:#e1f5ff
    style CompiledModule fill:#c8e6c9
    style Frontend fill:#fff4e1
    style CallEngine fill:#ffe1e1
```

### Layered Breakdown

| Layer                  | Key Types                                 | Responsibilities                                     |
|------------------------|-------------------------------------------|----------------------------------------------------|
| **Engine Layer**       | `engine`, `compiledModule`                 | Module compilation, caching, lifecycle management  |
| **Compilation Layer**  | `frontend.Compiler`, `ssa.Builder`, `backend.Compiler`, `backend.Machine` | Multi-stage compilation from Wasm to machine code |
| **ISA Backends**       | `arm64.machine`, `amd64.machine`           | Architecture-specific instruction selection & encoding |
| **Execution Layer**    | `moduleEngine`, `callEngine`, `executionContext` | Running compiled code, stack handling, host interop |

This modular architecture enables clean separation between platform-agnostic compilation logic and ISA-specific lowering, while tightly integrating with the runtime and instance layers for function execution.

Sources: [internal/engine/wazevo/engine.go:27-103](), [internal/engine/wazevo/module_engine.go:13-43](), [internal/engine/wazevo/call_engine.go:20-52]()

---

## Compilation Flow

The compilation process from Wasm bytecode to native executable involves several stages as illustrated below:

```mermaid
graph LR
    subgraph "Input"
        WasmModule["wasm.Module<br/>(validated Wasm bytecode)"]
    end
    
    subgraph "Stage 1: Frontend"
        FrontendInit["frontend.Compiler.Init()"]
        LowerToSSA["frontend.Compiler.LowerToSSA()"]
        SSAOutput["ssa.Builder<br/>(SSA IR)"]
    end
    
    subgraph "Stage 2: Optimization"
        RunPasses["ssa.Builder.RunPasses()"]
        DCE["Dead Code Elimination"]
        PHI["Redundant PHI Removal"]
        Layout["Block Layout Optimization"]
    end
    
    subgraph "Stage 3: Backend"
        BackendInit["backend.Compiler.Init()"]
        LowerSSA["machine.LowerInstr() (ISA lowering)"]
        RegAlloc["Register Allocation"]
        Finalize["machine.Encode() (machine code emission)"]
    end
    
    subgraph "Output"
        Executable["[]byte<br/>(RX executable memory)"]
        Relocations["Relocation Info"]
    end
    
    WasmModule --> FrontendInit
    FrontendInit --> LowerToSSA
    LowerToSSA --> SSAOutput
    
    SSAOutput --> RunPasses
    RunPasses --> DCE
    DCE --> PHI
    PHI --> Layout
    
    Layout --> BackendInit
    BackendInit --> LowerSSA
    LowerSSA --> RegAlloc
    RegAlloc --> Finalize
    
    Finalize --> Executable
    Finalize --> Relocations
    
    style SSAOutput fill:#fff4e1
    style RegAlloc fill:#ffe1e1
    style Executable fill:#c8e6c9
```

### Stage Summaries

- **Frontend: WebAssembly to SSA**  
  The frontend component (`frontend.Compiler`) parses and validates Wasm bytecode. It then lowers Wasm instructions into an SSA-based intermediate representation (`ssa.Builder`) where operations are explicit and control flow is formed by basic blocks.

- **Optimization Passes**  
  The SSA IR undergoes several optimization passes to remove dead instructions, eliminate redundant PHI-nodes, and optimize basic block layout for performance.

- **Backend: SSA to Machine Code**  
  The backend compiler (`backend.Compiler`) lowers SSA instructions to machine-specific instructions using the `backend.Machine` abstraction for instruction selection. Register allocation assigns physical registers, and the backend encodes machine instructions into executable memory.

This pipeline enables high-performance native code generation while maintaining modularity through SSA and separation of frontend/backend responsibilities.

Sources: [internal/engine/wazevo/engine.go:216-381](), [internal/engine/wazevo/engine.go:475-510]()

---

## Key Components

### Engine and Module Management

The `engine` struct implements the `wasm.Engine` interface and orchestrates module compilation and caching:

```go
type engine struct {
    compiledModules map[wasm.ModuleID]*compiledModuleWithCount
    sortedCompiledModules []*compiledModule
    sharedFunctions *sharedFunctions
    machine backend.Machine
    be backend.Compiler
    // ...
}
```

- **Module Caching:** Compiled modules are cached keyed by their `ModuleID`, with reference counting for reuse.
- **Shared Functions:** Built-in runtime functions (e.g., memory grow, table grow) are compiled once and shared across modules.
- **Backend Machine:** The selected architecture backend (`arm64.machine` or `amd64.machine`) performs instruction selection and encoding.

The `compiledModule` encapsulates a fully compiled WebAssembly module:

```go
type compiledModule struct {
    *executables
    functionOffsets []int
    offsets wazevoapi.ModuleContextOffsetData
    sourceMap sourceMap
}
```

Key contents include:
- **executable:** The raw bytes of the machine code.
- **functionOffsets:** Byte offsets to each function's machine code within the executable.
- **entryPreambles:** Signature-based function entry code.
- **sourceMap:** Mapping from machine code back to Wasm source offsets for debugging.

Sources: [internal/engine/wazevo/engine.go:32-48](), [internal/engine/wazevo/engine.go:79-96]()

### Compilation Components

The compilation pipeline uses:

| Component      | Type                    | Role                              |
|----------------|-------------------------|----------------------------------|
| Frontend       | `frontend.Compiler`     | Lowers Wasm bytecode to SSA IR   |
| SSA Builder    | `ssa.Builder`           | SSA IR construction and optimization |
| Backend        | `backend.Compiler`      | Lowers SSA IR to machine instructions |

The frontend maintains a `loweringState` to track value stacks and control flow frames while converting Wasm to SSA:

```go
type loweringState struct {
    values           []ssa.Value      // Virtual Wasm operand stack
    controlFrames    []controlFrame   // Block/loop/if nesting control flow states
    unreachable      bool             // If currently in unreachable code region
    pc               int              // Current bytecode offset
}
```

Sources: [internal/engine/wazevo/frontend/frontend.go:13-31](), [internal/engine/wazevo/frontend/lower.go:17-177]()

### Execution Context and Call Engine

Wazevo's `executionContext` bridges Go code and native Wasm calls, storing information like exit codes, stack pointers, and function trampolines:

```go
type executionContext struct {
    exitCode wazevoapi.ExitCode
    callerModuleContextPtr *byte
    originalFramePointer uintptr
    originalStackPointer uintptr
    goReturnAddress uintptr
    stackBottomPtr *byte
    goCallReturnAddress *byte
    stackPointerBeforeGoCall *byte
    // ...
}
```

The `callEngine` wraps individual functions and manages stack frame allocation, execution, and host interop:

```go
type callEngine struct {
    stack              []byte           // Function call stack frame
    stackTop           uintptr          // Aligned stack pointer top
    executable         *byte            // Function entry native pointer
    preambleExecutable *byte            // Entry preamble for this function signature
    parent             *moduleEngine    // Owning module engine
    indexInModule      wasm.Index       // Function index within module
}
```

Sources: [internal/engine/wazevo/wazevoapi/api.go:23-75](), [internal/engine/wazevo/call_engine.go:20-52]()

---

## Compilation Process Detail

### Module Compilation Entry Point

Module compilation is initiated through `engine.CompileModule()`, summarized below:

```mermaid
flowchart TD
    Start["engine.CompileModule()"] --> CheckCache["Check compiledModules cache"]
    CheckCache -->|Cache hit| Return["Return cached module"]
    CheckCache -->|Cache miss| IsHost{"module.IsHostModule?"}
    
    IsHost -->|Yes| CompileHost["compileHostModule()"]
    IsHost -->|No| CompileWasm["compileModule()"]
    
    CompileWasm --> CreateFE["Create frontend.Compiler"]
    CreateFE --> CreateBE["Create backend.Compiler + machine"]
    CreateBE --> CompileFuncs["Compile each function"]
    
    CompileFuncs --> Allocate["Allocate executable memory (platform.MmapCodeSegment)"]
    Allocate --> Resolve["Resolve relocations"]
    Resolve --> MprotectRX["Set RX permissions (platform.MprotectRX)"]
    MprotectRX --> Cache["Cache compiled module"]
    Cache --> Return
    
    CompileHost --> Return
    
    style CompileWasm fill:#fff4e1
    style Allocate fill:#c8e6c9
    style MprotectRX fill:#c8e6c9
```

Per-function compilation involves:
- Lowering Wasm to SSA (frontend)
- SSA optimizations
- Lowering SSA to machine code (backend)
- Register allocation
- Encoding and finalizing machine code

Sources: [internal/engine/wazevo/engine.go:133-178](), [internal/engine/wazevo/engine.go:216-381]()

### Function Relocation and Trampolines

Relocation info tracks call sites inside compiled functions and their targets. The `engineRelocator` records this information and resolves it after code emission:

```go
type engineRelocator struct {
    bodies [][]byte                 // Machine code for each function
    refToBinaryOffset []int          // Maps function indices to code offsets
    rels []backend.RelocationInfo    // Pending relocations (call instruction sites)
    callTrampolineIslandOffsets []int // Offsets for trampoline islands
}
```

To handle calls beyond the immediate branch range, Wazevo inserts "call trampoline islands" at intervals. This enables calls to jump to trampolines which eventually jump to the final target, avoiding branch range limitations.

Key steps:
- Compile functions with placeholder call offsets
- Layout functions sequentially in executable memory with padding
- Insert trampoline islands at fixed intervals per `machine.CallTrampolineIslandInfo()`
- Patch call sites with correct PC-relative offsets referencing trampolines or functions

Sources: [internal/engine/wazevo/engine.go:395-473]()

### Parallel Compilation

Wazevo optionally compiles functions in parallel when multiple workers are requested:

```go
compiledFuncs := make([]compiledFunc, len(module.CodeSection))
var count atomic.Uint32
ctx, cancel := context.WithCancelCause(ctx)
var wg sync.WaitGroup

for w := 0; w < workers; w++ {
    go func() {
        machine := newMachine()
        ssaBuilder := ssa.NewBuilder()
        be := backend.NewCompiler(ctx, machine, ssaBuilder)
        fe := frontend.NewFrontendCompiler(...)
        for {
            i := int(count.Add(1)) - 1
            if i >= len(module.CodeSection) {
                break
            }
            compiledFuncs[i] = compileLocalWasmFunction(ctx, i, fe, be, machine, module)
        }
    }()
}
wg.Wait()
```

Functions are compiled in any order; results are sorted before relocation to ensure deterministic code layout. This yields significant speedups for large Wasm modules.

Sources: [internal/engine/wazevo/engine.go:272-349]()

---

## Memory Layout

The compiled executable memory consists of:

| Section           | Description                               | Alignment      |
|-------------------|-------------------------------------------|----------------|
| **Function Code** | Machine code for each Wasm local function | 16-byte aligned |
| **Padding**       | Added to meet alignment constraints       | -              |
| **Trampoline Islands** | Call trampolines for targets beyond direct branch reach | -        |

Entry preambles are separately stored and contain prologue code for each Wasm function signature (e.g., stack setup, argument marshalling).

The `sourceMap` bridges executable offsets back to original Wasm bytecode offsets, enabling runtime stack traces with source-level debugging:

```go
type sourceMap struct {
    executableOffsets []uintptr  // Sorted addresses in the machine code
    wasmBinaryOffsets []uint64   // Corresponding offsets in Wasm binary
}
```

Sources: [internal/engine/wazevo/engine.go:105-113](), [internal/engine/wazevo/engine.go:180-214](), [internal/engine/wazevo/engine.go:423-447]()

---

## Platform Support and Detection

Wazevo supports a subset of platforms known to have tested compiler backends and runtime support:

- **ARM64:** macOS (Apple Silicon), Linux GNU/Linux
- **AMD64:** macOS, Linux, Windows

It relies on the `backend.Machine` interface to abstract ISA-specific details:

```go
type Machine interface {
    LowerSingleBranch(br *ssa.Instruction)
    LowerConditionalBranch(b *ssa.Instruction)
    LowerInstr(instr *ssa.Instruction)
    Encode(ctx context.Context) error
    // ... register allocation support, ABI info, etc.
}
```

Implementations include:
- ARM64 Backend: `arm64.machine` [internal/engine/wazevo/backend/isa/arm64/machine.go]()
- AMD64 Backend: `amd64.machine` (not shown here)

Platform-specific optimization includes instruction selection patterns, addressing modes, conditional instructions, and SIMD vector instruction mappings.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:19-124](), [internal/engine/wazevo/backend/isa/arm64/machine.go (not shown)]()

---

## Integration with wazero Runtime

Wazevo compiles modules and integrates seamlessly with the wazero runtime via the `wasm.Engine` interface:

```mermaid
graph TB
    subgraph "wazero Runtime"
        WazeroRuntime["wazero.Runtime"]
        CompileModule["CompileModule()"]
        InstantiateModule["InstantiateModule()"]
    end
    
    subgraph "Engine Layer"
        EngineInterface["wasm.Engine interface"]
        WazevoEngine["engine (wazevo)"]
        InterpEngine["engine (interpreter)"]
    end
    
    subgraph "Compiled Assets"
        CompiledMod["wasm.CompiledModule"]
        WazevoCompiled["compiledModule"]
    end
    
    subgraph "Instance Layer"
        ModInst["wasm.ModuleInstance"]
        ModEngine["wasm.ModuleEngine"]
        WazevoModEngine["moduleEngine"]
    end
    
    WazeroRuntime --> CompileModule
    CompileModule --> EngineInterface
    EngineInterface --> WazevoEngine
    EngineInterface --> InterpEngine
    
    WazevoEngine --> WazevoCompiled
    WazevoCompiled --> CompiledMod
    
    WazeroRuntime --> InstantiateModule
    InstantiateModule --> ModInst
    ModInst --> ModEngine
    ModEngine --> WazevoModEngine
    WazevoModEngine --> WazevoCompiled
    
    style WazevoEngine fill:#c8e6c9
    style WazevoCompiled fill:#c8e6c9
    style WazevoModEngine fill:#c8e6c9
```

- **CompileModule:** The wazero runtime dispatches module compilation to Wazevo's `engine.CompileModule`, which either loads cached compiled modules or compiles afresh.
- **NewModuleEngine:** Instantiate per-instance state with `moduleEngine` that uses compiled machine code.
- **CallEngine:** Wraps individual functions for execution, handling stack frames and invoking entry preambles and machine code.

This integration enables efficient use of compiled Wasm code while maintaining compatibility with wazero's overall runtime lifecycle and host function calling conventions.

Sources: [internal/engine/wazevo/engine.go:116-131](), [internal/engine/wazevo/module_engine.go:13-43](), [internal/engine/wazevo/call_engine.go:20-52]()

---

## Sub-Pages

For comprehensive exploration and technical details of the Wazevo compiler subsystems, refer to the child pages:

- [Compilation Pipeline](#4.1) — Overview of the multi-stage compilation process.
- [Frontend: WebAssembly to SSA](#4.2) — Parsing and lowering Wasm bytecode into SSA IR.
- [SSA Construction and Optimization](#4.3) — SSA IR design and optimization passes.
- [Backend Architecture](#4.4) — Backend abstractions and the `Machine` interface.
- [ARM64 Backend](#4.5) — ARM64-specific instruction selection and encoding.
- [AMD64 Backend](#4.6) — AMD64-specific lowering and binary encoding.
- [Register Allocation](#4.7) — Generic register allocator and spilling strategy.
- [Execution Context and Native Interop](#4.8) — Stack management, calling conventions, and runtime interop.

---

# Summary

The Wazevo compiler is a modular ahead-of-time Wasm compilation engine optimized for speed and platform-specific code generation. It lowers validated Wasm bytecode into efficient SSA IR, applies optimizations, targets multiple ISAs through backend abstractions, and integrates tightly with the wazero runtime for seamless execution. This architecture maximizes performance while preserving portability and debuggability.

---

**Sources**:  
- internal/engine/wazevo/engine.go:1-131, 27-103, 116-131, 133-178, 216-381, 395-473  
- internal/engine/wazevo/frontend/lower.go:17-177  
- internal/engine/wazevo/backend/isa/arm64/lower_instr.go:19-124  
- internal/engine/wazevo/ssa/instructions.go:1-179  
- internal/engine/wazevo/call_engine.go:20-52  
- internal/engine/wazevo/module_engine.go:13-43

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [experimental/compilationworkers.go](experimental/compilationworkers.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_cache.go](internal/engine/wazevo/engine_cache.go)
- [internal/engine/wazevo/engine_cache_test.go](internal/engine/wazevo/engine_cache_test.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/debug_options.go](internal/engine/wazevo/wazevoapi/debug_options.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/engine/wazevo/wazevoapi/pool.go](internal/engine/wazevo/wazevoapi/pool.go)
- [internal/engine/wazevo/wazevoapi/pool_test.go](internal/engine/wazevo/wazevoapi/pool_test.go)
- [internal/expctxkeys/compilationworkers.go](internal/expctxkeys/compilationworkers.go)
- [internal/filecache/file_cache.go](internal/filecache/file_cache.go)
- [internal/filecache/file_cache_test.go](internal/filecache/file_cache_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)
- [internal/integration_test/engine/exceptions_test.go](internal/integration_test/engine/exceptions_test.go)
- [internal/platform/cpuid.go](internal/platform/cpuid.go)
- [internal/platform/cpuid_amd64.go](internal/platform/cpuid_amd64.go)
- [internal/platform/cpuid_unsupported.go](internal/platform/cpuid_unsupported.go)

</details>



This document provides a detailed overview of the Wazevo compiler’s multi-stage compilation pipeline within the wazero WebAssembly runtime. The pipeline transforms WebAssembly bytecode into optimized native machine code through several distinct stages: frontend lowering, SSA construction and optimization, backend instruction selection, register allocation, and binary encoding.

---

## Pipeline Overview

The pipeline begins with a WebAssembly binary module and ends with an executable compiled module ready for instantiation. The pipeline is carefully structured to separate architecture-independent optimizations from ISA-specific code generation steps.

```mermaid
graph TB
    subgraph "Input"
        Wasm["WebAssembly Binary (.wasm format)"]
    end

    subgraph "Stage 1: Frontend"
        Parse["Parse & Validate wasm.Module"]
        FrontendCompiler["frontend.Compiler: LowerToSSA()"]
        SSABuilder["ssa.Builder: Build SSA IR"]
    end

    subgraph "Stage 2: SSA Optimization"
        Passes["ssaBuilder.RunPasses()"]
        DCE["Dead Code Elimination"]
        PHI["PHI Elimination"]
        Layout["Block Layout Optimization"]
        Other["Dominators, Loop Analysis, etc."]
    end

    subgraph "Stage 3: Backend Lowering"
        BackendCompiler["backend.Compiler: Lower()"]
        Machine["backend.Machine (ISA-specific)"]
        InstrSelect["LowerInstr() - Instruction Selection"]
        BranchLower["LowerConditionalBranch(), LowerSingleBranch()"]
    end

    subgraph "Stage 4: Register Allocation"
        RegAlloc["regalloc.Allocator"]
        Liveness["Liveness Analysis"]
        Assignment["Physical Register Assignment"]
        Spilling["Spill / Reload Insertion"]
    end

    subgraph "Stage 5: Binary Encoding"
        Encode["machine.Encode() - Generate bytes"]
        Relocate["Relocation Resolution"]
        Mmap["platform.MmapCodeSegment()"]
    end

    subgraph "Output"
        Executable["Executable Code (compiledModule)"]
    end

    Wasm --> Parse
    Parse --> FrontendCompiler
    FrontendCompiler --> SSABuilder
    SSABuilder --> Passes
    Passes --> DCE
    Passes --> PHI
    Passes --> Layout
    Passes --> Other
    DCE --> BackendCompiler
    BackendCompiler --> Machine
    Machine --> InstrSelect
    Machine --> BranchLower
    InstrSelect --> RegAlloc
    RegAlloc --> Liveness
    Liveness --> Assignment
    Assignment --> Spilling
    Spilling --> Encode
    Encode --> Relocate
    Relocate --> Mmap
    Mmap --> Executable
```

Sources: [internal/engine/wazevo/engine.go:216-381]()

---

## Compilation Entry Point

Compilation is initiated by the `engine` struct which implements `wasm.Engine`. The key entry method is `engine.CompileModule()`, responsible for managing caching, setting up compilers, compiling all functions, and finalizing the compiled module.

```mermaid
graph LR
    subgraph "engine.CompileModule()"
        CheckCache["Check cache via getCompiledModule()"]
        CompileMod["compileModule() - compile all functions"]
        AddCache["addCompiledModule() - add to cache"]
    end

    subgraph "Per-Function Compilation"
        InitFE["Initialize frontend and backend compilers"]
        LowerFunc["compileLocalWasmFunction(i)"]
        AppendFunc["engineRelocator.appendFunction()"]
    end

    subgraph "Finalization"
        AllocMem["Allocate executable RWX memory"]
        CopyCode["Copy compiled bytes"]
        Reloc["resolveRelocations()"]
        ProtectMem["Make memory RX-only"]
    end

    CheckCache --> CompileMod
    CompileMod --> InitFE
    InitFE --> LowerFunc
    LowerFunc --> AppendFunc
    AppendFunc --> AllocMem
    AllocMem --> CopyCode
    CopyCode --> Reloc
    Reloc --> ProtectMem
    ProtectMem --> AddCache
```

Compilation can run single-threaded or parallelized with multiple workers, controlled by `experimental.GetCompilationWorkers(ctx)`.

Sources: [internal/engine/wazevo/engine.go:133-178](), [internal/engine/wazevo/engine.go:216-381]()

---

## Stage 1: Frontend - WebAssembly to SSA

The frontend compiler, implemented by `frontend.Compiler`, translates raw WebAssembly bytecode into Static Single Assignment (SSA) form, exposing intermediate representation to later stages.

### Key Types and Functions

| Component          | Type/Function            | Responsibility                                      |
|--------------------|--------------------------|----------------------------------------------------|
| `frontend.Compiler` | struct                   | Main frontend compiler, per module                  |
| `LowerToSSA()`     | method                   | Entry point to lower a Wasm function to SSA        |
| `lowerCurrentOpcode()` | method               | Lowers a single Wasm opcode to SSA IR               |
| `loweringState`    | internal struct          | Tracks the current virtual operand stack and control flow frames |
| `ssa.Builder`      | interface                | SSA IR builder interface used to emit SSA values and blocks |

The lowering process parses each opcode sequentially in a function body, maintaining a virtual stack and control stack (`loweringState`). Each Wasm instruction is lowered to one or more SSA instructions inserted into the current basic block.

```mermaid
graph TB
    subgraph "Frontend Composition"
        FE["frontend.Compiler"]
        State["loweringState: virtual stack, control frames"]
        Builder["ssa.Builder"]
    end

    subgraph "Lowering Process"
        Init["Init(localFunctionIndex, signature, wasm body)"]
        Loop["lowerBody(entryBlock)"]
        Opcode["lowerCurrentOpcode() - opcode switch"]
        InsertSSA["Insert SSA instructions"]
    end

    subgraph "SSA IR"
        Blocks["ssa.BasicBlock"]
        Instructions["ssa.Instruction"]
        Values["ssa.Value"]
    end

    FE --> State
    FE --> Builder
    Init --> Loop
    Loop --> Opcode
    Opcode --> State
    Opcode --> InsertSSA
    InsertSSA --> Builder
    Builder --> Blocks
    Blocks --> Instructions
    Instructions --> Values
```

**Example:**
For an `i32.add` Wasm opcode:
- The frontend pops two values from the virtual stack in `loweringState.values`.
- Uses `ssa.Builder` to allocate an `ssa.Instruction` representing integer addition (`ssa.OpcodeIadd`).
- Inserts the new SSA instruction and pushes its result `ssa.Value` back onto the stack.

Sources: [internal/engine/wazevo/frontend/frontend.go:14-118](), [internal/engine/wazevo/frontend/lower.go:146-238](), [internal/engine/wazevo/engine.go:488-490]()

---

## Stage 2: SSA Optimization

Once SSA IR is built, platform-independent optimization passes improve code quality. These are invoked via `ssaBuilder.RunPasses()` post frontend lowering.

### Main Runs Passes:

| Pass Name               | Purpose                                                   | Implementation Location                  |
|-------------------------|-----------------------------------------------------------|-----------------------------------------|
| Dead Code Elimination   | Remove SSA instructions that do not affect program output| `ssa.passDeadCodeElimination`           |
| Redundant PHI Elimination| Simplify control flow PHI nodes                          | `ssa.passRedundantPhiElimination`       |
| Block Layout            | Reorder blocks for better cache locality                  | `ssa.passLayoutBlocks`                   |
| Critical Edge Splitting | Simplifies CFG by splitting critical edges                | `ssa.passSplitCriticalEdges`             |
| Dominator Analysis      | Compute dominator trees for SSA blocks                     | Internal to SSA passes                    |
| Loop Detection          | Identify natural loops to enable loop optimizations       | Internal to SSA passes                    |

```mermaid
graph LR
    subgraph "SSA Optimization"
        SSAInput["Raw SSA IR from frontend"]
        DCE["Dead Code Elimination"]
        PHI["Redundant PHI Removal"]
        Layout["Basic Block Layout"]
        EdgeSplit["Critical Edge Splitting"]
        Others["Dominators, Loop Info"]
        SSAOutput["Optimized SSA IR"]
    end

    SSAInput --> DCE --> PHI --> Layout --> EdgeSplit --> Others --> SSAOutput
```

The compiler uses `InstructionGroupID` concepts to enable safe reordering and elimination during optimization passes by grouping SSA instructions with shared side-effect-free blocks.

Sources: [internal/engine/wazevo/engine.go:502-507](), [internal/engine/wazevo/ssa/instructions.go:93-105]()

---

## Stage 3: Backend - ISA-Specific Lowering

The backend consumes SSA IR and produces machine-specific instructions. This stage diversifies based on target ISA, with dedicated implementations for ARM64 and AMD64.

### Backend Architecture

| Component         | Role                                      |
|-------------------|-------------------------------------------|
| `backend.Compiler` | Per module backend compiler orchestrating lowering |
| `backend.Machine`  | Interface implemented by ISA-specific backends |
| `LowerInstr()`    | Translate SSA instructions to target machine instructions |
| `LowerConditionalBranch()` | Lower SSA conditional branches |
| `LowerSingleBranch()` | Lower unconditional branches and br_table branches |
| `InsertMove()`    | Insert register-to-register moves needed by lowered code |
| `Encode()`        | Emit final machine code bytes |

```mermaid
graph TB
    subgraph "Backend Components"
        BackendCompiler["backend.Compiler"]
        Machine["backend.Machine (ISA-specific)"]
    end

    subgraph "Lowering Workflow"
        Init["be.Init()"]
        Lower["be.Lower(fn)"]
        ISASelector{"ISA is arm64 or amd64?"}
    end

    subgraph "arm64 Backend"
        ARM64Machine["arm64.machine"]
        ARM64Lower["Instruction Lowering"]
        ARM64Instr["Linked-list of instructions"]
    end

    subgraph "amd64 Backend"
        AMD64Machine["amd64.machine"]
        AMD64Lower["Instruction Lowering"]
        AMD64Instr["Linked-list of instructions"]
    end

    BackendCompiler --> Machine
    Machine --> Init --> Lower --> ISASelector
    ISASelector -->|arm64| ARM64Machine --> ARM64Lower --> ARM64Instr
    ISASelector -->|amd64| AMD64Machine --> AMD64Lower --> AMD64Instr
```

The lowering phase performs "tree matching" style instruction selection, where groups of SSA instructions are matched and lowered into a single machine instruction where possible.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:18-39, 151-256]()

---

## Stage 4: Register Allocation

After lowering, register allocation maps the virtually unlimited SSA virtual registers (VRegs) to the limited physical registers of the CPU.

### Concepts

| Term               | Description                                      |
|--------------------|-------------------------------------------------|
| Virtual Register (VReg) | ISA-independent register used during SSA lowering |
| Physical Register (RealReg) | Actual hardware register e.g. x0-x30 on ARM64 |
| Live Range         | Interval in the instruction list where a value is live |
| Spilling           | Saving registers to stack when physical registers run out |
| Reloading          | Loading a spilled value back from stack          |

### Register Allocation Algorithm

Wazevo uses a generic linear scan allocator:

- **Liveness Analysis:** Determine the live ranges of registers.
- **Physical Assignment:** Assign physical registers to live ranges in a single pass.
- **Spilling:** Generate spill and reload instructions when registers exceed available physical registers.

```mermaid
graph TB
    subgraph "Register Allocation Pipeline"
        VirtRegs["SSA Virtual Registers"]
        Instrs["Lowered Machine Instructions"]
        Allocator["regalloc.Allocator"]
        Liveness["Liveness analysis"]
        Assign["Linear scan register assignment"]
        Spill["Spill / Reload insertion"]
        PhysRegs["Physical Registers"]
        Moves["Inserted Move instructions"]
    end

    VirtRegs --> Liveness --> Assign --> Spill --> PhysRegs
    Instrs --> Liveness
    Spill --> Moves
```

The allocator relies on `Defs()` and `Uses()` methods on each instruction to track register dependencies accurately. This enables the insertion of moves and spilling code as needed.

Sources: [internal/engine/wazevo/backend/isa/arm64/instr.go:149-167,287-342]()

---

## Stage 5: Binary Encoding and Executable Generation

The final phase encodes machine instructions into raw bytes and prepares executable memory.

### Encoding and Relocation

| Step                    | Description                                         |
|-------------------------|-----------------------------------------------------|
| `machine.Encode()`      | Converts instruction linked lists into binary       |
| `engineRelocator`       | Tracks function references for relocation            |
| `resolveRelocations()`  | Fixes call target offsets after layout               |
| `platform.MmapCodeSegment()` | Allocates RWX memory and copies binary code      |
| `platform.MprotectRX()` | Switches memory permissions to read/execute only    |

```mermaid
graph TB
    subgraph "Encoding"
        InstrList["Machine Instructions"]
        Encode["machine.Encode()"]
        Buffer["Writable []byte buffer"]
    end
    subgraph "Relocation"
        Relocator["engineRelocator"]
        FixRefs["Resolve references to function offsets"]
        PatchCalls["Patch call instructions"]
    end
    subgraph "Memory"
        Mmap["platform.MmapCodeSegment(size)"]
        Copy["Copy binary to executable memory"]
        Protect["platform.MprotectRX()"]
    end
    subgraph "Output"
        CompiledModule["compiledModule.executable []byte"]
        Finalizer["runtime.SetFinalizer(executablesFinalizer)"]
    end

    InstrList --> Encode --> Buffer
    Buffer --> Relocator --> FixRefs --> PatchCalls
    PatchCalls --> Mmap --> Copy --> Protect --> CompiledModule
    CompiledModule --> Finalizer
```

For example, ARM64 instructions such as `ret`, `br`, `call`, and `aluRRR` have dedicated encoding routines like `encodeRet()`, `encodeUnconditionalBranch()`, and `encodeLoadOrStore()`.

Function entry points within the compiled code are recorded in `compiledModule.functionOffsets` to allow fast dispatch at runtime.

Sources: [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go:12-102](), [internal/engine/wazevo/engine.go:352-378]()

---

## Parallel Compilation

To leverage multicore CPUs, the engine supports compiling local functions concurrently using a worker pool. The number of workers is configured via context values.

```mermaid
graph TB
    subgraph "Single Worker Path (workers ≤ 1)"
        Loop["Sequential for-loop over functions"]
        Compile["compileLocalWasmFunction()"]
        Append["relocator.appendFunction()"]
    end

    subgraph "Multi-worker Path (workers > 1)"
        WorkerPool["N Worker goroutines"]
        Counter["Atomic UInt32 to assign function indices"]
        Worker1["Worker 1 compiles functions"]
        Worker2["Worker 2 compiles functions"]
        WorkerN["Worker N compiles functions"]
        Buffer["Buffered compiledFuncs[] indexed by function"]
        AppendOrdered["Append functions to relocator in original order"]
    end

    Finalize["Allocate executable memory & finalize"]

    Loop --> Compile --> Append --> Finalize

    WorkerPool --> Counter
    Counter --> Worker1
    Counter --> Worker2
    Counter --> WorkerN
    Worker1 --> Buffer
    Worker2 --> Buffer
    WorkerN --> Buffer
    Buffer --> AppendOrdered --> Finalize
```

- Each worker independently creates frontend and backend compiler instances.
- Workers atomically fetch the next function index for compilation.
- Compiled function results are buffered and appended in order after all workers complete.
- This approach may increase peak memory usage due to buffering but greatly improves compilation throughput.

Sources: [internal/engine/wazevo/engine.go:252-348]()

---

## Compilation Caching and Module Finalization

After compilation, the resulting `compiledModule` is cached both in memory and optionally on disk to accelerate future instantiations.

```mermaid
graph LR
    subgraph "Compilation Result"
        CM["compiledModule"]
        Executable["executable []byte (RX memory)"]
        FunctionOffsets["functionOffsets []int"]
        SourceMap["sourceMap (debug info)"]
        CatchClauses["catchClauseTable (exception info)"]
    end

    subgraph "Caching"
        InMem["engine.compiledModules map[ModuleID]*compiledModuleWithCount"]
        RefCount["Reference Counting"]
        FileCache["filecache.Cache (persistent disk cache)"]
    end

    subgraph "Finalization"
        Finalizer["runtime.SetFinalizer(executablesFinalizer)"]
        Cleanup["Cleanup RWX memory on GC"]
    end

    subgraph "Ready for Instantiation"
        ModuleEngine["moduleEngine: context setup"]
        FunctionInstances["Function callable wrappers"]
    end

    CM --> Executable
    CM --> FunctionOffsets
    CM --> SourceMap
    CM --> CatchClauses

    CM --> InMem
    InMem --> RefCount
    InMem --> FileCache

    CM --> Finalizer
    Finalizer --> Cleanup

    InMem --> ModuleEngine --> FunctionInstances
```

- `compiledModule` holds the executable bytes, function entry offsets, exception info, and source-level mapping.
- The engine maintains a reference-counted cache of compiled modules (`compiledModuleWithCount`).
- Memory is protected with finalizers to unmap executable pages safely on module unload.
- `moduleEngine` uses the compiled code for instantiations and manages opaque runtime contexts.

Sources: [internal/engine/wazevo/engine.go:28-115](), [internal/engine/wazevo/engine_cache.go:44-147](), [internal/engine/wazevo/module_engine.go:93-159]()

---

# Summary

The Wazevo compilation pipeline efficiently transforms WebAssembly modules by combining:

- **Frontend lowering:** strict Wasm to SSA IR translation preserving semantics.
- **SSA optimization:** powerful platform-independent transformations.
- **Backend lowering:** ISA-specific instruction selection and code generation abstraction.
- **Register allocation:** a generic linear scan allocator managing physical registers with spill support.
- **Binary encoding:** machine code generation with relocation and executable memory management.
- **Parallel compilation:** leveraging concurrent workers to speed up multi-function modules.
- **Caching:** memory and disk level caching to reduce compilation overhead for repeated instantiations.

This modular, stage-oriented design enables robust, high-performance native compilation integrated within wazero's Go runtime.

---

## Sources

- internal/engine/wazevo/engine.go:27-143, 146-190, 216-490, 502-507  
- internal/engine/wazevo/engine_cache.go:29-147  
- internal/engine/wazevo/frontend/frontend.go:14-118  
- internal/engine/wazevo/frontend/lower.go:146-238  
- internal/engine/wazevo/backend/isa/arm64/lower_instr.go:18-39, 151-256  
- internal/engine/wazevo/backend/isa/arm64/instr.go:149-167, 287-342  
- internal/engine/wazevo/backend/isa/arm64/instr_encoding.go:12-102  
- internal/engine/wazevo/module_engine.go:93-159  
- internal/engine/wazevo/engine.go:379-381  
- internal/engine/wazevo/engine.go:475-483

---

# Page: Frontend: WebAssembly to SSA

# Frontend: WebAssembly to SSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/backend_test.go](internal/engine/wazevo/backend/backend_test.go)
- [internal/engine/wazevo/backend/isa/arm64/instr.go](internal/engine/wazevo/backend/isa/arm64/instr.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr.go](internal/engine/wazevo/backend/isa/arm64/lower_instr.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/frontend_test.go](internal/engine/wazevo/frontend/frontend_test.go)
- [internal/engine/wazevo/frontend/lower.go](internal/engine/wazevo/frontend/lower.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/ssa/instructions.go](internal/engine/wazevo/ssa/instructions.go)
- [internal/engine/wazevo/testcases/testcases.go](internal/engine/wazevo/testcases/testcases.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)

</details>



## Purpose and Scope

This document details the frontend phase of the Wazevo compiler within wazero, which converts WebAssembly bytecode into its SSA (Static Single Assignment) intermediate representation. The frontend encompasses parsing, validation, and lowering WebAssembly functions into a structured and platform-independent SSA form. This SSA IR is used downstream for optimization and code generation.

For subsequent compilation phases, refer to:  
- [SSA Construction and Optimization](#4.3)  
- [Backend Architecture](#4.4)  

---

## Frontend Architecture Overview

The frontend is implemented in the `frontend` package and revolves around the `Compiler` struct. The `Compiler` drives the step-by-step lowering of WebAssembly bytecode instructions through:
- Maintaining explicit state representations of the implicit WebAssembly stack.
- Handling structured control flow via control frames.
- Incrementally building SSA instructions using the `ssa.Builder`.

This design allows a stateless approach between function compilations, with per-function information localized to the current lowering context.

```mermaid
graph LR
    WasmBytecode["WebAssembly<br/>Function Body"]
    FrontendCompiler["frontend.Compiler<br/>(lower.go)"]
    LoweringState["loweringState<br/>(Stack & Control Frames)"]
    SSABuilder["ssa.Builder<br/>IR Constructor"]
    SSAFunction["SSA Function<br/>Basic Blocks & Instructions"]
    
    WasmBytecode --> FrontendCompiler
    FrontendCompiler --> LoweringState
    LoweringState --> SSABuilder
    FrontendCompiler --> SSABuilder
    SSABuilder --> SSAFunction
```

Sources:  
- [internal/engine/wazevo/frontend/frontend.go:1-70]()  
- [internal/engine/wazevo/frontend/lower.go:1-60]()

---

## The Compiler Structure

The `Compiler` struct holds the per-module context and the per-function compilation state. Key fields include:

| Field               | Type                     | Description                                                  |
|---------------------|--------------------------|--------------------------------------------------------------|
| `m`                 | `*wasm.Module`           | The WebAssembly module being compiled                         |
| `ssaBuilder`        | `ssa.Builder`            | Builder for constructing SSA basic blocks and instructions   |
| `signatures`        | `map[*wasm.FunctionType]*ssa.Signature` | Cached SSA signatures for function types             |
| `loweringState`     | `loweringState`          | Active lowering state capturing stack and control frames     |
| `wasmFunctionBody`  | `[]byte`                 | Raw WebAssembly bytecode of the current function             |
| `wasmFunctionTyp`   | `*wasm.FunctionType`     | Function signature (param and result types)                   |
| `localTypes`        | `[]wasm.ValueType`       | Types of locals                                                |
| `localVariables`    | `[]ssa.Variable`         | SSA variables representing locals                             |

### Compilation Entry Point

The primary method to initiate lowering is `LowerToSSA`. It performs:

1. Initialization/reset of lowering state and SSA builder.
2. Setup of entry basic block and register function parameters and locals as SSA parameters and variables.
3. Sequential lowering of WebAssembly opcodes in the function body.
4. Final sealing of blocks to complete SSA construction.

Sources:  
- [internal/engine/wazevo/frontend/frontend.go:200-260]()  
- [internal/engine/wazevo/frontend/lower.go:149-176]()

---

## Lowering State and Stack Management

WebAssembly is a stack machine; the lowering converts this implicit stack and control flow into explicit SSA values.

The core data structure modeling this is `loweringState`, with key components:

```mermaid
graph TB
    subgraph loweringState
        ValueStack["values []ssa.Value<br/>WebAssembly Stack"]
        ControlFrameStack["controlFrames []controlFrame<br/>Structured Control Frames (block, loop, if, function)"]
        UnreachableFlag["unreachable bool<br/>Dead Code Tracking"]
        PC["pc int<br/>Current Bytecode Position"]
    end
    
    ValueStack --> SSAValues["SSA Values (v134, v135, ...)"]
    ControlFrameStack --> FrameKinds["Frame types: function, block, loop, if, try_table"]
    UnreachableFlag --> DeadCode["Signal to skip unreachable code lowering"]
```

### Stack Operations

`loweringState` implements primitives for manipulating the operand stack:

| Method       | Description                         |
|--------------|-----------------------------------|
| `push(v)`    | Push an SSA value onto the stack  |
| `pop()`      | Pop the top SSA value              |
| `peek()`     | View top SSA value without removal|
| `nPeekDup(n)`| Duplicate top `n` SSA values       |

These abstractions materialize the WebAssembly operand stack as explicit SSA values that are passed to instructions.

Sources:  
- [internal/engine/wazevo/frontend/lower.go:19-60]()  
- [internal/engine/wazevo/frontend/lower.go:105-130]()

---

## Control Flow Handling with Control Frames

WebAssembly structured control flow (blocks, loops, if-else) is represented explicitly by `controlFrame` instances managed in a stack.

```mermaid
graph TB
    subgraph controlFrame
        Kind["kind: controlFrameKind<br/>(Function, Loop, If with/without Else, Block, TryTable)"]
        OrigStack["originalStackLenWithoutParam<br/>Stack depth at frame entry"]
        Blocks["blk, followingBlock: ssa.BasicBlock<br/>Block entry and fall-through targets"]
        BlockType["blockType: *wasm.FunctionType<br/>Signature of block parameters/results"]
        ClonedArgs["clonedArgs: ssa.Values<br/>Parameters for else blocks if any"]
    end
    
    Kind --> Function["controlFrameKindFunction"]
    Kind --> Loop["controlFrameKindLoop"]
    Kind --> IfWithElse["controlFrameKindIfWithElse"]
    Kind --> IfWithoutElse["controlFrameKindIfWithoutElse"]
    Kind --> Block["controlFrameKindBlock"]
    Kind --> TryTable["controlFrameKindTryTable"]
```

### Control Frame Semantics

- **Function Frame:** Represents the entire function body. The "followingBlock" is the function's return block.
- **Block Frame:** Represents a WebAssembly `block` instruction; execution continues at `followingBlock` after block completion.
- **Loop Frame:** Represents a `loop` instruction; `blk` is the loop header for branches targeting the loop.
- **If Frames:** Represent `if` instructions with or without an `else` block.

When lowering branches, the frontend locates the targeted control frame using the label index, evaluates block parameters for the target, and emits jumps to either the loop header (for loops) or the following blocks.

Sources:  
- [internal/engine/wazevo/frontend/lower.go:28-43]()  
- [internal/engine/wazevo/frontend/lower.go:62-94]()  
- [internal/engine/wazevo/frontend/lower.go:134-173]()

---

## Opcode Lowering Workflow

The main lowering loop fetches bytecode instructions and dispatches to handler logic using `lowerCurrentOpcode()`.

Sample lowering logic patterns:

### Integer Arithmetic Lowering
```go
case wasm.OpcodeI32Add, wasm.OpcodeI64Add:
    if state.unreachable {
        break
    }
    y, x := state.pop(), state.pop()
    iadd := builder.AllocateInstruction()
    iadd.AsIadd(x, y)
    builder.InsertInstruction(iadd)
    state.push(iadd.Return())
```

This pops two SSA values representing operands, creates an `Iadd` SSA instruction, inserts it into the current basic block, then pushes the result back.

### Comparison Lowering
```go
case wasm.OpcodeI32Eq, wasm.OpcodeI64Eq:
    if state.unreachable {
        break
    }
    y, x := state.pop(), state.pop()
    icmp := builder.AllocateInstruction()
    icmp.AsIcmp(x, y, ssa.IntegerCmpCondEqual)
    builder.InsertInstruction(icmp)
    state.push(icmp.Return())
```

Generates comparison instructions producing an SSA boolean result.

### Constant Instructions
```go
case wasm.OpcodeI32Const:
    c := c.readI32s()
    if state.unreachable {
        break
    }
    iconst := builder.AllocateInstruction().AsIconst32(uint32(c)).Insert(builder)
    state.push(iconst.Return())
```

Constants are lowered to corresponding `Iconst32`, `Iconst64`, `F32const`, or `F64const` SSA instructions.

Sources:  
- [internal/engine/wazevo/frontend/lower.go:182-240]()  
- [internal/engine/wazevo/frontend/lower.go:350-380]()  
- [internal/engine/wazevo/frontend/lower.go:190-230]()

---

## Memory Operations Lowering

Memory loads and stores are lowered by computing effective addresses, performing bounds checks if enabled, and generating SSA load or store instructions with explicit pointer and offset.

```mermaid
graph LR
    WasmLoad["Wasm Load Opcode"]
    GetMemBase["getMemoryBaseValue()<br/>Load base pointer from module context"]
    AddAddr["Iadd(base, addr)"]
    BoundsCheck["boundsCheckInMemory() if enabled"]
    SSALoad["ssa.OpcodeLoad with ptr and offset"]
    
    WasmLoad --> GetMemBase
    GetMemBase --> AddAddr
    AddAddr --> BoundsCheck
    BoundsCheck --> SSALoad
```

### Load Lowering Example
```go
case wasm.OpcodeI32Load:
    offset := c.readMemArg()
    addr := state.pop()
    memBase := c.getMemoryBaseValue(needsBoundsCheck)
    effectiveAddr := builder.AllocateInstruction().AsIadd(memBase, addr).Insert(builder).Return()
    if needsBoundsCheck {
        c.boundsCheckInMemory(...)
    }
    load := builder.AllocateInstruction().AsLoad(effectiveAddr, offset, ssa.TypeI32).Insert(builder)
    state.push(load.Return())
```

### Store Lowering Example
```go
case wasm.OpcodeI32Store:
    offset := c.readMemArg()
    value := state.pop()
    addr := state.pop()
    memBase := c.getMemoryBaseValue(needsBoundsCheck)
    effectiveAddr := builder.AllocateInstruction().AsIadd(memBase, addr).Insert(builder).Return()
    store := builder.AllocateInstruction().AsStore(ssa.OpcodeStore, value, effectiveAddr, offset).Insert(builder)
```

Sources:  
- [internal/engine/wazevo/frontend/lower_mem_ops.go:1-280]()  
- [internal/engine/wazevo/frontend/lower.go (relevant memory sections)]()

---

## Function Calls Lowering

Function calls are lowered differently for direct and indirect calls.

### Direct Calls

1. Read function index from bytecode.
2. Lookup function signature.
3. Pop function arguments from the stack.
4. Generate `ssa.OpcodeCall` instruction with a `FuncRef` that encodes the callee.
5. Push returned values back on the SSA stack.

```go
case wasm.OpcodeCall:
    idx := c.readI32u()
    sig := m.TypeSection[m.FunctionSection[idx]]
    args := c.popFunctionArgs(sig)
    call := builder.AllocateInstruction().AsCall(frontend.FuncIndexToFuncRef(idx), sig, args).Insert(builder)
    c.pushFunctionResults(call, sig)
```

### Indirect Calls

Indirect calls involve additional runtime verification steps:

1. Read the type index and table index.
2. Pop the table pointer and call arguments.
3. Load the function pointer from the indirect call table using the table pointer and index.
4. Verify the function type matches expected signature (runtime check).
5. Emit `ssa.OpcodeCallIndirect` instruction with function pointer operand.
6. Push returned values onto the stack.

```go
case wasm.OpcodeCallIndirect:
    typeIdx := c.readI32u()
    tblIdx := c.readI32u()
    sig := m.TypeSection[typeIdx]
    tableIndex := state.pop()
    args := c.popFunctionArgs(sig)
    fnPtr := c.loadFromTable(tableIndex, tblIdx)
    callInd := builder.AllocateInstruction().AsCallIndirect(fnPtr, sig, args).Insert(builder)
    c.pushFunctionResults(callInd, sig)
```

Sources:  
- [internal/engine/wazevo/frontend/lower_call_ops.go:10-200]()  

---

## Integration with SSA Builder

The frontend manipulates the SSA IR primarily via the `ssa.Builder` interface.

```mermaid
graph TB
    Frontend["frontend.Compiler"]
    
    subgraph SSABuilder["ssa.Builder"]
        CurrentBlock["CurrentBlock()"]
        AllocateInstr["AllocateInstruction()"]
        InsertInstr["InsertInstruction()"]
        AllocateBlock["AllocateBasicBlock()"]
        SetBlock["SetCurrentBlock()"]
        Seal["Seal(block)"]
    end
    
    Frontend --> CurrentBlock
    Frontend --> AllocateInstr
    Frontend --> InsertInstr
    Frontend --> AllocateBlock
    Frontend --> SetBlock
    Frontend --> Seal
```

### Block Management

The frontend dynamically creates and switches basic blocks to model WebAssembly control flow:

- `AllocateBasicBlock()` creates new blocks for structured constructs.
- `AddParam()` declares SSA phi-node parameters representing block arguments.
- `SetCurrentBlock()` switches the insertion point during lowering.
- `Seal()` marks the block as complete; all predecessors are known.

This is fundamental for SSA form correctness, enabling phi nodes for variables with multiple reaching definitions.

### Instruction Construction

Instructions are created and configured with builder utility methods in a fluent style:

```go
instr := builder.AllocateInstruction()
instr.AsIadd(x, y)           // configure as integer add
builder.InsertInstruction(instr)
retVal := instr.Return()
```

This reuse of pooled instruction objects avoids allocations.

Sources:  
- [internal/engine/wazevo/ssa/builder.go:1-100]()  
- [internal/engine/wazevo/frontend/lower.go:149-176]()

---

## Special Features of the Frontend

### Listener Support for Instrumentation

When function listeners for profiling or debugging are enabled (`needListener == true`), the frontend inserts calls to before and after listener trampolines around indirect calls:

```go
if needListener {
    before := listenerBeforeTrampolines[typeIndex]
    callBefore := builder.AllocateInstruction().AsCallIndirect(before, listenerSig, execCtx, args...).Insert(builder)
    
    call := builder.AllocateInstruction().AsCallIndirect(funcPtr, sig, args).Insert(builder)
    
    after := listenerAfterTrampolines[typeIndex]
    callAfter := builder.AllocateInstruction().AsCallIndirect(after, listenerSig, execCtx, results...).Insert(builder)
    
    state.pushResults(results...)
}
```

This mechanism allows tooling hooks without disturbing core lowering logic.

Sources:  
- [internal/engine/wazevo/frontend/lower_call_ops.go:250-350]()

### Loop Termination Checking

An optional runtime termination check (`ensureTermination == true`) can be injected at loop headers. It inserts calls to a special "check exit code" function pointer, enabling the runtime to interrupt infinite loops when the module is closing.

Example:

```go
case controlFrameKindLoop:
    checkExitPtr := Load(execCtx, offsets.CheckModuleExitCode)
    CallIndirect checkExitPtr with execCtx
    continue lowering loop body
```

Sources:  
- [internal/engine/wazevo/frontend/lower_control_flow_ops.go:300-350]()

### Source Offset Tracking for Debugging

When source offset info is enabled (for DWARF debug info), the frontend annotates SSA instructions with source offsets corresponding to input Wasm bytecode offsets, facilitating source maps and debugging.

```go
if needSourceOffsetInfo {
    builder.SetCurrentSourceOffset(ssa.SourceOffset(pc + wasmFunctionBodyOffsetInCodeSection))
}
```

Sources:  
- [internal/engine/wazevo/frontend/lower.go:182-190]()

---

## Opcode Support Coverage

The frontend implements a comprehensive lowering for a wide range of WebAssembly features including:

| Feature Category     | Sample Opcodes Supported                                      |
|----------------------|--------------------------------------------------------------|
| Constants            | `i32.const`, `i64.const`, `f32.const`, `f64.const`           |
| Integer Arithmetic   | `add`, `sub`, `mul`, `div_s`, `div_u`, `rem_s`, `rem_u`     |
| Integer Compare      | `eq`, `ne`, `lt_s`, `lt_u`, `gt_s`, `gt_u`, `le_s`, `le_u`, `ge_s`, `ge_u`, `eqz` |
| Bitwise Ops          | `and`, `or`, `xor`, `shl`, `shr_s`, `shr_u`, `rotl`, `rotr` |
| Floating Point       | `add`, `sub`, `mul`, `div`, `min`, `max`, `abs`, `neg`, `sqrt`, `copysign`, `ceil`, `floor`, `trunc`, `nearest` |
| Conversion Ops       | `wrap`, `extend`, `trunc`, `trunc_sat`, `convert`, `demote`, `promote`, `reinterpret` |
| Memory               | `load`, `store`, `load8/16/32_s/u`, `store8/16/32`, `memory.size`, `memory.grow`, `memory.fill`, `memory.copy`, `memory.init` |
| Control Flow         | `block`, `loop`, `if`, `br`, `br_if`, `br_table`, `return`, `call`, `call_indirect` |
| Variables            | `local.get`, `local.set`, `local.tee`, `global.get`, `global.set` |
| Tables               | `table.get`, `table.set`, `table.size`, `table.grow`, `table.fill`, `table.copy`, `table.init` |
| SIMD (v128)          | Full vector arithmetic, comparison, shuffle, extract, replace |
| Atomics              | `atomic.load`, `atomic.store`, `atomic.rmw.*`, `atomic.cmpxchg`, `memory.atomic.wait32/64`, `memory.atomic.notify` |
| Reference Types      | `ref.null`, `ref.func`, `ref.is_null`                        |
| Tail Calls           | `return_call`, `return_call_indirect`                        |

Sources:  
- [internal/engine/wazevo/frontend/lower.go:179-800]()  
- [internal/engine/wazevo/frontend/lower_vector_ops.go]()  
- [internal/engine/wazevo/frontend/lower_atomic_ops.go]()  

---

# Summary

The Wazevo frontend turns WebAssembly’s stack machine semantics into a structured SSA IR representation by managing an explicit evaluation stack and control frames. This SSA IR models control flow, locals, memory, calls, and rich WebAssembly operations. It connection to the `ssa.Builder` is essential for incremental construction and later optimization and machine code generation.

This stage crucially enables modularity — separating parsing and validation from backend-focused lowering — and facilitates advanced compiler techniques downstream.

---

# References / Sources

- [internal/engine/wazevo/frontend/lower.go:1-300]()  
- [internal/engine/wazevo/frontend/frontend.go:1-260]()  
- [internal/engine/wazevo/frontend/lower_call_ops.go:1-350]()  
- [internal/engine/wazevo/frontend/lower_control_flow_ops.go:1-400]()  
- [internal/engine/wazevo/ssa/builder.go:1-100]()  
- [internal/engine/wazevo/frontend/lower_mem_ops.go:1-280]()  
- [internal/engine/wazevo/frontend/lower_vector_ops.go]()  
- [internal/engine/wazevo/frontend/lower_atomic_ops.go]()

---

# Page: SSA Construction and Optimization

# SSA Construction and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/backend_test.go](internal/engine/wazevo/backend/backend_test.go)
- [internal/engine/wazevo/backend/isa/arm64/instr.go](internal/engine/wazevo/backend/isa/arm64/instr.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr.go](internal/engine/wazevo/backend/isa/arm64/lower_instr.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go)
- [internal/engine/wazevo/frontend/frontend_test.go](internal/engine/wazevo/frontend/frontend_test.go)
- [internal/engine/wazevo/frontend/lower.go](internal/engine/wazevo/frontend/lower.go)
- [internal/engine/wazevo/ssa/basic_block.go](internal/engine/wazevo/ssa/basic_block.go)
- [internal/engine/wazevo/ssa/builder.go](internal/engine/wazevo/ssa/builder.go)
- [internal/engine/wazevo/ssa/builder_test.go](internal/engine/wazevo/ssa/builder_test.go)
- [internal/engine/wazevo/ssa/instructions.go](internal/engine/wazevo/ssa/instructions.go)
- [internal/engine/wazevo/ssa/pass.go](internal/engine/wazevo/ssa/pass.go)
- [internal/engine/wazevo/ssa/pass_blk_layouts.go](internal/engine/wazevo/ssa/pass_blk_layouts.go)
- [internal/engine/wazevo/ssa/pass_blk_layouts_test.go](internal/engine/wazevo/ssa/pass_blk_layouts_test.go)
- [internal/engine/wazevo/ssa/pass_cfg.go](internal/engine/wazevo/ssa/pass_cfg.go)
- [internal/engine/wazevo/ssa/pass_cfg_test.go](internal/engine/wazevo/ssa/pass_cfg_test.go)
- [internal/engine/wazevo/ssa/pass_test.go](internal/engine/wazevo/ssa/pass_test.go)
- [internal/engine/wazevo/ssa/vs.go](internal/engine/wazevo/ssa/vs.go)
- [internal/engine/wazevo/ssa/vs_test.go](internal/engine/wazevo/ssa/vs_test.go)
- [internal/engine/wazevo/testcases/testcases.go](internal/engine/wazevo/testcases/testcases.go)

</details>



This document details the construction and optimization phases of the Static Single Assignment (SSA) intermediate representation in the Wazevo compiler component of wazero. After WebAssembly bytecode is parsed and validated (see [Frontend: WebAssembly to SSA](#4.2)), the compiler lowers the bytecode into SSA form, applying key optimization passes before handing off to backend code generation (see [Backend Architecture](#4.4)).

Rather than traditional PHI instructions, Wazevo SSA uses *block arguments* to explicitly represent merging values at control-flow join points, which simplifies subsequent optimization and lowering.

---

## SSA Builder Architecture

At the core of SSA construction is the `Builder` interface, designed to manage the SSA function's control flow graph (CFG), values, and instructions. This interface is concretely implemented by the `builder` struct defined in [internal/engine/wazevo/ssa/builder.go:12-138]().

The builder manages several pools for efficient reuse of objects, tracks variable-to-value mappings, and exposes methods for controlling SSA blocks and instructions.

```mermaid
graph TB
    subgraph "Builder Interface & Data"
        Builder["Builder (builder struct)"]
        BBPool["basicBlocksPool (wazevoapi.Pool[basicBlock])"]
        InstrPool["instructionsPool (wazevoapi.Pool[Instruction])"]
        VarLengthPool["varLengthPool (wazevoapi.VarLengthPool[Value])"]
        ValuesInfo["valuesInfo []ValueInfo"]
        VarMap["Variable → Value mapping"]
        NextValueID["nextValueID (ValueID counter)"]
        ReturnBlock["returnBlk (special basicBlock)"]
    end
    
    Builder --> BBPool
    Builder --> InstrPool
    Builder --> VarLengthPool
    Builder --> ValuesInfo
    Builder --> VarMap
    Builder --> NextValueID
    Builder --> ReturnBlock
    
    BBPool --> BB1["basicBlock instance"]
    BBPool --> BBN["..."]
    
    InstrPool --> Instr1["Instruction instance"]
    InstrPool --> InstrN["..."]
```

**Diagram: SSA Builder Core Data Structures**

- `basicBlocksPool`: Object pool managing the lifecycle of SSA basic blocks with reuse to minimize GC overhead.
- `instructionsPool`: Pool to reuse SSA instruction objects.
- `varLengthPool`: Supports variable-length storage of values (e.g., instruction arguments).
- `valuesInfo`: Metadata per SSA value such as reference counts and aliasing for PHI elimination.
- `Variable→Value` map: Tracks the latest SSA value bound to each logical variable.
- `nextValueID`: Atomic counter generating unique IDs for SSA values.
- `returnBlk`: Special block used to represent function exit points.

Sources: [internal/engine/wazevo/ssa/builder.go:141-207](), [internal/engine/wazevo/ssa/basic_block.go:11-73]()

---

## Basic Blocks and Instructions

In SSA, each *basic block* (`basicBlock`) represents a linear sequence of instructions with a single entry and exit point. Blocks contain parameters to hold incoming values from predecessors — the SSA form’s way of encoding PHIs.

```mermaid
graph LR
    subgraph "basicBlock Structure"
        BB["basicBlock (ID)"]
        Params["params []Value (block parameters)"]
        RootInstr["rootInstr (*Instruction): first instruction"]
        LastInstr["lastInstr (*Instruction): terminator"]
        Preds["preds []basicBlock: predecessors"]
        Succs["succs []basicBlock: successors"]
    end
    
    BB --> Params
    BB --> RootInstr
    BB --> LastInstr
    BB --> Preds
    BB --> Succs
    
    RootInstr --> I1["Instruction"]
    I1 --> I2["Instruction"]
    I2 --> I3["Instruction"]
    I3 --> LastInstr
```

**Diagram: Basic Block and Instruction Layout**

Blocks have dynamically linked instructions from `rootInstr` to `lastInstr`. The last instruction is a terminator, such as a jump or return.

Each instruction (`Instruction` struct) is a flattened representation of different SSA operations distinguished by the `Opcode` field.

Key fields of an instruction include:

- `opcode`: Operation kind (e.g., add, branch, call).
- Arguments: `v`, `v2`, `v3` for up to three operands, and `vs` for variable-length arguments.
- Returns: Single return value `rValue` or multiple in `rValues`.
- Doubly linked list pointers `prev`, `next` for instruction sequencing.

```mermaid
classDiagram
  class Instruction {
    +Opcode opcode
    +Value v, v2, v3
    +Values vs
    +Value rValue
    +Values rValues
    +*Instruction prev
    +*Instruction next
  }
```

Sources: [internal/engine/wazevo/ssa/basic_block.go:82-146](), [internal/engine/wazevo/ssa/instructions.go:14-91]()

---

## SSA Construction Process

The SSA builder is invoked primarily by the frontend lowering pass ([internal/engine/wazevo/frontend/lower.go:146-173]()). It incrementally builds SSA as follows:

```mermaid
sequenceDiagram
  participant Frontend as frontend.Compiler
  participant Builder as ssa.Builder
  participant Block as BasicBlock
  participant Instr as Instruction

  Frontend->>Builder: AllocateBasicBlock()
  Builder-->>Frontend: Block

  Frontend->>Builder: SetCurrentBlock(Block)
  
  Frontend->>Builder: DeclareVariable(Type)
  Builder-->>Frontend: Variable
  
  Frontend->>Builder: AllocateInstruction()
  Builder-->>Frontend: Instruction
  
  Frontend->>Instr: Configure instruction (e.g., AsIconst32, AsIadd)
  Frontend->>Builder: InsertInstruction(Instruction)
  Builder->>Block: InsertInstruction(Instruction)
  
  Frontend->>Builder: DefineVariable(Variable, Value, Block)
  Builder->>Builder: Update Variable→Value mapping
  
  Frontend->>Builder: MustFindValue(Variable)
  Builder-->>Frontend: Current Value of Variable
  
  Frontend->>Builder: Seal(Block)
  Builder: Mark block sealed, insert PHI parameters if needed
```

Flow details:

1. **Block Allocation**: New blocks created with `AllocateBasicBlock` [internal/engine/wazevo/ssa/builder.go:384-390]().
2. **Variable Declaration**: `DeclareVariable` creates variables representing locals or labels [internal/engine/wazevo/ssa/builder.go:407-410]().
3. **Instruction Allocation**: `AllocateInstruction` fetches reusable instruction objects [internal/engine/wazevo/ssa/builder.go:444-447]().
4. **Insertion**: `InsertInstruction` links instructions to the current block [internal/engine/wazevo/ssa/builder.go:471-473]().
5. **Variable Definition**: Binding latest SSA values to variables [internal/engine/wazevo/ssa/builder.go:412-419]().
6. **Variable Lookup with PHI Insertion**: `MustFindValue` recursively resolves variable values, inserting incomplete or final PHI parameters (block arguments) [internal/engine/wazevo/ssa/builder.go:501-568]().
7. **Seal Blocks**: Finalizes a block when all predecessors are known and completes PHI insertion [internal/engine/wazevo/ssa/builder.go:596-625]().

Sources: [internal/engine/wazevo/frontend/lower.go:146-173](), [internal/engine/wazevo/ssa/builder.go:384-625]()

### Variable-to-Value Resolution and PHI Insertion

When a variable is read via `MustFindValue`, the builder performs:

| Case                                     | Action                                        |
|------------------------------------------|-----------------------------------------------|
| Local definition in current block exists | Return the value immediately                  |
| Single predecessor block                  | Recursively lookup variable in that predecessor |
| Multiple predecessors & block sealed     | Insert a block parameter (PHI) and use it     |
| Multiple predecessors & block unsealed   | Insert incomplete PHI and resolve later        |

Incomplete PHIs are placeholders that get resolved once the block is sealed. This ensures SSA form correctness even when CFG is built incrementally.

Sources: [internal/engine/wazevo/ssa/builder.go:501-568]()

---

## Optimization Pass Pipeline

After construction, `RunPasses` executes SSA optimization and analysis passes in a carefully ordered sequence, defined in [internal/engine/wazevo/ssa/pass.go:9-20]():

```mermaid
graph TB
    Start["SSA Construction Complete"]
    
    subgraph "Pre-Layout Passes"
        P1["passSortSuccessors<br/>Deterministic successor order"]
        P2["passDeadBlockEliminationOpt<br/>Remove unreachable blocks"]
        P3["passCalculateImmediateDominators<br/>Compute dominator tree"]
        P4["passRedundantPhiEliminationOpt<br/>Remove redundant PHIs"]
        P5["passNopInstElimination<br/>Remove no-op instructions"]
        P6["passDeadCodeEliminationOpt<br/>Remove unused instructions"]
    end
    
    subgraph "Layout Pass"
        P7["passLayoutBlocks<br/>Optimized block order"]
    end
    
    subgraph "Post-Layout Passes"
        P8["passCriticalEdgeSplit<br/>Split critical CFG edges"]
        P9["passBuildLoopNestingForest<br/>Identify natural loops"]
        P10["passBuildDominatorTree<br/>Recompute dominators"]
        P11["markFallthroughJumps<br/>Annotate fallthrough branches"]
    end
    
    Start --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8 --> P9 --> P10 --> P11
```

- **Pre-Layout Passes**: Prepare CFG and eliminate dead/redundant code.
- **Layout Pass**: Optimize basic block ordering for locality and fallthroughs.
- **Post-Layout Passes**: Handle critical edges, loop analysis, and dominator info finalization.

Sources: [internal/engine/wazevo/ssa/pass.go:9-75]()

---

## Dead Code Elimination (DCE)

The `passDeadCodeEliminationOpt` removes instructions producing unused values.

```mermaid
graph TB
    Start["All instructions marked dead"]
    MarkLive["Mark instructions with side effects as live"]
    Worklist["Worklist of live instructions"]
    ProcessArgs["For each live instr, mark arg-defining instr live"]
    AddToWorklist["Add newly marked instructions to worklist"]
    WorklistEmpty{"Worklist empty?"}
    Sweep["Remove dead instructions"]

    Start --> MarkLive --> Worklist
    Worklist --> WorklistEmpty
    WorklistEmpty -- No --> ProcessArgs --> AddToWorklist --> Worklist
    WorklistEmpty -- Yes --> Sweep
```

The algorithm proceeds:

1. Initially marks all instructions as dead.
2. Marks instructions with side effects (e.g., stores, calls, branches) live.
3. Iteratively marks instructions producing values used by live instructions.
4. Repeats until no new instructions become live.
5. Sweeps dead instructions out of basic blocks and pools them.

DCE also assigns an `InstructionGroupID` to partition instructions such that only instructions within the same group can be freely reordered during lowering. Each side-effect instruction increases the group ID, ensuring optimization correctness.

Sources: [internal/engine/wazevo/ssa/pass.go:183-350](), [internal/engine/wazevo/ssa/instructions.go:93-105]()

---

## Redundant PHI Elimination

Redundant PHIs—block parameters whose incoming values are identical from all predecessors—are eliminated by `passRedundantPhiEliminationOpt`.

```mermaid
graph TB
    subgraph "Before Optimization"
        B0["blk0: (v0, v1)"]
        B1["blk1"]
        B2["blk2"]
        B3["blk3: (v10, v11)"]
        
        B0 --> B1
        B0 --> B2
        B1 -->|"Jump blk3, v2, v3"| B3
        B2 -->|"Jump blk3, v2, v3"| B3
    end
    
    subgraph "After Optimization"
        B0A["blk0: (v0, v1)"]
        B1A["blk1"]
        B2A["blk2"]
        B3A["blk3: ()"]
        Note["Aliased: v10 → v2, v11 → v3"]
        
        B0A --> B1A
        B0A --> B2A
        B1A -->|"Jump blk3"| B3A
        B2A -->|"Jump blk3"| B3A
    end
```

The pass performs:

1. Identifies parameters where all incoming values are the same (excluding self-references).
2. Records these redundant parameters with the unique aliased value.
3. Updates the `alias` field of `valuesInfo` so uses of these redundant PHIs redirect to the alias.
4. Removes the parameters from block and the corresponding arguments from predecessor branches.

This reduces register pressure and simplifies CFG, benefitting later optimizations.

Sources: [internal/engine/wazevo/ssa/pass.go:59-181](), [internal/engine/wazevo/ssa/builder.go:209-223]()

---

## Control Flow Analysis

### Dominator Tree Construction

The immediate dominator (idom) tree is built in `passCalculateImmediateDominators` using a classic fixed-point algorithm (see [internal/engine/wazevo/ssa/pass_cfg.go:12-120]()): 

```mermaid
graph TB
    Entry["Entry Block (idom = self)"]:::entry
    
    B1["Block 1 (idom = Entry)"]
    B2["Block 2 (idom = Entry)"]
    B3["Block 3 (idom = Entry)"]
    B4["Block 4 (idom = B3)"]
    
    Entry --> B1
    Entry --> B2
    B1 --> B3
    B2 --> B3
    B3 --> B4
    
    classDef entry fill:#ffffff;
```

Steps:

- Initialize entry block to dominate itself; all others undefined.
- Iteratively compute the intersection of predecessors' dominators per block.
- Perform until stable.

The dominator tree aids various analyses, such as PHI insertion and loop detection.

A sparse dominator representation is also constructed for efficient Lowest Common Ancestor queries.

Sources: [internal/engine/wazevo/ssa/pass_cfg.go:12-120](), [internal/engine/wazevo/ssa/builder.go:178-180]()

### Loop Nesting Forest Construction

The `passBuildLoopNestingForest` detects natural loops by identifying back edges where a target dominates its source.

```mermaid
graph TB
    B0["blk0 Entry"]
    B1["blk1 Loop Header"]
    B2["blk2 Loop Body"]
    B3["blk3 Exit"]
    
    B0 --> B1
    B1 --> B2
    B2 -->|Back Edge| B1
    B1 --> B3
    
    subgraph "Loop Nesting"
        L1["Loop header=blk1"]
    end
    
    class B1 fill:#ffffff;
```

Loop detection:

- Finds back edges (`src → dst`) where `dst` dominates `src`.
- Forms the loop body as blocks reachable from the source back to the destination.
- Builds a hierarchy if loops are nested.
- Stores loop roots for later optimizations like register allocation and code motion.

Sources: [internal/engine/wazevo/ssa/pass_cfg.go:252-358](), [internal/engine/wazevo/ssa/builder.go:185]()

---

## Block Layout Optimization

The `passLayoutBlocks` pass rearranges basic blocks to improve code locality and reduce jumps.

```mermaid
graph LR
    subgraph "Original CFG Order"
        O0["blk0"]
        O2["blk2"]
        O1["blk1"]
        O3["blk3"]
    end
    
    subgraph "Optimized Order"
        N0["blk0"]
        N1["blk1"]
        N2["blk2"]
        N3["blk3"]
    end
    
    O0 -- "unconditional jump" --> O1
    N0 -- "fallthrough" --> N1
    N1 -- "fallthrough" --> N2
```

The pass heuristically:

- Starts from reverse post-order as baseline.
- Chains blocks so unconditional jump targets are placed immediately after source.
- Orders conditional jump targets by jump probability (taken/not taken).
- Removes jumps to fallthrough blocks.
- Inverts conditional branches when it improves fallthrough layout.

**Branch Inversion Example**

```mermaid
graph TB
    subgraph "Before Inversion"
        B1["blk1: Brnz cond, blkT"]
        B2["blk2 (fallthrough)"]
        BT["blkT (taken)"]
        B1 -- "not taken" --> B2
        B1 -- "taken (jump)" --> BT
    end
    
    subgraph "After Inversion"
        B1B["blk1: Brz cond, blk2"]
        BTB["blkT (fallthrough)"]
        B2B["blk2"]
        B1B -- "taken (jump)" --> B2B
        B1B -- "not taken" --> BTB
    end
```

Inversion happens when the taken target immediately follows the branch instruction, improving fallthrough and branch prediction.

Additionally, `passCriticalEdgeSplit` inserts trampoline blocks on edges from blocks with multiple successors to blocks with multiple predecessors. This simplifies register allocation and backend lowering.

Sources: [internal/engine/wazevo/ssa/pass_blk_layouts.go:10-467]()

---

## Value and Type System

SSA values (`Value`) are uniquely identified by `ValueID`. Each value is strongly typed with one of:

| Type    | Width | Description               |
|---------|-------|---------------------------|
| `TypeI32` | 32-bit | Integer or boolean         |
| `TypeI64` | 64-bit | Integer or pointer-sized   |
| `TypeF32` | 32-bit | Single-precision float     |
| `TypeF64` | 64-bit | Double-precision float     |
| `TypeV128`| 128-bit| SIMD vector value          |

`ValueInfo` structures track per-value metadata such as reference counts and aliases (used for PHI elimination and value replacement):

```go
type ValueInfo struct {
    RefCount uint32  // Number of uses of the value
    alias    Value   // Aliased value for PHI elimination
}
```

Variables (`Variable` type) represent source-level variables (WebAssembly locals), carrying encoded type information in upper bits for efficient management.

Sources: [internal/engine/wazevo/ssa/vs.go:1-128](), [internal/engine/wazevo/ssa/builder.go:167-175](), [internal/engine/wazevo/ssa/builder.go:209-214]()

---

## Integration with Frontend and Backend

The SSA builder acts as the core intermediate layer between the frontend lowering and the backend instruction selection, register allocation, and encoding:

```mermaid
graph LR
    subgraph "Frontend"
        Wasm["WebAssembly Bytecode"]
        Frontend["frontend.Compiler (lower.go)"]
    end
    
    subgraph "SSA Builder"
        Builder["ssa.Builder interface"]
        Passes["Optimization Passes (RunPasses)"]
        RPO["reversePostOrderedBasicBlocks"]
    end
    
    subgraph "Backend"
        Machine["backend.Machine (ISA-specific)"]
        Regalloc["Register Allocator"]
        Encode["Binary Encoder"]
    end
    
    Wasm --> Frontend
    Frontend --> Builder
    Builder --> Passes
    Passes --> RPO
    RPO --> Machine
    Machine --> Regalloc
    Regalloc --> Encode
```

- The frontend constructs SSA by calling builder methods during opcode lowering.
- After `RunPasses`, the backend iterates over CFG blocks in reverse post-order for lowering.
- The backend relies on `ValuesInfo()` for reference counts and aliasing info during lowering and register allocation.
- Efficient `VarLengthPool` usage optimizes argument and parameter slice handling.

Sources: [internal/engine/wazevo/frontend/lower.go:146-173](), [internal/engine/wazevo/ssa/pass.go:9-20](), [internal/engine/wazevo/ssa/builder.go:769-797]()

---

# Summary

Wazevo's SSA construction and optimization is architected around an efficient, pooled `builder` implementing the `Builder` interface. It uses block arguments instead of explicit PHI instructions for merge values, maintaining strong typing and a rich value metadata system. The SSA CFG is refined through passes like dead code elimination, redundant PHI removal, CFG layout optimization, dominance and loop analysis. This design ensures a well-formed and optimized SSA IR for generating high-performance machine code on multiple target architectures.

---

# References

- SSA Builder interface and implementation: [internal/engine/wazevo/ssa/builder.go:12-625]()
- Instruction and BasicBlock layout: [internal/engine/wazevo/ssa/instructions.go:14-91](), [internal/engine/wazevo/ssa/basic_block.go:82-146]()
- Frontend lowering integration: [internal/engine/wazevo/frontend/lower.go:146-173]()
- Optimization Pass pipeline and passes: [internal/engine/wazevo/ssa/pass.go:9-75]()
- Dead code elimination: [internal/engine/wazevo/ssa/pass.go:183-350]()
- Redundant PHI elimination: [internal/engine/wazevo/ssa/pass.go:59-181]()
- Dominator tree and loop nesting: [internal/engine/wazevo/ssa/pass_cfg.go:12-120](), [internal/engine/wazevo/ssa/pass_cfg.go:252-358]()
- Block layout optimizations: [internal/engine/wazevo/ssa/pass_blk_layouts.go:10-467]()
- Value and Variable types: [internal/engine/wazevo/ssa/vs.go:1-128](), [internal/engine/wazevo/ssa/builder.go:167-175]()
- Backend integration: [internal/engine/wazevo/frontend/lower.go:150-176](), [internal/engine/wazevo/ssa/builder.go:769-797]()

Sources:  
- internal/engine/wazevo/frontend/lower.go:12-176  
- internal/engine/wazevo/ssa/builder.go:12-625, 769-797  
- internal/engine/wazevo/ssa/basic_block.go:82-146  
- internal/engine/wazevo/ssa/instructions.go:14-91, 93-105  
- internal/engine/wazevo/ssa/pass.go:9-75, 183-350  
- internal/engine/wazevo/ssa/pass_cfg.go:12-120, 252-358  
- internal/engine/wazevo/ssa/pass_blk_layouts.go:10-467  
- internal/engine/wazevo/ssa/vs.go:1-128

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/compiler.go](internal/engine/wazevo/backend/compiler.go)
- [internal/engine/wazevo/backend/compiler_lower.go](internal/engine/wazevo/backend/compiler_lower.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go](internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go)
- [internal/engine/wazevo/backend/isa/arm64/machine.go](internal/engine/wazevo/backend/isa/arm64/machine.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_test.go](internal/engine/wazevo/backend/isa/arm64/machine_test.go)
- [internal/engine/wazevo/backend/isa/arm64/util_test.go](internal/engine/wazevo/backend/isa/arm64/util_test.go)
- [internal/engine/wazevo/backend/machine.go](internal/engine/wazevo/backend/machine.go)
- [internal/engine/wazevo/backend/machine_test.go](internal/engine/wazevo/backend/machine_test.go)
- [internal/engine/wazevo/backend/regalloc/api.go](internal/engine/wazevo/backend/regalloc/api.go)
- [internal/engine/wazevo/backend/regalloc/api_test.go](internal/engine/wazevo/backend/regalloc/api_test.go)
- [internal/engine/wazevo/backend/regalloc/reg.go](internal/engine/wazevo/backend/regalloc/reg.go)
- [internal/engine/wazevo/backend/regalloc/reg_test.go](internal/engine/wazevo/backend/regalloc/reg_test.go)
- [internal/engine/wazevo/backend/regalloc/regalloc.go](internal/engine/wazevo/backend/regalloc/regalloc.go)
- [internal/engine/wazevo/backend/regalloc/regalloc_test.go](internal/engine/wazevo/backend/regalloc/regalloc_test.go)
- [internal/engine/wazevo/backend/regalloc/regset.go](internal/engine/wazevo/backend/regalloc/regset.go)

</details>





## Purpose and Scope

This document describes the backend architecture of the Wazevo compiler within wazero, emphasizing its abstraction layer that supports multiple ISA implementations and instruction selection. The backend transforms the platform-independent SSA intermediate representation into ISA-specific machine instructions, coordinates register allocation, and emits executable machine code.

For a full overview of earlier compilation stages and following components, refer to:
- [Compilation Pipeline](#4.1)
- [SSA Construction and Optimization](#4.3)
- [ARM64 Backend](#4.5)
- [AMD64 Backend](#4.6)
- [Register Allocation](#4.7)

---

## Backend Machine Interface

The core abstraction of the backend is the `backend.Machine` interface. Each ISA-specific backend implements this interface to bridge the generic SSA input from the frontend to concrete machine instructions and encoding.

### Interface Overview

```mermaid
graph TB
    Compiler["backend.Compiler<br/>(Frontend SSA)"]
    MachineInterface["backend.Machine<br/>(Interface)"]
    ARM64Machine["arm64.machine<br/>(ARM64 Backend)"]
    AMD64Machine["amd64.machine<br/>(AMD64 Backend)"]
    
    Compiler -->|"LowerInstr()"| MachineInterface
    Compiler -->|"LowerBranch()"| MachineInterface
    Compiler -->|"RegAlloc()"| MachineInterface
    Compiler -->|"Encode()"| MachineInterface
    
    MachineInterface -->|implements| ARM64Machine
    MachineInterface -->|implements| AMD64Machine
    
    ARM64Machine -->|"produces"| ARM64Instrs["ARM64 Instructions<br/>branch, ALU, FP, vectors"]
    AMD64Machine -->|"produces"| AMD64Instrs["AMD64 Instructions<br/>jump, ALU, SSE, AVX"]
```

The `backend.Machine` interface defines a comprehensive contract for lowering, register allocation, and encoding:

| Method | Purpose | Compilation Phase |
|--------|---------|-------------------|
| `Reset()` | Reset machine state for new function | Initialization |
| `SetCompiler(backend.Compiler)` | Set compiler context | Initialization |
| `SetCurrentABI(*backend.FunctionABI)` | Setup calling convention | Initialization |
| `StartLoweringFunction(maxBlockID ssa.BasicBlockID)` | Prepare for lowering | Lowering |
| `StartBlock(ssa.BasicBlock)` | Begin SSA block lowering | Lowering |
| `LowerInstr(*ssa.Instruction)` | Lower SSA instruction to ISA instructions | Lowering |
| `LowerSingleBranch(*ssa.Instruction)` | Lower unconditional branch | Lowering |
| `LowerConditionalBranch(*ssa.Instruction)` | Lower conditional branch | Lowering |
| `EndBlock()` | Finish basic block | Lowering |
| `LinkAdjacentBlocks(prev, next ssa.BasicBlock)` | Link sequential blocks | Lowering |
| `FlushPendingInstructions()` | Emit buffered instructions | Lowering |
| `RegAlloc()` | Perform register allocation | Optimization |
| `PostRegAlloc()` | Finalization after register allocation | Optimization |
| `Encode(ctx context.Context) error` | Encode instructions to binary | Encoding |

Sources: [internal/engine/wazevo/backend/machine.go:13-118](), [internal/engine/wazevo/backend/isa/arm64/machine.go:16-103](), [internal/engine/wazevo/backend/compiler.go:1-110]()

---

## Backend Compilation Lifecycle

The backend operates through sequential compilation stages transforming SSA IR into executable code:

```mermaid
graph LR
    SSA["SSA IR Input<br/>BasicBlocks + Instructions"]
    
    subgraph "Lowering Phase"
        Init["StartLoweringFunction(maxBlockID)"]
        BlockLoop["Iterate BasicBlocks (Reverse Post-order)"]
        StartBlock["StartBlock"]
        InstrLoop["Iterate Instructions (Reverse)"]
        LowerInstr["LowerInstr(*ssa.Instruction)"]
        LowerBranches["LowerSingleBranch / LowerConditionalBranch"]
        EndBlock["EndBlock"]
        LinkBlocks["LinkAdjacentBlocks"]
    end
    
    subgraph "Optimization Phase"
        RegAlloc["RegAlloc() - Register Allocation"]
        SpillReload["Insert Spill/Reload Instructions"]
        PrologueEpilogue["Setup Prologue/Epilogue"]
    end
    
    subgraph "Encoding Phase"
        Relocations["Resolve Relocations"]
        Encode["Encode() - Generate Machine Code"]
        Binary["Machine Code Binary"]
    end
    
    SSA --> Init
    Init --> BlockLoop
    BlockLoop --> StartBlock
    StartBlock --> InstrLoop
    InstrLoop --> LowerInstr
    InstrLoop --> LowerBranches
    LowerInstr --> EndBlock
    LowerBranches --> EndBlock
    EndBlock --> LinkBlocks
    LinkBlocks --> RegAlloc
    RegAlloc --> SpillReload
    SpillReload --> PrologueEpilogue
    PrologueEpilogue --> Relocations
    Relocations --> Encode
    Encode --> Binary
```

The lowering phase traverses SSA basic blocks in reverse post-order, lowering each instruction in reverse order (from last to first) to facilitate instruction merging and optimization.

Sources: [internal/engine/wazevo/backend/isa/arm64/machine.go:224-260](), [internal/engine/wazevo/backend/isa/amd64/machine.go:224-265]()

---

## Instruction Representation

Backends define ISA-specific instruction types, each implementing `regalloc.Instr` for register allocation. These types define operands, instruction kind, and linkage for building instruction streams.

### ARM64 Instruction Structure

```mermaid
flowchart LR
    ARM64Instr["arm64.instruction"]
    ARM64Fields["Fields:<br/>kind instructionKind,<br/>rd regalloc.VReg,<br/>rn, rm operand,<br/>u1, u2 uint64<br/>prev, next *instruction"]
    ARM64Examples["65+ kinds: aluRRR, fpuRRR, store64, vecRRR, br, call, etc."]
    
    ARM64Instr --> ARM64Fields
    ARM64Instr --> ARM64Examples
```

- `kind` discriminates instructions (e.g., `aluRRR`, `call`, `condBr`).
- Operands encoded in fields `rd` destination register, `rn`, `rm` source operands.
- Doubly linked lists enable insertion and traversal.

Sources: [internal/engine/wazevo/backend/isa/arm64/instr.go:14-37](), [internal/engine/wazevo/backend/isa/arm64/instr.go:100-260]()

### AMD64 Instruction Structure

```mermaid
flowchart LR
    AMD64Instr["amd64.instruction"]
    AMD64Fields["Fields:<br/>kind instructionKind,<br/>op1, op2 operand,<br/>u1, u2 uint64,<br/>b1 bool,<br/>prev, next *instruction"]
    AMD64Examples["50+ kinds: aluRmiR, xmmRmR, movRR, cmpRmiR, jmp, call, etc."]
    
    AMD64Instr --> AMD64Fields
    AMD64Instr --> AMD64Examples
```

- Supports complex x86 addressing modes via `op1`, `op2` operands.
- `b1` flag indicates operand size or variant.
- Linked list structure for instruction sequencing.

Sources: [internal/engine/wazevo/backend/isa/amd64/instr.go:11-18]()

---

## Instruction Selection (Lowering)

Instruction selection is a core backend responsibility where SSA instructions are mapped to ISA machine instructions. It includes simple direct mappings, instruction merging (tree matching), and multi-instruction expansions.

```mermaid
graph TB
    SSAInstr["ssa.Instruction<br/>(Opcode + Args)"]
    
    subgraph "Backend Machine"
        LowerInstr["LowerInstr(*ssa.Instruction)"]
        OpcodeSwitch["Switch on Opcode"]
        
        subgraph "Simple Lowering"
            SimpleMap["1:1 Mapping<br/>(e.g., Iadd → ADD)"]
        end
        
        subgraph "Complex Lowering"
            TreeMatch["Tree Matching<br/>(Merge load + add)"]
            Expansion["1:N Expansion<br/>(Division → check + IDIV)"]
            HelperCall["Helper Call Sequences<br/>(e.g., FcvtToInt)"]
        end
        
        subgraph "Output"
            Emit["Allocate and Insert Instructions"]
            InstrList["Linked Instruction List"]
        end
    end
    
    SSAInstr --> LowerInstr
    LowerInstr --> OpcodeSwitch
    OpcodeSwitch --> SimpleMap
    OpcodeSwitch --> TreeMatch
    OpcodeSwitch --> Expansion
    OpcodeSwitch --> HelperCall
    SimpleMap --> Emit
    TreeMatch --> Emit
    Expansion --> Emit
    HelperCall --> Emit
    Emit --> InstrList
```

### Simple Instruction Lowering

Direct 1:1 mappings:

**ARM64 Example (Integer Add):**

```go
case ssa.OpcodeIadd:
    m.lowerSubOrAdd(instr, true /* isAdd */)
```

Lowering creates `aluRRR` instruction for add with registers.

**AMD64 Example:**

```go
case ssa.OpcodeIadd:
    m.lowerAluRmiROp(instr, aluRmiROpcodeAdd)
```

Lowering uses `aluRmiR` (register/memory/immediate) operands.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:163-165](), [internal/engine/wazevo/backend/isa/amd64/machine.go:488-500]()

### Instruction Merging (Tree Matching)

Patterns like load + add are fused:

- ARM64 uses addressing modes to fold add into load.
- AMD64 uses memory operand addressing in ALU instructions.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:1-8](), [internal/engine/wazevo/backend/isa/amd64/machine.go:490-550]()

### Complex Multi-Instruction Lowering

Some SSA ops (division, conversions) become multi-instruction sequences, handling runtime checks:

**ARM64 Integer Division Lowering:**

- Generate instructions for division-by-zero check.
- Overflow check for INT_MIN / -1.
- Final IDIV operation.

**AMD64:**

- Generate a pseudo-instruction `idivRemSequence`.
- Expands into checks, `mov`, `cqo`, `idiv` sequence.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:341-347](), [internal/engine/wazevo/backend/isa/amd64/machine.go:494-510]()

### Branch Lowering & Fusion

Conditional and unconditional branches are lowered specially:

- Conditional branches decode SSA condition to ISA condition flags.
- ARM64 uses SUBS, FCMP, TST to set condition flags.
- AMD64 uses CMP, UCOMISS, TEST.
- SSA conditional branches fused with comparison if safe, avoiding moves.

```mermaid
graph TB
    SSA["ssa.OpcodeBrz / OpcodeBrnz"]
    CondValue["Condition Value Def"]
    subgraph Patterns
        Icmp["ssa.OpcodeIcmp?"]
        Fcmp["ssa.OpcodeFcmp?"]
        Generic["Generic Value"]
    end
    subgraph ARM64
        LSubs["lowerIcmpToFlag(SUBS/ANDS)"]
        LFcmp["lowerFcmpToFlag(FCMP)"]
        LTest["Test value with TST/CMP"]
        CondBr["Conditional Branch B.cond"]
    end
    subgraph AMD64
        ICmp["lowerIcmpToFlag(CMP)"]
        FCmp["lowerFcmpToFlags(UCOMISS/UCOMISD)"]
        Test["Test value with TEST/CMP"]
        JmpIf["Conditional Jump Jcc"]
    end
    
    SSA --> CondValue
    CondValue -->|Icmp| Icmp
    CondValue -->|Fcmp| Fcmp
    CondValue -->|Generic| Generic
    
    Icmp --> ARM64.LSubs --> ARM64.CondBr
    Fcmp --> ARM64.LFcmp --> ARM64.CondBr
    Generic --> ARM64.LTest --> ARM64.CondBr
    
    Icmp --> AMD64.ICmp --> AMD64.JmpIf
    Fcmp --> AMD64.FCmp --> AMD64.JmpIf
    Generic --> AMD64.Test --> AMD64.JmpIf
```

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:70-124](), [internal/engine/wazevo/backend/isa/amd64/machine.go:392-470]()

---

## Integration with Register Allocator

The backend cooperates with the generic linear scan register allocator (`regalloc.Allocator`), which works on `Instr` and `Block` abstractions.

### Integration Flow

```mermaid
graph TB
    LoweringDone["Lowering Complete"]
    SetupRegAlloc["Setup regalloc.Function"]
    RegAlloc["regalloc Allocator::RegAlloc()"]
    Liveness["Compute liveness (Defs(), Uses())"]
    LinearScan["Linear Scan Allocation"]
    SpillDecisions["Decide spills & reloads"]
    InsertSpills["StoreRegisterAfter()"]
    InsertReloads["ReloadRegisterBefore()"]
    InsertMoves["InsertMoveBefore()"]
    FinalCode["Instructions with physical registers & spill code"]

    LoweringDone --> SetupRegAlloc --> RegAlloc
    RegAlloc --> Liveness --> LinearScan --> SpillDecisions
    SpillDecisions --> InsertSpills & InsertReloads & InsertMoves
    InsertSpills & InsertReloads & InsertMoves --> FinalCode
```

`regalloc.Instr` interface implemented by backend instruction types includes:
- `Defs(*[]VReg) []VReg`, `Uses(*[]VReg) []VReg`
- `AssignDef(VReg)`, `AssignUse(index int, VReg)`
- Flags for `IsCopy()`, `IsCall()`, `IsIndirectCall()`, `IsReturn()`

The backend populates these methods to enable register allocator to perform spilling, coalescing, and allocating real registers.

Sources: [internal/engine/wazevo/backend/regalloc/api.go:8-130](), [internal/engine/wazevo/backend/isa/arm64/machine.go:220-300]()

### Register Information

Each backend provides a `regInfo` structure describing supported registers, allocation preferences, and ABI conventions:

- ARM64 has 28 allocatable integer registers, 32 floating-point/vector registers.
- AMD64 backend supports typical x86-64 general purpose and XMM registers.

Sources: [internal/engine/wazevo/backend/isa/arm64/regalloc.go](), [internal/engine/wazevo/backend/regalloc/reg.go:1-124]()

### Spill and Reload Insertion

When the allocator decides to spill a virtual register, it calls back to backend methods to insert appropriate load/store instructions.

**ARM64 Spill Example:**

```go
StoreRegisterAfter(v VReg, instr Instr) {
    store := allocateInstr()
    store.asStore(...)
    insertAfter(instr, store)
}
ReloadRegisterBefore(v VReg, instr Instr) {
    load := allocateInstr()
    load.asLoad(...)
    insertBefore(instr, load)
}
```

**AMD64 Example:**

Spill slots are mapped to stack offsets; stores and loads are emitted with addressing modes referencing `rsp`.

Sources: [internal/engine/wazevo/backend/isa/arm64/machine.go:500-600](), [internal/engine/wazevo/backend/isa/amd64/machine.go:500-600]()

---

## Summary

The backend architecture of Wazevo provides:

- A clean abstraction via `backend.Machine` interface enabling multi-ISA implementations.
- Instruction selection by lowering SSA IR to ISA instructions with pattern matching, fusion, and complex expansions.
- Integration with a generic linear scan register allocator using a well-defined instruction interface.
- Detailed ISA-specific components handling register info, ABI, instruction encoding, and prologue/epilogue.
- Uniform compilation lifecycle from SSA lowering through register allocation to machine code emission.

### Key Code Entities

```mermaid
graph LR
    SSA["ssa.Builder (SSA IR)"]
    Compiler["backend.Compiler"]
    MachineIface["backend.Machine<br/>(interface)"]
    ARM64Machine["arm64.machine"]
    AMD64Machine["amd64.machine"]
    RegAllocator["regalloc.Allocator"]
    
    SSA --> Compiler
    Compiler --> MachineIface
    MachineIface --> ARM64Machine
    MachineIface --> AMD64Machine
    ARM64Machine --> RegAllocator
    AMD64Machine --> RegAllocator
```

This layering facilitates extensibility to new architectures, modular optimization passes, and clear code separation.

Sources: Multiple files including [internal/engine/wazevo/backend/compiler.go](), [internal/engine/wazevo/backend/machine.go](), [internal/engine/wazevo/backend/isa/arm64/machine.go](), [internal/engine/wazevo/backend/regalloc/regalloc.go]()

---

## References

- `backend.Machine` interface and `backend.Compiler` implementation: [internal/engine/wazevo/backend/machine.go:13-118](), [internal/engine/wazevo/backend/compiler.go:12-150]()
- ARM64 backend machine implementation: [internal/engine/wazevo/backend/isa/arm64/machine.go:16-103]()
- Register allocation framework: [internal/engine/wazevo/backend/regalloc/api.go:8-144](), [internal/engine/wazevo/backend/regalloc/regalloc.go:15-70]()
- Instruction lowering examples: [internal/engine/wazevo/backend/compiler_lower.go:1-227](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:1-400]()

---

**End of Backend Architecture Documentation.**

---

# Page: ARM64 Backend

# ARM64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/backend_test.go](internal/engine/wazevo/backend/backend_test.go)
- [internal/engine/wazevo/backend/compiler.go](internal/engine/wazevo/backend/compiler.go)
- [internal/engine/wazevo/backend/compiler_lower.go](internal/engine/wazevo/backend/compiler_lower.go)
- [internal/engine/wazevo/backend/compiler_lower_test.go](internal/engine/wazevo/backend/compiler_lower_test.go)
- [internal/engine/wazevo/backend/isa/amd64/lower_mem.go](internal/engine/wazevo/backend/isa/amd64/lower_mem.go)
- [internal/engine/wazevo/backend/isa/amd64/lower_mem_test.go](internal/engine/wazevo/backend/isa/amd64/lower_mem_test.go)
- [internal/engine/wazevo/backend/isa/amd64/machine_test.go](internal/engine/wazevo/backend/isa/amd64/machine_test.go)
- [internal/engine/wazevo/backend/isa/arm64/abi.go](internal/engine/wazevo/backend/isa/arm64/abi.go)
- [internal/engine/wazevo/backend/isa/arm64/abi_entry_preamble.go](internal/engine/wazevo/backend/isa/arm64/abi_entry_preamble.go)
- [internal/engine/wazevo/backend/isa/arm64/abi_entry_preamble_test.go](internal/engine/wazevo/backend/isa/arm64/abi_entry_preamble_test.go)
- [internal/engine/wazevo/backend/isa/arm64/abi_go_call.go](internal/engine/wazevo/backend/isa/arm64/abi_go_call.go)
- [internal/engine/wazevo/backend/isa/arm64/abi_go_call_test.go](internal/engine/wazevo/backend/isa/arm64/abi_go_call_test.go)
- [internal/engine/wazevo/backend/isa/arm64/abi_test.go](internal/engine/wazevo/backend/isa/arm64/abi_test.go)
- [internal/engine/wazevo/backend/isa/arm64/instr.go](internal/engine/wazevo/backend/isa/arm64/instr.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding.go)
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go](internal/engine/wazevo/backend/isa/arm64/instr_encoding_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_constant.go](internal/engine/wazevo/backend/isa/arm64/lower_constant.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr.go](internal/engine/wazevo/backend/isa/arm64/lower_instr.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_operands.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_operands.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_operands_test.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_operands_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go](internal/engine/wazevo/backend/isa/arm64/lower_instr_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_mem.go](internal/engine/wazevo/backend/isa/arm64/lower_mem.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_mem_test.go](internal/engine/wazevo/backend/isa/arm64/lower_mem_test.go)
- [internal/engine/wazevo/backend/isa/arm64/machine.go](internal/engine/wazevo/backend/isa/arm64/machine.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_pro_epi_logue.go](internal/engine/wazevo/backend/isa/arm64/machine_pro_epi_logue.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_pro_epi_logue_test.go](internal/engine/wazevo/backend/isa/arm64/machine_pro_epi_logue_test.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_regalloc.go](internal/engine/wazevo/backend/isa/arm64/machine_regalloc.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_relocation.go](internal/engine/wazevo/backend/isa/arm64/machine_relocation.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_relocation_test.go](internal/engine/wazevo/backend/isa/arm64/machine_relocation_test.go)
- [internal/engine/wazevo/backend/isa/arm64/machine_test.go](internal/engine/wazevo/backend/isa/arm64/machine_test.go)
- [internal/engine/wazevo/backend/isa/arm64/util_test.go](internal/engine/wazevo/backend/isa/arm64/util_test.go)
- [internal/engine/wazevo/backend/machine.go](internal/engine/wazevo/backend/machine.go)
- [internal/engine/wazevo/backend/machine_test.go](internal/engine/wazevo/backend/machine_test.go)
- [internal/engine/wazevo/backend/vdef.go](internal/engine/wazevo/backend/vdef.go)
- [internal/engine/wazevo/frontend/frontend_test.go](internal/engine/wazevo/frontend/frontend_test.go)
- [internal/engine/wazevo/frontend/lower.go](internal/engine/wazevo/frontend/lower.go)
- [internal/engine/wazevo/ssa/instructions.go](internal/engine/wazevo/ssa/instructions.go)
- [internal/engine/wazevo/testcases/testcases.go](internal/engine/wazevo/testcases/testcases.go)

</details>



This page documents the ARM64-specific backend of the Wazevo compiler within the wazero project. It details how platform-independent SSA instructions are lowered to ARM64 machine code, including instruction selection, addressing modes, ABI and calling conventions, register allocation integration, binary encoding, and atomic operation handling.

## Purpose and Scope

The ARM64 backend implements the `backend.Machine` interface to translate the SSA intermediate representation into efficient ARM64 machine instructions. It performs architecture-aware instruction selection, applies lowering optimizations such as tree-matching and instruction fusion, and manages ARM64-specific concepts like ABI handling, syscall conventions, and SIMD/NEON instructions.

Key responsibilities include:

- Lowering SSA instructions to ARM64 instructions with N:1 matching.
- Managing ARM64 machine instruction linked list and operand encoding.
- Integrating with the generic register allocator.
- Generating correct stack frame prologues/epilogues and adhering to ARM64 calling conventions.
- Encoding the final machine code bytes that represent the compiled function.
- Handling atomic instructions conforming to ARM64 memory model and LSE extensions.

Sources: [internal/engine/wazevo/backend/isa/arm64/machine.go:1-50](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:1-39]()

## Architecture Overview

```mermaid
graph TB
  SSAInstr["SSA Instruction<br/>(ssa.Instruction)"]
  Machine["machine struct<br/>backend.Machine impl"]
  LowerInstr["LowerInstr()<br/>Instruction Selection"]
  InstrList["instruction<br/>Linked List of ARM64 instructions"]
  RegAlloc["regalloc.Allocator<br/>Generic Register Allocator"]
  Encode["Encode()<br/>Binary Encoding"]
  MachineCode["ARM64 Machine Code<br/>[]byte"]

  SSAInstr --> LowerInstr
  LowerInstr --> Machine
  Machine --> InstrList
  InstrList --> RegAlloc
  RegAlloc --> InstrList
  InstrList --> Encode
  Encode --> MachineCode

  Machine -.maintains-> InstrList
  Machine -.uses-> RegAlloc
```

- The `machine` type orchestrates the translation from SSA IR to machine instructions.
- Lowering involves pattern matching on SSA instructions to generate ARM64 instructions.
- Lowered instructions are stored in a doubly-linked list managed by the machine.
- Registered virtual registers are allocated physical registers via a generic allocator.
- The encoded instructions produce ARM64 machine code bytes ready for execution.

Sources: [internal/engine/wazevo/backend/isa/arm64/machine.go:15-50](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:18-39]()

## Machine Structure

```mermaid
graph LR
  subgraph "machine struct"
    Compiler["compiler<br/>backend.Compiler"]
    CurrentABI["currentABI<br/>*backend.FunctionABI"]
    RootInstr["rootInstr<br/>*instruction"]
    InstrPool["instrPool<br/>Pool[instruction]"]
    LabelPool["labelPositionPool<br/>IDedPool[labelPosition]"]
    AmodePool["amodePool<br/>Pool[addressMode]"]
    RegAlloc["regAlloc<br/>regalloc.Allocator[*instruction,*labelPosition,*regAllocFn]"]
    RegAllocFn["regAllocFn<br/>regAllocFn"]
    PendingInstr["pendingInstructions<br/>[]*instruction"]
    ClobberedRegs["clobberedRegs<br/>[]regalloc.VReg"]
  end

  RootInstr -.head.-> InstrList["instruction linked list"]
  InstrPool -.allocates.-> InstructionNode["instruction"]
  LabelPool -.allocates.-> LabelPos["labelPosition struct (blocks)"]

  MachineAPI["backend.Machine interface"]
  machine-.implements.->MachineAPI
```

The `machine` struct (defined at [internal/engine/wazevo/backend/isa/arm64/machine.go:17-103]()) contains fields for:

| Field | Type | Description |
|-------|------|-------------|
| `compiler` | `backend.Compiler` | Reference to compiler utilities and SSA info |
| `currentABI` | `*backend.FunctionABI` | Current function ABI details |
| `rootInstr` | `*instruction` | Head of emitted instruction linked list |
| `instrPool` | `wazevoapi.Pool[instruction]` | Allocation pool for instructions |
| `labelPositionPool` | `wazevoapi.IDedPool[labelPosition]` | Pool to track block label positions |
| `amodePool` | `wazevoapi.Pool[addressMode]` | Pool of address mode objects |
| `regAlloc` | `regalloc.Allocator[*instruction, *labelPosition, *regAllocFn]` | ARM64-specific register allocator instance |
| `regAllocFn` | `regAllocFn` | Reg allocator callback functions |
| `pendingInstructions` | `[]*instruction` | Instructions pending insertion |
| `clobberedRegs` | `[]regalloc.VReg` | Registers saved/restored around calls |
| `spillSlots`, `spillSlotSize` | Stack spill metadata for register allocation |

This struct manages the entire lowering, allocation, and encoding process for a single function.

Sources: [internal/engine/wazevo/backend/isa/arm64/machine.go:15-103]()

## Instruction Selection (Lowering)

```mermaid
graph TB
  SSA["ssa.Instruction (platform-independent)"]
  LowerInstr["LowerInstr(instr) (pattern matching)"]
  
  subgraph "Optimization Patterns"
    IcmpBrz["Icmp + Brz → CBZ/CBNZ"]
    BandIcmp["Band + Icmp(eq, 0) → ANDS+branch"]
    AddImm["Iadd + small Iconst → ADD immediate"]
    LoadOffset["Load with offset → Load with addressing mode"]
  end
  
  subgraph "Generated ARM64 Instructions"
    ALU["aluRRR, aluRRImm12"]
    Branch["br, condBr"]
    Memory["uLoad64, store64"]
    FPU["fpuRRR, vecRRR"]
  end

  SSA --> LowerInstr
  LowerInstr --> IcmpBrz
  LowerInstr --> BandIcmp
  LowerInstr --> AddImm
  LowerInstr --> LoadOffset

  IcmpBrz --> Branch
  BandIcmp --> Branch
  AddImm --> ALU
  LoadOffset --> Memory
```

The function `LowerInstr` is the core of ARM64 instruction selection, transforming SSA instructions into machine instructions. It employs tree-matching and pattern recognition to:

- Recognize compound instruction sequences (e.g., compare + branch).
- Use specialized ARM64 instructions with immediate operands when possible.
- Select efficient addressing modes for memory operations.

Example: lowering integer addition with immediate:

```go
case ssa.OpcodeIadd:
  x, y := instr.Arg2()
  if immediate fits in imm12 {
    // Use ADD with immediate
  } else {
    // Use register-register ADD
  }
```

Branch lowering merges integer comparisons (`Icmp`) and conditional branches (`Brz` / `Brnz`) into ARM64 conditional branches (`CBZ`, `CBNZ`, or conditional `B.<cond>`).

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:152-700](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:18-39]()

## Instruction Representation

```mermaid
graph TB
  subgraph "instruction struct"
    Kind["kind: instructionKind (byte)"]
    RD["rd: VReg (destination register)"]
    RN["rn: operand (first source)"]
    RM["rm: operand (second source)"]
    U1["u1, u2: uint64 (aux data)"]
    Prev["prev: *instruction"]
    Next["next: *instruction"]
  end

  subgraph "Kinds"
    ALU["aluRRR, aluRRImm12, aluRRRShift, ..."]
    Mem["uLoad8, store64, fpuLoad64, ..."]
    Ctrl["br, condBr, call, ret"]
    Vec["vecRRR, vecMisc, vecShiftImm"]
  end

  Kind -.determines.-> ALU
  Kind -.determines.-> Mem
  Kind -.determines.-> Ctrl
  Kind -.determines.-> Vec
```

The `instruction` type (defined at [internal/engine/wazevo/backend/isa/arm64/instr.go:25-37]()) encapsulates ARM64 instructions with a flexible layout:

- `kind` indicates the ARM64 instruction category.
- `rd`, `rn`, `rm` are registers or operands with special encodings.
- `u1`, `u2` store immediates, condition codes, or other encoding flags.
- Doubly-linked list pointers `prev` and `next` form the instruction sequence.

The backend uses the `operand` type (defined in `instr.go`) to represent operands with optional shifts, extends, immediates, or register forms.

Sources: [internal/engine/wazevo/backend/isa/arm64/instr.go:25-37](), [internal/engine/wazevo/backend/isa/arm64/instr.go:500-650]()

## Register Allocation Integration

```mermaid
graph LR
  Instr[regalloc.Instr interface]
  |Defs()| DefKinds["defKinds[kind] → defKind"]
  |Uses()| UseKinds["useKinds[kind] → useKind"]
  AssignDef["AssignDef(VReg)"]
  AssignUse["AssignUse(int, VReg)"]

  Instr --> DefKinds
  Instr --> UseKinds
  AssignDef -.maps to-> RealRegMap["regInfo.RealRegToVReg"]
  AssignUse -.maps to-> RealRegMap
```

The `instruction` type implements the `regalloc.Instr` interface for the generic register allocator. This involves:

- Defining which virtual registers are defined by an instruction (`Defs` method), for instance:
  - Instructions like `aluRRR` define the destination register `rd`.
  - Calls define all return registers per ABI.
  - Stores or branches define no registers.

- Defining which registers are used (`Uses` method), depending on instruction kind, e.g.:
  - ALU with two source registers uses `rn` and `rm`.
  - Calls use all parameter registers (int and float).
  - Addressing modes expose their registers as uses.

- Assigning virtual registers to defs and uses during allocation.

ARM64 physical registers and their mapping to virtual registers are defined in the `regInfo` table at [internal/engine/wazevo/backend/isa/arm64/abi.go:15-90]().

Sources: [internal/engine/wazevo/backend/isa/arm64/instr.go:147-167](), [internal/engine/wazevo/backend/isa/arm64/instr.go:287-363](), [internal/engine/wazevo/backend/isa/arm64/abi.go:15-90]()

## Binary Encoding

```mermaid
graph TB
  Encode["Encode(ctx)"]
  ResolveAddr["resolveRelativeAddresses()"]
  Loop["encode(instruction) loop"]

  subgraph InstructionEncoders
    EncodeALU["encodeAluRRR(), encodeAluRRImm()"]
    EncodeMem["encodeLoadOrStore()"]
    EncodeBranch["encodeUnconditionalBranch(), encodeCBZCBNZ()"]
    EncodeFPU["encodeVecRRR()"]
  end

  Buffer["compiler.Buf() -> []byte"]
  Relocs["AddRelocationInfo() at call sites"]

  Encode --> ResolveAddr
  ResolveAddr --> Loop
  Loop --> EncodeALU
  Loop --> EncodeMem
  Loop --> EncodeBranch
  Loop --> EncodeFPU

  Encoders --> Buffer
  EncodeBranch -.signals.-> Relocs
```

The `Encode` method at [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go:13-26]() initiates code emission:

- It first resolves all label references and branch offsets.
- Iterates over the instruction list, encoding each to its 4-byte ARM64 encoding.
- Emits function call relocations for later linker patching.
- Validates that the function size does not exceed a platform-defined max size.

ARM64 instruction encoding is implemented in various helper functions (e.g., `encodeAluRRR`, `encodeCBZCBNZ`) scattered in `instr_encoding.go`.

Sources: [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go:12-150](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:150-200]()

## Addressing Modes

```mermaid
graph TB
  AddrMode["addressMode"]

  subgraph "Modes"
    RegReg["addressModeKindRegReg<br/>Base+Index"]
    RegImm9["addressModeKindRegSignedImm9<br/>Base+Signed9"]
    RegImm12["addressModeKindRegUnsignedImm12<br/>Base+Unsigned12"]
    PreIndex["addressModeKindPreIndex<br/>[Base + imm]!"]
    PostIndex["addressModeKindPostIndex<br/>[Base], imm"]
  end

  AddrMode --> RegReg
  AddrMode --> RegImm9
  AddrMode --> RegImm12
  AddrMode --> PreIndex
  AddrMode --> PostIndex

  subgraph "Lowering Process"
    CollectAddends["collectAddends()"]
    TryFold["tryAsFoldedAddressMode()"]
    Lower["lowerToAddressMode()"]
  end

  CollectAddends --> TryFold
  TryFold --> Lower
  Lower --> AddrMode
```

The `addressMode` structure represents ARM64's flexible addressing modes (defined at [internal/engine/wazevo/backend/isa/arm64/lower_mem.go:1-100]()).

Address mode lowering steps:

1. **Collect addends:** Flatten SSA `Iadd` expressions into base addresses plus offset/index components.
2. **Try folding:** Detect patterns fit for hardware address modes, such as scaled or unscaled offsets.
3. **Lower to specific modes:** Construct an `addressMode` with base register, index register or immediate offset with appropriate scaling and indexing.

Supported addressing modes:

| Mode | Description | Example |
|-------|-------------|-------------|
| `RegReg` | Base + register index | `[Xn, Xm]` |
| `RegUnsignedImm12` | Base + 12-bit unsigned immediate | `[Xn, #imm12]` |
| `RegSignedImm9` | Base + 9-bit signed immediate | `[Xn, #imm9]` |
| `PreIndex` | Base + immediate, pre-increment | `[Xn, #imm]!` |
| `PostIndex` | Base register with post-increment immediate | `[Xn], #imm` |

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_mem.go:50-400]()

## ABI and Calling Conventions

```mermaid
graph TB
  subgraph "Parameter Passing"
    IntParam["x0 - x7 (int)"]
    FloatParam["v0 - v7 (float)"]
    StackParam["Stack (overflow)"]
  end

  subgraph "Return Values"
    IntRet["x0 - x7 (int)"]
    FloatRet["v0 - v7 (float)"]
    StackRet["Stack (overflow)"]
  end

  subgraph "Saved Registers"
    CalleeSaved["x19 - x28, v8 - v15"]
    CallerSaved["x0 - x18, v0 - v7"]
  end

  subgraph "Special Registers"
    ExecCtx["x27: Execution Context"]
    ModCtx["x28: Module Context"]
    FP["x29: Frame Pointer"]
    LR["x30: Link Register"]
    SP["SP: Stack Pointer"]
  end
```

The ARM64 ABI (ABI handling and calling conventions) for Wazevo is defined at [internal/engine/wazevo/backend/isa/arm64/abi.go:1-300]().

Highlights:

- Integer parameters and return values are passed in `x0` through `x7`.
- Floating-point parameters and results use `v0` through `v7` SIMD registers.
- If parameters or returns exceed the register count, the stack is used with the standard ARM64 ABI layout.
- Callee saves registers `x19` to `x28` (excluding `x27` used for execCtx) and vector registers `v8` to `v15`.
- Special registers:
  - `x27` holds the execution context pointer.
  - `x28` holds the module context pointer.
  - `x29` is used for the frame pointer.
  - `x30` is the link register (return address).
  - `SP` is the stack pointer.

Function prologues and epilogues preserve frame pointer, link register, and callee-saved registers, and allocate spill space on the stack.

Sources: [internal/engine/wazevo/backend/isa/arm64/abi.go:1-300](), [internal/engine/wazevo/backend/isa/arm64/machine.go:600-800]()

## SIMD and Vector Operations

```mermaid
graph TB
  subgraph "Vector Instructions"
    VecRRR["vecRRR<br/>3-operand SIMD"]
    VecMisc["vecMisc<br/>Unary SIMD ops"]
    VecShiftImm["vecShiftImm<br/>Immediate shifts"]
    VecLanes["vecLanes<br/>Lane-wise ops"]
  end

  subgraph "Arrangements"
    B8["8 or 16 bytes lanes (8-bit)"]
    H16["4 or 8 lanes (16-bit)"]
    S32["2 or 4 lanes (32-bit)"]
    D64["2 lanes (64-bit)"]
  end

  VecRRR --> B8
  VecRRR --> H16
  VecRRR --> S32
  VecRRR --> D64
```

The ARM64 backend supports WebAssembly SIMD via lowering to ARM64 NEON instructions (using `vecRRR`, `vecMisc`, `vecShiftImm`, etc.) defined in `lower_instr.go` [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:400-650]().

Vector lane arrangements (`vecArrangement`) map to NEON vector types:

| Arrangement       | Description      | SSA Type     |
|-------------------|------------------|--------------|
| `vecArrangement8B`| 8-bit x 8 lanes  | Half v128    |
| `vecArrangement16B`| 8-bit x 16 lanes | Full v128    |
| `vecArrangement4H`| 16-bit x 4 lanes | Half v128    |
| `vecArrangement8H`| 16-bit x 8 lanes | Full v128    |
| `vecArrangement2S`| 32-bit x 2 lanes | Half v128    |
| `vecArrangement4S`| 32-bit x 4 lanes | Full v128    |
| `vecArrangement2D`| 64-bit x 2 lanes | Full v128    |

The backend performs instruction selection respecting the vector lane size and operation type (add, multiply, compare, shifts).

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:400-650](), [internal/engine/wazevo/backend/isa/arm64/instr.go:800-1000]()

## Atomic Operations

```mermaid
graph TB
  subgraph "Atomic Instructions"
    AtomicRMW["atomicRmw"]
    AtomicCAS["atomicCas"]
    AtomicLoad["atomicLoad"]
    AtomicStore["atomicStore"]
    DMB["dmb (memory barrier)"]
  end

  subgraph "ARM64 Atomics"
    Ldadd["LDADD / LDADDB / LDADDH"]
    Ldeor["LDEOR"]
    Cas["CAS"]
    Ldar["LDAR (acquire load)"]
    Stlr["STLR (release store)"]
  end

  AtomicRMW --> Ldadd
  AtomicRMW --> Ldeor
  AtomicCAS --> Cas
  AtomicLoad --> Ldar
  AtomicStore --> Stlr
  DMB -.enforces.-> MemoryOrdering
```

Atomic instructions are lowered using ARM64 Large System Extensions (LSE) instructions which provide efficient atomic read-modify-write (`LDADD`, `LDEOR`, etc.), compare-and-swap (`CAS`), load-acquire (`LDAR`), and store-release (`STLR`).

The lowering:

- Emits runtime checks for proper alignment.
- Generates atomic instructions matching WebAssembly semantics.
- Inserts suitable memory barriers (`dmb ish`) to enforce ordering.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr_atomic.go:1-400]()

## Branch Tables and Control Flow

```mermaid
graph LR
  BrTable["ssa.OpcodeBrTable"]

  subgraph "Branch Table Lowering"
    BoundsCheck["Bounds check: SUBS + CSEL"]
    LoadAddr["ADR instruction to base"]
    BrTableSeq["brTableSequence instruction"]
  end

  subgraph "Execution"
    LoadOffset["LDRH (load halfword offset)"]
    AddPC["ADD PC + offset"]
    BranchInd["BR indirect branch"]
  end

  BrTable --> BoundsCheck
  BoundsCheck --> LoadAddr
  LoadAddr --> BrTableSeq
  BrTableSeq --> LoadOffset
  LoadOffset --> AddPC
  AddPC --> BranchInd
```

`br_table` is implemented by generating:

1. A bounds check on the index with a conditional select (CSEL) choosing a default target if out-of-range.
2. An ARM64 sequence instruction that uses an ADR to get the base address of the jump table.
3. A load halfword (LDRH) instruction to read the 16-bit offset from the jump table.
4. An ADD to the PC to compute the absolute jump target.
5. An indirect branch (BR) to perform the jump.

Jump tables store signed 16-bit offsets scaled by 4 (instruction size), allowing ±32KB target offsets.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:41-67](), [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go:250-350]()

## Optimization Techniques

The ARM64 backend incorporates several optimizations during lowering:

- **Immediate Encoding:** Constants are encoded using ARM64's flexible immediate encoding scheme (immediates up to 12 bits shifted, 16-bit movz/movk sequences, or bitmask immediates).
- **Instruction Fusion:** Patterns such as `Icmp + Brz` are merged into `CBZ` or conditional branches with flag-set subtraction.
- **Conditional Select:** SSA `Select` instructions are lowered to ARM64 `CSEL` instructions, eliminating branches.
- **Address Mode Folding:** Multiple `Iadd` instructions in address calculations are folded into single complex addressing modes.

Sources: [internal/engine/wazevo/backend/isa/arm64/lower_instr_imm.go:1-300](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:150-700]()

---

**Summary Diagram: Natural Language to Code Entities for ARM64 Backend**

```mermaid
graph TB
  NL["Natural Language"] -->|describes| IR["SSA IR: ssa.Instruction at internal/engine/wazevo/ssa/instructions.go"]
  IR -->|lowered by| Lower["LowerInstr() at internal/engine/wazevo/backend/isa/arm64/lower_instr.go"]
  Lower -->|generates| InstrList["instruction linked list at internal/engine/wazevo/backend/isa/arm64/instr.go"]
  InstrList -->|allocated by| RegAlloc["regalloc.Allocator at internal/engine/wazevo/backend/isa/arm64/machine.go"]
  InstrList -->|encoded by| Encode["Encode() at internal/engine/wazevo/backend/isa/arm64/instr_encoding.go"]
  Encode -->|produces| MachineCode["Machine code bytes"]

  NL -->|specifies| ABI["Calling Convention at internal/engine/wazevo/backend/isa/arm64/abi.go"]
  ABI -->|guides| Lower
```

**Summary Diagram: Key Functions and Types**

```mermaid
graph LR
  SSAInst["ssa.Instruction (internal/engine/wazevo/ssa/instructions.go)"]
  Compiler["compiler (backend.Compiler)"]
  Machine["machine (backend.Machine, internal/engine/wazevo/backend/isa/arm64/machine.go)"]
  LowerFunc["LowerInstr(instr *ssa.Instruction)"]
  InstrType["instruction struct (internal/engine/wazevo/backend/isa/arm64/instr.go)"]
  RegAlloc["regalloc.Allocator (internal/engine/wazevo/backend/isa/arm64/machine.go)"]
  EncodeFunc["Encode(ctx context.Context) error (instr_encoding.go)"]
  AbiInfo["ABI info (internal/engine/wazevo/backend/isa/arm64/abi.go)"]

  SSAInst --> Compiler
  Compiler --> Machine
  Machine --> LowerFunc
  LowerFunc --> InstrType
  InstrType -.toRegAllocImpl.-> RegAlloc
  Machine --> EncodeFunc
  Machine --> AbiInfo
```

---

## References and Sources

- [internal/engine/wazevo/backend/isa/arm64/machine.go:1-103]()
- [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:1-700]()
- [internal/engine/wazevo/backend/isa/arm64/instr.go:25-180,147-363]()
- [internal/engine/wazevo/backend/isa/arm64/instr_encoding.go:12-150]()
- [internal/engine/wazevo/backend/isa/arm64/lower_mem.go:1-500]()
- [internal/engine/wazevo/backend/isa/arm64/abi.go:1-300]()
- [internal/engine/wazevo/backend/isa/arm64/lower_instr_atomic.go:1-400]()

---

# Page: AMD64 Backend

# AMD64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/isa/amd64/abi.go](internal/engine/wazevo/backend/isa/amd64/abi.go)
- [internal/engine/wazevo/backend/isa/amd64/abi_entry_amd64.s](internal/engine/wazevo/backend/isa/amd64/abi_entry_amd64.s)
- [internal/engine/wazevo/backend/isa/amd64/abi_entry_preamble.go](internal/engine/wazevo/backend/isa/amd64/abi_entry_preamble.go)
- [internal/engine/wazevo/backend/isa/amd64/abi_entry_preamble_test.go](internal/engine/wazevo/backend/isa/amd64/abi_entry_preamble_test.go)
- [internal/engine/wazevo/backend/isa/amd64/abi_go_call.go](internal/engine/wazevo/backend/isa/amd64/abi_go_call.go)
- [internal/engine/wazevo/backend/isa/amd64/abi_go_call_test.go](internal/engine/wazevo/backend/isa/amd64/abi_go_call_test.go)
- [internal/engine/wazevo/backend/isa/amd64/cond.go](internal/engine/wazevo/backend/isa/amd64/cond.go)
- [internal/engine/wazevo/backend/isa/amd64/instr.go](internal/engine/wazevo/backend/isa/amd64/instr.go)
- [internal/engine/wazevo/backend/isa/amd64/instr_encoding.go](internal/engine/wazevo/backend/isa/amd64/instr_encoding.go)
- [internal/engine/wazevo/backend/isa/amd64/instr_encoding_test.go](internal/engine/wazevo/backend/isa/amd64/instr_encoding_test.go)
- [internal/engine/wazevo/backend/isa/amd64/lower_constant.go](internal/engine/wazevo/backend/isa/amd64/lower_constant.go)
- [internal/engine/wazevo/backend/isa/amd64/machine.go](internal/engine/wazevo/backend/isa/amd64/machine.go)
- [internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue.go](internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue.go)
- [internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue_test.go](internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue_test.go)
- [internal/engine/wazevo/backend/isa/amd64/machine_regalloc.go](internal/engine/wazevo/backend/isa/amd64/machine_regalloc.go)
- [internal/engine/wazevo/backend/isa/amd64/machine_regalloc_test.go](internal/engine/wazevo/backend/isa/amd64/machine_regalloc_test.go)
- [internal/engine/wazevo/backend/isa/amd64/machine_vec.go](internal/engine/wazevo/backend/isa/amd64/machine_vec.go)
- [internal/engine/wazevo/backend/isa/amd64/operands.go](internal/engine/wazevo/backend/isa/amd64/operands.go)
- [internal/engine/wazevo/backend/isa/amd64/stack.go](internal/engine/wazevo/backend/isa/amd64/stack.go)
- [internal/engine/wazevo/backend/isa/arm64/unwind_stack.go](internal/engine/wazevo/backend/isa/arm64/unwind_stack.go)
- [internal/engine/wazevo/call_engine_test.go](internal/engine/wazevo/call_engine_test.go)
- [internal/engine/wazevo/e2e_test.go](internal/engine/wazevo/e2e_test.go)
- [internal/engine/wazevo/hostmodule.go](internal/engine/wazevo/hostmodule.go)
- [internal/integration_test/fuzzcases/testdata/2260.wasm](internal/integration_test/fuzzcases/testdata/2260.wasm)
- [internal/integration_test/fuzzcases/testdata/2260.wat](internal/integration_test/fuzzcases/testdata/2260.wat)

</details>



## Purpose and Scope

The AMD64 Backend is the x86-64 (amd64) architecture-specific implementation of the Wazevo compiler's code generation layer. It is responsible for translating the platform-independent SSA intermediate representation into native AMD64 machine code. This backend handles key compilation tasks such as:

- Platform-specific instruction selection and lowering
- Construction of AMD64 addressing modes for memory operands
- Integration with the generic register allocator
- Generating machine code binary encodings
- Compliance with the Go internal ABI for function calls
- Managing function prologue and epilogue
- Supporting SIMD vector operations using SSE/AVX instructions
- Generating calling conventions interop code between Go and compiled WebAssembly

This page delves into the internals of the AMD64 backend implementation, describing its data flow, core data types, lowering and encoding pipelines, ABI handling, and key code organization.

For a general backend overview, see [Backend Architecture](#4.4). For ARM64-specific details, see [ARM64 Backend](#4.5). For register allocation integration, see [Register Allocation](#4.7).

---

## Architecture Overview

The AMD64 backend implements the `backend.Machine` interface and is centered around the `machine` struct, which orchestrates lowering from SSA IR to machine instructions, integration of a register allocator, and final binary code emission.

```mermaid
graph TB
    subgraph "SSA IR Input"
        SSAB["ssa.Builder\n(Basic blocks with platform-independent instructions)"]
        SSAInstr["ssa.Instruction\n(Opcode + operands)"]
    end
    
    subgraph "AMD64 Backend - machine struct"
        Compiler["backend.Compiler\n(c field)"]
        InstrPool["wazevoapi.Pool[instruction]\n(instrPool)"]
        AmodePool["wazevoapi.Pool[amode]\n(amodePool)"]
        LabelPool["wazevoapi.IDedPool[labelPosition]\n(labelPositionPool)"]
    end
    
    subgraph "Instruction Lowering & Selection"
        LowerInstr["LowerInstr()\n(SSA → machine instructions)"]
        LowerBranch["LowerSingleBranch()/LowerConditionalBranch()"]
        InstrSelection["Instruction selection\n(aluRmiR, xmmRmR, movRR, etc.)"]
    end
    
    subgraph "Operand Construction"
        Operands["operand struct\n(Reg/Mem/Imm/Label)"]
        Amode["amode struct\n(AMD64 addressing modes)"]
        GetOperand["getOperand_Mem_Reg()/getOperand_Imm32_Reg()"]
    end
    
    subgraph "Register Allocation Integration"
        RegAllocFn["regAllocFn (implements regalloc.Function)"]
        RegAlloc["regAlloc field\n(regalloc.Allocator)"]
    end
    
    subgraph "Binary Encoding"
        Encode["instruction.encode()\n(Generate machine code bytes)"]
        Buffer["backend.Compiler.Buf()\n(Output machine code)"]
    end
    
    SSAB --> Compiler
    SSAInstr --> LowerInstr
    
    LowerInstr --> InstrSelection
    LowerBranch --> InstrSelection
    
    InstrSelection --> Operands
    Operands --> Amode
    GetOperand --> Operands
    
    InstrSelection --> InstrPool
    Amode --> AmodePool
    
    RegAllocFn --> RegAlloc
    RegAlloc --> InstrPool
    
    InstrPool --> Encode
    Encode --> Buffer
```

**Diagram: AMD64 Backend Data Flow**

Sources: [internal/engine/wazevo/backend/isa/amd64/machine.go:18-101](), [internal/engine/wazevo/backend/isa/amd64/machine.go:224-258]()

---

## Core Data Structures

### machine Struct

`machine` is the centerpiece struct implementing `backend.Machine` for AMD64. It maintains state for a single function's code generation and lowering.

```mermaid
graph LR
    subgraph "machine Fields"
        C["c: backend.Compiler\nSSA interface"]
        InstrPool["instrPool: wazevoapi.Pool[instruction]"]
        AmodePool["amodePool: wazevoapi.Pool[amode]"]
        LabelPool["labelPositionPool: wazevoapi.IDedPool[labelPosition]"]
        RegAlloc["regAlloc: regalloc.Allocator"]
        RegAllocFn["regAllocFn (implements regalloc.Function)"]
        RootInstr["rootInstr: *instruction\nEntry point of instruction list"]
        CurrentLabel["currentLabelPos, perBlockHead/End\nTracking current SSA block"]
        SpillSlots["spillSlots: map[vregID]int64\nSpill slot stack offsets"]
        SpillSlotSize["spillSlotSize int64"]
        CurrentABI["currentABI: *backend.FunctionABI\nFunction call ABI information"]
        ConstData["consts []_const\nConstant data pool"]
        JmpTables["jmpTableTargets [][]uint32\nJump table labels"]
    end

    C --> RegAlloc
    RegAlloc --> InstrPool
    InstrPool --> RootInstr
    RootInstr --> CurrentLabel
    SpillSlots --> SpillSlotSize
    CurrentABI --> ConstData
    ConstData --> JmpTables
    InstrPool --> AmodePool
    AmodePool --> LabelPool
```

**Diagram: machine Struct Key Responsibilities**

Responsibilities:
- Holds `backend.Compiler` interface (`c`) for SSA access.
- Pools instructions and addressing modes for efficient object reuse.
- Maintains label mappings from SSA basic blocks to machine labels.
- Integrates the register allocator through `regAlloc` and `regAllocFn`.
- Tracks spill slot allocation for virtual registers.
- Holds function ABI and constant pools.
- Records jump tables for control flow jumps.

Sources: [internal/engine/wazevo/backend/isa/amd64/machine.go:44-100](), [internal/engine/wazevo/backend/isa/amd64/machine.go:18-41]()

---

### instruction Struct

The `instruction` struct represents an AMD64 machine instruction in a linked list form.

| Field               | Type               | Description                                  |
|---------------------|--------------------|----------------------------------------------|
| `prev, next`        | *instruction       | Linked list pointers to adjacent instructions |
| `op1, op2`          | operand            | Instruction operands (source/destination)    |
| `u1, u2`            | uint64             | Opcode-specific data like immediate values or opcode numbers |
| `b1`                | bool               | Indicates if 64-bit mode (true) or 32-bit (false) |
| `kind`              | instructionKind    | Enum identifying instruction category and opcode |
| `addedBeforeRegAlloc`| bool               | Marks instruction added before register allocation stage |

The `instructionKind` enum covers all AMD64 supported machine opcodes, including:

- Arithmetic (e.g., `aluRmiR` for add/sub and `mulHi` for multiply high parts)
- Move instructions (`movRR`, `movRM`, `mov64MR`)
- SSE/XMM vector operations (`xmmRmR`, `xmmUnaryRmR`)
- Control flow (`jmp`, `jmpIf`, `call`, `callIndirect`, `ret`)
- Special sequences (`fcvtToSintSequence`, `idivRemSequence`)
- Register allocator helper instructions (`defineUninitializedReg`, `nopUseReg`)

The `String()` method formats instructions as human-readable assembly.

Sources: [internal/engine/wazevo/backend/isa/amd64/instr.go:11-18](), [internal/engine/wazevo/backend/isa/amd64/instr.go:35-215]()

---

### operand and amode

Operands (`operand` struct) represent instruction arguments and can be one of four kinds:

```mermaid
graph TB
    Operand["operand struct\n(kind + data)"]
    
    OpReg["operandKindReg\n(Virtual Register ID)"]
    OpMem["operandKindMem\n(Pointer to amode)"]
    OpImm["operandKindImm32\n(Signed 32-bit immediate)"]
    OpLabel["operandKindLabel\n(Label ID)"]
    
    Operand --> OpReg
    Operand --> OpMem
    Operand --> OpImm
    Operand --> OpLabel
    
    subgraph "amode Types (Addressing Modes)"
      AmodeImmReg["amodeImmReg\nimm32 + base reg (e.g. 123(%rax))"]
      AmodeRegRegShift["amodeRegRegShift\nimm32 + base + index<<scale (e.g. 123(%rax,%rcx,8))"]
      AmodeImmRBP["amodeImmRBP\nStack slot (imm32 + %rbp)"]
      AmodeRipRel["amodeRipRel\nRIP-relative label addressing (e.g. label(%rip))"]
    end
    
    OpMem --> AmodeImmReg
    OpMem --> AmodeRegRegShift
    OpMem --> AmodeImmRBP
    OpMem --> AmodeRipRel
```

**Diagram: Operand and Addressing Mode Types**

Addressing modes are crucial for efficient memory operand encoding in AMD64 instructions. The backend constructs these using `newAmodeImmReg`, `newAmodeRegRegShift`, or `newAmodeRipRel`, depending on the pointer SSA expression shape.

Sources: [internal/engine/wazevo/backend/isa/amd64/operands.go:13-48](), [internal/engine/wazevo/backend/isa/amd64/operands.go:119-147]()

---

## Instruction Lowering Process

The main lowering entry point, `LowerInstr`, maps platform-independent SSA instructions to one or more AMD64 `instruction` sequences.

```mermaid
graph TB
    SSAInstr["ssa.Instruction\n(Opcode + operands)"]
    
    LowerInstr["machine.LowerInstr()"]
    
    subgraph "Dispatch by Opcode Category"
        Arith["Integer Arithmetic\nIadd, Isub, Imul"]
        Mem["Memory Ops\nLoad, Store"]
        Conv["Type Conversion\nExtend, Bitcast"]
        Float["Floating-Point Ops\nFadd, Fsub, Fmul"]
        Vec["Vector Operations\nVIadd, VFadd"]
        Atomic["Atomic Memory Ops"]
        Call["Function Calls\nCall, CallIndirect"]
    end
    
    SSAInstr --> LowerInstr
    LowerInstr --> Arith
    LowerInstr --> Mem
    LowerInstr --> Conv
    LowerInstr --> Float
    LowerInstr --> Vec
    LowerInstr --> Atomic
    LowerInstr --> Call
    
    Arith --> ALU["lowerAluRmiROp()\nGenerate aluRmiR instruction"]
    Mem --> LoadStore["lowerLoad()/lowerStore()\nGenerate mov instructions"]
    Vec --> VecLower["lowerVbBinOp()\nGenerate xmmRmR instructions"]
```

**Diagram: Instruction Lowering Dispatch**

Example: Integer addition (`ssa.OpcodeIadd`) lowers via `lowerAluRmiROp` which:

1. Obtains the source operand with `getOperand_Mem_Imm32_Reg`
2. Allocates an `aluRmiR` instruction
3. Inserts instruction into the current block

Sources: [internal/engine/wazevo/backend/isa/amd64/machine.go:488-493](), [internal/engine/wazevo/backend/isa/amd64/lower.go:5-40]()

---

### Memory Operations and Addressing Modes

Memory loads/stores are lowered by analyzing the pointer SSA expression to emit optimal addressing modes:

```mermaid
graph LR
    LoadSSA["ssa.OpcodeLoad\n(ptr + offset)"]
    
    LowerLoad["lowerLoad()"]
    
    AddrMode["lowerToAddressMode()\n(match on ptr)"]
    
    subgraph "Addressing Mode Selection"
        Simple["Base reg + imm32 offset\n→ amodeImmReg"]
        Complex["Base + index << scale + imm32\n→ amodeRegRegShift"]
        Const["Constant label\n→ amodeRipRel"]
    end
    
    LoadSSA --> LowerLoad
    LowerLoad --> AddrMode
    AddrMode --> Simple
    AddrMode --> Complex
    AddrMode --> Const
    
    Simple --> MovInstr["Generate mov64MR or movzxRmR"]
    Complex --> MovInstr
    Const --> MovInstr
```

**Diagram: Memory Address Mode Selection**

Addressing hierarchical pointer expressions optimizes code size and performance, especially for stack slots, heap offsets and constant loads.

Sources: [internal/engine/wazevo/backend/isa/amd64/lower.go:44-124](), [internal/engine/wazevo/backend/isa/amd64/lower_mem.go:5-95]()

---

## Binary Encoding

The backend finalizes machine instructions by encoding them into x86-64 instruction bytes using the `encode` method on `instruction`.

### Encoding Pipeline

```mermaid
graph TB
    Instr["instruction\n(kind + operands)"]
    
    Encode["instruction.encode()"]
    
    subgraph "Encoding Steps"
        LegacyPrefix["Legacy prefixes\n(0x66, 0xF2, 0xF3)"]
        RexPrefix["REX prefix\n(W, R, X, B bits)"]
        OpcodeBytes["Opcode bytes\n(1-3 bytes)"]
        ModRM["ModR/M byte\n(mod, reg, r/m fields)"]
        SIB["SIB byte\n(scale, index, base)"]
        Displacement["Displacement\n(imm8/imm32)"]
        Immediate["Immediate\n(imm8/imm32/imm64)"]
    end
    
    Instr --> Encode
    Encode --> LegacyPrefix
    LegacyPrefix --> RexPrefix
    RexPrefix --> OpcodeBytes
    OpcodeBytes --> ModRM
    ModRM --> SIB
    SIB --> Displacement
    Displacement --> Immediate
    Immediate --> Emit["Emit bytes to output buffer"]
```

**Diagram: x86-64 Instruction Encoding Stages**

### Register Encoding and REX Prefix

AMD64 supports 16 general-purpose and 16 SIMD registers. To address extended registers (r8-r15, xmm8-xmm15), the backend uses the REX prefix bits:

| Register Group | Encoding Range | REX Bits Used      |
|----------------|----------------|--------------------|
| rax-rdi        | 0-7            | REX.B=0, REX.R=0   |
| r8-r15         | 0-7            | REX.B=1 or REX.R=1 |
| xmm0-xmm7      | 0-7            | REX.B=0, REX.R=0   |
| xmm8-xmm15     | 0-7            | REX.B=1 or REX.R=1 |

The `regEnc` type reports the standard encoding and REX bits needed for instructions.

Sources: [internal/engine/wazevo/backend/isa/amd64/instr_encoding.go:12-478](), [internal/engine/wazevo/backend/isa/amd64/encode_helpers.go:5-150]()

### ModR/M and SIB Bytes

ModR/M encodes the operand addressing mode:

- `mod` (2 bits): mode (register direct=11, memory=00/01/10)
- `reg` (3 bits): register or opcode extension field
- `rm`  (3 bits): register or memory base field

SIB byte (optional) encodes scale-index-base when memory operand uses scaled index registers.

Sources: [internal/engine/wazevo/backend/isa/amd64/encode_helpers.go:152-281](), [internal/engine/wazevo/backend/isa/amd64/encode_helpers.go:283-374]()

---

## ABI and Calling Conventions

The AMD64 backend follows the Go internal ABI for function calls, which is defined in the Go compiler docs.

### Register Usage

```mermaid
graph LR
    subgraph "Integer Argument & Result Registers"
        IntRegs[rax, rbx, rcx, rdi, rsi, r8, r9, r10, r11]
    end
    
    subgraph "Floating-point Argument & Result Registers"
        FloatRegs[xmm0 - xmm7]
    end

    subgraph "Callee-saved Registers"
        CalleeSaved[rdx, r12 - r15, xmm8 - xmm15]
    end
    
    subgraph "Stack Usage"
        ArgStack["Stack for overflow arguments"]
        RetStack["Stack for overflow return values"]
    end
    
    IntRegs --> ArgStack
    FloatRegs --> ArgStack
    ArgStack --> RetStack
    CalleeSaved --> IntRegs
```

**Diagram: AMD64 Go Internal ABI Register Layout**

Parameters:
- First 9 integer args → `[rax, rbx, rcx, rdi, rsi, r8, r9, r10, r11]`
- First 8 float args → `[xmm0 ... xmm7]`
- Overflow args on stack beyond registers
- Results in same registers and stack similarly

Sources: [internal/engine/wazevo/backend/isa/amd64/abi.go:9-53]()

### Parameter and Return Lowering

The backend lowers function parameters and returns according to ABI:

- `LowerParams` moves SSA args into ABI registers or loads from caller stack slots.
- `LowerReturns` moves SSA results into ABI registers or stores into stack slots.

Stack slots are accessed relative to `%rbp` using `amodeImmRBP`.

Sources: [internal/engine/wazevo/backend/isa/amd64/abi.go:56-186]()

### Function Call Lowering

Call instructions handle argument passing, call invocation, and collecting results:

```mermaid
graph TB
    CallSSA["ssa.OpcodeCall/CallIndirect"]
    
    LowerCall["lowerCall()"]
    
    subgraph "Argument Passing"
        IntArgs["Move int args into ABI integer registers"]
        FloatArgs["Move float args into xmm registers"]
        StackArgs["Push extra args on stack"]
    end
    
    CallInstr["call/callq instruction"]
    
    subgraph "Result Collection"
        IntRet["Move int results from ABI regs"]
        FloatRet["Move float results from xmm regs"]
        StackRet["Pop extra results from stack"]
    end
    
    CallSSA --> LowerCall
    LowerCall --> IntArgs
    LowerCall --> FloatArgs
    LowerCall --> StackArgs

    IntArgs --> CallInstr
    FloatArgs --> CallInstr
    StackArgs --> CallInstr
    
    CallInstr --> IntRet
    CallInstr --> FloatRet
    CallInstr --> StackRet
```

Sources: [internal/engine/wazevo/backend/isa/amd64/lower_instr_call.go:5-135](), [internal/engine/wazevo/backend/isa/amd64/abi.go:55-135]()

---

## Register Allocation Integration

The backend integrates with the generic register allocator via the `regAllocFn` struct, implementing the `regalloc.Function` interface.

### regAllocFn Interface Responsibilities

```mermaid
graph TB
    RegAlloc["regalloc.Allocator"]

    regAllocFn["regAllocFn (implements regalloc.Function)"]

    subgraph "Block Iteration"
        PostOrder["PostOrderBlockIteratorBegin/Next"]
        RevPostOrder["ReversePostOrderBlockIteratorBegin/Next"]
    end
    
    subgraph "Register Operations"
        StoreBefore["StoreRegisterBefore"]
        StoreAfter["StoreRegisterAfter"]
        ReloadBefore["ReloadRegisterBefore"]
        ReloadAfter["ReloadRegisterAfter"]
        InsertMove["InsertMoveBefore"]
        SwapBefore["SwapBefore"]
    end
    
    subgraph "CFG & Loop Info"
        BlockParams["BlockParams"]
        Succ["Succ"]
        Pred["Pred"]
        LoopRoots["LoopNestingForestRoots"]
        LoopRoot["LoopNestingForestRoot"]
        LCA["LowestCommonAncestor"]
        Idom["Idom"]
    end

    RegAlloc --> regAllocFn
    regAllocFn --> PostOrder
    regAllocFn --> RevPostOrder
    regAllocFn --> StoreBefore
    regAllocFn --> StoreAfter
    regAllocFn --> ReloadBefore
    regAllocFn --> ReloadAfter
    regAllocFn --> InsertMove
    regAllocFn --> SwapBefore
    regAllocFn --> BlockParams
    regAllocFn --> Succ
    regAllocFn --> Pred
    regAllocFn --> LoopRoots
    regAllocFn --> LoopRoot
    regAllocFn --> LCA
    regAllocFn --> Idom
```

Key points:
- Manages spill code insertion (`StoreRegisterBefore/After`) and reloads
- Handles virtual register moves for coalescing (`InsertMoveBefore`)
- Provides control flow graph info (successors, predecessors, dominators)
- Drives block iteration order for register allocation passes

Spill slot offsets for virtual registers are stored in `spillSlots`, adjusted by sizes of clobbered registers.

Sources: [internal/engine/wazevo/backend/isa/amd64/machine_regalloc.go:8-147](), [internal/engine/wazevo/backend/isa/amd64/machine_regalloc.go:149-210]()

---

### instruction: regalloc.Instr Implementation

The `instruction` type implements `regalloc.Instr` interface with methods:

- `Uses() []regalloc.VReg` — Virtual registers read by this instruction
- `Defs() []regalloc.VReg` — Virtual registers written/defined by this instruction
- `IsCall()`, `IsReturn()`, `IsIndirectCall()` used for special handling in the allocator

These methods inspect operands and instruction kind to produce correct liveness info.

Sources: [internal/engine/wazevo/backend/isa/amd64/instr.go:303-432]()

---

## Function Prologue and Epilogue

The AMD64 backend synthesizes function prologue/epilogue sequences to set up frame pointers, save callee-saved registers, and allocate spill slots.

### Prologue Generation

```mermaid
graph TB
    Entry["Function Entry\n(RSP points to return address)"]
    
    PushRBP["pushq %rbp"]
    SetRBP["movq %rsp, %rbp"]
    
    StackCheck["Stack Bounds Check\n(if enabled)"]
    
    SaveClobbered["Push Callee-saved Registers\n(push or movdqu for XMM)"]
    
    AllocStack["Allocate Spill Slots\n(sub $spillSlotSize, %rsp)"]
    
    Body["Function Body\n(SSA lowered to instructions)"]
    
    Entry --> PushRBP
    PushRBP --> SetRBP
    SetRBP --> StackCheck
    StackCheck --> SaveClobbered
    SaveClobbered --> AllocStack
    AllocStack --> Body
```

Stack layout post-prologue:

```
(high address)
+-----------------+
|   Args / Returns |
| Return Address  |
|  Caller RBP     | <-- %rbp
+-----------------+
| Callee-saved Regs|
+-----------------+
| Spill slots      |
+-----------------+ <-- %rsp (current stack pointer)
(low address)
```

Sources: [internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue.go:8-125]()

### Epilogue Generation

```mermaid
graph TB
    RetInstr["ret Instruction"]

    DeallocStack["add $spillSlotSize, %rsp"]

    RestoreRegs["Restore Callee-saved Registers\n(popq or movdqu)"]

    RestoreRSP["movq %rbp, %rsp"]
    PopRBP["popq %rbp"]

    ActualRet["ret"]

    RetInstr --> DeallocStack
    DeallocStack --> RestoreRegs
    RestoreRegs --> RestoreRSP
    RestoreRSP --> PopRBP
    PopRBP --> ActualRet
```

The epilogue reverses the prologue, restoring the stack and registers before returning.

Sources: [internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue.go:127-179]()

---

## SIMD Vector Operations

The AMD64 backend supports WebAssembly SIMD instructions using SSE/AVX instructions implemented in `machine_vec.go`.

### Vector Instruction Lowering

```mermaid
graph TB
    subgraph "SSA Vector Opcodes"
        VAdd["VIadd / VFadd"]
        VSub["VIsub / VFsub"]
        VMul["VImul / VFmul"]
        VCmp["VIcmp / VFcmp"]
        VShift["VIshl / VUshr / VSshr"]
    end
    
    subgraph "AMD64 SSE Instructions"
        Padd["paddb / paddw / paddd / paddq\naddps / addpd"]
        Psub["psubb / psubw / psubd / psubq\nsubps / subpd"]
        Pmul["pmullw / pmulld\nmulps / mulpd"]
        Pcmp["pcmpeqb / pcmpgtb\ncmpps / cmppd"]
        Psll["psllw / pslld / psllq\npsrlw / psrld / psrlq\npsraw / psrad"]
    end
    
    VAdd --> Padd
    VSub --> Psub
    VMul --> Pmul
    VCmp --> Pcmp
    VShift --> Psll
    
    Padd --> XmmRmR["xmmRmR instruction type\n(sseOpcode enum)"]
    Psub --> XmmRmR
    Pmul --> XmmRmR
    Pcmp --> XmmRmR
    Psll --> XmmRmiReg["xmmRmiReg with immediate or register shift"]
```

**Diagram: SIMD Instruction Dispatch and Lowering**

Lane-based operations (`ssa.VecLane`):

- `I8x16` - Byte operations
- `I16x8` - Word operations
- `I32x4` - Dword operations
- `I64x2` - Qword operations
- `F32x4` - Single-precision float ops
- `F64x2` - Double-precision float ops

### Special Vector Lowerings

- **i8x16.shr_u**: Since AMD64 lacks packed byte shifts, emulate with word shifts and masks loaded from constant table.
- **i8x16.swizzle**: Implements lane shuffling using `pshufb` and mask constants.
- **Extract lane**: Uses `pextrb`, `pextrw`, `pextrd`, or `pextrq` as appropriate with optional sign/zero extension.

Sources: [internal/engine/wazevo/backend/isa/amd64/machine_vec.go:15-111](), [internal/engine/wazevo/backend/isa/amd64/machine_vec.go:136-238](), [internal/engine/wazevo/backend/isa/amd64/machine.go:604-747]()

---

## Entry Preamble and Go Interop

The AMD64 backend contains special code generation for transitioning between Go and compiled WebAssembly code, facilitating calls in both directions.

### Go-to-Wasm Entry Preamble

```mermaid
graph TB
    GoCaller["Go caller invokes\nentrypoint assembly stub"]
    
    subgraph "Assembly Stub (abi_entry_amd64.s)"
        SetupRegs["Prepare registers\nrax, rbx, r12-r14"]
        CallPreamble["Call into preamble Go function"]
    end
    
    subgraph "Preamble Code (CompileEntryPreamble)"
        SaveCtx["Save executionContext in rdx"]
        SaveStackPtrs["Save Go RSP/RBP in context"]
        SwitchStack["Switch to wasm stack (mov r13, rsp)"]
        PassArgs["Pack args from Go slice to ABI registers/stack"]
        CallFunc["Call wasm function (call *r14)"]
    end
    
    subgraph "Epilogue"
        ReturnResults["Copy wasm results back to Go slice"]
        RestoreStack["Restore Go RSP/RBP"]
        ReturnToGo["Return to Go caller"]
    end
    
    GoCaller --> SetupRegs
    SetupRegs --> CallPreamble
    CallPreamble --> SaveCtx
    SaveCtx --> SaveStackPtrs
    SaveStackPtrs --> SwitchStack
    SwitchStack --> PassArgs
    PassArgs --> CallFunc
    CallFunc --> ReturnResults
    ReturnResults --> RestoreStack
    RestoreStack --> ReturnToGo
```

**Diagram: Go-to-Wasm Call Entry Sequence**

Input registers to entry:

| Register | Purpose                         |
|----------|--------------------------------|
| `rax`    | Pointer to executionContext     |
| `rbx`    | Pointer to module context       |
| `r12`    | Pointer to param/result slice   |
| `r13`    | Pointer to Go stack             |
| `r14`    | Function executable pointer     |
| `rdx`    | callee-saved scratch (preamble)|

Sources: [internal/engine/wazevo/backend/isa/amd64/abi_entry_preamble.go:9-90](), [internal/engine/wazevo/backend/isa/amd64/abi_entry_amd64.s:1-14]()

---

### Wasm-to-Go Call Trampoline

When calling Go host functions from wasm, the compiler generates a trampoline that:

```mermaid
graph LR
    WasmCaller["Wasm calls imported Go host function"]
    
    Trampoline["Trampoline code"]
    
    subgraph "Trampoline Steps"
        SaveRegs["Save callee-saved registers\nrdx, r12-r15, xmm8-xmm15"]
        SwitchStack["Switch stack pointers to Go stack"]
        MarshalArgs["Marshal arguments into Go slice"]
        CallGo["Invoke Go function via exitCode mechanism"]
        MarshalResults["Copy return values from Go slice"]
        RestoreRegs["Restore callee-saved registers"]
    end
    
    GoReturn["Return control to wasm caller"]
    
    WasmCaller --> Trampoline
    Trampoline --> SaveRegs
    SaveRegs --> SwitchStack
    SwitchStack --> MarshalArgs
    MarshalArgs --> CallGo
    CallGo --> MarshalResults
    MarshalResults --> RestoreRegs
    RestoreRegs --> GoReturn
```

Sources: [internal/engine/wazevo/backend/isa/amd64/abi_go_call.go:15-280]()

---

## Key Implementation Files

| File                                    | Role                                   | Key Types/Functions                      |
|-----------------------------------------|--------------------------------------|-----------------------------------------|
| internal/engine/wazevo/backend/isa/amd64/machine.go           | Core machine and lowering logic       | `machine` struct, `NewBackend()`, `LowerInstr()`   |
| internal/engine/wazevo/backend/isa/amd64/instr.go             | Instruction data structures and string formatting | `instruction`, `instructionKind`, `String()`        |
| internal/engine/wazevo/backend/isa/amd64/instr_encoding.go    | Instruction binary encoding            | `instruction.encode()`, ModR/M and REX prefix encoding |
| internal/engine/wazevo/backend/isa/amd64/operands.go          | Operand kinds and addressing modes     | `operand`, `amode`, operand constructors               |
| internal/engine/wazevo/backend/isa/amd64/lower.go             | Instruction lowering helpers           | `lowerAluRmiROp()`, `lowerToAddressMode()`             |
| internal/engine/wazevo/backend/isa/amd64/lower_mem.go         | Memory load/store lowering             | `lowerLoad()`, `lowerStore()`                            |
| internal/engine/wazevo/backend/isa/amd64/machine_vec.go       | SIMD vector instruction lowering       | `lowerSwizzle()`, `lowerVUshr()`                         |
| internal/engine/wazevo/backend/isa/amd64/machine_regalloc.go  | Register allocation interface methods  | `regAllocFn` struct and methods                          |
| internal/engine/wazevo/backend/isa/amd64/machine_pro_epi_logue.go | Prologue and epilogue emission         | `setupPrologue()`, `setupEpilogueAfter()`                |
| internal/engine/wazevo/backend/isa/amd64/abi.go               | ABI register mappings and param/ret lowering | Register info, `LowerParams()`, `LowerReturns()`         |
| internal/engine/wazevo/backend/isa/amd64/abi_entry_preamble.go| Go-to-Wasm entry stub compilation      | `CompileEntryPreamble()`, `saveOriginalRSPRBP()`         |
| internal/engine/wazevo/backend/isa/amd64/abi_go_call.go       | Wasm-to-Go function call trampoline    | `CompileGoFunctionTrampoline()`                           |

Sources: All files listed

---

# Summary

The AMD64 backend in Wazevo is a comprehensive Go-based compiler backend targeting x86-64 with:

- A rich instruction representation and lowering pipeline from SSA IR
- Sophisticated addressing mode handling using `amode`
- Tight integration with a generic register allocator via `regAllocFn`
- Generation of correct machine code with REX-modified encoding
- ABI compliance with Go's internal calling convention
- Support for SIMD vector operations using SSE4.2 instructions
- Special mechanisms for interfacing between Go and compiled wasm functions

This architecture enables high-performance native code generation tailored for the amd64 platform within wazero's Wazevo compiler framework.

---

# References

- [machine.go:18-101]()
- [machine.go:224-258]()
- [instr.go:11-18]()
- [instr.go:35-215]()
- [operands.go:13-48]()
- [operands.go:119-147]()
- [lower.go:5-40]()
- [lower_mem.go:5-95]()
- [instr_encoding.go:12-478]()
- [abi.go:9-186]()
- [lower_instr_call.go:5-135]()
- [machine_regalloc.go:8-210]()
- [machine_pro_epi_logue.go:8-179]()
- [machine_vec.go:15-111]()
- [machine_vec.go:136-238]()
- [abi_entry_preamble.go:9-90]()
- [abi_entry_amd64.s:1-14]()
- [abi_go_call.go:15-280]()

---

# Page: Register Allocation

# Register Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go](internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go)
- [internal/engine/wazevo/backend/regalloc/api.go](internal/engine/wazevo/backend/regalloc/api.go)
- [internal/engine/wazevo/backend/regalloc/api_test.go](internal/engine/wazevo/backend/regalloc/api_test.go)
- [internal/engine/wazevo/backend/regalloc/reg.go](internal/engine/wazevo/backend/regalloc/reg.go)
- [internal/engine/wazevo/backend/regalloc/reg_test.go](internal/engine/wazevo/backend/regalloc/reg_test.go)
- [internal/engine/wazevo/backend/regalloc/regalloc.go](internal/engine/wazevo/backend/regalloc/regalloc.go)
- [internal/engine/wazevo/backend/regalloc/regalloc_test.go](internal/engine/wazevo/backend/regalloc/regalloc_test.go)
- [internal/engine/wazevo/backend/regalloc/regset.go](internal/engine/wazevo/backend/regalloc/regset.go)

</details>



## Purpose and Scope

The register allocator in the Wazevo compiler is a generic, ISA-independent component designed to map virtual registers (VRegs), created during SSA construction, to physical machine registers. This allocator implements a comprehensive process including liveness analysis, linear scan allocation with heuristics for spilling registers when resources are tight, and integration points for ISA-specific backends. It enables efficient register allocation for multiple instruction set architectures (ISA) via common abstractions.

This document covers the architecture, data structures, core algorithms, phases of allocation, spilling strategies, and how the allocator interfaces with ISA backend implementations for ARM64 and AMD64.

For context on SSA representation and optimization, see section [SSA Construction and Optimization](#4.3). For instruction selection and backend-specific handling, refer to sections [Backend Architecture](#4.4), [ARM64 Backend](#4.5), and [AMD64 Backend](#4.6).

---

## Architecture Overview

The allocator is generic over three types—Instructions (I), Blocks (B), and Functions (F)—allowing it to work on any ISA implementing these interfaces. It uses `RegisterInfo` to capture static, ISA-dependent register details.

```mermaid
graph TB
    subgraph "Register Allocator Core"
        Allocator["Allocator[I, B, F]<br/>regalloc.Allocator"]
        RegInfo["RegisterInfo<br/>Static ISA info"]
        State["state[I, B, F]<br/>Allocation state"]
        BlockState["blockState[I, B, F]<br/>Per-block data"]
        VRState["vrState[I, B, F]<br/>Virtual reg state"]
    end
    
    subgraph "ISA-agnostic Interfaces"
        InstrI["Instr (I)<br/>Machine instruction"]
        BlockB["Block (B)<br/>Basic block"]
        FunctionF["Function (F)<br/>CFG container"]
    end

    subgraph "ARM64 Implementation"
        ARM64Machine["arm64.machine"]
        ARM64Instr["arm64.instruction"]
        ARM64Block["backend.Block"]
    end
    
    subgraph "AMD64 Implementation"
        AMD64Machine["amd64.machine"]
        AMD64Instr["amd64.instruction"]
        AMD64Block["backend.Block"]
    end
    
    Allocator --> RegInfo
    Allocator --> State
    State --> BlockState
    State --> VRState
    
    Allocator -.implements.-> InstrI
    Allocator -.implements.-> BlockB
    Allocator -.implements.-> FunctionF
    
    ARM64Machine --> ARM64Instr
    ARM64Machine --> ARM64Block
    ARM64Instr -.implements.-> InstrI
    ARM64Block -.implements.-> BlockB
    
    AMD64Machine --> AMD64Instr
    AMD64Machine --> AMD64Block
    AMD64Instr -.implements.-> InstrI
    AMD64Block -.implements.-> BlockB
```

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:20-36](), [internal/engine/wazevo/backend/regalloc/api.go:8-95]()

---

## Key Data Structures

### RegisterInfo

Holds static ISA-dependent register information essential for the allocator:

| Field                  | Type                      | Description                                                      |
|------------------------|---------------------------|------------------------------------------------------------------|
| `AllocatableRegisters` | `[NumRegType][]RealReg`   | Lists of physical registers available for allocation per type  |
| `CalleeSavedRegisters` | `RegSet`                  | Registers preserved across calls                                 |
| `CallerSavedRegisters` | `RegSet`                  | Registers overwritten by calls                                  |
| `RealRegToVReg`        | `[]VReg`                  | Back-mapping of physical to virtual registers                   |
| `RealRegName`          | `func(RealReg) string`    | Name string for registers (debugging)                           |
| `RealRegType`          | `func(RealReg) RegType`   | Returns the register type (int/float)                           |

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:38-49]()

---

### VReg (Virtual Register) Representation

A `VReg` encodes identifiers and physical register assignments compactly. It has a 64-bit layout combining several fields:

```mermaid
graph LR
    VReg["VReg (uint64)"]
    VRegID["VRegID (bits 0-31)<br/>Pure virtual register identifier"]
    RealRegBits["RealReg (bits 32-39)<br/>Physical register id or zero"]
    RegTypeBits["RegType (bits 40-41)<br/>Int or Float type"]
    ReservedBits["Reserved (bits 42-63)<br/>Flags and future use"]
    
    VReg --> VRegID
    VReg --> RealRegBits
    VReg --> RegTypeBits
    VReg --> ReservedBits
```

- **RealReg**: Physical register backing `VReg`. If `RealRegInvalid`, register is not assigned yet.
- Provides methods to extract/set RealReg and RegType.

**Sources:** [internal/engine/wazevo/backend/regalloc/reg.go:9-72]()

---

### vrState

Tracks the state and metadata of a virtual register during allocation:

```mermaid
graph TB
    vrState["vrState[I, B, F]"]
    
    vrState --> v["v: VReg<br/>Virtual register"]
    vrState --> r["r: RealReg<br/>Assigned physical register"]
    vrState --> defInstr["defInstr: I<br/>Instruction that defines this value"]
    vrState --> defBlk["defBlk: B<br/>Block defining this value"]
    vrState --> lca["lca: B<br/>Lowest common ancestor of reload points"]
    vrState --> lastUse["lastUse: programCounter<br/>The last instruction using this VReg"]
    vrState --> spilled["spilled: bool<br/>Whether value is spilled to stack"]
    vrState --> isPhi["isPhi: bool<br/>Phi node flag"]
    vrState --> desiredLoc["desiredLoc: desiredLoc<br/>Preferred location (stack or reg)"]
    vrState --> phiDefInstList["phiDefInstList[I]<br/>Linked list of phi def instructions (if Phi)"]
```

- Used to store liveness, spill status, and allocation hints for each virtual register.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:106-144]()

---

### blockState

Maintains per-basic-block allocation context during register allocation:

| Field              | Type                    | Purpose                                    |
|--------------------|-------------------------|--------------------------------------------|
| `liveIns`          | `[]*vrState`            | Virtual registers live at block entry     |
| `startRegs`        | `regInUseSet`           | Physical registers in use at block start  |
| `endRegs`          | `regInUseSet`           | Physical registers in use at block end    |
| `startFromPredIndex`| `int`                   | Pred index from which state is inherited  |
| `visited`          | `bool`                  | Whether block has been allocation-visited |

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:92-104]()

---

## Algorithm Phases

The allocator proceeds in four sequential phases, transforming SSA IR with virtual registers into machine code with physical register assignments.

```mermaid
graph TD
    Input["SSA IR with virtual registers"]
    
    Phase1["Phase 1: Liveness Analysis<br/>livenessAnalysis()"]
    Phase2["Phase 2: Register Allocation<br/>alloc()"]
    Phase3["Phase 3: Merge State Fixup<br/>fixMergeState()"]
    Phase4["Phase 4: Spill Scheduling<br/>scheduleSpills()"]
    
    Output["Machine code with physical registers"]
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Output
    
    Phase1 -.builds.-> LiveIns["Live-in sets per block"]
    Phase2 -.produces.-> StartEnd["Start/end reg sets per block"]
    Phase3 -.inserts.-> Moves["Move instructions at edges"]
    Phase4 -.inserts.-> SpillInstrs["Spill/reload instructions"]
```

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:350-378](), [internal/engine/wazevo/backend/regalloc/regalloc.go:560-578]()

---

### Phase 1: Liveness Analysis

Computes live-in and live-through sets for each basic block by propagating register usage backward in the CFG using post-order traversal. This implements liveness via Algorithm 9.2 from the SSA book.

```mermaid
graph TB
    Start["Start: Traverse blocks in post-order"]
    
    ProcessBlock["For each block B:"]
    InitLiveSet["Initialize live set S = ∅"]

    ProcessSuccessors["For each successor S' of B:"]
    AddSuccLiveIns["Add S'.liveIns to S (excluding phi values defined in S')"]
    
    ProcessInstructions["Iterate instructions of B in reverse order:"]
    RemoveDefs["Remove defs from S"]
    AddUses["Add uses to S"]
    
    SetLiveIns["B.liveIns = S"]
    
    Continue["More blocks?"]
    LoopDFS["Loop nesting forest DFS (loopTreeDFS())"]
    End["Liveness analysis complete"]
    
    Start --> ProcessBlock
    ProcessBlock --> InitLiveSet
    InitLiveSet --> ProcessSuccessors
    ProcessSuccessors --> AddSuccLiveIns
    AddSuccLiveIns --> ProcessInstructions
    ProcessInstructions --> RemoveDefs
    RemoveDefs --> AddUses
    AddUses --> SetLiveIns
    SetLiveIns --> Continue
    Continue -->|Yes| ProcessBlock
    Continue -->|No| LoopDFS
    LoopDFS --> End
```

- **Live-through values**: Held in S throughout the block without being defined or used inside it.
- **Live-in values**: Those added first to S and needed at block start.
- **Phi nodes**: Special handling for Phi values, which represent values merged from different predecessor blocks.
- `loopTreeDFS()` propagates liveness in nested loops, ensuring correct live sets inside loops, implementing Algorithm 9.3 from the SSA book.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:392-548]()

---

### Phase 2: Register Allocation

Allocates physical registers to virtual registers in a linear scan manner, traversing blocks in reverse post-order (normal CFG order). Each block inherits register state from one predecessor, then allocates registers for its instructions.

```mermaid
graph TB
    Start["Start: reverse post-order over blocks"]
    
    SelectPred["Select predecessor to inherit state"]
    InitState["Initialize allocation state from predecessor"]
    
    UpdateLiveInsLastUse["Update lastUse for live-in registers"]
    
    ProcessInstr["For each instruction in block:"]
    
    CheckDefs{"Defs available?"}
    AllocDefs["Allocate registers for defs"]
    
    CheckUses{"Uses present?"}
    EnsureUses["Ensure uses in registers"]
    
    EndState["Record endRegs for block"]
    
    MoreInstrs{"More instructions?"}
    MoreBlocks{"More blocks?"}
    Done["Register allocation complete"]
    
    Start --> SelectPred
    SelectPred --> InitState
    InitState --> UpdateLiveInsLastUse
    UpdateLiveInsLastUse --> ProcessInstr
    
    ProcessInstr --> CheckDefs
    CheckDefs -->|Yes| AllocDefs
    CheckDefs -->|No| CheckUses
    AllocDefs --> CheckUses
    
    CheckUses -->|Yes| EnsureUses
    CheckUses -->|No| MoreInstrs
    EnsureUses --> MoreInstrs
    
    MoreInstrs -->|Yes| ProcessInstr
    MoreInstrs -->|No| EndState
    EndState --> MoreBlocks
    MoreBlocks -->|Yes| SelectPred
    MoreBlocks -->|No| Done
```

#### Allocation Details

- Allocator first tries to use a preferred register suggested by instruction hints (e.g., move coalescing).
- If no preferred register is free, searches for any free register in the allocatable set.
- If all registers are occupied, spills the virtual register whose next use is furthest away (or never used again).
- Spilling is lazy: marks the value spilled and frees its physical register but does not immediately insert spill instructions.
- Saved callee/caller registers are tracked separately affecting allocation.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:550-578](), [internal/engine/wazevo/backend/regalloc/regalloc.go:642-949]()

---

### Phase 3: Merge State Fixup

When a block has multiple predecessors (control flow merges), registers assigned by different incoming edges might not match. This phase inserts moves and reloads/stores around block edges to reconcile register mismatches.

```mermaid
graph TB
    BranchCheck{"Block has multiple preds?"}
    
    Skip["Skip block if single pred"]
    
    ForEachPred["For each predecessor P:"]
    
    CompareRegs["Compare P.endRegs with B.startRegs"]
    
    MismatchFound{"Mismatch found?"}
    
    NeedsReload["Value needs reload in B?"]
    InsertReload["Insert reload at block start in B"]
    
    NeedsSpill["Value spilled in P?"]
    InsertSpill["Insert spill at predecessor end"]
    
    RegDiffers["Physical registers differ?"]
    InsertMove["Insert move instruction P.reg->B.reg"]
    
    NextPred["More predecessors?"]
    NextBlock["More blocks?"]
    Done["Fixup complete"]
    
    BranchCheck -->|No| Skip
    BranchCheck -->|Yes| ForEachPred
    Skip --> NextBlock
    
    ForEachPred --> CompareRegs
    CompareRegs --> MismatchFound
    
    MismatchFound -->|Yes| NeedsReload
    MismatchFound -->|No| NextPred
    
    NeedsReload -->|Yes| InsertReload
    NeedsReload -->|No| NeedsSpill
    InsertReload --> NextPred
    
    NeedsSpill -->|Yes| InsertSpill
    NeedsSpill -->|No| RegDiffers
    InsertSpill --> NextPred
    
    RegDiffers -->|Yes| InsertMove
    RegDiffers -->|No| NextPred
    InsertMove --> NextPred
    
    NextPred -->|Yes| ForEachPred
    NextPred -->|No| NextBlock
    NextBlock -->|Yes| BranchCheck
    NextBlock -->|No| Done
```

- Moves ensure consistency of register assignments across block boundaries.
- Spill and reload moves handle stack spill states at control flow edges.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:951-1226]()

---

### Phase 4: Spill Scheduling

Spill instructions (stores and reloads) are physically inserted into the code after all allocation and fixup phases. Spills are placed at the lowest common ancestor (LCA) block of all reload points for a spilled value, minimizing redundant spill/reload instructions.

```mermaid
graph TB
    CollectSpills["Collect all spilled values"]
    
    ForEachSpill["For each spilled value V:"]
    
    ComputeLCA["Compute LCA of all reload blocks"]
    
    IsPhi["Is V a phi value?"]
    
    InsertPhiSpills["Insert store after each phi definition for V"]
    
    DefBlock["Find block defining V"]
    
    InsertSpillStore["Insert spill store after def in LCA block"]
    
    NextSpill["More spills?"]
    Done["Spill scheduling complete"]
    
    CollectSpills --> ForEachSpill
    ForEachSpill --> ComputeLCA
    ComputeLCA --> IsPhi
    
    IsPhi -->|Yes| InsertPhiSpills
    InsertPhiSpills --> NextSpill
    
    IsPhi -->|No| DefBlock
    DefBlock --> InsertSpillStore
    InsertSpillStore --> NextSpill
    
    NextSpill -->|Yes| ForEachSpill
    NextSpill -->|No| Done
```

- Multiple spill stores may be inserted for Phi nodes based on their definitions.
- Non-phi spills use a single spill at the earliest common ancestor of all uses.
- This method minimizes spill code across CFG paths.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:1228-1403]()

---

## ISA Integration

Backends implement the interfaces defining instructions, blocks, and functions, and provide ISA-specific `RegisterInfo` describing register sets and calling conventions.

```mermaid
graph TB
    subgraph "Backend Implementation"
        Machine["machine struct<br/>(arm64 or amd64)"]
        PrepareRA["PrepareRegisterAllocator() method"]
        RegInfo["RegisterInfo<br/>ISA-specific register info"]
    end
    
    subgraph "Register Allocator"
        NewAlloc["NewAllocator()"]
        Allocator["Allocator[I,B,F] instance"]
        DoAlloc["DoAllocation() method"]
    end
    
    subgraph "ISA-Specific Data"
        AllocRegs["AllocatableRegisters<br/>Ordered lists per reg type"]
        SavedRegs["CalleeSaved and CallerSaved sets"]
        RegMap["RealReg to VReg mapping"]
    end
    
    subgraph "Instruction Interface"
        Defs["Defs(*[]VReg)"]
        Uses["Uses(*[]VReg)"]
        AssignUse["AssignUse(index, VReg)"]
        AssignDef["AssignDef(VReg)"]
        IsCall["IsCall() bool"]
    end
    
    Machine --> PrepareRA
    PrepareRA --> RegInfo
    RegInfo --> AllocRegs
    RegInfo --> SavedRegs
    RegInfo --> RegMap
    
    RegInfo --> NewAlloc
    NewAlloc --> Allocator
    Allocator --> DoAlloc
    
    DoAlloc -.calls.-> Defs
    DoAlloc -.calls.-> Uses
    DoAlloc -.calls.-> AssignUse
    DoAlloc -.calls.-> AssignDef
    DoAlloc -.calls.-> IsCall
```

---

### ARM64 Backend Register Configuration

The ARM64 backend statically defines:

| Category              | Registers                      | Count |
|-----------------------|--------------------------------|-------|
| Allocatable Int       | x0-x15, x17, x19-x26           | 24    |
| Allocatable Float     | v0-v15, v17-v31                | 31    |
| Callee-saved Registers| x19-x26, v8-v15                | 16    |
| Reserved              | x16 (temp), x18 (platform), x27-x30 (special) | 5     |

These settings are returned by `PrepareRegisterAllocator` called by the machine during prepare stage.

**Sources:** [internal/engine/wazevo/backend/isa/arm64/abi.go:15-68]()

---

### AMD64 Backend Register Configuration

The AMD64 backend configures:

| Category              | Registers                      | Count |
|-----------------------|-------------------------------|-------|
| Allocatable Int       | rax-r15 (excluding reserved)  | ~13   |
| Allocatable Float     | xmm0-xmm15                    | 16    |
| Callee-saved Registers| rbx, rbp, r12-r15             | 6     |
| Reserved              | rsp (stack pointer), rbp (frame pointer) | 2     |

**Sources:** [internal/engine/wazevo/backend/isa/amd64/abi.go:15-52]()

---

## Instruction Def/Use Tracking

Every instruction in the backend must implement `Instr` interface methods to define which virtual registers it defines and uses.

The allocator relies on:

- `Defs(*[]VReg) []VReg`: Returns virtual registers defined by the instruction.
- `Uses(*[]VReg) []VReg`: Returns virtual registers used by the instruction.
- `AssignDef(VReg)`: Assigns allocated physical register to defined virtual register.
- `AssignUse(int, VReg)`: Assigns allocated physical register to a used virtual register at specified index.
- `IsCall() bool`: Whether the instruction is a call (needed for caller saved register spilling).
- `IsCopy() bool`: Whether the instruction is a copy (optimization opportunities).

Below diagram shows how ARM64 classifies defs and uses based on instruction kinds:

```mermaid
graph LR
    Instr["Instruction"]
    
    subgraph "Defs() Implementation"
        CheckDefKind["Switch on defKind"]
        DefRD["defKindRD: return a.rd"]
        DefCall["defKindCall: return ABI result registers"]
        DefNone["defKindNone: return empty slice"]
    end
    
    subgraph "Uses() Implementation"
        CheckUseKind["Switch on useKind"]
        UseRN["useKindRN: return i.rn"]
        UseRNRM["useKindRNRM: return i.rn and i.rm"]
        UseAMode["useKindAMode: return registers in addressing mode"]
        UseNone["useKindNone: return empty slice"]
    end
    
    Instr --> CheckDefKind
    Instr --> CheckUseKind
    
    CheckDefKind --> DefRD
    CheckDefKind --> DefCall
    CheckDefKind --> DefNone
    
    CheckUseKind --> UseRN
    CheckUseKind --> UseRNRM
    CheckUseKind --> UseAMode
    CheckUseKind --> UseNone
```

**Sources:** [internal/engine/wazevo/backend/isa/arm64/instr.go:54-285]()

---

## Example Walkthrough: Simple Allocation

Consider a representative example where a function has multiple instructions and blocks with virtual registers:

```wasm
(func $example (param i32) (result i32)
  local.get 0
  i32.const 1
  i32.add
  local.tee 1
  i32.const 2
  i32.mul
)
```

SSA lowered:

```
blk0: (v0:i32 param)
  v1:i32 = iconst 1
  v2:i32 = iadd v0, v1
  v3:i32 = iconst 2
  v4:i32 = imul v2, v3
  return v4
```

Register allocation proceeds as:

| Virtual Reg | Assigned Physical Register (ARM64) |
|-------------|-----------------------------------|
| v0          | x0 (parameter register)            |
| v1          | x8 (temp)                         |
| v2          | x8 (reuses v1’s register after v1 death) |
| v3          | x9 (next free)                    |
| v4          | x0 (return register)               |

Generated (simplified) ARM64 instructions:

```asm
; v1 = iconst 1
orr w8, wzr, #0x1

; v2 = iadd v0, v1
add w8, w0, w8

; v3 = iconst 2
orr w9, wzr, #0x2

; v4 = imul v2, v3
mul w0, w8, w9

ret
```

This illustrates how the allocator reuses registers optimally for non-overlapping live ranges.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:642-949]()

---

## Spilling Example

When register pressure is too high, the allocator spills some values to the stack:

```
v1 in x1, lastUse=100
v2 in x2, lastUse=50
v3 in x3, lastUse=200
v4 needs register at PC=75
```

Allocator chooses to spill `v3` (furthest last use) to allocate a free register for `v4`:

```asm
; Spill v3 to stack slot
str x3, [sp, #spill_slot_offset]

; Allocate x3 to v4
mov x3, <source>

; Later reload v3 when needed
ldr x3, [sp, #spill_slot_offset]
```

Spill instructions are inserted at the LCA of uses, reducing redundant spills in frequently executed paths.

**Sources:** [internal/engine/wazevo/backend/regalloc/regalloc.go:1228-1403]()

---

## Performance Characteristics

| Phase              | Time Complexity            | Notes                                      |
|--------------------|---------------------------|--------------------------------------------|
| Liveness Analysis   | O(V + E)                  | V = instructions count, E = CFG edges      |
| Loop Nesting DFS    | O(B × L)                  | B = blocks, L = average live-ins per block |
| Register Allocation | O(I × R)                  | I = instructions, R = registers             |
| Merge Fixup         | O(E × L)                  | E = CFG edges, L = live values             |
| Spill Scheduling    | O(S × B)                  | S = spilled values, B = blocks              |

Linear scan offers good compile-time speed compared to graph-coloring allocators, while balancing code quality and register usage.

---

# Summary

Wazevo's register allocator is a robust, generic linear-scan based system that performs sound liveness analysis, flexible allocation with spilling, and seamless backend integration. It supports complex control flow, Phi nodes, callee/caller saved registers, and emits fixup moves and spills efficiently, yielding optimized machine code for ARM64 and AMD64 targets.

---

## References

- [internal/engine/wazevo/backend/regalloc/regalloc.go:1-1580]()
- [internal/engine/wazevo/backend/regalloc/api.go:1-125]()
- [internal/engine/wazevo/backend/regalloc/reg.go:1-124]()
- [internal/engine/wazevo/backend/regalloc/regset.go:1-97]()
- [internal/engine/wazevo/backend/regalloc/api_test.go:1-290]()
- [internal/engine/wazevo/backend/isa/arm64/abi.go:15-68]()
- [internal/engine/wazevo/backend/isa/amd64/abi.go:15-52]()
- [internal/engine/wazevo/backend/isa/arm64/instr.go:54-285]()

---

# Page: Execution Context and Native Interop

# Execution Context and Native Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/wazevo/backend/isa/amd64/stack.go](internal/engine/wazevo/backend/isa/amd64/stack.go)
- [internal/engine/wazevo/backend/isa/arm64/unwind_stack.go](internal/engine/wazevo/backend/isa/arm64/unwind_stack.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/call_engine_test.go](internal/engine/wazevo/call_engine_test.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/entrypoint_amd64.go](internal/engine/wazevo/entrypoint_amd64.go)
- [internal/engine/wazevo/entrypoint_arm64.go](internal/engine/wazevo/entrypoint_arm64.go)
- [internal/engine/wazevo/entrypoint_other.go](internal/engine/wazevo/entrypoint_other.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/hostmodule.go](internal/engine/wazevo/hostmodule.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)
- [internal/platform/time_notwindows.go](internal/platform/time_notwindows.go)

</details>



## Purpose and Scope

This document describes how wazero's Wazevo compiler engine manages the execution context for compiled WebAssembly functions and facilitates interoperation between native machine code and the Go runtime. It covers the data structures used during execution, the calling conventions between Go and native code, stack management, and error handling mechanisms.

For detailed information about the compilation pipeline that produces native code, see [Compilation Pipeline](#4.1). For register allocation and code generation specifics, see [Register Allocation](#4.7).

---

## Execution Architecture Overview

Wazevo produces native machine code that executes directly on the CPU. To manage execution safely and enable communication between Go and native code, wazero maintains two primary context structures:

- **Execution Context** (`executionContext`): Per-function-call state including stack pointers, exit codes, and trampoline addresses.
- **Module Context** (`moduleContextOpaque`): Per-module-instance state including memory, tables, globals, and function references.

These contexts enable tight integration between Go-hosted data and fast native execution.

```mermaid
graph TB
    GoCode["Go Runtime<br/>(callEngine.Call)"]
    ExecCtx["executionContext<br/>Stack, Exit Code,<br/>Trampolines"]
    ModCtx["moduleContextOpaque<br/>Memory, Tables,<br/>Globals, Functions"]
    NativeCode["Native Machine Code<br/>(ARM64/AMD64)"]

    GoCode -->|"Passes pointers to"| ExecCtx
    GoCode -->|"Passes pointers to"| ModCtx
    ExecCtx -->|"References"| ModCtx
    NativeCode -->|"Reads/writes via offsets"| ExecCtx
    NativeCode -->|"Reads/writes via offsets"| ModCtx
    NativeCode -->|"Calls trampolines via"| ExecCtx
```

**Diagram: Execution Context Architecture**

Sources: [internal/engine/wazevo/call_engine.go:21-67](), [internal/engine/wazevo/module_engine.go:14-35]()

---

## Execution Context Structure

The `executionContext` struct provides per-function-call state, maintained on the Go heap and passed as the first argument to compiled WebAssembly functions (in register `x0` on ARM64 and `rdi` on AMD64). It encapsulates the stack state, exit codes, return addresses, and pointers to trampoline functions for native → Go transitions.

### Key Fields Overview

| Field                             | Type             | Offset (approx.) | Purpose                                                  |
|----------------------------------|------------------|------------------|----------------------------------------------------------|
| `exitCode`                       | `wazevoapi.ExitCode` | 0x00            | Indicates the result or trap of the function execution. |
| `callerModuleContextPtr`         | `*byte`          | 0x08             | Pointer to caller’s module context for Go function calls.|
| `originalFramePointer`           | `uintptr`        | 0x10             | Original frame pointer of the caller.                     |
| `originalStackPointer`           | `uintptr`        | 0x18             | Original stack pointer of the caller.                     |
| `goReturnAddress`                | `uintptr`        | 0x20             | Return address to go back to Go after native call.        |
| `stackBottomPtr`                 | `*byte`          | 0x28             | Pointer to bottom of the allocated stack.                 |
| `goCallReturnAddress`            | `*byte`          | 0x30             | Return address to Go after Go functions called by Wasm.   |
| `stackPointerBeforeGoCall`       | `*uint64`        | 0x38             | Stack pointer saved before calling Go.                     |
| `stackGrowRequiredSize`          | `uintptr`        | 0x40             | Amount of additional stack needed for stack growth.       |
| `memoryGrowTrampolineAddress`   | `*byte`          | 0x48             | Trampoline to grow linear memory (calls Go runtime).      |
| `stackGrowCallTrampolineAddress`| `*byte`          | 0x50             | Trampoline to grow the WASM stack.                         |
| `checkModuleExitCodeTrampolineAddress` | `*byte`    | 0x58             | Trampoline to check if module exit flag is set (termination).|
| Additional trampolines (table grow, ref.func, memory.wait/notify, throw, try_table, etc.) | Various    | 0x60+             | Addresses to other runtime trampolines needed by compiled code. |

### Memory Layout Illustration (Partial)

```mermaid
graph LR
    subgraph "executionContext Layout (approx 128+ bytes)"
      F0["0x00: exitCode (wazevoapi.ExitCode)"]
      F1["0x08: callerModuleContextPtr (*byte)"]
      F2["0x10: originalFramePointer (uintptr)"]
      F3["0x18: originalStackPointer (uintptr)"]
      F4["0x20: goReturnAddress (uintptr)"]
      F5["0x28: stackBottomPtr (*byte)"]
      F6["0x30: goCallReturnAddress (*byte)"]
      F7["0x38: stackPointerBeforeGoCall (*uint64)"]
      F8["0x40: stackGrowRequiredSize (uintptr)"]
      F9["0x48: memoryGrowTrampolineAddress (*byte)"]
      F10["0x50: stackGrowCallTrampolineAddress (*byte)"]
      F11["0x58: checkModuleExitCodeTrampolineAddress (*byte)"]
      F12["0x60+: other trampoline addresses, savedRegisters, etc."]
    end
```

**Diagram: Execution Context Memory Layout**

Sources: [internal/engine/wazevo/call_engine.go:71-139](), [internal/engine/wazevo/wazevoapi/offsetdata.go:19-72]()

### Initialization and Usage

Before calling native code, `callEngine.Call()` initializes the `executionContext`:

- Sets `stackBottomPtr` to the start of the allocated stack.
- Loads trampoline addresses from `sharedFunctions` into the context.
- Sets the `exitCode` to `ExitCodeOK` (0).
- Passes the pointer to `executionContext` as the first argument to native entry.

After execution, the `exitCode` is inspected to detect traps or special events.

Sources: [internal/engine/wazevo/call_engine.go:130-208]()

---

## Module Context Structure

The `moduleContextOpaque` is a per-WASM-module-instance data block that maintains instance-level state such as pointers to linear memory, imported memories, globals, tables, and imported/local functions. This blob is opaque to Go but is laid out with fixed offsets known at compile time via `wazevoapi.ModuleContextOffsetData`.

### Layout Overview

```mermaid
graph TB
    subgraph "moduleContextOpaque"
        MC0["0x00: moduleInstance *wasm.ModuleInstance"]
        MC1["0x08: localMemoryBufferPtr *byte (optional)"]
        MC2["0x10: localMemoryLength uint64 (optional)"]
        MC3["... Imported Memory Instance and Opaque Context Pointers"]
        MC4["ImportedFunctions Area (wazevo.functionInstance x N)"]
        MC5["Local Function Instances (wazevo.functionInstance x N)"]
        MC6["Globals Area"]
        MC7["TypeIDs Array Pointer"]
        MC8["Tables Area"]
        MC9["Tags Area"]
        MC10["BeforeListenerTrampolines Pointer"]
        MC11["AfterListenerTrampolines Pointer"]
        MC12["DataInstances Array"]
        MC13["ElementInstances Array"]
    end
    
    ModInst[/"wasm.ModuleInstance"/]
    ModInst -->|"opaque field points to"| MC0
```

**Diagram: Module Context Layout and `ModuleInstance` Relationship**

Each function in the module—local or imported—is represented by a `functionInstance` struct within this context.

Sources: [internal/engine/wazevo/module_engine.go:21-35](), [internal/engine/wazevo/wazevoapi/offsetdata.go:7-100]()

### Function Instance Layout

Each `functionInstance` is 24 bytes:

```mermaid
graph LR
    subgraph "functionInstance (24 bytes)"
        FI0["0x00: executable *byte (function native code pointer)"]
        FI1["0x08: moduleContextOpaquePtr *byte (module context pointer)"]
        FI2["0x10: typeID wasm.FunctionTypeID (uint64)"]
    end
```

**Diagram: Function Instance Structure**

This allows native code to quickly locate the executable code and module context when invoking functions.

Sources: [internal/engine/wazevo/wazevoapi/offsetdata.go:7-16]()

---

## Stack Management

### Dedicated Stack for Compiled Calls

Wazevo uses a separate execution stack for compiled WebAssembly calls rather than the Go stack. 

- The stack is allocated as a raw byte slice in `callEngine.stack`.
- The stack pointer (`stackTop`) points near the top (higher address) of this slice and is always aligned to 16 bytes.
- The stack holds Wasm call frames, locals, intermediate values, return addresses, and saved registers.

### Stack Initialization and Alignment

```go
func (c *callEngine) requiredInitialStackSize() int {
	const initialStackSizeDefault = 10240
	stackSize := initialStackSizeDefault
	paramResultInBytes := c.sizeOfParamResultSlice * 8 * 2

	required := paramResultInBytes + 32 + 16
	if required > stackSize {
		return required
	}
	return stackSize
}
```
The `stackTop` is aligned by masking the pointer down to the nearest 16-byte boundary:

```go
c.stackTop = (uintptr(unsafe.Pointer(&c.stack[len(c.stack)-1]))) &^ uintptr(15)
```

Sources: [internal/engine/wazevo/call_engine.go:141-153](), [internal/engine/wazevo/call_engine_test.go:11-16]()

### Stack Growth

If more stack is needed during execution (detected inside native code), the compiled code sets `execCtx.stackGrowRequiredSize` and exits with `ExitCodeGrowStack`. The Go runtime receives this exit code and calls `callEngine.growStack()` to allocate a larger stack slice and copy the old stack content.

```mermaid
graph TB
    Start["Function Entry"]
    StackCheck{"Is stack sufficient?"}
    GrowStack["Call stackGrowCallTrampolineAddress"]
    Execute["Execute function body"]
    Return["Return to caller"]

    Start --> StackCheck
    StackCheck -->|"Yes"| Execute
    StackCheck -->|"No"| GrowStack
    GrowStack --> Execute
    Execute --> Return
```

After growth, the native code execution resumes seamlessly on the newly allocated stack.

Sources: [internal/engine/wazevo/call_engine.go:244-272](), [internal/engine/wazevo/call_engine_test.go:18-59]()

---

## Calling Conventions and Entry Points

### Go to Native Transition

The Go runtime calls a compiled WebAssembly function indirectly via a trampoline known as the **entry preamble**. This small native stub handles parameter marshaling between Go and Wasm conventions and sets up the execution context properly.

```mermaid
graph LR
    GoCall["callEngine.Call() in Go"]
    EntryPreamble["Entry Preamble<br/>(per-function-type)"]
    NativeFunc["Compiled Wasm Function"]

    GoCall -->|"Setup execCtx & params"| EntryPreamble
    EntryPreamble -->|"Execute compiled Wasm"| NativeFunc
    NativeFunc -->|"Return values"| EntryPreamble
    EntryPreamble -->|"Return to Go runtime"| GoCall
```

The entry preambles are compiled at module compilation time and specialized to each function signature.

Sources: [internal/engine/wazevo/engine.go:180-214](), [internal/engine/wazevo/backend/isa/arm64/abi.go:106-183]()

### ABI Highlights

- The first argument (register `x0` on ARM64, `rdi` on AMD64) is always the `executionContext*`.
- The second argument (register `x1` on ARM64, `rsi` on AMD64) is the `moduleContextOpaque*`.
- Parameters and results follow the platform-specific ABI with integers in general-purpose registers and floats in float registers.
- Entry preambles handle parameter copying and conversions.

Sources: [internal/engine/wazevo/backend/abi.go:35-168]()

---

## Native to Go Transitions (Trampolines)

Compiled machine code cannot directly call Go functions using the Go ABI. Instead, Wazevo uses **trampolines** that mediate these calls while preserving native state.

### Trampoline Usage

When compiled code calls built-in runtime functions (e.g., memory growth), it:

1. Loads the appropriate trampoline address from the `executionContext`.
2. Calls the trampoline via indirect branch.
3. The trampoline (written in assembly) saves native registers and stack.
4. Converts argument passing to the Go ABI.
5. Calls the Go function.
6. Converts the return value back and restores native state.
7. Returns control to native code.

```mermaid
graph TB
    NativeCode["Native WebAssembly Code"]
    LoadTrampoline["Load trampoline ptr<br/>from executionContext"]
    CallTrampoline["Call indirect trampoline"]
    TrampolineAsm["Assembly trampoline<br/>(save/restore context)"]
    GoFunc["Go function<br/>(e.g., callEngine.builtinMemoryGrow)"]

    NativeCode --> LoadTrampoline
    LoadTrampoline --> CallTrampoline
    CallTrampoline --> TrampolineAsm
    TrampolineAsm --> GoFunc
    GoFunc --> TrampolineAsm
    TrampolineAsm --> NativeCode
```

Example in the SSA IR for calling `memory.grow`:

```ssa
v5 = Load execCtx, memoryGrowTrampolineAddressOffset
CallIndirect v5, args
```

In ARM64 assembly, loading trampoline and calling would look like:

```asm
ldr x16, [x0, #memoryGrowTrampolineAddressOffset]
blr x16
```

Sources: [internal/engine/wazevo/frontend/lower.go:569-587](), [internal/engine/wazevo/engine.go:983-1074]()

---

## Exit Codes and Error Handling

The `executionContext.exitCode` communicates traps, errors, or special instructions back to the Go host after native execution finishes.

### ExitCode Enum Highlights

| ExitCode                             | Meaning                                             |
|------------------------------------|-----------------------------------------------------|
| `ExitCodeOK` (0)                   | Normal execution                                     |
| `ExitCodeGrowStack`                | Stack needs to be grown                              |
| `ExitCodeGrowMemory`               | Linear memory needs to be grown                      |
| `ExitCodeUnreachable`              | Trap due to unreachable instruction                  |
| `ExitCodeMemoryOutOfBounds`        | Memory out-of-bounds                                 |
| `ExitCodeTableOutOfBounds`         | Table access error                                  |
| `ExitCodeCallGoModuleFunction`     | Call to Go Module Function                           |
| `ExitCodeCallGoFunction`           | Call to Go Function                                  |
| `ExitCodeThrow`                   | Exception throwing                                   |
| `ExitCodeTryTableEnter`/`Leave`   | Entering/leaving try blocks                           |
| ...                              | Other traps and exceptions                           |

### Exit Code Handling Flow

```mermaid
graph TB
    ExecutingNative["Executing native WebAssembly code"]
    TrapDetected{"Trap occurred?"}
    StoreExitCode["Store exitCode in execCtx.exitCode"]
    ExitSequence["Run exit sequence:<br/>save sp, jump back to Go"]
    CheckExitCodeAtGo{"exitCode == ExitCodeOK?"}
    ReturnResults["Return results to Go caller"]
    ReturnError["Return error to Go caller"]

    ExecutingNative --> TrapDetected
    TrapDetected -->|Yes| StoreExitCode
    StoreExitCode --> ExitSequence
    TrapDetected -->|No| ReturnResults
    ExitSequence --> CheckExitCodeAtGo
    CheckExitCodeAtGo -->|Yes| ReturnResults
    CheckExitCodeAtGo -->|No| ReturnError
```

In native code, traps cause an early jump to an exit block where the exit code is stored and the call returns to Go. The Go caller then generates an appropriate error.

Sources: [internal/engine/wazevo/call_engine.go:165-181](), [internal/engine/wazevo/wazevoapi/exitcode.go:1-54](), [internal/engine/wazevo/backend/isa/arm64/lower_instr.go:168-173]()

---

## Built-in Function Trampolines

### Shared Trampolines

`sharedFunctions` keeps a set of trampolines compiled once and shared by all modules for common built-in operations:

- Memory grow
- Stack grow
- Table grow
- Ref.func
- Check module exit code
- Memory wait/notify
- Throw trampolines
- TryTable enter/leave trampolines

```mermaid
graph TB
    subgraph "sharedFunctions"
        memGrow["memoryGrowAddress"]
        stackGrow["stackGrowAddress"]
        tableGrow["tableGrowAddress"]
        refFunc["refFuncAddress"]
        checkExitCode["checkModuleExitCodeAddress"]
        memWait32["memoryWait32Address"]
        memWait64["memoryWait64Address"]
        memNotify["memoryNotifyAddress"]
        throwAlloc["throwAllocTrampolineAddress"]
        throw["throwTrampolineAddress"]
        tryTableEnter["tryTableEnterTrampolineAddress"]
        tryTableLeave["tryTableLeaveTrampolineAddress"]
    end

    ExecCtx["executionContext"]
    ExecCtx -->|Points to trampolines| memGrow
    ExecCtx -->|Points to trampolines| stackGrow
    ExecCtx -->|Points to trampolines| tableGrow
    ExecCtx -->|Points to trampolines| refFunc
    ExecCtx -->|Points to trampolines| checkExitCode
```

These trampolines handle calls from native code back into Go for managing resource growth, waiting, notifications, exceptions, and termination checks.

Sources: [internal/engine/wazevo/engine.go:50-80](), [internal/engine/wazevo/engine.go:983-1074]()

### Memory and Table Operations

Operations like `memory.grow` and `table.grow` eventually require Go to process the change, as WASM linear memory and tables are implemented in Go. The compiled machine code calls these trampolines to:

- Grow the linear memory buffer
- Grow tables by appending elements
- Create ref.func values

The trampoline flow:

1. Load trampoline pointer from `execCtx`
2. Call trampoline which marshals parameters and calls Go
3. Return the new size or index

Sources: [internal/engine/wazevo/call_engine.go:274-371]()

### Atomic Wait/Notify Operations

For WASM threading support:

- `memory.atomic.wait32` and `memory.atomic.wait64` call trampolines to suspend current goroutines waiting for a memory address to reach a certain value.
- `memory.atomic.notify` wakes waiting goroutines.

These are implemented by loading the corresponding trampoline address from the `executionContext` and calling via indirect calls similarly to other trampolines.

Sources: [internal/engine/wazevo/call_engine.go:373-459]()

---

## Ensure Termination Feature

For sandboxing untrusted WASM code, `ensureTermination` enables periodic explicit checks whether execution should stop (e.g., if the module is closed or cancelled). This is implemented in compiled code by calling the `checkModuleExitCodeAddress` trampoline on loop headers.

```mermaid
graph TB
    LoopHeader["Loop Header Block"]
    CheckTrampoline["Load & call checkModuleExitCodeAddress"]
    ModuleExitCheck{"Module exit code set?"}
    ContinueExec["Continue execution"]
    Terminate["Exit with non-zero exit code"]

    LoopHeader --> CheckTrampoline
    CheckTrampoline --> ModuleExitCheck
    ModuleExitCheck -->|No| ContinueExec
    ModuleExitCheck -->|Yes| Terminate
    ContinueExec --> LoopHeader
```

This periodically checks the module's exit status from another goroutine (e.g., due to context cancellation or module close), ensuring timely termination of long-running or infinite loops.

In SSA IR, this looks like:

```ssa
blk1:
  v2 = Load execCtx, checkModuleExitCodeOffset
  CallIndirect v2, execCtx
  ...
  Jump blk1
```

Sources: [internal/engine/wazevo/frontend/frontend_test.go:253-281](), [internal/engine/wazevo/call_engine.go:461-476]()

---

## Function Listeners

When enabled, function listeners allow instrumentation on entry and exit of WASM functions for debugging, logging, or profiling.

### Listener Trampolines

For each function signature type, two trampolines are generated:

- `beforeListenerTrampoline`: Called before the function body is executed.
- `afterListenerTrampoline`: Called after the function returns.

They are stored in the compiled module as:

- `listenerBeforeTrampolines[typeIndex]`
- `listenerAfterTrampolines[typeIndex]`

Compiled code injects calls to these trampolines surrounding the actual function call, passing internal state as needed.

```mermaid
graph LR
    FunctionEntry["Function Entry"]
    StoreExecCtx["Store execCtx to module context"]
    LoadBeforeTrampoline["Load beforeListenerTrampoline (typeIndex)"]
    CallBeforeListener["Call beforeListenerTrampoline"]
    ExecuteBody["Execute function body"]
    LoadAfterTrampoline["Load afterListenerTrampoline (typeIndex)"]
    CallAfterListener["Call afterListenerTrampoline"]
    FunctionReturn["Return to caller"]

    FunctionEntry --> StoreExecCtx
    StoreExecCtx --> LoadBeforeTrampoline
    LoadBeforeTrampoline --> CallBeforeListener
    CallBeforeListener --> ExecuteBody
    ExecuteBody --> LoadAfterTrampoline
    LoadAfterTrampoline --> CallAfterListener
    CallAfterListener --> FunctionReturn
```

These trampolines act as bridges from native calling convention to Go, invoking registered listener callbacks.

Sources: [internal/engine/wazevo/frontend/lower.go:150-152](), [internal/engine/wazevo/frontend/frontend_test.go:72-94](), [internal/engine/wazevo/engine.go:166-177]()

---

## Summary

The execution context and native interop system in wazero's Wazevo engine enables fast and safe execution of compiled WebAssembly code in a Go environment with seamless integration. The architecture includes:

- **Per-call Execution Context**: Holds stack state, exit codes, and trampoline pointers.
- **Per-module Module Context**: Holds memory, globals, functions, and imported resources.
- **Dedicated Stack with Dynamic Growth**: To handle deep recursion and large call frames efficiently.
- **Trampoline Architecture**: Supports transitions between native machine code and Go runtime for system operations.
- **Exit Code Protocol**: Standardized trap and event signaling through exit codes.
- **ABI Compliance and Entry Preambles**: Ensuring correct parameter passing and results marshaling.
- **Support for Debugging and Listeners**: Via listener trampolines called on function boundaries.
- **Ensure Termination Checks**: To safely preempt long-running WASM code.

This layered design balances performance and safety, leveraging Go for resource management and providing native speed execution for WebAssembly.

Sources: [internal/engine/wazevo/call_engine.go:21-476](), [internal/engine/wazevo/module_engine.go:14-35](), [internal/engine/wazevo/wazevoapi/offsetdata.go:1-151](), [internal/engine/wazevo/engine.go:25-88](), [internal/engine/wazevo/backend/abi.go:35-168]()

---

# Page: WASI and System Interface

# WASI and System Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imports/assemblyscript/assemblyscript.go](imports/assemblyscript/assemblyscript.go)
- [imports/emscripten/emscripten.go](imports/emscripten/emscripten.go)
- [imports/wasi_snapshot_preview1/args.go](imports/wasi_snapshot_preview1/args.go)
- [imports/wasi_snapshot_preview1/clock.go](imports/wasi_snapshot_preview1/clock.go)
- [imports/wasi_snapshot_preview1/environ.go](imports/wasi_snapshot_preview1/environ.go)
- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/proc.go](imports/wasi_snapshot_preview1/proc.go)
- [imports/wasi_snapshot_preview1/random.go](imports/wasi_snapshot_preview1/random.go)
- [imports/wasi_snapshot_preview1/wasi.go](imports/wasi_snapshot_preview1/wasi.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)

</details>



This page documents wazero's implementation of WASI (WebAssembly System Interface) and the system abstraction layer that provides filesystem, clocks, random number generation, and other host capabilities to WebAssembly modules.

For information about host functions in general, see [Host Functions](#2.4). For details on runtime configuration of I/O and filesystem mounting, see [Configuration](#2.3).

## Overview

WASI provides a standardized interface for WebAssembly modules to access system resources in a sandboxed manner. wazero implements the `wasi_snapshot_preview1` specification, which defines functions for:

- **Filesystem operations**: opening, reading, writing, and managing files and directories.
- **Standard I/O**: stdin, stdout, and stderr streams.
- **Clocks**: wall clock time and monotonic time.
- **Random number generation**: cryptographically secure random data.
- **Process control**: exit codes and environment variables.

The implementation is structured in three layers:

1. **WASI Host Functions** (`imports/wasi_snapshot_preview1`): WebAssembly-facing implementations of WASI functions.
2. **System Abstraction** (`internal/sys`): Platform-independent abstractions for file descriptors and system context.
3. **Filesystem Backends** (`internal/sysfs`): Concrete implementations supporting various Go filesystem types.

**Architecture: WASI Implementation Layers**

```mermaid
graph TB
    subgraph "WebAssembly Module"
        WasmCode["Wasm Code"]
        WasmImports["Import Declarations<br/>'wasi_snapshot_preview1'"]
    end
    
    subgraph "WASI Host Functions (imports/wasi_snapshot_preview1)"
        FdRead["fdReadFn"]
        FdWrite["fdWriteFn"]
        PathOpen["pathOpenFn"]
        FdClose["fdCloseFn"]
        FdReaddir["fdReaddirFn"]
        ClockTimeGet["clockTimeGetFn"]
        RandomGet["randomGetFn"]
    end
    
    subgraph "System Abstraction (internal/sys)"
        FSContext["FSContext<br/>File Descriptor Table"]
        FileEntry["FileEntry<br/>Name, File, FS"]
        Context["Context<br/>Args, Environ, Clocks"]
    end
    
    subgraph "Filesystem Backends (internal/sysfs)"
        DirFS["DirFS<br/>Host directories"]
        AdaptFS["AdaptFS<br/>fs.FS adapter"]
        ReadFS["ReadFS<br/>Read-only wrapper"]
        OsFile["osFile<br/>OS file handle"]
        FsFile["fsFile<br/>fs.File wrapper"]
    end
    
    WasmImports --> FdRead
    WasmImports --> FdWrite
    WasmImports --> PathOpen
    
    FdRead --> FSContext
    FdWrite --> FSContext
    PathOpen --> FSContext
    FdClose --> FSContext
    FdReaddir --> FSContext
    
    ClockTimeGet --> Context
    RandomGet --> Context
    
    FSContext --> FileEntry
    FileEntry --> DirFS
    FileEntry --> AdaptFS
    FileEntry --> ReadFS
    
    DirFS --> OsFile
    AdaptFS --> FsFile
    ReadFS --> FsFile
```

Sources: [imports/wasi_snapshot_preview1/wasi.go:1-180](), [imports/wasi_snapshot_preview1/fs.go:1-150](), [internal/sys/fs.go:1-60](), [internal/sys/sys.go:15-30]()

## WASI Function Categories

wazero implements the following categories of WASI functions:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **File I/O** | `fd_read`, `fd_write`, `fd_pread`, `fd_pwrite` | Read and write file contents. |
| **File Metadata** | `fd_filestat_get`, `fd_filestat_set_size` | Query and modify file attributes. |
| **File Descriptor** | `fd_close`, `fd_fdstat_get`, `fd_fdstat_set_flags` | Manage file descriptor properties. |
| **Directory** | `fd_readdir`, `path_open`, `path_create_directory` | Navigate and modify directory structure. |
| **Path Operations** | `path_filestat_get`, `path_rename`, `path_unlink_file` | Operations on filesystem paths. |
| **Preopen** | `fd_prestat_get`, `fd_prestat_dir_name` | Discover pre-opened directories. |
| **Synchronization** | `fd_sync`, `fd_datasync` | Flush file data to storage. |
| **Memory Advice** | `fd_advise`, `fd_allocate` | Optimize file access patterns. |
| **Clocks** | `clock_time_get`, `clock_res_get` | Query system time. |
| **Random** | `random_get` | Generate random bytes. |
| **Process** | `proc_exit`, `args_get`, `environ_get` | Process lifecycle and environment. |

Sources: [imports/wasi_snapshot_preview1/fs.go:25-150](), [imports/wasi_snapshot_preview1/clock.go:12-117](), [imports/wasi_snapshot_preview1/wasi.go:181-200]()

## System Context and File Descriptors

The `sys.Context` maintains all module-scoped system resources. It is created during module instantiation and stores file descriptors, environment variables, clock sources, and random number generators.

**File Descriptor Management**

```mermaid
graph TB
    subgraph "internal/sys/sys.go"
        Context["Context<br/>args, environ"]
        FSContext["FSContext"]
    end
    
    subgraph "internal/sys/fs.go"
        FileEntry["FileEntry"]
        EntryName["Name: string"]
        EntryFS["FS: sys.FS"]
        EntryFile["File: sys.File"]
        EntryPreopen["IsPreopen: bool"]
    end
    
    subgraph "File Descriptors (FDs)"
        FdStdin["FdStdin (0)"]
        FdStdout["FdStdout (1)"]
        FdStderr["FdStderr (2)"]
        FdPreopen["FdPreopen (3+)"]
    end
    
    Context --> FSContext
    FSContext --> FdStdin
    FSContext --> FdStdout
    FSContext --> FdStderr
    FSContext --> FdPreopen
    
    FdPreopen --> FileEntry
    FileEntry --> EntryName
    FileEntry --> EntryFS
    FileEntry --> EntryFile
    FileEntry --> EntryPreopen
```

Sources: [internal/sys/sys.go:17-29](), [internal/sys/fs.go:14-30](), [internal/sys/fs.go:35-57]()

### Standard File Descriptors

File descriptors 0-2 are reserved for standard I/O:

- **FdStdin (0)**: Read-only input stream.
- **FdStdout (1)**: Write-only output stream.
- **FdStderr (2)**: Write-only error stream.

These are initialized in `InitFSContext` and mapped to `FileEntry` objects.

Sources: [internal/sys/fs.go:14-17](), [internal/sys/sys.go:191-194]()

### Pre-opened Directories

File descriptors starting at `FdPreopen` (3) represent pre-opened directories. These are configured via `FSConfig` and provide the guest module with access to host filesystems.

**Pre-open characteristics**:
- `IsPreopen` is `true` in the `FileEntry`.
- `Name` contains the guest path (e.g., `/`).
- `fd_close` on a pre-open is supported but returns `ESUCCESS` and removes it from the table.

Sources: [internal/sys/fs.go:18-30](), [internal/sys/fs.go:47-51](), [imports/wasi_snapshot_preview1/fs_test.go:173-180]()

## Filesystem Operations

### Opening Files

The `path_open` function resolves paths relative to a pre-opened directory. The internal `OpenFile` method on `FSContext` handles the allocation of the lowest available file descriptor.

Sources: [internal/sys/fs_test.go:73-88](), [imports/wasi_snapshot_preview1/fs.go:79-100]()

### Directory Reading

The `fd_readdir` function uses a `DirentCache` to handle directory entries, including synthetic `.` and `..` entries.

**Directory Entry Cache**:
- **dotEntries**: Synthesized `.` and `..` entries.
- **dirents**: Cached entries read from the underlying `sys.File`.
- **countRead**: Total count of entries read since the last rewind.

Sources: [internal/sys/fs.go:94-131](), [internal/sys/fs.go:166-201]()

### Clocks and Time

WASI provides access to realtime and monotonic clocks.

- **ClockIDRealtime**: Mapped to `WalltimeNanos()`.
- **ClockIDMonotonic**: Mapped to `Nanotime()`.

The resolution of these clocks is configured in the `sys.Context` and can be queried via `clock_res_get`.

Sources: [imports/wasi_snapshot_preview1/clock.go:42-60](), [imports/wasi_snapshot_preview1/clock.go:95-116](), [internal/sys/sys.go:66-89]()

## Filesystem Backend Implementations

wazero provides several backend implementations for the `sys.FS` interface:

### DirFS: Direct Host Access
`sysfs.DirFS` provides access to a host directory. It handles path cleaning and mapping to ensure the guest cannot escape the sandbox.

Sources: [internal/sys/fs_test.go:26-42](), [internal/sys/fs_test.go:202-214]()

### AdaptFS: Go fs.FS Adapter
`sysfs.AdaptFS` allows using any standard Go `fs.FS` (like `embed.FS` or `fstest.MapFS`) as a WASI filesystem.

Sources: [internal/sys/fs_test.go:33-50](), [internal/sys/sys_test.go:23-26]()

### ReadFS: Read-Only Wrapper
`sysfs.ReadFS` wraps another filesystem to prevent write operations, returning appropriate errors if the guest attempts to modify files.

Sources: [internal/sys/fs_test.go:44-46]()

## Performance Considerations

### Directory Read Caching
The `DirentCache` in `internal/sys` avoids re-reading the entire directory from the host OS when the guest performs multiple small `fd_readdir` calls. It supports a "sliding window" approach where only the necessary entries are buffered.

Sources: [internal/sys/fs.go:106-131]()

### Inode and Stat Caching
WASI functions like `fd_fdstat_get` and `fd_filestat_get` rely on `sys.File.Stat()`. Backend implementations like `osFile` may cache metadata to reduce the overhead of repeated system calls.

Sources: [imports/wasi_snapshot_preview1/fs.go:186-207](), [internal/sys/fs.go:134-144]()

For more details, see the following child pages:
- [WASI Overview](#5.1) — Detailed implementation of snapshot_preview1.
- [Filesystem Operations](#5.2) — Path resolution and file descriptor management.
- [System Abstraction Layer](#5.3) — The `sys.FS` and `sys.File` interfaces.
- [Standard I/O and Stdio Files](#5.4) — Stdin, stdout, and stderr handling.

---

# Page: WASI Overview

# WASI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/allocation/zig/testdata/greet.wasm](examples/allocation/zig/testdata/greet.wasm)
- [examples/allocation/zig/testdata/greet.zig](examples/allocation/zig/testdata/greet.zig)
- [imports/assemblyscript/assemblyscript.go](imports/assemblyscript/assemblyscript.go)
- [imports/emscripten/emscripten.go](imports/emscripten/emscripten.go)
- [imports/wasi_snapshot_preview1/args.go](imports/wasi_snapshot_preview1/args.go)
- [imports/wasi_snapshot_preview1/args_test.go](imports/wasi_snapshot_preview1/args_test.go)
- [imports/wasi_snapshot_preview1/clock.go](imports/wasi_snapshot_preview1/clock.go)
- [imports/wasi_snapshot_preview1/clock_test.go](imports/wasi_snapshot_preview1/clock_test.go)
- [imports/wasi_snapshot_preview1/environ.go](imports/wasi_snapshot_preview1/environ.go)
- [imports/wasi_snapshot_preview1/environ_test.go](imports/wasi_snapshot_preview1/environ_test.go)
- [imports/wasi_snapshot_preview1/example/testdata/zig-cc/cat.wasm](imports/wasi_snapshot_preview1/example/testdata/zig-cc/cat.wasm)
- [imports/wasi_snapshot_preview1/poll.go](imports/wasi_snapshot_preview1/poll.go)
- [imports/wasi_snapshot_preview1/poll_test.go](imports/wasi_snapshot_preview1/poll_test.go)
- [imports/wasi_snapshot_preview1/proc.go](imports/wasi_snapshot_preview1/proc.go)
- [imports/wasi_snapshot_preview1/proc_test.go](imports/wasi_snapshot_preview1/proc_test.go)
- [imports/wasi_snapshot_preview1/random.go](imports/wasi_snapshot_preview1/random.go)
- [imports/wasi_snapshot_preview1/random_test.go](imports/wasi_snapshot_preview1/random_test.go)
- [imports/wasi_snapshot_preview1/sched.go](imports/wasi_snapshot_preview1/sched.go)
- [imports/wasi_snapshot_preview1/sched_test.go](imports/wasi_snapshot_preview1/sched_test.go)
- [imports/wasi_snapshot_preview1/sock.go](imports/wasi_snapshot_preview1/sock.go)
- [imports/wasi_snapshot_preview1/sock_test.go](imports/wasi_snapshot_preview1/sock_test.go)
- [imports/wasi_snapshot_preview1/testdata/cargo-wasi/wasi.rs](imports/wasi_snapshot_preview1/testdata/cargo-wasi/wasi.rs)
- [imports/wasi_snapshot_preview1/testdata/cargo-wasi/wasi.wasm](imports/wasi_snapshot_preview1/testdata/cargo-wasi/wasi.wasm)
- [imports/wasi_snapshot_preview1/testdata/zig-cc/wasi.c](imports/wasi_snapshot_preview1/testdata/zig-cc/wasi.c)
- [imports/wasi_snapshot_preview1/testdata/zig-cc/wasi.wasm](imports/wasi_snapshot_preview1/testdata/zig-cc/wasi.wasm)
- [imports/wasi_snapshot_preview1/wasi.go](imports/wasi_snapshot_preview1/wasi.go)
- [imports/wasi_snapshot_preview1/wasi_stdlib_test.go](imports/wasi_snapshot_preview1/wasi_stdlib_test.go)

</details>



## Purpose and Scope

This document introduces wazero's implementation of the WebAssembly System Interface (WASI), specifically the `wasi_snapshot_preview1` specification. It covers the high-level architecture, design decisions, and how WASI host functions integrate with wazero's system abstraction layer to provide sandboxed access to filesystem, clocks, and other system capabilities.

For detailed information about specific topics:
- Filesystem operations and host functions: see [5.2]()
- System abstraction layer (FSContext, FileEntry): see [5.3]()  
- Standard I/O handling: see [5.4]()
- Host function creation in general: see [2.4]()

## What is WASI?

WASI (WebAssembly System Interface) is a modular system interface for WebAssembly that provides portable, standardized APIs for accessing system resources such as filesystems, clocks, and random number generation. WASI enables WebAssembly modules to interact with the host environment in a safe, sandboxed manner without requiring browser-specific APIs.

wazero implements the `wasi_snapshot_preview1` specification, which is the most widely adopted WASI version. This version is supported by major WebAssembly toolchains including wasi-libc, wasi-sdk, Rust's `wasm32-wasi` target, TinyGo's "wasi" target, and Zig's WebAssembly support [imports/wasi_snapshot_preview1/wasi_stdlib_test.go:35-60]().

Sources: [imports/wasi_snapshot_preview1/wasi.go:30-33](), [imports/wasi_snapshot_preview1/wasi_stdlib_test.go:35-60]()

## Architecture Overview

### WASI Integration Layers

```mermaid
graph TB
    subgraph "WebAssembly Guest Module"
        GuestCode["Guest Code<br/>(Wasm)"]
        WasmImports["Import Declarations<br/>wasi_snapshot_preview1"]
    end
    
    subgraph "WASI Host Functions Layer"
        WASIModule["imports/wasi_snapshot_preview1"]
        FdRead["fd_read"]
        FdWrite["fd_write"]
        PathOpen["path_open"]
        FdClose["fd_close"]
        PollOneoff["poll_oneoff"]
        ClockTimeGet["clock_time_get"]
        RandomGet["random_get"]
    end
    
    subgraph "System Abstraction Layer"
        FSContext["Sys.FS()<br/>File descriptor table"]
        FileEntry["sys.FileEntry<br/>Open file metadata"]
        Context["Sys Context<br/>Clocks, Random, Args, Env"]
    end
    
    subgraph "Internal State"
        ModuleInstance["wasm.ModuleInstance"]
        SysContext["internalsys.Context"]
    end
    
    WasmImports --> WASIModule
    GuestCode --> WasmImports
    
    WASIModule --> FdRead
    WASIModule --> FdWrite
    WASIModule --> PathOpen
    WASIModule --> FdClose
    WASIModule --> PollOneoff
    WASIModule --> ClockTimeGet
    WASIModule --> RandomGet
    
    FdRead --> ModuleInstance
    PollOneoff --> ModuleInstance
    
    ModuleInstance --> SysContext
    SysContext --> FSContext
    SysContext --> Context
    
    FSContext --> FileEntry
```

**WASI Architecture: Guest to Host Integration**

wazero's WASI implementation is organized into layers that bridge the WebAssembly guest and the Go host environment. The entry point for instantiation is `wasi_snapshot_preview1.Instantiate` [imports/wasi_snapshot_preview1/wasi.go:55-57](), which uses a `HostModuleBuilder` to export the necessary functions into the runtime [imports/wasi_snapshot_preview1/wasi.go:85-89]().

1. **WASI Host Functions Layer** (`imports/wasi_snapshot_preview1`): Implements WASI API functions that are exported to WebAssembly modules. These functions handle parameter marshalling (reading from `api.Memory`), validation, and error code translation [imports/wasi_snapshot_preview1/wasi.go:147-164]().
2. **System Abstraction Layer**: Host functions access system state via the `wasm.ModuleInstance.Sys` context [imports/wasi_snapshot_preview1/poll.go:85-90](). This context holds the filesystem state (`FS()`) and system resources like clocks and random number generators [imports/wasi_snapshot_preview1/clock.go:42-44]().

Sources: [imports/wasi_snapshot_preview1/wasi.go:49-57](), [imports/wasi_snapshot_preview1/poll.go:85-90](), [imports/wasi_snapshot_preview1/clock.go:42-44]()

## Execution and Data Flow

WASI functions follow a standard pattern: they receive parameters as a slice of `uint64` (representing Wasm `i32` or `i64` types), perform operations using the module's memory and system context, and return a `sys.Errno` [imports/wasi_snapshot_preview1/clock.go:42-60]().

### Example: `poll_oneoff` Implementation
The `poll_oneoff` function demonstrates the complexity of WASI host functions. It must:
1. Read multiple subscriptions from linear memory [imports/wasi_snapshot_preview1/poll.go:64-67]().
2. Process different event types (Clock, FdRead, FdWrite) [imports/wasi_snapshot_preview1/poll.go:115-163]().
3. Handle blocking file descriptors by using the `sys.Pollable` interface [imports/wasi_snapshot_preview1/poll.go:181-190]().
4. Write results back to memory in a packed format [imports/wasi_snapshot_preview1/poll.go:212-216]().

Sources: [imports/wasi_snapshot_preview1/poll.go:51-219](), [imports/wasi_snapshot_preview1/poll_test.go:20-64]()

## Host Function Mapping

The module `wasi_snapshot_preview1` exports a specific set of functions defined by the specification. In wazero, these are registered via `exportFunctions` [imports/wasi_snapshot_preview1/wasi.go:175-187]().

| WASI Function | Code Entity | Description |
|:---|:---|:---|
| `args_get` | `argsGet` | Reads command-line arguments into memory [imports/wasi_snapshot_preview1/wasi.go:181]() |
| `environ_get` | `environGet` | Reads environment variables into memory [imports/wasi_snapshot_preview1/wasi.go:183]() |
| `clock_time_get` | `clockTimeGet` | Returns the current time from a specific clock [imports/wasi_snapshot_preview1/clock.go:93]() |
| `poll_oneoff` | `pollOneoff` | Wait for events on multiple file descriptors or clocks [imports/wasi_snapshot_preview1/poll.go:39]() |
| `proc_exit` | `procExit` | Terminates execution with an exit code [imports/wasi_snapshot_preview1/proc.go:21]() |
| `random_get` | `randomGet` | Fills a buffer with random data [imports/wasi_snapshot_preview1/wasi.go:202]() |

Sources: [imports/wasi_snapshot_preview1/wasi.go:175-210](), [imports/wasi_snapshot_preview1/clock.go:93-95](), [imports/wasi_snapshot_preview1/proc.go:21-27]()

## Implementation Details

### Memory Marshalling
Since WebAssembly 1.0 only supports numeric types, complex structures are passed as memory offsets. Host functions use `mod.Memory()` to read and write data [imports/wasi_snapshot_preview1/poll.go:61-68](). 
- **Strings**: Encoded as a pair of `i32` (offset and length) [imports/wasi_snapshot_preview1/wasi.go:148-150]().
- **iovecs**: Encoded as a pair of `i32` (offset and count) [imports/wasi_snapshot_preview1/wasi.go:151-153]().
- **Results**: Since WASI functions return an `Errno` as the primary result, other return values are written to a memory offset provided as an input parameter [imports/wasi_snapshot_preview1/wasi.go:154-158]().

### Clocks and Time
WASI supports different clock IDs, primarily `realtime` and `monotonic` [imports/wasi_snapshot_preview1/clock.go:47-54](). 
- `clock_res_get`: Returns the resolution of the clock [imports/wasi_snapshot_preview1/clock.go:12-40]().
- `clock_time_get`: Returns the current timestamp in nanoseconds [imports/wasi_snapshot_preview1/clock.go:62-92]().

Sources: [imports/wasi_snapshot_preview1/wasi.go:147-172](), [imports/wasi_snapshot_preview1/clock.go:42-60](), [imports/wasi_snapshot_preview1/clock_test.go:12-52]()

### Process Lifecycle
The `proc_exit` function is unique because it must stop the execution of the WebAssembly module immediately. In wazero, this is achieved by calling `mod.CloseWithExitCode` and then triggering a Go `panic` with a `sys.ExitError` [imports/wasi_snapshot_preview1/proc.go:29-38](). This ensures that the runtime unwinds correctly and the caller receives the exit code.

Sources: [imports/wasi_snapshot_preview1/proc.go:29-39]()

## Other Runtimes and Languages
wazero's WASI implementation is tested against multiple toolchains to ensure compatibility:
- **Zig**: Uses WASI for standard library features like `ls`, `stat`, and `sleep` [imports/wasi_snapshot_preview1/wasi_stdlib_test.go:51-59]().
- **TinyGo**: Supported via the "wasi" target [imports/wasi_snapshot_preview1/wasi_stdlib_test.go:46-49]().
- **Rust (Cargo-WASI)**: Verified for standard I/O and filesystem operations [imports/wasi_snapshot_preview1/wasi_stdlib_test.go:38-41]().
- **AssemblyScript**: Often uses a "wasi-shim" or specific "env" imports like `abort` and `trace` [imports/assemblyscript/assemblyscript.go:1-25]().
- **Emscripten**: Requires WASI for exit handling but primarily uses the `env` module for its own imports [imports/emscripten/emscripten.go:1-13]().

Sources: [imports/wasi_snapshot_preview1/wasi_stdlib_test.go:35-70](), [imports/assemblyscript/assemblyscript.go:1-25](), [imports/emscripten/emscripten.go:1-13]()

---

# Page: Filesystem Operations

# Filesystem Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/testdata/go/wasi.go](imports/wasi_snapshot_preview1/testdata/go/wasi.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [imports/wasi_snapshot_preview1/wasi_snapshot_preview1_test.go](imports/wasi_snapshot_preview1/wasi_snapshot_preview1_test.go)
- [imports/wasi_snapshot_preview1/wasi_stdlib_unix_test.go](imports/wasi_snapshot_preview1/wasi_stdlib_unix_test.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/lazy.go](internal/sys/lazy.go)
- [internal/sys/stdio.go](internal/sys/stdio.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)
- [internal/sysfs/adapter.go](internal/sysfs/adapter.go)
- [internal/sysfs/adapter_test.go](internal/sysfs/adapter_test.go)
- [internal/sysfs/datasync_linux.go](internal/sysfs/datasync_linux.go)
- [internal/sysfs/dir_test.go](internal/sysfs/dir_test.go)
- [internal/sysfs/dirfs.go](internal/sysfs/dirfs.go)
- [internal/sysfs/dirfs_test.go](internal/sysfs/dirfs_test.go)
- [internal/sysfs/file.go](internal/sysfs/file.go)
- [internal/sysfs/file_test.go](internal/sysfs/file_test.go)
- [internal/sysfs/file_unix.go](internal/sysfs/file_unix.go)
- [internal/sysfs/file_unsupported.go](internal/sysfs/file_unsupported.go)
- [internal/sysfs/file_windows.go](internal/sysfs/file_windows.go)
- [internal/sysfs/futimens.go](internal/sysfs/futimens.go)
- [internal/sysfs/futimens_darwin.go](internal/sysfs/futimens_darwin.go)
- [internal/sysfs/futimens_linux.go](internal/sysfs/futimens_linux.go)
- [internal/sysfs/futimens_test.go](internal/sysfs/futimens_test.go)
- [internal/sysfs/futimens_unsupported.go](internal/sysfs/futimens_unsupported.go)
- [internal/sysfs/futimens_windows.go](internal/sysfs/futimens_windows.go)
- [internal/sysfs/osfile.go](internal/sysfs/osfile.go)
- [internal/sysfs/readfs.go](internal/sysfs/readfs.go)
- [internal/sysfs/readfs_test.go](internal/sysfs/readfs_test.go)
- [internal/sysfs/sock.go](internal/sysfs/sock.go)
- [internal/sysfs/sock_supported.go](internal/sysfs/sock_supported.go)
- [internal/sysfs/sock_test.go](internal/sysfs/sock_test.go)
- [internal/sysfs/sock_unix.go](internal/sysfs/sock_unix.go)
- [internal/sysfs/sock_unsupported.go](internal/sysfs/sock_unsupported.go)
- [internal/sysfs/sock_windows.go](internal/sysfs/sock_windows.go)
- [internal/sysfs/sysfs.go](internal/sysfs/sysfs.go)
- [internal/sysfs/sysfs_test.go](internal/sysfs/sysfs_test.go)
- [sys/stat.go](sys/stat.go)
- [sys/stat_test.go](sys/stat_test.go)

</details>



## Purpose and Scope

This page documents the WASI filesystem host functions implemented in wazero, covering file descriptor management, file I/O operations, directory enumeration, and path-based operations. These functions provide WebAssembly modules with sandboxed access to host filesystem resources.

For the underlying filesystem abstraction layer that these functions use, see [System Abstraction Layer](#5.3). For standard I/O handling (stdin/stdout/stderr), see [Standard I/O and Stdio Files](#5.4). For general WASI implementation details, see [WASI Overview](#5.1).

## File Descriptor Model

WASI uses POSIX-style file descriptors as integer handles to open files and directories. Wazero maintains a file descriptor table in `FSContext` that maps file descriptor numbers to `FileEntry` structures.

### Reserved File Descriptors

| FD | Name | Purpose |
|----|------|---------|
| 0 | `FdStdin` | Standard input |
| 1 | `FdStdout` | Standard output |
| 2 | `FdStderr` | Standard error |
| 3 | `FdPreopen` | The first pre-opened directory (usually `/`) |

The first preopen directory is always assigned file descriptor 3, following wasi-libc conventions. Additional file descriptors are allocated sequentially from the `openedFiles` table.

**Diagram: File Descriptor Table Structure**

```mermaid
graph TB
    subgraph "FSContext"
        FDTable["openedFiles<br/>(descriptor.Table)"]
    end
    
    subgraph "File Descriptors"
        FD0["FD 0<br/>FdStdin"]
        FD1["FD 1<br/>FdStdout"]
        FD2["FD 2<br/>FdStderr"]
        FD3["FD 3<br/>FdPreopen"]
        FD4["FD 4+<br/>user files"]
    end
    
    subgraph "FileEntry"
        FE_Name["Name: string"]
        FE_IsPreopen["IsPreopen: bool"]
        FE_FS["FS: sys.FS"]
        FE_File["File: sys.File"]
        FE_DirentCache["direntCache: *DirentCache"]
    end
    
    FDTable --> FD0
    FDTable --> FD1
    FDTable --> FD2
    FDTable --> FD3
    FDTable --> FD4
    
    FD3 --> FE_Name
    FD3 --> FE_IsPreopen
    FD3 --> FE_FS
    FD3 --> FE_File
    FD3 --> FE_DirentCache
```

Sources: [internal/sys/fs.go:14-30](), [internal/sys/fs.go:35-57](), [internal/sys/fs_test.go:62-70]()

### Preopen Directories

Preopen directories are filesystem roots mounted when the module is instantiated. They are marked with `IsPreopen: true` in the `FileEntry`. Unlike regular files, preopens are often lazily opened and provide the base for relative path operations.

Sources: [internal/sys/fs.go:46-47](), [internal/sys/fs_test.go:236-240]()

## Core File Operations

### Reading and Writing

WASI provides both positional and sequential read/write operations. In wazero, these functions translate guest memory offsets into host buffers before calling the underlying `sys.File` methods.

| Function | Description | Position |
|----------|-------------|----------|
| `fd_read` | Read from file | Updates offset |
| `fd_write` | Write to file | Updates offset |
| `fd_pread` | Read at offset | Does not update |
| `fd_pwrite` | Write at offset | Does not update |

**Diagram: Read Operation Flow**

```mermaid
graph LR
    subgraph "WebAssembly Module"
        Guest["Guest calls<br/>wasip1.FdReadName"]
    end
    
    subgraph "WASI Host Functions"
        FdRead["fdReadFn()<br/>fs.go"]
        Readv["readv()<br/>fs.go"]
    end
    
    subgraph "sys.FSContext"
        LookupFile["LookupFile(fd)"]
        FileEntry["*FileEntry"]
    end
    
    subgraph "sysfs.osFile"
        FileRead["Read(buf)<br/>osfile.go:190"]
        ReadFd["readFd(fd, buf)<br/>osfile.go:195"]
    end
    
    Guest --> FdRead
    FdRead --> LookupFile
    LookupFile --> FileEntry
    FdRead --> Readv
    Readv --> FileRead
    FileRead --> ReadFd
```

Sources: [imports/wasi_snapshot_preview1/fs.go:765-767](), [internal/sysfs/osfile.go:189-204](), [imports/wasi_snapshot_preview1/wasi_bench_test.go:68-76]()

### File Descriptor State Operations

| Function | Description | Implementation |
|----------|-------------|----------------|
| `fd_close` | Close file descriptor | Calls `fsc.CloseFile(fd)` |
| `fd_fdstat_get` | Get FD flags and type | Returns 24-byte struct |
| `fd_seek` | Change file position | Calls `f.File.Seek(...)` |
| `fd_sync` | Flush to storage | Calls `f.File.Sync()` |
| `fd_datasync` | Flush data only | Calls `f.File.Datasync()` |

**Diagram: fdstat Byte Layout**

```mermaid
graph LR
    subgraph "fdstat (24 bytes)"
        FT["fs_filetype<br/>byte 0"]
        FF["fs_flags<br/>bytes 2-3"]
        PAD["padding<br/>bytes 4-7"]
        RB["fs_right_base<br/>bytes 8-15"]
        RI["fs_right_inheriting<br/>bytes 16-23"]
    end
    
    subgraph "fs_flags Bits"
        APPEND["FD_APPEND (0x0001)"]
        NONBLOCK["FD_NONBLOCK (0x0004)"]
    end
    
    FF -.-> APPEND
    FF -.-> NONBLOCK
```

Sources: [imports/wasi_snapshot_preview1/fs.go:118-125](), [imports/wasi_snapshot_preview1/fs.go:159-181](), [imports/wasi_snapshot_preview1/fs.go:133-143]()

## Directory Operations

### Directory Enumeration (fd_readdir)

The `fd_readdir` function reads directory entries. Because host OS directory reading can be inconsistent (e.g., files added after `opendir` might not appear), wazero uses a `DirentCache` to provide a stable "sliding window" for the guest.

**Diagram: fd_readdir and DirentCache Interaction**

```mermaid
graph TB
    subgraph "WASI Host Function"
        FdReaddir["fdReaddirFn"]
    end
    
    subgraph "sys.FileEntry"
        GetCache["DirentCache()"]
    end
    
    subgraph "sys.DirentCache"
        Read["Read(pos, n)"]
        DotEntries["dotEntries ('.', '..')"]
        CacheBuf["dirents []sys.Dirent"]
    end
    
    subgraph "sysfs.osFile"
        Readdir["Readdir(n)"]
    end
    
    FdReaddir --> GetCache
    GetCache --> Read
    Read --> DotEntries
    Read --> CacheBuf
    CacheBuf -->|Cache Miss| Readdir
```

Sources: [internal/sys/fs.go:71-91](), [internal/sys/fs.go:110-131](), [internal/sys/fs.go:166-201]()

#### Dirent Caching Strategy

The `DirentCache` handles several complexities:
1. **Synthesized Entries**: WASI requires `.` and `..` entries which wazero generates manually via `synthesizeDotEntries`.
2. **Cookies**: The `pos` (cookie) is a zero-based index of all dirents read.
3. **Rewinding**: If `pos == 0`, the cache is cleared and the underlying file is rewound via `Seek(0, io.SeekStart)`.

Sources: [internal/sys/fs.go:134-145](), [internal/sys/fs.go:167-178]()

## File Metadata and Stats

WASI provides `filestat` structures to describe file metadata.

| Field | Size | Description |
|-------|------|-------------|
| `dev` | 8 bytes | Device ID |
| `ino` | 8 bytes | Inode number |
| `filetype`| 1 byte | File type (Regular, Directory, etc.) |
| `nlink` | 8 bytes | Number of hard links |
| `size` | 8 bytes | File size in bytes |
| `atim` | 8 bytes | Last access time |
| `mtim` | 8 bytes | Last modification time |
| `ctim` | 8 bytes | Last status change time |

Sources: [imports/wasi_snapshot_preview1/fs.go:337-353](), [internal/sysfs/osfile.go:174-187]()

## Path-Based Operations

Path operations are performed relative to a base directory file descriptor.

| Function | Host Implementation |
|----------|---------------------|
| `path_open` | `fsc.OpenFile(baseFS, path, flag, perm)` |
| `path_create_directory` | `baseFS.Mkdir(path, perm)` |
| `path_rename` | `baseFS.Rename(old, new)` |
| `path_unlink_file` | `baseFS.Unlink(path)` |
| `path_readlink` | `baseFS.Readlink(path)` |

### Symlink Security

The `Symlink` implementation in `dirFS` prevents escaping the sandbox by checking if the `oldName` (the target of the link) is an absolute path. If it is, it returns `EPERM`.

Sources: [internal/sysfs/dirfs.go:44-46](), [internal/sysfs/dirfs.go:58-65](), [internal/sysfs/dirfs.go:96-100]()

## File Allocation and Advice

### fd_allocate

`fd_allocate` forces the allocation of space in a file. If the requested tail (`offset + len`) is greater than the current size, wazero calls `Truncate` to extend the file.

Sources: [imports/wasi_snapshot_preview1/fs.go:74-100]()

### fd_advise

`fd_advise` provides hints about file access patterns (Sequential, Random, etc.). In wazero, this is currently a **noop** that returns `ErrnoSuccess`, as these are best-effort optimizations that do not affect the functional semantics of the Wasm application.

Sources: [imports/wasi_snapshot_preview1/fs.go:31-62]()

## Error Handling

WASI functions return `Errno` values. Wazero maps host OS errors to WASI-compliant errnos using `experimentalsys.UnwrapOSError`.

| WASI Errno | Go/Host Equivalent |
|------------|--------------------|
| `EBADF` | Invalid file descriptor or file closed |
| `ENOENT` | File or path not found |
| `EISDIR` | Operation on directory not allowed |
| `EINVAL` | Invalid argument (e.g. negative offset) |
| `EFAULT` | Memory access out of bounds |

Sources: [imports/wasi_snapshot_preview1/fs.go:39-41](), [internal/sysfs/osfile.go:175-177](), [internal/sysfs/dirfs.go:61-63]()

---

# Page: System Abstraction Layer

# System Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/sys/errno.go](experimental/sys/errno.go)
- [experimental/sys/syscall_errno.go](experimental/sys/syscall_errno.go)
- [experimental/sys/syscall_errno_unsupported.go](experimental/sys/syscall_errno_unsupported.go)
- [experimental/sys/syscall_errno_windows.go](experimental/sys/syscall_errno_windows.go)
- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/lazy.go](internal/sys/lazy.go)
- [internal/sys/stdio.go](internal/sys/stdio.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)
- [internal/sysfs/adapter.go](internal/sysfs/adapter.go)
- [internal/sysfs/adapter_test.go](internal/sysfs/adapter_test.go)
- [internal/sysfs/dir_test.go](internal/sysfs/dir_test.go)
- [internal/sysfs/dirfs.go](internal/sysfs/dirfs.go)
- [internal/sysfs/dirfs_test.go](internal/sysfs/dirfs_test.go)
- [internal/sysfs/file.go](internal/sysfs/file.go)
- [internal/sysfs/file_test.go](internal/sysfs/file_test.go)
- [internal/sysfs/osfile.go](internal/sysfs/osfile.go)
- [internal/sysfs/poll.go](internal/sysfs/poll.go)
- [internal/sysfs/poll_darwin.go](internal/sysfs/poll_darwin.go)
- [internal/sysfs/poll_linux.go](internal/sysfs/poll_linux.go)
- [internal/sysfs/poll_test.go](internal/sysfs/poll_test.go)
- [internal/sysfs/poll_unsupported.go](internal/sysfs/poll_unsupported.go)
- [internal/sysfs/poll_windows.go](internal/sysfs/poll_windows.go)
- [internal/sysfs/poll_windows_test.go](internal/sysfs/poll_windows_test.go)
- [internal/sysfs/readfs.go](internal/sysfs/readfs.go)
- [internal/sysfs/readfs_test.go](internal/sysfs/readfs_test.go)
- [internal/sysfs/stat_unsupported.go](internal/sysfs/stat_unsupported.go)
- [internal/sysfs/stat_windows.go](internal/sysfs/stat_windows.go)
- [internal/sysfs/sysfs.go](internal/sysfs/sysfs.go)
- [internal/sysfs/sysfs_test.go](internal/sysfs/sysfs_test.go)
- [internal/wasip1/errno.go](internal/wasip1/errno.go)
- [sys/stat.go](sys/stat.go)
- [sys/stat_bsd.go](sys/stat_bsd.go)
- [sys/stat_unsupported.go](sys/stat_unsupported.go)
- [sys/stat_windows.go](sys/stat_windows.go)

</details>



## Purpose and Scope

This document describes wazero's system abstraction layer that provides a unified interface for filesystem operations across different filesystem backends. The abstraction enables WASI host functions to interact with files and directories through a consistent API, whether backed by the real OS filesystem, embedded filesystems, or custom implementations.

For information about specific WASI filesystem operations that use this layer, see [Filesystem Operations](#5.2). For details on standard I/O handling, see [Standard I/O and Stdio Files](#5.4).

**Sources:** [internal/sys/fs.go:1-12](), [internal/sysfs/sysfs.go:1-7]()

## System Architecture Overview

The system abstraction layer sits between WASI host functions and actual filesystem implementations, managing file descriptors, caching directory entries, and providing a consistent interface regardless of the underlying filesystem type.

Title: System Abstraction Component Mapping
```mermaid
graph TB
    subgraph "WASI Host Functions"
        FdRead["wasi_snapshot_preview1.fd_read"]
        FdWrite["wasi_snapshot_preview1.fd_write"]
        FdReaddir["wasi_snapshot_preview1.fd_readdir"]
        PathOpen["wasi_snapshot_preview1.path_open"]
    end
    
    subgraph "System Abstraction Layer"
        FSContext["sys.FSContext<br/>File Descriptor Manager"]
        FileTable["sys.FileTable<br/>descriptor.Table[int32, *FileEntry]"]
        FileEntry["sys.FileEntry<br/>Name, FS, File, DirentCache"]
        DirentCache["sys.DirentCache<br/>Directory Entry Cache"]
    end
    
    subgraph "Filesystem Backends"
        DirFS["sysfs.dirFS<br/>OS Filesystem"]
        AdaptFS["sysfs.AdaptFS<br/>fs.FS Wrapper"]
        ReadFS["sysfs.ReadFS<br/>Read-only Wrapper"]
    end
    
    subgraph "Underlying Implementations"
        OSFile["sysfs.osFile"]
        EmbedFS["embed.FS"]
        MapFS["fstest.MapFS"]
    end
    
    FdRead --> FSContext
    FdWrite --> FSContext
    FdReaddir --> FSContext
    PathOpen --> FSContext
    
    FSContext --> FileTable
    FileTable --> FileEntry
    FileEntry --> DirentCache
    FileEntry --> DirFS
    FileEntry --> AdaptFS
    FileEntry --> ReadFS
    
    DirFS --> OSFile
    AdaptFS --> EmbedFS
    AdaptFS --> MapFS
    ReadFS --> DirFS
```

**Sources:** [internal/sys/fs.go:35-57](), [imports/wasi_snapshot_preview1/fs.go:25-182](), [internal/sysfs/osfile.go:28-46]()

## FSContext - File Descriptor Management

`FSContext` is the central component that manages all open files and directories for a module instance. It maintains a file descriptor table and provides methods for file operations.

### Core Structure

[internal/sys/fs.go:253-258]()

```go
type FSContext struct {
	openedFiles FileTable
}
```

The `FileTable` type is a specialization of a generic descriptor table that maps 32-bit file descriptor integers to `FileEntry` pointers.

### Standard File Descriptors

[internal/sys/fs.go:14-30]()

| Constant | Value | Description |
|----------|-------|-------------|
| `FdStdin` | 0 | Standard input |
| `FdStdout` | 1 | Standard output |
| `FdStderr` | 2 | Standard error |
| `FdPreopen` | 3 | First pre-opened directory |

File descriptors 3 and above are allocated for user-opened files and pre-opened directories. The value 3 for `FdPreopen` follows POSIX-style allocation where the lowest available number is used, as expected by wasi-libc [internal/sys/fs.go:20-29]().

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `LookupFile` | `(fd int32) (*FileEntry, bool)` | Retrieves a file entry by descriptor |
| `OpenFile` | `(fs sys.FS, path string, flag sys.Oflag, perm fs.FileMode) (int32, sys.Errno)` | Opens a file and returns its descriptor |
| `CloseFile` | `(fd int32) sys.Errno` | Closes a file and removes it from the table |
| `Renumber` | `(from, to int32) sys.Errno` | Moves a file descriptor from one number to another |

[internal/sys/fs.go:264-373]()

### Initialization

The `InitFSContext` method sets up the file descriptor table with standard I/O streams and pre-opened filesystems:

[internal/sys/fs.go:375-418]()

Title: FSContext Initialization Flow
```mermaid
graph LR
    Init["InitFSContext"] --> Stdin["Insert FdStdin<br/>File: stdin reader"]
    Init --> Stdout["Insert FdStdout<br/>File: stdout writer"]
    Init --> Stderr["Insert FdStderr<br/>File: stderr writer"]
    Init --> Preopens["Insert Pre-opened<br/>Directories (FD 3+)"]
```

**Sources:** [internal/sys/fs.go:14-418](), [internal/sys/fs_test.go:22-94]()

## FileEntry - Opened File Representation

`FileEntry` represents an open file or directory in the file descriptor table. It contains all metadata and state associated with the opened file.

### Structure

[internal/sys/fs.go:35-57]()

| Field | Type | Description |
|-------|------|-------------|
| `Name` | `string` | Guest path up to pre-open (can drift on rename) |
| `IsPreopen` | `bool` | True if this is a lazily-opened pre-opened directory |
| `FS` | `sys.FS` | Filesystem associated with the pre-open |
| `File` | `sys.File` | Underlying file handle (always non-nil) |
| `direntCache` | `*DirentCache` | Directory entry cache (nil until first use) |

### Pre-opened Directories

Pre-opened directories are marked with `IsPreopen=true`. When initialized via `InitFSContext`, they often use a `lazyDir` [internal/sys/lazy.go]() implementation that defers actual opening until first access to avoid unnecessary resource usage.

### Directory Entry Caching

The `DirentCache` method lazily initializes directory entry caching:

[internal/sys/fs.go:71-91]()

Title: DirentCache Lazy Initialization
```mermaid
sequenceDiagram
    participant Caller
    participant FileEntry
    participant DirentCache
    participant File
    
    Caller->>FileEntry: DirentCache()
    FileEntry->>FileEntry: Check if direntCache != nil
    alt Cache exists
        FileEntry-->>Caller: Return cached DirentCache
    else No cache
        FileEntry->>File: IsDir()
        File-->>FileEntry: isDir, errno
        alt Not a directory
            FileEntry-->>Caller: sys.ENOTDIR
        else Is directory
            FileEntry->>FileEntry: synthesizeDotEntries()
            FileEntry->>FileEntry: Create DirentCache
            FileEntry-->>Caller: Return new DirentCache
        end
    end
```

**Sources:** [internal/sys/fs.go:35-91](), [internal/sys/fs_test.go:253-296]()

## DirentCache - Directory Reading Optimization

`DirentCache` provides a caching layer for directory reading operations. It implements a sliding window cache to support re-reading directory entries while avoiding excessive memory usage for large directories.

### Design Rationale

[internal/sys/fs.go:94-109]()

The cache design addresses several requirements:
- **Dot entries**: "." and ".." must always be returned first [internal/sys/fs.go:100]().
- **Variable-length names**: Entry names can exceed memory size and require re-reading [internal/sys/fs.go:101-102]().
- **Position-based reading**: WASI `fd_readdir` uses position (cookie) for continuation [internal/sys/fs.go:97-99]().
- **Memory efficiency**: Sliding window approach prevents caching all entries of large directories [internal/sys/fs.go:108-109]().

### Structure

[internal/sys/fs.go:110-131]()

| Field | Type | Description |
|-------|------|-------------|
| `f` | `sys.File` | Underlying file handle |
| `dotEntries` | `[]sys.Dirent` | Pre-synthesized "." and ".." entries |
| `dirents` | `[]sys.Dirent` | Currently cached entries (nil = unread) |
| `countRead` | `uint64` | Total entries read since last rewind |
| `eof` | `bool` | True when underlying file is at EOF |

### Read Behavior

[internal/sys/fs.go:166-239]()

The `Read(pos uint64, n uint32)` method implements caching logic:

Title: DirentCache Read Logic
```mermaid
stateDiagram-v2
    [*] --> CheckPosition
    CheckPosition --> OutOfBounds: pos > countRead
    CheckPosition --> Rewind: pos == 0 && dirents != nil
    CheckPosition --> UseCache: pos within cache
    CheckPosition --> ReadMore: pos at cache end && !eof
    
    OutOfBounds --> [*]: Return ENOENT
    Rewind --> SeekToZero
    SeekToZero --> ClearCache
    ClearCache --> CheckPosition
    
    UseCache --> SliceCache
    SliceCache --> CheckNeed
    CheckNeed --> ReturnCached: n entries available
    CheckNeed --> ReadMore: need more entries
    
    ReadMore --> CallReaddir
    CallReaddir --> AppendCache
    AppendCache --> ReturnCached
    
    ReturnCached --> [*]: Return dirents
```

**Sources:** [internal/sys/fs.go:94-251](), [internal/sys/fs_test.go:253-296]()

## Filesystem Backend Implementations

The system abstraction layer supports multiple filesystem backend types through the `sys.FS` interface.

### DirFS - OS Filesystem Access

[internal/sysfs/dirfs.go:13-36]()

`dirFS` provides full read-write access to a directory on the host operating system.

**Key characteristics:**
- Maps guest paths to OS paths via `join` [internal/sysfs/dirfs.go:125-137]().
- Normalizes directory paths with trailing separators [internal/sysfs/dirfs.go:20-25]().

**Constructor:**
```go
sysfs.DirFS(dir string) experimentalsys.FS
```

### AdaptFS - Generic fs.FS Wrapper

[internal/sysfs/adapter.go:12-19]()

`AdaptFS` wraps any Go `fs.FS` implementation (like `embed.FS`) to provide read-only access.

### ReadFS - Read-Only Enforcement

[internal/sysfs/readfs.go:9-11]()

`ReadFS` wraps any `sys.FS` to enforce read-only access, returning `sys.ENOSYS` for write operations [internal/sysfs/readfs.go:24-61]().

**Sources:** [internal/sysfs/dirfs.go:13-137](), [internal/sysfs/adapter.go:12-85](), [internal/sysfs/readfs.go:9-61]()

## File Descriptor Lifecycle

### Allocation and Opening

Title: File Opening Sequence
```mermaid
sequenceDiagram
    participant WASI as wasi_snapshot_preview1
    participant FSContext as sys.FSContext
    participant FileTable as sys.FileTable
    participant FS as sys.FS Backend
    participant File as sys.File
    
    WASI->>FSContext: OpenFile(fs, path, flag, perm)
    FSContext->>FS: OpenFile(path, flag, perm)
    FS->>File: Create/Open
    File-->>FS: sys.File, errno
    FS-->>FSContext: sys.File, errno
    alt errno != 0
        FSContext-->>WASI: 0, errno
    else Success
        FSContext->>FSContext: Create FileEntry
        FSContext->>FileTable: Insert(fileEntry)
        FileTable-->>FSContext: newFD, ok
        FSContext-->>WASI: newFD, 0
    end
```

[internal/sys/fs.go:269-287]()

### Renumbering

The `Renumber` operation moves a file from one descriptor to another [internal/sys/fs.go:289-315](). Pre-opened files cannot be renumbered [internal/sys/fs.go:303-305]().

### Cleanup and Closure

The `Close` method on `FSContext` closes all open files in the table [internal/sys/fs.go:361-373]().

**Sources:** [internal/sys/fs.go:269-373](), [internal/sys/fs_test.go:156-200](), [imports/wasi_snapshot_preview1/fs.go:120-125]()

---

# Page: Standard I/O and Stdio Files

# Standard I/O and Stdio Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [internal/sock/sock_supported.go](internal/sock/sock_supported.go)
- [internal/sock/sock_unsupported.go](internal/sock/sock_unsupported.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/lazy.go](internal/sys/lazy.go)
- [internal/sys/stdio.go](internal/sys/stdio.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)
- [internal/sysfs/dir_test.go](internal/sysfs/dir_test.go)
- [internal/sysfs/file.go](internal/sysfs/file.go)
- [internal/sysfs/file_test.go](internal/sysfs/file_test.go)
- [internal/sysfs/nonblock_unix.go](internal/sysfs/nonblock_unix.go)
- [internal/sysfs/nonblock_windows.go](internal/sysfs/nonblock_windows.go)
- [internal/sysfs/osfile.go](internal/sysfs/osfile.go)
- [sys/stat.go](sys/stat.go)

</details>



This page documents how wazero implements standard I/O streams (stdin, stdout, stderr) as file descriptors 0, 1, and 2, including the abstraction layers that adapt various Go I/O types into the WASI filesystem interface. This covers the creation, configuration, and special handling of stdio files in the file descriptor table.

For general filesystem operations and the file descriptor table, see [System Abstraction Layer](5.3). For WASI filesystem host functions, see [Filesystem Operations](5.2).

## File Descriptor Assignment

wazero assigns the first three file descriptors to standard I/O streams following POSIX conventions:

| File Descriptor | Constant | Purpose | Default Behavior |
|----------------|----------|---------|------------------|
| 0 | `FdStdin` | Standard input | Read-only, blocks on read |
| 1 | `FdStdout` | Standard output | Write-only |
| 2 | `FdStderr` | Standard error | Write-only |
| 3+ | `FdPreopen` | Pre-opened directories | First user file descriptor |

The constants are defined in `internal/sys/fs.go`, which explains that FD 3 is chosen because "the lowest available number is used to open the next file" in POSIX systems, and FDs 0-2 are reserved for stdio [internal/sys/fs.go:14-30]().

```mermaid
graph TB
    subgraph "File Descriptor Table (FileTable)"
        FD0["fd=0<br/>(FdStdin)"]
        FD1["fd=1<br/>(FdStdout)"]
        FD2["fd=2<br/>(FdStderr)"]
        FD3["fd=3<br/>(FdPreopen)"]
        FDn["fd=4+<br/>(User files)"]
    end
    
    subgraph "User Configuration (ModuleConfig)"
        StdinCfg["WithStdin(io.Reader)"]
        StdoutCfg["WithStdout(io.Writer)"]
        StderrCfg["WithStderr(io.Writer)"]
    end
    
    subgraph "Default Sources"
        DefaultIn["nil (noopStdinFile)"]
        DefaultOut["nil (noopStdoutFile)"]
        DefaultErr["nil (noopStdoutFile)"]
    end
    
    StdinCfg --> FD0
    StdoutCfg --> FD1
    StderrCfg --> FD2
    
    DefaultIn -.fallback.-> FD0
    DefaultOut -.fallback.-> FD1
    DefaultErr -.fallback.-> FD2
```

**Diagram: Standard I/O File Descriptor Assignment**

Sources: [internal/sys/fs.go:14-30](), [internal/sys/sys.go:126-194]()

## Stdio Initialization Flow

Standard I/O files are initialized during `FSContext` setup via `InitFSContext` [internal/sys/sys.go:191](). This happens before any pre-opened directories or user files are added to the `FileTable`.

```mermaid
graph TB
    Start["InitFSContext called"]
    
    Start --> CreateStdin["stdinFileEntry(io.Reader)"]
    CreateStdin --> InsertStdin["openedFiles.Insert(stdinFile)"]
    
    InsertStdin --> CreateStdout["stdioWriterFileEntry('stdout', io.Writer)"]
    CreateStdout --> InsertStdout["openedFiles.Insert(stdoutFile)"]
    
    InsertStdout --> CreateStderr["stdioWriterFileEntry('stderr', io.Writer)"]
    CreateStderr --> InsertStderr["openedFiles.Insert(stderrFile)"]
    
    InsertStderr --> AddPreopens["Add pre-opened directories (fd=3+)"]
    InsertStderr --> AddSockets["Add TCP listeners (if any)"]
    AddSockets --> Done["Stdio FDs 0-2 ready"]
```

**Diagram: Stdio File Initialization Sequence**

The initialization sequence ensures stdio files are always allocated first. The `Insert` operations on `FileTable` automatically assign FDs 0, 1, and 2 in order [internal/sys/fs_test.go:132-154]().

Sources: [internal/sys/sys.go:191](), [internal/sys/stdio.go:99-125](), [internal/sys/fs_test.go:132-154]()

## Stdio File Creation

### Stdin File Creation

The `stdinFileEntry` function adapts various input types into a stdin file [internal/sys/stdio.go:99-111]():

```mermaid
graph TB
    Input["stdin io.Reader"]
    
    Input --> CheckNil{"stdin == nil?"}
    CheckNil -->|Yes| NoopReader["noopStdinFile{}<br/>(always EOF)"]
    CheckNil -->|No| CheckOsFile{"*os.File?"}
    
    CheckOsFile -->|Yes| OsStdin["sysfs.NewStdioFile(true, osFile)"]
    CheckOsFile -->|No| ReaderStdin["StdinFile{Reader}"]
    
    NoopReader --> Wrap["Wrap in FileEntry"]
    OsStdin --> Wrap
    ReaderStdin --> Wrap
    
    Wrap --> Result["FileEntry{<br/>Name: 'stdin',<br/>File: adapted file<br/>}"]
```

**Diagram: Stdin File Adaptation**

The `stdinFileEntry` function handles three cases:
1. **nil input**: Creates a `noopStdinFile` that always returns EOF on read [internal/sys/stdio.go:101]().
2. **`*os.File`**: Uses `sysfs.NewStdioFile` for OS-level file operations including nonblocking support [internal/sys/stdio.go:103]().
3. **Generic `io.Reader`**: Wraps in `StdinFile` for basic read operations [internal/sys/stdio.go:109]().

Sources: [internal/sys/stdio.go:99-111](), [internal/sysfs/file.go:13-37]()

### Stdout/Stderr File Creation

The `stdioWriterFileEntry` function creates output file entries [internal/sys/stdio.go:113-125]():

```mermaid
graph TB
    Input["writer io.Writer<br/>name string"]
    
    Input --> CheckNil{"writer == nil?"}
    CheckNil -->|Yes| NoopWriter["noopStdoutFile{}<br/>(discards writes)"]
    CheckNil -->|No| CheckOsFile{"*os.File?"}
    
    CheckOsFile -->|Yes| OsStdout["sysfs.NewStdioFile(false, osFile)"]
    CheckOsFile -->|No| WriterStdout["writerFile{w: Writer}"]
    
    NoopWriter --> Wrap["Wrap in FileEntry"]
    OsStdout --> Wrap
    WriterStdout --> Wrap
    
    Wrap --> Result["FileEntry{<br/>Name: name,<br/>File: adapted file<br/>}"]
```

**Diagram: Stdout/Stderr File Adaptation**

Similar to stdin, the `stdioWriterFileEntry` function handles three cases:
1. **nil writer**: Creates a `noopStdoutFile` that successfully discards all writes [internal/sys/stdio.go:115]().
2. **`*os.File`**: Uses `sysfs.NewStdioFile` with full OS file capabilities [internal/sys/stdio.go:117]().
3. **Generic `io.Writer`**: Wraps in `writerFile` for basic write operations [internal/sys/stdio.go:123]().

Sources: [internal/sys/stdio.go:113-125](), [internal/sysfs/file.go:13-37]()

## Stdio File Implementation Hierarchy

The stdio file implementations form a hierarchy based on the underlying I/O type:

```mermaid
graph TB
    subgraph "User-Provided I/O"
        UserOsFile["*os.File"]
        UserReader["io.Reader"]
        UserWriter["io.Writer"]
        UserNil["nil"]
    end
    
    subgraph "Adaptation Layer (internal/sys/stdio.go)"
        StdinEntry["stdinFileEntry()"]
        WriterEntry["stdioWriterFileEntry()"]
    end
    
    subgraph "File Implementations"
        OsFileWrapper["stdioFile{<br/>File: osFile<br/>}"]
        ReaderFile["StdinFile{<br/>Reader: io.Reader<br/>}"]
        WriterFile["writerFile{<br/>w: io.Writer<br/>}"]
        NoopStdin["noopStdinFile{}<br/>(EOF reader)"]
        NoopStdout["noopStdoutFile{}<br/>(discard writer)"]
    end
    
    subgraph "Core File Types"
        OsFile["osFile<br/>(internal/sysfs/osfile.go)"]
        StdioFile["stdioFile<br/>(internal/sysfs/file.go)"]
    end
    
    UserOsFile --> StdinEntry
    UserOsFile --> WriterEntry
    UserReader --> StdinEntry
    UserWriter --> WriterEntry
    UserNil --> StdinEntry
    UserNil --> WriterEntry
    
    StdinEntry --> OsFileWrapper
    StdinEntry --> ReaderFile
    StdinEntry --> NoopStdin
    WriterEntry --> OsFileWrapper
    WriterEntry --> WriterFile
    WriterEntry --> NoopStdout
    
    OsFileWrapper --> StdioFile
    StdioFile --> OsFile
```

**Diagram: Stdio File Implementation Types**

The hierarchy provides:
- **`stdioFile`**: Wraps any file with constant stat data (fake times, proper file mode) [internal/sysfs/file.go:64-67]().
- **`osFile`**: Provides full OS file operations including nonblocking I/O and polling [internal/sysfs/osfile.go:28-46]().
- **`StdinFile`**: Minimal stdin wrapper for generic readers [internal/sys/stdio.go:15-18]().
- **`writerFile`**: Minimal stdout/stderr wrapper for generic writers [internal/sys/stdio.go:39-43]().
- **`noopStdinFile`/`noopStdoutFile`**: Fallback implementations when no I/O is configured [internal/sys/stdio.go:54-75]().

Sources: [internal/sysfs/file.go:13-37](), [internal/sys/stdio.go:11-125](), [internal/sysfs/osfile.go:28-46]()

## The stdioFile Wrapper

The `stdioFile` type wraps any file implementation with constant metadata [internal/sysfs/file.go:64-67]():

| Field | Purpose | Value |
|-------|---------|-------|
| `File` | Underlying file implementation | Delegated for all operations |
| `st` | Constant stat data | `Mode`, `Nlink=1` [internal/sysfs/file.go:36]() |

The wrapper serves two purposes:
1. **Consistent metadata**: Returns constant `Stat_t` regardless of underlying file, required by wasi-testsuite [internal/sysfs/file.go:14-16]().
2. **Mode preservation**: Maintains the actual file mode from the underlying file [internal/sysfs/file.go:21]().

Key methods in `stdioFile`:
- **`Stat()`**: Returns the constant `st` field [internal/sysfs/file.go:108-110]().
- **`SetAppend()`**: No-op for stdio files [internal/sysfs/file.go:97-100]().
- **`Close()`**: No-op for stdio files [internal/sysfs/file.go:113-115]().

Sources: [internal/sysfs/file.go:13-115]()

## Special Stdio Behaviors

### Nonblocking Mode Support

wazero supports nonblocking I/O on stdio file descriptors when backed by OS files.

```mermaid
graph TB
    SetNonblock["stdioFile.SetNonblock(true)"]
    
    SetNonblock --> Delegate["Delegates to underlying File"]
    Delegate --> IsPollable{"Is PollableFile?"}
    
    IsPollable -->|Yes| OsSetNonblock["osFile.SetNonblock(true)"]
    IsPollable -->|No| NoOp["Return ENOSYS"]
    
    OsSetNonblock --> Platform{"Platform"}
    Platform -->|Unix| FcntlNonblock["setNonblock(fd, true)"]
    Platform -->|Windows| WinSetNonblock["Platform-specific logic"]
    
    FcntlNonblock --> UpdateFlag["Update internal flag field"]
    UpdateFlag --> ReadWrite["Subsequent Read/Write uses<br/>nonblocking syscalls"]
```

**Diagram: Stdio Nonblocking Mode Setup**

The `stdioFile` implementation of `SetNonblock` delegates to the underlying file if it implements `experimentalsys.PollableFile` [internal/sysfs/file.go:80-85](). For `osFile`, this triggers platform-specific nonblocking configuration [internal/sysfs/osfile.go:161-171]().

When nonblocking mode is enabled on an `osFile`:
- Subsequent `Read` operations use `readFd` [internal/sysfs/osfile.go:195]().
- Returns `EAGAIN` when the operation would block [internal/sysfs/file_test.go:65]().

Sources: [internal/sysfs/file.go:80-85](), [internal/sysfs/osfile.go:161-171](), [internal/sysfs/file_test.go:28-87]()

### Stdio File Stat Behavior

WASI expects stdio files to return specific file type information. The `stdioFile` wrapper ensures consistent stat data. When created via `NewStdioFile`, the wrapper:
1. Calls `Stat()` on the underlying file to get its actual mode [internal/sysfs/file.go:18]().
2. Creates a `sys.Stat_t` with that mode but `Nlink: 1` [internal/sysfs/file.go:36]().
3. Uses this constant stat for all future `Stat()` calls [internal/sysfs/file.go:108-110]().

The constant metadata is needed because WASI test suites expect specific stat behavior for stdio files, and real file timestamps or link counts can cause failures [internal/sysfs/file.go:14-16]().

Sources: [internal/sysfs/file.go:13-37](), [internal/sysfs/file.go:108-110]()

## Integration with WASI Functions

WASI filesystem functions interact with stdio files through the file descriptor table.

### fd_read and fd_write

The WASI functions `fd_read` and `fd_write` in `imports/wasi_snapshot_preview1/fs.go` look up files by descriptor and call their `Read`/`Write` methods.

- **`fd_read`**: Calls `f.File.Read(buf)` [imports/wasi_snapshot_preview1/fs.go:722]().
- **`fd_write`**: Calls `f.File.Write(buf)` [imports/wasi_snapshot_preview1/fs.go:789]().

For stdio:
- If generic, `StdinFile.Read` [internal/sys/stdio.go:21-24]() or `writerFile.Write` [internal/sys/stdio.go:46-49]() is used.
- If OS-backed, `osFile.Read` [internal/sysfs/osfile.go:190-204]() is used, which handles nonblocking logic.

Sources: [imports/wasi_snapshot_preview1/fs.go:693-799](), [internal/sys/stdio.go:11-49](), [internal/sysfs/osfile.go:190-204]()

## Testing and Validation

The stdio implementation is validated through several test patterns:

### Nonblocking I/O Tests
Tests in `internal/sysfs/file_test.go` verify that `SetNonblock` works correctly for stdio files when backed by `os.Pipe` [internal/sysfs/file_test.go:28-46]().

### Stat and Metadata Tests
Tests in `internal/sys/fs_test.go` verify that `InitFSContext` correctly initializes the `FileTable` with FDs 0, 1, and 2 [internal/sys/fs_test.go:132-154]().

### Benchmark Coverage
`Benchmark_fdRead` tests the performance of reading from stdin using a custom `io.Reader` implementation [imports/wasi_snapshot_preview1/wasi_bench_test.go:68-122]().

Sources: [internal/sysfs/file_test.go:28-46](), [internal/sys/fs_test.go:132-154](), [imports/wasi_snapshot_preview1/wasi_bench_test.go:68-122]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/platform/mmap_linux.go](internal/platform/mmap_linux.go)
- [internal/platform/mmap_other.go](internal/platform/mmap_other.go)
- [internal/platform/mmap_unix.go](internal/platform/mmap_unix.go)
- [internal/platform/mmap_unsupported.go](internal/platform/mmap_unsupported.go)
- [internal/platform/mmap_windows.go](internal/platform/mmap_windows.go)
- [internal/platform/platform.go](internal/platform/platform.go)
- [internal/wasm/func_validation.go](internal/wasm/func_validation.go)
- [internal/wasm/func_validation_test.go](internal/wasm/func_validation_test.go)
- [internal/wasm/instruction.go](internal/wasm/instruction.go)

</details>



This section covers specialized subsystems in wazero that handle critical but architecturally distinct concerns: WebAssembly bytecode validation, cross-platform runtime support, and debugging infrastructure. These systems operate at different layers of the runtime but share the characteristic of being foundational to correct and portable WebAssembly execution.

For information about the core runtime and module lifecycle, see [Core Runtime](#3). For compilation and code generation, see [Wazevo Compiler](#4).

## Overview of Advanced Subsystems

wazero's advanced subsystems address three critical requirements:

1.  **Function Validation** ([Function Validation](#6.1)): Statically analyzes WebAssembly bytecode before execution to ensure type safety, control flow validity, and instruction correctness.
2.  **Platform Abstraction** ([Platform Abstraction](#6.2)): Provides portable interfaces for platform-specific operations like memory mapping and code segment protection.
3.  **Logging and Debugging** ([Logging and Debugging](#6.3)): Enables runtime introspection, function call tracing, and error diagnosis.

These subsystems interact with the core runtime but maintain clear boundaries. Validation occurs during module compilation, platform abstractions are invoked during code generation and memory allocation, and debugging tools hook into the execution lifecycle.

## Validation Architecture

WebAssembly validation is performed by `Module.validateFunction` in [internal/wasm/func_validation.go:32-34](), which walks through bytecode instructions and maintains type stacks to ensure correctness. The validator operates on the `Module` structure after parsing but before compilation.

```mermaid
graph TB
    subgraph "Validation Entry Point"
        ValidateFunction["Module.validateFunction()"]
        ValidateWithMax["Module.validateFunctionWithMaxStackValues()"]
    end
    
    subgraph "Validation State"
        Stacks["stacks struct [internal/wasm/func_validation.go:63]"]
        ValueTypeStack["valueTypeStack (vs)<br/>push/pop/popAndVerifyType"]
        ControlBlockStack["controlBlockStack (cs)<br/>Block/Loop/If tracking"]
    end
    
    subgraph "Instruction Processing"
        InstructionLoop["Instruction Loop<br/>pc iteration [internal/wasm/func_validation.go:90]"]
        MemoryOps["Memory Operations<br/>readMemArg [internal/wasm/func_validation.go:38]"]
        ControlFlow["Control Flow<br/>OpcodeBlock/OpcodeLoop/OpcodeIf"]
        Calls["Call Operations<br/>OpcodeCall/OpcodeCallIndirect"]
    end
    
    subgraph "Feature Gating"
        CoreFeatures["api.CoreFeatures"]
        FeatureCheck["RequireEnabled()<br/>SignExtension<br/>ReferenceTypes<br/>BulkMemory"]
    end
    
    ValidateFunction --> ValidateWithMax
    ValidateWithMax --> Stacks
    Stacks --> ValueTypeStack
    Stacks --> ControlBlockStack
    
    ValidateWithMax --> InstructionLoop
    InstructionLoop --> MemoryOps
    InstructionLoop --> ControlFlow
    InstructionLoop --> Calls
    
    InstructionLoop --> FeatureCheck
    FeatureCheck --> CoreFeatures
```
**Validation Flow: From Module to Type-Safe Bytecode**

Sources: [internal/wasm/func_validation.go:32-36](), [internal/wasm/func_validation.go:65-90]()

### Stack-Based Type Checking

The validator maintains two stacks during instruction traversal:

| Stack | Purpose | Key Operations |
|-------|---------|----------------|
| `valueTypeStack` | Tracks operand types on the virtual stack | `push()`, `pop()`, `popAndVerifyType()` |
| `controlBlockStack` | Tracks nested control structures (block/loop/if) | Push on block entry, pop on `OpcodeEnd` |

Each instruction is validated by checking that it can pop the required operand types and pushes the correct result types. For example, `OpcodeI32Load` checks for an `i32` address on the stack and pushes an `i32` result [internal/wasm/func_validation.go:121-128]().

Sources: [internal/wasm/func_validation.go:83-86]()

### Memory Instruction Validation

Memory instructions require special handling for alignment and memory existence. The `readMemArg` function at [internal/wasm/func_validation.go:38-59]() decodes LEB128-encoded alignment and offset. Validation ensures that the alignment does not exceed the operand size (e.g., 32-bit for `OpcodeI32Load`) [internal/wasm/func_validation.go:122-124]().

Sources: [internal/wasm/func_validation.go:38-59](), [internal/wasm/func_validation.go:110-113]()

### Feature Gating

The validator checks feature availability before allowing proposal-specific instructions. For example, sign-extension operations like `OpcodeI32Extend8S` require `api.CoreFeatureSignExtensionOps` to be enabled [internal/wasm/func_validation_test.go:52-114](). Non-trapping float-to-int conversions are similarly gated by `api.CoreFeatureNonTrappingFloatToIntConversion` [internal/wasm/func_validation_test.go:116-189]().

Sources: [internal/wasm/func_validation_test.go:52-114](), [internal/wasm/func_validation_test.go:116-189]()

### Stack Depth Limits

To prevent resource exhaustion, wazero enforces a maximum stack depth during validation. The constant `maximumValuesOnStack = 1 << 27` at [internal/wasm/func_validation.go:18]() defines this limit. The validator tracks the current stack height and returns an error if it would exceed this threshold [internal/wasm/func_validation_test.go:43-50]().

Sources: [internal/wasm/func_validation.go:18](), [internal/wasm/func_validation_test.go:14-50]()

## Platform Abstraction System

wazero's platform abstraction layer provides portable interfaces for operations that differ across operating systems and CPU architectures.

```mermaid
graph TB
    subgraph "Platform API"
        MmapCodeSegment["platform.MmapCodeSegment [internal/platform/platform.go:44]"]
        MunmapCodeSegment["platform.MunmapCodeSegment [internal/platform/platform.go:52]"]
        MprotectCodeSegment["platform.MprotectCodeSegment [internal/platform/platform.go:67]"]
    end
    
    subgraph "Implementations"
        Unix["mmap_unix.go / mmap_other.go<br/>unix.Mmap / unix.Mprotect"]
        Linux["mmap_linux.go<br/>HugePages Support"]
        Windows["mmap_windows.go<br/>VirtualAlloc / VirtualProtect"]
        Unsupported["mmap_unsupported.go<br/>Panic for non-OS"]
    end
    
    MmapCodeSegment --> Unix
    MmapCodeSegment --> Linux
    MmapCodeSegment --> Windows
    MmapCodeSegment --> Unsupported
```
**Platform Abstraction Layer: Unified API with Platform-Specific Implementations**

Sources: [internal/platform/platform.go:41-57](), [internal/platform/mmap_unix.go:1-15](), [internal/platform/mmap_windows.go:1-31]()

### Compiler Platform Support

The `CompilerSupported()` function at [internal/platform/platform.go:12-14]() determines whether the Wazevo compiler can run. Support is verified by `compilerPlatformSupports` which checks `runtime.GOOS` and `runtime.GOARCH` [internal/platform/platform.go:24-39]().

| OS | Architecture | Additional Requirements |
|-----|-------------|-------------------------|
| linux, darwin, freebsd, netbsd, windows | arm64 | Atomic instructions (if threads enabled) [internal/platform/platform.go:28-29]() |
| linux, darwin, windows, etc. | amd64 | SSE4.1 CPU feature [internal/platform/platform.go:35]() |

Sources: [internal/platform/platform.go:12-39]()

### Memory Mapping for Executable Code

The compiler requires memory regions that are both writable (during code generation) and executable (during execution). 

- **Unix**: Uses `unix.Mmap` with `PROT_READ|PROT_WRITE` [internal/platform/mmap_other.go:9-19](), then `unix.Mprotect` to set `PROT_READ|PROT_EXEC` [internal/platform/mmap_unix.go:12-14]().
- **Linux Optimization**: Attempts to use Huge Pages by reading `/sys/kernel/mm/hugepages/` and using `MAP_HUGETLB` [internal/platform/mmap_linux.go:24-72]().
- **Windows**: Uses `windows.VirtualAlloc` with `PAGE_READWRITE` [internal/platform/mmap_windows.go:15-24](), then `windows.VirtualProtect` for `PAGE_EXECUTE_READ` [internal/platform/mmap_windows.go:28-31]().

Sources: [internal/platform/mmap_other.go:9-19](), [internal/platform/mmap_linux.go:57-72](), [internal/platform/mmap_windows.go:15-31]()

### Unsupported Platforms

For platforms that lack `mmap` support, stub implementations in `mmap_unsupported.go` panic with a message suggesting the use of the interpreter [internal/platform/mmap_unsupported.go:10-22]().

Sources: [internal/platform/mmap_unsupported.go:1-23]()

## Integration with Core Runtime

These advanced subsystems integrate with the core runtime at specific lifecycle points:

| Subsystem | Integration Point | Runtime Component |
|-----------|------------------|-------------------|
| **Validation** | Module compilation | `validateFunction` called during module validation phase. |
| **Platform** | Code segment allocation | `MmapCodeSegment` called by compiler to prepare executable memory. |
| **Platform** | Memory protection | `MprotectCodeSegment` called after code is written to make it executable. |
| **Debugging** | Execution lifecycle | Function listeners and loggers hook into the `Engine` and `ModuleInstance`. |

Sources: [internal/wasm/func_validation.go:32-35](), [internal/platform/platform.go:59-71]()

---

# Page: Function Validation

# Function Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/integration_test/engine/threads_test.go](internal/integration_test/engine/threads_test.go)
- [internal/integration_test/filecache/filecache_test.go](internal/integration_test/filecache/filecache_test.go)
- [internal/integration_test/spectest/spectest.go](internal/integration_test/spectest/spectest.go)
- [internal/integration_test/spectest/threads/spec_test.go](internal/integration_test/spectest/threads/spec_test.go)
- [internal/integration_test/spectest/v1/spec_test.go](internal/integration_test/spectest/v1/spec_test.go)
- [internal/integration_test/spectest/v2/spec_test.go](internal/integration_test/spectest/v2/spec_test.go)
- [internal/wasm/binary/code.go](internal/wasm/binary/code.go)
- [internal/wasm/binary/decoder.go](internal/wasm/binary/decoder.go)
- [internal/wasm/binary/decoder_test.go](internal/wasm/binary/decoder_test.go)
- [internal/wasm/binary/import.go](internal/wasm/binary/import.go)
- [internal/wasm/binary/memory.go](internal/wasm/binary/memory.go)
- [internal/wasm/binary/memory_test.go](internal/wasm/binary/memory_test.go)
- [internal/wasm/binary/section.go](internal/wasm/binary/section.go)
- [internal/wasm/binary/section_test.go](internal/wasm/binary/section_test.go)
- [internal/wasm/func_validation.go](internal/wasm/func_validation.go)
- [internal/wasm/func_validation_test.go](internal/wasm/func_validation_test.go)
- [internal/wasm/instruction.go](internal/wasm/instruction.go)

</details>



## Purpose and Scope

Function validation ensures that WebAssembly function bytecode is type-safe, well-formed, and compliant with the WebAssembly specification. This validation occurs during module compilation, before any execution, and verifies that:

- All instructions have the correct operand types on the stack.
- Control flow structures (blocks, loops, if/else) are properly nested and type-consistent.
- Function calls reference valid function indices with matching signatures.
- Memory and table operations are valid when these resources exist.
- Stack depth does not exceed implementation limits.
- Optional WebAssembly features are enabled when required.

For information about the broader module compilation process, see [Module Lifecycle](#3.3). For execution engines that run validated code, see [Execution Engines](#3.2).

---

## Validation Architecture

The validation system is implemented as a single-pass interpreter that walks through function bytecode while maintaining abstract stacks to track value types and control flow.

### Validation Flow Diagram

```mermaid
graph TB
    Module["Module.validateFunction"]
    Entry["validateFunctionWithMaxStackValues"]
    Stacks["stacks struct"]
    ValueStack["valueTypeStack<br/>operand types"]
    ControlStack["controlBlockStack<br/>nested blocks"]
    BytecodeLoop["Instruction Loop<br/>(pc = 0 to len(body))"]
    OpcodeDispatch["Opcode Dispatch<br/>switch on body[pc]"]
    
    Module --> Entry
    Entry --> Stacks
    Stacks --> ValueStack
    Stacks --> ControlStack
    Entry --> BytecodeLoop
    BytecodeLoop --> OpcodeDispatch
    
    OpcodeDispatch --> MemOps["Memory Operations<br/>OpcodeI32Load, etc"]
    OpcodeDispatch --> NumOps["Numeric Operations<br/>OpcodeI32Add, etc"]
    OpcodeDispatch --> CtrlOps["Control Operations<br/>OpcodeBlock, OpcodeLoop, etc"]
    OpcodeDispatch --> CallOps["Call Operations<br/>OpcodeCall, OpcodeCallIndirect"]
    OpcodeDispatch --> MiscOps["Misc Operations<br/>OpcodeMiscPrefix, etc"]
    
    MemOps --> ValidateTypes["Type Checking<br/>popAndVerifyType / push"]
    NumOps --> ValidateTypes
    CtrlOps --> ValidateTypes
    CallOps --> ValidateTypes
    MiscOps --> ValidateTypes
    
    ValidateTypes --> ValueStack
    CtrlOps --> ControlStack
    
    ValidateTypes --> Success["Success"]
    ValidateTypes --> Error["Error"]
```

**Sources:** [internal/wasm/func_validation.go:32-36](), [internal/wasm/func_validation.go:65-77](), [internal/wasm/func_validation.go:90-104]()

---

## Stack-Based Validation Model

Validation maintains two abstract stacks that mirror the runtime state without executing instructions. These are managed by the `stacks` struct which is reset for every function to reduce allocations [internal/wasm/func_validation.go:83-83]().

### Value Type Stack

The `valueTypeStack` (aliased as `vs`) tracks the types of values that would be on the operand stack at each point in the bytecode [internal/wasm/func_validation.go:84-84](). It supports:

- **Push**: Add a result type when an instruction produces a value.
- **Pop**: Remove and verify an operand type when an instruction consumes a value using `popAndVerifyType` [internal/wasm/func_validation.go:125-125]().
- **Unreachable**: Mark the stack as being in unreachable code (after unconditional branches).

### Control Block Stack

The `controlBlockStack` (aliased as `cs`) tracks nested control structures (blocks, loops, if/else) to validate branch targets and result types [internal/wasm/func_validation.go:86-86]().

```mermaid
graph LR
    subgraph "Validation Stacks (internal/wasm/func_validation.go)"
        VS["valueTypeStack (vs)"]
        CS["controlBlockStack (cs)"]
    end
    
    VS --- VT["ValueType (I32, I64, F32, F64)"]
    CS --- CB["controlBlock"]
    
    CB --- StartAt["startAt: pc offset"]
    CB --- BT["blockType: params/results"]
    CB --- Op["op: OpcodeBlock/Loop/If"]
```

**Sources:** [internal/wasm/func_validation.go:83-87]()

---

## Instruction Categories and Validation

### Memory Operations

Memory instructions require validation of alignment and operand types. All memory operations require a memory instance to exist in the module [internal/wasm/func_validation.go:111-113]().

| Instruction Pattern | Validation Requirements |
|---------------------|-------------------------|
| `OpcodeI32Load` | Pop `ValueTypeI32` address, push `ValueTypeI32` result, verify alignment [internal/wasm/func_validation.go:121-128]() |
| `OpcodeI32Store` | Pop `ValueTypeI32` value, pop `ValueTypeI32` address, verify alignment [internal/wasm/func_validation.go:137-146]() |
| `OpcodeMemorySize` | Push `ValueTypeI32` (page count) [internal/wasm/func_validation.go:307-310]() |
| `OpcodeMemoryGrow` | Pop `ValueTypeI32` (delta), push `ValueTypeI32` [internal/wasm/func_validation.go:311-316]() |

**Sources:** [internal/wasm/func_validation.go:110-192](), [internal/wasm/func_validation.go:307-316]()

### Numeric Operations

Numeric instructions follow strict type rules. For example, `OpcodeI32Add` pops two `ValueTypeI32` and pushes one `ValueTypeI32` [internal/wasm/func_validation.go:682-690]().

```mermaid
graph TB
    subgraph "Numeric Op Validation (internal/wasm/func_validation.go)"
        I32Add["OpcodeI32Add"] --> Pop1["popAndVerifyType(ValueTypeI32)"]
        Pop1 --> Pop2["popAndVerifyType(ValueTypeI32)"]
        Pop2 --> Push["push(ValueTypeI32)"]
        
        F64Mul["OpcodeF64Mul"] --> FPop1["popAndVerifyType(ValueTypeF64)"]
        FPop1 --> FPop2["popAndVerifyType(ValueTypeF64)"]
        FPop2 --> FPush["push(ValueTypeF64)"]
    end
```

**Sources:** [internal/wasm/func_validation.go:682-690](), [internal/wasm/func_validation.go:785-793]()

### Control Flow Validation

Control flow instructions create nested contexts.

- **Blocks and Loops**: `OpcodeBlock` and `OpcodeLoop` read a block type and validate that the stack matches the expected input parameters [internal/wasm/func_validation.go:1437-1452]().
- **Branching**: `OpcodeBr` and `OpcodeBrIf` validate that the target label index is within the current control stack depth [internal/wasm/func_validation.go:396-410]().
- **Unreachable**: After an unconditional branch (`OpcodeBr`), the code enters a polymorphic state where stack requirements are satisfied by "unknown" types [internal/wasm/func_validation.go:416-417]().

**Sources:** [internal/wasm/func_validation.go:396-417](), [internal/wasm/func_validation.go:1437-1452]()

---

## Feature Gating

Validation checks if instructions are allowed based on `api.CoreFeatures`. If a feature is disabled, validation fails with a specific error [internal/wasm/func_validation_test.go:58-60]().

| Feature | Example Instructions |
|---------|-------------------|
| `api.CoreFeatureSignExtensionOps` | `OpcodeI32Extend8S`, `OpcodeI64Extend32S` [internal/wasm/func_validation_test.go:52-77]() |
| `api.CoreFeatureNonTrappingFloatToIntConversion` | `OpcodeMiscI32TruncSatF32S` [internal/wasm/func_validation_test.go:116-153]() |
| `experimental.CoreFeaturesThreads` | Atomic instructions like `i32.atomic.rmw.add` [internal/integration_test/engine/threads_test.go:50-54]() |
| `api.CoreFeatureBulkMemoryOperations` | `OpcodeMiscMemoryCopy`, `OpcodeMiscTableInit` |

**Sources:** [internal/wasm/func_validation_test.go:52-189](), [internal/integration_test/engine/threads_test.go:50-54]()

---

## Stack Overflow Prevention

Wazero enforces a specific limitation on the number of values allowed on the stack to prevent resource exhaustion.

- **Limit**: `maximumValuesOnStack` is set to `1 << 27` [internal/wasm/func_validation.go:18-18]().
- **Enforcement**: If the stack height exceeds `maxStackValues` during validation, an error is returned [internal/wasm/func_validation_test.go:43-48]().

**Sources:** [internal/wasm/func_validation.go:18-18](), [internal/wasm/func_validation_test.go:14-50]()

---

## Integration with Binary Decoding

Validation is the final step of module preparation. During `DecodeModule`, the binary decoder ensures sections are in order [internal/wasm/binary/decoder.go:177-207](). Once the module is decoded, the `CodeSection` (containing function bodies) and `FunctionSection` (mapping functions to types) are used by `validateFunction` [internal/wasm/func_validation.go:78-82]().

```mermaid
graph LR
    Bin["Binary Data"] --> Dec["binary.DecodeModule"]
    Dec --> Order["checkSectionOrder"]
    Order --> Sections["Type, Function, Code Sections"]
    Sections --> Val["Module.validateFunction"]
    
    subgraph "Data Entities (internal/wasm/binary/decoder.go)"
        Dec
        Order
    end
```

**Sources:** [internal/wasm/binary/decoder.go:19-25](), [internal/wasm/binary/decoder.go:177-207](), [internal/wasm/func_validation.go:78-82]()

---

## Common Validation Errors

| Error Message Pattern | Source/Cause |
|-----------------------|--------------|
| `"invalid memory alignment"` | Alignment immediate > natural alignment [internal/wasm/func_validation.go:122-124]() |
| `"memory must exist for %s"` | Memory instruction used in module without memory [internal/wasm/func_validation.go:111-113]() |
| `"type mismatch: expected %s but was %s"` | Stack value type does not match instruction requirement [internal/wasm/func_validation.go:125-127]() |
| `"unknown type index %d"` | Reference to a type not yet defined in TypeSection [internal/wasm/binary/section.go:69-81]() |
| `"shared memory requested but threads feature not enabled"` | `IsShared` memory used without Threads feature [internal/wasm/binary/memory.go:228-231]() |

**Sources:** [internal/wasm/func_validation.go:111-127](), [internal/wasm/binary/section.go:69-81](), [internal/wasm/binary/memory.go:228-231]()

---

# Page: Platform Abstraction

# Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/engine/wazevo/engine_cache.go](internal/engine/wazevo/engine_cache.go)
- [internal/engine/wazevo/engine_cache_test.go](internal/engine/wazevo/engine_cache_test.go)
- [internal/integration_test/engine/exceptions_test.go](internal/integration_test/engine/exceptions_test.go)
- [internal/integration_test/fuzz/go.mod](internal/integration_test/fuzz/go.mod)
- [internal/integration_test/fuzz/go.sum](internal/integration_test/fuzz/go.sum)
- [internal/platform/cpuid.go](internal/platform/cpuid.go)
- [internal/platform/cpuid_amd64.go](internal/platform/cpuid_amd64.go)
- [internal/platform/cpuid_arm64.go](internal/platform/cpuid_arm64.go)
- [internal/platform/cpuid_unsupported.go](internal/platform/cpuid_unsupported.go)
- [internal/platform/mmap_linux.go](internal/platform/mmap_linux.go)
- [internal/platform/mmap_other.go](internal/platform/mmap_other.go)
- [internal/platform/mmap_unix.go](internal/platform/mmap_unix.go)
- [internal/platform/mmap_unsupported.go](internal/platform/mmap_unsupported.go)
- [internal/platform/mmap_windows.go](internal/platform/mmap_windows.go)
- [internal/platform/platform.go](internal/platform/platform.go)
- [internal/version/testdata/go.mod](internal/version/testdata/go.mod)
- [internal/version/testdata/go.sum](internal/version/testdata/go.sum)

</details>



## Purpose and Scope

This document covers wazero's platform abstraction layer, which provides cross-platform support for creating executable memory regions needed by the Wazevo compiler engine. The abstraction handles operating system differences in memory mapping, memory protection, and CPU feature detection to enable native code execution across Linux, macOS, Windows, BSD variants, and other Unix-like systems.

For information about the Wazevo compiler architecture, see [Wazevo Compiler](#4). For details on how compiled code executes, see [Execution Context and Native Interop](#4.8).

## Overview

The platform abstraction layer in `internal/platform/` solves the problem of allocating and managing executable memory across different operating systems. When the Wazevo compiler generates machine code, it needs to:

1. Allocate memory that can be made executable.
2. Write compiled machine code into that memory.
3. Change memory permissions to read+execute (but not write) for security.
4. Eventually deallocate the memory when modules are closed.

Different operating systems provide different APIs for these operations, requiring platform-specific implementations.

**Sources:** [internal/platform/platform.go:1-53]()

## System Architecture

```mermaid
graph TB
    subgraph "Public_API"
        MmapCodeSegment["MmapCodeSegment(size)"]
        MunmapCodeSegment["MunmapCodeSegment(code)"]
        MprotectCodeSegment["MprotectCodeSegment(code)"]
        CompilerSupported["CompilerSupported()"]
    end
    
    subgraph "Platform_Implementations"
        Linux["mmap_linux.go<br/>Linux + huge pages"]
        Unix["mmap_unix.go<br/>mmap_unix.go"]
        Windows["mmap_windows.go<br/>VirtualAlloc/VirtualFree"]
        Unsupported["mmap_unsupported.go<br/>Panic for unsupported"]
    end
    
    subgraph "Engine_Usage"
        Engine["engine_cache.go"]
        GetCM["engine.getCompiledModule"]
        AddCM["engine.addCompiledModule"]
        MMAPCall["platform.MmapCodeSegment(size)"]
        MprotectCall["platform.MprotectCodeSegment(seg)"]
        MunmapCall["platform.MunmapCodeSegment(code)"]
    end
    
    MmapCodeSegment --> Linux
    MmapCodeSegment --> Unix
    MmapCodeSegment --> Windows
    MmapCodeSegment --> Unsupported
    
    MprotectCodeSegment --> Unix
    MprotectCodeSegment --> Windows
    MprotectCodeSegment --> Unsupported
    
    MunmapCodeSegment --> Linux
    MunmapCodeSegment --> Unix
    MunmapCodeSegment --> Windows
    
    GetCM --> MMAPCall
    AddCM --> MprotectCall
    MunmapCall --> Engine
```

**Sources:** [internal/platform/platform.go:41-71](), [internal/platform/mmap_unix.go:7-15](), [internal/platform/mmap_windows.go:9-31](), [internal/engine/wazevo/engine_cache.go:44-85]()

## Memory Mapping Interface

The core interface consists of three primary functions implemented per-platform:

| Function | Purpose | Platform Support |
|----------|---------|-----------------|
| `MmapCodeSegment(size int) ([]byte, error)` | Allocates executable memory region | [internal/platform/platform.go:44-49]() |
| `MunmapCodeSegment(code []byte) error` | Deallocates memory region | [internal/platform/platform.go:52-57]() |
| `MprotectCodeSegment(b []byte) error` | Changes memory to read+execute | [internal/platform/mmap_unix.go:12-14]() |

### Memory Mapping Flow

```mermaid
sequenceDiagram
    participant Engine as "engine.getCompiledModule()"
    participant Platform as "platform package"
    participant OS as "Operating System"
    participant Memory as "Memory Region"
    
    Engine->>Platform: MmapCodeSegment(size)
    Platform->>OS: mmap/VirtualAlloc (RW)
    OS-->>Memory: Allocate RW memory
    Memory-->>Platform: []byte
    Platform-->>Engine: []byte executable
    
    Note over Engine,Memory: Engine writes machine code to slice
    
    Engine->>Platform: MprotectCodeSegment(executable)
    Platform->>OS: mprotect/VirtualProtect (RX)
    OS->>Memory: Change permissions to RX
    Memory-->>Platform: success
    Platform-->>Engine: nil error
    
    Note over Engine,Memory: Executable code now ready for native jump
```

**Sources:** [internal/platform/platform.go:44-71](), [internal/platform/mmap_windows.go:15-31](), [internal/engine/wazevo/engine_cache.go:75-83]()

## Platform-Specific Implementations

### Windows Implementation

Windows uses `VirtualAlloc`, `VirtualProtect`, and `VirtualFree` from `kernel32.dll` via the `golang.org/x/sys/windows` package.

*   **Allocation**: `windows.VirtualAlloc` with `windows.MEM_COMMIT` and `windows.PAGE_READWRITE`. [internal/platform/mmap_windows.go:17-24]()
*   **Protection**: `windows.VirtualProtect` changes the region to `windows.PAGE_EXECUTE_READ`. [internal/platform/mmap_windows.go:28-31]()
*   **Deallocation**: `windows.VirtualFree` using `windows.MEM_RELEASE`. Note that the size must be 0 when releasing. [internal/platform/mmap_windows.go:9-13]()

### Unix-like Systems

Standard Unix systems use the `mmap` family of system calls via `golang.org/x/sys/unix`.

*   **Allocation**: Handled via platform-specific `mmapCodeSegment` (e.g., Linux may use huge pages).
*   **Protection**: `unix.Mprotect` is called with `unix.PROT_READ|unix.PROT_EXEC`. [internal/platform/mmap_unix.go:12-14]()
*   **Deallocation**: `unix.Munmap`. [internal/platform/mmap_unix.go:7-9]()

### Unsupported Platforms

On platforms where `mmap` is unavailable (e.g., non-Unix/non-Windows), the functions panic with a message suggesting the use of the interpreter engine. [internal/platform/mmap_unsupported.go:10-22]()

## CPU Feature Detection

Wazero performs runtime detection of CPU capabilities to determine if the compiler is supported and to optimize generated code.

```mermaid
graph LR
    subgraph "CPU_Detection_Logic"
        Load["loadCpuFeatureFlags()"]
        AMD64["cpuid_amd64.go"]
        ARM64["cpuid_arm64.go"]
    end
    
    subgraph "AMD64_Features"
        SSE41["CpuFeatureAmd64SSE4_1"]
        BMI1["CpuFeatureAmd64BMI1"]
        ABM["CpuFeatureAmd64ABM"]
    end
    
    subgraph "ARM64_Features"
        Atomic["CpuFeatureArm64Atomic"]
    end

    Load --> AMD64
    Load --> ARM64
    AMD64 --> SSE41
    AMD64 --> BMI1
    AMD64 --> ABM
    ARM64 --> Atomic
```

**Sources:** [internal/platform/cpuid_amd64.go:8-21](), [internal/platform/cpuid_arm64.go:8-13]()

### Feature Matrix

| Architecture | Feature | Requirement |
|--------------|---------|-------------|
| **AMD64** | `SSE4.1` | Mandatory for Compiler [internal/platform/platform.go:35]() |
| **AMD64** | `BMI1`, `BMI2`, `POPCNT` | Combined for `CpuFeatureAmd64ABM` [internal/platform/cpuid_amd64.go:18-20]() |
| **ARM64** | `ATOMICS` | Required if `Threads` enabled [internal/platform/platform.go:28-29]() |

## Compiler Support Verification

The `CompilerSupported` function performs a comprehensive check of OS, Architecture, and memory capabilities.

1.  **OS/Arch Check**: Checks `runtime.GOOS` and `runtime.GOARCH`. Supported OSs include Linux, Darwin, FreeBSD, NetBSD, Windows, Dragonfly, Solaris, and Illumos. [internal/platform/platform.go:25-38]()
2.  **CPU Check**: Validates required instructions (e.g., SSE4.1 on amd64). [internal/platform/platform.go:35]()
3.  **Memory Check**: Calls `executableMmapSupported()` which performs a test allocation, protection change, and deallocation to ensure the OS allows executable memory segments. [internal/platform/platform.go:59-71]()

**Sources:** [internal/platform/platform.go:12-39](), [internal/platform/platform.go:59-71]()

## Cache Integration

The platform abstraction extends to the file cache system. The cache key for compiled modules includes the raw CPU features to prevent loading a module compiled for a different instruction set.

*   **Key Generation**: `platform.CpuFeatures.Raw()` is incorporated into the SHA256 hash. [internal/engine/wazevo/engine_cache.go:35-40]()
*   **Validation**: During deserialization, the engine ensures the cached code segment is compatible with the current platform. [internal/engine/wazevo/engine_cache.go:115-147]()

**Sources:** [internal/engine/wazevo/engine_cache.go:29-42](), [internal/engine/wazevo/engine_cache.go:119-121]()

---

# Page: Logging and Debugging

# Logging and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/wazero/wazero.go](cmd/wazero/wazero.go)
- [cmd/wazero/wazero_test.go](cmd/wazero/wazero_test.go)
- [examples/allocation/zig/testdata/build.zig](examples/allocation/zig/testdata/build.zig)
- [experimental/compilationworkers.go](experimental/compilationworkers.go)
- [experimental/listener.go](experimental/listener.go)
- [experimental/listener_example_test.go](experimental/listener_example_test.go)
- [experimental/listener_test.go](experimental/listener_test.go)
- [experimental/logging/log_listener.go](experimental/logging/log_listener.go)
- [experimental/logging/log_listener_test.go](experimental/logging/log_listener_test.go)
- [imports/assemblyscript/assemblyscript_test.go](imports/assemblyscript/assemblyscript_test.go)
- [imports/wasi_snapshot_preview1/wasi_test.go](imports/wasi_snapshot_preview1/wasi_test.go)
- [internal/engine/wazevo/wazevoapi/debug_options.go](internal/engine/wazevo/wazevoapi/debug_options.go)
- [internal/expctxkeys/compilationworkers.go](internal/expctxkeys/compilationworkers.go)
- [internal/logging/logging.go](internal/logging/logging.go)
- [internal/logging/logging_test.go](internal/logging/logging_test.go)
- [internal/testing/dwarftestdata/data.go](internal/testing/dwarftestdata/data.go)
- [internal/testing/dwarftestdata/testdata/tinygo/main.go](internal/testing/dwarftestdata/testdata/tinygo/main.go)
- [internal/testing/dwarftestdata/testdata/tinygo/main.wasm](internal/testing/dwarftestdata/testdata/tinygo/main.wasm)
- [internal/testing/dwarftestdata/testdata/zig/build.zig](internal/testing/dwarftestdata/testdata/zig/build.zig)
- [internal/testing/dwarftestdata/testdata/zig/main.wasm](internal/testing/dwarftestdata/testdata/zig/main.wasm)
- [internal/testing/dwarftestdata/testdata/zig/main.zig](internal/testing/dwarftestdata/testdata/zig/main.zig)
- [internal/testing/proxy/proxy.go](internal/testing/proxy/proxy.go)
- [internal/wasm/function_definition.go](internal/wasm/function_definition.go)
- [internal/wasm/function_definition_test.go](internal/wasm/function_definition_test.go)
- [internal/wasmdebug/debug.go](internal/wasmdebug/debug.go)
- [internal/wasmdebug/debug_test.go](internal/wasmdebug/debug_test.go)
- [internal/wasmdebug/dwarf.go](internal/wasmdebug/dwarf.go)
- [internal/wasmdebug/dwarf_test.go](internal/wasmdebug/dwarf_test.go)

</details>



## Purpose and Scope

This document covers wazero's debugging and observability capabilities, including function call logging, stack trace generation, and source-level debugging. These features enable developers to monitor WebAssembly execution, diagnose errors, and understand the interaction between guest (WebAssembly) and host (Go) code.

For information about platform-specific memory mapping and code generation, see [6.2 Platform Abstraction](). For details on function validation and bytecode checking, see [6.1 Function Validation]().

---

## Function Listeners Overview

Function listeners provide the primary mechanism for observing WebAssembly execution. They allow interception of function calls before and after execution.

### Listener Interface

```mermaid
graph TB
    subgraph "Public API"
        FunctionListenerFactory["experimental.FunctionListenerFactory<br/>NewFunctionListener()"]
        FunctionListener["experimental.FunctionListener<br/>Before() / After() / Abort()"]
    end
    
    subgraph "Implementation Layer"
        LoggingFactory["loggingListenerFactory<br/>experimental/logging/log_listener.go"]
        LoggingListener["loggingListener<br/>Logs before/after calls"]
    end
    
    subgraph "Runtime Integration"
        WithFunctionListenerFactory["experimental.WithFunctionListenerFactory()"]
        FunctionDefinition["api.FunctionDefinition"]
        MultiFactory["multiFunctionListenerFactory"]
    end
    
    FunctionListenerFactory --> LoggingFactory
    LoggingFactory --> LoggingListener
    LoggingListener --> FunctionListener
    
    WithFunctionListenerFactory --> FunctionListenerFactory
    FunctionListenerFactory --> FunctionDefinition
    MultiFactory --> FunctionListenerFactory
    
    style FunctionListenerFactory fill:#f9f9f9
    style FunctionListener fill:#f9f9f9
```

**Function Listener Architecture**

The listener system operates at two levels:

1.  **Registration**: A `FunctionListenerFactory` is registered in the `context.Context` using `experimental.WithFunctionListenerFactory` [experimental/listener.go:29-31](). Multiple factories can be combined using `experimental.MultiFunctionListenerFactory` [experimental/listener.go:145-149]().
2.  **Lifecycle**: For every function in a module, the factory creates a `FunctionListener` [experimental/listener.go:38-42]().
    *   `Before`: Invoked before function entry with parameters and a `StackIterator` [experimental/listener.go:66]().
    *   `After`: Invoked after successful completion with results [experimental/listener.go:82]().
    *   `Abort`: Invoked if the function traps or panics [experimental/listener.go:96]().

Sources: [experimental/listener.go:27-168](), [experimental/listener_test.go:10-43]()

---

## Host Function Logging

The `experimental/logging` package provides ready-to-use logging implementations for debugging host function interactions.

### Logging Factory Types

| Factory | Purpose | Use Case |
|---------|---------|----------|
| `NewLoggingListenerFactory` | Logs all functions that have a name | Full execution trace [experimental/logging/log_listener.go:61-63]() |
| `NewHostLoggingListenerFactory` | Logs exported and host functions only | WASI/host call debugging [experimental/logging/log_listener.go:76-78]() |

### Implementation Flow

```mermaid
graph LR
    subgraph "Factory Creation"
        User["User Code"]
        Factory["NewHostLoggingListenerFactory(writer, scopes)"]
    end
    
    subgraph "Listener Creation"
        NewListener["loggingListenerFactory.NewFunctionListener(fnd)"]
        CheckScope["wasilogging.IsInLogScope()"]
        Config["wasilogging.Config(fnd)"]
        CreateListener["Create loggingListener"]
    end
    
    subgraph "Execution"
        Before["loggingListener.Before()"]
        LogParams["logParams()"]
        After["loggingListener.After()"]
        LogResults["logResults()"]
    end
    
    User --> Factory
    Factory --> NewListener
    NewListener --> CheckScope
    CheckScope -->|"In scope"| Config
    Config --> CreateListener
    
    CreateListener --> Before
    Before --> LogParams
    LogParams --> After
    After --> LogResults
    
    style Factory fill:#f9f9f9
    style Before fill:#f9f9f9
```

**Host Logging Data Flow**

The `loggingListenerFactory` [experimental/logging/log_listener.go:87-92]() maintains a `logStack` [experimental/logging/log_listener.go:158-160]() to track nested function calls and properly indent log output. Each `loggingListener` [experimental/logging/log_listener.go:185-192]() formats function parameters and results using `ParamLogger` and `ResultLogger` callbacks [internal/logging/logging.go:98-102]() configured for the specific function signature.

### Example Log Output

For WASI functions, the logging system produces structured output:

```
==> wasi_snapshot_preview1.random_get(buf=0,buf_len=8)
<== errno=ESUCCESS
```

Sources: [experimental/logging/log_listener.go:57-223](), [experimental/logging/log_listener_test.go:58-70](), [internal/logging/logging.go:115-151]()

---

## LogScopes and Filtering

LogScopes provide fine-grained control over which host functions are logged, reducing noise in large applications.

### Scope Definitions

```mermaid
graph TB
    subgraph "internal/logging/logging.go"
        All["LogScopeAll<br/>0xffffffffffffffff"]
        Clock["LogScopeClock<br/>1 << 0"]
        Proc["LogScopeProc<br/>1 << 1"]
        Filesystem["LogScopeFilesystem<br/>1 << 2"]
        Memory["LogScopeMemory<br/>1 << 3"]
        Poll["LogScopePoll<br/>1 << 4"]
        Random["LogScopeRandom<br/>1 << 5"]
        Sock["LogScopeSock<br/>1 << 6"]
    end
    
    subgraph "Function Mapping"
        ClockFuncs["clock_time_get"]
        ProcFuncs["proc_exit"]
        FsFuncs["path_open, fd_read"]
        MemFuncs["emscripten_notify_memory_growth"]
        RandomFuncs["random_get"]
    end
    
    Clock --> ClockFuncs
    Proc --> ProcFuncs
    Filesystem --> FsFuncs
    Memory --> MemFuncs
    Random --> RandomFuncs
```

**LogScopes Classification System**

### Scope Checking Logic

The logging system checks scopes at listener creation time:

1.  **Scope Check**: `IsInLogScope()` determines if a function matches the requested scopes [experimental/logging/log_listener.go:113-116]().
2.  **Early Return**: If the function is not in scope, `NewFunctionListener()` returns `nil` [experimental/logging/log_listener.go:114]().
3.  **Zero Overhead**: Functions outside the scope have no performance impact as no listener is attached.

### CLI Usage

The `wazero` CLI supports scope filtering via the `--hostlogging` flag [cmd/wazero/wazero.go:203-206]():

```bash
# Log multiple scopes
wazero run --hostlogging=filesystem,random module.wasm
```

Sources: [internal/logging/logging.go:38-76](), [experimental/logging/log_listener.go:31-55](), [cmd/wazero/wazero.go:577-609]()

---

## Stack Traces and Debugging

wazero provides detailed stack traces for both interpreter and compiler engines.

### Stack Iterator API

The `experimental.StackIterator` allows programmatic inspection of the call stack.

```mermaid
graph TB
    subgraph "experimental/listener.go"
        StackIterator["StackIterator interface"]
        Next["Next() bool"]
        Function["Function() InternalFunction"]
        PC["ProgramCounter() ProgramCounter"]
    end
    
    subgraph "Resolution"
        InternalFunction["InternalFunction interface"]
        Definition["Definition() api.FunctionDefinition"]
        SourceOffset["SourceOffsetForPC() uint64"]
    end
    
    StackIterator --> Next
    StackIterator --> Function
    StackIterator --> PC
    Function --> InternalFunction
    InternalFunction --> Definition
    InternalFunction --> SourceOffset
```

**Stack Trace Entity Space**

### Source Mapping and DWARF

wazero can resolve binary offsets to source file and line numbers if DWARF information is present in the module.

*   **Source Mapping**: `SourceOffsetForPC` maps a native code address to a WebAssembly binary offset [experimental/listener_example_test.go:98]().
*   **DWARF Lines**: The `DWARFLines` structure in the internal module provides the `Line(offset)` method to retrieve file/line information [internal/wasmdebug/dwarf_test.go:65]().

Sources: [experimental/listener.go:10-25](), [experimental/listener_example_test.go:90-111](), [internal/wasmdebug/dwarf_test.go:16-73]()

---

## Internal Compiler Debugging (Wazevo)

For developers working on the `wazevo` AOT compiler, several internal flags are available in `wazevoapi` to debug compilation stages.

### Debug Options

| Constant | File Path | Purpose |
|----------|-----------|---------|
| `SSALoggingEnabled` | [internal/engine/wazevo/wazevoapi/debug_options.go:22]() | Enables logging during SSA generation. |
| `RegAllocLoggingEnabled` | [internal/engine/wazevo/wazevoapi/debug_options.go:23]() | Enables logging for the register allocator. |
| `PrintSSA` | [internal/engine/wazevo/wazevoapi/debug_options.go:30]() | Prints the SSA IR to standard output. |
| `PrintFinalizedMachineCode` | [internal/engine/wazevo/wazevoapi/debug_options.go:34]() | Prints the final native machine code. |
| `SSAValidationEnabled` | [internal/engine/wazevo/wazevoapi/debug_options.go:58]() | Performs expensive validation on SSA IR. |

### Deterministic Compilation Verifier

To ensure that the compiler produces identical output for the same input, wazero includes a deterministic compilation verifier [internal/engine/wazevo/wazevoapi/debug_options.go:83-88](). It randomizes function compilation order and verifies that the resulting IR and machine code remain consistent across iterations [internal/engine/wazevo/wazevoapi/debug_options.go:116-128]().

Sources: [internal/engine/wazevo/wazevoapi/debug_options.go:17-160]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clear_cache.yaml](.github/workflows/clear_cache.yaml)
- [.github/workflows/commit.yaml](.github/workflows/commit.yaml)
- [.github/workflows/examples.yaml](.github/workflows/examples.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/internal-images.yml](.github/workflows/internal-images.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [internal/integration_test/stdlibs/bench_test.go](internal/integration_test/stdlibs/bench_test.go)

</details>



This page provides an overview of wazero's development infrastructure for contributors and maintainers. It covers the build system, testing strategy, CI/CD pipelines, and release process used to ensure wazero remains stable, portable, and performant across multiple platforms and toolchains.

For detailed information about specific subsystems:
- Build system details and Makefile targets: see [Build System](#7.1)
- Testing infrastructure and organization: see [Testing Infrastructure](#7.2)
- Release creation and distribution: see [Release Process](#7.3)

## Development Infrastructure Overview

wazero's development infrastructure is designed to validate functionality across a comprehensive matrix of platforms, Go versions, and WebAssembly toolchains. The system uses GitHub Actions for CI/CD, GNU Make for build orchestration, and multiple language toolchains to validate interoperability.

**Key Development Principles:**
- **Zero Dependencies**: All tests must pass in Docker scratch containers to validate the zero-dependency claim [.github/workflows/commit.yaml:110-177]().
- **Platform Portability**: Tests run on amd64, arm64, and riscv64 architectures across Linux, macOS, Windows, and BSD variants [.github/workflows/commit.yaml:63-78]().
- **Toolchain Compatibility**: Examples validate compatibility with TinyGo, Zig, Rust, Emscripten, and AssemblyScript [.github/workflows/examples.yaml:84-104]().
- **Multi-Version Support**: Test against current and previous Go versions (Go 1.26 and 1.25 as of current configuration) [.github/workflows/commit.yaml:75-78]().

### Infrastructure to Code Association

The following diagram bridges the high-level CI/CD concepts to the specific workflow files and Makefile targets that implement them.

Title: Infrastructure Mapping
```mermaid
graph TB
    subgraph "Version Control"
        GitRepo["git repository<br/>github.com/wazero/wazero"]
    end
    
    subgraph "Build Orchestration"
        Makefile["Makefile<br/>Build targets & recipes"]
        GoMod["go.mod<br/>Go version: 1.25.0"]
    end
    
    subgraph "CI/CD Workflows"
        CommitYAML[".github/workflows/commit.yaml<br/>Unit tests, spec tests, fuzz"]
        IntegrationYAML[".github/workflows/integration.yaml<br/>Zig stdlib, Go WASIP1, wasi-testsuite"]
        ExamplesYAML[".github/workflows/examples.yaml<br/>Multi-language examples"]
        ReleaseYAML[".github/workflows/release.yaml<br/>CLI distribution"]
    end
    
    subgraph "Test Suites"
        UnitTests["go test ./...<br/>Package-level tests"]
        SpecTests["internal/integration_test/spectest/<br/>WebAssembly spec conformance"]
        IntegrationTests["internal/integration_test/stdlibs/<br/>Language stdlib benchmarks"]
        FuzzTests["internal/integration_test/fuzz/<br/>Differential fuzzing"]
        ExampleTests["examples/*, imports/*/example/<br/>Real-world usage validation"]
    end
    
    subgraph "Artifacts"
        BinaryArtifacts["dist/wazero_VERSION_OS_ARCH<br/>CLI binaries"]
        Checksums["dist/wazero_VERSION_checksums.txt"]
    end
    
    GitRepo --> CommitYAML
    GitRepo --> IntegrationYAML
    GitRepo --> ExamplesYAML
    GitRepo --> ReleaseYAML
    
    Makefile --> UnitTests
    Makefile --> SpecTests
    Makefile --> IntegrationTests
    Makefile --> FuzzTests
    Makefile --> ExampleTests
    
    CommitYAML --> UnitTests
    CommitYAML --> SpecTests
    CommitYAML --> FuzzTests
    
    IntegrationYAML --> IntegrationTests
    ExamplesYAML --> ExampleTests
    
    ReleaseYAML --> BinaryArtifacts
    ReleaseYAML --> Checksums
    
    GoMod -.defines floor version.-> Makefile
```
Sources: [.github/workflows/commit.yaml:1-292](), [.github/workflows/integration.yaml:1-275](), [.github/workflows/examples.yaml:1-108](), [.github/workflows/release.yaml:1-159](), [Makefile:1-333]()

## Build System Structure

The build system centers on a GNU Makefile that provides targets for compilation, testing, and artifact generation. The Makefile supports cross-compilation and manages dependencies on external toolchains.

Title: Build Target Hierarchy
```mermaid
graph TB
    subgraph "Makefile Targets"
        TestTarget["make test<br/>Run all Go tests"]
        CheckTarget["make check<br/>Pre-commit validation"]
        FormatTarget["make format<br/>gofumpt, gosimports, asmfmt"]
        DistTarget["make dist<br/>Build release artifacts"]
    end
    
    subgraph "Example Build Targets"
        BuildTinyGo["make build.examples.tinygo<br/>TinyGo reactor & CLI modes"]
        BuildZig["make build.examples.zig<br/>Native Zig compilation"]
        BuildZigCC["make build.examples.zig-cc<br/>C via zig cc"]
        BuildRust["make build.examples.rust<br/>Cargo wasm32-wasip1"]
        BuildEmscripten["make build.examples.emscripten<br/>em++ STANDALONE_WASM"]
    end
    
    subgraph "Generated Artifacts"
        WasmFiles["*.wasm<br/>Compiled WebAssembly modules"]
        TestBinaries["_tests/*.test<br/>Compiled test binaries"]
        DistArtifacts["dist/wazero_*<br/>Release binaries"]
    end
    
    TestTarget --> go_test_options["go_test_options variable"]
    CheckTarget --> FormatTarget
    
    BuildTinyGo --> WasmFiles
    BuildZig --> WasmFiles
    BuildZigCC --> WasmFiles
    BuildRust --> WasmFiles
    BuildEmscripten --> WasmFiles
    
    DistTarget --> DistArtifacts
```

**Common Build Patterns**
The Makefile defines pattern rules for automatic compilation of source files to WebAssembly:

| Pattern | Description | Implementation |
|---------|-------------|----------------|
| `%.wasm: %.zig` | Zig source to Wasm | `zig build -Doptimize=ReleaseSmall` [Makefile:31-33]() |
| `%.wasm: %.rs` | Rust source to Wasm | `cargo build --target $(cargo_target) --release` [Makefile:106-108]() |
| `build.examples.zig-cc` | C source via zig cc | `zig cc --target=wasm32-wasi` [Makefile:60-64]() |
| `build.examples.emscripten` | C++ via Emscripten | `em++ -Oz -s STANDALONE_WASM` [Makefile:80-90]() |

Sources: [Makefile:1-333]()

## Testing Strategy

wazero employs complementary testing approaches to ensure correctness, performance, and compatibility across architectures.

| Test Type | Location / Target | Purpose |
|-----------|-------------------|---------|
| **Unit Tests** | `go test ./...` | Validates package-level logic and API correctness [Makefile:21](). |
| **Spec Tests** | `internal/integration_test/spectest` | Ensures WebAssembly Core Specification conformance [Makefile:110-126](). |
| **Stdlib Integration** | `internal/integration_test/stdlibs` | Benchmarks and validates language standard libraries (Zig, Go) [internal/integration_test/stdlibs/bench_test.go:21-29](). |
| **Scratch Tests** | `test_scratch` workflow | Validates zero-dependency execution in Docker scratch containers [.github/workflows/commit.yaml:110-177](). |
| **Fuzzing** | `cargo fuzz` | Differential fuzzing between Interpreter and Compiler engines [.github/workflows/commit.yaml:269-291](). |

**Test Execution Flags**
The test suite supports customization via `go_test_options`:
- **Local development**: `make test` uses default 300s timeout [Makefile:21]().
- **CI short tests**: `make test go_test_options='-timeout 20m -race -short'` runs race detector with abbreviated tests [.github/workflows/commit.yaml:98]().

Sources: [Makefile:21-196](), [.github/workflows/commit.yaml:98-177](), [internal/integration_test/stdlibs/bench_test.go:1-210]()

## Release Process

The release process is automated via GitHub Actions, generating CLI binaries for multiple platform combinations.

1. **Pre-release**: Binaries are built for all supported platforms using `make dist` [.github/workflows/release.yaml:26-84]().
2. **Verification**: Artifacts are extracted and version strings verified on Ubuntu, macOS, and Windows [.github/workflows/release.yaml:86-130]().
3. **Distribution**: Draft releases are created with notes generated from the commit history [.github/workflows/release.yaml:132-159]().

**Artifact Matrix**
Release binaries are produced for `linux`, `darwin`, and `windows` on `amd64` and `arm64` architectures [.github/workflows/release.yaml:112-128]().

Sources: [.github/workflows/release.yaml:1-159](), [Makefile:285-333]()

## Go Version Policy

wazero follows Go's [Release Policy](https://go.dev/doc/devel/release): supporting the two most recent minor versions.
- **Minimum Go Version**: 1.25 (as defined in `go.mod`).
- **Tested Versions**: CI matrix includes Go 1.26 and 1.25 [.github/workflows/commit.yaml:75-78]().

Sources: [README.md:77-84](), [.github/workflows/commit.yaml:16-17]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clear_cache.yaml](.github/workflows/clear_cache.yaml)
- [.github/workflows/commit.yaml](.github/workflows/commit.yaml)
- [.github/workflows/examples.yaml](.github/workflows/examples.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/internal-images.yml](.github/workflows/internal-images.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/allocation/rust/README.md](examples/allocation/rust/README.md)
- [examples/allocation/rust/greet_test.go](examples/allocation/rust/greet_test.go)
- [examples/allocation/rust/testdata/.gitignore](examples/allocation/rust/testdata/.gitignore)
- [examples/allocation/tinygo/README.md](examples/allocation/tinygo/README.md)
- [examples/allocation/tinygo/greet.go](examples/allocation/tinygo/greet.go)
- [examples/allocation/tinygo/testdata/greet.go](examples/allocation/tinygo/testdata/greet.go)
- [examples/allocation/tinygo/testdata/greet.wasm](examples/allocation/tinygo/testdata/greet.wasm)
- [examples/allocation/zig/README.md](examples/allocation/zig/README.md)
- [examples/concurrent-instantiation/README.md](examples/concurrent-instantiation/README.md)
- [examples/concurrent-instantiation/main.go](examples/concurrent-instantiation/main.go)
- [examples/concurrent-instantiation/main_test.go](examples/concurrent-instantiation/main_test.go)
- [examples/concurrent-instantiation/testdata/add.wasm](examples/concurrent-instantiation/testdata/add.wasm)
- [examples/concurrent-instantiation/testdata/add.wat](examples/concurrent-instantiation/testdata/add.wat)
- [imports/emscripten/testdata/grow.wasm](imports/emscripten/testdata/grow.wasm)
- [imports/wasi_snapshot_preview1/example/README.md](imports/wasi_snapshot_preview1/example/README.md)
- [internal/integration_test/bench/bench_test.go](internal/integration_test/bench/bench_test.go)
- [internal/integration_test/stdlibs/bench_test.go](internal/integration_test/stdlibs/bench_test.go)
- [site/content/languages/_index.md](site/content/languages/_index.md)
- [site/content/languages/rust.md](site/content/languages/rust.md)
- [site/content/languages/tinygo.md](site/content/languages/tinygo.md)
- [site/content/languages/zig.md](site/content/languages/zig.md)

</details>



This document describes wazero's build system, which orchestrates compilation, testing, and release processes across multiple programming languages and platforms. The build system supports building WebAssembly examples in six languages (TinyGo, Zig, Rust, C, Emscripten, AssemblyScript), running extensive test suites, and generating release artifacts for five platform combinations.

## Overview

The build system is implemented primarily through GNU Make targets defined in [Makefile:1-333]() and automated via GitHub Actions workflows. It provides commands for:

- Building WebAssembly examples from source code in multiple languages.
- Running unit tests, spec tests, integration tests, and fuzz tests.
- Cross-compiling the CLI for multiple platforms.
- Generating release artifacts with checksums.
- Code formatting and linting.

Sources: [Makefile:1-333](), [README.md:1-135]()

## Makefile Architecture

The Makefile defines hierarchical targets where high-level commands delegate to language-specific or platform-specific sub-targets. Key patterns include pattern rules for automatic file generation and phony targets for non-file operations.

Title: Makefile Target Hierarchy
```mermaid
graph TB
    subgraph "Build Targets"
        BuildExamples["build.examples.*"]
        BuildSpectest["build.spectest"]
        BuildDist["dist"]
    end
    
    subgraph "Test Targets"
        Test["test"]
        TestExamples["test.examples"]
        Coverage["coverage"]
        Fuzz["fuzz"]
    end
    
    subgraph "Quality Targets"
        Check["check"]
        Lint["lint"]
        Format["format"]
    end
    
    subgraph "Language-Specific Builds"
        TinyGo["build.examples.tinygo<br/>build.examples.tinygo_reactor<br/>build.examples.tinygo_clis"]
        Zig["build.examples.zig"]
        Rust["build.examples.rust"]
        ZigCC["build.examples.zig-cc"]
        Emscripten["build.examples.emscripten"]
        AS["build.examples.as"]
    end
    
    subgraph "Spec Tests"
        SpecV1["build.spectest.v1"]
        SpecV2["build.spectest.v2"]
        SpecThreads["build.spectest.threads"]
        SpecTailCall["build.spectest.tail_call"]
    end
    
    subgraph "Release Artifacts"
        NonWindowsArchives["darwin_amd64.tar.gz<br/>darwin_arm64.tar.gz<br/>linux_amd64.tar.gz<br/>linux_arm64.tar.gz"]
        WindowsArchives["windows_amd64.zip"]
        Checksums["checksums.txt"]
    end
    
    BuildExamples --> TinyGo
    BuildExamples --> Zig
    BuildExamples --> Rust
    BuildExamples --> ZigCC
    BuildExamples --> Emscripten
    BuildExamples --> AS
    
    BuildSpectest --> SpecV1
    BuildSpectest --> SpecV2
    
    Check --> Lint
    Check --> Format
    
    BuildDist --> NonWindowsArchives
    BuildDist --> WindowsArchives
    BuildDist --> Checksums
    
    Test --> Coverage
```

Sources: [Makefile:1-333]()

## Language Toolchain Support

The build system supports six programming language toolchains for building WebAssembly examples. Each toolchain has specific compiler flags and target configurations.

Title: Language Toolchain Compilation Pipeline
```mermaid
graph LR
    subgraph "TinyGo Compilation"
        TinyGoSrc["*.go source"]
        TinyGoReactor["tinygo build<br/>-buildmode=c-shared<br/>-target=wasip1"]
        TinyGoCLI["tinygo build<br/>-target=wasip1"]
        TinyGoWasm["*.wasm"]
    end
    
    subgraph "Zig Compilation"
        ZigSrc["*.zig source"]
        ZigBuild["zig build<br/>-Doptimize=ReleaseSmall"]
        ZigWasm["*.wasm"]
    end
    
    subgraph "Zig-CC (C) Compilation"
        CSrc["*.c source"]
        ZigCC["zig cc<br/>--target=wasm32-wasi"]
        CWasm["*.wasm"]
    end
    
    subgraph "Rust Compilation"
        RustSrc["*.rs source"]
        CargoReactor["cargo build<br/>--target wasm32-unknown-unknown"]
        CargoWASI["cargo build<br/>--target wasm32-wasip1"]
        RustWasm["*.wasm"]
    end
    
    subgraph "Emscripten Compilation"
        CppSrc["*.cc source"]
        Emcc["em++<br/>-s STANDALONE_WASM<br/>-s ALLOW_MEMORY_GROWTH"]
        EmWasm["*.wasm"]
    end
    
    subgraph "AssemblyScript Compilation"
        ASSrc["TypeScript source"]
        NPM["npm install && npm run build"]
        ASWasm["*.wasm"]
    end
    
    TinyGoSrc --> TinyGoReactor
    TinyGoSrc --> TinyGoCLI
    TinyGoReactor --> TinyGoWasm
    TinyGoCLI --> TinyGoWasm
    
    ZigSrc --> ZigBuild --> ZigWasm
    CSrc --> ZigCC --> CWasm
    RustSrc --> CargoReactor --> RustWasm
    RustSrc --> CargoWASI --> RustWasm
    CppSrc --> Emcc --> EmWasm
    ASSrc --> NPM --> ASWasm
```

### TinyGo Targets
TinyGo supports two build modes: reactor mode (`-buildmode=c-shared`) for library functions and CLI mode for `_start` entry points. Both use `-target=wasip1` and `-scheduler=none --no-debug` for minimal binaries.

- **Reactor mode**: Used for `examples/allocation/tinygo/testdata/greet.go` [Makefile:39-44]().
- **CLI mode**: Used for `imports/wasi_snapshot_preview1/example/testdata/tinygo/cat.go` [Makefile:46-52]().

Sources: [Makefile:39-55](), [site/content/languages/tinygo.md:7-44]()

### Zig Targets
Zig compilation uses `zig build` with the `-Doptimize=ReleaseSmall` flag [Makefile:31-33](). For standard library integration tests, it uses a specific version (`0.11.0`) and builds test binaries using `make build.zig` [Makefile:35-37](), [.github/workflows/integration.yaml:22, 76]().

Sources: [Makefile:31-37](), [.github/workflows/integration.yaml:22-76]()

### Rust Targets
Rust uses Cargo with different targets based on the filename:
- `wasm32-unknown-unknown` for `greet.wasm` [Makefile:92]().
- `wasm32-wasip1` for `cat.wasm` and `wasi.wasm` [Makefile:93-94]().
- Debug builds for DWARF testing are compressed with `xz` [Makefile:100-103]().

Sources: [Makefile:92-108]()

### Emscripten Targets
Emscripten (`em++`) compiles C++ to WebAssembly with specific flags for standalone execution, including `-s STANDALONE_WASM` and `-s EXPORTED_FUNCTIONS=_malloc,_free` [Makefile:80-90]().

Sources: [Makefile:66-90]()

## Test Targets

Title: Test Target Execution Flow
```mermaid
graph TB
    subgraph "Test Commands"
        MakeTest["make test"]
        MakeTestExamples["make test.examples"]
        MakeCoverage["make coverage"]
        MakeFuzz["make fuzz"]
    end
    
    subgraph "Go Test Execution"
        GoTest["go test ./..."]
        GoTestVersion["go test internal/version/testdata"]
        GoTestFuzz["go test internal/integration_test/fuzz/wazerolib"]
    end
    
    subgraph "Example Tests"
        ExamplePaths["./examples/...<br/>./imports/assemblyscript/example/...<br/>./imports/emscripten/...<br/>./imports/wasi_snapshot_preview1/example/..."]
    end
    
    subgraph "Coverage Generation"
        CoverProfile["go test -coverprofile=coverage.txt<br/>-covermode=atomic<br/>--coverpkg=main_packages"]
        CoverTool["go tool cover -func coverage.txt"]
    end
    
    MakeTest --> GoTest
    MakeTest --> GoTestVersion
    MakeTest --> GoTestFuzz
    
    MakeTestExamples --> ExamplePaths
    
    MakeCoverage --> CoverProfile
    CoverProfile --> CoverTool
```

### Primary Test Target
The `test` target runs the Go test suite. In CI, it is often invoked with `-race` and `-short` flags [Makefile:21, 192-196](), [.github/workflows/commit.yaml:98]().

### Integration Testing
Standard library integration tests for Zig and Go are executed in specialized CI jobs [.github/workflows/integration.yaml:32-214]().
- **Zig stdlib**: Benchmarked using `BenchmarkZig` in `internal/integration_test/stdlibs/bench_test.go` [internal/integration_test/stdlibs/bench_test.go:21-24]().
- **Go wasip1 stdlib**: Benchmarked using `BenchmarkWasip1` [internal/integration_test/stdlibs/bench_test.go:26-29]().

Sources: [Makefile:192-203](), [.github/workflows/commit.yaml:98](), [internal/integration_test/stdlibs/bench_test.go:1-29]()

## CI/CD Workflows

Title: Release Artifact Build and Distribution Flow
```mermaid
graph TB
    subgraph "Build Process"
        Source["cmd/wazero/main.go"]
        GoBuild["go build<br/>CGO_ENABLED=0<br/>GOOS/GOARCH specific<br/>-ldflags -s -w -X version"]
        Binary["wazero or wazero.exe"]
    end
    
    subgraph "Archive Generation"
        TarGz["tar -cpzf<br/>*.tar.gz for Unix"]
        Zip["zip for Windows"]
    end
    
    subgraph "Platform Matrix"
        DarwinAMD64["darwin_amd64.tar.gz"]
        DarwinARM64["darwin_arm64.tar.gz"]
        LinuxAMD64["linux_amd64.tar.gz"]
        LinuxARM64["linux_arm64.tar.gz"]
        WindowsAMD64["windows_amd64.zip"]
    end
    
    subgraph "Checksum Generation"
        Checksums["sha256sum or shasum -a 256"]
        ChecksumFile["checksums.txt"]
    end
    
    Source --> GoBuild
    GoBuild --> Binary
    Binary --> TarGz
    Binary --> Zip
    TarGz --> DarwinAMD64
    TarGz --> DarwinARM64
    TarGz --> LinuxAMD64
    TarGz --> LinuxARM64
    Zip --> WindowsAMD64
    DarwinAMD64 --> Checksums
    Checksums --> ChecksumFile
```

### Commit Workflow (`commit.yaml`)
Executes pre-commit checks and tests across Ubuntu (amd64), Windows (amd64), and macOS (arm64) [.github/workflows/commit.yaml:62-78](). It also includes scratch container testing to verify zero-dependency claims [.github/workflows/commit.yaml:110-176]().

### Release Workflow (`release.yaml`)
Triggered by tags matching `v[0-9]+.[0-9]+.[0-9]+**` [.github/workflows/release.yaml:11](). It uses `make dist` to generate artifacts [Makefile:288-333](), [.github/workflows/release.yaml:60]().

Sources: [.github/workflows/commit.yaml:1-176](), [.github/workflows/release.yaml:1-159](), [Makefile:288-333]()

## Build Dependencies

The build system requires specific versions of external tools for reproducible builds:

| Tool | Version | Purpose | Source |
|------|---------|---------|--------|
| **Go** | 1.26 (current), 1.25 (floor) | Core compilation | [.github/workflows/commit.yaml:17, 76-77]() |
| **wabt** | 1.0.39 | Spec test conversion (`wast2json`) | [.github/workflows/commit.yaml:35-37]() |
| **wasm-tools**| 1.245.1 | Exception handling tests | [.github/workflows/commit.yaml:38-40]() |
| **golangci-lint** | v1.64.5 | Code linting | [Makefile:4]() |
| **TinyGo** | 0.39.0 | Example compilation | [.github/workflows/examples.yaml:20]() |
| **Zig** | 0.13.0 | Example compilation | [.github/workflows/examples.yaml:21]() |
| **Emscripten** | 3.1.40 | C++ compilation | [.github/workflows/examples.yaml:19]() |

Sources: [.github/workflows/commit.yaml:16-40](), [Makefile:2-7](), [.github/workflows/examples.yaml:18-22]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clear_cache.yaml](.github/workflows/clear_cache.yaml)
- [.github/workflows/commit.yaml](.github/workflows/commit.yaml)
- [.github/workflows/examples.yaml](.github/workflows/examples.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/internal-images.yml](.github/workflows/internal-images.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/wazero/testdata/cat/.gitignore](cmd/wazero/testdata/cat/.gitignore)
- [cmd/wazero/testdata/cat/cat-tinygo.wasm](cmd/wazero/testdata/cat/cat-tinygo.wasm)
- [cmd/wazero/testdata/cat/cat.go](cmd/wazero/testdata/cat/cat.go)
- [examples/basic/testdata/add.wasm](examples/basic/testdata/add.wasm)
- [examples/cli/testdata/cli.wasm](examples/cli/testdata/cli.wasm)
- [imports/wasi_snapshot_preview1/example/testdata/tinygo/cat.wasm](imports/wasi_snapshot_preview1/example/testdata/tinygo/cat.wasm)
- [imports/wasi_snapshot_preview1/testdata/tinygo/wasi.wasm](imports/wasi_snapshot_preview1/testdata/tinygo/wasi.wasm)
- [internal/integration_test/bench/testdata/case.wasm](internal/integration_test/bench/testdata/case.wasm)
- [internal/integration_test/engine/dwarf_test.go](internal/integration_test/engine/dwarf_test.go)
- [internal/integration_test/engine/hammer_test.go](internal/integration_test/engine/hammer_test.go)
- [internal/integration_test/engine/memleak_test.go](internal/integration_test/engine/memleak_test.go)
- [internal/integration_test/fuzz/Cargo.lock](internal/integration_test/fuzz/Cargo.lock)
- [internal/integration_test/fuzz/README.md](internal/integration_test/fuzz/README.md)
- [internal/integration_test/fuzz/fuzz/Cargo.toml](internal/integration_test/fuzz/fuzz/Cargo.toml)
- [internal/integration_test/fuzz/fuzz/build.rs](internal/integration_test/fuzz/fuzz/build.rs)
- [internal/integration_test/fuzz/fuzz/fuzz_targets/logging_no_diff.rs](internal/integration_test/fuzz/fuzz/fuzz_targets/logging_no_diff.rs)
- [internal/integration_test/fuzz/fuzz/fuzz_targets/memory_no_diff.rs](internal/integration_test/fuzz/fuzz/fuzz_targets/memory_no_diff.rs)
- [internal/integration_test/fuzz/fuzz/fuzz_targets/no_diff.rs](internal/integration_test/fuzz/fuzz/fuzz_targets/no_diff.rs)
- [internal/integration_test/fuzz/fuzz/fuzz_targets/util.rs](internal/integration_test/fuzz/fuzz/fuzz_targets/util.rs)
- [internal/integration_test/fuzz/fuzz/fuzz_targets/validation.rs](internal/integration_test/fuzz/fuzz/fuzz_targets/validation.rs)
- [internal/integration_test/fuzz/wazerolib/lib.go](internal/integration_test/fuzz/wazerolib/lib.go)
- [internal/integration_test/fuzz/wazerolib/nodiff_test.go](internal/integration_test/fuzz/wazerolib/nodiff_test.go)
- [internal/integration_test/fuzz/wazerolib/validate.go](internal/integration_test/fuzz/wazerolib/validate.go)
- [internal/integration_test/spectest/spectest.go](internal/integration_test/spectest/spectest.go)
- [internal/integration_test/stdlibs/bench_test.go](internal/integration_test/stdlibs/bench_test.go)
- [internal/testing/hammer/hammer.go](internal/testing/hammer/hammer.go)

</details>



This page documents wazero's comprehensive testing infrastructure, including test organization, platform matrix, CI/CD pipelines, and validation strategies. For information about the build system that supports testing, see [Build System](#7.1). For details about the release process that depends on these tests, see [7.3 Release Process]().

## Overview

wazero employs a multi-layered testing strategy to ensure correctness across diverse platforms and WebAssembly features. The testing infrastructure validates:

- **Correctness**: WebAssembly specification compliance and semantic correctness. [README.md:44-53]()
- **Portability**: Cross-platform functionality (Linux, macOS, Windows, BSD variants, Unix-like systems). [README.md:88-107]()
- **Compatibility**: Integration with multiple language toolchains (TinyGo, Zig, Rust, Emscripten, AssemblyScript). [.github/workflows/examples.yaml:84-104]()
- **Performance**: Standard library integration and real-world workload validation. [internal/integration_test/stdlibs/bench_test.go:21-29]()
- **Reliability**: Differential fuzzing between interpreter and compiler engines. [internal/integration_test/fuzz/README.md:14-18]()

The test suite runs on GitHub Actions and validates both native platforms (amd64, arm64) and emulated architectures (riscv64). [.github/workflows/commit.yaml:63-78](), [.github/workflows/commit.yaml:111-129]()

Sources: [.github/workflows/commit.yaml:1-292](), [.github/workflows/integration.yaml:1-275](), [README.md:44-113]()

## Test Organization

### Testing Landscape

```mermaid
graph TB
    subgraph "Test_Layers"
        Unit["Unit Tests<br/>go test ./..."]
        Spec["Spec Tests<br/>WebAssembly 1.0/2.0"]
        Integration["Integration Tests<br/>stdlibs/wasi-testsuite"]
        Examples["Example Tests<br/>Multi-language validation"]
        Fuzz["Fuzz Tests<br/>Differential testing"]
    end
    
    subgraph "Test_Dimensions"
        Platforms["Platform Matrix<br/>Linux/macOS/Windows/BSD"]
        Architectures["Architecture Support<br/>amd64/arm64/riscv64"]
        Engines["Engine Validation<br/>Compiler vs Interpreter"]
    end
    
    Unit --> Platforms
    Spec --> Platforms
    Integration --> Architectures
    Examples --> Platforms
    Fuzz --> Engines
    
    Platforms --> CI["CI Pipeline<br/>commit.yaml"]
    Architectures --> CI
    Engines --> CI
```

Sources: [.github/workflows/commit.yaml:59-105](), [Makefile:23-278]()

### Unit Tests

Unit tests validate individual components using Go's standard testing framework. Tests are co-located with source files following the `*_test.go` convention. [Makefile:16]()

The unit test suite runs on every commit with race detection enabled. In CI, the `-short` flag is often combined with `-race` to manage execution time while maintaining coverage. [.github/workflows/commit.yaml:96-98]()

**Execution:**
```bash
make test go_test_options='-timeout 20m -race -short'
```

Sources: [Makefile:192-196](), [.github/workflows/commit.yaml:98]()

### WebAssembly Spec Tests

wazero validates compliance with WebAssembly specifications through official test suites. The spec tests are converted to JSON format using `wast2json` and `wasm-tools`. [.github/workflows/commit.yaml:33-40]()

**Spec Test Versions:**

| Version | Directory | Specification Ref |
|---------|-----------|-------------------|
| 1.0 | `internal/integration_test/spectest/v1` | `wg-1.0` [Makefile:114]() |
| 2.0 | `internal/integration_test/spectest/v2` | `wg-2.0` [Makefile:118]() |
| Threads | `internal/integration_test/spectest/threads` | `ff17701...` [Makefile:122]() |
| Tail-call | `internal/integration_test/spectest/tail-call` | `88e97b0...` [Makefile:126]() |
| Exception Handling | `internal/integration_test/spectest/exception-handling` | `13734f8...` [Makefile:133]() |

The spec runner in `internal/integration_test/spectest/spectest.go` parses the JSON commands (e.g., `module`, `assert_return`, `assert_trap`) and executes them against the wazero runtime. [internal/integration_test/spectest/spectest.go:26-48]()

Sources: [Makefile:110-190](), [internal/integration_test/spectest/spectest.go:1-262]()

### Integration Tests

Integration tests validate wazero's compatibility with real-world WebAssembly toolchains and standard libraries.

**Standard Library Tests:**
Wazero runs the standard library tests of other languages (like Zig and Go) compiled to Wasm.
- `BenchmarkZig`: Runs Zig standard library tests. [internal/integration_test/stdlibs/bench_test.go:21-24]()
- `BenchmarkWasip1`: Runs Go standard library tests targeting `wasip1`. [internal/integration_test/stdlibs/bench_test.go:26-29]()

**wasi-testsuite:**
The official `WebAssembly/wasi-testsuite` is integrated into the CI to ensure WASI compliance across AssemblyScript, C, and Rust implementations. [.github/workflows/integration.yaml:122-177]()

Sources: [.github/workflows/integration.yaml:1-275](), [internal/integration_test/stdlibs/bench_test.go:1-112]()

## Platform Matrix

Wazero maintains a strict platform support policy, verifying functionality across multiple OS and architecture combinations. [README.md:88-107]()

### Supported Environments

| OS | Architecture | Engine Support |
|----|--------------|----------------|
| Linux | amd64, arm64 | Interpreter + Compiler [README.md:99-104]() |
| Linux | riscv64 | Interpreter [README.md:99]() |
| macOS | arm64 | Interpreter + Compiler [README.md:102-107]() |
| Windows | amd64 | Interpreter + Compiler [README.md:100-105]() |
| BSDs | amd64 | Interpreter + Compiler [README.md:100-106]() |

### Cross-Platform Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language"
        L_amd64["Linux x86_64"]
        W_amd64["Windows x64"]
        M_arm64["macOS Apple Silicon"]
        Scratch["Docker Scratch"]
    end

    subgraph "Code_Entities"
        workflow["commit.yaml"]
        platform_matrix["matrix.platform"]
        no_prot_exec["no_prot_exec: true"]
    end

    L_amd64 --- platform_matrix
    W_amd64 --- platform_matrix
    M_arm64 --- platform_matrix
    Scratch --- workflow
    no_prot_exec --- platform_matrix
```

Sources: [.github/workflows/commit.yaml:68-74](), [.github/workflows/commit.yaml:119-129]()

### Scratch Container Testing
To verify the "zero dependency" claim, wazero runs tests in a Docker `FROM scratch` container. [.github/workflows/commit.yaml:153-155]() This ensures that no host libraries (like `libc`) are required for the runtime to function. [.github/workflows/commit.yaml:149]()

## Fuzzing Infrastructure

Wazero uses differential fuzzing to ensure the `Compiler` and `Interpreter` engines behave identically for any given Wasm module. [internal/integration_test/fuzz/README.md:14-18]()

### Fuzzing Targets
- `no_diff`: Compares execution results between engines. [internal/integration_test/fuzz/README.md:14]()
- `memory_no_diff`: Compares results and entire linear memory buffers. [internal/integration_test/fuzz/README.md:15]()
- `logging_no_diff`: Compares results and function call logs. [internal/integration_test/fuzz/README.md:17]()
- `validation`: Ensures the validation phase correctly identifies invalid modules and does not panic. [internal/integration_test/fuzz/README.md:19]()

### Fuzzing Entity Mapping

```mermaid
graph TD
    subgraph "Fuzzing_Process"
        cargo_fuzz["cargo fuzz run"]
        target["target: no_diff"]
    end

    subgraph "Wazero_Harness"
        lib_go["wazerolib/lib.go"]
        run_func["Run(bin []byte)"]
        compare["require.Equal(t, interp, compiler)"]
    end

    cargo_fuzz --> target
    target --> lib_go
    lib_go --> run_func
    run_func --> compare
```

Sources: [internal/integration_test/fuzz/README.md:21-30](), [internal/integration_test/fuzz/fuzz/Cargo.toml:19-42]()

## Example Validation

Wazero validates its examples by compiling them with various toolchains and then running the resulting `.wasm` files. [Makefile:23-25]()

### Toolchain Integration
The CI environment installs and caches several compilers:
- **TinyGo**: Used for `build.examples.tinygo`. [.github/workflows/examples.yaml:47-53]()
- **Zig**: Used for `build.examples.zig` and `build.examples.zig-cc`. [.github/workflows/examples.yaml:54-58]()
- **Rust**: Used for `build.examples.rust`. [.github/workflows/examples.yaml:78-82]()
- **Emscripten**: Used for `build.examples.emscripten`. [.github/workflows/examples.yaml:59-77]()

### Build Pipeline
The `Makefile` defines the build process for each example:
- **Zig**: Uses `zig build` or `zig cc`. [Makefile:31-33](), [Makefile:60-64]()
- **TinyGo**: Builds both "reactor" (library) and "cli" (executable) modules. [Makefile:40-55]()
- **Rust**: Targets `wasm32-unknown-unknown` and `wasm32-wasip1`. [Makefile:92-108]()

Sources: [Makefile:23-108](), [.github/workflows/examples.yaml:1-107]()

## Reliability and Concurrency

Wazero includes "hammer" tests to ensure thread safety and stability under concurrent load. [internal/integration_test/engine/hammer_test.go:18-23]()

**Key Hammer Scenarios:**
- `concurrentCompilationInstantiationExecution`: Multiple goroutines compiling and running modules simultaneously. [internal/integration_test/engine/hammer_test.go:36-63]()
- `closeImportingModuleWhileInUse`: Closing a module while it has active, blocking calls. [internal/integration_test/engine/hammer_test.go:65-76]()
- `closeImportedModuleWhileInUse`: Closing a dependency module while in use. [internal/integration_test/engine/hammer_test.go:78-101]()

Sources: [internal/integration_test/engine/hammer_test.go:1-156](), [internal/testing/hammer/hammer.go:1-10]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clear_cache.yaml](.github/workflows/clear_cache.yaml)
- [.github/workflows/commit.yaml](.github/workflows/commit.yaml)
- [.github/workflows/examples.yaml](.github/workflows/examples.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/internal-images.yml](.github/workflows/internal-images.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [codecov.yml](codecov.yml)
- [internal/integration_test/stdlibs/Makefile](internal/integration_test/stdlibs/Makefile)
- [internal/integration_test/stdlibs/README.md](internal/integration_test/stdlibs/README.md)
- [internal/integration_test/stdlibs/bench_test.go](internal/integration_test/stdlibs/bench_test.go)
- [internal/version/version.go](internal/version/version.go)

</details>



## Purpose and Scope

This page documents the release process for wazero's command-line tool (`wazero`), including versioning, artifact building, testing, and publication to GitHub Releases. The process is primarily automated through GitHub Actions workflows but requires manual tag creation to initiate.

For information about:
- Building wazero from source: see [Build System](#7.1)
- Testing infrastructure: see [Testing Infrastructure](#7.2)
- CLI usage after installation: see [CLI Usage](#2.1)

---

## Versioning Strategy

wazero follows [semantic versioning](https://semver.org/) with the format `MAJOR.MINOR.PATCH`. Version information is embedded in the binary during compilation and can be queried via `wazero version`.

**Version Sources:**
- Git tags trigger releases and determine version numbers.
- The `VERSION` variable in `Makefile` defaults to `"dev"` for local builds.
- Version is injected via Go linker flags: `-ldflags "-X github.com/tetratelabs/wazero/internal/version.version=$(VERSION)"`.

**Tag Format:**
- Release tags: `v1.2.3` (matches pattern `v[0-9]+.[0-9]+.[0-9]+**`).
- Pre-release tags: `v1.2.3-rc1`, `v1.2.3-beta2`.

The function `GetWazeroVersion` in `internal/version/version.go` is responsible for retrieving this version at runtime, checking both the `version` variable (set via ldflags) and `debug.ReadBuildInfo()` for module-based installs.

Sources: [.github/workflows/release.yaml:11](), [Makefile:316-317](), [internal/version/version.go:22-48]()

---

## Release Workflow Architecture

The release process is defined in `.github/workflows/release.yaml`. It consists of three primary jobs: `pre_release`, `pre_release_test`, and `release`.

### Workflow Data Flow

Title: Release Automation Flow
```mermaid
graph TB
    subgraph "Trigger"
        Tag["Git Tag Push<br/>v1.2.3"]
    end
    
    subgraph "pre_release Job"
        ExtractVersion["Extract VERSION<br/>from GITHUB_REF"]
        BuildDist["make dist<br/>Build all platforms"]
        Artifacts["dist/ directory<br/>tar.gz + zip + checksums"]
        CacheArtifacts["Cache artifacts<br/>key: release-artifacts-$run_id"]
    end
    
    subgraph "pre_release_test Job"
        LoadCache["Load cached artifacts"]
        TestLinux["Test Linux<br/>tar xf + ./wazero version"]
        TestMacOS["Test macOS<br/>tar xf + ./wazero version"]
        TestWindows["Test Windows<br/>unzip + ./wazero version"]
    end
    
    subgraph "release Job"
        FetchHistory["Checkout with<br/>fetch-depth: 0"]
        GenerateNotes["release_notes.sh<br/>Generate changelog"]
        CreateDraft["gh release create<br/>--draft"]
        UploadAssets["Upload dist/*<br/>to GitHub Release"]
    end
    
    Tag --> ExtractVersion
    ExtractVersion --> BuildDist
    BuildDist --> Artifacts
    Artifacts --> CacheArtifacts
    
    CacheArtifacts --> LoadCache
    LoadCache --> TestLinux
    LoadCache --> TestMacOS
    LoadCache --> TestWindows
    
    TestLinux --> FetchHistory
    TestMacOS --> FetchHistory
    TestWindows --> FetchHistory
    
    FetchHistory --> GenerateNotes
    GenerateNotes --> CreateDraft
    CreateDraft --> UploadAssets
```

**Workflow Stages:**

1. **pre_release**: Builds cross-platform binaries using `make dist`. It uses `actions/cache` with `enableCrossOsArchive: true` to share the `dist/` folder with subsequent test jobs.
2. **pre_release_test**: Validates the built artifacts on `ubuntu-24.04`, `macos-14`, and `windows-2025`. It confirms that the version string returned by `./wazero version` matches the release tag.
3. **release**: Only triggers on tag pushes. It generates release notes using a script and creates a draft release on GitHub with all assets attached.

Sources: [.github/workflows/release.yaml:26-158](), [.github/workflows/release.yaml:75-83]()

---

## Platform Matrix and Build Targets

### Supported Platforms

wazero builds artifacts for multiple OS/Architecture combinations to support its zero-dependency promise.

| Platform | Architecture | Archive Format | File Naming |
|----------|-------------|----------------|-------------|
| Linux | amd64 | tar.gz | `wazero_$(VERSION)_linux_amd64.tar.gz` |
| Linux | arm64 | tar.gz | `wazero_$(VERSION)_linux_arm64.tar.gz` |
| macOS | amd64 | tar.gz | `wazero_$(VERSION)_darwin_amd64.tar.gz` |
| macOS | arm64 | tar.gz | `wazero_$(VERSION)_darwin_arm64.tar.gz` |
| Windows | amd64 | zip | `wazero_$(VERSION)_windows_amd64.zip` |

### Build Pipeline Implementation

Title: Build Target Association
```mermaid
graph LR
    subgraph "Makefile Entity"
        Dist["make dist"]
        BinTarget["build/wazero_%/wazero"]
        ArchTarget["dist/wazero_%_%.tar.gz"]
    end
    
    subgraph "Code Entity"
        MainPkg["./cmd/wazero"]
        VersionPkg["internal/version"]
    end
    
    Dist --> ArchTarget
    ArchTarget --> BinTarget
    BinTarget -- "go build" --> MainPkg
    BinTarget -- "-ldflags" --> VersionPkg
```

**Build Parameters:**
- `CGO_ENABLED=0`: Ensures the resulting binary is statically linked and has no dependencies on host C libraries.
- `GOOS` / `GOARCH`: Set via Makefile macros `go-os` and `go-arch` which parse the target directory name.
- `ldflags`: Uses `-s -w` to reduce binary size and `-X` to set the version.

Sources: [Makefile:288-332](), [.github/workflows/release.yaml:148-149]()

---

## Artifact Generation

### Binary Compilation

Each platform binary is compiled within the `make dist` target. The specific compilation command used by the Makefile is:

```makefile
CGO_ENABLED=0 GOOS=$(call go-os,$1) GOARCH=$(call go-arch,$1) go build \
    -ldflags "-s -w -X github.com/tetratelabs/wazero/internal/version.version=$(VERSION)" \
    -o $1 ./cmd/wazero
```

### Archive and Checksum Creation

Archives are created using `tar` for Unix-like systems and `zip` for Windows. A checksum file `wazero_$(VERSION)_checksums.txt` is generated to allow users to verify artifact integrity.

**Checksum Logic:**
The Makefile detects the availability of `sha256sum` (Linux) or `shasum` (macOS) to generate the manifest.

Sources: [Makefile:304-310](), [Makefile:321-330]()

---

## Release Verification and Publication

### Automated Testing of Artifacts

The `pre_release_test` job ensures that the artifacts built in the previous step are actually functional on real runners.

- **Linux**: Uses `tar xf` and executes the binary.
- **macOS**: Uses `tar xf` and executes the binary.
- **Windows**: Uses `unzip` and executes the binary via `bash` shell.

### Draft Release Publication

The final `release` job uses the GitHub CLI (`gh`) to create a draft. The release notes are generated by `.github/workflows/release_notes.sh`, which calculates the delta between the current tag and the previous one.

Title: Release Publication Logic
```mermaid
graph TD
    subgraph "GitHub Actions Context"
        Ref["GITHUB_REF (refs/tags/v1.2.3)"]
        RunID["github.run_id"]
    end

    subgraph "Commands"
        GHNote["release_notes.sh"]
        GHCreate["gh release create"]
    end

    Ref --> GHNote
    GHNote --> GHCreate
    GHCreate -- "assets" --> DistDir["./dist/*"]
```

Sources: [.github/workflows/release.yaml:132-158]()

---

## Cache Management

### PR Cache Cleanup

To manage GitHub Actions storage limits, wazero employs a cleanup workflow in `.github/workflows/clear_cache.yaml`. This workflow triggers when a Pull Request is closed and uses the `gh actions-cache` extension to delete all cache entries associated with that PR's branch.

Sources: [.github/workflows/clear_cache.yaml:1-38]()

---

## Release Environment

The release process is pinned to specific versions of the Go toolchain to ensure reproducibility.

- **GO_VERSION**: `1.26` (as of the latest workflow configuration).
- **Runners**: `ubuntu-24.04`, `macos-14`, `windows-2025`.

Sources: [.github/workflows/release.yaml:14](), [.github/workflows/release.yaml:93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RATIONALE.md](RATIONALE.md)
- [api/wasm.go](api/wasm.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [experimental/checkpoint.go](experimental/checkpoint.go)
- [experimental/close.go](experimental/close.go)
- [experimental/close_test.go](experimental/close_test.go)
- [experimental/memory.go](experimental/memory.go)
- [experimental/wazerotest/wazerotest.go](experimental/wazerotest/wazerotest.go)
- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [internal/engine/interpreter/interpreter.go](internal/engine/interpreter/interpreter.go)
- [internal/engine/interpreter/interpreter_test.go](internal/engine/interpreter/interpreter_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go](internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go)
- [internal/engine/wazevo/backend/regalloc/api.go](internal/engine/wazevo/backend/regalloc/api.go)
- [internal/engine/wazevo/backend/regalloc/api_test.go](internal/engine/wazevo/backend/regalloc/api_test.go)
- [internal/engine/wazevo/backend/regalloc/reg.go](internal/engine/wazevo/backend/regalloc/reg.go)
- [internal/engine/wazevo/backend/regalloc/reg_test.go](internal/engine/wazevo/backend/regalloc/reg_test.go)
- [internal/engine/wazevo/backend/regalloc/regalloc.go](internal/engine/wazevo/backend/regalloc/regalloc.go)
- [internal/engine/wazevo/backend/regalloc/regalloc_test.go](internal/engine/wazevo/backend/regalloc/regalloc_test.go)
- [internal/engine/wazevo/backend/regalloc/regset.go](internal/engine/wazevo/backend/regalloc/regset.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/ssa/basic_block.go](internal/engine/wazevo/ssa/basic_block.go)
- [internal/engine/wazevo/ssa/builder.go](internal/engine/wazevo/ssa/builder.go)
- [internal/engine/wazevo/ssa/builder_test.go](internal/engine/wazevo/ssa/builder_test.go)
- [internal/engine/wazevo/ssa/pass.go](internal/engine/wazevo/ssa/pass.go)
- [internal/engine/wazevo/ssa/pass_blk_layouts.go](internal/engine/wazevo/ssa/pass_blk_layouts.go)
- [internal/engine/wazevo/ssa/pass_blk_layouts_test.go](internal/engine/wazevo/ssa/pass_blk_layouts_test.go)
- [internal/engine/wazevo/ssa/pass_cfg.go](internal/engine/wazevo/ssa/pass_cfg.go)
- [internal/engine/wazevo/ssa/pass_cfg_test.go](internal/engine/wazevo/ssa/pass_cfg_test.go)
- [internal/engine/wazevo/ssa/pass_test.go](internal/engine/wazevo/ssa/pass_test.go)
- [internal/engine/wazevo/ssa/vs.go](internal/engine/wazevo/ssa/vs.go)
- [internal/engine/wazevo/ssa/vs_test.go](internal/engine/wazevo/ssa/vs_test.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/bench/hostfunc_bench_test.go](internal/integration_test/bench/hostfunc_bench_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)
- [internal/integration_test/fuzzcases/fuzzcases_test.go](internal/integration_test/fuzzcases/fuzzcases_test.go)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)
- [internal/wasm/engine.go](internal/wasm/engine.go)
- [internal/wasm/func_validation.go](internal/wasm/func_validation.go)
- [internal/wasm/func_validation_test.go](internal/wasm/func_validation_test.go)
- [internal/wasm/host.go](internal/wasm/host.go)
- [internal/wasm/instruction.go](internal/wasm/instruction.go)
- [internal/wasm/memory.go](internal/wasm/memory.go)
- [internal/wasm/memory_test.go](internal/wasm/memory_test.go)
- [internal/wasm/module.go](internal/wasm/module.go)
- [internal/wasm/module_instance.go](internal/wasm/module_instance.go)
- [internal/wasm/module_instance_test.go](internal/wasm/module_instance_test.go)
- [internal/wasm/module_test.go](internal/wasm/module_test.go)
- [internal/wasm/store.go](internal/wasm/store.go)
- [internal/wasm/store_test.go](internal/wasm/store_test.go)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [sys/clock.go](sys/clock.go)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the **wazero** project. It serves as a technical reference for onboarding engineers to understand how WebAssembly (Wasm) concepts map to Go entities.

## Core Runtime Concepts

The runtime is the central component responsible for managing the state and execution of WebAssembly modules.

### Store
The `Store` is the runtime representation of all instantiated WebAssembly objects (functions, globals, memories, tables). It acts as a registry for modules and manages the type system to ensure safety during indirect calls.
*   **Implementation**: Defined as a struct in [internal/wasm/store.go:35-63]().
*   **Thread Safety**: It is not concurrency-safe; access must be guarded by its internal `sync.RWMutex` [internal/wasm/store.go:62]().
*   **Data Flow**: When a module is instantiated via `Instantiate`, it is added to the `nameToModule` map [internal/wasm/store.go:41]().

### Module vs. ModuleInstance
*   **Module**: A stateless, decoded representation of a WebAssembly binary. It contains sections like `TypeSection`, `FunctionSection`, and `CodeSection`.
    *   **Source**: [internal/wasm/module.go:26-167]()
*   **ModuleInstance**: A stateful, "instantiated" version of a `Module`. It holds actual memory buffers, global values, and a reference to the `Engine` used for execution.
    *   **Source**: [internal/wasm/store.go:72-129]()

### Engine
An abstraction that handles the compilation and execution of WebAssembly functions. wazero provides two implementations: the **Interpreter** and the **Compiler (Wazevo)**.
*   **Interface**: Defined in [internal/wasm/engine.go]().
*   **Lifecycle**: The `Engine` is initialized within a `Store` [internal/wasm/store.go:51]().

### Natural Language to Code Entity Mapping: Runtime
The following diagram maps high-level Wasm concepts to specific Go types and fields in the `internal/wasm` package.

**Diagram: Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wasm Binary"]
        B["Runtime Environment"]
        C["Live Module State"]
    end

    subgraph "Code Entity Space"
        A -->|Decoded into| D["wasm.Module"]
        B -->|Represented by| E["wasm.Store"]
        C -->|Represented by| F["wasm.ModuleInstance"]

        E -->|Manages| F
        F -->|References| D
        F -->|Execution via| G["wasm.ModuleEngine"]
    end
```
**Sources**: [internal/wasm/store.go:35-129](), [internal/wasm/module.go:26-167]()

---

## Execution Engines

### Interpreter
A non-optimizing execution engine that parses Wasm opcodes and executes them in a loop. It is used on platforms where the AOT compiler is not supported.
*   **callEngine**: Holds the operand stack and call frames for a specific execution thread. [internal/engine/interpreter/interpreter.go:170-185]()
*   **Stack**: Uses a `[]uint64` to represent the WebAssembly operand stack [internal/engine/interpreter/interpreter.go:175]().

### Wazevo (Compiler)
wazero's high-performance AOT (Ahead-of-Time) compiler. It translates WebAssembly bytecode into machine code (ARM64 or AMD64).
*   **SSA (Static Single Assignment)**: The intermediate representation used during optimization. [internal/engine/wazevo/ssa/builder.go]()
*   **Backend**: The ISA-specific component (e.g., ARM64) that performs instruction selection and register allocation. [internal/engine/wazevo/backend/compiler.go]()

### Register Allocator (RegAlloc)
The component within Wazevo that maps virtual registers (VRegs) used in SSA to physical hardware registers (RealRegs).
*   **Algorithm**: Implements a variation of Chaitin's algorithm/Linear Scan. [internal/engine/wazevo/backend/regalloc/regalloc.go:5-10]()
*   **VReg**: A virtual register, identified by a `VRegID`. [internal/engine/wazevo/backend/regalloc/regalloc.go:75]()
*   **RealReg**: A physical CPU register. [internal/engine/wazevo/backend/regalloc/regalloc.go:39-49]()

**Diagram: Wazevo Compilation Pipeline**
```mermaid
graph LR
    subgraph "Frontend"
        W["Wasm Bytecode"] -->|"frontend.Lower"| S["SSA IR"]
    end

    subgraph "Middle-end"
        S -->|"ssa.Optimize"| SO["Optimized SSA"]
    end

    subgraph "Backend"
        SO -->|"regalloc.Allocator"| R["Register Allocation"]
        R -->|"machine.Compile"| M["Machine Code"]
    end
```
**Sources**: [internal/engine/wazevo/engine.go:130-143](), [internal/engine/wazevo/backend/regalloc/regalloc.go:21-35]()

---

## System Interface (WASI)

### WASI (WebAssembly System Interface)
A modular system interface for WebAssembly. wazero currently focuses on `snapshot_preview1`.
*   **Implementation**: Found in `imports/wasi_snapshot_preview1/`.
*   **Host Functions**: Functions like `fd_read` or `path_open` that are implemented in Go and exported to the Wasm guest. [imports/wasi_snapshot_preview1/fs.go:118]()

### FSContext
Manages the filesystem state for a `ModuleInstance`, including file descriptors (FDs) and pre-opened directories.
*   **Source**: [internal/sys/fs.go]()
*   **FdPreopen**: The starting index (usually 3) for pre-opened directories [internal/sys/fs.go:29]().

### FileEntry
A mapping between a guest file descriptor and a host file/filesystem.
*   **Source**: [internal/sys/fs.go:35-57]()
*   **Fields**:
    *   `FS`: The underlying `sys.FS` implementation [internal/sys/fs.go:50]().
    *   `File`: The `sys.File` handle [internal/sys/fs.go:53]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CGO-free** | wazero's design goal to avoid dependencies on C code/toolchains. | [RATIONALE.md:3-12]() |
| **Linear Memory** | The raw byte buffer (`[]byte`) accessible by Wasm modules. | [internal/wasm/memory.go]() |
| **Trap** | An immediate termination of execution due to an error (e.g., Out of Bounds). | [internal/wasm/wasmruntime/errors.go]() |
| **Host Function** | A Go function wrapped to be callable by WebAssembly. | [internal/wasm/host.go]() |
| **Signature** | The type definition of a function (params and results). | [api/wasm.go]() |
| **Index** | A 0-based integer used to reference elements in Wasm sections. | [internal/wasm/module.go:51]() |
| **V128** | A 128-bit vector type used for SIMD instructions. | [api/wasm.go]() |

**Sources**: [RATIONALE.md:3-12](), [internal/wasm/module.go:46-51](), [internal/sys/fs.go:14-30]()