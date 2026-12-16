<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/memories/repl.md](.serena/memories/repl.md)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [server.json](server.json)
- [src/serena/__init__.py](src/serena/__init__.py)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/repl/facade.py](src/serena/repl/facade.py)
- [src/serena/repl/repl.py](src/serena/repl/repl.py)
- [src/serena/repl/representable.py](src/serena/repl/representable.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/serena/session.py](src/serena/session.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/repl_tools.py](src/serena/tools/repl_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [src/solidlsp/ls.py](src/solidlsp/ls.py)
- [src/solidlsp/ls_types.py](src/solidlsp/ls_types.py)
- [src/solidlsp/lsp_protocol_handler/lsp_constants.py](src/solidlsp/lsp_protocol_handler/lsp_constants.py)
- [src/solidlsp/util/cache.py](src/solidlsp/util/cache.py)
- [src/solidlsp/util/pickle_util.py](src/solidlsp/util/pickle_util.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Serena repository (`https://github.com/oraios/serena`). It serves as an architectural and technical reference mapping natural language concepts to their exact code implementations, data structures, and classes.

Sources: [pyproject.toml:1-103]()

---

## Core Domain Concepts

### SerenaAgent
The central coordinator managing the lifecycle of the active project, maintaining the `ToolRegistry`, and generating LLM system prompts. It bridges MCP requests and code intelligence backends.
*   **Implementation**: `SerenaAgent` class in [src/serena/agent.py:281-282]().
*   **Key Methods**: `activate_project()`, `get_system_prompt()` [src/serena/agent.py:381-382]().

Sources: [src/serena/agent.py:281-382]()

### Project
A logical grouping of source code, configuration, and state. Defined by a `project.yml` file under `.serena/`.
*   **Implementation**: `Project` class in [src/serena/project.py:32-33]().
*   **Configuration**: `ProjectConfig` dataclass in [src/serena/config/serena_config.py:382-383]().

Sources: [src/serena/project.py:32-33](), [src/serena/config/serena_config.py:382-383]()

### ToolRegistry
A singleton registry managing all available `Tool` classes via subclass iteration.
*   **Implementation**: `ToolRegistry` class in [src/serena/tools/registry.py:18-19]().

Sources: [src/serena/tools/registry.py:18-19]()

### Context and Mode
Hierarchical configuration layers determining agent behavior and active toolsets.
*   **Context**: High-level environment definition (e.g. `ide`, `claude-code`, `chatgpt`) in [src/serena/config/context_mode.py:21-22]().
*   **Mode**: Behavioral constraints (e.g. `planning`, `editing`, `interactive`) in [src/serena/config/context_mode.py:84-85]().

Sources: [src/serena/config/context_mode.py:21-85]()

---

## Technical Mapping: Architecture to Code

The following diagram bridges natural language system names to their concrete code entities.

**System Component Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLMClients"]
        B["CodeIntelligence"]
        C["FileSystem"]
    end

    subgraph "CodeEntitySpace"
        A -->|"JSONRPC"| D["SerenaMCPFactory"]
        D --> E["SerenaAgent"]
        E --> F["ToolRegistry"]
        E --> G["LanguageServerManager"]
        G --> H["SolidLanguageServer"]
        H --> I["LSPFileBuffer"]
        E --> J["Project"]
        J --> K["GitignoreParser"]
    end

    D["[src/serena/mcp.py:144]()"]
    E["[src/serena/agent.py:281]()"]
    F["[src/serena/tools/registry.py:18]()"]
    G["[src/serena/ls_manager.py:28]()"]
    H["[src/solidlsp/ls.py:365]()"]
    I["[src/solidlsp/ls.py:90]()"]
    J["[src/serena/project.py:32]()"]
    K["[src/serena/util/file_system.py:22]()"]
```
Sources: [src/serena/agent.py:281-282](), [src/serena/mcp.py:144-145](), [src/solidlsp/ls.py:90-91](), [src/serena/project.py:32-33]()

---

## Glossary Terms & Jargon Reference

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent Drift** | Phenomenon where an LLM agent deviates from its intended task or prompt constraints over long execution horizons. | [src/serena/agent.py:281-382]() |
| **Agent Interface** | The communication modality (`TOOLS` or `REPL`) through which the LLM interacts with Serena. | [src/serena/config/serena_config.py:137-166]() |
| **Context** | High-level environment descriptor configuring defaults for clients and workflows. | [src/serena/config/context_mode.py:21-22]() |
| **Hook** | Utility commands (`serena-hooks`) for workflow automation, auto-approval, and guard rails. | [src/serena/hooks.py:1-50]() |
| **MCP** | Model Context Protocol, standardizing client-server tool communication. | [src/serena/mcp.py:1-50]() |
| **Memory** | Persistent markdown-based project knowledge stored under `.serena/memories`. | [src/serena/memories/memory_manager.py:36-37]() |
| **Mode** | Granular behavioral and permission profile restricting or enabling agent capabilities. | [src/serena/config/context_mode.py:84-85]() |
| **Name Path** | Hierarchical symbol path within a file (e.g. `MyClass/my_method[0]`). | [src/serena/symbol.py:28-144]() |
| **Occurrence ID** | Identifier used by `MultiFileContentReplacer` to track distinct search-and-replace occurrences. | [src/serena/util/text_utils.py:1-100]() |
| **OLB** | Object/Language Backend wrapper providing specialized indexing or integration semantics. | [src/serena/language_backend.py:1-100]() |
| **REPL Facade** | Structured API scope exposed inside the `serena_repl` execution environment (`lsp_api`, `fs_api`, etc.). | [src/serena/repl/facade.py:59-65]() |
| **SolidLSP** | Independent LSP abstraction library supporting 40+ language servers. | [src/solidlsp/ls.py:1-40]() |
| **Superset Language** | Framework languages wrapping others (e.g. Vue/Svelte/Angular incorporating TypeScript/HTML). | [src/serena/util/inspection.py:37-40]() |
| **Symbol Info Budget** | Token or character limit governing symbol detail retrieval size in tool answers. | [src/serena/project.py:32-70]() |
| **Tool Marker** | Mixin classes (`ToolMarkerCanEdit`, `ToolMarkerSymbolicRead`) classifying tool capabilities. | [src/serena/tools/tools_base.py:71-110]() |
| **Trusted Project** | Security classification allowing execution of project-local plugins and untrusted binaries. | [src/serena/config/serena_config.py:1-50]() |

Sources: [src/serena/config/serena_config.py:137-166](), [src/serena/config/context_mode.py:21-85](), [src/serena/symbol.py:28-144](), [src/solidlsp/ls.py:1-40]()

---

## Data Flow: REPL Facade & Execution

The following diagram illustrates how the `SerenaReplTool` delegates commands through the `Facade` and API modules.

**REPL Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Tool as "SerenaReplTool"
    participant Repl as "SerenaRepl"
    participant Facade as "Facade"
    participant API as "EditApi / LspApi"

    LLM->>Tool: apply(code)
    Tool->>Repl: execute(code)
    Repl->>Facade: dispatch(method)
    Facade->>API: call_method()
    API-->>Facade: Result Object
    Facade-->>Repl: Representable
    Repl-->>Tool: Rendered Output String
    Tool-->>LLM: JSON-RPC Result
```
Sources: [src/serena/tools/repl_tools.py:1-65](), [src/serena/repl/repl.py:1-100](), [src/serena/repl/facade.py:50-80]()

---

## Specialized Implementation Concepts

### LSPFileBuffer
Maintains in-memory state of open files, tracking version increments and generating `didOpen` / `didChange` notifications.
*   **Implementation**: `LSPFileBuffer` class in [src/solidlsp/ls.py:95-100]().
*   **Lifecycle**: Manages reference counting (`ref_count`) and content hashing (`_content_hash`) [src/solidlsp/ls.py:106-125]().

Sources: [src/solidlsp/ls.py:95-125]()

### NamePathMatcher
Matches symbol name path expressions against file-local symbol hierarchies, supporting wildcards and overloads.
*   **Implementation**: `NamePathMatcher` in [src/serena/symbol.py:145-155]().

Sources: [src/serena/symbol.py:145-190]()

### ToolMarker Hierarchy
Tagging base classes used by `ToolRegistry` to enforce access control (e.g. editing permission or active project requirement).
*   **Implementation**: `ToolMarker`, `ToolMarkerCanEdit`, `ToolMarkerSymbolicRead`, `ToolMarkerOptional` in [src/serena/tools/tools_base.py:71-110]().

Sources: [src/serena/tools/tools_base.py:71-110]()