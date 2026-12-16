<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 5 Standard Library · fetched 2026-11-17 -->

# Standard Life / Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/bool_spec.cr](spec/std/bool_spec.cr)
- [spec/std/class_spec.cr](spec/std/class_spec.cr)
- [spec/std/double_spec.cr](spec/std/double_spec.cr)
- [spec/std/kernel_spec.cr](spec/std/kernel_spec.cr)
- [spec/std/object_spec.cr](spec/std/object_spec.cr)
- [spec/std/reference_spec.cr](spec/std/reference_spec.cr)
- [spec/std/signal_spec.cr](spec/std/signal_spec.cr)
- [spec/std/struct_spec.cr](spec/std/struct_spec.cr)
- [spec/support/finalize.cr](spec/support/finalize.cr)
- [spec/support/process-utils-exe.cr](spec/support/process-utils-exe.cr)
- [src/bool.cr](src/bool.cr)
- [src/class.cr](src/class.cr)
- [src/compiler/crystal/codegen/crystal_llvm_builder.cr](src/compiler/crystal/codegen/crystal_llvm_builder.cr)
- [src/compiler/crystal/loader/mingw.cr](src/compiler/crystal/loader/mingw.cr)
- [src/crystal/main.cr](src/crystal/main.cr)
- [src/crystal/system/unix/main.cr](src/crystal/system/unix/main.cr)
- [src/crystal/system/wasi/lib_wasi.cr](src/crystal/system/wasi/lib_wasi.cr)
- [src/crystal/system/wasi/main.cr](src/crystal/system/wasi/main.cr)
- [src/crystal/system/win32/wmain.cr](src/crystal/system/win32/wmain.cr)
- [src/docs_main.cr](src/docs_main.cr)
- [src/empty.cr](src/empty.cr)
- [src/lib_c.cr](src/lib_c.cr)
- [src/nil.cr](src/nil.cr)
- [src/object.cr](src/object.cr)
- [src/prelude.cr](src/prelude.cr)
- [src/reference.cr](src/reference.cr)
- [src/signal.cr](src/signal.cr)
- [src/struct.cr](src/struct.cr)
- [src/union.cr](src/union.cr)
- [src/value.cr](src/value.cr)

</details>



## Purpose and Scope

The Crystal standard library provides the foundational types, data structures, and abstractions that form the building blocks of Crystal programs. It is organized in a layered architecture with clear separation of concerns:

- At the base are core types such as `Object` [src/object.cr:3-3](), `Reference` (for heap-allocated classes) [src/reference.cr:1-15](), `Value` and `Struct` (for stack-allocated types), and special types like `Nil` [src/nil.cr:1-2]() and `Bool`.
- On top of these lie primitive wrappers and text handling (`String`), numeric types, and collection abstractions.
- Higher-level abstractions like enumerables, I/O, concurrency, networking, and process management build on these foundations.
- Utilities such as serialization, logging, testing, and compression complement the core functionality.

This page provides a high-level overview of the standard library's organization and major subsystems. For in-depth technical details and API specifications, see the child pages listed below.

For details, see [Core Types Overview](#5.1), [String and Text Processing](#5.2), [Numeric Types](#5.3), [Collections](#5.4), [I/O Abstractions](#5.5), [File System Operations](#5.6), [Networking and HTTP](#5.7), [Serialization](#5.8), [Concurrency Primitives](#5.9), [Process and System](#5.10), [Security and Cryptography](#5.11), [Time and Date](#5.12), [Testing with Spec](#5.13), [Logging and CLI Utilities](#5.14), and [Compression and Templating](#5.15).

Sources: [src/prelude.cr:23-97](), [src/object.cr:3-3](), [src/reference.cr:1-15](), [src/nil.cr:1-2]()

---

## Architectural Organization

Crystal's standard library is designed in layers where each layer builds upon the preceding primitives, enabling modularity and separation of concerns.

Diagram: Standard Library Layered Architecture
```mermaid
graph TB
    subgraph Layer_1["Layer 1: Primitive Types"]
        Object["class Object (src/object.cr)"]
        Reference["class Reference (src/reference.cr)"]
        Value["class Value (src/value.cr)"]
        Struct["struct Struct (src/struct.cr)"]
        Bool["struct Bool (src/bool.cr)"]
        Nil["struct Nil (src/nil.cr)"]
    end

    subgraph Layer_2["Layer 2: Memory Structures"]
        String["class String (src/string.cr)"]
        SliceT["struct Slice(T) (src/slice.cr)"]
        PointerT["struct Pointer(T) (src/pointer.cr)"]
    end

    subgraph Layer_3["Layer 3: Collection Abstractions"]
        IndexableT["module Indexable(T) (src/indexable.cr)"]
        EnumerableT["module Enumerable(T) (src/enumerable.cr)"]
        IterableT["module Iterable(T) (src/iterable.cr)"]
        IteratorT["module Iterator(T) (src/iterator.cr)"]
    end

    subgraph Layer_4["Layer 4: Collections"]
        ArrayT["class Array(T) (src/array.cr)"]
        HashKV["class Hash(K, V) (src/hash.cr)"]
        SetT["struct Set(T) (src/set.cr)"]
        DequeT["class Deque(T) (src/deque.cr)"]
    end

    subgraph Layer_5["Layer 5: I/O System"]
        IO["abstract class IO (src/io.cr)"]
        File["class File (src/file.cr)"]
        Dir["class Dir (src/dir.cr)"]
    end

    Object --> Reference
    Object --> Value
    Object --> Class["class Class (src/class.cr)"]
    Value --> Struct
    Value --> Nil
    Value --> Bool

    IndexableT -.-> String
    IndexableT -.-> SliceT
    EnumerableT -.-> ArrayT
    EnumerableT -.-> HashKV

    IO --> File
```
Sources: [src/prelude.cr:23-97](), [src/object.cr:3-3](), [src/reference.cr:1-15](), [src/struct.cr:1-8](), [src/nil.cr:1-2]()

---

## Type Hierarchy and Module System

Crystal’s type system centers on a well-defined type hierarchy rooted in `Object` [src/object.cr:3-3](). The main lineage includes:

- **Object**: The root of all objects [src/object.cr:3-3]().
- **Reference**: Base class for heap-allocated classes [src/reference.cr:1-15]().
- **Value**: Base for value types which are copied by value.
- **Struct**: A value type used for stack-allocated data.
- **Nil**: Singleton type representing the absence of a value (`nil`) [src/nil.cr:1-2]().
- **Bool**: Boolean type with values `true` and `false`.
- **Class**: Represents the class objects themselves [src/class.cr:1-1]().

Important behaviors like equality (`==`) [src/object.cr:205-205](), hashing (`hash`) [src/object.cr:273-273](), and inspection (`inspect`) [src/reference.cr:114-114]() are defined in these base types. The macros for defining instance variables and their accessors (`getter`, `setter`, `property`) are provided in `Object` to simplify encapsulation [src/object.cr:5-200](). For detailed inheritance semantics, see [Core Types Overview](#5.1).

Sources: [src/object.cr:3-205](), [src/reference.cr:1-15](), [src/nil.cr:1-2](), [src/class.cr:1-1]()

---

## Property and Accessor Macros

The macros in `Object` facilitate declaring instance variables with getters and setters:

- `getter` defines read-only accessors [src/object.cr:15-15]().
- `setter` defines write accessors [src/object.cr:128-128]().
- `property` defines both getter and setter [src/object.cr:167-167]().

These support type specification, initial values, and lazy initialization via blocks [src/object.cr:83-112](). For detailed property handling, see [Core Types Overview](#5.1).

Sources: [src/object.cr:5-200](), [spec/std/object_spec.cr:245-290]()

---

## Runtime Initialization and Program Entry

Crystal programs start running through a standardized main function defined in the `Crystal` module (`Crystal.main`) [src/crystal/main.cr:79-95](). This function:

- Initializes the garbage collector (`GC.init`) [src/crystal/main.cr:82-82]().
- Sets up runtime components (`Thread.init`, `Fiber.init`, `Crystal::Once.init`) [src/crystal/main.cr:101-103]().
- Invokes user code (`Crystal.main_user_code`) [src/crystal/main.cr:172-174]().
- Runs `at_exit` handlers [src/crystal/main.cr:108-108]().
- Flushes standard output and error [src/crystal/main.cr:115-116]().

Diagram: Program Initialization Flow
```mermaid
sequenceDiagram
    participant C as "fun main (src/crystal/system/unix/main.cr)"
    participant CM as "Crystal.main (src/crystal/main.cr)"
    participant GC as "GC.init"
    participant RT as "Crystal.init_runtime"
    participant UC as "Crystal.main_user_code"
    participant AE as "Crystal::AtExitHandlers.run"

    C->>CM: "main(argc, argv)"
    CM->>GC: "GC.init"
    CM->>RT: "Thread/Fiber/Once.init"
    CM->>UC: "__crystal_main(argc, argv)"
    UC->>CM: "user code executes"
    CM->>AE: "run exit handlers"
    CM-->>C: "status"
```
Sources: [src/crystal/main.cr:79-199](), [src/crystal/system/unix/main.cr:1-10]()

---

## Signals and System Integration

The `Signal` enum provides platform-dependent signal handling [src/signal.cr:49-155](). On POSIX systems, signals are dispatched to the event loop and processed in a dedicated fiber [src/signal.cr:3-7]().

- `Signal#trap` sets a handler for a specific signal [src/signal.cr:110-118]().
- `Signal#reset` restores the OS default action [src/signal.cr:143-145]().
- `Crystal::System::Signal` handles the low-level delivery mechanics.

For process and system details, see [Process and System](#5.10).

Sources: [src/signal.cr:3-155]()

---

## Collection Types Architecture

Collection types implement rich interfaces defined by modules such as `Enumerable(T)` and `Indexable(T)`.

- `Array(T)` is the primary dynamic array type [src/prelude.cr:39-39]().
- `Hash(K, V)` provides key-value mapping [src/prelude.cr:61-61]().
- `Set(T)` stores unique elements [src/prelude.cr:82-82]().
- `Deque(T)` supports double-ended queue operations [src/prelude.cr:50-50]().
- `Slice(T)` is a pointer to a memory region [src/prelude.cr:86-86]().

For detailed usage, see [Collections](#5.4).

Sources: [src/prelude.cr:39-86]()

---

## I/O and System Components

The I/O subsystem is organized around `IO` as the abstract base class [src/prelude.cr:64-64]().

- `File` and `Dir` support file system operations [src/prelude.cr:58-58](), [src/prelude.cr:51-51]().
- `Process` manages child processes, spawning, and environment access [src/prelude.cr:75-75]().
- `Time` provides high-resolution time and date handling [src/prelude.cr:92-92]().

For detailed documentation, see [I/O Abstractions](#5.5), [File System Operations](#5.6), and [Process and System](#5.10).

Sources: [src/prelude.cr:51-92]()

---

# References

- `src/object.cr`
- `src/reference.cr`
- `src/value.cr`
- `src/struct.cr`
- `src/nil.cr`
- `src/bool.cr`
- `src/class.cr`
- `src/prelude.cr`
- `src/crystal/main.cr`
- `src/signal.cr`
- `src/crystal/system/unix/main.cr`
- `spec/std/object_spec.cr`

---

