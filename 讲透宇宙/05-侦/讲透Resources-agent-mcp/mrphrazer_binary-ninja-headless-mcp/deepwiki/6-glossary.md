<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/binary-ninja-headless-mcp · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)
- [binary_ninja_headless_mcp/binja_cli.py](binary_ninja_headless_mcp/binja_cli.py)
- [binary_ninja_headless_mcp/lifecycle.py](binary_ninja_headless_mcp/lifecycle.py)
- [binary_ninja_headless_mcp/server.py](binary_ninja_headless_mcp/server.py)

</details>



## Purpose and Scope

This page defines codebase-specific terms, architectural abstractions, data structures, and protocol concepts used across `binary-ninja-headless-mcp`. Each entry specifies its exact role, behavior, and the corresponding code entities and file pointers within the repository.

---

## Architectural & Protocol Terms

### MCP (Model Context Protocol)
The standard JSON-RPC based protocol defined by Anthropic enabling AI agents to interact with external tool servers. In this codebase, it is implemented directly over `stdio` and `tcp` transports without external heavyweight SDK frameworks.
* **Sources:** `README.md:1-3`, `binary_ninja_headless_mcp/server.py:32-35`

### structuredContent
The canonical, full JSON payload returned by tool handlers. It separates rich machine-readable data from the compact summary text (`content[0].text`), preventing context window bloat while preserving full programmatic access for agents.
* **Sources:** `README.md:163-168`, `binary_ninja_headless_mcp/server.py:1-133`

### Transport
The communication channel connecting MCP clients (such as AI agents or `binja_cli`) to the server. The server supports `stdio` (default line-delimited JSON-RPC over standard input/output) and `tcp` (threaded TCP server via `_ThreadingTcpServer`).
* **Sources:** `README.md:20-20`, `binary_ninja_headless_mcp/server.py:25-30`

### Determinism Keys
Environment variables (`BN_DISABLE_USER_SETTINGS`, `BN_DISABLE_USER_PLUGINS`, `BN_DISABLE_REPOSITORY_PLUGINS`) applied when `deterministic=True` is set on a session to prevent local user configurations or third-party plugins from altering analysis outcomes.
* **Sources:** `binary_ninja_headless_mcp/backend.py:24-28`, `binary_ninja_headless_mcp/backend.py:80-82`

### Fake Backend
A mock testing module (`fake_binja.py`) providing simulated `BinaryView`, functions, symbols, and analysis runs. It enables running the entire test suite and CLI verification harness without requiring a licensed Binary Ninja installation.
* **Sources:** `README.md:24-24`, `binary_ninja_headless_mcp/server.py:1-133`

### CliUsageError / RpcError / JsonRpcError
* `CliUsageError`: Raised by `binja_cli` when local command-line argument parsing, flag coercion, or option validation fails.
* `RpcError`: Represents a JSON-RPC error response received from a remote server by the CLI client.
* `JsonRpcError`: Raised internally within the MCP server when handling invalid requests, unknown tools, or server faults.
* **Sources:** `binary_ninja_headless_mcp/server.py:16-23`, `binary_ninja_headless_mcp/binja_cli.py:62-74`

---

## Session & Lifecycle Terms

### Session
A stateful analysis context encapsulating an active Binary Ninja view (`BinaryView`), configuration flags (`read_only`, `deterministic`), temporary file paths, and coordination primitives. Represented by the `SessionRecord` data class.
* **Sources:** `binary_ninja_headless_mcp/backend.py:33-93`, `binary_ninja_headless_mcp/lifecycle.py:43-69`

### Task
An asynchronous background unit of work managed by a `ThreadPoolExecutor` and tracked via a `TaskRecord`. Tasks wrap long-running binary operations and support status queries, result retrieval, and cancellation hooks.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:71-82`, `binary_ninja_headless_mcp/lifecycle.py:95-98`

### AnalysisRun
A tracking structure recording the lifecycle state of a background Binary Ninja analysis pass, including whether analysis has started, whether native execution finished, control generation counters, and abort flags.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:31-41`, `binary_ninja_headless_mcp/lifecycle.py:54-61`

### Control Generation
An integer generation counter stored on sessions and analysis runs (`control_generation`) used to invalidate stale asynchronous requests or detect concurrent modification races during active analysis or rebase operations.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:39-39`, `binary_ninja_headless_mcp/lifecycle.py:55-56`

### Initial Discovery
An initial setup and discovery phase performed when loading a binary view where automatic background analysis or symbol population runs before user-driven inspection tools execute.
* **Sources:** `binary_ninja_headless_mcp/lifecycle.py:40-40`, `binary_ninja_headless_mcp/lifecycle.py:64-64`

### Hold State
A paused analysis state where background analysis tasks are temporarily suspended or throttled via `analysis.set_hold`, preventing background worker threads from consuming resources while an agent performs targeted manual edits or inspections.
* **Sources:** `binary_ninja_headless_mcp/server.py:55-55`, `binary_ninja_headless_mcp/lifecycle.py:84-186`

### Rebase / Exclusive Replacement
The process of safely replacing or reloading a session's underlying `BinaryView` while preventing concurrent tool access. Managed by the `_exclusive_session` context manager, which ensures active operations drain before replacement.
* **Sources:** `binary_ninja_headless_mcp/backend.py:143-169`, `binary_ninja_headless_mcp/lifecycle.py:127-158`

### Auto-Session
The CLI mechanism that automatically initializes and reuses a managed background session across successive `binja_cli` invocations without requiring manual session ID passing.
* **Sources:** `README.md:66-66`, `binary_ninja_headless_mcp/binja_cli.py:1-18`

### Drain Timeout (`CLOSE_DRAIN_TIMEOUT_S`)
The maximum time (defined as `CLOSE_DRAIN_TIMEOUT_S = 30.0` seconds) that session closure waits for active native operations and reader threads to finish before forcefully tearing down the underlying view.
* **Sources:** `binary_ninja_headless_mcp/backend.py:203-205`, `binary_ninja_headless_mcp/lifecycle.py:15-15`

---

## Binary Ninja Domain Terms

### BinaryView / bv
The core Binary Ninja abstraction representing a binary file or memory image (`BinaryView`). It exposes APIs for reading/writing memory, querying sections, segments, symbols, and initiating analysis.
* **Sources:** `binary_ninja_headless_mcp/backend.py:33-205`, `binary_ninja_headless_mcp/lifecycle.py:46-46`

### bn
The imported python `binaryninja` core module reference bound inside `BinjaBackend`, providing direct access to the underlying engine's classes, functions, and enumerations.
* **Sources:** `binary_ninja_headless_mcp/backend.py:36-37`

### IL / LLIL / MLIL / HLIL / SSA
Binary Ninja's Intermediate Language hierarchy used for lifting machine code:
* **LLIL**: Low-Level Intermediate Language (architecture-independent register/stack operations).
* **MLIL**: Medium-Level Intermediate Language (structured control flow and variables).
* **HLIL**: High-Level Intermediate Language (C-like decompilation output).
* **SSA**: Static Single Assignment form applied to IL variants to track variable definitions and use chains.
* **Sources:** `README.md:3-3`, `binary_ninja_headless_mcp/server.py:67-67`

### UIDF
User Interface Database Format / project database concepts related to how Binary Ninja persists analysis states, metadata, and user annotations.
* **Sources:** `binary_ninja_headless_mcp/server.py:1-133`

### BNDB / BNTL / BNTA
File extensions and formats associated with Binary Ninja storage:
* **BNDB**: Binary Ninja Database (saved analysis state).
* **BNTL**: Binary Ninja Type Library.
* **BNTA**: Binary Ninja Type Archive.
* **Sources:** `binary_ninja_headless_mcp/backend.py:40-42`

### Workflow Machine
Binary Ninja's extensible analysis workflow engine allowing customized analysis pipelines, stage manipulation, and activity scheduling via backend wrappers.
* **Sources:** `binary_ninja_headless_mcp/backend.py:44-44`

---

## Diagram: Natural Language Space to Code Entity Space (Lifecycle & Session Concepts)

```mermaid
graph TD
    SessionConcept[""Session (Natural Language)""] --> SessionRecordClass[""SessionRecord (binary_ninja_headless_mcp/lifecycle.py)""]
    TaskConcept[""Task (Natural Language)""] --> TaskRecordClass[""TaskRecord (binary_ninja_headless_mcp/lifecycle.py)""]
    AnalysisRunConcept[""Analysis Run (Natural Language)""] --> AnalysisRunClass[""AnalysisRun (binary_ninja_headless_mcp/lifecycle.py)""]
    RebaseConcept[""Rebase (Natural Language)""] --> ExclusiveSessionFn[""LifecycleMixin._exclusive_session (binary_ninja_headless_mcp/lifecycle.py)""]
    BackendConcept[""Backend Bridge (Natural Language)""] --> BinjaBackendClass[""BinjaBackend (binary_ninja_headless_mcp/backend.py)""]

    SessionRecordClass --> BinjaBackendClass
    AnalysisRunClass --> SessionRecordClass
    TaskRecordClass --> BinjaBackendClass
```
Sources: `binary_ninja_headless_mcp/backend.py:33-46`, `binary_ninja_headless_mcp/lifecycle.py:31-82`, `binary_ninja_headless_mcp/lifecycle.py:127-158`

---

## Diagram: Natural Language Space to Code Entity Space (Error & Protocol Concepts)

```mermaid
graph TD
    ProtocolError[""JSON-RPC Error (Natural Language)""] --> JsonRpcErrorClass[""JsonRpcError (binary_ninja_headless_mcp/server.py)""]
    CliError[""CLI Usage Error (Natural Language)""] --> CliUsageErrorClass[""CliUsageError (binary_ninja_headless_mcp/binja_cli.py)""]
    RemoteRpcError[""Remote Client Rpc Error (Natural Language)""] --> RpcErrorClass[""RpcError (binary_ninja_headless_mcp/binja_cli.py)""]
    ServerDispatch[""Server Dispatch (Natural Language)""] --> SimpleMcpServerClass[""SimpleMcpServer (binary_ninja_headless_mcp/server.py)""]
    CliDispatch[""CLI Dispatch (Natural Language)""] --> BinjaCliModule[""binja_cli.py (binary_ninja_headless_mcp/binja_cli.py)""]

    JsonRpcErrorClass --> SimpleMcpServerClass
    CliUsageErrorClass --> BinjaCliModule
    RpcErrorClass --> BinjaCliModule
```
Sources: `binary_ninja_headless_mcp/server.py:16-23`, `binary_ninja_headless_mcp/server.py:32-35`, `binary_ninja_headless_mcp/binja_cli.py:62-74`