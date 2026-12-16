<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 3 API Layer · fetched 2026-11-19 -->

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/grpc/server.go](adapters/handlers/grpc/server.go)
- [adapters/handlers/grpc/server_test.go](adapters/handlers/grpc/server_test.go)
- [adapters/handlers/rest/client_version_middleware.go](adapters/handlers/rest/client_version_middleware.go)
- [adapters/handlers/rest/client_version_middleware_test.go](adapters/handlers/rest/client_version_middleware_test.go)
- [adapters/handlers/rest/doc.go](adapters/handlers/rest/doc.go)
- [adapters/handlers/rest/embedded_spec.go](adapters/handlers/rest/embedded_spec.go)
- [adapters/handlers/rest/grpc.go](adapters/handlers/rest/grpc.go)
- [adapters/handlers/rest/middlewares.go](adapters/handlers/rest/middlewares.go)
- [adapters/handlers/rest/operations/schema/schema_objects_indexes_get.go](adapters/handlers/rest/operations/schema/schema_objects_indexes_get.go)
- [adapters/handlers/rest/operations/weaviate_api.go](adapters/handlers/rest/operations/weaviate_api.go)
- [client/authz/authz_client.go](client/authz/authz_client.go)
- [client/operations/operations_client.go](client/operations/operations_client.go)
- [client/schema/schema_client.go](client/schema/schema_client.go)
- [client/weaviate_client.go](client/weaviate_client.go)
- [entities/models/d_b_user_info.go](entities/models/d_b_user_info.go)
- [entities/models/permission.go](entities/models/permission.go)
- [openapi-specs/schema.json](openapi-specs/schema.json)
- [test/acceptance/authz/roles_test.go](test/acceptance/authz/roles_test.go)
- [test/acceptance/authz/users_test.go](test/acceptance/authz/users_test.go)
- [test/helper/rbac.go](test/helper/rbac.go)
- [tools/telemetry-dashboard/README.md](tools/telemetry-dashboard/README.md)
- [tools/telemetry-dashboard/main.go](tools/telemetry-dashboard/main.go)
- [usecases/auth/authorization/authorizer.go](usecases/auth/authorization/authorizer.go)
- [usecases/auth/authorization/conv/casbin_converter.go](usecases/auth/authorization/conv/casbin_converter.go)
- [usecases/auth/authorization/conv/casbin_types.go](usecases/auth/authorization/conv/casbin_types.go)
- [usecases/auth/authorization/conv/casbin_types_test.go](usecases/auth/authorization/conv/casbin_types_test.go)
- [usecases/auth/authorization/rbac/authorizer.go](usecases/auth/authorization/rbac/authorizer.go)
- [usecases/auth/authorization/rbac/authorizer_test.go](usecases/auth/authorization/rbac/authorizer_test.go)
- [usecases/auth/authorization/rbac/enforcer_bench_test.go](usecases/auth/authorization/rbac/enforcer_bench_test.go)
- [usecases/auth/authorization/rbac/manager.go](usecases/auth/authorization/rbac/manager.go)
- [usecases/auth/authorization/rbac/manager_test.go](usecases/auth/authorization/rbac/manager_test.go)
- [usecases/auth/authorization/rbac/model.go](usecases/auth/authorization/rbac/model.go)
- [usecases/auth/authorization/rbac/model_test.go](usecases/auth/authorization/rbac/model_test.go)
- [usecases/auth/authorization/types.go](usecases/auth/authorization/types.go)
- [usecases/auth/authorization/types_test.go](usecases/auth/authorization/types_test.go)
- [usecases/telemetry/client_middleware.go](usecases/telemetry/client_middleware.go)
- [usecases/telemetry/client_tracker.go](usecases/telemetry/client_tracker.go)
- [usecases/telemetry/client_tracker_test.go](usecases/telemetry/client_tracker_test.go)
- [usecases/telemetry/cloud_info.go](usecases/telemetry/cloud_info.go)
- [usecases/telemetry/fakes_for_test.go](usecases/telemetry/fakes_for_test.go)
- [usecases/telemetry/payload.go](usecases/telemetry/payload.go)
- [usecases/telemetry/telemetry.go](usecases/telemetry/telemetry.go)
- [usecases/telemetry/telemetry_test.go](usecases/telemetry/telemetry_test.go)

</details>



## Purpose and Scope

The API Layer provides external interfaces for clients to interact with Weaviate. It consists of four primary API implementations: REST, GraphQL, gRPC, and the Model Context Protocol (MCP). This document covers the high-level structure, initialization, and request parsing mechanisms of these interfaces.

Detailed documentation for each interface can be found in the following child pages:
- **[REST API and OpenAPI Specification](#3.1)** — Covers the REST design, OpenAPI schema as the single source of truth, and code generation.
- **[GraphQL Query API](#3.2)** — Details schema building, Get/Explore queries, and the Traverser architecture.
- **[gRPC API](#3.3)** — Explains the high-performance Protobuf-based API and request parsing.
- **[MCP Server](#3.4)** — Documents the Model Context Protocol (MCP) server for tool-based AI interactions.

Sources: [adapters/handlers/rest/doc.go:14-33](), [adapters/handlers/grpc/server.go:135-144]()

## Overview

The API Layer serves as the entry point for all client interactions. Each API type is optimized for specific workloads:

| API Type | Primary Use Case | Characteristics |
|----------|-----------------|-----------------|
| **REST** | Schema management, CRUD, Backups | OpenAPI 2.0, JSON/YAML, Synchronous |
| **GraphQL** | Complex data exploration, Aggregations | Flexible selection, Graph-based |
| **gRPC** | High-performance search, Batching | Protobuf (v0/v1), Binary, Low latency |
| **MCP** | AI Agent tool usage, search/read | Tool registration, Namespace aware |

### API Layer Architecture

The following diagram illustrates how external requests from various clients are routed through specialized handlers to core services and the authorization system.

**Natural Language to Code Entity Space: API Entry Points**
```mermaid
graph TB
    subgraph "Client Space"
        C1["REST Client"]
        C2["GraphQL Client"]
        C3["gRPC Client"]
        C4["MCP Client"]
    end
    
    subgraph "API Adapters (adapters/handlers/)"
        REST["REST Handler<br/>(adapters/handlers/rest)"]
        GQL["GraphQL Handler<br/>(adapters/handlers/rest/operations/graphql)"]
        GRPC["gRPC Server<br/>(adapters/handlers/grpc/server.go)"]
        MCP["MCP Handler<br/>(adapters/handlers/rest/operations/mcp)"]
    end
    
    subgraph "Core Logic & Auth"
        Authorizer["Authorizer<br/>(usecases/auth/authorization)"]
        Schema["Schema Manager<br/>(adapters/handlers/rest/operations/schema)"]
        RBAC["RBAC Manager<br/>(usecases/auth/authorization/rbac/manager.go)"]
    end

    C1 --> REST
    C2 --> GQL
    C3 --> GRPC
    C4 --> MCP

    REST --> Authorizer
    GQL --> Authorizer
    GRPC --> Authorizer
    MCP --> Authorizer

    REST --> Schema
    REST --> RBAC
```
Sources: [adapters/handlers/rest/doc.go:14-33](), [adapters/handlers/grpc/server.go:135-144](), [usecases/auth/authorization/rbac/manager.go:50-74](), [adapters/handlers/rest/operations/weaviate_api.go:35-57]()

---

## REST API and OpenAPI Specification

The REST API is defined by an OpenAPI 2.0 specification, which acts as the single source of truth for the API surface. The specification is stored in `openapi-specs/schema.json` and embedded into the binary via `adapters/handlers/rest/embedded_spec.go`.

Weaviate uses `go-swagger` to generate server-side handlers and models from this specification. The REST layer also handles well-known endpoints for OIDC discovery and health checks.

For details, see [REST API and OpenAPI Specification](#3.1).

**Key Code Entities:**
- **Spec Definition**: `openapi-specs/schema.json`
- **Embedded Spec**: [adapters/handlers/rest/embedded_spec.go:23-31]()
- **Well-Known Endpoints**: [adapters/handlers/rest/embedded_spec.go:78-152]()

Sources: [openapi-specs/schema.json:1-15](), [adapters/handlers/rest/embedded_spec.go:23-152]()

---

## GraphQL Query API

The GraphQL API is the primary interface for data retrieval and exploration. It allows users to perform semantic searches and complex aggregations.

For details, see [GraphQL Query API](#3.2).

**Key Code Entities:**
- **GraphQL Operation Registration**: [adapters/handlers/rest/operations/weaviate_api.go:44-57]()
- **API Definition**: [adapters/handlers/rest/doc.go:14-33]()

Sources: [adapters/handlers/rest/operations/weaviate_api.go:44-57](), [adapters/handlers/rest/doc.go:14-33]()

---

## gRPC API

The gRPC API is designed for high-performance operations, such as high-throughput vector searches and batch object imports. It supports multiple protocol versions (v0 and v1) and uses Protocol Buffers to define service structures.

The gRPC server implementation in [adapters/handlers/grpc/server.go:57-144]() utilizes a chain of interceptors for authentication, Prometheus metrics, IP tracking, and maintenance mode enforcement.

For details, see [gRPC API](#3.3).

**Natural Language to Code Entity Space: gRPC Server & Interceptors**
```mermaid
graph TB
    subgraph "gRPC Server (adapters/handlers/grpc/server.go)"
        SRV["CreateGRPCServer<br/>(adapters/handlers/grpc/server.go:59-144)"]
        INT["Unary/Stream Interceptors"]
    end

    subgraph "Services & Handlers"
        V0["v0.Service<br/>(adapters/handlers/grpc/v0)"]
        V1["v1.Service<br/>(adapters/handlers/grpc/v1)"]
        Health["grpc_health_v1"]
    end

    SRV --> INT
    INT --> V0
    INT --> V1
    V1 --> Health
```
Sources: [adapters/handlers/grpc/server.go:59-144]()

**Key Code Entities:**
- **Server Creation**: [adapters/handlers/grpc/server.go:59-144]()
- **Metrics Interceptor**: [adapters/handlers/grpc/server.go:146-170]()

Sources: [adapters/handlers/grpc/server.go:59-170]()

---

## MCP Server

The Model Context Protocol (MCP) server enables Weaviate to act as a tool provider for AI models, allowing agents to search, create, and read objects through a standardized protocol.

For details, see [MCP Server](#3.4).

**Key Code Entities:**
- **MCP Domain**: [usecases/auth/authorization/types.go:41-57]()
- **MCP Permissions & Actions**: [usecases/auth/authorization/types.go:159-228]()
- **MCP Operations**: [adapters/handlers/rest/operations/weaviate_api.go:45-57]()

Sources: [usecases/auth/authorization/types.go:41-57](), [usecases/auth/authorization/types.go:159-228](), [adapters/handlers/rest/operations/weaviate_api.go:45-57]()

---

## Authorization in the API Layer

Security is enforced at the entry point of every API request. Weaviate uses a Role-Based Access Control (RBAC) system powered by Casbin, matching requests based on Subject, Object, Action, and Namespace [usecases/auth/authorization/rbac/model.go:46-63]().

The `Manager` struct in [usecases/auth/authorization/rbac/manager.go:50-58]() manages roles, policies, and cache invalidation.

**RBAC Authorization Mapping:**

| API Entity | RBAC Domain | Resource Pattern Example |
|------------|-------------|--------------------------|
| Collections | `collections` | `collections/{className}` |
| Data Objects | `data` | `collections/{class}/shards/{shard}/objects/{id}` |
| Backups | `backups` | `collections/{className}` |
| Nodes | `nodes` | `nodes/verbosity/{level}` |

Sources: [usecases/auth/authorization/rbac/model.go:46-63](), [usecases/auth/authorization/rbac/manager.go:50-58](), [usecases/auth/authorization/conv/casbin_types.go:66-89]()

---

## Unified Request Flow

Regardless of the protocol, the lifecycle of a request generally follows this path:
1. **Transport**: Request arrives via HTTP (REST/GraphQL/MCP) or gRPC.
2. **Authentication**: Credentials are validated by auth components and interceptors [adapters/handlers/grpc/server.go:78-81]().
3. **Authorization**: The authorizer checks the caller's permissions against defined policies [usecases/auth/authorization/rbac/manager.go:137-157]().
4. **Middleware**: Global middlewares handle logging, metrics, and tracing [adapters/handlers/rest/middlewares.go:68-116](), [adapters/handlers/grpc/server.go:78-120]().
5. **Execution**: The request is handed off to the internal use-case layer.

Sources: [adapters/handlers/rest/middlewares.go:68-116](), [adapters/handlers/grpc/server.go:78-120](), [usecases/auth/authorization/rbac/manager.go:137-157]()

---

