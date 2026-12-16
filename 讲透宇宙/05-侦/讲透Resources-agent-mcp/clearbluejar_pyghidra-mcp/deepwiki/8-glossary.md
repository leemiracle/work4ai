<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 8 Glossary · fetched 2026-11-16 -->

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