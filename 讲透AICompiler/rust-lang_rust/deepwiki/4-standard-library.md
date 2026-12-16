<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 4 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mailmap](.mailmap)
- [library/alloc/src/boxed.rs](library/alloc/src/boxed.rs)
- [library/alloc/src/boxed/thin.rs](library/alloc/src/boxed/thin.rs)
- [library/alloc/src/collections/binary_heap/mod.rs](library/alloc/src/collections/binary_heap/mod.rs)
- [library/alloc/src/collections/btree/map.rs](library/alloc/src/collections/btree/map.rs)
- [library/alloc/src/collections/btree/map/entry.rs](library/alloc/src/collections/btree/map/entry.rs)
- [library/alloc/src/collections/btree/set.rs](library/alloc/src/collections/btree/set.rs)
- [library/alloc/src/collections/btree/set/entry.rs](library/alloc/src/collections/btree/set/entry.rs)
- [library/alloc/src/collections/linked_list.rs](library/alloc/src/collections/linked_list.rs)
- [library/alloc/src/collections/linked_list/tests.rs](library/alloc/src/collections/linked_list/tests.rs)
- [library/alloc/src/collections/mod.rs](library/alloc/src/collections/mod.rs)
- [library/alloc/src/collections/vec_deque/drain.rs](library/alloc/src/collections/vec_deque/drain.rs)
- [library/alloc/src/collections/vec_deque/extract_if.rs](library/alloc/src/collections/vec_deque/extract_if.rs)
- [library/alloc/src/collections/vec_deque/into_iter.rs](library/alloc/src/collections/vec_deque/into_iter.rs)
- [library/alloc/src/collections/vec_deque/iter.rs](library/alloc/src/collections/vec_deque/iter.rs)
- [library/alloc/src/collections/vec_deque/iter_mut.rs](library/alloc/src/collections/vec_deque/iter_mut.rs)
- [library/alloc/src/collections/vec_deque/mod.rs](library/alloc/src/collections/vec_deque/mod.rs)
- [library/alloc/src/collections/vec_deque/spec_extend.rs](library/alloc/src/collections/vec_deque/spec_extend.rs)
- [library/alloc/src/collections/vec_deque/spec_from_iter.rs](library/alloc/src/collections/vec_deque/spec_from_iter.rs)
- [library/alloc/src/collections/vec_deque/splice.rs](library/alloc/src/collections/vec_deque/splice.rs)
- [library/alloc/src/collections/vec_deque/tests.rs](library/alloc/src/collections/vec_deque/tests.rs)
- [library/alloc/src/lib.rs](library/alloc/src/lib.rs)
- [library/alloc/src/raw_vec/mod.rs](library/alloc/src/raw_vec/mod.rs)
- [library/alloc/src/slice.rs](library/alloc/src/slice.rs)
- [library/alloc/src/str.rs](library/alloc/src/str.rs)
- [library/alloc/src/string.rs](library/alloc/src/string.rs)
- [library/alloc/src/sync.rs](library/alloc/src/sync.rs)
- [library/alloc/src/vec/cow.rs](library/alloc/src/vec/cow.rs)
- [library/alloc/src/vec/drain.rs](library/alloc/src/vec/drain.rs)
- [library/alloc/src/vec/extract_if.rs](library/alloc/src/vec/extract_if.rs)
- [library/alloc/src/vec/in_place_collect.rs](library/alloc/src/vec/in_place_collect.rs)
- [library/alloc/src/vec/in_place_drop.rs](library/alloc/src/vec/in_place_drop.rs)
- [library/alloc/src/vec/into_iter.rs](library/alloc/src/vec/into_iter.rs)
- [library/alloc/src/vec/mod.rs](library/alloc/src/vec/mod.rs)
- [library/alloc/src/vec/peek_mut.rs](library/alloc/src/vec/peek_mut.rs)
- [library/alloc/src/vec/spec_extend.rs](library/alloc/src/vec/spec_extend.rs)
- [library/alloc/src/vec/spec_from_elem.rs](library/alloc/src/vec/spec_from_elem.rs)
- [library/alloc/src/vec/spec_from_iter.rs](library/alloc/src/vec/spec_from_iter.rs)
- [library/alloc/src/vec/spec_from_iter_nested.rs](library/alloc/src/vec/spec_from_iter_nested.rs)
- [library/alloc/src/vec/splice.rs](library/alloc/src/vec/splice.rs)
- [library/alloctests/lib.rs](library/alloctests/lib.rs)
- [library/alloctests/testing/crash_test.rs](library/alloctests/testing/crash_test.rs)
- [library/alloctests/testing/macros.rs](library/alloctests/testing/macros.rs)
- [library/alloctests/testing/mod.rs](library/alloctests/testing/mod.rs)
- [library/alloctests/tests/arc.rs](library/alloctests/tests/arc.rs)
- [library/alloctests/tests/boxed.rs](library/alloctests/tests/boxed.rs)
- [library/alloctests/tests/collections/binary_heap.rs](library/alloctests/tests/collections/binary_heap.rs)
- [library/alloctests/tests/lib.rs](library/alloctests/tests/lib.rs)
- [library/alloctests/tests/rc.rs](library/alloctests/tests/rc.rs)
- [library/alloctests/tests/str.rs](library/alloctests/tests/str.rs)
- [library/alloctests/tests/testing/mod.rs](library/alloctests/tests/testing/mod.rs)
- [library/alloctests/tests/vec.rs](library/alloctests/tests/vec.rs)
- [library/alloctests/tests/vec_deque.rs](library/alloctests/tests/vec_deque.rs)
- [library/core/src/ascii.rs](library/core/src/ascii.rs)
- [library/core/src/cell.rs](library/core/src/cell.rs)
- [library/core/src/char/convert.rs](library/core/src/char/convert.rs)
- [library/core/src/char/methods.rs](library/core/src/char/methods.rs)
- [library/core/src/char/mod.rs](library/core/src/char/mod.rs)
- [library/core/src/escape.rs](library/core/src/escape.rs)
- [library/core/src/lib.rs](library/core/src/lib.rs)
- [library/core/src/num/imp/diy_float.rs](library/core/src/num/imp/diy_float.rs)
- [library/core/src/num/imp/overflow_panic.rs](library/core/src/num/imp/overflow_panic.rs)
- [library/core/src/num/int_macros.rs](library/core/src/num/int_macros.rs)
- [library/core/src/num/mod.rs](library/core/src/num/mod.rs)
- [library/core/src/num/nonzero.rs](library/core/src/num/nonzero.rs)
- [library/core/src/num/traits.rs](library/core/src/num/traits.rs)
- [library/core/src/num/uint_macros.rs](library/core/src/num/uint_macros.rs)
- [library/core/src/pin.rs](library/core/src/pin.rs)
- [library/core/src/ptr/const_ptr.rs](library/core/src/ptr/const_ptr.rs)
- [library/core/src/ptr/mod.rs](library/core/src/ptr/mod.rs)
- [library/core/src/ptr/mut_ptr.rs](library/core/src/ptr/mut_ptr.rs)
- [library/core/src/ptr/non_null.rs](library/core/src/ptr/non_null.rs)
- [library/core/src/slice/ascii.rs](library/core/src/slice/ascii.rs)
- [library/core/src/slice/mod.rs](library/core/src/slice/mod.rs)
- [library/core/src/slice/raw.rs](library/core/src/slice/raw.rs)
- [library/core/src/str/converts.rs](library/core/src/str/converts.rs)
- [library/core/src/str/iter.rs](library/core/src/str/iter.rs)
- [library/core/src/str/mod.rs](library/core/src/str/mod.rs)
- [library/core/src/str/pattern.rs](library/core/src/str/pattern.rs)
- [library/core/src/sync/atomic.rs](library/core/src/sync/atomic.rs)
- [library/core/src/ub_checks.rs](library/core/src/ub_checks.rs)
- [library/core/src/unicode/mod.rs](library/core/src/unicode/mod.rs)
- [library/core/src/unicode/unicode_data.rs](library/core/src/unicode/unicode_data.rs)
- [library/coretests/benches/ascii.rs](library/coretests/benches/ascii.rs)
- [library/coretests/benches/char/methods.rs](library/coretests/benches/char/methods.rs)
- [library/coretests/benches/str.rs](library/coretests/benches/str.rs)
- [library/coretests/benches/str/eq_ignore_ascii_case.rs](library/coretests/benches/str/eq_ignore_ascii_case.rs)
- [library/coretests/tests/char.rs](library/coretests/tests/char.rs)
- [library/coretests/tests/lib.rs](library/coretests/tests/lib.rs)
- [library/coretests/tests/num/int_macros.rs](library/coretests/tests/num/int_macros.rs)
- [library/coretests/tests/num/uint_macros.rs](library/coretests/tests/num/uint_macros.rs)
- [library/coretests/tests/unicode.rs](library/coretests/tests/unicode.rs)
- [library/coretests/tests/unicode/test_data.rs](library/coretests/tests/unicode/test_data.rs)
- [library/std/src/collections/hash/map.rs](library/std/src/collections/hash/map.rs)
- [library/std/src/collections/hash/set.rs](library/std/src/collections/hash/set.rs)
- [library/std/src/lib.rs](library/std/src/lib.rs)
- [src/tools/unicode-table-generator/Cargo.toml](src/tools/unicode-table-generator/Cargo.toml)
- [src/tools/unicode-table-generator/src/cascading_map.rs](src/tools/unicode-table-generator/src/cascading_map.rs)
- [src/tools/unicode-table-generator/src/case_mapping.rs](src/tools/unicode-table-generator/src/case_mapping.rs)
- [src/tools/unicode-table-generator/src/fmt_helpers.rs](src/tools/unicode-table-generator/src/fmt_helpers.rs)
- [src/tools/unicode-table-generator/src/main.rs](src/tools/unicode-table-generator/src/main.rs)
- [src/tools/unicode-table-generator/src/range_search.rs](src/tools/unicode-table-generator/src/range_search.rs)
- [src/tools/unicode-table-generator/src/raw_emitter.rs](src/tools/unicode-table-generator/src/raw_emitter.rs)
- [src/tools/unicode-table-generator/src/skiplist.rs](src/tools/unicode-table-generator/src/skiplist.rs)
- [tests/assembly-llvm/slice-is-ascii.rs](tests/assembly-llvm/slice-is-ascii.rs)
- [tests/codegen-llvm/lib-optimizations/append-elements.rs](tests/codegen-llvm/lib-optimizations/append-elements.rs)
- [tests/codegen-llvm/lib-optimizations/eq_ignore_ascii_case.rs](tests/codegen-llvm/lib-optimizations/eq_ignore_ascii_case.rs)
- [tests/codegen-llvm/vec-into-iter-drops.rs](tests/codegen-llvm/vec-into-iter-drops.rs)
- [tests/rustdoc-js-std/doc-alias-use.js](tests/rustdoc-js-std/doc-alias-use.js)
- [tests/ui/imports/issue-114682-3.stderr](tests/ui/imports/issue-114682-3.stderr)
- [tests/ui/numbers-arithmetic/overflowing-pow-signed.rs](tests/ui/numbers-arithmetic/overflowing-pow-signed.rs)
- [tests/ui/numbers-arithmetic/overflowing-pow-unsigned.rs](tests/ui/numbers-arithmetic/overflowing-pow-unsigned.rs)

</details>



This page outlines the roles of `core`, `alloc`, and `std`, how their APIs fit together, and where to find deeper coverage. It is a parent page: for implementation and build details, follow the child-page links below.

- [Library Architecture (core, alloc, std)](#4.1) — Crate relationships, sysroot layout, and runtime support.
- [Primitive Types and Operations](#4.2) — Primitive methods, slices and strings, formatting, and related APIs.
- [Smart Pointers and Collections](#4.3) — Heap ownership, shared ownership, and collections.
- [Dependency Management and Workspace Configuration](#4.4) — Workspace configuration, dependencies, and shim crates.
- [Platform Abstractions and OS Integration](#4.5) — Operating-system APIs and platform-specific implementations.
- [SIMD and Architecture-Specific Intrinsics](#4.6) — Architecture-specific intrinsics and SIMD.

Sources: [library/core/src/lib.rs:1-14](), [library/alloc/src/lib.rs:1-9](), [library/std/src/lib.rs:1-12]()

---

## Overview

Rust’s library APIs are organized in layers. `core` supplies portable, minimal building blocks without heap allocation or I/O; `alloc` adds heap-backed ownership and collections; and `std` provides the standard library available to crates by default. `std` documents APIs from across these layers, including primitive methods, modules, macros, and the prelude. For details on how the crates are arranged and built, see [Library Architecture (core, alloc, std)](#4.1).

| Crate | Source location | High-level role |
|---|---|---|
| `core` | `library/core/` | Portable foundation for language and library building blocks; has no heap-allocation, concurrency, or I/O facilities. [library/core/src/lib.rs:3-14]() |
| `alloc` | `library/alloc/` | Heap allocation, smart pointers, and collections; usable without `std` when the required allocator is available. [library/alloc/src/lib.rs:1-9]() |
| `std` | `library/std/` | Default library crate for Rust crates, with APIs including I/O and multithreading. [library/std/src/lib.rs:3-12]() |

Sources: [library/core/src/lib.rs:3-14](), [library/alloc/src/lib.rs:1-9](), [library/std/src/lib.rs:3-12]()

---

## Crate Dependency Diagram

The following diagram summarizes the library-layer relationship documented by the crate roots. It is a conceptual overview rather than a complete build or sysroot dependency graph.

```mermaid
graph TD
    std["std\nlibrary/std/src/lib.rs"]
    alloc["alloc\nlibrary/alloc/src/lib.rs"]
    core["core\nlibrary/core/src/lib.rs"]
    std --> alloc
    std --> core
    alloc --> core
```

`core` is the minimal foundation, `alloc` adds heap-backed facilities, and `std` is the default standard-library interface. For the precise build ordering and sysroot contents, see [Library Architecture (core, alloc, std)](#4.1).

Sources: [library/std/src/lib.rs:3-12](), [library/alloc/src/lib.rs:1-9](), [library/core/src/lib.rs:3-14]()

---

## The `core` Crate

`core` is a platform-agnostic foundation for Rust libraries. Its documentation describes it as dependency-free, with no links to upstream or system libraries or libc; it does not provide heap allocation, concurrency, or I/O. The crate root uses `#![no_core]`. For primitive APIs and operations, see [Primitive Types and Operations](#4.2).

The crate documents assumptions about memory-operation symbols, a consumer-provided panic handler, and `rust_eh_personality`. These are runtime and integration concerns; see [Library Architecture (core, alloc, std)](#4.1) for the broader relationship to sysroot support.

### Environment Assumptions

| Symbol or mechanism | Role described by `core` |
|---|---|
| `memcpy`, `memmove`, `memset`, `memcmp`, `bcmp`, `strlen` | Core memory routines generated by Rust codegen backends or provided by `compiler_builtins`. [library/core/src/lib.rs:21-35]() |
| `#[panic_handler]` | A panic handler that consumers of `core` provide; it must not return. [library/core/src/lib.rs:37-39]() |
| `rust_eh_personality` | A personality function used by compiler failure mechanisms. [library/core/src/lib.rs:41-44]() |

Sources: [library/core/src/lib.rs:21-44]()

### Key Components

`core` contains primitive and foundational APIs, including integer methods, `NonZero`, and slice operations. Integer method implementations are generated through macros such as `uint_impl!` and `int_impl!`; the details of these APIs belong in [Primitive Types and Operations](#4.2).

Sources: [library/core/src/num/uint_macros.rs:1-5](), [library/core/src/num/int_macros.rs:1-5](), [library/core/src/num/nonzero.rs:70-112](), [library/core/src/slice/mod.rs:103-120]()

---

### Core Crate Entity Mapping Diagram

```mermaid
graph LR
    core["core\nlibrary/core/src/lib.rs"]
    slice["slice\nlibrary/core/src/slice/mod.rs"]
    slice_len["len()\ncore::slice"]
    uint["uint_impl!\nlibrary/core/src/num/uint_macros.rs"]
    int["int_impl!\nlibrary/core/src/num/int_macros.rs"]
    nonzero["NonZero\nlibrary/core/src/num/nonzero.rs"]
    core --> slice
    core --> uint
    core --> int
    core --> nonzero
    slice --> slice_len
```

Sources: [library/core/src/lib.rs:1-14](), [library/core/src/slice/mod.rs:103-120](), [library/core/src/num/uint_macros.rs:1-5](), [library/core/src/num/int_macros.rs:1-5](), [library/core/src/num/nonzero.rs:70-112]()

---

## The `alloc` Crate

`alloc` provides heap-allocated values and collections. Its crate root marks it `#![no_std]` and `#![needs_allocator]`, and describes it as useful to `no_std` crates that do not depend on `std`. Its contents are also re-exported through `std`. For its smart pointers and collections, see [Smart Pointers and Collections](#4.3).

### Significant Types and Their Roles

| Type | Source location | Role |
|---|---|---|
| `Box<T>` | `library/alloc/src/boxed.rs` | Heap allocation with ownership; the value is dropped when the box goes out of scope. [library/alloc/src/boxed.rs:1-6]() |
| `Vec<T>` | `library/alloc/src/vec/mod.rs` | Contiguous, growable array with heap-allocated contents. [library/alloc/src/vec/mod.rs:1-7]() |
| `String` | `library/alloc/src/string.rs` | Growable, UTF-8-encoded string with owned contents. [library/alloc/src/string.rs:1-5]() |
| `Rc<T>` | `library/alloc/src/lib.rs` | Non-threadsafe reference-counted pointer for sharing within a thread. [library/alloc/src/lib.rs:21-29]() |
| `Arc<T>` | `library/alloc/src/sync.rs` | Thread-safe reference-counted pointer; available where pointer atomics are supported. [library/alloc/src/sync.rs:3-14]() |

Sources: [library/alloc/src/lib.rs:1-9](), [library/alloc/src/lib.rs:21-46](), [library/alloc/src/boxed.rs:1-6](), [library/alloc/src/vec/mod.rs:1-7](), [library/alloc/src/string.rs:1-5](), [library/alloc/src/sync.rs:3-14]()

---

## The `std` Crate

`std` is available to Rust crates by default through the `std` path. Its overview describes APIs such as core types, primitive operations, standard macros, I/O, and multithreading. It also documents the prelude and library modules. For the platform-specific implementation layer, see [Platform Abstractions and OS Integration](#4.5).

### Key Features and Modules

- **Containers and collections:** The standard-library overview introduces `Option`, `Result`, `Iterator`, `Vec`, arrays, slices, `str`, and `String`, among other types. [library/std/src/lib.rs:105-133]()
- **Shared ownership and mutation:** The overview describes `Rc` and `Arc`, and pairing them with `Cell`, `RefCell`, or `Mutex` in relevant sharing patterns. [library/std/src/lib.rs:135-139]()
- **Prelude and macros:** The prelude imports a collection of items into modules, and standard macros are documented as available by default. [library/std/src/lib.rs:76-85]()
- **Platform APIs:** The `std` overview identifies I/O and multithreading among the facilities it offers. Detailed OS integration is covered in [Platform Abstractions and OS Integration](#4.5). [library/std/src/lib.rs:3-8]()

Sources: [library/std/src/lib.rs:3-12](), [library/std/src/lib.rs:76-85](), [library/std/src/lib.rs:105-139]()

### std Crate Entity Mapping Diagram

```mermaid
graph TD
    std["std\nlibrary/std/src/lib.rs"]
    option["Option\nstd overview"]
    result["Result\nstd overview"]
    iterator["Iterator\nstd overview"]
    vec["Vec\nlibrary/alloc/src/vec/mod.rs"]
    string["String\nlibrary/alloc/src/string.rs"]
    rc["Rc\nlibrary/alloc/src/lib.rs"]
    arc["Arc\nlibrary/alloc/src/sync.rs"]
    prelude["Rust Prelude\nstd overview"]
    std --> option
    std --> result
    std --> iterator
    std --> vec
    std --> string
    std --> rc
    std --> arc
    std --> prelude
```

Sources: [library/std/src/lib.rs:76-85](), [library/std/src/lib.rs:105-139](), [library/alloc/src/vec/mod.rs:1-7](), [library/alloc/src/string.rs:1-5](), [library/alloc/src/lib.rs:21-36](), [library/alloc/src/sync.rs:3-14]()

---

## Dependency Management and Licensing

The library crates have distinct roles and dependencies: `core` is the portable foundation, `alloc` adds heap-backed facilities and requires an allocator, and `std` is the default library interface. The precise Cargo workspace structure, dependency configuration, licensing checks, and shim crates are covered in [Dependency Management and Workspace Configuration](#4.4).

Sources: [library/core/src/lib.rs:3-14](), [library/alloc/src/lib.rs:1-9](), [library/std/src/lib.rs:10-12]()

---

## Build Integration (Sysroot)

The sysroot layout and build process are part of the standard-library architecture, but the available crate-root excerpts do not specify build steps or sysroot contents. For the documented crate relationships and the role of runtime support, see [Library Architecture (core, alloc, std)](#4.1). For workspace and dependency configuration, see [Dependency Management and Workspace Configuration](#4.4).

Sources: [library/core/src/lib.rs:21-44](), [library/alloc/src/lib.rs:1-9](), [library/std/src/lib.rs:10-12]()

---

This overview maps the library layers to their principal roles. The child pages provide the implementation and configuration details.

---

