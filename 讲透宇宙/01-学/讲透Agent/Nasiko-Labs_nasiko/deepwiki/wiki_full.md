# Page: Nasiko Platform Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [app/pkg/config/config.py](app/pkg/config/config.py)
- [app/service/agent_upload_service.py](app/service/agent_upload_service.py)
- [docker-compose.local.yml](docker-compose.local.yml)
- [docs/getting-started.md](docs/getting-started.md)
- [uv.lock](uv.lock)

</details>



This page provides a technical step-by-step guide for setting up the Nasiko platform locally using Docker Compose and deploying your first agent. Nasiko is a multi-agent orchestration platform that leverages a microservices architecture to manage agent lifecycles, routing, and observability.

## Prerequisites

Before starting the installation, ensure your environment meets the following requirements:

*   **Python**: 3.12+ [uv.lock:3-3]().
*   **Containerization**: Docker and Docker Compose [CONTRIBUTING.md:18-18]().
*   **Package Management**: `uv` is recommended for dependency synchronization [CONTRIBUTING.md:29-29]().
*   **Hardware**: If using Apple Silicon (M1/M2/M3), note the `linux/amd64` platform requirement for certain service images [docker-compose.local.yml:94-94]().

## Local Environment Configuration

Nasiko uses environment variables to manage secrets and service discovery. While the platform provides defaults in `app/pkg/config/config.py`, a local environment file is required for sensitive integrations.

### 1. Configuration File
Create a `.env` or `app/.env` file [app/pkg/config/config.py:46-46](). The following variables are critical for the backend service (`nasiko-backend`):

| Variable | Description | Default/Example |
| :--- | :--- | :--- |
| `OPENAI_API_KEY` | Required for the Router and AgentCard generation. | `your-key-here` |
| `USER_CREDENTIALS_ENCRYPTION_KEY` | Used to encrypt sensitive agent credentials. | `your-encryption-key` |
| `GITHUB_CLIENT_ID` | OAuth ID for GitHub integrations. | [app/pkg/config/config.py:30-30]() |
| `GITHUB_CLIENT_SECRET` | OAuth Secret for GitHub integrations. | [app/pkg/config/config.py:31-31]() |
| `K8S_ENABLED` | Set to `false` for local Docker Compose runs. | `false` [docker-compose.local.yml:74-74]() |

### 2. Infrastructure Stack
The local deployment mimics the Kubernetes bootstrap flow, organized into layers:
*   **Infrastructure**: MongoDB (data persistence) and Redis (message bus/streams) [docker-compose.local.yml:5-42]().
*   **Core**: `nasiko-backend` handles agent uploads and orchestration [docker-compose.local.yml:47-87]().
*   **Auth**: `nasiko-auth-service` manages JWT-based security [docker-compose.local.yml:92-117]().
*   **Gateway**: Kong API Gateway, Service Registry, and Chat History [docker-compose.local.yml:120-227]().

**Sources:** `app/pkg/config/config.py`, `docker-compose.local.yml`

## Running the Local Stack

To start the platform, use the provided local compose file which configures two internal networks: `app-network` (service communication) and `agents-net` (isolated network for deployed agents) [docker-compose.local.yml:19-20, 81-82]().

```bash
# Synchronize Python environment
uv sync

# Start the stack in detached mode
docker compose -f docker-compose.local.yml up -d
```

### System Component Association
The following diagram bridges the logical layers to the specific code entities and services defined in the stack.

**Nasiko Local Entity Map**
```mermaid
graph TD
    subgraph "Infrastructure_Space"
        DB["MongoDB (nasiko db)"]
        Stream["Redis (Stream/PubSub)"]
    end

    subgraph "Core_Code_Space"
        Backend["nasiko-backend (FastAPI)"]
        Config["app/pkg/config/config.py"]
        UploadSvc["app/service/agent_upload_service.py"]
    end

    subgraph "Gateway_Space"
        Kong["Kong Gateway (Port 9100)"]
        Registry["kong-service-registry"]
        History["chat-history-service"]
    end

    Backend -- "uses" --> Config
    Backend -- "persists" --> DB
    Backend -- "triggers" --> Stream
    Registry -- "configures" --> Kong
    History -- "queries" --> DB
```
**Sources:** `docker-compose.local.yml:1-227]`, `app/pkg/config/config.py:1-53]`, `app/service/agent_upload_service.py:68-75]()`

## First Login and Authentication

Upon the first run, the orchestrator generates a superuser account.

1.  **Retrieve Credentials**: Check `orchestrator/superuser_credentials.json` for the `access_key` and `access_secret` [docs/getting-started.md:14-27]().
2.  **Access Dashboard**: Navigate to `http://localhost:9100/app/` [docs/getting-started.md:31-31]().
3.  **Sign In**: Use the retrieved keys to authenticate against the `nasiko-auth-service` [docs/getting-started.md:32-33]().

## Deploying Your First Agent

Agents are deployed by uploading a ZIP file or a directory containing a `Dockerfile` and `AgentCard.json`.

### Deployment Flow
The `AgentUploadService` manages the ingestion process:
1.  **Extraction**: ZIP files are extracted to a temporary directory [app/service/agent_upload_service.py:94-94]().
2.  **Validation**: The service checks for a valid agent structure [app/service/agent_upload_service.py:101-101]().
3.  **Name Determination**: If not provided, the name is inferred from the `container_name` in the agent's `docker-compose.yml` or the directory name [app/service/agent_upload_service.py:44-65]().
4.  **Registration**: The agent is copied to the `agents/` directory and an entry is created in the registry [app/service/agent_upload_service.py:116-125]().

### Deployment Data Flow
This diagram illustrates the transition from a user upload to a running container.

**Agent Deployment Logic**
```mermaid
sequenceDiagram
    participant User
    participant Backend as "AgentUploadService"
    participant Redis as "Redis Stream"
    participant Orchestrator as "OrchestrationService"

    User->>Backend: Upload ZIP (a2a-translator.zip)
    Backend->>Backend: validate_agent_structure()
    Backend->>Backend: _ensure_agentcard_json()
    Backend->>Orchestrator: trigger_deployment()
    Orchestrator->>Redis: XADD deploy_agent
    Note over Redis: Event consumed by Worker
```
**Sources:** `app/service/agent_upload_service.py:76-125]`, `docs/getting-started.md:41-47]()`

### Verification
Once the agent status moves to **Active** in the dashboard [docs/getting-started.md:53-53](), verify connectivity via the Kong proxy:

```bash
curl http://localhost:9100/agents/translator/health
```
[docs/getting-started.md:66-66]()

## Testing the Router

Instead of calling agents directly, you can use the Nasiko Router to dynamically select the best agent based on semantic intent:

```bash
curl "http://localhost:9100/router/route?query=translate this to French"
```
[docs/getting-started.md:98-98]()

The router matches the `query` against the capabilities defined in each agent's `AgentCard.json` [docs/getting-started.md:101-101]().

**Sources:** `docs/getting-started.md`, `app/service/agent_upload_service.py`, `docker-compose.local.yml`

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.nasiko-local.env.example](.nasiko-local.env.example)
- [Dockerfile.worker](Dockerfile.worker)
- [README.md](README.md)
- [agent-gateway/docker-compose.yml](agent-gateway/docker-compose.yml)
- [agent-gateway/registry/requirements.txt](agent-gateway/registry/requirements.txt)
- [agent-gateway/router/src/config/settings.py](agent-gateway/router/src/config/settings.py)
- [agent-gateway/router/src/core/__init__.py](agent-gateway/router/src/core/__init__.py)
- [agent-gateway/router/src/core/routing_engine.py](agent-gateway/router/src/core/routing_engine.py)
- [docker-compose.local.yml](docker-compose.local.yml)
- [orchestrator/config.py](orchestrator/config.py)
- [uv.lock](uv.lock)

</details>



Nasiko is built on a cloud-native microservices architecture designed to orchestrate AI agent lifecycles, intelligent routing, and enterprise-grade observability. The system is divided into functional layers that manage everything from physical infrastructure to high-level semantic query analysis.

## Service Layers

The platform is organized into five distinct layers, as reflected in the deployment configuration [docker-compose.local.yml:2-3]().

### 1. Infrastructure Layer
Provides the persistence and messaging backbone for the entire platform.
*   **MongoDB:** The primary data store for the `nasiko-backend`, `nasiko-auth-service`, and `chat-history-service` [docker-compose.local.yml:7-25](). It stores agent metadata, user credentials, and conversation logs.
*   **Redis:** Acts as a message broker for the orchestrator (via Redis Streams) and a caching layer for authentication tokens and agent search [docker-compose.local.yml:27-42]().

### 2. Core Platform Services
The business logic heart of Nasiko.
*   **Nasiko Backend (`nasiko-backend`):** A FastAPI application responsible for the Agent Registry, ZIP/Directory upload systems, and Kubernetes/Docker orchestration logic [README.md:101-111]().
*   **Auth Service (`nasiko-auth-service`):** A dedicated service for JWT management, GitHub OAuth integration, and Role-Based Access Control (RBAC) [README.md:115-121]().

### 3. Agent Gateway Layer
Manages the entry point for all agentic traffic.
*   **Kong API Gateway:** The central proxy (Port 9100) that handles routing to specific agents, the backend API, and the web interface [README.md:80-92]().
*   **Kong Service Registry:** Dynamically discovers running agent containers or pods and registers them as upstreams in Kong [README.md:125-126]().
*   **Chat History Service:** Persists JSON-RPC interactions captured by Kong plugins into MongoDB [README.md:115-121]().

### 4. Intelligence Services
*   **Router Service (`nasiko-router`):** Uses a two-stage pipeline (Semantic Search via FAISS + LLM Decisioning) to select the best agent for a user query [agent-gateway/router/src/core/routing_engine.py:27-116]().

### 5. AI Agents (Dynamic Layer)
Individual agent containers (e.g., `translator`, `github-agent`) deployed into the `agents-net` network. These are auto-deployed and instrumented with OpenTelemetry for tracing [README.md:96-113]().

---

## Network Architecture and Data Flow

Nasiko utilizes two primary Docker networks to isolate administrative traffic from agent execution.

### Docker Networks
*   **`app-network`:** Used for internal communication between core services (Backend, Auth, DBs) [orchestrator/config.py:13]().
*   **`agents-net`:** A dedicated network where AI agents reside. The `kong-gateway` and `nasiko-router` sit on both networks to bridge user requests to the agents [orchestrator/config.py:12](), [docker-compose.local.yml:190-192]().

### Request Data Flow Diagram
The following diagram traces a user query from the UI through the routing logic to a specific agent.

**Diagram: End-to-End Request Path**
```mermaid
graph TD
    User["User/CLI"] -- "POST /router/" --> Kong["Kong API Gateway :9100"]
    Kong -- "Forward" --> Router["nasiko-router :8000"]
    
    subgraph "Routing Logic"
        Router -- "1. Vector Search" --> FAISS["FAISS VectorStore"]
        Router -- "2. Rerank/Select" --> LLM["LLM (ChatOpenAI/MiniMax)"]
    end
    
    Router -- "Return Agent ID" --> Kong
    Kong -- "Route to Agent" --> Agent["AI Agent (e.g. translator)"]
    
    Agent -- "JSON-RPC Response" --> Kong
    
    subgraph "Observability Hook"
        Kong -- "Log Event" --> Logger["chat-logger (Lua Plugin)"]
        Logger -- "Async Send" --> ChatSvc["chat-history-service :8002"]
        ChatSvc -- "Persist" --> Mongo["MongoDB :27017"]
    end
```
**Sources:** [README.md:66-92](), [agent-gateway/router/src/core/routing_engine.py:74-116](), [docker-compose.local.yml:157-192]().

---

## Code-to-System Mapping

To understand how the system components described above translate to code entities, refer to the following mapping.

### Core Service Components
| System Name | Code Entity / Class | Primary Responsibility |
| :--- | :--- | :--- |
| **Routing Engine** | `RoutingEngine` [agent-gateway/router/src/core/routing_engine.py:27]() | Executes semantic search and LLM-based agent selection. |
| **Config Manager** | `RouterConfig` [agent-gateway/router/src/config/settings.py:11]() | Validates environment variables like `NASIKO_BACKEND` and `ROUTER_LLM_PROVIDER`. |
| **Orchestrator** | `Config` [orchestrator/config.py:9]() | Defines network constants like `AGENTS_NETWORK` and `APP_NETWORK`. |
| **Worker** | `redis_stream_listener.py` [Dockerfile.worker:60]() | Consumes deployment commands from Redis to build/start agent containers. |

### Component Interaction Diagram
This diagram bridges the high-level architecture to specific classes and environment variables used in the implementation.

**Diagram: Code Entity Mapping**
```mermaid
graph LR
    subgraph "nasiko-router Service"
        RE["RoutingEngine Class"]
        RC["RouterConfig (pydantic-settings)"]
        VS["VectorStoreService"]
    end

    subgraph "Infrastructure (Env Vars)"
        ENV_LLM["ROUTER_LLM_PROVIDER"]
        ENV_NET["AGENTS_NETWORK"]
    end

    subgraph "nasiko-backend / Worker"
        RSL["redis_stream_listener.py"]
        AB["AgentBuilder (Docker/K8s)"]
    end

    RC -- "reads" --> ENV_LLM
    RE -- "uses" --> RC
    RE -- "queries" --> VS
    RSL -- "triggers" --> AB
    AB -- "deploys to" --> ENV_NET
```
**Sources:** [agent-gateway/router/src/core/routing_engine.py:27-41](), [agent-gateway/router/src/config/settings.py:11-30](), [orchestrator/config.py:9-15](), [Dockerfile.worker:59-60]().

---

## Component Details

### Intelligent Router (`nasiko-router`)
The router is the most complex intelligence component. It uses `ChatOpenAI` (or compatible providers like `MiniMax`) to interpret user intent [agent-gateway/router/src/core/routing_engine.py:34-64]().
1.  **Shortlisting:** If there are many agents, it uses `FAISS` for a first-pass semantic search [agent-gateway/router/src/core/routing_engine.py:97-110]().
2.  **Reranking:** It re-ranks results using `OpenAIEmbeddings` and cosine similarity based on conversation history [agent-gateway/router/src/core/routing_engine.py:129-170]().
3.  **Selection:** The final selection is made by the LLM, which returns a structured `RouterOutput` [agent-gateway/router/src/core/routing_engine.py:113-116]().

### Deployment Orchestrator
The orchestrator (Worker) runs as a standalone container [Dockerfile.worker:1-4](). It listens to a Redis Stream for `deploy_agent` commands. Upon receiving a command, it:
1.  Downloads the agent source.
2.  Injects OpenTelemetry instrumentation [Dockerfile.worker:42-50]().
3.  Builds a Docker image and attaches it to the `AGENTS_NETWORK` [orchestrator/config.py:12]().

**Sources:** [README.md:24-60](), [docker-compose.local.yml:1-230](), [agent-gateway/router/src/core/routing_engine.py:1-200](), [orchestrator/config.py:1-56]().

---

# Page: Agent Gateway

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

# Page: Kong Service Registry

# Kong Service Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile.worker](Dockerfile.worker)
- [agent-gateway/docker-compose.yml](agent-gateway/docker-compose.yml)
- [agent-gateway/registry/registry.py](agent-gateway/registry/registry.py)
- [agent-gateway/registry/requirements.txt](agent-gateway/registry/requirements.txt)
- [agent-gateway/router/src/core/__init__.py](agent-gateway/router/src/core/__init__.py)

</details>



The **Kong Service Registry** is a specialized discovery and registration engine responsible for synchronizing the state of deployed AI agents with the Kong API Gateway. It ensures that every agent instance—whether running in a local Docker environment or a production Kubernetes cluster—is reachable via a consistent URL structure and protected by the platform's middleware stack.

## System Overview and Discovery Modes

The registry operates as a continuous loop, polling the container orchestration layer to identify active agent services. It supports two primary modes of operation controlled by the `K8S_ENABLED` environment variable [agent-gateway/registry/registry.py:38-44]().

### 1. Kubernetes Mode
When `K8S_ENABLED` is true, the registry uses the `kubernetes` python client to monitor the `nasiko-agents` namespace [agent-gateway/registry/registry.py:35](). It identifies services that are not part of the core system infrastructure or database clusters [agent-gateway/registry/registry.py:169-195]().

### 2. Docker Mode
In local development environments, the registry connects to the Docker daemon via `/var/run/docker.sock` [agent-gateway/docker-compose.yml:91-95](). It filters for containers attached to the `agents-net` network [agent-gateway/registry/registry.py:228-232]().

### Data Flow: Discovery to Registration
The following diagram illustrates how the `ServiceRegistry` class (abstracted logic in `sync_registry`) moves data from the infrastructure layer into Kong configuration entities.

**Registry Synchronization Pipeline**
```mermaid
graph TD
    subgraph "Infrastructure Layer"
        K8S["K8s API Server"]
        DOCKER["Docker Engine"]
    end

    subgraph "Registry Service [registry.py]"
        SYNC["sync_registry()"]
        DISC["get_k8s_services() / get_docker_services()"]
        KV["ServiceInfo Object"]
    end

    subgraph "Kong Gateway"
        K_SVC["Kong Service"]
        K_RT["Kong Route"]
        K_PLG["Kong Plugins"]
    end

    K8S -->|"list_namespaced_service"| DISC
    DOCKER -->|"docker_client.containers.list"| DISC
    DISC -->|"Map to ServiceInfo"| KV
    KV --> SYNC
    SYNC -->|"PUT /services/{name}"| K_SVC
    SYNC -->|"PUT /routes/{name}"| K_RT
    K_RT -->|"Apply Middleware"| K_PLG
```
**Sources:** [agent-gateway/registry/registry.py:145-250](), [agent-gateway/registry/registry.py:300-350]()

---

## Kong Entity Mapping

When a service is discovered, the registry translates its metadata into Kong Admin API calls. Each agent is registered with specific attributes to ensure high availability and proper routing.

| Entity | Configuration Logic | Code Reference |
| :--- | :--- | :--- |
| **Service** | Named after the agent; host points to internal DNS (e.g., `agent.nasiko-agents.svc.cluster.local`). | [agent-gateway/registry/registry.py:208-217]() |
| **Upstream** | Configured with a 60s timeout to allow for long-running LLM inference. | [agent-gateway/registry/registry.py:315-325]() |
| **Route** | Path-based routing: `/agents/{agent_name}`. Supports `GET`, `POST`, `PUT`, `DELETE`, `PATCH`, `OPTIONS`. | [agent-gateway/registry/registry.py:214-215]() |

### Middleware Plugin Injection
The registry automatically attaches a standard suite of plugins to every registered route to enforce platform-wide policies:

1.  **`nasiko-auth`**: Forwards requests to the `nasiko-auth-service` for JWT validation.
2.  **`chat-logger`**: A custom Lua plugin that captures JSON-RPC traffic and forwards it to the `chat-history-service` [agent-gateway/docker-compose.yml:49-52]().
3.  **`cors`**: Enables cross-origin requests for the Nasiko UI.

**Sources:** [agent-gateway/registry/registry.py:340-380](), [agent-gateway/docker-compose.yml:124-145]()

---

## Implementation Details

### Key Functions and Classes
The registry is built using **FastAPI** for health monitoring and a background asyncio loop for the synchronization logic.

*   **`ServiceInfo` (Pydantic Model)**: Defines the schema for discovered services, including host, port, and allowed HTTP methods [agent-gateway/registry/registry.py:64-70]().
*   **`get_service_port()`**: Implements "Smart Port Discovery." It prioritizes ports named `http`, `api`, or `web` before falling back to the first available port [agent-gateway/registry/registry.py:131-143]().
*   **`register_with_kong(service: ServiceInfo)`**: The core logic that executes idempotent `PUT` requests to the Kong Admin API [agent-gateway/registry/registry.py:300-350]().
*   **`cleanup_stale_services()`**: Compares the current infrastructure state with Kong's database. If a service exists in Kong but is no longer found in Kubernetes/Docker, it is purged [agent-gateway/registry/registry.py:385-410]().

### Code Entity Association
This diagram maps the logical registration steps to the specific Python functions in `registry.py`.

**Logical Flow to Code Entity Map**
```mermaid
sequenceDiagram
    participant R as registry.py: main_loop
    participant D as registry.py: get_k8s_services
    participant K as Kong Admin API
    participant C as registry.py: cleanup_stale_services

    Note over R: Triggered every REGISTRY_INTERVAL
    R->>D: Invoke discovery
    D-->>R: List[ServiceInfo]
    
    loop For each ServiceInfo
        R->>K: register_with_kong()
        Note right of K: PUT /services/{name}<br/>PUT /routes/{name}
    end

    R->>C: Identify removed agents
    C->>K: DELETE /services/{stale_name}
```
**Sources:** [agent-gateway/registry/registry.py:300-450](), [agent-gateway/registry/registry.py:34-37]()

---

## Configuration and Deployment

The registry is deployed as a sidecar-style utility within the gateway stack.

### Environment Variables
| Variable | Description | Default |
| :--- | :--- | :--- |
| `KONG_ADMIN_URL` | Endpoint for Kong's management API. | `http://kong-gateway:8001` |
| `REGISTRY_INTERVAL` | Seconds between discovery cycles. | `30` |
| `K8S_ENABLED` | Toggle between K8s and Docker modes. | `true` |
| `AGENTS_NAMESPACE` | K8s namespace to scan for agents. | `nasiko-agents` |

### Docker Integration
In the `docker-compose.yml` for the gateway, the registry is configured to depend on the main `kong` service and shares the `agents-net` network to ensure it can reach agent containers for health checks if necessary [agent-gateway/docker-compose.yml:82-101]().

**Sources:** [agent-gateway/registry/registry.py:32-44](), [agent-gateway/docker-compose.yml:82-101]()

---

# Page: Router Service

# Router Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nasiko-local.env.example](.nasiko-local.env.example)
- [README.md](README.md)
- [agent-gateway/chat-history-service/main.py](agent-gateway/chat-history-service/main.py)
- [agent-gateway/router/src/config/settings.py](agent-gateway/router/src/config/settings.py)
- [agent-gateway/router/src/core/agent_client.py](agent-gateway/router/src/core/agent_client.py)
- [agent-gateway/router/src/core/agent_registry.py](agent-gateway/router/src/core/agent_registry.py)
- [agent-gateway/router/src/core/routing_engine.py](agent-gateway/router/src/core/routing_engine.py)
- [agent-gateway/router/src/core/vector_store.py](agent-gateway/router/src/core/vector_store.py)
- [agent-gateway/router/src/services/router_orchestrator.py](agent-gateway/router/src/services/router_orchestrator.py)
- [agent-gateway/router/tests/test_minimax_provider.py](agent-gateway/router/tests/test_minimax_provider.py)
- [cli/groups/images_group.py](cli/groups/images_group.py)
- [orchestrator/config.py](orchestrator/config.py)

</details>



The Router Service is the "intelligence" layer of the Nasiko platform. It acts as a smart dispatcher that analyzes incoming natural language queries, identifies the most suitable agent from the registry based on its capabilities (defined in `AgentCard.json`), and forwards the request to that agent [README.md:101-111](). It provides a centralized `/router` HTTP endpoint that abstracts the complexity of manual agent selection from the user [README.md:87-87]().

## Router Pipeline Architecture

The Router Service employs a two-stage pipeline to ensure high-accuracy agent selection:
1.  **Semantic Search & Re-ranking:** Uses FAISS and embeddings to shortlist candidate agents based on the query and conversation history [agent-gateway/router/src/core/routing_engine.py:102-110]().
2.  **LLM Decisioning:** A Large Language Model (LLM) performs the final selection from the shortlist using structured output to ensure reliability [agent-gateway/router/src/core/routing_engine.py:113-115]().

### Data Flow Diagram
The following diagram illustrates the flow from a user's natural language request to the execution of a specific code entity within an agent.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    User["User Query (Natural Language)"] --> RouterEP["/router Endpoint (FastAPI)"]
    
    subgraph "Router Service Logic"
        RouterEP --> Orchestrator["RouterOrchestrator.process_request()"]
        Orchestrator --> RegFetch["AgentRegistry.fetch_agent_cards()"]
        Orchestrator --> VSCreate["VectorStoreService.create_vector_store()"]
        Orchestrator --> Engine["RoutingEngine.route_query()"]
        
        subgraph "RoutingEngine Pipeline"
            Engine --> Semantic["_semantic_search_with_reranking()"]
            Semantic --> FAISS["FAISS Index Search"]
            FAISS --> Rerank["_rerank_agents() (History Context)"]
            Rerank --> LLMDecide["_llm_route() (LLM Final Choice)"]
        end
    end
    
    LLMDecide --> SelectedAgent["Selected Agent URL"]
    SelectedAgent --> AgentClient["AgentClient.send_request()"]
    AgentClient --> TargetAgent["Target Agent (e.g., github-agent)"]

    style TargetAgent stroke-dasharray: 5 5
```
**Sources:** [agent-gateway/router/src/services/router_orchestrator.py:34-54](), [agent-gateway/router/src/core/routing_engine.py:74-116](), [agent-gateway/router/src/core/agent_client.py:45-51]()

---

## Core Components

### RouterOrchestrator
The `RouterOrchestrator` class coordinates the entire lifecycle of a routing request. It manages the interaction between the registry, the vector store, and the routing engine [agent-gateway/router/src/services/router_orchestrator.py:25-32]().

Key steps in `process_request`:
1.  **Registry Sync:** Fetches the latest `AgentCard` data via `AgentRegistry` [agent-gateway/router/src/services/router_orchestrator.py:77-77]().
2.  **Context Retrieval:** Fetches conversation history from the `SessionHistoryService` to maintain context [agent-gateway/router/src/services/router_orchestrator.py:122-130]().
3.  **Vectorization:** Builds a temporary FAISS index of agent descriptions using `VectorStoreService` [agent-gateway/router/src/services/router_orchestrator.py:111-111]().
4.  **Execution:** Invokes the `RoutingEngine` and uses `AgentClient` to forward the payload [agent-gateway/router/src/services/router_orchestrator.py:140-199]().

**Sources:** [agent-gateway/router/src/services/router_orchestrator.py:25-203]()

### RoutingEngine
The `RoutingEngine` handles the logic of choosing the agent. It supports a "Shortlist then Decide" pattern. If there are fewer than 15 agents, it passes all to the LLM; otherwise, it uses semantic search to find the top 15 candidates [agent-gateway/router/src/core/routing_engine.py:97-110]().

**Sources:** [agent-gateway/router/src/core/routing_engine.py:27-116]()

### Multi-Provider LLM Support
Nasiko supports multiple LLM backends for the routing decision. This is configured via the `ROUTER_LLM_PROVIDER` environment variable [agent-gateway/router/src/config/settings.py:27-28]().

| Provider | Model Default | Implementation Detail |
| :--- | :--- | :--- |
| **OpenAI** | `gpt-4o-mini` | Standard `ChatOpenAI` implementation [agent-gateway/router/src/core/routing_engine.py:60-64](). |
| **OpenRouter** | `google/gemini-2.5-flash` | Uses OpenRouter base URL [agent-gateway/router/src/core/routing_engine.py:53-58](). |
| **MiniMax** | `MiniMax-M2.7` | Requires `temperature=1.0` (rejects 0) [agent-gateway/router/src/core/routing_engine.py:46-51](), [agent-gateway/router/tests/test_minimax_provider.py:125-135](). |

**Sources:** [agent-gateway/router/src/core/routing_engine.py:34-64](), [agent-gateway/router/src/config/settings.py:19-28]()

---

## Technical Implementation Details

### Semantic Search & Vector Store
The `VectorStoreService` uses `OpenAIEmbeddings` (defaulting to `text-embedding-3-small`) to turn agent descriptions into vectors [agent-gateway/router/src/core/vector_store.py:30-37](). It caches the FAISS index and validates it using an MD5 hash of the agent cards to avoid redundant rebuilds [agent-gateway/router/src/core/vector_store.py:121-137]().

### Agent Communication
The `AgentClient` is responsible for the final hop. It performs "URL Translation" to ensure that if the router is running inside a Docker network, it communicates with agents via internal service names (e.g., `kong-gateway:8000`) instead of external `localhost` addresses [agent-gateway/router/src/core/agent_client.py:27-43]().

### Configuration Reference
Configuration is managed via Pydantic `BaseSettings` in `RouterConfig` [agent-gateway/router/src/config/settings.py:11-12]().

**Key Settings:**
- `NASIKO_BACKEND`: URL for the core API [agent-gateway/router/src/config/settings.py:18-18]().
- `VECTOR_STORE_CACHE_TTL`: Time-to-live for the agent vector cache (default 3600s) [agent-gateway/router/src/config/settings.py:31-31]().
- `OLLAMA_SERVER`: Endpoint for local model integration [agent-gateway/router/src/config/settings.py:23-23]().

**Sources:** [agent-gateway/router/src/config/settings.py:11-49]()

---

## Service Interactions

The Router Service sits between the Kong Gateway and the dynamic pool of AI agents.

**System Component Interaction**
```mermaid
graph LR
    subgraph "Gateway Layer"
        Kong["Kong API Gateway"]
    end

    subgraph "Intelligence Layer"
        Router["Router Service"]
        FAISS_DB[("FAISS Index")]
    end

    subgraph "Core Services"
        Backend["Nasiko Backend (Registry)"]
        History["Chat History Service"]
    end

    subgraph "Agent Pool"
        A1["Translator Agent"]
        A2["GitHub Agent"]
        A3["Compliance Agent"]
    end

    Kong -- "/router" --> Router
    Router -- "GET /registry/info" --> Backend
    Router -- "GET /chat-history" --> History
    Router -- "Similarity Search" --> FAISS_DB
    Router -- "JSON-RPC POST" --> A1
    Router -- "JSON-RPC POST" --> A2
    Router -- "JSON-RPC POST" --> A3
```
**Sources:** [README.md:80-111](), [agent-gateway/router/src/services/router_orchestrator.py:77-203](), [agent-gateway/chat-history-service/main.py:178-180]()

---

# Page: Chat History Service and Kong Plugins

# Chat History Service and Kong Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/chat-history-service/main.py](agent-gateway/chat-history-service/main.py)
- [agent-gateway/router/src/core/agent_registry.py](agent-gateway/router/src/core/agent_registry.py)
- [agent-gateway/router/src/core/vector_store.py](agent-gateway/router/src/core/vector_store.py)
- [docker-compose.local.yml](docker-compose.local.yml)
- [uv.lock](uv.lock)

</details>



The Chat History subsystem provides automated persistence and retrieval of agent interactions. It utilizes a custom Kong Lua plugin to intercept JSON-RPC traffic at the gateway level, forwarding request/response pairs to a dedicated FastAPI service that parses and stores them in MongoDB.

## Architecture and Data Flow

The system operates as a transparent middleware. When a user or agent sends a JSON-RPC request through the Kong Gateway, the `chat-logger` plugin captures the payload and the subsequent response from the upstream agent.

### System Interaction Diagram
This diagram illustrates the flow from the gateway to the persistence layer, mapping system components to their implementation files.

**Title: Chat History Data Flow**
```mermaid
graph TD
    subgraph "Gateway Layer"
        A["Client/Router"] -- "JSON-RPC Request" --> B["kong-gateway"]
        subgraph "Kong Plugin Space"
            B -- "intercept" --> C["chat-logger (handler.lua)"]
        end
    end

    subgraph "Persistence Layer"
        C -- "HTTP POST /log-chat" --> D["chat-history-service (main.py)"]
        D -- "AsyncIOMotorClient" --> E[("MongoDB (chat-history collection)")]
    end

    subgraph "Retrieval"
        F["UI/CLI"] -- "GET /chat-history/{session_id}" --> D
    end
```
**Sources:** [docker-compose.local.yml:157-219](), [agent-gateway/chat-history-service/main.py:1-26]()

## Kong Plugin: chat-logger

The `chat-logger` plugin is a custom Lua implementation integrated into the Kong Gateway [docker-compose.local.yml:180-184](). It is responsible for:
1.  **Interception**: Capturing the raw body of both the incoming request and the outgoing response.
2.  **Buffering**: Holding the request data until the response is received from the upstream agent.
3.  **Forwarding**: Sending a structured `ChatLogRequest` to the `chat-history-service`.

The plugin is enabled globally or per-route via the Kong configuration [docker-compose.local.yml:180]().

**Sources:** [docker-compose.local.yml:180-184]()

## Chat History Service

The `chat-history-service` is a FastAPI application [agent-gateway/chat-history-service/main.py:18]() that processes intercepted logs. It transforms raw JSON-RPC envelopes into domain-specific `ChatMessage` objects.

### Data Models
The service defines two primary schemas for handling data:

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `ChatLogRequest` | Input schema for the Kong plugin. | `request_data`, `response_data` [agent-gateway/chat-history-service/main.py:39-42]() |
| `ChatMessage` | Internal model for MongoDB storage. | `session_id`, `role`, `content`, `timestamp` [agent-gateway/chat-history-service/main.py:28-36]() |

### Message Extraction Logic
The service implements specialized parsers to extract human-readable text from the complex A2A (Agent-to-Agent) JSON-RPC structure:

*   **User Messages**: Extracted by `extract_user_message` [agent-gateway/chat-history-service/main.py:60](). It looks for the `params.message` object and concatenates text from the `parts` array [agent-gateway/chat-history-service/main.py:74-80]().
*   **Assistant Messages**: Extracted by `extract_assistant_message` [agent-gateway/chat-history-service/main.py:97](). It parses the `result.artifacts` field, traversing through nested `parts` to find text content [agent-gateway/chat-history-service/main.py:107-115]().

### API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/log-chat` | `POST` | Receives logs from Kong. Validates and inserts messages into MongoDB using `insert_many` [agent-gateway/chat-history-service/main.py:138-156](). |
| `/chat-history/{session_id}` | `GET` | Retrieves messages for a specific session, sorted by timestamp [agent-gateway/chat-history-service/main.py:178-186](). |
| `/health` | `GET` | Checks connectivity to the MongoDB instance [agent-gateway/chat-history-service/main.py:204-212](). |

**Sources:** [agent-gateway/chat-history-service/main.py:28-212]()

## Storage Layer (MongoDB)

The service uses `Motor` (async MongoDB driver) to persist data [agent-gateway/chat-history-service/main.py:11](). On startup, it ensures indexes exist for performance:

*   **session_id**: For fast retrieval of specific chat threads [agent-gateway/chat-history-service/main.py:50]().
*   **timestamp**: For chronological ordering [agent-gateway/chat-history-service/main.py:51]().
*   **Compound (session_id, timestamp)**: Optimized for the primary history retrieval query [agent-gateway/chat-history-service/main.py:52-54]().

**Sources:** [agent-gateway/chat-history-service/main.py:45-58]()

## Implementation Mapping
This diagram bridges the conceptual "Log Storage" to the specific code entities responsible for the operation.

**Title: Logic to Entity Mapping**
```mermaid
classDiagram
    class KongPlugin {
        <<Lua>>
        handler.lua
        access()
        body_filter()
        log()
    }
    class ChatHistoryService {
        <<FastAPI>>
        main.py
        log_chat_interaction()
        get_chat_history()
    }
    class MessageParsers {
        <<Function>>
        extract_user_message()
        extract_assistant_message()
    }
    class MongoStore {
        <<Database>>
        chat-history collection
        session_id_index
    }

    KongPlugin --> ChatHistoryService : "POST /log-chat"
    ChatHistoryService --> MessageParsers : "parse payloads"
    MessageParsers --> ChatHistoryService : "ChatMessage objects"
    ChatHistoryService --> MongoStore : "insert_many()"
```
**Sources:** [agent-gateway/chat-history-service/main.py:60-175](), [docker-compose.local.yml:199-219]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/handlers/base_handler.py](app/api/handlers/base_handler.py)
- [app/api/handlers/health_handler.py](app/api/handlers/health_handler.py)
- [app/entity/entity.py](app/entity/entity.py)
- [app/pkg/config/config.py](app/pkg/config/config.py)
- [app/repository/base_repository.py](app/repository/base_repository.py)
- [app/service/service.py](app/service/service.py)

</details>



The Nasiko Backend (`nasiko-backend`) is a FastAPI-based service that acts as the central control plane for the Nasiko platform. It manages the lifecycle of agents, integrates with external services like GitHub and n8n, and provides the data persistence layer via MongoDB and Redis.

## Layered Architecture

The backend follows a strict layered architecture to separate concerns, ensuring that business logic is decoupled from transport and persistence details.

### 1. Routes (API Layer)
Defines the HTTP endpoints using FastAPI routers. These are responsible for request validation (via Pydantic models) and delegating work to Handlers.

### 2. Handlers
The entry point for business logic. Handlers process incoming data, manage response formatting, and coordinate between different services. Most handlers inherit from `BaseHandler` [app/api/handlers/base_handler.py:8-11](), which provides utility methods for logging [app/api/handlers/base_handler.py:17-43](), validation [app/api/handlers/base_handler.py:51-63](), and standardized JSON responses [app/api/handlers/base_handler.py:71-84]().

### 3. Services
Contain the core business logic and domain rules. Services like `Service` [app/service/service.py:39-43]() coordinate data transformations, such as deduplicating agent tags [app/service/service.py:18-36](), and interface with infrastructure-specific services like `K8sService` [app/service/service.py:43]().

### 4. Repositories
The data access layer. Repositories handle all interactions with MongoDB. They inherit from `BaseRepository` [app/repository/base_repository.py:11-12](), which provides built-in encryption and decryption utilities for sensitive fields using Fernet symmetric encryption [app/repository/base_repository.py:36-61]().

### Backend Component Interaction
The following diagram illustrates how a request flows through the system, mapping logical layers to specific code entities.

**Request Flow: API to Database**
```mermaid
graph TD
    subgraph "Transport Space"
        "FastAPI_Router"["FastAPI Router"]
    end

    subgraph "Logic Space (Handlers & Services)"
        "BaseHandler"["BaseHandler [app/api/handlers/base_handler.py]"]
        "Service"["Service [app/service/service.py]"]
        "K8sService"["K8sService [app/service/k8s_service.py]"]
    end

    subgraph "Persistence Space (Repositories & DB)"
        "BaseRepository"["BaseRepository [app/repository/base_repository.py]"]
        "Repository"["Repository [app/repository/repository.py]"]
        "MongoDB"[(MongoDB nasiko)]
    end

    "FastAPI_Router" --> "BaseHandler"
    "BaseHandler" --> "Service"
    "Service" --> "Repository"
    "Service" --> "K8sService"
    "Repository" -- "Inherits" --> "BaseRepository"
    "Repository" --> "MongoDB"
```
Sources: [app/api/handlers/base_handler.py:8-15](), [app/service/service.py:39-43](), [app/repository/base_repository.py:11-18]().

---

## Data Model

Nasiko uses Pydantic models to define its domain entities, which are mapped to MongoDB documents. The primary entity is the **Agent Registry**, which follows the A2A (Agent-to-Agent) AgentCard specification.

### Core Entities
| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `RegistryBase` | The standard AgentCard format including ID, name, and skills. | [app/entity/entity.py:56-87]() |
| `Skill` | Individual capabilities of an agent with tags and examples. | [app/entity/entity.py:36-42]() |
| `AgentBuildInDB` | Tracks the status of Docker/K8s builds and image references. | [app/entity/entity.py:132-134]() |
| `AgentDeploymentBase` | Represents a running instance of an agent in the cluster. | [app/entity/entity.py:143-153]() |

### Status Enums
The system tracks the lifecycle of agent uploads and deployments through several state machines:
*   **UploadStatus**: `INITIATED` → `PROCESSING` → `COMPLETED` [app/entity/entity.py:100-107]()
*   **BuildStatus**: `QUEUED` → `BUILDING` → `SUCCESS` [app/entity/entity.py:110-114]()
*   **DeploymentStatus**: `STARTING` → `RUNNING` → `STOPPED` [app/entity/entity.py:136-140]()

Sources: [app/entity/entity.py:12-153]().

---

## Configuration Management

The backend is configured via environment variables, managed by Pydantic's `BaseSettings`.

| Variable | Default / Description |
| :--- | :--- |
| `MONGO_NASIKO_DATABASE` | `nasiko` [app/pkg/config/config.py:11]() |
| `NASIKO_API_URL` | Internal callback URL for orchestrators [app/pkg/config/config.py:28]() |
| `K8S_ENABLED` | Boolean to toggle between Docker and Kubernetes modes [app/pkg/config/config.py:25]() |
| `USER_CREDENTIALS_ENCRYPTION_KEY` | Key used by `BaseRepository` for sensitive data [app/pkg/config/config.py:35]() |

Sources: [app/pkg/config/config.py:4-52]().

---

## Feature Areas and Child Pages

The Backend API is divided into several specialized functional areas:

### [Agent Upload and Registry API](#3.1)
Handles the ingestion of agent source code via ZIP or directory uploads. It manages the `AgentUploadHandler` and `AgentUploadService` to validate agents and trigger the orchestration pipeline.
For details, see [Agent Upload and Registry API](#3.1).

### [AgentCard Generator](#3.2)
A specialized service that uses an LLM (ReAct pattern) to analyze agent source code and automatically generate the `AgentCard.json` required for registry entry.
For details, see [AgentCard Generator](#3.2).

### [Integrations: GitHub, n8n, and NANDA](#3.3)
Manages external connections, including GitHub OAuth for repository access, n8n for workflow triggers, and the NANDA protocol for decentralized agent discovery.
For details, see [Integrations: GitHub, n8n, and NANDA](#3.3).

### [Observability and Search API](#3.4)
Provides endpoints for querying agent logs, tracing LLM calls via Arize Phoenix, and performing semantic search over the agent registry using Redis.
For details, see [Observability and Search API](#3.4).

---

## System Map: Code to Infrastructure
This diagram bridges the high-level API concepts to the underlying infrastructure components defined in the configuration.

```mermaid
graph LR
    subgraph "nasiko-backend"
        "Config"["Config [app/pkg/config/config.py]"]
        "HealthHandler"["HealthHandler [app/api/handlers/health_handler.py]"]
        "PyObjectId"["PyObjectId [app/entity/entity.py]"]
    end

    subgraph "External Infrastructure"
        "Redis"["Redis [REDIS_HOST]"]
        "Phoenix"["Arize Phoenix [PHOENIX_SERVICE_URL]"]
        "BuildKit"["BuildKit [BUILDKIT_ADDRESS]"]
    end

    "Config" -- "Connects to" --> "Redis"
    "Config" -- "Traces to" --> "Phoenix"
    "Config" -- "Builds via" --> "BuildKit"
    "HealthHandler" -- "Status" --> "LB"
```
Sources: [app/pkg/config/config.py:12-20](), [app/api/handlers/health_handler.py:6-15](), [app/entity/entity.py:12-29]().

---

# Page: Agent Upload and Registry API

# Agent Upload and Registry API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [agents/a2a-compliance-checker/src/models.py](agents/a2a-compliance-checker/src/models.py)
- [agents/a2a-compliance-checker/src/tools.py](agents/a2a-compliance-checker/src/tools.py)
- [agents/a2a-translator/src/translator_toolset.py](agents/a2a-translator/src/translator_toolset.py)
- [app/api/handlers/agent_upload_handler.py](app/api/handlers/agent_upload_handler.py)
- [app/api/handlers/registry_handler.py](app/api/handlers/registry_handler.py)
- [app/repository/registry_repository.py](app/repository/registry_repository.py)
- [app/repository/upload_status_repository.py](app/repository/upload_status_repository.py)
- [app/service/agent_update_service.py](app/service/agent_update_service.py)
- [app/service/agent_upload_service.py](app/service/agent_upload_service.py)
- [docs/getting-started.md](docs/getting-started.md)

</details>



The Agent Upload and Registry API provides the mechanisms for ingesting agent source code, validating its structure, managing versioning, and maintaining the central registry of agent capabilities. It supports both interactive ZIP uploads via the web dashboard and directory-based uploads via the CLI.

## Agent Upload Flow

The upload process is managed by a hierarchy of services that handle file extraction, validation, and metadata generation. The primary entry point for file-based ingestion is the `AgentUploadService`.

### Implementation Detail: Zip vs Directory
- **Zip Upload**: The `AgentUploadService.process_zip_upload` extracts the file to a temporary directory before proceeding with validation [app/service/agent_upload_service.py:76-94]().
- **Directory Upload**: Used primarily by the CLI, `AgentUploadService.process_directory_upload` validates an existing local path [app/service/agent_upload_service.py:146-171]().

### Data Flow: Upload to Registry
The following diagram illustrates how an agent moves from a raw file to a registered entity.

**Agent Ingestion Pipeline**
```mermaid
sequenceDiagram
    participant Client as "nasiko-cli / Dashboard"
    participant Handler as "AgentUploadHandler"
    participant Tracking as "AgentUploadTrackingService"
    participant Service as "AgentUploadService"
    participant CardService as "AgentCardService"
    participant DB as "MongoDB (RegistryCollection)"

    Client->>Handler: POST /upload/zip
    Handler->>Tracking: process_zip_upload(file, user_id)
    Tracking->>Service: process_zip_upload(file)
    
    Service->>Service: _extract_zip_file()
    Service->>Service: _determine_agent_name()
    
    Service->>Service: validate_agent_structure()
    Note over Service: Checks for Dockerfile/docker-compose
    
    Service->>CardService: _ensure_agentcard_json()
    Note over CardService: Generates AgentCard.json if missing
    
    Service->>Service: _copy_to_agents_directory()
    Service-->>Tracking: AgentUploadResult
    
    Tracking->>DB: create_upload_status()
    Tracking-->>Handler: Result with upload_id
    Handler-->>Client: 201 Created
```
**Sources:** [app/api/handlers/agent_upload_handler.py:86-114](), [app/service/agent_upload_service.py:76-126](), [app/repository/registry_repository.py:14-14]()

## Validation and Metadata Generation

Before an agent is accepted, it must pass structural validation. The system specifically looks for orchestration files to ensure the agent can be deployed.

### Structural Validation
The `validate_agent_structure` method checks for the presence of:
1. A `Dockerfile` or `docker-compose.yml` [app/service/agent_upload_service.py:44-65]().
2. The `AgentCard.json` file, which defines the agent's identity and skills.

### Automatic AgentCard Generation
If an `AgentCard.json` is missing, the `AgentCardService` (via the `AgentCardGeneratorAgent`) analyzes the source code to generate one. This ensures that every agent in the registry has a valid schema for the Router Service to consume [app/service/agent_upload_service.py:110-113]().

## Registry and Versioning

The Registry acts as the "Source of Truth" for all deployed agents. It is backed by MongoDB and managed via the `RegistryRepository`.

### Registry Schema
The registry stores the complete `AgentCard` along with platform-specific metadata:
- **`id`**: Unique identifier for the agent [app/repository/registry_repository.py:21-21]().
- **`version`**: SemVer compatible string (e.g., `1.0.0`) [app/repository/registry_repository.py:41-48]().
- **`version_history`**: A list of previous builds, deployment IDs, and status [app/repository/registry_repository.py:50-60]().
- **`capabilities`**: Extracted from the `AgentCard.json` [app/api/handlers/registry_handler.py:78-84]().

### Version Management
When an agent is updated via `AgentUpdateService.update_agent`, the system calculates the next version based on the strategy provided (`major`, `minor`, `patch`, or `auto`) [app/service/agent_update_service.py:60-99]().

**Code Entity Mapping: Registry Storage**
```mermaid
classDiagram
    class RegistryRepository {
        +RegistryCollection: Collection
        +create_registry(data)
        +get_registry_by_agent_id(id)
        +update_registry(id, data)
    }
    class RegistryHandler {
        +create_registry(request)
        +update_version_status(request)
        +_transform_registry_to_item_response()
    }
    class AgentUpdateService {
        +update_agent(agent_id, file)
        +_calculate_new_version()
    }

    RegistryHandler --> RegistryRepository : uses
    AgentUpdateService --> RegistryRepository : updates
    AgentUpdateService --> AgentUploadService : uses for file processing
```
**Sources:** [app/repository/registry_repository.py:9-15](), [app/api/handlers/registry_handler.py:25-40](), [app/service/agent_update_service.py:46-59]()

## Upload Status Tracking

Since agent builds and deployments are asynchronous, the system uses an "Upload Status" pattern to allow clients to poll for progress.

### Tracking Implementation
1. **`AgentUploadTrackingService`**: Wraps the base upload service to persist the state of an upload in the `upload-status` collection [app/api/handlers/agent_upload_handler.py:24-26]().
2. **`UploadStatusRepository`**: Manages the lifecycle of these records [app/repository/upload_status_repository.py:10-15]().

### Status States
Uploads transition through several states defined in the `UploadStatus` entity:
- `PENDING`: Initial state.
- `PROCESSING`: Files are being extracted and validated [app/service/agent_update_service.py:163-170]().
- `COMPLETED`: Files are stored and orchestration is triggered.
- `FAILED`: Validation or processing error occurred [app/service/agent_update_service.py:178-184]().

**Sources:** [app/repository/upload_status_repository.py:20-30](), [app/service/agent_update_service.py:13-14]()

## API Endpoints Summary

| Endpoint | Method | Handler Method | Purpose |
| :--- | :--- | :--- | :--- |
| `/upload/zip` | POST | `upload_agent_zip` | Upload a .zip agent package [app/api/handlers/agent_upload_handler.py:86-88]() |
| `/upload/directory` | POST | `upload_agent_directory` | Register an agent from a local path [app/api/handlers/agent_upload_handler.py:54-56]() |
| `/upload/status/{id}` | GET | `get_upload_status` | Poll for upload/build progress [app/api/handlers/agent_upload_handler.py:151-153]() |
| `/registry` | POST | `create_registry` | Manually create a registry entry [app/api/handlers/registry_handler.py:180-182]() |
| `/registry/{id}` | GET | `get_registry` | Retrieve an agent's AgentCard and metadata [app/api/handlers/registry_handler.py:119-120]() |

**Sources:** [app/api/handlers/agent_upload_handler.py:19-22](), [app/api/handlers/registry_handler.py:25-28]()

---

# Page: AgentCard Generator

# AgentCard Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/service/agentcard_service.py](app/service/agentcard_service.py)
- [app/utils/agentcard_generator/agent.py](app/utils/agentcard_generator/agent.py)
- [app/utils/agentcard_generator/tools.py](app/utils/agentcard_generator/tools.py)

</details>



The AgentCard Generator is a specialized subsystem within the Nasiko Backend that automates the creation of A2A-compliant `AgentCard.json` files. It employs an LLM-based agent that performs static analysis on agent source code to discover capabilities, skills, and transport protocols, ensuring that newly uploaded agents can be correctly routed and integrated into the Nasiko ecosystem.

## Overview and Purpose

When an agent is uploaded to Nasiko, the system must understand its technical interface (e.g., does it support streaming? what are its functional skills?). Instead of requiring developers to manually write complex JSON manifests, the `AgentCardGeneratorAgent` analyzes the codebase. It uses a **ReAct (Reasoning and Acting)** pattern to browse files, parse Python Abstract Syntax Trees (AST), and detect frameworks like LangChain or CrewAI to populate the `AgentCard` schema.

### Key Components

| Component | Role |
| :--- | :--- |
| `AgentCardService` | High-level service that orchestrates generation, saving, and loading of cards. |
| `AgentCardGeneratorAgent` | The LLM-powered engine that reasons about code structure using tools. |
| `AgentAnalyzerTools` | A suite of Python utilities for file system operations, AST parsing, and framework detection. |

**Sources:**
- [app/service/agentcard_service.py:16-19]()
- [app/utils/agentcard_generator/agent.py:23-27]()
- [app/utils/agentcard_generator/tools.py:14-15]()

---

## Technical Implementation

### The Generation Loop (ReAct Pattern)

The `AgentCardGeneratorAgent` operates in a loop, utilizing an LLM (typically `gpt-4o` or `MiniMax-M2.7`) to decide which tools to call based on the current findings. The process is capped at 10 iterations to prevent infinite loops.

#### AgentCard Generation Logic Flow
This diagram illustrates how the `AgentCardService` triggers the `AgentCardGeneratorAgent` and how the agent interacts with the code via `AgentAnalyzerTools`.

```mermaid
sequenceDiagram
    participant S as AgentCardService
    participant A as AgentCardGeneratorAgent
    participant T as AgentAnalyzerTools
    participant LLM as OpenAI/MiniMax

    S->>A: generate_agentcard(agent_path)
    loop Up to 10 Iterations
        A->>LLM: Provide context + tool definitions
        LLM-->>A: Thought + Tool Call (e.g., glob_files)
        A->>T: Execute tool (e.g., glob_files("**/*.py"))
        T-->>A: Tool Result (file list)
        A->>LLM: Update context with result
    end
    LLM-->>A: generate_agentcard_json(data)
    A->>S: Return AgentCard Dict
    S->>S: Save AgentCard.json to disk
```

**Sources:**
- [app/service/agentcard_service.py:53-60]()
- [app/utils/agentcard_generator/agent.py:68-71]()
- [app/utils/agentcard_generator/agent.py:465-480]()

### Framework and Capability Detection

The generator relies on specific logic to map code patterns to A2A capabilities. The `AgentAnalyzerTools` class provides the heavy lifting for this "Code Entity Space" analysis.

| Capability / Field | Detection Mechanism | Code Reference |
| :--- | :--- | :--- |
| **Transport Protocol** | `detect_transport_protocol` uses `ast.parse` to find `A2AStarletteApplication` or `JSONRPC` patterns. | [app/utils/agentcard_generator/tools.py:326-370]() |
| **Agent Framework** | `detect_agent_framework` checks `ast.Import` and `ast.ImportFrom` for `langchain`, `crewai`, etc. | [app/utils/agentcard_generator/tools.py:284-324]() |
| **Skills** | `analyze_python_functions` extracts docstrings and signatures to define `AgentSkill` objects. | [app/utils/agentcard_generator/tools.py:141-205]() |
| **Streaming** | LLM analyzes `__main__.py` for `AgentCapabilities(streaming=True)`. | [app/utils/agentcard_generator/agent.py:156-162]() |

**Sources:**
- [app/utils/agentcard_generator/tools.py:14-15]()
- [app/utils/agentcard_generator/agent.py:136-150]()

---

## Data Flow: Code to Registry

The following diagram bridges the **Natural Language Space** (LLM reasoning) to the **Code Entity Space** (AST nodes and file content) to the final **Registry Space**.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        Reasoning["LLM Reasoning Loop"]
        Decision["Decision: 'This is a LangChain agent'"]
    end

    subgraph "Code Entity Space (AgentAnalyzerTools)"
        AST["ast.parse(file_content)"]
        Imports["ast.Import / ast.ImportFrom"]
        Funcs["ast.FunctionDef"]
        Glob["Path.glob()"]
    end

    subgraph "Registry Space (AgentCard.json)"
        AC["AgentCard JSON Object"]
        Skills["skills: []"]
        Caps["capabilities: {}"]
    end

    Reasoning -->|Calls| Glob
    Glob -->|Returns| AST
    AST -->|Provides| Imports
    AST -->|Provides| Funcs
    Imports -->|Mapped to| Decision
    Decision -->|Sets| Caps
    Funcs -->|Mapped to| Skills
    Skills --> AC
    Caps --> AC
```

**Sources:**
- [app/utils/agentcard_generator/tools.py:17-57]()
- [app/utils/agentcard_generator/tools.py:167-171]()
- [app/utils/agentcard_generator/tools.py:295-310]()
- [app/utils/agentcard_generator/agent.py:482-510]()

---

## Key Functions and Classes

### AgentCardService
Located in `app/service/agentcard_service.py`, this class acts as the interface for the rest of the backend.

*   `generate_and_save_agentcard(agent_path, agent_name, ...)`: Initializes the generator and persists the resulting JSON to the agent's directory. [app/service/agentcard_service.py:29-76]()
*   `generate_registry_data(...)`: Orchestrates the flow from raw files to a database-ready dictionary by calling `load_agentcard_from_file` or triggering a new generation. [app/service/agentcard_service.py:114-161]()

### AgentCardGeneratorAgent
Located in `app/utils/agentcard_generator/agent.py`, this is the core ReAct agent.

*   `_get_system_prompt()`: Contains the extensive instructions for the LLM on how to analyze A2A servers, identifying `__main__.py` and `executor` files as primary targets. [app/utils/agentcard_generator/agent.py:73-134]()
*   `generate_agentcard(agent_path, ...)`: The main entry point that starts the tool-use loop. [app/utils/agentcard_generator/agent.py:444-463]()

### AgentAnalyzerTools
Located in `app/utils/agentcard_generator/tools.py`, these are the atomic actions the agent can perform.

*   `glob_files(pattern, base_path)`: Uses `pathlib.Path.glob` to find relevant files. [app/utils/agentcard_generator/tools.py:17-42]()
*   `analyze_python_functions(file_path)`: Uses `ast.walk` to find `FunctionDef` nodes, extracting docstrings for skill descriptions. [app/utils/agentcard_generator/tools.py:141-198]()
*   `detect_transport_protocol(file_path)`: Scans for specific Nasiko class names like `A2AStarletteApplication` to determine if the agent uses `JSONRPC` or `HTTP+JSON`. [app/utils/agentcard_generator/tools.py:326-360]()

**Sources:**
- [app/service/agentcard_service.py:16-112]()
- [app/utils/agentcard_generator/agent.py:23-463]()
- [app/utils/agentcard_generator/tools.py:14-370]()

---

# Page: Integrations: GitHub, n8n, and NANDA

# Integrations: GitHub, n8n, and NANDA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/adapters/nanda_adapter.py](app/adapters/nanda_adapter.py)
- [app/api/handlers/github_handler.py](app/api/handlers/github_handler.py)
- [app/api/handlers/n8n_handler.py](app/api/handlers/n8n_handler.py)
- [app/entity/n8n_entity.py](app/entity/n8n_entity.py)
- [app/entity/user_github_credentials_entity.py](app/entity/user_github_credentials_entity.py)
- [app/service/github_service.py](app/service/github_service.py)
- [app/service/n8n_service.py](app/service/n8n_service.py)
- [app/service/nanda_service.py](app/service/nanda_service.py)

</details>



The Nasiko platform provides specialized backend integrations to extend agent capabilities and discovery. This includes **GitHub** for repository access and OAuth-based identity, **n8n** for converting low-code workflows into A2A-compliant agents, and **NANDA** for cross-platform agent discovery via an external registry protocol.

## GitHub Integration

The GitHub integration enables users to connect their GitHub accounts via OAuth to browse repositories and deploy agent source code directly into Nasiko.

### Implementation and Data Flow
The integration is managed by the `GitHubHandler` and `GitHubService`. The system supports two primary flows: `connect` (linking an account to an existing user) and `login` (authenticating into Nasiko via GitHub) [app/api/handlers/github_handler.py:38-74]().

**OAuth Flow:**
1.  **Authorization:** `GitHubService.get_github_auth_url` generates a signed state containing the `user_id` and `flow` type [app/service/github_service.py:69-89]().
2.  **Callback:** `GitHubHandler.github_callback` receives the authorization code and resolves the state [app/api/handlers/github_handler.py:37-43]().
3.  **Token Exchange:** `GitHubService.handle_github_callback` exchanges the code for an access token via GitHub's API [app/service/github_service.py:129-137]().
4.  **Persistence:** Tokens are stored in MongoDB via the repository layer, which handles encryption of the `access_token` [app/service/github_service.py:149-164]().

### Key Entities
| Entity | Role |
| :--- | :--- |
| `GitHubCredentialType` | Enum defining `OAUTH_TOKEN` or `PERSONAL_ACCESS_TOKEN` [app/entity/user_github_credentials_entity.py:9-11](). |
| `GitHubConnectionStatus` | Tracks if the token is `ACTIVE`, `INACTIVE`, or in `ERROR` state [app/entity/user_github_credentials_entity.py:14-18](). |

**Sources:** [app/api/handlers/github_handler.py:16-22](), [app/service/github_service.py:25-62](), [app/entity/user_github_credentials_entity.py:1-19]()

---

## n8n Workflow Integration

Nasiko allows users to register n8n workflows as first-class A2A agents. This is achieved by wrapping n8n's "Chat Trigger" nodes into the Nasiko agent ecosystem.

### Workflow Registration Process
The `N8nHandler` manages the lifecycle of n8n credentials and the registration of workflows.

1.  **Credential Management:** Users save their `n8n_url` and `api_key` via `create_or_update_credential` [app/api/handlers/n8n_handler.py:80-133]().
2.  **Workflow Discovery:** `N8nService.get_workflows` fetches available workflows from the connected n8n instance [app/service/n8n_service.py:91-125]().
3.  **Agent Conversion:** When a user registers a workflow, `N8nService.register_workflow_as_agent` validates that the workflow contains a `@n8n/n8n-nodes-langchain.chatTrigger` node [app/service/n8n_service.py:157-163]().
4.  **Webhook Mapping:** The service extracts the `webhookId` to route A2A messages from Nasiko's gateway to the specific n8n execution path [app/service/n8n_service.py:149-155]().

### n8n System Mapping
The following diagram bridges the n8n external service concepts to the internal Nasiko code entities.

**Diagram: n8n Integration Logic**
```mermaid
graph TD
    subgraph "External n8n Instance"
        A["Chat Trigger Node"]
        B["Workflow JSON"]
    end

    subgraph "Nasiko Code Entity Space"
        C["N8nRegisterRequest"]
        D["N8nService"]
        E["UserN8NCredential"]
        F["N8nHandler"]
    end

    F -- "calls" --> D
    D -- "authenticates with" --> E
    D -- "GET /api/v1/workflows" --> B
    D -- "extract_webhook_id()" --> A
    C -- "provides workflow_id" --> F
```
**Sources:** [app/api/handlers/n8n_handler.py:27-60](), [app/service/n8n_service.py:12-23](), [app/entity/n8n_entity.py:86-94]()

---

## NANDA Agent Discovery

NANDA is a protocol for discovering agents across different registries. Nasiko implements a `NANDAAdapter` to interact with the NANDA Nest API.

### Service Architecture
The integration follows a strict Layered Architecture:
*   **Adapter Layer:** `NANDAAdapter` inherits from `BaseAdapter` and performs raw HTTP calls to `https://nest.projectnanda.org` [app/adapters/nanda_adapter.py:19-26](). It handles Unicode sanitization and Pydantic model parsing [app/adapters/nanda_adapter.py:82-86]().
*   **Service Layer:** `NANDAService` provides business logic, such as category validation (e.g., `skill`, `persona`, `iot`) and search query sanitization [app/service/nanda_service.py:124-168]().

### Data Retrieval Flow
The `NANDAService` orchestrates the discovery of external agents using specific filter requests.

**Diagram: NANDA Discovery Data Flow**
```mermaid
sequenceDiagram
    participant U as User/Frontend
    participant S as NANDAService
    participant A as NANDAAdapter
    participant E as NANDA Nest API

    U->>S: search_agents(query="translator")
    S->>S: Sanitize query (max 100 chars)
    S->>A: search_agents(clean_query, limit)
    A->>A: build NANDAAgentsListRequest
    A->>E: GET /api/agents?search=...
    E-->>A: JSON Response
    A->>A: _sanitize_unicode()
    A->>A: parse NANDAAgentsResponse
    A-->>S: NANDAApiResponse
    S-->>U: Final Search Results
```

### Supported Operations
*   **Filtering:** Agents can be filtered by `agent_type` (skill, persona, communication, iot) or `status` (online, offline) [app/service/nanda_service.py:26-46]().
*   **Fact Retrieval:** `get_agent_facts` retrieves metadata via the `factsUrl` defined in the agent's NANDA profile [app/adapters/nanda_adapter.py:190-210]().

**Sources:** [app/service/nanda_service.py:16-25](), [app/adapters/nanda_adapter.py:51-90](), [app/adapters/nanda_adapter.py:103-128]()

---

# Page: Observability and Search API

# Observability and Search API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/handlers/observability_handler.py](app/api/handlers/observability_handler.py)
- [app/api/handlers/search_handler.py](app/api/handlers/search_handler.py)
- [app/service/observability_service.py](app/service/observability_service.py)
- [app/service/redis_search_service.py](app/service/redis_search_service.py)
- [app/utils/observability/config.py](app/utils/observability/config.py)
- [app/utils/observability/injector.py](app/utils/observability/injector.py)

</details>



The Observability and Search API provides backend infrastructure for monitoring LLM agent performance and performing high-performance discovery of system entities. It integrates **Arize Phoenix** for OpenTelemetry-based LLM tracing and **Redis** for low-latency fuzzy search across agents and users.

## 1. LLM Observability Architecture

Nasiko utilizes Arize Phoenix to capture, store, and visualize traces from agents. The system propagates a `session_id` across asynchronous spans to group related LLM calls into coherent conversational sessions.

### 1.1. Data Flow: Agent to Phoenix
Tracing is initialized within agents via a bootstrap process injected at build time. Agents export OpenTelemetry (OTLP) data to a centralized Phoenix collector.

| Component | Responsibility |
| :--- | :--- |
| `ObservabilityService` | Interfaces with Phoenix GraphQL API to retrieve trace/span data [app/service/observability_service.py:9-11](). |
| `ObservabilityHandler` | Orchestrates session retrieval and project statistics for the API layer [app/api/handlers/observability_handler.py:7-11](). |
| `bootstrap_tracing` | Function injected into agents to initialize OTEL providers and exporters [app/utils/observability/injector.py:135-139](). |

### 1.2. Entity Mapping: Phoenix to Code
The following diagram illustrates how Nasiko entities map to the observability implementation.

**Tracing Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Trace"]
        B["User Session"]
        C["Agent Project"]
    end

    subgraph "Code Entity Space"
        A1["OTLP Span / Trace ID"]
        B1["ContextSessionIdProcessor"]
        C1["PHOENIX_COLLECTOR_ENDPOINT"]
    end

    A --- A1
    B --- B1
    C --- C1

    style A1 font-family:monospace
    style B1 font-family:monospace
    style C1 font-family:monospace
```
Sources: [app/utils/observability/config.py:9-14](), [app/service/observability_service.py:32-35]()

## 2. Tracing Injection Engine

The `TracingInjector` is a build-time utility that modifies agent source code to ensure observability is "always-on" without requiring manual instrumentation by agent developers.

### 2.1. Injection Pipeline
The `TracingInjector.inject_into_agent` method executes a four-step pipeline:
1.  **Module Copy**: Copies the `utils/observability` package into the agent's directory [app/utils/observability/injector.py:62-65]().
2.  **AST Modification**: Parses the agent's entry point (e.g., `main.py`) using Python's `ast` module to insert `bootstrap_tracing()` calls [app/utils/observability/injector.py:126-132]().
3.  **Dependency Update**: Appends required packages like `arize-phoenix` and `opentelemetry-sdk` to the agent's requirements [app/utils/observability/injector.py:49-50]().
4.  **Dockerfile Patching**: Ensures the environment has the necessary configuration for the OTLP exporter [app/utils/observability/injector.py:52-53]().

### 2.2. Key Injection Methods
| Method | Description |
| :--- | :--- |
| `_find_main_file` | Locates the entry point by searching for `uvicorn.run`, `FastAPI`, or `Starlette` [app/utils/observability/injector.py:90-118](). |
| `_inject_tracing_code` | Uses `ast.ImportFrom` and `ast.Call` to safely prepend tracing logic after existing imports [app/utils/observability/injector.py:134-165](). |

Sources: [app/utils/observability/injector.py:13-60](), [app/utils/observability/config.py:27-37]()

## 3. Redis-Based Search API

The `RedisSearchService` provides high-performance search capabilities for the Nasiko dashboard. It bypasses primary database bottlenecks by maintaining specialized search indexes in Redis.

### 3.1. Search Indexing and Tokenization
Data is indexed using a custom tokenization strategy to support partial matching and autocomplete.

*   **Normalization**: Queries are lowercased and stripped [app/service/redis_search_service.py:116-118]().
*   **Token Generation**: `_create_search_tokens` generates full words and prefixes (minimum 2 characters) for autocomplete [app/service/redis_search_service.py:120-141]().
*   **Scoring**: The `_calculate_match_score` function ranks results: Exact Match (100), Prefix (90), Contains (70), Word Boundary (60) [app/service/redis_search_service.py:143-173]().

### 3.2. Data Synchronization
The `SearchHandler` manages the lifecycle of search data, ensuring the Redis cache reflects the state of the Auth and Registry services.

**Search Synchronization Flow**
```mermaid
sequenceDiagram
    participant SH as SearchHandler
    participant RSS as RedisSearchService
    participant AS as Auth Service
    participant R as Registry

    SH->>SH: initialize_search()
    SH->>AS: GET /auth/system/users-for-search
    AS-->>SH: User Data
    SH->>RSS: bulk_index_users()
    SH->>R: get_all_registries()
    R-->>SH: Agent Metadata
    SH->>RSS: bulk_index_agents()
```
Sources: [app/api/handlers/search_handler.py:15-54](), [app/api/handlers/search_handler.py:105-149]()

### 3.3. Search API Reference
| Endpoint Implementation | Logic |
| :--- | :--- |
| `search_users` | Performs fuzzy matching against `search:users:active` set [app/service/redis_search_service.py:175-188](). |
| `search_agents` | Queries `search:agents:all` and filters by `name`, `tags`, or `owner_id` [app/service/redis_search_service.py:28-43](). |
| `_serialize_for_redis` | Converts complex types (bool, datetime, dict) to strings for Redis Hash storage [app/service/redis_search_service.py:64-80](). |

Sources: [app/service/redis_search_service.py:14-43](), [app/api/handlers/search_handler.py:154-171]()

---

# Page: Agent Orchestration

# Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/router/src/config/settings.py](agent-gateway/router/src/config/settings.py)
- [orchestrator/agent_builder.py](orchestrator/agent_builder.py)
- [orchestrator/config.py](orchestrator/config.py)
- [orchestrator/instrumentation_injector.py](orchestrator/instrumentation_injector.py)
- [orchestrator/redis_stream_listener.py](orchestrator/redis_stream_listener.py)

</details>



The Agent Orchestration subsystem is responsible for the end-to-end lifecycle of autonomous agents within the Nasiko platform. It manages the transition from raw source code (uploaded via the Backend API) to functional, instrumented, and networked containers or pods. The orchestration layer ensures that every agent is injected with necessary observability tools, correctly registered with the Kong API Gateway, and deployed into the appropriate environment (Docker Compose or Kubernetes).

### Orchestration Pipeline Overview

The deployment pipeline is asynchronous and event-driven, primarily coordinated through Redis Streams.

1.  **Trigger**: The `nasiko-backend` writes a deployment command to the `orchestration:commands` Redis stream [orchestrator/redis_stream_listener.py:35-35]().
2.  **Consumption**: A listener (`RedisStreamListener` or `K8sBuildWorker`) picks up the message and initiates the build process [orchestrator/redis_stream_listener.py:119-129]().
3.  **Instrumentation**: The `InstrumentationInjector` modifies the agent's source code to include OpenTelemetry/LangTrace tracing [orchestrator/instrumentation_injector.py:18-19]().
4.  **Build & Deploy**: The system builds a Docker image and deploys it using either local Docker commands or Helm charts for Kubernetes [orchestrator/agent_builder.py:71-77]().
5.  **Registration**: Once healthy, the agent is registered in the `RegistryManager`, making it discoverable by the Router Service [orchestrator/agent_builder.py:81-83]().

#### Orchestration Flow: Command to Container

This diagram illustrates how natural language deployment requests move through code entities to result in a running agent.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User uploads Agent ZIP"]
    end

    subgraph "Code Entity Space: Backend"
        B_API["nasiko-backend"]
        R_Stream[("Redis Stream: orchestration:commands")]
    end

    subgraph "Code Entity Space: Orchestrator"
        RSL["RedisStreamListener"]
        AB["AgentBuilder"]
        II["InstrumentationInjector"]
        RM["RegistryManager"]
    end

    subgraph "Infrastructure"
        D_Eng["Docker Engine / K8s"]
        Agent_C["Agent Container"]
    end

    User --> B_API
    B_API -- "XADD" --> R_Stream
    R_Stream -- "xreadgroup()" --> RSL
    RSL -- "process_message()" --> AB
    AB -- "inject_langtrace_config()" --> II
    AB -- "docker build/run" --> D_Eng
    D_Eng --> Agent_C
    AB -- "update_agent_registry()" --> RM
```

**Sources:**
*   [orchestrator/redis_stream_listener.py:27-46]()
*   [orchestrator/agent_builder.py:20-28]()
*   [orchestrator/instrumentation_injector.py:12-16]()

---

### Deployment Modes

Nasiko supports two primary orchestration modes depending on the environment configuration. Both modes share the same logical flow but differ in their underlying execution engine.

#### 1. Docker Compose Mode
In local development or single-node setups, the `RedisStreamListener` uses the `AgentBuilder` to interact directly with the local Docker daemon. It manages the `agents-net` bridge network to ensure agents can communicate with the platform core [orchestrator/config.py:11-13]().

For details, see [Redis Stream Listener and Docker Orchestrator](#4.1).

#### 2. Kubernetes Mode
For production-grade scaling, the `K8sBuildWorker` replaces the standard listener. It leverages remote BuildKit for image construction and pushes images to a private registry (like Harbor). Deployment is handled via Helm, placing agents into a managed cluster environment.

For details, see [Kubernetes Build Worker](#4.2).

---

### Core Orchestration Components

The following table describes the primary classes involved in the orchestration logic:

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `RedisStreamListener` | `orchestrator/redis_stream_listener.py` | Consumes messages from Redis and manages agent status updates [orchestrator/redis_stream_listener.py:27-28](). |
| `AgentBuilder` | `orchestrator/agent_builder.py` | High-level coordinator for validation, building, and deployment [orchestrator/agent_builder.py:20-21](). |
| `InstrumentationInjector` | `orchestrator/instrumentation_injector.py` | Injects `langtrace_config.py` and modifies `main.py` imports [orchestrator/instrumentation_injector.py:12-13](). |
| `RegistryManager` | `orchestrator/registry_manager.py` | Synchronizes the state of deployed agents with the Kong Service Registry. |
| `Config` | `orchestrator/config.py` | Manages environment variables for networks, ports, and external API keys [orchestrator/config.py:9-30](). |

#### Component Interaction Diagram

This diagram maps the internal orchestration components to their respective code files and methods.

```mermaid
sequenceDiagram
    participant R as Redis (orchestration:commands)
    participant L as RedisStreamListener [orchestrator/redis_stream_listener.py]
    participant B as AgentBuilder [orchestrator/agent_builder.py]
    participant I as InstrumentationInjector [orchestrator/instrumentation_injector.py]

    R->>L: xreadgroup()
    L->>L: process_message()
    L->>B: build_and_deploy_agent()
    B->>I: inject_langtrace_config()
    I-->>B: main.py modified
    B->>B: _build_instrumented_image()
    B->>B: _deploy_agent()
    B->>L: return Success/Failure
    L->>R: xack()
```

**Sources:**
*   [orchestrator/redis_stream_listener.py:119-150]()
*   [orchestrator/agent_builder.py:104-149]()
*   [orchestrator/instrumentation_injector.py:18-49]()
*   [orchestrator/config.py:9-30]()

---

# Page: Redis Stream Listener and Docker Orchestrator

# Redis Stream Listener and Docker Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [orchestrator/agent_builder.py](orchestrator/agent_builder.py)
- [orchestrator/instrumentation_injector.py](orchestrator/instrumentation_injector.py)
- [orchestrator/redis_stream_listener.py](orchestrator/redis_stream_listener.py)
- [superuser_init.py](superuser_init.py)

</details>



The Redis Stream Listener and Docker Orchestrator form the backbone of Nasiko's agent deployment pipeline in Docker-based environments. This subsystem is responsible for consuming orchestration commands, preparing agent source code with observability instrumentation, building Docker images, and managing the lifecycle of agent containers.

### Overview and Data Flow

The orchestration process begins when the backend app pushes a command to a Redis Stream. The `RedisStreamListener` continuously polls this stream, identifies new deployment or update requests, and delegates the heavy lifting to the `AgentBuilder`.

#### System Context Diagram
This diagram illustrates how the orchestration components interact with the broader Nasiko ecosystem.

**Orchestration Component Interactions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Developer"]
        DeployCmd["'Deploy Agent' Command"]
    end

    subgraph "Code Entity Space: Orchestrator"
        RSL["RedisStreamListener [orchestrator/redis_stream_listener.py]"]
        AB["AgentBuilder [orchestrator/agent_builder.py]"]
        II["InstrumentationInjector [orchestrator/instrumentation_injector.py]"]
        RM["RegistryManager [orchestrator/registry_manager.py]"]
    end

    subgraph "Infrastructure"
        RedisStream[("Redis Stream: orchestration:commands")]
        DockerHost["Docker Engine / Compose"]
        Kong["Kong API Gateway"]
    end

    User -->|Uploads Agent| DeployCmd
    DeployCmd -->|Pushed to| RedisStream
    RSL -->|XREADGROUP| RedisStream
    RSL -->|Calls| AB
    AB -->|Uses| II
    AB -->|Executes| DockerHost
    AB -->|Updates| RM
    RM -->|Registers Upstream| Kong
```
Sources: [orchestrator/redis_stream_listener.py:27-48](), [orchestrator/agent_builder.py:20-27](), [orchestrator/redis_stream_listener.py:119-129]()

---

### Redis Stream Listener

The `RedisStreamListener` class manages the connection to Redis and implements a consumer group pattern to ensure reliable command processing.

*   **Connection Management**: It connects to Redis using parameters from `Config` and creates a consumer group named `orchestrator` if it does not already exist [orchestrator/redis_stream_listener.py:49-82]().
*   **Command Consumption**: It uses `xreadgroup` to block and wait for new messages in the `orchestration:commands` stream [orchestrator/redis_stream_listener.py:116-130]().
*   **Message Processing**: Upon receiving a message, `process_message` extracts metadata such as `agent_name`, `agent_path`, `owner_id`, and `upload_id` [orchestrator/redis_stream_listener.py:149-177](). It then updates the agent's status in Redis and the primary database to `orchestration_processing` before invoking the builder [orchestrator/redis_stream_listener.py:179-196]().

Sources: [orchestrator/redis_stream_listener.py:27-196]()

---

### Agent Builder Workflow

The `AgentBuilder` handles the transition from source code to a running container. It follows a strict sequence to ensure agents are both functional and observable.

#### Build and Deploy Pipeline
```mermaid
sequenceDiagram
    participant RSL as RedisStreamListener
    participant AB as AgentBuilder
    participant TI as TracingInjector
    participant II as InstrumentationInjector
    participant D as Docker CLI
    participant RM as RegistryManager

    RSL->>AB: build_and_deploy_agent(agent_name, path)
    AB->>AB: _validate_agent_structure()
    AB->>TI: inject_instrumentation()
    AB->>II: inject_langtrace_config()
    AB->>D: docker build -t [agent_name]
    AB->>D: docker-compose up -d
    AB->>RM: update_agent_registry()
    RM-->>AB: registry_result (URL)
    AB-->>RSL: success/failure
```
Sources: [orchestrator/agent_builder.py:104-153](), [orchestrator/agent_builder.py:155-205](), [orchestrator/instrumentation_injector.py:18-44]()

#### Key Functions
1.  **Validation**: `_validate_agent_structure` ensures the agent directory contains a `docker-compose.yml` and that the service names match the expected `agent_name` [orchestrator/agent_builder.py:59-60]().
2.  **Instrumentation Injection**: 
    *   `TracingInjector` (imported from `app.utils.observability.injector`) modifies the `Dockerfile` to include OpenTelemetry (OTEL) packages and system-level tracing requirements [orchestrator/redis_stream_listener.py:23-45]().
    *   `InstrumentationInjector` creates a `langtrace_config.py` file and modifies the agent's `main.py` (or `__main__.py`) to import this config at the top of the file, enabling automated LLM tracing [orchestrator/instrumentation_injector.py:18-50]().
3.  **Docker Orchestration**: The builder creates a temporary directory, copies the agent files, and executes `docker build` followed by `docker-compose up`. It ensures the agent is attached to the correct `DOCKER_NETWORK` (typically `agents-net`) to allow communication with the Kong Gateway [orchestrator/agent_builder.py:163-181]().
4.  **Registry Update**: Once the container is healthy, `RegistryManager.update_agent_registry` is called to notify the `kong-service-registry` of the new upstream, making the agent reachable via the gateway [orchestrator/agent_builder.py:184-186]().

Sources: [orchestrator/agent_builder.py:50-98](), [orchestrator/agent_builder.py:155-205](), [orchestrator/instrumentation_injector.py:12-60]()

---

### Instrumentation Injection Details

The `InstrumentationInjector` class is specifically designed to handle the Python-level tracing setup. It looks for common entry points like `src/main.py` or `main.py` [orchestrator/instrumentation_injector.py:24-38]().

The injection logic is sophisticated enough to:
*   Skip injection if `LANGTRACE_ENABLED` is false [orchestrator/instrumentation_injector.py:20-22]().
*   Respect shebangs (`#!`), encoding declarations, and module docstrings when determining where to insert the `import langtrace_config` statement [orchestrator/instrumentation_injector.py:71-95]().
*   Ensure that the import is placed after existing `__future__` or standard imports but before the functional code begins [orchestrator/instrumentation_injector.py:98-140]().

The injected `langtrace_config.py` initializes the `langtrace-python-sdk` and sets up instrumentations for various libraries including OpenAI, Anthropic, LangChain, and Pinecone [orchestrator/instrumentation_injector.py:154-183]().

Sources: [orchestrator/instrumentation_injector.py:1-183]()

---

### Infrastructure Initialization

During the initial stack setup via Docker Compose, the `superuser_init.py` script ensures that a default administrative user exists in the system. It waits for the `nasiko-auth-service` to be healthy and then uses the `SuperuserManager` to verify or create the superuser credentials required for orchestration tasks [superuser_init.py:13-40]().

Sources: [superuser_init.py:1-40]()

---

# Page: Kubernetes Build Worker

# Kubernetes Build Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/setup/buildkit_setup.py](cli/setup/buildkit_setup.py)
- [cli/setup/harbor_setup.py](cli/setup/harbor_setup.py)
- [worker/k8s_build_worker.py](worker/k8s_build_worker.py)

</details>



The `K8sBuildWorker` is a Kubernetes-native orchestration component responsible for building and deploying agents within a cluster environment. Unlike the Docker Compose workflow, which relies on local Docker engine calls, the `K8sBuildWorker` leverages a remote **BuildKit** instance for image construction and the **Harbor** registry for artifact storage. It uses the `K8sService` to manage agent lifecycles via Helm charts and native Kubernetes resources.

## Architecture Overview

The worker operates as a long-running consumer of the `orchestration:commands` Redis stream. It bridges the gap between the Backend API's deployment requests and the physical infrastructure of the Kubernetes cluster.

### Key Infrastructure Components
*   **Remote BuildKit**: A rootless BuildKit deployment within the cluster used to execute `docker build` commands without requiring Docker-in-Docker (DinD) or host socket mounting [cli/setup/buildkit_setup.py:18-34]().
*   **Harbor Registry**: The centralized private registry where built agent images are pushed [cli/setup/harbor_setup.py:35-42]().
*   **K8sService**: A specialized service layer that abstracts `kubectl` and Helm operations [worker/k8s_build_worker.py:20-20]().
*   **TracingInjector**: A utility that modifies agent source code at build time to inject OpenTelemetry instrumentation [worker/k8s_build_worker.py:21-21]().

### Build Worker Logic Flow
The following diagram illustrates the interaction between the worker and the Kubernetes ecosystem.

**K8s Build Worker Pipeline**
```mermaid
sequenceDiagram
    participant R as Redis Stream
    participant W as K8sBuildWorker
    participant TI as TracingInjector
    participant BK as Remote BuildKit
    participant H as Harbor Registry
    participant KS as K8sService (Helm)

    R->>W: XREADGROUP (deploy_agent)
    W->>W: Download Agent Source
    W->>TI: inject_tracing(agent_path)
    W->>BK: buildx build --push
    BK->>H: Push Image (registry.nasiko.io/agent:v1)
    W->>KS: deploy_agent_k8s(...)
    KS->>KS: helm upgrade --install
    W->>R: XACK message
```
Sources: [worker/k8s_build_worker.py:125-135](), [worker/k8s_build_worker.py:50-54](), [worker/k8s_build_worker.py:31-31]()

## Implementation Details

### Class: K8sBuildWorker
Defined in `worker/k8s_build_worker.py`, this class manages the lifecycle of the worker process.

| Feature | Implementation |
| :--- | :--- |
| **Stream Subscription** | Subscribes to `orchestration:commands` using consumer group `k8s-orchestrator` [worker/k8s_build_worker.py:33-34](). |
| **Identity** | Uses the Pod `HOSTNAME` as the consumer name to ensure unique message delivery in multi-replica setups [worker/k8s_build_worker.py:35-36](). |
| **Observability** | Initializes `TracingInjector` using the resolved path of the `app.utils.observability` package [worker/k8s_build_worker.py:46-52](). |

### Command Processing
The worker handles multiple commands, primarily `deploy_agent` and `update_agent`.

1.  **Message Extraction**: Retrieves `agent_name`, `agent_path`, `owner_id`, and versioning metadata from the Redis stream fields [worker/k8s_build_worker.py:161-182]().
2.  **Instrumentation**: Before building, the `TracingInjector` modifies the `Dockerfile` and source code to include `opentelemetry` exporters and the `bootstrap_tracing` utility [worker/k8s_build_worker.py:50-52]().
3.  **Remote Building**: The worker constructs a `docker buildx` command targeting the BuildKit service endpoint. It authenticates using secrets managed by `buildkit_setup.py` [cli/setup/buildkit_setup.py:89-114]().

### Kubernetes Service Layer (`K8sService`)
The `K8sService` (referenced at [worker/k8s_build_worker.py:31]()) is the primary interface for cluster mutations. It handles:
*   **Helm Deployments**: Deploying agents using a standardized Helm chart that includes the agent container, service, and ingress.
*   **Namespace Management**: Isolating agents or groups of agents within K8s namespaces.
*   **Secret Injection**: Ensuring agents have the necessary `IMAGE_PULL_SECRETS` to pull from Harbor [cli/setup/buildkit_setup.py:114-114]().

## Infrastructure Setup

The Kubernetes environment is bootstrapped using the Nasiko CLI, which configures the registry and build system.

### Harbor and BuildKit Deployment
The CLI provides automated setup scripts for the required infrastructure:

*   **Harbor Setup**: Deploys Harbor via Helm, configures NGINX Ingress, and sets up Let's Encrypt certificates using `cert-manager` [cli/setup/harbor_setup.py:13-43]().
*   **BuildKit Setup**: Deploys a rootless BuildKit `Deployment` and `Service`. It also creates the `regcred` secret used for registry authentication [cli/setup/buildkit_setup.py:89-114]().

**Entity Relationship: Infrastructure to Code**
```mermaid
graph TD
    subgraph "CLI Setup Space"
        H_SETUP["harbor_setup.py"]
        BK_SETUP["buildkit_setup.py"]
    end

    subgraph "Kubernetes Cluster"
        HARBOR["Harbor Registry (Helm)"]
        BK_POD["BuildKit Pod (Rootless)"]
        AGENT_POD["Agent Pod"]
    end

    subgraph "Worker Space"
        K8S_WORKER["K8sBuildWorker"]
        K8S_SERV["K8sService"]
    end

    H_SETUP -- "deploys" --> HARBOR
    BK_SETUP -- "deploys" --> BK_POD
    K8S_WORKER -- "uses" --> K8S_SERV
    K8S_SERV -- "manages" --> AGENT_POD
    K8S_WORKER -- "triggers build" --> BK_POD
    BK_POD -- "pushes to" --> HARBOR
    AGENT_POD -- "pulls from" --> HARBOR
```
Sources: [cli/setup/harbor_setup.py:35-42](), [cli/setup/buildkit_setup.py:18-34](), [worker/k8s_build_worker.py:25-31]()

## Comparison: Docker vs. Kubernetes Build Path

| Feature | Docker Compose Path | Kubernetes Path |
| :--- | :--- | :--- |
| **Build Engine** | Local Docker Daemon | Remote BuildKit Pod [cli/setup/buildkit_setup.py:33-34]() |
| **Storage** | Local Image Cache | Harbor Private Registry [cli/setup/harbor_setup.py:38-38]() |
| **Orchestration** | `docker-compose` commands | `K8sService` (Helm/K8s API) [worker/k8s_build_worker.py:31]() |
| **Networking** | Docker `app-network` | K8s Services & Ingress |
| **Instrumentation** | Local file injection | Volume/Context injection via `TracingInjector` [worker/k8s_build_worker.py:50-52]() |

Sources: [worker/k8s_build_worker.py:1-23](), [cli/setup/buildkit_setup.py:1-58](), [cli/setup/harbor_setup.py:1-43]()

---

# Page: Built-in Agents

# Built-in Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [agents/a2a-github-agent/src/__main__.py](agents/a2a-github-agent/src/__main__.py)
- [agents/a2a-translator/src/__main__.py](agents/a2a-translator/src/__main__.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [app/utils/templates/a2a-webhook-agent/src/__main__.py](app/utils/templates/a2a-webhook-agent/src/__main__.py)

</details>



Nasiko ships with a set of reference agents designed to demonstrate the capabilities of the Agent-to-Agent (A2A) protocol. These agents serve as both functional tools for the platform and as architectural blueprints for developers building new integrations.

### Shared A2A Agent Pattern

All built-in agents follow a standardized structural pattern. They are built using the `a2a` library, which provides the necessary primitives to communicate with the Nasiko Router and Gateway. 

Each agent defines an `AgentCard` [agents/a2a-translator/src/__main__.py:59-68]() and one or more `AgentSkill` objects [agents/a2a-translator/src/__main__.py:45-56](). These metadata structures are used by the Nasiko Router to perform semantic discovery and routing. At runtime, these agents utilize an `OpenAIAgentExecutor` [agents/a2a-translator/src/__main__.py:73-80]() to manage the LLM interaction loop and a `DefaultRequestHandler` [agents/a2a-translator/src/__main__.py:82-84]() to process incoming JSON-RPC requests.

The following diagram illustrates how the code entities within an agent map to the A2A communication flow:

**Agent Internal Architecture**
```mermaid
graph TD
    subgraph "A2A Agent Runtime"
        direction TB
        A["A2AStarletteApplication"] -- "mounts" --> B["DefaultRequestHandler"]
        B -- "uses" --> C["OpenAIAgentExecutor"]
        B -- "persists" --> D["InMemoryTaskStore"]
        C -- "references" --> E["AgentCard"]
        C -- "executes" --> F["Tools / Skills"]
    end

    subgraph "Code Entity Space"
        A_Code["A2AStarletteApplication [a2a.server.apps]"]
        B_Code["DefaultRequestHandler [a2a.server.request_handlers]"]
        C_Code["OpenAIAgentExecutor [openai_agent_executor]"]
        D_Code["InMemoryTaskStore [a2a.server.tasks]"]
    end

    A --- A_Code
    B --- B_Code
    C --- C_Code
    D --- D_Code
```
Sources: [agents/a2a-translator/src/__main__.py:7-19](), [agents/a2a-translator/src/__main__.py:82-91]()

For a deep dive into the underlying library components, see **[A2A Agent Pattern](#5.1)**.

---

### Reference Agents

Nasiko includes three primary reference agents that utilize external APIs and toolsets to perform complex tasks:

| Agent | Purpose | Key Skills |
| :--- | :--- | :--- |
| **Translator** | Multi-language translation | `translator_agent`: Translates text and web content [agents/a2a-translator/src/__main__.py:46-56]() |
| **Compliance Checker** | Document & Policy analysis | `compliance_checking`: Analyzes docs for policy violations [agents/a2a-compliance-checker/src/__main__.py:48-59]() |
| **GitHub Agent** | Repository & Commit querying | `github_repositories`: Queries updates and activity [agents/a2a-github-agent/src/__main__.py:49-58]() |

These agents support multi-provider LLM logic, defaulting to OpenAI (`gpt-4o`) but capable of falling back to MiniMax (`MiniMax-M2.7`) if specific environment variables are set [agents/a2a-translator/src/__main__.py:32-42](). They also integrate with Nasiko's observability stack via `bootstrap_tracing` [agents/a2a-github-agent/src/__main__.py:21-23]().

**Agent Data Flow to External Services**
```mermaid
graph LR
    subgraph "Nasiko Agents"
        T["Translator Agent"]
        C["Compliance Checker"]
        G["GitHub Agent"]
    end

    subgraph "External Providers"
        OpenAI["OpenAI / MiniMax API"]
        GTrans["Google Translate"]
        GH_API["GitHub API"]
    end

    T -- "LMM Logic" --> OpenAI
    T -- "Translation Tool" --> GTrans
    C -- "Analysis" --> OpenAI
    G -- "Data Fetching" --> GH_API
```
Sources: [agents/a2a-translator/src/__main__.py:32-42](), [agents/a2a-github-agent/src/__main__.py:49-58]()

For details on the specific tools and prompts used by these agents, see **[Reference Agents: Translator, Compliance Checker, and GitHub Agent](#5.2)**.

---

### Webhook Agent Template

Beyond the reference agents, Nasiko provides a specialized template for bridging the A2A protocol to legacy systems or external automation platforms (like n8n or Make.com).

The **Webhook Agent** does not run a local LLM loop. Instead, it uses a `WebhookAgentExecutor` [app/utils/templates/a2a-webhook-agent/src/__main__.py:17-19]() to forward incoming messages directly to a configured `WEBHOOK_URL` [app/utils/templates/a2a-webhook-agent/src/__main__.py:32-34](). This allows developers to wrap any existing HTTP endpoint in an A2A-compliant interface without writing custom agent logic.

For instructions on configuring and deploying this template, see **[Webhook Agent Template](#5.3)**.

---

### Observability Integration

All built-in agents are pre-instrumented with OpenTelemetry. By calling `bootstrap_tracing` during startup [agents/a2a-github-agent/src/__main__.py:23](), agents automatically:
1. Register with the Phoenix collector [app/utils/observability/tracing_utils.py:53-55]().
2. Apply framework-specific instrumentors (e.g., OpenAI, LangChain) [app/utils/observability/tracing_utils.py:100-134]().
3. Propagate `session_id` across spans using `ContextSessionIdProcessor` [app/utils/observability/tracing_utils.py:170-173]().

Sources: [app/utils/observability/tracing_utils.py:19-77](), [agents/a2a-github-agent/src/__main__.py:21-23]()

---

# Page: A2A Agent Pattern

# A2A Agent Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/a2a-compliance-checker/src/agent.py](agents/a2a-compliance-checker/src/agent.py)
- [agents/a2a-compliance-checker/src/openai_agent_executor.py](agents/a2a-compliance-checker/src/openai_agent_executor.py)
- [agents/a2a-github-agent/src/openai_agent_executor.py](agents/a2a-github-agent/src/openai_agent_executor.py)
- [agents/a2a-translator/src/openai_agent_executor.py](agents/a2a-translator/src/openai_agent_executor.py)

</details>



The **A2A (Agent-to-Agent)** Agent Pattern is the standardized architectural blueprint used by all agents within the Nasiko ecosystem. It ensures that diverse agents—ranging from translators to compliance checkers—share a common interface for task execution, tool calling, and communication via the JSON-RPC based A2A protocol.

## Core Components

The pattern relies on a set of shared classes and abstractions that handle the lifecycle of a request, from initial receipt to LLM processing and final artifact generation.

### 1. Agent Definition (AgentCard and AgentSkill)
Every agent defines its identity and capabilities through an `AgentCard`. This metadata includes the agent's name, description, and the "skills" (tools) it exposes to the network.
*   **AgentCard**: The root configuration object.
*   **AgentSkill**: Defines specific functional capabilities that the agent can perform.

### 2. OpenAIAgentExecutor
The `OpenAIAgentExecutor` is the primary execution engine for LLM-based agents. It implements the `AgentExecutor` interface and manages the interaction loop with the LLM provider [agents/a2a-translator/src/openai_agent_executor.py:24-35]().

**Key Responsibilities:**
*   **Tool Schema Extraction**: Automatically generates OpenAI-compatible function schemas from Python methods using `_extract_function_schema` [agents/a2a-translator/src/openai_agent_executor.py:179-181]().
*   **ReAct Loop**: Manages the iterative process of sending prompts, receiving tool calls, executing those tools locally, and returning results to the LLM until a final answer is reached [agents/a2a-translator/src/openai_agent_executor.py:68-157]().
*   **Task Updates**: Communicates progress back to the system using a `TaskUpdater`, sending "working" status updates during tool execution [agents/a2a-translator/src/openai_agent_executor.py:142-147]().

### 3. LLM Provider Selection Logic
Agents are designed to be provider-agnostic, supporting both OpenAI and MiniMax. The selection logic typically resides in a helper function (often `_create_llm`) that checks environment variables [agents/a2a-compliance-checker/src/agent.py:19-28]().

| Environment Variable | Description | Default / Fallback |
| :--- | :--- | :--- |
| `MINIMAX_API_KEY` | If present and `OPENAI_API_KEY` is absent, switches to MiniMax | OpenAI |
| `MINIMAX_MODEL` | The specific MiniMax model to use | `MiniMax-M2.7` |
| `MINIMAX_BASE_URL` | API endpoint for MiniMax | `https://api.minimax.io/v1` |
| `OPENAI_API_KEY` | Standard OpenAI key | - |

**Sources:** [agents/a2a-compliance-checker/src/agent.py](), [agents/a2a-translator/src/openai_agent_executor.py](), [agents/a2a-github-agent/src/openai_agent_executor.py]()

## Data Flow and Architecture

The following diagrams illustrate how a request moves from the network into the agent's internal logic.

### Request Execution Pipeline
This diagram bridges the Natural Language request to the internal code entities that process it.

```mermaid
graph TD
    subgraph "A2A Agent Container"
        A["JSON-RPC Request"] --> B["A2AStarletteApplication"]
        B --> C["DefaultRequestHandler"]
        C --> D["InMemoryTaskStore"]
        C --> E["OpenAIAgentExecutor"]
        
        subgraph "Execution Loop (_process_request)"
            E --> F["AsyncOpenAI Client"]
            F --> G{Tool Call?}
            G -- "Yes" --> H["Tool Instance (e.g., GitHubTool)"]
            H --> I["TaskUpdater.update_status()"]
            I --> F
            G -- "No" --> J["TaskUpdater.complete()"]
        end
    end
    
    J --> K["JSON-RPC Response (Artifacts)"]
```
**Sources:** [agents/a2a-translator/src/openai_agent_executor.py:45-157](), [agents/a2a-compliance-checker/src/openai_agent_executor.py:44-153]()

### Entity Relationship Diagram
How code classes relate to the agent's configuration and execution state.

```mermaid
classDiagram
    class AgentCard {
        +str name
        +list skills
    }
    class OpenAIAgentExecutor {
        +AgentCard card
        +dict tools
        +AsyncOpenAI client
        +_process_request(message, context, task_updater)
        +_extract_function_schema(func)
    }
    class TaskUpdater {
        +update_status(state, message)
        +add_artifact(parts)
        +complete()
    }
    class RequestContext {
        +str session_id
        +str request_id
    }

    OpenAIAgentExecutor --> AgentCard : uses
    OpenAIAgentExecutor ..> TaskUpdater : updates
    OpenAIAgentExecutor ..> RequestContext : scoped by
```
**Sources:** [agents/a2a-translator/src/openai_agent_executor.py:7-16](), [agents/a2a-compliance-checker/src/openai_agent_executor.py:6-15]()

## Implementation Details

### Tool Execution Logic
When the LLM triggers a tool call, the `OpenAIAgentExecutor` performs the following steps:
1.  **Lookup**: It finds the tool in its `self.tools` dictionary [agents/a2a-translator/src/openai_agent_executor.py:105]().
2.  **Invocation**: It extracts the method from the tool instance and calls it with the arguments provided by the LLM [agents/a2a-translator/src/openai_agent_executor.py:108-110]().
3.  **Serialization**: It handles different return types, including Pydantic models (via `model_dump()`), dictionaries, or strings [agents/a2a-translator/src/openai_agent_executor.py:122-130]().
4.  **Feedback**: The result is appended to the message history with the `role: "tool"` and the specific `tool_call_id` [agents/a2a-translator/src/openai_agent_executor.py:133-139]().

### Error Handling
The executor wraps the API call in a try-except block. If an error occurs, it:
1.  Logs the error [agents/a2a-translator/src/openai_agent_executor.py:160]().
2.  Creates a `TextPart` containing the error message [agents/a2a-translator/src/openai_agent_executor.py:161-165]().
3.  Calls `task_updater.add_artifact()` and `task_updater.complete()` to gracefully terminate the request [agents/a2a-translator/src/openai_agent_executor.py:166-167]().

### Maximum Iterations
To prevent infinite loops or excessive API costs, the `OpenAIAgentExecutor` enforces a `max_iterations` limit (default: 10). If exceeded, it returns a failure message to the user [agents/a2a-translator/src/openai_agent_executor.py:65-177]().

**Sources:** [agents/a2a-translator/src/openai_agent_executor.py](), [agents/a2a-compliance-checker/src/openai_agent_executor.py](), [agents/a2a-github-agent/src/openai_agent_executor.py]()

---

# Page: Reference Agents: Translator, Compliance Checker, and GitHub Agent

# Reference Agents: Translator, Compliance Checker, and GitHub Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [agents/a2a-compliance-checker/src/models.py](agents/a2a-compliance-checker/src/models.py)
- [agents/a2a-compliance-checker/src/tools.py](agents/a2a-compliance-checker/src/tools.py)
- [agents/a2a-github-agent/src/__main__.py](agents/a2a-github-agent/src/__main__.py)
- [agents/a2a-github-agent/src/github_toolset.py](agents/a2a-github-agent/src/github_toolset.py)
- [agents/a2a-translator/src/__main__.py](agents/a2a-translator/src/__main__.py)
- [agents/a2a-translator/src/translator_toolset.py](agents/a2a-translator/src/translator_toolset.py)
- [app/api/handlers/agent_upload_handler.py](app/api/handlers/agent_upload_handler.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)

</details>



This page provides a detailed technical reference for the three built-in agents shipped with the Nasiko platform. These agents serve as reference implementations of the Agent-to-Agent (A2A) protocol, demonstrating how to integrate external toolsets, handle complex data extraction, and maintain state using the standard A2A execution pattern.

## Shared Architecture and Execution Flow

All reference agents follow a unified structural pattern using the `a2a` server framework. They utilize `OpenAIAgentExecutor` for the core LLM loop and `A2AStarletteApplication` to expose JSON-RPC 2.0 compliant endpoints [agents/a2a-translator/src/__main__.py:7-19](), [agents/a2a-translator/src/__main__.py:86-91]().

### Common Component Interaction

| Component | Responsibility |
| :--- | :--- |
| `AgentCard` | Metadata defining the agent's name, version, and `AgentSkill` list [agents/a2a-translator/src/__main__.py:59-68](). |
| `OpenAIAgentExecutor` | Orchestrates the ReAct loop, managing tool calls and LLM interactions [agents/a2a-translator/src/__main__.py:73-83](). |
| `DefaultRequestHandler` | Bridges the HTTP transport layer and the agent executor [agents/a2a-translator/src/__main__.py:85-87](). |
| `InMemoryTaskStore` | Provides transient storage for task states and artifacts [agents/a2a-translator/src/__main__.py:9](). |

### Agent-to-Code Mapping
The following diagram illustrates how natural language requests are mapped to specific code entities within the reference agents.

**Reference Agent Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Translate this URL to Spanish'"]
        ComplianceQuery["'Does this doc violate policy?'"]
        GithubQuery["'Show my recent commits'"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "Translator Agent"
            T_Executor["OpenAIAgentExecutor"]
            T_Toolset["TranslatorToolset"]
            T_Tool1["translate_text"]
            T_Tool2["translate_url"]
        end

        subgraph "Compliance Agent"
            C_Executor["OpenAIAgentExecutor"]
            C_Tool["extract_web_text"]
        end

        subgraph "GitHub Agent"
            G_Executor["OpenAIAgentExecutor"]
            G_Toolset["GitHubToolset"]
            G_Tool1["get_user_repositories"]
            G_Tool2["get_recent_commits"]
        end
    end

    UserRequest --> T_Executor
    T_Executor --> T_Toolset
    T_Toolset --> T_Tool1
    T_Toolset --> T_Tool2

    ComplianceQuery --> C_Executor
    C_Executor --> C_Tool

    GithubQuery --> G_Executor
    G_Executor --> G_Toolset
    G_Toolset --> G_Tool1
    G_Toolset --> G_Tool2
```
Sources: [agents/a2a-translator/src/__main__.py:45-83](), [agents/a2a-compliance-checker/src/__main__.py:48-83](), [agents/a2a-github-agent/src/__main__.py:48-83]()

---

## 1. Translator Agent

The Translator Agent specializes in multi-language translation for both plain text and live web content. It features automated language detection and HTML parsing.

### Implementation Details
- **Provider Selection**: Supports both OpenAI and MiniMax. If `MINIMAX_API_KEY` is present without an OpenAI key, it defaults to `MiniMax-M2.7` [agents/a2a-translator/src/__main__.py:32-41]().
- **Toolset**: Implemented in `TranslatorToolset`, it uses the `requests` session for persistence and custom headers to mimic browser behavior [agents/a2a-translator/src/translator_toolset.py:82-91]().

### Key Functions
- `_translate_with_google`: Directly interfaces with the Google Translate `gtx` endpoint using the `single` API [agents/a2a-translator/src/translator_toolset.py:93-112]().
- `_extract_text_from_url`: Uses `BeautifulSoup` to strip `<script>` and `<style>` tags before extracting body text [agents/a2a-translator/src/translator_toolset.py:131-165]().
- `_detect_language`: Utilizes the `langdetect` library with a fixed seed for consistent results [agents/a2a-translator/src/translator_toolset.py:7-10](), [agents/a2a-translator/src/translator_toolset.py:176-189]().

Sources: [agents/a2a-translator/src/__main__.py:1-97](), [agents/a2a-translator/src/translator_toolset.py:1-230]()

---

## 2. Compliance Checker Agent

The Compliance Checker Agent is designed to analyze documents and web pages for regulatory or policy violations.

### Technical Stack
- **Web Scraping**: Uses a dedicated `@tool` named `extract_web_text` [agents/a2a-compliance-checker/src/tools.py:11-12]().
- **Context Management**: The scraper limits output to the first 10,000 characters to prevent LLM context window overflow [agents/a2a-compliance-checker/src/tools.py:41]().
- **Storage**: Unlike the other reference agents, the Compliance Checker is configured to use a MongoDB backend for agent data, initialized via `create_agent(mongo_url, db_name)` [agents/a2a-compliance-checker/src/__main__.py:74]().

### Data Flow for Compliance Analysis
```mermaid
sequenceDiagram
    participant U as User
    participant CC as Compliance Agent
    participant W as Web/Document
    participant LLM as GPT-4o / MiniMax

    U->>CC: "Check compliance of nasiko.com/policy"
    CC->>W: extract_web_text(url)
    W-->>CC: Cleaned Text (max 10k chars)
    CC->>LLM: System Prompt + Policy Context + Cleaned Text
    LLM-->>CC: Analysis Result (Violations/Compliant)
    CC->>U: A2A Artifact (JSON-RPC Result)
```
Sources: [agents/a2a-compliance-checker/src/tools.py:11-44](), [agents/a2a-compliance-checker/src/__main__.py:48-83]()

---

## 3. GitHub Agent

The GitHub Agent provides an interface to query repository metadata, commit history, and project activity.

### Implementation Details
- **Authentication**: Uses `PyGithub`. It looks for a `GITHUB_TOKEN` environment variable. If missing, it falls back to unauthenticated access with lower rate limits [agents/a2a-github-agent/src/github_toolset.py:69-82]().
- **Observability**: This agent explicitly initializes OpenTelemetry tracing via `bootstrap_tracing(project_name="a2a-github-agent")` at the entry point [agents/a2a-github-agent/src/__main__.py:21-23]().

### Key Tools in `GitHubToolset`
- `get_user_repositories`: Retrieves repos updated within a specific timeframe (default 30 days), sorted by most recently updated [agents/a2a-github-agent/src/github_toolset.py:84-128]().
- `get_recent_commits`: Fetches commits for a specific `owner/repo` within a lookback period (default 7 days) [agents/a2a-github-agent/src/github_toolset.py:158-184]().
- `search_repositories`: Enables searching for popular repositories based on custom queries [agents/a2a-github-agent/src/github_toolset.py:213-215]().

Sources: [agents/a2a-github-agent/src/__main__.py:1-99](), [agents/a2a-github-agent/src/github_toolset.py:63-215]()

---

## Observability and Tracing

All reference agents are compatible with the Nasiko observability stack. When deployed, the `bootstrap_tracing` utility [app/utils/observability/tracing_utils.py:19]() is used to:
1.  **Register Phoenix**: Connects to the Arize Phoenix collector [app/utils/observability/tracing_utils.py:53-55]().
2.  **Inject Span Processors**: Adds `ContextSessionIdProcessor` to ensure the `session_id` from the A2A JSON-RPC request is attached to every LLM span [app/utils/observability/tracing_utils.py:56](), [app/utils/observability/tracing_utils.py:170-173]().
3.  **Auto-instrumentation**: Dynamically loads instrumentors based on the framework (e.g., `OpenAIInstrumentor`) [app/utils/observability/tracing_utils.py:100-134]().

Sources: [app/utils/observability/tracing_utils.py:1-198]()

---

# Page: Webhook Agent Template

# Webhook Agent Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/utils/templates/a2a-webhook-agent/src/__main__.py](app/utils/templates/a2a-webhook-agent/src/__main__.py)
- [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py](app/utils/templates/a2a-webhook-agent/src/webhook_agent.py)
- [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py](app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py)

</details>



The Webhook Agent Template (`a2a-webhook-agent`) is a specialized scaffolding designed to create agents that act as proxies for external HTTP-based services. Instead of processing natural language locally using an LLM, this agent forwards incoming A2A messages to a configured `WEBHOOK_URL`, processes the response (including support for n8n-style streams), and returns the result to the Nasiko Router.

## Architecture and Data Flow

The template follows the standard A2A agent pattern but replaces the typical `OpenAIAgentExecutor` with a `WebhookAgentExecutor`. This executor does not use a tool-calling loop; it performs a direct HTTP request to an external endpoint.

### System to Code Entity Mapping

The following diagram illustrates how the logical webhook proxy components map to specific classes and functions in the template.

**Webhook Agent Entity Map**
```mermaid
graph TD
    subgraph "A2A Server Layer"
        A["A2AStarletteApplication"] --> B["DefaultRequestHandler"]
        B --> C["InMemoryTaskStore"]
    end

    subgraph "Webhook Implementation"
        B --> D["WebhookAgentExecutor"]
        D --> E["WebhookAgent"]
    end

    subgraph "External World"
        E -- "POST {sessionId, chatInput}" --> F["External Webhook (e.g., n8n)"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [app/utils/templates/a2a-webhook-agent/src/__main__.py:7-19](), [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:12-15]()

### Request Lifecycle

When a request arrives at the agent's endpoint:
1.  **Entry Point**: `main()` initializes the `AgentCard` and `AgentSkill` [app/utils/templates/a2a-webhook-agent/src/__main__.py:36-58]().
2.  **Execution**: The `A2AStarletteApplication` routes the request to `WebhookAgentExecutor.execute()` [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:66-71]().
3.  **Context Extraction**: The executor extracts text from the incoming `message.parts` and retrieves the `context_id` to use as a persistent `session_id` [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:81-89]().
4.  **Forwarding**: `WebhookAgent.send_message()` performs an asynchronous POST request to the configured URL [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:22-47]().
5.  **Response Handling**: The agent parses the response (JSON, text, or stream) and updates the task status via `TaskUpdater` [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:52-56]().

**Sources:** [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:31-91](), [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:22-51]()

## Key Components

### WebhookAgentExecutor
This class implements the `AgentExecutor` interface. Unlike LLM-based agents, it simplifies the execution logic by treating the external webhook as the sole "brain" of the agent.

*   **`execute()`**: Orchestrates the task lifecycle. It calls `updater.submit()` and `updater.start_work()` to signal the Nasiko platform that the request is being handled [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:76-78]().
*   **`_process_request()`**: Wraps the communication logic. It converts the webhook's return string into a `TextPart` artifact [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:52-55]().

**Sources:** [app/utils/templates/a2a-webhook-agent/src/webhook_agent_executor.py:19-97]()

### WebhookAgent
The `WebhookAgent` class manages the low-level HTTP communication using `httpx.AsyncClient`.

*   **Payload Structure**: It sends a JSON payload containing `sessionId` and `chatInput` [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:35]().
*   **Response Extraction**: It searches for content in a prioritized list of JSON fields: `output`, `message`, `response`, `text`, `result`, or `content` [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:93-100]().
*   **Stream Support**: It specifically detects and handles n8n streamed responses by identifying multiple JSON lines with `type` and `content` fields, accumulating them into a single string [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:121-182]().

**Sources:** [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:12-183]()

## Configuration

The agent is configured primarily through environment variables, which are loaded in the entry point.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `WEBHOOK_URL` | The external endpoint to forward messages to (Required). | N/A |
| `WEBHOOK_TIMEOUT` | Timeout in seconds for the HTTP request. | `120` |

**Sources:** [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:191-195](), [app/utils/templates/a2a-webhook-agent/src/__main__.py:32-34]()

## Implementation Detail: Stream Processing

The `WebhookAgent` includes logic to handle non-standard HTTP responses, particularly those generated by workflow engines like n8n that stream chunks of JSON.

**Stream Processing Logic**
```mermaid
graph TD
    A["Receive HTTP Response"] --> B{"Is Streamed?"}
    B -- "Yes (Multiple JSON lines)" --> C["_accumulate_streamed_content"]
    B -- "No" --> D{"Is Valid JSON?"}
    
    C --> E["Extract 'content' from 'item' types"]
    E --> F["Return Combined String"]
    
    D -- "Yes" --> G["Search fields: 'output', 'message', etc."]
    D -- "No" --> H["Return Raw Text"]
    
    G --> F
    H --> F
```
**Sources:** [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:69-85](), [app/utils/templates/a2a-webhook-agent/src/webhook_agent.py:121-139]()

---

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/auth/auth_manager.py](cli/auth/auth_manager.py)
- [cli/commands/registry.py](cli/commands/registry.py)
- [cli/commands/upload_agent.py](cli/commands/upload_agent.py)
- [cli/core/api_client.py](cli/core/api_client.py)

</details>



The Nasiko CLI is a unified command-line interface built with `Typer` that serves as the primary entry point for developers to interact with the Nasiko platform. It abstracts complex operations such as secure authentication, multi-cluster Kubernetes management, local stack orchestration via Docker Compose, and agent lifecycle management (upload, discovery, and observation).

### CLI Architecture Overview

The CLI is structured into several command groups, leveraging a shared `APIClient` [cli/core/api_client.py:22-25]() and `AuthManager` [cli/auth/auth_manager.py:44-45]() to ensure all interactions with the Nasiko Backend are secure and consistent.

| Component | Role | Key Code Entity |
| :--- | :--- | :--- |
| **Auth Manager** | Handles JWT storage in OS keyring or encrypted files. | `AuthManager` |
| **API Client** | Wraps `requests` with auto-token renewal and retry logic. | `APIClient` |
| **Registry Commands** | Interfaces with the Agent Registry for discovery. | `list_agents_command` |
| **Upload Commands** | Handles packaging and transmitting agent source code. | `upload_zip_command` |
| **Setup Commands** | Manages Infrastructure-as-Code (Terraform/Helm/Compose). | `nasiko setup` group |

#### Bridging CLI Commands to Backend Services
The following diagram illustrates how CLI commands map to specific backend logic and infrastructure components.

"CLI Command to Backend Mapping"
```mermaid
graph TD
    subgraph "CLI Space"
        A["nasiko login"] --> B["AuthManager"]
        C["nasiko upload"] --> D["APIClient.upload_file"]
        E["nasiko registry list"] --> F["APIClient.get"]
    end

    subgraph "Backend Space"
        B -- "POST /auth/users/login" --> G["nasiko-backend: AuthHandler"]
        D -- "POST /api/v1/agents/upload" --> H["nasiko-backend: AgentUploadHandler"]
        F -- "GET /api/v1/registry/agents" --> I["nasiko-backend: RegistryHandler"]
    end

    subgraph "Infrastructure"
        H -- "Push to" --> J["Redis Stream: deploy_agent"]
        J -- "Consume" --> K["Agent Orchestrator"]
    end
```
Sources: [cli/auth/auth_manager.py:199-203](), [cli/core/api_client.py:120-130](), [cli/commands/upload_agent.py:50-54](), [cli/commands/registry.py:27-31]()

---

## Authentication and Agent Management

The CLI provides a secure authentication flow that persists credentials using the system's native keyring (via `keyring` library) with an encrypted file fallback [cli/auth/auth_manager.py:11-20](). Once authenticated, users can perform agent-related operations directly from their terminal.

*   **Secure Login:** Uses `AuthManager.login` to exchange access keys for JWTs [cli/auth/auth_manager.py:199-211]().
*   **Agent Deployment:** Supports uploading agents from a `.zip` file [cli/commands/upload_agent.py:18-22]() or a local directory [cli/commands/upload_agent.py:92-96](). Directory uploads are automatically zipped into a temporary file before transmission [cli/commands/upload_agent.py:123-130]().
*   **Discovery:** The `registry` command group allows users to list all available agents [cli/commands/registry.py:23-25]() or view detailed `AgentCard` metadata for a specific agent [cli/commands/registry.py:66-72]().

For detailed information on token renewal, encryption logic, and specific upload flags, see **[Authentication and Agent Commands](#6.1)**.

Sources: [cli/auth/auth_manager.py:44-50](), [cli/commands/upload_agent.py:18-187](), [cli/commands/registry.py:23-113]()

---

## Infrastructure and Stack Control

The `nasiko setup` command group is responsible for the "Day 0" and "Day 1" operations of the platform. It manages both local development environments and production-grade Kubernetes clusters.

### Local Stack Management
The CLI interacts with Docker Compose to spin up the core Nasiko services (Gateway, Backend, Redis, MongoDB). It handles environment variable injection and network configuration to ensure agents can communicate with the platform.

### Cluster Management
For remote deployments, the CLI orchestrates:
*   **Terraform Execution:** Bootstrapping VPCs and Kubernetes clusters on AWS or DigitalOcean.
*   **Registry Setup:** Deploying and configuring a Harbor instance for private agent images.
*   **Helm Deployments:** Installing the Nasiko core applications into the cluster.

For details on bootstrapping clusters and managing the local Docker lifecycle, see **[Infrastructure Setup Commands](#6.2)**.

"CLI Infrastructure Flow"
```mermaid
graph LR
    subgraph "CLI Tooling"
        direction TB
        L["nasiko setup local"]
        R["nasiko setup cluster"]
    end

    subgraph "Local Environment"
        L -- "Exec" --> DC["Docker Compose"]
        DC -- "Start" --> CS["Core Services"]
    end

    subgraph "Cloud Environment"
        R -- "Invoke" --> TF["Terraform"]
        TF -- "Provision" --> K8S["K8S Cluster"]
        R -- "Deploy" --> H["Helm Charts"]
    end
```
Sources: [cli/setup/config.py:19-19](), [cli/core/settings.py:40-40]()

---

## Technical Reference

### Core CLI Entities

| Class/Function | File Path | Description |
| :--- | :--- | :--- |
| `AuthManager` | [cli/auth/auth_manager.py:44]() | Manages JWT tokens, encryption, and keyring interactions. |
| `APIClient` | [cli/core/api_client.py:22]() | Handles HTTP requests to the backend with auth headers. |
| `upload_zip_command` | [cli/commands/upload_agent.py:18]() | Main entry point for ZIP-based agent deployment. |
| `list_agents_command` | [cli/commands/registry.py:23]() | Fetches and formats the global agent registry list. |
| `get_cluster_api_url` | [cli/setup/config.py:41]() | Resolves the backend URL based on the active cluster context. |

Sources: [cli/auth/auth_manager.py:44-45](), [cli/core/api_client.py:22-25](), [cli/commands/upload_agent.py:18-18](), [cli/commands/registry.py:23-23](), [cli/setup/config.py:41-41]()

---

# Page: Authentication and Agent Commands

# Authentication and Agent Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/auth/auth_manager.py](cli/auth/auth_manager.py)
- [cli/commands/access.py](cli/commands/access.py)
- [cli/commands/chat_history.py](cli/commands/chat_history.py)
- [cli/commands/chat_send.py](cli/commands/chat_send.py)
- [cli/commands/github.py](cli/commands/github.py)
- [cli/commands/n8n.py](cli/commands/n8n.py)
- [cli/commands/observability.py](cli/commands/observability.py)
- [cli/commands/upload_agent.py](cli/commands/upload_agent.py)
- [cli/commands/user_management.py](cli/commands/user_management.py)

</details>



The Nasiko CLI provides a comprehensive interface for managing the lifecycle of agents, user authentication, and system observability. This page details the implementation of the secure authentication flow, the mechanisms for uploading agents from various sources, and the commands used for interacting with deployed agents and monitoring their performance.

## Authentication Flow

Authentication in the Nasiko CLI is managed by the `AuthManager` class. It implements a multi-layered security approach for storing JSON Web Tokens (JWT) and user credentials, utilizing the system's native keyring where available, with an encrypted file fallback.

### Secure Storage Mechanism
The `AuthManager` attempts to use the `keyring` library to store sensitive data in the OS-level credential store (e.g., Keychain on macOS, Credential Manager on Windows) [cli/auth/auth_manager.py:12-17](). If `keyring` is unavailable, it falls back to encrypted files (`token.enc` and `credentials.enc`) stored in the user's configuration directory [cli/auth/auth_manager.py:86-88]().

Encryption for the fallback files uses the `cryptography` library's `Fernet` (symmetric encryption). The encryption key is derived from system-specific information (username, node name, and OS) using PBKDF2 HMAC SHA-256 to ensure the data is only decryptable on the original machine [cli/auth/auth_manager.py:90-103]().

### JWT Management and Renewal
The CLI performs automatic token management to ensure a seamless user experience:
1.  **Login**: Users provide an `access_key` and `access_secret` via `nasiko login`. The CLI exchanges these for a JWT via the `/auth/users/login` endpoint [cli/auth/auth_manager.py:199-211]().
2.  **Auto-Renewal**: Before making API requests, the CLI checks if the token is nearing expiration. If so, it uses the stored credentials to silently re-authenticate and update the local token [cli/auth/auth_manager.py:255-274]().

### Authentication Data Flow
The following diagram illustrates the interaction between the CLI entities and the secure storage layers.

**Diagram: CLI Authentication Entity Map**
```mermaid
graph TD
    subgraph "CLI User Space"
        A["nasiko login"] --> B["AuthManager.login()"]
        C["nasiko upload"] --> D["get_api_client()"]
    end

    subgraph "Code Entity Space (cli/auth/auth_manager.py)"
        B --> E["_store_secure()"]
        D --> F["AuthManager.get_auth_headers()"]
        F --> G["_retrieve_secure()"]
    end

    subgraph "Secure Storage Layer"
        E --> H{"KEYRING_AVAILABLE?"}
        H -- "Yes" --> I["keyring.set_password()"]
        H -- "No" --> J["_encrypt_data()"]
        J --> K["token.enc / credentials.enc"]
        
        G --> L{"KEYRING_AVAILABLE?"}
        L -- "Yes" --> M["keyring.get_password()"]
        L -- "No" --> N["_decrypt_data()"]
        N --> K
    end

    subgraph "Remote Services"
        B -- "POST /auth/users/login" --> O["Auth Service"]
    end
```
Sources: [cli/auth/auth_manager.py:44-50](), [cli/auth/auth_manager.py:126-148](), [cli/auth/auth_manager.py:150-173](), [cli/auth/auth_manager.py:199-211]().

---

## Agent Upload Commands

The CLI supports two primary methods for deploying agents to the Nasiko platform: uploading a pre-packaged ZIP file or uploading a local directory. Both methods eventually target the `AGENT_UPLOAD` endpoint defined in `APIEndpoints` [cli/commands/upload_agent.py:51]().

### ZIP Upload (`upload-zip`)
The `upload_zip_command` validates the existence and format of the provided `.zip` file before transmitting it to the backend [cli/commands/upload_agent.py:18-36](). If an `agent_name` is not explicitly provided, the backend attempts to auto-detect it from the ZIP contents (typically via an `AgentCard.json`) [cli/commands/upload_agent.py:42]().

### Directory Upload (`upload-directory`)
The `upload_directory_command` simplifies development by allowing users to point to a local source folder.
1.  **Temporary Packaging**: The CLI creates a temporary ZIP file using `tempfile.NamedTemporaryFile` [cli/commands/upload_agent.py:116-117]().
2.  **Filtering**: It recursively gathers files but explicitly skips internal versioning subdirectories (e.g., `v1.0.2/`) created by the backend to avoid recursive upload bloat [cli/commands/upload_agent.py:122-129]().
3.  **Cleanup**: The temporary ZIP is unlinked immediately after the upload completes or fails [cli/commands/upload_agent.py:181-182]().

### Deployment Feedback
The upload response provides detailed status updates, including:
*   **Orchestration Trigger**: Whether the backend successfully started the Docker/Kubernetes build process [cli/commands/upload_agent.py:72-75]().
*   **Automatic Generation**: Confirmation if `AgentCard.json` or `capabilities.json` were automatically generated by the backend's LLM tools [cli/commands/upload_agent.py:67-70]().

**Diagram: Agent Upload Logic Flow**
```mermaid
graph TD
    "cli upload-directory" --> A["upload_directory_command()"]
    A --> B["tempfile.NamedTemporaryFile()"]
    B --> C["zipfile.ZipFile(W)"]
    C --> D["dir_path.rglob('*')"]
    D -- "Skip v*.* subdirs" --> E["zipf.write()"]
    E --> F["client.upload_file()"]
    F -- "POST /agents/upload" --> G["Nasiko Backend"]
    G --> H["AgentUploadHandler"]
    H --> I["AgentBuilder (Redis Stream)"]
```
Sources: [cli/commands/upload_agent.py:92-130](), [cli/commands/upload_agent.py:139-143]().

---

## Chat and Observability Commands

The CLI provides tools for interacting with agents via JSON-RPC and monitoring their execution through observability traces.

### Chat Interaction
The `send_message_command` facilitates direct communication with agents using the Nasiko JSON-RPC 2.0 protocol [cli/commands/chat_send.py:18-19]().
*   **Payload Construction**: It wraps the user message in a `message/send` method call, generating unique `messageId` and `context_id` (UUIDs) [cli/commands/chat_send.py:38-55]().
*   **Response Parsing**: The `display_agent_response` function prioritizes extracting text from the `artifacts` field of the response, falling back to the standard `message` parts if artifacts are absent [cli/commands/chat_send.py:111-143]().

### Session Management
Users can manage their interaction history through the `chat_history` command group:
*   **List Sessions**: Fetches a paginated list of previous chat sessions [cli/commands/chat_history.py:53-64]().
*   **Retrieve History**: Fetches the full message log for a specific `session_id` [cli/commands/chat_history.py:103-118]().

### Observability
The `sessions_command` in `observability.py` allows developers to inspect LLM execution traces.
*   **Filtering**: Supports filtering by `agent_id` and look-back period (days) [cli/commands/observability.py:112-125]().
*   **Metrics**: Displays aggregated statistics such as total tokens, duration (ms), and cost for each execution span [cli/commands/observability.py:37-80]().
*   **Detailed Traces**: The `session_details_command` provides a deep dive into specific spans, including input/output payloads and metadata [cli/commands/observability.py:219-230]().

| Command Category | Key Function | Endpoint Reference |
| :--- | :--- | :--- |
| **Chat** | `send_message_command` | Custom URL (Agent Gateway) |
| **History** | `list_sessions` | `CHAT_SESSION_LIST` |
| **Observability** | `sessions_command` | `OBSERVABILITY_SESSIONS` |
| **Registry** | `list_user_uploaded_agents_command` | `USER_UPLOAD_AGENTS` |

Sources: [cli/commands/chat_send.py:44-55](), [cli/commands/chat_history.py:64-65](), [cli/commands/observability.py:142-147](), [cli/commands/upload_agent.py:199-200]().

---

## Integration Commands

The CLI manages credentials and registration for external services like GitHub and n8n.

### GitHub Integration
The `login_command` initiates an OAuth flow by opening the backend's GitHub login URL in the user's browser [cli/commands/github.py:39-69](). The CLI then polls the `GITHUB_TOKEN` endpoint until the user completes the web-based authorization [cli/commands/github.py:98-113]().

### n8n Workflow Registration
Workflows from n8n can be registered as agents via the `register_workflow` command [cli/commands/n8n.py:16-21](). This sends the `workflow_id` to the backend, which creates a proxy agent capable of triggering the n8n workflow [cli/commands/n8n.py:30-36]().

Sources: [cli/commands/github.py:53-69](), [cli/commands/github.py:101-107](), [cli/commands/n8n.py:30-37]().

---

# Page: Infrastructure Setup Commands

# Infrastructure Setup Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/setup/app_setup.py](cli/setup/app_setup.py)
- [cli/setup/buildkit_setup.py](cli/setup/buildkit_setup.py)
- [cli/setup/config.py](cli/setup/config.py)
- [cli/setup/container_registry_setup.py](cli/setup/container_registry_setup.py)
- [cli/setup/harbor_setup.py](cli/setup/harbor_setup.py)
- [cli/setup/k8s_setup.py](cli/setup/k8s_setup.py)
- [cli/setup/setup.py](cli/setup/setup.py)
- [cli/setup/terraform_state.py](cli/setup/terraform_state.py)
- [cli/setup/utils.py](cli/setup/utils.py)

</details>



The `nasiko setup` command group provides a comprehensive suite of tools for bootstrapping and managing the Nasiko platform's infrastructure. This includes provisioning Kubernetes clusters on cloud providers (AWS/DigitalOcean) via Terraform, deploying container registries (Harbor or Cloud-native), configuring BuildKit for remote agent builds, and deploying the core Nasiko application stack using Helm and Kubernetes manifests.

## Infrastructure Architecture Overview

The setup process transitions the platform from a local development state to a production-ready Kubernetes environment. The CLI manages tool dependencies (Terraform, Helm, Kubectl, doctl) by downloading portable binaries to `~/.nasiko/bin` if they are not present in the system path [cli/setup/utils.py:13-26]().

### Component Interaction Diagram

This diagram maps the CLI command structure to the underlying infrastructure entities and code modules.

```mermaid
graph TD
    subgraph "Nasiko CLI [nasiko setup]"
        CMD_K8S["k8s (k8s_setup.py)"]
        CMD_REG["harbor / cloud-reg"]
        CMD_BK["buildkit (buildkit_setup.py)"]
        CMD_CORE["core (app_setup.py)"]
    end

    subgraph "Cloud / Infrastructure Space"
        TF["Terraform Engine"]
        K8S_CLUSTER["K8s Cluster (EKS/DOKS)"]
        REGISTRY["Container Registry (Harbor/ECR/DOCR)"]
        BK_POD["BuildKit Rootless Pod"]
        NASIKO_APPS["Nasiko Core Services (Helm)"]
    end

    CMD_K8S -- "invokes" --> TF
    TF -- "provisions" --> K8S_CLUSTER
    CMD_REG -- "deploys/configures" --> REGISTRY
    CMD_BK -- "applies manifests" --> BK_POD
    CMD_CORE -- "ManifestLoader" --> NASIKO_APPS

    style CMD_K8S stroke-width:2px
    style CMD_REG stroke-width:2px
    style CMD_BK stroke-width:2px
    style CMD_CORE stroke-width:2px
```
**Sources:** [cli/setup/setup.py:18-31](), [cli/setup/k8s_setup.py:33-36](), [cli/setup/app_setup.py:143-145]()

---

## 1. Kubernetes Cluster Management (`nasiko setup k8s`)

The `k8s` sub-command manages the lifecycle of Kubernetes clusters. It uses Terraform modules stored in the codebase to provision resources.

### State Management and Working Directories
To prevent state conflicts, the CLI creates a dedicated working directory for each cluster at `~/.nasiko/state/<provider>/<cluster-name>/` [cli/setup/terraform_state.py:11-14](). 
*   **Module Copying:** The `_copy_terraform_modules` function clones only the necessary `.tf` files into the working directory [cli/setup/terraform_state.py:90-118]().
*   **Backend Generation:** The `_generate_backend_config` function dynamically creates a `backend.tf` file. It supports `local`, `s3`, `gcs`, and `remote` (Terraform Cloud) backends based on environment variables [cli/setup/terraform_state.py:119-210]().

### Provisioning Flow
1.  **Preparation:** `_prepare_tf_vars` maps CLI arguments and environment variables (like `DIGITALOCEAN_ACCESS_TOKEN`) to `TF_VAR_` format [cli/setup/k8s_setup.py:157-210]().
2.  **Initialization:** Runs `terraform init`.
3.  **Application:** Runs `terraform apply` and streams output to the console [cli/setup/k8s_setup.py:48-125]().

**Sources:** [cli/setup/k8s_setup.py:217-260](), [cli/setup/terraform_state.py:36-87]()

---

## 2. Container Registry Setup

Nasiko supports two registry modes: self-hosted Harbor or cloud-native providers (AWS ECR / DigitalOcean DOCR).

### Harbor Deployment (`nasiko setup harbor`)
Deploys a full registry stack using Helm [cli/setup/harbor_setup.py:13-43]():
1.  **Ingress NGINX:** Provides the external entry point.
2.  **Cert-Manager:** Handles TLS certificates via Let's Encrypt [cli/setup/harbor_setup.py:150-181]().
3.  **Harbor:** The registry application itself.

### Cloud Registry Configuration (`nasiko setup cloud-reg`)
Automates the creation and authentication for cloud registries:
*   **AWS ECR:** Creates the repository and handles the 12-hour token expiration by deploying an `ecr-refresher` CronJob into the cluster [cli/setup/container_registry_setup.py:104-168](), [cli/setup/container_registry_setup.py:171-215]().
*   **DigitalOcean DOCR:** Authenticates via `doctl` and configures Kubernetes secrets [cli/setup/container_registry_setup.py:48-87]().

**Sources:** [cli/setup/harbor_setup.py:184-240](), [cli/setup/container_registry_setup.py:11-26]()

---

## 3. BuildKit Configuration (`nasiko setup buildkit`)

BuildKit is deployed as a rootless pod within the cluster to handle agent image builds. This is critical for the `K8sBuildWorker` logic.

### Manifest Application Logic
The `buildkit_setup.py` module loads YAML templates from the `k8s/charts/nasiko-platform/templates/infrastructure/buildkit` directory [cli/setup/buildkit_setup.py:22-58]().
1.  **Registry Secrets:** `create_registry_secret` generates a `kubernetes.io/dockerconfigjson` secret named `regcred` [cli/setup/buildkit_setup.py:89-115]().
2.  **Auth Injection:** `update_deployment_for_auth_method` modifies the deployment manifest to either use IAM roles (for EKS) or mount the `regcred` secret into `/home/user/.docker/config.json` [cli/setup/buildkit_setup.py:117-195]().

**Sources:** [cli/setup/buildkit_setup.py:202-250](), [cli/setup/app_setup.py:11-12]()

---

## 4. Core Application Deployment (`nasiko setup core`)

The `NasikoDeployer` class orchestrates the deployment of the main platform services (Backend, Web, Router, Gateway).

### Manifest Processing Pipeline
The `ManifestLoader` class implements a template injection system [cli/setup/app_setup.py:22-52]():
1.  **Variable Injection:** Replaces placeholders like `{{ REGISTRY_URL }}` in YAML files [cli/setup/app_setup.py:44-48]().
2.  **Environment Injection:** `inject_env_vars` merges platform secrets (OpenAI keys, Database URLs) into the Kubernetes `Deployment` spec [cli/setup/app_setup.py:54-77]().
3.  **Image Overrides:** `inject_image_override` allows using specific versions of the core images [cli/setup/app_setup.py:78-87]().

### Secret Management
The `SecretManager` creates two primary secrets [cli/setup/app_setup.py:89-141]():
*   `regcred`: For pulling images from the private registry.
*   `app-secrets`: Opaque secret containing sensitive configuration for the backend and router.

**Sources:** [cli/setup/app_setup.py:143-177](), [cli/setup/app_setup.py:178-201]()

---

## Data Flow: Setup to Runtime

This diagram illustrates how infrastructure configuration (defined during `nasiko setup`) flows into the live system components.

```mermaid
sequenceDiagram
    participant CLI as Nasiko CLI (setup.py)
    participant K8S as Kubernetes API
    participant SEC as K8s Secret (app-secrets)
    participant DEP as Deployment (nasiko-backend)

    CLI->>CLI: Load config from .nasiko-local.env
    CLI->>K8S: Create Namespace "nasiko"
    CLI->>SEC: Apply SecretManager.create_app_secrets()
    Note over SEC: Contains OPENAI_API_KEY, DB_URL
    CLI->>DEP: Apply ManifestLoader.load_yaml()
    Note over DEP: Injects SEC references into EnvVars
    K8S->>DEP: Start Pods
    DEP->>SEC: Mount EnvVars at Runtime
```
**Sources:** [cli/setup/app_setup.py:121-141](), [cli/setup/app_setup.py:31-52](), [cli/setup/config.py:58-93]()

## Configuration Management

The setup commands prioritize configuration sources in the following order [cli/setup/config.py:9-12]():
1.  **CLI Arguments:** Explicit user input.
2.  **Environment Variables:** Including those loaded from `.env` or `.nasiko-local.env` [cli/setup/config.py:95-102]().
3.  **Built-in Defaults:** e.g., `DEFAULT_PUBLIC_REGISTRY_USER = "akhilfolium"` [cli/setup/config.py:52]().

**Sources:** [cli/setup/config.py:105-167](), [cli/setup/config.py:170-184]()

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [app/utils/observability/config.py](app/utils/observability/config.py)
- [app/utils/observability/injector.py](app/utils/observability/injector.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [orchestrator/instrumentation_injector.py](orchestrator/instrumentation_injector.py)

</details>



Nasiko provides an end-to-end observability stack designed to monitor LLM interactions, trace agent execution paths, and debug local model performance. The system leverages **Arize Phoenix** for OpenTelemetry-compatible tracing and provides automated instrumentation injection for agents during the deployment pipeline.

### High-Level Architecture

The observability flow starts at the agent level, where OpenTelemetry spans are generated and enriched with session metadata. These spans are exported via OTLP to a central Phoenix collector.

#### Observability Data Flow
```mermaid
graph TD
    subgraph "Agent Container"
        A["Agent Application"] -- "instruments" --> B["OpenTelemetry SDK"]
        B -- "ContextVar" --> C["ContextSessionIdProcessor"]
        D["_JsonRpcSessionMiddleware"] -- "extracts ID" --> C
    end

    subgraph "Observability Infrastructure"
        E["Arize Phoenix Collector"]
        F["Phoenix UI (Port 6006)"]
    end

    subgraph "Local Inference"
        G["Ollama Service"]
    end

    B -- "OTLP/HTTP Traces" --> E
    E --> F
    A -- "Inference Request" --> G
```
Sources: [app/utils/observability/tracing_utils.py:15-17](), [app/utils/observability/tracing_utils.py:53-59](), [app/utils/observability/tracing_utils.py:170-174]()

---

### Tracing Utilities and Instrumentation Injection

Nasiko automates the inclusion of observability tools so that agent developers do not need to manually configure OpenTelemetry. The `TracingInjector` class is responsible for modifying agent source code and Dockerfiles at build time to include the `bootstrap_tracing` utility.

Key features include:
- **Automatic Instrumentation**: Supports multiple frameworks including LangChain, CrewAI, AutoGen, and PydanticAI by dynamically loading appropriate instrumentors [app/utils/observability/tracing_utils.py:99-134]().
- **Session Propagation**: Uses `ContextVar` and a custom `SpanProcessor` to ensure that JSON-RPC session IDs are attached to every LLM span, allowing developers to trace a specific user request through complex agent logic [app/utils/observability/tracing_utils.py:170-174]().
- **AST Injection**: The `TracingInjector` uses Python's Abstract Syntax Tree (AST) to safely insert initialization code into the agent's entry point file (e.g., `main.py` or `__main__.py`) [app/utils/observability/injector.py:126-172]().

For details, see [Tracing Utilities and Instrumentation Injection](#7.1).

Sources: [app/utils/observability/tracing_utils.py:19-73](), [app/utils/observability/injector.py:13-60](), [app/utils/observability/config.py:27-37]()

---

### Ollama Local Model Integration

For environments requiring local inference or cost-saving during development, Nasiko integrates with **Ollama**. This integration is treated as a first-class citizen within the observability and routing stack.

- **Service Connectivity**: Ollama runs as a dedicated service within the Docker Compose stack, attached to the `agents-net` network to allow direct communication from agents [app/utils/observability/config.py:9-14]().
- **Router Integration**: The Router Service can be configured via `OLLAMA_SERVER` to direct specific requests to local models, which are then traced via the same Phoenix pipeline used for cloud providers like OpenAI or MiniMax.
- **Model Support**: Agents can fall back to local models if API keys for cloud providers are missing, using the `base_url` and `model` environment variables [agents/a2a-compliance-checker/src/__main__.py:35-46]().

For details, see [Ollama Local Model Integration](#7.2).

Sources: [agents/a2a-compliance-checker/src/__main__.py:35-46](), [app/utils/observability/config.py:9-14]()

---

### Observability Components in Code

The following diagram bridges the logical observability concepts to the specific classes and files implementing them.

#### Code Entity Mapping
```mermaid
classDiagram
    class TracingInjector {
        +inject_into_agent()
        -_inject_tracing_code()
        -_update_requirements()
    }
    class bootstrap_tracing {
        +project_name
        +instrumentors
        +framework
    }
    class ContextSessionIdProcessor {
        +on_start(span)
    }
    class ObservabilityConfig {
        +get_phoenix_endpoint()
        +is_tracing_enabled()
    }

    TracingInjector ..> bootstrap_tracing : "Injects call into main.py"
    bootstrap_tracing --> ContextSessionIdProcessor : "Adds to Provider"
    TracingInjector --> ObservabilityConfig : "Reads settings"
    bootstrap_tracing ..> OTLPSpanExporter : "Exports to Phoenix"
```
Sources: [app/utils/observability/injector.py:13-20](), [app/utils/observability/tracing_utils.py:19-24](), [app/utils/observability/tracing_utils.py:170-174](), [app/utils/observability/config.py:5-8]()

### Summary Table of Observability Settings

| Environment Variable | Description | Default |
| :--- | :--- | :--- |
| `TRACING_ENABLED` | Global toggle for OpenTelemetry tracing | `true` |
| `PHOENIX_COLLECTOR_ENDPOINT` | OTLP/HTTP endpoint for Arize Phoenix | `http://localhost:6006/v1/traces` |
| `OBSERVABILITY_INJECTION_ENABLED` | Whether to inject code during agent builds | `true` |
| `TRACING_PROJECT_PREFIX` | Prefix for project names in Phoenix UI | `""` |

Sources: [app/utils/observability/config.py:9-47]()

---

# Page: Tracing Utilities and Instrumentation Injection

# Tracing Utilities and Instrumentation Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [app/utils/observability/config.py](app/utils/observability/config.py)
- [app/utils/observability/injector.py](app/utils/observability/injector.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [orchestrator/instrumentation_injector.py](orchestrator/instrumentation_injector.py)

</details>



This page details the technical implementation of Nasiko's observability layer, focusing on how agents are automatically instrumented with OpenTelemetry (OTEL) and how traces are propagated across asynchronous boundaries using Arize Phoenix.

## 1. Tracing Initialization with `bootstrap_tracing`

The `bootstrap_tracing` function is the primary entry point for enabling observability within an agent. It initializes the OpenTelemetry SDK, registers span processors, and applies framework-specific instrumentors.

### Implementation and Data Flow
When called, `bootstrap_tracing` performs the following steps:
1.  **Environment Validation**: Checks the `TRACING_ENABLED` environment variable [app/utils/observability/tracing_utils.py:41-43]().
2.  **Provider Registration**: Uses `phoenix.otel.register` to initialize the global tracer provider with a specific `project_name` and `endpoint` [app/utils/observability/tracing_utils.py:53-55]().
3.  **Processor Attachment**: Adds a custom `ContextSessionIdProcessor` for session propagation and an `OTLPSpanExporter` for sending traces to the Phoenix collector [app/utils/observability/tracing_utils.py:56-59]().
4.  **Dynamic Instrumentation**: Detects the agent framework (e.g., LangChain, CrewAI, AutoGen) and imports corresponding instrumentors dynamically to avoid heavy dependency requirements in the base utility [app/utils/observability/tracing_utils.py:79-164]().

### Framework-to-Instrumentor Mapping
The utility maps supported frameworks to specific `openinference` instrumentors:

| Framework | Primary Instrumentors |
| :--- | :--- |
| `langchain` | `LangChainInstrumentor`, `OpenAIInstrumentor` |
| `crewai` | `CrewAIInstrumentor`, `OpenAIInstrumentor` |
| `llama-index` | `LlamaIndexInstrumentor`, `OpenAIInstrumentor` |
| `minimax` | `OpenAIInstrumentor` (via compatibility layer) |

**Sources:** [app/utils/observability/tracing_utils.py:19-77](), [app/utils/observability/tracing_utils.py:100-134]()

## 2. Session ID Propagation and Middleware

To maintain trace continuity across the asynchronous lifecycle of a JSON-RPC request, Nasiko uses a combination of `ContextVar` and custom OTEL `SpanProcessor` implementations.

### ContextSessionIdProcessor
This class implements the `SpanProcessor` interface. In `on_start`, it retrieves the `session_id` from a `ContextVar` named `session_id_ctx` and attaches it as a `session.id` attribute to every new span [app/utils/observability/tracing_utils.py:170-174]().

### _JsonRpcSessionMiddleware
This middleware is injected into the agent's web server (typically Uvicorn/Starlette). It performs the following:
1.  **Extraction**: It intercepts incoming HTTP requests and attempts to parse the JSON-RPC `id` or a `session_id` from the body [app/utils/observability/tracing_utils.py:198-200]().
2.  **Context Setting**: It sets the extracted ID into `session_id_ctx`, ensuring that all subsequent spans generated during that request's execution (including LLM calls) are tagged with the same session ID.

**Sources:** [app/utils/observability/tracing_utils.py:15-16](), [app/utils/observability/tracing_utils.py:170-184]()

## 3. Build-Time Instrumentation Injection

The `TracingInjector` class handles the automatic modification of agent source code and Dockerfiles during the deployment pipeline. This ensures that developers do not need to manually configure observability.

### Injection Logic (Natural Language to Code Entity Space)

The following diagram illustrates how the `TracingInjector` transforms raw agent code into instrumented code.

**Tracing Injection Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Detect Agent Framework"]
        B["Modify Entry Point"]
        C["Inject Dependencies"]
    end

    subgraph "Code Entity Space"
        A --> D["TracingInjector._get_agent_framework()"]
        D --> E["AgentCard.json"]
        B --> F["TracingInjector._inject_tracing_code()"]
        F --> G["ast.ImportFrom(utils.observability.tracing_utils)"]
        G --> H["ast.Call(bootstrap_tracing)"]
        C --> I["TracingInjector._update_requirements()"]
        I --> J["ObservabilityConfig.get_required_dependencies()"]
    end
```
**Sources:** [app/utils/observability/injector.py:13-60](), [app/utils/observability/injector.py:126-177](), [app/utils/observability/config.py:27-37]()

### Implementation Details
1.  **Module Copying**: The injector copies the `app/utils/observability` package into the agent's local `utils/` directory [app/utils/observability/injector.py:62-85]().
2.  **AST Modification**: It uses the `ast` module to parse the agent's main file (e.g., `__main__.py`). It identifies the last import statement and inserts `from utils.observability.tracing_utils import bootstrap_tracing` followed by a call to `bootstrap_tracing(project_name=...)` [app/utils/observability/injector.py:159-166]().
3.  **Dockerfile & Requirements**: It appends required packages (like `arize-phoenix` and `opentelemetry-sdk`) to `requirements.txt` [app/utils/observability/injector.py:186-187]().

**Sources:** [app/utils/observability/injector.py:90-124](), [app/utils/observability/config.py:5-48]()

## 4. Instrumentation Data Flow

The following diagram bridges the runtime components involved in tracing, from the initial request to the Phoenix collector.

**Runtime Tracing Data Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant M as _JsonRpcSessionMiddleware
    participant CV as session_id_ctx (ContextVar)
    participant P as ContextSessionIdProcessor
    participant LLM as LLM Instrumentor (OpenAI/LangChain)
    participant Ph as Phoenix Collector

    C->>M: POST / (JSON-RPC Request)
    M->>CV: set(session_id)
    M->>LLM: Execute Agent Logic
    LLM->>P: on_start(span)
    P->>CV: get()
    P->>LLM: set_attribute("session.id", sid)
    LLM->>Ph: Export Spans (OTLP/HTTP)
```

### Key Components Summary

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `bootstrap_tracing` | Global OTEL setup and framework instrumentation | [app/utils/observability/tracing_utils.py:19]() |
| `ContextSessionIdProcessor` | Attaches `session.id` to every OTEL span | [app/utils/observability/tracing_utils.py:170]() |
| `TracingInjector` | Build-time AST injection of tracing code | [app/utils/observability/injector.py:13]() |
| `ObservabilityConfig` | Centralized settings for endpoints and dependencies | [app/utils/observability/config.py:5]() |
| `InstrumentationInjector` | (Legacy/Alternative) Handles LangTrace injection | [orchestrator/instrumentation_injector.py:12]() |

**Sources:** [app/utils/observability/tracing_utils.py:1-200](), [app/utils/observability/injector.py:1-187](), [orchestrator/instrumentation_injector.py:12-152]()

---

# Page: Ollama Local Model Integration

# Ollama Local Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/router/src/config/settings.py](agent-gateway/router/src/config/settings.py)
- [agent-gateway/router/tests/test_minimax_provider.py](agent-gateway/router/tests/test_minimax_provider.py)
- [orchestrator/config.py](orchestrator/config.py)

</details>



Nasiko supports local LLM inference through integration with **Ollama**. This allows the platform to operate without external API dependencies for specific routing or agent tasks, providing a privacy-focused and cost-effective alternative to providers like OpenAI or MiniMax. The integration is achieved through a dedicated Docker Compose service, specialized network attachments, and configuration hooks within the Router Service.

## Infrastructure Setup

Ollama is deployed as a standalone containerized service within the Nasiko ecosystem. It is managed via a dedicated Docker Compose file located at `models/ollama/docker-compose.yml`, which is referenced by the orchestrator during the system bootstrap phase [orchestrator/config.py:55-55]().

### Network Topology

To ensure seamless communication between the local inference engine and the rest of the platform, Ollama is attached to the `agents-net` network [orchestrator/config.py:12-12](). This allows:
1.  **Router Service Access**: The Router can dispatch semantic routing queries to local models.
2.  **Agent Access**: Deployed agents can communicate directly with the Ollama API for task execution.

The following diagram illustrates the connectivity between the Ollama service and the core Nasiko components.

**Ollama Connectivity Architecture**

```mermaid
graph TD
    subgraph "External Space"
        User["User Request"]
    end

    subgraph "Infrastructure Layer (Docker)"
        subgraph "agents-net (Network)"
            Router["Router Service"]
            Ollama["Ollama Container"]
            AgentA["A2A Agent A"]
            AgentB["A2A Agent B"]
        end
    end

    User --> Router
    Router -- "OLLAMA_SERVER (HTTP)" --> Ollama
    AgentA -- "Local Inference" --> Ollama
    AgentB -- "Local Inference" --> Ollama
```
Sources: [orchestrator/config.py:12-12](), [agent-gateway/router/src/config/settings.py:23-23]()

## Router Service Integration

The Router Service uses Ollama to perform semantic analysis and agent selection when configured to do so. The integration is governed by the `RouterConfig` class, which manages the connection string and provider settings.

### Configuration Parameters

The `RouterConfig` class defines the following key attributes for Ollama integration:
*   `OLLAMA_SERVER`: The endpoint URL for the Ollama API, defaulting to `http://ollama:11434` [agent-gateway/router/src/config/settings.py:23-23]().
*   `ROUTER_LLM_PROVIDER`: While the router defaults to `openai`, it can be configured to route via local providers [agent-gateway/router/src/config/settings.py:27-27]().

### Data Flow: Routing to Local Models

When a request enters the `Router Service`, the `RoutingEngine` determines which provider to use. If the system is configured for local inference, the engine constructs a request to the `OLLAMA_SERVER` endpoint.

**Router-to-Ollama Implementation Flow**

```mermaid
sequenceDiagram
    participant R as RouterConfig [settings.py]
    participant RE as RoutingEngine
    participant O as Ollama API [port 11434]

    Note over R, O: Initialization
    RE ->> R: Fetch OLLAMA_SERVER setting
    
    Note over RE, O: Request Execution
    RE ->> O: POST /api/generate (or /api/chat)
    O -->> RE: JSON Response (Model Decision)
    RE ->> RE: Parse Agent Selection
```
Sources: [agent-gateway/router/src/config/settings.py:23-27](), [agent-gateway/router/tests/test_minimax_provider.py:60-65]()

## Orchestration and Startup

The `orchestrator` manages the lifecycle of the Ollama service. Because LLM models often require significant time to load into memory or for the engine to initialize, the system implements a specific startup delay.

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `OLLAMA_COMPOSE_FILE` | `models/ollama/docker-compose.yml` | Path to the service definition [orchestrator/config.py:55-55](). |
| `OLLAMA_STARTUP_DELAY` | 15 seconds | Time the orchestrator waits for Ollama to be ready before starting dependent services [orchestrator/config.py:45-45](). |
| `AGENTS_NETWORK` | `agents-net` | The shared network for local model inference [orchestrator/config.py:12-12](). |

Sources: [orchestrator/config.py:12-55]()

## Comparison with Cloud Providers

The Router Service is designed to be provider-agnostic. While Ollama provides local inference, the `RouterConfig` also supports `openai`, `openrouter`, and `minimax` [agent-gateway/router/src/config/settings.py:25-28](). 

The integration logic for MiniMax, for example, requires specific handling for `base_url` and `temperature` (which must be non-zero), as seen in the test suite [agent-gateway/router/tests/test_minimax_provider.py:75-81](), [agent-gateway/router/tests/test_minimax_provider.py:125-136](). In contrast, the Ollama integration relies on the `OLLAMA_SERVER` environment variable to bridge the local Docker network gap.

Sources: [agent-gateway/router/src/config/settings.py:19-28](), [agent-gateway/router/tests/test_minimax_provider.py:75-136]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/router/tests/maf_tests.py](agent-gateway/router/tests/maf_tests.py)
- [agent-gateway/router/tests/router_quality_tests.py](agent-gateway/router/tests/router_quality_tests.py)
- [agent-gateway/router/tests/semantic_search_exps.py](agent-gateway/router/tests/semantic_search_exps.py)
- [pyproject.toml](pyproject.toml)

</details>



This section provides an overview of the Nasiko platform's testing strategy and the automated CI/CD pipelines that ensure code quality, type safety, and routing accuracy. The testing framework spans from standard linting and static analysis to complex experiments evaluating the `RoutingEngine`'s ability to select the correct agent for a given natural language query.

### CI Pipeline and Static Analysis

The Nasiko codebase employs a strict CI pipeline to maintain a consistent code style and prevent type-related runtime errors. The pipeline is configured to use `black` for formatting and `mypy` for static type checking. Dependency management is handled via `uv`, with configurations defined in `pyproject.toml` [pyproject.toml:1-81]().

Key components of the CI check include:
*   **Formatting**: Enforced by `black` version 26.3.1 [pyproject.toml:74]().
*   **Type Checking**: Managed by `mypy` to validate type hints across the services [pyproject.toml:76]().
*   **Environment**: Dependencies are isolated using `uv.lock` to ensure reproducible builds across local and CI environments.

For details on running these checks locally and the specific GitHub Actions configuration, see [CI Pipeline](#8.1).

### Router Quality and Semantic Search

A significant portion of the testing effort is dedicated to the **Router Service**. Because the `RoutingEngine` [agent-gateway/router/src/core/routing_engine.py:17-17]() relies on a two-stage pipeline (semantic search via `FAISS` followed by LLM decisioning), the team uses specialized test suites to measure selection accuracy.

These tests utilize large datasets of "Agent Cards" and "Query-Response Pairs" to simulate real-world usage. The evaluation scripts, such as `router_quality_tests.py`, iterate through various registry sizes to determine how scaling the number of available agents affects routing precision [agent-gateway/router/tests/router_quality_tests.py:31-49]().

### Semantic Search and MAF Experiments

Beyond basic accuracy, the platform undergoes experiments to optimize the retrieval phase of routing:
*   **Semantic Search Experiments**: Contained in `semantic_search_exps.py`, these tests evaluate different embedding models and `FAISS` configurations [agent-gateway/router/tests/semantic_search_exps.py:12-14]().
*   **Multi-Agent Framework (MAF) Tests**: Located in `maf_tests.py`, these experiments focus on complex scenarios where multiple agents might need to collaborate or where the router must distinguish between highly similar specialized agents [agent-gateway/router/tests/maf_tests.py:21-23]().

For details on the evaluation metrics, dataset structures, and MiniMax provider integration tests, see [Router Tests and Quality Evaluation](#8.2).

### Testing Infrastructure Overview

The following diagram illustrates how the testing scripts bridge the gap between the high-level routing logic and the underlying data entities.

**Router Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Query (test_cases.json)"]
        B["Agent Descriptions (AgentCard.json)"]
    end

    subgraph "Code Entity Space"
        C["RoutingEngine"]
        D["FAISS Vector Store"]
        E["OpenAIEmbeddings"]
    end

    subgraph "Test Execution"
        F["router_quality_tests.py"]
        G["semantic_search_exps.py"]
    end

    A --> F
    B --> E
    E --> D
    D --> C
    F --> C
    G --> D
    C --> H["Results (results.txt)"]
```
**Sources:** [agent-gateway/router/tests/router_quality_tests.py:15-26](), [agent-gateway/router/tests/semantic_search_exps.py:12-18]()

### CI/CD Component Mapping

This diagram maps the CI tools to the project configuration and the resulting build artifacts.

**CI/CD Pipeline Mapping**
```mermaid
graph LR
    subgraph "Configuration"
        A["pyproject.toml"]
        B["uv.lock"]
    end

    subgraph "Quality Gates"
        C["black (v26.3.1)"]
        D["mypy"]
        E["ruff"]
    end

    subgraph "Artifacts"
        F["Docker Images"]
        G["nasiko CLI Binary"]
    end

    A -- "dev-dependencies" --> C
    A -- "dev-dependencies" --> D
    A -- "dev-dependencies" --> E
    B -- "Environment Lock" --> F
    F --> G
```
**Sources:** [pyproject.toml:71-77](), [pyproject.toml:79-81]()

**Sources:**
*   [pyproject.toml:1-81]()
*   [agent-gateway/router/tests/maf_tests.py:1-26]()
*   [agent-gateway/router/tests/router_quality_tests.py:1-49]()
*   [agent-gateway/router/tests/semantic_search_exps.py:1-36]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/a2a-compliance-checker/src/models.py](agents/a2a-compliance-checker/src/models.py)
- [agents/a2a-compliance-checker/src/tools.py](agents/a2a-compliance-checker/src/tools.py)
- [agents/a2a-translator/src/translator_toolset.py](agents/a2a-translator/src/translator_toolset.py)
- [app/api/handlers/agent_upload_handler.py](app/api/handlers/agent_upload_handler.py)
- [pyproject.toml](pyproject.toml)

</details>



The Nasiko platform utilizes GitHub Actions to ensure code quality through automated linting and static type analysis. This pipeline validates every push and pull request to the `main` branch, enforcing consistency across the microservices and agent implementations.

## Pipeline Overview

The CI workflow is defined in `.github/workflows/ci.yml` and consists of two primary jobs: `lint` and `typecheck`. Both jobs run on `ubuntu-latest` using Python 3.12 [ .github/workflows/ci.yml:9-28 ]().

### CI Workflow Architecture

The following diagram illustrates the flow of the CI pipeline from code submission to validation completion.

**CI Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "GitHub Actions Runner"
        A["push / pr to main"] --> B["checkout@v4"]
        B --> C["setup-python@v5 (3.12)"]
        C --> D["Install Dependencies"]
        
        subgraph "Job: lint"
            D --> E["black --check ."]
            E --> F{Formatting OK?}
        end
        
        subgraph "Job: typecheck"
            D --> G["mypy . --ignore-missing-imports"]
            G --> H{Types OK?}
        end
        
        F -- "Yes" --> I["Job Success"]
        F -- "No" --> J["Job Failure"]
        H -- "Yes" --> K["Job Success"]
        H -- "No" --> L["Job Failure"]
    end
```
Sources: [ .github/workflows/ci.yml:1-33 ]()

---

## Code Quality Tools

### 1. Linting with Black
Nasiko enforces a strict coding style using `black==26.3.1` [ .github/workflows/ci.yml:18 ](). The configuration is locked to Python 3.12 targets to ensure compatibility with modern syntax used in the backend and orchestrator [ pyproject.toml:79-81 ]().

*   **Command**: `black --check .` [ .github/workflows/ci.yml:20 ]()
*   **Purpose**: Ensures all Python files adhere to the PEP 8 standard without making changes to the source code during the CI run.

### 2. Type Checking with Mypy
The project uses `mypy` for static type checking to catch potential runtime errors related to data structures and API responses [ .github/workflows/ci.yml:31-32 ]().

*   **Command**: `mypy . --ignore-missing-imports || true` [ .github/workflows/ci.yml:32 ]()
*   **Configuration**: The pipeline currently uses `--ignore-missing-imports` to handle third-party libraries that lack type stubs (e.g., `motor`, `arize-phoenix`). 
*   **Note**: The current workflow includes `|| true` which allows the pipeline to continue even if type errors are found, serving as an advisory check while the codebase transitions to full type coverage [ .github/workflows/ci.yml:32 ]().

---

## Dependency Management

Nasiko manages dependencies using `pyproject.toml` and recommends the `uv` package manager for local development [ CONTRIBUTING.md:28-29 ]().

### Key Dependency Groups
*   **Core Dependencies**: Includes `fastapi`, `langchain`, `opentelemetry`, and `pydantic` [ pyproject.toml:7-69 ]().
*   **Dev Dependencies**: Includes `black==26.3.1`, `mypy>=1.0.0`, and `ruff` [ pyproject.toml:71-77 ]().

**Dependency-to-Code Association**
```mermaid
graph LR
    subgraph "pyproject.toml [Code Entity Space]"
        DEP_BLACK["black==26.3.1"]
        DEP_MYPY["mypy>=1.0.0"]
        DEP_FASTAPI["fastapi"]
        DEP_A2A["a2a>=0.44"]
    end

    subgraph "System Features [Natural Language Space]"
        FEAT_LINT["Linting Workflow"]
        FEAT_TYPE["Static Analysis"]
        FEAT_API["Backend API (FastAPI)"]
        FEAT_AGENT["Agent Communication (A2A)"]
    end

    DEP_BLACK -.-> FEAT_LINT
    DEP_MYPY -.-> FEAT_TYPE
    DEP_FASTAPI -.-> FEAT_API
    DEP_A2A -.-> FEAT_AGENT
```
Sources: [ pyproject.toml:7-77 ](), [ .github/workflows/ci.yml:18 ]()

---

## Local Development & Checks

Contributors are encouraged to run checks locally before pushing code.

### Running Checks Locally
To replicate the CI environment, developers should use `uv` or `pip` to install the project in editable mode [ CONTRIBUTING.md:28-32 ]().

| Task | Command |
| :--- | :--- |
| **Install** | `uv sync` or `pip install -e "."` |
| **Format** | `black .` |
| **Type Check** | `mypy . --ignore-missing-imports` |
| **Test** | `pytest` |

### Code Style Guidelines
The project adheres to the following standards:
*   **Python**: PEP 8 compliance via Black [ CONTRIBUTING.md:54 ]().
*   **Type Hints**: Required for public APIs and new logic [ CONTRIBUTING.md:55 ]().
*   **Docstrings**: Required for all public classes and methods [ CONTRIBUTING.md:56 ]().

**Entity Mapping: Handler to Style Requirements**
```mermaid
classDiagram
    class AgentUploadHandler {
        +upload_agent_directory()
        +upload_agent_zip()
        -_serialize_datetime_fields()
    }
    note for AgentUploadHandler "Must include: \n1. PEP 8 (Black)\n2. Type Annotations\n3. Docstrings"

    AgentUploadHandler --|> BaseHandler
```
Sources: [ app/api/handlers/agent_upload_handler.py:19-56 ](), [ CONTRIBUTING.md:52-56 ]()

Sources:
- [ .github/workflows/ci.yml:1-33 ]()
- [ pyproject.toml:1-81 ]()
- [ CONTRIBUTING.md:1-130 ]()
- [ app/api/handlers/agent_upload_handler.py:1-56 ]()

---

# Page: Router Tests and Quality Evaluation

# Router Tests and Quality Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/router/tests/maf_tests.py](agent-gateway/router/tests/maf_tests.py)
- [agent-gateway/router/tests/router_quality_tests.py](agent-gateway/router/tests/router_quality_tests.py)
- [agent-gateway/router/tests/semantic_search_exps.py](agent-gateway/router/tests/semantic_search_exps.py)
- [agent-gateway/router/tests/test_minimax_provider.py](agent-gateway/router/tests/test_minimax_provider.py)

</details>



This page details the testing infrastructure and quality evaluation suites for the Nasiko Router Service. These suites cover provider integration (MiniMax), routing accuracy via large-scale simulation, semantic search performance, and Multi-Agent Framework (MAF) scenarios.

## MiniMax Provider Integration Tests

The MiniMax provider integration is verified through unit tests that ensure correct configuration, model tiering, and specific API constraints (such as temperature requirements).

### Provider Configuration
The `TestRouterConfigMiniMax` class validates that `RouterConfig` correctly handles MiniMax-specific environment variables, including `MINIMAX_API_KEY` and `MINIMAX_BASE_URL` [agent-gateway/router/tests/test_minimax_provider.py:12-58](). It specifically checks that the base URL defaults to the global endpoint but can be overridden for regional endpoints (e.g., China) [agent-gateway/router/tests/test_minimax_provider.py:42-57]().

### LLM Creation Logic
Tests for `_create_llm` branching behavior ensure that:
*   **Temperature Constraints**: MiniMax requires `temperature > 0`. The tests verify that the router defaults to `1.0` for MiniMax while maintaining `0` for OpenAI [agent-gateway/router/tests/test_minimax_provider.py:125-136]().
*   **Model Fallbacks**: If no model is specified, the system falls back to `MiniMax-M2.7` [agent-gateway/router/tests/test_minimax_provider.py:137-142]().
*   **Base URL Injection**: Unlike OpenAI, MiniMax and OpenRouter configurations must explicitly include the `base_url` parameter [agent-gateway/router/tests/test_minimax_provider.py:94-124]().

### Model Tiers
The test suite maintains a list of valid MiniMax models, ensuring that the latest `M2.7` series (including highspeed variants) is prioritized over legacy `M2.5` models [agent-gateway/router/tests/test_minimax_provider.py:157-196]().

**Sources:**
*   [agent-gateway/router/tests/test_minimax_provider.py:1-205]()

---

## Routing Quality and Simulation

The routing quality tests evaluate the `RoutingEngine`'s ability to select the correct agent from a simulated registry of varying sizes.

### Data Flow for Quality Evaluation
The evaluation uses a two-stage pipeline:
1.  **Registry Sampling**: Registries are sampled across different size ranges (e.g., 2-35 agents, 36-70 agents) to test scalability [agent-gateway/router/tests/router_quality_tests.py:45-50]().
2.  **Semantic Search + LLM Decisioning**: The `RoutingEngine` performs a FAISS-based search to shortlist candidates, followed by an LLM call to pick the final agent [agent-gateway/router/tests/router_quality_tests.py:15-17]().

### Quality Evaluation Architecture
The following diagram bridges the test data files to the `RoutingEngine` entities.

**Diagram: Routing Quality Test Data to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        A["agent_card_*.json"] -- "Agent Descriptions" --> B["Agent Metadata"]
        C["query_response_pairs/"] -- "Ground Truth" --> D["Test Cases"]
        E["registries.json"] -- "Registry Simulation" --> F["Sampled Registries"]
    end

    subgraph "Code Entity Space (router/src/core/)"
        G["RoutingEngine"]
        H["FAISS Vector Store"]
        I["OpenAIEmbeddings"]
    end

    B --> G
    F --> G
    D --> G
    G --> H
    G --> I
```
**Sources:**
*   [agent-gateway/router/tests/router_quality_tests.py:17-50]()
*   [agent-gateway/router/tests/router_quality_tests.py:118-155]()

---

## Semantic Search Experiments

The `semantic_search_exps.py` suite focuses on the retrieval stage of the router. It tests how effectively the FAISS vector store identifies the target agent based on embeddings generated from `AgentCard` descriptions.

### Key Functions
*   `prepare_agent_card`: Concatenates the agent name, description, and skill set into a single string for embedding [agent-gateway/router/tests/semantic_search_exps.py:117-126]().
*   `build_vecstore_from_vecs`: Initializes a `FAISS` instance from pre-computed numpy embeddings (`agent_card_embeddings.npy`) and associated metadata [agent-gateway/router/tests/semantic_search_exps.py:128-150]().
*   `compute_agent_card_embeddings`: Uses `OpenAIEmbeddings` to transform the prepared text into vectors [agent-gateway/router/tests/semantic_search_exps.py:153-160]().

**Sources:**
*   [agent-gateway/router/tests/semantic_search_exps.py:1-160]()

---

## Multi-Agent Framework (MAF) Tests

The MAF tests simulate complex scenarios where multiple agents might be suitable, or where the router must handle "MAF ideas"—high-level task descriptions that require sophisticated agent selection.

### Test Execution Flow
The MAF test suite follows a structured lifecycle to ensure reproducibility using a fixed `RANDOM_SEED` [agent-gateway/router/tests/maf_tests.py:45]().

**Diagram: MAF Test Execution Pipeline**
```mermaid
sequenceDiagram
    participant T as MAF Test Suite
    participant R as RoutingEngine
    participant F as FAISS Store
    participant L as LLM Provider

    T->>T: load_agent_cards()
    T->>T: load_maf_test_queries()
    T->>R: route(query, registry)
    R->>F: similarity_search(query_vec)
    F-->>R: shortlist (top_k)
    R->>L: decide_agent(shortlist, query)
    L-->>R: selected_agent_id
    R-->>T: RoutingResult
    T->>T: log_results(RESULTS_FILE)
```

### Data Directories
The MAF suite utilizes specific data paths to isolate complex test cases from standard unit tests:
*   `router/data/maf_agent_cards`: Specialized agent cards for multi-agent scenarios [agent-gateway/router/tests/maf_tests.py:21]().
*   `router/data/maf_ideas`: High-level task descriptions [agent-gateway/router/tests/maf_tests.py:22]().
*   `router/data/maf_test_queries`: Queries designed to challenge agent selection logic [agent-gateway/router/tests/maf_tests.py:23]().

**Sources:**
*   [agent-gateway/router/tests/maf_tests.py:1-150]()
*   [agent-gateway/router/tests/maf_tests.py:188-202]()

---

## Test Infrastructure Summary

| Test Suite | Focus Area | Key Code Entities |
| :--- | :--- | :--- |
| **MiniMax Provider** | API Compatibility | `RouterConfig`, `_create_llm` |
| **Router Quality** | Selection Accuracy | `RoutingEngine`, `select_registries_by_size_ranges` |
| **Semantic Search** | Vector Retrieval | `FAISS`, `OpenAIEmbeddings`, `prepare_agent_card` |
| **MAF Tests** | Multi-Agent Logic | `load_maf_test_queries`, `RoutingEngine` |

**Sources:**
*   [agent-gateway/router/tests/test_minimax_provider.py:12-60]()
*   [agent-gateway/router/tests/router_quality_tests.py:179-207]()
*   [agent-gateway/router/tests/semantic_search_exps.py:128-144]()
*   [agent-gateway/router/tests/maf_tests.py:188-202]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nasiko-local.env.example](.nasiko-local.env.example)
- [README.md](README.md)
- [agent-gateway/registry/registry.py](agent-gateway/registry/registry.py)
- [agent-gateway/router/src/core/routing_engine.py](agent-gateway/router/src/core/routing_engine.py)
- [agent-gateway/router/tests/test_minimax_provider.py](agent-gateway/router/tests/test_minimax_provider.py)
- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [app/utils/agentcard_generator/agent.py](app/utils/agentcard_generator/agent.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [docker-compose.local.yml](docker-compose.local.yml)
- [orchestrator/agent_builder.py](orchestrator/agent_builder.py)
- [orchestrator/redis_stream_listener.py](orchestrator/redis_stream_listener.py)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive reference for codebase-specific terminology, domain concepts, and architectural components within the Nasiko platform. It serves as a technical bridge for onboarding engineers to understand the relationship between system concepts and their underlying code entities.

## Core System Concepts

### Agent (A2A Agent)
In Nasiko, an **Agent** is a microservice that adheres to the **A2A (Agent-to-Agent)** protocol. Every agent must expose a specific set of JSON-RPC endpoints and define its capabilities via an `AgentCard`. Agents are containerized and dynamically managed by the platform.

*   **Implementation:** Agents are typically built using the `a2a-server` library [uv.lock:40-41]().
*   **Data Model:** The `AgentCard` defines the agent's name, version, and skills [agents/a2a-compliance-checker/src/__main__.py:62-71]().
*   **Discovery:** Agents are discovered by the `kong-service-registry` and made accessible via the Kong Gateway [agent-gateway/registry/registry.py:207-219]().

### AgentCard
A structured JSON metadata file (or Python object) that describes an agent's identity and capabilities. It is the primary data source for the **Router Service** to determine which agent can handle a specific user query.

*   **Key Fields:** `name`, `description`, `capabilities` (e.g., streaming), and `skills` (a list of `AgentSkill` objects) [agents/a2a-compliance-checker/src/__main__.py:48-71]().
*   **Generation:** The `AgentCardGeneratorAgent` uses LLMs and AST parsing to automatically generate these files from raw agent source code [app/utils/agentcard_generator/agent.py:23-28]().

### Routing Engine
The intelligence component responsible for mapping a natural language user query to the most relevant agent(s). It employs a two-stage pipeline: semantic search followed by LLM-based reasoning.

*   **Stage 1 (Semantic Search):** Uses FAISS and `OpenAIEmbeddings` to shortlist agents based on `AgentCard` descriptions [agent-gateway/router/src/core/routing_engine.py:194-200]().
*   **Stage 2 (LLM Decision):** A `ChatOpenAI` instance (or other provider) analyzes the shortlist and conversation history to make a final selection [agent-gateway/router/src/core/routing_engine.py:112-116]().

## Architectural Components

### Intelligence Space to Code Entity Mapping
The following diagram bridges the abstract "Intelligence" concepts to the specific Python classes and services that implement them.

**Title: Intelligence Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        ConvHist["Conversation History"]
    end

    subgraph "Code Entity Space (router-service)"
        RE["RoutingEngine Class"]
        RO["RouterOutput Entity"]
        SS["_semantic_search_with_reranking"]
        LLMR["_llm_route"]
    end

    subgraph "Infrastructure Space"
        FAISS_DB["FAISS Vector Store"]
        LLM_Prov["LLM Provider (OpenAI/MiniMax)"]
    end

    UserQuery --> RE
    ConvHist --> RE
    RE --> SS
    SS --> FAISS_DB
    SS --> LLMR
    LLMR --> LLM_Prov
    LLMR --> RO
```
**Sources:** [agent-gateway/router/src/core/routing_engine.py:27-116](), [agent-gateway/router/src/entities.py:18-18]().

### Orchestrator
The subsystem responsible for the lifecycle of agents, including building Docker images, injecting observability, and deploying containers to the network.

*   **Redis Stream Listener:** Monitors the `orchestration:commands` stream for `deploy_agent` or `update_agent` tasks [orchestrator/redis_stream_listener.py:35-37]().
*   **Agent Builder:** Handles the physical creation of the agent's environment, including temporary directory management and Docker commands [orchestrator/agent_builder.py:20-27]().
*   **Instrumentation Injector:** Automatically modifies agent `Dockerfiles` to include OpenTelemetry and Phoenix tracing [orchestrator/agent_builder.py:26-26]().

### Orchestration Data Flow
This diagram illustrates how a high-level deployment command moves from the backend through the orchestration logic into the running container state.

**Title: Orchestration Command Flow**
```mermaid
graph LR
    subgraph "Backend API"
        B_API["nasiko-backend"]
        R_Stream["Redis Stream: orchestration:commands"]
    end

    subgraph "Orchestrator Service"
        RSL["RedisStreamListener"]
        AB["AgentBuilder"]
        II["InstrumentationInjector"]
    end

    subgraph "Runtime Environment"
        D_Daemon["Docker Daemon / K8s API"]
        Agent_C["Agent Container"]
    end

    B_API -- "LPUSH" --> R_Stream
    R_Stream -- "XREADGROUP" --> RSL
    RSL -- "build_and_deploy_agent" --> AB
    AB -- "inject" --> II
    AB -- "docker run" --> D_Daemon
    D_Daemon --> Agent_C
```
**Sources:** [orchestrator/redis_stream_listener.py:119-129](), [orchestrator/agent_builder.py:104-149](), [docker-compose.local.yml:47-82]().

## Technical Terms & Abbreviations

| Term | Definition | Key Code Pointer |
| :--- | :--- | :--- |
| **A2A** | Agent-to-Agent protocol; a standard for inter-agent communication using JSON-RPC. | [uv.lock:27-28]() |
| **FAISS** | Facebook AI Similarity Search; used for vector-based agent discovery. | [agent-gateway/router/src/core/routing_engine.py:15-15]() |
| **Kong Registry** | A service that monitors the container environment and registers agents as Kong Upstreams. | [agent-gateway/registry/registry.py:52-56]() |
| **MiniMax** | An alternative LLM provider supported for both routing and agent execution. | [agent-gateway/router/tests/test_minimax_provider.py:12-14]() |
| **Phoenix** | Arize Phoenix; the platform used for LLM observability and tracing. | [app/utils/observability/tracing_utils.py:12-12]() |
| **Tracing Injector** | Utility that modifies agent build contexts to add OpenTelemetry auto-instrumentation. | [orchestrator/redis_stream_listener.py:23-25]() |

## Domain Concepts

### Agent Skill
A granular capability of an agent. An agent can have multiple skills, each defined by a name, description, and examples.
*   **Source:** Defined in the `AgentSkill` class and used within `AgentCard` [agents/a2a-compliance-checker/src/__main__.py:48-59]().

### Semantic Reranking
A process where the `RoutingEngine` refines its initial search results by comparing the query and conversation history against the agent's full metadata using cosine similarity.
*   **Source:** Implemented in `_rerank_agents` [agent-gateway/router/src/core/routing_engine.py:134-170]().

### Instrumentation Injection
The process of automatically adding observability code to an agent during the build phase without requiring the developer to manually add tracing logic.
*   **Source:** Orchestrated by `AgentBuilder` using the `InstrumentationInjector` [orchestrator/agent_builder.py:26-30]().
*   **Bootstrap:** The injected code calls `bootstrap_tracing` at runtime [app/utils/observability/tracing_utils.py:19-33]().

### Network Layers
Nasiko uses isolated Docker networks to separate core infrastructure from dynamic agents:
*   `app-network`: Used for core services like `mongodb`, `redis`, and `nasiko-backend` [docker-compose.local.yml:19-20]().
*   `agents-net`: A dedicated network where agents are deployed and where the `kong-gateway` communicates with them [docker-compose.local.yml:191-192]().

**Sources:**
*   Agent definitions and A2A: [agents/a2a-compliance-checker/src/__main__.py:7-19](), [uv.lock:40-41]()
*   Routing and FAISS: [agent-gateway/router/src/core/routing_engine.py:27-116]()
*   Orchestration and Redis: [orchestrator/redis_stream_listener.py:27-48](), [orchestrator/agent_builder.py:20-48]()
*   Observability and Phoenix: [app/utils/observability/tracing_utils.py:19-78]()
*   Infrastructure and Networking: [docker-compose.local.yml:1-221]()