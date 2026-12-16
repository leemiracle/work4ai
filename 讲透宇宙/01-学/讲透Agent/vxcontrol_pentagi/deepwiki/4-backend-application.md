<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 4 Backend Application · fetched 2026-11-13 -->

# Backend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Dockerfile](Dockerfile)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)

</details>



The PentAGI backend is a Go-based server (powered by Go 1.26) that serves as the central orchestration layer for the AI-powered penetration testing platform [backend/go.mod:3](). It provides GraphQL and REST APIs, manages AI agent execution, integrates with multiple LLM providers, orchestrates Docker containers for security tool execution, and handles data persistence with PostgreSQL, `sqlc`, GORM, and `pgvector` for semantic search capabilities [backend/cmd/pentagi/main.go:20-159]().

## Core Architecture Overview

The backend follows a modular architecture centered around a GraphQL API and a REST API managed by the Gin framework. The application router and initialization sequence in `main.go` load tenant configurations, initialize observability clients (Langfuse and OpenTelemetry), establish database connections, and run Goose migrations [backend/cmd/pentagi/main.go:58-196]().

### System Component Map
This diagram bridges high-level system components to their corresponding code-level representations and dependencies.

```mermaid
graph TB
    subgraph "API Layer [pkg/server]"
        GraphQL["GraphQL Server<br/>(github.com/99designs/gqlgen)"]
        REST["REST Endpoints<br/>(pkg/server/services)"]
        Router["Gin Router<br/>(pkg/server/router.go)"]
    end
    
    subgraph "Services [pkg/server/services]"
        UserService["UserService<br/>(pkg/server/services/users.go)"]
        FlowService["FlowService<br/>(pkg/server/services/flows.go)"]
        AuthService["AuthService<br/>(pkg/server/services/auth.go)"]
    end
    
    subgraph "Data Layer [pkg/database]"
        PgVector["pgvector Store<br/>(pkg/database/knowledge)"]
        GormDB["GORM DB<br/>(github.com/jinzhu/gorm)"]
        SqlcQueries["sqlc Queries<br/>(pkg/database)"]
    end
    
    subgraph "External Integrations"
        LLMProviders["ProviderController<br/>(pkg/providers)"]
        DockerClient["DockerClient<br/>(pkg/docker)"]
        Telemetry["TelemetryClient<br/>(pkg/observability)"]
    end
    
    Router --> REST
    Router --> GraphQL
    REST --> UserService
    REST --> FlowService
    UserService --> GormDB
    FlowService --> LLMProviders
    FlowService --> DockerClient
    GraphQL --> PgVector
    UserService --> SqlcQueries
```

Sources: [backend/cmd/pentagi/main.go:20-159](), [backend/go.mod:6-60]()

## Key Subsystems

The backend is divided into several specialized domains. For detailed technical information, refer to the respective child pages:

### Dependencies & Module System
The project leverages a robust set of Go modules including Gin for HTTP routing, GQLGen for GraphQL, `sqlc` and GORM for database operations, LangChainGo for AI orchestration, and OpenTelemetry for distributed monitoring [backend/go.mod:5-83](). 
For details, see [Dependencies & Module System](#4.1).

### API Layer & Routing
The server utilizes `gin-gonic/gin` to expose a versioned REST API (`/api/v1`) alongside a high-performance GraphQL endpoint [backend/go.mod:30](). It configures comprehensive middleware chains for CORS, gzip compression, session management, authentication, and Swagger documentation generation.
For details, see [API Layer & Routing](#4.2).

### Authentication & Authorization
PentAGI implements a dual authentication system combining session cookies and API tokens, alongside OAuth2 providers (Google and GitHub) [backend/cmd/pentagi/main.go:20-35](). Requests are guarded by JWT validation and role-based access control (RBAC) layers optimized with local caching strategies.
For details, see [Authentication & Authorization](#4.3).

### User & Role Management
The user management subsystem handles user registration, credential hashing, profile preferences, and privilege assignments [backend/go.mod:74](). It integrates GORM models with strict validation rules for security compliance.
For details, see [User & Role Management](#4.4).

### File Storage: Flow Files & User Resources
Management of workspace directory layouts, flow-specific artifacts, and blob-based user resources is handled via dedicated packages [backend/cmd/pentagi/main.go:80](). Path sanitization and container sync mechanisms ensure isolated and secure file operations.
For details, see [File Storage: Flow Files & User Resources](#4.5).

Sources: [backend/go.mod:5-83](), [backend/cmd/pentagi/main.go:58-159]()

## Data Persistence & Validation

The backend combines `sqlc` for type-safe SQL queries with GORM for relational models (`User`, `Flow`, `Task`, `Role`) and `pgvector` for vector similarity searches [backend/go.mod:38-48](). Database schema migrations are handled automatically at startup using Goose [backend/cmd/pentagi/main.go:160-195]().

| Component | Technology | Role |
|-----------|------------|------|
| **Relational Data** | GORM / sqlc | Management of users, flows, tasks, assistants, and tokens [backend/go.mod:38-40]() |
| **Validation** | go-playground/validator | Input sanitization and strict password/email rules [backend/go.mod:32]() |
| **Semantic Store** | pgvector-go | Storage and similarity search for agent knowledge and embeddings [backend/go.mod:48]() |
| **Migrations** | goose/v3 | Automated schema versioning and tenant schema isolation [backend/go.mod:49]() |

Sources: [backend/go.mod:32-49](), [backend/cmd/pentagi/main.go:111-196]()

## Observability & Telemetry

The server embeds comprehensive instrumentation through OpenTelemetry and Langfuse clients [backend/pkg/observability/otelclient.go:38-51](). Metrics collection covers Go runtime statistics and server process metrics, with non-blocking gRPC connections ensuring that downstream telemetry collector outages do not disrupt core platform startup [backend/cmd/pentagi/main.go:85-108](), [backend/pkg/observability/otelclient.go:98-115]().

Sources: [backend/pkg/observability/otelclient.go:38-168](), [backend/cmd/pentagi/main.go:85-108]()

---

