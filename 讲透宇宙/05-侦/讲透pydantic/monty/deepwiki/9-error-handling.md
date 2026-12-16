<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 9 Error Handling · fetched 2026-11-25 -->

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/limitations/exceptions.md](docs/limitations/exceptions.md)

</details>



This page provides a high-level overview of the exception handling system across the Monty interpreter and its language bindings. Monty implements a restricted, deterministic subset of CPython's exception semantics, ensuring sandbox safety and consistent error reporting across Rust, Python, and JavaScript runtime boundaries.

For deep technical details, refer to the child pages:
- [Exception Types and Hierarchy](#9.1) — covers `ExcType`, `RunError`, `RaisedException`, CPython parity in messages, and cross-boundary exception conversion.
- [Traceback Generation](#9.2) — covers frame collection, source maps, location tables, and CPython-compatible traceback formatting.

---

## Overview

Monty's error handling architecture bridges the internal virtual machine, cross-process wire protocols, and host language bindings. As documented in [docs/limitations/exceptions.md:3-8](), sandboxed code cannot define new exception classes because class inheritance is disabled, and `raise` statements must use built-in exception types.

The system is organized into three primary architectural layers:

1. **Internal Execution Layer** — Implemented via `RunError`, `ExcType`, and VM exception tables within the core interpreter crates [crates/monty/src/exception_private.rs:27-55]().
2. **Public Core Layer** — Serialized exception structures and messages that cross process or thread boundaries.
3. **Binding Layer** — Language-specific error classes (`MontySyntaxError`, `MontyRuntimeError`) exposed to Python via PyO3 and JavaScript via NAPI [crates/monty-python/Cargo.toml:28](), [crates/monty-js/src/exceptions.rs:34]().

For details on resource-limit related uncatchable exceptions (such as `MemoryError` and `TimeoutError`), see [Resource Limits](#7.2).

---

## Internal Exception Representation

All fallible operations within the virtual machine produce a `RunResult<T> = Result<T, RunError>` [crates/monty/src/exception_private.rs:27](). The internal representation distinguishes between standard catchable exceptions and critical sandbox violations.

Title: Internal Exception Flow and Types
```mermaid
graph TD
    subgraph "monty"
        A["OpcodeExecution"] --> B{"Result::Err(RunError)"}
        B -->| "RunError::Exc(ExceptionRaise)" | C["VM::handle_exception()"]
        B -->| "RunError::UncatchableExc" | D["BypassTryExcept()"]
        B -->| "RunError::Internal(String)" | E["UnrecoverableVMError"]
        C -->| "Handler Found" | F["JumpToHandlerIP"]
        C -->| "No Handler" | G["CaptureRawStackFrame"]
    end
```
Sources: [crates/monty/src/bytecode/vm/exceptions.rs:38-72](), [crates/monty/src/exception_private.rs:27-55]()

For details on individual exception classes, inheritance rules, and constructor limitations, see [Exception Types and Hierarchy](#9.1).

---

## Traceback and Frame Propagation

When an exception propagates unhandled through a call frame, the virtual machine captures stack frame metadata using source maps and location tables to reconstruct CPython-compatible tracebacks [crates/monty/src/exception_private.rs:17](). 

Title: Traceback Frame Collection
```mermaid
graph LR
    subgraph "monty-runtime & vm"
        H["UncaughtException"] --> I["attach_frame_to_error()"]
        I --> J["RawStackFrameCollection"]
        J --> K["SourceMapResolution"]
    end
```
Sources: [crates/monty/src/bytecode/vm/exceptions.rs:17-75](), [crates/monty/src/exception_private.rs:17]()

For details on source map resolution, caret formatting, and elision rules, see [Traceback Generation](#9.2).

---

## Cross-Boundary Exception Conversion

Exceptions crossing from the core interpreter into host bindings are translated into native language exceptions. 

Title: Binding Exception Translation Map
```mermaid
graph LR
    subgraph "Core Interpreter"
        X["RunError"] --> Y["MontyException"]
    end
    subgraph "crates/monty-python"
        Y --> Z["MontyRuntimeError / MontySyntaxError"]
    end
    subgraph "crates/monty-js"
        Y --> W["JsMontyException"]
    end
```
Sources: [crates/monty-python/Cargo.toml:28](), [crates/monty-js/src/exceptions.rs:34-105]()

---

## Async Exception Handling

In asynchronous execution modes, exceptions occurring within background tasks or asynchronous futures are managed by the task scheduler [crates/monty/src/bytecode/vm/scheduler.rs:35-51](). When `GatherFuture` detects a failed sub-task (`TaskState::Failed(RunError)`), it cancels sibling execution paths and propagates the `RunError` back to the awaiting caller [crates/monty/src/bytecode/vm/async_exec.rs:140-160]().

Sources: [crates/monty/src/bytecode/vm/async_exec.rs:140-160](), [crates/monty/src/bytecode/vm/scheduler.rs:35-51]()

---

