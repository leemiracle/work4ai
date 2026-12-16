<!-- source: DeepWiki mcp.deepwiki.com · repo c3lang/c3c · page 3 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/allocators.c3](lib/std/core/allocators.c3)
- [lib/std/core/ansi.c3](lib/std/core/ansi.c3)
- [lib/std/core/array.c3](lib/std/core/array.c3)
- [lib/std/core/builtin.c3](lib/std/core/builtin.c3)
- [test/test_suite/arrays/slice_negative.c3t](test/test_suite/arrays/slice_negative.c3t)
- [test/test_suite/builtins/exacts.c3t](test/test_suite/builtins/exacts.c3t)
- [test/test_suite/builtins/overflows.c3t](test/test_suite/builtins/overflows.c3t)
- [test/test_suite/builtins/reverse_builtin.c3t](test/test_suite/builtins/reverse_builtin.c3t)
- [test/test_suite/slices/slice_checks.c3t](test/test_suite/slices/slice_checks.c3t)
- [test/test_suite/slices/slice_comparison.c3t](test/test_suite/slices/slice_comparison.c3t)
- [test/test_suite/slices/slice_conv_byte.c3t](test/test_suite/slices/slice_conv_byte.c3t)
- [test/test_suite/slices/slice_negative_len.c3](test/test_suite/slices/slice_negative_len.c3)
- [test/test_suite/slices/slice_offset.c3t](test/test_suite/slices/slice_offset.c3t)
- [test/test_suite/slices/slice_offset_neg_end.c3t](test/test_suite/slices/slice_offset_neg_end.c3t)
- [test/test_suite/slices/slice_offset_neg_start.c3t](test/test_suite/slices/slice_offset_neg_start.c3t)
- [test/test_suite/slices/slice_optional.c3t](test/test_suite/slices/slice_optional.c3t)
- [test/unit/stdlib/core/allocators.c3](test/unit/stdlib/core/allocators.c3)
- [test/unit/stdlib/core/ansi.c3](test/unit/stdlib/core/ansi.c3)
- [test/unit/stdlib/core/array.c3](test/unit/stdlib/core/array.c3)
- [test/unit/stdlib/core/builtintests.c3](test/unit/stdlib/core/builtintests.c3)
- [test/unit/stdlib/net/url_encoding.c3](test/unit/stdlib/net/url_encoding.c3)

</details>



The C3 Standard Library provides essential functionality for C3 programming, serving as a foundation for application development. It offers core types, memory management, collections, I/O operations, networking, and platform integration capabilities under `lib/std/`. This document provides an overview of the library's structure, core components, and usage patterns.

For information about compiler internals, see [Compiler Internals](#2), and for build system details, see [Build and Testing Infrastructure](#4).

## Organization

The C3 Standard Library is organized into hierarchical modules that provide different functionality categories.

```mermaid
flowchart TD
    StdLib["C3 Standard Library\nstd::*"] --> Core["std::core\nFundamental types and operations"]
    StdLib --> Collections["std::collections\nData structures"]
    StdLib --> IO["std::io\nInput/output operations"]
    StdLib --> Net["std::net\nNetworking utilities"]
    StdLib --> Compression["std::compression\nCompression algorithms"]
    StdLib --> OS["std::os\nOperating system integration"]
    StdLib --> Math["std::math\nMathematical functions"]
    StdLib --> Threads["std::thread\nConcurrency primitives"]
    StdLib --> Libc["libc\nC Standard Library Bindings"]
    
    Core --> CoreMem["std::core::mem\nMemory management"]
    Core --> CoreString["std::core::string\nString types"]
    Core --> CoreBuiltin["std::core::builtin\nBuiltin language features"]
    Core --> CoreTypes["std::core::types\nType introspection"]
    Core --> CoreRuntime["std::core::runtime\nRuntime support & Reflection"]
    Core --> CoreEnv["std::core::env\nEnvironment constants"]
    
    IO --> IOPath["std::io::path\nPath handling"]
    IO --> IOFile["std::io::file\nFile operations"]
    
    CoreMem --> Allocators["std::core::mem::allocators\nAllocator implementations"]
```
Sources: [lib/std/core/builtin.c3:4-5](), [lib/std/core/runtime.c3:4-5](), [lib/std/core/env.c3:4](), [lib/std/core/mem.c3:4](), [lib/std/core/string.c3:1-2](), [lib/std/libc/libc.c3:4]()

## Core Types and Built-ins

### Type Introspection and Conversion
The `std::core::types` and `std::core::builtin` modules provide macros for type checking and safe casting. This includes checking for numerical properties and performing runtime type checks on `any` types using reflection metadata.

| Macro / Function | Purpose | Source |
| :--- | :--- | :--- |
| `anycast(v, $Type)` | Converts `any` to a pointer of `$Type` or returns `TYPE_MISMATCH` | [lib/std/core/builtin.c3:99-103]() |
| `any.to(self, $Type)` | Returns the value inside an `any` as `$Type` (safe check) | [lib/std/core/builtin.c3:111-115]() |
| `any.as(self, $Type)` | Force casts `any` to `$Type` (requires type match) | [lib/std/core/builtin.c3:123-126]() |
| `bitsizeof($Type)` | Returns the size of a type in bits | [lib/std/core/builtin.c3:64]() |
| `enum_by_name($Type, name)`| Look up an enum value by its string name | [test/unit/stdlib/core/builtintests.c3:24-29]() |

Sources: [lib/std/core/builtin.c3:64](), [lib/std/core/builtin.c3:99-126](), [test/unit/stdlib/core/builtintests.c3:24-29]()

### Comparison and Hashing
The library provides generic comparison macros that respect operator overloads and member functions.

```mermaid
flowchart LR
    subgraph CoreEntities ["Core Builtin Dispatch"]
        direction TB
        AnyCast["anycast(any v, $Type)"] --> MatchCheck["v.type == $Type"]
        AnyTo["any.to(self, $Type)"] --> DeferCast["*($Type*)self.ptr"]
        Bits["bitsizeof($Type)"] --> SizeEval["$Type::size * 8"]
    end
```
Sources: [lib/std/core/builtin.c3:64](), [lib/std/core/builtin.c3:99-103](), [lib/std/core/builtin.c3:111-115]()

## Major Subsystems and Modules

The standard library is partitioned into distinct functional domains. Below is a summary of each subsystem with pointers to their respective dedicated child pages.

### 3.1 Memory Management
Memory management is centered around the `Allocator` interface, supporting various strategies including heap allocation, dynamic arenas, temporary allocation pools via `@pool`, stack allocation (`@stack_mem`), tracking allocators, and virtual memory mapping. For details, see [Memory Management](#3.1).

Sources: [lib/std/core/allocators.c3:3-15]()

### 3.2 String Types and Operations
Provides foundational text processing types (`String`, `DString`, `ZString`, `WString`) alongside formatting utilities (`string::format`, `string::tformat`), substring operations, splitting, escaping, and UTF-8/UTF-16/UTF-32 conversion support. For details, see [String Types and Operations](#3.2).

Sources: [lib/std/core/string.c3:1-2]()

### 3.3 Collection Types
Contains dynamic data structures including `List`, `LinkedList`, `HashMap`, `HashSet`, `Deque`, `BitSet`, `RingBuffer`, `PriorityQueue`, `EnumSet`, `EnumMap`, and helper utilities like ranges, tuples, and optionals (`Maybe`). For details, see [Collection Types](#3.3).

Sources: [lib/std/collections/hashset.c3]()

### 3.4 I/O and Formatting
Manages streams, file descriptors, memory-mapped files (`mmap`), path manipulation (`std::io::path`), formatters, scanners, byte buffers, directory walking, and logging facilities. For details, see [I/O and Formatting](#3.4).

Sources: [lib/std/io/file.c3]()

### 3.5 Math Functions
Implements scalar and vector mathematics, matrix, quaternion, and complex number operations, big integer calculations, statistical distributions, easing functions, pseudo-random number generators, and generic sorting algorithms. For details, see [Math Functions](#3.5).

Sources: [lib/std/math/math.c3:1-245]()

### 3.6 Networking
Provides cross-platform socket abstractions (POSIX, Win32, BSD, Darwin), TCP/UDP socket handling, internet address resolution, URL parsing and encoding, and HTTP server utilities. For details, see [Networking](#3.6).

Sources: [test/unit/stdlib/net/url_encoding.c3:1-10]()

### 3.7 Concurrency and Threading
Defines primitives for multi-threaded execution including `Thread`, `Mutex`, `ConditionVariable`, `OnceFlag`, synchronization channels (buffered, unbuffered, oneshot, unbounded), thread pools, and task groups. For details, see [Concurrency and Threading](#3.7).

Sources: [resources/examples/benchmarks.c3:3-16]()

### 3.8 Platform Integration
Bridges C3 with underlying operating systems and C runtime libraries (`libc`), managing POSIX/Win32/macOS/Linux platform APIs, environment variables, process control, stack traces, and freestanding WASM initialization shims. For details, see [Platform Integration](#3.8).

Sources: [lib/std/core/runtime.c3:34-54](), [lib/std/libc/libc.c3:72-177]()

### 3.9 Hashing, Crypto and Encoding
Offers cryptographic hash functions (MD5, SHA variants, Blake2/3, Murmur, FNV, CRC), cryptographic primitives (Argon2, RC4, Keccak, HMAC), serialization formats (JSON, CSV, Base32/64, Hex, code pages), and compression algorithms (deflate, gzip, zip, QOI). For details, see [Hashing, Crypto and Encoding](#3.9).

Sources: [lib/std/hash/hash.c3]()

### 3.10 Time and Date
Handles clocks, monotonic/wall-clock time instances, `DateTime` structures, duration arithmetic, time string parsing/formatting, platform clock synchronization, and experimental scheduling tools. For details, see [Time and Date](#3.10).

Sources: [lib/std/time/time.c3]()

---

