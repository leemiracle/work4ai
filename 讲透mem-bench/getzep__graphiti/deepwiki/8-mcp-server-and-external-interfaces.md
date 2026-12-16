<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 8 MCP Server and External Interfaces · fetched 2026-11-18 -->

# MCP Server and External Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/docker/Dockerfile](mcp_server/docker/Dockerfile)
- [mcp_server/docker/Dockerfile.standalone](mcp_server/docker/Dockerfile.standalone)
- [mcp_server/pyproject.toml](mcp_server/pyproject.toml)
- [mcp_server/uv.lock](mcp_server/uv.lock)
- [server/pyproject.toml](server/pyproject.toml)
- [server/tests/test_live_falkordb_int.py](server/tests/test_live_falkordb_int.py)
- [server/uv.lock](server/uv.lock)

</details>



## Purpose and Scope

This page documents how external systems interact with Graphiti through the Model Context Protocol (MCP) server and other external interfaces. The MCP server provides a standardized interface for AI assistants and IDE integrations to leverage Graphiti's temporal knowledge graph capabilities.

For information about the core Graphiti client API and direct Python integration, see [Graphiti Core Client](#4.1). For details about the REST API service, see [REST Service API](#8.3).

**Sources:** [mcp_server/pyproject.toml:1-5]()

---

## Model Context Protocol (MCP) Overview

The Model Context Protocol is a standard for exposing contextual data sources to AI assistants. Graphiti's MCP server implements this protocol to enable AI agents to:

- Maintain persistent memory across conversations through graph storage.
- Extract entities and relationships from user interactions.
- Query knowledge using semantic and hybrid search.
- Manage episodic data with temporal awareness.

The MCP server acts as a bridge between AI clients (Cursor, Claude Desktop, VS Code) and the Graphiti core framework, exposing graph operations as standardized MCP tools. The server is built using the `mcp` Python SDK [mcp_server/pyproject.toml:8-8]() and integrates with `graphiti-core` [mcp_server/pyproject.toml:10-10]().

**Sources:** [mcp_server/pyproject.toml:7-14]()

---

## MCP Server Architecture

The MCP server architecture bridges "Natural Language Space" (where AI agents operate) to "Code Entity Space" (where Graphiti classes and drivers manage data).

### System Component Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (AI Clients)"
        A["Cursor IDE"]
        B["Claude Desktop"]
        C["VS Code + Copilot"]
    end
    
    subgraph "MCP_Server_Layer (Code Entity Space)"
        D["mcp_server/main.py<br/>Entrypoint"]
        E["HTTP Transport<br/>:8000/mcp/"]
        F["stdio Transport<br/>stdin/stdout"]
    end
    
    subgraph "MCP_Tools_API (SDK Tools)"
        G["add_memory"]
        H["search_nodes"]
        I["search_memory_facts"]
        J["delete_entity_edge"]
        K["delete_episode"]
        L["summarize_saga"]
        M["build_communities"]
    end
    
    subgraph "Graphiti_Core_Integration"
        S["graphiti_core.Graphiti"]
        T["services.queue_service.QueueService"]
    end
    
    subgraph "Backend_Drivers"
        V["graphiti_core.drivers.GraphDriver"]
        W["Neo4jDriver"]
        X["FalkorDriver"]
    end
    
    A -->|HTTP| E
    B -->|stdio| F
    C -->|HTTP| E
    
    E --> D
    F --> D
    
    D --> G & H & I & J & K & L & M
    
    G --> T
    H --> S
    I --> S
    
    T --> S
    S --> V
    
    V --> W
    V --> X
```

**MCP Server Architecture**

This diagram shows how the MCP server bridges AI clients to Graphiti's core functionality. The server entrypoint in `main.py` [mcp_server/docker/Dockerfile:116-116]() handles both HTTP and stdio transports. The `mcp-server` package depends on `graphiti-core[falkordb]` [mcp_server/pyproject.toml:10-10]() to perform graph operations. It utilizes a `QueueService` for asynchronous episode processing.

**Sources:** [mcp_server/pyproject.toml:1-14](), [mcp_server/docker/Dockerfile:163-166]()

---

## Transport Mechanisms

The MCP server supports two transport protocols for client communication:

### HTTP Transport (Default)
The HTTP transport provides broad compatibility with MCP-enabled clients like Cursor.
- **Port**: Typically exposed on `8000` [mcp_server/docker/Dockerfile:185-185]().
- **Implementation**: Used for remote or containerized deployments.

**Sources:** [mcp_server/docker/Dockerfile:185-185](), [mcp_server/docker/Dockerfile.standalone:130-130]()

### stdio Transport
The stdio transport uses standard input/output, required by clients like Claude Desktop. This is useful for local integrations where the client launches the server as a subprocess.

**Sources:** [mcp_server/docker/Dockerfile:163-166]()

---

## REST Service API

In addition to the MCP server, the repository contains a FastAPI-based REST service (`graph-service`). This service provides a high-level HTTP interface for integrating Graphiti into web applications and services.

### REST API Component Mapping

```mermaid
graph LR
    subgraph "External_HTTP_Clients"
        A["Mobile Apps"]
        B["Web Services"]
    end

    subgraph "FastAPI_Service (Code Entity Space)"
        C["graph_service/main.py"]
        D["routers/ingest.py"]
        E["routers/retrieve.py"]
    end

    subgraph "Persistence"
        J["graphiti_core.drivers.Neo4jDriver"]
        K["graphiti_core.drivers.FalkorDriver"]
    end

    A & B -->|HTTP Requests| C
    
    C --> D & E
    
    D & E -->|Uses| L["graphiti_core.Graphiti"]
    L --> J & K
```

**REST Service Architecture**

The REST service is built using FastAPI [server/pyproject.toml:11-11]() and `uvicorn` [server/pyproject.toml:14-14](). It serves as a wrapper for the `graphiti-core` library [server/pyproject.toml:12-12](). Integration tests in `test_live_falkordb_int.py` exercise the full lifecycle from ingestion to search [server/tests/test_live_falkordb_int.py:7-10]().

**Sources:** [server/pyproject.toml:10-16](), [server/tests/test_live_falkordb_int.py:1-26]()

---

## Deployment Options

Graphiti supports multiple deployment scenarios via Docker:

1.  **FalkorDB Combined**: Extends the official `falkordb/falkordb` image to include the MCP server, running both in a single container [mcp_server/docker/Dockerfile:2-5]().
2.  **Standalone**: A `python:3.11-slim-bookworm` based image that runs only the MCP server and connects to an external database [mcp_server/docker/Dockerfile.standalone:2-5]().
3.  **Package Management**: Both environments use `uv` for high-performance dependency management and execution [mcp_server/docker/Dockerfile:19-21](), [mcp_server/docker/Dockerfile.standalone:13-15]().

For detailed setup instructions, see [Docker and Container Deployment](#8.2).

**Sources:** [mcp_server/docker/Dockerfile:1-5](), [mcp_server/docker/Dockerfile.standalone:1-5]()

---

## Child Pages
- [MCP Server for AI Agents](#8.1) — Details on tool APIs, sequential processing via `QueueService`, and YAML configuration.
- [Docker and Container Deployment](#8.2) — Deep dive into Dockerfiles for FalkorDB-combined and standalone orchestration.
- [REST Service API](#8.3) — Documentation for the FastAPI `graph-service`, including routers and DTOs.

---

