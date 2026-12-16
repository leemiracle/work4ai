<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 3 Backend API · fetched 2026-11-13 -->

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

