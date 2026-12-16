<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 1 Nasiko Platform Overview · fetched 2026-11-13 -->

# Nasiko Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nasiko-local.env.example](.nasiko-local.env.example)
- [README.md](README.md)
- [agent-gateway/router/src/core/routing_engine.py](agent-gateway/router/src/core/routing_engine.py)
- [docker-compose.local.yml](docker-compose.local.yml)
- [uv.lock](uv.lock)

</details>



Nasiko is a developer control plane designed to transform the building, deployment, and management of AI agent ecosystems at scale [README.md:24-26](). It provides a cloud-native microservices architecture that handles the entire agent lifecycle, from automated containerization to intelligent semantic routing [README.md:62-64]().

## System Architecture

The platform is structured into several functional layers that coordinate via the **Kong API Gateway** [README.md:80-82]().

*   **Infrastructure Layer:** Provides persistence and messaging using **MongoDB** for agent metadata and chat history, and **Redis** for task orchestration and streams [docker-compose.local.yml:5-43]().
*   **Core Platform Services:** The `nasiko-backend` (FastAPI) manages the agent registry, GitHub integrations, and Kubernetes/Docker orchestration [README.md:101-111]().
*   **Intelligence Services:** Includes the `Router Service` for query analysis and the `Chat History Service` for conversation persistence [README.md:114-122]().
*   **Dynamic AI Agents:** Independent microservices deployed into a dedicated `agents-net` Docker network, each exposing standardized health and JSON-RPC endpoints [README.md:101-113]().

### Logical Component Mapping

The following diagram bridges the high-level platform concepts to the specific code entities and services defined in the orchestration stack.

**Diagram: Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Interface Space"
        CLI["CLI Tool (nasiko)"]
        WebUI["Web Dashboard (/app/)"]
    end

    subgraph "Gateway Space (Kong)"
        Kong["kong-gateway"]
        RegPlugin["kong-service-registry"]
        LogPlugin["chat-logger (Lua)"]
    end

    subgraph "Core Entity Space"
        Backend["nasiko-backend (FastAPI)"]
        Router["router-service"]
        History["chat-history-service"]
        
        DB[("mongodb")]
        Stream[("redis (Streams)")]
    end

    CLI --> Kong
    WebUI --> Kong
    Kong --> Backend
    Kong --> Router
    
    Backend --> DB
    Backend --> Stream
    History --> DB
    
    LogPlugin -.-> History
    RegPlugin -.-> Kong
```
Sources: [README.md:66-126](), [docker-compose.local.yml:47-225]()

For a detailed breakdown of service layers and data flow, see [System Architecture](#1.2).

## Key Components

### Agent Registry and Orchestration
The platform automates the containerization of agents. When an agent is uploaded, the `AgentBuilder` (triggered via Redis Streams) injects OpenTelemetry instrumentation and builds a Docker image [README.md:30-34]().
*   **Docker Mode:** Uses local Docker socket for container management [docker-compose.local.yml:74]().
*   **Kubernetes Mode:** Utilizes `K8sBuildWorker` and Harbor registry for enterprise-scale deployments [.nasiko-local.env.example:37]().

### Intelligent Routing
The `RoutingEngine` performs a two-stage selection process to match user queries to the best available agent [agent-gateway/router/src/core/routing_engine.py:27-30]().
1.  **Semantic Search:** Uses `FAISS` and `OpenAIEmbeddings` to shortlist agents based on their `AgentCard.json` definitions [agent-gateway/router/src/core/routing_engine.py:172-180]().
2.  **LLM Decisioning:** A structured output call to an LLM (OpenAI, OpenRouter, or MiniMax) makes the final selection [agent-gateway/router/src/core/routing_engine.py:34-41]().

**Diagram: Routing Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant K as Kong Gateway
    participant R as Router Service
    participant RE as RoutingEngine
    participant V as FAISS VectorStore

    U->>K: POST /router/
    K->>R: Forward Request
    R->>RE: route_query()
    RE->>V: similarity_search(query)
    V-->>RE: Shortlisted Agents
    RE->>RE: _llm_route(shortlist)
    RE-->>R: Selected Agent ID
    R-->>K: Redirect/Response
    K-->>U: Final Agent Selection
```
Sources: [agent-gateway/router/src/core/routing_engine.py:74-116](), [README.md:87]()

### Observability
Nasiko integrates **Arize Phoenix** for end-to-end LLM tracing [README.md:55-60](). Every agent is automatically instrumented to propagate session IDs, allowing developers to visualize the entire execution trace of a multi-agent interaction [docker-compose.local.yml:73]().

## Getting Started

The platform is designed for rapid local development. A single command can bootstrap the entire stack including databases, the gateway, and core services.

*   **Prerequisites:** Python 3.12+, Docker, and an OpenAI API Key [README.md:8-10]().
*   **Setup:** Copy `.nasiko-local.env.example` to `.nasiko-local.env` and run `docker compose up -d` [README.md:49]().

For a step-by-step guide on installation and your first deployment, see [Getting Started](#1.1).

## Built-in Agents
Nasiko ships with several reference agents that demonstrate the "Agent-to-Agent" (A2A) pattern:
*   **Translator:** Multi-language support [README.md:104]().
*   **Compliance Checker:** Document analysis and validation [README.md:102]().
*   **GitHub Agent:** Repository management and querying [README.md:103]().

Sources: [README.md:1-126](), [docker-compose.local.yml:1-225](), [agent-gateway/router/src/core/routing_engine.py:27-122](), [.nasiko-local.env.example:1-70]()

---

