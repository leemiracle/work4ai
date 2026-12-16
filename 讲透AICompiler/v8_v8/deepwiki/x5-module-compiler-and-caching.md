<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · extra page Module Compiler and Caching · fetched 2026-11-17 -->

# Module Compiler and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base/platform/platform-posix.h](src/base/platform/platform-posix.h)
- [src/base/platform/platform-starboard.cc](src/base/platform/platform-starboard.cc)
- [src/builtins/setup-builtins-internal.cc](src/builtins/setup-builtins-internal.cc)
- [src/codegen/register-configuration.cc](src/codegen/register-configuration.cc)
- [src/common/code-memory-access-inl.h](src/common/code-memory-access-inl.h)
- [src/common/code-memory-access.cc](src/common/code-memory-access.cc)
- [src/common/code-memory-access.h](src/common/code-memory-access.h)
- [src/objects/code.cc](src/objects/code.cc)
- [src/objects/instruction-stream-inl.h](src/objects/instruction-stream-inl.h)
- [src/wasm/jump-table-assembler.cc](src/wasm/jump-table-assembler.cc)
- [src/wasm/jump-table-assembler.h](src/wasm/jump-table-assembler.h)
- [src/wasm/module-compiler.cc](src/wasm/module-compiler.cc)
- [src/wasm/module-compiler.h](src/wasm/module-compiler.h)
- [src/wasm/names-provider.cc](src/wasm/names-provider.cc)
- [src/wasm/wasm-code-manager.cc](src/wasm/wasm-code-manager.cc)
- [src/wasm/wasm-code-manager.h](src/wasm/wasm-code-manager.h)
- [src/wasm/wasm-engine.cc](src/wasm/wasm-engine.cc)
- [src/wasm/wasm-engine.h](src/wasm/wasm-engine.h)
- [src/wasm/wasm-import-wrapper-cache.cc](src/wasm/wasm-import-wrapper-cache.cc)
- [src/wasm/wasm-import-wrapper-cache.h](src/wasm/wasm-import-wrapper-cache.h)
- [src/wasm/wasm-serialization.cc](src/wasm/wasm-serialization.cc)
- [test/cctest/heap/test-concurrent-allocation.cc](test/cctest/heap/test-concurrent-allocation.cc)
- [test/cctest/test-icache.cc](test/cctest/test-icache.cc)
- [test/cctest/wasm/test-jump-table-assembler.cc](test/cctest/wasm/test-jump-table-assembler.cc)
- [test/cctest/wasm/test-wasm-import-wrapper-cache.cc](test/cctest/wasm/test-wasm-import-wrapper-cache.cc)
- [test/mjsunit/regress/wasm/regress-488943662.js](test/mjsunit/regress/wasm/regress-488943662.js)
- [test/mjsunit/wasm/stack-switching.js](test/mjsunit/wasm/stack-switching.js)

</details>



This document covers the WebAssembly compilation orchestration layer in V8: how modules are compiled from wire bytes to native code, how compilation is parallelized across background threads, how compiled modules are deduplicated and cached within a process, how import adapter functions are cached, and how compiled modules are serialized to disk for reuse across process lifetimes.

For the internals of the Liftoff baseline compiler and Turboshaft graph-building interface, see [6.2.1](). For architecture-specific Liftoff assembler backends, see [6.2.3](). For the JavaScript-facing WebAssembly object model (`WasmModuleObject`, `WasmInstanceObject`, etc.), see [6.1](). For the overall WebAssembly support overview, see [6]().

---

## System Overview

The following diagram maps the major components and their code entities:

**Diagram: Major components and their primary code entities**

```mermaid
graph TD
  A["WasmEngine\n(wasm-engine.h)"] --> B["NativeModuleCache\n(wasm-engine.h)"]
  A --> C["WasmImportWrapperCache\n(wasm-import-wrapper-cache.h)"]
  A --> D["WasmCodeManager\n(wasm-code-manager.h)\n[process-wide]"]
  A --> E["AsyncCompileJob\n(module-compiler.h)"]
  A --> F["CompileToNativeModule()\n(module-compiler.cc)"]
  F --> G["NativeModule\n(wasm-code-manager.h)"]
  E --> G
  G --> H["WasmCodeAllocator\n(wasm-code-manager.h)"]
  G --> I["CompilationStateImpl\n(module-compiler.cc)"]
  I --> J["CompilationUnitQueues\n(module-compiler.cc)"]
  G --> K["WasmCode\n(wasm-code-manager.h)"]
  L["NativeModuleSerializer\n(wasm-serialization.cc)"] --> G
```

Sources: [src/wasm/wasm-engine.h:164-420](), [src/wasm/module-compiler.h:52-280](), [src/wasm/wasm-code-manager.h:101-900](), [src/wasm/wasm-import-wrapper-cache.h:44-82](), [src/wasm/wasm-serialization.cc:338-400]()

---

## WasmEngine — The Main Entry Point

`WasmEngine` ([src/wasm/wasm-engine.h:164]()) is the process-wide singleton that provides all top-level WebAssembly operations. It is obtained via `GetWasmEngine()`.

| Method | Description |
|---|---|
| `SyncValidate` | Validates wire bytes without compilation [src/wasm/wasm-engine.cc:544-554]() |
| `SyncCompile` | Synchronous compile: decodes + compiles, blocks caller [src/wasm/wasm-engine.cc:587-630]() |
| `SyncCompileTranslatedAsmJs` | Synchronous compile for asm.js modules [src/wasm/wasm-engine.cc:556-574]() |
| `AsyncCompile` | Begins async compile; result delivered via `CompilationResultResolver` [src/wasm/wasm-engine.cc:632-645]() |
| `SyncInstantiate` | Synchronous instantiation of a compiled module [src/wasm/wasm-engine.cc:754-766]() |
| `AsyncInstantiate` | Async instantiation [src/wasm/wasm-engine.cc:768-780]() |
| `StartStreamingCompilation` | Returns a `StreamingDecoder` for incremental wire byte delivery [src/wasm/wasm-engine.cc:647-664]() |

`WasmEngine` holds:

- `native_module_cache_` — a `NativeModuleCache` instance for deduplication [src/wasm/wasm-engine.h:404]()
- `import_wrapper_cache_` — a `WasmImportWrapperCache` for import adapters [src/wasm/wasm-engine.h:410]()
- `native_modules_` — all live `NativeModule` instances and their associated isolates [src/wasm/wasm-engine.h:414]()
- `async_compile_jobs_` — all active `AsyncCompileJob` instances [src/wasm/wasm-engine.h:418]()

Sources: [src/wasm/wasm-engine.h:164-420](), [src/wasm/wasm-engine.cc:540-780]()

---

## Compilation Pipeline

There are two main compilation paths: synchronous and asynchronous.

**Diagram: Synchronous vs. Asynchronous compilation paths**

```mermaid
flowchart TD
  A["WasmEngine::SyncCompile()"] --> B["DecodeWasmModule()"]
  B --> C["CompileToNativeModule()\n(module-compiler.cc)"]
  C --> D["NativeModule created"]
  D --> E["CompilationStateImpl::InitCompileJob()"]
  E --> F["Background: baseline_compile_job_\n+ top_tier_compile_job_"]
  F --> G["WasmCode published\nto NativeModule"]

  H["WasmEngine::AsyncCompile()"] --> I["AsyncCompileJob created"]
  I --> J["Step: DecodeModule\n(background)"]
  J --> K["Step: PrepareNativeModule\n(background)"]
  K --> L{"NativeModuleCache hit?"}
  L -- "yes" --> M["Step: FinishCompilation\n(foreground)"]
  L -- "no" --> N["CompileToNativeModule()"]
  N --> M
  M --> O["resolver->OnCompilationSucceeded()"]
```

Sources: [src/wasm/wasm-engine.cc:587-750](), [src/wasm/module-compiler.h:110-280](), [src/wasm/module-compiler.cc:982-1200]()

### CompileToNativeModule

`CompileToNativeModule` ([src/wasm/module-compiler.cc:982-1088]()) is the central synchronous compilation function used by both `SyncCompile` and the async path's `PrepareNativeModule` step. It:

1. Allocates a `NativeModule` via `WasmCodeManager` [src/wasm/module-compiler.cc:1009-1014]()
2. Creates a `CompilationStateImpl` for the module [src/wasm/module-compiler.cc:1021-1022]()
3. Initializes compilation units based on per-function `CompileStrategy` [src/wasm/module-compiler.cc:1042-1050]()
4. Commits units to `CompilationUnitQueues` to trigger background work [src/wasm/module-compiler.cc:1052-1065]()
5. Waits for baseline compilation to finish before returning [src/wasm/module-compiler.cc:1082-1083]()

### AsyncCompileJob Steps

`AsyncCompileJob` ([src/wasm/module-compiler.h:110-280]()) decomposes compilation into sequential steps:

| Step class | Thread | Action |
|---|---|---|
| `DecodeModule` | Background | Decodes wire bytes into a `WasmModule` [src/wasm/module-compiler.cc:1785-1815]() |
| `PrepareNativeModule` | Background | Checks cache; allocates `NativeModule`; starts background compilation [src/wasm/module-compiler.cc:1830-1890]() |
| `FinishCompilation` | Foreground | Finalizes `WasmModuleObject`; resolves promise [src/wasm/module-compiler.cc:1940-1970]() |
| `Fail` | Foreground | Rejects promise with error [src/wasm/module-compiler.cc:1975-1995]() |

### Compilation Strategies and Tiers

Each function in a module has a `CompileStrategy` ([src/wasm/module-compiler.cc:62-74]()):

| Strategy | Meaning |
|---|---|
| `kLazy` | Compile on first use [src/wasm/module-compiler.cc:63-68]() |
| `kEager` (default) | Compile before execution [src/wasm/module-compiler.cc:69-71]() |

There are two compilation tiers:

| Tier | Compiler | `CompilationTier` value |
|---|---|---|
| Baseline | Liftoff | `kBaseline` [src/wasm/module-compiler.cc:97]() |
| Top tier | Turbofan/Turboshaft | `kTopTier` [src/wasm/module-compiler.cc:97]() |

Sources: [src/wasm/module-compiler.cc:62-97](), [src/wasm/module-compiler.h:52-96]()

---

## CompilationStateImpl and Compilation Unit Queues

`CompilationStateImpl` ([src/wasm/module-compiler.cc:562-826]()) is the implementation behind the `CompilationState` interface. It owns all compilation progress for a single `NativeModule`.

**Key fields:**

| Field | Type | Role |
|---|---|---|
| `compilation_progress_` | `OwnedVector<uint8_t>` | Per-function byte encoding required/reached tiers [src/wasm/module-compiler.cc:821]() |
| `compilation_unit_queues_` | `CompilationUnitQueues` | Work-stealing queue set [src/wasm/module-compiler.cc:814]() |
| `baseline_compile_job_` | `unique_ptr<JobHandle>` | Platform job for baseline tier [src/wasm/module-compiler.cc:817]() |
| `top_tier_compile_job_` | `unique_ptr<JobHandle>` | Platform job for top tier [src/wasm/module-compiler.cc:818]() |

### CompilationUnitQueues

`CompilationUnitQueues` ([src/wasm/module-compiler.cc:102-548]()) is a set of work-stealing per-task queues. Each background compile task owns one `QueueImpl` and steals from others when its queue is empty.

**Diagram: CompilationUnitQueues data structures**

```mermaid
graph TD
  CUQ["CompilationUnitQueues"] --> QI0["QueueImpl[0]\n(mutex, units[kBaseline], units[kTopTier],\ntop_tier_priority_units)"]
  CUQ --> QI1["QueueImpl[1]"]
  CUQ --> QIN["QueueImpl[N]"]
  CUQ --> BUQ["BigUnitsQueue\n(priority_queue<BigUnit>,\nhas_units[kNumTiers])"]
  CUQ --> TTC["top_tier_compiled_[]\n(atomic<bool> per declared func)"]
  CUQ --> NU["num_units_[kNumTiers]\n(atomic<size_t>)"]
```

Key behaviors:
- **Large functions** (body > `kBigUnitsLimit` = 4096 bytes) go into `BigUnitsQueue`, a max-heap ordered by function size [src/wasm/module-compiler.cc:362-378]().
- **`top_tier_compiled_[]`** tracks whether top-tier compilation has been dispatched per function [src/wasm/module-compiler.cc:123]().
- **`publish_limit`** controls how often background threads publish completed code to avoid contention [src/wasm/module-compiler.cc:160-168]().

Sources: [src/wasm/module-compiler.cc:102-548]()

---

## NativeModule and WasmCode

### NativeModule

`NativeModule` ([src/wasm/wasm-code-manager.h]()) is the per-module container for all compiled code. It owns the jump table, a `WasmCode*` table per declared function, and the `CompilationState`.

`WasmCodeAllocator` ([src/wasm/wasm-code-manager.cc:652-671]()) maintains a `DisjointAllocationPool` of free virtual memory regions. `DisjointAllocationPool` ([src/wasm/wasm-code-manager.cc:87-178]()) manages non-overlapping memory regions.

### WasmCode

`WasmCode` ([src/wasm/wasm-code-manager.h:101-540]()) represents a single compiled function or stub. It is kept at ≤ 128 bytes [src/wasm/wasm-code-manager.cc:84]().

**Diagram: WasmCode memory layout (conceptual)**

```mermaid
graph LR
  WC["WasmCode"] --> INS["instructions_\n(uint8_t*, machine code)"]
  WC --> MD["meta_data_\n(unique_ptr<uint8_t[]>)"]
  MD --> PI["protected_instructions_data\n[protected_instructions_size_]"]
  MD --> RI["reloc_info\n[reloc_info_size_]"]
  MD --> SP["source_positions\n[source_positions_size_]"]
  WC --> FL["flags_\n(Kind | ExecutionTier | ForDebugging)"]
  WC --> RC["ref_count_bitfield_\n(count + kIsDyingMask)"]
```

**`WasmCode::Kind` values ([src/wasm/wasm-code-manager.h:103-112]()):**
- `kWasmFunction`: Regular Wasm function body
- `kWasmToCapiWrapper`: Wasm → C API call adapter
- `kWasmToJsWrapper`: Wasm → JavaScript call adapter
- `kWasmStackEntryWrapper`: Wrapper for stack entry [src/wasm/wasm-code-manager.h:107]()
- `kInterpreterEntry`: Interpreter entry point (if `V8_ENABLE_DRUMBRAKE` is enabled) [src/wasm/wasm-code-manager.h:108-110]()
- `kJumpTable`: Jump table slot

Sources: [src/wasm/wasm-code-manager.h:101-540](), [src/wasm/wasm-code-manager.cc:84-178]()

---

## NativeModuleCache

`NativeModuleCache` ([src/wasm/wasm-engine.h:75-160]()) deduplicates compiled modules within a process. It is keyed on `(prefix_hash, CompileTimeImports, wire_bytes)`.

**Diagram: NativeModuleCache lookup and insertion flow**

```mermaid
flowchart TD
  A["MaybeGetNativeModule(wire_bytes, compile_imports)"] --> B["Compute PrefixHash(wire_bytes)"]
  B --> C{"Key in map_?"}
  C -- "no" --> D["Insert nullopt\n(signals 'in progress')"]
  D --> E["Return nullptr\n(caller compiles)"]
  C -- "yes, nullopt" --> F["cache_cv_.Wait()\n(another thread compiling)"]
  F --> C
  C -- "yes, weak_ptr" --> G{"weak_ptr.lock()?"}
  G -- "alive" --> H["Return shared_ptr\n(cache hit)"]
  G -- "expired" --> F
```

`PrefixHash` ([src/wasm/wasm-engine.cc:413-432]()) hashes module sections up to the code section header to avoid streaming compilation of cached modules.

Sources: [src/wasm/wasm-engine.h:75-160](), [src/wasm/wasm-engine.cc:296-432]()

---

## WasmImportWrapperCache

`WasmImportWrapperCache` ([src/wasm/wasm-import-wrapper-cache.h:44-82]()) caches compiled adapter functions that bridge Wasm call conventions to JavaScript or C API conventions.

`WasmImportWrapperCache::Get` ([src/wasm/wasm-import-wrapper-cache.cc:62-93]()):
1. Checks `entry_map_` for an existing `WasmWrapperHandle`.
2. Checks if the wrapper can be served by a builtin via `BuiltinForWrapper` [src/wasm/wasm-import-wrapper-cache.cc:47-60]().
3. If no builtin applies, calls `CompileWrapper` [src/wasm/wasm-import-wrapper-cache.cc:124-152]().
4. Registers the result in `entry_map_` as a `weak_ptr<WasmWrapperHandle>`.

`WasmWrapperHandle` ([src/wasm/wasm-import-wrapper-cache.cc:23-45]()) manages a `WasmCodePointerTable` entry for CFI validation.

Sources: [src/wasm/wasm-import-wrapper-cache.h:44-82](), [src/wasm/wasm-import-wrapper-cache.cc:23-152]()

---

## WasmSerialization

Module serialization allows a compiled `NativeModule` to be persisted and later deserialized.

### Serialization Format

`NativeModuleSerializer` ([src/wasm/wasm-serialization.cc:338-365]()) writes:
1. **Header**: Magic number, V8 version hash, CPU features, flag hash, and enabled features [src/wasm/wasm-serialization.cc:137-150]().
2. **Code table**: One entry per declared function with a kind byte (`kLazyFunction`, `kEagerFunction`, `kTurboFanFunction`) [src/wasm/wasm-serialization.cc:29-31]().
3. **Function Data**: Instruction bytes, relocation info, and metadata (safepoints, handlers, etc.) [src/wasm/wasm-serialization.cc:338-400]().

External references in relocation info are replaced with integer tags from an `ExternalReferenceList` to ensure portability across process restarts [src/wasm/wasm-serialization.cc:271-331]().

Sources: [src/wasm/wasm-serialization.cc:29-150](), [src/wasm/wasm-serialization.cc:271-400]()

---

## JumpTableAssembler

`JumpTableAssembler` ([src/wasm/jump-table-assembler.h]()) is used to generate and patch jump tables for redirection of indirect calls and lazy compilation.

- `GenerateLazyCompileTable`: Emits slots that push a function index and jump to the `wasm_compile_lazy` target [src/wasm/jump-table-assembler.cc:15-31]().
- `EmitJumpSlot`: Emits an atomic near-jump displacement [src/wasm/jump-table-assembler.cc:116-140]().
- `PatchFarJumpSlot`: Atomically updates a 64-bit target address in a far-jump slot [src/wasm/jump-table-assembler.cc:154-163]().

Sources: [src/wasm/jump-table-assembler.cc:15-163]()

---

