<!-- source: DeepWiki mcp.deepwiki.com · repo worawit/blutter · page 4 Dart Runtime Integration · fetched 2026-11-16 -->

# Dart Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartApp.cpp](blutter/src/DartApp.cpp)
- [blutter/src/DartLoader.cpp](blutter/src/DartLoader.cpp)
- [blutter/src/pch.h](blutter/src/pch.h)
- [extract_dart_info.py](extract_dart_info.py)
- [scripts/CMakeLists.txt](scripts/CMakeLists.txt)

</details>



This page describes how Blutter embeds the Dart VM as a static library, brings up an isolate from a precompiled AOT snapshot, and traverses the VM's internal structures to build the analysis object model. The material here is an overview; deeper details are in sub-pages:

- For VM initialization and `ElfHelper` memory mapping, see [Dart VM Loading](#4.1)
- For the type system (`DartTypeDb`, `DartAbstractType`), see [Dart Type System](#4.2)
- For the full object model (`DartLibrary`, `DartClass`, `DartFunction`), see [Dart Application Model](#4.3)
- For `DartThreadInfo` and runtime entry metadata, see [Dart Thread and Runtime Metadata](#4.4)

---

## Why Embed the Dart VM

Blutter does not write its own Dart object parser. Instead, it compiles the exact Dart VM source that generated the target `libapp.so`, links it as a static library, and uses the VM's own C++ API to read every internal structure. This means field offsets, class IDs, and object layouts are always consistent with the binary being analyzed — they come from the same compiler.

The static library (`dartvm<version>_<os>_<arch>`) is built separately by the Python orchestration layer. This page focuses on how the compiled Blutter executable uses that library at runtime.

Sources: [blutter/src/DartLoader.cpp:1-10](), [scripts/CMakeLists.txt:1-50]()

---

## Dart VM Static Library Compile Flags

The Dart VM is compiled with a specific set of preprocessor defines to match the target snapshot. These are set in `scripts/CMakeLists.txt` and determine which code paths inside the VM headers are active when Blutter includes them.

| Flag | Value / Condition | Purpose |
|---|---|---|
| `DART_PRECOMPILED_RUNTIME` | always set | Enables AOT-only code paths; disables JIT |
| `PRODUCT` | always set | Strips assertions and verbose logging |
| `EXCLUDE_CFE_AND_KERNEL_PLATFORM` | always set | Removes kernel/compiler front-end dependencies |
| `DART_TARGET_OS_ANDROID` | if target is Android | Selects Android-specific paths |
| `DART_TARGET_OS_MACOS_IOS` | if target is iOS | Selects iOS-specific paths |
| `DART_TARGET_OS_WINDOWS_UWP` | always set | Disables native symbol lookup on the host |
| `TARGET_ARCH_ARM64` | if target is arm64 | Activates ARM64 offsets and register layout |
| `TARGET_ARCH_X64` | if target is x64 | Activates x64 offsets |
| `DART_COMPRESSED_POINTERS` | if snapshot uses compressed ptrs | Enables 4-byte compressed pointer handling |
| `NDEBUG` | always set | Releases Dart internal `ASSERT` guards |

Sources: [scripts/CMakeLists.txt:59-84]()

---

## VM Initialization Sequence

The entry point for VM startup is `DartLoader::Load`, called from the `DartApp` constructor. It executes three sequential steps using the Dart embedding C API.

**Diagram: DartLoader initialization call sequence**

```mermaid
sequenceDiagram
    participant DActor as "DartApp constructor"
    participant DL as "DartLoader::Load"
    participant IVF as "init_vm_flags()"
    participant ID as "init_dart()"
    participant LI as "load_isolate()"
    participant API as "Dart C Embedding API"

    DActor->>DL: "Load(libInfo)"
    DL->>IVF: "call"
    IVF->>API: "Dart_SetVMFlags([\"--precompilation\"])"
    DL->>ID: "call(vm_snapshot_data, vm_snapshot_instructions)"
    ID->>API: "Dart_Initialize(&init_params)"
    note over API: "vm_snapshot_data + vm_snapshot_instructions\nstart_kernel_isolate = false"
    DL->>LI: "call(isolate_snapshot_data, isolate_snapshot_instructions)"
    LI->>API: "Dart_IsolateFlagsInitialize(&flags)"
    LI->>API: "Dart_CreateIsolateGroup(..., &flags, ...)"
    DL-->>DActor: "Dart_Isolate handle"
```

After `Dart_CreateIsolateGroup` returns, `dart::Thread::Current()` is valid and `heap_base_` can be read from it. `DartFnBase::SetLibBase(base())` is called so all address calculations are rooted at the mapped library address.

The `--precompilation` VM flag is the only flag set. This is the same flag used by the Flutter engine for AOT mode. `start_kernel_isolate` is `false` because there is no Dart source to compile.

The null-safety flag requires a version probe: `load_isolate` inspects bytes at offset `0x30` of `isolate_snapshot_data` for the string `"null-safety"` to determine whether to set `flags.null_safety`.

Sources: [blutter/src/DartLoader.cpp:8-78]()

---

## The Five LoadInfo Phases

After the isolate is created, `DartApp::LoadInfo` runs five sequential loading phases to build the complete analysis object model. These phases access the live VM state through the Dart C++ internal API.

**Diagram: DartApp::LoadInfo phase pipeline**

```mermaid
flowchart TD
    LI["DartApp::LoadInfo()"]

    P1["1. loadFromClassTable(ig)"]
    P2["2. loadStubs(store)"]
    P3["3. findFunctionInHeap()"]
    P4["4. loadFromObjectPool()"]
    P5["5. finalizeFunctionsInfo()"]

    LI --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5

    P1 --> C1["Populates:\nclasses[]\ntopClasses[]\nlibs[]\ntypeDb\nsuper/interface links"]
    P2 --> C2["Populates:\nstubs[]\nthrowStubAddr\nVM_STUB_CODE_LIST entries"]
    P3 --> C3["Heap scan via HeapCodeVisitor\nAdds missing functions\nAdds allocate/type-test stubs"]
    P4 --> C4["Walks object pool\nAdds static fields\nExpands typeDb via walkObject()"]
    P5 --> C5["Resolves parent function ptrs\nExtracts FunctionType signatures\nBuilds FnParam lists"]
```

Sources: [blutter/src/DartApp.cpp:154-177]()

### Phase 1: `loadFromClassTable`

Reads `dart::IsolateGroup::class_table()` to enumerate all class IDs. For each entry it calls `addLibrary` (which creates a `DartLibrary` and all its `DartClass` and `DartFunction` objects) or `addLibraryClass` for classes discovered out of order.

After the first pass, it resolves `superCls` pointers by looking up class IDs in the `classes[]` vector, and populates well-known CID aliases (`dartIntCid`, `dartDoubleCid`, etc.) used elsewhere in analysis.

Finally, `typeDb` is constructed from the populated `classes` vector, and interface/mixin links are set on each class.

Sources: [blutter/src/DartApp.cpp:179-293]()

### Phase 2: `loadStubs`

Reads pre-defined stub code objects from `dart::ObjectStore` using the `OBJECT_STORE_STUB_CODE_LIST` macro, then reads VM-level stubs via `VM_STUB_CODE_LIST`. Each stub is wrapped in a `DartStub` object and inserted into `stubs[]` keyed by entry-point offset. The `throw` stub address is saved separately as `throwStubAddr`.

Sources: [blutter/src/DartApp.cpp:295-343]()

### Phase 3: `findFunctionInHeap`

Runs a heap walk using `HeapIterationScope` and a `HeapCodeVisitor` that collects all `dart::CodePtr` objects. For each code object found:

- If the owner is `null` → it is an unknown stub; matched to a known stub by size and byte comparison.
- If the owner is a `dart::Class` → creates a `DartAllocateStub`.
- If the owner is an `AbstractType` → creates a `DartTypeStub`.
- If the owner is a `dart::Function` → calls `addFunction` to register it.
- If the owner is `Smi` (obfuscated app) → adds to the native library's top class.

This phase is necessary because newer Dart versions drop function information from the `InstructionsTable`, making the class table scan incomplete.

Sources: [blutter/src/DartApp.cpp:379-510]()

### Phase 4: `loadFromObjectPool`

Iterates all tagged object entries in the global object pool. For each entry it calls `walkObject`, which recursively traverses `Array`, `Map`, `Set`, `TypeArguments`, `Type`, `TypeParameter`, `FunctionType`, `Function`, and `Closure` objects. This enriches both `functions[]` and `typeDb`.

`Field` objects in the pool are specifically handled: each is added to its owning class via `DartClass::AddField`, and static fields are registered in `staticFields[]` keyed by offset.

Sources: [blutter/src/DartApp.cpp:753-785](), [blutter/src/DartApp.cpp:623-751]()

### Phase 5: `finalizeFunctionsInfo`

Two responsibilities:

1. **Parent resolution**: Each `DartFunction` may have a raw `dart::FunctionPtr` stored in `parent`. This phase looks up the corresponding entry-point address in `functions[]`, or lazily calls `addFunctionNoCheck` if the parent hasn't been seen yet. Iterates until no unresolved parents remain.

2. **Signature extraction**: For each function whose `dart::Function` still has an attached `dart::FunctionType` signature, extracts the return type and each parameter type through `DartTypeDb::FindOrAdd`, and builds `FnParam` structs on `DartFunction::Signature()`.

Sources: [blutter/src/DartApp.cpp:512-621]()

---

## Runtime Scope Management

Blutter holds the VM isolate in a "scope" while traversing objects. `DartApp::EnterScope` calls `Dart_EnterScope`, exits the safepoint (`ExitSafepointUsingLock`), and allocates a handle for the global object pool. `DartApp::ExitScope` calls `Dart_ExitScope`. These wrap any code that needs to access Dart handles.

The safepoint exit is required because the handle allocation API creates new symbols inside the zone allocator, which is a GC-controlled operation.

Sources: [blutter/src/DartApp.cpp:55-76]()

---

## Data Flow Through LoadInfo

The diagram below maps each loading phase to the C++ data structures it populates, using the actual field names from `DartApp`.

**Diagram: DartApp internal data model population**

```mermaid
flowchart LR
    subgraph Phase1["loadFromClassTable"]
        CLS["dart::ClassTable::At(i)"]
        LIB["dart::Library::Handle()"]
    end

    subgraph Phase2["loadStubs"]
        STORE["dart::ObjectStore"]
        VMSTUB["dart::StubCode::name()"]
    end

    subgraph Phase3["findFunctionInHeap"]
        HEAP["HeapIterationScope\n+HeapCodeVisitor"]
    end

    subgraph Phase4["loadFromObjectPool"]
        POOL["dart::ObjectPool::ObjectAt(i)"]
        WO["walkObject()"]
    end

    subgraph Phase5["finalizeFunctionsInfo"]
        SIG["dart::FunctionType\n.result_type()\n.ParameterTypeAt(i)"]
    end

    subgraph DartAppFields["DartApp fields"]
        LIBS_F["libs[]"]
        CLASSES_F["classes[]"]
        TOP_F["topClasses[]"]
        FUNS_F["functions[]"]
        STUBS_F["stubs[]"]
        TYPEDB_F["typeDb"]
        STATIC_F["staticFields[]"]
    end

    Phase1 --> LIBS_F
    Phase1 --> CLASSES_F
    Phase1 --> TOP_F
    Phase1 --> FUNS_F
    Phase1 --> TYPEDB_F

    Phase2 --> STUBS_F

    Phase3 --> FUNS_F
    Phase3 --> STUBS_F

    Phase4 --> TYPEDB_F
    Phase4 --> FUNS_F
    Phase4 --> STATIC_F

    Phase5 --> FUNS_F
```

Sources: [blutter/src/DartApp.cpp:154-177](), [blutter/src/DartApp.cpp:179-293](), [blutter/src/DartApp.cpp:295-343](), [blutter/src/DartApp.cpp:394-510](), [blutter/src/DartApp.cpp:753-785](), [blutter/src/DartApp.cpp:512-621]()

---

## Dart VM Headers Used

Blutter includes Dart VM internal headers directly via the precompiled header. These are not public APIs — they expose the raw untagged object layout.

| Header | Key content used |
|---|---|
| `<include/dart_api.h>` | `Dart_Initialize`, `Dart_CreateIsolateGroup`, `Dart_EnterScope` |
| `<vm/object.h>` | `dart::Class`, `dart::Function`, `dart::Library`, `dart::ObjectPool`, `dart::Code` |
| `<vm/object_store.h>` | `dart::ObjectStore`, `OBJECT_STORE_STUB_CODE_LIST` |
| `<vm/dart.h>` | `dart::Dart::vm_isolate_group()` |
| `<vm/dart_entry.h>` | Entry point and frame layout constants |
| `<vm/tagged_pointer.h>` | `dart::CompressedObjectPtr`, `Decompress()` |
| `<vm/compiler/runtime_offsets_extracted.h>` | Pre-extracted field offsets for the target arch |
| `<vm/heap/safepoint.h>` | `SafepointHandler::ExitSafepointUsingLock` |
| `<vm/stub_code.h>` | `dart::StubCode`, `VM_STUB_CODE_LIST` |

Sources: [blutter/src/pch.h:24-38](), [blutter/src/DartApp.cpp:1-8]()

---

## Compatibility Layer

Several Dart VM internal APIs changed across versions. `pch.h` normalizes these with conditional macros so the rest of the codebase compiles against the correct API regardless of version:

- `MintValue(obj)` → expands to either `obj.Value()` or `obj.value()` depending on `UNIFORM_INTEGER_ACCESS`
- `DartGetRecordType(record)` → passes or omits the `TypeVisibility` argument depending on version
- `Map` / `Set` / `ConstMap` / `ConstSet` type aliases → remapped to `LinkedHashMap`/`LinkedHashSet` on older builds via `OLD_MAP_SET_NAME`
- `InitLateStaticFieldStub` → aliased to `InitStaticFieldStub` on builds without `NO_INIT_LATE_STATIC_FIELD`

These macros are set by the CMake build system during the blutter executable build (not during the dartvm static library build) based on the detected Dart version. See [Dart SDK Version Compatibility](#6.1) for the full list of flags.

Sources: [blutter/src/pch.h:40-115]()

---

