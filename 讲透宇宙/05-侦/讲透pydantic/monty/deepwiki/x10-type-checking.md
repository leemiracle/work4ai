<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Type Checking · fetched 2026-11-25 -->

# Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-python/tests/test_type_check.py](crates/monty-python/tests/test_type_check.py)
- [crates/monty-type-checking/Cargo.toml](crates/monty-type-checking/Cargo.toml)
- [crates/monty-type-checking/README.md](crates/monty-type-checking/README.md)
- [crates/monty-type-checking/benches/type_check.rs](crates/monty-type-checking/benches/type_check.rs)
- [crates/monty-type-checking/src/db.rs](crates/monty-type-checking/src/db.rs)
- [crates/monty-type-checking/src/lib.rs](crates/monty-type-checking/src/lib.rs)
- [crates/monty-type-checking/src/type_check.rs](crates/monty-type-checking/src/type_check.rs)
- [crates/monty-type-checking/tests/bad_types.py](crates/monty-type-checking/tests/bad_types.py)
- [crates/monty-type-checking/tests/good_types.py](crates/monty-type-checking/tests/good_types.py)
- [crates/monty-type-checking/tests/main.rs](crates/monty-type-checking/tests/main.rs)
- [crates/monty-type-checking/tests/reveal_types.py](crates/monty-type-checking/tests/reveal_types.py)
- [crates/monty-type-checking/tests/snapshots/main__reveal_types.snap](crates/monty-type-checking/tests/snapshots/main__reveal_types.snap)
- [crates/monty-type-checking/tests/snapshots/main__type_bad_types.snap](crates/monty-type-checking/tests/snapshots/main__type_bad_types.snap)
- [crates/monty-types/src/type_checking.rs](crates/monty-types/src/type_checking.rs)
- [crates/monty-typeshed/update.py](crates/monty-typeshed/update.py)
- [crates/monty-typeshed/vendor/typeshed/stdlib/VERSIONS](crates/monty-typeshed/vendor/typeshed/stdlib/VERSIONS)
- [crates/monty-typeshed/vendor/typeshed/stdlib/_io.pyi](crates/monty-typeshed/vendor/typeshed/stdlib/_io.pyi)
- [crates/monty-typeshed/vendor/typeshed/stdlib/builtins.pyi](crates/monty-typeshed/vendor/typeshed/stdlib/builtins.pyi)
- [crates/monty-typeshed/vendor/typeshed/stdlib/io.pyi](crates/monty-typeshed/vendor/typeshed/stdlib/io.pyi)
- [crates/monty/src/modules/mod.rs](crates/monty/src/modules/mod.rs)
- [docs/limitations/modules.md](docs/limitations/modules.md)
- [scripts/bench_type_checking.py](scripts/bench_type_checking.py)

</details>



This page covers the optional static type checking feature in Monty: the `monty-type-checking` and `monty-typeshed` crates, their integration with the `ty` type checker from Astral’s Ruff project (`ty_python_semantic`), the invocation mechanism from Monty’s bindings and CLI, and the diagnostic output provided.

This page **does not** cover Monty's runtime type system (`Type` enum and `PyTrait` interface). For runtime types, see the parent section [3.4]() and sibling page [3.4.1]().

---

## Overview

Monty's static type checking is a separate concern from execution. It leverages the `ty_python_semantic` crate — the same semantic analysis engine powering [Astral’s `ty` type checker](https://github.com/astral-sh/ruff).

Monty wraps this type checking engine in the `monty-type-checking` crate and provides minimal stub files (type hints for standard libraries etc.) via the `monty-typeshed` crate.

Type checking is **opt-in** and can be invoked explicitly by calling `.type_check()` on a `Monty` instance or during construction (via `type_check=True`) [crates/monty-python/tests/test_type_check.py:1-21]().

- If no errors are found, the check passes and execution proceeds [crates/monty-python/tests/test_type_check.py:38-41]().
- If errors are found, a `MontyTypingError` exception is raised, containing formatted diagnostics [crates/monty-python/tests/test_type_check.py:53-67]().

Sources:  
[crates/monty-python/tests/test_type_check.py:1-21](),  
[crates/monty-python/tests/test_type_check.py:38-67]()

---

## Crate Structure and Integration

The main crates involved are:

- **`monty-type-checking`**: Implements type checking logic, database pool, and diagnostic formatting [crates/monty-type-checking/Cargo.toml:1-17]().
- **`monty-typeshed`**: Provides vendored subset of `typeshed` stubs filtered for Monty’s supported standard library [crates/monty-typeshed/update.py:1-12]().
- **`monty-python`**: Monty’s Python language binding, exposes the `.type_check()` API and raises exceptions on errors [crates/monty-python/tests/test_type_check.py:17-25]().

External dependencies:

- **`ty_python_semantic`**: Core semantic analysis engine [crates/monty-type-checking/Cargo.toml:27-27]().
- **`ruff_db`**: File/diagnostic database infrastructure [crates/monty-type-checking/Cargo.toml:25-25]().
- **`ty_module_resolver`**: Module resolution and import analysis [crates/monty-type-checking/Cargo.toml:29-29]().

### Crate dependency graph bridging system and code entities

```mermaid
graph TD
    subgraph "External Workspace [ty_python_semantic]"
        ruff["ty_python_semantic::check_file_unwrap"]
        resolver["ty_module_resolver"]
        db["ruff_db::Db"]
    end

    subgraph "Monty Type Checking Workspace [monty-type-checking]"
        tc["monty_type_checking::TypeChecker"]
        ts["monty_typeshed"]
        memdb["monty_type_checking::db::MemoryDb"]
    end

    subgraph "Bindings [monty-python]"
        py["pydantic_monty::MontySession"]
    end

    db --> memdb
    ruff --> tc
    resolver --> tc
    ts --> memdb
    memdb --> tc
    tc --> py
```
Sources:  
[crates/monty-type-checking/Cargo.toml:19-31](),  
[crates/monty-type-checking/src/db.rs:1-35]()

---

## Implementation Detail: Database Pooling and Sandboxed State

Monty maintains a pool of `MemoryDb` instances, each representing a Salsa database configured for type checking. Each `MemoryDb`:

- Owns a unique Salsa storage instance.
- Holds semantic caches for files, modules, and typeshed imports.
- Is wired with Monty's minimal standard library stubs.

The pool:
- Implements RAII cleanup on `Drop` to securely scrub all files and parent directories written during the run, preventing cross-run leakage.
- Guarantees that reusing a DB from the pool for the same filepath will not leak stale semantic or source information [crates/monty-python/tests/test_type_check.py:70-90]().

Sources:  
[crates/monty-type-checking/src/db.rs:1-54](),  
[crates/monty-python/tests/test_type_check.py:70-90]()

---

## Key Types and Functions

| Type / Function             | Crate               | Purpose                                                 |
|-----------------------------|---------------------|---------------------------------------------------------|
| `SourceFile<'a>`            | monty-type-checking | Wrapper of Python source code with a filepath [crates/monty-type-checking/src/type_check.rs:21-36]() |
| `TypeCheckContext<'a>`      | monty-type-checking | Session declarations, stubs, and imports for [`TypeChecker::run_with`] [crates/monty-type-checking/src/type_check.rs:38-47]() |
| `TypeChecker`               | monty-type-checking | Main struct managing `MemoryDb` and executing checks [crates/monty-type-checking/src/type_check.rs:49-53]() |
| `TypeChecker::run`          | monty-type-checking | Type checks snippet with optional stubs file [crates/monty-type-checking/src/type_check.rs:68-79]() |
| `TypeChecker::run_with`     | monty-type-checking | Advanced check with prelude, module stubs, and context [crates/monty-type-checking/src/type_check.rs:84-89]() |

Sources:  
[crates/monty-type-checking/src/type_check.rs:21-89]()

---

### `SourceFile` and `TypeCheckContext`

`SourceFile` defines a Python source file with a `path` and `source_code` string:

```rust
pub struct SourceFile<'a> {
    pub source_code: &'a str,
    pub path: &'a str,
}
```[crates/monty-type-checking/src/type_check.rs:21-36]()

`TypeCheckContext` provides stubs, module stubs, and injected prelude imports for execution contexts:

```rust
pub struct TypeCheckContext<'a> {
    pub stubs: Option<&'a SourceFile<'a>>,
    pub module_stubs: &'a [ModuleStub],
    pub prelude: &'a str,
}
```[crates/monty-type-checking/src/type_check.rs:38-47]()

Sources:  
[crates/monty-type-checking/src/type_check.rs:21-47]()

---

### Execution Flow: `TypeChecker::run_with`

The type-checking execution pipeline coordinates writing files to `MemoryDb`, invoking `ty_python_semantic::check_file_unwrap`, and adjusting diagnostic spans.

```mermaid
sequenceDiagram
    participant API as Python/CLI Caller
    participant TC as monty_type_checking::TypeChecker
    participant DB as monty_type_checking::db::MemoryDb
    participant Ty as ty_python_semantic::check_file_unwrap

    API->>TC: run_with(python_source, context, config)
    TC->>DB: write_root_file(module_stubs)
    TC->>DB: write_root_file(stubs & prelude)
    TC->>DB: write_root_file(python_source)
    TC->>Ty: check_file_unwrap(db, program_file)
    Ty-->>TC: Vec<Diagnostic>
    TC->>TC: filter_diagnostics & adjust_annotation_span
    TC-->>API: Result<Option<TypeCheckingDiagnostics>, String>
```

Sources:  
[crates/monty-type-checking/src/type_check.rs:84-157]()

---

## Type Stubs: `monty-typeshed`

Monty vendors a minimal subset of the official Python `typeshed`, containing only stubs for core builtins and standard library parts supported at runtime [crates/monty-typeshed/update.py:1-12]() and [docs/limitations/modules.md:1-52]().

### Filtering Process

`crates/monty-typeshed/update.py` clones the upstream `python/typeshed` repository and filters it to:
- Keep only whitelisted **builtin functions** (e.g., `abs`, `len`, `print`, `sum`) [crates/monty-typeshed/update.py:18-47]().
- Keep whitelisted **builtin classes** (`int`, `str`, `list`, exception hierarchy) [crates/monty-typeshed/update.py:49-106]().
- Copy entire stdlib modules required for type checking completeness (`typing.pyi`, `dataclasses.pyi`, `datetime.pyi`, `json/__init__.pyi`, etc.) [crates/monty-typeshed/update.py:108-162]().

Sources:  
[crates/monty-typeshed/update.py:1-162]()

---

## Type Checking in Monty Bindings and CLI

Type checking is exposed via `MontySession` when `type_check=True` is passed during checkout [crates/monty-python/tests/test_type_check.py:28-33]().

- Calling `session.feed_run()` triggers type checking before execution [crates/monty-python/tests/test_type_check.py:38-41]().
- On error, a `MontyTypingError` is raised with formatted diagnostics [crates/monty-python/tests/test_type_check.py:53-67]().
- Subsequent checkouts ensure state does not leak across sessions [crates/monty-python/tests/test_type_check.py:70-90]().

Sources:  
[crates/monty-python/tests/test_type_check.py:28-90]()

---

## Diagnostics and Presentation

Errors reported by the type checker are formatted via `TypeCheckingConfig` into various formats (`Concise`, `Full`, `Json`, `Github`, etc.) [crates/monty-type-checking/tests/main.rs:29-34]() and [crates/monty-type-checking/tests/main.rs:159-173](). Each diagnostic includes:
- Error code (e.g. `invalid-argument-type`, `unsupported-operator`, `unresolved-reference`) [crates/monty-type-checking/tests/main.rs:59-73]()
- Source snippet with highlighting of error spans [crates/monty-type-checking/tests/main.rs:59-73]()

Sources:  
[crates/monty-type-checking/tests/main.rs:29-34](),  
[crates/monty-type-checking/tests/main.rs:59-173]()

---

## What the Type Checker Verifies

The type checker validates primitive types, container types, built-in functions, exception hierarchies, and function return/parameter types as tested in `good_types.py` and `bad_types.py` [crates/monty-type-checking/tests/good_types.py:1-344]() and [crates/monty-type-checking/tests/bad_types.py:1-190]().

Sources:  
[crates/monty-type-checking/tests/good_types.py:1-344](),  
[crates/monty-type-checking/tests/bad_types.py:1-190]()

---

## Relationship to Runtime Type System

Static type checking using `monty-type-checking` is independent from Monty's runtime type system:
- The static checker operates on source text before execution using Python 3.14 semantic rules [crates/monty-type-checking/src/type_check.rs:68-79]().
- Runtime typing validates values during VM execution.

Sources:  
[crates/monty-type-checking/src/type_check.rs:68-79]()

---

