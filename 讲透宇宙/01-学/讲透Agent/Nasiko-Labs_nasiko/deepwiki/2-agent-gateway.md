<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 2 Agent Gateway · fetched 2026-11-13 -->

# Agent Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nasiko-local.env.example](.nasiko-local.env.example)
- [README.md](README.md)
- [agent-gateway/README.md](agent-gateway/README.md)
- [agent-gateway/registry/registry.py](agent-gateway/registry/registry.py)
- [agent-gateway/router/src/core/routing_engine.py](agent-gateway/router/src/core/routing_engine.py)

</details>



The **Agent Gateway** is the entry point and traffic management layer for the Nasiko platform. It provides a unified interface for accessing dynamically deployed AI agents, the core platform API, and intelligence services. By leveraging the **Kong API Gateway**, Nasiko ensures that all agent interactions are authenticated, logged, and correctly routed regardless of whether the platform is running in a local Docker environment or a production Kubernetes cluster.

### System Overview

The gateway subsystem consists of four primary components working in tandem:

1.  **Kong API Gateway**: The high-performance proxy that handles all incoming traffic on port `9100` [.nasiko-local.env.example:21-21]().
2.  **Kong Service Registry**: A specialized sidecar service that performs discovery of agent containers/pods and registers them as Kong Upstreams [agent-gateway/registry/registry.py:3-8]().
3.  **Router Service**: An AI-powered intelligence layer that analyzes user queries to select the most appropriate agent based on semantic capability matching [agent-gateway/router/src/core/routing_engine.py:27-28]().
4.  **Chat History Service**: A persistence layer that captures JSON-RPC interactions via a custom Kong plugin for session-based retrieval [README.md:115-122]().

### Gateway Traffic Flow

The following diagram illustrates how a request from a User Interface (Web, CLI, or Desktop) flows through the Gateway to reach a specific agent or platform service.

**Gateway Request Pipeline**
```mermaid
graph TD
    subgraph "External Space"
        User["User Request"]
    end

    subgraph "Gateway Layer (Port 9100)"
        Kong["Kong API Gateway"]
        AuthPlugin["nasiko-auth (Plugin)"]
        LogPlugin["chat-logger (Plugin)"]
    end

    subgraph "Service Layer"
        Registry["Kong Service Registry"]
        Router["Router Service"]
        Backend["FastAPI Backend"]
    end

    subgraph "Agent Space (Dynamic)"
        AgentA["Translator Agent"]
        AgentB["GitHub Agent"]
    end

    User -->|"HTTP/JSON-RPC"| Kong
    Kong -.-> AuthPlugin
    Kong -.-> LogPlugin
    
    Kong -->|"/api/*"| Backend
    Kong -->|"/router/*"| Router
    Kong -->|"/agents/translator/*"| AgentA
    Kong -->|"/agents/github-agent/*"| AgentB

    Registry -->|"Update Admin API (9101)"| Kong
```
**Sources:** [README.md:80-92](), [agent-gateway/README.md:17-25](), [agent-gateway/registry/registry.py:33-33]()

---

### Component Summary

#### [Kong Service Registry](#2.1)
The `Kong Service Registry` is responsible for the dynamic nature of the platform. It polls the underlying infrastructure (Docker via `docker.from_env()` or Kubernetes via `client.CoreV1Api()`) to find containers or services in the `agents-net` network [agent-gateway/registry/registry.py:80-118](). When a new agent is deployed, the registry automatically creates a Kong Service and a Route (e.g., `/agents/{agent-name}/`) [agent-gateway/README.md:68-78]().

For details, see [Kong Service Registry](#2.1).

#### [Router Service](#2.2)
The `Router Service` provides the "intelligence" for the gateway. Instead of a user knowing exactly which agent to call, they can send a natural language query to the `/router/` endpoint. The `RoutingEngine` uses a two-stage process—semantic search using **FAISS** followed by **LLM reranking**—to identify the agent whose `AgentCard` best matches the user's intent [agent-gateway/router/src/core/routing_engine.py:74-116]().

For details, see [Router Service](#2.2).

#### [Chat History Service and Kong Plugins](#2.3)
This component handles the observability of agent interactions. A custom Lua-based `chat-logger` plugin inside Kong intercepts requests and responses. It forwards these payloads to the `Chat History Service` (running on port `8083`), which parses the JSON-RPC calls and persists them into MongoDB for later retrieval and session management [README.md:115-122](), [.nasiko-local.env.example:28-28]().

For details, see [Chat History Service and Kong Plugins](#2.3).

---

### Gateway Entity Mapping

This diagram bridges the conceptual gateway components to the specific code entities and environment configurations that define them.

**Code Entity Mapping**
```mermaid
classDiagram
    class KongGateway {
        <<Service>>
        Port: 9100
        AdminPort: 9101
        ManagerPort: 9102
    }

    class ServiceRegistry {
        <<Python App>>
        File: registry.py
        Function: get_k8s_services()
        Function: get_docker_client()
    }

    class IntelligenceRouter {
        <<Python App>>
        Class: RoutingEngine
        Method: route_query()
        VectorStore: FAISS
    }

    class HistoryService {
        <<FastAPI>>
        Database: MongoDB
        Collection: chat_history
    }

    KongGateway -- ServiceRegistry : "Configured by"
    KongGateway -- IntelligenceRouter : "Proxies /router"
    KongGateway -- HistoryService : "Logs to via Plugin"
```
**Sources:** [agent-gateway/registry/registry.py:51-56](), [agent-gateway/router/src/core/routing_engine.py:27-30](), [README.md:80-92](), [.nasiko-local.env.example:19-33]()

---

