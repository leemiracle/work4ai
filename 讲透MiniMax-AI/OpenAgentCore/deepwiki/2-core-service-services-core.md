<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 2 Core Service (services/core) · fetched 2026-12-14 -->

# Core Service (services/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/core/IMPLEMENTATION.md](services/core/IMPLEMENTATION.md)
- [services/core/cmd/server/http_routes_test.go](services/core/cmd/server/http_routes_test.go)
- [services/core/cmd/server/main.go](services/core/cmd/server/main.go)
- [services/core/internal/api/admin_resources_test.go](services/core/internal/api/admin_resources_test.go)
- [services/core/internal/api/admin_runtime.go](services/core/internal/api/admin_runtime.go)
- [services/core/internal/api/admin_runtime_test.go](services/core/internal/api/admin_runtime_test.go)
- [services/core/internal/api/admin_summary.go](services/core/internal/api/admin_summary.go)
- [services/core/internal/api/dependencies.go](services/core/internal/api/dependencies.go)
- [services/core/internal/api/dependencies_test.go](services/core/internal/api/dependencies_test.go)
- [services/core/internal/api/fakes_test.go](services/core/internal/api/fakes_test.go)
- [services/core/internal/api/handler.go](services/core/internal/api/handler.go)
- [services/core/internal/sandbox/providers/configuration_flow_test.go](services/core/internal/sandbox/providers/configuration_flow_test.go)
- [services/core/internal/sessions/admin.go](services/core/internal/sessions/admin.go)

</details>



The `services/core` directory houses the OpenAgentCore orchestration daemon, a Go application responsible for managing the lifecycle of agents, sessions, and their underlying computational resources. It acts as the central brain, providing an API layer for external interaction, an execution engine to orchestrate agent turns, and a persistence layer for storing all operational data.

This page provides a high-level overview of the Core service's architecture and its main components. For in-depth technical details on each aspect, please refer to the linked child pages.

## Architecture Overview

The Core service is structured into several key components that work together to provide the OpenAgentCore functionality. These components include:

- **API Layer**: Handles all incoming HTTP requests, authentication, routing, and serialization/deserialization of data. It exposes both the public Agents API (`/v1`) and an administrative API (`/core/v1`).
- **Execution Engine**: Manages the scheduling and execution of agent turns within sandboxed environments. It orchestrates the runtime lifecycle, including compute allocation, observation, and cleanup.
- **Persistence Layer**: Responsible for storing all system data, including projects, agents, sessions, and their associated metadata, in a PostgreSQL database.

The `cmd/server/main.go` file is the entry point for the Core service, where all dependencies are wired together and the HTTP server is started [services/core/cmd/server/main.go:75-91]().

### Core Service Component Diagram

```mermaid
graph TD
    A[External Clients] -->|HTTP/WebSocket| B(API Layer);
    B --> C{Authentication & Authorization};
    C --> D[Routing & Handlers];
    D --> E[Execution Engine];
    D --> F[Persistence Layer];
    E --> G[Sandbox Infrastructure];
    E --> H[Runtime Daemon];
    F --> I[PostgreSQL Database];

    subgraph "services/core"
        B; C; D; E; F;
    end

    subgraph "External Services"
        G; H; I;
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [services/core/cmd/server/main.go:75-91]()

## HTTP API Layer and Routing

The API layer is the primary interface for interacting with the Core service. It defines the public-facing Agents API (`/v1`) and an internal administrative API (`/core/v1`). This layer is responsible for request handling, authentication, authorization, and data serialization. It uses `go-chi/chi` for routing and includes middleware for logging and response headers [services/core/internal/api/handler.go:56-58]().

The `api.NewHandler` function constructs the main HTTP handler, taking a `Dependencies` struct that encapsulates all necessary services and configurations [services/core/internal/api/dependencies.go:104-114](). This dependency injection approach ensures that handlers are loosely coupled and testable.

For a detailed breakdown of the API endpoints, authentication mechanisms, and error handling, see [HTTP API Layer and Routing](#2.1).

Sources:
- [services/core/internal/api/handler.go:56-58]()
- [services/core/internal/api/dependencies.go:104-114]()

## Execution Engine and Runtime Lifecycle

The execution engine is at the heart of the Core service, managing the complex lifecycle of agent sessions and their interactions with sandboxed environments. It handles the scheduling of agent "turns," dispatches work to runtime daemons, and monitors the state of active computations. The engine is designed to manage compute resources efficiently, including waking and suspending environments as needed, and ensuring proper cleanup upon cancellation.

The `api.Execution` struct defines the interface for the execution worker's surface, including session admission, input admission, session archiving, and workspace management [services/core/internal/api/dependencies.go:72-85]().

For an in-depth look at how agent turns are scheduled, how workers and dispatchers operate, and the state machine governing runtime lifecycles, see [Execution Engine and Runtime Lifecycle](#2.2).

Sources:
- [services/core/internal/api/dependencies.go:72-85]()

## Persistence and Database

The persistence layer is responsible for reliable storage and retrieval of all data managed by the Core service. It primarily uses a PostgreSQL database, with schema definitions and migrations managed programmatically. The `sqlc` tool is used to generate Go code for interacting with the database, ensuring type safety and reducing boilerplate.

The `cmd/server/main.go` file initializes the PostgreSQL connection pool and applies database migrations during startup [services/core/cmd/server/main.go:103-117](). Various `pg` packages under `internal/persistence/postgres` provide adapters for different domain services, such as `agentpg` for agents, `sessionpg` for sessions, and `deploymentpg` for deployments [services/core/cmd/server/main.go:124-152]().

For a comprehensive understanding of the database schema, migration process, and how data is stored and accessed, see [Persistence and Database](#2.3).

Sources:
- [services/core/cmd/server/main.go:103-117]()
- [services/core/cmd/server/main.go:124-152]()

---

