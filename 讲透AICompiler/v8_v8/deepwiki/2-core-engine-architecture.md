<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 2 Core Engine Architecture · fetched 2026-11-17 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/v8-callbacks.h](include/v8-callbacks.h)
- [include/v8-isolate.h](include/v8-isolate.h)
- [src/api/api.cc](src/api/api.cc)
- [src/base/DEPS](src/base/DEPS)
- [src/base/algorithm.h](src/base/algorithm.h)
- [src/base/bits.h](src/base/bits.h)
- [src/base/memcopy.h](src/base/memcopy.h)
- [src/builtins/builtins-definitions.h](src/builtins/builtins-definitions.h)
- [src/codegen/external-reference.cc](src/codegen/external-reference.cc)
- [src/codegen/external-reference.h](src/codegen/external-reference.h)
- [src/codegen/interface-descriptors-inl.h](src/codegen/interface-descriptors-inl.h)
- [src/codegen/interface-descriptors.h](src/codegen/interface-descriptors.h)
- [src/compiler/access-builder.cc](src/compiler/access-builder.cc)
- [src/compiler/access-builder.h](src/compiler/access-builder.h)
- [src/compiler/turboshaft/int64-lowering-reducer.h](src/compiler/turboshaft/int64-lowering-reducer.h)
- [src/compiler/turboshaft/load-store-simplification-reducer.h](src/compiler/turboshaft/load-store-simplification-reducer.h)
- [src/debug/debug-frames.cc](src/debug/debug-frames.cc)
- [src/debug/debug-stack-trace-iterator.cc](src/debug/debug-stack-trace-iterator.cc)
- [src/diagnostics/objects-debug.cc](src/diagnostics/objects-debug.cc)
- [src/diagnostics/objects-printer.cc](src/diagnostics/objects-printer.cc)
- [src/execution/isolate.cc](src/execution/isolate.cc)
- [src/execution/isolate.h](src/execution/isolate.h)
- [src/heap/factory.cc](src/heap/factory.cc)
- [src/heap/factory.h](src/heap/factory.h)
- [src/heap/heap-visitor.h](src/heap/heap-visitor.h)
- [src/heap/setup-heap-internal.cc](src/heap/setup-heap-internal.cc)
- [src/init/bootstrapper.cc](src/init/bootstrapper.cc)
- [src/objects/hash-table-inl.h](src/objects/hash-table-inl.h)
- [src/objects/hash-table.h](src/objects/hash-table.h)
- [src/objects/heap-object.h](src/objects/heap-object.h)
- [src/objects/js-objects.cc](src/objects/js-objects.cc)
- [src/objects/map-inl.h](src/objects/map-inl.h)
- [src/objects/map.cc](src/objects/map.cc)
- [src/objects/map.h](src/objects/map.h)
- [src/objects/object-list-macros.h](src/objects/object-list-macros.h)
- [src/objects/objects-body-descriptors-inl.h](src/objects/objects-body-descriptors-inl.h)
- [src/objects/objects-inl.h](src/objects/objects-inl.h)
- [src/objects/objects.cc](src/objects/objects.cc)
- [src/objects/objects.h](src/objects/objects.h)
- [src/roots/roots.h](src/roots/roots.h)
- [src/utils/memcopy.h](src/utils/memcopy.h)
- [src/utils/utils.cc](src/utils/utils.cc)
- [src/utils/utils.h](src/utils/utils.h)
- [src/wasm/wasm-features.cc](src/wasm/wasm-features.cc)
- [src/zone/zone-list-inl.h](src/zone/zone-list-inl.h)
- [test/cctest/test-api.cc](test/cctest/test-api.cc)
- [test/cctest/test-serialize.cc](test/cctest/test-serialize.cc)
- [test/mjsunit/load-store-address-hoisting.js](test/mjsunit/load-store-address-hoisting.js)
- [test/unittests/api/gc-callbacks-unittest.cc](test/unittests/api/gc-callbacks-unittest.cc)
- [test/unittests/compiler/turboshaft/load-store-address-hoisting-unittest.cc](test/unittests/compiler/turboshaft/load-store-address-hoisting-unittest.cc)
- [test/unittests/utils/utils-unittest.cc](test/unittests/utils/utils-unittest.cc)

</details>



## Purpose and Scope

This page provides an architectural overview of V8's core runtime: the `Isolate` (the engine instance), `Context` (the sandboxed execution environment), the tagged-pointer object model, and the public C++ API layer. It describes how these components relate to each other and to V8's other subsystems.

Related pages:
- For `v8::Isolate` lifecycle methods and embedder interaction patterns, see [Public API and Isolates](#2.1).
- For initial JavaScript environment setup (global object, built-in installation), see [Engine Initialization and Bootstrapping](#2.2).
- For built-in function definitions and the runtime function bridge, see [Runtime Functions and Builtins](#2.3).
- For the `Map` hidden class system and inline caches, see [JavaScript Object Model](#2.4).
- For heap organization and garbage collection, see [Memory Management](#5).
- For pointer compression and the V8 sandbox, see [Pointer Compression and Sandboxing](#5.4).

---

## High-Level Component Relationships

**Architecture Overview**

```mermaid
flowchart TD
    Embedder["Embedder (Node.js, Chrome, d8)"]
    PublicAPI["Public API\n(include/v8*.h)"]
    Isolate_pub["v8::Isolate\n(include/v8-isolate.h)"]
    Isolate_int["i::Isolate\n(src/execution/isolate.h)"]
    IsolateData["i::IsolateData\n(src/execution/isolate-data.h)"]
    Heap["i::Heap\n(src/heap/heap.h)"]
    Bootstrapper["i::Bootstrapper\n(src/init/bootstrapper.h)"]
    Builtins["i::Builtins\n(src/builtins/builtins.h)"]
    CompPipeline["Compilation Pipeline\n(src/codegen/compiler.h)"]
    Context_pub["v8::Context\n(include/v8-context.h)"]
    NativeContext["i::NativeContext\n(src/objects/contexts.h)"]
    IsolateGroup["i::IsolateGroup\n(src/init/isolate-group.h)"]

    Embedder --> PublicAPI
    PublicAPI --> Isolate_pub
    Isolate_pub -->|"reinterpret_cast"| Isolate_int
    Isolate_int --> IsolateData
    Isolate_int --> Heap
    Isolate_int --> Bootstrapper
    Isolate_int --> Builtins
    Isolate_int --> CompPipeline
    Context_pub -->|"wraps"| NativeContext
    Isolate_int -->|"current context"| NativeContext
    IsolateGroup -->|"owns cage/sandbox"| Isolate_int
```

Sources: [include/v8-isolate.h:21-45](), [src/execution/isolate.h:119-170](), [src/execution/isolate.cc:186-210](), [src/api/api.cc:197-210]()

---

## The Isolate

An `Isolate` is the fundamental runtime unit. It owns an independent heap, compilation cache, garbage collector, stub cache, and all other engine state. Objects from one isolate cannot be used directly in another.

### Public vs. Internal Isolate

| Layer | Type | Location |
|---|---|---|
| Public API | `v8::Isolate` | [include/v8-isolate.h:21]() |
| Internal implementation | `i::Isolate` | [src/execution/isolate.h:187]() |
| Machine-code-accessible data | `i::IsolateData` | [src/execution/isolate-data.h:89]() |

`v8::Isolate` and `i::Isolate` refer to the same memory. The cast `reinterpret_cast<i::Isolate*>(v8_isolate)` is used pervasively throughout [src/api/api.cc]().

### Creating an Isolate

Embedders call `v8::Isolate::New(params)`. The `CreateParams` struct ([include/v8-isolate.h:1000]()) controls initialization:

| Field | Purpose |
|---|---|
| `snapshot_blob` | Startup snapshot for fast context setup |
| `constraints` | Heap size limits via `ResourceConstraints` ([include/v8-isolate.h:65]()) |
| `array_buffer_allocator` | Custom allocator for `ArrayBuffer` backing stores |
| `code_event_handler` | JIT code event notifications |
| `external_references` | External C++ function addresses referenced by snapshot |

### IsolateGroup

`IsolateGroup` ([src/init/isolate-group.h]()) groups isolates that share a pointer-compression cage and sandbox. The cage is a 4 GB aligned virtual memory region (`kPtrComprCageReservationSize`, [include/v8-internal.h:167]()). All isolates default to a single group. Multiple groups can be created when pointer compression is enabled and the embedder needs more than 4 GB of heap across isolates.

### Key Sub-Components of `i::Isolate`

The `i::Isolate` class in [src/execution/isolate.h]() aggregates the entire engine. The most important owned members include:

| Member | Type | Role |
|---|---|---|
| `heap_` | `i::Heap` | GC-managed heap and object allocation |
| `bootstrapper_` | `Bootstrapper*` | Installs built-in objects into a new context |
| `builtins_` | `Builtins` | Registry of pre-compiled built-in code objects |
| `compilation_cache_` | `CompilationCache*` | Script/function code cache |
| `interpreter_` | `Interpreter*` | Ignition bytecode dispatch table |
| `stub_cache_` | `StubCache*` | Inline-cache handler cache |
| `tiering_manager_` | `TieringManager*` | Decides when to promote functions to Maglev/Turboshaft |
| `global_handles_` | `GlobalHandles*` | Long-lived object references |
| `traced_handles_` | `TracedHandles*` | cppgc-traceable references |
| `thread_manager_` | `ThreadManager*` | Multi-thread locking and suspension |
| `debug_` | `Debug*` | Debugger state |
| `logger_` | `V8FileLogger*` | Profiling / tracing output |

Sources: [src/execution/isolate.h:119-170](), [src/execution/isolate.h:491-540]()

### IsolateData — The Root Register Target

`IsolateData` ([src/execution/isolate-data.h:89]()) is a fixed-layout struct at the base of the isolate, pointed to by the CPU's *root register* in all generated code (builtins, bytecode handlers, optimized code). This allows generated code to access isolate state without holding an explicit `Isolate*` pointer.

```mermaid
classDiagram
    class IsolateData {
        +StackGuard stack_guard_
        +uint8_t is_marking_flag_
        +uint8_t is_minor_marking_flag_
        +ThreadLocalTop thread_local_top_
        +RootsTable roots_table_
        +ExternalReferenceTable external_reference_table_
        +Address builtins_table_[]
        +JSBuiltinDispatchHandleRoot js_dispatch_table_root_
        +LinearAllocationArea new_allocation_info_
        +LinearAllocationArea old_allocation_info_
    }
    class ThreadLocalTop {
        +Tagged context_
        +Tagged exception_
        +TryCatch try_catch_handler_
        +Address js_entry_sp_
        +Address c_entry_fp_
    }
    IsolateData --> ThreadLocalTop
```

`ExternalReference` offsets relative to the root register are used by generated code to compute field addresses at compile time.

Sources: [src/execution/isolate-data.h:89-180](), [src/execution/isolate-data.h:134-150]()

---

## Contexts

A `v8::Context` ([include/v8-context.h:48]()) is a sandboxed JavaScript execution environment with its own global object and built-in prototypes. A single isolate can have multiple independent contexts, and contexts can be entered and exited on the current thread.

Internally, a context is an `i::NativeContext`, which is a subtype of `i::Context` ([src/objects/contexts.h]()), holding:
- The global proxy object (`JSGlobalProxy`)
- The global object (`JSGlobalObject`)
- All built-in constructors and prototypes (`Array.prototype`, `Function.prototype`, etc.)
- The `EmbedderDataArray` for per-context embedder storage

### Context Lifecycle

```mermaid
sequenceDiagram
    participant E as "Embedder"
    participant I as "v8::Isolate"
    participant C as "v8::Context"
    participant Impl as "HandleScopeImplementer"
    participant TLT as "ThreadLocalTop"

    E->>I: "HandleScope scope(isolate)"
    E->>C: "Context::New(isolate)"
    I-->>E: "Local<Context> ctx"
    E->>C: "ctx->Enter()"
    C->>Impl: "EnterContext(env)"
    C->>TLT: "set_context(env)"
    E->>I: "(run JavaScript)"
    E->>C: "ctx->Exit()"
    C->>Impl: "LeaveContext()"
    C->>TLT: "set_context(RestoreContext())"
```

The implementation of `Context::Enter()` and `Context::Exit()` is at [src/api/api.cc:898-920](). The current context is stored in `ThreadLocalTop::context_` ([src/execution/isolate-data.h:134]()).

### Embedder Data Slots

`Context::SetEmbedderData(index, value)` and `Context::GetEmbedderData(index)` store per-context embedder data. Internally these access the `EmbedderDataArray` stored in the `NativeContext` ([src/api/api.cc:951-1005]()). The `EmbedderDataSlot` ([src/objects/embedder-data-slot-inl.h]()) abstraction handles tagged and raw pointer storage.

Sources: [include/v8-context.h:48-180](), [src/api/api.cc:898-1005]()

---

## The Object Model and Value Tagging

V8 uses a *tagged pointer* scheme: every JavaScript value fits in a single machine word, with the lowest bit(s) identifying the type.

### Tagged Pointer Encoding

| Bit Pattern (lowest bits) | Type | Description |
|---|---|---|
| `...0` (bit 0 = 0) | `Smi` | Integer encoded directly in the word |
| `...01` (bits 1-0 = 01) | `HeapObject` | Pointer to a GC-managed object |
| `...11` (bits 1-0 = 11) | `WeakHeapObject` | Weak reference to a heap object |

These constants are defined in [include/v8-internal.h:58-74]():
- `kSmiTag = 0`, `kSmiTagSize = 1`
- `kHeapObjectTag = 1`, `kHeapObjectTagSize = 2`

**Smi encoding on 64-bit** (`SmiTagging<8>`, [include/v8-internal.h:135-162]()): The integer value is stored in the upper 32 bits of the word, shifted left by 32 (`kSmiShiftSize = 31`, `kSmiTagSize = 1`).

**HeapObject pointer**: the actual allocation address equals `ptr - kHeapObjectTag`. The first word of every heap object is its `Map` pointer, which determines its type via `InstanceType` ([src/objects/instance-type.h]()).

**Value Tagging Diagram**

```mermaid
flowchart LR
    Word["64-bit Tagged Word"]
    Word -->|"bit0=0"| Smi["Smi\nvalue = word >> 32"]
    Word -->|"bits1:0=01"| HeapObj["HeapObject*\naddr = word - 1"]
    Word -->|"bits1:0=11"| Weak["Weak HeapObject*\naddr = word - 3"]
    HeapObj --> MapField["word 0: Map*\n(InstanceType)"]
    MapField --> JSObject["InstanceType::JS_OBJECT_TYPE"]
    MapField --> JSArray["InstanceType::JS_ARRAY_TYPE"]
    MapField --> JSFunction["InstanceType::JS_FUNCTION_TYPE"]
    MapField --> String["InstanceType::STRING_TYPE"]
```

Sources: [include/v8-internal.h:58-196](), [src/objects/objects.h:5-100]()

### Pointer Compression

When `V8_COMPRESS_POINTERS` is defined, heap pointers within the cage are stored as 32-bit offsets from the cage base. The `IsolateGroup` reserves a 4 GB aligned cage (`kPtrComprCageReservationSize = 1ULL << 32`, [include/v8-internal.h:167]()). This halves the per-pointer memory cost for heap references.

When the V8 sandbox is enabled (`V8_ENABLE_SANDBOX`), the sandbox extends to a larger virtual address space (`kSandboxSize`, [include/v8-internal.h:236]()) with additional guard regions.

---

## Handle System

Handles are the mechanism by which V8 tracks JavaScript object references in C++ code. A handle is a pointer-to-pointer: the outer pointer is stable on the stack or in a table; the inner pointer can be updated by the GC during collection.

### Handle Types

| Type | Declaration | Lifetime | GC treatment |
|---|---|---|---|
| `v8::Local<T>` | `include/v8-local-handle.h` | Bounded to enclosing `HandleScope` | Strong |
| `v8::Persistent<T>` | `include/v8-persistent-handle.h` | Explicit `Reset()` / destructor | Strong or weak |
| `v8::Global<T>` | `include/v8-persistent-handle.h` | Explicit, movable | Strong or weak |
| `v8::TracedReference<T>` | `include/v8-traced-handle.h` | Managed by cppgc heap | Traced |
| `i::Handle<T>` | `src/handles/handles.h` | Bounded to `HandleScope` | Strong |
| `i::DirectHandle<T>` | `src/handles/handles.h` | Stack-only | Conservative |

### HandleScope

`v8::HandleScope` demarcates a block within which `Local<T>` handles are valid. The scope saves the current `HandleScopeData` (stored in `IsolateData`) and restores it on destruction, releasing all handles created within the scope. `HandleScope` must be stack-allocated.

`i::EscapableHandleScope` / `v8::EscapableHandleScope` allow one handle to "escape" to the enclosing scope via `EscapeSlot` ([src/api/api.cc:818-830]()).

Sources: [src/api/api.cc:679-745](), [src/api/api.cc:818-830](), [src/handles/global-handles.cc:1-50]()

---

## Public API Layer

The public API forms the stable contract between V8 and embedders. All public types live in the `v8::` namespace; all are implemented in [src/api/api.cc]().

**Key headers and their contents:**

| Header | Primary Contents |
|---|---|
| `include/v8-isolate.h` | `v8::Isolate`, `IsolateGroup`, `ResourceConstraints` |
| `include/v8-context.h` | `v8::Context`, `ExtensionConfiguration` |
| `include/v8-object.h` | `v8::Object`, property operations, interceptor callbacks |
| `include/v8-primitive.h` | `v8::Primitive`, `Boolean`, `Number`, `String`, `Symbol` |
| `include/v8-function.h` | `v8::Function`, `v8::FunctionTemplate` |
| `include/v8-internal.h` | Tagged pointer constants, Smi encoding, sandbox sizes |
| `include/v8-callbacks.h` | Callback typedefs (`FatalErrorCallback`, `JitCodeEventHandler`, etc.) |
| `include/v8-template.h` | `v8::FunctionTemplate`, `v8::ObjectTemplate` |

### API Call Pattern

Almost every public API method follows this pattern:

**API Call Flow**

```mermaid
flowchart LR
    EmbedderCode["Embedder C++"]
    PublicHeader["v8::Object::Get()\n(include/v8-object.h)"]
    APIImpl["Object::Get() impl\n(src/api/api.cc)"]
    OpenHandle["Utils::OpenDirectHandle()\n(src/api/api-inl.h)"]
    InternalImpl["i::Object::GetProperty()\n(src/objects/objects.cc)"]
    WrapResult["Utils::ToLocal(result)\n-> Local<Value>"]

    EmbedderCode --> PublicHeader
    PublicHeader --> APIImpl
    APIImpl --> OpenHandle
    OpenHandle --> InternalImpl
    InternalImpl --> WrapResult
    WrapResult --> EmbedderCode
```

Sources: [src/api/api.cc:197-250](), [include/v8-object.h:1-100]()

---

## Embedded Blob and Builtins

V8 ships a pre-compiled *embedded blob* containing machine code for all built-in functions. This binary is linked into the V8 binary or loaded from a file, and is shared read-only across all isolates.

Key management points in [src/execution/isolate.cc:201-416]():

| Symbol | Role |
|---|---|
| `v8_Default_embedded_blob_code_` | Address of the statically linked blob code ([src/execution/isolate.cc:181]()) |
| `Isolate::SetEmbeddedBlob()` | Registers a blob with the current isolate |
| `Isolate::CurrentEmbeddedBlobCode()` | Thread-safe access to current blob (atomic) |

All built-ins are *isolate-independent*: they access isolate-specific data only through the root register (pointing to `IsolateData`), never through absolute addresses. This allows the blob to be shared.

Sources: [src/execution/isolate.cc:201-414](), [src/execution/isolate-data.h:89-160]()

---

## Exception Handling

V8 uses a sentinel object stored in `ThreadLocalTop::exception_` to signal that a JavaScript exception is pending. No C++ exception is thrown.

Key macros from [src/execution/isolate.h:207-390]():

| Macro | Used in return type |
|---|---|
| `RETURN_FAILURE_IF_EXCEPTION(isolate)` | `Object` (runtime/builtin functions) |
| `RETURN_VALUE_IF_EXCEPTION(isolate, value)` | Custom return type |
| `RETURN_EXCEPTION_IF_EXCEPTION(isolate)` | `MaybeHandle<T>` |

`v8::TryCatch` ([include/v8-exception.h]()) registers itself in `ThreadLocalTop::try_catch_handler_`. The GC visits the TryCatch chain during stack iteration.

Sources: [src/execution/isolate.h:207-390](), [src/execution/isolate.cc:632-680]()

---

## Component Interaction Summary

**Isolate, Context, and Object Model Together**

```mermaid
flowchart TD
    subgraph Group["IsolateGroup (sandbox + cage)"]
        subgraph Iso["i::Isolate"]
            ID["IsolateData\n(root register target)"]
            H["i::Heap\n(allocator + GC)"]
            B["i::Builtins\n(embedded blob stubs)"]
            subgraph TL["ThreadLocalTop (per thread)"]
                CTX["context_: NativeContext*"]
                EXC["exception_: Tagged"]
                TC["try_catch_handler_: TryCatch*"]
            end
        end
    end

    subgraph NC["NativeContext (per JS realm)"]
        GO["JSGlobalObject"]
        BP["built-in prototypes"]
        ED["EmbedderDataArray"]
    end

    CTX -->|"points to"| NC
    H -->|"allocates"| NC
    B -->|"referenced by"| NC
```

Sources: [src/execution/isolate.h:119-200](), [src/execution/isolate-data.h:89-160](), [src/api/api.cc:898-1005](), [include/v8-context.h:48-180]()

---

