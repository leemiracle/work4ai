<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 2 Architecture · fetched 2026-11-16 -->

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

