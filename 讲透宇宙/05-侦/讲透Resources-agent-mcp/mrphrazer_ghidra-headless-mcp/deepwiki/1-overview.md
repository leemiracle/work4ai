<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/ghidra-headless-mcp · page 1 Overview · fetched 2026-11-16 -->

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

