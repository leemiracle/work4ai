# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FEATURE_SUPPORT.md](FEATURE_SUPPORT.md)
- [README.md](README.md)
- [ghidra_headless_mcp/__init__.py](ghidra_headless_mcp/__init__.py)

</details>



The `ghidra-headless-mcp` project provides a headless [Ghidra](https://ghidra-sre.org/) server implementation that communicates via the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/). It is designed specifically for AI agents to perform deep reverse-engineering tasks—such as disassembly, decompilation, type reconstruction, and patching—within containerized or sandboxed environments without a graphical user interface [README.md:1-13]().

The system bridges the gap between high-level LLM reasoning and low-level binary analysis by exposing Ghidra's complex Java API as a flat, discoverable catalog of 212 specialized tools [README.md:15-17]().

## Core Concepts

The project is built around several key architectural pillars:

*   **Agent-Centric Design**: Tools return structured JSON (`structuredContent`) for machine consumption alongside compact text summaries to minimize token usage [README.md:154-159]().
*   **Transactional Integrity**: While read-only by default, the server supports explicit transaction management (`transaction.*`) and undo/redo workflows to allow agents to iterate safely on analysis [FEATURE_SUPPORT.md:28-34]().
*   **Dual-Backend Strategy**: A real backend leverages `pyghidra` to bridge into a Ghidra JVM, while a fake backend provides a high-fidelity simulation for CI/CD and development without requiring a Ghidra installation [README.md:21-22]().
*   **Escape Hatches**: For workflows not covered by the 212 pre-defined tools, the server exposes `ghidra.eval`, `ghidra.call`, and `ghidra.script` to allow direct execution of arbitrary Python/Ghidra commands [FEATURE_SUPPORT.md:11]().

## System Architecture

The following diagram illustrates how a request flows from an AI Agent (Natural Language Space) through the MCP transport into the concrete Ghidra entities (Code Entity Space).

### Request Flow and Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (AI Agent)"
        A["Agent/LLM"] -- "tools/call (e.g., 'decomp.function')" --> B["MCP Client (Claude/Codex)"]
    end

    subgraph "ghidra-headless-mcp (Bridge)"
        B -- "JSON-RPC over stdio/TCP" --> C["SimpleMcpServer"]
        C -- "Dispatch to" --> D["GhidraBackend / FakeGhidraBackend"]
        
        subgraph "Code Entity Space"
            D -- "pyghidra bridge" --> E["Ghidra JVM"]
            E --> F["ProgramDB"]
            E --> G["DecompInterface"]
            E --> H["DataTypeManager"]
        end
    end

    style C stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [ghidra_headless_mcp/server.py:1-20](), [ghidra_headless_mcp/backend.py:1-50](), [README.md:72-116]()

## Major Components

The codebase is organized into three primary layers:

1.  **Transport Layer (`SimpleMcpServer`)**: Handles the MCP protocol handshake, tool discovery (`tools/list`), and JSON-RPC framing over `stdio` or `TCP` [ghidra_headless_mcp/server.py:34-45]().
2.  **Backend Abstraction (`GhidraBackend`)**: Manages the lifecycle of Ghidra sessions, including opening programs, managing the `ThreadPoolExecutor` for async tasks, and providing the transactional wrapper `_with_write` for mutations [ghidra_headless_mcp/backend.py:100-150]().
3.  **Simulation Layer (`FakeGhidraBackend`)**: Implements a dynamic dispatcher that mimics Ghidra's behavior using Python primitives, allowing for robust testing of the tool logic without a heavy JVM dependency [ghidra_headless_mcp/fake_ghidra.py:10-60]().

### Tool Taxonomy and Namespaces
The 212 tools are organized into namespaces that reflect Ghidra's internal subsystems.

| Namespace | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `program.*` | Project/Program lifecycle and metadata | [FEATURE_SUPPORT.md:28-34]() |
| `listing.*` | Instruction and Data unit navigation | [FEATURE_SUPPORT.md:36-46]() |
| `decomp.*` | Decompiler AST and high-level C output | [FEATURE_SUPPORT.md:98-105]() |
| `type.*` | Data type management and C parsing | [FEATURE_SUPPORT.md:85-91]() |
| `layout.*` | Composite type (Struct/Union) reconstruction | [FEATURE_SUPPORT.md:92-97]() |
| `patch.*` | Assembly and NOP injection | [FEATURE_SUPPORT.md:44-45]() |

## Detailed Documentation

For more in-depth technical information, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation steps, environment variables like `GHIDRA_INSTALL_DIR`, and how to use the `--fake-backend` flag.
*   **[Feature Catalog and Tool Taxonomy](#1.2)**: A complete list of all 34 tool families and the specific parameters for the 212 available tools.

**Sources:** [README.md:15-22](), [FEATURE_SUPPORT.md:13-27](), [ghidra_headless_mcp/__init__.py:1-15]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_headless_mcp.py](ghidra_headless_mcp.py)
- [ghidra_headless_mcp/__main__.py](ghidra_headless_mcp/__main__.py)
- [ghidra_headless_mcp/cli.py](ghidra_headless_mcp/cli.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides technical details for installing, configuring, and running the `ghidra-headless-mcp` server. It covers the CLI entry points, environment requirements, and the transport mechanisms used to communicate with Model Context Protocol (MCP) clients.

## Installation and Requirements

The project is a Python-based MCP server that interfaces with Ghidra via the `pyghidra` library. It requires Python 3.11 or later [pyproject.toml:10-10]().

### Dependencies
The core dependency is `pyghidra` (version 3.0.2 or higher), which provides the bridge to the Ghidra JVM [pyproject.toml:21-23](). For development, additional tools like `pytest` and `ruff` are specified in the `dev` optional dependencies [pyproject.toml:25-29]().

### Environment Variables
The "Real" backend requires access to a Ghidra installation. This is primarily configured via the `GHIDRA_INSTALL_DIR` environment variable [ghidra_headless_mcp/cli.py:60-66]().

| Variable | Description |
| :--- | :--- |
| `GHIDRA_INSTALL_DIR` | Path to the root directory of a Ghidra installation. Required for `GhidraBackend`. |
| `GHIDRA_HEADLESS_MCP_FAKE_BACKEND` | If set to `1`, the server defaults to using `FakeGhidraBackend`. |

## CLI Usage and Entry Points

The package provides multiple ways to launch the server. It defines two console scripts: `ghidra_headless_mcp` and `ghidra-headless-mcp` [pyproject.toml:31-33]().

### Startup Logic Flow
The `main` function in `cli.py` handles argument parsing and orchestrates the initialization of the backend and server components.

**CLI Startup Sequence**
```mermaid
graph TD
    A["cli:main()"] --> B["cli:build_parser()"]
    B --> C["cli:build_backend()"]
    C --> D{Is --fake-backend?}
    D -- "Yes" --> E["FakeGhidraBackend"]
    D -- "No" --> F["cli:resolve_install_dir()"]
    F --> G["cli:load_pyghidra_module()"]
    G --> H["GhidraBackend"]
    E --> I["SimpleMcpServer(backend)"]
    H --> I
    I --> J{Transport Mode?}
    J -- "stdio" --> K["server:serve_stdio()"]
    J -- "tcp" --> L["server:serve_tcp()"]
```
Sources: [ghidra_headless_mcp/cli.py:81-98](), [ghidra_headless_mcp/cli.py:69-79](), [ghidra_headless_mcp/cli.py:17-47]()

### Command Line Arguments
The `build_parser` function defines the following interface [ghidra_headless_mcp/cli.py:17-47]():

*   `--transport {stdio, tcp}`: Defines the communication channel. MCP clients typically expect `stdio` [ghidra_headless_mcp/cli.py:25-29]().
*   `--host` / `--port`: Configures the listener when using `tcp` transport [ghidra_headless_mcp/cli.py:30-31]().
*   `--fake-backend`: Disables Ghidra/JVM requirements and uses a simulated backend [ghidra_headless_mcp/cli.py:33-36]().
*   `--ghidra-install-dir`: Overrides the `GHIDRA_INSTALL_DIR` environment variable [ghidra_headless_mcp/cli.py:37-40]().
*   `--deterministic`: (Default: True) Ensures predictable behavior for process-level startup [ghidra_headless_mcp/cli.py:42-46]().

## Transport Modes

The server supports two transport layers implemented within `SimpleMcpServer`.

### stdio (Standard Input/Output)
This is the standard mode for MCP. The server reads JSON-RPC messages from `stdin` and writes responses to `stdout`. Logging and status messages are redirected to `stderr` to avoid corrupting the protocol stream [ghidra_headless_mcp/cli.py:88-93]().

### TCP
Used primarily for debugging or remote connection scenarios. The server listens on a specified host and port, handling incoming socket connections via `server.serve_tcp(host, port)` [ghidra_headless_mcp/cli.py:94-94]().

**Transport Implementation Mapping**
| CLI Argument | Function Call | Code Entity |
| :--- | :--- | :--- |
| `--transport stdio` | `server.serve_stdio()` | `SimpleMcpServer` |
| `--transport tcp` | `server.serve_tcp(host, port)` | `SimpleMcpServer` |

Sources: [ghidra_headless_mcp/cli.py:88-97](), [ghidra_headless_mcp/server.py:1-15]() (referenced via import in cli.py)

## The Simulation Layer (fake-backend)

The `--fake-backend` flag allows the server to run without a Ghidra installation or a Java runtime. This is critical for CI/CD pipelines and local development of the MCP wrapper itself.

### Implementation: FakeGhidraBackend
When `--fake-backend` is active, the `build_backend` function instantiates `FakeGhidraBackend` instead of `GhidraBackend` [ghidra_headless_mcp/cli.py:69-71]().

**Backend Selection Logic**
```mermaid
graph LR
    subgraph "CLI Layer (cli.py)"
        M["main()"]
        BB["build_backend()"]
    end

    subgraph "Backend Space"
        FB["FakeGhidraBackend (fake_ghidra.py)"]
        RB["GhidraBackend (backend.py)"]
    end

    M --> BB
    BB -- "args.fake_backend == True" --> FB
    BB -- "args.fake_backend == False" --> RB
```
Sources: [ghidra_headless_mcp/cli.py:69-79](), [ghidra_headless_mcp/fake_ghidra.py:1-20](), [ghidra_headless_mcp/backend.py:1-20]()

### Characteristics of Fake Mode
1.  **No JVM**: Does not attempt to load `pyghidra` or initialize a Ghidra instance [ghidra_headless_mcp/cli.py:70-73]().
2.  **Deterministic**: Uses fixed responses and simulated state to ensure tests are reproducible [ghidra_headless_mcp/cli.py:71-71]().
3.  **Tool Parity**: Implements the same interface as the real backend, allowing MCP clients to "discover" the same 200+ tools even in simulation.

Sources: [ghidra_headless_mcp/cli.py:1-99](), [pyproject.toml:1-81]()

---

# Page: Feature Catalog and Tool Taxonomy

# Feature Catalog and Tool Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FEATURE_SUPPORT.md](FEATURE_SUPPORT.md)
- [README.md](README.md)
- [ghidra_headless_mcp/server.py](ghidra_headless_mcp/server.py)

</details>



This page provides a comprehensive reference for the 212 tools and 34 tool families exposed by the Ghidra Headless MCP server. It details the hierarchical namespace organization, the mechanics of tool discovery, and the "escape hatch" mechanisms for arbitrary API access.

## Tool Discovery and Pagination

The server exposes its capabilities through the standard MCP `tools/list` method. Because the catalog is extensive (212 tools), the server implements a robust discovery interface that supports filtering and pagination to prevent context overflow in LLM agents.

### Discovery Interface Implementation
The `SimpleMcpServer` handles tool listing by combining static server-level tools with dynamic tools registered from the `GhidraBackend` [ghidra_headless_mcp/server.py:465-470]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `prefix` | `string` | Filters tools by namespace (e.g., `program.`) [ghidra_headless_mcp/server.py:480-481](). |
| `query` | `string` | Substring match against tool names or descriptions [ghidra_headless_mcp/server.py:483-484](). |
| `limit` | `integer` | Number of tools to return (default: 50 in paged mode) [ghidra_headless_mcp/server.py:488-490](). |
| `offset` | `integer` | Starting index for pagination [ghidra_headless_mcp/server.py:491-492](). |

### Tool Registration Flow
The following diagram illustrates how Ghidra-side methods are mapped to MCP tool definitions.

**Tool Mapping Architecture**
```mermaid
graph TD
    subgraph "GhidraBackend (backend.py)"
        B1["session_open()"]
        B2["decomp_function()"]
        B3["patch_assemble()"]
    end

    subgraph "SimpleMcpServer (server.py)"
        M1["_BACKEND_TOOL_NAME_MAP"]
        M2["_make_tool_spec()"]
        M3["tools/list Handler"]
    end

    B1 -->|mapped to| M1
    M1 -->|"program.open"| M2
    M2 -->|"JSON Schema Generation"| M3
    M3 -->|"MCP Client"| Client["AI Agent / MCP Host"]
```
**Sources:** [ghidra_headless_mcp/server.py:37-180](), [ghidra_headless_mcp/server.py:408-435]()

---

## Tool Taxonomy: The 34 Tool Families

Tools are organized into hierarchical namespaces. Each namespace corresponds to a specific Ghidra subsystem or reverse-engineering workflow.

### 1. Program & Project Lifecycle (`program.*`, `project.*`)
Manages the lifecycle of Ghidra programs and projects.
- **Key Tools:** `program.open`, `program.open_bytes`, `program.save`, `project.folders.list`, `project.search.programs`.
- **Implementation:** Sessions are tracked via `SessionRecord` objects in the backend [ghidra_headless_mcp/backend.py:100-112]().

### 2. Analysis & Task Management (`analysis.*`, `task.*`)
Controls Ghidra's auto-analysis engine and monitors background tasks.
- **Key Tools:** `analysis.status`, `analysis.update_and_wait`, `task.status`, `task.cancel`.
- **Implementation:** Long-running tasks are managed using a `ThreadPoolExecutor` and tracked via `TaskRecord` [ghidra_headless_mcp/backend.py:114-121]().

### 3. Listing & Disassembly (`listing.*`, `patch.*`)
Navigation and modification of the assembly listing.
- **Key Tools:** `listing.code_unit.at`, `listing.disassemble.range`, `patch.assemble`, `patch.nop`.
- **Sources:** [FEATURE_SUPPORT.md:38-45]()

### 4. Decompiler & P-Code (`decomp.*`, `pcode.*`)
High-level language representation and intermediate representation (IR) access.
- **Key Tools:** `decomp.function`, `decomp.tokens`, `pcode.block`, `pcode.varnode_uses`.
- **Implementation:** Uses `DecompInterface` for live decompilation [ghidra_headless_mcp/backend.py:1515-1540]().

### 5. Types & Layouts (`type.*`, `layout.*`)
Data type management and structure/enum reconstruction.
- **Key Tools:** `type.define_c`, `type.parse_c`, `layout.struct.create`, `layout.struct.field.add`.
- **Sources:** [FEATURE_SUPPORT.md:87-99]()

### 6. Transactions (`transaction.*`)
Ensures data integrity during mutations.
- **Key Tools:** `transaction.begin`, `transaction.commit`, `transaction.undo`, `transaction.redo`.
- **Behavior:** Mutations in `GhidraBackend` are wrapped in `_with_write` decorators which ensure an active transaction [ghidra_headless_mcp/backend.py:365-385]().

---

## Escape Hatches: Direct API Access

For workflows not covered by the 212 standard tools, the server provides three "escape hatches" that allow direct interaction with the Ghidra API.

| Tool | Purpose | Implementation |
| :--- | :--- | :--- |
| `ghidra.call` | Direct invocation of backend methods by name. | `call_api` in [ghidra_headless_mcp/backend.py:1451-1460]() |
| `ghidra.eval` | Evaluation of arbitrary Python expressions in the Ghidra context. | `eval_code` in [ghidra_headless_mcp/backend.py:1462-1473]() |
| `ghidra.script` | Execution of multi-line Python scripts. | `run_script` in [ghidra_headless_mcp/backend.py:1475-1490]() |

**Data Flow: Natural Language to Ghidra API**
```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCP as SimpleMcpServer
    participant BE as GhidraBackend
    participant JVM as Ghidra JVM (pyghidra)

    Agent->>MCP: tools/call {name: "ghidra.call", arguments: {func: "get_function_at", args: ["0x401000"]}}
    MCP->>BE: call_api("get_function_at", "0x401000")
    BE->>BE: getattr(self, "binary_get_function_at")
    BE->>JVM: flat_api.getFunctionAt(addr)
    JVM-->>BE: Function Object
    BE-->>MCP: Structured Dictionary
    MCP-->>Agent: JSON Response + Text Summary
```
**Sources:** [ghidra_headless_mcp/server.py:644-660](), [ghidra_headless_mcp/backend.py:1451-1460]()

---

## Response Format and Structured Content

The server utilizes a dual-content response format to balance machine readability with LLM context efficiency.

1.  **`structuredContent`**: A full JSON payload containing the complete data returned by the Ghidra backend [ghidra_headless_mcp/server.py:672-675]().
2.  **`content[0].text`**: A concise, human-readable summary string designed for the LLM's primary context window [ghidra_headless_mcp/server.py:676-679]().

### Example Response Structure
```json
{
  "content": [
    {
      "type": "text",
      "text": "Function main at 0x00401230 (156 bytes)"
    }
  ],
  "structuredContent": {
    "name": "main",
    "address": "0x00401230",
    "size": 156,
    "signature": "int main(int argc, char ** argv)",
    "is_thunk": false
  }
}
```
**Sources:** [ghidra_headless_mcp/server.py:663-680](), [README.md:154-159]()

---
**Sources:**
- [ghidra_headless_mcp/server.py:37-180]() (Tool mapping definitions)
- [ghidra_headless_mcp/server.py:465-515]() (Discovery and pagination logic)
- [ghidra_headless_mcp/backend.py:100-121]() (Session and Task data structures)
- [ghidra_headless_mcp/backend.py:1451-1490]() (Escape hatch implementations)
- [FEATURE_SUPPORT.md:1-100]() (Feature categorization)

---

# Page: Architecture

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

# Page: MCP Server Layer

# MCP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ghidra_headless_mcp/server.py](ghidra_headless_mcp/server.py)

</details>



The MCP Server Layer is the communication bridge between the Model Context Protocol (MCP) clients (such as LLMs or IDEs) and the Ghidra orchestration logic. It implements a JSON-RPC 2.0 interface, handling transport framing, protocol negotiation, and the dynamic mapping of Ghidra backend capabilities into a standardized tool schema.

## SimpleMcpServer Architecture

The core of this layer is the `SimpleMcpServer` class [ghidra_headless_mcp/server.py:228-232](). It is designed to be transport-agnostic, supporting both standard I/O (stdio) for local subprocess integration and TCP sockets for remote or networked connectivity.

### Request Lifecycle and Framing

The server processes messages through a structured lifecycle:
1.  **Framing**: For stdio, the server reads line-delimited JSON. For TCP, it utilizes a `socketserver.StreamRequestHandler` [ghidra_headless_mcp/server.py:533-543]().
2.  **Parsing**: Incoming bytes are decoded and parsed into JSON-RPC request objects.
3.  **Dispatching**: The `_handle_request` method [ghidra_headless_mcp/server.py:339-367]() routes the request based on the MCP method (e.g., `initialize`, `tools/list`, `tools/call`).
4.  **Execution**: Tool calls are routed through `_handle_tool_call` [ghidra_headless_mcp/server.py:446-490](), which invokes the corresponding method on the `GhidraBackend`.
5.  **Serialization**: The result is wrapped in a standard MCP response format and sent back to the client.

### Data Flow Diagram: Request to Execution

The following diagram illustrates how a natural language intent (translated by an LLM into a tool call) flows through the code entities.

**JSON-RPC Tool Execution Flow**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (LLM/IDE)"
    participant Server as "SimpleMcpServer"
    participant Registry as "Tool Registry (_BACKEND_TOOL_NAME_MAP)"
    participant Backend as "GhidraBackend / FakeGhidraBackend"

    Client->>Server: JSON-RPC "tools/call" {name: "function.list", arguments: {...}}
    Note over Server: _handle_request() identifies "tools/call"
    Server->>Registry: Lookup "function.list"
    Registry-->>Server: Map to backend method "binary_functions"
    Server->>Backend: invoke "binary_functions(**arguments)"
    Backend-->>Server: Return Structured Data (dict/list)
    Note over Server: _format_tool_response() creates dual-content
    Server-->>Client: JSON-RPC Result {content: [Text, JSON]}
```
Sources: [ghidra_headless_mcp/server.py:339-367](), [ghidra_headless_mcp/server.py:37-180](), [ghidra_headless_mcp/server.py:446-490]()

## Tool Registration and Mapping

The server does not hardcode every tool's logic. Instead, it dynamically generates the tool catalog by inspecting the `GhidraBackend`.

### Dynamic Registration
During initialization, the server iterates through the `_BACKEND_TOOL_NAME_MAP` [ghidra_headless_mcp/server.py:37-180](). This map associates human-readable MCP tool names (e.g., `decomp.function`) with the internal Python method names in the backend (e.g., `decomp_function`).

### Parameter Type Mapping
The server uses Python's `inspect` module to perform "Type-to-Schema" mapping [ghidra_headless_mcp/server.py:261-300](). It examines the type hints of the `GhidraBackend` methods to generate JSON Schema definitions for the MCP `tools/list` response:
*   `int` / `Address` type hints map to the `_ADDRESS_SCHEMA` (allowing both integers and hex strings) [ghidra_headless_mcp/server.py:16-18]().
*   `str` maps to `{"type": "string"}`.
*   `bool` maps to `{"type": "boolean"}`.
*   `list` / `dict` map to `array` / `object`.

Sources: [ghidra_headless_mcp/server.py:261-300](), [ghidra_headless_mcp/server.py:16-18]()

## Dual-Content Response Format

To satisfy both programmatic consumers and LLM reasoning, `SimpleMcpServer` implements a dual-content response policy in `_format_tool_response` [ghidra_headless_mcp/server.py:492-515]().

Every successful tool execution returns a list containing two items:
1.  **Structured Content**: A JSON-serialized representation of the raw data returned by Ghidra.
2.  **Summary Text**: A human-readable (and LLM-readable) string summary. If the backend provides a specific summary, it is used; otherwise, the server generates a generic "Command executed successfully" message.

| Content Type | Purpose | Example |
| :--- | :--- | :--- |
| `text` | Human-readable summary for LLM context | "Found 5 functions in program." |
| `json` | Raw structured data for tool-use/parsing | `{"functions": [{"name": "main", "address": 0x401000}, ...]}` |

Sources: [ghidra_headless_mcp/server.py:492-515](), [ghidra_headless_mcp/server.py:29-34]()

## Protocol Versioning and Error Handling

### Version Negotiation
Upon connection, the client sends an `initialize` request. The server responds with its name and version (sourced from `_version.py`) [ghidra_headless_mcp/server.py:369-383](). It currently implements MCP protocol version `2024-11-05` [ghidra_headless_mcp/server.py:375]().

### Error Handling Policy
The server distinguishes between different failure modes to provide helpful feedback to the LLM:
*   **Invalid Parameters**: Caught during the mapping phase or by Python's `TypeError` when calling the backend.
*   **Backend Errors**: Exceptions of type `GhidraBackendError` are caught in `_handle_tool_call` and returned as standard MCP error responses [ghidra_headless_mcp/server.py:481-489]().
*   **Execution Errors**: General exceptions are caught, logged, and returned with a `-32603` (Internal Error) JSON-RPC code to prevent server crashes [ghidra_headless_mcp/server.py:487-489]().

**System Component Mapping**
```mermaid
graph TD
    subgraph "MCP Server Layer (server.py)"
        S["SimpleMcpServer"]
        TR["_BACKEND_TOOL_NAME_MAP"]
        FR["_format_tool_response"]
    end

    subgraph "Backend Layer (backend.py / fake_ghidra.py)"
        GB["GhidraBackend"]
        FGB["FakeGhidraBackend"]
    end

    S -- "lookups" --> TR
    S -- "calls" --> GB
    S -- "calls" --> FGB
    GB -- "returns data" --> FR
    FGB -- "returns data" --> FR
```
Sources: [ghidra_headless_mcp/server.py:228-232](), [ghidra_headless_mcp/server.py:37-180](), [ghidra_headless_mcp/server.py:492-515]()

---

# Page: GhidraBackend: Live Backend

# GhidraBackend: Live Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_headless_mcp/backend.py](ghidra_headless_mcp/backend.py)

</details>



The `GhidraBackend` class is the core engine of the system, providing a high-level abstraction over the Ghidra API via `pyghidra`. It manages the lifecycle of the Ghidra JVM, maintains program sessions, ensures transactional integrity for modifications, and provides an asynchronous task system for long-running operations like analysis.

## JVM and Initialization

The backend manages the Ghidra environment through `pyghidra`. It ensures the JVM is initialized with the correct `GHIDRA_INSTALL_DIR` and manages a `ThreadPoolExecutor` to offload blocking Ghidra operations from the MCP server's main event loop.

*   **Initialization**: The `__init__` method accepts a `pyghidra_module` and an optional `install_dir` [ghidra_headless_mcp/backend.py:78-86]().
*   **Startup**: `_ensure_started()` uses a `_startup_lock` to verify the JVM is active. It configures the `PyGhidraLauncher` and calls `pyghidra.setup_ghidra()` [ghidra_headless_mcp/backend.py:1145-1175]().
*   **Concurrency**: A `ThreadPoolExecutor` with `max_workers=4` handles concurrent requests [ghidra_headless_mcp/backend.py:92-92]().

## Session and Task Management

State is maintained through two primary data structures: `SessionRecord` and `TaskRecord`.

### SessionRecord
A `SessionRecord` tracks the state of an open Ghidra program. It stores references to the Ghidra `Program` object, the `FlatProgramAPI`, and the `DecompInterface`.

| Field | Description |
| :--- | :--- |
| `session_id` | Unique UUID for the session [ghidra_headless_mcp/backend.py:37-37](). |
| `program` | The underlying Ghidra `Program` object [ghidra_headless_mcp/backend.py:39-39](). |
| `flat_api` | An instance of `FlatProgramAPI` for simplified operations [ghidra_headless_mcp/backend.py:40-40](). |
| `read_only` | Boolean flag preventing modifications if true [ghidra_headless_mcp/backend.py:46-46](). |
| `decompiler` | A cached `DecompInterface` instance [ghidra_headless_mcp/backend.py:51-51](). |
| `active_transaction_id` | Tracks the current open transaction for the program [ghidra_headless_mcp/backend.py:52-52](). |

### TaskRecord
Used for tracking asynchronous operations like `analysis_update`.

| Field | Description |
| :--- | :--- |
| `task_id` | Unique ID for the background task [ghidra_headless_mcp/backend.py:66-66](). |
| `future` | A `concurrent.futures.Future` representing the task [ghidra_headless_mcp/backend.py:68-68](). |
| `cancel_hook` | A callback to stop the Ghidra task [ghidra_headless_mcp/backend.py:70-70](). |

### Data Flow: Request to Backend
The following diagram illustrates how a request flows from the MCP layer into the `GhidraBackend` and interacts with the session state.

**GhidraBackend Request Lifecycle**
```mermaid
graph TD
    subgraph "MCP Server Layer"
        A["SimpleMcpServer"] -- "dispatch" --> B["Tool Registry"]
    end

    subgraph "GhidraBackend Space"
        B -- "call_tool" --> C["GhidraBackend Method"]
        C -- "lookup" --> D["_sessions: dict[str, SessionRecord]"]
        D -- "get Program" --> E["Ghidra JVM / pyghidra"]
        
        subgraph "Transactional Wrapper"
            E -- "modify" --> F["_with_write()"]
            F -- "begin" --> G["program.startTransaction()"]
            G -- "execute" --> H["Ghidra API Call"]
            H -- "commit" --> I["program.endTransaction()"]
        end
    end
```
Sources: [ghidra_headless_mcp/backend.py:75-92](), [ghidra_headless_mcp/backend.py:1177-1200](), [ghidra_headless_mcp/backend.py:1210-1234]()

## Session Lifecycle

The backend manages the creation of temporary Ghidra projects and the importing of binaries.

1.  **Open**: `session_open` allocates a project via `_allocate_project`, creates it with `_open_or_create_project`, and imports the binary using `_import_or_open_program` [ghidra_headless_mcp/backend.py:116-150]().
2.  **Register**: `_register_session` generates a UUID and populates the `SessionRecord` [ghidra_headless_mcp/backend.py:1177-1209]().
3.  **Close**: `session_close` terminates transactions, disposes of the program and decompiler, and cleans up temporary project files if `managed_project` is true [ghidra_headless_mcp/backend.py:257-285]().
4.  **Save**: `session_save` persists changes to the Ghidra database [ghidra_headless_mcp/backend.py:287-299]().

## Transactional Integrity

All modification operations must use the `_with_write` context manager. This ensures that:
1.  The session is not in `read_only` mode [ghidra_headless_mcp/backend.py:1215-1216]().
2.  A Ghidra transaction is started before the operation [ghidra_headless_mcp/backend.py:1224-1224]().
3.  The transaction is committed upon success or rolled back on failure [ghidra_headless_mcp/backend.py:1228-1234]().

**Modification Flow**
```mermaid
sequenceDiagram
    participant B as GhidraBackend
    participant S as SessionRecord
    participant P as Ghidra Program
    
    B->>B: _with_write(session_id)
    B->>S: Check read_only
    S-->>B: False
    B->>P: startTransaction("MCP Operation")
    P-->>B: tx_id
    Note over B,P: Execute tool logic (e.g., patch_bytes)
    alt Success
        B->>P: endTransaction(tx_id, True)
    else Failure
        B->>P: endTransaction(tx_id, False)
    end
```
Sources: [ghidra_headless_mcp/backend.py:1210-1234]()

## Key Operation Categories

### Analysis
The backend provides both synchronous and asynchronous analysis. `analysis_update` initiates a `ghidra.app.plugin.core.analysis.AutoAnalysisManager` task [ghidra_headless_mcp/backend.py:463-485]().

### Decompiler Integration
The `_get_decompiler` method lazily initializes a `DecompInterface`. It configures the decompiler for the specific program and caches it within the `SessionRecord` to improve performance for subsequent calls [ghidra_headless_mcp/backend.py:1236-1254]().

### Inspection and Modification
*   **Inspection**: Operations like `listing_get_instruction` use the `flat_api` to query the program state without starting transactions [ghidra_headless_mcp/backend.py:650-660]().
*   **Modification**: Operations like `patch_set_bytes` use `_with_write` to safely alter the program's memory [ghidra_headless_mcp/backend.py:1118-1129]().

### Scripting Escape Hatch
The `ghidra_script_run` method allows execution of arbitrary Python scripts within the Ghidra interpreter context. It redirects `stdout` and `stderr` to capture script output and provides the script with access to `currentProgram`, `monitor`, and the `flat_api` [ghidra_headless_mcp/backend.py:421-461]().

Sources: [ghidra_headless_mcp/backend.py:421-485](), [ghidra_headless_mcp/backend.py:1118-1129](), [ghidra_headless_mcp/backend.py:1236-1254]()

---

# Page: FakeGhidraBackend: Simulation Layer

# FakeGhidraBackend: Simulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_headless_mcp/fake_ghidra.py](ghidra_headless_mcp/fake_ghidra.py)

</details>



The `FakeGhidraBackend` provides a lightweight, deterministic simulation of a Ghidra instance. It is designed for unit testing, CI/CD pipelines, and local development where a full Ghidra installation or a running JVM is unavailable or unnecessary. It mimics the interface of the live `GhidraBackend` but maintains all state in-memory using Python data structures.

## Overview of Simulation Logic

The simulation layer consists of two primary classes in `ghidra_headless_mcp/fake_ghidra.py`:
1.  **`_FakeSession`**: A dataclass that holds the simulated state of an open program, including memory, symbols, functions, and transaction status [[ghidra_headless_mcp/fake_ghidra.py:17-101]]().
2.  **`FakeGhidraBackend`**: The main coordinator that manages multiple sessions and dispatches tool calls to specific simulation handlers [[ghidra_headless_mcp/fake_ghidra.py:114-121]]().

### Dynamic Dispatch and Aliasing
To avoid duplicating the hundreds of tool definitions found in the MCP layer, `FakeGhidraBackend` uses a dynamic dispatch mechanism via `__getattr__`.

| Component | Description |
| :--- | :--- |
| **Canonical Alias Mapping** | Maps tool names (e.g., `program.get_info`) to internal simulation methods [[ghidra_headless_mcp/fake_ghidra.py:126-129]](). |
| **Dynamic Handler** | Methods matching the `_dispatch_{category}` pattern are automatically routed [[ghidra_headless_mcp/fake_ghidra.py:130-131]](). |
| **Fallback Mechanism** | Any tool not explicitly simulated returns a successful "ok" status with the provided arguments, allowing for broad compatibility during smoke tests [[ghidra_headless_mcp/fake_ghidra.py:133-141]](). |

## System Entity Mapping

The following diagram bridges the Natural Language concepts used in MCP tools to the specific Python entities within the simulation layer.

### Tool-to-Entity Mapping
"This diagram maps MCP tool categories to the internal dispatchers and state containers in the fake backend."

```mermaid
graph TD
    subgraph "Natural Language / MCP Space"
        A["'program.get_info'"]
        B["'memory.read'"]
        C["'function.list'"]
        D["'patch.set_bytes'"]
    end

    subgraph "Code Entity Space (fake_ghidra.py)"
        E["FakeGhidraBackend.__getattr__"]
        F["_FakeSession.memory"]
        G["_FakeSession.symbols"]
        H["_dispatch_program"]
        I["_dispatch_memory"]
        J["_dispatch_function"]
    end

    A --> E
    B --> E
    C --> E
    D --> E

    E --> H
    E --> I
    E --> J

    H --> G
    I --> F
    J --> G
```
Sources: [[ghidra_headless_mcp/fake_ghidra.py:122-141]](), [[ghidra_headless_mcp/fake_ghidra.py:17-101]]()

## Session State and Memory Simulation

When a session is opened via `session_open` [[ghidra_headless_mcp/fake_ghidra.py:156-194]](), the backend initializes a `_FakeSession`. 

### State Initialization
The `_ensure_extended_state` method (called during session creation) populates the session with a default set of symbols and functions to ensure that tools like `function.list` or `symbol.get_at` return predictable data [[ghidra_headless_mcp/fake_ghidra.py:190]]().

### Memory Simulation
Memory is simulated using a `bytearray`.
*   **Initialization**: Defaults to a repeating pattern of 0-255 bytes [[ghidra_headless_mcp/fake_ghidra.py:76]]().
*   **Reading**: Handled by `_dispatch_memory` which slices the `bytearray` based on the provided address and length [[ghidra_headless_mcp/fake_ghidra.py:14]]().
*   **Writing**: Requires an active transaction. Writes directly modify the underlying `bytearray` in the `_FakeSession` [[ghidra_headless_mcp/fake_ghidra.py:76]]().

## Transaction Tracking

The simulation layer mimics Ghidra's undo/redo and transaction requirements.

| State Attribute | Role in Simulation |
| :--- | :--- |
| `active_transaction` | A dictionary containing `id` and `description`. If `None`, write operations fail [[ghidra_headless_mcp/fake_ghidra.py:77]](). |
| `can_undo` / `can_redo` | Boolean flags updated when transactions are committed or reverted [[ghidra_headless_mcp/fake_ghidra.py:78-79]](). |
| `read_only` | Prevents transaction creation if set to `True` during `session_open` [[ghidra_headless_mcp/fake_ghidra.py:24]](). |

## Data Flow: Tool Execution

The following diagram illustrates the flow of a tool call through the simulation layer, from the initial dynamic attribute access to the final state modification.

### Simulation Dispatch Flow
"Flow of a tool execution (e.g., 'symbol.set_name') through the FakeGhidraBackend."

```mermaid
sequenceDiagram
    participant MCP as MCP Server
    participant FGB as FakeGhidraBackend
    participant FS as _FakeSession

    MCP->>FGB: __getattr__("symbol.set_name")
    FGB->>FGB: _is_canonical_method("symbol.set_name")
    FGB-->>MCP: Returns lambda _dispatch_canonical

    MCP->>FGB: _dispatch_canonical("symbol.set_name", session_id, ...)
    FGB->>FGB: _dispatch_symbol(session_id, "set_name", ...)
    
    FGB->>FS: Check active_transaction
    alt No Transaction
        FGB-->>MCP: Error: Transaction Required
    else Transaction Active
        FGB->>FS: Update symbols dict
        FGB-->>MCP: Status: "ok"
    end
```
Sources: [[ghidra_headless_mcp/fake_ghidra.py:122-141]](), [[ghidra_headless_mcp/fake_ghidra.py:17-101]]()

## Dispatch Category Handlers

The backend organizes simulation logic into category-specific dispatchers.

### Supported Categories
*   **`_dispatch_program`**: Manages program metadata, analysis status, and binary summaries [[ghidra_headless_mcp/fake_ghidra.py:193]]().
*   **`_dispatch_listing`**: Simulates code unit inspection and comment management [[ghidra_headless_mcp/fake_ghidra.py:32]]().
*   **`_dispatch_symbol`**: Manages the `symbols` dictionary, allowing for creation, deletion, and renaming of labels [[ghidra_headless_mcp/fake_ghidra.py:33-75]]().
*   **`_dispatch_function`**: Handles function creation and signature modification by updating the `function_names` mapping [[ghidra_headless_mcp/fake_ghidra.py:25-31]]().
*   **`_dispatch_type`**: Simulates the Data Type Manager using the `types` dictionary [[ghidra_headless_mcp/fake_ghidra.py:88-100]]().
*   **`_dispatch_decomp`**: Returns a static, "fake" decompilation string for any given address.
*   **`_dispatch_graph`**: Generates mock AST or Control Flow Graph data structures.

Sources: [[ghidra_headless_mcp/fake_ghidra.py:1-213]]()

---

# Page: Program Sessions and Transaction Management

# Program Sessions and Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FEATURE_SUPPORT.md](FEATURE_SUPPORT.md)
- [ghidra_headless_mcp/backend.py](ghidra_headless_mcp/backend.py)
- [ghidra_headless_mcp/fake_ghidra.py](ghidra_headless_mcp/fake_ghidra.py)

</details>



This page describes the lifecycle of program sessions and the underlying transaction subsystem in `ghidra-headless-mcp`. It covers how sessions are initiated, the distinction between read-only and read-write modes, and the mechanics of Ghidra transactions for ensuring data integrity during mutations.

## 1. Program Session Lifecycle

A session in the backend represents an active connection to a Ghidra program within a project context. The lifecycle is managed through `SessionRecord` (Live) or `_FakeSession` (Fake) objects.

### 1.1 Session Initialization
Sessions are created via `program.open` or `program.open_bytes`. The backend performs the following steps:
1.  **Project Allocation**: A temporary or persistent project is allocated using `_allocate_project` [ghidra_headless_mcp/backend.py:136-140]().
2.  **Program Import/Open**: The binary is imported into the project or opened if it already exists [ghidra_headless_mcp/backend.py:143-150]().
3.  **Registration**: The session is assigned a UUID and stored in the `_sessions` map [ghidra_headless_mcp/backend.py:153-164]().

### 1.2 Read-Only vs. Read-Write Modes
The `read_only` flag is a critical security and integrity control:
*   **Read-Only (Default)**: Prevents any modifications to the underlying database. Attempting a write operation in this mode will raise a `GhidraBackendError` [ghidra_headless_mcp/backend.py:121]().
*   **Read-Write**: Required for tools in the `patch.*`, `symbol.create`, `type.define_c`, etc., families. Users must explicitly set `read_only=False` during `program.open` or via `program.mode.set`.

### 1.3 Termination
Sessions are closed via `program.close`. This triggers:
1.  Disposal of the decompiler interface [ghidra_headless_mcp/backend.py:344-345]().
2.  Release of the program consumer [ghidra_headless_mcp/backend.py:347-348]().
3.  Cleanup of temporary project files if the project was "managed" (temporary) [ghidra_headless_mcp/backend.py:351-353]().

### Session Lifecycle State Machine
This diagram shows the transition between session states and the associated code entities.

```mermaid
graph TD
    "START" --> "session_open()"["GhidraBackend.session_open()"]
    "session_open()" --> "allocate_project"["_allocate_project()"]
    "allocate_project" --> "import_program"["_import_or_open_program()"]
    "import_program" --> "REGISTERED"["SessionRecord (read_only=True/False)"]
    
    "REGISTERED" --> "mode_set"["program.mode.set"]
    "mode_set" --> "REGISTERED"
    
    "REGISTERED" --> "WRITE_OP"["_with_write() decorator"]
    "WRITE_OP" --> "TRANS_BEGIN"["transaction.begin"]
    "TRANS_BEGIN" --> "TRANS_COMMIT"["transaction.commit"]
    "TRANS_COMMIT" --> "REGISTERED"
    
    "REGISTERED" --> "session_close"["GhidraBackend.session_close()"]
    "session_close" --> "END"
```
**Sources:** [ghidra_headless_mcp/backend.py:116-170](), [ghidra_headless_mcp/backend.py:330-355](), [ghidra_headless_mcp/backend.py:34-60]()

---

## 2. Transaction Management

Ghidra requires an active transaction for any operation that modifies the program database. The MCP server exposes these via the `transaction.*` tool family.

### 2.1 The Transaction Subsystem
In the live backend, transactions wrap Ghidra's `startTransaction` and `endTransaction` APIs.

| Tool | Backend Function | Description |
| :--- | :--- | :--- |
| `transaction.begin` | `transaction_begin` | Starts a new transaction and returns a `transaction_id` [ghidra_headless_mcp/backend.py:433-448](). |
| `transaction.commit` | `transaction_commit` | Finalizes changes to the database [ghidra_headless_mcp/backend.py:450-461](). |
| `transaction.revert` | `transaction_revert` | Aborts the current transaction, discarding changes [ghidra_headless_mcp/backend.py:463-474](). |
| `transaction.undo` | `transaction_undo` | Reverts the last committed transaction [ghidra_headless_mcp/backend.py:476-484](). |
| `transaction.redo` | `transaction_redo` | Re-applies the last undone transaction [ghidra_headless_mcp/backend.py:486-494](). |

### 2.2 Automatic Transaction Handling (`_with_write`)
For convenience and safety, many tools use the `_with_write` decorator. This helper:
1.  Checks if the session is in `read_only` mode [ghidra_headless_mcp/backend.py:284-285]().
2.  Automatically starts a transaction if one is not already active [ghidra_headless_mcp/backend.py:290-294]().
3.  Commits the transaction upon successful completion or reverts on error [ghidra_headless_mcp/backend.py:296-302]().

### Transaction Data Flow (Natural Language to Code)
Mapping the user intent of "Modifying a Function Name" to the underlying transactional logic.

```mermaid
sequenceDiagram
    participant User as "MCP Client"
    participant Tool as "symbol.rename"
    participant Backend as "GhidraBackend"
    participant Session as "SessionRecord"
    participant Ghidra as "Ghidra JVM (pyghidra)"

    User->>Tool: Call symbol.rename(session_id, address, new_name)
    Tool->>Backend: _with_write(session_id)
    Backend->>Session: Check read_only == False
    Backend->>Ghidra: program.startTransaction("symbol.rename")
    Ghidra-->>Backend: transaction_id
    Backend->>Session: update active_transaction_id
    Backend->>Ghidra: symbol.setName(new_name)
    Backend->>Ghidra: program.endTransaction(transaction_id, True)
    Backend->>Session: clear active_transaction_id
    Backend-->>User: {"status": "ok"}
```
**Sources:** [ghidra_headless_mcp/backend.py:281-306](), [ghidra_headless_mcp/backend.py:433-461](), [FEATURE_SUPPORT.md:34-34]()

---

## 3. Fake Backend Simulation

The `FakeGhidraBackend` simulates transaction state to support unit testing and "dry run" scenarios without requiring a full Ghidra installation.

### 3.1 Simulation Logic
In `fake_ghidra.py`, the `_FakeSession` object tracks transaction state using the `active_transaction` dictionary [ghidra_headless_mcp/fake_ghidra.py:77]().

*   **`transaction_begin`**: Populates `active_transaction` with a dummy ID and description [ghidra_headless_mcp/fake_ghidra.py:418-423]().
*   **`transaction_commit`**: Sets `can_undo = True` and clears the active transaction [ghidra_headless_mcp/fake_ghidra.py:428-434]().
*   **`transaction_undo/redo`**: Toggles boolean flags (`can_undo`, `can_redo`) to simulate the availability of history [ghidra_headless_mcp/fake_ghidra.py:448-461]().

### 3.2 State Initialization
The fake backend ensures a consistent starting state for every session via `_ensure_extended_state`, which populates default memory blocks and symbol tables [ghidra_headless_mcp/fake_ghidra.py:190]().

**Sources:** [ghidra_headless_mcp/fake_ghidra.py:18-101](), [ghidra_headless_mcp/fake_ghidra.py:413-470]()

---

## 4. Error Handling and Safety

The transaction system includes several safeguards:

1.  **Session Locking**: The `GhidraBackend` uses a `threading.Lock` to prevent concurrent modifications to the session registry [ghidra_headless_mcp/backend.py:90]().
2.  **Timeout Management**: Analysis tasks triggered during session open have a default timeout of 1 hour [ghidra_headless_mcp/backend.py:26]().
3.  **Dangling Transactions**: The `session_close` method ensures that if a session is closed while a transaction is active, the transaction is implicitly reverted by the JVM as the program object is disposed [ghidra_headless_mcp/backend.py:343-350]().

**Sources:** [ghidra_headless_mcp/backend.py:25-26](), [ghidra_headless_mcp/backend.py:88-92](), [ghidra_headless_mcp/backend.py:343-355]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



The `ghidra-headless-mcp` project employs a multi-tier testing strategy designed to balance developer velocity with rigorous integration validation. Because Ghidra requires a Java Virtual Machine (JVM) and significant initialization time, the infrastructure allows for testing the MCP protocol and tool logic using a simulated environment before promoting tests to a live Ghidra instance.

### Multi-Tier Strategy

The testing strategy is divided into three primary tiers, managed via `pytest` markers defined in [pyproject.toml:46-50]():

1.  **Fake Backend (Unit/Functional):** Uses `FakeGhidraBackend` [ghidra_headless_mcp/fake_ghidra.py:12-13]() to test tool registration, argument parsing, and state transitions without a JVM.
2.  **Socket/Protocol:** Validates the JSON-RPC framing and server lifecycle over TCP localhost connections.
3.  **Live Ghidra (Integration):** Uses `GhidraBackend` [ghidra_headless_mcp/backend.py:53-54]() and `pyghidra` to execute tools against real binaries, ensuring semantic correctness.

### Testing Architecture Overview

The following diagram illustrates how the testing entities interact with the system under test (SUT).

**Test Environment and Component Mapping**

```mermaid
graph TD
    subgraph "Test Space"
        A["pytest"] --> B["conftest.py"]
        B --> C["tool_harness.py"]
        D["fuzzer.py"] --> C
    end

    subgraph "Code Entity Space (SUT)"
        C --> E["SimpleMcpServer"]
        E --> F["GhidraBackend (Live)"]
        E --> G["FakeGhidraBackend (Sim)"]
        F --> H["pyghidra / JVM"]
        G --> I["_FakeSession (State)"]
    end

    subgraph "Data Space"
        J["hello.c / hello (Fixture)"]
        K["Seed State / Context"]
    end

    B -.-> J
    D -.-> K
```

Sources: [tests/conftest.py:14-71](), [ghidra_headless_mcp/server.py:19-21](), [ghidra_headless_mcp/fake_ghidra.py:12-30]()

### Test Fixtures and Harness

The testing infrastructure relies on a centralized set of fixtures in `conftest.py` to manage backend lifecycles. 

*   **`fake_server`**: Provides a `SimpleMcpServer` backed by `FakeGhidraBackend` [tests/conftest.py:39-40]().
*   **`real_server`**: Provides a server backed by a live `GhidraBackend`, requiring `GHIDRA_INSTALL_DIR` [tests/conftest.py:69-70]().
*   **`sample_binary_path`**: Automatically compiles `tests/fixtures/hello.c` into a target binary for integration tests [tests/conftest.py:15-30]().

A specialized `tool_harness.py` provides helpers like `call_tool` and `call_tool_content` to abstract the JSON-RPC request/response cycle, allowing tests to focus on tool logic rather than protocol framing.

For details, see [Test Fixtures and Harness](#3.1).

Sources: [tests/conftest.py:14-71]()

### Test Suites

The codebase includes several specialized test modules to ensure comprehensive coverage:

| Test Module | Purpose | Target |
| :--- | :--- | :--- |
| `test_server.py` | Protocol and JSON-RPC compliance | `SimpleMcpServer` |
| `test_all_tools_smoke.py` | Parametrized check that all 212 tools can be invoked | Both Backends |
| `test_fake_backend_categories.py` | Validates simulated logic for listing, memory, etc. | `FakeGhidraBackend` |
| `test_backend_integration.py` | Real-world binary analysis and modification | `GhidraBackend` |
| `test_registry_consistency.py` | Ensures tool metadata and categories are synced | `ToolRegistry` |

For details, see [Test Suites](#3.2).

Sources: [pyproject.toml:71-75](), [CHANGELOG.md:15-16]()

### Fuzzer and Fuzz Support

To handle the complexity of 212 tools, the project includes a `fuzzer.py` and `fuzz_support.py`. This tier performs automated exploration of the tool space by generating valid and semi-valid arguments based on `ToolContext` and `LiveSeedState` [ghidra_headless_mcp/fuzzer.py]().

**Fuzzing Data Flow**

```mermaid
graph LR
    subgraph "Fuzz Engine"
        A["fuzzer.py"] --> B["Mutation Engine"]
        B --> C["tool_arguments()"]
    end

    subgraph "State Management"
        D["LiveSeedState"] --> E["seed_live_state()"]
        E --> F["Template Project"]
        F --> G["Cloned Session"]
    end

    C --> H["SimpleMcpServer.call_tool()"]
    G --> H
```

The fuzzer uses a "template-and-clone" pattern for live tests, ensuring that each fuzzing round starts from a clean, known state of the Ghidra database without re-analyzing the binary.

For details, see [Fuzzer and Fuzz Support](#3.3).

Sources: [ghidra_headless_mcp/fuzzer.py:73-75]()

---

# Page: Test Fixtures and Harness

# Test Fixtures and Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/hello](tests/fixtures/hello)
- [tests/fixtures/hello.c](tests/fixtures/hello.c)
- [tests/tool_harness.py](tests/tool_harness.py)

</details>



The testing infrastructure for `ghidra-headless-mcp` is designed to support both high-speed unit testing via a simulated backend and high-fidelity integration testing using live Ghidra instances. This is achieved through a robust set of `pytest` fixtures and a specialized tool harness that abstracts JSON-RPC communication.

## Test Fixtures

The `conftest.py` file defines the core fixtures used to inject backends, servers, and binary targets into test cases. It manages the lifecycle of the Ghidra JVM and ensures that environment variables are correctly configured for local or CI environments.

### Backend and Server Fixtures
The system provides two parallel stacks: a "fake" stack for rapid logic verification and a "real" stack for actual Ghidra integration.

| Fixture | Type | Description |
| :--- | :--- | :--- |
| `fake_backend` | `FakeGhidraBackend` | A simulated backend that does not require Ghidra or a JVM. [tests/conftest.py:33-35]() |
| `fake_server` | `SimpleMcpServer` | An MCP server initialized with the fake backend. [tests/conftest.py:38-40]() |
| `real_backend` | `GhidraBackend` | A live backend that initializes the JVM via `pyghidra`. Includes a `shutdown()` hook. [tests/conftest.py:58-65]() |
| `real_server` | `SimpleMcpServer` | An MCP server initialized with a live Ghidra backend. [tests/conftest.py:68-70]() |

### Environment and Binary Management
Integration tests require a valid Ghidra installation and a target binary. 
- **`ghidra_install_dir`**: Locates Ghidra via the `GHIDRA_INSTALL_DIR` environment variable or falls back to `/usr/share/ghidra`. If neither is found, tests requiring a real backend are skipped. [tests/conftest.py:43-55]()
- **`sample_binary_path`**: Locates `tests/fixtures/hello.c`, compiles it into an ELF binary using available system compilers (`cc`, `gcc`, or `clang`), and returns the path. [tests/conftest.py:14-30]()

### Test Infrastructure Entity Mapping
The following diagram illustrates how the test fixtures bridge the gap between the Python test environment and the MCP server components.

**Test Entity Relationship**
```mermaid
graph TD
    subgraph "Test Space"
        A["pytest Session"]
        B["conftest.py"]
    end

    subgraph "Code Entity Space"
        C["SimpleMcpServer"]
        D["GhidraBackend (Live)"]
        E["FakeGhidraBackend (Sim)"]
        F["pyghidra (JVM)"]
    end

    A --> B
    B -- "real_server" --> C
    B -- "real_backend" --> D
    B -- "fake_backend" --> E
    D -- "initializes" --> F
    C -- "wraps" --> D
    C -- "wraps" --> E
```
Sources: [tests/conftest.py:8-11](), [tests/conftest.py:33-71]()

## Tool Harness

The `tool_harness.py` module provides helper functions that simplify the process of calling MCP tools within tests. Instead of manually constructing JSON-RPC dictionaries, developers use these helpers to interact with the `SimpleMcpServer`.

### Key Helpers
- **`call_tool`**: Sends a `tools/call` request to the server and asserts that no error is returned. It returns the full `result` object. [tests/tool_harness.py:28-44]()
- **`call_tool_content`**: A wrapper around `call_tool` that specifically extracts the `structuredContent` field from the response, allowing for direct assertion on the data returned by the Ghidra backend. [tests/tool_harness.py:47-53]()

### Tool Call Data Flow
The following diagram shows the data flow when a test uses the harness to execute a tool.

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant T as Test Case
    participant H as tool_harness.py
    participant S as SimpleMcpServer
    participant B as Backend (Real/Fake)

    T->>H: call_tool_content(server, "program.open", args)
    H->>S: handle_request({"method": "tools/call", ...})
    S->>B: Dispatch to specific tool method
    B-->>S: Return structured data
    S-->>H: JSON-RPC Response (result)
    H-->>T: result["structuredContent"]
```
Sources: [tests/tool_harness.py:28-53]()

## Integration Fixtures

### The "Hello" Binary
The primary target for integration tests is a simple C program located at `tests/fixtures/hello.c`. This program is designed to provide predictable targets for analysis:
- A `main` function calling `puts`. [tests/fixtures/hello.c:7-10]()
- A static `helper` function performing simple arithmetic. [tests/fixtures/hello.c:3-5]()
- Debug symbols (via `-g`) and no inlining (via `-fno-inline`) to ensure clear function boundaries during decompilation and symbol lookups. [tests/conftest.py:25-28]()

### Pytest Markers
The codebase utilizes specific markers to categorize tests, often defined in `pyproject.toml` or used dynamically:
- `live`: Tests that require a real Ghidra installation and JVM.
- `slow`: Tests that perform intensive analysis or fuzzing.
- `socket`: Tests specifically exercising the TCP/IP transport mode of the server.

Sources: [tests/conftest.py:14-30](), [tests/fixtures/hello.c:1-11]()

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_all_tools_semantics.py](tests/test_all_tools_semantics.py)
- [tests/test_all_tools_smoke.py](tests/test_all_tools_smoke.py)
- [tests/test_backend_integration.py](tests/test_backend_integration.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)
- [tests/test_fake_backend_categories.py](tests/test_fake_backend_categories.py)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)
- [tests/test_registry_consistency.py](tests/test_registry_consistency.py)
- [tests/test_server.py](tests/test_server.py)

</details>



The testing infrastructure of `ghidra-headless-mcp` is organized into several specialized suites that validate the system across multiple dimensions: protocol compliance, tool availability, semantic correctness, and integration with live Ghidra environments. These suites leverage a shared harness to ensure consistency between the `FakeGhidraBackend` and the live `GhidraBackend`.

## Protocol and Server Unit Tests (`test_server.py`)

This suite focuses on the `SimpleMcpServer` implementation and its adherence to the Model Context Protocol (MCP) and JSON-RPC 2.0 specifications. It validates the request lifecycle, session management, and error handling without requiring a live Ghidra instance.

### Key Validations
*   **Protocol Negotiation**: Verifies that the server correctly negotiates protocol versions during the `initialize` method, including fallback logic for unsupported versions [tests/test_server.py:74-98]().
*   **Discovery and Pagination**: Ensures the `tools/list` method supports `offset`, `limit`, and `prefix` filtering for the tool registry [tests/test_server.py:114-141]().
*   **Error Wrapping**: Confirms that internal tool failures (e.g., `RuntimeError`) or non-JSON-serializable returns are gracefully caught and returned as MCP error results rather than crashing the server [tests/test_server.py:179-218]().
*   **State Transitions**: Validates that tools like `ghidra.eval` correctly report `mode_transitioned` when a session moves from read-only to read-write [tests/test_server.py:143-177]().

**Sources:** [tests/test_server.py:1-221]()

## Smoke and Semantic Tests

These suites ensure that all 212 tools are both reachable and behave correctly under standard conditions.

### Tool Invocability (`test_all_tools_smoke.py`)
This suite uses `pytest.mark.parametrize` to iterate over `ALL_TOOL_SPECS` [tests/test_all_tools_smoke.py:8-9](). For every tool, it:
1.  Creates a tool context using `create_tool_context` [tests/test_all_tools_smoke.py:10]().
2.  Generates valid synthetic arguments using `tool_arguments` [tests/test_all_tools_smoke.py:12]().
3.  Invokes the tool via the server and asserts that `isError` is `False` [tests/test_all_tools_smoke.py:13-14]().

### Semantic Correctness (`test_all_tools_semantics.py`)
This suite goes beyond reachability to verify the logic of tool groups. It categorizes tools into functional sets such as `ANALYSIS_TASK_TOOLS`, `PROGRAM_PROJECT_TOOLS`, and `LISTING_TOOLS` [tests/test_all_tools_semantics.py:36-90](). It asserts specific output structures, such as item counts matching list lengths [tests/test_all_tools_semantics.py:263-267]().

**Sources:** [tests/test_all_tools_smoke.py:1-18](), [tests/test_all_tools_semantics.py:1-267]()

## Backend Implementation Coverage

### Fake Backend Categories (`test_fake_backend_categories.py`)
This module provides granular testing for the `FakeGhidraBackend`. It simulates complex workflows to ensure the simulation layer maintains internal consistency across different tool categories:
*   **Transactions**: Tests `transaction_begin`, `transaction_commit`, and the ability to track undo/redo states [tests/test_fake_backend_categories.py:28-54]().
*   **Symbols & Annotations**: Validates the creation and movement of symbols within namespaces, as well as the storage of metadata and bookmarks [tests/test_fake_backend_categories.py:56-156]().
*   **Function & Type Management**: Exercises the creation of functions, setting calling conventions, and manipulating data types/layouts [tests/test_fake_backend_categories.py:158-206]().

### Live Integration (`test_backend_integration.py`)
Marked with `pytest.mark.live`, this suite requires a valid Ghidra installation. It performs "end-to-end" operations on a real binary (`hello.c` compiled to `hello`).
*   **Session Lifecycle**: Tests opening programs in read-only vs. read-write modes, and opening programs from bytes or existing projects [tests/test_backend_integration.py:49-116]().
*   **Analysis & Decompilation**: Triggers real Ghidra analysis via `analysis_update_and_wait` and verifies decompiler output via `decomp_function` [tests/test_backend_integration.py:124-168]().
*   **Cross-References**: Validates that `reference_to` and `reference_from` return actual relationships found by the Ghidra engine [tests/test_backend_integration.py:176-185]().

**Sources:** [tests/test_fake_backend_categories.py:1-206](), [tests/test_backend_integration.py:1-195]()

## CLI and Registry Validation

### CLI Subprocess Tests (`test_cli_subprocess.py`)
These tests execute the MCP server as a separate process to verify the command-line interface and transport layers.
*   **Stdio Transport**: Tests the default MCP framing (Header + JSON body) over standard input/output [tests/test_cli_subprocess.py:84-115]().
*   **JSON-Lines**: Validates the fallback newline-delimited JSON format [tests/test_cli_subprocess.py:118-149]().
*   **TCP Transport**: Spawns the server with `--transport tcp` and connects via a socket to perform a round-trip ping [tests/test_cli_subprocess.py:153-209]().

### Registry Consistency (`test_registry_consistency.py`)
This utility suite ensures the codebase does not diverge internally.
*   **Handler Sync**: Asserts that every tool defined in `ALL_TOOL_SPECS` has a corresponding handler registered in the server [tests/test_registry_consistency.py:10-14]().
*   **Dead Code Detection**: Inspects `GhidraBackend` to ensure all public methods are actually exposed as tools, preventing "dead" backend features [tests/test_registry_consistency.py:17-75]().
*   **Naming Conventions**: Verifies that tool names follow the canonical `category.action` hierarchy and that legacy prefixes (like `binary.`) have been removed [tests/test_registry_consistency.py:83-119]().

**Sources:** [tests/test_cli_subprocess.py:1-209](), [tests/test_registry_consistency.py:1-119]()

## Fuzz Testing (`test_fuzzer.py`)

The fuzzer provides automated exploration of the tool space using both the fake and live backends.

*   **Coverage**: Ensures that the mutation engine can generate valid (and invalid) cases for all 212 tools [tests/test_fuzzer.py:9-17]().
*   **Prefix Fuzzing**: Allows targeting specific subsystems (e.g., `function.`) with higher iteration counts to find edge cases in complex state transitions [tests/test_fuzzer.py:19-34]().
*   **Live Regression**: Periodically runs against a live Ghidra instance to ensure that mutations don't trigger unexpected JVM crashes or deadlocks [tests/test_fuzzer.py:72-81]().

**Sources:** [tests/test_fuzzer.py:1-81]()

## Data Flow: Test Execution

The following diagram illustrates how the test harness bridges the gap between natural language tool requirements and the underlying code entities.

### Test Invocation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'I want to test if 'function.rename' works'"]
    end

    subgraph "Code Entity Space: Harness"
        TS["ALL_TOOL_SPECS (server.py)"]
        TCX["create_tool_context (tool_harness.py)"]
        TARG["tool_arguments (tool_harness.py)"]
    end

    subgraph "Code Entity Space: Execution"
        SMS["SimpleMcpServer.handle_request (server.py)"]
        GB["GhidraBackend.function_rename (backend.py)"]
        FGB["FakeGhidraBackend.function_rename (fake_ghidra.py)"]
    end

    REQ --> TS
    TS --> TCX
    TCX --> TARG
    TARG --> SMS
    SMS -- "backend_mode='live'" --> GB
    SMS -- "backend_mode='fake'" --> FGB
```
**Sources:** [tests/test_all_tools_smoke.py:8-13](), [ghidra_headless_mcp/server.py:7](), [tests/tool_harness.py:5-6]()

### Tool Registry Consistency Check
```mermaid
graph LR
    subgraph "Tool Definition"
        BTS["BACKEND_TOOL_SPECS (server.py)"]
    end

    subgraph "Implementation Check"
        INSP["inspect.getmembers (test_registry_consistency.py)"]
        GB_CLASS["GhidraBackend (backend.py)"]
    end

    subgraph "Validation Logic"
        CONS["test_tool_registry_and_definitions_match"]
        DEAD["test_backend_methods_exposed_by_tools"]
    end

    BTS --> CONS
    BTS --> DEAD
    GB_CLASS --> INSP
    INSP --> DEAD
```
**Sources:** [tests/test_registry_consistency.py:10-30](), [ghidra_headless_mcp/server.py:7]()

---

# Page: Fuzzer and Fuzz Support

# Fuzzer and Fuzz Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_headless_mcp/fuzz_support.py](ghidra_headless_mcp/fuzz_support.py)
- [ghidra_headless_mcp/fuzzer.py](ghidra_headless_mcp/fuzzer.py)
- [samples/ls](samples/ls)

</details>



The `ghidra-headless-mcp` project includes a robust stateful fuzzer designed to verify the stability and correctness of both the simulated and live Ghidra backends. This infrastructure consists of a core mutation engine (`fuzzer.py`) and a comprehensive support library (`fuzz_support.py`) that manages complex state seeding, environment isolation, and argument generation.

## System Overview

The fuzzing infrastructure bridges the gap between static tool definitions and dynamic execution. It ensures that the 212+ tools exposed via MCP can handle varied inputs and state transitions without crashing or violating protocol constraints.

### Natural Language to Code Entity Mapping

The following diagram maps high-level fuzzing concepts to their specific implementations in the codebase.

**Fuzzing Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fuzzing Strategy"]
        B["Test Environment"]
        C["Initial State"]
        D["Input Mutation"]
    end

    subgraph "Code Entity Space"
        A1["round-based fuzzing"]
        A2["fuzzer.py: main()"]
        
        B1["Template-and-Clone"]
        B2["fuzz_support.py: create_live_fuzz_environment"]
        
        C1["State Seeding"]
        C2["fuzz_support.py: seed_common_state"]
        C3["fuzz_support.py: LiveSeedState"]
        
        D1["Type-safe Mutation"]
        D2["fuzzer.py: _mutate_arguments"]
        D3["fuzzer.py: SAFE_INT_MUTATIONS"]
    end

    A --- A2
    B --- B2
    C --- C2
    C --- C3
    D --- D2
```
**Sources:** [ghidra_headless_mcp/fuzzer.py:1-20](), [ghidra_headless_mcp/fuzz_support.py:1-90]()

---

## Core Data Structures

The fuzzer relies on several dataclasses to track the state of the Ghidra backend and the specific parameters required for tool invocation.

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `ToolContext` | Holds the active `backend`, `server`, and session identifiers. | [ghidra_headless_mcp/fuzz_support.py:24-32]() |
| `LiveSeedState` | A frozen dataclass containing specific addresses, names, and offsets harvested from a real binary (e.g., `ls`). | [ghidra_headless_mcp/fuzz_support.py:35-79]() |
| `LiveCaseState` | Tracks the results of mutations and creations (e.g., `created_struct_name`) during a live fuzzing session. | [ghidra_headless_mcp/fuzz_support.py:91-124]() |
| `LiveFuzzEnvironment` | Manages the root directory and Ghidra installation for live tests. | [ghidra_headless_mcp/fuzz_support.py:82-88]() |

**Sources:** [ghidra_headless_mcp/fuzz_support.py:23-124]()

---

## Fuzzing Lifecycle and Data Flow

The fuzzer operates in rounds. For each tool, it generates valid base arguments and then applies mutations based on the current round index.

### Execution Flow
```mermaid
sequenceDiagram
    participant F as fuzzer.py
    participant S as fuzz_support.py
    participant B as Backend (Fake/Live)
    participant MCP as SimpleMcpServer

    F->>S: create_tool_context()
    S->>B: program_open()
    S->>S: seed_common_state()
    S-->>F: ToolContext
    
    Loop for each Tool Spec
        F->>S: tool_arguments(spec, context)
        S-->>F: Base Arguments
        
        Loop for Round 0 to N
            F->>F: _mutate_arguments(args, round_index)
            F->>MCP: handle_request("tools/call", mutated_args)
            MCP->>B: execute tool
            B-->>F: Response
            F->>F: Validate Response (isError, content)
        end
    end
```
**Sources:** [ghidra_headless_mcp/fuzzer.py:95-114](), [ghidra_headless_mcp/fuzzer.py:135-240](), [ghidra_headless_mcp/fuzz_support.py:217-230]()

---

## State Management and Seeding

### Seeding Procedures
To ensure tools have data to operate on, `seed_common_state` populates the backend with:
* **Namespaces and Symbols:** Creates `MovedNs` and `main_label` [ghidra_headless_mcp/fuzz_support.py:140-141]().
* **Comments and Bookmarks:** Adds EOL and plate comments [ghidra_headless_mcp/fuzz_support.py:142-155]().
* **Data Types:** Creates a structure (`demo_struct`), union (`demo_union`), and enum (`demo_enum`) in the `/mcp` category [ghidra_headless_mcp/fuzz_support.py:183-204]().
* **Functions:** Defines a `helper_stub` with local variables and stack frames [ghidra_headless_mcp/fuzz_support.py:205-215]().

### Live Test Isolation (Template-and-Clone)
For live Ghidra testing, the fuzzer uses a template-and-clone pattern to prevent state pollution:
1. **Template:** A master Ghidra project is created and analyzed once.
2. **Clone:** For every fuzzing context, the template directory is recursively copied to a temporary location [ghidra_headless_mcp/fuzz_support.py:7-8]().
3. **Cleanup:** The temporary project is deleted after the context is closed.

**Sources:** [ghidra_headless_mcp/fuzz_support.py:138-215]()

---

## Mutation Engine

The mutation engine in `_mutate_arguments` uses the `round_index` to determine the severity and type of mutation.

### Safe Mutation Sets
The fuzzer defines "safe" fields that can be mutated without causing immediate unrecoverable state corruption:
* **`SAFE_BOOL_MUTATIONS`**: Includes flags like `case_sensitive`, `clear_analysis_references`, and `overwrite` [ghidra_headless_mcp/fuzzer.py:23-66]().
* **`SAFE_INT_MUTATIONS`**: Includes numeric fields like `offset`, `byte_length`, `stack_offset`, and `timeout_secs` [ghidra_headless_mcp/fuzzer.py:68-92]().

### Logic-Based Mutations
Beyond simple type mutations, the engine performs context-aware changes:
* **Memory/Search:** Switches between `data_hex` and `data_base64` [ghidra_headless_mcp/fuzzer.py:174-179]().
* **Function Scoping:** Switches `comment.get` from address-based to function-start-based scoping [ghidra_headless_mcp/fuzzer.py:180-183]().
* **Data Types:** Alternates between looking up types by `name`, `path`, or `data_type_id` [ghidra_headless_mcp/fuzzer.py:216-230]().

**Sources:** [ghidra_headless_mcp/fuzzer.py:23-92](), [ghidra_headless_mcp/fuzzer.py:135-240]()

---

## Key Functions

### Factory Methods
* **`create_tool_context`**: Initializes a `FakeGhidraBackend`, opens a sample binary, and applies common seeds [ghidra_headless_mcp/fuzz_support.py:217-230]().
* **`create_live_fuzz_environment`**: Sets up the physical Ghidra project template and extracts the `LiveSeedState` from the analyzed binary [ghidra_headless_mcp/fuzz_support.py:82-88]().
* **`create_live_tool_context`**: Clones the template and returns a context connected to a real Ghidra instance.

### Argument Generation
* **`tool_arguments`**: A large dispatcher that inspects a tool's required parameters and provides valid values based on the `ToolContext` or `LiveCaseState`. It ensures that if a tool requires a `struct_path`, it receives the path of a structure actually created during the seeding phase.

**Sources:** [ghidra_headless_mcp/fuzz_support.py:217-230](), [ghidra_headless_mcp/fuzzer.py:11-20]()

---

# Page: Development and Release

# Development and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)

</details>



This section provides an overview of the development lifecycle for `ghidra-headless-mcp`, including the project's configuration, quality assurance tooling, and the formalized release pipeline. The project utilizes a modern Python stack centered around `setuptools` and `ruff` to maintain a high-performance MCP server that bridges Python and the Ghidra JVM.

### Development Lifecycle Overview

The development workflow is designed to handle the unique challenge of testing a system that interacts with a heavy Java-based dependency (`Ghidra`). To facilitate rapid iteration, the workflow distinguishes between "fake" backend development (which requires no Ghidra installation) and "live" integration testing.

The following diagram illustrates the relationship between development activities and the code entities that manage them:

**Development and Tooling Mapping**
```mermaid
graph TD
    subgraph "Project Configuration"
        A["pyproject.toml"] -- "defines" --> B["setuptools Build"]
        A -- "configures" --> C["Ruff Linter/Formatter"]
        A -- "categorizes" --> D["Pytest Markers"]
    end

    subgraph "Quality Gates"
        E["ruff check"] -- "validates" --> F["ghidra_headless_mcp/"]
        G["pytest -m 'not live'"] -- "exercises" --> H["fake_ghidra.py"]
        I["pytest -m 'live'"] -- "exercises" --> J["backend.py"]
    end

    subgraph "Release Assets"
        K["_version.py"] -- "exports" --> L["__version__"]
        M["CHANGELOG.md"] -- "tracks" --> N["Semantic Versions"]
    end

    B --> L
    D --> G
    D --> I
```
Sources: [pyproject.toml:1-81](), [ghidra_headless_mcp/_version.py:1-1](), [RELEASING.md:12-13]()

### Project Configuration and Tooling

The project uses `pyproject.toml` as the single source of truth for build requirements, dependencies, and tool configurations. Key aspects include:

*   **Build System**: Uses `setuptools` with dynamic versioning pulled from `ghidra_headless_mcp._version.__version__` [pyproject.toml:35-39]().
*   **Dependencies**: The primary runtime dependency is `pyghidra>=3.0.2` [pyproject.toml:21-23]().
*   **Linting**: `ruff` is configured with a strict selection of rules (including `flake8-bugbear`, `isort`, and `Pylint`) [pyproject.toml:57-58](). Specific overrides are applied to large dispatcher modules like `fake_ghidra.py` and `fuzzer.py` to allow for the complex conditional logic required by Ghidra's API [pyproject.toml:71-76]().
*   **Test Organization**: `pytest` markers (`live`, `slow`, `socket`) allow developers to run targeted subsets of the suite depending on whether a Ghidra installation is available [pyproject.toml:46-50]().

For details, see [Project Configuration and Tooling](#4.1).

### Release Process

The release process is a strictly gated workflow ensuring that every versioned tag meets quality standards across both simulated and live environments.

**Release Pipeline Flow**
```mermaid
graph LR
    subgraph "Manual Preparation"
        V["Update _version.py"] --> C["Update CHANGELOG.md"]
        C --> G["Local Gates"]
    end

    subgraph "Local Gates (RELEASING.md)"
        G --> R["ruff check/format"]
        R --> TF["pytest (fake)"]
        TF --> TL["pytest (live)"]
    end

    subgraph "GitHub Actions CI"
        TL --> Tag["git tag vX.Y.Z"]
        Tag --> GH["lint-format"]
        GH --> PB["package-build"]
        PB --> FT["fake-backend-tests"]
        FT --> LT["live-ghidra-tests"]
    end
```
Sources: [RELEASING.md:9-35](), [CHANGELOG.md:10-17]()

The release workflow involves:
1.  **Versioning**: Updating `ghidra_headless_mcp/_version.py` [RELEASING.md:12]().
2.  **Verification**: Running the full test suite, including the `live` gate which requires `GHIDRA_INSTALL_DIR` to be set [RELEASING.md:20]().
3.  **Artifact Creation**: Building a clean wheel from a `git archive` to ensure no local uncommitted files are included in the distribution [RELEASING.md:22-23, 41]().
4.  **CI Validation**: GitHub Actions mirror the local gates, running `lint-format`, `package-build`, and both backend test suites before a release is considered stable [RELEASING.md:31-35]().

For details, see [Release Process](#4.2).

---

# Page: Project Configuration and Tooling

# Project Configuration and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [ghidra_headless_mcp/_version.py](ghidra_headless_mcp/_version.py)
- [pyproject.toml](pyproject.toml)

</details>



This page details the build system, dependency management, and quality assurance tooling used in the `ghidra-headless-mcp` project. The project leverages modern Python packaging standards and strict linting rules to manage a complex codebase that bridges Python and the Ghidra JVM.

## Build System and Metadata

The project uses `setuptools` as the primary build backend, configured via `pyproject.toml` [pyproject.toml:1-3](). Project metadata defines the target environment as Python 3.11 or higher [pyproject.toml:10-10](), reflecting the requirements of the underlying `pyghidra` bridge.

### Versioning
The project version is managed dynamically. The `pyproject.toml` file points to the `__version__` attribute defined in `ghidra_headless_mcp/_version.py` [pyproject.toml:38-39]().

### Entry Points
The package exposes two console scripts that map to the same entry point, allowing users to invoke the server using either underscores or hyphens:
*   `ghidra_headless_mcp` [pyproject.toml:32-32]()
*   `ghidra-headless-mcp` [pyproject.toml:33-33]()

Both scripts call the `main` function within `ghidra_headless_mcp.cli` [pyproject.toml:32-33]().

### Dependencies
The core functionality relies on a single mandatory dependency:
*   `pyghidra>=3.0.2`: Provides the JRE bridging and Ghidra API access [pyproject.toml:21-23]().

Development dependencies are grouped under the `dev` optional-dependency extra, including `pytest` for testing and `ruff` for linting and formatting [pyproject.toml:25-29]().

**Sources:** [pyproject.toml:1-39](), [ghidra_headless_mcp/_version.py:1-4]()

---

## Tooling Configuration Space

The following diagram maps the configuration keys in `pyproject.toml` to the specific tools and behaviors they govern within the codebase.

**Project Configuration Mapping**

```mermaid
graph TD
    subgraph "pyproject.toml"
        B["[build-system]"] -- "setuptools" --> Build["Wheel/SDist Generation"]
        P["[project]"] -- "dependencies" --> PyG["pyghidra >= 3.0.2"]
        S["[project.scripts]"] -- "ghidra-headless-mcp" --> CLI["ghidra_headless_mcp.cli:main"]
        
        subgraph "Tooling Config"
            RT["[tool.ruff]"] -- "line-length: 100" --> Linter["Ruff Linter/Formatter"]
            PT["[tool.pytest.ini_options]"] -- "markers" --> Tester["Pytest Runner"]
        end
    end

    CLI --> Server["SimpleMcpServer"]
    Tester -- "live marker" --> Backend["GhidraBackend (Real JVM)"]
    Tester -- "default" --> Fake["FakeGhidraBackend (Simulation)"]
```

**Sources:** [pyproject.toml:1-50]()

---

## Pytest Configuration

The testing infrastructure is configured to handle the distinction between simulation-based unit tests and resource-intensive integration tests.

### Markers
The project defines three custom markers to categorize tests [pyproject.toml:46-50]():
*   `live`: Tests that require a functional Ghidra installation and the `GHIDRA_INSTALL_DIR` environment variable.
*   `slow`: Tests that involve deep analysis or large binary processing.
*   `socket`: Tests that verify the TCP transport mode, which may require specific network permissions.

### Execution Defaults
The `pytest` configuration sets the `pythonpath` to the root directory to ensure internal modules are importable during test execution [pyproject.toml:45-45](). It also specifies that tests are located in the `tests` directory [pyproject.toml:44-44]().

**Sources:** [pyproject.toml:41-50]()

---

## Ruff: Linting and Formatting

The project employs `ruff` for both static analysis and code formatting, enforcing a consistent style across the bridge and its tests.

### Global Rules
The linter is configured for `py311` compatibility [tool.ruff:54-54]() with a maximum line length of 100 characters [tool.ruff:53-53](). The project selects a broad range of rule sets, including:
*   `E`, `F`, `W`: Standard Pycodestyle and Pyflakes.
*   `I`: Isort (import sorting).
*   `B`: Bugbear (common design flaws).
*   `PL`: Pylint (complex code detection).
*   `RUF`: Ruff-specific internal rules [pyproject.toml:58-58]().

### Per-File Overrides
Due to the nature of the "dispatcher" modules (which contain massive `if/elif` chains or large dictionaries to simulate/map Ghidra's 200+ tools), certain Pylint complexity rules are disabled for specific files. Specifically, `PLR0915` (Too many statements) is ignored for:
*   `ghidra_headless_mcp/fake_ghidra.py` [pyproject.toml:72-72]()
*   `ghidra_headless_mcp/fuzzer.py` [pyproject.toml:73-73]()
*   `tests/test_all_tools_semantics.py` [pyproject.toml:74-74]()
*   `tests/test_fake_backend_categories.py` [pyproject.toml:75-75]()

### Formatter Settings
The formatter is configured to use double quotes and LF line endings [pyproject.toml:78-80]().

**Sources:** [pyproject.toml:52-81]()

---

## Infrastructure and Ignoring

The project maintains a comprehensive `.gitignore` to prevent environment-specific or build-artifact files from entering version control.

| Category | Patterns Ignored |
| :--- | :--- |
| **Python** | `__pycache__`, `*.pyc`, `.venv`, `env/` [1-4, 138-142]() |
| **Builds** | `dist/`, `build/`, `*.egg-info/` [11-13, 24]() |
| **Testing** | `.pytest_cache/`, `.coverage`, `htmlcov/` [43, 51, 40]() |
| **IDE/Tools** | `.ruff_cache/`, `.idea/`, `.vscode/`, `.mypy_cache/` [192, 176, 189, 158]() |

**Sources:** [.gitignore:1-208]()

---

## Code-to-Config Entity Association

This diagram shows how specific code entities are influenced or governed by the project's configuration files.

**Entity Governance Diagram**

```mermaid
graph LR
    subgraph "Configuration Entities"
        PYP["pyproject.toml"]
        IGN[".gitignore"]
        VER["_version.py"]
    end

    subgraph "Code Entities"
        CLI_M["ghidra_headless_mcp.cli:main"]
        FAKE["ghidra_headless_mcp.fake_ghidra.py"]
        FUZZ["ghidra_headless_mcp.fuzzer.py"]
        V_STR["__version__"]
    end

    PYP -- "defines script" --> CLI_M
    PYP -- "suppresses PLR0915" --> FAKE
    PYP -- "suppresses PLR0915" --> FUZZ
    VER -- "provides version" --> V_STR
    IGN -- "excludes" --> CACHE[".ruff_cache"]
    PYP -- "configures" --> CACHE
```

**Sources:** [pyproject.toml:31-33, 71-76](), [ghidra_headless_mcp/_version.py:1-4](), [.gitignore:192-192]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [ghidra_headless_mcp/_version.py](ghidra_headless_mcp/_version.py)

</details>



This page outlines the step-by-step workflow for releasing new versions of `ghidra-headless-mcp`. The process ensures that all artifacts are built from a clean state, versioned consistently across the CLI and MCP protocol, and validated through a multi-tier automated testing suite.

## Release Overview

The release process follows a "Gate-and-Tag" model. Before a release is finalized, it must pass local verification gates and then satisfy the GitHub Actions CI pipeline. The package version is centrally managed and propagates to both the Python package metadata and the MCP `initialize` response.

### Versioning and Changelog

The project adheres to Semantic Versioning. Two files must be updated manually at the start of the release cycle:

1.  **`ghidra_headless_mcp/_version.py`**: Contains the `__version__` string [ghidra_headless_mcp/_version.py:3-3](). This variable is the single source of truth for the package.
2.  **`CHANGELOG.md`**: Uses the "Keep a Changelog" format [CHANGELOG.md:5-5](). Pending changes in the `[Unreleased]` section must be moved into a new dated version section [RELEASING.md:13-13]().

Sources: [ghidra_headless_mcp/_version.py:1-4](), [CHANGELOG.md:1-17](), [RELEASING.md:12-13]()

---

## Local Validation Gates

Before committing release changes or pushing tags, the following gates must be executed locally to ensure code quality and functional integrity.

### 1. Static Analysis and Formatting
The project uses `ruff` for both linting and formatting.
*   **Check**: `python3 -m ruff check .` [RELEASING.md:17-17]()
*   **Format**: `python3 -m ruff format --check .` [RELEASING.md:18-18]()

### 2. Multi-Tier Testing
Tests are partitioned using `pytest` markers to allow for environment-specific execution [CHANGELOG.md:15-15]().
*   **Fake Backend**: Runs simulation-based tests that do not require a Ghidra installation: `python3 -m pytest -m "not live"` [RELEASING.md:19-19]().
*   **Live Backend**: Runs integration tests against a real Ghidra instance. This requires the `GHIDRA_INSTALL_DIR` environment variable: `GHIDRA_INSTALL_DIR=/usr/share/ghidra python3 -m pytest -m live` [RELEASING.md:20-20]().

### 3. Clean Build Verification
To ensure the package builds correctly without local residue, a wheel is built from a `git archive` [RELEASING.md:41-41]().

| Step | Action | Purpose |
| :--- | :--- | :--- |
| **Archive** | `git archive --format=tar HEAD` | Extract tracked files to a temporary directory [RELEASING.md:22-22](). |
| **Build** | `python3 -m pip wheel ...` | Generate a `.whl` file using `--no-build-isolation` [RELEASING.md:23-23](). |
| **Install** | `python3 -m pip install ...` | Install the wheel into a target directory [RELEASING.md:24-24](). |
| **Verify** | `test -x .../bin/ghidra-headless-mcp` | Confirm entrypoint scripts are correctly generated [RELEASING.md:25-26](). |

Sources: [RELEASING.md:14-27](), [CHANGELOG.md:14-17]()

---

## CI/CD Pipeline Architecture

Once a signed git tag (formatted as `vX.Y.Z`) is pushed, the GitHub Actions pipeline triggers a series of jobs to validate the release candidate [RELEASING.md:30-31]().

### Release Pipeline Flow
The following diagram illustrates the relationship between the release artifacts and the automated gates.

**Release Automation Data Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        V["_version.py"] --> COMMIT["git commit"]
        CH["CHANGELOG.md"] --> COMMIT
        COMMIT --> TAG["git tag -s vX.Y.Z"]
    end

    TAG --> GHA["GitHub Actions"]

    subgraph "GHA: CI Pipeline"
        GHA --> LINT["Job: lint-format"]
        GHA --> BUILD["Job: package-build"]
        GHA --> FAKE["Job: fake-backend-tests"]
        GHA --> LIVE["Job: live-ghidra-tests"]
        
        BUILD --> WHL[".whl Artifact"]
    end

    LINT & BUILD & FAKE & LIVE --> RELEASE["GitHub Release"]
    WHL -.-> |Optional| RELEASE
```
Sources: [RELEASING.md:30-37]()

### Pipeline Jobs
The pipeline consists of four primary jobs that must all pass for a release to be considered stable:

1.  **`lint-format`**: Re-verifies `ruff` compliance [RELEASING.md:32-32]().
2.  **`package-build`**: Re-runs the clean build process from `git archive` to produce the official wheel [RELEASING.md:33-33]().
3.  **`fake-backend-tests`**: Executes the `pytest` suite for the `FakeGhidraBackend` [RELEASING.md:34-34]().
4.  **`live-ghidra-tests`**: Executes integration tests. This job expects Ghidra to be located at `/usr/share/ghidra` within the runner environment [RELEASING.md:35-42]().

Sources: [RELEASING.md:31-35](), [RELEASING.md:41-42]()

---

## Finalizing the Release

After the GitHub Actions jobs complete successfully:

1.  **Download Artifacts**: The wheel produced by the `package-build` job can be retrieved from the Action's artifacts [RELEASING.md:36-36]().
2.  **Create Release**: Create the GitHub Release using the pushed tag.
3.  **Release Notes**: Copy the relevant section from `CHANGELOG.md` into the GitHub Release description [RELEASING.md:37-37]().

### Implementation Mapping
This diagram bridges the release process concepts to the specific files and configurations used.

**Release Process Entity Mapping**
```mermaid
graph LR
    subgraph "Metadata & Versioning"
        VER["_version.py"] -- "defines" --> VERSION["__version__"]
        CHANGELOG["CHANGELOG.md"] -- "tracks" --> SEMVER["Semantic Versioning"]
    end

    subgraph "Validation Logic"
        PYTEST["pytest"] -- "uses" --> MARKERS["-m live / -m 'not live'"]
        RUFF["ruff"] -- "enforces" --> LINT_RULES["check / format"]
    end

    subgraph "Build System"
        PIP["pip wheel"] -- "reads" --> PYPROJ["pyproject.toml"]
        GIT["git archive"] -- "provides" --> CLEAN_SRC["Clean Source Tree"]
    end

    VERSION --> PYPROJ
    CLEAN_SRC --> PIP
    PYPROJ --> WHL_FILE[".whl"]
```
Sources: [ghidra_headless_mcp/_version.py:1-3](), [RELEASING.md:16-27](), [CHANGELOG.md:1-7]()

---

# Page: Glossary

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