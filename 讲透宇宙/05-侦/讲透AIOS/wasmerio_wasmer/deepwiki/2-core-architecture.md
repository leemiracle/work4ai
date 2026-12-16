<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 2 Core Architecture · fetched 2026-11-16 -->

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

