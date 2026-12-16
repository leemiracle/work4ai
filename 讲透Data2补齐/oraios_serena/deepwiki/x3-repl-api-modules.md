<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · extra page REPL API Modules · fetched 2026-11-22 -->

# REPL API Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/project_server.py](src/serena/project_server.py)
- [src/serena/repl/api/edit_api.py](src/serena/repl/api/edit_api.py)
- [src/serena/repl/api/ext_api.py](src/serena/repl/api/ext_api.py)
- [src/serena/repl/api/fs_api.py](src/serena/repl/api/fs_api.py)
- [src/serena/repl/api/jb_api.py](src/serena/repl/api/jb_api.py)
- [src/serena/repl/api/lsp_api.py](src/serena/repl/api/lsp_api.py)
- [src/serena/repl/api/mem_api.py](src/serena/repl/api/mem_api.py)
- [src/serena/repl/api/shell_api.py](src/serena/repl/api/shell_api.py)
- [src/serena/repl/external_project.py](src/serena/repl/external_project.py)
- [src/serena/tools/query_project_tools.py](src/serena/tools/query_project_tools.py)
- [test/serena/test_external_projects.py](test/serena/test_external_projects.py)
- [test/serena/test_project_server.py](test/serena/test_project_server.py)

</details>



The REPL API modules form the core programmatic execution surface of Serena's Python REPL interface. Accessed via facades exposed through the `serena_repl` tool, these modules offer language-server-backed queries, file system management, content editing, IDE integration, persistent memory manipulation, shell execution, and cross-project querying.

---

## 1. Language Server API (`lsp_api.py`)

The `lsp_api` module provides language-server-backed symbolic operations, encapsulating requests into renderable domain objects such as `LspSymbolCollection` and `LspSymbol` [src/serena/repl/api/lsp_api.py:43-92]().

### Key Classes and Operations

- **`LspSymbolCollection`**: Represents a collection of `LanguageServerSymbol` instances retrieved from a language backend [src/serena/repl/api/lsp_api.py:43-48](). It provides methods to aggregate name paths per relative path [src/serena/repl/api/lsp_api.py:68-72]().
- **`LspSymbol`**: Encapsulates a single retrieved symbol alongside optional hover-like diagnostic or descriptive information [src/serena/repl/api/lsp_api.py:75-92]().
- **`SymbolOutputParams`**: A configuration dataclass controlling symbol serialization parameters such as depth, inclusion of bodies, locations, kinds, and filtering predicates [src/serena/repl/api/lsp_api.py:93-108]().
- **Renderers**: `LspSymbolCollectionRenderer` and `LspSymbolRenderer` handle JSON conversion, grouping via `SymbolDictGrouper`, and automatic length limiting with fallback strategies (e.g., fallback to relative path-to-name-path summaries) [src/serena/repl/api/lsp_api.py:110-182]().

```mermaid
graph TD
    NaturalLanguage["LLM Prompt / REPL Code"] -->|Calls| LspApi[LspApi Facade]
    LspApi -->|Retrieves| LS[LanguageServerSymbol]
    LS -->|Wraps in| Collection[LspSymbolCollection]
    Collection -->|Renders via| Renderer[LspSymbolCollectionRenderer]
    Renderer -->|Limits & Fallback| JSONOutput[JSON Output String]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space - LSP Symbol Query Flow*

Sources: [src/serena/repl/api/lsp_api.py:43-182]()

---

## 2. File System API (`fs_api.py`)

The `fs_api` module provides file-system-level operations (reading files, directory listings, and pattern searches) independent of language backend parsing semantics [src/serena/repl/api/fs_api.py:1-167]().

### Core Components

- **`FileContent`**: Wraps lines of a file and provides a `.text` property joining them with newlines [src/serena/repl/api/fs_api.py:22-40]().
- **`DirectoryListing`**: Holds lists of relative paths for directories and files (`dirs`, `files`), rendered via `DirectoryListingRenderer` [src/serena/repl/api/fs_api.py:47-69]().
- **`PatternMatches`**: Encapsulates occurrences of pattern searches using `MatchedConsecutiveLines` [src/serena/repl/api/fs_api.py:71-95]().
- **`FsApi`**: Exposes facade methods corresponding to tools like `ReadFileTool`, `FindFileTool`, `ListDirTool`, and `SearchForPatternTool` [src/serena/repl/api/fs_api.py:167-182]().

Sources: [src/serena/repl/api/fs_api.py:22-182]()

---

## 3. Editing API (`edit_api.py`)

The `edit_api` module handles content modifications inside files. It functions independently of the language backend, utilizing the `ContentReplacer` and `EditedFileContext` abstractions [src/serena/repl/api/edit_api.py:1-123]().

### Key Features

- **`ReplacementPreview`**: Represents prospective multi-file changes without modifying state [src/serena/repl/api/edit_api.py:28-52](). Each `ReplacementOccurrence` contains an unique `occurrence_id`, `relative_path`, `start_line`, `end_line`, and diff context [src/serena/repl/api/edit_api.py:28-34]().
- **`replace_content`**: Replaces occurrences in a single file supporting literal or regex modes (with multiline/dotall flags enabled) [src/serena/repl/api/edit_api.py:87-123]().
- **`replace_in_files`**: Performs dry-runs (`dry_run=True`) returning occurrence IDs so agents can pick precise changes before applying them [src/serena/repl/api/edit_api.py:125-153]().

Sources: [src/serena/repl/api/edit_api.py:28-153]()

---

## 4. JetBrains API (`jb_api.py`)

The `jb_api` module implements IDE-backed operations interfacing directly with the JetBrains plugin client [src/serena/repl/api/jb_api.py:1-110]().

### Structure

- **`JetBrainsSymbolCollection`**: Represents symbols retrieved via JetBrains Data Transfer Objects (`SymbolDTO`) [src/serena/repl/api/jb_api.py:40-69]().
- **`JetBrainsSymbolsOverview`**: Captures top-level symbol structures and file-level documentation [src/serena/repl/api/jb_api.py:112-130]().
- **Renderers**: `JetBrainsSymbolCollectionRenderer`, `JetBrainsReferencesRenderer`, and `JetBrainsSymbolsOverviewRenderer` manage formatting hierarchies, falling back to identifier lists or type counters under length constraints [src/serena/repl/api/jb_api.py:70-170]().

Sources: [src/serena/repl/api/jb_api.py:40-170]()

---

## 5. Memory API (`mem_api.py`)

The `mem_api` module manages persistent project notes and onboarding information via `MemoryManager` [src/serena/repl/api/mem_api.py:1-110]().

### Operations

- **`MemoryList`**: Combines writable memories and read-only (e.g., global) memories [src/serena/repl/api/mem_api.py:30-50]().
- **`write_memory` / `edit_memory`**: Enforces length constraints and supports cross-memory references prefixed with `mem:` (e.g., `mem:auth`) [src/serena/repl/api/mem_api.py:88-136]().
- **`rename_memory`**: Automatically propagates and updates `mem:` reference links across project files [src/serena/repl/api/mem_api.py:138-156]().

Sources: [src/serena/repl/api/mem_api.py:30-167]()

---

## 6. Shell API (`shell_api.py`)

The `shell_api` module exposes command-line execution capabilities via `execute_shell_command` [src/serena/repl/api/shell_api.py:1-88]().

### Key Classes

- **`ShellCommandOutput`**: Wraps `ShellCommandResult` providing properties for `stdout`, `stderr`, `return_code`, and `cwd` [src/serena/repl/api/shell_api.py:19-48]().
- **`ShellApi`**: Enforces project-root relative working directory resolution and safety guidelines prohibiting long-running server processes [src/serena/repl/api/shell_api.py:54-88]().

Sources: [src/serena/repl/api/shell_api.py:19-88]()

---

## 7. External Projects API and Server (`ext_api.py`, `project_server.py`)

The `ext_api` module and `ProjectServer` infrastructure allow read-only or read-write access to projects other than the currently active one [src/serena/repl/api/ext_api.py:1-115](), [src/serena/project_server.py:52-131]().

### Architecture and Data Flow

- **`ExternalProjectsApi`**: Implements `list_projects`, `read_project_context`, and `project_context` [src/serena/repl/api/ext_api.py:60-115]().
- **`ExternalProjectContextManager`**: Implements a context manager (`with s.ext.read_project_context("...")`) that temporarily activates an external project [src/serena/repl/api/ext_api.py:20-58]().
- **`ExternalProjectExecution`**: Routes calls either locally or remotely based on whether symbol lookups or language servers are required [src/serena/repl/external_project.py:15-67]().
- **`ProjectServer`**: A lightweight Flask application running on `SerenaPorts.PROJECT_SERVER_PORT` that loads requested projects on demand and exposes endpoints like `/query_project` and `/call_facade_method` [src/serena/project_server.py:52-131]().

```mermaid
graph TD
    ClientREPL["SerenaAgent REPL"] -->|Calls Context Manager| ExtCtx[ExternalProjectContextManager]
    ExtCtx -->|Switches Execution| ExtExec[ExternalProjectExecution]
    ExtExec -->|Requests over HTTP| ProjServer[ProjectServer]
    ProjServer -->|Loads on Demand| ProjInstance[Project Instance]
    ProjInstance -->|Executes via LSP| LSBackend[SolidLanguageServer]
    LSBackend -->|Returns Pickled Result| ProjServer
    ProjServer -->|Byte Stream Response| ClientREPL

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Natural Language Space to Code Entity Space - External Project Remote Execution Flow*

Sources: [src/serena/repl/api/ext_api.py:20-115](), [src/serena/project_server.py:52-165](), [src/serena/repl/external_project.py:15-67]()

---

