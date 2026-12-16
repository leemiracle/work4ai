<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 6 Standard Library (vstd) · fetched 2026-11-19 -->

# Standard Library (vstd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/debug_expand.rs](examples/debug_expand.rs)
- [source/rust_verify_test/tests/arrays.rs](source/rust_verify_test/tests/arrays.rs)
- [source/rust_verify_test/tests/slices.rs](source/rust_verify_test/tests/slices.rs)
- [source/rust_verify_test/tests/strings.rs](source/rust_verify_test/tests/strings.rs)
- [source/vstd/array.rs](source/vstd/array.rs)
- [source/vstd/pervasive.rs](source/vstd/pervasive.rs)
- [source/vstd/prelude.rs](source/vstd/prelude.rs)
- [source/vstd/rwlock.rs](source/vstd/rwlock.rs)
- [source/vstd/slice.rs](source/vstd/slice.rs)
- [source/vstd/state_machine_internal.rs](source/vstd/state_machine_internal.rs)
- [source/vstd/std_specs/range.rs](source/vstd/std_specs/range.rs)
- [source/vstd/std_specs/slice.rs](source/vstd/std_specs/slice.rs)
- [source/vstd/std_specs/vec.rs](source/vstd/std_specs/vec.rs)
- [source/vstd/std_specs/vecdeque.rs](source/vstd/std_specs/vecdeque.rs)
- [source/vstd/string.rs](source/vstd/string.rs)
- [source/vstd/vstd.rs](source/vstd/vstd.rs)

</details>



## Purpose and Scope

The Verus standard library (`vstd`) is the foundational library for verified Rust code. It provides pure mathematical data structures for specifications, formal specifications for standard Rust types and traits, low-level memory management primitives, concurrency support, and proof utilities. 

As a parent page, this section provides a high-level architectural overview of `vstd` and links to detailed child pages covering specific domains.

```mermaid
graph TB
    vstd["vstd Crate Root<br/>source/vstd/vstd.rs"]
    
    subgraph ChildPages["Child Pages"]
        CP1["6.1 Collections and Data Structures"]
        CP2["6.2 PCell and Memory Management"]
        CP3["6.3 External Type Specifications"]
        CP4["6.4 Concurrency, Invariants, and Resources"]
        CP5["6.5 Arithmetic, Bits, and Views"]
    end
    
    vstd --> CP1
    vstd --> CP2
    vstd --> CP3
    vstd --> CP4
    vstd --> CP5
```
**vstd Library Architecture**

Sources: [source/vstd/vstd.rs:1-103]()

---

## Module Organization and Broadcast Groups

The `vstd` crate is organized into modules representing mathematical theories, standard library wrappers, memory abstractions, and concurrency utilities [source/vstd/vstd.rs:34-94](). When importing `vstd::prelude::*`, Verus automatically includes core types, traits, and default broadcast axiom groups (such as `group_vstd_default`) into the SMT solver context [source/vstd/vstd.rs:105-162]().

```mermaid
graph LR
    subgraph Modules["Key Module Categories"]
        math["Mathematical Types<br/>seq, set, map, multiset"]
        rust_specs["Rust Type Specs<br/>std_specs, array, slice, string"]
        concurrency["Concurrency & Resources<br/>atomic, invariant, rwlock, pcm"]
        memory["Memory Management<br/>cell, layout, raw_ptr"]
    end
    vstd_root["source/vstd/vstd.rs"] --> math
    vstd_root --> rust_specs
    vstd_root --> concurrency
    vstd_root --> memory
```
**Module Organization Overview**

Sources: [source/vstd/vstd.rs:34-94](), [source/vstd/vstd.rs:105-162]()

---

## 6.1. Collections and Data Structures

Verus provides both pure mathematical collections (`Seq`, `Set`, `Map`, `Multiset`) used in specifications and verified specifications for standard Rust collections (`Vec`, slices `[T]`, arrays `[T; N]`, strings `str`, and hash/btree collections). These bridge executable Rust containers to mathematical models via the `View` trait.

For details on sequence operations, set theories, map/multiset axioms, vector methods, slices, arrays, and string handling, see [Collections and Data Structures](#6.1).

Sources: [source/vstd/seq.rs:1-10](), [source/vstd/std_specs/vec.rs:20-38]()

---

## 6.2. PCell and Memory Management

Memory management in Verus relies on explicit permission models, low-level pointers, and heap cells. `PCell` provides interior mutability with fractional or exclusive ownership tokens (`PointsTo`), ensuring memory safety and absence of data races at compile time without a garbage collector. Layout primitives and allocation APIs manage raw memory allocation and type layouts.

For detailed coverage of `PCell`, raw pointers, type layouts, memory allocation/deallocation, and `PointsTo` permissions, see [PCell and Memory Management](#6.2).

Sources: [source/vstd/cell.rs:1-30](), [source/vstd/layout.rs:1-20]()

---

## 6.3. External Type Specifications

To allow verified Verus code to interoperate with standard Rust libraries and unverified code, `vstd` uses external specifications. Attributes like `#[verifier::external_type_specification]`, `#[verifier::external_trait_specification]`, and `assume_specification` bind standard library types (such as `Option`, `Result`, iterators, formatting) and their methods to Verus specifications without requiring the original source code to be verified.

For comprehensive documentation on wrapping external types, traits, and trusted function specifications, see [External Type Specifications](#6.3).

Sources: [source/vstd/std_specs/vec.rs:20-25](), [source/vstd/std_specs/range.rs:11-18]()

---

## 6.4. Concurrency, Invariants, and Resources

Verus supports concurrent verification through atomic operations, ghost atomics (`atomic_ghost`), thread synchronization primitives (`rwlock`), and general-purpose resource algebras (`pcm`). Invariants (`open_invariant`) and invariant masks govern safe access to shared state across multiple execution threads and proof threads.

For deep dives into concurrency atomics, invariant nesting, lock specifications, and storage protocol resource algebras, see [Concurrency, Invariants, and Resources](#6.4).

Sources: [source/vstd/atomic.rs:1-30](), [source/vstd/invariant.rs:1-30](), [source/vstd/rwlock.rs:1-25]()

---

## 6.5. Arithmetic, Bits, and Views

Mathematical reasoning in `vstd` is supported by specialized arithmetic libraries (power, division/modulo, logarithms), bit-manipulation lemmas, UTF-8 and endianness utilities, and the foundational `View` and `DeepView` traits. These traits connect concrete executable types to abstract specifications.

For detailed explanations of arithmetic functions, bit-vector lemmas, view conversions, and deep views, see [Arithmetic, Bits, and Views](#6.5).

Sources: [source/vstd/arithmetic.rs:1-20](), [source/vstd/view.rs:1-30]()

---

