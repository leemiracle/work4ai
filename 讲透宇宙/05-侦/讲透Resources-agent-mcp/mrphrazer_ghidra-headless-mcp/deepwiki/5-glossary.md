<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/ghidra-headless-mcp · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FEATURE_SUPPORT.md](FEATURE_SUPPORT.md)
- [README.md](README.md)
- [ghidra_headless_mcp/backend.py](ghidra_headless_mcp/backend.py)
- [ghidra_headless_mcp/fake_ghidra.py](ghidra_headless_mcp/fake_ghidra.py)
- [ghidra_headless_mcp/fuzz_support.py](ghidra_headless_mcp/fuzz_support.py)
- [ghidra_headless_mcp/server.py](ghidra_headless_mcp/server.py)

</details>



This glossary defines the technical terms, Ghidra-specific concepts, and Model Context Protocol (MCP) terminology used throughout the `ghidra-headless-mcp` codebase.

## 1. Core System Terms

### Ghidra
The underlying National Security Agency (NSA) Software Reverse Engineering (SRE) framework. The server interacts with Ghidra's Java API via the `pyghidra` bridge [ghidra_headless_mcp/backend.py:85-87]().

### MCP (Model Context Protocol)
An open protocol that enables AI agents to interact with external tools and data sources. This project implements an MCP server that exposes Ghidra's capabilities as JSON-RPC tools [ghidra_headless_mcp/server.py:1-10]().

### Backend
The abstraction layer that communicates with Ghidra.
*   **Live Backend (`GhidraBackend`)**: Uses `pyghidra` to drive a real Ghidra JVM instance [ghidra_headless_mcp/backend.py:75-94]().
*   **Fake Backend (`FakeGhidraBackend`)**: A pure-Python simulation used for testing and development without requiring a Ghidra installation [ghidra_headless_mcp/fake_ghidra.py:114-121]().

### Session
A tracked instance of an open Ghidra program. Sessions manage the lifecycle of the project, program, and associated decompiler interfaces [ghidra_headless_mcp/backend.py:34-59]().

### Transaction
A unit of work in Ghidra that allows for atomic modifications. The server supports multi-tool transactions via `transaction.begin` and `transaction.commit` [ghidra_headless_mcp/server.py:143-148]().

---

## 2. Technical Architecture Concepts

The following diagram illustrates the relationship between MCP-exposed names and the internal Python implementation entities.

**Mapping: MCP Tool Space to Backend Implementation**
```mermaid
graph TD
    subgraph "MCP Tool Space"
        T1["program.open"]
        T2["function.list"]
        T3["decomp.function"]
        T4["transaction.begin"]
    end

    subgraph "GhidraBackend (backend.py)"
        B1["session_open()"]
        B2["binary_functions()"]
        B3["decomp_function()"]
        B4["undo_begin()"]
    end

    subgraph "Ghidra JVM / PyGhidra"
        J1["AutoConfigLauncher"]
        J2["FlatProgramAPI"]
        J3["DecompInterface"]
    end

    T1 --> B1
    T2 --> B2
    T3 --> B3
    T4 --> B4

    B1 --> J1
    B2 --> J2
    B3 --> J3
```
**Sources:** [ghidra_headless_mcp/server.py:37-148](), [ghidra_headless_mcp/backend.py:75-170]()

### SessionRecord
A dataclass in the backend that stores state for an active program, including its `session_id`, the Ghidra `program` object, and the `FlatAPI` instance [ghidra_headless_mcp/backend.py:34-59]().

### TaskRecord
Used to track asynchronous operations, such as long-running analysis. It wraps a `concurrent.futures.Future` and provides a `task_id` for polling [ghidra_headless_mcp/backend.py:63-73]().

### Tool Spec
A dictionary defining the metadata for an MCP tool, including its name, description, and required JSON schema properties [ghidra_headless_mcp/server.py:20-35]().

---

## 3. Data Flow and State Management

**System Data Flow: Request to Execution**
```mermaid
sequenceDiagram
    participant Client as MCP Client (AI Agent)
    participant Server as SimpleMcpServer
    participant Backend as GhidraBackend / FakeGhidraBackend
    participant Ghidra as Ghidra JVM (via pyghidra)

    Client->>Server: JSON-RPC "tools/call" (e.g., "program.open")
    Server->>Server: Lookup tool in _BACKEND_TOOL_NAME_MAP
    Server->>Backend: Invoke mapped method (e.g., session_open)
    
    alt Live Mode
        Backend->>Ghidra: JVM call (pyghidra)
        Ghidra-->>Backend: Java Objects / Results
    else Fake Mode
        Backend->>Backend: Update _FakeSession state
    end

    Backend-->>Server: Python Dict Result
    Server-->>Client: structuredContent + summary text
```
**Sources:** [ghidra_headless_mcp/server.py:440-480](), [ghidra_headless_mcp/backend.py:116-169](), [ghidra_headless_mcp/fake_ghidra.py:156-193]()

---

## 4. Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Address Schema** | JSON schema allowing addresses as either hex strings or integers. | [ghidra_headless_mcp/server.py:16-18]() |
| **Canonical Alias** | Mapping in the fake backend that routes MCP-style names to internal methods. | [ghidra_headless_mcp/fake_ghidra.py:126-129]() |
| **Deterministic Mode** | A flag (`--deterministic`) that forces Ghidra to use fixed timestamps and IDs for reproducible analysis. | [ghidra_headless_mcp/backend.py:83-87]() |
| **Escape Hatch** | Tools like `ghidra.eval` or `ghidra.script` that allow raw execution of Python/Ghidra code. | [ghidra_headless_mcp/server.py:40-41]() |
| **Fake Session** | An in-memory object (`_FakeSession`) that simulates Ghidra's program state (memory, symbols, types). | [ghidra_headless_mcp/fake_ghidra.py:18-101]() |
| **Managed Project** | A temporary Ghidra project directory created by the server that is deleted upon session closure. | [ghidra_headless_mcp/backend.py:47-48]() |
| **Paged Mode** | A response behavior for `tools/list` that uses `offset` and `limit` to prevent context window overflow. | [README.md:144-152]() |
| **Structured Content** | The full machine-readable JSON payload returned by an MCP tool. | [ghidra_headless_mcp/server.py:472-475]() |
| **Summary Text** | A human-readable (and LLM-readable) string representation of a tool's result. | [ghidra_headless_mcp/server.py:476-479]() |
| **Vibe Coding** | The development philosophy used for this project (100% vibe coded). | [README.md:7-7]() |

---

## 5. Feature Categories

The codebase organizes 212 tools into 34 functional families. Key categories include:

*   **Program Lifecycle (`program.*`)**: Opening, closing, saving, and exporting binaries [FEATURE_SUPPORT.md:28-34]().
*   **Listing & Disassembly (`listing.*`)**: Navigation of code units and disassembly of instructions [FEATURE_SUPPORT.md:36-45]().
*   **Decompiler (`decomp.*`)**: Generation of C-like pseudocode from assembly [FEATURE_SUPPORT.md:99-105]().
*   **Data Types (`type.*`, `layout.*`)**: Management of structures, unions, enums, and C-type parsing [FEATURE_SUPPORT.md:85-98]().
*   **Graph Extraction (`graph.*`)**: Retrieval of Control Flow Graphs (CFG) and call trees [FEATURE_SUPPORT.md:107-113]().

**Sources:** [FEATURE_SUPPORT.md:13-26](), [ghidra_headless_mcp/server.py:37-180]()