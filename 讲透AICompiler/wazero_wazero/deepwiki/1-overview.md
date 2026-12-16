<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 1 Overview · fetched 2026-11-17 -->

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

