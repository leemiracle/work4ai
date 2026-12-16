<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 8 Application and API · fetched 2026-11-19 -->

# Application and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/customization.md](docs/api/customization.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/security.md](docs/api/security.md)
- [examples/54_API_Authorization_and_Authentication.ipynb](examples/54_API_Authorization_and_Authentication.ipynb)
- [examples/56_External_vectorization.ipynb](examples/56_External_vectorization.ipynb)
- [examples/74_OpenAI_Compatible_API.ipynb](examples/74_OpenAI_Compatible_API.ipynb)
- [src/python/txtai/api/__init__.py](src/python/txtai/api/__init__.py)
- [src/python/txtai/api/application.py](src/python/txtai/api/application.py)
- [src/python/txtai/api/base.py](src/python/txtai/api/base.py)
- [src/python/txtai/api/cluster.py](src/python/txtai/api/cluster.py)
- [src/python/txtai/api/routers/embeddings.py](src/python/txtai/api/routers/embeddings.py)
- [src/python/txtai/app/base.py](src/python/txtai/app/base.py)
- [test/python/testapi/testextension.py](test/python/testapi/testextension.py)

</details>



This page provides a high-level overview of the Application and API layers in txtai. These layers provide a unified interface to the core components—Embeddings, Pipelines, Workflows, and Agents—through both Python and HTTP.

## Application Layer

The `Application` class is the primary entry point for using txtai in Python with a configuration-first approach. It encapsulates the lifecycle of all components, from initialization to execution.

*   **YAML Configuration**: Applications are typically defined using YAML, which specifies models, pipeline settings, and workflow definitions [src/python/txtai/app/base.py:20-25]().
*   **Component Initialization**: The class handles the complex order of operations required to resolve dependencies between pipelines (e.g., ensuring a `similarity` pipeline is available for a `rag` pipeline) [src/python/txtai/app/base.py:93-142]().
*   **Writable Index**: It manages write locks to ensure thread-safe updates to the underlying embeddings index [src/python/txtai/app/base.py:66-67]().

For details, see [Application Layer](#8.1).

## REST API

The txtai API is built on [FastAPI](https://github.com/tiangolo/fastapi) and extends the `Application` class to expose functionality over HTTP.

*   **FastAPI Implementation**: The API uses a lifespan mechanism to initialize the global `INSTANCE` of the application based on the `CONFIG` environment variable [src/python/txtai/api/application.py:75-91]().
*   **Endpoint Categories**: Functionality is modularized into routers, including `embeddings`, `pipelines`, `workflows`, and `agents` [src/python/txtai/api/application.py:93-108]().
*   **Uvicorn Deployment**: The API is designed to run with production-ready ASGI servers like Uvicorn [docs/api/index.md:70-76]().

For details, see [REST API](#8.2).

### API Component Relationship

The following diagram illustrates how the API layer bridges the web interface to the internal code entities.

```mermaid
graph TD
    subgraph "Web/Network Space"
        HTTPRequest["HTTP Request"]
        FastAPIApp["fastapi.FastAPI<br>(src/python/txtai/api/application.py)"]
    end

    subgraph "Code Entity Space"
        APIInstance["txtai.api.base.API<br>(Global INSTANCE)"]
        AppInstance["txtai.app.base.Application"]
        
        subgraph "Routers"
            EmbedRouter["txtai.api.routers.embeddings.router"]
            WorkRouter["txtai.api.routers.workflow.router"]
        end
        
        subgraph "Core Engines"
            EmbedEngine["txtai.embeddings.Embeddings"]
            WorkflowEngine["txtai.workflow.Workflow"]
        end
    end

    HTTPRequest --> FastAPIApp
    FastAPIApp --> EmbedRouter
    FastAPIApp --> WorkRouter
    
    EmbedRouter --> APIInstance
    WorkRouter --> APIInstance
    
    APIInstance --"extends"--> AppInstance
    AppInstance --> EmbedEngine
    AppInstance --> WorkflowEngine
```
Sources: [src/python/txtai/api/application.py:134](), [src/python/txtai/api/base.py:12](), [src/python/txtai/api/routers/embeddings.py:20](), [src/python/txtai/app/base.py:19]()

## OpenAI Compatibility and MCP

To ensure interoperability with the broader AI ecosystem, txtai supports industry-standard protocols.

*   **OpenAI Compatibility**: By setting `openai: True` in the configuration, txtai exposes endpoints that mimic the OpenAI API, such as `/v1/chat/completions` and `/v1/embeddings` [examples/74_OpenAI_Compatible_API.ipynb:28-29]().
*   **Model Context Protocol (MCP)**: txtai integrates with the Model Context Protocol via `FastApiMCP`, allowing txtai tools to be used by MCP-compliant agents and IDEs [src/python/txtai/api/application.py:118-120]().

For details, see [OpenAI Compatibility and MCP](#8.3).

## Clustering and Sharding

For large-scale deployments, the `Cluster` class allows distributing an embeddings index across multiple physical nodes (shards).

*   **Sharding Strategy**: Documents are distributed across shards using `zlib.adler32` hashing of the document ID to ensure consistent placement [src/python/txtai/api/cluster.py:185-208]().
*   **Async Aggregation**: The cluster manager performs asynchronous HTTP requests to all shards and aggregates results using the `Aggregate` utility to merge scores and metadata [src/python/txtai/api/cluster.py:38-40, 210-221]().

For details, see [Clustering and Sharding](#8.4).

## Security and Authentication

The API layer provides several hooks for securing production deployments.

*   **Token Authorization**: A built-in `Authorization` dependency can be enabled via the `TOKEN` environment variable to enforce Bearer token checks [src/python/txtai/api/application.py:39-42]().
*   **Extensions and Dependencies**: Custom logic can be injected into the FastAPI app using the `EXTENSIONS` and `DEPENDENCIES` environment variables, allowing for custom OIDC or OAuth2 integrations [src/python/txtai/api/application.py:44-50, 109-116]().

For details, see [Security and Authentication](#8.5).

## Language Bindings

While the REST API uses standard JSON, txtai provides official client libraries to make integration seamless across different stacks.

| Language | Client Repository |
| :--- | :--- |
| **Python** | [neuml/txtai.py](https://github.com/neuml/txtai.py) |
| **JavaScript** | [neuml/txtai.js](https://github.com/neuml/txtai.js) |
| **Java** | [neuml/txtai.java](https://github.com/neuml/txtai.java) |
| **Rust** | [neuml/txtai.rs](https://github.com/neuml/txtai.rs) |
| **Go** | [neuml/txtai.go](https://github.com/neuml/txtai.go) |

Sources: [docs/api/index.md:113-122]()

### API Invocation Flow

The following diagram shows the sequence of a search request from a language binding through the API to the cluster.

```mermaid
sequenceDiagram
    participant Client as "txtai.js / txtai.rs Client"
    participant API as "txtai.api.base.API"
    participant Cluster as "txtai.api.cluster.Cluster"
    participant Shard as "Shard Node (API Instance)"

    Client->>API: GET /search?query=...
    API->>Cluster: search(query, limit, ...)
    Note over Cluster: shard() calculates adler32(id)
    Cluster->>Shard: GET [shard_url]/search
    Shard-->>Cluster: JSON Results
    Cluster->>Cluster: aggregate(results)
    Cluster-->>API: Combined List
    API-->>Client: HTTP 200 (JSON)
```
Sources: [src/python/txtai/api/base.py:28-43](), [src/python/txtai/api/cluster.py:41-80](), [src/python/txtai/api/cluster.py:185-208]()

For details, see [Language Bindings](#8.6).

---

