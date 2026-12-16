<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 4 Python MCP Server (ghidra_mcp) · fetched 2026-11-16 -->

# Python MCP Server (ghidra_mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge_mcp_ghidra.py](bridge_mcp_ghidra.py)
- [src/ghidra_mcp/__init__.py](src/ghidra_mcp/__init__.py)
- [src/ghidra_mcp/__main__.py](src/ghidra_mcp/__main__.py)

</details>



## Purpose and Scope

The `ghidra_mcp` Python package serves as the Model Context Protocol (MCP) server implementation and client bridge for Ghidra. Located in `src/ghidra_mcp/`, it provides the command-line interface, MCP tool definitions, HTTP backend client communication, and PyGhidra headless launching capabilities. 

This is a parent page providing a high-level overview of the Python package. For specific implementation details and reference material, consult the child pages:
- For all exposed tools and pagination, see [MCP Tools](#4.1).
- For command-line flags, options, and transports, see [CLI and Configuration](#4.2).
- For HTTP client behavior, error handling, and headless execution, see [Backend Client and Headless Runner](#4.3).

Sources: [src/ghidra_mcp/__init__.py:1-3](), [src/ghidra_mcp/__main__.py:1-3](), [bridge_mcp_ghidra.py:1-20]()

## Package Architecture and Entry Points

The Python package exposes multiple entry points for backwards compatibility and modern packaging standards. The primary package execution flows through `src/ghidra_mcp/__main__.py`, which invokes the CLI main function [src/ghidra_mcp/__main__.py:1-3](). Additionally, `bridge_mcp_ghidra.py` acts as a legacy entry point script that safely falls back to importing `ghidra_mcp.cli.main` [bridge_mcp_ghidra.py:1-20]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Legacy Script Execution"]
        B["Package Invocation"]
        C["Command Line Interface"]
    end
    
    subgraph "Code Entity Space"
        D["bridge_mcp_ghidra.py"]
        E["src/ghidra_mcp/__main__.py"]
        F["ghidra_mcp.cli:main"]
    end
    
    A --> D
    B --> E
    D --> F
    E --> F
```

**Entry Point Resolution Flow**

Sources: [bridge_mcp_ghidra.py:1-20](), [src/ghidra_mcp/__main__.py:1-3]()

## Core Modules Overview

The package is organized into several key modules handling distinct responsibilities within the MCP server lifecycle:

```mermaid
graph TB
    subgraph "Natural Language Space"
        S1["CLI Argument Parser"]
        S2["MCP Tool Server"]
        S3["Backend HTTP Client"]
        S4["Headless PyGhidra Bootstrapper"]
    end
    
    subgraph "Code Entity Space"
        E1["src/ghidra_mcp/cli.py"]
        E2["src/ghidra_mcp/server.py"]
        E3["src/ghidra_mcp/backend.py"]
        E4["src/ghidra_mcp/headless.py"]
    end
    
    S1 -.-> E1
    S2 -.-> E2
    S3 -.-> E3
    S4 -.-> E4
```

**Component Mapping to Code Entities**

- **CLI (`src/ghidra_mcp/cli.py`)**: Manages command-line argument parsing, transport options (`stdio`, `streamable-http`), host/port bindings, and headless configuration parameters. For details, see [CLI and Configuration](#4.2).
- **MCP Server (`src/ghidra_mcp/server.py`)**: Defines the FastMCP server instance and registers all reverse-engineering tools categorized into program info, listings, decompilation, cross-references, memory, and modifications. For details, see [MCP Tools](#4.1).
- **Backend Client (`src/ghidra_mcp/backend.py`)**: Implements `GhidraBackend` and `DeferredBackend` to handle HTTP communication with the Java backend, error codes, and health/capability probing. For details, see [Backend Client and Headless Runner](#4.3).
- **Headless Runner (`src/ghidra_mcp/headless.py`)**: Boots Ghidra dynamically using PyGhidra, loads the extension JAR, and sets up in-process analysis. For details, see [Backend Client and Headless Runner](#4.3).

Sources: [src/ghidra_mcp/__init__.py:1-3](), [src/ghidra_mcp/__main__.py:1-3](), [bridge_mcp_ghidra.py:1-20]()

---

