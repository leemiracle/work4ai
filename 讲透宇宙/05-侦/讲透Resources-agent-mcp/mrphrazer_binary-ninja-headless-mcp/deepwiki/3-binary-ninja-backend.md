<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/binary-ninja-headless-mcp · page 3 Binary Ninja Backend · fetched 2026-11-16 -->

# Binary Ninja Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja_headless_mcp/backend.py](binary_ninja_headless_mcp/backend.py)

</details>



## Purpose and Scope

The Binary Ninja backend serves as the core stateful bridge between JSON-RPC MCP tool requests and the underlying `binaryninja` Python API. Centered around the `BinjaBackend` class [binary_ninja_headless_mcp/backend.py:33-46], it manages active analysis sessions, coordinates multi-threaded task lifecycles, and exposes a comprehensive suite of reverse-engineering primitives ranging from safe inspection queries to stateful binary mutations and dynamic expression evaluation. 

This page provides a high-level overview of the backend architecture. For detailed technical information, refer to the child pages:
- [Sessions, Modes and Safety](#3.1)
- [Analysis and Task Lifecycle](#3.2)
- [Inspection Capabilities](#3.3)
- [Mutation Capabilities](#3.4)
- [Generic API Bridge (binja.call / binja.eval)](#3.5)

```mermaid
graph TD
    subgraph "Natural Language Space"
        AI["AI Agent Tool Request"] -->|JSON-RPC| MCP["SimpleMcpServer Layer"]
    end

    subgraph "Code Entity Space"
        MCP -->|Dispatch| BB["BinjaBackend\n(binary_ninja_headless_mcp/backend.py:33)"]
        BB -->|Inherits| LM["LifecycleMixin\n(binary_ninja_headless_mcp/lifecycle.py)"]
        BB -->|Manages| SR["SessionRecord\n(binary_ninja_headless_mcp/lifecycle.py)"]
        BB -->|Tracks| TR["TaskRecord\n(binary_ninja_headless_mcp/backend.py:39)"]
        SR -->|Wraps| BV["binaryninja.BinaryView"]
    end

    Sources: binary_ninja_headless_mcp/backend.py:33-46
```

---

## Architectural Overview

`BinjaBackend` acts as a facade that encapsulates all state required for headless reverse engineering. It maintains dictionaries of active sessions (`_sessions`), background or blocking tasks (`_tasks`), type libraries, type archives, and project handles [binary_ninja_headless_mcp/backend.py:38-44]. By inheriting from `LifecycleMixin`, it provides robust concurrency controls, operation scoping, and graceful degradation or cleanup during timeouts and cancellations.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Client["MCP Tool Dispatcher"] -->|Calls| Backend["BinjaBackend"]
        Backend -->|Session Management| Sessions["SessionRecord Map"]
        Backend -->|Task Tracking| Tasks["TaskRecord Map"]
        Backend -->|Environment Control| Env["DETERMINISM_ENV_KEYS"]
    end

    Sources: binary_ninja_headless_mcp/backend.py:24-46
```

---

## 3.1 Sessions, Modes and Safety

Sessions represent isolated binary workspaces. The backend supports opening binaries from file paths via `open_session()` [binary_ninja_headless_mcp/backend.py:50-65], raw byte arrays via `open_session_from_bytes()` [binary_ninja_headless_mcp/backend.py:94-142], or cloning existing sessions via `open_session_from_existing()` [binary_ninja_headless_mcp/backend.py:143-170]. 

To ensure deterministic analysis results across runs, the backend manages specific environment variables through `DETERMINISM_ENV_KEYS` [binary_ninja_headless_mcp/backend.py:24-28]. Sessions can transition between read-only and read-write modes dynamically using `set_session_mode()` [binary_ninja_headless_mcp/backend.py:176-193].

For details, see [Sessions, Modes and Safety](#3.1).

Sources: binary_ninja_headless_mcp/backend.py:24-193

---

## 3.2 Analysis and Task Lifecycle

Analysis runs and long-running operations are governed by `LifecycleMixin` internals. The backend wraps operations in `SessionRecord` and `TaskRecord` constructs, enforcing operation scopes, thread-safe locking, control generations, and cancellation mechanisms. Drain timeouts ensure that background analysis threads exit cleanly during server shutdown.

For details, see [Analysis and Task Lifecycle](#3.2).

Sources: binary_ninja_headless_mcp/backend.py:19-21

---

## 3.3 Inspection Capabilities

The backend exposes rich read-only query capabilities against the underlying `BinaryView`. This includes parsing functions, strings, sections, segments, symbols, data variables, cross-references (xrefs), and disassembly or intermediate languages (LLIL, MLIL, HLIL, SSA). Native memory reads are bounded by safety limits such as `MAX_MEMORY_READ_BYTES` [binary_ninja_headless_mcp/backend.py:30].

For details, see [Inspection Capabilities](#3.3).

Sources: binary_ninja_headless_mcp/backend.py:30-31

---

## 3.4 Mutation Capabilities

For active engineering workflows, the backend provides mutation primitives including byte patching, symbol and comment annotations, type parsing, type libraries and archives management, database snapshots (BNDB), workflow modifications, and loader rebasing. All mutations interact safely with binaryninja's undo transaction machinery.

For details, see [Mutation Capabilities](#3.4).

Sources: binary_ninja_headless_mcp/backend.py:33-46

---

## 3.5 Generic API Bridge (binja.call / binja.eval)

To support advanced programmatic exploration beyond pre-defined MCP tools, the backend provides `binja.call` and `binja.eval` interfaces. These execute arbitrary Python expressions against the binary ninja API within the context of a session, capturing stdout and protecting session state during execution while handling security and error boundaries.

For details, see [Generic API Bridge (binja.call / binja.eval)](#3.5).

Sources: binary_ninja_headless_mcp/backend.py:33-46

---

