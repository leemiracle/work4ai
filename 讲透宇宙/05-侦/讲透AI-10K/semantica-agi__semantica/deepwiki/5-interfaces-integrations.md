<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 5 Interfaces & Integrations · fetched 2026-11-19 -->

# Interfaces & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/reference/mcp_server.md](docs/reference/mcp_server.md)
- [semantica/cli.py](semantica/cli.py)
- [semantica/context/_graph_cache.py](semantica/context/_graph_cache.py)
- [semantica/mcp_server/__init__.py](semantica/mcp_server/__init__.py)
- [semantica/vector_store/vector_store.py](semantica/vector_store/vector_store.py)
- [semantica_mcp/mcp/session.py](semantica_mcp/mcp/session.py)
- [semantica_mcp/mcp/tools/decisions.py](semantica_mcp/mcp/tools/decisions.py)
- [semantica_mcp/mcp/tools/graph.py](semantica_mcp/mcp/tools/graph.py)
- [tests/cli/test_cli_find_path.py](tests/cli/test_cli_find_path.py)
- [tests/test_cli_commands.py](tests/test_cli_commands.py)
- [tests/test_mcp_graph_source_freshness.py](tests/test_mcp_graph_source_freshness.py)
- [tests/test_mcp_server_link_persistence.py](tests/test_mcp_server_link_persistence.py)
- [tests/vector_store/test_vector_manager_persistent.py](tests/vector_store/test_vector_manager_persistent.py)

</details>



Semantica provides a multi-modal interface strategy designed to bridge the gap between human operators, automated pipelines, and Large Language Models. These interfaces range from a comprehensive Command-Line Interface (CLI) for DevOps and local engineering, to a FastAPI-based REST API server, a React-based Knowledge Explorer web-workbench, and native Model Context Protocol (MCP) support for AI agents. Additional integrations include IDE plugins for advanced interactive workflows and connectors to popular AI frameworks.

## Interface Topology

The following diagram illustrates the high-level architecture, showing how the various external interfaces interact with core internal components like the `Semantica` orchestrator and the `ContextGraph`.

### System Interface Map
```mermaid
graph TD
    subgraph "External_Access"
        CLI["semantica CLI"]
        REST["REST API FastAPI"]
        MCP["MCP Server"]
        EXPL["Knowledge Explorer React"]
    end

    subgraph "Core_Layer"
        ORCH["Semantica Orchestrator"]
        CTX["ContextGraph"]
        MEM["AgentMemory"]
    end

    subgraph "External_Integrations"
        AGNO["Agno Framework"]
        LC["LangChain Integration"]
        IDE["IDE Plugins"]
        LLM["LLM Providers"]
    end

    CLI --> ORCH
    REST --> ORCH
    EXPL --> REST
    MCP --> CTX
    AGNO --> CTX
    LC --> CTX
    IDE --> MCP
    ORCH --> CTX
    CTX --> LLM
```
This map shows external users and systems accessing Semantica through multiple channels: the CLI and REST API interface with the Semantica orchestrator directly; the Knowledge Explorer frontend relies on the REST API; the MCP Server interacts closely with the `ContextGraph` [semantica/mcp_server/__init__.py:83-120](); and various AI frameworks and IDE plugins integrate through MCP and context layers.

Sources: [semantica/cli.py:98-113](), [semantica/mcp_server/__init__.py:83-120]()

### Interface to Code Entity Mapping: Core Entrypoints

This diagram bridges natural language interface concepts to the core Python classes and modules responsible for handling CLI execution and server lifecycles.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CLI_CMD["semantica kg build command"]
        API_ROUTE["POST build HTTP endpoint"]
        EXPL_ROUTE["GET api info HTTP endpoint"]
        MCP_TOOL["GraphSession in MCP Server"]
    end

    subgraph "Code_Entity_Space"
        CLI_ENTRY["semantica.cli:main"]
        SERVER_APP["semantica.server:app"]
        BUILD_ROUTE["semantica.server:build_kb"]
        INFO_ROUTE["semantica.server:root"]
        SESS_OBJ["semantica_mcp.mcp.session:get_graph"]
    end

    CLI_CMD -.-> CLI_ENTRY
    API_ROUTE -.-> BUILD_ROUTE
    EXPL_ROUTE -.-> INFO_ROUTE
    MCP_TOOL -.-> SESS_OBJ
    SERVER_APP --> SESS_OBJ
    BUILD_ROUTE --> SERVER_APP
    INFO_ROUTE --> SERVER_APP
```
This mapping clarifies which Python entities handle particular commands and API routes users invoke at runtime.

Sources: [semantica/cli.py:98-113](), [semantica_mcp/mcp/session.py:38-80]()

### Interface to Code Entity Mapping: Explorer and RDF Parsing

This diagram bridges Explorer workbench operations and RDF file ingestion concepts directly to their backing FastAPI routes, WebSocket managers, and RDF parser utilities.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        EXPLORER_LAUNCH["semantica-explorer CLI"]
        WS_STREAM["ws graph-updates WebSocket"]
        RDF_INGEST["SKOS RDF file parser"]
    end

    subgraph "Code_Entity_Space"
        EXPL_INIT["semantica.explorer:main"]
        WS_MGR["semantica.explorer.ws:ConnectionManager"]
        RDF_PARSER["semantica.explorer.utils.rdf_parser:parse_skos_file"]
        SAFE_RDF["semantica.explorer.utils.rdf_parser:_safe_parse_rdf"]
    end

    EXPLORER_LAUNCH -.-> EXPL_INIT
    WS_STREAM -.-> WS_MGR
    RDF_INGEST -.-> RDF_PARSER
    RDF_PARSER --> SAFE_RDF
```
This diagram links high-level Explorer features and file parsing tasks to their exact module and function implementations.

Sources: [semantica/cli.py:98-113](), [semantica_mcp/mcp/session.py:38-80]()

---

## 5.1 Command-Line Interface (semantica CLI)

The `semantica` CLI serves as the primary interface for local user interaction, scripting, and CI/CD automation workflows. It is implemented primarily with `click` for command parsing and dispatch, and enhanced visually with `rich` to render progress bars, error cards, and formatted tables [semantica/cli.py:44-51]().

- **Shared Runtime Context:** Commands share a centralized `CLIContext` dataclass managing config paths, logging verbosity, JSON output mode, dry-run flags, and references to the core `Semantica` orchestrator instance [semantica/cli.py:98-113]().
- **Error Handling:** The CLI features rich, user-friendly error cards that display descriptive error messages with actionable hints on failures, falling back to JSON-formatted error outputs when `--json` is active [semantica/cli.py:152-164]().
- **Global Options:** Includes options like `--json`, `--quiet`, `--dry-run`, and backend overrides for graph and vector stores [semantica/cli.py:106-111]().
- **Command Groups:** Supports command groups such as `kg` (knowledge graph commands), `ingest`, `parse`, `split`, `normalize`, `extract`, `reason`, `decision`, and service-related commands [semantica/cli.py:98-113]().

For details, see [Command-Line Interface (semantica CLI)](#5.1).

Sources: [semantica/cli.py:44-51](), [semantica/cli.py:98-113](), [semantica/cli.py:152-164]()

---

## 5.2 REST API Server (semantica-server)

The REST API Server implements a FastAPI application that exposes Semantica capabilities over HTTP and WebSockets for integration into external systems.

- **Server Entrypoint:** The `app` FastAPI instance initializes with a lifespan context manager that handles startup and shutdown resource management, managing connection sessions and WebSockets.
- **Security & CORS:** Supports customizable CORS origins via environment variables, defaults limited to safe origins, and applies strict security headers on responses. API key authentication (`SEMANTICA_API_KEY`) is required for protected routes, failing closed if not configured, with an explicit opt-in for anonymous access (`SEMANTICA_ALLOW_ANONYMOUS=true`) for local development.
- **API Routes:** Provides core endpoints such as `/api/info` (framework info), `/health` (basic health check), and `/build` to start knowledge graph construction.

For details, see [REST API Server (semantica-server)](#5.2).

Sources: [semantica/cli.py:98-113]()

---

## 5.3 Knowledge Explorer (semantica-explorer)

The Knowledge Explorer is a web-based interactive workbench for browsing, querying, and managing the `ContextGraph`. It combines FastAPI backend services with a React frontend featuring interactive graph visualizations.

- **Backend:** Uses FastAPI to serve API routes under `/api/*` and hosts frontend static assets bundled by Vite.
- **GraphSession:** Central backend wrapper implementing thread-safe graph querying, mutation, caching, and search index integration [semantica_mcp/mcp/session.py:38-80]().
- **RDF Parsing Utilities:** Supports importing SKOS and RDF vocabularies by parsing `.ttl` and `.rdf` files, guarding against XXE vulnerabilities and extracting structured node and edge dictionaries.

For details, see [Knowledge Explorer (semantica-explorer)](#5.3).

Sources: [semantica_mcp/mcp/session.py:38-80]()

---

## 5.4 MCP Server (semantica-mcp)

The Model Context Protocol (MCP) server implements an interface specifically tailored to enable AI agents to interact with Semantica's `ContextGraph` and Knowledge Intelligence services natively [semantica/mcp_server/__init__.py:1-8]().

- **Protocol:** Exposes 15 MCP tools and readable resources accessible via `semantica://` URIs [docs/reference/mcp_server.md:43-44]().
- **Transport:** Communicates using standard I/O (stdio) transport for lightweight integration in varied environments [docs/reference/mcp_server.md:33-39]().
- **Editor Integration:** Supports editor-specific configurations facilitating seamless usage in platforms such as Claude Desktop, Cursor, Windsurf, VS Code, Cline, and Roo Code [docs/reference/mcp_server.md:60-70]().
- **Persistent Graphs:** Can load a `ContextGraph` from a specified path (`SEMANTICA_KG_PATH`) on startup, allowing state to persist across server restarts [semantica/mcp_server/__init__.py:100-120]().

For details, see [MCP Server (semantica-mcp)](#5.4).

Sources: [semantica/mcp_server/__init__.py:1-8](), [semantica/mcp_server/__init__.py:100-120](), [docs/reference/mcp_server.md:33-44]()

---

## 5.5 IDE Plugins & Skills (plugins/)

Semantica offers a modular plugin system bundled with domain-specific skills and AI agents, providing rich capabilities for interactive knowledge work inside modern AI-enabled editors.

- **Skill Set:** Contains domain skills including causal analysis, temporal reasoning, provenance verification, compliance, and policy enforcement.
- **Agents:** Includes AI agents orchestrating high-level workflows and knowledge contextualization.
- **Manifests:** Ships with per-platform manifests for Claude Code, Cursor, Codex, Cline, Windsurf, Continue, OpenClaw, and VS Code.

For details, see [IDE Plugins & Skills (plugins/)](#5.5).

Sources: [semantica/cli.py:98-113]()

---

## 5.6 Framework Integrations (Agno, CrewAI, LangChain, Google ADK, OpenClaw)

Semantica integrates tightly with multiple AI and enterprise frameworks, providing adapters, toolkits, and connectors for advanced data workflows.

- **LLM Provider Abstraction:** The `semantica.llms` module provides a unified `LLMProvider` interface for various LLM services, allowing interchangeable use of providers without code changes. It supports structured output, streaming, and batch inference.
- **Framework Adapters:** Provides integration layers and tools for Agno toolkits, CrewAI tooling, LangChain retrievers/vectorstores and tools, Google ADK session_service and tools, OpenClaw integration, and ontology verification.

For details, see [Framework Integrations (Agno, CrewAI, LangChain, Google ADK, OpenClaw)](#5.6).

Sources: [semantica/cli.py:98-113]()

---

