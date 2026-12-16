<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 5 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/src/library/stdlib-blurb.etex](manual/src/library/stdlib-blurb.etex)
- [manual/tests/README.md](manual/tests/README.md)
- [manual/tests/check-stdlib-modules](manual/tests/check-stdlib-modules)
- [runtime/array.c](runtime/array.c)
- [stdlib/.depend](stdlib/.depend)
- [stdlib/StdlibModules](stdlib/StdlibModules)
- [stdlib/array.ml](stdlib/array.ml)
- [stdlib/array.mli](stdlib/array.mli)
- [stdlib/arrayLabels.mli](stdlib/arrayLabels.mli)
- [stdlib/bytes.ml](stdlib/bytes.ml)
- [stdlib/bytes.mli](stdlib/bytes.mli)
- [stdlib/bytesLabels.mli](stdlib/bytesLabels.mli)
- [stdlib/char.ml](stdlib/char.ml)
- [stdlib/char.mli](stdlib/char.mli)
- [stdlib/dynarray.ml](stdlib/dynarray.ml)
- [stdlib/dynarray.mli](stdlib/dynarray.mli)
- [stdlib/float.ml](stdlib/float.ml)
- [stdlib/float.mli](stdlib/float.mli)
- [stdlib/list.ml](stdlib/list.ml)
- [stdlib/list.mli](stdlib/list.mli)
- [stdlib/listLabels.mli](stdlib/listLabels.mli)
- [stdlib/std_exit.mli](stdlib/std_exit.mli)
- [stdlib/stdlib.ml](stdlib/stdlib.ml)
- [stdlib/stdlib.mli](stdlib/stdlib.mli)
- [stdlib/string.ml](stdlib/string.ml)
- [stdlib/string.mli](stdlib/string.mli)
- [stdlib/stringLabels.mli](stdlib/stringLabels.mli)
- [stdlib/templates/float.template.mli](stdlib/templates/float.template.mli)
- [stdlib/templates/floatarraylabeled.template.mli](stdlib/templates/floatarraylabeled.template.mli)
- [testsuite/tests/array-functions/test.ml](testsuite/tests/array-functions/test.ml)
- [testsuite/tests/array-functions/test.reference](testsuite/tests/array-functions/test.reference)
- [testsuite/tests/lib-array/test_array.ml](testsuite/tests/lib-array/test_array.ml)
- [testsuite/tests/lib-dynarray/heap_sort.ml](testsuite/tests/lib-dynarray/heap_sort.ml)
- [testsuite/tests/lib-dynarray/test.ml](testsuite/tests/lib-dynarray/test.ml)
- [testsuite/tests/lib-floatarray/floatarray.ml](testsuite/tests/lib-floatarray/floatarray.ml)
- [testsuite/tests/lib-list/test.ml](testsuite/tests/lib-list/test.ml)
- [testsuite/tests/lib-string/test_string.ml](testsuite/tests/lib-string/test_string.ml)
- [testsuite/tests/lib-string/test_string.reference](testsuite/tests/lib-string/test_string.reference)

</details>



The OCaml Standard Library provides essential functionality for OCaml programs with modules implementing fundamental data structures, utilities, I/O, and interaction with the system environment. It serves as the foundational codebase that most OCaml projects depend on, offering both immutable and mutable collections, numeric types, exception definitions, and concurrency primitives among others.

The library is structured into a core part (`stdlib/`) automatically available to all programs and some optional or platform-specific extensions (such as `Unix`) that must be explicitly linked.

## Overview of Standard Library

At a high level, the standard library is a collection of modules covering wide areas from collection types to formatted I/O and system primitives, organized in a manner that supports both ease of use and efficient implementation.

### Logical Organization and Key Components

The following graph depicts major categories of the standard library linked to prominent modules and their source files:

```mermaid
graph TD
    subgraph "Core Standard Library (stdlib/)"
        STDLIB["Stdlib Module<br/>stdlib.mli"]
        LIST["List Operations<br/>list.ml / list.mli"]
        ARRAY["Array Operations<br/>array.ml / array.mli"]
        DYN["Dynamic Arrays<br/>dynarray.ml / dynarray.mli"]
        STRING["String & Bytes<br/>string.ml / bytes.ml"]
    end
    
    subgraph "Formatted I/O Subsystem"
        FORMAT["Format Module<br/>format.mli"]
        PRINTF["Printf Module<br/>printf.mli"]
        INTERNAL["Internal Formatter<br/>camlinternalFormat.ml"]
    end
    
    subgraph "Runtime & System"
        SYS["Sys Module<br/>sys.mli"]
        DOMAIN["Domain (Multicore)<br/>domain.mli"]
        ATOMIC["Atomic<br/>atomic.mli"]
    end

    STDLIB --> LIST
    STDLIB --> ARRAY
    STDLIB --> STRING
    PRINTF --> INTERNAL
    FORMAT --> INTERNAL
    ARRAY --> DYN
```

This structure clarifies how the core data structures like lists, arrays, and strings fit under the main implicit `Stdlib` module, and how formatted I/O and system interaction form separate, though interconnected, subsystems.

Sources:  
- [stdlib/stdlib.mli:16-26]()  
- [stdlib/array.ml:16-34]()  
- [stdlib/list.ml:16-19]()  
- [stdlib/dynarray.mli:18-43]()  
- [stdlib/string.mli:24-71]()

## Core Library Components

The core of the standard library is a comprehensive set of modules offering essential data types and algorithms. Many modules have corresponding signatures with documentation and labeled argument versions for convenient use.

### Important Core Modules and Usage

| Module | Description | Implementation References |
|--------|-------------|---------------------------|
| `Stdlib` | Base operators, exceptions, and implicitly opened definitions | [stdlib/stdlib.mli]() |
| `List` | Functional linked lists with recursive and tail-recursive functions | [stdlib/list.ml:55-115]() |
| `Array` | Mutable fixed-length arrays, including optimized float arrays | [stdlib/array.ml:16-44]() |
| `Dynarray` | Dynamic arrays that support extension and truncation | [stdlib/dynarray.ml:18-90]() |
| `String` | Immutable byte sequences, typically UTF-8 encoded string operations | [stdlib/string.mli:24-71]() |
| `Bytes` | Mutable byte sequences, similar API to String but mutable | [stdlib/bytes.mli]() |
| `Seq` | On-demand sequences for lazy iteration and composition | [stdlib/seq.mli]() |

Modules like the `List`, `Array`, and `Dynarray` serve different needs: `List` for purely functional programming, `Array` for random-access fixed containers, and `Dynarray` for efficient dynamic collections with fast indexing.

### Concurrency and Parallelism Support

With OCaml’s move toward multicore support, the standard library includes modules like `Domain` for parallel execution domains and `Atomic` for atomic concurrency primitives, enabling thread-safe shared state and parallel computation patterns.

For detailed descriptions, see the child page [Core Library Components](#5.1).

Sources:  
- [stdlib/stdlib.mli:28-118]()  
- [stdlib/list.ml:110-115]()  
- [stdlib/array.ml:16-44]()  
- [stdlib/dynarray.ml:18-90]()  

## Formatted I/O System

OCaml’s standard library provides a powerful and extensible formatted I/O subsystem supporting both simple and advanced pretty-printing techniques.

### System Architecture & Modules

The formatting system is based on an internal generalized algebraic datatype (GADT) that represents format strings with strong typing, enabling safety and expressivity.

```mermaid
graph LR
    UserCode["User Code"] -- "%d %s" --> PRINTF["Printf.printf (printf.mli)"]
    UserCode -- "@[ @]" --> FORMAT["Format.printf (format.mli)"]
    
    PRINTF --> CIF["camlinternalFormat.ml"]
    FORMAT --> CIF
    
    CIF --> CIFB["camlinternalFormatBasics.mli<br/>(type format6)"]
```

- The `Printf` module offers convenient, type-safe formatting for simple needs.
- The `Format` module builds on this, presenting a sophisticated box and pretty-printing mechanism with fine-grained control of indentation and line breaks.
- Both rely on internal modules such as `camlinternalFormat` and the format string definition in `camlinternalFormatBasics` for implementing the type-safe GADT based format representation.

For deeper insight, see [Formatted I/O System](#5.2).

Sources:  
- [stdlib/format.mli:16-57]()  
- [stdlib/printf.mli:18-127]()  
- [stdlib/camlinternalFormat.ml:110-127]()  
- [stdlib/camlinternalFormatBasics.mli:1-135]()  

## Unix Interface and System Access

Beyond the core library, OCaml offers system-level interaction primarily through the `Unix` module, located in `otherlibs/unix`.

- `Unix` exposes POSIX-like system functions (file operations, process control, sockets, signals).
- The `Sys` module in core offers platform-independent system queries and environment control.
- Additional support includes `Filename` for portable filename manipulations.

These modules enable OCaml programs to perform OS-level operations, essential for system programming and interoperability.

For detailed coverage, see [Unix Interface](#5.3).

Sources:  
- [otherlibs/unix/unix.mli]()  
- [stdlib/sys.mli]()  

## Build and Implementation Details

The standard library is bootstrapped carefully, with strict dependency ordering to avoid circularity. Several modules use `external` declarations to bind OCaml functions to low-level primitives or C runtime functions (e.g., `%array_safe_get` for safe array indexing).

Modules have variant implementations to optimize common use-cases, for example, the `Array` module contains a specialized submodule for efficient float arrays.

The internal dependency graph reflected in `.depend` files enforces build order and correctness.

Sources:  
- [stdlib/.depend]()  
- [stdlib/array.ml:21-34]()  
- [stdlib/string.ml:24-28]()  

---

This overview sets the conceptual map of the standard library modules and their role in the OCaml ecosystem. For comprehensive practical details and API specifications, refer to the dedicated child pages linked throughout this document.

---

