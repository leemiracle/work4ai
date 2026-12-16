<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 11 CLI & API · fetched 2026-11-16 -->

# CLI & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.api-docs.md](docs/README.api-docs.md)
- [docs/generate-api-docs.py](docs/generate-api-docs.py)
- [trustgraph-base/trustgraph/api/__init__.py](trustgraph-base/trustgraph/api/__init__.py)
- [trustgraph-base/trustgraph/api/api.py](trustgraph-base/trustgraph/api/api.py)
- [trustgraph-base/trustgraph/api/async_bulk_client.py](trustgraph-base/trustgraph/api/async_bulk_client.py)
- [trustgraph-base/trustgraph/api/bulk_client.py](trustgraph-base/trustgraph/api/bulk_client.py)
- [trustgraph-base/trustgraph/api/config.py](trustgraph-base/trustgraph/api/config.py)
- [trustgraph-base/trustgraph/api/types.py](trustgraph-base/trustgraph/api/types.py)
- [trustgraph-cli/trustgraph/cli/load_knowledge.py](trustgraph-cli/trustgraph/cli/load_knowledge.py)
- [trustgraph-cli/trustgraph/cli/load_turtle.py](trustgraph-cli/trustgraph/cli/load_turtle.py)

</details>



TrustGraph provides two primary interfaces for interacting with a deployed system: **command-line tools** (the `tg-*` commands) and a **Python API client** (the `trustgraph.api` package). Both interfaces communicate exclusively with the API Gateway over HTTP and WebSocket protocols [trustgraph-base/trustgraph/api/api.py:3-53](). Neither has direct access to Apache Pulsar, graph databases, or vector stores—all backend interactions are mediated by the gateway.

This parent page provides a high-level overview of these interfaces and links to child pages for in-depth coverage:
- [Command-Line Tools](#11.1) — Catalog all `tg-*` commands organized by function
- [Python API Client](#11.2) — Detail the `Api` class and sub-clients
- [Streaming Response Architecture](#11.3) — Explain `StreamingChunk` types and stream control flags
- [REST & WebSocket API Specification](#11.4) — Document OpenAPI 3.1 and WebSocket specifications

---

## System Position & Gateway Routing

All client traffic enters TrustGraph through the API Gateway, which listens on HTTP and WebSocket on port 8888 by default [trustgraph-base/trustgraph/api/api.py:53](). The gateway, implemented by `trustgraph.gateway:run` [trustgraph-flow/pyproject.toml:59-61](), acts as a protocol translator between client requests and backend Pulsar topics.

### Client-to-Gateway Communication Flow

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        CLI["tg-invoke-agent"]
        USER["UserPrompts"]
    end

    subgraph "Code_Entity_Space"
        API_CLS["trustgraph.api.api.Api"]
        S_CLIENT["trustgraph.api.socket_client.SocketClient"]
        GATEWAY["api-gateway"]
        GATEWAY_RUN["trustgraph.gateway:run"]
    end

    subgraph "Backend_Processors"
        AGENT_SVC["agent-manager-react"]
    end

    CLI --> API_CLS
    USER -.-> CLI
    API_CLS --> S_CLIENT
    S_CLIENT -- "WebSocket /api/v1/socket" --> GATEWAY
    GATEWAY --> GATEWAY_RUN
    GATEWAY_RUN -- "PulsarMessage" --> AGENT_SVC
```

This diagram illustrates how user prompts can flow through CLI commands or directly use the Python API client. The API client internally uses WebSocket clients to communicate with the gateway, which dispatches requests to asynchronous backend processors such as agents.

Sources:  
[trustgraph-base/trustgraph/api/api.py:33-53](), [trustgraph-flow/pyproject.toml:59-61]()

---

## 11.1 Command-Line Tools

TrustGraph includes a suite of command-line utilities for administration, data ingestion, configuration, and invocation. These `tg-*` commands wrap the Python API client: they provide convenient shell access without requiring code and are organized by functionality including configuration management, flow control, knowledge graph loading, document library operations, IAM, invocation, and data loading.

For example, `tg-load-knowledge` and `tg-load-turtle` commands facilitate loading RDF triples and entity contexts into the knowledge graph using the API BulkClient via WebSockets [trustgraph-cli/trustgraph/cli/load_knowledge.py:19-220](), [trustgraph-cli/trustgraph/cli/load_turtle.py:19-167]().

These CLI tools respect workspace and collection scoping settings and automatically manage retries and error reporting for robust operations.

For comprehensive details and command references, see [Command-Line Tools](#11.1).

Sources:  
[trustgraph-cli/trustgraph/cli/load_knowledge.py:19-220](), [trustgraph-cli/trustgraph/cli/load_turtle.py:19-167](), [trustgraph-cli/pyproject.toml:30-127]()

---

## 11.2 Python API Client

The main Python interface is the `Api` class located in `trustgraph-base/trustgraph/api/api.py` [trustgraph-base/trustgraph/api/api.py:33-161](). It provides entry points to all major TrustGraph service clients:

- `flow()` — Access flow management and execution for RAG queries, agents, embeddings, and document processing
- `config()` — Configuration management client supporting get/put/delete/list operations scoped by workspace
- `knowledge()` — Manage Knowledge Graph cores: listing, loading, unloading
- `library()` — Document management and metadata operations
- `bulk()` — Bulk import/export operations supporting triples, embeddings, entity contexts, and rows over WebSocket
- Socket and async variants for streaming and asynchronous operation

### API Client Structure Mapping

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        PROMPT["UserQueryPrompt"]
    end

    subgraph "Code_Entity_Space"
        API["trustgraph.api.api.Api"]
        FLOW["trustgraph.api.flow.Flow"]
        SOCK["trustgraph.api.socket_client.SocketClient"]
        BULK["trustgraph.api.bulk_client.BulkClient"]
        KNOW["trustgraph.api.knowledge.Knowledge"]
        LIB["trustgraph.api.library.Library"]
        CONF["trustgraph.api.config.Config"]
    end

    PROMPT -.-> API
    API --> FLOW
    API --> SOCK
    API --> BULK
    API --> KNOW
    API --> LIB
    API --> CONF
```

The `Api` class also manages authentication tokens and workspace scoping transparently for all requests. Both synchronous and asynchronous usage patterns are supported, and the client can be used as a context manager to manage resources cleanly.

Example usage snippet from the docstring:
```python
with Api(url="http://localhost:8888/") as api:
    flow_client = api.flow()
    flow_instance = flow_client.id("default")
    response = flow_instance.text_completion(system="You are helpful", prompt="Hello")
```

For comprehensive class and method documentation, see [Python API Client](#11.2).

Sources:  
[trustgraph-base/trustgraph/api/api.py:33-161](),  
[trustgraph-base/trustgraph/api/bulk_client.py:33-41]()

---

## 11.3 Streaming Response Architecture

Many TrustGraph services deliver incrementally generated output over WebSocket using streaming chunks. The data model for these streaming responses uses typed dataclasses representing different chunk types:

- `AgentThought` — Intermediate reasoning steps by an agent
- `AgentObservation` — Observations from tool executions during agent runs
- `AgentAnswer` — Final answer from an agent, with flags for end of dialog
- `RAGChunk` — Generic text chunks from RAG pipelines and text completions

Each chunk carries content, message type identifiers, provenance information, and control flags such as end-of-message or end-of-stream.

### Streaming Chunk Types Overview

```mermaid
flowchart TD
    CHUNKS[StreamingChunk Types]
    THOUGHT[AgentThought]
    OBSERVATION[AgentObservation]
    ANSWER[AgentAnswer]
    RAG[RAGChunk]

    CHUNKS --> THOUGHT
    CHUNKS --> OBSERVATION
    CHUNKS --> ANSWER
    CHUNKS --> RAG
```

These streaming constructs enable clients to display real-time agent thinking or progressive generation results, facilitating richer interaction patterns.

For deep technical details including attributes and usage, see [Streaming Response Architecture](#11.3).

Sources:  
[trustgraph-base/trustgraph/api/types.py:127-223]()

---

## 11.4 REST & WebSocket API Specification

TrustGraph’s API endpoints and WebSocket interfaces are rigorously specified using OpenAPI 3.1 and AsyncAPI specifications located in the `specs/api` directory [docs/README.api-docs.md:9-13](). These specs define:

- Endpoint paths and HTTP methods
- Data models and request/response formats
- Authentication mechanisms, including bearer tokens
- WebSocket topics, message patterns, and streaming semantics
- Field naming conventions and workspace scoping

These documentation artifacts support automated client generation, integration testing, and official API reference generation.

For in-depth protocol and schema details, see [REST & WebSocket API Specification](#11.4).

Sources:  
[docs/README.api-docs.md:9-13]()

---

This page serves as a navigational and conceptual hub for TrustGraph’s CLI and API interfaces. Detailed technical descriptions and usage examples for each interface are available in the respective child pages. Developers and operators are encouraged to explore those sections for comprehensive integrations and automation capabilities.

---

