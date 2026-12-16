<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 11 MCP Tools Reference · fetched 2026-11-19 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker_validation_nightly.yml](.github/workflows/docker_validation_nightly.yml)
- [.github/workflows/test_mcp.yml](.github/workflows/test_mcp.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.ci](Dockerfile.ci)
- [cognee-mcp/Dockerfile](cognee-mcp/Dockerfile)
- [cognee-mcp/README.md](cognee-mcp/README.md)
- [cognee-mcp/entrypoint.sh](cognee-mcp/entrypoint.sh)
- [cognee-mcp/pyproject.toml](cognee-mcp/pyproject.toml)
- [cognee-mcp/src/__init__.py](cognee-mcp/src/__init__.py)
- [cognee-mcp/src/client.py](cognee-mcp/src/client.py)
- [cognee-mcp/src/cognee_client.py](cognee-mcp/src/cognee_client.py)
- [cognee-mcp/src/server.py](cognee-mcp/src/server.py)
- [cognee-mcp/src/server_utils.py](cognee-mcp/src/server_utils.py)
- [cognee-mcp/src/test_client.py](cognee-mcp/src/test_client.py)
- [cognee-mcp/tests/test_code_search.py](cognee-mcp/tests/test_code_search.py)
- [cognee-mcp/tests/test_forget_clean_history.py](cognee-mcp/tests/test_forget_clean_history.py)
- [cognee-mcp/tests/test_mcp_improve.py](cognee-mcp/tests/test_mcp_improve.py)
- [cognee-mcp/tests/test_mcp_server_hardening.py](cognee-mcp/tests/test_mcp_server_hardening.py)
- [cognee-mcp/tests/test_recall_code_query.py](cognee-mcp/tests/test_recall_code_query.py)
- [cognee-mcp/tests/test_recall_references.py](cognee-mcp/tests/test_recall_references.py)
- [cognee-mcp/tests/test_recall_summary.py](cognee-mcp/tests/test_recall_summary.py)
- [cognee-mcp/tests/test_remember_ontology.py](cognee-mcp/tests/test_remember_ontology.py)
- [cognee-mcp/uv.lock](cognee-mcp/uv.lock)
- [docker-compose.yml](docker-compose.yml)
- [entrypoint.sh](entrypoint.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/docker_validation.sh](scripts/docker_validation.sh)
- [uv.lock](uv.lock)

</details>



This document provides a high-level reference for all Model Context Protocol (MCP) servers and tools exposed by the `cognee-mcp` server package [cognee-mcp/README.md:8-10](). These tools bridge AI assistants with Cognee's underlying semantic memory and knowledge graph infrastructure [cognee-mcp/README.md:34-48]().

For deep technical details on ingestion, lifecycle tasks, and developer rule tools, see [Data Management Tools](#11.1). For details on query strategies, search types, and monitoring, see [Search and Query Tools](#11.2). For network transports, environment configuration, and tool mode flags, see [MCP Server Configuration](#11.3).

Sources: [cognee-mcp/README.md:8-48]()

## Overview and Architecture

The Cognee MCP server is built on top of the `FastMCP` framework [cognee-mcp/src/server.py:75-79]() and coordinates interactions through a unified `CogneeClient` layer [cognee-mcp/src/cognee_client.py:72-126](). The server operates in either **Direct Mode** (embedding local package execution) or **API Mode** (forwarding requests to a remote FastAPI server or Cognee Cloud) [cognee-mcp/src/cognee_client.py:96-126]().

Title: "MCP Server Architecture and Code Entities"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        "AIClient"[""AI Agent Client<br/>(Claude Desktop / Cursor)""]
    end

    subgraph "CodeEntitySpace"
        subgraph "TransportLayer"
            "stdio"[""stdio pipe<br/>src/server.py""]
            "sse"[""SSE stream<br/>src/server.py""]
            "http"[""Streamable HTTP<br/>src/server.py""]
        end

        subgraph "ServerCore"
            "FastMCP"[""FastMCP Instance<br/>src/server.py:mcp""]
            "ToolRegistry"[""ToolRegistry Class<br/>src/tool_registry.py""]
            "CogneeClient"[""CogneeClient Class<br/>src/cognee_client.py""]
        end

        subgraph "Backends"
            "DirectBackend"[""Local Cognee Package<br/>cognee.*""]
            "ApiBackend"[""Remote FastAPI Server<br/>/api/v1/*""]
        end
    end

    "AIClient" --> "stdio"
    "AIClient" --> "sse"
    "AIClient" --> "http"

    "stdio" --> "FastMCP"
    "sse" --> "FastMCP"
    "http" --> "FastMCP"

    "FastMCP" --> "ToolRegistry"
    "ToolRegistry" --> "CogneeClient"

    "CogneeClient" -->|"Direct Mode"| "DirectBackend"
    "CogneeClient" -->|"API Mode"| "ApiBackend"
```

Sources: [cognee-mcp/src/server.py:75-80](), [cognee-mcp/src/cognee_client.py:72-126]()

## Tool Execution Flow

When an MCP client invokes a tool method, the execution passes through standard safety wrappers, input validations, and client routing before hitting the backend storage layers.

Title: "Tool Execution Lifecycle and Code Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        "AgentQuery"[""Agent Prompt / Tool Call""]
    end

    subgraph "CodeEntitySpace"
        subgraph "ServerRuntime"
            "ServerPy"[""FastMCP Handler<br/>src/server.py""]
            "StdoutRedirect"[""Redirect stdout to stderr<br/>src/server.py:9""]
        end

        subgraph "ClientRouting"
            "ClientPy"[""CogneeClient Dispatcher<br/>src/cognee_client.py""]
            "HttpAsync"[""httpx.AsyncClient<br/>src/cognee_client.py:117""]
        end

        subgraph "StorageBackends"
            "SqlAlchemyBackend"[""Relational Store<br/>sqlalchemy""]
            "VectorGraphBackend"[""Vector & Graph Stores<br/>lancedb / ladybug""]
        end
    end

    "AgentQuery" --> "ServerPy"
    "ServerPy" --> "StdoutRedirect"
    "StdoutRedirect" --> "ClientPy"
    "ClientPy" -->|"API Mode"| "HttpAsync"
    "ClientPy" -->|"Direct Mode"| "SqlAlchemyBackend"
    "HttpAsync" --> "SqlAlchemyBackend"
    "SqlAlchemyBackend" --> "VectorGraphBackend"
```

Sources: [cognee-mcp/src/server.py:9-21](), [cognee-mcp/src/cognee_client.py:114-126]()

## Sub-Topics and Child Pages

### Data Management Tools

Data management tools handle dataset creation, document ingestion, session caching, and cleanup operations. High-level commands like `remember` handle immediate memory insertion or background processing, while utility functions inspect available datasets and operational logs [cognee-mcp/README.md:43-48]().

For detailed documentation on `cognify`, `save_interaction`, `prune`, `get_datasets`, `get_data`, and developer rule tools, see [Data Management Tools](#11.1).

Sources: [cognee-mcp/src/server.py:34-46](), [cognee-mcp/README.md:43-48]()

### Search and Query Tools

Search tools provide multi-strategy semantic recall over stored knowledge graphs and vector indices. The core `recall` tool unifies access patterns, whereas specialized routines execute brute-force triplet matching, completion-based RAG, and monitoring of background `cognify_status` jobs [cognee-mcp/README.md:46]().

For comprehensive coverage of `SearchType` parameters, query patterns, and state tracking, see [Search and Query Tools](#11.2).

Sources: [cognee-mcp/README.md:46](), [cognee-mcp/src/server_utils.py:10-16]()

### MCP Server Configuration

The MCP server supports configurable transport bindings (`stdio`, `sse`, `http`), authorization schemas (`bearer`, `x-api-key`), tool visibility tiers (`DEFAULT_TAG`, `MEMORY_TAG`), and strict DNS rebinding protections [cognee-mcp/README.md:40-41]().

For configuration variables, client configuration files, CORS settings, and `COGNEE_MCP_TOOL_MODE` controls, see [MCP Server Configuration](#11.3).

Sources: [cognee-mcp/src/server.py:41-46](), [cognee-mcp/src/server.py:136-176](), [cognee-mcp/README.md:40-41]()

---

