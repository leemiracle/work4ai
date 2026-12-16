<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 8 Supporting Libraries and Infrastructure · fetched 2026-12-07 -->

# Supporting Libraries and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AK/Base64.cpp](AK/Base64.cpp)
- [AK/Base64.h](AK/Base64.h)
- [AK/FFIHelpers.cpp](AK/FFIHelpers.cpp)
- [AK/FFIHelpers.h](AK/FFIHelpers.h)
- [AK/Platform.h](AK/Platform.h)
- [AK/Rust/src/character_types.rs](AK/Rust/src/character_types.rs)
- [AK/Rust/src/column.rs](AK/Rust/src/column.rs)
- [AK/Rust/src/generic_lexer.rs](AK/Rust/src/generic_lexer.rs)
- [AK/Rust/src/lib.rs](AK/Rust/src/lib.rs)
- [AK/Rust/src/region.rs](AK/Rust/src/region.rs)
- [AK/Rust/src/utf16_view.rs](AK/Rust/src/utf16_view.rs)
- [AK/Rust/src/zone.rs](AK/Rust/src/zone.rs)
- [AK/StringConversions.cpp](AK/StringConversions.cpp)
- [AK/StringConversions.h](AK/StringConversions.h)
- [AK/StringHash.h](AK/StringHash.h)
- [AK/TypedTransfer.h](AK/TypedTransfer.h)
- [AK/Utf16StringBase.h](AK/Utf16StringBase.h)
- [AK/kmalloc.cpp](AK/kmalloc.cpp)
- [AK/kmalloc.h](AK/kmalloc.h)
- [Libraries/LibGC/BlockAllocator.cpp](Libraries/LibGC/BlockAllocator.cpp)
- [Libraries/LibGC/BlockAllocator.h](Libraries/LibGC/BlockAllocator.h)
- [Libraries/LibGC/BlockDescriptor.h](Libraries/LibGC/BlockDescriptor.h)
- [Libraries/LibGC/CAPI.cpp](Libraries/LibGC/CAPI.cpp)
- [Libraries/LibGC/CAPI.h](Libraries/LibGC/CAPI.h)
- [Libraries/LibGC/CMakeLists.txt](Libraries/LibGC/CMakeLists.txt)
- [Libraries/LibGC/Cell.cpp](Libraries/LibGC/Cell.cpp)
- [Libraries/LibGC/Cell.h](Libraries/LibGC/Cell.h)
- [Libraries/LibGC/CellAllocator.cpp](Libraries/LibGC/CellAllocator.cpp)
- [Libraries/LibGC/CellAllocator.h](Libraries/LibGC/CellAllocator.h)
- [Libraries/LibGC/CompressedPointer.h](Libraries/LibGC/CompressedPointer.h)
- [Libraries/LibGC/Heap.cpp](Libraries/LibGC/Heap.cpp)
- [Libraries/LibGC/Heap.h](Libraries/LibGC/Heap.h)
- [Libraries/LibGC/HeapBlock.cpp](Libraries/LibGC/HeapBlock.cpp)
- [Libraries/LibGC/HeapBlock.h](Libraries/LibGC/HeapBlock.h)
- [Libraries/LibGC/HeapGroup.cpp](Libraries/LibGC/HeapGroup.cpp)
- [Libraries/LibGC/HeapRegion.h](Libraries/LibGC/HeapRegion.h)
- [Libraries/LibGC/NanBoxedValue.h](Libraries/LibGC/NanBoxedValue.h)
- [Libraries/LibGC/Rust/src/block.rs](Libraries/LibGC/Rust/src/block.rs)
- [Libraries/LibGC/Rust/src/evacuation.rs](Libraries/LibGC/Rust/src/evacuation.rs)
- [Libraries/LibGC/Rust/src/lib.rs](Libraries/LibGC/Rust/src/lib.rs)
- [Libraries/LibGC/Rust/src/marker.rs](Libraries/LibGC/Rust/src/marker.rs)
- [Libraries/LibGC/Rust/src/os.rs](Libraries/LibGC/Rust/src/os.rs)
- [Libraries/LibGC/Rust/src/pool.rs](Libraries/LibGC/Rust/src/pool.rs)
- [Libraries/LibJS/Rust/src/gc/capi.rs](Libraries/LibJS/Rust/src/gc/capi.rs)
- [Libraries/LibJS/Rust/src/gc/heap.rs](Libraries/LibJS/Rust/src/gc/heap.rs)
- [Libraries/LibJS/Rust/src/jit/compile_queue.rs](Libraries/LibJS/Rust/src/jit/compile_queue.rs)
- [Libraries/LibJS/Rust/src/runtime/number_prototype_algorithms.rs](Libraries/LibJS/Rust/src/runtime/number_prototype_algorithms.rs)
- [Libraries/LibJS/Rust/src/runtime/string_conversions.rs](Libraries/LibJS/Rust/src/runtime/string_conversions.rs)
- [Libraries/LibThreading/ThreadPool.cpp](Libraries/LibThreading/ThreadPool.cpp)
- [Libraries/LibWasm/Engine/src/runtime/heap.rs](Libraries/LibWasm/Engine/src/runtime/heap.rs)
- [Libraries/LibWeb/Bindings/Rust/src/web_assembly/mod.rs](Libraries/LibWeb/Bindings/Rust/src/web_assembly/mod.rs)
- [Tests/AK/TestStringConversions.cpp](Tests/AK/TestStringConversions.cpp)
- [Tests/LibGC/TestBlockAllocator.cpp](Tests/LibGC/TestBlockAllocator.cpp)
- [Tests/LibGC/TestGCHeapGroup.cpp](Tests/LibGC/TestGCHeapGroup.cpp)
- [Tests/LibGC/TestGCIncrementalSweep.cpp](Tests/LibGC/TestGCIncrementalSweep.cpp)
- [Tests/LibGC/TestGCTypeIsolation.cpp](Tests/LibGC/TestGCTypeIsolation.cpp)
- [Tests/LibJS/Runtime/builtins/Number/Number.prototype.toExponential.js](Tests/LibJS/Runtime/builtins/Number/Number.prototype.toExponential.js)
- [Tests/LibJS/Runtime/builtins/Number/Number.prototype.toString.js](Tests/LibJS/Runtime/builtins/Number/Number.prototype.toString.js)

</details>



## Purpose and scope

Ladybird’s supporting libraries provide shared utilities, memory management, platform abstractions, graphics and communication infrastructure, WebAssembly support, and process sandboxing. This page maps those foundations at a high level; the linked child pages cover their implementation details.

Sources: [Libraries/LibGC/Heap.h:63-88](), [AK/Rust/src/lib.rs:7-40]()

### Library dependency overview

This diagram connects the library names used in the project with the broad roles summarized on this page. It is an orientation map, not a complete dependency graph.

**Supporting library landscape**
```mermaid
graph TD
    AK["AK"]
    LibGC["LibGC"]
    LibCore["LibCore"]
    LibGfx["LibGfx"]
    LibIPC["LibIPC"]
    LibWasm["LibWasm"]
    LibUnicode["LibUnicode"]
    LibTextCodec["LibTextCodec"]
    LibSandbox["LibSandbox"]
    LibWeb["LibWeb"]
    LibJS["LibJS"]

    LibGC --> AK
    LibCore --> AK
    LibGfx --> LibCore
    LibIPC --> LibCore
    LibWasm --> LibJS
    LibUnicode --> AK
    LibTextCodec --> AK
    LibSandbox --> LibCore
    LibWeb --> LibGC
    LibWeb --> LibGfx
    LibJS --> LibGC
```
Sources: [Libraries/LibGC/Heap.h:9-33](), [Libraries/LibGC/Heap.cpp:8-42](), [Libraries/LibGC/CAPI.cpp:7-18](), [AK/Rust/src/lib.rs:7-40](), [Libraries/LibCore/CMakeLists.txt:115-116]()

**Library names mapped to code entities**
```mermaid
graph LR
    Utilities["Core utility library"] --> AKRust["AK/Rust/src/lib.rs"]
    Utilities --> FFIHelpers["AK/FFIHelpers.h"]
    Memory["Tracing memory management"] --> Heap["GC::Heap"]
    Memory --> BlockAllocator["GC::BlockAllocator"]
    Memory --> CAPI["gc_heap_create"]
```
Sources: [AK/Rust/src/lib.rs:7-40](), [AK/FFIHelpers.h:11-35](), [Libraries/LibGC/Heap.h:63-88](), [Libraries/LibGC/BlockAllocator.cpp:120-140](), [Libraries/LibGC/CAPI.h:110-127]()

## 8.1. AK Core Utility Library

`AK` supplies shared data structures and utilities used across the codebase. Its Rust crate exposes shared views and helpers, including `Column`, `FastHasher`, `GenericLexer`, `Utf16View`, and zone-based collections. The Rust interface also mirrors AK UTF-16 string metadata and declares C ABI functions for string conversion and Base64 operations. [AK/Rust/src/lib.rs:7-40] [AK/Rust/src/lib.rs:58-74] [AK/Rust/src/lib.rs:99-123]()

`AK/FFIHelpers.h` defines string-conversion helpers and C ABI allocation, memory-release, UTF-16, and Base64 functions for the C++/Rust boundary. For details on AK containers, strings, errors, formatting, streams, smart pointers, and additional utilities, see [AK Core Utility Library](#8.1). [AK/FFIHelpers.h:11-61]()

Sources: [AK/Rust/src/lib.rs:7-40](), [AK/Rust/src/lib.rs:58-74](), [AK/Rust/src/lib.rs:99-123](), [AK/FFIHelpers.h:11-61]()

## 8.2. Garbage Collector (LibGC) and Memory Management

`LibGC` provides a tracing heap. `GC::Heap` is associated with its creating thread, allocates cells, and exposes collection entry points; the heap interface also includes rooting and weak-reference support. [Libraries/LibGC/Heap.h:63-116] [Libraries/LibGC/Heap.h:139-148]()

The C API allows foreign implementations to define cell types and operate on LibGC heaps. The Rust JavaScript heap uses that interface, while LibGC’s C++ block allocator delegates block-pool operations to Rust. For details on collection, allocation, handles, and the language-boundary rules, see [Garbage Collector (LibGC) and Memory Management](#8.2). [Libraries/LibGC/CAPI.h:14-25] [Libraries/LibGC/CAPI.h:63-73] [Libraries/LibJS/Rust/src/gc/heap.rs:21-38] [Libraries/LibGC/BlockAllocator.cpp:120-140]()

Sources: [Libraries/LibGC/Heap.h:63-116](), [Libraries/LibGC/Heap.h:139-148](), [Libraries/LibGC/CAPI.h:14-25](), [Libraries/LibGC/CAPI.h:63-73](), [Libraries/LibJS/Rust/src/gc/heap.rs:21-38](), [Libraries/LibGC/BlockAllocator.cpp:120-140]()

## 8.3. Platform Abstraction: LibCore, LibGfx and LibIPC

`LibCore` provides platform and system facilities used by other libraries, while `LibGfx` supplies graphics and text-related primitives. `LibIPC` supports communication across process boundaries. At this level, these libraries form shared infrastructure for browser services rather than browser-facing features. [Libraries/LibCore/CMakeLists.txt:12-66] [Tests/CMakeLists.txt:18]()

The available sources here show LibGC using `Core::System` for address-space reservation and AK utilities such as `Vector`, `HashTable`, and `Time`. For details on LibCore, LibGfx, and IPC generation and transports, see [Platform Abstraction: LibCore, LibGfx and LibIPC](#8.3). [Libraries/LibGC/BlockAllocator.cpp:8-19] [Libraries/LibGC/Heap.cpp:8-31]()

Sources: [Libraries/LibCore/CMakeLists.txt:12-66](), [Tests/CMakeLists.txt:18](), [Libraries/LibGC/BlockAllocator.cpp:8-19](), [Libraries/LibGC/Heap.cpp:8-31]()

## 8.4. WebAssembly (LibWasm)

`LibWasm` is the library-level home for WebAssembly support, including parsing, validation, and execution. Its integration with JavaScript-facing APIs is covered in the child page. For details, see [WebAssembly (LibWasm)](#8.4). [Tests/CMakeLists.txt:30]()

Sources: [Tests/CMakeLists.txt:30]()

## 8.5. Sandboxing and Process Hardening

`LibSandbox` provides sandboxing support for browser processes. The test inventory includes LibSandbox tests, while the platform-specific policies and service setup are documented in the child page. For details, see [Sandboxing and Process Hardening](#8.5). [Tests/CMakeLists.txt:21-23]()

Sources: [Tests/CMakeLists.txt:21-23]()

---

