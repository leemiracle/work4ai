<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · extra page Zycore Support Library · fetched 2026-11-16 -->

# Zycore Support Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/zydis/dependencies/zycore/CMakeLists.txt](third_party/zydis/dependencies/zycore/CMakeLists.txt)
- [third_party/zydis/dependencies/zycore/README.md](third_party/zydis/dependencies/zycore/README.md)
- [third_party/zydis/dependencies/zycore/examples/String.c](third_party/zydis/dependencies/zycore/examples/String.c)
- [third_party/zydis/dependencies/zycore/examples/Vector.c](third_party/zydis/dependencies/zycore/examples/Vector.c)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Memory.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Memory.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Process.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Process.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Synchronization.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Synchronization.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Terminal.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Terminal.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Thread.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Thread.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Allocator.h](third_party/zydis/dependencies/zycore/include/Zycore/Allocator.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/ArgParse.h](third_party/zydis/dependencies/zycore/include/Zycore/ArgParse.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Atomic.h](third_party/zydis/dependencies/zycore/include/Zycore/Atomic.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Bitset.h](third_party/zydis/dependencies/zycore/include/Zycore/Bitset.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Comparison.h](third_party/zydis/dependencies/zycore/include/Zycore/Comparison.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Defines.h](third_party/zydis/dependencies/zycore/include/Zycore/Defines.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Format.h](third_party/zydis/dependencies/zycore/include/Zycore/Format.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicGNU.h](third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicGNU.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicMSVC.h](third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicMSVC.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/LibC.h](third_party/zydis/dependencies/zycore/include/Zycore/LibC.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/List.h](third_party/zydis/dependencies/zycore/include/Zycore/List.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Object.h](third_party/zydis/dependencies/zycore/include/Zycore/Object.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Status.h](third_party/zydis/dependencies/zycore/include/Zycore/Status.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/String.h](third_party/zydis/dependencies/zycore/include/Zycore/String.h)

</details>



## Purpose and Scope

The Zycore Support Library (`zycore-c`) is an internal, platform-independent foundation library vendored as a dependency of Zydis. It provides fundamental data types, custom macros, assertions, container abstractions (`ZyanVector`, `ZyanList`, `ZyanString`), atomic operations, memory management wrappers, and platform-specific OS abstractions (`API/Memory.h`, `API/Thread.h`, `API/Synchronization.h`) to support environments ranging from standard user-space applications to custom runtime environments without a full LibC implementation (`ZYAN_NO_LIBC`).

Sources: `third_party/zydis/dependencies/zycore/README.md:1-26`, `third_party/zydis/dependencies/zycore/CMakeLists.txt:1-173`

---

## Architecture and Core Component Mapping

The following diagram maps the high-level concepts of the Zycore support library to their concrete header implementations and data structures within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PlatformIndependentTypes"]
        B["DynamicContainers"]
        C["MemoryManagement"]
        D["SynchronizationAndAtomics"]
    end

    subgraph "CodeEntitySpace"
        A --> E["ZycoreTypesAndDefines[\"include/Zycore/Defines.h, include/Zycore/Types.h\"]"]
        B --> F["ZyanVectorAndString[\"include/Zycore/Vector.h, include/Zycore/String.h\"]"]
        C --> G["ZyanAllocator[\"include/Zycore/Allocator.h, include/Zycore/API/Memory.h\"]"]
        D --> H["ZyanAtomicAndCriticalSection[\"include/Zycore/Atomic.h, include/Zycore/API/Synchronization.h\"]"]
    end
```
Sources: `third_party/zydis/dependencies/zycore/CMakeLists.txt:146-173`, `third_party/zydis/dependencies/zycore/README.md:9-26`

---

## Core Types, Status Codes, and Assertions

Zycore defines an independent type system (`ZyanU8`, `ZyanI32`, `ZyanUSize`, `ZyanBool`) and error handling mechanism (`ZyanStatus`). 
- Status codes are checked using helper macros like `ZYAN_CHECK()` which inspects a `ZyanStatus` return value and returns early on failure.
- Assertions are controlled via `ZYAN_ASSERT()` and can be forced active even in release builds via the `ZYAN_FORCE_ASSERTS` configuration flag.

Sources: `third_party/zydis/dependencies/zycore/CMakeLists.txt:31-64`, `third_party/zydis/dependencies/zycore/README.md:11-18`, `third_party/zydis/dependencies/zycore/examples/String.c:48-55`

---

## Containers and Strings

Zycore provides type-safe container structures that manage their own memory allocations or operate over static buffers:

- **`ZyanString` and `ZyanStringView`**: Managed text buffers (`include/Zycore/String.h`) supporting dynamic growth, custom buffer initialization via `ZyanStringInitCustomBuffer`, and efficient read-only views via `ZyanStringView`.
- **`ZyanVector`**: Dynamic contiguous array (`include/Zycore/Vector.h`) supporting push/pop operations, binary search (`ZyanVectorBinarySearch`), and custom growth factors.
- **`ZyanList`**: Doubly-linked list container (`include/Zycore/List.h`).
- **`ZyanBitset`**: Packed bit array (`include/Zycore/Bitset.h`).

```mermaid
graph TD
    subgraph "ContainerWorkflow"
        I["ZyanStringInit[\"examples/String.c:101-101\"]"] --> J["ZyanStringAppend[\"examples/String.c:81-81\"]"]
        J --> K["ZyanStringGetData[\"examples/String.c:50-50\"]"]
        K --> L["ZyanStringDestroy[\"examples/String.c:105-105\"]"]
        
        M["ZyanVectorPushBack[\"examples/Vector.c:100-100\"]"] --> N["ZyanVectorDeleteRange[\"examples/Vector.c:105-105\"]"]
        N --> O["ZyanVectorBinarySearch[\"examples/Vector.c:186-187\"]"]
    end
```
Sources: `third_party/zydis/dependencies/zycore/examples/String.c:48-122`, `third_party/zydis/dependencies/zycore/examples/Vector.c:89-197`, `third_party/zydis/dependencies/zycore/CMakeLists.txt:158-168`

---

## Memory Management and Allocator

Memory allocation is virtualized via the `ZyanAllocator` abstraction (`include/Zycore/Allocator.h`). 

- **`ZyanAllocator`**: Defines function pointers for allocation (`allocate`), reallocation (`reallocate`), and deallocation (`deallocate`).
- **`ZyanAllocatorDefault()`**: Returns the default heap allocator relying on standard LibC memory routines when available.
- **Platform Virtual Memory API**: `include/Zycore/API/Memory.h` exposes wrappers around OS-specific primitives like `ZyanMemoryVirtualProtect` and `ZyanMemoryVirtualFree` for page-level protection changes and memory release.

Sources: `third_party/zydis/dependencies/zycore/include/Zycore/Allocator.h:46-132`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Memory.h:56-130`, `third_party/zydis/dependencies/zycore/examples/String.c:128-177`

---

## Concurrency, Atomics, and Synchronization

To support multi-threaded disassembler pipelines and thread-safe caches, Zycore implements cross-compiler atomic primitives and synchronization constructs:

- **Atomics (`include/Zycore/Atomic.h`)**: Wraps 32-bit (`ZyanAtomic32`), 64-bit (`ZyanAtomic64`), and pointer-sized (`ZyanAtomicPointer`) variables, supplying compare-and-swap operations (`ZyanAtomicCompareExchange`), increments, and decrements.
- **Critical Sections (`include/Zycore/API/Synchronization.h`)**: Cross-platform mutex encapsulation mapping to `CRITICAL_SECTION` on Windows and `pthread_mutex_t` on POSIX systems via `ZyanCriticalSectionInitialize`, `ZyanCriticalSectionEnter`, and `ZyanCriticalSectionLeave`.
- **Thread Local Storage (`include/Zycore/API/Thread.h`)**: Abstracts thread identification (`ZyanThreadId`) and TLS slots (`ZyanThreadTlsIndex`).

Sources: `third_party/zydis/dependencies/zycore/include/Zycore/Atomic.h:49-68,150-180`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Synchronization.h:48-121`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Thread.h:48-164`

---

## LibC Abstraction and Platform APIs

When building under `ZYAN_NO_LIBC`, Zycore provides internal fallbacks. When LibC is present, it exposes auxiliary OS integration layers:

- **Process Utilities (`include/Zycore/API/Process.h`)**: Implements instruction cache flushing via `ZyanProcessFlushInstructionCache`.
- **Terminal Control (`include/Zycore/API/Terminal.h`)**: Manages ANSI/VT100 escape sequences and TTY detection (`ZyanTerminalEnableVT100`, `ZyanTerminalIsTTY`).
- **Argument Parsing (`include/Zycore/ArgParse.h`)**: Provides robust command-line argument parsing routines (`ZyanArgParse`, `ZyanArgParseEx`) supporting boolean flags, value parameters, and required checks.

Sources: `third_party/zydis/dependencies/zycore/include/Zycore/API/Process.h:54-63`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Terminal.h:109-152`, `third_party/zydis/dependencies/zycore/include/Zycore/ArgParse.h:51-165`

---

