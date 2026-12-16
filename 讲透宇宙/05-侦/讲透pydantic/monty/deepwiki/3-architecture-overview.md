<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 3 Architecture Overview · fetched 2026-11-25 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [crates/monty/src/bytecode/vm/call.rs](crates/monty/src/bytecode/vm/call.rs)
- [crates/monty/src/bytecode/vm/mod.rs](crates/monty/src/bytecode/vm/mod.rs)
- [crates/monty/src/heap_data.rs](crates/monty/src/heap_data.rs)
- [crates/monty/src/types/py_trait.rs](crates/monty/src/types/py_trait.rs)
- [crates/monty/src/value.rs](crates/monty/src/value.rs)

</details>



This page provides a high-level overview of Monty's core architecture, covering the workspace organization, multi-phase compilation pipeline, bytecode virtual machine, memory management, type implementation, and call dispatch system. Monty is designed as a sandboxed Python interpreter written in Rust [CLAUDE.md:7-9]() that executes a subset of Python 3.14 safely and efficiently [CLAUDE.md:18]().

For detailed technical specifications and deep-dives into specific subsystems, refer to the following child pages:
- Workspace organization and crate structure: see [Workspace Structure](#3.1)
- Compilation phases (parsing, preparation, bytecode emission): see [Compilation Pipeline](#3.2)
- Execution environment, VM dispatch, memory, and namespaces: see [Runtime System](#3.3)
- Python type implementation and static type checking: see [Type System](#3.4)
- Argument binding, signatures, and call dispatch: see [Function Calling System](#3.5)

---

## Architectural Big Picture

Monty coordinates multiple crates and subsystems to transform source code into secure, sandboxed execution threads. The interpreter bridges high-level Python code with Rust memory safety through strict boundary contracts and arenas.

Diagram: Architecture Component Mapping
```mermaid
graph TB
    subgraph "Language Boundaries"
        PyOust["monty-python<br/>(crates/monty-python)"]
        NapiJs["monty-js<br/>(crates/monty-js)"]
    end

    subgraph "Core Interpreter and Runtime"
        MontyCore["monty<br/>(crates/monty)"]
        MontyRuntime["monty-runtime<br/>(crates/monty-runtime)"]
        MontyTypes["monty-types<br/>(crates/monty-types)"]
    end

    subgraph "Storage and Isolation"
        MontyFs["monty-fs<br/>(crates/monty-fs)"]
        MontyPool["monty-pool<br/>(crates/monty-pool)"]
        MontyProto["monty-proto<br/>(crates/monty-proto)"]
    end

    PyOust --> MontyCore
    NapiJs --> MontyProto
    MontyPool --> MontyProto
    MontyProto --> MontyRuntime
    MontyRuntime --> MontyCore
    MontyCore --> MontyTypes
    MontyCore --> MontyFs
```
**Sources:** [CLAUDE.md:20-38](), [Makefile:20-55]()

---

## Workspace Structure (#3.1)

Monty is organized as a multi-crate Rust workspace separating the core interpreter (`monty`), shared types (`monty-types`), serialization (`monty-proto`), worker pools (`monty-pool`), and sandboxed bindings (`monty-python`, `monty-js`). Host-side crates depend exclusively on `monty-types` to maintain strict process isolation, while runtime workers link the interpreter engine [CLAUDE.md:33-38]().

For detailed crate dependency graphs and module breakdowns, see [Workspace Structure](#3.1).

**Sources:** [CLAUDE.md:20-38](), [Cargo.toml:1-19]()

---

## Compilation Pipeline (#3.2)

The compilation pipeline translates Python source strings into executable bytecode through three main sequential phases: parsing via `ruff_python_parser`, name resolution and scope preparation, and bytecode generation [CLAUDE.md:9]().

Diagram: Compilation Phases and Code Entities
```mermaid
graph LR
    Source["PythonSource"] --> Parser["Parser<br/>(crates/monty/src/parse.rs)"]
    Parser --> ParseNode["ParseNode AST"]
    ParseNode --> Prepare["Prepare<br/>(crates/monty/src/prepare.rs)"]
    Prepare --> PreparedNode["PreparedNode & NameScope"]
    PreparedNode --> Compiler["Compiler & CodeBuilder<br/>(crates/monty/src/bytecode/)"]
    Compiler --> CodeObj["Code & Opcodes"]
```
**Sources:** [crates/monty/src/parse.rs:24-47](), [crates/monty/src/prepare.rs:25-100](), [crates/monty/src/bytecode/mod.rs:9-36]()

For details on depth limits, interning, name scoping rules, and opcode structures, see [Compilation Pipeline](#3.2).

---

## Runtime System (#3.3)

The runtime execution environment centers around a stack-based virtual machine (`VM`) that evaluates bytecode instructions, maintains call frames (`CallFrame`), and coordinates heap allocations (`Heap`) [crates/monty/src/bytecode/vm/mod.rs:1-50]().

Values are represented by the `Value` enum, distinguishing between immediate values (like `Value::Int(i64)`, `Value::Bool(bool)`, `Value::None`, and interned identifiers) and arena references (`Value::Ref(HeapId)`) [crates/monty/src/value.rs:50-112](). Heap-backed payloads are registered centrally through `heap_payloads!` [crates/monty/src/heap_data.rs:38-143]().

Diagram: Virtual Machine Execution Loop
```mermaid
graph TB
    VM["VM<br/>(crates/monty/src/bytecode/vm/mod.rs)"] --> Fetch["Fetch Opcode from Code"]
    Fetch --> Decode["Decode Operands"]
    Decode --> Execute["Execute Instruction"]
    Execute -->|Normal| Next["Advance IP"]
    Execute -->|Suspend| FrameExit["FrameExit::ExternalCall / OsCall"]
    FrameExit --> Host["Host Application"]
    Host -->|Resume| VM
```
**Sources:** [crates/monty/src/bytecode/vm/mod.rs:175-188](), [crates/monty/src/value.rs:50-112](), [crates/monty/src/heap_data.rs:38-143]()

For details on VM dispatch loops, memory arenas, reference counting, and namespace resolution, see [Runtime System](#3.3).

---

## Type System (#3.4)

Python types in Monty implement the `PyTrait` trait, establishing uniform interfaces for type queries (`py_type`), type names (`py_type_name`), length calculation (`py_len`), hashing (`py_hash`), and comparison (`py_cmp`) [crates/monty/src/types/py_trait.rs:105-161]().

Built-in collections, native types, and host-proxied classes leverage `PyTrait` for polymorphic dispatch, while static type checking is supported via dedicated type-checking crates [CLAUDE.md:20-54]().

For details on built-in types, iterators, standard library modules, and static type checking rules, see [Type System](#3.4).

**Sources:** [crates/monty/src/types/py_trait.rs:105-161](), [crates/monty/src/heap_data.rs:38-143]()

---

## Function Calling System (#3.5)

Function calls, method dispatch, and native bindings are managed through structured argument containers (`ArgValues`, `KwargsValues`) and call result handlers (`CallResult`) [crates/monty/src/bytecode/vm/call.rs:43-110](). 

The dispatch mechanism supports synchronous execution, coroutine suspension, OS call handoffs, and host method resolution without exposing host memory safety [crates/monty/src/bytecode/vm/call.rs:43-110]().

For details on argument binding algorithms, the `FromArgs` macro, and call dispatch variants, see [Function Calling System](#3.5).

**Sources:** [crates/monty/src/bytecode/vm/call.rs:43-110](), [crates/monty/src/args.rs:1-50]()

---

