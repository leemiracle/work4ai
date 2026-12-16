<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/pyghidra_mcp/__init__.py](src/pyghidra_mcp/__init__.py)

</details>



This document provides a high-level introduction to `pyghidra-mcp`, explaining its purpose as a Model Context Protocol server that bridges Ghidra's reverse engineering capabilities with LLMs and intelligent agents. The project ships two packages: the core `pyghidra-mcp` server and the companion `pyghidra-mcp-cli` interactive client. For detailed architectural information about system components, see page 2. For installation and setup instructions, see page 3.

## What is PyGhidra-MCP

`pyghidra-mcp` is a command-line Model Context Protocol (MCP) server that exposes the analytical capabilities of Ghidra, the NSA's software reverse engineering suite, to Large Language Models and AI agents. Built using the `FastMCP` framework, the system bridges Ghidra's Java-based `ProgramAPI` and `FlatProgramAPI` to Python via `pyghidra` and `jpype`, exposing 13 distinct analysis tools through the standardized MCP interface.

The Model Context Protocol provides a unified way for language models, development tools, and autonomous agents to access structured context, invoke tooling, and collaborate intelligently. By implementing MCP, `pyghidra-mcp` transforms Ghidra from a traditional GUI-based reverse engineering tool into an intelligent backend service that can respond to natural language queries and integrate seamlessly into AI-assisted workflows.

The server is implemented as a single-command CLI application (`pyghidra-mcp`) that accepts binary files as arguments, manages a Ghidra project lifecycle, and exposes analysis results through three transport protocols: stdio, streamable-http, and sse.

The core dependencies declared in [pyproject.toml:7-14]() are:

| Dependency | Role |
|---|---|
| `pyghidra` | Bridges Python to Ghidra's Java API via `jpype` |
| `mcp[cli]` | FastMCP server framework and protocol implementation |
| `chromadb` | Persistent vector database for semantic code search |
| `ghidrecomp` | Ghidra decompiler wrapper used for call graph generation |
| `click` / `click-option-group` | CLI argument parsing |

**System Topology**

```mermaid
graph TD
    subgraph "External Clients"
        llm["LLM / Agent"]
        cli_client["pyghidra-mcp-cli"]
        cicd["CI/CD Pipeline"]
    end

    subgraph "server.py"
        mcp_server["FastMCP('pyghidra-mcp')"]
        tools_reg["@mcp.tool() registrations (13 tools)"]
    end

    subgraph "context.py / tools.py"
        ctx["PyGhidraContext"]
        gt["GhidraTools"]
        chroma["ChromaDB PersistentClient"]
    end

    subgraph "Ghidra Runtime"
        project["GhidraProject"]
        prog1["Program (binary 1)"]
        prog2["Program (binary N)"]
        gui["Ghidra GUI (optional --gui)"]
    end

    llm -- "MCP stdio / streamable-http / sse" --> mcp_server
    cli_client -- "HTTP" --> mcp_server
    cicd -- "stdio / http" --> mcp_server

    mcp_server --> tools_reg
    tools_reg --> ctx
    ctx --> gt
    ctx --> chroma
    ctx --> project
    project --> prog1
    project --> prog2
    ctx -.-> gui
```

**Sources:** [README.md:11-21](), [README.md:41-88](), [README.md:101-160](), [pyproject.toml:1-14](), [src/pyghidra_mcp/__init__.py:1-15]()

## Core System Architecture

The system follows a layered architecture with clear separation between the MCP server interface, context management, analysis tooling, and backend integrations. The entry point is `main()` in [src/pyghidra_mcp/server.py:285-369]() which implements a Click-based CLI that initializes the core components.

### Component Architecture with Code Entities

```mermaid
graph TB
    subgraph "Entry_Point" ["CLI Entry Point"]
        main["main()<br/>(server.py:285)"]
        init_pyghidra_context["init_pyghidra_context()<br/>(server.py:61)"]
    end
    
    subgraph "MCP_Interface" ["MCP Server Layer"]
        mcp["FastMCP('pyghidra-mcp')<br/>(server.py:40)"]
        tool_registry["@mcp.tool() decorators<br/>(server.py:46-58)"]
        transports["stdio | streamable-http | sse<br/>(server.py:356-361)"]
    end
    
    subgraph "Core_Context" ["Core Context Layer"]
        PyGhidraContext["PyGhidraContext<br/>(context.py:49)"]
        programs_dict["programs: dict[str, ProgramInfo]<br/>(context.py:95)"]
        chroma_client["chroma_client: PersistentClient<br/>(context.py:107)"]
        executor["ThreadPoolExecutor<br/>(context.py:134-140)"]
    end
    
    subgraph "Tools_Layer" ["Tools & Models Layer"]
        mcp_tools["mcp_tools.py<br/>13 exposed functions"]
        GhidraTools["GhidraTools(program_info)<br/>(tools.py)"]
        Models["Pydantic Models<br/>(models.py)"]
    end
    
    subgraph "Backend" ["Backend Services"]
        GhidraProject["GhidraProject<br/>(context.py:93)"]
        Program["Program objects<br/>via pyghidra"]
        FlatProgramAPI["FlatProgramAPI<br/>(context.py:34)"]
        DecompInterface["DecompInterface<br/>(context.py:35)"]
        ChromaDB["ChromaDB Collections<br/>code & strings"]
    end
    
    main --> init_pyghidra_context
    init_pyghidra_context --> PyGhidraContext
    init_pyghidra_context --> mcp
    
    mcp --> tool_registry
    tool_registry --> mcp_tools
    mcp_tools --> GhidraTools
    mcp_tools --> PyGhidraContext
    
    PyGhidraContext --> programs_dict
    PyGhidraContext --> chroma_client
    PyGhidraContext --> executor
    PyGhidraContext --> GhidraProject
    
    GhidraTools --> FlatProgramAPI
    GhidraTools --> DecompInterface
    GhidraTools --> ChromaDB
    
    programs_dict --> Program
    
    mcp --> transports
```

The server stores the initialized `PyGhidraContext` instance in `mcp._pyghidra_context` (see [src/pyghidra_mcp/server.py:144]()) for access by all tool functions.

**Sources:** [src/pyghidra_mcp/server.py:40](), [src/pyghidra_mcp/server.py:61-147](), [src/pyghidra_mcp/server.py:285-369](), [src/pyghidra_mcp/context.py:49-143](), [src/pyghidra_mcp/context.py:28-46]()

## Available MCP Tools

The server exposes 13 MCP tools through the `@mcp.tool()` decorator pattern, registered in [src/pyghidra_mcp/server.py:46-58](). Each tool is implemented in `mcp_tools.py` and returns strongly-typed Pydantic models defined in `models.py`.

### Tool Registration and Implementation

| Tool Function | Registration | Return Type | Primary Backend |
|---------------|-------------|-------------|-----------------|
| `decompile_function` | [server.py:46]() | `DecompiledFunction` | `DecompInterface` |
| `search_symbols_by_name` | [server.py:47]() | `SymbolSearchResults` | `SymbolTable` |
| `search_code` | [server.py:48]() | `CodeSearchResults` | ChromaDB |
| `list_project_binaries` | [server.py:49]() | `ProgramInfos` | `GhidraProject` |
| `list_project_binary_metadata` | [server.py:50]() | `ProgramInfos` | `Program.getMetadata()` |
| `delete_project_binary` | [server.py:51]() | `str` | `GhidraProject` |
| `list_exports` | [server.py:52]() | `ExportInfos` | `SymbolTable` |
| `list_imports` | [server.py:53]() | `ImportInfos` | `SymbolTable` |
| `list_cross_references` | [server.py:54]() | `CrossReferenceInfos` | `ReferenceManager` |
| `search_strings` | [server.py:55]() | `StringSearchResults` | ChromaDB |
| `read_bytes` | [server.py:56]() | `BytesReadResult` | `Memory` |
| `gen_callgraph` | [server.py:57]() | `CallGraphResult` | `ghidrecomp` |
| `import_binary` | [server.py:58]() | `str` | `GhidraProject.importProgram` |

All tools follow a consistent pattern: they retrieve the `PyGhidraContext` from `mcp._pyghidra_context`, instantiate a `GhidraTools` object with the target `ProgramInfo`, perform the requested operation, and return a Pydantic model.

**Sources:** [src/pyghidra_mcp/server.py:46-58](), [README.md:319-372]()

## Companion CLI Client

`pyghidra-mcp-cli` is a separate package that provides an interactive HTTP-based command-line interface for a running `pyghidra-mcp` server. It avoids the 10–60 second Ghidra JVM startup cost by communicating with an already-running server over HTTP instead of spawning a new process per command.

**Typical workflow:**

```bash
# Terminal 1 — start the server once
pyghidra-mcp --transport streamable-http /bin/ls

# Terminal 2 — issue commands without restarting Ghidra
pyghidra-mcp-cli list binaries
pyghidra-mcp-cli decompile --binary ls main
pyghidra-mcp-cli search symbols --binary ls printf -l 10
```

**Available CLI commands:**

| Command | Description |
|---|---|
| `decompile` | Decompile a named function |
| `search code` | Semantic (vector) or literal code search |
| `search symbols` | Substring/regex symbol lookup |
| `search strings` | String search within a binary |
| `list binaries` | List all binaries in the project |
| `list exports` / `list imports` | List exported / imported symbols |
| `xref` | Cross-references for a name or address |
| `callgraph` | Generate a MermaidJS call graph |
| `read` | Read raw bytes at an address |
| `import` | Import a binary into the project |
| `delete` | Remove a binary from the project |
| `metadata` | Show binary metadata |

For full CLI command documentation, see page 3.4 and page 3.4.1.

**Sources:** [README.md:161-198]()

## Key Differentiators

### Headless and GUI Operating Modes
`pyghidra-mcp` supports two primary operating modes:
- **Headless**: Default mode using `pyghidra.start(False)` (see [src/pyghidra_mcp/context.py:92]()), ideal for CLI automation and CI/CD.
- **GUI Mode**: Launched with `--gui`, this mode starts Ghidra with a visible GUI and shares live program state between the MCP server and the Ghidra CodeBrowser (see [README.md:23-27]()).

### Concurrent Multi-Binary Analysis
The `PyGhidraContext` class manages concurrent analysis through a `ThreadPoolExecutor` (see [src/pyghidra_mcp/context.py:134-141]()) that parallelizes Ghidra's `analyzeAll()` operations across multiple programs. Analysis futures are tracked and completed via `concurrent.futures.as_completed()` (see [src/pyghidra_mcp/context.py:703-707]()), allowing efficient processing of entire firmware images or application bundles.

### Semantic Search via Vector Embeddings
Two ChromaDB collections per program enable semantic search:
- **Code Collection** ([src/pyghidra_mcp/context.py:527-574]()): Stores decompiled function pseudo-C code with entry point metadata.
- **Strings Collection** ([src/pyghidra_mcp/context.py:576-607]()): Indexes all defined strings with address metadata.

The `search_code` and `search_strings` tools leverage ChromaDB's vector similarity to find conceptually related code beyond exact string matching.

### Asynchronous Startup and Background Analysis
The server can start accepting MCP requests while binaries are still being analyzed in background threads. The `--wait-for-analysis` flag (see [src/pyghidra_mcp/server.py:218-222]()) controls whether startup blocks until analysis completes. Tools check `program_info.analysis_complete` before operating (see [src/pyghidra_mcp/context.py:471-483]()).

### Multiple Transport Protocol Support
The `FastMCP.run()` method (see [src/pyghidra_mcp/server.py:356-361]()) supports three transports:
- **stdio**: Direct stdin/stdout communication for local clients and Claude Desktop.
- **streamable-http**: HTTP POST to `127.0.0.1:8000/mcp` for web-based integrations.
- **sse**: Server-sent events to `127.0.0.1:8000/sse`.

### Self-Contained Project Structure
Each Ghidra project created by `pyghidra-mcp` is self-contained. The layout for a project named `my_project` at path `pyghidra_mcp_projects/` looks like:

```
pyghidra_mcp_projects/
├── my_project.gpr                    ← Ghidra project file
├── my_project.rep                    ← Ghidra repository data
└── my_project-pyghidra-mcp/         ← pyghidra-mcp artifacts
    ├── chromadb/                     ← ChromaDB vector store (per-binary collections)
    └── gzfs/                         ← Ghidra Zip File System exports
```

The `chromadb/` subdirectory persists vector embeddings across server restarts so that semantic search collections do not need to be rebuilt. The `gzfs/` subdirectory stores exported Ghidra Zip File Systems used by `ghidrecomp`. An existing Ghidra project can be opened by passing a `.gpr` file path directly: `pyghidra-mcp --project-path /path/to/existing.gpr`.

**Sources:** [README.md:29-38](), [README.md:207-267](), [src/pyghidra_mcp/context.py:92](), [src/pyghidra_mcp/context.py:134-141](), [src/pyghidra_mcp/context.py:527-574](), [src/pyghidra_mcp/context.py:576-607](), [src/pyghidra_mcp/context.py:703-717](), [src/pyghidra_mcp/server.py:218-222](), [src/pyghidra_mcp/server.py:356-361]()

## MCP Integration Ecosystem

`pyghidra-mcp` integrates with the broader MCP ecosystem, supporting multiple client types and deployment scenarios:

| Integration Type | Description | Transport Protocol |
|------------------|-------------|-------------------|
| **Claude Desktop** | Direct integration with Anthropic's Claude desktop application | stdio |
| **OpenWeb-UI + MCPO** | Web-based interface through MCP-to-OpenAPI proxy | HTTP |
| **Command Line Tools** | Direct CLI access for scripting and automation | stdio, HTTP |
| **Custom AI Agents** | Integration with autonomous agents and LLM-based tools | stdio, HTTP, SSE |
| **CI/CD Pipelines** | Automated reverse engineering in continuous integration | stdio, HTTP |

The system publishes to both PyPI as `pyghidra-mcp` and GitHub Container Registry as `ghcr.io/clearbluejar/pyghidra-mcp`, providing flexible installation and deployment options.

**Sources:** [README.md:284-307](), [README.md:374-395](), [README.md:249-252](), [pyproject.toml:76-77]()

---

