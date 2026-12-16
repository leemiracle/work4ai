<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 2 User Interfaces · fetched 2026-11-18 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/__init__.py](cognee/__init__.py)
- [cognee/api/client.py](cognee/api/client.py)
- [cognee/api/v1/ui/__init__.py](cognee/api/v1/ui/__init__.py)
- [cognee/api/v1/ui/ui.py](cognee/api/v1/ui/ui.py)
- [cognee/api/v1/users/routers/__init__.py](cognee/api/v1/users/routers/__init__.py)
- [cognee/cli/_cognee.py](cognee/cli/_cognee.py)
- [cognee/modules/users/methods/get_user_id_by_email.py](cognee/modules/users/methods/get_user_id_by_email.py)
- [cognee/tests/cli_tests/cli_unit_tests/test_ui_summary.py](cognee/tests/cli_tests/cli_unit_tests/test_ui_summary.py)
- [cognee/tests/integration/api/test_ui_startup_cleanup_docker.py](cognee/tests/integration/api/test_ui_startup_cleanup_docker.py)
- [cognee/tests/unit/api/v1/ui/__init__.py](cognee/tests/unit/api/v1/ui/__init__.py)
- [cognee/tests/unit/api/v1/ui/test_docker_preflight.py](cognee/tests/unit/api/v1/ui/test_docker_preflight.py)
- [cognee/tests/unit/api/v1/ui/test_mcp_port_startup.py](cognee/tests/unit/api/v1/ui/test_mcp_port_startup.py)
- [cognee/tests/unit/api/v1/ui/test_startup_cleanup.py](cognee/tests/unit/api/v1/ui/test_startup_cleanup.py)
- [docs/docker-colima-setup.md](docs/docker-colima-setup.md)

</details>



This page provides an overview of the primary interfaces for interacting with Cognee: the Python API, command-line interface (CLI), REST API server, Model Context Protocol (MCP) server, and web frontend. Each interface provides access to Cognee's core functionality—data ingestion, knowledge graph generation, and search—with different levels of abstraction and integration patterns suitable for various use cases [cognee/api/client.py:1-68](), [cognee/__init__.py:1-15]().

For detailed documentation of specific interfaces, see:
- [Python API Reference](#2.1) for programmatic Python integration.
- [CLI Interface](#2.2) for command-line usage.
- [REST API Server](#2.3) for HTTP-based integration.
- [MCP Server for AI Agents](#2.4) for AI agent integration (Claude, Cursor, etc.).
- [Web Frontend](#2.5) for graph visualization and management.
- [Agents API and Registry](#2.6) for managing AI agents.
- [Sessions and Activity APIs](#2.7) for tracking user and pipeline activity.
- [Cloud Connect, Export, and Push](#2.8) for cloud integration and data portability.

Sources: [cognee/api/client.py:1-68](), [cognee/__init__.py:1-15]()

## Interface Architecture Overview

Cognee exposes several distinct user-facing interfaces, all of which converge on a common set of core API functions defined in `cognee/api/v1/` and `cognee/__init__.py`. This architecture enables developers to choose the integration pattern that best fits their workflow while maintaining consistent functionality across all access methods [cognee/api/client.py:21-68](), [cognee/__init__.py:37-89](), [cognee/cli/_cognee.py:90-131]().

Diagram: User Interface Architecture and Entry Points (Natural Language Space to Code Entity Space)

```mermaid
graph TB
    subgraph "User_Interfaces"
        PythonAPI["Python API"]
        CLI["CLI Interface"]
        RestAPI["REST API Server"]
        McpServer["MCP Server"]
        WebUi["Web Frontend"]
    end

    subgraph "Code_Entities_And_Routers"
        PythonAPI --> InitPy["cognee/__init__.py"]
        CLI --> CliCognee["cognee/cli/_cognee.py"]
        RestAPI --> ClientPy["cognee/api/client.py"]
        McpServer --> McpServerPy["cognee-mcp/src/server.py"]
        WebUi --> UiModule["cognee.api.v1.ui.ui"]

        ClientPy --> AddRouter["cognee.api.v1.add.routers.get_add_router"]
        ClientPy --> CognifyRouter["cognee.api.v1.cognify.routers.get_cognify_router"]
        ClientPy --> SearchRouter["cognee.api.v1.search.routers.get_search_router"]
        ClientPy --> RememberRouter["cognee.api.v1.remember.routers.get_remember_router"]
        ClientPy --> RecallRouter["cognee.api.v1.recall.routers.get_recall_router"]
    end

    subgraph "Core_Functions"
        InitPy --> AddFunc["cognee.api.v1.add.add"]
        InitPy --> CognifyFunc["cognee.api.v1.cognify.cognify"]
        InitPy --> SearchFunc["cognee.api.v1.search.search"]
        InitPy --> RememberFunc["cognee.api.v1.remember.remember"]
        InitPy --> RecallFunc["cognee.api.v1.recall.recall"]

        AddRouter --> AddFunc
        CognifyRouter --> CognifyFunc
        SearchRouter --> SearchFunc
        RememberRouter --> RememberFunc
        RecallRouter --> RecallFunc
    end
```
Sources: [cognee/api/client.py:21-68](), [cognee/__init__.py:37-89](), [cognee/cli/_cognee.py:90-131]()

## Interface Comparison

| Interface | Entry Point | Use Case | Authentication | Deployment Model |
|-----------|-------------|----------|----------------|------------------|
| **Python API** | `import cognee` | Direct Python integration, notebooks, scripts | Environment variables | In-process |
| **CLI** | `cognee-cli` | Command-line automation, shell scripts | Environment variables | Local executable |
| **REST API** | HTTP endpoints | Web applications, microservices, language-agnostic clients | JWT / API Keys | HTTP server (`cognee/api/client.py`) |
| **MCP Server** | MCP protocol | AI agents (Claude Desktop, Cursor, Cline) | stdio / SSE | Separate process / Docker |
| **Web Frontend** | Browser | Interactive graph visualization, dataset management | JWT / API Keys | Next.js App (`cognee/api/v1/ui/ui.py`) |

Sources: [cognee/api/client.py:1-68](), [cognee/__init__.py:37-89](), [cognee/api/v1/ui/ui.py:1-25]()

---

## 2.1. Python API Reference

The Python API is the primary programmatic entry point for Cognee. It exposes both a low-level V1 data pipeline and a high-level V2 memory-oriented interface (`remember`, `recall`, `improve`, `forget`). All functions are implemented as asynchronous coroutines imported directly via `import cognee` [cognee/__init__.py:37-89]().

For comprehensive function signatures, parameters, and return types, see [Python API Reference](#2.1).

Sources: [cognee/__init__.py:37-89]()

## 2.2. CLI Interface

The command-line interface provides shell-based execution for Cognee tasks, wrapping core Python functions and supporting remote REST API delegation via `--api-url`, multi-user isolation via `--user-id`, and web UI launching using the `-ui` flag [cognee/cli/_cognee.py:134-180]().

For available commands and flags, see [CLI Interface](#2.2).

Sources: [cognee/cli/_cognee.py:134-180]()

## 2.3. REST API Server

The FastAPI server initializes database migrations, manages background workers, and exposes modular routers under `/api/v1/` for authentication, datasets, data ingestion, cognification, search, and activity tracking [cognee/api/client.py:21-68]().

For endpoint lists and request/response payloads, see [REST API Server](#2.3).

Sources: [cognee/api/client.py:21-68]()

## 2.4. MCP Server for AI Agents

The Model Context Protocol (MCP) server enables AI coding assistants and agents (such as Claude Desktop and Cursor) to interact with Cognee memory tools using either direct in-process execution or HTTP communication with a running REST server [cognee/__init__.py:73-89]().

Diagram: MCP Tool to Code Mapping (Natural Language Space to Code Entity Space)

```mermaid
graph LR
    subgraph "Natural_Language_Tools"
        ToolRemember["remember"]
        ToolRecall["recall"]
        ToolCognify["cognify"]
        ToolSearch["search"]
    end

    subgraph "Code_Entity_Registry"
        MCPServer["cognee-mcp/src/server.py"]
        MCPClient["cognee-mcp/src/cognee_client.py"]
    end

    subgraph "Core_API_Functions"
        CoreRem["cognee.api.v1.remember.remember"]
        CoreRec["cognee.api.v1.recall.recall"]
        CoreCog["cognee.api.v1.cognify.cognify"]
        CoreSea["cognee.api.v1.search.search"]
    end

    ToolRemember --> MCPServer --> MCPClient --> CoreRem
    ToolRecall --> MCPServer --> MCPClient --> CoreRec
    ToolCognify --> MCPServer --> MCPClient --> CoreCog
    ToolSearch --> MCPServer --> MCPClient --> CoreSea
```
Sources: [cognee/__init__.py:73-89]()

For transport configurations and tool registry details, see [MCP Server for AI Agents](#2.4).

## 2.5. Web Frontend

The Next.js web frontend offers an interactive graphical user interface for dataset management, graph visualization, settings configuration, and search evaluation. It can be spun up locally via `cognee.api.v1.ui.start_ui()` or managed via containerized workflows [cognee/api/v1/ui/ui.py:27-81](), [cognee/__init__.py:63-63]().

For setup guides and UI features, see [Web Frontend](#2.5).

Sources: [cognee/api/v1/ui/ui.py:27-81](), [cognee/__init__.py:63-63]()

## 2.6. Agents API and Registry

The agents management system handles agent creation, registration, connection tracking, and dedicated execution modes via the `/v1/agents` endpoints [cognee/api/client.py:31-31]().

For details on agent lifecycles and registry operations, see [Agents API and Registry](#2.6).

Sources: [cognee/api/client.py:31-31]()

## 2.7. Sessions and Activity APIs

This subsystem covers session state lifecycles, usage metrics tracking, pipeline run histories, OpenTelemetry span collection, sync operations, and OpenAI-compatible `/v1/responses` endpoints [cognee/api/client.py:29-29](), [cognee/api/client.py:48-48]().

For activity schemas and session management, see [Sessions and Activity APIs](#2.7).

Sources: [cognee/api/client.py:29-29](), [cognee/api/client.py:48-48]()

## 2.8. Cloud Connect, Export, and Push

Provides remote synchronization capabilities, data portability via export archives, and cloud client abstractions through functions like `cognee.serve()`, `cognee.export()`, and `cognee.push()` [cognee/__init__.py:76-89]().

For cloud connectivity configurations, see [Cloud Connect, Export, and Push](#2.8).

Sources: [cognee/__init__.py:76-89]()

---

