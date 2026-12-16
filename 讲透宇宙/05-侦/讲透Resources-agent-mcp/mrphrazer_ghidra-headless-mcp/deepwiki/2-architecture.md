<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/ghidra-headless-mcp · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra_headless_mcp/__init__.py](ghidra_headless_mcp/__init__.py)
- [ghidra_headless_mcp/cli.py](ghidra_headless_mcp/cli.py)

</details>



The `ghidra-headless-mcp` system is organized into a layered architecture designed to bridge the gap between high-level Model Context Protocol (MCP) requests and the low-level Ghidra Java API. The system transitions from a JSON-RPC interface to a Pythonic backend abstraction, and finally into the Ghidra JVM via `pyghidra`.

### System Overview

The architecture follows a linear request flow:
1.  **CLI Entrypoint**: Handles argument parsing and selects the backend type.
2.  **MCP Server Layer**: Manages the JSON-RPC lifecycle and transport (stdio/TCP).
3.  **Backend Abstraction**: Provides a unified interface for tool execution, implemented by either a live Ghidra instance or a simulation layer.
4.  **Ghidra JVM**: The underlying analysis engine accessed via `pyghidra`.

#### Component Stack Diagram

This diagram illustrates how the system components map to specific code entities and how data flows from the agent to the analysis engine.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent/Client)"
        A["MCP Client (e.g. Claude Code)"]
    end

    subgraph "Application Layer (ghidra_headless_mcp)"
        B["cli.py: main()"] 
        C["server.py: SimpleMcpServer"]
    end

    subgraph "Abstraction Layer (Backends)"
        D["backend.py: GhidraBackend"]
        E["fake_ghidra.py: FakeGhidraBackend"]
    end

    subgraph "Code Entity Space (Ghidra/JVM)"
        F["pyghidra (Bridge)"]
        G["Ghidra (Java API)"]
    end

    A -- "JSON-RPC (stdio/tcp)" --> C
    B -- "Initializes" --> C
    C -- "dispatches to" --> D
    C -- "dispatches to" --> E
    D -- "calls" --> F
    F -- "interacts with" --> G
```
Sources: [ghidra_headless_mcp/cli.py:81-98](), [ghidra_headless_mcp/server.py:25-50](), [ghidra_headless_mcp/backend.py:45-60]()

---

### CLI Entrypoint

The `cli.py` module serves as the bootstrap for the application. It is responsible for parsing configuration such as transport modes (`stdio` vs `tcp`) and determining whether to initialize the real `GhidraBackend` or the `FakeGhidraBackend` for testing purposes.

| Component | Responsibility | Key Function |
| :--- | :--- | :--- |
| **Parser** | Validates `GHIDRA_INSTALL_DIR` and transport settings. | `build_parser()` |
| **Backend Factory** | Instantiates the requested backend implementation. | `build_backend()` |
| **Runner** | Starts the server loop on the chosen transport. | `main()` |

Sources: [ghidra_headless_mcp/cli.py:17-47](), [ghidra_headless_mcp/cli.py:69-79]()

---

### Core Components

The system is divided into three primary functional areas, each covered in detail in their respective child pages.

#### 1. MCP Server Layer (`SimpleMcpServer`)
The `SimpleMcpServer` class in `server.py` implements the MCP protocol. It handles the framing of messages over stdio or TCP and dynamically maps MCP `tools/call` requests to methods provided by the backend. It ensures that responses follow the dual-content format: a machine-readable `structuredContent` payload and a human-readable text summary for the LLM context.

For details, see [MCP Server Layer](#2.1).
Sources: [ghidra_headless_mcp/server.py:25-40](), [ghidra_headless_mcp/server.py:321-350]()

#### 2. GhidraBackend: Live Backend
The `GhidraBackend` in `backend.py` is the production implementation. It manages the `pyghidra` lifecycle, initializes the Ghidra JVM, and maintains `SessionRecord` objects to track open programs. It uses a `ThreadPoolExecutor` to handle potentially long-running Ghidra tasks asynchronously while maintaining transactional integrity through `_with_write` contexts.

For details, see [GhidraBackend: Live Backend](#2.2).
Sources: [ghidra_headless_mcp/backend.py:45-100](), [ghidra_headless_mcp/backend.py:170-195]()

#### 3. FakeGhidraBackend: Simulation Layer
The `FakeGhidraBackend` in `fake_ghidra.py` provides a high-fidelity simulation of Ghidra's behavior without requiring a Java runtime or Ghidra installation. It uses dynamic dispatch via `__getattr__` to simulate the 212+ tools and maintains an internal state to track memory, symbols, and functions. This is the primary backend used for CI and rapid development.

For details, see [FakeGhidraBackend: Simulation Layer](#2.3).
Sources: [ghidra_headless_mcp/fake_ghidra.py:40-75](), [ghidra_headless_mcp/fake_ghidra.py:100-130]()

---

### Transaction and Session Management

A critical aspect of the architecture is how it handles state. All modifications to a Ghidra program must occur within a transaction. The architecture abstracts this through "Sessions."

#### Session Lifecycle Diagram

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as SimpleMcpServer
    participant B as GhidraBackend
    participant G as Ghidra JVM

    C->>S: tools/call (program.open)
    S->>B: open_program(path)
    B->>G: pyghidra.open_program()
    G-->>B: ProgramDB Object
    B-->>S: SessionRecord (read-only)
    S-->>C: session_id

    C->>S: tools/call (patch.bytes)
    S->>B: patch_bytes(session_id, ...)
    B->>B: _with_write(session_id)
    B->>G: startTransaction()
    G-->>B: tx_id
    B->>G: setBytes(...)
    B->>G: endTransaction(tx_id, commit=True)
    B-->>S: Success
    S-->>C: Result
```

For details on how transactions and sessions are managed across both backends, see [Program Sessions and Transaction Management](#2.4).
Sources: [ghidra_headless_mcp/backend.py:215-245](), [ghidra_headless_mcp/backend.py:300-330]()

---

