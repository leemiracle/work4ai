<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 3 Core Execution System · fetched 2026-11-19 -->

# Core Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)

</details>



This page provides an overview of the core graph execution engine in LangGraph, covering the Pregel computational model, builder and functional API patterns, and how internal components orchestrate graph execution. 

As a PARENT page, this document keeps technical details high-level and links to dedicated child pages for deep-dive implementations:
- [StateGraph API](#3.1) — Declarative schema definitions, node/edge registration, and the compilation process.
- [Functional API (@task and @entrypoint)](#3.2) — Function-based orchestration using decorators.
- [Pregel Execution Engine](#3.3) — Superstep loops, scheduling, and task execution internals.
- [State Management and Channels](#3.4) — Channel types (`LastValue`, `Topic`, `DeltaChannel`, etc.) and reducers.
- [Control Flow Primitives](#3.5) — Dynamic routing via `Command`, `Send`, and conditional edges.
- [Graph Composition and Nested Graphs](#3.6) — Subgraphs, namespacing, and x-ray introspection.
- [Human-in-the-Loop and Interrupts](#3.7) — Interruption hooks (`interrupt()`, `interrupt_before`) and resumes.
- [Error Handling, Retries and Timeouts](#3.8) — Policies for retries, trace policies, and error propagation.
- [Runtime and Dependency Injection](#3.9) — Runtime contexts, `InjectedState`, and configuration.
- [Caching System](#3.10) — `CachePolicy`, cache key generation, and TTL implementations.
- [Streaming Architecture](#3.11) — Stream modes (`values`, `updates`, `messages`, etc.) and stream transformers.

---

## Computational Model & Execution Engine

LangGraph executes applications using the **Pregel / Bulk Synchronous Parallel (BSP)** computational model. Graphs consist of actors (nodes) communicating via shared state slots (channels). Execution advances in discrete **supersteps**, where all actor writes from one superstep become visible at the start of the next.

Each superstep consists of three sequential phases orchestrated by execution loop components:
1. **Plan**: `prepare_next_tasks()` evaluates updated channels and schedules eligible node tasks [libs/langgraph/langgraph/pregel/_algo.py:128-128]().
2. **Execute**: `PregelRunner` runs scheduled node tasks concurrently [libs/langgraph/langgraph/pregel/_runner.py:74-74]().
3. **Update**: `apply_writes()` commits node outputs back into the channel store, applying reducers [libs/langgraph/langgraph/pregel/_algo.py:126-126]().

**Diagram: Pregel Engine Code Entity Mapping**
```mermaid
graph TD
    Loop["SyncPregelLoop / AsyncPregelLoop\n(pregel/_loop.py)"] -->|"calls"| Plan["prepare_next_tasks()\n(pregel/_algo.py)"]
    Loop -->|"submits"| Runner["PregelRunner\n(pregel/_runner.py)"]
    Runner -->|"invokes"| Tasks["PregelExecutableTask\n(types.py)"]
    Loop -->|"commits"| Writes["apply_writes()\n(pregel/_algo.py)"]
    Writes -->|"updates"| Channels["BaseChannel / DeltaChannel\n(channels/)"]
```
Sources: [libs/langgraph/langgraph/pregel/_algo.py:126-128](), [libs/langgraph/langgraph/pregel/_runner.py:74-74](), [libs/langgraph/langgraph/pregel/_loop.py:73-73]()

---

## Graph Definition Patterns

Graphs can be defined using either the declarative builder or the functional decorator approach. Both compile down to a unified `Pregel` runtime [libs/langgraph/langgraph/pregel/main.py:1-3]().

**Diagram: Definition APIs to Code Entities (`Pregel`)**
```mermaid
graph TD
    SG["StateGraph\n(graph/state.py)"] -->|"compile()"| CSG["CompiledStateGraph\n(graph/state.py)"]
    CSG -->|"subclasses"| P["Pregel\n(pregel/main.py)"]
    FA["@entrypoint\n(func/__init__.py)"] -->|"builds"| P
```
Sources: [libs/langgraph/langgraph/graph/state.py:131-200](), [libs/langgraph/langgraph/func/__init__.py:56-56](), [libs/langgraph/langgraph/pregel/main.py:1-3]()

### Declarative API (`StateGraph`)
`StateGraph` allows users to declare state schemas (via `TypedDict`, `dataclasses`, or Pydantic), add nodes with `.add_node()`, and connect them with `.add_edge()` or `.add_conditional_edges()`. Calling `.compile()` validates the structure and returns a `CompiledStateGraph` [libs/langgraph/langgraph/graph/state.py:131-200](). For details, see [StateGraph API](#3.1).

### Functional API (`@task` and `@entrypoint`)
The functional API uses `@entrypoint` and `@task` decorators to define graph workflows procedurally in Python 3.11+, automatically mapping function calls and futures into underlying Pregel tasks [libs/langgraph/langgraph/func/__init__.py:144-190](). For details, see [Functional API (@task and @entrypoint)](#3.2).

Sources: [libs/langgraph/langgraph/graph/state.py:131-200](), [libs/langgraph/langgraph/func/__init__.py:144-190]()

---

## Core Subsystems Overview

### Pregel Execution Engine & Loops
Managed by `SyncPregelLoop` and `AsyncPregelLoop` [libs/langgraph/langgraph/pregel/_loop.py:73-73](), the execution loop orchestrates supersteps, recursion limits, and checkpointer synchronization. For details, see [Pregel Execution Engine](#3.3).

Sources: [libs/langgraph/langgraph/pregel/_loop.py:73-73]()

### State Management and Channels
Data flows across nodes via channel classes such as `LastValue`, `Topic`, `BinaryOperatorAggregate`, and `DeltaChannel` [libs/langgraph/langgraph/channels/last_value.py:55-55](), [libs/langgraph/langgraph/channels/binop.py:52-52](), [libs/langgraph/langgraph/channels/delta.py:15-15](). For details, see [State Management and Channels](#3.4).

Sources: [libs/langgraph/langgraph/graph/state.py:51-59]()

### Control Flow and Routing
Advanced routing and dynamic parallelism are enabled through `Command`, `Send`, and conditional edges [libs/langgraph/langgraph/types.py:89-90](). For details, see [Control Flow Primitives](#3.5).

Sources: [libs/langgraph/langgraph/types.py:89-90]()

### Composition and Subgraphs
Graphs can contain other compiled graphs as nodes, supporting checkpoint namespacing and x-ray introspection. For details, see [Graph Composition and Nested Graphs](#3.6).

Sources: [libs/langgraph/langgraph/pregel/main.py:1-200]()

### Human-in-the-Loop & Interrupts
Execution can pause before or after specific nodes, or via programmatic calls to `interrupt()`, waiting for resumption values [libs/langgraph/langgraph/types.py:88-92](). For details, see [Human-in-the-Loop and Interrupts](#3.7).

Sources: [libs/langgraph/langgraph/types.py:88-92]()

### Error Handling, Retries, and Timeouts
Granular error handling is configured using `RetryPolicy`, `TimeoutPolicy`, and `TracePolicy` [libs/langgraph/langgraph/types.py:79-82](). For details, see [Error Handling, Retries and Timeouts](#3.8).

Sources: [libs/langgraph/langgraph/types.py:79-82]()

### Runtime and Dependency Injection
The `Runtime` object provides access to immutable context schemas, stores, and configuration options [libs/langgraph/langgraph/runtime.py:171-177](). For details, see [Runtime and Dependency Injection](#3.9).

Sources: [libs/langgraph/langgraph/runtime.py:171-177]()

### Caching System
Task outputs can be memoized using `CachePolicy` and `BaseCache` implementations to skip redundant node executions [libs/langgraph/langgraph/cache/base.py](). For details, see [Caching System](#3.10).

Sources: [libs/langgraph/langgraph/cache/base.py]()

### Streaming Architecture
Real-time observation is handled via multiple `StreamMode` options (`values`, `updates`, `messages`, etc.) and stream transformers [libs/langgraph/langgraph/types.py:131-145](), [libs/langgraph/stream/transformers.py](). For details, see [Streaming Architecture](#3.11).

Sources: [libs/langgraph/langgraph/types.py:131-145]()

---

