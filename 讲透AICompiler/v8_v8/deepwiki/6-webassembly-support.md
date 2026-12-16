<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 6 WebAssembly Support · fetched 2026-11-17 -->

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/js-to-wasm.tq](src/builtins/js-to-wasm.tq)
- [src/builtins/setup-builtins-internal.cc](src/builtins/setup-builtins-internal.cc)
- [src/builtins/wasm-to-js.tq](src/builtins/wasm-to-js.tq)
- [src/builtins/wasm.tq](src/builtins/wasm.tq)
- [src/common/code-memory-access-inl.h](src/common/code-memory-access-inl.h)
- [src/common/code-memory-access.cc](src/common/code-memory-access.cc)
- [src/common/code-memory-access.h](src/common/code-memory-access.h)
- [src/compiler/turboshaft/builtin-call-descriptors.h](src/compiler/turboshaft/builtin-call-descriptors.h)
- [src/objects/code.cc](src/objects/code.cc)
- [src/objects/instruction-stream-inl.h](src/objects/instruction-stream-inl.h)
- [src/runtime/runtime-wasm.cc](src/runtime/runtime-wasm.cc)
- [src/runtime/runtime.h](src/runtime/runtime.h)
- [src/wasm/c-api.cc](src/wasm/c-api.cc)
- [src/wasm/module-compiler.cc](src/wasm/module-compiler.cc)
- [src/wasm/module-compiler.h](src/wasm/module-compiler.h)
- [src/wasm/module-decoder-impl.h](src/wasm/module-decoder-impl.h)
- [src/wasm/module-decoder.cc](src/wasm/module-decoder.cc)
- [src/wasm/module-decoder.h](src/wasm/module-decoder.h)
- [src/wasm/module-instantiate.cc](src/wasm/module-instantiate.cc)
- [src/wasm/names-provider.cc](src/wasm/names-provider.cc)
- [src/wasm/wasm-builtin-list.h](src/wasm/wasm-builtin-list.h)
- [src/wasm/wasm-code-manager.cc](src/wasm/wasm-code-manager.cc)
- [src/wasm/wasm-code-manager.h](src/wasm/wasm-code-manager.h)
- [src/wasm/wasm-constants.h](src/wasm/wasm-constants.h)
- [src/wasm/wasm-engine.cc](src/wasm/wasm-engine.cc)
- [src/wasm/wasm-engine.h](src/wasm/wasm-engine.h)
- [src/wasm/wasm-feature-flags.h](src/wasm/wasm-feature-flags.h)
- [src/wasm/wasm-features.h](src/wasm/wasm-features.h)
- [src/wasm/wasm-import-wrapper-cache.cc](src/wasm/wasm-import-wrapper-cache.cc)
- [src/wasm/wasm-import-wrapper-cache.h](src/wasm/wasm-import-wrapper-cache.h)
- [src/wasm/wasm-js.cc](src/wasm/wasm-js.cc)
- [src/wasm/wasm-module.cc](src/wasm/wasm-module.cc)
- [src/wasm/wasm-module.h](src/wasm/wasm-module.h)
- [src/wasm/wasm-objects-inl.h](src/wasm/wasm-objects-inl.h)
- [src/wasm/wasm-objects.cc](src/wasm/wasm-objects.cc)
- [src/wasm/wasm-objects.h](src/wasm/wasm-objects.h)
- [src/wasm/wasm-objects.tq](src/wasm/wasm-objects.tq)
- [src/wasm/wasm-serialization.cc](src/wasm/wasm-serialization.cc)
- [test/cctest/heap/test-concurrent-allocation.cc](test/cctest/heap/test-concurrent-allocation.cc)
- [test/cctest/wasm/test-wasm-import-wrapper-cache.cc](test/cctest/wasm/test-wasm-import-wrapper-cache.cc)
- [test/mjsunit/regress/wasm/regress-484499097.js](test/mjsunit/regress/wasm/regress-484499097.js)
- [test/mjsunit/regress/wasm/regress-488943662.js](test/mjsunit/regress/wasm/regress-488943662.js)
- [test/mjsunit/wasm/stack-switching.js](test/mjsunit/wasm/stack-switching.js)
- [test/mjsunit/wasm/wasm-to-js-i32-cond.js](test/mjsunit/wasm/wasm-to-js-i32-cond.js)
- [test/unittests/wasm/module-decoder-unittest.cc](test/unittests/wasm/module-decoder-unittest.cc)

</details>





## Purpose and Scope

This page provides an overview of V8's WebAssembly implementation, covering the core architecture, object model, compilation pipeline, runtime execution, SIMD optimizations, and the interpreter. WebAssembly in V8 is a first-class compilation target that runs alongside JavaScript with its own optimized execution path.

This page covers the subsystems at a high level. For detailed information on specific areas:

| Page | Title | Key Symbols |
|------|-------|-------------|
| Page 6.1 | [WebAssembly Object Model](#6.1) | `WasmModuleObject`, `WasmTrustedInstanceData`, `WasmDispatchTable` |
| Page 6.2 | [WebAssembly Compilation Pipeline](#6.2) | `NativeModule`, `WasmCode`, `CompilationStateImpl` |
| Page 6.2.1 | [Liftoff and Turboshaft Graph Building](#6.2.1) | `LiftoffCompiler`, `TurboshaftGraphBuildingInterface` |
| Page 6.2.2 | [Module Compiler and Caching](#6.2.2) | `WasmEngine`, `WasmCodeManager`, `WasmImportWrapperCache` |
| Page 6.2.3 | [Liftoff Assembler Backends](#6.2.3) | `LiftoffAssembler` per-architecture implementations |
| Page 6.3 | [WebAssembly SIMD](#6.3) | `WasmRevecReducer`, `PackNode`, `ShufflePackNode` |
| Page 6.4 | [WebAssembly Interpreter and Fuzzing](#6.4) | `WasmInterpreterRuntime`, fuzzing infrastructure |

Sources: [src/wasm/wasm-objects.h:1-100](), [src/wasm/wasm-engine.h:1-50]()

---

## Architecture Overview

V8's WebAssembly implementation consists of several major subsystems that work together to compile, instantiate, and execute WebAssembly modules. The architecture is designed to operate independently from JavaScript compilation while sharing common infrastructure.

### WebAssembly Component Map

**Key classes and their source files:**

| Class / Symbol | File | Role |
|----------------|------|------|
| `WasmEngine` | `src/wasm/wasm-engine.h` | Process-wide singleton managing all Wasm compilation [src/wasm/wasm-engine.h:51-100]() |
| `NativeModule` | `src/wasm/wasm-code-manager.h` | Compiled code for one module, shared across instances [src/wasm/wasm-code-manager.h:380-450]() |
| `WasmCode` | `src/wasm/wasm-code-manager.h` | A single compiled Wasm function or wrapper [src/wasm/wasm-code-manager.h:100-150]() |
| `WasmCodeManager` | `src/wasm/wasm-code-manager.h` | Manages executable memory for Wasm code [src/wasm/wasm-code-manager.h:544-600]() |
| `WasmModuleObject` | `src/wasm/wasm-objects.h` | JS-visible compiled module [src/wasm/wasm-objects.h:145-185]() |
| `WasmTrustedInstanceData` | `src/wasm/wasm-objects.h` | Trusted runtime state (memory, tables, globals) [src/wasm/wasm-objects.h:63]() |
| `WasmDispatchTable` | `src/wasm/wasm-objects.h` | Indirect call dispatch table [src/wasm/wasm-objects.h:59]() |
| `WasmImportWrapperCache` | `src/wasm/wasm-import-wrapper-cache.h` | Cache of compiled JS↔Wasm wrappers [src/wasm/wasm-import-wrapper-cache.h:20-50]() |
| `CompilationStateImpl` | `src/wasm/module-compiler.cc` | Per-`NativeModule` compilation progress tracker [src/wasm/module-compiler.cc:76]() |
| `CompilationUnitQueues` | `src/wasm/module-compiler.cc` | Work-stealing queues for background compilation [src/wasm/module-compiler.cc:102-132]() |

**Runtime support functions in `src/runtime/runtime-wasm.cc`:**

| Runtime Function | Trigger |
|-----------------|---------|
| `Runtime_WasmMemoryGrow` | `memory.grow` instruction [src/runtime/runtime-wasm.cc:146-164]() |
| `Runtime_TrapHandlerThrowWasmError` | Hardware trap signal from guard regions [src/runtime/runtime-wasm.cc:166-182]() |
| `Runtime_WasmJSToWasmObject` | Type checking JS values against Wasm types [src/runtime/runtime-wasm.cc:125-144]() |

**Component Relationships:**

Title: WebAssembly System Architecture
```mermaid
graph TB
    subgraph "API Layer"
        JSAPI["WebAssembly JS API<br/>(src/wasm/wasm-js.cc)"]
        CAPI["Wasm C API<br/>(src/wasm/c-api.cc)"]
    end

    subgraph "Engine and Compilation"
        ENGINE["WasmEngine<br/>(src/wasm/wasm-engine.h)"]
        COMPSTATE["CompilationStateImpl<br/>(src/wasm/module-compiler.cc)"]
        QUEUES["CompilationUnitQueues<br/>(src/wasm/module-compiler.cc)"]
        LIFTOFF["LiftoffCompiler<br/>(baseline tier)"]
        TURBOSHAFT["TurboshaftGraphBuildingInterface<br/>(optimizing tier)"]
        DRUMBRAKE["WasmInterpreterRuntime<br/>(src/wasm/interpreter/wasm-interpreter-runtime.h)"]
    end

    subgraph "Module Objects"
        MODULE["WasmModuleObject<br/>Line: 145"]
        NATIVE["NativeModule<br/>(src/wasm/wasm-code-manager.h)"]
        WCODE["WasmCode<br/>(executable)"]
    end

    subgraph "Instance Objects"
        TRUSTED["WasmTrustedInstanceData<br/>(src/wasm/wasm-objects.h)"]
        MEMORY["WasmMemoryObject"]
        TABLE["WasmTableObject"]
        DISPATCH["WasmDispatchTable"]
    end

    subgraph "Code Management"
        CODEMGR["WasmCodeManager<br/>(src/wasm/wasm-code-manager.h)"]
        IMPORTCACHE["WasmImportWrapperCache"]
    end

    JSAPI --> ENGINE
    CAPI --> ENGINE
    ENGINE --> COMPSTATE
    COMPSTATE --> QUEUES
    QUEUES --> LIFTOFF
    QUEUES --> TURBOSHAFT
    QUEUES --> DRUMBRAKE

    ENGINE --> MODULE
    MODULE --> NATIVE
    NATIVE --> WCODE
    LIFTOFF --> WCODE
    TURBOSHAFT --> WCODE
    WCODE --> CODEMGR

    MODULE --> TRUSTED
    TRUSTED --> MEMORY
    TRUSTED --> TABLE
    TABLE --> DISPATCH
    CODEMGR --> IMPORTCACHE
```

Sources: [src/wasm/wasm-engine.h:5-50](), [src/wasm/wasm-objects.h:58-206](), [src/wasm/wasm-code-manager.h:5-150](), [src/wasm/module-compiler.cc:79-102](), [src/runtime/runtime-wasm.cc:146-164]()

---

## Core Components

### WasmEngine

The `WasmEngine` is a process-global singleton that manages all WebAssembly compilation and execution across all isolates. It coordinates compilation jobs, manages native modules, and handles the cleanup of orphaned global handles during isolate shutdown [src/wasm/wasm-engine.cc:87-120]().

**Key Responsibilities:**
- Managing the lifetime of `NativeModule` instances [src/wasm/wasm-engine.cc:150-153]()
- Coordinating background compilation tasks via `CompilationStateImpl` [src/wasm/module-compiler.cc:76]()
- Providing code logging and profiling infrastructure via `LogCodesTask` [src/wasm/wasm-engine.cc:158-171]()

Sources: [src/wasm/wasm-engine.cc:5-153](), [src/wasm/wasm-engine.h:5-200]()

### NativeModule

A `NativeModule` represents the compiled code for a WebAssembly module. It is shared across all instances of the same module and contains the actual machine code generated by the compilers.

**Key Components:**
- Code space allocation and management via `DisjointAllocationPool` [src/wasm/wasm-code-manager.cc:87-140]()
- Metadata management for the module's functions [src/wasm/wasm-objects.cc:124-129]()
- Reference to the underlying `WasmModule` metadata [src/wasm/wasm-objects.cc:162]()

Sources: [src/wasm/wasm-code-manager.h:200-400](), [src/wasm/wasm-code-manager.cc:5-140](), [src/wasm/wasm-objects.cc:114-135]()

### WasmCode

`WasmCode` represents a single compiled WebAssembly function. It contains the machine code, metadata, and links to runtime information needed for execution.

**Key Attributes:**
- Metadata offsets for `constant_pool` [src/wasm/wasm-code-manager.cc:180-187]() and `handler_table` [src/wasm/wasm-code-manager.cc:189-191]()
- Integration with hardware trap handlers for OOB memory access [src/runtime/runtime-wasm.cc:178-180]()

Sources: [src/wasm/wasm-code-manager.h:100-300](), [src/wasm/wasm-code-manager.cc:180-280]()

---

## Object Model Overview

V8's WebAssembly object model consists of several key objects that represent different aspects of a WebAssembly module's lifecycle and runtime state.

### Primary Object Types

Title: Wasm Code Entity Space Mapping
```mermaid
graph TB
    subgraph "Heap Objects (src/wasm/wasm-objects.h)"
        MODULE["WasmModuleObject<br/>Line: 145"]
        TABLE["WasmTableObject<br/>Line: 194"]
        MEMORY["WasmMemoryObject<br/>Line: 206"]
    end
    
    subgraph "Trusted Objects (src/wasm/wasm-objects.h)"
        TRUSTED["WasmTrustedInstanceData<br/>Line: 63"]
        DISPATCH["WasmDispatchTable<br/>Line: 59"]
    end
    
    subgraph "C++ Management (src/wasm/wasm-code-manager.h)"
        NATIVE["NativeModule<br/>Line: 380"]
        WCODE["WasmCode<br/>Line: 100"]
    end
    
    MODULE -- "managed_native_module" --> NATIVE
    NATIVE -- "owns" --> WCODE
    TRUSTED -- "memory_object" --> MEMORY
    TRUSTED -- "dispatch_table" --> DISPATCH
    TABLE -- "uses" --> TRUSTED
```

Sources: [src/wasm/wasm-objects.h:58-206](), [src/wasm/wasm-objects.cc:114-135]()

### Key Object Relationships

| Object | Purpose | Location |
|--------|---------|----------|
| `WasmModuleObject` | Represents a compiled WebAssembly module [src/wasm/wasm-objects.h:145]() | JS Heap |
| `WasmTrustedInstanceData` | Trusted runtime state (memory, tables, globals) [src/wasm/wasm-objects.h:63]() | Trusted Heap |
| `WasmMemoryObject` | Linear memory wrapper [src/wasm/wasm-objects.h:206]() | JS Heap |
| `WasmTableObject` | Function reference table [src/wasm/wasm-objects.h:194]() | JS Heap |
| `WasmDispatchTable` | Optimized indirect call dispatch [src/wasm/wasm-objects.h:59]() | Trusted Heap |

For detailed information about these objects and their lifecycle, see [WebAssembly Object Model](#6.1).

Sources: [src/wasm/wasm-objects.h:1-400](), [src/wasm/wasm-objects.cc:5-300]()

---

## Compilation Pipeline Overview

WebAssembly modules in V8 go through a tiered compilation pipeline designed to balance fast startup with optimal runtime performance.

### Compilation Stages

V8 uses a tiered compilation strategy for WebAssembly, controlled by `CompileStrategy` [src/wasm/module-compiler.cc:62-74]() and `CompilationTier` [src/wasm/module-compiler.cc:97]() enums:

| Tier | Class | Strategy |
|------|-------|----------|
| Baseline | `LiftoffCompiler` | Fast single-pass code generation; functions start here |
| Optimizing | `TurboshaftGraphBuildingInterface` | Full IR-based optimizer; applied to hot functions |
| Interpreter | `WasmInterpreterRuntime` (DrumBrake) | JIT-less execution; enabled by `v8_flags.wasm_jitless` [src/runtime/runtime-wasm.cc:97]() |

For detailed information about compilation stages, see [WebAssembly Compilation Pipeline](#6.2). For architecture-specific Liftoff assembler backends, see [Liftoff Assembler Backends](#6.2.3).

Sources: [src/wasm/module-compiler.cc:62-102](), [src/runtime/runtime-wasm.cc:96-102](), [src/wasm/module-compiler.h:5-50]()

---

## JavaScript Integration

WebAssembly modules interact with JavaScript through a well-defined API surface implemented in `src/wasm/wasm-js.cc`.

### Import and Export Bridges

WebAssembly functions can call JavaScript and vice versa through wrapper functions:

**Exports (Wasm → JS):**
- `WasmExportedFunction`: JavaScript-callable wrapper around a Wasm function [src/wasm/wasm-objects.h:61]().
- Handled by `WasmModuleObject::ExtractUtf8StringFromModuleBytes` for name resolution [src/wasm/wasm-objects.cc:137-156]().

**Imports (JS → Wasm):**
- `ImportedFunctionEntry`: Manages entries for imported functions [src/wasm/wasm-objects.h:105]().
- Can be initialized as Wasm-to-Wasm [src/wasm/wasm-objects.h:111]() or Wasm-to-Wrapper [src/wasm/wasm-objects.h:123]().
- `WasmImportWrapperCache`: Caches compiled wrapper code [src/wasm/wasm-import-wrapper-cache.h:20]().

Sources: [src/wasm/wasm-objects.h:60-140](), [src/wasm/wasm-import-wrapper-cache.h:20-50](), [src/wasm/module-instantiate.cc:155-180]()

---

## Memory Management

### Linear Memory

WebAssembly linear memory is represented as a `WasmMemoryObject` [src/wasm/wasm-objects.h:206]().

**Growth Mechanism:**
- Handled by `Runtime_WasmMemoryGrow` [src/runtime/runtime-wasm.cc:146-164]().
- Calls `WasmMemoryObject::Grow` [src/runtime/runtime-wasm.cc:158]() to expand the backing store.

Sources: [src/runtime/runtime-wasm.cc:146-164](), [src/wasm/wasm-objects.h:206-210]()

### Code Space Management

Compiled WebAssembly code is managed by `WasmCodeManager` [src/wasm/wasm-code-manager.h:544]():
- `DisjointAllocationPool` [src/wasm/wasm-code-manager.cc:87-140]() maintains free regions for code allocation.
- Merges adjacent free regions to prevent fragmentation [src/wasm/wasm-code-manager.cc:97-112]().

Sources: [src/wasm/wasm-code-manager.cc:5-140](), [src/wasm/wasm-code-manager.h:540-600]()

---

## WebAssembly Interpreter (DrumBrake)

V8 includes an optional WebAssembly interpreter called **DrumBrake**, enabled via `V8_ENABLE_DRUMBRAKE` [src/wasm/wasm-objects.cc:48-51]().

DrumBrake executes Wasm bytecode directly without JIT compilation. It is used for platforms where JIT is restricted and for debugging.
- `WasmInterpreterThread::SetRuntimeLastWasmError` [src/runtime/runtime-wasm.cc:100]() tracks errors during jitless execution.
- Integrated into `WasmModuleObject` and `WasmTrustedInstanceData` for runtime support [src/wasm/wasm-objects.cc:48-51]().

For detailed information, see [WebAssembly Interpreter and Fuzzing](#6.4).

Sources: [src/wasm/wasm-objects.cc:48-51](), [src/runtime/runtime-wasm.cc:40-43](), [src/runtime/runtime-wasm.cc:96-102]()

---

## SIMD Support

V8 implements WebAssembly SIMD (128-bit) as part of the standard compilation pipeline. On x64 platforms with AVX2 support, V8 applies optimizations such as revectorization to widen 128-bit operations.

For detailed information about SIMD optimizations and the `wasm-revec-reducer`, see [WebAssembly SIMD](#6.3).

Sources: [src/wasm/wasm-engine.h:5-50]()

---

