<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 3 Core Runtime · fetched 2026-11-17 -->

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

