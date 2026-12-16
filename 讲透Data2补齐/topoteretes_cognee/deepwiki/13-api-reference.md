<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 13 API Reference · fetched 2026-11-22 -->

# API Reference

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



This document provides a high-level overview of the Cognee API architecture and its public interfaces. It summarizes the REST API endpoints, Python SDK functions, database adapter interfaces, and the Model Context Protocol (MCP) server that enable interaction with the Cognee knowledge engine.

This is a parent overview page. For deep technical details, parameter definitions, and usage examples, refer to the child pages:
- Python API Complete Reference: See [Python API Complete Reference](#13.1)
- Database Adapter Interfaces: See [Database Adapter Interfaces](#13.2)
- REST API Endpoints: See [REST API Endpoints](#13.3)
- MCP Protocol Reference: See [MCP Protocol Reference](#13.4)

---

## API Architecture Overview

Cognee exposes multiple API access layers to interact with its semantic knowledge engine: a FastAPI-backed REST server, a high-level Python SDK, and an MCP protocol server for AI agents. These interfaces share common authentication mechanisms, data transfer objects (DTOs), and connect to the underlying triple-database architecture.

Title: Cognee API Connectivity
```mermaid
graph TB
    subgraph "Client Interfaces"
        RestClient["RestClient<br/>(HTTP/HTTPS)"]
        PythonClient["PythonSDK<br/>(cognee.add, cognify, search)"]
        MCPClient["MCPClients<br/>(Claude, Cursor, VS Code)"]
    end
    
    subgraph "API Layer"
        FastAPIServer["FastAPIServer<br/>(cognee/api/client.py)"]
        PythonAPI["PythonAPI<br/>(cognee/__init__.py)"]
        MCPServer["MCPServer<br/>(MCPProtocolImplementation)"]
    end
    
    subgraph "Router Layer"
        AddRouter["AddRouter<br/>(get_add_router)"]
        CognifyRouter["CognifyRouter<br/>(get_cognify_router)"]
        SearchRouter["SearchRouter<br/>(get_search_router)"]
        DatasetsRouter["DatasetsRouter<br/>(get_datasets_router)"]
        PermissionsRouter["PermissionsRouter<br/>(get_permissions_router)"]
        SettingsRouter["SettingsRouter<br/>(get_settings_router)"]
        DeleteRouter["DeleteRouter<br/>(get_delete_router)"]
        VisualizeRouter["VisualizeRouter<br/>(get_visualize_router)"]
    end
    
    subgraph "Core Services"
        AuthService["AuthService<br/>(get_authenticated_user)"]
        DTOLayer["DTOLayer<br/>(InDTO / OutDTO)"]
    end
    
    subgraph "Backend"
        CorePipeline["CorePipeline<br/>(cognify, add, search, memify)"]
        DatabaseLayer["DatabaseLayer<br/>(Relational, Vector, Graph)"]
    end
    
    RestClient --> FastAPIServer
    PythonClient --> PythonAPI
    MCPClient --> MCPServer
    
    FastAPIServer --> AddRouter
    FastAPIServer --> CognifyRouter
    FastAPIServer --> SearchRouter
    FastAPIServer --> DatasetsRouter
    FastAPIServer --> PermissionsRouter
    FastAPIServer --> SettingsRouter
    FastAPIServer --> DeleteRouter
    FastAPIServer --> VisualizeRouter
    
    PythonAPI --> CorePipeline
    MCPServer --> CorePipeline
    
    AddRouter --> AuthService
    CognifyRouter --> AuthService
    SearchRouter --> AuthService
    DatasetsRouter --> AuthService
    
    AddRouter --> DTOLayer
    CognifyRouter --> DTOLayer
    SearchRouter --> DTOLayer
    
    AddRouter --> CorePipeline
    CognifyRouter --> CorePipeline
    SearchRouter --> CorePipeline
    DatasetsRouter --> CorePipeline
    
    CorePipeline --> DatabaseLayer
```
Sources: [cognee/api/client.py:28-66](), [cognee/__init__.py:37-116]()

---

## REST API Structure

Cognee's REST API is structured as a set of modular FastAPI routers [cognee/api/client.py:28-66](). Each router groups related endpoints by function such as data addition, cognify processing, searching, dataset management, permissions, and visualization. For comprehensive request/response payloads, see [REST API Endpoints](#13.3).

Title: REST Router Dependencies
```mermaid
graph TB
    subgraph "FastAPI Server"
        Server["cognee/api/client.py"]
    end
    
    subgraph "Router Modules"
        AddEndpoints["AddEndpoints<br/>(/v1/add)"]
        CognifyEndpoints["CognifyEndpoints<br/>(/v1/cognify)"]
        SearchEndpoints["SearchEndpoints<br/>(/v1/search)"]
        DatasetEndpoints["DatasetEndpoints<br/>(/v1/datasets)"]
        PermissionsEndpoints["PermissionsEndpoints<br/>(/v1/permissions)"]
        VisualizeEndpoints["VisualizeEndpoints<br/>(/v1/visualize)"]
        DeleteEndpoints["DeleteEndpoints<br/>(/v1/delete)"]
    end
    
    subgraph "Auth Dependency"
        AuthDep["AuthDependency<br/>(get_authenticated_user)"]
    end
    
    Server --> AddEndpoints
    Server --> CognifyEndpoints
    Server --> SearchEndpoints
    Server --> DatasetEndpoints
    Server --> PermissionsEndpoints
    Server --> VisualizeEndpoints
    Server --> DeleteEndpoints
    
    AddEndpoints --> AuthDep
    CognifyEndpoints --> AuthDep
    SearchEndpoints --> AuthDep
    DatasetEndpoints --> AuthDep
    PermissionsEndpoints --> AuthDep
    VisualizeEndpoints --> AuthDep
```
Sources: [cognee/api/client.py:28-66]()

---

## Python SDK Functions

The Python SDK offers direct programmatic access with high-level functions that encapsulate Cognee core pipeline operations, available directly via `import cognee`. For complete signatures and examples, see [Python API Complete Reference](#13.1).

| Function       | Description                                          | Source                      |
|----------------|------------------------------------------------------|-----------------------------|
| `add()`         | Add data to datasets for processing and graph building | [cognee/__init__.py:40-40]() |
| `cognify()`     | Process data into semantically rich knowledge graphs | [cognee/__init__.py:42-42]() |
| `search()`      | Search knowledge graphs with various retrieval strategies | [cognee/__init__.py:50-50]() |
| `memify()`      | Run graph enrichment pipelines                        | [cognee/__init__.py:43-43]() |
| `visualize_graph()` | Generate interactive HTML visualizations of graphs | [cognee/__init__.py:53-53]() |
| `serve()`       | Start the Cognee FastAPI server and cloud connectivity | [cognee/__init__.py:82-82]() |
| `push()`        | Upload local graph data to remote instance           | [cognee/__init__.py:85-85]() |
| `export()`      | Export graphs to various formats                     | [cognee/__init__.py:87-87]() |

Sources: [cognee/__init__.py:37-116]()

---

## Database Adapter Interfaces

Cognee abstracts its database layer using distinct interfaces (`VectorDBInterface`, `GraphDBInterface`, `CacheDBInterface`, and `SQLAlchemyAdapter`) to support multiple database backends [cognee/__init__.py:1-119](). For detailed interface methods and configuration, see [Database Adapter Interfaces](#13.2).

Title: Database Adapters and Interfaces
```mermaid
graph LR
    subgraph "Vector Database Space"
        VectorDBInterface["VectorDBInterface"]
        LanceDBAdapter["LanceDBAdapter"]
        PGVectorAdapter["PGVectorAdapter"]
    end
    
    subgraph "Graph Database Space"
        GraphDBInterface["GraphDBInterface"]
        LadybugAdapter["LadybugAdapter"]
        Neo4jAdapter["Neo4jAdapter"]
    end
    
    subgraph "Relational Database"
        SQLAlchemyAdapter["SQLAlchemyAdapter"]
    end
    
    VectorDBInterface --> LanceDBAdapter
    VectorDBInterface --> PGVectorAdapter
    
    GraphDBInterface --> LadybugAdapter
    GraphDBInterface --> Neo4jAdapter
```
Sources: [cognee/__init__.py:1-119]()

---

## Bridging Natural Language to Code Entity Space

### Natural Language Intent to Knowledge Pipeline
Natural language instructions to ingest and structure data are translated through Python SDK entrypoints or REST routers into pipeline executions and database persistence operations.

Title: NL Intent to Knowledge Pipeline
```mermaid
graph LR
    NL["NaturalLanguage:<br/>\"Create Knowledge Graph\""] -->|invokes| AddOp["cognee.add()"]
    AddOp -->|writes to| Dataset["DatasetManager<br/>(cognee.api.v1.datasets)"]
    AddOp -->|triggers| Pipeline["CognifyPipeline<br/>(cognee.cognify)"]
    Pipeline --> GraphDB["GraphEngine<br/>(GraphDBInterface)"]
    Pipeline --> VectorDB["VectorEngine<br/>(VectorDBInterface)"]
    CognifyAPI["POST /v1/cognify"] -->|calls| Pipeline
    AddAPI["POST /v1/add"] -->|calls| AddOp
```
Sources: [cognee/__init__.py:37-43](), [cognee/api/client.py:29-33]()

### Natural Language Intent to Retrieval System
Queries expressed in natural language are processed via search APIs and resolved against both vector embeddings and graph triplet structures.

Title: NL Intent to Retrieval System
```mermaid
graph LR
    NLSearch["NaturalLanguage:<br/>\"Search Knowledge Graph\""] --> SearchAPI["POST /v1/search"]
    SearchAPI --> SearchRouter["SearchRouter<br/>(get_search_router)"]
    SearchRouter --> SearchService["cognee.search()"]
    SearchService --> GraphDBInterface
    SearchService --> VectorDBInterface
    SearchService -->|returns| SearchResult["SearchResult<br/>(DTOs)"]
    PythonSDKSearch["cognee.search()"] --> SearchService
```
Sources: [cognee/__init__.py:50-50](), [cognee/api/client.py:48-48]()

---

## Summary

Cognee's API architecture provides versatile access models across REST endpoints, Python SDK functions, and MCP tools, backed by modular routers, authentication services, and an extensible database adapter pattern.

For complete reference documentation, visit the child pages:
- [Python API Complete Reference](#13.1)
- [Database Adapter Interfaces](#13.2)
- [REST API Endpoints](#13.3)
- [MCP Protocol Reference](#13.4)

---
Sources:
- [cognee/api/client.py:28-66]()
- [cognee/__init__.py:37-116]()

---

