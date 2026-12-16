<!-- source: DeepWiki mcp.deepwiki.com · repo gitpod-io/gitpod · page 2 Server-side Components · fetched 2026-11-19 -->

# Server-side Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dashboard/src/components/UsageBasedBillingConfig.tsx](components/dashboard/src/components/UsageBasedBillingConfig.tsx)
- [components/dashboard/src/teams/TeamUsageBasedBilling.tsx](components/dashboard/src/teams/TeamUsageBasedBilling.tsx)
- [components/dashboard/src/user-context.tsx](components/dashboard/src/user-context.tsx)
- [components/gitpod-protocol/go/gitpod-service.go](components/gitpod-protocol/go/gitpod-service.go)
- [components/gitpod-protocol/go/mock.go](components/gitpod-protocol/go/mock.go)
- [components/gitpod-protocol/src/gitpod-service.ts](components/gitpod-protocol/src/gitpod-service.ts)
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/gitpod-protocol/src/util/jaeger-client-types.ts](components/gitpod-protocol/src/util/jaeger-client-types.ts)
- [components/gitpod-protocol/src/util/tracing.spec.ts](components/gitpod-protocol/src/util/tracing.spec.ts)
- [components/gitpod-protocol/src/util/tracing.ts](components/gitpod-protocol/src/util/tracing.ts)
- [components/server/src/analytics-controller.ts](components/server/src/analytics-controller.ts)
- [components/server/src/auth/auth-provider.ts](components/server/src/auth/auth-provider.ts)
- [components/server/src/auth/authenticator.ts](components/server/src/auth/authenticator.ts)
- [components/server/src/auth/generic-auth-provider.ts](components/server/src/auth/generic-auth-provider.ts)
- [components/server/src/auth/jwt-signin.spec.ts](components/server/src/auth/jwt-signin.spec.ts)
- [components/server/src/auth/jwt.spec.ts](components/server/src/auth/jwt.spec.ts)
- [components/server/src/auth/jwt.ts](components/server/src/auth/jwt.ts)
- [components/server/src/auth/login-completion-handler.ts](components/server/src/auth/login-completion-handler.ts)
- [components/server/src/auth/rate-limiter.ts](components/server/src/auth/rate-limiter.ts)
- [components/server/src/container-module.ts](components/server/src/container-module.ts)
- [components/server/src/express-util.spec.ts](components/server/src/express-util.spec.ts)
- [components/server/src/express-util.ts](components/server/src/express-util.ts)
- [components/server/src/iam/iam-oidc-create-session-payload.ts](components/server/src/iam/iam-oidc-create-session-payload.ts)
- [components/server/src/iam/iam-session-app.spec.ts](components/server/src/iam/iam-session-app.spec.ts)
- [components/server/src/iam/iam-session-app.ts](components/server/src/iam/iam-session-app.ts)
- [components/server/src/oauth-server/oauth-controller.ts](components/server/src/oauth-server/oauth-controller.ts)
- [components/server/src/prometheus-metrics.ts](components/server/src/prometheus-metrics.ts)
- [components/server/src/server.ts](components/server/src/server.ts)
- [components/server/src/session-handler.spec.db.ts](components/server/src/session-handler.spec.db.ts)
- [components/server/src/session-handler.ts](components/server/src/session-handler.ts)
- [components/server/src/user/newsletter-subscription-controller.ts](components/server/src/user/newsletter-subscription-controller.ts)
- [components/server/src/user/user-controller.ts](components/server/src/user/user-controller.ts)
- [components/server/src/user/user-service.ts](components/server/src/user/user-service.ts)
- [components/server/src/util/featureflags.ts](components/server/src/util/featureflags.ts)
- [components/server/src/util/log-context.ts](components/server/src/util/log-context.ts)
- [components/server/src/websocket/websocket-connection-manager.ts](components/server/src/websocket/websocket-connection-manager.ts)
- [components/server/src/workspace/config-provider.ts](components/server/src/workspace/config-provider.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)
- [components/server/src/workspace/workspace-factory.ts](components/server/src/workspace/workspace-factory.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)

</details>



This document describes the core server-side components of the Gitpod platform. It covers the main backend services, their responsibilities, and how they are composed to provide the API and business logic for the system. The focus is on the main server implementation, dependency injection, and the orchestration of supporting services.

For information about workspace lifecycle management and runtime orchestration, see [Workspace Management](#3). For details on frontend components, see [Frontend Components](#4). For DevOps and deployment, see [DevOps and Infrastructure](#5).

---

## Purpose and Scope

This page documents the architecture, composition, and key code entities of the Gitpod server-side backend. It covers:

- The main API server (`GitpodServerImpl`)
- Dependency injection and service composition
- Supporting services for authentication, user management, organizations, projects, and configuration
- How these components interact to serve API requests

It does **not** cover workspace runtime components, frontend UI, or CI/CD pipelines.

---

## High-Level Architecture

The server-side components are organized as a set of services, orchestrated by the central `GitpodServerImpl` class. These services are composed using dependency injection (InversifyJS) and expose a unified API to clients.

### Diagram: Server-side System Overview

```mermaid
graph TB
    subgraph "API Layer"
        GitpodServerImpl["GitpodServerImpl (components/server/src/workspace/gitpod-server-impl.ts)"]
    end

    subgraph "Core Services"
        UserService["UserService (components/server/src/user/user-service.ts)"]
        WorkspaceService["WorkspaceService (components/server/src/workspace/workspace-service.ts)"]
        OrganizationService["OrganizationService (components/server/src/orgs/organization-service.ts)"]
        ProjectsService["ProjectsService (components/server/src/projects/projects-service.ts)"]
        AuthProviderService["AuthProviderService (components/server/src/auth/auth-provider-service.ts)"]
        AuthorizationService["AuthorizationService (components/server/src/user/authorization-service.ts)"]
        SSHKeyService["SSHKeyService (components/server/src/user/sshkey-service.ts)"]
        EnvVarService["EnvVarService (components/server/src/user/env-var-service.ts)"]
        GitpodTokenService["GitpodTokenService (components/server/src/user/gitpod-token-service.ts)"]
        PrebuildManager["PrebuildManager (components/server/src/prebuilds/prebuild-manager.ts)"]
        WorkspaceStarter["WorkspaceStarter (components/server/src/workspace/workspace-starter.ts)"]
    end

    subgraph "Infrastructure"
        Database["@gitpod/gitpod-db"]
        Redis["RedisSubscriber (components/server/src/messaging/redis-subscriber.ts)"]
    end

    GitpodServerImpl --> UserService
    GitpodServerImpl --> WorkspaceService
    GitpodServerImpl --> OrganizationService
    GitpodServerImpl --> ProjectsService
    GitpodServerImpl --> AuthProviderService
    GitpodServerImpl --> AuthorizationService
    GitpodServerImpl --> SSHKeyService
    GitpodServerImpl --> EnvVarService
    GitpodServerImpl --> GitpodTokenService
    GitpodServerImpl --> PrebuildManager
    GitpodServerImpl --> WorkspaceStarter

    UserService --> Database
    WorkspaceService --> Database
    OrganizationService --> Database
    ProjectsService --> Database
    PrebuildManager --> Database
    WorkspaceStarter --> Database
    GitpodServerImpl --> Redis
```
**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts:155-201]()
- [components/server/src/container-module.ts:143-293]()

---

## Main API Server: `GitpodServerImpl`

The central orchestrator of the backend is the `GitpodServerImpl` class. It implements the main API surface for clients (dashboard, IDEs, CLI, etc.) and coordinates all major operations.

### Responsibilities

- Exposes the main API as defined in the `GitpodServer` interface ([components/gitpod-protocol/src/gitpod-service.ts:77-290]())
- Handles user authentication, workspace management, project and organization operations, and more
- Delegates business logic to injected service classes
- Manages real-time updates via WebSocket connections

### Key Code Entities

| Entity | Description | File |
|--------|-------------|------|
| `GitpodServerImpl` | Main API server implementation | [components/server/src/workspace/gitpod-server-impl.ts:156-201]() |
| `GitpodServer` | API interface definition | [components/gitpod-protocol/src/gitpod-service.ts:77-290]() |

### Diagram: API Entry Points to Implementation

```mermaid
flowchart TD
    "GitpodServer (interface)" -->|"implemented by"| "GitpodServerImpl"
    "GitpodServerImpl" -->|"delegates to"| "UserService"
    "GitpodServerImpl" -->|"delegates to"| "WorkspaceService"
    "GitpodServerImpl" -->|"delegates to"| "OrganizationService"
    "GitpodServerImpl" -->|"delegates to"| "ProjectsService"
    "GitpodServerImpl" -->|"delegates to"| "AuthProviderService"
    "GitpodServerImpl" -->|"delegates to"| "AuthorizationService"
    "GitpodServerImpl" -->|"delegates to"| "WorkspaceStarter"
```
**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts:156-201]()
- [components/gitpod-protocol/src/gitpod-service.ts:77-290]()

---

## Dependency Injection and Service Composition

All server-side services are composed using InversifyJS dependency injection. The main container module (`productionContainerModule`) binds all services, controllers, and infrastructure components.

### Key Points

- Services are registered as singletons or factories in the DI container
- The container is defined in [components/server/src/container-module.ts]()
- The API server (`GitpodServerImpl`) receives all dependencies via constructor injection

### Example: Service Bindings

| Service | Binding Scope | File |
|---------|--------------|------|
| `UserService` | Singleton | [components/server/src/container-module.ts:152]() |
| `WorkspaceService` | Singleton | [components/server/src/container-module.ts:176]() |
| `WorkspaceStarter` | Singleton | [components/server/src/container-module.ts:178]() |
| `GitpodServerImpl` | Transient (factory) | [components/server/src/container-module.ts:182]() |

### Diagram: Dependency Injection Container

```mermaid
graph TD
    ContainerModule["productionContainerModule"]
    ContainerModule -->|binds| UserService
    ContainerModule -->|binds| WorkspaceService
    ContainerModule -->|binds| WorkspaceStarter
    ContainerModule -->|binds| OrganizationService
    ContainerModule -->|binds| ProjectsService
    ContainerModule -->|binds| AuthProviderService
    ContainerModule -->|binds| AuthorizationService
    ContainerModule -->|binds| GitpodServerImpl
    GitpodServerImpl -->|constructor injection| UserService
    GitpodServerImpl -->|constructor injection| WorkspaceService
    GitpodServerImpl -->|constructor injection| WorkspaceStarter
    GitpodServerImpl -->|constructor injection| OrganizationService
    GitpodServerImpl -->|constructor injection| ProjectsService
    GitpodServerImpl -->|constructor injection| AuthProviderService
    GitpodServerImpl -->|constructor injection| AuthorizationService
```
**Sources:**  
- [components/server/src/container-module.ts:143-293]()

---

## Core Supporting Services

The following services are injected into `GitpodServerImpl` and provide the business logic for various domains.

### Table: Major Service Classes

| Service | Description | File |
|---------|-------------|------|
| `UserService` | User account management, profile updates, deletion | [components/server/src/user/user-service.ts:30-317]() |
| `WorkspaceService` | Workspace CRUD, state, and orchestration | [components/server/src/workspace/workspace-service.ts]() |
| `WorkspaceStarter` | Handles workspace startup, image build, and cluster selection | [components/server/src/workspace/workspace-starter.ts:226-394]() |
| `OrganizationService` | Organization and team management | [components/server/src/orgs/organization-service.ts]() |
| `ProjectsService` | Project and repository management | [components/server/src/projects/projects-service.ts]() |
| `AuthProviderService` | OAuth2 and SSO provider integration | [components/server/src/auth/auth-provider-service.ts]() |
| `AuthorizationService` | Permission and access control | [components/server/src/user/authorization-service.ts]() |
| `SSHKeyService` | User SSH key management | [components/server/src/user/sshkey-service.ts]() |
| `EnvVarService` | User and project environment variables | [components/server/src/user/env-var-service.ts]() |
| `GitpodTokenService` | API and machine token management | [components/server/src/user/gitpod-token-service.ts]() |
| `PrebuildManager` | Prebuild orchestration and status | [components/server/src/prebuilds/prebuild-manager.ts]() |

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts:156-201]()
- [components/server/src/container-module.ts:143-293]()

---

## API Request Flow

When a client (dashboard, IDE, CLI) makes an API request, the following flow occurs:

1. **Request Entry:** The request is received by the API server (`GitpodServerImpl`).
2. **Authentication:** The user's session or token is validated.
3. **Authorization:** Permissions are checked via `AuthorizationService`.
4. **Business Logic:** The relevant service (e.g., `WorkspaceService`, `UserService`) is called.
5. **Database/Infra:** Services interact with the database or other infrastructure as needed.
6. **Response:** The result is returned to the client.

### Diagram: API Request Handling

```mermaid
sequenceDiagram
    participant Client as "Client (Dashboard/IDE/CLI)"
    participant API as "GitpodServerImpl"
    participant Auth as "AuthorizationService"
    participant Service as "WorkspaceService/UserService/etc."
    participant DB as "Database"

    Client->>API: API Request (e.g., createWorkspace)
    API->>Auth: Check Permissions
    Auth-->>API: Permission Result
    API->>Service: Call Business Logic
    Service->>DB: Query/Update Data
    DB-->>Service: Data Result
    Service-->>API: Operation Result
    API-->>Client: API Response
```
**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts:414-896]()
- [components/server/src/user/user-service.ts:30-317]()

---

## Real-time Updates and WebSocket Management

The server supports real-time updates to clients (e.g., workspace status, prebuild progress) via WebSocket connections.

- Managed by `WebsocketConnectionManager` ([components/server/src/websocket/websocket-connection-manager.ts]())
- `GitpodServerImpl` pushes updates to connected clients using the `GitpodClient` interface

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts:218-305]()
- [components/server/src/websocket/websocket-connection-manager.ts]()

---

## Rate Limiting

API methods are rate-limited to prevent abuse. The rate limiter is configured per-method and per-user.

- Implemented in [components/server/src/auth/rate-limiter.ts]()
- Used by the WebSocket and HTTP API layers

**Sources:**  
- [components/server/src/auth/rate-limiter.ts]()

---

## Metrics and Observability

The server exports Prometheus metrics for API calls, HTTP requests, workspace starts, and more.

- Metrics are defined in [components/server/src/prometheus-metrics.ts]()
- Metrics are registered and updated throughout the server code

**Sources:**  
- [components/server/src/prometheus-metrics.ts]()

---

## Summary Table: Key Server-side Code Entities

| Entity | Type | File |
|--------|------|------|
| `GitpodServerImpl` | Main API server | [components/server/src/workspace/gitpod-server-impl.ts:156-201]() |
| `productionContainerModule` | DI container | [components/server/src/container-module.ts:143-293]() |
| `UserService` | User management | [components/server/src/user/user-service.ts:30-317]() |
| `WorkspaceService` | Workspace management | [components/server/src/workspace/workspace-service.ts]() |
| `WorkspaceStarter` | Workspace startup | [components/server/src/workspace/workspace-starter.ts:226-394]() |
| `WebsocketConnectionManager` | WebSocket manager | [components/server/src/websocket/websocket-connection-manager.ts]() |
| `AuthorizationService` | Permissions | [components/server/src/user/authorization-service.ts]() |
| `AuthProviderService` | Auth providers | [components/server/src/auth/auth-provider-service.ts]() |

---

## See Also

- [GitpodServerImpl and Core Services](#2.1)
- [Dependency Injection and Container Module](#2.2)
- [Organizations and Projects Management](#2.3)
- [Configuration and Deployment Components](#2.4)

---

**Sources for this page:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()
- [components/server/src/container-module.ts]()
- [components/server/src/user/user-service.ts]()
- [components/server/src/workspace/workspace-starter.ts]()
- [components/server/src/websocket/websocket-connection-manager.ts]()
- [components/server/src/auth/rate-limiter.ts]()
- [components/server/src/prometheus-metrics.ts]()
- [components/gitpod-protocol/src/gitpod-service.ts]()

---

