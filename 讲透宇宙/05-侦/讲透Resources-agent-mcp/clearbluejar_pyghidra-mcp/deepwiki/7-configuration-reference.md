<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 7 Configuration Reference · fetched 2026-11-16 -->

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

