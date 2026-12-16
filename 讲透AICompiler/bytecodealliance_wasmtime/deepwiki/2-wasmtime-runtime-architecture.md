<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 2 Wasmtime Runtime Architecture · fetched 2026-11-17 -->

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

