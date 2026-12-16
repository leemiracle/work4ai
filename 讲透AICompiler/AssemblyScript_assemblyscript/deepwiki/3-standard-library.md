<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 3 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [src/builtins.ts](src/builtins.ts)
- [std/assembly.json](std/assembly.json)
- [std/assembly/builtins.ts](std/assembly/builtins.ts)
- [std/assembly/index.d.ts](std/assembly/index.d.ts)
- [std/assembly/rt/index.d.ts](std/assembly/rt/index.d.ts)
- [std/assembly/rt/stub.ts](std/assembly/rt/stub.ts)
- [std/portable.json](std/portable.json)
- [tests/compiler/builtins.ts](tests/compiler/builtins.ts)
- [tsconfig-base.json](tsconfig-base.json)

</details>



The AssemblyScript Standard Library provides fundamental types, data structures, and utility functions necessary for writing WebAssembly applications. It serves as the foundation for AssemblyScript programs, offering functionality comparable to standard libraries in other languages while being specifically optimized for WebAssembly's needs.

This document provides a high-level overview of the core types, built-in functions, and components. For deep technical details on specific modules, refer to the child pages linked in each section.

## Core Types and Type System

AssemblyScript's type system is designed to provide static type safety while targeting WebAssembly's primitive types. The types are defined as global declarations that the compiler maps to specific Wasm types or managed objects.

### Integer and Floating-Point Types
AssemblyScript provides a comprehensive set of integer types with explicit bit widths and floating-point types.

| Type | Description | Size | Wasm Type |
| :--- | :--- | :--- | :--- |
| `i8`, `u8` | 8-bit signed/unsigned integer | 1 byte | `i32` |
| `i16`, `u16` | 16-bit signed/unsigned integer | 2 bytes | `i32` |
| `i32`, `u32` | 32-bit signed/unsigned integer | 4 bytes | `i32` |
| `i64`, `u64` | 64-bit signed/unsigned integer | 8 bytes | `i64` |
| `isize`, `usize` | Pointer-sized integer | 4/8 bytes | `i32`/`i64` |
| `f32` | 32-bit IEEE 754 float | 4 bytes | `f32` |
| `f64` | 64-bit IEEE 754 float | 8 bytes | `f64` |

Sources: [std/assembly/index.d.ts:10-35](), [std/assembly/builtins.ts:277-337]()

### Reference and Special Types
Beyond numeric primitives, the library defines types for SIMD and WebAssembly reference types.

| Type | Description |
| :--- | :--- |
| `v128` | 128-bit vector type for SIMD operations |
| `funcref` | Canonical nullable function reference |
| `externref` | Canonical nullable external reference |
| `anyref` | Canonical nullable any reference |
| `stringref` | Nullable string reference (requires `stringref` feature) |

Sources: [std/assembly/index.d.ts:36-81]()

## Built-in Functions and Constants

Many standard library functions are marked with the `@builtin` decorator. The compiler recognizes these and emits specific WebAssembly opcodes instead of function calls.

### Builtin Mapping Overview
The following diagram illustrates how high-level builtin names in the source code map to internal compiler identifiers and eventually to WebAssembly functionality.

**Title: Builtin Entity Mapping**
```mermaid
graph TD
    subgraph "AssemblyScript Source Space"
        SRC_CLZ["clz<T>(val)"]
        SRC_ABS["abs<T>(val)"]
        SRC_SIZE["sizeof<T>()"]
    end

    subgraph "Compiler Identifier Space (BuiltinNames)"
        BN_CLZ["~lib/builtins/clz"]
        BN_ABS["~lib/builtins/abs"]
        BN_SIZEOF["~lib/builtins/sizeof"]
    end

    subgraph "WebAssembly Instruction Space"
        WASM_CLZ["i32.clz / i64.clz"]
        WASM_ABS["f32.abs / f64.abs"]
        WASM_CONST["i32.const (evaluated)"]
    end

    SRC_CLZ --> BN_CLZ
    SRC_ABS --> BN_ABS
    SRC_SIZE --> BN_SIZEOF

    BN_CLZ --> WASM_CLZ
    BN_ABS --> WASM_ABS
    BN_SIZEOF --> WASM_CONST
```
Sources: [std/assembly/builtins.ts:71-168](), [src/builtins.ts:155-188]()

### Compiler Hints and Constants
The library exposes constants that allow code to adapt to the compilation environment, such as `ASC_TARGET` (0=JS, 1=WASM32, 2=WASM64) and feature flags like `ASC_FEATURE_SIMD`.

Sources: [std/assembly/index.d.ts:85-138]()

## Library Components

The standard library is partitioned into several specialized modules.

### Collections and Strings
The library provides `Array<T>`, `StaticArray<T>`, and `String`. These are managed objects that integrate with the garbage collector via internal visitors. Strings are UTF-16 encoded by default, matching JavaScript's behavior.
For details, see [Array and String](#3.1) and [String and Number Utilities](#3.5).

Sources: [std/assembly/builtins.ts:31-35](), [std/assembly/builtins.ts:183-183]()

### Math and Numerics
Mathematical operations are split between native WebAssembly opcodes (like `sqrt`, `abs`, `ceil`) and a software-based math library for complex functions (like `sin`, `exp`, `log`).
For details, see [Math Library](#3.2).

Sources: [std/assembly/builtins.ts:91-127]()

### Typed Arrays and Buffers
AssemblyScript implements the full suite of `TypedArray` classes (e.g., `Uint8Array`, `Float64Array`) and `ArrayBuffer`. These share a common memory layout, allowing for efficient data manipulation and interoperability with JavaScript.
For details, see [TypedArrays](#3.3).

### Date and Time
The `Date` class provides epoch time handling and UTC/local time conversions, mirroring the JavaScript `Date` API.
For details, see [Date](#3.4).

## Runtime and Memory Management

AssemblyScript includes a runtime that handles memory allocation and garbage collection. It supports multiple runtime modes:
- **Stub**: A minimal allocator that never frees memory, intended for short-lived or memory-constrained modules.
- **Incremental (ITCMS)**: A sophisticated incremental mark-and-sweep garbage collector.

The runtime interface includes low-level functions like `__new`, `__pin`, and `__collect`.

**Title: Runtime Allocation Flow**
```mermaid
graph LR
    subgraph "Allocation Interface"
        USER["User Code: new MyClass()"]
        NEW["__new(size, id)"]
    end

    subgraph "Runtime Implementation"
        STUB["rt/stub.ts"]
        ALLOC["__alloc(size)"]
        MEM["memory.grow / memory.copy"]
    end

    USER --> NEW
    NEW --> STUB
    STUB --> ALLOC
    ALLOC --> MEM
```
Sources: [std/assembly/rt/stub.ts:32-103](), [std/assembly/rt/index.d.ts:1-23]()

For details, see [Runtime and Memory Management](#3.6) and [Memory Management](#6).

---

