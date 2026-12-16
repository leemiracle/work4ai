<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 6 Execution Modes · fetched 2026-11-25 -->

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/lib.rs](crates/monty/src/lib.rs)
- [crates/monty/src/repl.rs](crates/monty/src/repl.rs)
- [crates/monty/src/run.rs](crates/monty/src/run.rs)
- [crates/monty/src/run_progress.rs](crates/monty/src/run_progress.rs)
- [crates/monty/tests/repl.rs](crates/monty/tests/repl.rs)

</details>



Monty supports five distinct execution modes that vary in how Python code is executed, how external function calls and OS operations are handled, and how state is persisted and resumed. These modes enable flexible integration with hosts by allowing either straightforward one-shot execution or fine-grained, suspendable execution with snapshotting and async support.

| Mode                       | Entry Point                               | Description                                    | Sub-page          |
|----------------------------|-----------------------------------------|------------------------------------------------|-------------------|
| **Simple Execution**        | `MontyRun::run()` / `MontyRun::run_no_limits()`   | One-shot run to completion, no suspensions.         | [Simple Execution](#6.1)             |
| **Iterative Execution**     | `MontyRun::start()` → `RunProgress::resume()`      | Suspends on external calls, OS calls, and name lookups for interactive control and snapshotting. | [Iterative Execution](#6.2)             |
| **Snapshots & Serialization** | `.dump()` / `.load()` on runners and snapshots | Pause execution state and serialize to byte form for persistence or IPC.      | [Snapshots and Serialization](#6.3)             |
| **Async and Futures**       | `RunProgress::ResolveFutures::resume()`             | Host-driven resolution of external futures enabling full async/await support.   | [Async and Futures](#6.4)             |
| **REPL Execution**          | `MontyRepl::feed_run()` / `MontyRepl::feed_start()`          | Stateful incremental snippet execution without re-running prior code.            | [REPL](#6.5)             |

For more information on sandboxing and resource limits, see page [7]().

Sources: [crates/monty/src/run.rs:34-62](), [crates/monty/src/run_progress.rs:38-50](), [crates/monty/src/repl.rs:44-108]()

---

## Overview of Execution Modes

Monty's execution modes are primarily exposed through `MontyRun` and `MontyRepl`. `MontyRun` manages simple one-shot execution and iterative suspension/resumption [crates/monty/src/run.rs:34-62](), while `MontyRepl` maintains persistent heap and namespace state across incremental snippet feeds [crates/monty/src/repl.rs:44-108]().

Diagram: "Execution Modes Relationship"
```mermaid
graph TB
    MontyRun["MontyRun"]
    MontyRepl["MontyRepl"]

    subgraph SimpleExecution["Simple Execution"]
        run["run() / run_no_limits()"]
        exec1["VM executes to completion"]
        result1["Final result or exception"]
        run --> exec1 --> result1
    end

    subgraph IterativeExecution["Iterative Execution"]
        start["start()"]
        exec2["VM runs until suspension"]
        rpFunc["RunProgress::FunctionCall"]
        rpOs["RunProgress::OsCall"]
        rpLookup["RunProgress::NameLookup"]
        rpFuture["RunProgress::ResolveFutures"]
        resumeSnap["Snapshot::run()"]
        resumeFut["ResolveFutures::resume()"]

        start --> exec2
        exec2 --> rpFunc
        exec2 --> rpOs
        exec2 --> rpLookup
        exec2 --> rpFuture

        rpFunc --> resumeSnap
        rpOs --> resumeSnap
        rpLookup --> resumeSnap
        rpFuture --> resumeFut

        resumeSnap --> exec2
        resumeFut --> exec2
    end

    MontyRun --> run
    MontyRun --> start
    MontyRepl --> feed_run["feed_run()"]
    MontyRepl --> feed_start["feed_start()"]
```
Sources: [crates/monty/src/run.rs:34-62](), [crates/monty/src/run_progress.rs:38-50](), [crates/monty/src/repl.rs:44-108]()

---

## Simple Execution

Simple execution runs Python code to completion within a single call, returning a result or raising an exception [crates/monty/src/run.rs:143-166](). It trades off flexibility for speed by avoiding tracking execution state for suspension points or external calls.

For detailed API usage, constraints, and implementation specifics, see [Simple Execution](#6.1).

Sources: [crates/monty/src/run.rs:143-166]()

---

## Iterative Execution

Iterative execution enables the virtual machine to suspend execution at external boundaries such as external function calls, OS operations, or unresolved name lookups [crates/monty/src/run_progress.rs:38-50](). The host inspects the `RunProgress` enum, resolves the required state, and resumes execution [crates/monty/src/run_progress.rs:38-50]().

Diagram: "Iterative Execution Entity Mapping"
```mermaid
graph LR
    Host["HostApplication"] -->|MontyRun::start| MontyRun["MontyRun"]
    MontyRun -->|VM::execute| VM["VM"]
    VM -->|Suspension Point| RunProgress["RunProgress"]
    
    RunProgress -->|FunctionCall| FC["FunctionCall"]
    RunProgress -->|OsCall| OC["OsCall"]
    RunProgress -->|NameLookup| NL["NameLookup"]
    RunProgress -->|ResolveFutures| RF["ResolveFutures"]
    
    FC -->|Snapshot| Snap["Snapshot"]
    OC -->|Snapshot| Snap
    NL -->|Snapshot| Snap
    Snap -->|resume| VM
```
Sources: [crates/monty/src/run.rs:34-62](), [crates/monty/src/run_progress.rs:38-50]()

For a deep dive into suspension points, snapshots, and resumption workflows, see [Iterative Execution](#6.2).

Sources: [crates/monty/src/run.rs:34-62](), [crates/monty/src/run_progress.rs:38-50]()

---

## Snapshots and Serialization

Monty supports serializing execution state, runners, and suspended progress objects using `postcard` [crates/monty/src/dump_format.rs](). This allows persisting sessions across process boundaries, checkpointing long-running tasks, or caching compiled modules.

For details on dump formats, versioning, and state restoration, see [Snapshots and Serialization](#6.3).

Sources: [crates/monty/src/dump_format.rs]()

---

## Async and Futures

Monty integrates Python's `async`/`await` primitives with its iterative execution and scheduling infrastructure [crates/monty/src/asyncio.rs](). External futures are managed via `ResolveFutures`, allowing hosts to coordinate asynchronous I/O and task scheduling [crates/monty/src/run_progress.rs:44-45]().

For implementation details on coroutines, task scheduling, and futures resolution, see [Async and Futures](#6.4).

Sources: [crates/monty/src/asyncio.rs](), [crates/monty/src/run_progress.rs:44-45]()

---

## REPL

`MontyRepl` provides incremental, stateful REPL session execution where code snippets are compiled and executed against persistent heap and global namespace tables without re-running prior statements [crates/monty/src/repl.rs:44-108]().

For API references, continuation detection, and session management, see [REPL](#6.5).

Sources: [crates/monty/src/repl.rs:44-108]()

---

