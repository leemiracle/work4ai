<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 13 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [crates/monty-pool/README.md](crates/monty-pool/README.md)
- [crates/monty-pool/src/checkout.rs](crates/monty-pool/src/checkout.rs)
- [crates/monty-pool/src/lib.rs](crates/monty-pool/src/lib.rs)
- [crates/monty-pool/src/worker.rs](crates/monty-pool/src/worker.rs)
- [crates/monty-pool/tests/pool_test.rs](crates/monty-pool/tests/pool_test.rs)
- [crates/monty-python/README.md](crates/monty-python/README.md)
- [crates/monty-python/python/pydantic_monty/_monty.pyi](crates/monty-python/python/pydantic_monty/_monty.pyi)
- [crates/monty-python/src/pool.rs](crates/monty-python/src/pool.rs)
- [crates/monty/src/bytecode/vm/call.rs](crates/monty/src/bytecode/vm/call.rs)
- [crates/monty/src/bytecode/vm/mod.rs](crates/monty/src/bytecode/vm/mod.rs)
- [crates/monty/src/heap_data.rs](crates/monty/src/heap_data.rs)
- [crates/monty/src/types/py_trait.rs](crates/monty/src/types/py_trait.rs)
- [crates/monty/src/value.rs](crates/monty/src/value.rs)
- [docs/quickstart/rust.md](docs/quickstart/rust.md)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain jargon used throughout the Monty interpreter and worker pool. It serves as a technical reference mapping natural language domain concepts to specific Rust code entities.

## Core Runtime and Memory Terms

### HeapId and Arena Allocation
A type-safe wrapper around a `usize` index used to reference objects within Monty's paged heap arena [crates/monty/src/value.rs:102-103](). All heap-allocated Python objects (such as lists, dicts, user instances, and closures) are indexed via `HeapId` inside the interpreter's `Heap` data structure.
*   **Implementation**: `HeapId` is defined and managed within the heap module [crates/monty/src/heap.rs:33-49]().
*   **Memory Management**: Reference counting combined with a Bacon-Rajan trial-deletion cycle collector manages object lifecycles across arenas [crates/monty/src/heap.rs:54-87]().

### StringId and Interns
An interned identifier referencing a shared string or bytes literal stored in the interpreter's interning tables [crates/monty/src/value.rs:67-77]().
*   **Implementation**: `StringId`, `BytesId`, and `LongIntId` point into the shared `Interns` table, reducing memory overhead for repeated literals [crates/monty/src/intern.rs]().
*   **Variants**: Represented in the runtime `Value` enum as `Value::InternString(StringId)` and `Value::InternBytes(BytesId)` [crates/monty/src/value.rs:67-77]().

### Value
The fundamental unit of data representation for Python objects at runtime inside the VM [crates/monty/src/value.rs:42-45]().
*   **Implementation**: `Value` enum in [crates/monty/src/value.rs:50-112]().
*   **Hybrid Layout**: Stores immediate values (booleans, integers, floats, `None`, `Ellipsis`, `Undefined`, inline strings) directly within the enum variant, while heap-allocated objects use `Value::Ref(HeapId)` [crates/monty/src/value.rs:50-103]().

### MontyGraph
The boundary object model graph representing structured values exchanged across process boundaries and bindings [CLAUDE.md:22-26]().
*   **Implementation**: Exported via `monty-types` as `MontyGraph` and `MontyNode` [CLAUDE.md:22-26]().
*   **Bridge**: Used by `object_bridge` to serialize interpreter state or host inputs into wire-compatible formats without exposing internal raw pointers [CLAUDE.md:41-49]().

### PyTrait
A core Rust trait supplying common Python behaviors, type inspection, containment, and comparison operations [crates/monty/src/types/py_trait.rs:105-127]().
*   **Implementation**: `PyTrait<'h>` trait defined in [crates/monty/src/types/py_trait.rs:105-161]().
*   **Role**: Implemented by concrete runtime types and wrapped objects to unify dynamic method dispatch across the virtual machine.

Sources: [crates/monty/src/value.rs:42-112](), [crates/monty/src/heap.rs:33-87](), [crates/monty/src/types/py_trait.rs:105-161](), [CLAUDE.md:22-49]()

---

## Execution and Suspension Control

### Turn
A single unit of execution or interaction within a REPL session managed by a worker pool [crates/monty-pool/README.md:24-26]().
*   **Definition**: A turn starts when code or a snippet is fed into a session and ends when execution completes (`TurnEvent::Complete`) or suspends to await host assistance (`TurnEvent::OsCall`, `External`, `NameLookup`, etc.) [crates/monty-pool/README.md:24-26]().

### Checkout
A dedicated handle representing an active worker assigned to a single session [crates/monty-pool/README.md:24-26]().
*   **Implementation**: `Checkout` struct in `monty-pool` (`crates/monty-pool/src/checkout.rs`).
*   **Lifecycle**: Created via `Pool::checkout()`, driven turn-by-turn, and returned to the pool via `Checkout::finish()` or terminated upon drop [crates/monty-pool/README.md:24-31]().

### Suspension and FrameExit
The mechanism by which the virtual machine pauses execution when encountering an external operation, OS call, unresolved name, or async future [crates/monty/src/bytecode/vm/mod.rs:175-188]().
*   **Implementation**: `FrameExit` enum returned by `VM::run()` [crates/monty/src/bytecode/vm/mod.rs:175-188]().
*   **Call Results**: `CallResult` enum communicates intermediate call dispositions (such as `CallResult::External`, `CallResult::OsCall`, or `CallResult::AttrLookup`) back to the VM loop [crates/monty/src/bytecode/vm/call.rs:43-109]().

### Dump
A binary serialization snapshot of a session's execution state [crates/monty-pool/README.md:90-95]().
*   **Usage**: Generated via `Checkout::dump()` and restored across processes or machines via `Checkout::restore()` under trusted provenance contracts [crates/monty-pool/README.md:90-95]().

### Diagram: Execution Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Python Session Turn"]
        NL2["Worker Checkout"]
        NL3["Execution Suspension"]
    end

    subgraph "Code Entity Space"
        CE1["ReplConfig / Checkout::feed"]
        CE2["Checkout struct"]
        CE3["FrameExit / CallResult"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3
```
Sources: [crates/monty-pool/README.md:24-95](), [crates/monty/src/bytecode/vm/mod.rs:175-188](), [crates/monty/src/bytecode/vm/call.rs:43-109]()

---

## Sandboxing and Resource Management

### Soft Limit and Hard Ceiling
Resource constraints configured via `ResourceLimits` to govern memory consumption, recursion depth, and execution duration [CLAUDE.md:24]().
*   **Soft Limit**: An internal threshold tracked by `ResourceTracker` that triggers warnings or graceful policy enforcement.
*   **Hard Ceiling**: An absolute physical boundary (e.g., maximum memory allocation or process timeout) enforced by the runtime or worker pool to prevent resource exhaustion attacks [crates/monty-pool/README.md:98-111]().

### MountDir / MountSpec
A capability configuration mapping a virtual POSIX-style path inside the sandbox to a real host directory [crates/monty-python/python/pydantic_monty/_monty.pyi:98-152]().
*   **Implementation**: `MountDir` in Python bindings and `MountTable` / `MountSpec` in host crates (`monty-fs`, `monty-pool`) [crates/monty-python/python/pydantic_monty/_monty.pyi:98-152]().
*   **Modes**: Supports `'read-only'`, `'read-write'`, and `'overlay'` modes to control host filesystem exposure [crates/monty-python/python/pydantic_monty/_monty.pyi:148-150]().

### Diagram: Sandboxing Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Virtual Mount Directory"]
        S2["Memory Resource Limit"]
        S3["Host External Callback"]
    end

    subgraph "Code Entity Space"
        C1["MountDir / MountTable"]
        C2["ResourceLimits / ResourceTracker"]
        C3["FrameExit::ExternalCall"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
```
Sources: [crates/monty-python/python/pydantic_monty/_monty.pyi:98-152](), [crates/monty-pool/README.md:98-111](), [crates/monty/src/bytecode/vm/mod.rs:175-188]()