# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/context.py](src/pyghidra_mcp/context.py)
- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [src/pyghidra_mcp/tools.py](src/pyghidra_mcp/tools.py)

</details>



This page provides a comprehensive overview of pyghidra-mcp's architectural design, explaining how components interact, data flows through the system, and key patterns that enable concurrent binary analysis with semantic search capabilities. For detailed information about individual components, see [Core Components](#2.1). For transport protocol specifics, see [Transport Layer](#2.3). For threading implementation details, see [Threading and Concurrency](#2.4).

## Architectural Overview

pyghidra-mcp is built as a four-layer architecture: a **server layer** (`server.py`) that handles MCP protocol communication, an **MCP tools layer** (`mcp_tools.py`) that defines the 13 callable tools with error handling, a **context layer** (`context.py`) that manages Ghidra project lifecycle and orchestrates analysis, and a **Ghidra API layer** (`tools.py`) that wraps Ghidra operations into high-level Python calls.

The entire system depends on **pyghidra** and **jpype** to bridge Python to the Ghidra JVM. `pyghidra.start(False)` ([src/pyghidra_mcp/server.py:110]()) initializes jpype and launches the Ghidra JVM inside the Python process. After initialization, Ghidra Java classes (`GhidraProject`, `Program`, `FlatProgramAPI`, `DecompInterface`, etc.) are importable as Python objects via jpype's transparent proxying. This means every Ghidra API call in `context.py` and `tools.py` executes in the same JVM.

The system follows a **single project, multiple programs** model: each server instance manages one Ghidra project containing multiple binary programs. Each program undergoes a complete analysis pipeline before being indexed for semantic search. The architecture emphasizes **separation of concerns**: the FastMCP server handles protocol-level communication, `PyGhidraContext` manages stateful resources (projects, programs, thread pools, ChromaDB), and `GhidraTools` provides stateless operations on individual programs.

### System Topology

**System topology: clients, server layers, JVM bridge, and Ghidra runtime**

```mermaid
graph TD
    subgraph "Clients"
        llm["LLM / Agent"]
        cli_user["CLI User"]
        cicd["CI/CD Pipeline"]
    end

    subgraph "pyghidra-mcp Process (server.py)"
        fastmcp["FastMCP (mcp)\nserver.py:44"]
        init_ctx["init_pyghidra_context()\nserver.py:78"]
        lifespan_fn["server_lifespan()\nserver.py:34"]
    end

    subgraph "MCP Tools Layer (mcp_tools.py)"
        tool_fns["13 tool handler functions"]
        err_handler["mcp_error_handler decorator\nmcp_tools.py:76"]
    end

    subgraph "Context Layer (context.py)"
        pyghidra_ctx["PyGhidraContext\ncontext.py:56"]
        prog_dict["self.programs: dict[str, ProgramInfo]\ncontext.py:145"]
        thread_pools["ThreadPoolExecutor (executor, import_executor)\ncontext.py:135-142"]
        chroma_client["chromadb.PersistentClient\ncontext.py:134"]
    end

    subgraph "Ghidra API Layer (tools.py)"
        ghidra_tools["GhidraTools\ntools.py:68"]
    end

    subgraph "JVM Bridge"
        pyghidra_lib["pyghidra.start()\nserver.py:110"]
        jpype_bridge["jpype (JVM bridge)"]
    end

    subgraph "Ghidra JVM"
        ghidra_project["GhidraProject"]
        program_obj["Program"]
        flat_api_obj["FlatProgramAPI"]
        decomp_iface["DecompInterface"]
    end

    subgraph "ChromaDB (on disk)"
        code_col["code_collection\nProgramInfo.code_collection"]
    end

    llm -- "MCP stdio/http/sse" --> fastmcp
    cli_user -- "stdio/http" --> fastmcp
    cicd -- "stdio/sse" --> fastmcp

    fastmcp --> lifespan_fn
    lifespan_fn --> pyghidra_ctx
    init_ctx --> pyghidra_ctx

    fastmcp --> tool_fns
    err_handler --> tool_fns
    tool_fns --> pyghidra_ctx
    tool_fns --> ghidra_tools
    ghidra_tools --> prog_dict

    pyghidra_ctx --> prog_dict
    pyghidra_ctx --> thread_pools
    pyghidra_ctx --> chroma_client

    chroma_client --> code_col

    pyghidra_ctx --> pyghidra_lib
    pyghidra_lib --> jpype_bridge
    jpype_bridge --> ghidra_project
    jpype_bridge --> program_obj
    jpype_bridge --> flat_api_obj
    jpype_bridge --> decomp_iface
```

**Sources:** [src/pyghidra_mcp/server.py:1-178](), [src/pyghidra_mcp/context.py:56-146](), [src/pyghidra_mcp/tools.py:68-76](), [src/pyghidra_mcp/mcp_tools.py:1-105]()

### Source File Roles

| File | Primary Class / Object | Role |
|------|----------------------|------|
| `server.py` | `FastMCP` (`mcp`), `run_mcp_server()`, `init_pyghidra_context()` | Entry point, CLI orchestration, tool registration, transport selection [src/pyghidra_mcp/server.py:44-210]() |
| `context.py` | `PyGhidraContext`, `ProgramInfo` | Ghidra project lifecycle, analysis orchestration, ChromaDB management [src/pyghidra_mcp/context.py:36-146]() |
| `tools.py` | `GhidraTools` | Stateless Ghidra API wrappers: decompilation, symbol lookup, call graphs, memory reads [src/pyghidra_mcp/tools.py:68-76]() |
| `mcp_tools.py` | MCP tool functions, `mcp_error_handler` | MCP tool handler implementations, error wrapping [src/pyghidra_mcp/mcp_tools.py:76-148]() |
| `models.py` | Pydantic models | Wire-format data structures returned by tools [src/pyghidra_mcp/tools.py:14-29]() |

### Component Dependency Graph

**Component relationships: how server.py, context.py, tools.py, and mcp_tools.py compose**

```mermaid
graph TB
    subgraph "server.py"
        mcp_obj["FastMCP (mcp)\nserver.py:44"]
        lifespan_fn["server_lifespan()\nserver.py:34-41"]
        init_ctx_fn["init_pyghidra_context()\nserver.py:78-179"]
    end

    subgraph "mcp_tools.py"
        mcp_tools_mod["MCP tool functions\ne.g. decompile_function"]
        err_handler["mcp_error_handler\ndecorator\nmcp_tools.py:76"]
    end

    subgraph "context.py"
        PyGhidraContext["PyGhidraContext\ncontext.py:56"]
        ProgramInfo["ProgramInfo dataclass\ncontext.py:36-49"]
        programs_dict["self.programs\ndict[str, ProgramInfo]\ncontext.py:145"]
        executor_obj["ThreadPoolExecutor\ncontext.py:135-142"]
    end

    subgraph "tools.py"
        GhidraTools["GhidraTools\ntools.py:68"]
        find_func["find_function()\ntools.py:163-190"]
    end

    subgraph "Ghidra JVM (via jpype)"
        Program_cls["ghidra.program.model.listing.Program"]
        FlatProgramAPI_cls["ghidra.program.flatapi.FlatProgramAPI"]
    end

    subgraph "chromadb (on disk)"
        code_col["code_collection\nProgramInfo.code_collection"]
    end

    init_ctx_fn --> PyGhidraContext
    mcp_obj --> lifespan_fn
    lifespan_fn --> PyGhidraContext
    mcp_obj --> mcp_tools_mod
    err_handler --> mcp_tools_mod

    mcp_tools_mod --> PyGhidraContext
    mcp_tools_mod --> GhidraTools

    PyGhidraContext --> programs_dict
    PyGhidraContext --> executor_obj
    programs_dict --> ProgramInfo

    ProgramInfo --> Program_cls
    ProgramInfo --> FlatProgramAPI_cls
    ProgramInfo --> code_col

    GhidraTools --> ProgramInfo
    GhidraTools --> Program_cls
```

**Sources:** [src/pyghidra_mcp/server.py:34-179](), [src/pyghidra_mcp/context.py:36-146](), [src/pyghidra_mcp/tools.py:68-203](), [src/pyghidra_mcp/mcp_tools.py:1-148]()

## Server Initialization Sequence

The server initialization process follows a strict sequence to ensure all resources are properly configured before accepting client requests. The `init_pyghidra_context` function orchestrates this multi-phase startup.

```mermaid
sequenceDiagram
    participant main as "CLI Entry"
    participant init as "init_pyghidra_context()<br/>server.py:78"
    participant pyghidra as "pyghidra.start(False)<br/>server.py:110"
    participant ctx as "PyGhidraContext<br/>context.py:56"
    participant project as "GhidraProject<br/>context.py:168"
    participant import_binaries as "import_binaries()<br/>context.py:155"
    participant analyze_project as "analyze_project()<br/>server.py:159"
    participant fastmcp as "FastMCP.run()<br/>server.py:198"
    
    main->>init: "call with CLI args"
    init->>pyghidra: "Start JVM"
    init->>ctx: "PyGhidraContext(...)"
    ctx->>project: "_get_or_create_project()"
    project-->>ctx: "GhidraProject instance"
    ctx-->>init: "context instance"
    
    init->>ctx: "import_binaries(bin_paths)"
    ctx-->>init: "programs imported"
    
    init->>ctx: "analyze_project()"
    note over ctx: "Parallel analysis & indexing"
    
    init->>main: "return mcp with context"
    main->>fastmcp: "mcp.run(transport)"
```

The initialization distinguishes between **foreground** (blocking) and **background** (non-blocking) modes via the `wait_for_analysis` flag. When enabled, the server completes project analysis before proceeding [src/pyghidra_mcp/server.py:160-164](). When disabled, analysis and indexing are scheduled for background processing [src/pyghidra_mcp/server.py:166-167]().

**Sources:** [src/pyghidra_mcp/server.py:78-179](), [src/pyghidra_mcp/context.py:168-192]()

## Core Data Structures

The system uses several key data structures to maintain state and enable operations:

| Structure | Location | Purpose | Key Fields |
|-----------|----------|---------|------------|
| `ProgramInfo` | [src/pyghidra_mcp/context.py:36-49]() | Represents a loaded binary with its analysis state | `program`, `flat_api`, `metadata`, `ghidra_analysis_complete`, `code_collection` |
| `PyGhidraContext.programs` | [src/pyghidra_mcp/context.py:145]() | Maps binary names to `ProgramInfo` instances | `dict[str, ProgramInfo]` |
| `PyGhidraContext.executor` | [src/pyghidra_mcp/context.py:135-139]() | Thread pool for parallel analysis | `ThreadPoolExecutor` with `max_workers` |
| `PyGhidraContext.import_executor` | [src/pyghidra_mcp/context.py:140-142]() | Single-worker thread pool for serialized imports | `ThreadPoolExecutor` with 1 worker |

The `ProgramInfo` dataclass serves as the **central data hub** for all binary-specific operations. Every tool operation begins by retrieving the relevant `ProgramInfo` from the context.

**Sources:** [src/pyghidra_mcp/context.py:36-146]()

## Request Handling Flow

When a client invokes an MCP tool, the request flows through multiple layers with error handling at each stage:

```mermaid
flowchart TD
    client["Client MCP Request"]
    fastmcp["FastMCP\nserver.py:44"]
    mcp_tool["mcp_tools function\ne.g., decompile_function\nmcp_tools.py:111"]
    error_decorator["mcp_error_handler\nmcp_tools.py:76"]
    ctx_access["ctx.request_context\n.lifespan_context"]
    pyghidra_ctx["PyGhidraContext"]
    prog_info["ProgramInfo"]
    tools_init["GhidraTools(program_info)\ntools.py:71"]
    tools_op["GhidraTools operation\ne.g., decompile_function_by_name_or_addr"]
    ghidra_api["Ghidra API calls"]
    result["Result Model"]
    
    client -->|"tool call"| fastmcp
    fastmcp -->|"routes to"| mcp_tool
    mcp_tool -.->|"wrapped by"| error_decorator
    mcp_tool -->|"extracts"| ctx_access
    ctx_access -->|"yields"| pyghidra_ctx
    mcp_tool -->|"retrieves"| prog_info
    mcp_tool -->|"instantiates"| tools_init
    tools_init -->|"calls method"| tools_op
    tools_op -->|"executes"| ghidra_api
    ghidra_api -->|"returns raw data"| tools_op
    tools_op -->|"constructs"| result
    result -->|"returns"| mcp_tool
    mcp_tool -->|"serializes"| fastmcp
    fastmcp -->|"responds"| client
```

The `mcp_error_handler` decorator at [src/pyghidra_mcp/mcp_tools.py:76-103]() provides centralized error handling that converts Python exceptions to appropriate MCP error codes (`INVALID_PARAMS` for `ValueError`, `INTERNAL_ERROR` for others).

**Sources:** [src/pyghidra_mcp/mcp_tools.py:76-148](), [src/pyghidra_mcp/tools.py:68-76]()

## Symbol and Function Resolution

The system provides flexible lookup mechanisms that accept names or addresses and handle ambiguity gracefully:

```mermaid
flowchart TD
    input["name_or_address string"]
    try_addr["Try parse as address\ntools.py:133-140"]
    addr_found{"Address valid?"}
    get_func["fm.getFunctionAt(addr)"]
    func_found{"Function exists?"}
    
    search_name["Search by name\ntools.py:142-161"]
    exact_match["Filter exact matches"]
    count{"Match count?"}
    
    return_func["Return Function"]
    error_ambiguous["ValueError with\nsuggestions\ntools.py:179-187"]
    error_not_found["ValueError not found\ntools.py:189"]
    
    input --> try_addr
    try_addr --> addr_found
    addr_found -->|"Yes"| get_func
    get_func --> func_found
    func_found -->|"Yes"| return_func
    
    addr_found -->|"No"| search_name
    func_found -->|"No"| search_name
    
    search_name --> exact_match
    exact_match --> count
    count -->|"1"| return_func
    count -->|"> 1"| error_ambiguous
    count -->|"0"| error_not_found
```

The `find_function()` method at [src/pyghidra_mcp/tools.py:163-190]() implements a progressive strategy: attempting address interpretation first, followed by exact name matches, and finally raising descriptive errors if matches are ambiguous or missing.

**Sources:** [src/pyghidra_mcp/tools.py:129-190]()

## Threading Architecture Summary

The system employs **three distinct threading contexts** with different lifecycle and concurrency constraints:

| Thread Pool | Location | Workers | Purpose | Thread-Safety Requirement |
|-------------|----------|---------|---------|--------------------------|
| Analysis Executor | [src/pyghidra_mcp/context.py:135-139]() | `max_workers` | Parallel program analysis | Ghidra analysis is thread-safe across separate Program instances |
| Import Executor | [src/pyghidra_mcp/context.py:140-142]() | 1 | Serialized program imports | Ghidra Project import is **not** thread-safe |
| MCP Request Handler | FastMCP internal | N/A | Tool execution | Reads shared `PyGhidraContext.programs` dict |

**Sources:** [src/pyghidra_mcp/context.py:127-142]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/context.py](src/pyghidra_mcp/context.py)
- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [src/pyghidra_mcp/tools.py](src/pyghidra_mcp/tools.py)

</details>



This page describes the four source files that make up the pyghidra-mcp server and explains how they compose together at runtime. It covers internal structure, responsibilities, and the call paths between components.

---

## Overview

The server is built from four tightly coupled source files, each with a distinct responsibility:

| File | Primary Responsibility |
|---|---|
| `src/pyghidra_mcp/server.py` | FastMCP server instance, lifespan hook, CLI entry point, tool registration |
| `src/pyghidra_mcp/context.py` | Ghidra project lifecycle, program import/analysis, ChromaDB integration |
| `src/pyghidra_mcp/tools.py` | Low-level Ghidra API abstraction layer (`GhidraTools`) |
| `src/pyghidra_mcp/mcp_tools.py` | MCP-facing tool handlers, error wrapping, context dispatch |

**Composition diagram — file-level**

```mermaid
graph TD
    server["server.py\n(FastMCP + CLI)"]
    context["context.py\n(PyGhidraContext)"]
    tools["tools.py\n(GhidraTools)"]
    mcp_tools["mcp_tools.py\n(Tool handlers)"]
    models["models.py\n(Pydantic models)"]

    server -->|"instantiates"| context
    server -->|"registers"| mcp_tools
    mcp_tools -->|"reads lifespan_context"| context
    mcp_tools -->|"instantiates per-call"| tools
    tools -->|"returns"| models
    mcp_tools -->|"returns"| models
```

Sources: [src/pyghidra_mcp/server.py:1-59](), [src/pyghidra_mcp/mcp_tools.py:1-41](), [src/pyghidra_mcp/tools.py:1-40]()

---

## `server.py` — FastMCP Setup and CLI Entry Point

### Module-level server instance

The global `mcp` object is created once at import time using `FastMCP`.

```python
mcp = FastMCP("pyghidra-mcp", lifespan=server_lifespan)
```
[src/pyghidra_mcp/server.py:44]()

The `lifespan` argument binds `server_lifespan` as the async context manager that runs on every MCP session. Its job is to yield the `_pyghidra_context` so that tool handlers can access the Ghidra project state from `ctx.request_context.lifespan_context`.

[src/pyghidra_mcp/server.py:34-41]()

### Tool registration

Tools are organized into common and GUI-specific categories. `register_common_tools` handles the standard suite of 18 tools, while `register_gui_tools` handles tools requiring a visible Ghidra instance.

[src/pyghidra_mcp/server.py:47-73]()

The registration uses the `server.tool()` decorator pattern to bind implementations from `mcp_tools.py`.

[src/pyghidra_mcp/server.py:48-65]()

### `init_pyghidra_context()`

This function bridges CLI configuration to the `PyGhidraContext` instance. Key operations include:

1.  **JVM Initialization**: Calls `pyghidra.start(False)` to boot the Ghidra JVM via JPype. [src/pyghidra_mcp/server.py:110]()
2.  **Context Construction**: Instantiates `PyGhidraContext` with analysis flags, worker counts, and project paths. [src/pyghidra_mcp/server.py:114-129]()
3.  **Binary Management**: Handles CLI-driven binary imports, listing, or deletions. [src/pyghidra_mcp/server.py:131-155]()
4.  **Analysis Orchestration**: Triggers `analyze_project()` and schedules background indexing for ChromaDB. [src/pyghidra_mcp/server.py:157-170]()

### `run_mcp_server()`

This function selects the appropriate transport layer (`stdio`, `streamable-http`, or `sse`) and executes the `mcp.run()` loop.

[src/pyghidra_mcp/server.py:198-212]()

Sources: [src/pyghidra_mcp/server.py:34-212]()

---

## `context.py` — Project Lifecycle and ChromaDB Integration

### `ProgramInfo` dataclass

`ProgramInfo` maintains the state for a single loaded binary within the Ghidra project.

| Field | Description |
|---|---|
| `program` | The `ghidra.program.model.listing.Program` JVM object. |
| `decompiler_pool` | A `DecompilerPool` instance for thread-safe decompilation. |
| `code_collection` | The `chromadb.Collection` containing vector embeddings of functions. |
| `ghidra_analysis_complete` | Boolean flag indicating if Ghidra's auto-analysis is finished. |

[src/pyghidra_mcp/context.py:35-55]()

### `PyGhidraContext` class

Inheriting from `IndexingMixin`, this class manages the physical Ghidra project (`.gpr` and `.rep`) and the auxiliary `pyghidra-mcp` data directory.

**Initialization sequence:**

```mermaid
sequenceDiagram
    participant CLI as "server.py (init_pyghidra_context)"
    participant CTX as "PyGhidraContext"
    participant GHP as "GhidraProject (JVM)"
    participant MIX as "IndexingMixin"

    CLI->>CTX: "__init__(project_name, project_path, ...)"
    CTX->>GHP: "_get_or_create_project()"
    GHP-->>CTX: "GhidraProject instance"
    CTX->>MIX: "_init_indexing_state(pyghidra_mcp_dir)"
    CTX->>CTX: "_init_project_programs() (Load existing)"
    CTX-->>CLI: "Context Ready"
```
[src/pyghidra_mcp/context.py:63-146]()

### Project Directory Structure

`PyGhidraContext` organizes data into a dedicated subdirectory:

```
<project_path>/
  <project_name>.gpr           # Ghidra project file
  <project_name>.rep/          # Ghidra project repository
  pyghidra-mcp/                # Auxiliary data
    chromadb/                  # Vector database
    gzfs/                      # Exported GZF binaries
    symbols/                   # PDB/Symbol cache
```
[src/pyghidra_mcp/context.py:105-125]()

### Analysis and Indexing

The context manages two thread pools: `executor` for general tasks and `import_executor` for serialized binary imports. [src/pyghidra_mcp/context.py:135-142]()

`analyze_project()` iterates through all programs in the project, running Ghidra's `AutoAnalysisManager`. Once Ghidra analysis finishes, the context triggers `schedule_indexing()` to populate ChromaDB.

[src/pyghidra_mcp/context.py:645-717]()

Sources: [src/pyghidra_mcp/context.py:35-717]()

---

## `tools.py` — Ghidra API Abstraction (`GhidraTools`)

`GhidraTools` provides a Pythonic interface to complex Ghidra Java APIs. It is stateless and instantiated per-request by the tool handlers.

### `GhidraTools` Class

The class wraps a `ProgramInfo` object to access the `Program` and `DecompilerPool`. [src/pyghidra_mcp/tools.py:68-75]()

**Key Abstractions:**

*   **Function Resolution**: `find_function` resolves names or hex addresses to `Function` objects, handling ambiguity by raising `ValueError` with suggestions. [src/pyghidra_mcp/tools.py:163-190]()
*   **Decompilation**: `decompile_function_by_name_or_addr` utilizes the `DecompilerPool` to safely generate pseudo-C code. [src/pyghidra_mcp/tools.py:279-304]()
*   **Search**: `search_code` implements dual-mode search: `literal` (substring match) and `semantic` (ChromaDB vector similarity). [src/pyghidra_mcp/tools.py:461-512]()
*   **Memory Access**: `read_bytes` safely extracts raw bytes from the program memory using JPype `JByte` arrays. [src/pyghidra_mcp/tools.py:697-717]()

### Transaction Management

The `ghidra_transaction` context manager ensures that any modifications (like renaming functions or variables) are properly committed to the Ghidra database.

[src/pyghidra_mcp/tools.py:43-51]()

Sources: [src/pyghidra_mcp/tools.py:43-717]()

---

## `mcp_tools.py` — Tool Handlers and Error Wrapping

This module contains the entry points for all MCP tools. It is responsible for translating MCP requests into `GhidraTools` calls and handling errors.

### `mcp_error_handler`

This decorator provides a safety net for the server. It catches `ValueError` (mapping to `INVALID_PARAMS`) and other exceptions (mapping to `INTERNAL_ERROR`), ensuring the server doesn't crash on bad input or Ghidra failures.

[src/pyghidra_mcp/mcp_tools.py:76-103]()

### Tool Implementation Pattern

Most tools follow a standard flow:
1. Retrieve the `PyGhidraContext` from the MCP `Context`.
2. Get `ProgramInfo` for the requested `binary_name`.
3. Instantiate `GhidraTools`.
4. Call the abstraction and return a Pydantic model.

**Example: `search_symbols_by_name`**
```python
@mcp_error_handler
def search_symbols_by_name(binary_name: str, query: str, ctx: Context, ...):
    pyghidra_context = ctx.request_context.lifespan_context
    program_info = pyghidra_context.get_program_info(binary_name)
    tools = GhidraTools(program_info)
    symbols = tools.search_symbols_by_name(query, ...)
    return SymbolSearchResults(symbols=symbols)
```
[src/pyghidra_mcp/mcp_tools.py:151-174]()

### GUI Tool Support

Handlers for GUI tools (e.g., `goto`, `open_program_in_gui`) use `_require_gui_context` to verify the server was started with the `--gui` flag. They often wrap calls in `run_on_swing` to ensure thread safety with the Ghidra UI.

[src/pyghidra_mcp/mcp_tools.py:46-61]()

Sources: [src/pyghidra_mcp/mcp_tools.py:46-424]()

---

## Component Composition

**Natural Language Space to Code Entity Space Mapping:**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        REQ["'Decompile main in kernel.bin'"]
    end

    subgraph "Code Entity Space"
        direction TB
        FMCP["FastMCP (server.py)"]
        HANDLER["decompile_function (mcp_tools.py)"]
        P_CTX["PyGhidraContext (context.py)"]
        G_TOOLS["GhidraTools (tools.py)"]
        G_PROG["ghidra.program.model.listing.Program (JVM)"]
    end

    REQ --> FMCP
    FMCP --> HANDLER
    HANDLER -->|"get_program_info()"| P_CTX
    HANDLER -->|"find_function()"| G_TOOLS
    G_TOOLS -->|"getFunctionAt()"| G_PROG
```

Sources: [src/pyghidra_mcp/server.py:44-48](), [src/pyghidra_mcp/mcp_tools.py:111-148](), [src/pyghidra_mcp/context.py:454-484](), [src/pyghidra_mcp/tools.py:163-190]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/models.py](src/pyghidra_mcp/models.py)
- [tests/unit/test_models.py](tests/unit/test_models.py)

</details>



This page documents all Pydantic models and enumerations defined in [src/pyghidra_mcp/models.py](). These models serve as the typed data contracts between tool handlers and MCP clients. Every MCP tool returns its response as a JSON-serialized form of one of these models.

---

## Overview

All models are defined in [src/pyghidra_mcp/models.py]() and extend Pydantic's `BaseModel`. They are used in two directions:

- **Server side** — tool implementations in `mcp_tools.py` instantiate models and call `.model_dump_json()` to produce the wire payload.
- **Client side** — callers deserialize the JSON payload back into typed objects using `.model_validate_json()`.

**Singular/plural wrapper pattern.** Most data types follow a consistent two-class pattern: a singular model (e.g., `ExportInfo` [src/pyghidra_mcp/models.py:112-115]()) describes one item, and a plural container model (e.g., `ExportInfos` [src/pyghidra_mcp/models.py:117-119]()) wraps a `list` of the singular type. This gives the MCP wire message a predictable top-level object rather than a bare array.

---

## Singular/Plural Wrapper Pattern

**Diagram: Singular/Plural Model Pairs**

```mermaid
classDiagram
    class ExportInfo {
        +name: str
        +address: str
    }
    class ExportInfos {
        +exports: list[ExportInfo]
    }
    ExportInfos "1" --> "*" ExportInfo : "exports"

    class ImportInfo {
        +name: str
        +library: str
    }
    class ImportInfos {
        +imports: list[ImportInfo]
    }
    ImportInfos "1" --> "*" ImportInfo : "imports"

    class CrossReferenceInfo {
        +function_name: str or None
        +from_address: str
        +to_address: str
        +type: str
    }
    class CrossReferenceInfos {
        +cross_references: list[CrossReferenceInfo]
    }
    CrossReferenceInfos "1" --> "*" CrossReferenceInfo : "cross_references"

    class SymbolInfo {
        +name: str
        +address: str
        +type: str
        +namespace: str
        +source: str
        +refcount: int
        +external: bool
    }
    class SymbolSearchResults {
        +symbols: list[SymbolInfo]
    }
    SymbolSearchResults "1" --> "*" SymbolInfo : "symbols"

    class ProgramBasicInfo {
        +name: str
        +analysis_complete: bool
    }
    class ProgramBasicInfos {
        +programs: list[ProgramBasicInfo]
    }
    ProgramBasicInfos "1" --> "*" ProgramBasicInfo : "programs"

    class ProgramInfo {
        +name: str
        +file_path: str or None
        +load_time: float or None
        +analysis_complete: bool
        +metadata: dict
        +code_indexed: bool
        +strings_indexed: bool
    }
    class ProgramInfos {
        +programs: list[ProgramInfo]
    }
    ProgramInfos "1" --> "*" ProgramInfo : "programs"
```

Sources: [src/pyghidra_mcp/models.py:17-161]()

---

## Model Reference

### Program Information Models

These models describe loaded binaries (programs) within a Ghidra project.

#### `ProgramBasicInfo` / `ProgramBasicInfos`
[src/pyghidra_mcp/models.py:17-24]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Program name as stored in Ghidra. |
| `analysis_complete` | `bool` | Whether Ghidra has finished analysis. |

#### `ProgramInfo` / `ProgramInfos`
[src/pyghidra_mcp/models.py:26-38]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Program name in Ghidra. |
| `file_path` | `str \| None` | On-disk path of the original binary. |
| `load_time` | `float \| None` | Seconds taken to load and analyze. |
| `analysis_complete` | `bool` | Whether Ghidra's analysis pipeline has completed. |
| `metadata` | `dict` | Key-value metadata from Ghidra (processor, compiler, etc.). |
| `code_indexed` | `bool` | Whether code embeddings are available in ChromaDB. |
| `strings_indexed` | `bool` | Whether string embeddings are available in ChromaDB. |

#### `OpenProgramInfo` / `OpenProgramInfos`
[src/pyghidra_mcp/models.py:40-49]()
Used to track programs currently open in the Ghidra session.

---

### Symbol and Reference Models

#### `ExportInfo` / `ExportInfos`
[src/pyghidra_mcp/models.py:112-120]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Export symbol name. |
| `address` | `str` | Hexadecimal address string. |

#### `ImportInfo` / `ImportInfos`
[src/pyghidra_mcp/models.py:121-128]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Import symbol name. |
| `library` | `str` | Library name (e.g., `KERNEL32.DLL`). |

#### `CrossReferenceInfo` / `CrossReferenceInfos`
[src/pyghidra_mcp/models.py:130-142]()

| Field | Type | Description |
|---|---|---|
| `function_name` | `str \| None` | Name of the function containing the reference. |
| `from_address` | `str` | Source address of the reference. |
| `to_address` | `str` | Destination address. |
| `type` | `str` | Type (e.g., `READ`, `WRITE`, `CALL`). |

#### `SymbolInfo` / `SymbolSearchResults`
[src/pyghidra_mcp/models.py:147-161]()
Detailed metadata for symbols including `refcount`, `namespace`, and `is_thunk` status [src/pyghidra_mcp/models.py:153-156]().

---

### Decompilation Models

#### `DecompiledFunction`
[src/pyghidra_mcp/models.py:6-14]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Function name. |
| `code` | `str` | Pseudo-C decompiled code. |
| `signature` | `str \| None` | Full function signature. |
| `callees` | `list[str] \| None` | Functions called by this function. |
| `referenced_strings`| `list[str] \| None`| Strings used in this function. |
| `xrefs` | `list[CrossReferenceInfo]`| Cross-references to this function. |

---

### Code Search Models

#### `SearchMode` (enum)
[src/pyghidra_mcp/models.py:163-168]()

| Value | Description |
|---|---|
| `SEMANTIC` | Vector similarity search via ChromaDB. |
| `LITERAL` | Exact substring match. |

#### `CodeSearchResult` / `CodeSearchResults`
[src/pyghidra_mcp/models.py:170-188]()
Includes `similarity` scores and total match counts for both search modes [src/pyghidra_mcp/models.py:185-186]().

---

### Memory and Visualization Models

#### `BytesReadResult`
[src/pyghidra_mcp/models.py:203-207]()
Returns `data` as a hex string [src/pyghidra_mcp/models.py:206]().

#### `CallGraphResult`
[src/pyghidra_mcp/models.py:224-230]()
Contains a MermaidJS `graph` string and a `mermaid_url` for visualization [src/pyghidra_mcp/models.py:228-229]().

---

## Model Hierarchy

**Diagram: Complete model hierarchy**

```mermaid
classDiagram
    class BaseModel {
        <<Pydantic>>
    }

    class DecompiledFunction {
        +name: str
        +code: str
        +callees: list[str]
    }
    BaseModel <|-- DecompiledFunction

    class ProgramInfo {
        +name: str
        +metadata: dict
        +code_indexed: bool
    }
    BaseModel <|-- ProgramInfo

    class CodeSearchResults {
        +results: list[CodeSearchResult]
        +literal_total: int
        +semantic_total: int
    }
    BaseModel <|-- CodeSearchResults

    class SymbolInfo {
        +name: str
        +is_thunk: bool
        +refcount: int
    }
    BaseModel <|-- SymbolInfo

    class CallGraphResult {
        +graph: str
        +mermaid_url: str
    }
    BaseModel <|-- CallGraphResult
```

Sources: [src/pyghidra_mcp/models.py:1-230]()

---

## Tool-to-Model Mapping

**Diagram: MCP tool names mapped to return model classes**

```mermaid
flowchart LR
    subgraph "mcp_tools.py"
        T1["decompile_function"]
        T2["search_code"]
        T3["gen_callgraph"]
        T4["search_symbols_by_name"]
        T5["search_strings"]
        T6["list_exports"]
        T7["list_imports"]
        T8["list_cross_references"]
        T9["list_project_binaries"]
        T10["list_project_binary_metadata"]
        T11["read_bytes"]
    end

    subgraph "models.py"
        M1["DecompiledFunction"]
        M2["CodeSearchResults"]
        M3["CallGraphResult"]
        M4["SymbolSearchResults"]
        M5["StringSearchResults"]
        M6["ExportInfos"]
        M7["ImportInfos"]
        M8["CrossReferenceInfos"]
        M9["ProgramBasicInfos"]
        M10["ProgramInfos"]
        M13["BytesReadResult"]
    end

    T1 --> M1
    T2 --> M2
    T3 --> M3
    T4 --> M4
    T5 --> M5
    T6 --> M6
    T7 --> M7
    T8 --> M8
    T9 --> M9
    T10 --> M10
    T11 --> M13
```

Sources: [src/pyghidra_mcp/models.py:1-230]()

---

## Wire Serialization

Models are transmitted as JSON text in MCP tool responses. The standard round-trip is:

1. **Server** instantiates the appropriate model and calls `model.model_dump_json()`.
2. The JSON string is placed in the `content[0].text` field of the MCP tool result.
3. **Client** reads `response.content[0].text` and calls `ModelClass.model_validate_json(text)`.

Because all models use Pydantic's `BaseModel`, field validation is automatic on deserialization. Optional fields (`str | None`) default to `None` when absent from the JSON payload.

Sources: [tests/unit/test_models.py:25-234](), [src/pyghidra_mcp/models.py:1-230]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [tests/integration/test_sse_client.py](tests/integration/test_sse_client.py)
- [tests/integration/test_streamable_client.py](tests/integration/test_streamable_client.py)

</details>



This document explains the three transport protocols supported by `pyghidra-mcp` (`stdio`, `streamable-http`, and `sse`), their configuration, use cases, and how the `FastMCP` framework provides unified handling across all transports.

## Transport Protocol Overview

`pyghidra-mcp` supports three transport protocols defined by the Model Context Protocol specification. Each transport serves different deployment scenarios while exposing the same MCP tools through a unified `FastMCP` interface.

**Supported Transports**

| Transport | Protocol | Endpoint | Primary Use Case | Status |
|-----------|----------|----------|------------------|--------|
| `stdio` | Standard I/O streams | N/A | Local CLI tools, Claude Desktop | Production |
| `streamable-http` | HTTP POST with streaming | `/mcp` | Web clients, MCPO proxy, OpenWeb-UI | Production |
| `sse` | Server-Sent Events | `/sse` | Legacy web clients | Legacy |

**Transport Architecture**

```mermaid
graph TB
    subgraph Clients["Client Types"]
        ClaudeDesktop["Claude Desktop<br/>(stdio)"]
        MCPO["MCPO Proxy<br/>(streamable-http)"]
        CustomCLI["Custom CLI Tool<br/>(stdio)"]
        WebClient["Web Client<br/>(sse - legacy)"]
    end
    
    subgraph CLI["server.py run_mcp_server"]
        TransportSelect["run_mcp_server()<br/>[src/pyghidra_mcp/server.py:198-209]"]
    end
    
    subgraph FastMCP["FastMCP Server Layer"]
        MCPRun["mcp.run()<br/>[src/pyghidra_mcp/server.py:200-207]"]
        StdioHandler["stdio Handler<br/>stdin/stdout"]
        HTTPHandler["streamable-http Handler<br/>:8000/mcp"]
        SSEHandler["sse Handler<br/>:8000/sse"]
    end
    
    subgraph Tools["MCP Tools Layer"]
        ToolRouter["FastMCP Tool Router<br/>[src/pyghidra_mcp/server.py:47-66]"]
        PyGhidraCtx["mcp._pyghidra_context<br/>[src/pyghidra_mcp/server.py:175]"]
    end
    
    ClaudeDesktop -->|"MCP Protocol"| StdioHandler
    MCPO -->|"HTTP POST"| HTTPHandler
    CustomCLI -->|"stdin/stdout"| StdioHandler
    WebClient -->|"SSE stream"| SSEHandler
    
    TransportSelect -->|"calls"| MCPRun
    
    MCPRun -->|"activates"| StdioHandler
    MCPRun -->|"activates"| HTTPHandler
    MCPRun -->|"activates"| SSEHandler
    
    StdioHandler --> ToolRouter
    HTTPHandler --> ToolRouter
    SSEHandler --> ToolRouter
    
    ToolRouter --> PyGhidraCtx
```

**Sources:** [src/pyghidra_mcp/server.py:47-66](), [src/pyghidra_mcp/server.py:175-175](), [src/pyghidra_mcp/server.py:198-209]()

## stdio Transport

The `stdio` transport uses standard input and output streams for bidirectional communication. This is the default transport mode and recommended for local integrations where the server is spawned as a child process.

**Configuration**

The server reads JSON-RPC messages from `stdin` and writes responses to `stdout`. The `run_mcp_server` function calls `mcp.run(transport="stdio")` [src/pyghidra_mcp/server.py:200-200](). Logging is explicitly directed to `sys.stderr` to avoid corrupting the transport stream on `stdout` [src/pyghidra_mcp/server.py:24-28]().

**CLI Usage**

```bash
# Explicit stdio mode
pyghidra-mcp --transport stdio /path/to/binary
```

**Use Cases**
1. **Claude Desktop Integration**: Claude spawns the server as a subprocess.
2. **Local Scripting**: Scripts that need synchronous, process-based communication.

**Testing Example**
Integration tests demonstrate this pattern by launching the server and communicating via `mcp.client.stdio.stdio_client`.

**Sources:** [src/pyghidra_mcp/server.py:24-28](), [src/pyghidra_mcp/server.py:199-200]()

## streamable-http Transport

The `streamable-http` transport provides HTTP-based communication with streaming capabilities. This is the recommended transport for web-based integrations and containerized deployments.

**Configuration**

The server exposes a single HTTP endpoint at `/mcp`. The `run_mcp_server` function invokes `mcp.run(transport="streamable-http")` [src/pyghidra_mcp/server.py:201-202](). It uses the `--host` and `--port` CLI arguments (defaulting to `127.0.0.1:8000`) for binding.

**CLI Usage**

```bash
# Start HTTP server
pyghidra-mcp --transport streamable-http --host 0.0.0.0 --port 8000 /path/to/binary
```

**Testing Example**

The smoke test in `test_streamable_client.py` uses `streamable_http_client` to connect to the `{base_url}/mcp` endpoint [tests/integration/test_streamable_client.py:86-90](). It validates that tools like `decompile_function` return valid JSON content [tests/integration/test_streamable_client.py:96-105]().

**streamable-http Request Flow**

```mermaid
sequenceDiagram
    participant Client as "mcp.client.streamable_http"
    participant Endpoint as "HTTP POST /mcp"
    participant FastMCP as "FastMCP.run()"
    participant Tool as "mcp_tools.decompile_function"
    participant Context as "PyGhidraContext"
    
    Client->>Endpoint: "JSON-RPC Tool Call"
    Endpoint->>FastMCP: "Dispatch"
    FastMCP->>Tool: "Execute tool handler"
    Tool->>Context: "Access Ghidra/ChromaDB"
    Context-->>Tool: "Result Data"
    Tool-->>FastMCP: "Pydantic Model"
    FastMCP-->>Endpoint: "Serialize"
    Endpoint-->>Client: "HTTP 200 + Body"
```

**Sources:** [src/pyghidra_mcp/server.py:201-202](), [tests/integration/test_streamable_client.py:86-105]()

## sse Transport (Legacy)

The `sse` (Server-Sent Events) transport is maintained for backwards compatibility with older MCP clients. The community generally recommends `streamable-http` as a more robust replacement.

**Configuration**

The server binds to the `/sse` endpoint. The `run_mcp_server` function invokes `mcp.run(transport="sse")` [src/pyghidra_mcp/server.py:203-207]().

**CLI Usage**

```bash
pyghidra-mcp --transport sse --port 8000 /path/to/binary
```

**Testing Example**

`test_sse_client.py` demonstrates connectivity using `mcp.client.sse.sse_client` pointing to the `/sse` suffix [tests/integration/test_sse_client.py:86-87](). It performs a tool call to `decompile_function` and asserts that the returned `DecompiledFunction` model is fully populated [tests/integration/test_sse_client.py:96-105]().

**Sources:** [src/pyghidra_mcp/server.py:203-207](), [tests/integration/test_sse_client.py:86-105]()

## Transport Initialization Logic

The transport layer is initialized in `server.py` after the `PyGhidraContext` is created. The server handles tool registration via `register_common_tools` [src/pyghidra_mcp/server.py:47-66]() and, if applicable, `register_gui_tools` [src/pyghidra_mcp/server.py:68-72]().

**Data Flow during Initialization**

```mermaid
flowchart TD
    Start["CLI Entry Point"] --> InitPyGhidra["pyghidra.start(False)<br/>[src/pyghidra_mcp/server.py:110]"]
    InitPyGhidra --> CreateCtx["PyGhidraContext Instance<br/>[src/pyghidra_mcp/server.py:114]"]
    CreateCtx --> RegTools["register_common_tools(mcp)<br/>[src/pyghidra_mcp/server.py:75]"]
    RegTools --> AttachCtx["mcp._pyghidra_context = context<br/>[src/pyghidra_mcp/server.py:175]"]
    AttachCtx --> RunServer["run_mcp_server(mcp, transport)<br/>[src/pyghidra_mcp/server.py:198]"]
```

**Sources:** [src/pyghidra_mcp/server.py:75-75](), [src/pyghidra_mcp/server.py:110-110](), [src/pyghidra_mcp/server.py:114-114](), [src/pyghidra_mcp/server.py:175-175](), [src/pyghidra_mcp/server.py:198-198]()

## Integration Test Patterns

The codebase includes integration tests for each transport to ensure stability.

1.  **SSE Test**: `tests/integration/test_sse_client.py` launches a subprocess server with `--transport sse` and uses a `wait_for_server` helper to poll the `/sse` endpoint [tests/integration/test_sse_client.py:34-68]().
2.  **Streamable-HTTP Test**: `tests/integration/test_streamable_client.py` follows a similar pattern, polling `{base_url}/mcp` [tests/integration/test_streamable_client.py:34-67](). It specifically checks for a `406` status code during polling as a readiness indicator for the streamable endpoint [tests/integration/test_streamable_client.py:62-63]().
3.  **Concurrency**: The `streamable-http` transport is also used in concurrent tests (e.g., `test_concurrent_streamable_client.py`) to verify that the server handles multiple overlapping tool requests without corruption.

**Sources:** [tests/integration/test_sse_client.py:34-68](), [tests/integration/test_streamable_client.py:34-67](), [tests/integration/test_streamable_client.py:62-63]()

---

# Page: Threading and Concurrency

# Threading and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/context.py](src/pyghidra_mcp/context.py)
- [src/pyghidra_mcp/decompiler_pool.py](src/pyghidra_mcp/decompiler_pool.py)
- [src/pyghidra_mcp/indexing_mixin.py](src/pyghidra_mcp/indexing_mixin.py)
- [tests/integration/test_concurrent_streamable_client.py](tests/integration/test_concurrent_streamable_client.py)

</details>



## Purpose and Scope

This page documents the threading and concurrency architecture of `pyghidra-mcp`. The system employs a multi-threaded design with three distinct thread pools to maximize analysis throughput while respecting Ghidra's threading constraints and managing background indexing for semantic search. This page covers the analysis executor, import executor, ChromaDB indexing strategy, request handling model, and thread safety considerations.

For information about the server initialization process that creates these thread pools, see [Core Components](2.1). For details about how concurrent client connections are tested, see [Concurrent Client Testing](5.4).

---

## Threading Architecture Overview

The system uses three separate threading contexts with different concurrency characteristics:

```mermaid
graph TB
    subgraph MainThread["Main Thread (server.py)"]
        Init["PyGhidraContext.__init__"]
        ServerStart["mcp.run()"]
    end
    
    subgraph AnalysisPool["Analysis Thread Pool (self.executor)"]
        MaxWorkers["ThreadPoolExecutor<br/>max_workers=CPU_COUNT"]
        AnalyzeTask1["analyze_program(prog1)"]
        AnalyzeTask2["analyze_program(prog2)"]
        AnalyzeTaskN["analyze_program(progN)"]
        AsCompleted["concurrent.futures.as_completed"]
    end
    
    subgraph ImportPool["Import Thread Pool (self.import_executor)"]
        SingleWorker["ThreadPoolExecutor<br/>max_workers=1"]
        ImportTask["import_binary()"]
        ImportCallback["_import_callback"]
    end
    
    subgraph IndexingPool["Indexing Thread Pool (self.index_executor)"]
        IndexWorker["ThreadPoolExecutor<br/>max_workers=1"]
        IndexTask["_index_program()"]
        ChromaIngest["_init_chroma_code_collection_for_program"]
    end
    
    subgraph RequestHandling["Request Handling"]
        FastMCP["FastMCP Server Thread"]
        ToolCall["Synchronous tool execution"]
        ContextAccess["Access _pyghidra_context"]
    end
    
    Init --> MaxWorkers
    Init --> SingleWorker
    Init --> IndexWorker
    
    MaxWorkers --> AnalyzeTask1
    MaxWorkers --> AnalyzeTask2
    MaxWorkers --> AnalyzeTaskN
    
    AnalyzeTask1 --> AsCompleted
    AnalyzeTask2 --> AsCompleted
    AnalyzeTaskN --> AsCompleted
    
    SingleWorker --> ImportTask
    ImportTask --> ImportCallback
    
    IndexWorker --> IndexTask
    IndexTask --> ChromaIngest
    
    ServerStart --> FastMCP
    FastMCP --> ToolCall
    ToolCall --> ContextAccess
```

**Sources:** [src/pyghidra_mcp/context.py:127-142](), [src/pyghidra_mcp/indexing_mixin.py:20-31](), [src/pyghidra_mcp/context.py:645-673]()

The architecture separates concerns into three distinct thread pools managed by `PyGhidraContext`:

| Thread Pool | max_workers | Purpose | Thread Safety Notes |
|-------------|-------------|---------|---------------------|
| `self.executor` | CPU count | Parallel binary analysis | Each task operates on separate Program objects [src/pyghidra_mcp/context.py:135-139]() |
| `self.import_executor` | 1 | Serialized binary imports | Ghidra project import is not thread-safe [src/pyghidra_mcp/context.py:140-142]() |
| `self.index_executor` | 1 | Background Vector indexing | Managed by `IndexingMixin` to prevent ChromaDB lock contention [src/pyghidra_mcp/indexing_mixin.py:26-28]() |

---

## Analysis Thread Pool

The analysis thread pool is the primary concurrency mechanism, enabling parallel analysis of multiple binaries.

### Executor Creation
The analysis executor is created during `PyGhidraContext.__init__`. The worker count is resolved from `multiprocessing.cpu_count()` unless `max_workers` is explicitly provided. When `--no-threaded` is set, `self.max_workers` is forced to `1` and `self.executor` is set to `None`, causing all operations to fall back to sequential execution in the main thread [src/pyghidra_mcp/context.py:127-142]().

### Parallel Analysis Workflow
Inside `_analyze_project`, all domain files are submitted to `self.executor` as a set of futures, then drained with `concurrent.futures.as_completed()`. Progress is logged after each future resolves [src/pyghidra_mcp/context.py:691-713]().

Each `analyze_program()` task performs:
1. GDT archive application [src/pyghidra_mcp/context.py:756-764]()
2. Symbol server configuration and PDB loading [src/pyghidra_mcp/context.py:766-784]()
3. Comprehensive Ghidra analysis via `flat_api.analyzeAll()` [src/pyghidra_mcp/context.py:808-811]()
4. Setting `ghidra_analysis_complete = True` [src/pyghidra_mcp/context.py:839]()

### Wait-for-Analysis Mode
The `--wait-for-analysis` flag controls whether server startup blocks until all analysis completes. When `self.wait_for_analysis` is `True`, `analyze_project` calls `future.result()` to block before returning. When `False` (default), the future is returned immediately and analysis continues in the background [src/pyghidra_mcp/context.py:661-668]().

---

## Serialized Import Executor

Binary imports must be serialized because Ghidra's project import mechanism is not thread-safe.

### Single-Worker Design
`self.import_executor` is always constructed with `max_workers=1`. This enforces sequential execution and prevents concurrent calls to `project.importProgram()`. When `--no-threaded` is set, `self.import_executor` is `None` and imports fall back to synchronous execution [src/pyghidra_mcp/context.py:139-142]().

### Background Import Flow
`import_binary_backgrounded` submits `import_binary` (with `analyze=True`) to `self.import_executor` and attaches `_import_callback` to the resulting future [src/pyghidra_mcp/context.py:437-452]().

### Error Handling Callback
`_import_callback` is registered via `future.add_done_callback`. It calls `future.result()` to surface any exception from the background thread and logs it at `ERROR` level [src/pyghidra_mcp/context.py:426-435]().

---

## Background Indexing Strategy

`PyGhidraContext` inherits from `IndexingMixin` to handle the asynchronous creation of ChromaDB collections for semantic search.

```mermaid
graph TB
    subgraph IndexingMixin["IndexingMixin (indexing_mixin.py)"]
        Schedule["schedule_indexing(binary_name)"]
        CheckState["Check program_info.analysis_complete"]
        SubmitIndex["index_executor.submit(_index_program)"]
        DoneCallback["_index_done_callback"]
    end
    
    subgraph IndexProcess["_index_program()"]
        InitChroma["_init_chroma_code_collection_for_program"]
        InitStrings["_init_strings_for_program"]
    end
    
    subgraph DecompilerPool["DecompilerPool (decompiler_pool.py)"]
        Acquire["acquire()"]
        Queue["LifoQueue[DecompInterface]"]
        Factory["DecompInterface factory"]
    end

    Schedule --> CheckState
    CheckState -->|True| SubmitIndex
    SubmitIndex --> IndexProcess
    IndexProcess --> Acquire
    Acquire --> Queue
    Queue --> Factory
```

**Sources:** [src/pyghidra_mcp/indexing_mixin.py:39-76](), [src/pyghidra_mcp/indexing_mixin.py:151-161](), [src/pyghidra_mcp/decompiler_pool.py:11-47]()

### Indexing Lifecycle
1. **Trigger**: Indexing is triggered by `schedule_startup_indexing` or lazily when a tool is called [src/pyghidra_mcp/indexing_mixin.py:78-94]().
2. **Pre-requisite**: Indexing only starts if `program_info.analysis_complete` is `True` [src/pyghidra_mcp/indexing_mixin.py:48-49]().
3. **Execution**: The `index_executor` runs `_index_program`, which decompiles all functions and ingests them into ChromaDB [src/pyghidra_mcp/indexing_mixin.py:95-144]().
4. **Decompiler Management**: To handle concurrent decompilation safely, `GhidraTools` uses a `DecompilerPool`. This pool maintains a `LifoQueue` of `DecompInterface` objects, ensuring that decompiler instances are reused and properly disposed [src/pyghidra_mcp/decompiler_pool.py:11-20](), [src/pyghidra_mcp/decompiler_pool.py:41-47]().

---

## Request Handling and Thread Safety

### FastMCP Concurrent Tool Calls
The FastMCP server safely handles concurrent tool calls from multiple clients by relying on the thread-safe nature of the `PyGhidraContext` state once programs are loaded.

**Sources:** [tests/integration/test_concurrent_streamable_client.py:147-190]()

### Program Access Safety
The `_analysis_bundle_host_lock` (an `RLock`) is used to protect sensitive operations during context setup [src/pyghidra_mcp/context.py:61](). Most tool operations are read-only against the Ghidra `Program` object or use the `DecompilerPool` to ensure thread-local decompiler state [src/pyghidra_mcp/decompiler_pool.py:41-47]().

### Analysis Completion Gate
Tool handlers check `program_info.analysis_complete` before execution. If analysis is still running in the background, a `RuntimeError` is raised, preventing tools from returning partial or inconsistent results [src/pyghidra_mcp/context.py:471-484]().

| CLI Option | Impact on Concurrency |
|------------|-----------------------|
| `--threaded` | Enables `executor`, `import_executor`, and `index_executor` [src/pyghidra_mcp/context.py:135-142]() |
| `--no-threaded` | Forces `max_workers=1`, disables executors (None), runs all tasks on main thread [src/pyghidra_mcp/context.py:131-134]() |
| `--max-workers` | Sets the size of the analysis `self.executor` [src/pyghidra_mcp/context.py:129-130]() |
| `--wait-for-analysis` | Blocks the main thread until the initial analysis future completes [src/pyghidra_mcp/context.py:661-668]() |

**Sources:** [src/pyghidra_mcp/context.py:63-79](), [src/pyghidra_mcp/context.py:127-143]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the prerequisites, installation steps, and first-run workflow needed to get a working `pyghidra-mcp` server. It is scoped to getting the server running locally with a binary. For detailed configuration flags, see [Configuration Reference](#7). For transport-specific client code patterns, see [Client Integration Patterns](#3.3). For the companion CLI client, see [CLI Client](#3.4).

---

## Prerequisites

Before installing `pyghidra-mcp`, confirm the following are available in your environment:

| Requirement | Details |
|---|---|
| **Python** | 3.10, 3.11, 3.12, or 3.13 |
| **Ghidra** | Any supported release; must be installed on disk |
| **`GHIDRA_INSTALL_DIR`** | Environment variable pointing to the Ghidra installation root |
| **`uv`** (recommended) | For `uvx`-based zero-install execution |

The `GHIDRA_INSTALL_DIR` variable is required by `pyghidra` (the JVM bridge) to locate Ghidra at startup.

```bash
# Linux / macOS
export GHIDRA_INSTALL_DIR="/path/to/ghidra_12.0_PUBLIC"

# Windows PowerShell
[System.Environment]::SetEnvironmentVariable('GHIDRA_INSTALL_DIR','C:\ghidra_12.0_PUBLIC')
```

Sources: [README.md:288-295](), [pyproject.toml:6-14]()

---

## Installation

Two primary installation paths are supported.

### Option A: `uvx` (zero-install, recommended)

`uvx` runs the package directly from PyPI without permanently installing it into an environment. This is the simplest path for first use.

```bash
uvx pyghidra-mcp
```

### Option B: `pip`

Install into an active virtual environment:

```bash
pip install pyghidra-mcp
```

### Dependencies

The package pulls in the following core dependencies (declared in [pyproject.toml:7-14]()):

| Package | Role |
|---|---|
| `pyghidra` | Bridges the Ghidra JVM to Python via `jpype` |
| `mcp[cli]` | FastMCP server and transport infrastructure |
| `chromadb` | Vector store for semantic code search |
| `ghidrecomp` | Ghidra decompilation utilities |
| `click` / `click-option-group` | CLI argument parsing |

Sources: [pyproject.toml:1-14](), [README.md:387-388]()

---

## First Run

The entry point registered by `pyproject.toml` is `pyghidra_mcp.server:main`, exposed as the `pyghidra-mcp` command [pyproject.toml:78-79]().

The minimal invocation starts the server in `stdio` mode with no binary pre-loaded:

```bash
uvx pyghidra-mcp
```

To pre-load and analyze a binary at startup, pass a path as a positional argument:

```bash
uvx pyghidra-mcp /bin/ls
```

To use the HTTP transport instead of `stdio` (required for the CLI client and browser-based agents):

```bash
uvx pyghidra-mcp --transport streamable-http /bin/ls
```

> **Note:** In `stdio` mode the process appears to hang with no output — this is expected. The server is reading MCP messages from stdin and writing responses to stdout.

Sources: [README.md:146-158](), [README.md:481-515]()

---

## What Happens at Startup

The following diagram maps the startup sequence to the code components that execute it.

**Diagram: Startup sequence and code components**

```mermaid
sequenceDiagram
    participant CLI as "pyghidra-mcp (CLI)"
    participant server as "server.py:main()"
    participant ctx as "context.py:PyGhidraContext"
    participant pyghidra as "pyghidra (JVM bridge)"
    participant ghidra as "Ghidra Headless"
    participant chroma as "chromadb (vector store)"

    CLI->>server: "parse argv (click)"
    server->>ctx: "construct PyGhidraContext"
    ctx->>pyghidra: "start JVM via pyghidra.start()"
    pyghidra->>ghidra: "launch headless Ghidra"
    ghidra-->>ctx: "JVM ready"
    ctx->>ghidra: "open / create Ghidra project"
    ctx->>ghidra: "import + analyze input_paths (threaded)"
    ctx->>chroma: "populate ChromaDB collection"
    ctx-->>server: "context ready"
    server->>server: "FastMCP.run(transport)"
```

Sources: [README.md:41-88](), [README.md:391-438]()

---

## Transport Selection

`pyghidra-mcp` supports three MCP transports. The choice affects how clients connect. For full details, see [Transport Layer](#2.3).

| Transport flag | Default endpoint | Use case |
|---|---|---|
| `stdio` (default) | stdin / stdout | Local agents, Claude Desktop, CI pipelines |
| `streamable-http` | `127.0.0.1:8000/mcp` | Shared HTTP service, CLI client, MCPO |
| `sse` (legacy) | `127.0.0.1:8000/sse` | Backwards compatibility only |

```bash
# stdio (default)
pyghidra-mcp /bin/ls

# Streamable HTTP
pyghidra-mcp -t streamable-http /bin/ls

# SSE (legacy)
pyghidra-mcp -t sse /bin/ls
```

Sources: [README.md:391-438](), [README.md:481-544]()

---

## Project Directory Structure

Every invocation creates or opens a **Ghidra project** on disk. By default, projects land in `./pyghidra_mcp_projects/`. `pyghidra-mcp` adds its own artifact subdirectory alongside the standard Ghidra `.gpr` / `.rep` files.

**Diagram: Project directory layout**

```mermaid
graph TD
    root["pyghidra_mcp_projects/"]
    gpr["my_project.gpr (Ghidra project file)"]
    rep["my_project.rep/ (Ghidra data store)"]
    artifacts["my_project-pyghidra-mcp/"]
    chroma["chromadb/ (vector embeddings)"]
    gzfs["gzfs/ (compressed function stores)"]

    root --> gpr
    root --> rep
    root --> artifacts
    artifacts --> chroma
    artifacts --> gzfs
```

Override the location and name with `--project-path` and `--project-name`:

```bash
pyghidra-mcp --project-path ~/analysis/my_study --project-name malware_analysis /bin/ls
```

To open an **existing** Ghidra project, pass the `.gpr` file directly:

```bash
pyghidra-mcp --project-path ~/existing/my_research.gpr
```

Sources: [README.md:200-267](), [README.md:403-412]()

---

## Docker

A pre-built container image is published to `ghcr.io/clearbluejar/pyghidra-mcp`. The container defaults to SSE transport; pass `-t stdio` and `-i` to use stdio mode.

```bash
# SSE (default in container, expose port)
docker run -p 8000:8000 ghcr.io/clearbluejar/pyghidra-mcp

# stdio mode
docker run -i --rm ghcr.io/clearbluejar/pyghidra-mcp -t stdio

# Mount a local binary directory
docker run -i --rm \
  -v "$(pwd)/binaries:/binaries" \
  ghcr.io/clearbluejar/pyghidra-mcp /binaries/*
```

Sources: [README.md:154-158](), [README.md:440-454](), [README.md:494-501]()

---

## Claude Desktop Integration

To connect Claude Desktop as an MCP client, add the following block to `claude_desktop_config.json`:

```json
{
    "mcpServers": {
        "pyghidra-mcp": {
            "command": "uvx",
            "args": [
                "--from",
                "git+https://github.com/clearbluejar/pyghidra-mcp",
                "pyghidra-mcp",
                "--project-path",
                "/tmp/pyghidra",
                "/bin/ls"
            ],
            "env": {
                "GHIDRA_INSTALL_DIR": "/path/to/ghidra/ghidra_12.0_PUBLIC"
            }
        }
    }
}
```

Sources: [README.md:551-574]()

---

## Quick Reference: Common Startup Patterns

**Diagram: CLI flags mapped to server.py entry point**

```mermaid
graph LR
    subgraph "CLI Flags (click)"
        f1["--transport stdio|streamable-http|sse"]
        f2["--project-path PATH"]
        f3["--project-name TEXT"]
        f4["--port INTEGER (default 8000)"]
        f5["--threaded / --no-threaded"]
        f6["--wait-for-analysis"]
        f7["INPUT_PATHS (positional)"]
    end

    subgraph "server.py:main()"
        main["main()"]
    end

    subgraph "context.py:PyGhidraContext"
        ctx["PyGhidraContext.__init__()"]
    end

    f1 --> main
    f2 --> main
    f3 --> main
    f4 --> main
    f5 --> main
    f6 --> main
    f7 --> main

    main --> ctx
```

| Goal | Command |
|---|---|
| Quickest start | `uvx pyghidra-mcp` |
| Analyze a binary (stdio) | `uvx pyghidra-mcp /bin/ls` |
| HTTP server mode | `uvx pyghidra-mcp -t streamable-http /bin/ls` |
| Custom project location | `uvx pyghidra-mcp --project-path ~/projects/rev --project-name my_rev /bin/ls` |
| Open existing project | `uvx pyghidra-mcp --project-path ~/projects/my_rev.gpr` |
| Block until analysis done | `uvx pyghidra-mcp --wait-for-analysis /bin/ls` |
| Multiple binaries | `uvx pyghidra-mcp /bin/ls /bin/cat /usr/bin/file` |

Sources: [README.md:391-438](), [pyproject.toml:78-79]()

---

## Next Steps

- [Installation](#3.1) — Detailed dependency setup, devcontainer, and `GHIDRA_INSTALL_DIR` configuration.
- [Basic Usage](#3.2) — Project management commands (`--list-project-binaries`, `--delete-project-binary`), switching transports, and multi-binary workflows.
- [Client Integration Patterns](#3.3) — Show how to write MCP clients that connect to pyghidra-mcp using stdio_client, streamablehttp_client, and sse_client.
- [CLI Client](#3.4) — The `pyghidra-mcp-cli` companion package for interactive HTTP-based access without per-command Ghidra startup overhead.
- [API Reference](#4) — All 13 MCP tools and their parameters.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/pyghidra_mcp/__main__.py](src/pyghidra_mcp/__main__.py)
- [src/pyghidra_mcp/py.typed](src/pyghidra_mcp/py.typed)
- [uv.lock](uv.lock)

</details>



This page covers step-by-step installation of `pyghidra-mcp`: prerequisites, environment configuration, package installation methods, dependency details, and the optional devcontainer setup. For information on running the server after installation, see [Basic Usage](). For the companion CLI client installation, see [CLI Client]().

---

## Prerequisites

| Requirement | Minimum Version | Notes |
|---|---|---|
| Python | 3.10 | 3.10, 3.11, 3.12, and 3.13 are tested |
| Ghidra | 11.x+ | Must be downloaded and extracted separately |
| Java | JDK 17+ | Required by Ghidra; typically bundled with it |
| `uv` (recommended) | any | Used for isolated tool execution via `uvx` |

Ghidra is not a Python package and must be installed manually from the [NSA Ghidra releases page](). After extraction, note the path to the Ghidra root directory — it will be needed in the next step.

Sources: [pyproject.toml:6-7](), [pyproject.toml:31-35](), [README.md:286-295]()

---

## Setting `GHIDRA_INSTALL_DIR`

`pyghidra` (the JVM bridge library) requires the `GHIDRA_INSTALL_DIR` environment variable to locate the Ghidra installation at startup. This must be set before running `pyghidra-mcp`.

**Linux / macOS:**
```bash
export GHIDRA_INSTALL_DIR="/path/to/ghidra_12.0_PUBLIC"
```

**Windows PowerShell:**
```powershell
[System.Environment]::SetEnvironmentVariable('GHIDRA_INSTALL_DIR','C:\ghidra_12.0_PUBLIC')
```

This variable is consumed by `pyghidra` during JVM initialization. Without it, the server will fail to start with a missing Ghidra installation error.

Sources: [README.md:286-295]()

---

## Installation Methods

### Method 1: `uvx` (Recommended — No install required)

`uvx` runs the package in an isolated environment without a permanent installation. This is the simplest approach for most users.

```bash
uvx pyghidra-mcp
```

To pin a specific version:
```bash
uvx pyghidra-mcp==0.2.2
```

To install from source:
```bash
uvx --from git+https://github.com/clearbluejar/pyghidra-mcp pyghidra-mcp
```

### Method 2: `pip`

```bash
pip install pyghidra-mcp
```

### Method 3: Docker

A pre-built container is available at `ghcr.io/clearbluejar/pyghidra-mcp`. The container bundles Ghidra, so `GHIDRA_INSTALL_DIR` does not need to be set manually.

```bash
# stdio transport (interactive mode required)
docker run -i --rm ghcr.io/clearbluejar/pyghidra-mcp -t stdio

# SSE/HTTP transport (default in the container)
docker run -p 8000:8000 ghcr.io/clearbluejar/pyghidra-mcp
```

Sources: [README.md:146-158](), [README.md:494-545](), [pyproject.toml:2-3]()

---

## Package Dependencies

The following runtime dependencies are declared in `pyproject.toml`:

| Package | Min Version | Role |
|---|---|---|
| `pyghidra` | 2.2.1 | Python-to-Ghidra JVM bridge via JPype |
| `mcp[cli]` | 1.26.0 | FastMCP server framework and MCP protocol implementation |
| `chromadb` | 1.3.5 | Vector database for semantic code search embeddings |
| `ghidrecomp` | 0.5.8 | Ghidra decompilation output utilities |
| `click` | 8.2.1 | CLI argument parsing |
| `click-option-group` | 0.5.9 | Grouped CLI options (`--transport`, `--project-path`, etc.) |

The dependency graph below shows how these packages connect to the core server entry point:

**Dependency flow from entry point to external libraries**

```mermaid
graph TD
    EP["pyghidra_mcp.server:main"]
    SV["server.py (FastMCP)"]
    CTX["context.py (PyGhidraContext)"]
    TL["tools.py (GhidraTools)"]
    MT["mcp_tools.py"]

    EP --> SV
    SV --> CTX
    SV --> MT
    MT --> TL
    CTX --> TL

    PG["pyghidra (>=2.2.1)"]
    MCP["mcp[cli] (>=1.26.0)"]
    CDB["chromadb (>=1.3.5)"]
    GRC["ghidrecomp (>=0.5.8)"]
    CLK["click (>=8.2.1)"]

    SV --> MCP
    CTX --> PG
    CTX --> CDB
    TL --> PG
    TL --> GRC
    EP --> CLK
```

Sources: [pyproject.toml:7-14](), [pyproject.toml:78-79]()

---

## What Each Dependency Does

**`pyghidra`** initializes the Ghidra JVM via JPype and provides the Python API surface for interacting with `ghidra.program.model.listing.Program` and `ghidra.program.flatapi.FlatProgramAPI`. The `PyGhidraContext` class in `context.py` uses `pyghidra` to open and analyze binary programs.

**`mcp[cli]`** provides the `FastMCP` server class and the MCP wire protocol. The `server.py` file imports `FastMCP` from this package and registers all tools via `mcp_tools.py`.

**`chromadb`** stores vector embeddings of decompiled functions, enabling semantic similarity search. `PyGhidraContext` in `context.py` manages the ChromaDB collection under the project's `chromadb/` subdirectory.

**`ghidrecomp`** provides decompilation output formatting used in `tools.py`.

**`click`** and **`click-option-group`** power the `main()` function entry point defined in `pyproject.toml` as `pyghidra-mcp = "pyghidra_mcp.server:main"`.

Sources: [pyproject.toml:7-14](), [pyproject.toml:78-79](), [README.md:17-18]()

---

## Devcontainer Setup (Optional)

The repository includes a fully pre-configured VS Code devcontainer that bundles Ghidra, Python 3.13, and all toolchain dependencies. This is the recommended setup for contributors or users who want a reproducible environment.

**How the devcontainer works:**

```mermaid
sequenceDiagram
    participant VS["VS Code"]
    participant DC[".devcontainer/devcontainer.json"]
    participant IMG["ghcr.io/clearbluejar/ghidra-python:12.0ghidra3.13python-bookworm"]
    participant PS[".devcontainer/post-create.sh"]

    VS->>DC: "Open in Container"
    DC->>IMG: "Pull base image"
    IMG-->>VS: "Container started"
    VS->>PS: "Run postCreateCommand"
    PS->>PS: "python3 -m venv .venv"
    PS->>PS: "pip install uv"
    PS->>PS: "pip install -e .[dev]"
    PS->>PS: "buildNatives (aarch64 only)"
```

The base image contains a Ghidra installation with `GHIDRA_INSTALL_DIR` set. The `post-create.sh` script handles:

1. Creating a local virtual environment at `.venv` [.devcontainer/post-create.sh:2]()
2. Installing the package in editable mode with dev extras: `pip install -e ".[dev]"` [.devcontainer/post-create.sh:12]()
3. On `aarch64` hosts, building the Ghidra native binaries required for headless operation [.devcontainer/post-create.sh:15-25]()

**aarch64 native build step** [.devcontainer/post-create.sh:15-25]():

Ghidra ships pre-compiled native binaries only for x86-64. On ARM64 (e.g., Apple Silicon via Rosetta or native ARM Linux), the devcontainer automatically invokes `$GHIDRA_INSTALL_DIR/support/buildNatives` or the Gradle equivalent for Ghidra 11.2+.

### Dev Dependencies

When installed via `pip install -e ".[dev]"`, the following additional packages are available:

| Package | Purpose |
|---|---|
| `pytest` + `pytest-asyncio` | Unit and integration test runner |
| `ruff` | Linting and formatting |
| `pyright` | Static type checking |
| `pre-commit` | Git hook pipeline |
| `ghidra-stubs` | Type stubs for Ghidra Java API |
| `mcp[cli]` >= 1.26.0 | MCP version for dev |
| `aiohttp` | HTTP client for integration tests |

Sources: [.devcontainer/devcontainer.json:6](), [.devcontainer/post-create.sh:1-29](), [pyproject.toml:43-58]()

---

## Verifying the Installation

After setting `GHIDRA_INSTALL_DIR`, confirm the installation works:

```bash
uvx pyghidra-mcp --version
```

Or, check available options:

```bash
uvx pyghidra-mcp --help
```

A successful run will print the version string and CLI usage. If Ghidra is not found, an error from `pyghidra` will appear before the server starts.

Sources: [README.md:390-438]()

---

## Integration with Claude Desktop

To configure `pyghidra-mcp` as an MCP server in Claude Desktop, add the following to `claude_desktop_config.json`. The `GHIDRA_INSTALL_DIR` environment variable is passed inline:

```json
{
    "mcpServers": {
        "pyghidra-mcp": {
            "command": "uvx",
            "args": [
                "--from",
                "git+https://github.com/clearbluejar/pyghidra-mcp",
                "pyghidra-mcp",
                "--project-path",
                "/tmp/pyghidra",
                "/bin/ls"
            ],
            "env": {
                "GHIDRA_INSTALL_DIR": "/path/to/ghidra/ghidra_12.0_PUBLIC"
            }
        }
    }
}
```

This causes Claude Desktop to spawn `pyghidra-mcp` as a subprocess using the `stdio` transport. For more transport options and server configuration patterns, see [Transport Layer]() and [Basic Usage]().

Sources: [README.md:551-574]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/pyghidra_mcp/project_spec.py](src/pyghidra_mcp/project_spec.py)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)

</details>



This page covers the day-to-day command-line patterns for running the `pyghidra-mcp` server: loading binaries, selecting a transport, managing the project directory, and administering project binaries from the CLI. For installation steps, see [Installation](#3.1). For MCP client code that connects to a running server, see [Client Integration Patterns](#3.3). For the full reference of every CLI flag, see [Configuration Reference](#7).

---

## Launching the Server

The entry point is the `main` function in [src/pyghidra_mcp/server.py:312-421](), which uses `click` to handle command-line arguments. The basic invocation pattern is:

```bash
pyghidra-mcp [OPTIONS] [INPUT_PATHS]...
```

`INPUT_PATHS` is zero or more paths to binary files. Each binary is imported into the Ghidra project, analyzed, and exposed through all MCP tools.

### Minimal start (no binary)

```bash
pyghidra-mcp
```

Starts the server with the default project name `my_project` [src/pyghidra_mcp/project_spec.py:4](). The project is created in `pyghidra_mcp_projects/` unless overridden by `--project-path`.

### Start with one binary

```bash
pyghidra-mcp /bin/ls
```

### Start with multiple binaries

```bash
pyghidra-mcp /bin/ls /bin/cat /usr/bin/find
```

All named binaries are imported into the same Ghidra project and analyzed concurrently [src/pyghidra_mcp/server.py:152-159]().

Sources: [src/pyghidra_mcp/server.py:312-421](), [src/pyghidra_mcp/project_spec.py:4-48](), [README.md:146-152]()

---

## Project Directory Structure

`pyghidra-mcp` creates a self-contained environment for each project. The `ProjectSpec` class [src/pyghidra_mcp/project_spec.py:8-48]() normalizes these paths.

When `--project-path` points to a directory (the default), the structure is:

```
<project-path>/
├── <project-name>.gpr          # Ghidra project file
├── <project-name>.rep          # Ghidra project repository
└── <project-name>-pyghidra-mcp/
    ├── chromadb/               # Vector embeddings for semantic search
    └── gzfs/                   # Ghidra zip file-systems cache
```

**Default layout** (no flags overridden):
- **Project File**: `pyghidra_mcp_projects/my_project.gpr`
- **Artifacts**: `pyghidra_mcp_projects/my_project-pyghidra-mcp/`

**Custom path and name:**

```bash
pyghidra-mcp --project-path ~/analysis/malware --project-name study1
```

The `pyghidra_mcp_dir` [src/pyghidra_mcp/project_spec.py:14]() stores artifacts like the ChromaDB collection used by `search_code` [src/pyghidra_mcp/mcp_tools.py:142-166]() and GZF snapshots for decompilation [src/pyghidra_mcp/server.py:123]().

Sources: [src/pyghidra_mcp/project_spec.py:17-48](), [src/pyghidra_mcp/server.py:114-129](), [README.md:207-267]()

---

## Diagram: CLI Invocation to Server Initialization

**Server startup flow from command line to `PyGhidraContext`**

```mermaid
flowchart TD
    cli["pyghidra-mcp [OPTIONS] [INPUT_PATHS]"]
    main["main() in server.py"]
    pspec["ProjectSpec.from_cli()"]
    path_check{"project_path\n.suffix == .gpr?"}
    dir_mode["Directory mode:\nproject_directory = project_path\npyghidra_mcp_dir = path / name-pyghidra-mcp"]
    gpr_mode["GPR mode:\nproject_directory = path.parent\npyghidra_mcp_dir = path.parent / name-pyghidra-mcp"]
    init_ctx["init_pyghidra_context()"]
    ctx["PyGhidraContext(project_name, project_path, pyghidra_mcp_dir, ...)"]
    import["pyghidra_context.import_binaries(bin_paths)"]
    analyze["pyghidra_context.analyze_project()"]
    run["mcp.run(transport=...)"]

    cli --> main
    main --> pspec
    pspec --> path_check
    path_check -- "No" --> dir_mode
    path_check -- "Yes" --> gpr_mode
    dir_mode --> init_ctx
    gpr_mode --> init_ctx
    init_ctx --> ctx
    ctx --> import
    import --> analyze
    analyze --> run
```

Sources: [src/pyghidra_mcp/server.py:312-421](), [src/pyghidra_mcp/project_spec.py:17-48]()

---

## Opening an Existing Ghidra Project

Pass the `.gpr` file path directly with `--project-path`:

```bash
pyghidra-mcp --project-path ~/research/target.gpr
```

- The project name is automatically derived from the filename stem (`target`) [src/pyghidra_mcp/project_spec.py:32]().
- **Restriction**: You cannot use `--project-name` when providing a `.gpr` file; it will raise a `ValueError` [src/pyghidra_mcp/project_spec.py:29-30]().
- The server will detect existing binaries in the project and schedule them for indexing [src/pyghidra_mcp/server.py:168-170]().

Sources: [src/pyghidra_mcp/project_spec.py:28-40](), [src/pyghidra_mcp/server.py:168-170]()

---

## Switching Transports

The transport is selected with `-t` / `--transport` [src/pyghidra_mcp/server.py:355-364]().

| Flag | Transport | Typical Use |
|---|---|---|
| `-t stdio` (default) | Standard I/O | Local agents, Claude Desktop, local CLI tools |
| `-t streamable-http` | Streamable HTTP | Shared services, remote clients, `pyghidra-mcp-cli` |
| `-t sse` | Server-Sent Events | Legacy support for specific MCP clients |

```bash
# stdio (default)
pyghidra-mcp /bin/ls

# Streamable HTTP on port 8000
pyghidra-mcp -t streamable-http /bin/ls

# GUI mode with HTTP transport
pyghidra-mcp --gui -t streamable-http
```

When running `stdio`, logging is directed to `stderr` to avoid corrupting the MCP message stream on `stdout` [src/pyghidra_mcp/server.py:24-28]().

Sources: [src/pyghidra_mcp/server.py:198-212](), [src/pyghidra_mcp/server.py:24-28](), [README.md:481-543]()

---

## Diagram: Transport Selection in `run_mcp_server`

**Mapping `-t` values to `FastMCP.run()`**

```mermaid
flowchart LR
    t_flag["--transport value"]
    stdio_val["\"stdio\""]
    http_val["\"streamable-http\" or \"http\""]
    sse_val["\"sse\""]
    run_stdio["mcp.run(transport=\"stdio\")"]
    run_http["mcp.run(transport=\"streamable-http\")"]
    run_sse["mcp.run(transport=\"sse\")"]

    t_flag --> stdio_val --> run_stdio
    t_flag --> http_val --> run_http
    t_flag --> sse_val --> run_sse
```

Sources: [src/pyghidra_mcp/server.py:198-212]()

---

## Project Management CLI Flags

These flags allow managing the Ghidra project without starting the full MCP server [src/pyghidra_mcp/server.py:131-150]().

### Listing project binaries
```bash
pyghidra-mcp --list-project-binaries
```
Prints all binary names currently stored in the project repository [src/pyghidra_mcp/server.py:132-139]().

### Deleting a project binary
```bash
pyghidra-mcp --delete-project-binary <binary_name>
```
Removes the specified binary from the Ghidra project [src/pyghidra_mcp/server.py:141-149](). This is useful for cleaning up projects before re-importing or after a failed analysis.

Sources: [src/pyghidra_mcp/server.py:131-150]()

---

## Analysis Options

These flags control the behavior of the Ghidra analysis engine during the import phase [src/pyghidra_mcp/server.py:236-283]().

| Flag | Default | Description |
|---|---|---|
| `--force-analysis` | `False` | Re-run analysis even if the binary is already in the project. |
| `--wait-for-analysis` | `False` | Block the server from accepting requests until all binaries are analyzed. |
| `--no-symbols` | `False` | Do not resolve symbols during analysis. |
| `--threaded` | `True` | Use a thread pool for concurrent analysis of multiple binaries. |
| `--max-workers` | `0` | Number of threads for analysis (0 = CPU count). |
| `--gdt` | `[]` | Path to Ghidra Data Type archive files to include. |

Sources: [src/pyghidra_mcp/server.py:236-283](), [src/pyghidra_mcp/server.py:114-129]()

---

## Common Invocation Patterns

| Scenario | Command |
|---|---|
| Analyze and start (stdio) | `pyghidra-mcp /path/to/bin` |
| Start HTTP for CLI client | `pyghidra-mcp -t streamable-http` |
| Launch with Ghidra GUI | `pyghidra-mcp --gui --project-path my.gpr` |
| Clean up a binary | `pyghidra-mcp --delete-project-binary old_bin` |
| Use custom PDB symbols | `pyghidra-mcp --sym-file-path ./target.pdb ./target.exe` |

Sources: [README.md:146-543](), [src/pyghidra_mcp/server.py:312-421]()

---

## Claude Desktop Integration

To use `pyghidra-mcp` with Claude Desktop, add the following to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "pyghidra-mcp": {
      "command": "uvx",
      "args": ["pyghidra-mcp", "--project-path", "/path/to/workdir"],
      "env": {
        "GHIDRA_INSTALL_DIR": "/path/to/ghidra"
      }
    }
  }
}
```

This configuration uses `uvx` to run the server in a temporary environment while persisting the Ghidra project at the specified `--project-path`.

Sources: [README.md:551-574]()

---

# Page: Client Integration Patterns

# Client Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/test_search_symbols.py](tests/integration/test_search_symbols.py)
- [tests/integration/test_sse_client.py](tests/integration/test_sse_client.py)
- [tests/integration/test_streamable_client.py](tests/integration/test_streamable_client.py)

</details>



This page shows how to write MCP clients that connect to `pyghidra-mcp` using the three supported transports: `stdio_client`, `streamable_http_client`, and `sse_client`. It covers session initialization, tool invocation, and response parsing with Pydantic models.

## Transport Protocol Selection

The `pyghidra-mcp` server supports three transport protocols, selected via the `--transport` flag [tests/integration/test_sse_client.py:44-45](). Each transport requires a specific client library from the `mcp` Python package.

| Transport | `--transport` value | Client Import | Endpoint | Best For |
|-----------|---------------------|---------------|----------|----------|
| **stdio** | `stdio` (default) | `mcp.client.stdio.stdio_client` | stdin/stdout pipes | Local scripts, Claude Desktop |
| **Streamable HTTP** | `streamable-http` | `mcp.client.streamable_http.streamable_http_client` | `{host}:{port}/mcp` | Web UIs, multi-client services |
| **SSE** | `sse` | `mcp.client.sse.sse_client` | `{host}:{port}/sse` | Web-based streaming clients |

The server's `ClientSession` class from `mcp.client.session` is used identically across all three transports — only the connection context manager differs [tests/integration/test_streamable_client.py:9-10](), [tests/integration/test_sse_client.py:9-10]().

Sources: [tests/integration/test_sse_client.py:1-13](), [tests/integration/test_streamable_client.py:1-13](), [tests/integration/test_search_symbols.py:1-5]()

## Client Implementation Patterns

### Stdio Transport (Standard)
The `stdio_client` is the default for local integrations. It launches the server as a subprocess and communicates via pipes.

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pyghidra_mcp.context import PyGhidraContext

async def run_stdio_client(binary_path: str):
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "pyghidra_mcp", "--wait-for-analysis", binary_path],
        env={"GHIDRA_INSTALL_DIR": "/path/to/ghidra"}
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Binary names are unique identifiers generated by the server
            binary_name = PyGhidraContext._gen_unique_bin_name(binary_path)
            
            # Invoke a tool
            response = await session.call_tool(
                "search_symbols_by_name", 
                {"binary_name": binary_name, "query": "main"}
            )
            print(response.content[0].text)
```
Sources: [tests/integration/test_search_symbols.py:9-25](), [tests/integration/conftest.py:176-188]()

### Streamable HTTP Transport
The `streamable_http_client` is used for connecting to a long-running server instance over HTTP.

```python
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client

async def run_http_client(url: str):
    # Endpoint is typically http://host:port/mcp
    async with streamable_http_client(url) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            
            results = await session.call_tool(
                "decompile_function",
                {"binary_name": "my_bin_id", "name_or_address": "main"},
            )
```
Sources: [tests/integration/test_streamable_client.py:84-103]()

### SSE Transport
The Server-Sent Events (SSE) transport is useful for clients that prefer a unidirectional event stream for server-to-client messages.

```python
from mcp.client.session import ClientSession
from mcp.client.sse import sse_client

async def run_sse_client(url: str):
    # Endpoint is typically http://host:port/sse
    async with sse_client(url) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            # ... tool calls ...
```
Sources: [tests/integration/test_sse_client.py:84-99]()

## Response Parsing with Pydantic Models

Tools in `pyghidra-mcp` return JSON strings in the `text` field of the MCP `content` array [tests/integration/test_sse_client.py:102](). These should be parsed into the corresponding Pydantic models defined in `pyghidra_mcp.models`.

```python
import json
from pyghidra_mcp.models import SymbolSearchResults, DecompiledFunction

# Example 1: Parsing Symbol Search Results
response = await session.call_tool("search_symbols_by_name", params)
search_results = SymbolSearchResults.model_validate_json(response.content[0].text)
for symbol in search_results.symbols:
    print(f"Found {symbol.name} at {symbol.address}")

# Example 2: Parsing Decompiled Function
response = await session.call_tool("decompile_function", params)
content_dict = json.loads(response.content[0].text)
decomp = DecompiledFunction(**content_dict)
print(decomp.code)
```
Sources: [tests/integration/test_search_symbols.py:27-30](), [tests/integration/test_sse_client.py:102-105]()

## Server Lifecycle and Connectivity

When writing integration tests or custom orchestrators, you must ensure the server is ready before attempting to initialize a session.

### Readiness Checks
For HTTP/SSE transports, a common pattern is to poll the endpoint until it returns a valid response or a specific MCP error code (like `406 Not Acceptable` for streamable-http before session initialization).

```mermaid
sequenceDiagram
    participant Client
    participant Server as pyghidra-mcp
    participant Ghidra as Ghidra JVM

    Client->>Server: Start Process (subprocess.Popen)
    Server->>Ghidra: Initialize JVM & Headless Analyzer
    Note over Client, Server: Polling loop starts
    Client->>Server: GET /mcp (Health Check)
    Server-->>Client: Connection Refused (Starting up...)
    Ghidra-->>Server: Analysis Complete
    Client->>Server: GET /mcp
    Server-->>Client: 406 Not Acceptable (Ready for MCP)
    Note over Client, Server: Polling loop ends
    Client->>Server: Initialize MCP Session
```
Sources: [tests/integration/test_streamable_client.py:57-67](), [tests/integration/test_sse_client.py:57-67]()

### Binary Name Resolution
Because `pyghidra-mcp` can handle multiple binaries and project versions, it generates a unique `binary_name` for every imported file using `PyGhidraContext._gen_unique_bin_name(path)` [tests/integration/test_sse_client.py:92](). Clients should:
1. Use the helper if they have the local path.
2. Call `list_project_binaries` to discover available names in an existing project.

```python
# Discover names from an active session
response = await session.call_tool("list_project_binaries", {})
binaries = json.loads(response.content[0].text)["programs"]
target_name = binaries[0]["name"] 
```
Sources: [tests/integration/conftest.py:224-235](), [tests/integration/test_sse_client.py:92]()

## Data Flow: Client to Ghidra

The following diagram illustrates the data flow when a client invokes a tool like `decompile_function`.

```mermaid
graph TD
    subgraph "Client Space"
        C["ClientSession.call_tool"] -->|"JSON-RPC"| T["Transport (stdio/HTTP)"]
    end

    subgraph "pyghidra-mcp Server"
        T -->|"FastMCP Dispatch"| S["server.py: tool_handler"]
        S -->|"mcp_error_handler"| M["mcp_tools.py: decompile_function"]
        M -->|"GhidraTools API"| GT["tools.py: GhidraTools"]
    end

    subgraph "Ghidra Process"
        GT -->|"pyghidra / jpype"| G["Ghidra Decompiler Interface"]
        G -->|"Result"| GT
    end

    GT -->|"Pydantic Model"| M
    M -->|"Serialized JSON"| S
    S -->|"MCP Response"| T
    T -->|"Result"| C
```
Sources: [tests/integration/test_sse_client.py:96-102](), [tests/integration/test_streamable_client.py:100-106]()

---

# Page: CLI Client

# CLI Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/src/pyghidra_mcp_cli/__init__.py](cli/src/pyghidra_mcp_cli/__init__.py)
- [cli/src/pyghidra_mcp_cli/client.py](cli/src/pyghidra_mcp_cli/client.py)
- [cli/src/pyghidra_mcp_cli/main.py](cli/src/pyghidra_mcp_cli/main.py)

</details>



This page documents the `pyghidra-mcp-cli` companion package: its purpose, architecture, installation, and the commands it exposes. For a reference of every command's parameters and output format in detail, see [CLI Commands Reference](#3.4.1). For information on writing programmatic MCP clients (stdio, SSE, streamable-http) rather than using this CLI, see [Client Integration Patterns](#3.3).

---

## Purpose

`pyghidra-mcp-cli` is a standalone command-line client for the `pyghidra-mcp` server. It provides a human-friendly (and automation-friendly) shell interface for invoking every MCP tool that the server exposes — without having to write Python or manage MCP sessions manually.

The CLI is distributed as a separate package (`pyghidra-mcp-cli`) and communicates with the server **exclusively over HTTP (streamable-http transport)**. This is a deliberate design decision:

| Concern | Explanation |
|---|---|
| Startup overhead | `stdio` transport spawns a new Ghidra/JVM process per invocation (10–60 s delay). HTTP reuses a running server [cli/README.md:28-30](). |
| Lifecycle separation | The server manages the Ghidra project; the CLI is a pure client with no knowledge of Ghidra internals [cli/README.md:34](). |
| Multi-call efficiency | A single server instance can serve unlimited CLI calls without re-initialization [cli/README.md:33](). |
| Error clarity | Connection failures are distinct from Ghidra initialization errors [cli/README.md:32](). |

---

## Architecture

The package lives under `cli/` in the repository root and is built independently from the main `pyghidra-mcp` package [cli/pyproject.toml:1-11]().

**Package structure:**

```
cli/
├── pyproject.toml                         # package: pyghidra-mcp-cli
└── src/
    └── pyghidra_mcp_cli/
        ├── __init__.py                    # version, author
        ├── main.py                        # click group + command registration
        ├── client.py                      # PyGhidraMcpClient HTTP wrapper
        ├── utils.py                       # shared helpers (e.g. server start message)
        └── commands/
            ├── decompile.py
            ├── search.py
            ├── list.py
            ├── xref.py
            ├── read.py
            ├── callgraph.py
            ├── import_cmd.py
            ├── delete.py
            ├── rename.py                  # Rename functions/variables
            ├── set_cmd.py                 # Set types/comments
            ├── open_cmd.py                # GUI open commands
            ├── goto.py                    # GUI navigation
            └── metadata.py
```

**Diagram: CLI component relationships and code entity mapping**

```mermaid
graph TD
    subgraph "Shell"
        USER["User / Script"]
    end

    subgraph "pyghidra_mcp_cli (cli/src/pyghidra_mcp_cli/)"
        MAIN["main.py\ncli() click.group"]
        CMDS["commands/*\n(decompile, search, list,\nxref, read, callgraph,\nimport_cmd, delete, metadata,\nrename, set_cmd, open_cmd, goto)"]
        CLIENT["client.py\nPyGhidraMcpClient"]
        UTILS["utils.py\nget_server_start_message()"]
        ERRORS["client.py\nClientError\nServerNotRunningError\nBinaryNotFoundError"]
    end

    subgraph "MCP Layer"
        SESSION["mcp.ClientSession"]
        TRANSPORT["mcp.client.streamable_http\nstreamable_http_client"]
    end

    subgraph "pyghidra-mcp server (separate process)"
        SERVER["FastMCP server\nhttp://host:port/mcp"]
    end

    USER --> MAIN
    MAIN --> CMDS
    CMDS --> CLIENT
    CLIENT --> ERRORS
    CLIENT --> UTILS
    CLIENT --> SESSION
    SESSION --> TRANSPORT
    TRANSPORT -->|"HTTP POST /mcp"| SERVER
```
Sources: [cli/src/pyghidra_mcp_cli/main.py:65-140](), [cli/src/pyghidra_mcp_cli/client.py:40-70](), [cli/pyproject.toml:1-14]()

---

## The `PyGhidraMcpClient` Class

`PyGhidraMcpClient` (in `client.py`) is the core HTTP client. It wraps an MCP `ClientSession` established via `streamable_http_client` and exposes methods to interact with the server tools [cli/src/pyghidra_mcp_cli/client.py:40-147]().

**Connection lifecycle:**

```mermaid
sequenceDiagram
    participant CMD as "commands/*"
    participant C as "PyGhidraMcpClient"
    participant T as "streamable_http_client"
    participant S as "mcp.ClientSession"
    participant SRV as "pyghidra-mcp server"

    CMD->>C: "async with PyGhidraMcpClient(host, port)"
    C->>T: "__aenter__() [timeout=5s]"
    T-->>C: "read, write streams"
    C->>S: "ClientSession(read, write).__aenter__()"
    S->>SRV: "initialize()"
    SRV-->>S: "capabilities"
    CMD->>C: "await client.list_project_binaries()"
    C->>S: "session.call_tool('list_project_binaries', {})"
    S->>SRV: "HTTP POST /mcp"
    SRV-->>S: "CallToolResult"
    C->>C: "_extract_result(result)"
    C-->>CMD: "dict[str, Any]"
    CMD->>C: "__aexit__()"
    C->>S: "__aexit__()"
    C->>T: "__aexit__()"
```
Sources: [cli/src/pyghidra_mcp_cli/client.py:71-129](), [cli/src/pyghidra_mcp_cli/client.py:182-188]()

**Error handling:**

The `_extract_result()` method [cli/src/pyghidra_mcp_cli/client.py:148-181]() normalizes all MCP responses and raises typed exceptions:

| Exception | When raised |
|---|---|
| `ServerNotRunningError` | Connection timeout or refused (wraps connection errors from `asyncio`, `OSError`, etc.) [cli/src/pyghidra_mcp_cli/client.py:28-31]() |
| `BinaryNotFoundError` | `structuredContent` is `None` or result is empty [cli/src/pyghidra_mcp_cli/client.py:34-37]() |
| `ClientError` | Server returns `isError=True` in the MCP result [cli/src/pyghidra_mcp_cli/client.py:22-25]() |

A 5-second timeout is applied to the transport connection via `asyncio.wait_for` [cli/src/pyghidra_mcp_cli/client.py:91]().

---

## The `cli` Click Group

`main.py` defines the root `cli` click group and registers all command modules [cli/src/pyghidra_mcp_cli/main.py:65-139]().

**Global options (apply to every subcommand):**

| Option | Default | Description |
|---|---|---|
| `--host TEXT` | `127.0.0.1` | Server host address [cli/src/pyghidra_mcp_cli/main.py:67-71]() |
| `--port INTEGER` | `8000` | Server port [cli/src/pyghidra_mcp_cli/main.py:72-78]() |
| `-v` / `--verbose` | `False` | Enable verbose output [cli/src/pyghidra_mcp_cli/main.py:79-84]() |
| `-f` / `--format` | `text` | Output format: `json`, `table`, or `text` [cli/src/pyghidra_mcp_cli/main.py:85-93]() |

These are stored in the click context object (`ctx.obj`) and passed down to each command module [cli/src/pyghidra_mcp_cli/main.py:119-123]().

---

## Available Commands

The CLI organizes Ghidra capabilities into logical command groups [cli/src/pyghidra_mcp_cli/main.py:127-139]().

| Command | Description |
|---|---|
| `decompile` | Decompile a function by name or address |
| `search` | Subcommands for `symbols`, `code`, and `strings` |
| `list` | Subcommands for `binaries`, `imports`, `exports`, and `open-programs` |
| `rename` | Rename functions and variables |
| `set` | Set types, prototypes, and comments |
| `open` | Open GUI resources (requires `--gui` server) |
| `goto` | Navigate the Ghidra GUI (requires `--gui` server) |
| `xref` | List cross-references to a symbol or address |
| `read` | Read raw bytes at a memory address |
| `callgraph` | Generate a call graph for a function |
| `import` | Import a new binary into the project |
| `delete` | Delete a binary from the project |
| `metadata` | Show stored metadata for a binary |

For the full parameter reference and output format for each command, see [CLI Commands Reference](#3.4.1).

---

## Installation

Install via `uvx` (recommended for one-off usage) [cli/README.md:9-11]():

```bash
uvx pyghidra-mcp-cli
```

Install permanently with `pip` [cli/README.md:15-17]():

```bash
pip install pyghidra-mcp-cli
```

The entry point is registered as `pyghidra-mcp-cli` in `[project.scripts]` [cli/pyproject.toml:13-14]() and resolves to `pyghidra_mcp_cli.main:cli`.

**Runtime dependencies** [cli/pyproject.toml:7-11]():

| Package | Purpose |
|---|---|
| `click>=8.2.1` | CLI argument parsing and command groups |
| `mcp[cli]>=1.9.4` | `ClientSession` and `streamable_http_client` |
| `pydantic>=2.0` | Data modeling and validation |

---

## Usage Pattern

The CLI requires a separately started `pyghidra-mcp` server in HTTP mode. Start the server first (see [Basic Usage](#3.2)) [cli/README.md:52-65]():

```bash
# Terminal 1: start server
pyghidra-mcp --transport streamable-http --wait-for-analysis /path/to/binary

# Terminal 2: use the CLI
pyghidra-mcp-cli list binaries
pyghidra-mcp-cli decompile --binary my_binary main
```

Connect to a non-default host or port [cli/src/pyghidra_mcp_cli/main.py:10-11]():

```bash
pyghidra-mcp-cli --port 8080 list binaries
```

---

## Troubleshooting

| Symptom | Likely cause | Resolution |
|---|---|---|
| `Cannot connect to pyghidra-mcp server` | Server not running, or wrong host/port | Start server with `--transport streamable-http` [cli/src/pyghidra_mcp_cli/main.py:45-62](). |
| `Binary not found` | Binary name does not match project | Run `pyghidra-mcp-cli list binaries` to see exact names [cli/src/pyghidra_mcp_cli/client.py:169-172](). |
| Connection timeout | Server is still loading Ghidra / doing analysis | Use `--wait-for-analysis` on the server to ensure readiness [cli/src/pyghidra_mcp_cli/main.py:19-20](). |

Sources: [cli/src/pyghidra_mcp_cli/main.py:1-143](), [cli/src/pyghidra_mcp_cli/client.py:1-188](), [cli/README.md:1-244](), [cli/pyproject.toml:1-40]()

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/pyghidra_mcp_cli/commands/callgraph.py](cli/src/pyghidra_mcp_cli/commands/callgraph.py)
- [cli/src/pyghidra_mcp_cli/commands/decompile.py](cli/src/pyghidra_mcp_cli/commands/decompile.py)
- [cli/src/pyghidra_mcp_cli/commands/delete.py](cli/src/pyghidra_mcp_cli/commands/delete.py)
- [cli/src/pyghidra_mcp_cli/commands/goto.py](cli/src/pyghidra_mcp_cli/commands/goto.py)
- [cli/src/pyghidra_mcp_cli/commands/import_cmd.py](cli/src/pyghidra_mcp_cli/commands/import_cmd.py)
- [cli/src/pyghidra_mcp_cli/commands/list.py](cli/src/pyghidra_mcp_cli/commands/list.py)
- [cli/src/pyghidra_mcp_cli/commands/metadata.py](cli/src/pyghidra_mcp_cli/commands/metadata.py)
- [cli/src/pyghidra_mcp_cli/commands/open_cmd.py](cli/src/pyghidra_mcp_cli/commands/open_cmd.py)
- [cli/src/pyghidra_mcp_cli/commands/read.py](cli/src/pyghidra_mcp_cli/commands/read.py)
- [cli/src/pyghidra_mcp_cli/commands/rename.py](cli/src/pyghidra_mcp_cli/commands/rename.py)
- [cli/src/pyghidra_mcp_cli/commands/search.py](cli/src/pyghidra_mcp_cli/commands/search.py)
- [cli/src/pyghidra_mcp_cli/commands/set_cmd.py](cli/src/pyghidra_mcp_cli/commands/set_cmd.py)
- [cli/src/pyghidra_mcp_cli/commands/xref.py](cli/src/pyghidra_mcp_cli/commands/xref.py)
- [cli/tests/integration/conftest.py](cli/tests/integration/conftest.py)
- [cli/tests/integration/test_cli_commands.py](cli/tests/integration/test_cli_commands.py)
- [cli/tests/unit/test_main.py](cli/tests/unit/test_main.py)

</details>



This page is a complete reference for every command available in the `pyghidra-mcp-cli` companion package. It covers parameters, defaults, and usage patterns for each command. For an overview of the CLI client's architecture and installation, see the parent page [3.4](). For the underlying MCP tools that each CLI command invokes on the server, see [4]().

---

## Command Structure

`pyghidra-mcp-cli` is a Click-based CLI organized into top-level commands and specialized command groups: `search`, `list`, `set`, `rename`, and `open`. Every command connects to a running `pyghidra-mcp` HTTP server at a configurable host and port.

**Command tree:**

```mermaid
graph TD
    CLI["pyghidra-mcp-cli"]

    CLI --> decompile["decompile"]
    CLI --> search["search (group)"]
    CLI --> list_cmd["list (group)"]
    CLI --> set_cmd["set (group)"]
    CLI --> rename_cmd["rename (group)"]
    CLI --> open_cmd["open (group)"]
    CLI --> goto["goto"]
    CLI --> xref["xref"]
    CLI --> callgraph["callgraph"]
    CLI --> read["read"]
    CLI --> import_cmd["import"]
    CLI --> delete["delete"]
    CLI --> metadata["metadata"]

    search --> search_code["search code"]
    search --> search_symbols["search symbols"]
    search --> search_strings["search strings"]

    list_cmd --> list_binaries["list binaries"]
    list_cmd --> list_imports["list imports"]
    list_cmd --> list_exports["list exports"]
    list_cmd --> list_open["list open-programs"]

    set_cmd --> set_var["set variable-type"]
    set_cmd --> set_proto["set function-prototype"]
    set_cmd --> set_comm["set comment"]
    set_cmd --> set_curr["set current-program"]

    rename_cmd --> ren_func["rename function"]
    rename_cmd --> ren_var["rename variable"]

    open_cmd --> open_prog["open program"]
```

Sources: [cli/src/pyghidra_mcp_cli/commands/decompile.py:22-43](), [cli/src/pyghidra_mcp_cli/commands/search.py:20-23](), [cli/src/pyghidra_mcp_cli/commands/list.py:22-25](), [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:22-25](), [cli/src/pyghidra_mcp_cli/commands/rename.py:22-25](), [cli/src/pyghidra_mcp_cli/commands/open_cmd.py:11-14](), [cli/src/pyghidra_mcp_cli/commands/goto.py:11-30]()

---

## Common Conventions

### The `--binary` / `-b` option
All commands that target a specific binary require `--binary` (`-b`). This is the Ghidra project name for the binary. Use `list binaries` to discover valid names. Each command module defines a local `binary_option` decorator to apply this consistently [cli/src/pyghidra_mcp_cli/commands/list.py:11-19]().

### Output format
The global `--format` flag (set at the CLI root) controls rendering: `json`, `text`, or `table`. Results are processed via `format_output` in `utils.py`.

### Error handling
All commands catch exceptions via `handle_command_error`. Connection failures to the HTTP server produce standardized messages with server startup instructions.

---

## Command-to-Client-Method Map

The diagram below maps each CLI command to the `PyGhidraMcpClient` method it calls and the underlying MCP tool on the server.

```mermaid
flowchart LR
    subgraph "CLI Commands"
        decompile["decompile"]
        search_code["search code"]
        list_binaries["list binaries"]
        set_comment["set comment"]
        rename_func["rename function"]
        goto_cmd["goto"]
        read_cmd["read"]
    end

    subgraph "PyGhidraMcpClient (client.py)"
        m1["decompile_function()"]
        m2["search_code()"]
        m3["list_project_binaries()"]
        m4["set_comment()"]
        m5["rename_function()"]
        m6["goto()"]
        m7["read_bytes()"]
    end

    decompile --> m1
    search_code --> m2
    list_binaries --> m3
    set_comment --> m4
    rename_func --> m5
    goto_cmd --> m6
    read_cmd --> m7
```

Sources: [cli/src/pyghidra_mcp_cli/commands/decompile.py:46-52](), [cli/src/pyghidra_mcp_cli/commands/search.py:115-124](), [cli/src/pyghidra_mcp_cli/commands/list.py:40](), [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:124](), [cli/src/pyghidra_mcp_cli/commands/rename.py:42](), [cli/src/pyghidra_mcp_cli/commands/goto.py:36](), [cli/src/pyghidra_mcp_cli/commands/read.py:37]()

---

## `decompile`

Decompiles a function and prints C pseudocode.

**Source:** [cli/src/pyghidra_mcp_cli/commands/decompile.py:22-43]()

### Parameters
| Parameter | Type | Default | Description |
|---|---|---|---|
| `function_name_or_address` | argument | required | Function name or hex address |
| `--binary` (`-b`) | option | required | Binary name in project |
| `--callees` | flag | False | Include callee function names |
| `--strings` | flag | False | Include referenced string literals |
| `--xrefs` | flag | False | Include cross-references to this function |

---

## `search` Group

### `search code`
Searches decompiled code using vector similarity or substring matching.

**Source:** [cli/src/pyghidra_mcp_cli/commands/search.py:62-106]()

| Parameter | Default | Description |
|---|---|---|
| `query` | required | Search query string |
| `--mode` (`-m`) | `semantic` | `semantic` (ChromaDB) or `literal` |
| `--similarity-threshold` (`-t`) | `0.0` | Min score for semantic search |
| `--full-code` / `--preview` | `--full-code` | Return full code or truncated preview |

---

## `set` Group

Commands to modify the Ghidra database or GUI state.

**Source:** [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:22-154]()

### `set comment`
Sets a comment at a specific target.
- **Arguments**: `target` (address/name), `comment` (string).
- **Options**: `--type` (`decompiler`, `plate`, `pre`, `eol`, `post`, `repeatable`).

### `set variable-type`
Sets a parameter or local variable type.
- **Arguments**: `function_name_or_address`, `variable_name`, `type_name`.

---

## `rename` Group

### `rename function`
Renames a function at an address or by its current name.
- **Arguments**: `function_name_or_address`, `new_name`.
[cli/src/pyghidra_mcp_cli/commands/rename.py:28-51]()

### `rename variable`
Renames a local variable or parameter within a function.
- **Arguments**: `function_name_or_address`, `variable_name`, `new_name`.
[cli/src/pyghidra_mcp_cli/commands/rename.py:53-86]()

---

## `list` Group

### `list binaries`
Lists all binaries in the current Ghidra project.
[cli/src/pyghidra_mcp_cli/commands/list.py:28-56]()

### `list open-programs`
Lists programs currently open in the Ghidra GUI CodeBrowser.
[cli/src/pyghidra_mcp_cli/commands/list.py:58-79]()

---

## `goto`

Navigates the Ghidra GUI to a specific location.

**Source:** [cli/src/pyghidra_mcp_cli/commands/goto.py:11-45]()

### Parameters
- `target`: Address or function name.
- `--type` (`-t`): `address` or `function`.
- `--binary` (`-b`): Target binary.

---

## `read`

Reads raw bytes from memory.

**Source:** [cli/src/pyghidra_mcp_cli/commands/read.py:22-46]()

### Parameters
- `address`: Hex address to read from.
- `--size` (`-s`): Number of bytes (default 32).

---

## `import` and `delete`

- **`import`**: Takes a local file path and imports it into the server's project [cli/src/pyghidra_mcp_cli/commands/import_cmd.py:11-32]().
- **`delete`**: Removes a binary and its embeddings from the project [cli/src/pyghidra_mcp_cli/commands/delete.py:22-43]().

---

## `metadata`

Retrieves binary info (arch, compiler, language ID).

**Source:** [cli/src/pyghidra_mcp_cli/commands/metadata.py:20-43]()

---

## `callgraph`

Generates a call graph in `calling` or `called` direction. Supports condensation for large graphs.

**Source:** [cli/src/pyghidra_mcp_cli/commands/callgraph.py:22-102]()

---

## `xref`

Lists cross-references to a symbol or address.

**Source:** [cli/src/pyghidra_mcp_cli/commands/xref.py:22-44]()

---

Sources: [cli/src/pyghidra_mcp_cli/commands/decompile.py:1-61](), [cli/src/pyghidra_mcp_cli/commands/search.py:1-163](), [cli/src/pyghidra_mcp_cli/commands/list.py:1-133](), [cli/src/pyghidra_mcp_cli/commands/set_cmd.py:1-154](), [cli/src/pyghidra_mcp_cli/commands/rename.py:1-86](), [cli/src/pyghidra_mcp_cli/commands/open_cmd.py:1-48](), [cli/src/pyghidra_mcp_cli/commands/goto.py:1-45](), [cli/src/pyghidra_mcp_cli/commands/read.py:1-46](), [cli/src/pyghidra_mcp_cli/commands/import_cmd.py:1-32](), [cli/src/pyghidra_mcp_cli/commands/delete.py:1-43](), [cli/src/pyghidra_mcp_cli/commands/metadata.py:1-43](), [cli/src/pyghidra_mcp_cli/commands/callgraph.py:1-102](), [cli/src/pyghidra_mcp_cli/commands/xref.py:1-44]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/models.py](src/pyghidra_mcp/models.py)

</details>



This page catalogs all 13 MCP tools exposed by `pyghidra-mcp`, describes the common conventions shared across them, and explains the error handling contract. For deep parameter documentation and usage examples per tool, see the child pages: [Binary Analysis Tools](#4.1), [Search and Discovery Tools](#4.2), [Project Management Tools](#4.3), and [Memory and Data Access](#4.4).

Tool implementations live in two files: `mcp_tools.py` (MCP handler layer, error wrapping, context injection) and `tools.py` (`GhidraTools` class, Ghidra API calls). See [Architecture](#2) for how these layers compose.

---

## Tool Catalog

The 13 tools are grouped into four functional categories.

| Tool | Category | Function in `mcp_tools.py` |
|---|---|---|
| `decompile_function` | Binary Analysis | `decompile_function` |
| `search_code` | Binary Analysis | `search_code` |
| `gen_callgraph` | Binary Analysis | `gen_callgraph` |
| `search_symbols_by_name` | Search & Discovery | `search_symbols_by_name` |
| `search_strings` | Search & Discovery | `search_strings` |
| `list_exports` | Search & Discovery | `list_exports` |
| `list_imports` | Search & Discovery | `list_imports` |
| `list_cross_references` | Search & Discovery | `list_cross_references` |
| `list_project_binaries` | Project Management | `list_project_binaries` |
| `list_project_binary_metadata` | Project Management | `list_project_binary_metadata` |
| `import_binary` | Project Management | `import_binary` |
| `delete_project_binary` | Project Management | `delete_project_binary` |
| `read_bytes` | Memory & Data Access | `read_bytes` |

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424]()

---

## Tool Layer Architecture

The diagram below maps each MCP tool name to its implementation chain, from the MCP wire call through to the Ghidra JVM.

**Tool Dispatch Flow**

```mermaid
flowchart TD
    MCPClient["MCP Client"]

    subgraph "mcp_tools.py (MCP Handler Layer)"
        mcp_error_handler["mcp_error_handler decorator"]
        T1["decompile_function"]
        T2["search_code"]
        T3["gen_callgraph"]
        T4["search_symbols_by_name"]
        T5["search_strings"]
        T6["list_exports"]
        T7["list_imports"]
        T8["list_cross_references"]
        T9["list_project_binaries"]
        T10["list_project_binary_metadata"]
        T11["import_binary"]
        T12["delete_project_binary"]
        T13["read_bytes"]
    end

    subgraph "tools.py (GhidraTools)"
        GT["GhidraTools"]
        M1["decompile_function_by_name_or_addr"]
        M2["search_code"]
        M3["gen_callgraph"]
        M4["search_symbols_by_name"]
        M5["search_strings"]
        M6["list_exports"]
        M7["list_imports"]
        M8["list_cross_references"]
        M9["read_bytes"]
    end

    subgraph "context.py (PyGhidraContext)"
        C1["get_program_info"]
        C2["list_project_binary_infos"]
        C3["import_binary_backgrounded"]
        C4["delete_program"]
    end

    MCPClient --> mcp_error_handler
    mcp_error_handler --> T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 & T11 & T12 & T13

    T1 --> C1 --> GT --> M1
    T2 --> C1 --> GT --> M2
    T3 --> C1 --> GT --> M3
    T4 --> C1 --> GT --> M4
    T5 --> C1 --> GT --> M5
    T6 --> C1 --> GT --> M6
    T7 --> C1 --> GT --> M7
    T8 --> C1 --> GT --> M8
    T9 --> C2
    T10 --> C1
    T11 --> C3
    T12 --> C4
    T13 --> C1 --> GT --> M9
```

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424](), [src/pyghidra_mcp/tools.py:54-718]()

---

## Common Parameter Patterns

Nearly every tool shares a small set of repeating parameter conventions.

### `binary_name`

All tools that operate on a specific binary accept `binary_name: str` as their first parameter. This name must match an entry from `list_project_binaries`. It is passed to `PyGhidraContext.get_program_info(binary_name)` which returns the associated `ProgramInfo` object for that binary [src/pyghidra_mcp/mcp_tools.py:127-128]().

The internal key used by `PyGhidraContext` is set during import via the `_gen_unique_bin_name` naming convention.

### Pagination: `offset` and `limit`

Listing and search tools expose `offset: int` and `limit: int` parameters for result pagination:

| Tool | Default `limit` | Supports `offset` |
|---|---|---|
| `search_symbols_by_name` | 25 | Yes |
| `list_exports` | 25 | Yes |
| `list_imports` | 25 | Yes |
| `search_code` | 5 | Yes |
| `search_strings` | 100 | No |

The slice is applied at the `GhidraTools` layer. For example, `search_symbols_by_name` applies the slice to the symbol list in [src/pyghidra_mcp/tools.py:316]().

### Query Filtering

Several tools accept a `query` parameter for server-side filtering before pagination is applied:

| Tool | Query Behavior |
|---|---|
| `search_symbols_by_name` | Case-insensitive regex match against symbol names [src/pyghidra_mcp/mcp_tools.py:160-163]() |
| `list_exports` | Regex match via `re.search(query, name, re.IGNORECASE)` [src/pyghidra_mcp/tools.py:319-331]() |
| `list_imports` | Regex match via `re.search(query, name, re.IGNORECASE)` [src/pyghidra_mcp/tools.py:334-345]() |
| `search_strings` | Exact `$contains` match first, then vector similarity query [src/pyghidra_mcp/tools.py:289-317]() |
| `search_code` | `LITERAL` mode: exact string match; `SEMANTIC` mode: ChromaDB vector query [src/pyghidra_mcp/models.py:163-168]() |

Sources: [src/pyghidra_mcp/mcp_tools.py:152-205](), [src/pyghidra_mcp/tools.py:319-345]()

---

## Error Handling: `mcp_error_handler`

All tool functions in `mcp_tools.py` are decorated with `mcp_error_handler`, defined at [src/pyghidra_mcp/mcp_tools.py:76-103]().

The decorator catches exceptions and converts them to typed `McpError` objects:

| Exception Type | MCP Error Code | Notes |
|---|---|---|
| `ValueError` | `INVALID_PARAMS` | Raised for bad inputs or missing binaries [src/pyghidra_mcp/mcp_tools.py:83-84]() |
| `McpError` | Passed through unchanged | Re-raised as-is [src/pyghidra_mcp/mcp_tools.py:85-86]() |
| Any other `Exception` | `INTERNAL_ERROR` | Message prefixed with a gerund action name [src/pyghidra_mcp/mcp_tools.py:87]() |

The decorator handles both `async` and `sync` tool functions transparently by checking `asyncio.iscoroutinefunction(func)` [src/pyghidra_mcp/mcp_tools.py:103]().

**Error Handling Flow**

```mermaid
flowchart LR
    ToolCall["Tool Call"]
    TryCatch["try / except in mcp_error_handler"]
    VE["ValueError"]
    MCPErr["McpError"]
    OtherErr["Exception"]
    INVALID["McpError INVALID_PARAMS"]
    INTERNAL["McpError INTERNAL_ERROR"]
    PassThrough["McpError re-raised"]

    ToolCall --> TryCatch
    TryCatch -->|"success"| ReturnResult["Return result model"]
    TryCatch -->|"raises"| VE --> INVALID
    TryCatch -->|"raises"| MCPErr --> PassThrough
    TryCatch -->|"raises"| OtherErr --> INTERNAL
```

Sources: [src/pyghidra_mcp/mcp_tools.py:76-103]()

---

## Return Model Pattern

Every tool returns a Pydantic model (defined in `models.py`). Most listing tools use the **singular/plural wrapper** pattern: a plural container model holds a list of singular item models.

| Tool | Return Type | Wrapper Model |
|---|---|---|
| `decompile_function` | `list[DecompiledFunction]` | — |
| `search_code` | `CodeSearchResults` | Wraps `list[CodeSearchResult]` |
| `gen_callgraph` | `CallGraphResult` | — |
| `search_symbols_by_name` | `SymbolSearchResults` | Wraps `list[SymbolInfo]` |
| `search_strings` | `StringSearchResults` | Wraps `list[StringSearchResult]` |
| `list_exports` | `ExportInfos` | Wraps `list[ExportInfo]` |
| `list_imports` | `ImportInfos` | Wraps `list[ImportInfo]` |
| `list_cross_references` | `CrossReferenceInfos` | Wraps `list[CrossReferenceInfo]` |
| `list_project_binaries` | `ProgramInfos` | Wraps `list[ProgramInfo]` |
| `list_project_binary_metadata` | `dict` | Raw metadata dictionary |
| `import_binary` | `ImportRequestResult` | — |
| `delete_project_binary` | `str` | Confirmation message |
| `read_bytes` | `BytesReadResult` | — |

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424](), [src/pyghidra_mcp/models.py:6-230]()

---

## Tool-to-Model Mapping

The following diagram traces tool functions to the models they construct and the `GhidraTools` methods that supply the data.

**Tool → Model → GhidraTools Method**

```mermaid
flowchart LR
    subgraph "mcp_tools.py"
        TF1["decompile_function"]
        TF2["search_code"]
        TF3["gen_callgraph"]
        TF4["search_symbols_by_name"]
        TF5["search_strings"]
        TF6["list_exports"]
        TF7["list_imports"]
        TF8["list_cross_references"]
        TF9["read_bytes"]
    end

    subgraph "models.py"
        M1["DecompiledFunction"]
        M2["CodeSearchResults"]
        M3["CallGraphResult"]
        M4["SymbolSearchResults"]
        M5["StringSearchResults"]
        M6["ExportInfos"]
        M7["ImportInfos"]
        M8["CrossReferenceInfos"]
        M9["BytesReadResult"]
    end

    subgraph "tools.py GhidraTools"
        G1["decompile_function_by_name_or_addr"]
        G2["search_code"]
        G3["gen_callgraph"]
        G4["search_symbols_by_name"]
        G5["search_strings"]
        G6["list_exports"]
        G7["list_imports"]
        G8["list_cross_references"]
        G9["read_bytes"]
    end

    TF1 --> G1 --> M1
    TF2 --> G2 --> M2
    TF3 --> G3 --> M3
    TF4 --> G4 --> M4
    TF5 --> G5 --> M5
    TF6 --> G6 --> M6
    TF7 --> G7 --> M7
    TF8 --> G8 --> M8
    TF9 --> G9 --> M9
```

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424](), [src/pyghidra_mcp/tools.py:54-718]()

---

## Child Pages

| Page | Tools Covered |
|---|---|
| [Binary Analysis Tools](#4.1) | `decompile_function`, `search_code`, `gen_callgraph` |
| [Search and Discovery Tools](#4.2) | `search_symbols_by_name`, `search_strings`, `list_exports`, `list_imports`, `list_cross_references` |
| [Project Management Tools](#4.3) | `list_project_binaries`, `list_project_binary_metadata`, `import_binary`, `delete_project_binary` |
| [Memory and Data Access](#4.4) | `read_bytes` |

---

# Page: Binary Analysis Tools

# Binary Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/tools.py](src/pyghidra_mcp/tools.py)
- [tests/integration/test_decompile_function.py](tests/integration/test_decompile_function.py)
- [tests/integration/test_gen_callgraph.py](tests/integration/test_gen_callgraph.py)
- [tests/integration/test_search_code.py](tests/integration/test_search_code.py)
- [tests/integration/test_search_functions.py](tests/integration/test_search_functions.py)

</details>



This section documents the core binary analysis capabilities provided by `pyghidra-mcp`, including function decompilation, semantic code search, and call graph generation. These tools leverage Ghidra's reverse engineering engine and `ghidrecomp` to extract and analyze structural information from binary executables.

## Overview

The binary analysis tools form the foundation of pyghidra-mcp's reverse engineering capabilities. These tools operate on binaries that have been imported into Ghidra projects and provide structured access to decompiled code, symbols, and program structure.

### Binary Analysis Workflow

```mermaid
flowchart TD
    BINARY["Binary File"] --> IMPORT["import_binary"]
    IMPORT --> ANALYSIS["Ghidra Auto Analysis"]
    ANALYSIS --> READY["Analysis Complete"]
    
    READY --> DECOMP["decompile_function"]
    READY --> SEARCH["search_code"] 
    READY --> CALLGRAPH["gen_callgraph"]
    
    DECOMP --> PSEUDOC["DecompiledFunction (Model)"]
    SEARCH --> CODERES["CodeSearchResults (Model)"]
    CALLGRAPH --> GRAPHRES["CallGraphResult (Model)"]
    
    subgraph "Ghidra Backend"
        GHIDRA_API["Ghidra Java APIs"]
        PROGRAM["Program Database"]
        DECOMPILER["Ghidra Decompiler"]
        CHROMADB["ChromaDB (Vector Store)"]
    end
    
    DECOMP --> GHIDRA_API
    SEARCH --> CHROMADB
    CALLGRAPH --> GHIDRA_API
    
    GHIDRA_API --> PROGRAM
    GHIDRA_API --> DECOMPILER
```

Sources: [src/pyghidra_mcp/mcp_tools.py:110-148](), [src/pyghidra_mcp/mcp_tools.py:178-205](), [src/pyghidra_mcp/mcp_tools.py:236-261]()

### Tool-to-Implementation Mapping

```mermaid
graph TB
    subgraph "MCP Tool Names (mcp_tools.py)"
        DECOMP_TOOL["decompile_function"]
        SEARCH_TOOL["search_code"]  
        CALL_TOOL["gen_callgraph"]
    end
    
    subgraph "GhidraTools Class Methods (tools.py)"
        DECOMP_METHOD["GhidraTools.decompile_function_by_name_or_addr()"]
        SEARCH_METHOD["GhidraTools.search_code()"]
        CALL_METHOD["ghidrecomp.callgraph.gen_callgraph()"]
    end
    
    subgraph "Ghidra Java API / Logic"
        DECOMPILER_API["DecompInterface.decompileFunction()"]
        VECTOR_SEARCH["IndexingMixin.search_code()"]
        CALL_API["Function.getCallingFunctions()"]
    end
    
    subgraph "Data Models (models.py)"
        DECOMP_MODEL["DecompiledFunction"]
        SEARCH_MODEL["CodeSearchResults"] 
        CALL_MODEL["CallGraphResult"]
    end
    
    DECOMP_TOOL --> DECOMP_METHOD
    SEARCH_TOOL --> SEARCH_METHOD
    CALL_TOOL --> CALL_METHOD
    
    DECOMP_METHOD --> DECOMPILER_API
    SEARCH_METHOD --> VECTOR_SEARCH
    CALL_METHOD --> CALL_API
    
    DECOMP_METHOD --> DECOMP_MODEL
    SEARCH_METHOD --> SEARCH_MODEL
    CALL_METHOD --> CALL_MODEL
```

Sources: [src/pyghidra_mcp/mcp_tools.py:127-148](), [src/pyghidra_mcp/mcp_tools.py:197-205](), [src/pyghidra_mcp/tools.py:11-12]()

## Function Decompilation

The `decompile_function` tool provides access to Ghidra's decompiler, converting machine code into readable pseudo-C. It supports batch processing and rich metadata attachment.

### Tool Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `binary_name` | string | Yes | Unique identifier for the target binary. |
| `name_or_address` | string \| list[str] | Yes | Single target or list for batch decompilation. |
| `include_callees` | boolean | No | Attach list of functions called by this target. |
| `include_strings` | boolean | No | Attach referenced strings. |
| `include_xrefs` | boolean | No | Attach cross-references (calls to this function). |
| `timeout_sec` | integer | No | Decompiler timeout per function (default: 30). |

### Implementation Details
The tool uses `GhidraTools.decompile_function_by_name_or_addr` [src/pyghidra_mcp/mcp_tools.py:133](), which internally interacts with the `DecompInterface` [src/pyghidra_mcp/tools.py:75](). If a list is provided, it iterates through targets, returning a list of `DecompiledFunction` models [src/pyghidra_mcp/mcp_tools.py:142-148]().

### Usage Example
```python
# Batch decompile with xrefs
results = await session.call_tool(
    "decompile_function",
    {
        "binary_name": "my_bin",
        "name_or_address": ["main", "0x00401234"],
        "include_xrefs": True
    }
)
```
Sources: [src/pyghidra_mcp/mcp_tools.py:111-148](), [tests/integration/test_decompile_function.py:38-63]()

## Code Search

The `search_code` tool allows for searching through decompiled pseudo-C using either exact matches or semantic vector similarity.

### Search Modes
- `LITERAL`: Performs an exact substring match against the decompiled source [src/pyghidra_mcp/mcp_tools.py:191]().
- `SEMANTIC`: Uses ChromaDB vector embeddings to find code that is logically similar to the query, even if variable names or structures differ [src/pyghidra_mcp/mcp_tools.py:191]().

### Tool Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | Yes | The code snippet or keywords to search for. |
| `search_mode` | "semantic" \| "literal" | No | Defaults to `semantic`. |
| `limit` | integer | No | Max results to return (default: 5). |
| `similarity_threshold` | float | No | Minimum score for semantic matches (0.0 to 1.0). |
| `include_full_code` | boolean | No | If true, returns the entire function body. |

### Return Model: `CodeSearchResults`
Returns a `CodeSearchResults` object containing a list of `CodeSearchResult` items. Each result includes the `function_name`, `similarity` score, and the `code` snippet [src/pyghidra_mcp/mcp_tools.py:188-205]().

Sources: [src/pyghidra_mcp/mcp_tools.py:178-205](), [tests/integration/test_search_code.py:60-105]()

## Call Graph Generation

The `gen_callgraph` tool generates a directed graph of function relationships (callers and callees).

### Configuration Enums
- **CallGraphDirection**: 
  - `calling`: Shows functions that the target function calls (callees).
  - `called_by`: Shows functions that call the target function (callers).
  - `both`: Shows both directions.
- **CallGraphDisplayType**:
  - `flow`: A structured representation of the call sequence.
  - `tree`: A hierarchical tree representation.

### Tool Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `binary_name` | string | Yes | Target binary. |
| `function_name` | string | Yes | Entry point for the graph. |
| `direction` | string | No | `calling`, `called_by`, or `both`. |
| `display_type` | string | No | `flow` or `tree`. |
| `depth` | integer | No | How many levels to traverse (default: 2). |

### Data Flow
The tool invokes `ghidrecomp.callgraph.gen_callgraph` [src/pyghidra_mcp/tools.py:11](), which traverses the Ghidra `FunctionManager` to resolve relationships. The results are encapsulated in a `CallGraphResult` model [src/pyghidra_mcp/mcp_tools.py:259]().

Sources: [src/pyghidra_mcp/mcp_tools.py:236-261](), [tests/integration/test_gen_callgraph.py:10-50]()

## Error Handling

All tools are wrapped with the `@mcp_error_handler` decorator [src/pyghidra_mcp/mcp_tools.py:76](). This ensures that:
1. `ValueError` is translated to `INVALID_PARAMS` (-32602) [src/pyghidra_mcp/mcp_tools.py:83-84]().
2. Internal exceptions are caught and reported as `INTERNAL_ERROR` with a descriptive action name (e.g., "Error decompiling function") [src/pyghidra_mcp/mcp_tools.py:87]().
3. Batch operations in `decompile_function` do not fail the entire request; individual function errors are captured in the `error` field of the `DecompiledFunction` model [src/pyghidra_mcp/mcp_tools.py:147]().

Sources: [src/pyghidra_mcp/mcp_tools.py:76-103](), [src/pyghidra_mcp/mcp_tools.py:142-148]()

---

# Page: Search and Discovery Tools

# Search and Discovery Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/tools.py](src/pyghidra_mcp/tools.py)
- [tests/integration/test_list_exports.py](tests/integration/test_list_exports.py)
- [tests/integration/test_list_imports.py](tests/integration/test_list_imports.py)
- [tests/integration/test_list_xrefs.py](tests/integration/test_list_xrefs.py)
- [tests/integration/test_project_info.py](tests/integration/test_project_info.py)
- [tests/integration/test_search_strings.py](tests/integration/test_search_strings.py)
- [tests/integration/test_stdio_client.py](tests/integration/test_stdio_client.py)

</details>



This page documents five search and discovery tools: `search_symbols_by_name`, `search_strings`, `list_exports`, `list_imports`, and `list_cross_references`. These tools enable clients to locate symbols, strings, and external dependencies, and to trace code and data cross-references within analyzed binaries.

For `search_code` (dual-mode semantic/literal code search), `decompile_function`, and `gen_callgraph`, see page 4.1. For project-level operations, see page 4.3.

---

## Search Capabilities Overview

These five tools are implemented as MCP handlers in `mcp_tools.py` and delegate to the `GhidraTools` class in `tools.py`. `search_strings` uses ChromaDB's `strings_collection` for hybrid literal/semantic matching. All other tools query Ghidra's `SymbolTable` or `ReferenceManager` APIs directly.

**Tool-to-backend mapping**

```mermaid
flowchart TB
    Client["MCP Client"]

    subgraph SearchTools["Search and Discovery Tools (mcp_tools.py)"]
        SearchSymbols["search_symbols_by_name"]
        SearchStrings["search_strings"]
        ListExports["list_exports"]
        ListImports["list_imports"]
        ListCrossRefs["list_cross_references"]
    end

    subgraph GhidraToolsLayer["GhidraTools (tools.py)"]
        GTSearchSymbols["search_symbols_by_name()"]
        GTSearchStrings["search_strings()"]
        GTListExports["list_exports()"]
        GTListImports["list_imports()"]
        GTListCrossRefs["list_cross_references()"]
    end

    subgraph Backend["Backend Services"]
        StringsCollection["strings_collection<br/>(ChromaDB Collection)"]
        SymbolTable["SymbolTable<br/>(Ghidra API)"]
        ReferenceManager["ReferenceManager<br/>(Ghidra API)"]
    end

    SearchSymbols --> GTSearchSymbols
    SearchStrings --> GTSearchStrings
    ListExports --> GTListExports
    ListImports --> GTListImports
    ListCrossRefs --> GTListCrossRefs

    Client --> SearchSymbols
    Client --> SearchStrings
    Client --> ListExports
    Client --> ListImports
    Client --> ListCrossRefs

    GTSearchStrings -->|"$contains"| StringsCollection
    GTSearchStrings -->|"query_texts"| StringsCollection

    GTSearchSymbols --> SymbolTable
    GTListExports --> SymbolTable
    GTListImports --> SymbolTable
    GTListCrossRefs --> SymbolTable
    GTListCrossRefs --> ReferenceManager
```

**Sources:** [src/pyghidra_mcp/mcp_tools.py:151-324](), [src/pyghidra_mcp/tools.py:288-372](), [src/pyghidra_mcp/tools.py:574-613]()

---

## search_symbols_by_name: Symbol Discovery

The `search_symbols_by_name` tool searches for symbols by regex pattern. This includes functions, labels, variables, classes, and namespaces.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary_name` | `str` | *required* | Name of the binary to search within |
| `query` | `str` | *required* | Regex pattern (case-insensitive) to search for in symbol names |
| `functions_only`| `bool` | `False` | If True, excludes non-function symbols |
| `offset` | `int` | `0` | Number of results to skip |
| `limit` | `int` | `25` | Maximum number of results to return |

### Return Type: SymbolSearchResults

The `SymbolSearchResults` model [src/pyghidra_mcp/models.py:149-155]() contains a list of `SymbolInfo` objects:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Symbol name |
| `address` | `str` | Memory address of the symbol |
| `type` | `str` | Symbol type (Function, Label, etc.) |
| `namespace` | `str` | Parent namespace |
| `source` | `str` | Symbol source (USER_DEFINED, IMPORTED, ANALYSIS, etc.) |
| `refcount` | `int` | Number of references to this symbol |
| `external` | `bool` | Whether the symbol is external |

### Implementation

The tool calls `GhidraTools.search_symbols_by_name()` [src/pyghidra_mcp/tools.py:288-317](). It iterates through all symbols in the `SymbolTable` and applies a regex filter.

```python
# From tools.py:302-308
for symbol in symbols:
    if functions_only and not fm.getFunctionAt(symbol.getAddress()):
        continue
    if not re.search(query, symbol.getName(), re.IGNORECASE):
        continue
    # ... build SymbolInfo ...
```

**Sources:** [src/pyghidra_mcp/tools.py:288-317](), [src/pyghidra_mcp/mcp_tools.py:151-174](), [src/pyghidra_mcp/models.py:149-155]()

---

## search_strings: Hybrid String Search

The `search_strings` tool searches for string literals within the binary using a hybrid approach: literal `$contains` matching followed by semantic vector search to fill remaining result slots.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary_name` | `str` | *required* | Name of the binary to search within |
| `query` | `str` | *required* | String query to search for |
| `limit` | `int` | `100` | Maximum total results to return |

### Return Type: StringSearchResults

The `StringSearchResults` model [src/pyghidra_mcp/models.py:171-174]() contains a list of `StringSearchResult` objects:

| Field | Type | Description |
|-------|------|-------------|
| `value` | `str` | The string value found |
| `address` | `str` | Memory address where the string is located |
| `similarity` | `float` | Similarity score (1.0 for exact, <1.0 for semantic) |

### Hybrid Search Implementation

The search executes in two phases within `GhidraTools.search_strings()` [src/pyghidra_mcp/tools.py:574-613]():

**Phase 1: Literal Matching**
```python
# From tools.py:584-597
results = self.program_info.strings_collection.get(
    where_document={"$contains": query}, limit=limit
)
```

**Phase 2: Semantic Matching** (for remaining slots)
```python
# From tools.py:599-610
# Reduce limit by number of literal results already found
limit -= len(results["documents"])
if limit > 0:
    results = self.program_info.strings_collection.query(query_texts=[query], n_results=limit)
```

**Sources:** [src/pyghidra_mcp/tools.py:574-613](), [src/pyghidra_mcp/mcp_tools.py:327-347](), [src/pyghidra_mcp/models.py:157-174]()

---

## list_exports: Export Enumeration

The `list_exports` tool retrieves exported functions and symbols with optional regex filtering.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary_name` | `str` | *required* | Name of the binary to inspect |
| `query` | `str` | `".*"` | Regex pattern to match export names |
| `offset` | `int` | `0` | Number of results to skip |
| `limit` | `int` | `25` | Maximum number of results to return |

### Return Type: ExportInfos

The `ExportInfos` model [src/pyghidra_mcp/models.py:61-64]() contains a list of `ExportInfo` objects:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Export name |
| `address` | `str` | Memory address of the export |

### Implementation

Exports are identified by checking if symbols are external entry points in `GhidraTools.list_exports()` [src/pyghidra_mcp/tools.py:318-331]().

**Sources:** [src/pyghidra_mcp/tools.py:318-331](), [src/pyghidra_mcp/mcp_tools.py:242-272](), [tests/integration/test_list_exports.py:21-57]()

---

## list_imports: Import Enumeration

The `list_imports` tool retrieves imported functions and symbols.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary_name` | `str` | *required* | Name of the binary to inspect |
| `query` | `str` | `".*"` | Regex pattern to match import names |
| `offset` | `int` | `0` | Number of results to skip |
| `limit` | `int` | `25` | Maximum number of results to return |

### Return Type: ImportInfos

The `ImportInfos` model [src/pyghidra_mcp/models.py:72-75]() contains a list of `ImportInfo` objects:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Import name |
| `library` | `str` | Name of the library from which the symbol is imported |

### Implementation

Imports are retrieved from Ghidra's external symbols via `GhidraTools.list_imports()` [src/pyghidra_mcp/tools.py:332-346]().

**Sources:** [src/pyghidra_mcp/tools.py:332-346](), [src/pyghidra_mcp/mcp_tools.py:274-304](), [tests/integration/test_list_imports.py:17-55]()

---

## list_cross_references: Cross-Reference Lookup

The `list_cross_references` tool finds all references to a given function, symbol, or address.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary_name` | `str` | *required* | Name of the binary to search in |
| `name_or_address` | `str \| list[str]` | *required* | Target(s) to find references for |

### Return Type: list[CrossReferenceInfos]

Returns a list of `CrossReferenceInfos` [src/pyghidra_mcp/models.py:102-107](), one per target.

| Field | Type | Description |
|-------|------|-------------|
| `target` | `str` | The requested name or address |
| `cross_references`| `list[CrossReferenceInfo]` | List of found references |
| `error` | `str \| None` | Error message if resolution failed for this target |

### Symbol Resolution and Error Behavior

The tool resolves targets via `GhidraTools.list_xrefs()` [src/pyghidra_mcp/tools.py:347-372]().

**Symbol resolution and cross-reference collection path**

```mermaid
flowchart TD
    Input["name_or_address"]
    FindSym["find_symbol()<br/>tools.py:181-198"]
    LookupSyms["_lookup_symbols(exact=True, partial=True)<br/>tools.py:126-172"]
    TryAddr["AddressFactory.getAddress()"]
    NameMatch["Symbol name matching<br/>(exact then partial)"]
    GetAddr["sym.getAddress()"]
    RefManager["ReferenceManager.getReferencesTo(addr)<br/>tools.py:358"]
    FuncContaining["FunctionManager.getFunctionContaining()<br/>tools.py:361-363"]
    BuildResult["CrossReferenceInfo<br/>(function_name, from_address, to_address, type)"]

    Input --> FindSym
    FindSym --> LookupSyms
    LookupSyms --> TryAddr
    TryAddr -->|"valid address"| GetAddr
    TryAddr -->|"not an address"| NameMatch
    NameMatch --> GetAddr
    GetAddr --> RefManager
    RefManager --> FuncContaining
    FuncContaining --> BuildResult
```

**Sources:** [src/pyghidra_mcp/tools.py:347-372](), [src/pyghidra_mcp/mcp_tools.py:306-324](), [tests/integration/test_list_xrefs.py:12-71]()

---

## ChromaDB Collection Architecture

`search_strings` depends on `program_info.strings_collection`, a ChromaDB `Collection` populated during binary analysis.

**`strings_collection` initialization and usage path**

```mermaid
flowchart TB
    Analysis["analyze_program()<br/>context.py"]
    InitChroma["_init_all_chroma_collections()<br/>context.py"]
    InitStrings["_init_chroma_strings_collection_for_program()<br/>context.py"]
    GetStrings["GhidraTools.get_all_strings()<br/>tools.py:265-286"]
    StringAdd["strings_collection.add()<br/>(documents=string_values, metadatas={address})"]
    StringsCol["program_info.strings_collection<br/>(chromadb.Collection)"]
    SearchStrings["search_strings()<br/>tools.py:574-613"]

    Analysis --> InitChroma
    InitChroma --> InitStrings
    InitStrings --> GetStrings
    GetStrings --> StringAdd
    StringAdd --> StringsCol
    StringsCol --> SearchStrings
```

**Sources:** [src/pyghidra_mcp/context.py:576-635](), [src/pyghidra_mcp/tools.py:265-286](), [src/pyghidra_mcp/tools.py:574-613]()

---

## Error Handling and Fallback Behavior

All search tools use the `@mcp_error_handler` decorator [src/pyghidra_mcp/mcp_tools.py:76-103]() for consistent error handling.

| Error Type | MCP Error Code | Example Scenario |
|------------|----------------|------------------|
| `ValueError` | `INVALID_PARAMS` | Invalid binary name, missing required parameter |
| Generic `Exception` | `INTERNAL_ERROR` | Unexpected errors during search execution |

**Sources:** [src/pyghidra_mcp/mcp_tools.py:76-103](), [src/pyghidra_mcp/mcp_tools.py:110-347]()

---

# Page: Project Management Tools

# Project Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/context.py](src/pyghidra_mcp/context.py)
- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/project_spec.py](src/pyghidra_mcp/project_spec.py)
- [tests/integration/test_delete_project_binary.py](tests/integration/test_delete_project_binary.py)
- [tests/integration/test_import_binaries.py](tests/integration/test_import_binaries.py)
- [tests/integration/test_import_binary.py](tests/integration/test_import_binary.py)
- [tests/integration/test_list_project_binary_metadata.py](tests/integration/test_list_project_binary_metadata.py)
- [tests/unit/test_project_spec.py](tests/unit/test_project_spec.py)

</details>



This page documents the four MCP tools that manage the lifecycle of binaries within a Ghidra project: `list_project_binaries`, `list_project_binary_metadata`, `import_binary`, and `delete_project_binary`. These tools operate at the project level rather than on individual binary analysis artifacts. For tools that analyze or search within a specific binary, see [Binary Analysis Tools](#4.1) and [Search and Discovery Tools](#4.2). For configuration options such as `--project-name` and `--project-path`, see [Configuration Reference](#7).

---

## Tool Overview

| Tool | Handler Function | Sync/Async | Return Type |
|---|---|---|---|
| `list_project_binaries` | `list_project_binaries` in `mcp_tools.py` | Sync | `ProgramInfos` |
| `list_project_binary_metadata` | `list_project_binary_metadata` in `mcp_tools.py` | Sync | `dict` |
| `import_binary` | `import_binary` in `mcp_tools.py` | Sync (import is backgrounded) | `str` |
| `delete_project_binary` | `delete_project_binary` in `mcp_tools.py` | Async | `str` |

All four handlers are wrapped with `@mcp_error_handler`, which translates `ValueError` into `INVALID_PARAMS` and all other exceptions into `INTERNAL_ERROR`. See [API Reference](#4) for the general error-handling pattern.

Sources: [src/pyghidra_mcp/mcp_tools.py:76-104](), [src/pyghidra_mcp/mcp_tools.py:209-239](), [src/pyghidra_mcp/mcp_tools.py:444-458]()

---

## Ghidra Project Storage and Artifact Layout

When `PyGhidraContext` is initialized, it creates or opens a Ghidra project on disk and places all pyghidra-mcp artifacts in a sibling directory named `{project_name}-pyghidra-mcp`.

**Artifact directory structure for a project named `my_project`:**

```
<project_path>/
├── my_project.gpr          # Ghidra project file
├── my_project.rep/         # Ghidra project repository (binary data)
└── my_project-pyghidra-mcp/
    ├── chromadb/           # Persistent ChromaDB vector store (code + strings)
    ├── gzfs/               # Packed GZF snapshots of analyzed binaries
    └── symbols/            # Local PDB/symbol store (Windows binaries)
```

The `pyghidra_mcp_dir` attribute on `PyGhidraContext` points to the `{project_name}-pyghidra-mcp` directory. The `gzfs_path` is derived from it.

**Artifact Directory Initialization Diagram**

```mermaid
flowchart TD
    A["PyGhidraContext.__init__"] --> B["_get_or_create_project()"]
    B --> C["GhidraProject.openProject() or createProject()"]
    A --> D["Set pyghidra_mcp_dir\n= project_path / {project_name}-pyghidra-mcp"]
    D --> E["_init_indexing_state()"]
    D --> F["gzfs_path.mkdir(parents=True)"]
    E --> G["IndexingMixin.setup_chroma()"]
    G --> H["chromadb.PersistentClient(path)"]
    F --> I["saveAsPackedFile() writes .gzf per binary"]
```

Sources: [src/pyghidra_mcp/context.py:100-126](), [src/pyghidra_mcp/context.py:168-192](), [src/pyghidra_mcp/context.py:843-849](), [src/pyghidra_mcp/project_spec.py:26-48]()

---

## Binary Naming Convention: `_gen_unique_bin_name`

Every binary imported into the project is assigned a deterministic unique name by the static method `PyGhidraContext._gen_unique_bin_name`. This prevents collisions when different files share the same filename.

**Formula:**
```
{original_filename}-{first_6_chars_of_SHA1_hash}
```

**Example:** A file named `ls` with SHA1 `a3f8c1...` becomes `ls-a3f8c1`.

This name is what Ghidra uses internally as the program's identifier within the project. The full internal path (including folder hierarchy) is stored as the key in `PyGhidraContext.programs`. For example, the root-level entry for `ls-a3f8c1` is stored under the key `/ls-a3f8c1`.

**Naming and Storage Flow**

```mermaid
flowchart LR
    F["binary file on disk\ne.g. /usr/bin/ls"] -->|"_gen_unique_bin_name(path)"| N["program_name\ne.g. ls-a3f8c1"]
    N --> S["project.importProgram(file)"]
    S --> K["programs dict key\ne.g. /ls-a3f8c1"]
    K --> PI["ProgramInfo object"]
```

Sources: [src/pyghidra_mcp/context.py:521-538](), [src/pyghidra_mcp/context.py:296-321](), [tests/integration/test_delete_project_binary.py:22-25](), [tests/integration/test_import_binary.py:61]()

---

## `.gpr` File Handling

When `--project-path` points to an existing `.gpr` file (rather than a directory), the project name is derived from the file stem (`Path.stem`) and `--project-name` is ignored. Passing both a `.gpr` path and `--project-name` raises a `ValueError` during normalization in `ProjectSpec`.

Internally, `_get_or_create_project` uses a `ProjectLocator` to check if the project exists on disk, then calls either `GhidraProject.openProject()` or `GhidraProject.createProject()`.

Sources: [src/pyghidra_mcp/context.py:168-192](), [src/pyghidra_mcp/project_spec.py:28-40](), [tests/unit/test_project_spec.py:18-20]()

---

## `list_project_binaries`

Returns a summary of every program currently loaded in the project.

**Signature:**
```
list_project_binaries(ctx: Context) -> ProgramInfos
```

**No parameters are required.**

**Return model — `ProgramInfos` (wraps a list of `ProgramInfo`):**

| Field | Type | Source |
|---|---|---|
| `name` | `str` | Key in `PyGhidraContext.programs` (e.g. `/ls-a3f8c1`) |
| `file_path` | `str \| None` | Original path to the binary on disk |
| `load_time` | `float \| None` | Unix timestamp when the program was loaded |
| `analysis_complete` | `bool` | `True` once Ghidra analysis and ChromaDB ingest finish |
| `metadata` | `dict` | Always `{}` in this listing (use `list_project_binary_metadata` for details) |
| `code_collection` | `bool` | `True` if a ChromaDB code collection exists for this binary |
| `strings_collection` | `bool` | `True` if a ChromaDB strings collection exists for this binary |

**Note:** The `analysis_complete` flag is `False` during background analysis and ChromaDB population. Clients should poll this tool to detect when a newly imported binary is ready.

**Implementation detail:** The handler calls `pyghidra_context.list_project_binary_infos()` which iterates `self.programs` to build the model list.

Sources: [src/pyghidra_mcp/mcp_tools.py:209-213](), [src/pyghidra_mcp/context.py:211-231](), [tests/integration/test_import_binary.py:76-82]()

---

## `list_project_binary_metadata`

Returns a detailed metadata dictionary for a single binary.

**Signature:**
```
list_project_binary_metadata(binary_name: str, ctx: Context) -> dict
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `binary_name` | `str` | Yes | The program name as returned by `list_project_binaries` |

**Return value:** A plain `dict` extracted from `ProgramInfo.metadata`. Typical fields populated by Ghidra include:

| Key | Example Value |
|---|---|
| `Executable Location` | `/usr/bin/ls` |
| `Program Name` | `ls-a3f8c1` |
| `Processor` | `x86:LE:64:default` |
| `Compiler` | `gcc` |
| `Endian` | `Little` |
| `Address Size` | `64` |

The handler calls `pyghidra_context.get_program_info(binary_name)`, which ensures the program is loaded and analyzed before returning metadata.

Sources: [src/pyghidra_mcp/mcp_tools.py:216-220](), [tests/integration/test_list_project_binary_metadata.py:30-45]()

---

## `import_binary`

Imports a binary (or an entire directory tree of binaries) into the active Ghidra project and starts analysis in the background.

**Signature:**
```
import_binary(binary_path: str, ctx: Context) -> str
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `binary_path` | `str` | Yes | Absolute path to a binary file or a directory |

**Return value:** A JSON string (via `ImportRequestResult.model_dump_json()`) detailing how many binaries were queued for import and how many were skipped. The operation is **non-blocking**; the binary will not be immediately visible as analyzed.

**Directory import behavior:** If `binary_path` is a directory, `PyGhidraContext.import_binary_backgrounded` identifies all importable candidates. It preserves the directory structure as Ghidra folders.

**Background import flow:**

```mermaid
sequenceDiagram
    participant "MCP Client" as C
    participant "import_binary (mcp_tools)" as H
    participant "import_binary_backgrounded (context)" as IB
    participant "import_executor (ThreadPoolExecutor)" as E
    participant "import_binary (context)" as IM
    participant "analyze_program" as A
    participant "_init_chroma_collections_for_program" as CH

    C->>H: call_tool("import_binary", {binary_path})
    H->>IB: import_binary_backgrounded(binary_path)
    IB->>E: import_executor.submit(import_binary, ...)
    H-->>C: ImportRequestResult (JSON)
    Note over E,CH: Background thread
    E->>IM: import_binary(binary_path, analyze=True)
    IM->>A: analyze_program(program)
    A-->>IM: analysis complete, .gzf saved
    IM->>CH: _init_chroma_collections_for_program(program_info)
    CH-->>IM: code + strings collections ready
    IM-->>E: program_info.ghidra_analysis_complete = True
```

The `import_executor` is a dedicated single-worker `ThreadPoolExecutor` (separate from the main analysis executor), ensuring that Ghidra's restriction on concurrent imports into the same project is respected.

Sources: [src/pyghidra_mcp/mcp_tools.py:444-458](), [src/pyghidra_mcp/context.py:450-465](), [src/pyghidra_mcp/context.py:276-330](), [src/pyghidra_mcp/context.py:358-393](), [src/pyghidra_mcp/context.py:140-142](), [tests/integration/test_import_binary.py:63-70](), [tests/integration/test_import_binaries.py:87-98]()

---

## `delete_project_binary`

Removes a binary from the Ghidra project. The operation is irreversible within the project; the original file on disk is unaffected.

**Signature:**
```
delete_project_binary(binary_name: str, ctx: Context) -> str
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `binary_name` | `str` | Yes | The full program path as returned by `list_project_binaries` (e.g., `/ls-a3f8c1`) |

**Return value:** On success, `"Successfully deleted binary: {binary_name}"`. On failure, raises an `McpError` with `INVALID_PARAMS`.

**Internal deletion sequence** in `PyGhidraContext.delete_program`:
1. Look up the `ProgramInfo` in `self.programs`. Raise `ValueError` if not found.
2. Close the program via `project.close(program)`.
3. Get the `DomainFile` handle and call `delete()`.
4. Remove the entry from `self.programs`.

**Note:** The corresponding ChromaDB collections and `.gzf` snapshot in `gzfs/` are **not** automatically removed by this tool. They remain on disk and will be skipped during future collection initialization if no matching program name is found.

**Deletion Flow Diagram**

```mermaid
flowchart TD
    T["delete_project_binary(binary_name)"] --> G["pyghidra_context.delete_program(binary_name)"]
    G --> LU["programs.get(binary_name)"]
    LU -->|"not found"| E["raise ValueError"]
    LU -->|"found"| C["project.close(program)"]
    C --> D["domainFile.delete()"]
    D --> R["del programs[binary_name]"]
    R --> OK["return True"]
    OK --> S["return 'Successfully deleted binary: ...'"]
    E --> ERR["McpError INVALID_PARAMS"]
```

Sources: [src/pyghidra_mcp/mcp_tools.py:223-239](), [src/pyghidra_mcp/context.py:246-274](), [tests/integration/test_delete_project_binary.py:37-52]()

---

# Page: Memory and Data Access

# Memory and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/tools.py](src/pyghidra_mcp/tools.py)
- [tests/integration/test_read_bytes.py](tests/integration/test_read_bytes.py)

</details>



This section provides technical documentation for the MCP tools that facilitate direct interaction with a binary's memory space and symbol tables. These tools allow LLM agents to inspect raw bytes, analyze exported APIs, and identify external dependencies.

## Overview

The memory and data access layer bridges the gap between Ghidra's internal `Memory` model and the MCP transport. The primary tool, `read_bytes`, enables arbitrary data extraction, while `list_exports` and `list_imports` expose the binary's linkage metadata.

## Memory Reading Implementation

The `read_bytes` tool is implemented in `mcp_tools.py` and backed by the `GhidraTools` class. It allows reading a contiguous block of memory from any initialized memory segment in the Ghidra program.

### read_bytes Tool Detail

**Parameters:**
- `binary_name` (str): The unique identifier for the binary in the current project.
- `address` (str): The starting hex address (e.g., `"00100000"` or `"0x100000"`).
- `size` (int): Number of bytes to read. The system enforces a practical limit to prevent memory exhaustion.

**Implementation Logic:**
1. The `mcp_error_handler` decorator [src/pyghidra_mcp/mcp_tools.py:76-103]() wraps the execution to catch `ValueError` or Ghidra-specific exceptions.
2. `GhidraTools.read_bytes` [src/pyghidra_mcp/tools.py:68]() retrieves the `Address` object via the program's `AddressFactory`.
3. It validates that the requested range is contained within the program's initialized memory blocks.
4. It uses `jpype`'s `JByte` [src/pyghidra_mcp/tools.py:12]() to handle the conversion between Java's signed bytes and Python's byte representation.
5. The result is returned as a `BytesReadResult` [src/pyghidra_mcp/models.py:15]() model, where the data is serialized as a hex string.

### Data Flow: Natural Language to Code Entity

This diagram illustrates how a natural language request for memory is routed through the system components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'Read 4 bytes at 0x100000'"]
    end

    subgraph "Code Entity Space"
        M_TOOL["mcp_tools.py: read_bytes()"]
        G_TOOLS["tools.py: GhidraTools.read_bytes()"]
        CTX["context.py: ProgramInfo.program"]
        G_API["ghidra.program.model.mem.Memory"]
    end

    REQ -->|"JSON-RPC"| M_TOOL
    M_TOOL -->|"calls"| G_TOOLS
    G_TOOLS -->|"accesses"| CTX
    G_TOOLS -->|"invokes"| G_API
    G_API -->|"returns byte[]"| G_TOOLS
    G_TOOLS -->|"hex-encodes"| M_TOOL
```

Sources: [src/pyghidra_mcp/mcp_tools.py:284-301](), [src/pyghidra_mcp/tools.py:612-632]()

## Import and Export Analysis

These tools provide structured access to the binary's symbol table, specifically focusing on the boundaries of the executable.

### list_exports
Identifies symbols defined within the binary that are visible to other modules. This is implemented by iterating through the `SymbolTable` and filtering for symbols where `isExternalEntryPoint()` is true or they reside in specific export sections.

### list_imports
Identifies symbols that the binary expects to be provided by external libraries (e.g., `libc.so`, `kernel32.dll`). It utilizes Ghidra's `ExternalManager` to resolve library names and function signatures.

### Symbol and Data Resolution Topology

```mermaid
flowchart TD
    subgraph "GhidraTools Component"
        direction LR
        GT["GhidraTools Class"]
        LS["_lookup_symbols()"]
        LF["_lookup_functions()"]
    end

    subgraph "Ghidra JVM Entities"
        ST["SymbolTable"]
        FM["FunctionManager"]
        EM["ExternalManager"]
        MEM["Memory"]
    end

    GT --> LS
    GT --> LF
    LS --> ST
    LF --> FM
    GT --> EM
    GT --> MEM

    subgraph "MCP Result Models"
        EI["ExportInfos"]
        II["ImportInfos"]
        BR["BytesReadResult"]
    end

    ST --> EI
    EM --> II
    MEM --> BR
```

Sources: [src/pyghidra_mcp/tools.py:205-235](), [src/pyghidra_mcp/tools.py:539-575](), [src/pyghidra_mcp/tools.py:577-610]()

## Technical Specifications

### Hex Address Format
The system is flexible regarding hex input. Addresses are processed via `AddressFactory.getAddress()`. If a string like `"0x1234"` is provided, the `0x` prefix is handled by the Ghidra API [src/pyghidra_mcp/tools.py:134-138]().

### Memory Containment Validation
Before a read is performed, `GhidraTools` verifies the address range. If a read spans across uninitialized memory or into an invalid address space, Ghidra's `Memory` API will throw a `MemoryAccessException`, which is caught and converted into a `ValueError` by the `mcp_error_handler` [src/pyghidra_mcp/mcp_tools.py:82-88]().

### BytesReadResult Format
The response is a JSON object defined in `models.py`.

| Field | Type | Description |
|-------|------|-------------|
| `data` | `str` | Hex-encoded string of bytes (e.g., `"7f454c46"`) |
| `address` | `str` | The confirmed start address in hex |
| `size` | `int` | The number of bytes returned |

Sources: [src/pyghidra_mcp/models.py:341-345](), [tests/integration/test_read_bytes.py:29-39]()

## Integration Example

When testing the `read_bytes` tool, the system validates platform-specific magic bytes to ensure correct memory mapping. For example, on Linux, a read at the base address typically returns the ELF magic `7f454c46`.

Sources: [tests/integration/test_read_bytes.py:32-39]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/pyghidra_mcp/import_detection.py](src/pyghidra_mcp/import_detection.py)
- [src/pyghidra_mcp/import_planning.py](src/pyghidra_mcp/import_planning.py)

</details>



This guide covers the development infrastructure for contributors working on `pyghidra-mcp`. The project emphasizes automation, reproducibility, and quality through containerized development environments, comprehensive testing, and strict code quality enforcement using `uv`, `ruff`, and `pyright`.

The development workflow is structured around:
- **Containerized Development** ([Development Environment](#5.1)): Pre-configured devcontainer with Ghidra and Python.
- **Testing Infrastructure** ([Testing](#5.2)): Unit and integration test suites with fixture architecture.
- **CI/CD Pipeline** ([CI/CD and Automation](#5.3)): Automated quality checks and publication workflows.
- **Advanced Testing** ([Concurrent Client Testing](#5.4)): Concurrent client testing for stress validation.

## 5.1 Development Environment

The `pyghidra-mcp` project provides a fully-configured development container that includes Ghidra, Python, and all required development tools. This ensures consistency across different development machines and CI/CD pipelines.

### Development Toolchain

The project utilizes modern Python tooling for management and quality:
- **`uv`**: Used for dependency management, virtual environments, and package building [pyproject.toml:57]().
- **`ruff`**: Handles both linting and code formatting [pyproject.toml:94-113]().
- **`pyright`**: Provides static type checking [pyproject.toml:129-131]().
- **`pre-commit`**: Orchestrates local quality gates before code is committed [.pre-commit-config.yaml:1-53]().

### Makefile Workflow

A `Makefile` is provided to simplify common development tasks:

| Make Target | Purpose |
|-------------|---------|
| `make install-dev` | Install project with development dependencies using `uv sync --extra dev` [Makefile:34-36](). |
| `make run` | Start the MCP server via `uv run pyghidra-mcp` [Makefile:39-41](). |
| `make test` | Run both unit and integration tests [Makefile:44-45](). |
| `make lint` | Check code style with `ruff` [Makefile:64-66](). |
| `make format` | Format code and apply auto-fixes with `ruff` [Makefile:68-71](). |
| `make typecheck` | Run type checking [Makefile:73-75](). |
| `make pre-commit-install` | Install the git hooks [Makefile:78-80](). |

For details on setting up the environment, including native ARM64 Ghidra builds, see [Development Environment](#5.1).

**Sources:** [pyproject.toml:43-58](), [Makefile:1-117](), [.pre-commit-config.yaml:1-53]()

## 5.2 Testing

The test suite is divided into unit tests for logic validation and integration tests that verify tool behavior against real binaries.

### Test Structure
- **Unit Tests**: Located in `tests/unit/`, covering models and versioning [.pre-commit-config.yaml:33]().
- **Integration Tests**: Located in `tests/integration/`, these launch the server as a subprocess and call tools over MCP transports [.pre-commit-config.yaml:49-50]().

### Integration Fixtures
The testing framework uses `pytest` fixtures in `tests/integration/conftest.py` to:
1. Compile C patterns into test binaries on-the-fly.
2. Configure `StdioServerParameters` to spawn the `pyghidra-mcp` server with specific binaries or project settings.

For details on fixture design and server subprocess management, see [Testing](#5.2).

**Sources:** [Makefile:47-61](), [.pre-commit-config.yaml:25-52]()

## 5.3 CI/CD and Automation

GitHub Actions automate the lifecycle of the project, from linting to multi-platform testing and PyPI releases.

### Quality and Matrix Testing
The CI pipeline runs a matrix of tests across multiple Ghidra and Python versions. It validates the code against:
- **Linting**: Ruff and Pyright checks.
- **Environment**: Devcontainer-based execution to ensure Ghidra/Python compatibility.
- **Sources**: Testing against both the local repository and the published PyPI package.

### Automated Releases
Workflows handle the automated publication of:
- The main `pyghidra-mcp` package to PyPI.
- The `pyghidra-mcp-cli` companion package.
- Docker images to GitHub Packages.

For details on specific workflow triggers and jobs, see [CI/CD and Automation](#5.3).

**Sources:** [pyproject.toml:1-37](), [pyproject.toml:78-79]()

## 5.4 Concurrent Client Testing

To ensure the server is robust under load, the project includes specialized concurrent testing.

### Concurrency Validation
The `test_concurrent_streamable_client.py` integration test validates the server's ability to handle multiple simultaneous tool calls. It uses a `streamable_server` fixture that implements a "two-gate" readiness check to ensure the server and its ChromaDB collections are fully initialized before clients begin execution.

This test validates:
- Thread safety of the `PyGhidraContext`.
- Robustness of the `streamable-http` transport.
- Correctness of tool responses when invoked concurrently.

For details on the concurrent testing pattern and the readiness check design, see [Concurrent Client Testing](#5.4).

**Sources:** [.pre-commit-config.yaml:49-51](), [Makefile:55-57]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [.github/workflows/devcontainer.json](.github/workflows/devcontainer.json)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [src/pyghidra_mcp/__main__.py](src/pyghidra_mcp/__main__.py)
- [src/pyghidra_mcp/py.typed](src/pyghidra_mcp/py.typed)
- [tests/__init__.py](tests/__init__.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)

</details>



This page covers how to configure a local development environment for contributing to `pyghidra-mcp`: the devcontainer workflow, VS Code launch configurations for debugging the server, and the pre-commit hook pipeline. For information about the test suite itself (fixtures, integration patterns, and test structure), see [Testing](#5.2). For CI/CD automation built on top of this pipeline, see [CI/CD and Automation](#5.3).

---

## Prerequisites

| Requirement | Minimum Version | Notes |
|---|---|---|
| Python | 3.10 | 3.10–3.13 supported |
| Ghidra | Any supported release | `GHIDRA_INSTALL_DIR` must be set |
| uv | latest | Primary package/env manager |
| Java | bundled with Ghidra | Required by pyghidra/jpype |

The `GHIDRA_INSTALL_DIR` environment variable must point to the root of your Ghidra installation before running the server or any tests. All integration tests depend on a live Ghidra JVM.

---

## Devcontainer Setup

The repository ships a ready-made devcontainer that provides a pre-configured Python and Ghidra environment, eliminating all prerequisite installation steps.

**Devcontainer configuration:** [.devcontainer/devcontainer.json:1-38]()

The container is based on the `ghcr.io/clearbluejar/ghidra-python:12.0ghidra3.13python-bookworm` image [.devcontainer/devcontainer.json:6-6](), which bundles Ghidra and Python 3.13. After the container is created, VS Code automatically runs the post-create script [.devcontainer/devcontainer.json:29-32]().

**Post-create script:** [.devcontainer/post-create.sh:1-40]()

The script performs these steps in order:

1.  Create and activate `.venv` [.devcontainer/post-create.sh:2-3]().
2.  Upgrade `pip` and install `uv` [.devcontainer/post-create.sh:6-9]().
3.  Install local workspace and dev requirements using `pip install -e ".[dev]"` [.devcontainer/post-create.sh:12-12]().
4.  [aarch64 only] Build Ghidra native binaries [.devcontainer/post-create.sh:15-24]().
5.  [x86_64 only] Install missing apt packages: `libxtst6`, `libxi-dev` [.devcontainer/post-create.sh:27-29]().

### aarch64 / Apple Silicon Note

On ARM64 hosts, Ghidra requires native binaries to be compiled before it can run headlessly. The post-create script detects this automatically using `uname -a | grep -q 'aarch64'` [.devcontainer/post-create.sh:15-15]().

For Ghidra versions prior to 11.2, the script calls `$GHIDRA_INSTALL_DIR/support/buildNatives` [.devcontainer/post-create.sh:18-18](). For Ghidra 11.2+, it switches to `gradle buildNatives` inside `$GHIDRA_INSTALL_DIR/support/gradle/` [.devcontainer/post-create.sh:21-23](). This step is skipped on x86_64 hosts in favor of installing GUI-related libraries [.devcontainer/post-create.sh:27-29]().

**Devcontainer flow diagram:**

```mermaid
flowchart TD
    A["Open repo in VS Code"] --> B["Reopen in Container"]
    B --> C["Pull ghidra-python image"]
    C --> D["Run post-create.sh"]
    D --> E["python3 -m venv .venv"]
    E --> F["pip install -e .[dev]"]
    F --> G{"uname -a | grep aarch64?"}
    G -- "yes" --> H["buildNatives or gradle buildNatives"]
    G -- "no" --> I["apt install libxtst6 libxi-dev"]
    H --> J["Environment ready"]
    I --> J
```

Sources: [.devcontainer/devcontainer.json:1-38](), [.devcontainer/post-create.sh:1-40]()

---

## Manual Setup (Without Devcontainer)

If you are not using the devcontainer, replicate the post-create steps manually:

```bash
# 1. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install the package in editable mode with dev dependencies
pip install -e ".[dev]"

# 3. Set Ghidra path
export GHIDRA_INSTALL_DIR=/path/to/ghidra
```

Key dev-only packages included in the `[dev]` install (managed by `uv` or `pip`) include `pytest`, `ruff`, `pyright`, and `pre-commit`.

---

## VS Code Extensions

The devcontainer pre-installs four VS Code extensions [.devcontainer/devcontainer.json:18-23]():

| Extension ID | Role |
|---|---|
| `ms-python.python` | Python language support |
| `ms-python.vscode-pylance` | Pylance type checking UI |
| `yzhang.markdown-all-in-one` | Markdown editing |
| `charliermarsh.ruff` | Ruff linting/formatting integration |

The workspace `.vscode/settings.json` [.vscode/settings.json:1-14]() configures Ruff as the default formatter with format-on-save and auto-fix enabled [.vscode/settings.json:3-13]().

---

## VS Code Launch Configurations

Four launch configurations are defined in [.vscode/launch.json:1-52]():

**Diagram: Launch Configurations and Their Targets**

```mermaid
graph LR
    A["launch.json"] --> B["pyghidra /bin/ls server"]
    A --> C["pyghidra streamablehttp server"]
    A --> D["Python: Current File (with pytest)"]
    A --> E["Python: Pytest"]

    B --> F["src/pyghidra_mcp/server.py\nargs: /bin/ls"]
    C --> G["src/pyghidra_mcp/server.py\nargs: --transport streamable-http"]
    D --> H["${file}\npurpose: debug-test\nenv: GHIDRA_INSTALL_DIR=/ghidra"]
    E --> I[".venv/bin/pytest\nargs: ${file}\nenv: GHIDRA_INSTALL_DIR=/ghidra"]
```

| Config Name | Program | Args | Use Case |
|---|---|---|---|
| `pyghidra /bin/ls server` | `src/pyghidra_mcp/server.py` | `/bin/ls` | Debug server with a real binary loaded [.vscode/launch.json:8-15]() |
| `pyghidra streamablehttp server` | `src/pyghidra_mcp/server.py` | `--transport streamable-http` | Debug HTTP transport mode [.vscode/launch.json:17-24]() |
| `Python: Current File (with pytest)` | `${file}` | — | Debug a specific test file [.vscode/launch.json:26-36]() |
| `Python: Pytest` | `${workspaceFolder}/.venv/bin/pytest` | `${file}` | Run pytest on the open file [.vscode/launch.json:38-51]() |

All configurations set `justMyCode: false` to allow stepping into library code (including `pyghidra` and `jpype` internals). The test configurations set `GHIDRA_INSTALL_DIR: "/ghidra"`, which is the standard path within the devcontainer [.vscode/launch.json:34-34](), [.vscode/launch.json:48-48]().

Sources: [.vscode/launch.json:1-52]()

---

## Pre-commit Hook Pipeline

Pre-commit hooks are defined in [.pre-commit-config.yaml:1-53](). Hooks execute in sequence on every commit to ensure code quality:

**Diagram: Pre-commit Pipeline**

```mermaid
flowchart LR
    A["git commit"] --> B["ruff\n(astral-sh/ruff-pre-commit)"]
    B --> C["ruff-format"]
    C --> D["pyright\nuv run pyright src/"]
    D --> E["pytest-unit\nuv run pytest tests/unit/"]
    E --> F["pytest-integration\nuv run pytest tests/integration/test_concurrent_streamable_client.py"]
    F --> G["commit proceeds"]

    B -- "failure" --> FAIL["commit blocked"]
    C -- "failure" --> FAIL
    D -- "failure" --> FAIL
    E -- "failure" --> FAIL
    F -- "failure" --> FAIL
```

| Hook ID | Tool | Scope | Command |
|---|---|---|---|
| `ruff` | Ruff linter | All staged files | `ruff --fix` [.pre-commit-config.yaml:8-9]() |
| `ruff-format` | Ruff formatter | All staged files | `ruff-format` [.pre-commit-config.yaml:10-10]() |
| `pyright` | Pyright type checker | `src/` directory | `uv run pyright src/` [.pre-commit-config.yaml:15-22]() |
| `pytest-unit` | pytest | `tests/unit/` | `uv run pytest tests/unit/ --doctest-modules` [.pre-commit-config.yaml:27-33]() |
| `pytest-integration` | pytest | Integration smoke test | `uv run pytest tests/integration/test_concurrent_streamable_client.py` [.pre-commit-config.yaml:39-52]() |

The `ruff` hooks use the `astral-sh/ruff-pre-commit` repo [.pre-commit-config.yaml:5-6](), while the type checking and testing hooks are `local` hooks that utilize `uv run` to ensure they run against the correct Python version (3.13) and environment [.pre-commit-config.yaml:13-53]().

Note that the integration hook runs only `test_concurrent_streamable_client.py` as a lightweight smoke test [.pre-commit-config.yaml:35-40](), rather than the full suite, to keep commit latency low.

Sources: [.pre-commit-config.yaml:1-53]()

---

## Toolchain Summary

**Diagram: Dev Toolchain and File Associations**

```mermaid
graph TD
    subgraph "Code Quality"
        ruff["ruff\n.pre-commit-config.yaml"]
        pyright["pyright\n.pre-commit-config.yaml"]
    end

    subgraph "Testing"
        pytest["pytest\ntests/unit/\ntests/integration/"]
    end

    subgraph "Automation"
        precommit[".pre-commit-config.yaml"]
        uv["uv\n(hook runner)"]
    end

    subgraph "IDE"
        vscode_launch[".vscode/launch.json"]
        vscode_settings[".vscode/settings.json"]
        devcontainer[".devcontainer/devcontainer.json"]
        post_create[".devcontainer/post-create.sh"]
    end

    precommit --> ruff
    precommit --> pyright
    precommit --> pytest
    precommit --> uv
    uv --> ruff
    uv --> pyright
    uv --> pytest
    vscode_settings --> ruff
    devcontainer --> post_create
    post_create --> pytest
```

Sources: [.pre-commit-config.yaml:1-53](), [.vscode/launch.json:1-52](), [.vscode/settings.json:1-14](), [.devcontainer/devcontainer.json:1-38](), [.devcontainer/post-create.sh:1-40]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/test_rename_variable.py](tests/integration/test_rename_variable.py)
- [tests/integration/test_search_symbols.py](tests/integration/test_search_symbols.py)
- [tests/unit/test_comment_resolution.py](tests/unit/test_comment_resolution.py)
- [tests/unit/test_mcp_tools.py](tests/unit/test_mcp_tools.py)
- [tests/unit/test_models.py](tests/unit/test_models.py)
- [tests/unit/test_search_regex.py](tests/unit/test_search_regex.py)
- [tests/unit/test_transactions.py](tests/unit/test_transactions.py)
- [tests/unit/test_version.py](tests/unit/test_version.py)

</details>



This page describes the test suite structure for pyghidra-mcp: where tests live, how they are organized, what fixtures exist, and how integration tests launch the server and exercise tools over stdio. For information about the CI pipelines that execute these tests automatically, see [CI/CD and Automation](#5.3). For the specialized concurrent client test, see [Concurrent Client Testing](#5.4).

---

## Overview

The test suite is split into two layers:

| Layer | Directory | Dependencies |
|---|---|---|
| Unit | `tests/unit/` | Pure Python, no Ghidra, no subprocess |
| Integration | `tests/integration/` | Live Ghidra install, `gcc`, running server subprocess |

Unit tests are fast and have no environmental requirements beyond the package itself. Integration tests require a Ghidra installation (resolved via `ghidra_env` fixture [tests/integration/conftest.py:39-58]()), a working `gcc` compiler, and enough memory to run the Ghidra JVM.

---

## Unit Tests

### Model Verification

[tests/unit/test_models.py:1-319]()

This file tests every Pydantic model in `pyghidra_mcp.models` in isolation. Each test constructs a model with known field values and asserts round-trip correctness.

| Test Function | Model(s) Verified |
|---|---|
| `test_decompiled_function_model` | `DecompiledFunction` [tests/unit/test_models.py:25-36]() |
| `test_program_info_model` | `ProgramInfo` [tests/unit/test_models.py:58-76]() |
| `test_symbol_info_model` | `SymbolInfo` [tests/unit/test_models.py:184-206]() |
| `test_cross_reference_info_model` | `CrossReferenceInfo` [tests/unit/test_models.py:147-159]() |

Sources: [tests/unit/test_models.py:1-319]()

### Logic and State Tests

- **`test_version.py`**: Verifies `__version__` in `__init__.py` matches `pyproject.toml` [tests/unit/test_version.py:1-11]().
- **`test_transactions.py`**: Validates the `ghidra_transaction` context manager. It ensures transactions are committed on success [tests/unit/test_transactions.py:18-25]() and rolled back on exceptions [tests/unit/test_transactions.py:28-36]().
- **`test_search_regex.py`**: Uses extensive mocking of `GhidraTools` and Ghidra API symbols/functions [tests/unit/test_search_regex.py:10-59]() to verify regex search logic, including anchored matches (`^main$`) [tests/unit/test_search_regex.py:82-88]() and case-insensitivity [tests/unit/test_search_regex.py:105-111]().
- **`test_mcp_tools.py`**: Tests the tool handlers in `mcp_tools.py` by mocking the `PyGhidraContext` and `GhidraTools` layers. It verifies that tool calls correctly route to the underlying abstraction [tests/unit/test_mcp_tools.py:74-107]() and handle timeouts via `asyncio.to_thread` [tests/unit/test_mcp_tools.py:181-212]().

Sources: [tests/unit/test_version.py:1-11](), [tests/unit/test_transactions.py:1-36](), [tests/unit/test_search_regex.py:1-174](), [tests/unit/test_mcp_tools.py:1-225]()

---

## Integration Tests

Integration tests launch the MCP server as a subprocess via `StdioServerParameters`, then connect using `stdio_client`, establish a `ClientSession`, call tools, and validate responses.

### Test Binary Compilation Patterns

The `conftest.py` file contains fixtures that compile C source code at runtime to create real ELF or Mach-O binaries for analysis.

**`test_binary` fixture** ([tests/integration/conftest.py:61-98]()):
Compiles a standard C program containing `function_one`, `function_two`, and `main`.

**`test_shared_object` fixture** ([tests/integration/conftest.py:101-146]()):
Compiles a shared library (`.so` or `.dylib`) using `-fPIC -shared` or `-dynamiclib`.

**`variable_test_binary` fixture** ([tests/integration/test_rename_variable.py:68-99]()):
A specialized binary containing functions with specific parameters (`int count`) used to test renaming and type-setting tools.

Sources: [tests/integration/conftest.py:61-146](), [tests/integration/test_rename_variable.py:68-99]()

### `StdioServerParameters` Configurations

Fixtures in `conftest.py` define how the server is spawned. All use `python -m pyghidra_mcp` [tests/integration/conftest.py:164-167]().

| Fixture | Arguments | Purpose |
|---|---|---|
| `server_params` | `--wait-for-analysis <bin>` | Standard analysis test [tests/integration/conftest.py:176-189]() |
| `server_params_no_thread` | `--no-threaded <bin>` | Sequential analysis for index-dependent tests [tests/integration/conftest.py:192-205]() |
| `variable_server_params` | `--wait-for-analysis <var_bin>` | For renaming/type tools [tests/integration/test_rename_variable.py:102-117]() |

Sources: [tests/integration/conftest.py:161-222](), [tests/integration/test_rename_variable.py:102-117]()

---

### Key Integration Tests

#### Variable and Type Manipulation
[tests/integration/test_rename_variable.py:120-200]()

This test exercises the write-back capabilities of the server. It resolves a function name [tests/integration/test_rename_variable.py:125](), calls `rename_variable` to change a parameter from `count` to `item_count` [tests/integration/test_rename_variable.py:127-135](), and uses `set_variable_type` to change its type to `long` [tests/integration/test_rename_variable.py:142-150]().

#### Symbol Search
[tests/integration/test_search_symbols.py:10-33]()

Validates that `search_symbols_by_name` returns expected functions [tests/integration/test_search_symbols.py:23-25]() and correctly populates the `is_thunk` attribute [tests/integration/test_search_symbols.py:31-32]().

**Diagram: Integration Test Execution Flow**

```mermaid
sequenceDiagram
    participant P as "pytest"
    participant CF as "conftest.py"
    participant GCC as "gcc"
    participant SC as "stdio_client"
    participant SRV as "pyghidra_mcp (subprocess)"
    participant MCP as "ClientSession"

    P->>CF: "Request server_params"
    CF->>GCC: "Compile test_binary"
    GCC-->>CF: "binary path"
    CF-->>P: "StdioServerParameters"
    P->>SC: "stdio_client(server_params)"
    SC->>SRV: "Spawn: python -m pyghidra_mcp ..."
    SRV-->>SC: "stdio pipes"
    P->>MCP: "session.initialize()"
    P->>MCP: "session.call_tool('decompile_function', ...)"
    MCP->>SRV: "JSON-RPC over stdin"
    SRV->>SRV: "GhidraTools.decompile_function_by_name_or_addr()"
    SRV-->>MCP: "JSON-RPC Result over stdout"
    MCP-->>P: "CallToolResult"
    P->>P: "assert response.content[0].text"
```

Sources: [tests/integration/conftest.py:176-189](), [tests/integration/test_rename_variable.py:121-135](), [tests/unit/test_mcp_tools.py:181-210]()

---

### Data Flow: Symbol Resolution in Tests

Tests often need to find the specific name Ghidra assigned to a binary or function before performing actions.

**Diagram: Test Utility Logic**

```mermaid
graph TD
    subgraph "test_rename_variable.py"
        RB["_resolve_binary_name"] -- "list_project_binaries" --> MCP
        RF["_resolve_function_one_name"] -- "search_symbols_by_name" --> MCP
        RF -- "decompile_function (callees)" --> MCP
    end

    subgraph "conftest.py"
        FB["find_binary_in_list_response"] -- "Parses JSON" --> LIST["list_project_binaries output"]
    end

    MCP["MCP Server"]
```

Sources: [tests/integration/test_rename_variable.py:11-65](), [tests/integration/conftest.py:224-237]()

### Summary of Integration Test Scope

| Tool | Test File | Key Assertion |
|---|---|---|
| `rename_variable` | `test_rename_variable.py` | `old_name == "count"`, `new_name == "item_count"` [tests/integration/test_rename_variable.py:139-140]() |
| `set_variable_type` | `test_rename_variable.py` | `old_type == "int"`, `new_type == "long"` [tests/integration/test_rename_variable.py:154-155]() |
| `search_symbols_by_name` | `test_search_symbols.py` | `len(symbols) >= 2` [tests/integration/test_search_symbols.py:28]() |
| `list_project_binaries` | `test_rename_variable.py` | `len(programs) == 1` [tests/integration/test_rename_variable.py:62]() |

Sources: [tests/integration/test_rename_variable.py:1-200](), [tests/integration/test_search_symbols.py:1-33]()

---

# Page: CI/CD and Automation

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/pytest-devcontainer-pypi-all.yml](.github/workflows/pytest-devcontainer-pypi-all.yml)
- [.github/workflows/pytest-devcontainer-pypi-cli.yml](.github/workflows/pytest-devcontainer-pypi-cli.yml)
- [.github/workflows/pytest-devcontainer-repo-all.yml](.github/workflows/pytest-devcontainer-repo-all.yml)
- [.github/workflows/pytest-devcontainer-repo-cli.yml](.github/workflows/pytest-devcontainer-repo-cli.yml)
- [.github/workflows/pytest-repo-macos-compat.yml](.github/workflows/pytest-repo-macos-compat.yml)
- [.github/workflows/pytest-repo-macos-smoke.yml](.github/workflows/pytest-repo-macos-smoke.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [tests/integration/test_constraints_simple.py](tests/integration/test_constraints_simple.py)
- [tests/integration/test_multiple_gpr_projects.py](tests/integration/test_multiple_gpr_projects.py)

</details>



This page documents every GitHub Actions workflow in the `.github/workflows/` directory: what triggers each workflow, what it does, and how the workflows relate to each other. For information on the test suite structure and fixtures used within those workflows, see [Testing](#5.2).

---

## Workflow Overview

The repository maintains ten GitHub Actions workflows, organized into five functional groups. A significant portion of the testing infrastructure relies on a devcontainer-based matrix to ensure compatibility across multiple Ghidra and Python versions.

| Group | Workflows | Primary Purpose |
|---|---|---|
| **Lint** | `lint.yml` | Code quality checks (ruff, pyright) |
| **Test — Local Repo** | `pytest-devcontainer-repo-all.yml`, `pytest-devcontainer-repo-cli.yml`, `pytest-repo-macos-smoke.yml`, `pytest-repo-macos-compat.yml` | Integration tests against source in the repo across Linux and macOS |
| **Test — PyPI** | `pytest-devcontainer-pypi-all.yml`, `pytest-devcontainer-pypi-cli.yml` | Integration tests against published PyPI packages |
| **Release** | `release.yml`, `release-cli.yml` | Build and publish packages to PyPI |
| **Docker** | `docker.yml` | Build and publish multi-arch Docker images |

**Trigger summary:**

| Workflow | `push main` | `pull_request main` | `release published` | `schedule` | `workflow_dispatch` |
|---|---|---|---|---|---|
| `lint.yml` | ✓ | ✓ | | | |
| `pytest-devcontainer-repo-all.yml` | ✓ (path filter) | ✓ | | ✓ | ✓ |
| `pytest-devcontainer-repo-cli.yml` | ✓ (path filter) | ✓ | | ✓ | ✓ |
| `pytest-repo-macos-smoke.yml` | ✓ (path filter) | ✓ | | | ✓ |
| `pytest-repo-macos-compat.yml` | | | | ✓ | ✓ |
| `pytest-devcontainer-pypi-all.yml` | | | ✓ | ✓ | ✓ |
| `pytest-devcontainer-pypi-cli.yml` | | | ✓ | ✓ | ✓ |
| `release.yml` | | | ✓ | | ✓ |
| `release-cli.yml` | | | ✓ | | ✓ |
| `docker.yml` | ✓ | | | | ✓ |

Sources: [.github/workflows/lint.yml:1-8](), [.github/workflows/pytest-devcontainer-repo-all.yml:1-25](), [.github/workflows/pytest-devcontainer-repo-cli.yml:1-30](), [.github/workflows/pytest-repo-macos-smoke.yml:1-22](), [.github/workflows/pytest-repo-macos-compat.yml:1-9](), [.github/workflows/pytest-devcontainer-pypi-all.yml:1-9](), [.github/workflows/pytest-devcontainer-pypi-cli.yml:1-9](), [.github/workflows/release.yml:1-13](), [.github/workflows/release-cli.yml:1-13]()

---

## Lint Workflow

**File:** [.github/workflows/lint.yml]()

Triggers on every `push` and `pull_request` to `main`. Runs two parallel jobs:

**`ruff` job**
- Uses `astral-sh/ruff-action@v3.5.1` [.github/workflows/lint.yml:17-17]().
- Checks formatting and style across the entire repository.

**`pyright` job**
- Sets up Python 3.13.
- Installs `pyright`, `ghidra-stubs`, and the package itself (`pip install -e .`) [.github/workflows/lint.yml:35-37]().
- Runs `pyright src/` for static type checking [.github/workflows/lint.yml:40-40]().
- Set to `continue-on-error: true` [.github/workflows/lint.yml:23-23]().

Sources: [.github/workflows/lint.yml:10-41]()

---

## Devcontainer-Based Test Workflows

These workflows use the `devcontainers/ci@v0.3` action to spin up a pre-built `ghcr.io/clearbluejar/ghidra-python` container image [.github/workflows/pytest-devcontainer-repo-all.yml:50-54]().

### Devcontainer Image Matrix

| Tag | Ghidra Version | Python Version |
|---|---|---|
| `latest` | latest | latest |
| `12.0ghidra3.13python-bookworm` | 12.0 | 3.13 |
| `11.3.2ghidra3.12python-bookworm` | 11.3.2 | 3.12 |
| `11.4.1ghidra3.11python-bookworm` | 11.4.1 | 3.11 |
| `11.3ghidra3.10python-bookworm` | 11.3 | 3.10 |

Sources: [.github/workflows/pytest-devcontainer-repo-all.yml:33-39](), [.github/workflows/pytest-devcontainer-pypi-all.yml:17-24]()

### Version Pinning Logic
Inside every devcontainer test run, a version-pinning guard checks the `GHIDRA_VERSION` environment variable. When Ghidra 11.x is detected, `pyghidra==2.2.1` is pinned [.github/workflows/pytest-devcontainer-repo-all.yml:63-66]().

---

## macOS Compatibility and Smoke Testing

While Linux tests use Devcontainers, macOS tests run directly on `macos-latest` runners [.github/workflows/pytest-repo-macos-smoke.yml:26-26]().

### macOS Smoke Test
**File:** [.github/workflows/pytest-repo-macos-smoke.yml]()
- Triggers on PRs and pushes to main.
- Runs a subset of integration tests: `test_background_indexing.py`, `test_decompile_function.py`, `test_import_binary.py`, `test_rename_variable.py`, `test_stdio_client.py`, and `test_streamable_client.py` [.github/workflows/pytest-repo-macos-smoke.yml:161-166]().

### macOS Compatibility Matrix
**File:** [.github/workflows/pytest-repo-macos-compat.yml]()
- Runs on a schedule.
- Targets older versions: Ghidra 11.4.1/Py 3.11, Ghidra 11.3.2/Py 3.12, and Ghidra 11.3/Py 3.10 [.github/workflows/pytest-repo-macos-compat.yml:19-27]().
- Includes a Python script to resolve Ghidra release assets from the NSA GitHub repository [.github/workflows/pytest-repo-macos-compat.yml:51-108]().

---

## Release Workflows

Both release workflows are triggered by a GitHub release being published [.github/workflows/release.yml:5-5]().

### Main Package Release
**File:** [.github/workflows/release.yml]()
- Installs `pip install -e .[dev]` and `pip install build` [.github/workflows/release.yml:28-29]().
- Builds with `python -m build` [.github/workflows/release.yml:36-36]().
- Publishes using `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/release.yml:44-47]().

### CLI Package Release
**File:** [.github/workflows/release-cli.yml]()
- Sets `working-directory: ./cli` [.github/workflows/release-cli.yml:21-21]().
- Uses OIDC permissions: `id-token: write` [.github/workflows/release-cli.yml:18-18]().
- Publishes from `./cli/dist` [.github/workflows/release-cli.yml:52-52]().

---

## Docker Workflow

**File:** [.github/workflows/docker.yml]()
- Builds multi-arch images (`linux/amd64`, `linux/arm64`).
- Uses a two-stage build in the `Dockerfile`:
  - **Stage 1:** Uses `uv` to install dependencies into a `.venv` [Dockerfile:1-24]().
  - **Stage 2:** Copies the `.venv` into the `ghidra-python` base image [Dockerfile:26-38]().
- Default entrypoint: `pyghidra-mcp -t streamable-http` [Dockerfile:42-43]().

---

## CI/CD Entity Mapping

The following diagram maps GitHub Action entities to the code structures they interact with.

```mermaid
flowchart TD
    subgraph "GitHub Actions Space"
        LINT["lint.yml"]
        REPO_ALL["pytest-devcontainer-repo-all.yml"]
        REPO_CLI["pytest-devcontainer-repo-cli.yml"]
        REL_MAIN["release.yml"]
        REL_CLI["release-cli.yml"]
    end

    subgraph "Code Entity Space"
        SRC_CORE["src/pyghidra_mcp/"]
        SRC_CLI["cli/src/pyghidra_mcp_cli/"]
        PYPROJ_MAIN["pyproject.toml"]
        PYPROJ_CLI["cli/pyproject.toml"]
        TESTS_INT["tests/integration/"]
    end

    LINT -- "checks" --> SRC_CORE
    REPO_ALL -- "pip install -e .[dev]" --> PYPROJ_MAIN
    REPO_ALL -- "executes" --> TESTS_INT
    REPO_CLI -- "uv sync" --> PYPROJ_CLI
    REL_MAIN -- "python -m build" --> PYPROJ_MAIN
    REL_CLI -- "python -m build" --> PYPROJ_CLI
```

Sources: [.github/workflows/lint.yml:40-41](), [.github/workflows/pytest-devcontainer-repo-all.yml:69-75](), [.github/workflows/pytest-devcontainer-repo-cli.yml:76-83](), [.github/workflows/release.yml:36-36](), [.github/workflows/release-cli.yml:42-42]()

## Devcontainer Test Execution Flow

```mermaid
flowchart TD
    START["Trigger (Push/PR/Schedule)"] --> OVERWRITE["Overwrite .devcontainer/devcontainer.json"]
    OVERWRITE --> DEVCONTAINER["Spin up ghcr.io/clearbluejar/ghidra-python"]
    DEVCONTAINER --> CHECK_V11{"Ghidra == 11.x?"}
    CHECK_V11 -- "Yes" --> PIN["pip install pyghidra==2.2.1"]
    CHECK_V11 -- "No" --> SYNC["Install Package Dependencies"]
    PIN --> SYNC
    SYNC --> UNIT["pytest tests/unit/"]
    SYNC --> INT["pytest tests/integration/"]
    UNIT --> ARTIFACT["Upload JUnit XML Results"]
    INT --> ARTIFACT
```

Sources: [.github/workflows/pytest-devcontainer-repo-all.yml:45-90](), [.github/workflows/pytest-devcontainer-pypi-all.yml:30-61]()

---

# Page: Concurrent Client Testing

# Concurrent Client Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_background_indexing.py](tests/integration/test_background_indexing.py)
- [tests/integration/test_concurrent_streamable_client.py](tests/integration/test_concurrent_streamable_client.py)
- [tests/integration/test_gui_background_indexing.py](tests/integration/test_gui_background_indexing.py)

</details>



## Purpose and Scope

This page describes the concurrent integration test found in [tests/integration/test_concurrent_streamable_client.py](), which validates that the pyghidra-mcp server handles simultaneous connections and tool invocations correctly under the `streamable-http` transport. It covers the `streamable_server` fixture's two-gate readiness strategy, the `invoke_tool_concurrently` pattern, and the mutation tests that verify server robustness under load.

For background on the threading model that makes concurrent access possible, see [Threading and Concurrency](#2.4). For the simpler single-client streamable-http smoke test, see [Testing](#5.2). For transport configuration details, see [Transport Layer](#2.3).

---

## Overview

The test suite in [tests/integration/test_concurrent_streamable_client.py]() validates the server's ability to handle high-concurrency workloads. It simulates multiple simultaneous MCP clients, each firing a battery of tool calls in parallel, to detect race conditions, deadlocks, or corrupted state that only appear under load.

**Concurrency model at a glance:**

| Layer | Concurrency |
|---|---|
| Read Clients | 6 clients via `asyncio.gather` [tests/integration/test_concurrent_streamable_client.py:276-279]() |
| Tools per Read Client | 12 tool calls via `asyncio.gather` [tests/integration/test_concurrent_streamable_client.py:154-189]() |
| Mutation Clients | 2 clients performing renames and comments [tests/integration/test_concurrent_streamable_client.py:284-287]() |
| Total in-flight requests | Up to 80+ simultaneous tool calls |
| Transport | `streamable-http` via `mcp.client.streamable_http` [tests/integration/test_concurrent_streamable_client.py:13]() |

Sources: [tests/integration/test_concurrent_streamable_client.py:1-290]()

---

## The `streamable_server` Fixture

The `streamable_server` fixture is module-scoped, ensuring the server process starts once for the entire test module and is torn down after all tests complete.

### Server Process Launch

The fixture spawns a server subprocess using `subprocess.Popen` with the following key arguments:
* `--wait-for-analysis`: Blocks until Ghidra has finished analyzing the binary before the server accepts tool calls [tests/integration/test_concurrent_streamable_client.py:112]().
* `--transport streamable-http`: Enables the HTTP-based MCP transport [tests/integration/test_concurrent_streamable_client.py:113-114]().

### Two-Gate Readiness Check

The fixture uses a sequential two-gate strategy before yielding to the tests to ensure both the HTTP interface and the semantic search indexes are ready.

**Gate 1: HTTP reachability check (`wait_for_server`)**

Polls `GET {base_url}/mcp` until a `406 Not Acceptable` response is received. A `406` is the FastMCP server's standard response to a plain GET on the MCP endpoint, indicating the HTTP listener is up but the request lacks the correct `Accept` header [tests/integration/test_concurrent_streamable_client.py:43-53]().

**Gate 2: ChromaDB collection population check (`wait_for_collections`)**

Gate 2 opens a real MCP session and polls `list_project_binaries` in a loop. It inspects the `ProgramInfos` response, checking two conditions:
1. The `test_binary` appears in the program list [tests/integration/test_concurrent_streamable_client.py:72-75]().
2. Both `code_indexed` and `strings_indexed` are `True` for the program [tests/integration/test_concurrent_streamable_client.py:77-80]().

**Fixture lifecycle diagram:**

```mermaid
sequenceDiagram
    participant F as "streamable_server fixture"
    participant S as "pyghidra_mcp subprocess"
    participant H as "HTTP /mcp endpoint"
    participant M as "MCP ClientSession"

    F->>S: "subprocess.Popen(--wait-for-analysis)"
    loop "Gate 1: wait_for_server"
        F->>H: "GET /mcp"
        H-->>F: "406 Not Acceptable"
    end
    F->>F: "time.sleep(3)"
    F->>M: "streamable_http_client + session.initialize()"
    loop "Gate 2: wait_for_collections"
        M->>S: "call_tool('list_project_binaries')"
        S-->>M: "ProgramInfos (code_indexed, strings_indexed)"
    end
    F->>F: "time.sleep(2)"
    F-->>F: "yield test_binary, base_url"
    note over F,S: "test_concurrent_streamable_client_invocations runs"
    F->>S: "proc.terminate() + proc.wait()"
```

Sources: [tests/integration/test_concurrent_streamable_client.py:43-145]()

---

## Concurrency Patterns

### Read-Only Concurrency (`invoke_tool_concurrently`)

This helper opens a `streamable_http_client` connection and dispatches 12 diverse tool calls in parallel using `asyncio.gather`. It uses `PyGhidraContext._gen_unique_bin_name` to ensure it targets the correct program within the Ghidra project [tests/integration/test_concurrent_streamable_client.py:147-190]().

| Tool | Purpose in Test |
|---|---|
| `decompile_function` | Validates decompiler pool concurrency [tests/integration/test_concurrent_streamable_client.py:155]() |
| `search_symbols_by_name` | Validates symbol table access [tests/integration/test_concurrent_streamable_client.py:159]() |
| `search_code` | Validates concurrent ChromaDB semantic search [tests/integration/test_concurrent_streamable_client.py:175]() |
| `read_bytes` | Validates memory provider access [tests/integration/test_concurrent_streamable_client.py:181]() |

### Mutation Concurrency (`invoke_mutation_tools`)

The test also includes `invoke_mutation_tools`, which performs function renaming and comment updates [tests/integration/test_concurrent_streamable_client.py:193-228](). This ensures that the server's transaction management (handled via `GhidraTools`) remains stable when multiple clients attempt to modify the program database simultaneously.

**Execution topology:**

```mermaid
graph TD
    T["test_concurrent_streamable_client_invocations"]
    T --> G1["asyncio.gather (Read Clients)"]
    T --> G2["asyncio.gather (Mutation Clients)"]

    subgraph "Natural Language Space (Client Intent)"
        G1 --> C1["Read Client 1"]
        G1 --> C2["Read Client N"]
        G2 --> M1["Mutation Client 1"]
    end

    subgraph "Code Entity Space (Server Implementation)"
        C1 --> S1["streamable_http_client"]
        C2 --> S2["streamable_http_client"]
        M1 --> S3["streamable_http_client"]
        
        S1 --> PGC["PyGhidraContext (context.py)"]
        S2 --> PGC
        S3 --> PGC
        
        PGC --> GT["GhidraTools (tools.py)"]
        GT --> JVM["Ghidra JVM (jpype/pyghidra)"]
    end
```

Sources: [tests/integration/test_concurrent_streamable_client.py:147-228](), [tests/integration/test_concurrent_streamable_client.py:270-290]()

---

## Response Assertions

The test validates responses by deserializing JSON payloads into Pydantic models from `pyghidra_mcp.models`.

| Response Model | Key Assertions |
|---|---|
| `DecompiledFunction` | Checks `.name` and presence of code [tests/integration/test_concurrent_streamable_client.py:298-301]() |
| `SymbolSearchResults` | Verifies symbol counts and specific names [tests/integration/test_concurrent_streamable_client.py:304-307]() |
| `CodeSearchResults` | Validates `search_mode` is `semantic` [tests/integration/test_concurrent_streamable_client.py:334-338]() |
| `BytesReadResult` | Verifies hex data and address format [tests/integration/test_concurrent_streamable_client.py:344-348]() |
| `RenameResponse` | Confirms `success` status for mutations [tests/integration/test_concurrent_streamable_client.py:355-357]() |

### Response Parsing Pattern

Responses are parsed using the standard Pydantic validation pattern:
```python
result_dict = json.loads(client_responses[N].content[0].text)
model_instance = Model(**result_dict)
```
This ensures that the server is not only returning data but that the data conforms to the expected API schema even under heavy load.

---

## What This Test Validates

The concurrent test suite validates several critical robustness requirements:

1.  **Decompiler Pool Safety**: Ensures that `DecompilerPool` can handle multiple simultaneous requests without crashing the Ghidra decompiler process [tests/integration/test_concurrent_streamable_client.py:298]().
2.  **ChromaDB Concurrency**: Validates that the underlying ChromaDB instance used by `IndexingMixin` supports concurrent read queries for semantic search [tests/integration/test_concurrent_streamable_client.py:334]().
3.  **Transaction Isolation**: Confirms that mutation tools (rename/comment) do not cause deadlocks when interleaved with read-only tools [tests/integration/test_concurrent_streamable_client.py:355]().
4.  **Transport Reliability**: Verifies that the `streamable-http` transport correctly multiplexes responses back to the appropriate client sessions [tests/integration/test_concurrent_streamable_client.py:270-290]().

Sources: [tests/integration/test_concurrent_streamable_client.py:270-362](), [pyghidra_mcp/context.py:35-50](), [pyghidra_mcp/tools.py:45-60]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [tests/integration/test_project_path_isolation.py](tests/integration/test_project_path_isolation.py)

</details>



This page covers production deployment strategies for `pyghidra-mcp` in various environments. It includes transport selection, project persistence, containerization, and operational considerations for running servers in automated pipelines.

## Deployment Architecture

`pyghidra-mcp` bridges the Ghidra JVM (via `jpype`) to the Model Context Protocol. The deployment topology depends on whether the client is a local agent (STDIO) or a remote service (HTTP/SSE).

```mermaid
graph TB
    subgraph "Clients"
        Agent["MCP Host (Claude Desktop/Cursor)"]
        CLI["pyghidra-mcp-cli"]
        WebUI["OpenWeb-UI / Custom Frontend"]
    end

    subgraph "pyghidra-mcp Process"
        Transport["FastMCP Transport Layer"]
        Context["PyGhidraContext"]
        JVM["Ghidra JVM (JPype)"]
        Tools["mcp_tools.py"]
    end

    subgraph "Persistence Layer"
        GPR["Ghidra Project (.gpr/.rep)"]
        Chroma["ChromaDB (Vector Index)"]
        GZFS["GZF Cache (Snapshots)"]
    end

    Agent -- "STDIO (stdin/stdout)" --> Transport
    CLI -- "HTTP POST" --> Transport
    WebUI -- "SSE / HTTP" --> Transport

    Transport --> Tools
    Tools --> Context
    Context --> JVM
    Context --> GPR
    Context --> Chroma
    Context --> GZFS
```

Sources: [src/pyghidra_mcp/server.py:44-66](), [src/pyghidra_mcp/server.py:114-129](), [README.md:50-77]()

---

## Transport Selection

Choosing the right transport is the first step in deployment. The transport is selected via the `-t` or `--transport` flag [src/pyghidra_mcp/server.py:163-170]().

| Transport | CLI Option | Use Case | Characteristics |
| :--- | :--- | :--- | :--- |
| **STDIO** | `-t stdio` | Local agents, IDEs | High performance, single-client, no network overhead. Logs must go to `stderr` [src/pyghidra_mcp/server.py:24-28](). |
| **Streamable HTTP** | `-t streamable-http` | Shared services, Web UIs | Supports multiple concurrent clients, standard REST patterns. |
| **SSE** | `-t sse` | Legacy integrations | Server-Sent Events for real-time tool output streaming. |

### Configuration Mapping

The server maps CLI arguments to the `FastMCP` runner and `PyGhidraContext` initialization.

```mermaid
sequenceDiagram
    participant CLI as "server.py (main)"
    participant MCP as "FastMCP Instance"
    participant PC as "PyGhidraContext"
    
    CLI->>PC: init_pyghidra_context(project_path, threaded, wait_for_analysis)
    PC->>PC: Load .gpr / Initialize ChromaDB
    CLI->>MCP: run(transport=transport, host=host, port=port)
    Note over MCP: Server begins listening
```

Sources: [src/pyghidra_mcp/server.py:114-129](), [src/pyghidra_mcp/server.py:198-210]()

---

## Project Persistence and Scaling

### Project Structure
Unlike many MCP servers that are stateless, `pyghidra-mcp` relies on persistent Ghidra projects. When deploying, you must manage three distinct data artifacts:
1.  **Ghidra Project**: The `.gpr` file and `.rep` directory containing the program database [src/pyghidra_mcp/server.py:114-116]().
2.  **ChromaDB**: Located in the project directory, storing semantic embeddings for `search_code` [src/pyghidra_mcp/server.py:117]().
3.  **GZF Cache**: Optional compressed snapshots for faster program switching [src/pyghidra_mcp/server.py:123]().

### Multi-Binary Projects
You can run multiple binaries in a single deployment by passing multiple paths or using the `import_binary` tool [src/pyghidra_mcp/server.py:65](). The server handles these concurrently if `--threaded` is enabled [src/pyghidra_mcp/server.py:124]().

### Automated Pipelines (`--wait-for-analysis`)
In CI/CD or automated reverse engineering pipelines, use the `--wait-for-analysis` flag. 
- **Disabled (Default)**: The server starts immediately. Analysis and semantic indexing happen in the background [src/pyghidra_mcp/server.py:165-170]().
- **Enabled**: The server blocks startup until all binaries are fully analyzed and indexed in ChromaDB [src/pyghidra_mcp/server.py:160-164](). This ensures that the first tool call from an agent has a complete view of the binary.

Sources: [src/pyghidra_mcp/server.py:114-129](), [src/pyghidra_mcp/server.py:157-171]()

---

## Containerized Deployment

The official Docker image uses a multi-stage build to minimize size while including the full Ghidra environment.

### Dockerfile Breakdown
The image is built in two stages:
1.  **UV Stage**: Uses `astral-sh/uv` to sync dependencies and build the Python virtual environment [Dockerfile:1-24]().
2.  **Runtime Stage**: Uses `clearbluejar/ghidra-python` as the base, providing the JVM and Ghidra binaries [Dockerfile:25-43]().

### Running the Container
To deploy as a shared service with persistent storage:

```bash
docker run -d \
  -p 8000:8000 \
  -e GHIDRA_INSTALL_DIR="/ghidra" \
  -v $(pwd)/my_projects:/app/projects \
  ghcr.io/clearbluejar/pyghidra-mcp:latest \
  -t streamable-http \
  --project-path /app/projects/prod_project.gpr \
  --threaded \
  --wait-for-analysis
```

**Key Environment Variables:**
- `MCP_HOST`: Set to `0.0.0.0` inside the container to allow external access [Dockerfile:38]().
- `GHIDRA_INSTALL_DIR`: Points to the Ghidra installation root [Dockerfile:40]().

Sources: [Dockerfile:1-43](), [.github/workflows/docker.yml:11-14]()

---

## Operational Considerations

### Resource Allocation
Ghidra analysis is CPU and memory intensive.
- **Memory**: Minimum 4GB for small binaries; 8GB-16GB recommended for large C++ targets or multi-binary projects.
- **CPU**: Use `--max-workers` to limit the number of concurrent analysis threads [src/pyghidra_mcp/server.py:125]().

### Logging and Debugging
When using the **STDIO** transport, all application logs **must** be directed to `stderr` to avoid corrupting the MCP JSON-RPC stream [src/pyghidra_mcp/server.py:24-28](). In containerized environments, these logs are captured by the container engine (e.g., `docker logs`).

### Project Isolation
The server uses absolute paths for project management to prevent collisions. Integration tests verify that fixtures use explicit, isolated project paths [tests/integration/test_project_path_isolation.py:34-43]().

Sources: [src/pyghidra_mcp/server.py:24-28](), [src/pyghidra_mcp/server.py:125](), [tests/integration/test_project_path_isolation.py:34-43]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/project_spec.py](src/pyghidra_mcp/project_spec.py)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [tests/unit/test_project_spec.py](tests/unit/test_project_spec.py)

</details>



This page provides a complete reference for all command-line arguments, project path resolution logic, and configuration options used in `pyghidra-mcp`.

## CLI Argument Reference

The `pyghidra-mcp` server uses `click` and `click-option-group` to organize its configuration into three logical categories: Server Options, Project Management, and Analysis Options.

### 1. Server Options
These options control the transport layer and connectivity of the MCP server.

| Flag | Default | Valid Inputs | Description |
|------|---------|--------------|-------------|
| `--transport` | `stdio` | `stdio`, `http`, `streamable-http`, `sse` | The MCP transport protocol to use. `stdio` is best for local agents; `http`/`sse` for remote access. |
| `--port` | `8000` | `1-65535` | Port for HTTP/SSE transports. |
| `--host` | `0.0.0.0` | IP Address | Host interface to bind the server to. |
| `--gui` | `False` | Flag | Launch in GUI mode. Requires `streamable-http` or `sse`. |

Sources: [src/pyghidra_mcp/server.py:246-261](), [src/pyghidra_mcp/server.py:198-213]()

### 2. Project Management
These options define where Ghidra project files are stored and how binaries are imported.

| Flag | Default | Valid Inputs | Description |
|------|---------|--------------|-------------|
| `--project-path` | `.` | Directory Path or `.gpr` file | Path to the Ghidra project directory or a specific `.gpr` project file. |
| `--project-name` | `my_project` | String | Name of the Ghidra project. **Ignored if `--project-path` is a `.gpr` file.** |
| `input_paths` | `[]` | List of Files | Positional arguments: Paths to binaries to import and analyze on startup. |
| `--list-project-binaries` | `False` | Flag | Lists all binaries in the project and exits. |
| `--delete-project-binary` | `None` | Binary Name | Deletes a specific binary from the project and exits. |

Sources: [src/pyghidra_mcp/server.py:216-231](), [src/pyghidra_mcp/project_spec.py:18-48]()

### 3. Analysis Options
These options tune the Ghidra headless analyzer and the background indexing process.

| Flag | Default | Valid Inputs | Description |
|------|---------|--------------|-------------|
| `--force-analysis` | `False` | Flag | Force re-analysis of binaries even if they already exist in the project. |
| `--verbose-analysis` | `False` | Flag | Enable verbose output from the Ghidra analyzer. |
| `--no-symbols` | `False` | Flag | Skip importing symbols during analysis. |
| `--threaded` | `True` | Flag | Enable background indexing for semantic search. |
| `--max-workers` | `4` | Integer | Max concurrent threads for indexing and analysis. |
| `--wait-for-analysis` | `False` | Flag | Block server startup until all analysis and indexing is complete. |

Sources: [src/pyghidra_mcp/server.py:233-244](), [src/pyghidra_mcp/server.py:114-129]()

## Project Path Resolution Logic

The `ProjectSpec` class handles the normalization of project paths. It ensures that the server behaves consistently whether a directory or a specific Ghidra Project (`.gpr`) file is provided.

### Resolution Flow
```mermaid
graph TD
    A["CLI: --project-path [PATH]"] --> B{"Is PATH a .gpr file?"}
    B -- "Yes" --> C["Set project_name = PATH.stem"]
    C --> D["Set project_directory = PATH.parent"]
    D --> E{"Is --project-name provided?"}
    E -- "Yes" --> F["Raise ValueError"]
    E -- "No" --> G["Finalize ProjectSpec"]
    
    B -- "No" --> H["Set project_directory = PATH"]
    H --> I["Set project_name = --project-name (default: my_project)"]
    I --> J["Finalize ProjectSpec"]

    subgraph "ProjectSpec Entity"
        G
        J
    end
```
Sources: [src/pyghidra_mcp/project_spec.py:18-48](), [tests/unit/test_project_spec.py:8-32]()

## Data Flow and Initialization

When the server starts, the configuration is passed through `init_pyghidra_context` to set up the environment.

### Initialization Sequence
```mermaid
sequenceDiagram
    participant CLI as "server.py:main"
    participant SPEC as "ProjectSpec"
    participant CTX as "PyGhidraContext"
    participant GHIDRA as "pyghidra.start()"

    CLI->>SPEC: from_cli(project_path, project_name)
    SPEC-->>CLI: Return normalized paths
    CLI->>GHIDRA: Initialize JVM
    CLI->>CTX: __init__(project_spec, analysis_options)
    CTX->>CTX: Open/Create Ghidra Project
    CLI->>CTX: import_binaries(input_paths)
    CLI->>CTX: analyze_project()
    Note over CTX: Background Indexing Starts
```
Sources: [src/pyghidra_mcp/server.py:78-178](), [src/pyghidra_mcp/context.py:46-105]()

## Interaction Rules & Constraints

1.  **Project Name Conflict**: If you point `--project-path` to an existing `.gpr` file, you cannot use `--project-name`. The project name is automatically derived from the filename [src/pyghidra_mcp/project_spec.py:29-32]().
2.  **GUI vs STDIO**: The `--gui` flag is incompatible with the `stdio` transport because Ghidra's GUI logs and the MCP protocol would both compete for `stdout/stderr` [tests/unit/test_project_spec.py:33-43]().
3.  **Analysis Blocking**: If `--wait-for-analysis` is set, the server will not accept MCP tool calls until `pyghidra_context.analyze_project()` and the initial indexing pass are complete [src/pyghidra_mcp/server.py:160-164]().
4.  **Logging**: Logging is always directed to `sys.stderr` to prevent interference with the `stdio` transport protocol [src/pyghidra_mcp/server.py:24-29]().

## Runtime Environment Variables

While most configuration is CLI-driven, the following environment variables are critical:

| Variable | Purpose |
|----------|---------|
| `GHIDRA_INSTALL_DIR` | **Required.** Path to the Ghidra installation root. |
| `PYGHIDRA_MCP_DIR` | Optional. Overrides the default metadata directory (`[project]-pyghidra-mcp`) where ChromaDB and GZF files are stored. |

Sources: [src/pyghidra_mcp/project_spec.py:38-46](), [tests/integration/test_list_imports.py:59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/pyghidra_mcp/context.py](src/pyghidra_mcp/context.py)
- [src/pyghidra_mcp/decompiler_pool.py](src/pyghidra_mcp/decompiler_pool.py)
- [src/pyghidra_mcp/gui_context.py](src/pyghidra_mcp/gui_context.py)
- [src/pyghidra_mcp/gui_launcher.py](src/pyghidra_mcp/gui_launcher.py)
- [src/pyghidra_mcp/import_detection.py](src/pyghidra_mcp/import_detection.py)
- [src/pyghidra_mcp/import_planning.py](src/pyghidra_mcp/import_planning.py)
- [src/pyghidra_mcp/indexing_mixin.py](src/pyghidra_mcp/indexing_mixin.py)
- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/models.py](src/pyghidra_mcp/models.py)
- [src/pyghidra_mcp/project_spec.py](src/pyghidra_mcp/project_spec.py)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [src/pyghidra_mcp/tools.py](src/pyghidra_mcp/tools.py)

</details>



This page provides definitions and technical details for core concepts, jargon, and abbreviations used throughout the `pyghidra-mcp` codebase. It bridges standard reverse engineering terminology with specific implementation details found in this project.

## Ghidra Concepts

The following terms refer to components within the Ghidra framework, accessed via `jpype` and `pyghidra`.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **FlatProgramAPI** | A simplified interface for common Ghidra tasks (getting functions, addresses, etc.). | `ProgramInfo.flat_api` in [src/pyghidra_mcp/context.py:41-41]() |
| **DomainFile** | A reference to a file within the Ghidra project filesystem. | [src/pyghidra_mcp/context.py:26-26]() |
| **GDT** | Ghidra Data Type archive. Used to provide custom type definitions during analysis. | `PyGhidraContext.gdts` in [src/pyghidra_mcp/context.py:115-115]() |
| **GZF** | Ghidra Zip File. A serialized, analyzed binary that can be quickly re-imported. | `PyGhidraContext.gzfs_path` in [src/pyghidra_mcp/context.py:123-123]() |
| **PDB** | Program Database. Used for symbol and type recovery for Windows binaries. | `PyGhidraContext.sym_file_path` in [src/pyghidra_mcp/context.py:121-121]() |
| **Thunk** | A small piece of code used to jump to another function, often used for external imports. | `SymbolInfo.is_thunk` in [src/pyghidra_mcp/models.py:155-155]() |
| **SourceType** | Indicates how a symbol was defined (e.g., USER_DEFINED, IMPORTED, ANALYSIS). | [src/pyghidra_mcp/tools.py:277-277]() |

**Sources:** [src/pyghidra_mcp/context.py:26-123](), [src/pyghidra_mcp/models.py:155-155](), [src/pyghidra_mcp/tools.py:277-277]()

## MCP Concepts

Terms related to the Model Context Protocol (MCP) and the `FastMCP` framework.

### mcp_error_handler
A decorator used to wrap MCP tool functions. it standardizes error responses into `McpError` objects with appropriate error codes like `INVALID_PARAMS` or `INTERNAL_ERROR`.
*   **Implementation:** [src/pyghidra_mcp/mcp_tools.py:76-103]()

### MCPContext
A protocol defining the expected interface for the Ghidra context attached to the MCP server lifespan.
*   **Implementation:** [src/pyghidra_mcp/server.py:19-19]()

### SearchMode & CallGraphDirection
Enums used to control tool behavior via MCP parameters.
*   **SearchMode:** `SEMANTIC` (vector search) or `LITERAL` (substring). [src/pyghidra_mcp/models.py:163-168]()
*   **CallGraphDirection:** `CALLING` (callees) or `CALLED` (callers). [src/pyghidra_mcp/models.py:209-213]()

**Sources:** [src/pyghidra_mcp/mcp_tools.py:76-103](), [src/pyghidra_mcp/models.py:163-213]()

## Pyghidra-mcp Internals

### PyGhidraContext
The primary manager for headless Ghidra projects. It handles binary imports, analysis scheduling, and lifecycle management for `ProgramInfo` objects.
*   **Implementation:** [src/pyghidra_mcp/context.py:56-146]()

### GuiPyGhidraContext
A specialized context used when the server is launched with the `--gui` flag. It hooks into an active Ghidra GUI instance and uses `run_on_swing` to execute operations on the Java UI thread.
*   **Implementation:** [src/pyghidra_mcp/gui_context.py:66-95]()

### DecompilerPool
Manages a collection of `DecompInterface` instances to allow concurrent or thread-safe decompilation without the overhead of re-initializing the decompiler for every request.
*   **Implementation:** [src/pyghidra_mcp/decompiler_pool.py:11-22]()

### IndexingMixin
A class providing semantic search capabilities. It manages the integration with **ChromaDB** for storing and querying function embeddings.
*   **Implementation:** [src/pyghidra_mcp/indexing_mixin.py]()

### ProjectSpec & ImportPlan
*   **ProjectSpec:** Normalizes CLI paths and project names into a consistent structure for both headless and GUI modes. [src/pyghidra_mcp/project_spec.py:8-16]()
*   **ImportPlan:** Result of `build_import_plan`, categorizing input paths into `ImportCandidate` or `SkippedImport` based on Ghidra's loader capabilities. [src/pyghidra_mcp/import_planning.py:36-40]()

### Technical Bridge: Natural Language to Code Entity Space

The following diagrams illustrate how high-level concepts map to specific classes and data flows in the code.

#### Analysis and Indexing Flow
This diagram shows how a binary path provided by a user is processed into an indexed project state.

```mermaid
graph TD
    UserPath["Input Binary Path"] --> build_import_plan["build_import_plan()"]
    build_import_plan --> ImportPlan["ImportPlan (candidates/skipped)"]
    ImportPlan --> import_binaries["PyGhidraContext.import_binaries()"]
    import_binaries --> GhidraProject["ghidra.base.project.GhidraProject"]
    GhidraProject --> analyze_project["PyGhidraContext.analyze_project()"]
    analyze_project --> schedule_indexing["IndexingMixin.schedule_indexing()"]
    schedule_indexing --> ChromaDB["chromadb.Collection"]
    
    subgraph "Code Entity Space"
        build_import_plan
        ImportPlan
        import_binaries
        analyze_project
        schedule_indexing
    end
```
**Sources:** [src/pyghidra_mcp/import_planning.py:41-67](), [src/pyghidra_mcp/context.py:152-170](), [src/pyghidra_mcp/indexing_mixin.py]()

#### MCP Tool Execution Flow
This diagram shows how a Natural Language request from an LLM agent reaches the Ghidra API.

```mermaid
graph LR
    Agent["LLM Agent"] -- "JSON-RPC" --> FastMCP["FastMCP (server.py)"]
    FastMCP --> mcp_error_handler["mcp_error_handler (mcp_tools.py)"]
    mcp_error_handler --> ToolFunc["decompile_function()"]
    ToolFunc --> GhidraTools["GhidraTools (tools.py)"]
    GhidraTools --> DecompilerPool["DecompilerPool.acquire()"]
    DecompilerPool --> JPype["jpype / Ghidra JVM"]

    subgraph "Context Management"
        PyGhidraContext["PyGhidraContext (context.py)"]
        GuiPyGhidraContext["GuiPyGhidraContext (gui_context.py)"]
    end
    
    ToolFunc -.-> PyGhidraContext
```
**Sources:** [src/pyghidra_mcp/server.py:44-65](), [src/pyghidra_mcp/mcp_tools.py:111-148](), [src/pyghidra_mcp/tools.py:68-75](), [src/pyghidra_mcp/decompiler_pool.py:41-47]()

## Miscellaneous Terms

*   **_gen_unique_bin_name:** Internal utility to ensure binary names within a Ghidra project do not collide, often appending a hash or index.
*   **jpype:** The bridge used to allow Python to call Java classes and methods directly within the same process. [src/pyghidra_mcp/gui_context.py:26-26]()
*   **chromadb:** The vector database used for semantic "Search Code" capabilities. [src/pyghidra_mcp/context.py:12-12]()

**Sources:** [src/pyghidra_mcp/gui_context.py:26-26](), [src/pyghidra_mcp/context.py:12-12]()